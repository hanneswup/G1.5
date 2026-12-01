from io import BytesIO
from pathlib import Path
import pandas as pd
import pytest
from openpyxl import load_workbook
from loris.order_bom import (selection_plan, derive_order_bom, export_order_bom, load_master)

ROOT = Path(__file__).resolve().parents[1]


def example(selected='Selected'):
    record = dict(id='fixture', sha256='a'*64, filename='test.pdf', fields=[
        {'field':'unit_model','value':'VS 8/1'}, {'field':'steam_feeding','value':'E'},
        {'field':'technical_area','value':'Left'}, {'field':'acoustic_signal','value':selected}])
    rows = []
    def row(oid, parent, level, code, qty, group='', desc='test'):
        parent_code = next((x['code'] for x in rows if x['occurrence_id']==parent), '')
        rows.append(dict(machine_code='VS08NES',occurrence_id=oid,parent_occurrence_id=parent,
            level=level,seq=len(rows)+1,source_row=len(rows)+2,code=code,qty=qty,uom='NR',
            declared_parent_code=parent_code,group=group,variant='',description=desc))
    row('r','',0,'VS08NES','')
    row('v','r',1,'D2RTEST',2,'30')
    row('v/x','v',2,'REPEAT',3)
    row('v/a','v',2,'ASSEMBLY',4)
    row('v/a/y','v/a',3,'PART',0.5)
    row('g','r',1,'GENERATOR',1,'31')
    row('e','r',1,'I86101',1,'40')
    row('o','r',1,'F95815200',1,'43','SEGNALE ACUST. FINE CICLO E ALLARMI')
    row('o/x','o',2,'REPEAT',5)
    master = pd.DataFrame(rows)
    plan = selection_plan(master,record)
    plan.loc[plan.occurrence_id.isin(['v','g','e']),['decision','note']] = ['Include','Reviewed fixture specification']
    return master, record, plan


def build(master,record,plan,**kwargs):
    return derive_order_bom(master,record,'VS08NES','NEW-ORDER',kwargs.pop('units',3),plan,
                            reviewer='Engineer',reviewed=True,requirements_reviewed=True,**kwargs)


def test_condition_changes_actual_occurrences_and_preserves_duplicate_codes():
    master, record, plan = example()
    selected = build(master,record,plan)
    assert selected['summary'].iloc[0].status == 'ENGINEERING_DRAFT'
    bom = selected['order_bom'].set_index('occurrence_id')
    assert bom.loc['v/x','qty_per_machine'] == 6
    assert bom.loc['v/x','qty_for_order'] == 18
    assert bom.loc['v/a/y','qty_for_order'] == 12
    assert bom.loc['o/x','qty_for_order'] == 15
    assert (bom.code == 'REPEAT').sum() == 2
    record['fields'][-1]['value'] = 'Not selected'
    plan = selection_plan(master,record)
    plan.loc[plan.occurrence_id.isin(['v','g','e']),['decision','note']] = ['Include','Reviewed fixture specification']
    excluded = build(master,record,plan)
    assert 'o/x' not in set(excluded['order_bom'].occurrence_id)
    assert len(excluded['order_bom']) == len(bom)-2
    assert selected['summary'].iloc[0].configuration_sha256 != excluded['summary'].iloc[0].configuration_sha256
    assert set(excluded['position_audit'].query('included == False').occurrence_id) == {'o','o/x'}


def test_unresolved_branches_not_included_or_claimed_complete():
    master, record, plan = example()
    plan.loc[plan.occurrence_id.eq('v'),'decision'] = 'Unresolved'
    result = build(master,record,plan)
    assert result['summary'].iloc[0].status == 'INCOMPLETE_DRAFT'
    assert not set(['v','v/x','v/a','v/a/y']) & set(result['order_bom'].occurrence_id)
    assert 'ASSEMBLY_CONSTRAINT' in set(result['open_checks'].kind)


@pytest.mark.parametrize('mutation',['foreign','duplicate','missing','wrong_model','bad_parent','cycle','bad_quantity','unconfirmed'])
def test_invalid_configuration_never_leaks_an_order_bom(mutation):
    master, record, plan = example()
    if mutation == 'foreign': plan.loc[0,'occurrence_id']='foreign'
    elif mutation == 'duplicate': plan = pd.concat([plan,plan.iloc[:1]],ignore_index=True)
    elif mutation == 'missing': plan=plan.iloc[1:]
    elif mutation == 'wrong_model': record['fields'][2]['value']='Right'
    elif mutation == 'bad_parent': master.loc[2,'parent_occurrence_id']='missing'
    elif mutation == 'cycle': master.loc[1,'parent_occurrence_id']='v/x'
    elif mutation == 'bad_quantity':
        result = derive_order_bom(master,record,'VS08NES','NEW',0,plan,reviewer='x',reviewed=True)
        assert result['order_bom'].empty
        return
    elif mutation == 'unconfirmed':
        result = derive_order_bom(master,record,'VS08NES','NEW',1,plan)
        assert result['order_bom'].empty
        return
    result = build(master,record,plan)
    assert result['summary'].iloc[0].status == 'BLOCKED'
    assert result['order_bom'].empty


