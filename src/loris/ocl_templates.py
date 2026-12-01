"""Inventory and match local blank OCL templates; no commercial/BOM approval."""
from functools import lru_cache
from pathlib import Path
import hashlib
import re
from pypdf import PdfReader

ROOT = Path(__file__).resolve().parents[2] / 'OCL Templates'


def identity(text):
    title = re.search(r'Order\s+check\s+list\s+VS\s+(\d+)(\s+H)?(\s+G2)?', text, re.I)
    revision = re.search(r'Rev\.?\s*(\d+)', text, re.I)
    if not title or not revision:
        return None
    return (title[1], bool(title[2]), bool(title[3]), revision[1])


@lru_cache(maxsize=8)
def _inventory(signatures):
    rows=[]
    for name, _, _ in signatures:
        path=Path(name)
        reader=PdfReader(path)
        text=reader.pages[0].extract_text() or ''
        key=identity(text)
        rows.append(dict(filename=path.name, path=str(path), identity=key,
                         pages=len(reader.pages), sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
                         support='Rev.04 vector/text review' if key and not key[1] and not key[2] and key[3]=='04'
                         else 'Reference only; dedicated parser not implemented'))
    return rows


def inventory():
    signatures=tuple((str(p),p.stat().st_mtime_ns,p.stat().st_size) for p in sorted(ROOT.glob('*.pdf')))
    return _inventory(signatures)


def match_template(text):
    key=identity(text)
    matches=[row for row in inventory() if key and row['identity']==key]
    return matches[0] if len(matches)==1 else None
