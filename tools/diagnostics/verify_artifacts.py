"""Independent real-data acceptance checks for the completed review run."""
import sys
import json
from pathlib import Path
import pandas as pd
from openpyxl import load_workbook
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'src'))
from loris.validate import validate_tree
from loris.io import read_csv, verify_sources, write_json

root=Path(__file__).resolve().parents[2]
p=root/'data/processed'; o=root/'output'
bom=pd.read_parquet(p/'master_bom.parquet')
orders=read_csv(p/'orders.csv')
diff=read_csv(p/'diff.csv')
usable=orders[orders.usable.eq('True')]
assert validate_tree(bom).empty
assert bom.occurrence_id.is_unique
assert bom.source_row.is_monotonic_increasing
assert bom.code.map(type).eq(str).all()
assert bom.machine_code.nunique()==101
assert len(bom)==89093
assert not diff.duplicated(['odp','code']).any()
assert set(diff.odp)==set(usable.odp)
assert set(diff['class'])=={'BOTH','MASTER_ONLY','HISTORY_ONLY'}
assert usable.ocl_format.eq('new').all()
assert usable.model_family.eq('G1.5').all()
assert usable.in_history.eq('True').all()
assert usable.master_bom_available.eq('True').all()
assert usable.consistency_issues.eq('').all()
idset=set(bom.occurrence_id)
for r in diff.itertuples():
    if r.occurrence_ids:
        assert set(r.occurrence_ids.split(';'))<=idset
wb=load_workbook(o/'04_diff_summary.xlsx',read_only=True,data_only=False)
expected={'README','Per order','Per component','HISTORY_ONLY','Revision differences','Branch variation','OCL contingency','Top 20 candidates'}
assert set(wb.sheetnames)==expected
sheet=wb['Per order']
rows=list(sheet.values)
assert len(rows)-1==len(usable)
headers=rows[0]
assert {row[headers.index('odp')] for row in rows[1:]}==set(usable.odp)
for s in ('Per order','Per component','HISTORY_ONLY'):
    ws=wb[s]
    head=next(ws.values)
    for j,col in enumerate(head,1):
        if col in ('odp','code','machine_code'):
            assert all(row[0].data_type=='s' and row[0].number_format=='@'
                       for row in ws.iter_rows(min_row=2,min_col=j,max_col=j) if row[0].value is not None)
wb.close()
for phase in ('00_data_inventory.md','01_order_coverage.md','02_ocl_quality.md',
              '03_master_bom_profile.md','04_findings.md','ASSUMPTIONS.md','OPEN_QUESTIONS.md','REVIEW_HANDOFF.md'):
    assert (o/phase).stat().st_size>100
sources=verify_sources(root,p)
import xml.etree.ElementTree as ET
test_result=ET.parse(o/'pytest_results.xml').getroot()
suites=list(test_result.iter('testsuite'))
assert all(int(s.get('errors','0'))==0 and int(s.get('failures','0'))==0 for s in suites)
result=dict(status='PASS',master_rows=len(bom),master_machines=bom.machine_code.nunique(),
            tree_issues=0,usable_orders=len(usable),diff_code_order_pairs=len(diff),
            tests=sum(int(s.get('tests','0')) for s in suites),source_files_verified=sources,
            source_changes=0,excel_code_cells='text; checked',completed_through_phase=4,
            phases_5_to_8_executed=False)
write_json(o/'validation_checks.json',result)
(o/'TEST_RESULTS.md').write_text('# Prüfung Run 1\n\n'+json.dumps(result,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
print(json.dumps(result,ensure_ascii=False))
