from pathlib import Path

from streamlit.testing.v1 import AppTest

ROOT = Path(__file__).resolve().parents[1]


def test_extracted_review_renders_and_can_be_saved(tmp_path):
    import loris.web_review as review_module
    from loris.upload import review_upload
    from unittest.mock import patch
    source = ROOT / '00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/21001397_21-000508_21004536.pdf'
    record = review_upload(source.read_bytes(), source.name, tmp_path)
    app = AppTest.from_file(str(ROOT / 'streamlit_app.py'), default_timeout=30)
    app.session_state['active_review'] = record
    app.run()
    assert not app.exception
    assert len(app.metric) == 4
    actual_save = review_module.save_review
    with patch.object(review_module, 'save_review', side_effect=lambda record, edited, storage: actual_save(record, edited, tmp_path)):
        app.button[0].click().run()
    assert not app.exception
    assert app.success
    assert (tmp_path / record['id'] / 'manual_review.json').exists()
    assert any(tab.label == 'Commercial codes' for tab in app.tabs)
    assert any(tab.label == 'Standard configuration' for tab in app.tabs)
    assert any(tab.label == 'Engineering BOM gaps' for tab in app.tabs)
    # Filtering the review editor must not delete other fields on save.
    app.selectbox[0].set_value('Product features').run()
    with patch.object(review_module, 'save_review', side_effect=lambda record, edited, storage: actual_save(record, edited, tmp_path)):
        app.button[0].click().run()
    assert not app.exception
    assert len(app.session_state['active_review']['manual_review']) >= len(record['fields'])



def test_three_page_workflow_and_no_legacy_navigation():
    app = AppTest.from_file(str(ROOT / 'streamlit_app.py'), default_timeout=40).run()
    assert not app.exception
    assert app.sidebar.radio[0].options == ['Checklist review', 'Model validation', 'BOM explorer']
    app.sidebar.radio[0].set_value('Model validation').run()
    assert not app.exception
    assert not app.success
    app.selectbox(key='vs08_logic_model').set_value('VS08NES').run()
    next(b for b in app.button if b.label == 'Open matching BOM').click().run()
    assert not app.exception
    assert app.selectbox(key='vs08_model').value == 'VS08NES'
    assert len(app.dataframe[0].value) == 636
    app.text_input(key='vs08_search').set_value('no-such-material-123').run()
    assert app.dataframe[0].value.empty
    assert app.metric[0].value == '636'


def test_uploaded_checklist_to_model_and_matching_bom(tmp_path):
    from loris.upload import review_upload
    source = ROOT / 'Input OCL/150-26_26000398_VS08NES-0003/OCL 150-26_26000398.pdf'
    record = review_upload(source.read_bytes(), source.name, tmp_path)
    app = AppTest.from_file(str(ROOT / 'streamlit_app.py'), default_timeout=40)
    app.session_state['active_review'] = record
    app.run()
    assert not app.exception
    next(b for b in app.button if b.label == 'Continue to model validation').click().run()
    assert not app.exception
    assert app.selectbox(key='vs08_logic_model').value == 'VS08NES'
    assert app.success
    next(b for b in app.button if b.label == 'Open matching BOM').click().run()
    assert not app.exception
    assert app.selectbox(key='vs08_model').value == 'VS08NES'
    assert app.selectbox(key='vs08_source_VS08NES').value == '26000398'
    assert len(app.dataframe[0].value) == 636

def test_ped_upload_direct_sidebar_navigation_replaces_previous_ned_order(tmp_path):
    from loris.upload import review_upload
    from loris.vs08_logic import checklist_configuration
    source=ROOT/'00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/21001397_21-000508_21004536.pdf'
    record=review_upload(source.read_bytes(),source.name,tmp_path)
    assert checklist_configuration(record)['model']=='VS08PED'
    app=AppTest.from_file(str(ROOT/'streamlit_app.py'),default_timeout=40)
    app.session_state['vs08_model']='VS08NED'
    app.session_state['vs08_source_VS08NED']='26001355'
    app.session_state['active_review']=record
    app.run()
    app.sidebar.radio[0].set_value('BOM explorer').run()
    assert not app.exception
    assert app.selectbox(key='order_bom_model_'+record['id']).value=='VS08PED'
    app.radio(key='bom_mode').set_value('Source BOMs').run()
    assert not app.exception
    assert app.selectbox(key='vs08_model').value=='VS08PED'
    assert app.selectbox(key='vs08_source_VS08PED').value=='Master / Super-BOM'
    frame=app.dataframe[0].value
    assert frame.machine_code.eq('VS08PED').all()
    assert not any('26001355' in str(item.value) for item in app.caption)
    app.sidebar.radio[0].set_value('Model validation').run()
    assert app.selectbox(key='vs08_logic_model').value=='VS08PED'
    next(b for b in app.button if b.label=='Derive order BOM').click().run()
    assert not app.exception
    assert app.selectbox(key='order_bom_model_'+record['id']).value=='VS08PED'


def test_uploaded_ocl_is_available_in_bom_source_and_can_generate_without_order_reference_bom(tmp_path):
    from loris.upload import review_upload
    source=ROOT/'00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/21001397_21-000508_21004536.pdf'
    record=review_upload(source.read_bytes(),source.name,tmp_path)
    app=AppTest.from_file(str(ROOT/'streamlit_app.py'),default_timeout=40)
    app.session_state['active_review']=record
    app.run()
    assert any(b.label=='Derive order BOM from this checklist' for b in app.button)
    app.sidebar.radio[0].set_value('BOM explorer').run()
    assert not app.exception
    assert app.radio(key='bom_mode').value=='Generate order BOM'
    assert app.selectbox(key='order_bom_model_'+record['id']).value=='VS08PED'
    app.radio(key='bom_mode').set_value('Source BOMs').run()
    assert 'Derive from uploaded OCL' in app.selectbox(key='vs08_source_VS08PED').options
    app.selectbox(key='vs08_source_VS08PED').set_value('Derive from uploaded OCL').run()
    assert not app.exception
    assert app.selectbox(key='order_bom_model_'+record['id']).value=='VS08PED'
    assert any(c.label=='Generate order BOM from the current decisions' for c in app.checkbox)
    assert not any(d.label=='Download BOM as Excel' for d in app.get('download_button'))
