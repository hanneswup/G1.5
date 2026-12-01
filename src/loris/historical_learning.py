"""Read-only historical comparisons. Associations never become approved BOM rules."""
from itertools import combinations
import hashlib
import json

import pandas as pd

# Administrative fields and undecoded PDF controls cannot explain a BOM change.
ADMIN = {'odp', 'quantity', 'order_date', 'destination_country', 'installation_country',
         'control_panel_language', 'user_manual_language', 'packaging', 'transport_method',
         'validation', 'iq_oq_fat'}
UNKNOWN = {'', 'unknown', 'none', 'nan', 'null', 'unresolved', 'off', '/off'}


def known(value):
    text = str(value).strip()
    return text.casefold() not in UNKNOWN and not text.startswith('/')


def analyze(orders, ocl, history):
    """Join exact orders/models, compare known configuration values and material presence.

    History has no installation hierarchy or UOM: quantities are reported only for
    unique material rows, never used to infer installation positions or rules.
    """
    for name, frame, required in [('orders', orders, {'odp', 'machine_code', 'usable', 'ocl_file'}),
                                   ('ocl', ocl, {'odp'}),
                                   ('history', history, {'odp', 'machine_code', 'code', 'qty'})]:
        if not required <= set(frame):
            raise ValueError(f'{name}: missing columns {sorted(required - set(frame))}')
    orders, ocl, history = [f.fillna('').astype(str).copy() for f in (orders, ocl, history)]
    for frame in (orders, ocl, history):
        frame['odp'] = frame.odp.str.strip()
    fields = sorted(c for c in ocl if c not in ADMIN and not c.startswith('form_'))
    history = history[history.code.str.strip().ne('')]
    history_groups = {key: group for key, group in history.groupby('odp', sort=False)}
    ocl_groups = {key: group for key, group in ocl.groupby('odp', sort=False)}
    linked, excluded, evidence = [], [], {}
    for odp, group in orders.groupby('odp', sort=True):
        reason = ''
        row = group.iloc[0]
        source = ocl_groups.get(odp)
        bom = history_groups.get(odp)
        if len(group) != 1:
            reason = 'Ambiguous order metadata'
        elif row.usable.casefold() != 'true':
            reason = 'Order marked unusable: ' + row.get('exclusion_reason', '')
        elif not row.ocl_file or source is None:
            reason = 'No linked OCL'
        elif len(source) != 1:
            reason = 'Ambiguous OCL records'
        elif bom is None:
            reason = 'No historical BOM'
        elif not row.machine_code or set(bom.machine_code) != {row.machine_code}:
            reason = 'Exact machine code mismatch'
        if reason:
            excluded.append(dict(odp=odp, reason=reason))
            continue
        configuration = {f: str(source.iloc[0][f]).strip() for f in fields}
        materials = {}
        for code, positions in bom.groupby('code', sort=False):
            unique = len(positions) == 1
            materials[code] = dict(qty=positions.iloc[0]['qty'] if unique else '',
                                   description=positions.iloc[0].get('description', ''),
                                   quantity_basis=positions.iloc[0].get('quantity_basis', '') or 'historical_unspecified',
                                   quantity_status='unique_source_row_unvalidated' if unique else 'ambiguous_repeated_material')
        evidence[odp] = dict(configuration=configuration, materials=materials, machine=row.machine_code)
        linked.append(dict(odp=odp, machine_code=row.machine_code, ocl_file=row.ocl_file,
                           material_codes=len(materials), known_fields=sum(known(v) for v in configuration.values()),
                           revision_status='Order revision and as-built completeness not confirmed',
                           structure_status=row.get('structure_status', '') or 'Historical BOM lacks occurrence hierarchy and units',
                           bom_file=row.get('bom_file', ''), execution_variant=row.get('execution_variant', '')))

    pairs, differences, questions = [], [], []
    model_orders = {}
    for odp, item in evidence.items():
        model_orders.setdefault(item['machine'], []).append(odp)
    for machine, odps in sorted(model_orders.items()):
        # Only fields observed at least once for this model are assessable.
        active = [f for f in fields if any(known(evidence[o]['configuration'][f]) for o in odps)]
        for left, right in combinations(sorted(odps), 2):
            a, b = evidence[left], evidence[right]
            shared = [f for f in active if known(a['configuration'][f]) and known(b['configuration'][f])]
            changed = [f for f in shared if a['configuration'][f] != b['configuration'][f]]
            missing = sorted(set(active) - set(shared))
            if not shared:
                continue
            kind = 'MULTIPLE_CONFIGURATION_DIFFERENCES' if len(changed) > 1 else (
                'SINGLE_OBSERVED_DIFFERENCE' if changed else 'SAME_OBSERVED_CONFIGURATION')
            pair_id = f'{machine}:{left}:{right}'
            codes_a, codes_b = set(a['materials']), set(b['materials'])
            pairs.append(dict(pair_id=pair_id, machine_code=machine, order_a=left, order_b=right,
                              comparison=kind, changed_fields=';'.join(changed),
                              shared_fields=len(shared), unresolved_fields=';'.join(missing),
                              only_a=len(codes_a-codes_b), only_b=len(codes_b-codes_a),
                              status='CANDIDATE', revision_status='UNCONFIRMED'))
            if len(changed) > 1:
                continue
            field = changed[0] if changed else ''
            for code in sorted(codes_a | codes_b):
                ma, mb = a['materials'].get(code), b['materials'].get(code)
                if ma and mb and (ma['qty'] == mb['qty'] or not ma['qty'] or not mb['qty']
                                  or ma['quantity_basis'] != mb['quantity_basis']):
                    continue
                change = 'ONLY_A' if mb is None else 'ONLY_B' if ma is None else 'QUANTITY_DIFFERENCE'
                differences.append(dict(pair_id=pair_id, machine_code=machine, order_a=left, order_b=right,
                    field=field, value_a=a['configuration'].get(field, ''), value_b=b['configuration'].get(field, ''),
                    code=code, description=(ma or mb)['description'], change=change,
                    qty_a=ma['qty'] if ma else '', qty_b=mb['qty'] if mb else '',
                    quantity_status=';'.join(sorted({m['quantity_status'] for m in (ma, mb) if m})),
                    evidence_status='OPTION_ASSOCIATION_CANDIDATE' if field else 'UNEXPLAINED_BOM_DIFFERENCE',
                    unresolved_fields=';'.join(missing), approval='CANDIDATE'))
    # Aggregate directional presence associations. Reversed comparisons normalize identically.
    associations = {}
    for row in differences:
        if not row['field'] or row['change'] == 'QUANTITY_DIFFERENCE':
            continue
        present, absent = (row['value_a'], row['value_b']) if row['change'] == 'ONLY_A' else (row['value_b'], row['value_a'])
        key = (row['machine_code'], row['field'], present, absent, row['code'])
        associations.setdefault(key, []).append(row)
    for key, rows in sorted(associations.items()):
        machine, field, present, absent, code = key
        supporting = sorted({o for r in rows for o in (r['order_a'], r['order_b'])})
        contrary = []
        for odp in model_orders[machine]:
            item = evidence[odp]
            value = item['configuration'][field]
            if (value == present and code not in item['materials']) or (value == absent and code in item['materials']):
                contrary.append(odp)
        question_id = hashlib.sha256(json.dumps(key).encode()).hexdigest()[:12]
        questions.append(dict(question_id=question_id, machine_code=machine, field=field,
            present_value=present, absent_value=absent, code=code, description=rows[0]['description'],
            supporting_orders=';'.join(supporting), supporting_pairs=len(rows),
            contrary_orders=';'.join(sorted(contrary)),
            evidence_status='CONTRADICTORY' if contrary else 'CONSISTENT_OBSERVED_ASSOCIATION',
            approval='CANDIDATE', question=(f'For {machine}, is material {code} required when {field}={present}, '
                f'and absent when {field}={absent}? Compare orders {", ".join(supporting)}. '
                'Please confirm applicability, quantity, parent assembly and revision.'),
            limitation='Association only; other missing OCL fields and revisions may explain the difference'))
    batches = []
    buckets = {}
    for question in questions:
        values = sorted([question['present_value'], question['absent_value']])
        key = (question['machine_code'], question['field'], *values)
        buckets.setdefault(key, []).append(question)
    for (machine, field, present, absent), items in sorted(buckets.items()):
        codes = sorted({i['code'] for i in items})
        refs = sorted({o for i in items for o in i['supporting_orders'].split(';')})
        batches.append(dict(machine_code=machine, field=field, orders=';'.join(refs),
            material_codes=';'.join(codes), material_count=len(codes), priority='OPTION_COMPARISON',
            question=(f'Orders {", ".join(refs)}: the readable OCL values differ only in {field} '
                      f'({present} / {absent}), but {len(codes)} material codes differ in presence. '
                      'Which of these differences are caused by this option, and which by revision or special execution? '
                      'Please confirm quantities and parent assemblies for the actual option materials.'),
            status='UNCONFIRMED'))
    # One high-impact unexplained comparison per model, instead of hundreds of material questions.
    unexplained = {}
    for row in differences:
        if not row['field']:
            unexplained.setdefault((row['machine_code'], row['pair_id']), []).append(row)
    for machine in sorted({key[0] for key in unexplained}):
        (model, pair), rows = max(((key, value) for key, value in unexplained.items() if key[0] == machine),
                                 key=lambda item: len(item[1]))
        refs = [rows[0]['order_a'], rows[0]['order_b']]
        batches.append(dict(machine_code=machine, field='', orders=';'.join(refs),
            material_codes=';'.join(sorted({r['code'] for r in rows})), material_count=len(rows),
            priority='UNEXPLAINED_DIFFERENCES', status='UNCONFIRMED',
            question=(f'Orders {refs[0]} and {refs[1]} have the same readable configuration, '
                      f'but {len(rows)} material or quantity differences. Are these revision changes, '
                      'missing OCL options, special execution, or incomplete BOM extracts? Which order is a reliable reference?')))
    return dict(summary=pd.DataFrame([dict(status='ANALYSIS_ONLY', linked_orders=len(linked),
                  excluded_orders=len(excluded), compared_pairs=len(pairs), material_differences=len(differences),
                  review_questions=len(questions), review_batches=len(batches), approved_rules_created=0)]),
                linked_orders=pd.DataFrame(linked), excluded_orders=pd.DataFrame(excluded),
                comparison_pairs=pd.DataFrame(pairs), material_candidates=pd.DataFrame(differences),
                review_questions=pd.DataFrame(questions), review_batches=pd.DataFrame(batches))
