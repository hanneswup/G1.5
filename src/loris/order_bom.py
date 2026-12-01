"""Order-specific occurrence selection from a master, never from an order BOM.

Built-in option links are explicit modelling proposals. Order review confirms a
selection for that order; it does not approve a reusable engineering rule.
"""
from io import BytesIO
from pathlib import Path
import hashlib
import json
import math
import pandas as pd
from .commercial import effective_fields
from .vs08_logic import MODELS, checklist_configuration, validate_configuration
from .validate import validate_tree

RULE_REVISION = 'VS08-ORDER-DRAFT-1'
OPTION_LINKS = {
    'F95814900': ('alarm_contacts', 'CONTATTI'),
    'F95815200': ('acoustic_signal', 'SEGNALE ACUST'),
    'F95815400': ('steam_quality_pipework', 'ANALISI QUAL'),
    'F95815450': ('steam_quality_pipework', 'ANALISI QUAL'),
    'F95815800': ('air_detector', 'AUTOMATICO'),
    'F95826000': ('back_paneling', 'POSTERIORE'),
    'F95826100': ('side_paneling', 'PANNELLI'),
    'F95828500': ('polishing', 'FINITURA LUCIDA'),
    'F95836100': ('unloading_hmi', '7" DOPPIO'),
}
DECISIONS = ['Include', 'Exclude', 'Unresolved']
COLUMNS = ['occurrence_id', 'code', 'description', 'group', 'variant', 'field',
           'assembly_family', 'suggested', 'decision', 'basis', 'note']
ELECTRICAL_ASSEMBLIES = {'I86100','I86101','I86114','I86115','I86118','I86125',
                         'I86136','I86138','I86142','I86162','I86175','I86181'}


def assembly_family(row):
    if row['code'].startswith('D2R') and row['group'] == '30':
        return 'vessel'
    if row['group'] == '31':
        return 'steam_generator'
    if row['code'] in ELECTRICAL_ASSEMBLIES:
        return 'electrical_installation'
    if row['code'] in {'F95835710','F95835810','F95836100','F95836300','F95836400'}:
        return 'optional_operator_panel'
    return ''


def load_master(root, model):
    if model not in MODELS or model.startswith('VS080'):
        raise ValueError('Select an exact VS08 model with confirmed code semantics; VS080 aliases are not supported.')
    path = Path(root) / 'data/processed/master_bom.parquet'
    master = pd.read_parquet(path).fillna('')
    master = master[master.machine_code.eq(model)].copy()
    if master.empty:
        raise ValueError('No exact-model master is available.')
    return master


def master_digest(master):
    return hashlib.sha256(master.to_json(orient='records').encode('utf-8')).hexdigest()


def selection_plan(master, record):
    values = {x['field']: str(x['value']) for x in effective_fields(record)}
    rows = []
    for r in master[master.level.eq(1)].to_dict('records'):
        field, decision, basis = '', 'Unresolved', 'Unmapped branch: explicit order decision required.'
        link = OPTION_LINKS.get(r['code'])
        if link and link[1] in r['description'].upper():
            field = link[0]
            decision = {'Selected':'Include', 'Not selected':'Exclude'}.get(values.get(field), 'Unresolved')
            basis = 'Proposed option link; verify against the source assembly description and order.'
        elif not r['group'] and not r['code'].startswith('F'):
            decision = 'Include'
            basis = 'Proposed structural base branch (no source group); order reviewer must confirm.'
        rows.append(dict(occurrence_id=r['occurrence_id'], code=r['code'], description=r['description'],
                         group=r['group'], variant=r['variant'], field=field, suggested=decision,
                         assembly_family=assembly_family(r), decision=decision, basis=basis, note=''))
    return pd.DataFrame(rows, columns=COLUMNS)


