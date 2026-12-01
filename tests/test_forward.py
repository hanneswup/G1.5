import pandas as pd
from loris.forward import COLUMNS, translate, mapping_digest


def fixture():
    record = dict(fields=[dict(field='unit_model', value='VS 8/2')],
                  manual_review=[dict(field='unit_model', value='VS 8/2', confirmed=True)])
    row = dict.fromkeys(COLUMNS, '')
    row.update(rule_id='R1', machine_code='VS08PED', revision='1',
               conditions='{"unit_model":"VS 8/2"}', occurrence_id='root',
               code='PART', qty='2', uom='EA', approval='APPROVED', evidence='Engineering approval 123')
    return record, pd.DataFrame([row])


def test_approved_translation_and_scope():
    record, rules = fixture()
    assert translate(record, rules, 'VS08PED', '1')['draft'].iloc[0].code == 'PART'
    assert translate(record, rules, 'OTHER', '1')['draft'].empty
    assert translate(record, rules, 'VS08PED', '2')['draft'].empty


def test_candidates_unconfirmed_and_invalid_quantity_are_excluded():
    record, rules = fixture()
    rules.loc[0, 'approval'] = 'CANDIDATE'
    assert translate(record, rules, 'VS08PED', '1')['draft'].empty
    rules.loc[0, 'approval'] = 'APPROVED'
    record['manual_review'] = []
    assert translate(record, rules, 'VS08PED', '1')['draft'].empty
    record, rules = fixture()
    rules.loc[0, 'qty'] = 'nan'
    assert translate(record, rules, 'VS08PED', '1')['draft'].empty


def test_conflicts_and_missing_parents_withhold_bom():
    record, rules = fixture()
    assert translate(record, pd.concat([rules, rules]), 'VS08PED', '1')['draft'].empty
    rules.loc[0, 'parent_occurrence_id'] = 'missing'
    assert translate(record, rules, 'VS08PED', '1')['draft'].empty


def valid_fixture():
    record, rules = fixture()
    rules.loc[0, 'code'] = 'VS08PED'
    rules.loc[0, 'qty'] = '1'
    profile = dict(machine_code='VS08PED', revision='1', approval='APPROVED',
                   approved_by='Engineering', evidence='Acceptance 123',
                   configuration={'unit_model': 'VS 8/2'}, ignored_fields=[],
                   required_occurrences=['root'], mapping_sha256=mapping_digest(rules))
    return record, rules, [profile]


def test_valid_bom_requires_approved_complete_profile():
    record, rules, profiles = valid_fixture()
    result = translate(record, rules, 'VS08PED', '1', profiles)
    assert result['summary'].iloc[0].status == 'VALID'
    assert len(result['validated_bom']) == 1
    assert translate(record, rules, 'VS08PED', '1')['validated_bom'].empty
    profiles[0]['required_occurrences'].append('missing_assembly')
    assert translate(record, rules, 'VS08PED', '1', profiles)['validated_bom'].empty


def test_changed_quantity_invalidates_approval():
    record, rules, profiles = valid_fixture()
    rules.loc[0, 'qty'] = '2'
    result = translate(record, rules, 'VS08PED', '1', profiles)
    assert result['validated_bom'].empty
    assert 'mapping_snapshot' in result['validation'].query("status == 'FAIL'")['check'].tolist()


def test_unclassified_fields_and_ambiguous_profiles_block_valid_output():
    record, rules, profiles = valid_fixture()
    record['fields'].append(dict(field='option', value='Yes'))
    assert translate(record, rules, 'VS08PED', '1', profiles)['validated_bom'].empty
    profiles[0]['ignored_fields'] = ['option']
    assert not translate(record, rules, 'VS08PED', '1', profiles)['validated_bom'].empty
    assert translate(record, rules, 'VS08PED', '1', profiles * 2)['validated_bom'].empty


def test_profile_approval_and_machine_root_are_mandatory():
    record, rules, profiles = valid_fixture()
    profiles[0]['approval'] = 'CANDIDATE'
    assert translate(record, rules, 'VS08PED', '1', profiles)['validated_bom'].empty
    profiles[0]['approval'] = 'APPROVED'
    rules.loc[0, 'code'] = 'WRONG'
    profiles[0]['mapping_sha256'] = mapping_digest(rules)
    assert translate(record, rules, 'VS08PED', '1', profiles)['validated_bom'].empty
