from pathlib import Path
import pandas as pd
import pytest
from loris.decode import decode_machine, split_revision
from loris.io import cached_excel, read_csv, write_csv, header_candidates
from loris.master_bom import normalize_master, enrich_groups
from loris.validate import validate_tree
from loris.baseline import filter_baseline
from loris.diff import compare_codes, revision_differences
from loris.ocl import model_dimensions, template_format, fixed_text_fallback

@pytest.fixture
def mapping():
    values={'model':['VS'],'capacity':['3','4','6','8','10','12'],
            'doors':['N','P'],'steam':['E','V','I','M','C'],'utility':['D','S']}
    return pd.DataFrame([dict(field=k,code=v) for k,vs in values.items() for v in vs])

@pytest.mark.parametrize('code,capacity,doors,steam,side',[
    ('VS030NED','3','1','E','D'),('VS04PCS','4','2','C','S'),
    ('VS080PED','8','2','E','D'),('VS12NMD','12','1','M','D')])
def test_decode_variable_width_without_rewriting(code,capacity,doors,steam,side,mapping):
    got=decode_machine(code,mapping)
    assert (got['machine_code'],got['capacity_stu'],got['doors'],got['steam'],got['utility'])==(code,capacity,doors,steam,side)

@pytest.mark.parametrize('code',['VS04NEV','VS04NEVD','VS02NED','VS04ZED','VS04NQD'])
def test_decode_rejects_unknown_codes(code,mapping):
    with pytest.raises(ValueError): decode_machine(code,mapping)

def test_codes_remain_text_across_excel_parquet_csv(tmp_path):
    source=tmp_path/'source.xlsx'
    pd.DataFrame({'code':['0000123','0010','H000009A']}).to_excel(source,index=False)
    data=cached_excel(source,'Sheet1',tmp_path/'cache.parquet')
    assert data.code.tolist()==['0000123','0010','H000009A']
    write_csv(data,tmp_path/'codes.csv')
    assert read_csv(tmp_path/'codes.csv').code.tolist()==data.code.tolist()
    assert pd.read_parquet(tmp_path/'cache.parquet').code.tolist()==data.code.tolist()

def raw_tree():
    return pd.DataFrame([
        {'Livello':'0','Figlio':'VS04NED','Padre':'','Tp':'1','CU':''},
        {'Livello':'1','Figlio':'P0001','Padre':'VS04NED','Tp':'0','CU':'1','Sequenza':'0010'},
        {'Livello':' . 2','Figlio':'0000123','Padre':'P0001','Tp':'4','CU':'1','Sequenza':'0010'},
        {'Livello':'1','Figlio':'P0001','Padre':'VS04NED','Tp':'0','CU':'1','Sequenza':'0020'},
        {'Livello':' . 2','Figlio':'0000123','Padre':'P0001','Tp':'4','CU':'-1','Sequenza':'0010'},
    ]).fillna('')

def test_occurrences_distinguish_same_parent_code_and_position():
    bom=normalize_master(raw_tree())
    assert validate_tree(bom).empty
    children=bom[bom.code.eq('0000123')]
    assert children.occurrence_id.nunique()==2
    assert children.parent_occurrence_id.nunique()==2
    assert children.parent_type.eq('0').all()
    assert not children.is_phantom.any()
    assert bom.code.tolist()==raw_tree().Figlio.tolist()

def test_structure_checks_declared_parent_and_orphans():
    raw=raw_tree(); raw.loc[2,'Padre']='WRONG'
    bom=normalize_master(raw)
    assert 'declared_parent_mismatch' in set(validate_tree(bom).error)
    orphan=bom[bom.level.ne(1)]
    assert 'orphan_or_parent_below_child' in set(validate_tree(orphan).error)

def test_level_gap_rejected():
    raw=raw_tree(); raw.loc[2,'Livello']=' . . 3'
    with pytest.raises(ValueError): normalize_master(raw)

