from pathlib import Path
from pypdf import PdfReader
import pdfplumber
p = next(Path('00_INPUT Documents/OCL').rglob('22001254*.pdf'))
r = PdfReader(p)
with pdfplumber.open(p) as pdf:
    for i, page in enumerate(r.pages):
        for ref in page.get('/Annots', []):
            a = ref.get_object()
            parent = a.get('/Parent')
            f = parent.get_object() if parent else a
            name = f.get('/T', a.get('/T', ''))
            if name not in ('Steam feeding', 'Group1', 'software setting', 'Group2', 'Unit model'):
                continue
            rect = a.get('/Rect')
            if not rect:
                continue
            x0,y0,x1,y1 = map(float,rect)
            pg = pdf.pages[i]
            print(i+1, name, a.get('/AS'), list(a.get('/AP', {}).get('/N', {}).keys()), rect)
            box = (max(0,x0-20), max(0,pg.height-y1-25), min(pg.width,x1+160), min(pg.height,pg.height-y0+25))
            print(pg.crop(box).extract_text())
