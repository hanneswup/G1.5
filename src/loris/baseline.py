"""Group/variant filtering uses explicit source-backed selections only."""
import pandas as pd

def filter_baseline(master, selections=None):
    """Return structural subset and audit. Unresolved selection is a full-master upper bound."""
    selections=selections or {}
    excluded=set()
    audit=[]
    for r in master.itertuples():
        reason='retained_unfiltered_no_group_selection'
        remove=r.parent_occurrence_id in excluded
        if remove:
            reason='ancestor_excluded'
        elif r.group and r.group in selections and r.group_match_status=='exact_parent_child_position':
            if r.variant and r.variant!=selections[r.group]:
                remove=True
                reason='explicit_group_variant_mismatch'
            else:
                reason='explicit_group_variant_match'
        if remove:
            excluded.add(r.occurrence_id)
        audit.append(dict(occurrence_id=r.occurrence_id,include=not remove,reason=reason))
    return master[~master.occurrence_id.isin(excluded)].copy(),pd.DataFrame(audit)