def test_diff_preserves_repeated_occurrences_and_revision_candidate():
    bom=normalize_master(raw_tree())
    history=pd.DataFrame({'code':['0000123','H000001B']})
    history[['code_base','revision']]=pd.DataFrame(history.code.map(split_revision).tolist())
    diff=compare_codes('00000001',bom,history).set_index('code')
    assert diff.loc['0000123','class']=='BOTH'
    assert diff.loc['0000123','occurrence_count']==2
    assert len(diff.loc['0000123','occurrence_ids'].split(';'))==2
    assert diff.loc['H000001B','class']=='HISTORY_ONLY'
    assert diff.loc['P0001','class']=='MASTER_ONLY'
    assert diff.odp.eq('00000001').all()
    # Revision candidates must never silently turn an exact mismatch into BOTH.
    m=bom.iloc[[0]].copy(); m['code']='H000001A'; m['code_base']='H000001'; m['revision']='A'
    rev=revision_differences('00000001',m,history)
    assert rev.code_history.tolist()==['H000001B']

def test_group_filter_removes_descendants_only_not_other_occurrences():
    bom=normalize_master(raw_tree())
    bom['group']=''; bom['variant']=''; bom['group_match_status']='exact_parent_child_position'
    bom.loc[1,['group','variant']]=['01','001']
    bom.loc[3,['group','variant']]=['01','002']
    filtered,_=filter_baseline(bom,{'01':'001'})
    assert filtered.seq.tolist()==bom.iloc[:3].seq.tolist()
    assert validate_tree(filtered).empty
    unfiltered,_=filter_baseline(bom,{})
    assert len(unfiltered)==len(bom)
    assert '-1' in set(unfiltered.qty)  # Run 1 does not globally remove negative codes

def test_ambiguous_groups_never_duplicate_master_occurrences():
    bom=normalize_master(raw_tree())
    groups=pd.DataFrame([
        dict(COD_PADRE='VS04NED',COD_COMPONENTE='P0001',SEQUENZA='0010',GR='01',VARIANTE='001',OPERAZIONE=''),
        dict(COD_PADRE='VS04NED',COD_COMPONENTE='P0001',SEQUENZA='0010',GR='01',VARIANTE='002',OPERAZIONE='')])
    enriched=enrich_groups(bom,groups)
    assert len(enriched)==len(bom)
    assert enriched.loc[1,'group_match_status']=='ambiguous'
    assert enriched.loc[1,'group']==''

def test_template_classification_does_not_use_year_or_default_models():
    assert template_format('Available options checklist\nSTEELCO S.p.A')=='new'
    assert template_format('Order check list VS 8\nSTEELCO 2026')=='old'
    assert template_format('')=='unknown'
    assert model_dimensions('VS 8/2')==('8','2')
    assert model_dimensions('VS 8/2 G2') is None
    assert model_dimensions('') is None

def test_deep_header_not_hidden_by_dropdown_catalog():
    rows=[('Description','Code','Quantity','Level','Father','Son')]+[('',)*6]*116
    rows.append(('FILTRO','Numero parte','Revisione','Descrizione','QTÀ','CODICE'))
    assert 118 in {h['row'] for h in header_candidates(rows)}

def test_flattened_model_above_field_line_is_read_in_label_region(tmp_path):
    from pypdf import PdfWriter
    from pypdf.generic import DictionaryObject, NameObject, DecodedStreamObject
    writer=PdfWriter()
    page=writer.add_blank_page(width=600,height=800)
    font=DictionaryObject({NameObject('/Type'):NameObject('/Font'),NameObject('/Subtype'):NameObject('/Type1'),
                           NameObject('/BaseFont'):NameObject('/Helvetica')})
    page[NameObject('/Resources')]=DictionaryObject({NameObject('/Font'):DictionaryObject({NameObject('/F1'):writer._add_object(font)})})
    stream=DecodedStreamObject()
    stream.set_data(b'BT /F1 10 Tf 60 300 Td (Unit model ____________________) Tj ET\n'
                    b'BT /F1 10 Tf 350 300 Td (Quantity ________) Tj ET\n'
                    b'BT /F1 10 Tf 120 308 Td (VS 12/1) Tj ET\n'
                    b'BT /F1 10 Tf 410 308 Td (1) Tj ET\n')
    page[NameObject('/Contents')]=writer._add_object(stream)
    path=tmp_path/'flat.pdf'
    with path.open('wb') as stream: writer.write(stream)
    catalog=pd.DataFrame([dict(form_name='Unit model',field='unit_model')])
    result=fixed_text_fallback(path,catalog)
    assert result==[('unit_model','VS 12/1','pdfplumber_label_region')]
