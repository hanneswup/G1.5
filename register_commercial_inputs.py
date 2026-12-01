"""Register the October 2026 commercial references without approving mapping rules."""
import csv
import hashlib
import json
from pathlib import Path
import shutil

from openpyxl import load_workbook
from pypdf import PdfReader

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT.parent
DESTINATION = ROOT / '00_INPUT Documents' / 'Commercial references' / '2026-10-20'
OUTPUT = ROOT / 'data' / 'processed' / 'commercial_references'
FILES = ['Pricelist VS 1.5.pdf', 'K-VS-412-G1-5.xlsx',
         'Anruf mit Hamberger, Gesine Linn (3).docx']


def clean(value):
    return '' if value is None else str(value).replace('\u00a0', ' ').strip()


def main():
    DESTINATION.mkdir(parents=True, exist_ok=True)
    OUTPUT.mkdir(parents=True, exist_ok=True)
    manifest = []
    for name in FILES:
        source = SOURCE / name
        target = DESTINATION / name
        digest = hashlib.sha256(source.read_bytes()).hexdigest()
        if target.exists() and hashlib.sha256(target.read_bytes()).hexdigest() != digest:
            raise ValueError(f'Registered source differs; retain a new version: {target}')
        if not target.exists():
            shutil.copy2(source, target)
        manifest.append(dict(file=target.relative_to(ROOT).as_posix(), sha256=digest,
                             size=target.stat().st_size, use='reference_only_not_approved_rules'))
    rows = []
    book = load_workbook(DESTINATION / FILES[1], data_only=False)
    columns = {7: 'commercial_code', 8: 'sap_material_or_value', 9: 'description',
               10: 'icos_technical_name', 11: 'default_value', 12: 'include_when',
               13: 'exclude_when', 14: 'dependency_name', 15: 'dependency_syntax',
               16: 'relationship_name', 17: 'relationship_syntax', 18: 'notes'}
    for sheet in book:
        characteristic = label = requirement = ''
        for row in sheet.iter_rows(min_row=4):
            values = {c.column: clean(c.value) for c in row}
            if values[2]:
                characteristic, label, requirement = values[2], values[3], values[4]
            if not any(values[c] for c in (7, 8, 9)):
                continue
            record = dict(source_file=FILES[1], source_sheet=sheet.title,
                          source_row=row[0].row, characteristic=characteristic,
                          characteristic_label=label, requirement=requirement,
                          review_status='SOURCE_REFERENCE_NOT_APPROVED')
            record.update({name: values[col] for col, name in columns.items()})
            rows.append(record)
    book.close()
    with (OUTPUT / 'sales_options_source.csv').open('w', encoding='utf-8-sig', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    reader = PdfReader(DESTINATION / FILES[0])
    text = '\n\n'.join(f'PDF PAGE {i+1}\n{page.extract_text() or ""}' for i, page in enumerate(reader.pages))
    (OUTPUT / 'pricelist_text.txt').write_text(text, encoding='utf-8')
    (OUTPUT / 'source_manifest.json').write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding='utf-8')
    print(f'Registered {len(manifest)} source files; {len(rows)} sales-option rows; {len(reader.pages)} PDF pages.')


if __name__ == '__main__':
    main()
