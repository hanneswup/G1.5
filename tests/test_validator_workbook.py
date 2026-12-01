from openpyxl import load_workbook
import pandas as pd
import run_validator as runner
from loris.validator_workbook import build_validator


def test_editable_workbook_roundtrip_and_conflict(tmp_path, monkeypatch):
    monkeypatch.setattr(runner, 'ROOT', tmp_path)
    master, rules, catalog, bom, fields = runner.demo_data()
    target = tmp_path / 'DEMO_ONLY_test.xlsx'
    build_validator(target, master, bom, 'DEMO-MODEL', rules, catalog, fields,
                    pd.DataFrame(columns=['note']), pd.DataFrame(columns=['note']), demo=True)
    result = runner.from_workbook(target)
    assert result.status == 'READY_FOR_TEST'
    assert result.commercial_codes == ['DEMO-CC-PACK', 'DEMO-CC-STEAM']
    workbook = load_workbook(target)
    assert workbook['BOM_INPUT']['A8'].value == '00001'
    assert workbook['BOM_INPUT']['A8'].data_type == 's'
    assert workbook['START']['B8'].data_type == 'f'
    assert workbook['START'].data_validations.count == 3
    workbook['OCL_RESULT']['G8'] = 'Intentionally incorrect expected value'
    workbook.save(target)
    result = runner.from_workbook(target)
    assert result.status == 'BLOCKED'
    assert any(r['type'] == 'EXPECTED_OCL_MISMATCH' for r in result.issues)
    workbook['OCL_RESULT']['G8'] = None
    workbook['BOM_INPUT']['B10'] = 'NO'
    workbook.save(target)
    result = runner.from_workbook(target)
    assert result.status == 'REVIEW'
    assert result.commercial_codes == ['DEMO-CC-STEAM']
    workbook['START']['B5'] = 'FULL_SUPERBOM'
    workbook.save(target)
    result = runner.from_workbook(target)
    assert result.status == 'BLOCKED'
    assert result.commercial_codes == []
    workbook.close()
