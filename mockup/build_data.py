"""Build an offline snapshot from Run 1; no configuration rules are inferred."""
from pathlib import Path
import json
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'data' / 'processed'
orders = pd.read_csv(DATA / 'diff_per_order.csv', dtype=str).fillna('')
diff = pd.read_csv(DATA / 'diff.csv', dtype=str).fillna('')
ocl = pd.read_csv(DATA / 'ocl_long.csv', dtype=str).fillna('')
master = pd.read_parquet(DATA / 'master_bom.parquet').fillna('')
payload = {'orders': orders.to_dict('records'), 'models': {}, 'diff': {}, 'ocl': {}}
for model in orders.machine_code.unique():
    cols = ['occurrence_id', 'parent_occurrence_id', 'level', 'code', 'description', 'is_phantom', 'source_row']
    payload['models'][model] = master.loc[master.machine_code == model, cols].to_dict('records')
for odp in orders.odp:
    payload['diff'][odp] = diff.loc[diff.odp == odp, ['code', 'class', 'occurrence_count']].to_dict('records')
    payload['ocl'][odp] = ocl.loc[ocl.odp == odp, ['field', 'value', 'source_method', 'source_file']].to_dict('records')
target = ROOT / 'mockup' / 'data.js'
target.write_text('window.REVIEW_DATA=' + json.dumps(payload, ensure_ascii=True) + ';', encoding='utf-8')
print(f'Exported {len(orders)} orders / {len(payload["models"])} models to {target.name}')
