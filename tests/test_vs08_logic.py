from pathlib import Path
import pytest
from loris.vs08_logic import MODELS, variant_rule, validate_configuration, profiles
ROOT = Path(__file__).resolve().parents[1]

@pytest.mark.parametrize('model', MODELS)
def test_each_model_consistent_and_wrong_configuration_detected(model):
    rule = variant_rule(model)
    valid = validate_configuration(model, rule['doors'], rule['steam'], rule['side'])
    assert bool(valid['issues']) == rule['alias_unconfirmed']
    wrong = validate_configuration(model, 3-rule['doors'], rule['steam'], rule['side'])
    assert any('Number of doors' in x for x in wrong['issues'])
    assert validate_configuration(model, rule['doors'], '?', rule['side'])['issues']
    assert validate_configuration(model, rule['doors'], rule['steam'], '?')['issues']


def test_upload_evidence_exact_models_and_order_conflict():
    data = profiles(ROOT)
    assert len(data) == 20
    assert data['VS080PED']['master_positions'] == 0
    assert data['VS080PED']['history_orders'] == 4
    assert data['VS08PED']['master_positions'] == 1219
    assert data['VS08NED']['master_positions'] == 501
    assert not data['VS08NED']['root_present']
    assert data['VS08NES']['root_present']
    order = next(o for o in data['VS08PED']['orders'] if o['order'] == '24001205')
    assert 'Number of doors' in order['issues'][0]
    with pytest.raises(ValueError):
        variant_rule('VS08NCD')


def test_logic_page_interactive_validation():
    from streamlit.testing.v1 import AppTest
    app = AppTest.from_file(str(ROOT / 'streamlit_app.py'), default_timeout=40).run()
    app.sidebar.radio[0].set_value('Model validation').run()
    assert not app.exception
    app.selectbox(key='vs08_logic_model').set_value('VS08PED').run()
    assert not app.exception
    assert not app.success
    assert any('Missing values' in item.value for item in app.warning)
    app.selectbox(key='logic_doors_manual_VS08PED').set_value(2)
    app.selectbox(key='logic_steam_manual_VS08PED').set_value('E')
    app.selectbox(key='logic_side_manual_VS08PED').set_value('Right').run()
    assert app.success
    app.selectbox(key='logic_doors_manual_VS08PED').set_value(1).run()
    assert any('Number of doors' in item.value for item in app.error)
    app.selectbox(key='vs08_logic_model').set_value('VS080PED').run()
    assert any('alias' in item.value for item in app.warning)

def test_checklist_configuration_requires_complete_values_and_uses_confirmed_edits():
    from loris.vs08_logic import checklist_configuration
    record = {'fields': [{'field':'unit_model','value':'VS 8/1'},
                         {'field':'steam_feeding','value':'E'},
                         {'field':'technical_area','value':'Left'}]}
    assert checklist_configuration(record)['model'] == 'VS08NES'
    record['manual_review'] = [{'field':'technical_area','value':'Right','confirmed':False}]
    assert checklist_configuration(record)['model'] == 'VS08NES'
    record['manual_review'][0]['confirmed'] = True
    assert checklist_configuration(record)['model'] == 'VS08NED'
    record['manual_review'][0]['value'] = 'Unknown'
    assert checklist_configuration(record)['model'] is None
    record = {'fields': [{'field':'unit_model','value':'VS 6/1'}]}
    assert checklist_configuration(record)['doors'] is None
    assert checklist_configuration(record)['model'] is None

def test_new_checklist_resets_all_model_views_without_overriding_deliberate_browsing():
    from loris.vs08_logic import sync_checklist_model
    state={'vs08_model':'VS08NED','vs08_logic_model':'VS08NED','vs08_source_VS08NED':'26001355'}
    record={'id':'ped-test','sha256':'a'*64,'fields':[{'field':'unit_model','value':'VS 8/2'},
            {'field':'steam_feeding','value':'E'},{'field':'technical_area','value':'Right'}]}
    sync_checklist_model(state,record)
    assert state['vs08_model']=='VS08PED'
    assert state['vs08_logic_model']=='VS08PED'
    assert state['order_bom_model_ped-test']=='VS08PED'
    assert state['vs08_source_VS08PED']=='Master / Super-BOM'
    state['vs08_model']='VS08NES'
    sync_checklist_model(state,record)
    assert state['vs08_model']=='VS08NES'
    record['manual_review']=[{'field':'technical_area','value':'Left','confirmed':True}]
    sync_checklist_model(state,record)
    assert state['vs08_model']=='VS08PES'


def test_unresolved_new_checklist_clears_previous_model_instead_of_using_ned():
    from loris.vs08_logic import sync_checklist_model
    state={'vs08_model':'VS08NED'}
    sync_checklist_model(state,{'id':'unknown','fields':[]})
    assert state['vs08_model'] is None
    assert state['vs08_logic_model'] is None
