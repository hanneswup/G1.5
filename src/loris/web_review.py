"""Review and export helpers shared by the Streamlit interface and tests."""
from io import BytesIO
import json

import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

from .ocl import NAMED_FIELDS
from .upload_excel import add_upload_sheets
from .commercial import commercial_assessment


def review_rows(record):
    rows = [dict(field=f['field'], extracted=str(f['value']), value=str(f['value']),
                 confirmed=False, note='', label=f.get('label', f['field'].replace('_', ' ').title()),
                 category=f.get('category', 'Unclassified'), page=str(f.get('page') or '')) for f in record['fields']]
    present = {r['field'] for r in rows}
    from .ocl_semantics import LABELS, category, OPTIONS, RADIOS
    editable_fields = list(dict.fromkeys(list(NAMED_FIELDS.values()) + [r[0] for r in OPTIONS] + [r[0] for r in RADIOS.values()]))
    rows.extend(dict(field=f, extracted='', value='', confirmed=False, note='',
                     label=LABELS.get(f, f.replace('_', ' ').title()), category=category(f), page='')
                for f in editable_fields if f not in present)
    priority = {'Base unit': 0, 'Technical specification': 1, 'Product feature': 2,
                'Order specification': 3, 'Raw / administrative': 4}
    return sorted(rows, key=lambda row: priority.get(row['category'], 5))


def save_review(record, edited, storage):
    expected = review_rows(record)
    rows = edited.to_dict('records') if isinstance(edited, pd.DataFrame) else edited
    if len(rows) != len(expected) or any(r['field'] != e['field'] for r, e in zip(rows, expected)):
        raise ValueError('The field structure was changed. Please reopen the checklist.')
    cleaned = []
    for row, source in zip(rows, expected):
        value = '' if pd.isna(row['value']) else str(row['value']).strip()
        note = '' if pd.isna(row['note']) else str(row['note']).strip()
        confirmed = bool(row['confirmed'])
        if confirmed and not value:
            raise ValueError(f"Enter a value for {source['field']} or remove its confirmation.")
        if confirmed and (value.casefold() == 'unknown' or value.startswith('/')):
            raise ValueError(f"Select a meaningful value for {source['label']} before confirming it.")
        from .ocl_semantics import OPTIONS
        option = source['field'] in {r[0] for r in OPTIONS} or source['field'].startswith('shipping_disassembly_')
        if option and confirmed and value not in ('Selected', 'Not selected'):
            raise ValueError(f"Use Selected or Not selected for {source['label']}.")
        cleaned.append(dict(field=source['field'], extracted=source['extracted'],
                            value=value, confirmed=confirmed, note=note,
                            label=source['label'], category=source['category'], page=source['page']))
    result = dict(record, manual_review=cleaned, status='manual_review_saved')
    result['commercial_assessment'] = commercial_assessment(result)
    path = storage / record['id'] / 'manual_review.json'
    temporary = path.with_suffix('.tmp')
    temporary.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
    temporary.replace(path)
    return result


def excel_review(record):
    workbook = Workbook()
    add_upload_sheets(workbook, [record])
    del workbook['Sheet']
    ws = workbook.create_sheet('Manual Review')
    ws.append(['Field', 'Extracted value', 'Reviewed value', 'Confirmed', 'Note', 'Description', 'Category', 'PDF page'])
    for row in record.get('manual_review', []):
        ws.append([row['field'], row['extracted'], row['value'], row['confirmed'], row['note'],
                   row.get('label', ''), row.get('category', ''), row.get('page', '')])
    for cells in ws:
        for cell in cells:
            if isinstance(cell.value, str):
                cell.data_type = 's'
                cell.number_format = '@'
    ws.freeze_panes = 'C2'
    ws.auto_filter.ref = ws.dimensions
    for column in 'ABCDE':
        ws.column_dimensions[column].width = 35
    # Browser upload links do not belong in a self-contained export.
    workbook['New OCL']['A3'] = 'Original extraction and manual review are recorded separately.'
    workbook['New OCL']['A3'].hyperlink = None
    workbook['New OCL']['A4'] = 'Confirmation applies only to individual reviewed fields; no BOM configuration.'
    assessment = commercial_assessment(record)
    exports = [('Commercial References', assessment['suggestions']), ('Engineering BOM Gaps', assessment['bom_gaps']),
               ('Mapping Gaps', assessment['gaps']),
               ('Source Conflicts', [r for r in assessment['source_conflicts'] if isinstance(r, dict)]),
               ('Standard Configuration', [dict(source='Uploaded PDF, page 1', text=assessment['source_standard_configuration'])]
                + assessment['catalogue_standard_configuration'])]
    for name, records in exports:
        sheet = workbook.create_sheet(name)
        if records:
            columns = list(dict.fromkeys(k for row in records for k in row))
            sheet.append(columns)
            for row in records:
                sheet.append([row.get(key, '') for key in columns])
        else:
            sheet.append(['No source-backed entries available'])
        for cells in sheet:
            for cell in cells:
                if isinstance(cell.value, str):
                    cell.data_type = 's'
        sheet.freeze_panes = 'A2'
        sheet.auto_filter.ref = sheet.dimensions
        for cell in sheet[1]:
            cell.font = Font(bold=True, color='FFFFFF')
            cell.fill = PatternFill('solid', fgColor='147E73')
        for col in range(1, sheet.max_column + 1):
            sheet.column_dimensions[get_column_letter(col)].width = min(65, max(22, max(len(str(sheet.cell(row, col).value or ''))
                                                                                       for row in range(1, sheet.max_row + 1)) + 2))
        for cells in sheet.iter_rows(min_row=2):
            for cell in cells:
                cell.alignment = Alignment(wrap_text=True, vertical='top')
    notes = workbook.create_sheet('Read Me')
    notes.append(['Reference catalogue', assessment['version_warning']])
    notes.append(['Engineering BOM', assessment['bom_status']])
    notes.append(['Model', assessment['model']])
    notes.append(['Door configuration', assessment['door_configuration']])
    notes.append(['Capacity (STU)', assessment['capacity_stu']])
    notes.column_dimensions['A'].width = 28
    notes.column_dimensions['B'].width = 100
    stream = BytesIO()
    workbook.save(stream)
    workbook.close()
    return stream.getvalue()
