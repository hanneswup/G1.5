"""Phase 4 reports: descriptive differences, not derived configuration rules."""
from collections import defaultdict
import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill
from openpyxl.utils import get_column_letter
from .baseline import filter_baseline
from .diff import compare_codes, revision_differences
from .io import write_csv, md_table, write_json

def export_workbook(path,tables):
    wb=Workbook()
    wb.remove(wb.active)
    for name,frame in tables.items():
        ws=wb.create_sheet(name)
        ws.freeze_panes='A2'
        ws.append(list(frame.columns))
        for row in frame.itertuples(index=False,name=None):
            ws.append([v.item() if hasattr(v,'item') else v for v in row])
        for cell in ws[1]:
            cell.font=Font(bold=True,color='FFFFFF')
            cell.fill=PatternFill('solid',fgColor='24476B')
        ws.auto_filter.ref=ws.dimensions
        text_columns=[i+1 for i,c in enumerate(frame.columns) if c in ('odp','code','machine_code','code_base','revision')
                      or 'occurrence' in c or 'parent_code' in c or c.startswith('code_')]
        for i in text_columns:
            for cells in ws.iter_rows(min_row=2,min_col=i,max_col=i):
                cells[0].number_format='@'
                if isinstance(cells[0].value,str):
                    cells[0].data_type='s'  # also prevent spreadsheet interpretation of source strings
        for i,c in enumerate(frame.columns,1):
            ws.column_dimensions[get_column_letter(i)].width=min(55,max(14,len(c)+3))
    wb.save(path)

