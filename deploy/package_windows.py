"""Build the local Windows VS08 handover with an explicit source allowlist."""
from io import BytesIO
from pathlib import Path
import hashlib
import json
from zipfile import ZipFile, ZIP_DEFLATED
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
PREFIX = 'VS08_Validator/'
OUTPUT = ROOT / 'dist/VS08_Validator_Gesine_2026-10-27.zip'


def build():
    files = {}
    def include(path, name=None):
        files[name or path.relative_to(ROOT).as_posix()] = path.read_bytes()
    include(ROOT / 'streamlit_app.py')
    include(ROOT / '.streamlit/config.toml')
    include(ROOT / 'docs/STREAMLIT_README.md')
    include(ROOT / 'docs/ORDER_BOM_DERIVATION.md')
    include(ROOT / '00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/21001397_21-000508_21004536.pdf',
            'examples/checklists/21001397_21-000508_21004536.pdf')
    for name in ['DEMO_VS08NES_with_acoustic_signal.xlsx', 'DEMO_VS08NES_without_acoustic_signal.xlsx', 'DEMO_README.txt']:
        include(ROOT / 'output/exports/Order_BOM_Demonstration' / name, 'examples/order_bom/' + name)
    for path in (ROOT / 'deploy/windows').iterdir():
        if path.is_file():
            include(path, path.name)
    for path in (ROOT / 'src/loris').glob('*.py'):
        include(path)
    for path in (ROOT / 'OCL Templates').glob('*.pdf'):
        include(path)
    for path in (ROOT / 'VS08').glob('*.xlsx'):
        include(path)
    for path in (ROOT / 'VS08').glob('*/Prueflogik.json'):
        include(path)
    for name in ['sales_options_source.csv', 'pricelist_text.txt', 'source_manifest.json']:
        include(ROOT / 'data/processed/commercial_references' / name)
    master = pd.read_parquet(ROOT / 'data/processed/master_bom.parquet')
    master = master[master.machine_code.str.startswith('VS08')]
    buffer = BytesIO()
    master.to_parquet(buffer, index=False)
    files['data/processed/master_bom.parquet'] = buffer.getvalue()
    supplied = pd.read_csv(ROOT / 'data/processed/input_ocl/bom_occurrences.csv', dtype=str, keep_default_na=False)
    supplied = supplied[supplied.machine_code.str.startswith('VS08')]
    files['data/processed/input_ocl/bom_occurrences.csv'] = supplied.to_csv(index=False).encode('utf-8')
    for source in supplied.source_file.unique():
        path = (ROOT / source).resolve()
        if not path.is_relative_to(ROOT / 'Input OCL'):
            raise ValueError('Unexpected source outside Input OCL')
        include(path)
        for pdf in path.parent.glob('*.pdf'):
            include(pdf)
    manifest = dict(package='VS08 Windows handover', build_date='2026-10-27',
        python='3.11 or newer; not bundled',
        scope='All 20 VS08 model profiles; processed BOM tables restricted to VS08.',
        exclusions='No existing uploads, saved reviews, secrets, virtual environments or caches.',
        master_positions=len(master), supplied_order_positions=len(supplied),
        files=[dict(path=name, size=len(data), sha256=hashlib.sha256(data).hexdigest())
               for name, data in sorted(files.items())])
    files['PACKAGE_MANIFEST.json'] = json.dumps(manifest, indent=2).encode('utf-8')
    OUTPUT.parent.mkdir(exist_ok=True)
    with ZipFile(OUTPUT, 'w', ZIP_DEFLATED) as archive:
        for name, data in sorted(files.items()):
            archive.writestr(PREFIX + name, data)
    with ZipFile(OUTPUT) as archive:
        assert archive.testzip() is None
        assert not any('/uploads/' in n or '/.venv/' in n or '/__pycache__/' in n or 'secrets.toml' in n for n in archive.namelist())
    print(json.dumps(dict(zip=str(OUTPUT), size_bytes=OUTPUT.stat().st_size, files=len(files),
                          master_positions=len(master), supplied_order_positions=len(supplied)), indent=2))
    return OUTPUT


if __name__ == '__main__':
    build()
