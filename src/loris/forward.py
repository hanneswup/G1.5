"""Translate reviewed OCL fields using explicitly approved occurrence mappings."""
import json
import math
import hashlib
import pandas as pd
from .commercial import effective_fields

COLUMNS = ['rule_id', 'machine_code', 'revision', 'conditions', 'occurrence_id',
           'parent_occurrence_id', 'code', 'description', 'qty', 'uom', 'approval', 'evidence']


def mapping_digest(rules):
    """Bind completeness approval to the exact mapping content, independent of row order."""
    rows = rules[COLUMNS].fillna('').astype(str).to_dict('records')
    payload = json.dumps(sorted(rows, key=lambda r: json.dumps(r, sort_keys=True)),
                         sort_keys=True, ensure_ascii=False, separators=(',', ':'))
    return hashlib.sha256(payload.encode('utf-8')).hexdigest()


def translate(record, rules, machine, revision, profiles=None):
    fields = {r['field']: str(r['value']).strip() for r in effective_fields(record)}
    confirmed = {r['field'] for r in record.get('manual_review', []) if r.get('confirmed')}
    draft, issues, covered = [], [], set()
    def gap(rule, reason):
        issues.append(dict(rule_id=rule, reason=reason))
    if not set(COLUMNS).issubset(rules.columns):
        raise ValueError('Mapping CSV requires columns: ' + ', '.join(COLUMNS))
    rules = rules.fillna('').astype(str)
    selected = rules[rules.machine_code.eq(machine) & rules.revision.eq(revision)]
    if selected.rule_id.duplicated().any():
        gap('', 'Rule IDs must be unique within model and revision')
    for row in selected.to_dict('records'):
        key = row['rule_id']
        if row['approval'] != 'APPROVED':
            gap(key, 'Mapping is not approved')
            continue
        try:
            conditions = json.loads(row['conditions'])
            if not isinstance(conditions, dict) or not conditions:
                raise ValueError()
            if not all(isinstance(k, str) and isinstance(v, str) for k, v in conditions.items()):
                raise ValueError()
        except (ValueError, TypeError):
            gap(key, 'Invalid or empty conditions JSON')
            continue
        if any(k not in fields or k not in confirmed for k in conditions):
            gap(key, 'Condition fields require manual confirmation')
            continue
        if any(fields[k] != v for k, v in conditions.items()):
            continue
        try:
            qty = float(row['qty'])
            if not math.isfinite(qty) or qty <= 0:
                raise ValueError()
            if any(not str(row[k]).strip() for k in ['rule_id', 'occurrence_id', 'code', 'uom', 'evidence']):
                raise ValueError()
        except (ValueError, TypeError):
            gap(key, 'Missing provenance, occurrence, material, unit or valid quantity')
            continue
        covered.update(conditions)
        draft.append(dict(row, qty=qty))
    frame = pd.DataFrame(draft, columns=COLUMNS)
    if frame.occurrence_id.duplicated().any():
        gap('', 'Conflicting occurrence mappings; BOM withheld')
        frame = frame.iloc[0:0]
    ids = set(frame.occurrence_id)
    parents = dict(zip(frame.occurrence_id, frame.parent_occurrence_id))
    for occurrence in ids:
        seen, current = set(), occurrence
        while current:
            if current in seen or current not in ids:
                gap('', 'Missing parent or cyclic hierarchy; BOM withheld')
                frame = frame.iloc[0:0]
                break
            seen.add(current)
            current = parents[current]
    for key in fields:
        if key not in covered:
            gap('', 'No confirmed matching mapping for field: ' + key)
    if frame.empty:
        gap('', 'No usable approved mappings for this configuration')
    digest = mapping_digest(selected)
    validation = []
    if profiles is not None:
        if not isinstance(profiles, list):
            raise ValueError('Validation profiles must be a JSON list')
        matches = []
        for profile in profiles:
            if not isinstance(profile, dict):
                raise ValueError('Each validation profile must be an object')
            conditions = profile.get('configuration', {})
            if (profile.get('machine_code') == machine and profile.get('revision') == revision
                    and isinstance(conditions, dict) and conditions
                    and all(fields.get(k) == v for k, v in conditions.items())):
                matches.append(profile)
        if len(matches) != 1:
            gap('', 'Exactly one approved completeness profile must match the OCL configuration')
        else:
            profile = matches[0]
            def check(name, passed):
                validation.append(dict(check=name, status='PASS' if passed else 'FAIL'))
                if not passed:
                    gap('', 'Validation failed: ' + name)
            configuration = profile['configuration']
            ignored = profile.get('ignored_fields', [])
            if not isinstance(ignored, list) or not all(isinstance(k, str) for k in ignored):
                raise ValueError('ignored_fields must be a list of field names')
            # The approved profile explicitly classifies every input field.
            covered = set(configuration) | set(ignored)
            # Field coverage gaps are superseded only by this explicit classification.
            issues[:] = [i for i in issues if not i['reason'].startswith('No confirmed matching mapping for field: ')
                         or i['reason'].split(': ', 1)[1] not in covered]
            check('profile_approval', profile.get('approval') == 'APPROVED'
                  and bool(str(profile.get('approved_by', '')).strip())
                  and bool(str(profile.get('evidence', '')).strip()))
            check('mapping_snapshot', profile.get('mapping_sha256') == digest)
            check('confirmed_configuration', set(configuration) <= confirmed
                  and all(isinstance(v, str) and bool(v.strip()) for v in configuration.values()))
            check('all_input_fields_classified', set(fields) <= covered
                  and not (set(configuration) & set(ignored)))
            expected = profile.get('required_occurrences', [])
            check('complete_occurrence_selection', isinstance(expected, list) and bool(expected)
                  and all(isinstance(v, str) and bool(v.strip()) for v in expected)
                  and len(expected) == len(set(expected)) and set(expected) == set(frame.occurrence_id))
            roots = frame[frame.parent_occurrence_id.eq('')]
            check('single_machine_root', len(roots) == 1 and roots.iloc[0].code == machine
                  and float(roots.iloc[0].qty) == 1)
            check('unique_rule_ids', not selected.rule_id.duplicated().any())
    else:
        gap('', 'Approved completeness profile required for a valid BOM')
    valid = not issues
    return dict(summary=pd.DataFrame([dict(machine_code=machine, revision=revision,
                status='VALID' if valid else 'INCOMPLETE', positions=len(frame), mapping_sha256=digest)]),
                draft=frame, validated_bom=frame.copy() if valid else frame.iloc[0:0].copy(),
                validation=pd.DataFrame(validation, columns=['check', 'status']),
                open_mappings=pd.DataFrame(issues, columns=['rule_id', 'reason']))
