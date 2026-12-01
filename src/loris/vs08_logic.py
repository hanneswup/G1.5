"""Evidence-based VS08 variant rules from the uploaded legend and exact BOMs."""
from pathlib import Path
from functools import lru_cache
import re
from openpyxl import load_workbook

MODELS = ('VS080NED VS080PED VS08NED VS08NES VS08NID VS08NIS VS08NMD VS08NMS '
          'VS08NVD VS08NVS VS08PCD VS08PCS VS08PED VS08PES VS08PID VS08PIS '
          'VS08PMD VS08PMS VS08PVD VS08PVS').split()
STEAM = {'E': 'Internal electric steam generator',
         'I': 'Internal generator with indirect steam heating',
         'M': 'Internal electric generator + direct steam',
         'V': 'Direct steam without an internal generator',
         'C': 'Internal generator with electric + indirect steam heating'}
ORDER_STEAM = {'Electric': 'E', 'Direct Steam': 'V', 'Electric + Direct Steam': 'M'}


def variant_rule(model):
    if model not in MODELS:
        raise ValueError('Unknown exact VS08 model.')
    door, steam, side = model[-3:]
    return dict(model=model, doors=1 if door == 'N' else 2, steam=steam,
                steam_description=STEAM[steam], side='Right' if side == 'D' else 'Left',
                alias_unconfirmed=model.startswith('VS080'),
                source='VS08/VS08.xlsx, sheet Legende, rows 14-22',
                checks=[f"Number of doors must be {1 if door == 'N' else 2}.",
                        f'Steam supply must match: {STEAM[steam]}.',
                        f"Utility room must be on the {'right' if side == 'D' else 'left'} side.",
                        'Use the exact model only; check quantities and parent positions separately.',
                        'Check options, connection routing, voltage and revision against the order.'])


def validate_configuration(model, doors, steam, side):
    rule = variant_rule(model)
    issues = []
    for field, actual, expected in [('Number of doors', doors, rule['doors']),
                                    ('Steam supply', steam, rule['steam']),
                                    ('Utility room side', side, rule['side'])]:
        if actual != expected:
            issues.append(f'{field}: entered {actual}; model code requires {expected}.')
    if rule['alias_unconfirmed']:
        issues.append('VS080 is not a confirmed alias for VS08; a separate technical reference is required.')
    return dict(status='CONFLICT / REVIEW REQUIRED' if issues else 'MODEL FEATURES CONSISTENT',
                issues=issues, note='Feature consistency does not confirm a complete configured BOM.')


def checklist_configuration(record):
    """Use saved confirmed edits, otherwise extracted semantic values. Never infer defaults."""
    values = {f['field']: str(f['value']).strip() for f in record.get('fields', [])}
    for field in record.get('manual_review', []):
        if field.get('confirmed'):
            values[field['field']] = str(field['value']).strip()
    unit = values.get('unit_model', str(record.get('model', ''))).upper()
    match = re.fullmatch(r'VS\s*0?8\s*/\s*([12])', unit)
    exact = unit if unit in MODELS else None
    doors = int(match[1]) if match else variant_rule(exact)['doors'] if exact else None
    steam = {'E/V': 'M', 'E/I': 'C'}.get(values.get('steam_feeding'), values.get('steam_feeding'))
    steam = steam if steam in STEAM else None
    side = values.get('technical_area')
    side = side if side in ('Right', 'Left') else None
    candidate = (f"VS08{'N' if doors == 1 else 'P'}{steam}{'D' if side == 'Right' else 'S'}"
                 if match and steam and side else exact)
    return dict(model=candidate if candidate in MODELS else None, doors=doors,
                steam=steam, side=side, source_model=unit)


def sync_checklist_model(state, record):
    """Reset model widgets once when the active checklist/configuration changes.

    Run before rendering widgets; deliberate reference browsing remains possible
    until the checklist or its reviewed base features change again.
    """
    import json
    import hashlib
    context = checklist_configuration(record)
    token = hashlib.sha256(json.dumps(dict(id=record.get('id'), sha256=record.get('sha256'),
        context=context), sort_keys=True).encode()).hexdigest()
    if state.get('_checklist_model_token') == token:
        return
    model = context['model']
    state['vs08_logic_model'] = model
    supported_model = model if model and not model.startswith('VS080') else None
    for key in ('vs08_model', 'order_bom_model_' + record['id']):
        state[key] = supported_model
    if model:
        # An existing order reference is selected separately by exact model and
        # filename. Never keep a previously inspected order as the new default.
        state['vs08_source_' + model] = 'Master / Super-BOM'
    state['_checklist_source_pending'] = supported_model
    state['bom_mode'] = 'Generate order BOM'
    state['_checklist_model_token'] = token


