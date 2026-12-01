"""Create two hypothetical order drafts from the exact NES master, not an order BOM."""
from pathlib import Path
import sys
import json
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from loris.order_bom import load_master,selection_plan,derive_order_bom,export_order_bom
from loris.ocl_rev03 import read_rev03_features


def main():
    source=ROOT/'Input OCL/150-26_26000398_VS08NES-0003/OCL 150-26_26000398.pdf'
    import hashlib
    fields,_=read_rev03_features(source)
    master=load_master(ROOT,'VS08NES')
    out=ROOT/'output/exports/Order_BOM_Demonstration'
    out.mkdir(parents=True,exist_ok=True)
    manifest=[]
    for option in ['Not selected','Selected']:
        suffix='with_acoustic_signal' if option=='Selected' else 'without_acoustic_signal'
        record=dict(id='HYPOTHETICAL-DEMO',filename=source.name,sha256=hashlib.sha256(source.read_bytes()).hexdigest(),
            fields=fields,manual_review=[dict(field='acoustic_signal',value=option,confirmed=True,
                note='HYPOTHETICAL demonstration overlay. This is not an extracted choice or the actual reference order.')])
        plan=selection_plan(master,record)
        plan.loc[plan.decision.eq('Unresolved'),['decision','note']]=['Exclude','DEMO assumption: omitted for this hypothetical configuration; not inferred from missing checklist data.']
        plan.loc[plan.code.isin(['D2R000012B','H0299020C','I86101']),['decision','note']]=['Include','DEMO exact-model vessel, generator and standard electrical selection; independent engineering review outstanding.']
        result=derive_order_bom(master,record,'VS08NES','HYPOTHETICAL-NEW-NES',2,plan,
            reviewer='DEMONSTRATION - simulated order decisions',reviewed=True,requirements_reviewed=False)
        path=out/('DEMO_VS08NES_'+suffix+'.xlsx')
        path.write_bytes(export_order_bom(result))
        manifest.append(dict(file=path.name,**result['summary'].iloc[0].to_dict()))
    (out/'DEMO_README.txt').write_text('HYPOTHETICAL ORDER BOM DEMONSTRATION\n\nThese two drafts are derived from master occurrences for two machines.\nThey differ only in the hypothetical acoustic-signal selection.\nNeither file is the supplied reference order BOM, nor an engineering release.\nThe original source PDF supplies base features only. Hypothetical choices\nand assumptions are disclosed in the checklist review and selection audit.\nOpen quantity/requirements issues remain visible in each workbook.\n',encoding='utf-8')
    (out/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(manifest,ensure_ascii=False,indent=2))

if __name__=='__main__':main()
