"""Review-run orchestration. All data products stay in output/ and data/processed/."""
from pathlib import Path
import json
import sys
import platform
import importlib.metadata
import pandas as pd
from .io import (discover, read_specification, inventory, cached_excel, write_csv,
                 write_json, verify_sources, md_table)
from .decode import export_mapping
from .master_bom import normalize_master, run_master
from .ocl import scan_pdfs, export_catalog, extract_ocl
from .orders import load_history, build_orders
from .analysis import run_diff

ASSUMPTIONS = [
    ('A01','Dateisuche','Die gleichnamigen OCLs im Stamm sind frühere Kopien; für Aufträge ist ausschließlich der OCL-Unterordner unter 00_INPUT Documents maßgeblich. Alle Kopien bleiben im Inventar.'),
    ('A02','Format','Nur Available options checklist plus Steelco im extrahierbaren ersten Seitenkopf wird als new akzeptiert. Andere Order-check-list-Vorlagen werden als old protokolliert; Scans ohne bestätigten Kopf als unknown. old bedeutet hier nicht zugelassene Vorlage, unabhängig vom Jahr.'),
    ('A03','Modellfamilie','Ausgewähltes Unit-model-Feld hat Vorrang. Abwesenheit von G2 im gesamten PDF beweist nicht G1.5. Historien-/Masterzuordnung wird separat als Herkunft ausgewiesen.'),
    ('A04','Maschinencodes','Kapazitätssegment hat in realen Quellen 2 oder 3 Stellen. Codes bleiben wörtlich erhalten; keinerlei 040→04 oder 080→08 Alias beim Masterabgleich. Der dreistellige Segmentwert wird nur zur Anzeige durch 10 geteilt.'),
    ('A05','Typen','Tp wird als Typ des aktuellen Materials gelesen; Tp=0 markiert dieses Vorkommen provisorisch als Phantom. parent_type stammt vom unmittelbaren strukturellen Elternknoten. Keine weiteren Typen werden ohne Definition als Phantom gewertet.'),
    ('A06','Gruppen','Cusano wird über Eltern-/Kind-/Sequenzdaten verbunden. Keine Vervielfachung oder implizite Wahl aus mehreren Varianten. Ohne belegte Auftragsauswahl ist die Baseline ungefilterte Obermenge; Gruppe ist kein OCL-Wert, solange keine belegte Zuordnung existiert.'),
    ('A07','Historie','Historische Code-Präsenz ist Ground Truth für den Codevergleich, keine belegte Zuordnung zu einem bestimmten Mastervorkommen. Mengen werden nicht für eine automatische Zweigwahl verwendet.'),
    ('A08','H-Revisionen','Gemäß Auftrag gilt das letzte alphabetische Zeichen eines H-Codes als Revision; mehrteilige Endungen wie CS oder CZ können zusätzliche Fertigungskennzeichen enthalten und werden nur als Revisionskandidaten gewertet.'),
    ('A09','Negativmengen','In Run 1 nur zählen und belegen; weder globale Code-Löschung noch Ausführung der widersprüchlichen Negativmengenregeln. Spätere Verarbeitung pro Vorkommen.'),
    ('A10','OCL-Werte','Fehlendes /V bleibt unbekannt; /DV allein wird nicht als Kundenwahl übernommen. Gespeicherte /V-Defaults können unbestätigte Standards sein. Roh-Checkboxen werden nicht semantisch geraten.'),
    ('A11','Datum','Nur eindeutig formatierte DD.MM.YYYY oder YYYY-MM-DD werden für order_date normalisiert; locale-abhängige oder ungültige Daten bleiben als Rohwert in ocl_long.csv. Keine Erfindung von Monats-/Tageswerten aus OdP.'),
    ('A12','Regellücke','MASTER_ONLY und HISTORY_ONLY sind diagnostische Code-/Auftragsdifferenzen, keine Fehlerquote eines fertigen Konfigurators. Die Baseline enthält ungelöste Alternativen, Strukturknoten und Versionsunterschiede.'),
    ('A13','OCR/Markdown','Die frühere OCR-Konvertierung dient nur als Format-/Feld-Fallback. Kein OCR-Neulauf und keine LLM-Auswertung von BOM-Inhalten. Unlesbare Auswahlwerte werden protokolliert.'),
]
QUESTIONS = [
    ('Q01','HIGH','Welche Available-options-checklist-Revisionen sind zugelassen? Sollen auch die neueren Order check list VS … Rev.04 oder VS1/VS2-Formate einbezogen werden? Der aktuelle Durchlauf folgt dem angegebenen Kopf strikt.'),
    ('Q02','HIGH','Bitte bestätigte Zuordnung OCL-Auswahl → AS400 GR / VARIANTE / Variables bereitstellen. Welche Alternativgruppen sind gegenseitig ausschließend? Welche Gruppen sind additiv?'),
    ('Q03','HIGH','Bedeutet Tp den Materialtyp des Kindes? Ist ausschließlich 0 Phantom oder welche weiteren Typen sind Linking-Knoten? Was bedeuten Ta/Tg?'),
    ('Q04','HIGH','Negativmengenabschnitt: Punkt 1/5 und DO NOT verlangen vorkommensbezogene Wirkung; Punkt 2/3 können dagegen globale Wirkung bedeuten. Bitte Vorrang der vorkommensbezogenen Interpretation bestätigen.'),
    ('Q05','HIGH','Nicht-Phantom-Zwischeneltern dürfen laut eigener Regel nicht automatisch ergänzt werden, später wird ihre Wiedereinfügung verlangt. Unter welchen Bedingungen ist ein fehlender Nicht-Phantom-Elternknoten gültig?'),
    ('Q06','MEDIUM','Decodifica M/C statt Legenda EV/EI, fehlendes P und fehlendes S/D: bitte Decodifica als verbindliches Mapping bestätigen.'),
    ('Q07','HIGH','Welche HISTORY_ONLY-Materialien sind durch historische Revisionen/Masteränderungen erklärt und welche benötigen eine fehlende offizielle Masterbeziehung? Bitte keine künstlichen Elternbeziehungen aus der Historie ableiten.'),
    ('Q08','MEDIUM','Sind Endungen CS/CZ/CX bei H-Codes wirklich letzte-Buchstabe-Revisionen oder Fertigungs-/Zeichnungssuffixe? Eine explizite Revisionsstammtabelle wäre belastbarer.'),
    ('Q09','HIGH','Für gescannte/fehlende OCL-Auswahlwerte bitte ausfüllbare PDFs oder geprüfte Selektionstabellen bereitstellen. Dürfen gespeicherte Formular-Standardwerte als bestätigte Kundenwahl gelten?'),
    ('Q10','MEDIUM','Wie werden Auftragsdatum und Master-Gültigkeitsdatum genutzt? Die Historie liefert kein echtes Datum; eine zeitbezogene Backtest-Auswertung erfordert belastbare Datumswerte.'),
    ('Q11','MEDIUM','Sind vs080- und vs08-Master eigene technische Varianten oder Aliase? Bis zur Bestätigung bleiben sie getrennt. Kein Treffer wird durch Normalisierung erzwungen.'),
    ('Q12','MEDIUM','Die Validierungsdatei VS08PVD_0I03.xlsx enthält gecachte NO BOM/#REF!-Werte. Sie dient als Fehlerreferenz, nicht als Ground Truth für automatisch generierte Ergebnisse.'),
]

