from io import BytesIO
from pathlib import Path

import pandas as pd
import pytest
from openpyxl import load_workbook

from loris.prototype import load_standard, build_draft, export_draft

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / '00_INPUT Documents/Standard BOM/BOM example without Optional.xlsx'


def test_standard_preserves_occurrences_and_quantities():
    standard = load_standard(SOURCE)
    assert len(standard) == 869
    assert standard.occurrence_id.is_unique
    assert standard.code.duplicated().any()
    assert standard.iloc[0].code == 'VS08PED'
    assert not standard[standard.hierarchy_status.eq('parent_mismatch')].empty
    for row in standard[(standard.level > 0) & standard.hierarchy_status.eq('consistent')].itertuples():
        parent = standard[standard.occurrence_id.eq(row.parent_occurrence_id)].iloc[0]
        assert parent.code == row.father
        assert parent.level == row.level - 1


def test_draft_keeps_history_outside_base_and_flags_ambiguity():
    standard = load_standard(SOURCE)
    record = dict(model='VS 8/2', fields=[
        dict(field='unit_model', value='VS 8/2'),
        dict(field='steam_feeding', value='E'), dict(field='technical_area', value='Right')])
    history = pd.DataFrame([dict(odp='1', machine_code='VS08PED', code='EXTRA')])
    master = pd.DataFrame([dict(machine_code='VS08PED', code='EXTRA')]*2)
    tables = build_draft(standard, record, history, master, '1')
    assert 'EXTRA' not in set(tables['draft'].code)
    assert tables['summary'].iloc[0].compatibility == 'match'
    extra = tables['historical_evidence'].query("code == 'EXTRA'").iloc[0]
    assert extra.assignment == 'ambiguous'
    record['fields'][1]['value'] = 'Unknown'
    assert build_draft(standard, record)['summary'].iloc[0].compatibility == 'review_required'
    with pytest.raises(ValueError, match='exact standard'):
        build_draft(standard, record, history, master, '2')
    workbook = load_workbook(BytesIO(export_draft(tables, SOURCE)))
    assert workbook['draft'].max_row == 870
    assert 'source' in workbook.sheetnames
