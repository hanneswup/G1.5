"""Source discovery, text-safe IO, inventory and reproducible caching."""
from __future__ import annotations
import hashlib
import json
import re
from pathlib import Path
from zipfile import ZipFile
import xml.etree.ElementTree as ET
import pandas as pd
from openpyxl import load_workbook

ROLES = {
    'specification': ('prompt', 'configurator', '.docx'),
    'machine_mapping': ('g1.5', 'machine', 'model', '.xlsx'),
    'history': ('historical', 'components', '.xlsx'),
    'master': ('master', 'multi-level', 'liv8', '.xlsx'),
    'groups': ('cusano', 'grp_variant', '.xlsx'),
    'g2_reference': ('variant', 'configurator', '.xlsm'),
    'example_bom': ('bom master and bom', '.xlsx'),
}
EXCLUDED = {'.git', '.agents', '.codex', '.aws', '.pdf_tools', '.ocr_cache',
            '.pytest_cache', '__pycache__', 'src', 'tests', 'output', 'data',
            'docs', 'dist', 'archive', 'tools', 'deploy', 'mockup', 'validator'}

def clean(value) -> str:
    if value is None or pd.isna(value):
        return ''
    return str(value).strip()

def fingerprint(path: Path) -> str:
    h = hashlib.sha256()
    with path.open('rb') as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b''):
            h.update(block)
    return h.hexdigest()

def write_json(path, obj):
    Path(path).write_text(json.dumps(obj, ensure_ascii=False, indent=2, default=str), encoding='utf-8')

def write_csv(frame: pd.DataFrame, path):
    frame.to_csv(path, index=False, encoding='utf-8-sig')

def read_csv(path, **kwargs):
    return pd.read_csv(path, dtype=str, keep_default_na=False, encoding='utf-8-sig', **kwargs)

def md_table(frame: pd.DataFrame, limit=100) -> str:
    def cell(v):
        return str(v).replace('|', '\\|').replace('\n', ' / ').replace('\r', '')
    return '\n'.join(['| ' + ' | '.join(map(cell, frame.columns)) + ' |',
                      '| ' + ' | '.join('---' for _ in frame.columns) + ' |'] +
                     ['| ' + ' | '.join(cell(v) for v in row) + ' |' for row in frame.head(limit).itertuples(index=False, name=None)])

def source_files(root):
    return sorted(p for p in root.rglob('*') if p.is_file() and
                  not any(part in EXCLUDED for part in p.relative_to(root).parts))

def discover(root):
    files = source_files(root)
    mapping = {}
    for role, tokens in ROLES.items():
        matches = [p for p in files if not p.name.startswith('~$') and
                   all(t in p.name.lower() for t in tokens)]
        if len(matches) != 1:
            raise ValueError(f'{role}: expected one matching source, found {matches}')
        mapping[role] = matches[0]
    return mapping

def read_specification(path):
    with ZipFile(path) as z:
        document = ET.fromstring(z.read('word/document.xml'))
    ns = {'w': 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}
    return '\n'.join(''.join(t.text or '' for t in p.findall('.//w:t', ns))
                     for p in document.findall('.//w:p', ns))

def header_candidates(rows):
    hints = {'codice', 'codici', 'code', 'articolo', 'livello', 'level', 'padre', 'father',
             'figlio', 'son', 'quant', 'descri', 'ordine', 'sequenz', 'cod_', 'variante', 'qty', 'cu'}
    scored = []
    for rownum, row in enumerate(rows, 1):
        cells = [clean(v) for v in row]
        score = sum(any(h in v.lower() for h in hints) for v in cells if v)
        if score:
            scored.append((score, rownum, cells))
    if not scored:
        return []
    best = max(x[0] for x in scored)
    exact={'codice','code','codice articolo','numero parte','descrizione','description','qtà','qty','quantity',
           'livello','level','padre','figlio','sequenza','qta','quantità','campo','valore','significato','codice completo'}
    return [{'row': n, 'labels': [f'{i+1}:{v}' for i, v in enumerate(cells) if v]}
            for score, n, cells in scored if score >= max(1, best - 1) or
            sum(v.lower() in exact for v in cells)>=2][:16]