def documentation(paths,root,processed,output):
    (output/'ASSUMPTIONS.md').write_text('# Annahmen – Run 1\n\n'+md_table(pd.DataFrame(ASSUMPTIONS,columns=['id','topic','assumption']),100)+'\n',encoding='utf-8')
    (output/'OPEN_QUESTIONS.md').write_text('# Fragen an Steelco – vor Phasen 5–7 prüfen\n\n'+md_table(pd.DataFrame(QUESTIONS,columns=['id','priority','question']),100)+'\n',encoding='utf-8')
    (output/'README.md').write_text('''# Loris Box – Review Run 1

Status: Datenanalyse und Baselinevergleich, Phasen 0–4. Noch kein operativer Konfigurator und keine abgeleiteten Regeln.

Vom Projektstamm aus:

```powershell
python -m pip install -r requirements.txt
python run_pipeline.py --phase 4
python -m pytest -q
```

`--phase N` führt die Voraussetzungen und Phasen 0 bis N aus. `--refresh` verwirft gültige Extraktionscaches. Quelldateien bleiben unverändert; Quellhashes werden vor/nach dem Lauf verglichen. Ergebnisse stehen in `output/`, Zwischenstände und belegte Zuordnungen in `data/processed/`.

Für die fachliche Review zuerst `01_order_coverage.md`, `03_master_bom_profile.md`, `04_findings.md` und `04_diff_summary.xlsx` lesen. `00_data_inventory.md` erklärt Dateizuordnung und Schlüsselspalten. `02_ocl_quality.md` zeigt Fehlwerte/Parsergrenzen. `ASSUMPTIONS.md` und `OPEN_QUESTIONS.md` enthalten Entscheidungen zur Bestätigung.

Codes und OdPs sind Text. Beim externen Öffnen einer CSV in Excel den Importdatentyp Text verwenden; für eine typsichere Ansicht die XLSX-Datei nutzen. CSV speichert keine Excel-Zelltypen.

Die Baseline ist ohne belegte Gruppenauswahl eine Obermenge. `data/processed/order_group_selections.csv` erlaubt explizite belegte Auswahlen (`odp,group,variant,evidence`). Hier sind standardmäßig keine Wahlen eingetragen. Fehlende Auswahl ist niemals eine Abwahl.

`master_bom.parquet` enthält die offiziellen Vorkommen samt Quellzeile, exaktem Elternpfad, Reihenfolge und Cusano-Kandidaten. `diff.csv` vergleicht exakte Codes, hält aber alle Vorkommens-IDs/Elterncodes fest. Revisionskandidaten stehen getrennt in `revision_differences.csv`.

OCL-Formularfeldkatalog und Radiowert-Mapping stehen als CSV in `data/processed/`. Rohe Formularkontrollen sind REVIEW und haben noch keine fachliche Regelbedeutung. Keine automatischen Rule-Confidence-Levels wurden berechnet; HIGH/MEDIUM/REVIEW und Aktionslogs entstehen erst in Run 2.

Phase 5: Regeln auf Vorkommen ableiten und Datenlücken klären. Phase 6: deterministischen Motor mit Entscheidungslog bauen. Phase 7: Leave-one-out und vollständige Strukturvalidierung. Phase 8 ist die nachgelagerte Excel-Oberfläche. Bis zur Freigabe gibt es keine Konfigurieren-Schaltfläche.
''',encoding='utf-8')
    versions={'python':sys.version,'platform':platform.platform()}
    for package in ('pandas','openpyxl','pypdf','pdfplumber','pyarrow','pytest'):
        versions[package]=importlib.metadata.version(package)
    write_json(output/'environment.json',versions)
    (output/'specification_text.txt').write_text(read_specification(paths['specification']),encoding='utf-8')
    (output/'SPEC_ACCEPTANCE.md').write_text('''# Abgleich mit verbindlicher Spezifikation – Run 1

Quelle: `01_Prompt/PROMPT CONFIGURATOR Rev. 01 EN.docx` (vollständig gelesen; Textkopie: specification_text.txt).

| Kriterium | Nachweis / aktueller Status |
| --- | --- |
| Offizieller AS400-Master als einzige Hierarchiequelle | master_bom.parquet; Quellzeile und Elternvorkommen erhalten |
| Reihenfolge, keine Waisen, verschiedene Vorkommen | validate_tree, master_tree_issues.csv; pytest |
| Codes als Text / führende Nullen | dtype=str beim Excel-/CSV-Lesen, Textzellen beim Excel-Export; pytest |
| Gruppen / Varianten / Variables | Cusano-Kandidaten angereichert; Wahl ohne belegte Zuordnung offen; keine stille Alternativentscheidung |
| Phantom-/Zwischeneltern-/Missing-child-Regeln | Profil in Run 1; Anwendung erst Phase 6, Widersprüche Q03/Q05 offen |
| Negative Mengen pro Vorkommen | Vollständige Profilierung; keine globale Löschung; Q04 vor Phase 6 klären |
| H-Revisionen | exakte Differenzen und Basiscode-Kandidaten getrennt |
| Keine Änderungen an Quellen | SHA-256-Inventar und Abschlussprüfung |
| Keine erfundenen Beziehungen / keine hartcodierten Komponenten | nur Original-Master und Beziehungskandidaten; keine Material-Regeln im Code |
| Erfolgskriterien für operativen Konfigurator | noch nicht erfüllt/beansprucht: ausdrücklich späterer Run 2 |
| G2-UX / Auswahlspalte N | Referenzdatei inventarisiert; keine G2-Regeln als G1.5 übernommen; Umsetzung Phase 8 |
| Erwartetes Antwortformat Punkte 1–7 | output/REVIEW_HANDOFF.md |

Abweichungen werden offengelegt und nicht mit geratenen Daten überbrückt. Run 1 endet nach Phase 4.
''',encoding='utf-8')

