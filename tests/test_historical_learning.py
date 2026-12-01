import pandas as pd
from loris.historical_learning import analyze


def inputs():
    orders = pd.DataFrame([dict(odp=o, machine_code='M', usable='True', ocl_file=o+'.pdf') for o in ['1', '2']])
    ocl = pd.DataFrame([dict(odp='1', unit_model='Model', eco2='Yes', steam_feeding='E'),
                        dict(odp='2', unit_model='Model', eco2='No', steam_feeding='E')])
    history = pd.DataFrame([dict(odp='1', machine_code='M', code='A', qty='2'),
                            dict(odp='2', machine_code='M', code='B', qty='1')])
    return orders, ocl, history


def test_single_field_comparison_creates_traceable_candidates_without_approval():
    result = analyze(*inputs())
    assert len(result['linked_orders']) == 2
    assert result['comparison_pairs'].iloc[0].comparison == 'SINGLE_OBSERVED_DIFFERENCE'
    assert set(result['material_candidates'].code) == {'A', 'B'}
    assert set(result['review_questions'].approval) == {'CANDIDATE'}
    assert len(result['review_batches']) == 1
    assert result['summary'].iloc[0].approved_rules_created == 0


def test_unknown_radio_states_are_not_treated_as_option_values():
    orders, ocl, history = inputs()
    ocl.loc[0, 'eco2'] = '/Scelta1'
    result = analyze(orders, ocl, history)
    assert result['review_questions'].empty
    assert result['comparison_pairs'].iloc[0].unresolved_fields == 'eco2'
    assert set(result['material_candidates'].evidence_status) == {'UNEXPLAINED_BOM_DIFFERENCE'}


def test_multiple_changes_do_not_produce_option_associations():
    orders, ocl, history = inputs()
    ocl.loc[0, 'steam_feeding'] = 'V'
    result = analyze(orders, ocl, history)
    assert result['comparison_pairs'].iloc[0].comparison == 'MULTIPLE_CONFIGURATION_DIFFERENCES'
    assert result['material_candidates'].empty


def test_ambiguous_links_and_wrong_machine_are_excluded():
    orders, ocl, history = inputs()
    history.loc[0, 'machine_code'] = 'OTHER'
    ocl = pd.concat([ocl, ocl[ocl.odp.eq('2')]])
    result = analyze(orders, ocl, history)
    assert result['linked_orders'].empty
    assert len(result['excluded_orders']) == 2


def test_repeated_material_quantities_are_never_summed_or_invented():
    orders, ocl, history = inputs()
    history = pd.concat([history, history[history.odp.eq('1')]])
    result = analyze(orders, ocl, history)
    a = result['material_candidates'].query("code == 'A'").iloc[0]
    assert a.qty_a == ''
    assert a.quantity_status == 'ambiguous_repeated_material'


def test_contrary_orders_are_reported():
    orders, ocl, history = inputs()
    orders = pd.concat([orders, pd.DataFrame([dict(odp='3', machine_code='M', usable='True', ocl_file='3.pdf')])])
    ocl = pd.concat([ocl, pd.DataFrame([dict(odp='3', unit_model='Model', eco2='Yes', steam_feeding='E')])])
    history = pd.concat([history, pd.DataFrame([dict(odp='3', machine_code='M', code='B', qty='1')])])
    result = analyze(orders, ocl, history)
    q = result['review_questions'].query("code == 'A'").iloc[0]
    assert q.contrary_orders == '3'
    assert q.evidence_status == 'CONTRADICTORY'
