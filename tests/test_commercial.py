from pathlib import Path
import copy

import pytest

from loris.commercial import normalize_model, reference_bundle, commercial_assessment
from loris.upload import review_upload
from loris.ocl_semantics import widget_state

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture(scope='module')
def originals(tmp_path_factory):
    storage = tmp_path_factory.mktemp('semantic_pdfs')
    results = []
    for name in ['21001397_21-000508_21004536.pdf', '24000598_24-000217_24001309.pdf']:
        path = next((ROOT / '00_INPUT Documents' / 'OCL').rglob(name))
        results.append(review_upload(path.read_bytes(), path.name, storage))
    return results


def test_labelled_options_radio_values_and_false_states_on_two_models(originals):
    old, newer = originals
    fields = {f['field']: f for f in old['fields']}
    assert fields['autostart']['value'] == 'Selected'
    assert fields['autostart']['form_name'] == 'Check Box45'
    assert fields['acoustic_signal']['value'] == 'Selected'
    assert fields['side_paneling']['value'] == 'Selected'
    assert fields['ups']['value'] == 'Not selected'
    assert fields['validation']['value'] == 'Not selected'
    assert fields['consumables']['value'] == 'Unknown'
    assert fields['steam_feeding']['value'] == 'E'
    assert fields['technical_area']['value'] == 'Right'
    assert fields['ir_sensor']['field'] != fields['autostart']['field']
    fields = {f['field']: f for f in newer['fields']}
    assert fields['autostart']['value'] == 'Not selected'
    assert fields['steam_feeding']['value'] == 'V'
    assert fields['electrical_connection_position']['value'] == 'From the top'
    assert fields['altitude']['value'] == 'Above 2000 m'
    assert newer['source_standard_configuration']
    assert sum(f.get('semantic_key') == 'shipping_disassembly' for f in newer['fields']) == 2


def test_model_specific_catalogue_codes_and_engineering_gaps(originals):
    old, newer = originals
    old_result = commercial_assessment(old)
    codes = {r['field']: r['commercial_code'] for r in old_result['suggestions']}
    assert codes['unit_model'] == 'HVDA0005'
    assert codes['autostart'] == 'HVDA1096'
    assert codes['acoustic_signal'] == 'HVDA1097'
    assert codes['steam_feeding'] == 'HVDA0111'
    assert '2021' in old_result['version_warning']
    assert len(old_result['catalogue_standard_configuration']) == 1
    assert old_result['catalogue_standard_configuration'][0]['family'] == 'VS 8'
    for row in old_result['bom_gaps']:
        assert row['technical_component'] == '' and row['quantity'] == ''
    new_codes = {r['field']: r['commercial_code'] for r in commercial_assessment(newer)['suggestions']}
    assert new_codes['acoustic_signal'] == 'HVDA1137'
    assert 'autostart' not in new_codes
    assert 'steam_feeding' not in new_codes  # V is not inferred as a priced option


def simple_record(model='VS 6/1', steam='E/I'):
    return dict(model=model, fields=[dict(field='unit_model', value=model),
                                    dict(field='steam_feeding', value=steam)], manual_review=[])


def test_scope_conflict_and_no_model_fallback():
    result = commercial_assessment(simple_record())
    heating = [r for r in result['suggestions'] if r['field'] == 'steam_feeding']
    assert len(heating) == 1
    assert heating[0]['commercial_code'] == 'HVDA0109'
    assert heating[0]['reference_status'] == 'SOURCE CONFLICT'
    assert not commercial_assessment(simple_record('VS 6/1 G2'))['suggestions']
    assert not commercial_assessment(simple_record('VS 3/1', 'Unknown'))['suggestions']


def test_confirmed_override_recomputes_codes_without_altering_raw_data(originals):
    record = copy.deepcopy(originals[0])
    record['manual_review'] = [dict(field='autostart', value='Not selected', confirmed=True)]
    assert 'autostart' not in {r['field'] for r in commercial_assessment(record)['suggestions']}
    assert next(f for f in record['fields'] if f['field'] == 'autostart')['value'] == 'Selected'
    record['manual_review'][0]['confirmed'] = False
    assert 'autostart' in {r['field'] for r in commercial_assessment(record)['suggestions']}


def test_widget_state_requires_consistent_explicit_evidence():
    assert widget_state(dict(state='', raw_value='', appearances=[])) == 'Unknown'
    assert widget_state(dict(state='/Off', raw_value='', appearances=['/Off', '/Yes'])) == 'Not selected'
    assert widget_state(dict(state='/Yes', raw_value='/Off', appearances=['/Off', '/Yes'])) == 'Unknown'
    assert widget_state(dict(state='/Yes', raw_value='/Yes', appearances=['/Off', '/Yes'])) == 'Selected'


def test_registered_reference_counts_and_horizontal_material_gaps():
    bundle = reference_bundle()
    assert len(bundle['standards']) == 8
    horizontal = [r for r in bundle['sales'] if r['commercial_code'].startswith('HVEA')]
    assert len(horizontal) == 97
    assert all(not r['sap_material_or_value'] for r in horizontal)
    assert {'HVDA0109', 'HVDA0113', 'HVDA0114'} <= {r['commercial_code'] for r in bundle['issues']}
    assert normalize_model('VS 12/2 H') == 'VS 12 H/2'


def test_blank_catalogue_is_not_an_order_selection(tmp_path):
    source = ROOT / '00_INPUT Documents/Commercial references/2026-10-20/Pricelist VS 1.5.pdf'
    result = review_upload(source.read_bytes(), source.name, tmp_path)
    assert not result['fields']
    assert not result['commercial_assessment']['suggestions']
    assert result['model'] == ''
