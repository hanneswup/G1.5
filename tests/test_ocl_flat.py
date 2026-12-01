from pathlib import Path
from loris.ocl_flat import read_flat_checklist, mark_state
from loris.upload import review_upload

SOURCE = Path(__file__).parent / 'fixtures/VS_8_Order_Check_List_minimal.pdf'


def test_real_flat_rev04_preserves_unknown_model_and_heating_conflict(tmp_path):
    record = review_upload(SOURCE.read_bytes(), SOURCE.name, tmp_path)
    assert record['ocl_format'] == 'flat_rev04'
    fields = {f['field']: f for f in record['fields']}
    assert fields['unit_model']['value'] == 'Unknown'
    assert fields['steam_feeding']['value'] == 'E/V'
    assert fields['technical_area']['value'] == 'Right'
    assert fields['destination_country']['value'] == 'Germany'
    assert fields['catalogue_HVDA0111']['value'] == 'Unknown'
    assert any('blank template' in warning for warning in record['warnings'])
    assert record['template_reference']['filename'].startswith('VS 8 -')
    assert not any('CONFLICT' in warning for warning in record['warnings'])
    assert all(f.get('page') for f in record['fields'])


def test_no_vector_mark_does_not_imply_selected():
    class Page:
        lines = []
        curves = []
        chars = []
        images = []
    assert mark_state(Page(), (0,0,15,15)) == 'Not selected'
    page = Page()
    page.images = [dict(x0=3,x1=12,top=3,bottom=12)]
    assert mark_state(page, (0,0,15,15)) == 'Unknown'


def test_blank_templates_are_registered_and_not_customer_choices():
    from loris.ocl_templates import inventory
    entries=inventory()
    assert len(entries)==10
    assert sum(row['support'].startswith('Rev.04') for row in entries)==6
    for row in entries:
        if row['support'].startswith('Rev.04'):
            fields, warnings=read_flat_checklist(row['path'])
            assert not any(f['value']=='Selected' for f in fields)
            assert next(f['value'] for f in fields if f['field']=='unit_model')=='Unknown'