def inventory(root, paths, processed, output):
    files = source_files(root)
    file_rows, sheets = [], []
    inverse = {p.resolve(): role for role, p in paths.items()}
    for p in files:
        rel = p.relative_to(root).as_posix()
        role = inverse.get(p.resolve(), '')
        if not role:
            role = ('office_lock_file_skip' if p.name.startswith('~$') else
                    'ocl_template' if p.suffix.lower() == '.pdf' and 'OCL Master' in rel else
                    'ocl_order' if p.suffix.lower() == '.pdf' and re.search(r'\d{8}_', p.name) else
                    'validation_reference' if '02_Validation/' in rel else
                    'markdown_fallback' if 'Markdown/' in rel else 'auxiliary')
        row = dict(file=rel, type=p.suffix.lower(), bytes=p.stat().st_size, role=role,
                   sha256='' if p.name.startswith('~$') else fingerprint(p))
        file_rows.append(row)
        if p.suffix.lower() not in ('.xlsx', '.xlsm') or p.name.startswith('~$'):
            continue
        print('Inventory:', rel, flush=True)
        w = load_workbook(p, read_only=True, data_only=True)
        for s in w:
            rows = list(s.iter_rows(max_row=min(250, s.max_row or 250),
                                    max_col=min(180, s.max_column or 180), values_only=True))
            candidates = header_candidates(rows)
            # Decodifica is a side-by-side mapping; not a conventional one-header table.
            if s.title == 'Decodifica':
                candidates = [dict(row=i + 1, labels=[f'{j+1}:{clean(v)}' for j, v in enumerate(r) if clean(v)])
                              for i, r in enumerate(rows) if 'Index' in r]
            sheets.append(dict(file=rel, sheet=s.title, rows=s.max_row, columns=s.max_column,
                               header_candidates=candidates,
                               note='sparse/form layout; declared columns inflated by formatting' if (s.max_column or 0) > 180 else ''))
        w.close()
    write_csv(pd.DataFrame(file_rows), processed / 'source_manifest.csv')
    write_json(processed / 'sheet_inventory.json', sheets)
    write_json(processed / 'source_mapping.json', {k: p.relative_to(root).as_posix() for k, p in paths.items()})
    lines = ['# Phase 0 – Dateninventar', '', 'Alle Anwenderdateien rekursiv erfasst; Arbeitsverzeichnisse, Bibliotheken und Pipeline-Code sind ausgenommen. Office-Sperrdateien werden aufgeführt, aber nicht geöffnet. Größen und SHA-256 stehen im source_manifest.csv.', '',
             '## Rollen und Namenszuordnung', '', md_table(pd.DataFrame([dict(role=k, file=p.relative_to(root).as_posix()) for k, p in paths.items()])), '',
             '## Schlüsselspalten', '',
             '- Historie: Ordine di Produzione → odp; Articolo Ordine di Produzione → machine_code; Articolo BOM → code; Quantità → qty.',
             '- Master Output: Livello → level; Padre → declared_parent_code; Figlio → code; Sequenza → source_position; CU → qty; Unità di Misura → uom; Tp → Typ der aktuellen Materialzeile (provisorisch). parent_type wird vom strukturellen Elternvorkommen abgeleitet. Keine Group-/Variant-Spalten im Master.',
             '- Cusano Query1: COD_PADRE / COD_COMPONENTE / SEQUENZA → Beziehung; GR / VARIANTE → Gruppen-/Variantenkennzeichen; CI wird nicht ohne Bestätigung als Menge interpretiert. OPERAZIONE bleibt separat.',
             '- OCL: letzte achtstellige Zahl im Dateinamen → odp; Formularwert Unit model → gewähltes Modell. Historie liefert den exakten AS400-Maschinencode.',
             '- Decodifica: Seitentabelle Index / Description / Code / Meaning. Legenda enthält mehrere unvollständige Teilüberschriften.', '', '## Arbeitsblätter', '']
    for s in sheets:
        lines.extend([f"### {s['file']} · {s['sheet']}", '', f"{s['rows']} Zeilen × {s['columns']} deklarierte Spalten. {s['note']}", '',
                      'Erkannte Kopfzeilen (mehrere bei Formularen/Teilbereichen): ' +
                      ('; '.join(f"Zeile {h['row']}: " + ', '.join(h['labels']) for h in s['header_candidates']) or 'keine verlässliche Tabellenkopfzeile; leer/Referenzliste'), ''])
    lines += ['## Dateien', '', md_table(pd.DataFrame(file_rows)[['file', 'type', 'bytes', 'role']], len(file_rows)), '',
              'G2-Referenz: Spalte N ist die Auswahlspalte. Ihre Formeln werden nur dokumentiert, nicht als G1.5-Regeln übernommen.']
    (output / '00_data_inventory.md').write_text('\n'.join(lines), encoding='utf-8')

def cached_excel(path, sheet, cache, refresh=False):
    sigfile = cache.with_suffix('.source.json')
    signature = dict(sha256=fingerprint(path), sheet=sheet, schema=1)
    if not refresh and cache.exists() and sigfile.exists() and json.loads(sigfile.read_text()) == signature:
        return pd.read_parquet(cache)
    print(f'Reading {path.name}: {sheet}', flush=True)
    df = pd.read_excel(path, sheet_name=sheet, dtype=str, keep_default_na=False, engine='openpyxl')
    df = df.map(clean)
    df.to_parquet(cache, index=False)
    write_json(sigfile, signature)
    return df

def verify_sources(root, processed):
    manifest = read_csv(processed / 'source_manifest.csv')
    changed = [r.file for r in manifest.itertuples() if r.sha256 and fingerprint(root / r.file) != r.sha256]
    if changed:
        raise AssertionError(f'Source changes detected during run: {changed}')
    return len(manifest)