def derive_order_bom(master, record, model, order_id, units, decisions, reviewer='', reviewed=False,
                     requirements_reviewed=False):
    """Recalculate from current inputs. Unresolved branches and quantities stay explicit."""
    issues = []
    def issue(kind, reason, occurrence=''):
        issues.append(dict(kind=kind, occurrence_id=occurrence, reason=reason))
    if model not in MODELS or model.startswith('VS080'):
        raise ValueError('Unsupported exact model.')
    if master.empty or set(master.machine_code) != {model}:
        raise ValueError('The master must contain only the exact selected model.')
    if not str(order_id).strip():
        issue('BLOCKING', 'An explicit production order / draft reference is required.')
    if isinstance(units, bool) or not isinstance(units, int) or units < 1:
        issue('BLOCKING', 'Order quantity must be a positive integer.')
    if not reviewed or not str(reviewer).strip():
        issue('BLOCKING', 'A named reviewer must confirm the configuration and every branch decision.')
    if not record.get('sha256'):
        issue('BLOCKING', 'The source checklist fingerprint is required.')
    context = checklist_configuration(record)
    effective = effective_fields(record)
    if len({x['field'] for x in effective}) != len(effective):
        issue('BLOCKING', 'Duplicate checklist field identities must be resolved before derivation.')
    base = validate_configuration(model, context['doors'], context['steam'], context['side'])
    for reason in base['issues']:
        issue('BLOCKING', reason)
    if context['model'] != model:
        issue('BLOCKING', 'Checklist model does not match the exact selected master model.')
    roots = master[master.level.eq(0)]
    if len(roots) != 1 or roots.iloc[0].code != model:
        issue('BLOCKING', 'Exactly one matching machine root is required.')
    structural = validate_tree(master)
    for row in structural.to_dict('records'):
        issue('BLOCKING', row['error'], row['occurrence_id'])
    plan = selection_plan(master, record)
    choices = decisions.to_dict('records') if isinstance(decisions, pd.DataFrame) else decisions
    if not isinstance(choices, list):
        raise ValueError('Branch decisions must be a list or table.')
    expected = set(plan.occurrence_id)
    ids = [str(x.get('occurrence_id','')) for x in choices]
    if len(ids) != len(set(ids)) or set(ids) != expected:
        issue('BLOCKING', 'Branch decisions must identify each exact top-level occurrence once, without foreign positions.')
    by_id = {str(x.get('occurrence_id','')):x for x in choices}
    values = {x['field']: str(x['value']) for x in effective_fields(record)}
    for index, row in plan.iterrows():
        choice = by_id.get(row.occurrence_id, {})
        decision = choice.get('decision', 'Unresolved')
        note = str(choice.get('note', '')).strip()
        if decision not in DECISIONS:
            issue('BLOCKING', 'Invalid branch decision.', row.occurrence_id)
            decision = 'Unresolved'
        plan.loc[index, ['decision', 'note']] = [decision, note]
        if decision == 'Unresolved':
            issue('OPEN_SELECTION', 'Branch has no resolved inclusion condition.', row.occurrence_id)
        elif (row.suggested == 'Unresolved' or decision != row.suggested) and not note:
            issue('OPEN_EVIDENCE', 'Manual / changed branch decision requires an order-specific technical note.', row.occurrence_id)
        if row.field and values.get(row.field) in ('Selected','Not selected'):
            wanted = 'Include' if values[row.field] == 'Selected' else 'Exclude'
            if decision != wanted:
                issue('OPTION_CONFLICT', f'{row.field}={values[row.field]} differs from branch decision {decision}.', row.occurrence_id)
    if not requirements_reviewed:
        issue('OPEN_REQUIREMENTS', 'Review all PDF pages, electrical supply, revision, connections and unmapped options; three base fields are not a complete configuration.')
    mapped = set(plan.loc[plan.field.ne(''), 'field'])
    from .ocl_semantics import OPTIONS
    option_fields = {x[0] for x in OPTIONS}
    for key, value in values.items():
        if value == 'Selected' and (key in option_fields or key.startswith('catalogue_')) and key not in mapped:
            issue('UNMAPPED_OPTION', 'Selected checklist option has no positional mapping: ' + key)
    for family in ('vessel', 'electrical_installation'):
        selected_count = len(plan[plan.assembly_family.eq(family) & plan.decision.eq('Include')])
        if selected_count != 1:
            issue('ASSEMBLY_CONSTRAINT', f'Exactly one {family.replace("_", " ")} branch must be selected; found {selected_count}.')
    generators = plan[plan.assembly_family.eq('steam_generator') & plan.decision.eq('Include')]
    if model[-2] != 'V' and generators.empty:
        issue('ASSEMBLY_CONSTRAINT', 'An internal steam generator is required for this steam mode; resolve the applicable generator assembly or assemblies.')
    if model[-2] == 'V' and not generators.empty:
        issue('ASSEMBLY_CONSTRAINT', 'Direct-steam-only mode cannot include an internal steam generator.')
    panels = plan[plan.assembly_family.eq('optional_operator_panel') & plan.decision.eq('Include')]
    if len(panels) > 1:
        issue('ASSEMBLY_CONSTRAINT', 'Multiple optional operator-panel alternatives selected; resolve the display configuration.')
    if values.get('back_paneling') == 'Selected' and model[-3] == 'P':
        issue('OPTION_CONFLICT', 'The checklist back-panel option is defined for single-door models, not a double-door model.')
    selected = dict(zip(plan.occurrence_id, plan.decision))
    blocked = any(x['kind']=='BLOCKING' for x in issues)
    rows, audit, included, totals, branch_ids = [], [], set(), {}, {}
    if not blocked:
        for r in master.to_dict('records'):
            oid, parent = r['occurrence_id'], r['parent_occurrence_id']
            if r['level'] == 0:
                include, branch, reason = True, '', 'Explicit machine root; quantity normalized to one machine.'
            elif r['level'] == 1:
                branch = oid
                include = selected.get(oid) == 'Include'
                reason = 'Order branch decision: ' + selected.get(oid, 'Unresolved')
            else:
                branch = branch_ids.get(parent, '')
                include = parent in included
                reason = 'Inherited from selected parent.' if include else 'Ancestor branch excluded or unresolved.'
            branch_ids[oid] = branch
            audit.append(dict(occurrence_id=oid, branch_occurrence_id=branch, code=r['code'],
                              included=include, reason=reason))
            if not include:
                continue
            included.add(oid)
            raw_qty = r['qty']
            try:
                local = 1.0 if r['level']==0 else float(raw_qty)
                if not math.isfinite(local) or local <= 0:
                    raise ValueError()
                per_machine = local if r['level']==0 else local * totals.get(parent, float('nan'))
                if not math.isfinite(per_machine) or not math.isfinite(per_machine * units):
                    raise ValueError()
                totals[oid] = per_machine
                qty_status = 'CALCULATED_FROM_SOURCE_LOCAL_QTY'
            except (TypeError, ValueError, OverflowError):
                local, per_machine = raw_qty, None
                qty_status = 'UNRESOLVED_SIGNED_OR_INVALID_QUANTITY'
                issue('QUANTITY', 'Signed, invalid or inherited unresolved quantity; not netted into physical consumption.', oid)
            rows.append(dict(order_id=str(order_id).strip(), machine_code=model,
                occurrence_id=oid, parent_occurrence_id=parent, branch_occurrence_id=branch,
                level=r['level'], code=r['code'], description=r['description'],
                source_local_qty=raw_qty, local_qty=local, qty_per_machine=per_machine,
                order_units=units, qty_for_order=per_machine * units if per_machine is not None else None,
                uom=r['uom'], quantity_status=qty_status, source_row=r['source_row'],
                status='ENGINEERING_DRAFT'))
            if not str(r['uom']).strip():
                issue('QUANTITY', 'Missing source unit of measure.', oid)
    digest_payload = dict(master_sha256=master_digest(master), rule_revision=RULE_REVISION,
        checklist_sha256=record.get('sha256',''), checklist_id=record.get('id',''),
        review_snapshot_sha256=hashlib.sha256(json.dumps(dict(fields=record.get('fields',[]),
            manual_review=record.get('manual_review',[]), extraction_version=record.get('extraction_version')),
            sort_keys=True,ensure_ascii=False).encode()).hexdigest(),
        values=values, order_id=str(order_id).strip(), units=units,
        reviewer=str(reviewer).strip(), reviewed=bool(reviewed), requirements_reviewed=bool(requirements_reviewed),
        decisions=plan.to_dict('records'))
    digest = hashlib.sha256(json.dumps(digest_payload,sort_keys=True,ensure_ascii=False).encode()).hexdigest()
    status = 'BLOCKED' if blocked else 'INCOMPLETE_DRAFT' if issues else 'ENGINEERING_DRAFT'
    summary = dict(order_id=str(order_id).strip(), machine_code=model, order_units=units,
        status=status, positions=len(rows), unresolved_checks=len(issues), reviewer=str(reviewer).strip(),
        configuration_sha256=digest, master_sha256=digest_payload['master_sha256'], rule_revision=RULE_REVISION,
        scope='Derived from master occurrences and reviewed order decisions. No supplied order BOM copied. Not a production release.')
    original = {x['field']:x for x in record.get('fields',[])}
    manual = {x['field']:x for x in record.get('manual_review',[])}
    review_audit = pd.DataFrame([dict(field=x['field'], original_value=original.get(x['field'],{}).get('value',''),
        effective_value=x['value'], review_basis=x['review_basis'],
        confirmed=bool(manual.get(x['field'],{}).get('confirmed')),
        review_note=manual.get(x['field'],{}).get('note','')) for x in effective])
    return dict(summary=pd.DataFrame([summary]), order_bom=pd.DataFrame(rows),
        selection_audit=plan, position_audit=pd.DataFrame(audit),
        open_checks=pd.DataFrame(issues, columns=['kind','occurrence_id','reason']),
        configuration=pd.DataFrame([dict(field=k,value=v) for k,v in sorted(values.items())]),
        checklist_review=review_audit,
        provenance=pd.DataFrame([dict(checklist_file=record.get('filename',''), checklist_sha256=record.get('sha256',''),
            review_snapshot_sha256=digest_payload['review_snapshot_sha256'],
            master_source='data/processed/master_bom.parquet', quantity_basis='Source local quantities multiplied along parent chain; per-machine and per-order quantities kept separate.',
            modelling_basis='Source-description option links and no-group base branches are modelling proposals; named reviewer confirms only this order.')]))


def export_order_bom(tables):
    output = BytesIO()
    with pd.ExcelWriter(output, engine='openpyxl') as writer:
        for name, table in tables.items():
            table.to_excel(writer, sheet_name=name[:31], index=False)
            sheet = writer.sheets[name[:31]]
            sheet.freeze_panes = 'A2'
            sheet.auto_filter.ref = sheet.dimensions
            for column in sheet.columns:
                sheet.column_dimensions[column[0].column_letter].width = 26
            for cells in sheet:
                for cell in cells:
                    if isinstance(cell.value,str):
                        cell.data_type = 's'
    return output.getvalue()