def handoff(summary,output):
    lines=['# Review-Übergabe – Run 1','',
        '## 1. Vorgeschlagene Workbook-Struktur','',
        'Für den späteren Konfigurator: README, INPUT_CONFIG, RULES_ENGINE, VALIDATIONS, BOM_RESULT. Jetzt geliefert: 04_diff_summary.xlsx mit README, Per order, Per component, HISTORY_ONLY, Revision differences, Branch variation, OCL contingency und Top 20 candidates.','',
        '## 2. Worksheet-/Tabellen-/Spaltenzuordnung','',
        'Quellen und Kopfzeilen: 00_data_inventory.md. Orders: orders.csv. OCL: ocl_long.csv / ocl_wide.csv. Master: master_bom.parquet; eindeutiges Vorkommen statt Materialcode als Schlüssel. Cusano: Gruppen-/Variantenkandidaten je Eltern-/Kindbeziehung.','',
        '## 3. Logik für Basis- und Multilevel-BOM','',
        'Level-0-Zeilen begrenzen den exakten Maschinenblock. Elternpfade entstehen ausschließlich aus der Quellreihenfolge und Ebenen; explizite Padre-Codes werden dagegen geprüft. Jede Eltern-/Kindposition erhält eine eigene occurrence_id. Eindeutige belegte Gruppenauswahl kann Teilbäume entfernen; ohne Wahl bleibt die Baseline offen. Keine final konfigurierte BOM in Run 1.','',
        '## 4. Logik der anfänglichen Regelableitung','',
        'Exakte Code-Differenzen und vorkommensbezogene Provenienz zeigen Kandidaten. H-Revisionskandidaten werden separat abgeglichen. Top-20-Kontingenztabellen sind nach Maschine geschichtet und enthalten Fehlwerte explizit. Regelableitung selbst erst Phase 5, nach Review der Gruppenwahl und der OCL-Feldbedeutungen.','',
        '## 5. README für Anwender','',
        'Siehe output/README.md für Installation, CLI, Ergebnislesen und Datenpflege. Quellen bleiben unverändert; Caches sind quellhashgebunden. Keine operative Konfiguration und keine VBA-Logik in Run 1.','',
        '## 6. Annahmen','',
        'Siehe ASSUMPTIONS.md, insbesondere strikte OCL-Vorlage, exakte Maschinencodes, provisorischer Tp-Phantomtyp und noch ungefilterte Gruppenalternativen.','',
        '## 7. Manuell zu verifizieren / geringe Sicherheit','',
        'Siehe OPEN_QUESTIONS.md und ocl_parse_issues.csv. Priorität: Scans/fehlende Auswahlwerte; OCL/Historien-Konflikte; GR-/VARIANTE-Zuordnung; widersprüchliche Negativmengen-/Zwischeneltern-Regeln; Revisionssuffixe. Es gibt noch keine freigegebenen HIGH-/MEDIUM-Regeln.','',
        '## Kennzahlen','',md_table(pd.DataFrame([dict(metric=k,value=v) for k,v in summary.items()]),100),'',
        '## Nächster freizugebender Durchlauf','',
        'Phasen 5–7: nachvollziehbare Tabellenregeln je Vorkommen, protokollierter Motor und Leave-one-out-Backtest ohne Leakage. Der Konfigurator und die Excel-UI folgen erst danach.']
    (output/'REVIEW_HANDOFF.md').write_text('\n'.join(lines),encoding='utf-8')

