# Annahmen – Run 1

| id | topic | assumption |
| --- | --- | --- |
| A01 | Dateisuche | Die gleichnamigen OCLs im Stamm sind frühere Kopien; für Aufträge ist ausschließlich der OCL-Unterordner unter 00_INPUT Documents maßgeblich. Alle Kopien bleiben im Inventar. |
| A02 | Format | Nur Available options checklist plus Steelco im extrahierbaren ersten Seitenkopf wird als new akzeptiert. Andere Order-check-list-Vorlagen werden als old protokolliert; Scans ohne bestätigten Kopf als unknown. old bedeutet hier nicht zugelassene Vorlage, unabhängig vom Jahr. |
| A03 | Modellfamilie | Ausgewähltes Unit-model-Feld hat Vorrang. Abwesenheit von G2 im gesamten PDF beweist nicht G1.5. Historien-/Masterzuordnung wird separat als Herkunft ausgewiesen. |
| A04 | Maschinencodes | Kapazitätssegment hat in realen Quellen 2 oder 3 Stellen. Codes bleiben wörtlich erhalten; keinerlei 040→04 oder 080→08 Alias beim Masterabgleich. Der dreistellige Segmentwert wird nur zur Anzeige durch 10 geteilt. |
| A05 | Typen | Tp wird als Typ des aktuellen Materials gelesen; Tp=0 markiert dieses Vorkommen provisorisch als Phantom. parent_type stammt vom unmittelbaren strukturellen Elternknoten. Keine weiteren Typen werden ohne Definition als Phantom gewertet. |
| A06 | Gruppen | Cusano wird über Eltern-/Kind-/Sequenzdaten verbunden. Keine Vervielfachung oder implizite Wahl aus mehreren Varianten. Ohne belegte Auftragsauswahl ist die Baseline ungefilterte Obermenge; Gruppe ist kein OCL-Wert, solange keine belegte Zuordnung existiert. |
| A07 | Historie | Historische Code-Präsenz ist Ground Truth für den Codevergleich, keine belegte Zuordnung zu einem bestimmten Mastervorkommen. Mengen werden nicht für eine automatische Zweigwahl verwendet. |
| A08 | H-Revisionen | Gemäß Auftrag gilt das letzte alphabetische Zeichen eines H-Codes als Revision; mehrteilige Endungen wie CS oder CZ können zusätzliche Fertigungskennzeichen enthalten und werden nur als Revisionskandidaten gewertet. |
| A09 | Negativmengen | Nutzeranweisung vom 19.10.2026: Negativmengen vorerst vernachlässigen. Keine Subtraktion, Verrechnung oder Entfernung von Materialien/Teilbäumen aufgrund negativer Mengen. Quelldaten bleiben erhalten; Q04 ist zurückgestellt und blockiert das aktuelle Mapping nicht. Die spätere fachliche Behandlung bleibt offen. Run 1 hatte Negativmengen lediglich gezählt und belegt. |
| A10 | OCL-Werte | Fehlendes /V bleibt unbekannt; /DV allein wird nicht als Kundenwahl übernommen. Gespeicherte /V-Defaults können unbestätigte Standards sein. Roh-Checkboxen werden nicht semantisch geraten. |
| A11 | Datum | Nur eindeutig formatierte DD.MM.YYYY oder YYYY-MM-DD werden für order_date normalisiert; locale-abhängige oder ungültige Daten bleiben als Rohwert in ocl_long.csv. Keine Erfindung von Monats-/Tageswerten aus OdP. |
| A12 | Regellücke | MASTER_ONLY und HISTORY_ONLY sind diagnostische Code-/Auftragsdifferenzen, keine Fehlerquote eines fertigen Konfigurators. Die Baseline enthält ungelöste Alternativen, Strukturknoten und Versionsunterschiede. |
| A13 | OCR/Markdown | Die frühere OCR-Konvertierung dient nur als Format-/Feld-Fallback. Kein OCR-Neulauf und keine LLM-Auswertung von BOM-Inhalten. Unlesbare Auswahlwerte werden protokolliert. |
