"""Descriptive BOM->OCL candidates with exact-model leave-one-order-out checks.

These are suggestions for review, never official commercial mappings or approval.
"""
from __future__ import annotations
from collections import defaultdict
import hashlib
import pandas as pd

OPTION_FIELDS = ('packaging', 'steam_feeding', 'technical_area', 'generator_purge',
                 'prion_cycle', 'transport_method', 'eco2', 'jacket_316l',
                 'polishing', 'ncg_sensor', 'validation', 'iq_oq_fat', 'visual_level')
COLUMNS = ['candidate_id', 'machine_code', 'material_1', 'material_description',
           'ocl_field', 'ocl_value', 'support', 'observed_orders', 'precision',
           'baseline_share', 'support_odps', 'commercial_code', 'approval']


def observations(orders, history, ocl, master):
    """Drop missing, raw radio states and conflicting target labels; keep provenance."""
    known = {m: set(g.code) for m, g in master.groupby('machine_code')}
    eligible = set(orders.odp)
    codes = {o: set(g.code) for o, g in history[history.odp.isin(eligible)].groupby('odp')}
    labels = defaultdict(set)
    for r in ocl.fillna('').itertuples():
        if r.odp in eligible and r.field in OPTION_FIELDS and r.value and not r.value.startswith('/'):
            labels[(r.odp, r.field)].add(r.value)
    result = []
    for order in orders.itertuples():
        result.append(dict(odp=order.odp, machine_code=order.machine_code,
                           codes=codes.get(order.odp, set()) & known.get(order.machine_code, set()),
                           labels={f: next(iter(v)) for (o, f), v in labels.items() if o == order.odp and len(v) == 1}))
    return result


def derive_candidates(samples, master, min_support=2):
    descriptions = master.drop_duplicates('code').set_index('code').description.to_dict()
    rows = []
    for model in sorted({r['machine_code'] for r in samples}):
        group = [r for r in samples if r['machine_code'] == model]
        for field in OPTION_FIELDS:
            observed = [r for r in group if field in r['labels']]
            values = sorted({r['labels'][field] for r in observed})
            if len(observed) < 3 or len(values) < 2:
                continue
            by_code = defaultdict(list)
            for r in observed:
                for code in r['codes']:
                    by_code[code].append(r)
            for value in values:
                baseline = sum(r['labels'][field] == value for r in observed) / len(observed)
                signatures = []
                for code, matching in by_code.items():
                    support = sum(r['labels'][field] == value for r in matching)
                    precision = support / len(matching)
                    if support >= min_support and precision >= .9 and precision > baseline:
                        signatures.append((code, matching, support, precision))
                signatures.sort(key=lambda x: (-x[3], -x[2], x[0]))
                # At most three alternative signatures per field/value to keep review manageable.
                for code, matching, support, precision in signatures[:3]:
                    key = f'{model}|{field}|{value}|{code}'
                    rows.append(dict(candidate_id='C-' + hashlib.sha256(key.encode()).hexdigest()[:12],
                                     machine_code=model, material_1=code,
                                     material_description=descriptions.get(code, ''),
                                     ocl_field=field, ocl_value=value, support=support,
                                     observed_orders=len(observed), precision=round(precision, 4),
                                     baseline_share=round(baseline, 4),
                                     support_odps=';'.join(sorted(r['odp'] for r in matching if r['labels'][field] == value)),
                                     commercial_code='', approval='CANDIDATE'))
    return pd.DataFrame(rows, columns=COLUMNS)


def leave_one_out(samples, master):
    results = []
    for held in samples:
        train = [r for r in samples if r['odp'] != held['odp']]
        candidates = derive_candidates(train, master)
        candidates = candidates[candidates.machine_code.eq(held['machine_code'])]
        for field, expected in sorted(held['labels'].items()):
            matching = candidates[candidates.ocl_field.eq(field) & candidates.material_1.isin(held['codes'])]
            predictions = sorted(set(matching.ocl_value))
            predicted = predictions[0] if len(predictions) == 1 else ''
            status = 'CONFLICT' if len(predictions) > 1 else 'UNRESOLVED' if not predictions else 'MATCH' if predicted == expected else 'MISMATCH'
            results.append(dict(odp=held['odp'], machine_code=held['machine_code'], field=field,
                                expected_raw_ocl=expected, predicted_candidate=predicted, status=status,
                                training_orders=len(train), rule_ids=';'.join(matching.candidate_id)))
    return pd.DataFrame(results, columns=['odp', 'machine_code', 'field', 'expected_raw_ocl',
                                         'predicted_candidate', 'status', 'training_orders', 'rule_ids'])
