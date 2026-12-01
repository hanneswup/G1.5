# Abgleich mit verbindlicher Spezifikation – Run 1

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
