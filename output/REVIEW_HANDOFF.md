# Review-Übergabe – Run 1

## 1. Vorgeschlagene Workbook-Struktur

Für den späteren Konfigurator: README, INPUT_CONFIG, RULES_ENGINE, VALIDATIONS, BOM_RESULT. Jetzt geliefert: 04_diff_summary.xlsx mit README, Per order, Per component, HISTORY_ONLY, Revision differences, Branch variation, OCL contingency und Top 20 candidates.

## 2. Worksheet-/Tabellen-/Spaltenzuordnung

Quellen und Kopfzeilen: 00_data_inventory.md. Orders: orders.csv. OCL: ocl_long.csv / ocl_wide.csv. Master: master_bom.parquet; eindeutiges Vorkommen statt Materialcode als Schlüssel. Cusano: Gruppen-/Variantenkandidaten je Eltern-/Kindbeziehung.

## 3. Logik für Basis- und Multilevel-BOM

Level-0-Zeilen begrenzen den exakten Maschinenblock. Elternpfade entstehen ausschließlich aus der Quellreihenfolge und Ebenen; explizite Padre-Codes werden dagegen geprüft. Jede Eltern-/Kindposition erhält eine eigene occurrence_id. Eindeutige belegte Gruppenauswahl kann Teilbäume entfernen; ohne Wahl bleibt die Baseline offen. Keine final konfigurierte BOM in Run 1.

## 4. Logik der anfänglichen Regelableitung

Exakte Code-Differenzen und vorkommensbezogene Provenienz zeigen Kandidaten. H-Revisionskandidaten werden separat abgeglichen. Top-20-Kontingenztabellen sind nach Maschine geschichtet und enthalten Fehlwerte explizit. Regelableitung selbst erst Phase 5, nach Review der Gruppenwahl und der OCL-Feldbedeutungen.

## 5. README für Anwender

Siehe output/README.md für Installation, CLI, Ergebnislesen und Datenpflege. Quellen bleiben unverändert; Caches sind quellhashgebunden. Keine operative Konfiguration und keine VBA-Logik in Run 1.

## 6. Annahmen

Siehe ASSUMPTIONS.md, insbesondere strikte OCL-Vorlage, exakte Maschinencodes, provisorischer Tp-Phantomtyp und noch ungefilterte Gruppenalternativen.

## 7. Manuell zu verifizieren / geringe Sicherheit

Siehe OPEN_QUESTIONS.md und ocl_parse_issues.csv. Priorität: Scans/fehlende Auswahlwerte; OCL/Historien-Konflikte; GR-/VARIANTE-Zuordnung; widersprüchliche Negativmengen-/Zwischeneltern-Regeln; Revisionssuffixe. Es gibt noch keine freigegebenen HIGH-/MEDIUM-Regeln.

## Kennzahlen

| metric | value |
| --- | --- |
| usable_orders | 50 |
| usable_machines | 27 |
| BOTH | 13364 |
| MASTER_ONLY | 16265 |
| HISTORY_ONLY | 3052 |
| master_only_share | 0.5489554153025752 |
| mean_jaccard_pct | 41.135200000000005 |
| revision_candidates | 1213 |
| varying_components | 407 |
| within_machine_varying_components | 353 |
| baseline | unfiltered unless explicit selections provided |

## Nächster freizugebender Durchlauf

Phasen 5–7: nachvollziehbare Tabellenregeln je Vorkommen, protokollierter Motor und Leave-one-out-Backtest ohne Leakage. Der Konfigurator und die Excel-UI folgen erst danach.