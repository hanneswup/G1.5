import json
from io import BytesIO

import pandas as pd
import pytest
from openpyxl import load_workbook

from loris.web_review import review_rows, save_review, excel_review


def record():
    return dict(id='test', filename='test.pdf', pages=1, model='VS 4/1',
                sha256='hash', ocl_format='new', warnings=[], status='review_required',
                fields=[dict(field='unit_model', value='VS 4/1', raw_value='VS 4/1',
                             source_method='form', form_name='Unit model')])


def test_manual_review_preserves_raw_values_and_exports(tmp_path):
    source = record()
    (tmp_path / source['id']).mkdir()
    rows = review_rows(source)
    rows[0].update(value='=1+1', confirmed=True, note='checked')
    result = save_review(source, pd.DataFrame(rows), tmp_path)
    assert result['fields'][0]['value'] == 'VS 4/1'
    assert result['manual_review'][0]['value'] == '=1+1'
    assert json.loads((tmp_path / 'test/manual_review.json').read_text(encoding='utf-8')) == result
    workbook = load_workbook(BytesIO(excel_review(result)))
    assert workbook['Manual Review']['C2'].value == '=1+1'
    assert workbook['Manual Review']['C2'].data_type == 's'
    assert workbook['Manual Review']['D2'].value is True
    assert {'Commercial References', 'Engineering BOM Gaps', 'Source Conflicts', 'Standard Configuration', 'Read Me'} <= set(workbook.sheetnames)
    workbook.close()


def test_blank_confirmation_and_modified_fields_are_rejected(tmp_path):
    rows = review_rows(record())
    rows[0].update(value='', confirmed=True)
    with pytest.raises(ValueError, match='Enter a value'):
        save_review(record(), rows, tmp_path)
    rows[0]['field'] = 'tampered'
    with pytest.raises(ValueError, match='field structure'):
        save_review(record(), rows, tmp_path)


def test_unknown_and_raw_export_states_cannot_be_confirmed(tmp_path):
    rows = review_rows(record())
    for value in ['Unknown', '/Scelta1']:
        rows[0].update(value=value, confirmed=True)
        with pytest.raises(ValueError, match='meaningful value'):
            save_review(record(), rows, tmp_path)
