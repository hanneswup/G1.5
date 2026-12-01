from pathlib import Path
from pypdf import PdfReader
for pattern in ['22001254*', '24002354*', '260006*']:
    files = list(Path('00_INPUT Documents/OCL').rglob(pattern + '.pdf'))[:1]
    for p in files:
        print('\nFILE', p)
        r = PdfReader(p)
        for k, v in (r.get_fields() or {}).items():
            print(k, ':', v.get('/V', ''), '|', v.get('/Opt', ''), '|', v.get('/_States_', ''))
        print('PAGE1', (r.pages[0].extract_text() or '')[:1200])
