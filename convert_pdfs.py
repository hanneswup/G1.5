import sys
from pathlib import Path
import re
import json
import time

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / '.pdf_tools'))
import pymupdf
import numpy as np
from rapidocr_onnxruntime import RapidOCR

out = ROOT / 'Markdown'
out.mkdir(exist_ok=True)
cache = ROOT / '.ocr_cache'
cache.mkdir(exist_ok=True)
ocr = RapidOCR(intra_op_num_threads=4, inter_op_num_threads=2)
report = []
for pdf in sorted((ROOT / '00_INPUT Documents' / 'OCL').rglob('*.pdf')):
    saved = cache / (pdf.stem + '.json')
    if saved.exists():
        pages = json.loads(saved.read_text(encoding='utf-8'))
    else:
        pages = []
        with pymupdf.open(pdf) as doc:
            for page in doc:
                pix = page.get_pixmap(dpi=180, alpha=False)
                arr = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width, pix.n)
                result, _ = ocr(arr)
                recognized = '\n'.join(item[1] for item in (result or []))
                pages.append({'ocr': recognized, 'native': page.get_text(sort=True)})
        saved.write_text(json.dumps(pages, ensure_ascii=False), encoding='utf-8')
    hits = []
    for i, page in enumerate(pages, 1):
        for source in ('ocr', 'native'):
            for line in page[source].splitlines():
                if re.search(r'(?<![A-Za-z])G[ \t]*2(?![A-Za-z0-9])', line, flags=re.IGNORECASE):
                    hits.append((i, line.strip()))
    status = 'ausgeschlossen' if hits else 'umgewandelt'
    if not hits:
        parts = [f'# {pdf.stem}', '', f'Quelle: {pdf.name}', '', '> Automatische Texterkennung; Lesereihenfolge und Tabellen können vom PDF abweichen.', '']
        for i, page in enumerate(pages, 1):
            parts.extend([f'## Seite {i}', '', page['ocr'] or page['native'] or '[Kein Text erkannt]', ''])
        (out / (pdf.stem + '.md')).write_text('\n'.join(parts), encoding='utf-8')
    report.append({'file': pdf.name, 'status': status, 'hits': hits, 'pages': len(pages)})
    print(f'{len(report)}/60 {pdf.name}: {status} {hits[:2]}', flush=True)

(out / 'Pruefbericht.json').write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf-8')
lines = ['# Umwandlungsbericht', '', 'Dateien mit G2 (auch G 2, unabhängig von Groß-/Kleinschreibung) im erkannten oder eingebetteten Text wurden ausgeschlossen. Die Original-PDFs bleiben unverändert.', '', 'Die Inhalte wurden lokal per OCR erkannt. Fehler bei Zeichen, Tabellen und Lesereihenfolge sind möglich; handschriftliche Angaben können fehlen.', '', '| PDF | Ergebnis | Fundstellen |', '| --- | --- | --- |']
for item in report:
    evidence = '; '.join(f'S. {p}: {line}' for p, line in dict.fromkeys(tuple(hit) for hit in item['hits']))
    lines.append(f"| {item['file']} | {item['status']} | {evidence.replace('|', '/')} |")
(out / 'Umwandlungsbericht.md').write_text('\n'.join(lines) + '\n', encoding='utf-8')
print('DONE', {s: sum(r['status'] == s for r in report) for s in ['umgewandelt', 'ausgeschlossen']}, flush=True)
