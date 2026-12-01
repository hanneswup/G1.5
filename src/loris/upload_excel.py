"""Macro-free Excel review sheets for uploaded checklists."""
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.worksheet.table import Table, TableStyleInfo
from openpyxl.utils import get_column_letter


def add_upload_sheets(workbook, reviews):
    definitions = [
        ('New OCL', ['Upload ID', 'PDF file', 'Pages', 'Template', 'Model', 'Status', 'SHA256'],
         [[r['id'], r['filename'], r['pages'], r['ocl_format'], r['model'], r['status'], r['sha256']] for r in reviews]),
        ('New OCL Fields', ['Upload ID', 'PDF file', 'Field', 'Extracted value', 'Raw value', 'Method', 'Form field'],
         [[r['id'], r['filename'], f['field'], f['value'], f['raw_value'], f['source_method'], f['form_name']] for r in reviews for f in r['fields']]),
        ('New OCL Notes', ['Upload ID', 'PDF file', 'Review note'],
         [[r['id'], r['filename'], note] for r in reviews for note in r['warnings']]),
    ]
    for index, (name, headers, rows) in enumerate(definitions):
        if name in workbook:
            del workbook[name]
        ws = workbook.create_sheet(name)
        ws.sheet_view.showGridLines = False
        ws['A1'] = name
        ws['A1'].font = Font(size=22, bold=True, color='142C3D')
        ws['A2'] = 'Review required. Uploaded values do not configure a BOM or change historical orders.'
        ws['A3'] = 'Open local PDF upload (start python serve_mockup.py first)'
        ws['A3'].hyperlink = 'http://127.0.0.1:8765/'
        ws['A3'].style = 'Hyperlink'
        ws['A4'] = 'Import into this workbook: python import_ocl_excel.py (close Excel before importing).'
        for col, header in enumerate(headers, 1):
            cell = ws.cell(6, col, header)
            cell.font = Font(bold=True, color='FFFFFF')
            cell.fill = PatternFill('solid', fgColor='147E73')
            ws.column_dimensions[get_column_letter(col)].width = 30 if col < 3 else 44
        for row in rows:
            ws.append(row)
        for row in ws.iter_rows(min_row=7):
            for cell in row:
                if isinstance(cell.value, (list, dict)):
                    cell.value = str(cell.value)
                if isinstance(cell.value, str):
                    cell.data_type = 's'
                    cell.number_format = '@'
                cell.alignment = Alignment(wrap_text=True, vertical='top')
        if rows:
            table = Table(displayName=f'UploadedOCL{index}', ref=f'A6:{get_column_letter(len(headers))}{6 + len(rows)}')
            table.tableStyleInfo = TableStyleInfo(name='TableStyleMedium2', showRowStripes=True)
            ws.add_table(table)
        ws.freeze_panes = 'C7'
    if 'START' in workbook:
        ws = workbook['START']
        ws['D13'] = 'New Order Checklist / PDF upload'
        ws['D13'].hyperlink = "#'New OCL'!A1"
        ws['D13'].style = 'Hyperlink'