def run_diff(orders,bom,history,ocl_wide,processed,output):
    usable=orders[orders.usable].copy()
    source_by_machine={m:g for m,g in bom.groupby('machine_code',sort=False)}
    history_by_order={o:g for o,g in history.groupby('odp',sort=False)}
    diffs,revisions,audits,metrics,branches=[],[],[],[],[]
    # Explicit per-order choices must be reviewed data, never reverse-engineered from installed codes here.
    selection_path=processed/'order_group_selections.csv'
    if not selection_path.exists():
        write_csv(pd.DataFrame(columns=['odp','group','variant','evidence']),selection_path)
    from .io import read_csv
    selections=read_csv(selection_path)
    for order in usable.itertuples():
        exact=source_by_machine[order.machine_code]
        selected=selections[selections.odp.eq(order.odp)]
        if selected.groupby('group').variant.nunique().gt(1).any():
            raise ValueError(f'Conflicting group selections for {order.odp}')
        if len(selected) and (selected.evidence.eq('').any() or selected['group'].eq('').any() or selected.variant.eq('').any()):
            raise ValueError(f'Group selections require group, variant and evidence for {order.odp}')
        choices=dict(zip(selected['group'],selected.variant))
        baseline,audit=filter_baseline(exact,choices)
        audit.insert(0,'odp',order.odp)
        audits.append(audit)
        h=history_by_order[order.odp]
        d=compare_codes(order.odp,baseline,h)
        diffs.append(d)
        revisions.append(revision_differences(order.odp,baseline,h))
        counts=d['class'].value_counts()
        both=int(counts.get('BOTH',0)); mo=int(counts.get('MASTER_ONLY',0)); ho=int(counts.get('HISTORY_ONLY',0))
        metrics.append(dict(odp=order.odp,machine_code=order.machine_code,BOTH=both,MASTER_ONLY=mo,HISTORY_ONLY=ho,
                            master_codes=both+mo,history_codes=both+ho,
                            overlap_pct=round(100*both/(both+mo+ho),2) if len(d) else 0,
                            history_covered_pct=round(100*both/(both+ho),2) if both+ho else 0,
                            master_only_pct=round(100*mo/(both+mo),2) if both+mo else 0,
                            baseline_status='explicit_group_selections' if choices else 'UNFILTERED_MASTER_UPPER_BOUND'))
        # Top-level branch statistics reflect code presence, not proof of installation of each occurrence.
        branch_for={}
        for r in baseline.itertuples():
            branch_for[r.occurrence_id]=r.occurrence_id if r.level<=1 else branch_for[r.parent_occurrence_id]
        b=baseline.copy()
        b['branch_occurrence_id']=b.occurrence_id.map(branch_for)
        dclass=d.set_index('code')['class'].to_dict()
        for branch,g in b[b.level.gt(0)].groupby('branch_occurrence_id',sort=False):
            codes=set(g.code)
            branch_row=b[b.occurrence_id.eq(branch)].iloc[0]
            installed=sum(dclass[c]=='BOTH' for c in codes)
            branches.append(dict(odp=order.odp,machine_code=order.machine_code,branch_occurrence_id=branch,
                                 branch_code=branch_row.code,occurrences=len(g),distinct_codes=len(codes),
                                 codes_present_in_history=installed,master_only_codes=len(codes)-installed,
                                 historical_code_share=installed/len(codes)))
    diff=pd.concat(diffs,ignore_index=True) if diffs else compare_codes('',bom.iloc[:0],history.iloc[:0])
    write_csv(diff,processed/'diff.csv')
    audit=pd.concat(audits,ignore_index=True) if audits else pd.DataFrame(columns=['odp','occurrence_id','include','reason'])
    write_csv(audit,processed/'baseline_filter_log.csv')
    rev=pd.concat(revisions,ignore_index=True) if revisions else pd.DataFrame(columns=['odp','code_base','code_master','code_history','status'])
    write_csv(rev,processed/'revision_differences.csv')
    per_order=pd.DataFrame(metrics,columns=['odp','machine_code','BOTH','MASTER_ONLY','HISTORY_ONLY','master_codes','history_codes',
                                          'overlap_pct','history_covered_pct','master_only_pct','baseline_status'])
    per_component=(pd.crosstab(diff.code,diff['class']).reindex(columns=['MASTER_ONLY','BOTH','HISTORY_ONLY'],fill_value=0).reset_index()
                   if len(diff) else pd.DataFrame(columns=['code','MASTER_ONLY','BOTH','HISTORY_ONLY']))
    per_component['eligible_orders']=per_component.MASTER_ONLY+per_component.BOTH
    per_component['variation_support']=per_component[['MASTER_ONLY','BOTH']].min(axis=1)
    lookup=diff.merge(usable[['odp','machine_code']],on='odp')
    within=lookup[lookup['class'].isin(['BOTH','MASTER_ONLY'])].groupby(['machine_code','code'])['class'].nunique()
    within_codes=set(within[within.gt(1)].index.get_level_values('code'))
    per_component['varies_within_machine']=per_component.code.isin(within_codes)
    top=per_component[per_component.variation_support.gt(0)].sort_values(
        ['varies_within_machine','variation_support','eligible_orders','code'],ascending=[False,False,False,True]).head(20)
    write_csv(per_order,processed/'diff_per_order.csv')
    write_csv(per_component,processed/'diff_per_component.csv')
    branch=pd.DataFrame(branches,columns=['odp','machine_code','branch_occurrence_id','branch_code','occurrences',
                                        'distinct_codes','codes_present_in_history','master_only_codes','historical_code_share'])
    write_csv(branch,processed/'diff_per_branch.csv')
    if len(branch):
        branch_profile=branch.groupby(['machine_code','branch_occurrence_id','branch_code']).agg(
            orders=('odp','nunique'),min_history_share=('historical_code_share','min'),
            max_history_share=('historical_code_share','max'),mean_history_share=('historical_code_share','mean')).reset_index()
        branch_profile['range']=branch_profile.max_history_share-branch_profile.min_history_share
        branch_profile=branch_profile.sort_values(['range','orders'],ascending=False)
    else:
        branch_profile=pd.DataFrame(columns=['machine_code','branch_occurrence_id','branch_code','orders','range'])
    write_csv(branch_profile,processed/'branch_variation.csv')
    contingency=[]
    wide=ocl_wide.set_index('odp') if 'odp' in ocl_wide else pd.DataFrame()
    field_catalog=read_csv(processed/'ocl_field_catalog.csv')
    field_semantics=field_catalog.set_index('field').interpretation.to_dict()
    for code in top.code:
        part=lookup[lookup.code.eq(code) & lookup['class'].isin(['BOTH','MASTER_ONLY'])]
        for field in wide.columns:
            # Customer/date/quantity do not constitute meaningful causal option conditions.
            if field in ('order_date','quantity') or field.startswith('form_price'):
                continue
            joined=part[['odp','machine_code','class']].copy()
            joined['value']=joined.odp.map(wide[field]).fillna('').replace('','__MISSING__')
            counts=joined.groupby(['machine_code','value','class']).size().unstack(fill_value=0)
            for (machine,value),r in counts.iterrows():
                contingency.append(dict(code=code,machine_code=machine,field=field,value=value,
                    BOTH=int(r.get('BOTH',0)),MASTER_ONLY=int(r.get('MASTER_ONLY',0)),
                    interpretation=field_semantics.get(field,'REVIEW'),
                    note='descriptive only; missing != No; stratified by exact machine'))
    contingencies=pd.DataFrame(contingency,columns=['code','machine_code','field','value','BOTH','MASTER_ONLY','interpretation','note'])
    write_csv(contingencies,processed/'ocl_component_contingencies.csv')
    history_only=lookup[lookup['class'].eq('HISTORY_ONLY')].copy()
    candidate_bases=set(zip(rev.odp,rev.code_history)) if len(rev) else set()
    history_only['revision_candidate']=[(r.odp,r.code) in candidate_bases for r in history_only.itertuples()]
    write_csv(history_only,processed/'history_only.csv')
    readme=pd.DataFrame([
        ('Scope','Run 1 / phases 0–4; diagnostic full-master comparison, no derived BOM or configuration rules.'),
        ('overlap_pct','100 * BOTH / (BOTH + MASTER_ONLY + HISTORY_ONLY), distinct exact codes (Jaccard).'),
        ('MASTER_ONLY','Potential rule/variant/phantom/date gap; not evidence that a code must be removed.'),
        ('HISTORY_ONLY','Missing exact master code; candidate H revisions remain separately classified.'),
        ('Group filter','No choices inferred from history. Explicit data/processed/order_group_selections.csv only.'),
        ('Occurrences','Code presence does not establish which of several master occurrences was installed.'),
        ('Correlations','Top 20 variable components; counts stratified by exact machine; no causal rules inferred.'),
    ],columns=['topic','meaning'])
    export_workbook(output/'04_diff_summary.xlsx',{
        'README':readme,'Per order':per_order,'Per component':per_component,
        'HISTORY_ONLY':history_only,'Revision differences':rev,'Branch variation':branch_profile,
        'OCL contingency':contingencies,'Top 20 candidates':top})
    total_mo=int(per_order.MASTER_ONLY.sum()) if len(per_order) else 0
    total_both=int(per_order.BOTH.sum()) if len(per_order) else 0
    total_ho=int(per_order.HISTORY_ONLY.sum()) if len(per_order) else 0
    summary=dict(usable_orders=len(usable),usable_machines=usable.machine_code.nunique(),
                 BOTH=total_both,MASTER_ONLY=total_mo,HISTORY_ONLY=total_ho,
                 master_only_share=total_mo/(total_mo+total_both) if total_mo+total_both else None,
                 mean_jaccard_pct=float(per_order.overlap_pct.mean()) if len(per_order) else None,
                 revision_candidates=len(rev),varying_components=len(per_component[per_component.variation_support.gt(0)]),
                 within_machine_varying_components=len(within_codes),baseline='unfiltered unless explicit selections provided')
    write_json(output/'run1_metrics.json',summary)
    lines=['# Phase 4 – Unterschiede und Regellücke','',
        f'{len(usable)} konsistent zugeordnete OdPs; {usable.machine_code.nunique()} exakte Maschinenmodelle.',
        f'Code-/Auftragspaare: BOTH {total_both:,}; MASTER_ONLY {total_mo:,}; HISTORY_ONLY {total_ho:,}.',
        f'MASTER_ONLY-Anteil am Master-Codebestand: {summary["master_only_share"]:.1%}.' if summary['master_only_share'] is not None else 'Keine belastbare Regellückenkennzahl mangels nutzbarer OdPs.',
        f'Mittlerer exakter Jaccard-Overlap: {summary["mean_jaccard_pct"]:.2f}%.' if len(usable) else '', '',
        '**Dies ist eine diagnostische Obermenge, keine gemessene Fehlerquote eines Konfigurators.** Ohne belastbare Auswahlwerte für AS400-Gruppen/Varianten bleiben alternative Masterzweige enthalten. MASTER_ONLY enthält auch Phantome, unterschiedliche historische Versionen und nicht benötigte Optionen. Die echte durch OCL-Regeln erklärbare Lücke ist erst nach fachlicher Zuordnung und Backtest bestimmbar.', '',
        f'{len(rev)} mögliche H-Revisionspaare separat markiert; exakte Codeklassen werden nicht durch Basiscode-Matches aufgehoben. Mengen werden in Run 1 profiliert, nicht global saldiert oder für die Code-Präsenzbewertung verrechnet.', '',
        '## Aufträge','',md_table(per_order,len(per_order)), '',
        '## Top 20 variierende Komponenten','',md_table(top,20),'',
        'variation_support = min(BOTH-Aufträge, MASTER_ONLY-Aufträge), nur innerhalb von Aufträgen, in deren Master das Material existiert. Innerhalb desselben exakten Maschinenmodells variierende Materialien werden bevorzugt. Wechsel zwischen Maschinen ist sonst ein Confounder.', '',
        '## Variierende Zweige','',md_table(branch_profile,20),'',
        'Zweigkennzahlen sind historischer Codeanteil je Level-1-Vorkommen. Ein historischer Code kann unter mehreren Eltern vorkommen; diese Anteile beweisen keine bestimmte Vorkommensauswahl.', '',
        '## Erste OCL-Zusammenhänge','',
        'Vollständige Kontingenztabellen der Top-20-Komponenten stehen in data/processed/ocl_component_contingencies.csv und im Excel-Blatt OCL contingency. Tabellen sind nach exaktem Maschinencode geschichtet. Fehlwerte bleiben __MISSING__, nicht No. Roh benannte Checkboxen benötigen eine Labelzuordnung. Es wurden keine Regeln, Signifikanz- oder Kausalitätsbehauptungen daraus erzeugt.', '',
        md_table(contingencies[contingencies.value.ne('__MISSING__')],50) if len(contingencies) else 'Keine auswertbaren Kontingenztabellen.', '',
        '## Vorschlag für Phasen 5–7','',
        '5: Gruppen-/Variantenwahl und noch rohe OCL-Kontrollen fachlich zuordnen; Regeln pro Vorkommen aus konsistenten Aufträgen ableiten. Varianten/Modelle stratifizieren, Fallzahlen und jüngste belastbare Historie ausweisen; unklare Regeln REVIEW.',
        '6: Festgelegte Reihenfolge der Konfigurationsschritte implementieren; Alternativen, negative Mengen und zulässige Zwischeneltern zuerst fachlich klären. Jede Änderung mit Vorkommens-ID und Begründung protokollieren.',
        '7: Leave-one-out ohne Testauftrags-Leakage durchführen; Strukturprüfungen auf allen Zweigen und Precision/Recall/F1 auf exakten Codes sowie Revisionsabweichungen getrennt berichten.', '',
        '**Run 1 endet hier. Phasen 5–8 sind nicht ausgeführt.**']
    (output/'04_findings.md').write_text('\n'.join(lines),encoding='utf-8')
    return summary
