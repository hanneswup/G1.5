"""Prepare or run the reverse validator: selected BOM -> commercial codes -> OCL."""
from pathlib import Path
import argparse
import json
import sys
from dataclasses import asdict
import pandas as pd
from openpyxl import load_workbook

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / 'src'))
from loris.reverse import translate_bom, RULE_COLUMNS, CATALOG_COLUMNS
from loris.reverse_candidates import observations, derive_candidates, leave_one_out
from loris.validator_workbook import build_validator
from loris.io import read_csv, write_csv, write_json
from loris.ocl import NAMED_FIELDS


def save_result(result, out):
    out.mkdir(parents=True, exist_ok=True)
    write_json(out / 'result.json', asdict(result))
    for name, rows, columns in [
        ('commercial_codes', [{'commercial_code': c} for c in result.commercial_codes], ['commercial_code']),
        ('derived_ocl', result.ocl, ['field', 'value', 'status', 'commercial_codes']),
        ('rule_log', result.rule_log, ['rule_id', 'machine_code', 'commercial_code', 'status', 'required_codes', 'evidence']),
        ('issues', result.issues, ['severity', 'type', 'detail'])]:
        write_csv(pd.DataFrame(rows, columns=columns), out / f'{name}.csv')
    print(f'{result.status}: {len(result.commercial_codes)} commercial codes, {len(result.ocl)} OCL fields. Output: {out.relative_to(ROOT)}', flush=True)


def prepare(order_id=None):
    processed = ROOT / 'data' / 'processed'
    out = ROOT / 'validator'
    out.mkdir(exist_ok=True)
    orders = read_csv(processed / 'diff_per_order.csv')[['odp', 'machine_code']]
    master = pd.read_parquet(processed / 'master_bom.parquet').fillna('')
    history = pd.read_parquet(processed / 'history.parquet').fillna('')
    ocl = read_csv(processed / 'ocl_long.csv')
    samples = observations(orders, history, ocl, master)
    candidates = derive_candidates(samples, master)
    backtest = leave_one_out(samples, master)
    write_csv(candidates, out / 'candidate_rules.csv')
    write_csv(backtest, out / 'candidate_backtest.csv')
    rule_path, catalog_path = out / 'rules.csv', out / 'commercial_catalog.csv'
    if not rule_path.exists():
        seed = pd.DataFrame([dict(rule_id=r.candidate_id, machine_code=r.machine_code,
                                  material_1=r.material_1, material_2='', material_3='',
                                  commercial_code='', approval='CANDIDATE',
                                  evidence=f'Historical proposal only; support orders: {r.support_odps}')
                             for r in candidates.itertuples()], columns=RULE_COLUMNS)
        write_csv(seed, rule_path)
    if not catalog_path.exists(): write_csv(pd.DataFrame(columns=CATALOG_COLUMNS), catalog_path)
    rules, catalog = read_csv(rule_path), read_csv(catalog_path)
    if order_id and order_id not in set(orders.odp):
        raise ValueError(f'Order is not in the analysed 50-order set: {order_id}')
    sample = next(r for r in samples if r['odp'] == order_id) if order_id else max(samples, key=lambda r: (len(r['labels']), r['odp']))
    odp, model = sample['odp'], sample['machine_code']
    bom = history.loc[history.odp.eq(odp), ['code', 'description']].drop_duplicates('code').copy()
    bom['selected'] = 'YES'
    write_csv(bom, out / 'example_bom.csv')
    labels = ocl[ocl.odp.eq(odp) & ocl.value.ne('')].groupby('field').value.agg(lambda x: sorted(set(x)))
    required = set(sample['labels']) | {'unit_model', 'steam_feeding', 'technical_area', 'packaging'}
    field_names = set(NAMED_FIELDS.values()) | set(labels.index) | set(catalog.ocl_field)
    fields = []
    for f in sorted(field_names):
        v = labels.get(f, [])
        fields.append(dict(field=f, required='YES' if f in required else 'NO',
                           reference=v[0] if len(v) == 1 else '[conflicting raw values]' if v else ''))
    build_validator(out / 'G1_5_Reverse_Validator_EN.xlsx', master, bom, model, rules, catalog, fields, candidates, backtest, source_order=odp)
    result = translate_bom(model, bom, master, rules, catalog, selection_complete=True,
                           required_fields=[f['field'] for f in fields if f['required'] == 'YES'])
    save_result(result, out / 'results')
    counts = backtest.status.value_counts().to_dict() if len(backtest) else {}
    summary = dict(example_order=odp, exact_model=model, orders=len(orders), candidates=len(candidates),
                   candidate_leave_one_out=counts, commercial_mapping_supplied=bool(len(catalog)),
                   official_approval_inferred=False, excel_formula_execution_verified=False)
    write_json(out / 'build_summary.json', summary)
    print(json.dumps(summary, indent=2), flush=True)


