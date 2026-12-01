# Lernen aus vorhandenen Aufträgen

In der BOM-Ansicht startet „Analyze existing orders“ die Auswertung der vorhandenen
`orders.csv`, `ocl_wide.csv` und `history.parquet`. Eine neue OCL oder weitere
Unterlagen sind dafür nicht erforderlich. „Download evidence and questions“
exportiert die Ergebnisse als Excel mit folgenden Tabellen:

- `linked_orders`: verwendete Auftragsnummern und OCL-Quelldateien.
- `excluded_orders`: ausgeschlossene Aufträge und konkrete Gründe.
- `comparison_pairs`: Vergleiche ausschließlich innerhalb desselben exakten Maschinenmodells.
- `material_candidates`: beobachtete Material- und Mengenunterschiede mit beiden Auftragsnummern.
- `review_questions`: einzelne Materialhypothesen mit Gegenbeispielen aus anderen Aufträgen.
- `review_batches`: gebündelte englische Prüffragen, die sich an Simone weitergeben lassen.

Alternativ erzeugt `python run_historical_learning.py` CSV-Dateien und
`output/historical_learning/historical_review.xlsx`.

Verglichen werden lesbare technische OCL-Felder. Administrative Felder, Verpackung,
Transport und nicht decodierte `form_`-Steuerelemente sind ausgenommen. Leere,
unbekannte und rohe PDF-Radiowerte gelten nicht als bestätigte Optionen. Fehlt ein
bei diesem Modell beobachtetes Feld auf einer Vergleichsseite, erscheint es unter
`unresolved_fields`. Gleiche lesbare Werte bedeuten daher keine bewiesene identische
Konfiguration. Auch ausgeschlossenes Zubehör kann Materialunterschiede erklären.

Nur Paare mit genau einem unterschiedlichen lesbaren Konfigurationsfeld erzeugen
Optionshypothesen. Mehrere Unterschiede bleiben als nicht eindeutiger Vergleich
sichtbar. Bei gleichen lesbaren Konfigurationen werden Materialunterschiede als
ungeklärt ausgewiesen. Mengen werden bei wiederholten Materialnummern nicht summiert;
bei eindeutigen Quellzeilen sind sie unvalidierte Beobachtungen. Die historischen
Auszüge enthalten keine verlässliche Positionshierarchie oder Einheiten.

Mehrere Vergleichspaare sind nicht zwangsläufig unabhängige Belege. Gegenbeispiele
werden modellweit gesucht, können aber andere Konfigurationen betreffen. Weder
beobachtete Konsistenz noch eine hohe Anzahl von Paaren begründet eine Freigabe.
Revisionen und Vollständigkeit der tatsächlich gebauten BOM bleiben unbestätigt.

Es werden keine Standard-BOM übernommen, keine produktiven Mappingdateien verändert
und keine Regeln automatisch freigegeben. Das Ergebnis ist eine nachvollziehbare
Vergleichsbasis mit gezielten fachlichen Fragen, noch keine valide neue BOM.

## Zusätzliche Auftragslieferungen in Input OCL

`python import_input_ocl.py` liest Pakete aus dem separaten Stammordner
`Input OCL`. Jeder Unterordner muss genau eine OCL-PDF und eine XLSX-BOM
enthalten. Auftragsnummer, Maschinenmodell und Ausführungsvariante werden aus
dem Blatt `DB` gelesen und gegen Ordner- und PDF-Dateinamen geprüft. Die
Ausführungsvariante wird ausdrücklich nicht als Revisionsfreigabe interpretiert.

Originaldateien bleiben unverändert. Importtabellen und quellhashgebundene
OCL-Extraktionen liegen unter `data/processed/input_ocl`. Danach aktualisiert
`python run_historical_learning.py` den Vergleich und Excel-Export.
Die App berücksichtigt diese Importtabellen beim nächsten Klick auf
„Analyze existing orders“; bereits im Browser gespeicherte Ergebnisse müssen
damit neu berechnet werden.

Vorhandene, bisher unbrauchbare Aufträge werden anhand derselben Auftragsnummer
angereichert statt doppelt gezählt. Abweichende Maschinenmodelle oder der Ersatz
bereits nutzbarer OCLs blockieren die Zusammenführung. Frühere Quelldateien bleiben
erhalten; die bisherige OCL-Referenz und Historienzeilenzahl werden mitgeführt.

Materialien werden pro Excel-Quellzeile erhalten, einschließlich wiederholter
Materialnummern, Einheiten, Teiltypen und negativer Mengen. Fehlende Ebenen
bleiben unbekannt; Elternbeziehungen werden nur aus expliziten Ebenen gebildet.
Insbesondere wird keine Maschinenwurzel erfunden. Negative Mengen werden weder
entfernt noch automatisch verrechnet. Die genaue Mengenbedeutung ist unbestätigt;
Mengen aus unterschiedlich deklarierten Quellen werden nicht direkt verglichen.

Paketverknüpfung und lesbare Konfiguration sind getrennte Ergebnisse. Auch eine
OCL ohne extrahierbares Modell wird mit ihrer BOM dokumentiert; ohne lesbare
Konfigurationswerte erzeugt sie keine Optionshypothesen. Generische PDF-Feldnamen
wie `Text1` oder `Dropdown7` gelten nicht als semantisch bekannte Optionen.
`input_packages`, `input_bom_positions` und `input_review_issues` stehen im
Excel-Export sowie in der App zur Prüfung bereit.
