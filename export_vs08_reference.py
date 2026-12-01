"""Export the supplied VS08 order BOM with the user's reference release."""
from pathlib import Path
import hashlib
import json
import sys

import pandas as pd
from openpyxl import load_workbook

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / 'src'))
from loris.input_packages import read_order_bom


def main():
    package = ROOT / 'Input OCL/150-26_26000398_VS08NES-0003'
    bom = package / 'BOM VS08NES-0003.xlsx'
    pdf = package / 'OCL 150-26_26000398.pdf'
    odp, model, variant, positions = read_order_bom(bom)
    digest = hashlib.sha256(pdf.read_bytes()).hexdigest()
    record = json.loads((ROOT / f'data/processed/input_ocl/ocl_{digest}_v4.json').read_text(encoding='utf-8'))
    fields = pd.DataFrame(record['fields'])
    fields['confirmed'] = False
    issues = positions.loc[
        ~positions.hierarchy_status.eq('consistent') |
        ~positions.quantity_status.eq('consistent')].copy()
    summary = pd.DataFrame([
        ('Reference release', 'USER_APPROVED_REFERENCE'),
        ('Release granted by', 'User in this chat; personal name not provided'),
        ('Release date', '2026-10-23 (Europe/Berlin)'),
        ('Release evidence', 'User instruction: bitte mit erteilung der freigabe'),
        ('Release scope', 'Use of this supplied order BOM as the reference draft for VS08NES-0003 / 26000398.'),
        ('Technical validation', 'UNCONFIRMED - open checks remain; supplied BOM is not derived from OCL.'),
        ('Order', odp), ('Model', model), ('Execution variant (not revision approval)', variant),
        ('Source positions preserved', len(positions)),
        ('OCL source', str(pdf.relative_to(ROOT))),
        ('BOM source', str(bom.relative_to(ROOT))),
        ('OCL SHA256', digest), ('BOM SHA256', hashlib.sha256(bom.read_bytes()).hexdigest()),
        ('Required review', 'Confirm OCL selections, BOM completeness/revision, hierarchy and quantity meaning.'),
        ('Mapping rules', 'No approved OCL-to-component rules inferred from this single order.'),
    ], columns=['Item', 'Value'])
    checks = pd.DataFrame([
        ('OCL', 'Review each extracted value against the PDF, including unrecognized selections.'),
        ('BOM', 'Confirm that all supplied positions belong to this order and the BOM is complete.'),
        ('Hierarchy', 'Resolve missing levels/parents and identify the machine root from engineering evidence.'),
        ('Quantities', 'Explain non-positive quantities and confirm local versus total quantity meaning.'),
        ('Revision', 'Record the applicable engineering revision, reviewer and approval evidence.'),
        ('Rules', 'Document base components and conditional option rules before deriving another order.'),
    ], columns=['Area', 'Review question'])
    checks['Answer'] = ''
    checks['Approved by'] = ''
    checks['Evidence'] = ''
    target = ROOT / 'output/exports'
    target.mkdir(parents=True, exist_ok=True)
    output = target / 'VS08NES_0003_26000398_Referenzentwurf.xlsx'
    with pd.ExcelWriter(output, engine='openpyxl') as writer:
        for name, frame in [('Read_me', summary), ('Reference_BOM', positions),
                            ('OCL_fields', fields), ('Position_checks', issues), ('Review_questions', checks)]:
            frame.to_excel(writer, sheet_name=name, index=False)
            sheet = writer.sheets[name]
            sheet.freeze_panes = 'A2'
            sheet.auto_filter.ref = sheet.dimensions
            for col in sheet.columns:
                sheet.column_dimensions[col[0].column_letter].width = min(
                    65, max(14, max(len(str(cell.value or '')) for cell in col) + 2))
            for row in sheet:
                for cell in row:
                    if isinstance(cell.value, str):
                        cell.data_type = 's'
    positions.to_csv(output.with_suffix('.csv'), index=False, sep=';', encoding='utf-8-sig')
    workbook = load_workbook(output, read_only=True, data_only=True)
    assert workbook['Reference_BOM'].max_row - 1 == len(positions)
    workbook.close()
    print(f'{output.name}: {len(positions)} positions, {len(fields)} OCL fields, {len(issues)} positions requiring hierarchy/quantity review.')


if __name__ == '__main__':
    main()
