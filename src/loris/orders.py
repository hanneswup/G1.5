"""Order keys and conservative source coverage; no nearest-machine matching."""
import re
import pandas as pd
from .decode import decode_machine, split_revision
from .ocl import selected_model, model_dimensions, radio_value
from .io import cached_excel, write_csv, md_table

def load_history(paths,processed,refresh=False):
    raw=cached_excel(paths['history'],'MATOP00F',processed/'history_source.parquet',refresh)
    history=raw.rename(columns={'Ordine di Produzione':'odp','Articolo Ordine di Produzione':'machine_code',
                                'Articolo BOM':'code','Descr. articolo BOM':'description','Quantità':'qty'})
    for col in ('odp','machine_code','code'):
        history[col]=history[col].astype(str).str.strip()
    history=history[history.odp.ne('') & history.code.ne('')].copy()
    history[['code_base','revision']]=pd.DataFrame(history.code.map(split_revision).tolist(),index=history.index)
    history.to_parquet(processed/'history.parquet',index=False)
    return history

def build_orders(records,history,bom,mapping,radio_mappings,processed,output):
    hist_machines=history.groupby('odp',sort=False).machine_code.agg(lambda x:sorted(set(x))).to_dict()
    masters=set(bom.machine_code)
    decoded={}
    decode_issues=[]
    for code in sorted(set(history.machine_code)|masters):
        try:
            decoded[code]=decode_machine(code,mapping)
        except ValueError as exc:
            decode_issues.append(dict(machine_code=code,error=str(exc)))
    write_csv(pd.DataFrame(decode_issues,columns=['machine_code','error']),processed/'machine_decode_issues.csv')
    by_odp={}
    for r in records:
        by_odp.setdefault(r['odp'],[]).append(r)
    rows=[]
    for odp in sorted(set(hist_machines)|set(by_odp)):
        pdfs=by_odp.get(odp,[])
        # Prefer the requested template only if duplicate source files represent the same order.
        pdfs=sorted(pdfs,key=lambda r:(r['ocl_format']!='new',r['file']))
        r=pdfs[0] if pdfs else None
        codes=hist_machines.get(odp,[])
        code=codes[0] if len(codes)==1 else ''
        model=selected_model(r) if r else ''
        dims=model_dimensions(model)
        explicit_g2=bool(re.search(r'\bG\s*2\b',model,re.I))
        header_g2=bool(r and re.search(r'(?im)^(?:order check list|VS)[^\n]{0,80}\bG\s*2\b',r['first_page_text']))
        family='G2' if explicit_g2 or (not model and header_g2) else ('G1.5' if dims or code in masters else 'UNKNOWN')
        family_source='selected_ocl_model' if model else ('ocl_header' if header_g2 else 'exact_history_machine' if code in masters else 'unknown')
        steam=radio_value(r,'Steam feeding',radio_mappings) if r else ''
        utility=radio_value(r,'Group1',radio_mappings) if r else ''
        machine_source='history_exact' if code else ''
        if not code and not codes and dims and steam and utility and family=='G1.5':
            matches=[c for c,d in decoded.items() if c in masters and
                     (d['capacity_stu'],d['doors'],d['steam'],d['utility'])==(*dims,steam,utility)]
            if len(matches)==1:
                code=matches[0]
                machine_source='unique_exact_master_attributes_from_ocl'
        conflicts=[]
        if len(codes)>1:
            conflicts.append('multiple_history_machine_codes')
        if dims and code in decoded:
            d=decoded[code]
            if dims!=(d['capacity_stu'],d['doors']):
                conflicts.append('ocl_model_vs_history')
            if steam and steam!=d['steam']:
                conflicts.append('ocl_steam_vs_history')
            if utility and utility!=d['utility']:
                conflicts.append('ocl_utility_vs_history')
        if family=='G2' and code in masters:
            conflicts.append('ocl_G2_vs_G1.5_history')
        if len(pdfs)>1:
            conflicts.append('multiple_ocl_files_requires_review')
        reason=[]
        if not r: reason.append('no_ocl')
        elif r['ocl_format']!='new': reason.append('ocl_'+r['ocl_format'])
        if family!='G1.5': reason.append('family_'+family)
        if not codes: reason.append('no_history')
        if code not in masters: reason.append('no_exact_master')
        # Rule derivation requires an actual selected model, never just an empty template.
        if r and r['ocl_format']=='new' and not dims: reason.append('selected_model_unresolved')
        if conflicts: reason.extend(conflicts)
        date=''
        if r:
            from .ocl import get_named
            raw_date=get_named(r['fields'],'Date')
            # Ambiguous locale-dependent dates remain raw in the OCL table.
            for fmt in ('%d.%m.%Y','%Y-%m-%d'):
                import datetime
                try:
                    date=datetime.datetime.strptime(raw_date,fmt).date().isoformat()
                    break
                except ValueError:
                    pass
        rows.append(dict(odp=odp,machine_code=code,model_family=family,
                         ocl_file=r['file'] if r else '',ocl_format=r['ocl_format'] if r else '',
                         in_history=bool(codes),master_bom_available=code in masters,order_date=date,
                         family_source=family_source,machine_code_source=machine_source,
                         selected_ocl_model=model,usable=not reason,exclusion_reason=';'.join(reason),
                         consistency_issues=';'.join(conflicts)))
    orders=pd.DataFrame(rows)
    # Any machine containing an unresolvable source relationship is withheld, never repaired by code search.
    from .validate import validate_tree
    issues=validate_tree(bom)
    if len(issues):
        bad=set(bom.loc[bom.occurrence_id.isin(issues.occurrence_id),'machine_code'])
        mask=orders.machine_code.isin(bad)
        orders.loc[mask,'usable']=False
        orders.loc[mask,'exclusion_reason']+=';master_structure_issues'
    write_csv(orders,processed/'orders.csv')
    usable=orders[orders.usable]
    all_three=orders.ocl_format.eq('new') & orders.in_history & orders.master_bom_available & orders.model_family.eq('G1.5')
    metrics=[('OCL PDFs',len(records)),('OCL OdPs',len(by_odp)),('History OdPs',len(hist_machines)),
             ('Union OdPs',len(orders)),('New OCL + history + exact G1.5 master',int(all_three.sum())),
             ('Usable after consistency checks',len(usable)),('Usable machine codes',usable.machine_code.nunique())]
    lines=['# Phase 1 – Auftragsabdeckung','',md_table(pd.DataFrame(metrics,columns=['metric','count'])),'',
           'Die letzte Nummer des OCL-Dateinamens wird als Text-OdP verwendet. Maschinen werden über den exakten Historiencode mit dem Master verbunden. Keine unscharfen, revidierten oder umformatierten Maschinencodes. Für Aufträge ohne Historie ist nur ein eindeutiger Attributabgleich mit einem existierenden Master erlaubt; diese Aufträge sind nicht für Regelfindung nutzbar.','',
           'Regelfindung erfordert zusätzlich ein eindeutig ausgewähltes G1.5-OCL-Modell ohne Konflikt mit Historie/Versorgung/Technikseite. Unbekannte/gescannte Formate bleiben ausgeschlossen. Modellfamilie aus Historie wird als solche gekennzeichnet und ersetzt keine OCL-Auswahl.','',
           '## Ausschlussgründe (kombiniert)','',md_table(orders.exclusion_reason.replace('','usable').value_counts().rename_axis('reason').reset_index(name='orders'),200),'',
           '## Nutzbare OdPs','',md_table(usable[['odp','machine_code','selected_ocl_model','order_date']],len(usable)),'',
           'Vollständige Schlüsseltabelle: data/processed/orders.csv. Leeres order_date bedeutet nicht eindeutig normalisierbares oder nicht vorhandenes Datum; Jahreszahlen aus OdPs werden nicht als echtes Datum ausgegeben.']
    (output/'01_order_coverage.md').write_text('\n'.join(lines),encoding='utf-8')
    return orders
