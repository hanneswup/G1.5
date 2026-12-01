from io import BytesIO
from openpyxl import Workbook, load_workbook
from loris.upload_excel import add_upload_sheets


def test_upload_excel_roundtrip_keeps_sources_literal_and_existing_sheets():
    workbook = Workbook()
    workbook.active.title = 'START'
    workbook['START']['B4'] = 'original order'
    review = dict(id='test', filename='=evil.pdf', pages=1, ocl_format='new',
                  model='VS 4/1', status='review_required', sha256='hash',
                  warnings=['Manual review'], fields=[dict(field='unit_model',
                  value='=1+1', raw_value='=1+1', source_method='raw', form_name='Unit model')])
    add_upload_sheets(workbook, [review])
    add_upload_sheets(workbook, [review])
    stream = BytesIO()
    workbook.save(stream)
    stream.seek(0)
    result = load_workbook(stream)
    assert result['START']['B4'].value == 'original order'
    assert result['New OCL']['B7'].data_type == 's'
    assert result['New OCL Fields']['D7'].data_type == 's'
    assert result['New OCL Fields']['D7'].value == '=1+1'
    assert len(result['New OCL'].tables) == 1
    result.close()
