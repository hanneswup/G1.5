"""Export evidence and missing prerequisites for the entire exact VS08 family.

This is an evidence audit, not an inferred configurator or an engineering release.
"""
from pathlib import Path
import json
import sys

import pandas as pd

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / 'src'))
from loris.input_packages import load_learning_inputs
from loris.forward import COLUMNS, mapping_digest


def main():
    master = pd.read_parquet(ROOT / 'data/processed/master_bom.parquet')
    orders, fields, history = load_learning_inputs(ROOT)
    rules = pd.read_csv(ROOT / 'validator/forward_mappings.csv', dtype=str, keep_default_na=False)
    profiles = json.loads((ROOT / 'validator/forward_profiles.json').read_text(encoding='utf-8'))
    # VS080 is intentionally excluded: it has no confirmed alias relationship.
    def in_scope(value):
        return str(value).startswith('VS08') and not str(value).startswith('VS080')
    models = sorted({str(v) for frame in (master, orders, rules)
                     for v in frame.machine_code if in_scope(v)} |
                    {p['machine_code'] for p in profiles if in_scope(p.get('machine_code', ''))})
    coverage, positions, candidates, blockers = [], [], [], []
    for model in models:
        m = master[master.machine_code.eq(model)]
        o = orders[orders.machine_code.eq(model)]
        h = history[history.machine_code.eq(model)]
        r = rules[rules.machine_code.eq(model)]
        approved = r[r.approval.eq('APPROVED') & r.evidence.str.strip().ne('')]
        ps = [p for p in profiles if p.get('machine_code') == model]
        released = [p for p in ps if p.get('approval') == 'APPROVED'
                    and str(p.get('approved_by', '')).strip() and str(p.get('evidence', '')).strip()
                    and p.get('mapping_sha256') == mapping_digest(r[r.revision.eq(p.get('revision'))])]
        usable = o[o.usable.astype(str).str.lower().eq('true')]
        coverage.append(dict(machine_code=model, master_occurrences=len(m),
            available_orders=len(o), usable_ocl_orders=len(usable),
            history_orders=h.odp.nunique(), approved_mapping_rows=len(approved),
            released_profile_snapshots=len(released),
            status='CONFIGURATION_VALIDATION_REQUIRED' if released and len(approved) else 'INCOMPLETE'))
        reasons = ['All configurations require an explicit option domain and valid combination constraints; historical orders do not prove exhaustive coverage.']
        if m.empty:
            reasons.append('No exact master BOM available.')
        if usable.empty:
            reasons.append('No usable OCL order available for this exact model.')
        if approved.empty:
            reasons.append('No evidenced approved OCL-to-occurrence rules available.')
        if not released:
            reasons.append('No approved completeness profile bound to the current mapping snapshot.')
        for reason in reasons:
            blockers.append(dict(machine_code=model, reason=reason))
        groups = {str(code): group for code, group in m.groupby('code', sort=False)}
        for row in h.to_dict('records'):
            matches = groups.get(str(row['code']))
            count = 0 if matches is None else len(matches)
            candidates.append(dict(machine_code=model, odp=row['odp'], code=row['code'],
                historical_qty=row['qty'], master_candidate_count=count,
                candidate_occurrences='' if matches is None else ';'.join(matches.occurrence_id),
                match_status='UNMATCHED' if not count else 'UNIQUE_CODE_CANDIDATE' if count == 1 else 'AMBIGUOUS',
                approval='UNCONFIRMED'))
        for row in m.to_dict('records'):
            row['rule_coverage'] = 'REQUIRES_CONDITION_AND_CONFIGURATION_REVIEW'
            row['approved_exact_occurrence_rules'] = int(approved.occurrence_id.eq(row['occurrence_id']).sum())
            positions.append(row)
    target = ROOT / 'output/exports/VS08_Ableitbarkeit'
    target.mkdir(parents=True, exist_ok=True)
    selected_orders = orders[orders.machine_code.isin(models)]
    tables = dict(Model_coverage=pd.DataFrame(coverage), Blockers=pd.DataFrame(blockers),
                  Master_occurrences=pd.DataFrame(positions), Historical_candidates=pd.DataFrame(candidates),
                  Orders=selected_orders, OCL_values=fields[fields.odp.isin(selected_orders.odp)],
                  Mapping_rules=rules[rules.machine_code.isin(models)][COLUMNS])
    output = target / 'VS08_Ableitbarkeit.xlsx'
    with pd.ExcelWriter(output, engine='openpyxl') as writer:
        for name, frame in tables.items():
            frame.to_csv(target / f'{name}.csv', index=False, encoding='utf-8-sig')
            frame.to_excel(writer, sheet_name=name, index=False)
            sheet = writer.sheets[name]
            sheet.freeze_panes = 'A2'
            sheet.auto_filter.ref = sheet.dimensions
            for column in sheet.columns:
                sheet.column_dimensions[column[0].column_letter].width = 26
            for row in sheet:
                for cell in row:
                    if isinstance(cell.value, str):
                        cell.data_type = 's'
    notes = '''# VS08: vollständige Ableitung

Ziel ist eine aus der OCL abgeleitete BOM für jede zulässige VS08-Konfiguration.
Die Auswertung umfasst alle in den vorhandenen Daten exakt benannten VS08-Modelle.
VS080 wird mangels bestätigter Gleichwertigkeit separat behandelt.

Die Excel-Datei enthält Modellabdeckung, konkrete Lücken, jede Masterposition,
historische Materialkandidaten sowie verfügbare OCL-Werte und Regeln.
Ein eindeutiger Materialcode ist nur ein Positionskandidat, kein Einbaunachweis.
Historische Mengen sind unverändert; negative Mengen werden nicht verrechnet.
Rohwerte aus OCL-Extraktionen gelten nicht automatisch als bestätigte Auswahl.

100 Prozent bedeutet für jede zulässige Konfiguration: alle Positionen,
Materialien, Mengen, Einheiten, Elternbeziehungen und Alternativen stimmen mit
einer unabhängig geprüften Soll-BOM überein. Ein Nachbau einer Referenz oder
reine Materialcode-Abdeckung weist das nicht nach.

Erforderliche Arbeit:
1. Zulässige Optionen, Werte, Kombinationen und technische Revisionen je Modell festlegen.
2. OCL-Auswahlen mit belegten Bedingungen auf Masterpositionen abbilden.
3. Basisumfang, Alternativen und zusätzliche Optionen mit Hierarchie und Mengen klären.
4. Fehlende und mehrdeutige historische Positionen anhand technischer Belege auflösen.
5. Vollständigkeitsprofile und unabhängige Soll-BOMs für die Konfigurationen prüfen.
6. Die Vorwärtsableitung gegen diese Soll-BOMs vergleichen und offene Abweichungen schließen.

Der Bericht vergibt keine technische Freigabe und weist keinen Prozentwert aus,
solange die vollständige Menge zulässiger Konfigurationen und ihre Soll-BOMs fehlen.
Reproduktion: `python audit_vs08_derivability.py`.
'''
    (target / 'README.md').write_text(notes, encoding='utf-8')
    print(tables['Model_coverage'].to_string(index=False))
    print(f'Export: {output}')


if __name__ == '__main__':
    main()
