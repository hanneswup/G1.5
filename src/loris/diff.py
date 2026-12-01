"""Code-level baseline/history difference with occurrence-level provenance intact."""
import pandas as pd
from .decode import split_revision

def compare_codes(odp,master,history):
    grouped={code:group for code,group in master.groupby('code',sort=False)}
    installed=set(history.code)
    rows=[]
    for code in sorted(set(grouped)|installed):
        group=grouped.get(code)
        klass='BOTH' if group is not None and code in installed else 'MASTER_ONLY' if group is not None else 'HISTORY_ONLY'
        base,revision=split_revision(code)
        rows.append(dict(odp=str(odp),code=code,**{'class':klass},
            occurrence_ids=';'.join(group.occurrence_id) if group is not None else '',
            parent_codes=';'.join(group.declared_parent_code) if group is not None else '',
            is_phantom=bool(group.is_phantom.any()) if group is not None else False,
            phantom_mixed=bool(group.is_phantom.nunique()>1) if group is not None else False,
            code_base=base,revision=revision,
            occurrence_count=len(group) if group is not None else 0))
    return pd.DataFrame(rows,columns=['odp','code','class','occurrence_ids','parent_codes','is_phantom',
                                    'phantom_mixed','code_base','revision','occurrence_count'])

def revision_differences(odp,master,history):
    m=master[master.code.str.startswith('H')][['code','code_base','revision']].drop_duplicates()
    h=history[history.code.str.startswith('H')][['code','code_base','revision']].drop_duplicates()
    # Only unmatched exact codes. A shared base signals a candidate revision mismatch, not equivalence.
    m=m[~m.code.isin(set(h.code))]
    h=h[~h.code.isin(set(master.code))]
    pairs=m.merge(h,on='code_base',suffixes=('_master','_history'))
    pairs.insert(0,'odp',str(odp))
    pairs['status']='candidate_revision_difference_REVIEW'
    return pairs
