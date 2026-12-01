import pandas as pd
import pytest
from loris.reverse import translate_bom, RULE_COLUMNS, CATALOG_COLUMNS, validate_mapping
from loris.reverse_candidates import derive_candidates, leave_one_out


def fixtures():
    master = pd.DataFrame([
        dict(machine_code='VS04NED', code='00001', occurrence_id='m/1', description='Valve'),
        dict(machine_code='VS04NED', code='00002', occurrence_id='m/2', description='Assembly')])
    rules = pd.DataFrame([['R1', 'VS04NED', '00001', '00002', '', 'DEMO-CC-1',
                           'APPROVED', 'Synthetic test mapping']], columns=RULE_COLUMNS)
    catalog = pd.DataFrame([['DEMO-CC-1', 'demo_option', 'Yes', 'APPROVED', 'Synthetic test']], columns=CATALOG_COLUMNS)
    bom = pd.DataFrame([dict(code='00001', selected='YES', qty='-1'), dict(code='00002', selected='YES', qty='1')])
    return master, rules, catalog, bom


def run(master, rules, catalog, bom, **kwargs):
    return translate_bom('VS04NED', bom, master, rules, catalog, selection_complete=True, **kwargs)


def test_complete_reverse_chain_keeps_text_and_ignores_negative_effects():
    m, r, c, b = fixtures()
    result = run(m, r, c, b)
    assert result.status == 'READY_FOR_TEST'
    assert result.commercial_codes == ['DEMO-CC-1']
    assert result.ocl[0]['value'] == 'Yes'
    assert result.coverage['quantities'] == 'DISREGARDED'


def test_conjunction_requires_all_materials_and_respects_selection():
    m, r, c, b = fixtures()
    b.loc[1, 'selected'] = 'NO'
    assert not run(m, r, c, b).commercial_codes
    assert run(m, r, c, b).rule_log[0]['status'] == 'NOT_MATCHED'


def test_candidate_never_becomes_commercial_output():
    m, r, c, b = fixtures()
    r.loc[0, ['approval', 'commercial_code']] = ['CANDIDATE', '']
    result = run(m, r, c, b)
    assert result.status == 'REVIEW'
    assert not result.commercial_codes


@pytest.mark.parametrize('kind,complete', [('FULL_SUPERBOM', True), ('ORDER_BOM', False)])
def test_unselected_superbom_or_unconfirmed_selection_is_blocked(kind, complete):
    m, r, c, b = fixtures()
    result = translate_bom('VS04NED', b, m, r, c, input_kind=kind, selection_complete=complete)
    assert result.status == 'BLOCKED'
    assert not result.commercial_codes


def test_exact_model_no_alias_and_unknown_material_review():
    m, r, c, b = fixtures()
    b.loc[len(b)] = ['unknown', 'YES', '1']
    assert run(m, r, c, b).status == 'REVIEW'
    r.loc[0, 'machine_code'] = 'VS040NED'
    assert not run(m, r, c, b).commercial_codes


def test_invalid_and_duplicate_occurrences_block_output():
    m, r, c, b = fixtures()
    b['occurrence_id'] = ['m/1', 'm/1']
    result = run(m, r, c, b)
    assert result.status == 'BLOCKED'
    assert not result.commercial_codes


def test_conflicting_codes_do_not_arbitrarily_choose_ocl_value():
    m, r, c, b = fixtures()
    r.loc[1] = ['R2', 'VS04NED', '00001', '', '', 'DEMO-CC-2', 'APPROVED', 'Synthetic test']
    c.loc[1] = ['DEMO-CC-2', 'demo_option', 'No', 'APPROVED', 'Synthetic test']
    result = run(m, r, c, b)
    assert result.status == 'BLOCKED'
    assert result.ocl[0]['status'] == 'CONFLICT'
    assert result.ocl[0]['value'] == ''


def test_missing_catalog_and_required_fields_are_visible():
    m, r, c, b = fixtures()
    result = run(m, r, c.iloc[:0], b, required_fields=['demo_option'])
    assert result.status == 'REVIEW'
    assert result.ocl[0]['status'] == 'UNRESOLVED'
    assert {i['type'] for i in result.issues} >= {'COMMERCIAL_WITHOUT_OCL_MAPPING', 'REQUIRED_OCL_FIELD_UNRESOLVED'}


def test_mapping_integrity_errors():
    m, r, c, b = fixtures()
    r.loc[0, 'evidence'] = ''
    with pytest.raises(ValueError): validate_mapping(r, c)
    r.loc[0, 'evidence'] = 'test'
    c.loc[1] = ['DEMO-CC-1', 'demo_option', 'No', 'APPROVED', 'test']
    with pytest.raises(ValueError): validate_mapping(r, c)


def test_leave_one_out_does_not_reuse_test_label_or_singleton_signature():
    m, _, _, _ = fixtures()
    samples = [dict(odp='01', machine_code='VS04NED', codes={'00001'}, labels={'packaging': 'A'}),
               dict(odp='02', machine_code='VS04NED', codes={'00001'}, labels={'packaging': 'A'}),
               dict(odp='03', machine_code='VS04NED', codes={'00002'}, labels={'packaging': 'B'})]
    candidates = derive_candidates(samples, m)
    assert set(candidates.ocl_value) == {'A'}
    result = leave_one_out(samples, m)
    assert result.status.eq('UNRESOLVED').all()
    assert result.training_orders.eq(2).all()
