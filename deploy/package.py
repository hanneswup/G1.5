"""Create a reviewable allowlisted cloud bundle; never include uploaded customer files."""
from pathlib import Path
import hashlib
import json
from zipfile import ZipFile, ZIP_DEFLATED
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]


def sources():
    files = [ROOT/'streamlit_app.py', ROOT/'.streamlit/config.toml', ROOT/'assets/steelcobelimed-logo.png']
    files += list((ROOT/'src/loris').glob('*.py'))
    files += [p for p in (ROOT/'deploy').glob('*') if p.is_file()]
    files += list((ROOT/'OCL Templates').glob('*.pdf'))
    files += [ROOT/'data/processed'/name for name in
              ['master_bom.parquet','history.parquet','orders.csv']]
    files += [ROOT/'data/processed/commercial_references'/name for name in
              ['sales_options_source.csv','pricelist_text.txt','source_manifest.json']]
    files += [ROOT/'validator'/name for name in
              ['rules.csv','commercial_catalog.csv','candidate_rules.csv','candidate_backtest.csv',
               'forward_mappings.csv','forward_profiles.json']]
    files += [p for p in [ROOT/'data/processed/input_ocl/bom_occurrences.csv'] if p.exists()]
    files += [ROOT/'mockup/data.js', ROOT/'00_INPUT Documents/Standard BOM/BOM example without Optional.xlsx']
    orders = pd.read_csv(ROOT/'data/processed/orders.csv', dtype=str, keep_default_na=False)
    examples = orders[(orders.machine_code=='VS08PED') & (orders.usable.str.lower()=='true') & (orders.ocl_file!='')]
    for name in examples.ocl_file:
        path=(ROOT/name).resolve()
        if not path.is_relative_to(ROOT):
            raise ValueError('Example source escapes workspace.')
        files.append(path)
    return sorted(set(files))


def main():
    output = ROOT/'dist/G1_5_Validator_Cloud_Package.zip'
    output.parent.mkdir(parents=True, exist_ok=True)
    manifest=[]
    with ZipFile(output, 'w', ZIP_DEFLATED) as archive:
        for path in sources():
            data=path.read_bytes()
            name=path.relative_to(ROOT).as_posix()
            archive.writestr(name,data)
            manifest.append(dict(path=name,size=len(data),sha256=hashlib.sha256(data).hexdigest()))
        # Railway's root discovery and Docker's context exclusions.
        archive.writestr('railway.toml',(ROOT/'deploy/railway.toml').read_bytes())
        archive.writestr('.dockerignore',(ROOT/'deploy/.dockerignore').read_bytes())
        archive.writestr('requirements.txt',(ROOT/'deploy/requirements.txt').read_bytes())
        archive.writestr('DEPLOYMENT_MANIFEST.json',json.dumps(manifest,indent=2))
    with ZipFile(output) as archive:
        assert archive.testzip() is None
        assert not any('/uploads/' in name or 'secrets.toml' in name or name.endswith('.env') for name in archive.namelist())
    (ROOT/'dist/cloud_deployment_manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
    print(f'{output}\n{len(manifest)} input files; {output.stat().st_size:,} bytes; no existing uploads or secrets included.')


if __name__ == '__main__':
    main()
