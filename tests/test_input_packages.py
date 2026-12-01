from io import BytesIO
from openpyxl import Workbook
import pandas as pd
import pytest

from loris.input_packages import read_order_bom, load_learning_inputs


def workbook_bytes():
    workbook = Workbook()
    sheet = workbook.active
    sheet.title = 'DB'
    sheet.append(['Scheda ', '150/26', 'OdP', 26000398, 'Codice Articolo', 'VS08NES', 'Modello', '0003'])
    sheet.append([])
    sheet.append(['Livello', 'Codice articolo', 'Descrizione', 'U.M.', 'Quantita', 'Tipo Parte'])
    sheet.append(['1', 'ASSY', 'Assembly', 'NR', 1, '2'])
    sheet.append(['.2', '000123', 'Part', 'NR', 2, '4'])
    sheet.append(['', 'RAW', 'Missing level', 'KG', 3, '3'])
    sheet.append(['..3', 'NEG', 'Correction', 'NR', -1, '4'])
    output = BytesIO()
    workbook.save(output)
    output.seek(0)
    return output


def test_order_bom_preserves_source_identity_units_quantities_and_unknown_levels():
    odp, machine, variant, rows = read_order_bom(workbook_bytes())
    assert (odp, machine, variant) == ('26000398', 'VS08NES', '0003')
    assert rows.iloc[1].code == '000123'
    assert rows.iloc[1].parent_occurrence_id == rows.iloc[0].occurrence_id
    assert rows.iloc[2].hierarchy_status == 'missing_level'
    assert rows.iloc[2].uom == 'KG'
    assert rows.iloc[3].qty == -1
    assert rows.iloc[3].hierarchy_status == 'missing_parent'
    assert rows.iloc[3].quantity_status == 'non_positive_or_invalid'
    assert rows.occurrence_id.is_unique
    assert set(rows.approval) == {'UNCONFIRMED'}


def test_delivery_enriches_existing_unusable_order_without_double_counting(monkeypatch):
    old_orders = pd.DataFrame([dict(odp='1', machine_code='M', usable='False', ocl_file='old.pdf')])
    new_orders = pd.DataFrame([dict(odp='1', machine_code='M', usable='True', ocl_file='new.pdf')])
    old_ocl = pd.DataFrame([dict(odp='1', unit_model='')])
    new_ocl = pd.DataFrame([dict(odp='1', unit_model='VS 8/1')])
    old_history = pd.DataFrame([dict(odp='1', machine_code='M', code='OLD', qty=1)])
    new_history = pd.DataFrame([dict(odp='1', machine_code='M', code='NEW', qty=2)])
    def read(path, **kwargs):
        extra = 'input_ocl' in str(path)
        if path.name == 'orders.csv':
            return (new_orders if extra else old_orders).copy()
        if path.name == 'ocl_wide.csv':
            return (new_ocl if extra else old_ocl).copy()
        return new_history.copy()
    monkeypatch.setattr(pd, 'read_csv', read)
    monkeypatch.setattr(pd, 'read_parquet', lambda path: old_history.copy())
    from pathlib import Path
    monkeypatch.setattr(Path, 'exists', lambda path: True)
    orders, ocl, history = load_learning_inputs(Path('example'))
    assert len(orders) == 1
    assert orders.iloc[0].previous_ocl_file == 'old.pdf'
    assert orders.iloc[0].previous_history_rows == '1'
    assert list(history.code) == ['NEW']
    new_orders.loc[0, 'machine_code'] = 'OTHER'
    with pytest.raises(ValueError, match='Conflicting machine'):
        load_learning_inputs(Path('example'))
