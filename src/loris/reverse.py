"""BOM evidence -> approved commercial codes -> OCL, without guessed codes.

Rules are positive code-presence signatures (up to three codes, AND). They do not
choose a branch or claim an installation position. Quantities have no effect.
"""
from __future__ import annotations

from dataclasses import dataclass, field
import pandas as pd

RULE_COLUMNS = ['rule_id', 'machine_code', 'material_1', 'material_2', 'material_3',
                'commercial_code', 'approval', 'evidence']
CATALOG_COLUMNS = ['commercial_code', 'ocl_field', 'ocl_value', 'approval', 'evidence']


@dataclass
class ReverseResult:
    status: str
    commercial_codes: list[str] = field(default_factory=list)
    ocl: list[dict] = field(default_factory=list)
    rule_log: list[dict] = field(default_factory=list)
    issues: list[dict] = field(default_factory=list)
    coverage: dict = field(default_factory=dict)


def _records(frame, columns):
    missing = set(columns) - set(frame.columns)
    if missing:
        raise ValueError(f'Missing columns: {sorted(missing)}')
    return frame.fillna('').astype(str).to_dict('records')


def validate_mapping(rules, catalog):
    rs, cs = _records(rules, RULE_COLUMNS), _records(catalog, CATALOG_COLUMNS)
    ids = [r['rule_id'] for r in rs if any(r.values())]
    if any(not i for i in ids) or len(ids) != len(set(ids)):
        raise ValueError('Rule IDs must be populated and unique.')
    for r in rs:
        if not any(r.values()):
            continue
        if r['approval'] not in ('CANDIDATE', 'APPROVED', 'REJECTED'):
            raise ValueError(f'Invalid approval for {r["rule_id"]}')
        if not r['machine_code'] or not r['material_1']:
            raise ValueError(f'Rule requires exact model and material_1: {r["rule_id"]}')
        if r['approval'] == 'APPROVED' and (not r['commercial_code'] or not r['evidence']):
            raise ValueError(f'Approved rule requires commercial code and evidence: {r["rule_id"]}')
    approved = {}
    for c in cs:
        if not any(c.values()):
            continue
        if c['approval'] not in ('CANDIDATE', 'APPROVED', 'REJECTED'):
            raise ValueError('Invalid catalog approval')
        if c['approval'] == 'APPROVED':
            if not all(c[k] for k in ('commercial_code', 'ocl_field', 'ocl_value', 'evidence')):
                raise ValueError('Approved catalog entries require code, field, value and evidence.')
            key = (c['commercial_code'], c['ocl_field'])
            if key in approved and approved[key] != c['ocl_value']:
                raise ValueError(f'Conflicting catalog values for {key}')
            approved[key] = c['ocl_value']
    return rs, cs


