"""Create a macro-free review workbook from the existing Run 1 snapshot."""
from collections import Counter
from pathlib import Path
import json
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from loris.upload_excel import add_upload_sheets
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.worksheet.table import Table, TableStyleInfo
from openpyxl.workbook.properties import CalcProperties
from openpyxl.workbook.defined_name import DefinedName
from openpyxl.utils import get_column_letter

ROOT = Path(__file__).resolve().parent
data = json.loads((ROOT / 'data.js').read_text(encoding='utf-8')[len('window.REVIEW_DATA='):-1])
wb = Workbook()
start = wb.active
start.title = 'START'
orders = wb.create_sheet('Orders')
ocl = wb.create_sheet('OCL')
missing = wb.create_sheet('Unmatched')
NAVY, TEAL = '142C3D', '147E73'
fills = {s: PatternFill('solid', fgColor=c) for s, c in {
    'Code match': 'E3F4EE', 'Ambiguous': 'FFF2DB', 'Master only': 'F1F4F6',
    'No exact match': 'FFF2DB'}.items()}

def title(ws, text, subtitle, end=8):
    ws.sheet_view.showGridLines = False
    ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=end)
    ws.cell(1, 1, text).font = Font(name='Calibri', size=22, bold=True, color='FFFFFF')
    for row in ws.iter_rows(min_row=1, max_row=1, max_col=end):
        for c in row: c.fill = PatternFill('solid', fgColor=NAVY)
    ws.row_dimensions[1].height = 44
    ws.merge_cells(start_row=2, start_column=1, end_row=2, end_column=end)
    ws.cell(2, 1, subtitle).font = Font(size=11, color='657887')
    ws.row_dimensions[2].height = 28

def table(ws, headers, records, name, widths, header=5):
    for col, val in enumerate(headers, 1):
        c = ws.cell(header, col, val)
        c.font = Font(bold=True, color='FFFFFF')
        c.fill = PatternFill('solid', fgColor=TEAL)
    for row in records: ws.append(row)
    # Append starts after the header, including when the data list is empty.
    if ws.max_row > header:
        t = Table(displayName=name, ref=f'A{header}:{get_column_letter(len(headers))}{ws.max_row}')
        t.tableStyleInfo = TableStyleInfo(name='TableStyleMedium2', showRowStripes=False)
        ws.add_table(t)
    for i, width in enumerate(widths, 1): ws.column_dimensions[get_column_letter(i)].width = width
    ws.freeze_panes = f'C{header+1}'
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.page_setup.orientation = 'landscape'
    ws.page_setup.paperSize = ws.PAPERSIZE_A3
    ws.page_setup.fitToWidth = 1
    ws.page_setup.fitToHeight = 0
    ws.print_title_rows = f'1:{header}'
    for row in ws.iter_rows(min_row=header+1):
        for c in row:
            c.font = Font(name='Calibri', size=10, color='243443')
            if isinstance(c.value, str):
                c.data_type = 's'  # Source strings must never become Excel formulas.
                c.number_format = '@'
    ws.sheet_view.zoomScale = 85

title(start, 'G1.5 / Mapper', 'Excel mockup · Review historical materials within the master structure', 8)
info = [
    ('Select order', data['orders'][0]['odp']),
    ('Model', '=INDEX(\'Orders\'!B6:B55,MATCH(B4,\'Orders\'!A6:A55,0))'),
    ('Historical codes', '=INDEX(\'Orders\'!C6:C55,MATCH(B4,\'Orders\'!A6:A55,0))'),
    ('Found in master', '=INDEX(\'Orders\'!D6:D55,MATCH(B4,\'Orders\'!A6:A55,0))'),
    ('Ambiguous codes', '=INDEX(\'Orders\'!E6:E55,MATCH(B4,\'Orders\'!A6:A55,0))'),
    ('No master match', '=INDEX(\'Orders\'!F6:F55,MATCH(B4,\'Orders\'!A6:A55,0))'),
]
for r, (label, value) in enumerate(info, 4):
    start.cell(r, 1, label).font = Font(bold=True, color=NAVY)
    start.cell(r, 2, value)
    start.cell(r, 2).fill = PatternFill('solid', fgColor='E3F4EE')
    start.row_dimensions[r].height = 27
start['B4'].number_format = '@'
wb.defined_names.add(DefinedName('OrderSelection', attr_text="'Orders'!$A$6:$A$55"))
dv = DataValidation(type='list', formula1='OrderSelection')
dv.errorTitle = 'Select order'
dv.error = 'Please select an order from the list.'
dv.showErrorMessage = True
start.add_data_validation(dv)
dv.add(start['B4'])
start['A11'] = '=HYPERLINK("#\'OdP "&B4&"\'!A1","Open BOM for selected order →")'
start['A11'].font = Font(color=TEAL, bold=True, underline='single')
for r, (label, target) in enumerate([('All orders', 'Orders'), ('Filter OCL values', 'OCL'), ('Historical codes without a master match', 'Unmatched')], 13):
    start.cell(r, 1, label).hyperlink = f"#'{target}'!A1"
    start.cell(r, 1).font = Font(color=TEAL, underline='single')
