"""Complete source-position views; never substitute a super-BOM for an order BOM."""
from io import BytesIO
import json
from pathlib import Path

import pandas as pd


def vs08_catalog(root):
    root = Path(root)
    master = pd.read_parquet(root / 'data/processed/master_bom.parquet')
    models = sorted(m for m in master.machine_code.unique()
                    if m.startswith('VS08') and not m.startswith('VS080'))
    path = root / 'data/processed/input_ocl/bom_occurrences.csv'
    supplied = pd.read_csv(path, dtype=str, keep_default_na=False) if path.exists() else pd.DataFrame(
        columns=['machine_code', 'odp', 'execution_variant'])
    orders = supplied[supplied.machine_code.isin(models)][
        ['machine_code', 'odp', 'execution_variant']].drop_duplicates()
    return dict(models=models, orders=orders.to_dict('records'))


def vs08_bom(root, model, order=None):
    root = Path(root)
    if model not in vs08_catalog(root)['models']:
        raise ValueError('Unknown exact VS08 model.')
    if order:
        source = root / 'data/processed/input_ocl/bom_occurrences.csv'
        if not source.exists():
            raise ValueError('No supplied order BOM is available.')
        frame = pd.read_csv(source, dtype=str, keep_default_na=False)
        frame = frame[frame.machine_code.eq(model) & frame.odp.eq(str(order))].copy()
        if frame.empty:
            raise ValueError('No supplied BOM is available for this order and exact model.')
        kind = 'SUPPLIED_ORDER_BOM'
        note = ('All supplied order positions, unchanged. Engineering completeness, '
                'hierarchy and quantity basis are unconfirmed. Not derived from the OCL.')
    else:
        source = root / 'data/processed/master_bom.parquet'
        frame = pd.read_parquet(source)
        frame = frame[frame.machine_code.eq(model)].copy()
        kind = 'SUPER_BOM'
        note = ('Full master source scope including alternatives. '
                'This is not a configured order BOM. Approved derivation rules are missing for new configurations.')
    metadata = dict(machine_code=model, odp=str(order or ''), kind=kind,
                    status='UNCONFIRMED' if order else 'UNCONFIGURED',
                    positions=len(frame), source=source.relative_to(root).as_posix(), note=note)
    return metadata, frame


def bom_json(metadata, frame):
    return dict(summary=metadata, positions=json.loads(frame.to_json(orient='records')))


def bom_excel(metadata, frame):
    output = BytesIO()
    with pd.ExcelWriter(output, engine='openpyxl') as writer:
        pd.DataFrame([metadata]).to_excel(writer, sheet_name='Read_me', index=False)
        frame.to_excel(writer, sheet_name='BOM', index=False)
        for sheet in writer.book:
            sheet.freeze_panes = 'A2'
            sheet.auto_filter.ref = sheet.dimensions
            for column in sheet.columns:
                sheet.column_dimensions[column[0].column_letter].width = 24
            for row in sheet:
                for cell in row:
                    if isinstance(cell.value, str):
                        cell.data_type = 's'
    return output.getvalue()
