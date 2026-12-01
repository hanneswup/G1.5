# G1.5 Validator

Streamlit-Anwendung für OCL-Prüfung, Stücklistenvergleich und regelbasierte
Rückwärtsübersetzung. Der VS08PED-Prototyp erzeugt einen Basisentwurf zur
technischen Prüfung; eine automatische Produktionskonfiguration ist noch offen.

## App starten

```powershell
python -m pip install -r requirements.txt
python -m streamlit run streamlit_app.py
```

Anschließend http://localhost:8501 öffnen.
Bedienung und Grenzen: [Streamlit-Anleitung](docs/STREAMLIT_README.md).

## Ordnerübersicht

| Ordner | Inhalt |
| --- | --- |
| `src/loris/` | Fachlogik und Parser |
| `tests/` | Automatisierte Tests und benötigte Test-PDF |
| `docs/` | Bedienungsanleitung |
| `docs/reports/` | Word-Dokumentationen und zugehörige Textfassung |
| `docs/figures/` | Prozessgrafiken als SVG und PNG |
| `dist/` | ZIP-Paket für Weitergabe / Cloud und Paketmanifest |
| `deploy/` | Docker-/Railway-Konfiguration und Paketgenerator |
| `00_INPUT Documents/` | Originalquellen, historische OCLs und Standard-BOM |
| `OCL Templates/` | Unausgefüllte Vorlagen zum Parserabgleich |
| `01_Prompt/` | Ursprüngliche Spezifikation |
| `02_Validation/` | Externe fachliche Validierungsreferenzen |
| `Zusätzliche Infos/` | Ergänzende Originalunterlagen |
| `data/processed/` | Verarbeitete App-Daten, Quelleninventar und Analyse-Caches |
| `data/uploads/` | Bisherige Uploads und gespeicherte Reviews; nicht im Weitergabepaket |
| `output/` | Reproduzierbare Analyseberichte und Statusdateien |
| `output/exports/` | Erzeugte Stücklisten-Beispiele |
| `output/test-results/` | Gespeicherte Testergebnisse |
| `tools/reporting/` | Generatoren für Word-Dokumente und Grafiken |
| `tools/diagnostics/` | Entwicklerwerkzeuge für PDF-/Datenprüfung |
| `mockup/` | Bestehende Browser-/Excel-Ansicht; `data.js` wird von Streamlit benötigt |
| `validator/` | Rückwärtsregeln, Katalog, Kandidaten, Excel-Validator und Ergebnisstände |
| `archive/` | Frühere Diagnosebilder und Inventar vor der Bereinigung |

Die Originalquellen behalten ihre Namen, damit gespeicherte Quellverweise
weiter funktionieren. `.pdf_tools`, `.ocr_cache` und `Markdown` gehören zur
älteren OCR-Konvertierung und bleiben für deren Reproduzierbarkeit erhalten.

## Wichtige Aufrufe

Historische OCL/BOM-Vergleiche und gebündelte Prüffragen:
`python run_historical_learning.py` oder „Analyze existing orders“ in der BOM-Ansicht.
Details: [Auswertung vorhandener Aufträge](docs/HISTORICAL_LEARNING.md).

```powershell
python run_bom_prototype.py
python deploy/package.py
python run_validator.py --workbook validator/G1_5_Reverse_Validator_EN.xlsx
python -m pytest -q -p no:cacheprovider --basetemp=output/test-results/pytest-current
```

Der Paketgenerator schreibt nach `dist/`, das Stücklistenbeispiel nach
`output/exports/`. Reporting-Skripte werden vom Projektstamm aus aufgerufen,
zum Beispiel `python tools/reporting/create_validator_flow.py`.

## Bereinigung

60 bytegleiche PDF-Kopien wurden aus dem Projektstamm entfernt. Die
identischen Originale unter `00_INPUT Documents/` bleiben erhalten.
Nur eindeutig erzeugte Test- und Python-Caches wurden zusätzlich gelöscht.
Verschiebungen und Hashnachweise: `output/cleanup_manifest.json`.
Historische Inventardateien vor der Pfadanpassung: `archive/inventory_before_cleanup/`.

Zwei bereits fehlende historische PDF-Quellen sind gesondert unter
`output/source_reference_check.json` dokumentiert. Sie wurden bei der
Bereinigung nicht gelöscht. Eine vollständige erneute Quellenprüfung benötigt
diese Dateien; sie werden nicht durch erfundene oder andere PDFs ersetzt.