def _rows(path, sheet):
    book = load_workbook(path, read_only=True, data_only=True)
    try:
        yield from book[sheet].values
    finally:
        book.close()


def profiles(root):
    root = Path(root)
    paths = sorted((root / 'VS08').glob('*.xlsx'))
    return _profiles(str(root), tuple((str(p), p.stat().st_mtime_ns) for p in paths))


@lru_cache(maxsize=2)
def _profiles(root, signature):
    folder = Path(root) / 'VS08'
    result = {m: dict(**variant_rule(m), master_positions=0, root_present=False,
                     history_orders=0, history_rows=0, history_nonpositive=0,
                     orders=[], findings=[]) for m in MODELS}
    active = None
    master = folder / 'Master multi-level BOM extraction VS08 G1.5.xlsx'
    for number, row in enumerate(_rows(master, 'Output'), 1):
        if number == 1:
            continue
        level = int(re.sub(r'[^0-9]', '', str(row[1])))
        parent, code = str(row[2] or '').strip(), str(row[4] or '').strip()
        if level == 0:
            active = code if code in result else None
            if active:
                result[active]['root_present'] = True
        elif level == 1:
            active = parent if parent in result else None
        if active:
            result[active]['master_positions'] += 1
    order_ids = {m: set() for m in MODELS}
    materials = {m: {} for m in MODELS}
    for number, row in enumerate(_rows(folder / 'Historical Components OdP of G1.5 of VS08.xlsx', 'MATOP00F'), 1):
        if number == 1:
            continue
        model = str(row[1] or '').strip()
        if model not in result:
            continue
        p = result[model]
        p['history_rows'] += 1
        order_id = str(row[0]).strip()
        order_ids[model].add(order_id)
        code = str(row[2] or '').strip()
        item = materials[model].setdefault(code, dict(code=code, description=str(row[3] or '').strip(), orders=set(), quantities=set()))
        item['orders'].add(order_id)
        item['quantities'].add(str(row[4]))
        try:
            p['history_nonpositive'] += int(float(row[4]) <= 0)
        except (ValueError, TypeError):
            p['findings'].append(f'Invalid historical quantity at row {number}.')
    for number, row in enumerate(_rows(folder / 'VS08.xlsx', 'Orders'), 1):
        model = str(row[1] or '').strip()
        if model not in result:
            continue
        try:
            doors = int(row[2])
        except (ValueError, TypeError):
            doors = None
        steam = ORDER_STEAM.get(str(row[3]), str(row[3]))
        side = {'Right side': 'Right', 'Left side': 'Left'}.get(row[4], str(row[4]))
        check = validate_configuration(model, doors, steam, side)
        result[model]['orders'].append(dict(order=str(row[0]), source_row=number,
            doors=doors, steam=steam, side=side, checklist=row[5] or '',
            options=row[6] or '', comments=row[7] or '', **check))
    for model, p in result.items():
        p['history_orders'] = len(order_ids[model])
        p['material_candidates'] = [dict(code=x['code'], description=x['description'],
            observed_orders=len(x['orders']), total_orders=p['history_orders'],
            observed_quantities=sorted(x['quantities']),
            classification='OBSERVED IN ALL REFERENCE ORDERS' if len(x['orders']) == p['history_orders'] else 'OBSERVED IN SOME REFERENCE ORDERS',
            status='CANDIDATE - installation condition and quantity basis unconfirmed')
            for x in sorted(materials[model].values(), key=lambda x: (-len(x['orders']), x['code']))]
        if not p['master_positions']:
            p['findings'].append('No exact-model master positions are available in the uploaded file.')
        elif not p['root_present']:
            p['findings'].append('Master starts without a level-0 root: source scope may be incomplete.')
        if p['history_nonpositive']:
            p['findings'].append(f"{p['history_nonpositive']} historical rows have quantities <= 0; do not use them as installation rules.")
        if p['alias_unconfirmed']:
            p['findings'].append('The additional zero and equivalence to VS08 are unconfirmed.')
        p['findings'].append('Optional-position conditions and an independent expected BOM still require confirmation.')
        p['next_step'] = ('Obtain an exact-model reference and confirm the code meaning.' if not p['master_positions'] else
                          'Obtain the missing beginning of the master export.' if not p['root_present'] else
                          'Select a reference order and check base scope, options, quantities and hierarchy.')
    return result