notes = [
    '1. Select an order above and follow the link to open its BOM.',
    '2. Expand or collapse BOM levels using +/− on the left. Use column filters for status and material.',
    '3. Green: historical code at one master occurrence. Yellow: multiple possible occurrences.',
    '4. The master hierarchy is not a verified historical order structure.',
    '5. OCL contains extracted raw values, not confirmed selections or validated rules.',
    'Negative quantities are disregarded: no netting or removal effects are applied.',
    'Run 1 snapshot: 50 orders / 27 models. No quantity calculation; not an operational configurator.',
    'The order selector on START requires automatic formula calculation in Excel.',
    'Material descriptions and OCL source values are preserved in their original language.',
]
for r, note in enumerate(notes, 18):
    start.merge_cells(start_row=r, start_column=1, end_row=r, end_column=8)
    start.cell(r, 1, note).alignment = Alignment(wrap_text=True, vertical='center')
    start.row_dimensions[r].height = 32
start.column_dimensions['A'].width = 40
start.column_dimensions['B'].width = 24
for c in 'CDEFGH': start.column_dimensions[c].width = 12

order_rows, ocl_rows, missing_rows = [], [], []
for index, order in enumerate(data['orders'], 1):
    odp, model = order['odp'], order['machine_code']
    diffs = {r['code']: r for r in data['diff'][odp]}
    ambiguous = sum(r['class'] == 'BOTH' and int(r['occurrence_count']) > 1 for r in diffs.values())
    order_rows.append([odp, model, int(order['history_codes']), int(order['BOTH']), ambiguous, int(order['HISTORY_ONLY']), 'Open BOM'])
    ws = wb.create_sheet(f'OdP {odp}')
    title(ws, f'OdP {odp} · {model}', 'Master structure with historical code comparison · Negative quantities disregarded', 10)
    ws['A3'] = '← START'
    ws['A3'].hyperlink = "#'START'!A1"
    ws['C3'] = 'OCL →'
    ws['C3'].hyperlink = "#'OCL'!A1"
    records = []
    for node in data['models'][model]:
        d = diffs.get(node['code'])
        matched = d and d['class'] == 'BOTH'
        count = int(d['occurrence_count']) if d else 0
        state = ('Ambiguous' if count > 1 else 'Code match') if matched else 'Master only'
        records.append([int(node['level']), '  ' * min(int(node['level']), 15) + node['code'], node['description'], state, count,
                        'Yes (provisional Tp=0)' if node['is_phantom'] else '', node['occurrence_id'], node['parent_occurrence_id'], int(node['source_row']), node['code']])
    table(ws, ['Level', 'BOM structure / Material', 'Description', 'Mapping', 'Master occurrences of code', 'Phantom', 'Occurrence ID', 'Parent occurrence ID', 'Master source row', 'Material code'], records, f'BOMOrder{index}', [9, 38, 52, 22, 20, 23, 38, 38, 20, 22])
    ws.sheet_properties.outlinePr.summaryRight = False
    ws.sheet_properties.outlinePr.summaryBelow = False
    for rownum, record in enumerate(records, 6):
        ws.row_dimensions[rownum].outlineLevel = min(record[0], 7)
        for col in [2, 4]: ws.cell(rownum, col).fill = fills[record[3]]
    for r in data['ocl'][odp]: ocl_rows.append([odp, model, r['field'], r['value'], r['source_method'], r['source_file']])
    for r in diffs.values():
        if r['class'] == 'HISTORY_ONLY': missing_rows.append([odp, model, r['code'], 'No exact match', 'Parent relationship unresolved - engineering review required'])

title(orders, 'Order overview', 'Click a BOM link or filter the table by model.', 7)
table(orders, ['Order', 'Model', 'Historical codes', 'Found in master', 'Ambiguous codes', 'No master match', 'BOM'], order_rows, 'OrderList', [20, 20, 22, 23, 23, 24, 20])
for rownum, order in enumerate(data['orders'], 6):
    orders.cell(rownum, 7).hyperlink = f"#'OdP {order['odp']}'!A1"
    orders.cell(rownum, 7).font = Font(color=TEAL, underline='single')
title(ocl, 'Order Checklist · Raw values', 'Filter by order. Extracted values and field meanings require engineering review.', 6)
table(ocl, ['Order', 'Model', 'Field', 'Extracted value', 'Extraction method', 'Source file'], ocl_rows, 'OCLValues', [19, 18, 35, 65, 35, 65])
title(missing, 'Unmatched historical codes', 'No exact match in the assigned master. No artificial parent relationships are inferred.', 5)
table(missing, ['Order', 'Model', 'Material', 'Status', 'Review note'], missing_rows, 'UnmatchedCodes', [20, 20, 25, 28, 55])
wb.calculation = CalcProperties(calcId=191029, fullCalcOnLoad=True)
target = ROOT / 'G1_5_Mapper_Mockup_EN.xlsx'
reviews = [json.loads(p.read_text(encoding='utf-8')) for p in sorted((ROOT.parent / 'data' / 'uploads').glob('*/review.json'))]
add_upload_sheets(wb, reviews)
wb.save(target)

# Verify persisted workbook against the source snapshot.
check = load_workbook(target, read_only=False)
assert len(check.sheetnames) == 57
assert check['Orders'].max_row == 55
assert len(check['START'].data_validations.dataValidation) == 1
assert check['OCL'].max_row == len(ocl_rows) + 5
assert check['Unmatched'].max_row == len(missing_rows) + 5
for order in data['orders']:
    ws = check[f"OdP {order['odp']}"]
    assert ws.max_row == len(data['models'][order['machine_code']]) + 5
    counts = Counter(row[3] for row in ws.iter_rows(min_row=6, values_only=True))
    assert counts['Code match'] + counts['Ambiguous'] > 0
check.close()
print(f'Created and verified {target.name}: 50 order sheets, overview, OCL, unmatched materials and START.')
