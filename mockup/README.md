# G1.5 Mapper – erstes lokales Mockup

## Excel

### Vollständig in Excel: G1_5_Mapper_Excel.xlsx

`G1_5_Mapper_Excel.xlsx` ist die Variante ohne Browser und ohne Python-Aufruf
im Bedienablauf. Auf START führt „Neue Orderchecklist in Excel importieren“ zu
`OCL Import`. Dort den vollständigen PDF-Pfad ohne Anführungszeichen in B5
eintragen und **Daten → Alle aktualisieren** wählen. `OCL PDF Raw` enthält
Tabellentext, Quellpfad und Importstatus. `OCL Review` dient zur manuellen
Bestätigung von Feldwerten mit Quell-PDF und Seitenangabe. Bei einer neuen PDF
alte Prüfwerte leeren; der Quellenabgleich kennzeichnet abweichende Quellpfade.
Die Original-PDF wird nicht eingebettet und muss für erneute Aktualisierungen
am eingetragenen Pfad verfügbar bleiben.

Voraussetzung ist Excel Desktop für Windows mit dem Power-Query-PDF-Connector.
Die Arbeitsmappe benötigt keine Makros, externen Skripte oder zusätzlichen Apps
zur Bedienung. Tabellenimport erkennt keine verlässlichen Checkbox- oder
AcroForm-Auswahlzustände und führt keine OCR durch. Solche Werte müssen fachlich
geprüft werden. Es erfolgt keine automatische BOM-Konfiguration.

Entwickler: `build_excel_native.ps1` erstellt diese Variante über Excel-COM
aus dem Snapshot-Workbook; `test_excel_query.ps1` prüft den nativen Import
an einer Original-PDF sowie an leerem und ungültigem Pfad. Die native Datei
nicht mit openpyxl speichern: Dabei können die Power-Query-Metadaten verloren gehen.

Englische Version: `G1_5_Mapper_Mockup_EN.xlsx`. Oberfläche, Status, Hinweise und Blattnamen sind englisch; Quelldaten bleiben im Original. Der Generator `build_excel.py` erstellt diese englische Version. Die zuvor erzeugte deutsche Datei bleibt separat erhalten.

`G1_5_Mapper_Mockup.xlsx` in Excel öffnen und auf `START` beginnen. Auftrag in B4 auswählen und den BOM-Link anklicken. Alternativ über `Aufträge` direkt ein BOM-Blatt öffnen. Die 50 Auftragsblätter bieten aufklappbare Hierarchieebenen, Filter, farbige Zuordnungen und Vorkommens-IDs. OCL-Rohangaben und historische Materialien ohne Master-Treffer sind in eigenen filterbaren Tabellen enthalten. Die Startseite nutzt Excel-Formeln mit automatischer Neuberechnung; die Detailblätter sind statisch und ohne Makros lesbar. Keine bestätigte historische Auftragsstruktur und keine mengenberechnete Soll-BOM. Neu erstellen: `python mockup/build_excel.py` (nach Aktualisierung des Snapshots).

## HTML

### PDF-Upload (lokal)

### Excel-Import

Die Mapper-Datei enthält „New OCL“, „New OCL Fields“ und „New OCL Notes“.
Auf START führt „New Order Checklist / PDF upload“ zur Importseite.
Excel vor dem Aktualisieren schließen. Im Projektordner `python import_ocl_excel.py`
starten und eine PDF auswählen. Alternativ:
`python import_ocl_excel.py "Pfad/zur/checklist.pdf"`.
Mit `--workbook "Pfad/zur/Datei.xlsx"` lässt sich eine andere Mapper-Kopie aktualisieren.
Alle lokal gespeicherten Upload-Prüfergebnisse werden aufgenommen; bestehende
Auftragsblätter bleiben erhalten. Die drei Importblätter werden neu erstellt.
Die Arbeitsmappe bleibt makrofrei; die PDF-Auswertung benötigt Python.
Im Browser lässt sich nach dem Upload auch eine separate Excel-Prüfdatei herunterladen.

Im Projektstamm `python serve_mockup.py` starten und `http://127.0.0.1:8765` öffnen.
Abhängigkeiten: `python -m pip install -r requirements.txt`.
Unter „Neue Orderchecklist prüfen“ eine PDF (max. 25 MB) auswählen und auswerten.
Original und Prüfergebnis werden unter `data/uploads/<ID>/` gespeichert. Das Ergebnis
zeigt erkannte Formularwerte, Rohwerte, Herkunft und Hinweise; es kann als JSON
heruntergeladen werden. Uploads verändern den historischen Snapshot nicht.
Andere Vorlagen werden als Rohwerte angezeigt; Scans benötigen manuelle Prüfung.
Eine automatische Auftragszuordnung, OCR und BOM-Konfiguration sind nicht enthalten.
Der Server ist ausschließlich an `127.0.0.1` gebunden. Mit Strg+C beenden.
Beim direkten Öffnen der HTML-Datei bleibt die Snapshot-Ansicht nutzbar;
der Upload benötigt den lokalen Server.

`index.html` direkt im Browser öffnen; kein Server und keine Installation erforderlich.

Die Oberfläche nutzt einen lokalen Snapshot der 50 auswertbaren Aufträge aus Run 1. Auftragsauswahl, Materialsuche, Statusfilter, Positionsdetails, OCL-Ansicht und CSV-Export sind funktionsfähig. Der Export enthält die gefilterten Masterpositionen aus der BOM-Struktur.

Die BOM zeigt die Masterhierarchie und markiert historische Code-Treffer. Mehrfach vorkommende Codes werden als mehrdeutig ausgewiesen; keine historische Einbauposition wird geraten. Fehlende historische Codes stehen separat. OCL-Angaben bleiben Rohwerte. Negativmengen werden weder verrechnet noch zur Entfernung von Positionen verwendet; dies ist keine mengenberechnete Soll-BOM.

Snapshot bei Bedarf vom Projektstamm aktualisieren: `python mockup/build_data.py`.
