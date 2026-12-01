"""Analyze existing linked OCL/BOM evidence without approving rules."""
from pathlib import Path
import sys

import pandas as pd

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / 'src'))
from loris.historical_learning import analyze
from loris.prototype import export_draft
from loris.input_packages import analyze_available_data


def main():
    tables = analyze_available_data(ROOT)
    target = ROOT / 'output/historical_learning'
    target.mkdir(parents=True, exist_ok=True)
    for name, frame in tables.items():
        frame.to_csv(target / f'{name}.csv', index=False, encoding='utf-8-sig')
    (target / 'historical_review.xlsx').write_bytes(export_draft(tables, None))
    print(tables['summary'].to_string(index=False))
    print(target)


if __name__ == '__main__':
    main()