def translate_bom(machine_code, bom, master, rules, catalog, *, input_kind='ORDER_BOM',
                  selection_complete=False, required_fields=()):
    """Translate a declared selection, never an unselected super-BOM.

    `bom` columns: code, selected (YES/NO). `occurrence_id` is optional. A flat
    historical code list is valid code-presence evidence, not a reconstructed BOM.
    """
    if input_kind not in ('ORDER_BOM', 'SELECTED_SUPERBOM', 'FULL_SUPERBOM'):
        raise ValueError('Unknown input kind')
    if 'code' not in bom or 'selected' not in bom:
        raise ValueError('BOM requires code and selected columns.')
    if not isinstance(machine_code, str) or not machine_code:
        raise ValueError('An exact machine code is required.')
    rs, cs = validate_mapping(rules, catalog)
    issues, logs = [], []
    records = bom.fillna('').astype(str).to_dict('records')
    records = [r for r in records if r['code']]
    if any(r['selected'] not in ('YES', 'NO') for r in records):
        raise ValueError('Each nonempty BOM row requires selected=YES or NO.')
    selected = [r for r in records if r['selected'] == 'YES']
    selected_codes = {r['code'] for r in selected}
    exact = master.loc[master.machine_code.eq(machine_code)]
    if exact.empty:
        issues.append(dict(severity='ERROR', type='UNKNOWN_MODEL', detail=machine_code))
    known = set(exact.code)
    unknown = sorted(selected_codes - known)
    for code in unknown:
        issues.append(dict(severity='REVIEW', type='NO_MASTER_MATCH', detail=code))
    # Vorkommen are only checked when supplied; do not infer any from code presence.
    occurrence_map = exact.set_index('occurrence_id').code.to_dict() if 'occurrence_id' in exact else {}
    occurrence_ids = []
    for r in selected:
        oid = r.get('occurrence_id', '')
        if oid:
            occurrence_ids.append(oid)
            if occurrence_map.get(oid) != r['code']:
                issues.append(dict(severity='ERROR', type='INVALID_OCCURRENCE', detail=oid))
    if len(occurrence_ids) != len(set(occurrence_ids)):
        issues.append(dict(severity='ERROR', type='DUPLICATE_OCCURRENCE', detail='Selected occurrence repeated'))
    if input_kind == 'FULL_SUPERBOM':
        issues.append(dict(severity='ERROR', type='UNSELECTED_SUPERBOM',
                           detail='Declare a selected order BOM or explicitly selected super-BOM.'))
    if not selection_complete:
        issues.append(dict(severity='ERROR', type='SELECTION_NOT_CONFIRMED',
                           detail='Confirm that the supplied selection is complete before translation.'))
    if not selected:
        issues.append(dict(severity='ERROR', type='EMPTY_SELECTION', detail='No selected material codes'))
    blocked = any(i['severity'] == 'ERROR' for i in issues)
    output_codes = set()
    evidence_by_code = {}
    eligible = 0
    for r in rs:
        if not r['rule_id']:
            continue
        required = {r[k] for k in ('material_1', 'material_2', 'material_3') if r[k]}
        matched = required <= (selected_codes & known)
        status = 'MODEL_MISMATCH'
        if r['machine_code'] == machine_code:
            if r['approval'] == 'APPROVED':
                eligible += 1
            if r['approval'] != 'APPROVED':
                status = 'NOT_APPROVED'
            elif not required <= known:
                status = 'INVALID_SIGNATURE'
                issues.append(dict(severity='ERROR', type=status, detail=r['rule_id']))
            elif blocked:
                status = 'INPUT_BLOCKED'
            elif not matched:
                status = 'NOT_MATCHED'
            else:
                status = 'MATCHED'
                output_codes.add(r['commercial_code'])
                evidence_by_code.setdefault(r['commercial_code'], []).append(r['rule_id'])
        logs.append(dict(rule_id=r['rule_id'], machine_code=r['machine_code'],
                         commercial_code=r['commercial_code'], status=status,
                         required_codes=';'.join(sorted(required)), evidence=r['evidence']))
    values = {}
    for code in sorted(output_codes):
        entries = [c for c in cs if c['commercial_code'] == code and c['approval'] == 'APPROVED']
        if not entries:
            issues.append(dict(severity='REVIEW', type='COMMERCIAL_WITHOUT_OCL_MAPPING', detail=code))
        for c in entries:
            values.setdefault(c['ocl_field'], {}).setdefault(c['ocl_value'], set()).add(code)
    ocl = []
    for field_name, choices in sorted(values.items()):
        if len(choices) > 1:
            issues.append(dict(severity='ERROR', type='OCL_CONFLICT', detail=field_name))
            ocl.append(dict(field=field_name, value='', status='CONFLICT',
                            commercial_codes=';'.join(sorted(set().union(*choices.values())))))
        else:
            value, codes = next(iter(choices.items()))
            ocl.append(dict(field=field_name, value=value, status='DERIVED', commercial_codes=';'.join(sorted(codes))))
    for field_name in sorted(set(required_fields) - set(values)):
        ocl.append(dict(field=field_name, value='', status='UNRESOLVED', commercial_codes=''))
        issues.append(dict(severity='REVIEW', type='REQUIRED_OCL_FIELD_UNRESOLVED', detail=field_name))
    if eligible == 0:
        issues.append(dict(severity='REVIEW', type='NO_APPROVED_MODEL_RULES', detail=machine_code))
    elif not output_codes and not blocked:
        issues.append(dict(severity='REVIEW', type='NO_COMMERCIAL_MATCH', detail=machine_code))
    status = 'BLOCKED' if any(i['severity'] == 'ERROR' for i in issues) else 'REVIEW' if issues else 'READY_FOR_TEST'
    return ReverseResult(status, sorted(output_codes), ocl, logs, issues,
                         dict(selected_codes=len(selected_codes), master_matches=len(selected_codes & known),
                              unmatched_codes=len(unknown), approved_model_rules=eligible,
                              matched_rules=sum(r['status'] == 'MATCHED' for r in logs),
                              quantities='DISREGARDED', input_kind=input_kind))