def run(root: Path, phase: int, refresh=False):
    processed=root/'data'/'processed'; output=root/'output'
    processed.mkdir(parents=True,exist_ok=True); output.mkdir(exist_ok=True)
    paths=discover(root)
    # Binding specification is read before inspecting or transforming domain data.
    spec=read_specification(paths['specification'])
    for heading in ('MULTILEVEL BOM CONSTRUCTION PRINCIPLES','Mandatory consistency checks',
                    'SUCCESS CRITERIA','DO NOT','EXPECTED RESPONSE FORMAT'):
        if heading not in spec:
            raise ValueError(f'Binding specification missing section: {heading}')
    documentation(paths,root,processed,output)
    print('Phase 0: inventory',flush=True)
    inventory(root,paths,processed,output)
    summary={}
    if phase>=1:
        print('Phase 1: order keys and PDF source coverage',flush=True)
        mapping=export_mapping(paths['machine_mapping'],processed)
        history=load_history(paths,processed,refresh)
        raw=cached_excel(paths['master'],'Output',processed/'master_source.parquet',refresh)
        master=normalize_master(raw)
        records=scan_pdfs(root,processed,output,refresh)
        catalog,radios=export_catalog(records,processed)
        orders=build_orders(records,history,master,mapping,radios,processed,output)
    if phase>=2:
        print('Phase 2: fixed-field OCL extraction',flush=True)
        ocl_long,ocl_wide=extract_ocl(records,root,orders,processed,output)
    if phase>=3:
        print('Phase 3: complete master tree and group provenance',flush=True)
        master=run_master(paths,processed,output,refresh)
        orders=build_orders(records,history,master,mapping,radios,processed,output)
    if phase>=4:
        print('Phase 4: baseline differences and descriptive associations',flush=True)
        summary=run_diff(orders,master,history,ocl_wide,processed,output)
        handoff(summary,output)
    print('Verifying source hashes',flush=True)
    n=verify_sources(root,processed)
    write_json(output/'run_status.json',dict(completed_through_phase=phase,sources_verified=n,
                 source_changes=0,phases_5_to_8_executed=False,metrics=summary))
    print('COMPLETE',json.dumps(summary,ensure_ascii=False),flush=True)
