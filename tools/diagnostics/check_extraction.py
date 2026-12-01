import json
from pathlib import Path
import pdfplumber
records=json.loads(Path('data/processed/pdf_records.json').read_text(encoding='utf-8'))
for prefix in ['23000956_23-000315','22000080','24000114']:
    r=next(r for r in records if Path(r['file']).name.startswith(prefix))
    print('\nFILE',Path(r['file']).name,'fixed',r.get('fixed_values'))
    with pdfplumber.open(r['file']) as pdf:
        p=pdf.pages[0]
        matches=p.search(r'(?i)\bUnit model\b')
        for a in matches:
            print('anchor',a['x0'],a['x1'],a['top'],a['bottom'])
            box=(a['x1']+1,a['top']-8,280,a['bottom']+8)
            print(repr(p.crop(box).extract_text()))
        print((p.extract_text() or '')[-1800:])
