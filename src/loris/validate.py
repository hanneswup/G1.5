"""Structural validation independent of filtering and code identity."""
import pandas as pd

def validate_tree(frame):
    errors = []
    seen = {}
    last_seq = {}
    for r in frame.itertuples(index=False):
        key = (r.machine_code, r.occurrence_id)
        if key in seen:
            errors.append((r.occurrence_id, 'duplicate_occurrence_id'))
        if not isinstance(r.code, str):
            errors.append((r.occurrence_id, 'code_not_text'))
        if r.machine_code in last_seq and r.seq <= last_seq[r.machine_code]:
            errors.append((r.occurrence_id, 'order_not_preserved'))
        last_seq[r.machine_code] = r.seq
        if r.level == 0:
            if r.parent_occurrence_id:
                errors.append((r.occurrence_id, 'root_with_parent'))
        else:
            parent = seen.get((r.machine_code, r.parent_occurrence_id))
            if parent is None:
                errors.append((r.occurrence_id, 'orphan_or_parent_below_child'))
            else:
                if parent.level != r.level - 1:
                    errors.append((r.occurrence_id, 'level_gap'))
                if parent.code != r.declared_parent_code:
                    errors.append((r.occurrence_id, 'declared_parent_mismatch'))
        seen[key] = r
    return pd.DataFrame(errors, columns=['occurrence_id', 'error'])