def from_workbook(path):
    w = load_workbook(path, data_only=False)
    def values(name, columns):
        rows = []
        for cells in w[name].iter_rows(min_row=8, max_row=507, max_col=len(columns)):
            if any(c.data_type == 'f' for c in cells): raise ValueError(f'Input formulas are not accepted in {name}')
            row = [str(c.value) if c.value is not None else '' for c in cells]
            if any(row): rows.append(row)
        return pd.DataFrame(rows, columns=columns)
    rules, catalog = values('RULES', RULE_COLUMNS), values('CATALOG', CATALOG_COLUMNS)
    bom_rows = []
    for cells in w['BOM_INPUT'].iter_rows(min_row=8, max_row=3007, max_col=2):
        if any(c.data_type == 'f' for c in cells): raise ValueError('BOM inputs must be literal text')
        if cells[0].value is not None:
            bom_rows.append(dict(code=str(cells[0].value), selected=str(cells[1].value or '')))
    is_demo = str(w['START']['A1'].value).startswith('DEMO ONLY /')
    if is_demo:
        master, _, _, _, _ = demo_data()
    else:
        master = pd.read_parquet(ROOT / 'data' / 'processed' / 'master_bom.parquet').fillna('')
    required = [str(row[0]) for row in w['OCL_RESULT'].iter_rows(min_row=8, max_row=507, max_col=2, values_only=True) if row[0] and row[1] == 'YES']
    result = translate_bom(str(w['START']['B4'].value or ''), pd.DataFrame(bom_rows, columns=['code', 'selected']), master,
                           rules, catalog, input_kind=str(w['START']['B5'].value),
                           selection_complete=w['START']['B6'].value == 'YES', required_fields=required)
    # Compare only manually reviewed expectations, not bundled raw OCL values.
    derived = {r['field']: r for r in result.ocl}
    comparisons = []
    for row in w['OCL_RESULT'].iter_rows(min_row=8, max_row=507, max_col=7, values_only=True):
        if row[0] and row[6] is not None:
            actual = derived.get(str(row[0]), {})
            state = 'UNRESOLVED' if actual.get('status') != 'DERIVED' else 'MATCH' if actual.get('value') == str(row[6]) else 'MISMATCH'
            comparisons.append(dict(field=row[0], expected=str(row[6]), actual=actual.get('value', ''), status=state))
            if state == 'MISMATCH':
                result.status = 'BLOCKED'
                result.issues.append(dict(severity='ERROR', type='EXPECTED_OCL_MISMATCH', detail=str(row[0])))
    w.close()
    destination = ROOT / 'validator' / ('demo_results' if is_demo else 'results')
    save_result(result, destination)
    write_csv(pd.DataFrame(comparisons, columns=['field', 'expected', 'actual', 'status']), destination / 'expected_checks.csv')
    return result


def demo_data():
    master = pd.DataFrame([dict(machine_code='DEMO-MODEL', code=c, occurrence_id=f'demo/{i}', description=d)
                           for i, (c, d) in enumerate([('00001', 'Synthetic vessel'), ('00002', 'Synthetic steam option'), ('00003', 'Synthetic packaging')])])
    rules = pd.DataFrame([
        ['DEMO-R1', 'DEMO-MODEL', '00001', '00002', '', 'DEMO-CC-STEAM', 'APPROVED', 'Synthetic functional test only'],
        ['DEMO-R2', 'DEMO-MODEL', '00003', '', '', 'DEMO-CC-PACK', 'APPROVED', 'Synthetic functional test only']], columns=RULE_COLUMNS)
    catalog = pd.DataFrame([
        ['DEMO-CC-STEAM', 'demo_steam', 'Synthetic electric', 'APPROVED', 'Synthetic functional test only'],
        ['DEMO-CC-PACK', 'demo_packaging', 'Synthetic crate', 'APPROVED', 'Synthetic functional test only']], columns=CATALOG_COLUMNS)
    bom = master[['code', 'description']].copy()
    bom['selected'] = 'YES'
    fields = [dict(field='demo_steam', required='YES'), dict(field='demo_packaging', required='YES')]
    return master, rules, catalog, bom, fields


def demo():
    out = ROOT / 'validator'
    out.mkdir(exist_ok=True)
    m, r, c, b, f = demo_data()
    build_validator(out / 'DEMO_ONLY_Reverse_Validator_EN.xlsx', m, b, 'DEMO-MODEL', r, c, f,
                    pd.DataFrame(columns=['note']), pd.DataFrame(columns=['note']), demo=True)
    result = from_workbook(out / 'DEMO_ONLY_Reverse_Validator_EN.xlsx')
    assert result.status == 'READY_FOR_TEST' and len(result.ocl) == 2


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--prepare', action='store_true', help='Build real-data workbook and descriptive backtest.')
    mode.add_argument('--workbook', type=Path, help='Evaluate edited input/mapping sheets using Python, independently of Excel caches.')
    mode.add_argument('--demo', action='store_true', help='Build and execute a fully synthetic functional demonstration.')
    parser.add_argument('--order', help='Choose an analysed example order for --prepare.')
    args = parser.parse_args()
    if args.prepare: prepare(args.order)
    elif args.demo: demo()
    else: from_workbook(args.workbook.resolve())
