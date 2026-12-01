"""Generate the meeting sample: python run_bom_prototype.py."""
from pathlib import Path
import sys

import pandas as pd

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / 'src'))
from loris.prototype import load_standard, build_draft, export_draft
from loris.upload import review_upload


def main():
    source = ROOT / '00_INPUT Documents/Standard BOM/BOM example without Optional.xlsx'
    orders = pd.read_csv(ROOT / 'data/processed/orders.csv', dtype=str, keep_default_na=False)
    order = '21004517'
    pdf = ROOT / orders[orders.odp.eq(order)].iloc[0].ocl_file
    record = review_upload(pdf.read_bytes(), pdf.name, ROOT / 'data/uploads')
    tables = build_draft(load_standard(source), record,
                         pd.read_parquet(ROOT / 'data/processed/history.parquet'),
                         pd.read_parquet(ROOT / 'data/processed/master_bom.parquet'), order)
    output = ROOT / 'output/exports/G1_5_BOM_prototype_21004517.xlsx'
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_bytes(export_draft(tables, source))
    print(output)
    print(tables['summary'].to_string(index=False))
    print(f"Source positions requiring review: {len(tables['source_issues'])}")


if __name__ == '__main__':
    main()
