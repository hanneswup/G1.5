"""Future rule schema; rule derivation is intentionally outside Run 1."""
RULE_COLUMNS = ['rule_id','type','condition','target_occurrence_id','target_code','new_code',
                'qty','support','precision','last_seen_odp','recency_weight','confidence','source']

def derive_rules(*args, **kwargs):
    raise NotImplementedError('Phase 5 requires the Run 1 review; no rules have been derived.')
