"""Editable, formula-driven reverse validator. No VBA, no fabricated commercial IDs."""
from pathlib import Path
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.formatting.rule import FormulaRule
from openpyxl.workbook.defined_name import DefinedName
from openpyxl.workbook.properties import CalcProperties
from openpyxl.utils import get_column_letter
from .reverse import RULE_COLUMNS, CATALOG_COLUMNS

BLUE, TEAL = '142C3D', '147E73'


def build_validator(path, master, bom, machine_code, rules, catalog, fields,
                    candidates, backtest, *, demo=False, source_order=''):
    wb = Workbook()
    wb.remove(wb.active)
    names = ['START', 'BOM_INPUT', 'RULES', 'CATALOG', 'COMMERCIAL_RESULT', 'OCL_RESULT',
             'VALIDATION', 'CANDIDATES', 'BACKTEST', 'MASTER_CODES']
    for name in names:
        wb.create_sheet(name)
    def heading(name, subtitle, headers=None, widths=None):
        ws = wb[name]
        ws.sheet_view.showGridLines = False
        ws.merge_cells('A1:H1')
        ws['A1'] = ('DEMO ONLY / ' if demo else 'G1.5 / ') + name.replace('_', ' ')
        ws['A1'].font = Font(size=21, bold=True, color='FFFFFF')
        for cell in ws[1]: cell.fill = PatternFill('solid', fgColor=BLUE)
        ws.row_dimensions[1].height = 40
        ws.merge_cells('A2:L2')
        ws['A2'] = subtitle
        ws['A2'].font = Font(size=11, color='657887')
        ws.row_dimensions[2].height = 28
        ws.freeze_panes = 'C8'
        ws.sheet_view.zoomScale = 85
        if headers:
            for col, text in enumerate(headers, 1):
                cell = ws.cell(7, col, text)
                cell.fill = PatternFill('solid', fgColor=TEAL)
                cell.font = Font(bold=True, color='FFFFFF')
        for col, width in enumerate(widths or [24]*12, 1):
            ws.column_dimensions[get_column_letter(col)].width = width
        return ws
    def literal(ws, row, values):
        for col, value in enumerate(values, 1):
            cell = ws.cell(row, col, value)
            if isinstance(value, str):
                cell.data_type = 's'
                cell.number_format = '@'
    def drop(ws, cells, source):
        dv = DataValidation(type='list', formula1=source)
        dv.showErrorMessage = True
        dv.error = 'Select a value from the list.'
        ws.add_data_validation(dv)
        dv.add(cells)

    start = heading('START', 'BOM selection → commercial codes → derived Order Checklist', widths=[40, 28, 20, 20, 20, 20, 20, 20])
    start['A4'], start['B4'] = 'Exact machine model', machine_code
    start['A5'], start['B5'] = 'Input kind', 'ORDER_BOM'
    start['A6'], start['B6'] = 'Selection complete / confirmed', 'YES'
    start['A8'], start['B8'] = 'Overall status', '=VALIDATION!B12'
    start['A9'], start['B9'] = 'Commercial output rows', '=COUNTIF(COMMERCIAL_RESULT!B8:B507,"?*")'
    start['A10'], start['B10'] = 'Derived OCL fields', '=COUNTIF(OCL_RESULT!D8:D507,"DERIVED")'
    start['A11'], start['B11'] = 'Bundled example order (snapshot)', source_order or 'Synthetic example'
    for cell in ('B4', 'B5', 'B6'):
        start[cell].fill = PatternFill('solid', fgColor='FFF2DB')
    notes = [
        '1. Choose the exact model. The bundled BOM is historical code-presence evidence for one example order.',
        '2. Paste or select materials in BOM_INPUT. Use YES only for materials belonging to the intended order.',
        '3. Confirm ORDER_BOM or SELECTED_SUPERBOM and selection completeness. FULL_SUPERBOM is blocked.',
        '4. RULES: add an exact model, 1–3 required materials (AND), an official commercial code and evidence.',
        '5. CATALOG: link official commercial codes to OCL fields/values with evidence. Approve reviewed rows.',
        '6. COMMERCIAL_RESULT and OCL_RESULT recalculate in Excel. Check VALIDATION before using results.',
        'CANDIDATES are descriptive BOM→OCL suggestions. They never become official codes automatically.',
        'BACKTEST uses leave-one-order-out candidate derivation, not validation of official commercial codes.',
        'No missing value becomes No. Conflicting OCL values are blocked. Quantities have no processing effects.',
        'Exact codes and leading zeros are preserved. This tool does not reconstruct historical assembly positions.',
        'Formula recalculation must be automatic in Excel. Table capacities: 3,000 input rows / 500 rules / 500 catalog rows.',
        'READY_FOR_TEST means mapped required fields are consistent, not that the machine configuration is certified.',
        'DEMO ONLY: all commercial codes and mappings are synthetic.' if demo else
        'Official commercial mapping is not supplied: the real workbook starts in REVIEW with no invented codes.',
    ]
    for row, note in enumerate(notes, 13):
        start.merge_cells(start_row=row, start_column=1, end_row=row, end_column=8)
        start.cell(row, 1, note).alignment = Alignment(wrap_text=True, vertical='center')
        start.row_dimensions[row].height = 33
    for row, name in enumerate(names[1:9], 28):
        start.cell(row, 1, name).hyperlink = f"#'{name}'!A1"
        start.cell(row, 1).font = Font(color=TEAL, underline='single')
    drop(start, 'B5', '"ORDER_BOM,SELECTED_SUPERBOM,FULL_SUPERBOM"')
    drop(start, 'B6', '"YES,NO"')

    mc = heading('MASTER_CODES', 'Exact source model/code pairs; reference only.', ['Model', 'Material code', 'Lookup key'], [22, 25, 50])
    unique = master[['machine_code', 'code']].drop_duplicates().sort_values(['machine_code', 'code'])
    for row, pair in enumerate(unique.itertuples(index=False), 8):
        literal(mc, row, [pair.machine_code, pair.code, pair.machine_code + '|' + pair.code])
    master_last = mc.max_row
    models = sorted(set(master.machine_code))
    mc['E7'] = 'Models'
    for row, model in enumerate(models, 8): mc.cell(row, 5, model)
    wb.defined_names.add(DefinedName('Models', attr_text=f"'MASTER_CODES'!$E$8:$E${7+len(models)}"))
    drop(start, 'B4', 'Models')
    master_range = f'MASTER_CODES!$C$8:$C${master_last}'

    inp = heading('BOM_INPUT', 'Editable code-presence input. Quantity signs do not subtract or remove materials.',
                  ['Material code', 'Selected', 'Description / note', 'Master match'], [25, 16, 65, 25])
    inp['A4'] = 'Bundled example order'
    inp['B4'] = source_order or 'DEMO ONLY'
    for row, r in enumerate(bom.fillna('').to_dict('records'), 8):
        literal(inp, row, [r['code'], r.get('selected', 'YES'), r.get('description', '')])
    for row in range(8, 3008):
        inp.cell(row, 4, f'=IF(A{row}="","",IF(COUNTIF({master_range},START!$B$4&"|"&A{row})>0,"MATCH","NO_MASTER_MATCH"))')
        for col in (1, 2):
            inp.cell(row, col).number_format = '@'
            inp.cell(row, col).fill = PatternFill('solid', fgColor='FFF9E8')
    drop(inp, 'B8:B3007', '"YES,NO"')
    inp.auto_filter.ref = 'A7:D3007'

    rs = heading('RULES', 'Editable positive signatures. All populated material columns must be present in selected input.',
                 ['Rule ID', 'Exact model', 'Required material 1', 'Required material 2', 'Required material 3',
                  'Commercial code', 'Approval', 'Evidence', 'Evaluation'], [23, 20, 25, 25, 25, 26, 18, 65, 28])
    if len(rules) > 500 or len(catalog) > 500 or len(bom) > 3000 or len(fields) > 500:
        raise ValueError('Workbook capacity exceeded; expand formula ranges before exporting.')
    for row, r in enumerate(rules.fillna('').to_dict('records'), 8): literal(rs, row, [r[c] for c in RULE_COLUMNS])
    for row in range(8, 508):
        invalid = f'OR(B{row}="",C{row}="",F{row}="",H{row}="",COUNTIF($A$8:$A$507,A{row})>1,COUNTIF({master_range},B{row}&"|"&C{row})=0,AND(D{row}<>"",COUNTIF({master_range},B{row}&"|"&D{row})=0),AND(E{row}<>"",COUNTIF({master_range},B{row}&"|"&E{row})=0))'
        matched = ','.join(f'OR({col}{row}="",COUNTIFS(BOM_INPUT!$A$8:$A$3007,{col}{row},BOM_INPUT!$B$8:$B$3007,"YES")>0)' for col in 'CDE')
        schema_invalid = f'OR(A{row}="",B{row}="",C{row}="",COUNTIF($A$8:$A$507,A{row})>1,AND(G{row}<>"APPROVED",G{row}<>"CANDIDATE",G{row}<>"REJECTED"))'
        rs.cell(row, 9, f'=IF(COUNTA(A{row}:H{row})=0,"",IF({schema_invalid},"INVALID_RULE",IF(G{row}<>"APPROVED","NOT_APPROVED",IF({invalid},"INVALID_RULE",IF(B{row}<>START!$B$4,"MODEL_MISMATCH",IF(VALIDATION!$B$4<>"OK","INPUT_BLOCKED",IF(AND({matched}),"MATCHED","NOT_MATCHED")))))))')
    rs.auto_filter.ref = 'A7:I507'
    drop(rs, 'G8:G507', '"CANDIDATE,APPROVED,REJECTED"')

    commercial = heading('COMMERCIAL_RESULT', 'Only approved, matched rules emit codes. Repeated code support is deduplicated.',
                         ['Rule ID', 'Derived commercial code', 'Rule evaluation'], [24, 30, 30])
    for row in range(8, 508):
        commercial.cell(row, 1, f'=IF(RULES!A{row}="","",RULES!A{row})')
        prior = f'COUNTIF($B$7:B{row-1},RULES!F{row})'
        commercial.cell(row, 2, f'=IF(AND(RULES!I{row}="MATCHED",{prior}=0),RULES!F{row},"")')
        commercial.cell(row, 3, f'=IF(RULES!I{row}="","",RULES!I{row})')
    commercial.auto_filter.ref = 'A7:C507'

    cat = heading('CATALOG', 'Official commercial→OCL mapping. Multiple fields per code are supported.',
                  ['Commercial code', 'OCL field', 'OCL value', 'Approval', 'Evidence', 'Evaluation', 'Active field key', 'Active field conflict'],
                  [28, 35, 45, 18, 65, 28, 35, 24])
    for row, r in enumerate(catalog.fillna('').to_dict('records'), 8): literal(cat, row, [r[c] for c in CATALOG_COLUMNS])
    for row in range(8, 508):
        invalid = f'OR(A{row}="",B{row}="",C{row}="",E{row}="",COUNTIFS($A$8:$A$507,A{row},$B$8:$B$507,B{row},$C$8:$C$507,"<>"&C{row},$D$8:$D$507,"APPROVED")>0)'
        bad_approval = f'AND(D{row}<>"APPROVED",D{row}<>"CANDIDATE",D{row}<>"REJECTED")'
        cat.cell(row, 6, f'=IF(COUNTA(A{row}:E{row})=0,"",IF({bad_approval},"INVALID_CATALOG",IF(D{row}<>"APPROVED","NOT_APPROVED",IF({invalid},"INVALID_CATALOG",IF(COUNTIF(COMMERCIAL_RESULT!$B$8:$B$507,A{row})>0,"ACTIVE","INACTIVE")))))')
        cat.cell(row, 7, f'=IF(F{row}="ACTIVE",B{row},"")')
        cat.cell(row, 8, f'=IF(F{row}="ACTIVE",IF(COUNTIFS($G$8:$G$507,B{row},$C$8:$C$507,"<>"&C{row})>0,"CONFLICT",""),"")')
    cat.auto_filter.ref = 'A7:F507'
    drop(cat, 'D8:D507', '"CANDIDATE,APPROVED,REJECTED"')

    out = heading('OCL_RESULT', 'Derived from active commercial mappings only. Required missing fields remain UNRESOLVED.',
                  ['OCL field', 'Required', 'Derived value', 'Status', 'Raw reference value', 'First supporting commercial code', 'Expected value (reviewed)', 'Expected check'],
                  [35, 16, 48, 23, 48, 30, 48, 25])
    for row, entry in enumerate(fields, 8): literal(out, row, [entry['field'], entry.get('required', 'YES'), '', '', entry.get('reference', '')])
    for row in range(8, 508):
        lookup = f'MATCH(A{row},CATALOG!$G$8:$G$507,0)'
        first_value = f'INDEX(CATALOG!$C$8:$C$507,{lookup})'
        out.cell(row, 4, f'=IF(A{row}="","",IF(COUNTIF(CATALOG!$G$8:$G$507,A{row})=0,"UNRESOLVED",IF(COUNTIFS(CATALOG!$G$8:$G$507,A{row},CATALOG!$C$8:$C$507,"<>"&{first_value})>0,"CONFLICT","DERIVED")))')
        out.cell(row, 3, f'=IF(D{row}="DERIVED",{first_value},"")')
        out.cell(row, 6, f'=IF(D{row}="DERIVED",INDEX(CATALOG!$A$8:$A$507,{lookup}),"")')
        out.cell(row, 8, f'=IF(A{row}="","",IF(G{row}="","NOT_REVIEWED",IF(D{row}<>"DERIVED","UNRESOLVED",IF(C{row}=G{row},"MATCH","MISMATCH"))))')
        out.cell(row, 7).fill = PatternFill('solid', fgColor='FFF9E8')
    drop(out, 'B8:B507', '"YES,NO"')
    out.auto_filter.ref = 'A7:H507'

    checks = heading('VALIDATION', 'Review this sheet before using any output.', widths=[49, 28, 22, 22, 22, 22, 22, 22])
    vals = {
        4: ('Input gate', '=IF(OR(COUNTIF(MASTER_CODES!$E$8:$E$200,START!B4)=0,AND(START!B5<>"ORDER_BOM",START!B5<>"SELECTED_SUPERBOM"),START!B6<>"YES",COUNTIFS(BOM_INPUT!A8:A3007,"<>",BOM_INPUT!B8:B3007,"YES")=0,COUNTIFS(BOM_INPUT!A8:A3007,"<>",BOM_INPUT!B8:B3007,"<>YES",BOM_INPUT!B8:B3007,"<>NO")>0),"BLOCKED","OK")'),
        5: ('Invalid approved mapping rows', '=COUNTIF(RULES!I8:I507,"INVALID_RULE")+COUNTIF(CATALOG!F8:F507,"INVALID_CATALOG")'),
        6: ('Selected codes without master match', '=COUNTIFS(BOM_INPUT!D8:D3007,"NO_MASTER_MATCH",BOM_INPUT!B8:B3007,"YES")'),
        7: ('Conflicting active OCL mapping rows', '=COUNTIF(CATALOG!H8:H507,"CONFLICT")'),
        8: ('Required OCL fields unresolved', '=COUNTIFS(OCL_RESULT!B8:B507,"YES",OCL_RESULT!D8:D507,"UNRESOLVED")'),
        9: ('Matched commercial codes', '=COUNTIF(COMMERCIAL_RESULT!B8:B507,"?*")'),
        10: ('Expected-value mismatches', '=COUNTIF(OCL_RESULT!H8:H507,"MISMATCH")'),
        11: ('Commercial codes with no active catalog mapping', '=SUMPRODUCT((COMMERCIAL_RESULT!B8:B507<>"")*(COUNTIFS(CATALOG!A8:A507,COMMERCIAL_RESULT!B8:B507,CATALOG!F8:F507,"ACTIVE")=0))'),
        12: ('Overall status', '=IF(OR(B4<>"OK",B5>0,B7>0,B10>0),"BLOCKED",IF(OR(B6>0,B8>0,B9=0,B11>0),"REVIEW","READY_FOR_TEST"))'),
    }
    for row, (label, formula) in vals.items(): checks.cell(row, 1, label); checks.cell(row, 2, formula)
    checks['A15'] = 'Review required-field coverage and raw reference quality before approving mappings.'

    for name, frame, subtitle in [
        ('CANDIDATES', candidates, 'Descriptive proposals only; no official commercial code is inferred.'),
        ('BACKTEST', backtest, 'Leave-one-order-out. Targets are extracted raw OCL values, not certified ground truth.')]:
        ws = heading(name, subtitle, list(frame.columns), [max(18, min(55, len(c)+8)) for c in frame.columns])
        for row, values in enumerate(frame.itertuples(index=False, name=None), 8): literal(ws, row, list(values))
        ws.auto_filter.ref = f'A7:{get_column_letter(max(1,len(frame.columns)))}{max(8,ws.max_row)}'
    for name, col in [('RULES', 'I'), ('CATALOG', 'F'), ('OCL_RESULT', 'D')]:
        ws = wb[name]
        for word, color in [('MATCHED', 'E3F4EE'), ('ACTIVE', 'E3F4EE'), ('DERIVED', 'E3F4EE'), ('CONFLICT', 'FBE1DF'), ('INVALID_RULE', 'FBE1DF'), ('UNRESOLVED', 'FFF2DB')]:
            ws.conditional_formatting.add(f'{col}8:{col}507', FormulaRule(formula=[f'{col}8="{word}"'], fill=PatternFill('solid', fgColor=color)))
    wb.calculation = CalcProperties(calcId=191029, fullCalcOnLoad=True)
    wb.save(path)
    persisted = load_workbook(path, read_only=False)
    assert persisted['START']['B8'].data_type == 'f'
    assert persisted['OCL_RESULT']['D8'].data_type == 'f'
    assert len(persisted.sheetnames) == 10
    assert persisted['START'].data_validations.count == 3
    persisted.close()