def test_signed_quantities_are_not_netted_or_turned_into_physical_totals():
    master,record,plan = example()
    master.loc[master.occurrence_id.eq('v/a'),'qty']=-1
    result = build(master,record,plan)
    bom=result['order_bom'].set_index('occurrence_id')
    assert pd.isna(bom.loc['v/a','qty_for_order'])
    assert pd.isna(bom.loc['v/a/y','qty_for_order'])
    assert bom.loc['v/a','source_local_qty'] == -1
    assert result['summary'].iloc[0].status == 'INCOMPLETE_DRAFT'


def test_conflicting_options_and_unmapped_selected_options_remain_open():
    master,record,plan = example()
    plan.loc[plan.occurrence_id.eq('o'),['decision','note']]=['Exclude','test']
    record['fields'].append({'field':'eco2','value':'Selected'})
    result=build(master,record,plan)
    assert {'OPTION_CONFLICT','UNMAPPED_OPTION'} <= set(result['open_checks'].kind)


def test_export_is_order_specific_and_formula_safe():
    master,record,plan = example()
    plan.loc[0,'note']='=SUM(1,2)'
    result=build(master,record,plan)
    book=load_workbook(BytesIO(export_order_bom(result)),data_only=False)
    assert book['order_bom'].max_row==10
    note_column=list(result['selection_audit'].columns).index('note')+1
    assert book['selection_audit'].cell(2,note_column).data_type=='s'
    assert book['summary'].cell(2,1).value=='NEW-ORDER'
    book.close()


def test_real_master_selection_does_not_read_supplied_order_bom():
    model='VS08NES'
    master=load_master(ROOT,model)
    record=example()[1]
    plan=selection_plan(master,record)
    plan.loc[plan.decision.eq('Unresolved'),['decision','note']]=['Exclude','Explicit demonstration choice, not engineering release']
    plan.loc[plan.code.isin(['D2R000012B','H0299020C','I86101']),['decision','note']]=['Include','Exact-model demonstration selection']
    result=build(master,record,plan,units=2)
    assert not result['order_bom'].empty
    assert result['order_bom'].machine_code.eq(model).all()
    assert result['order_bom'].order_id.eq('NEW-ORDER').all()
    assert set(result['order_bom'].occurrence_id) <= set(master.occurrence_id)
    assert result['selection_audit'].loc[result['selection_audit'].code.eq('F95815200'),'decision'].item()=='Include'
    changed=build(master,record,plan,units=4)
    assert changed['summary'].iloc[0].configuration_sha256 != result['summary'].iloc[0].configuration_sha256


def test_app_generation_blocks_then_recalculates_from_current_inputs():
    from streamlit.testing.v1 import AppTest
    _,record,_ = example()
    app=AppTest.from_file(str(ROOT/'streamlit_app.py'),default_timeout=40)
    app.session_state['active_review']=record
    app.session_state['workspace']='BOM explorer'
    app.session_state['bom_mode']='Generate order BOM'
    app.run()
    assert not app.exception
    app.checkbox(key='order_generate_fixture_VS08NES').check().run()
    assert not app.exception
    assert any('Generation blocked' in e.value for e in app.error)
    assert app.metric[0].value=='0'
    app.text_input(key='order_ref_fixture_VS08NES').set_value('NEW-TEST')
    app.text_input(key='order_reviewer_fixture_VS08NES').set_value('Test engineer')
    app.checkbox(key='order_ack_fixture_VS08NES').check()
    app.checkbox(key='order_requirements_fixture_VS08NES').check().run()
    assert not app.exception
    assert int(app.metric[0].value)>0
    assert any('open checks' in w.value for w in app.warning)
    app.number_input(key='order_units_fixture_VS08NES').set_value(2).run()
    assert not app.exception
    output = next(d.value for d in app.dataframe if 'qty_for_order' in d.value.columns)
    root=output[output.level.eq(0)].iloc[0]
    assert root.qty_for_order==2
    app.checkbox(key='order_ack_fixture_VS08NES').uncheck().run()
    assert app.metric[0].value=='0'

def test_review_notes_change_snapshot_and_duplicate_fields_are_blocked():
    master,record,plan=example()
    first=build(master,record,plan)
    record['manual_review']=[{'field':'acoustic_signal','value':'Selected','confirmed':True,'note':'Engineering note'}]
    second=build(master,record,plan)
    assert first['summary'].iloc[0].configuration_sha256 != second['summary'].iloc[0].configuration_sha256
    assert second['checklist_review'].loc[second['checklist_review'].field.eq('acoustic_signal'),'review_note'].item()=='Engineering note'
    record['fields'].append(dict(record['fields'][0]))
    assert build(master,record,plan)['summary'].iloc[0].status=='BLOCKED'


def test_no_essential_assembly_cannot_pass_by_excluding_all_alternatives():
    master,record,plan=example()
    plan.loc[plan.assembly_family.eq('vessel'),['decision','note']]=['Exclude','Cannot bypass mandatory vessel']
    result=build(master,record,plan)
    assert result['summary'].iloc[0].status=='INCOMPLETE_DRAFT'
    assert any('Exactly one vessel' in reason for reason in result['open_checks'].reason)
