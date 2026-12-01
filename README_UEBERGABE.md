# G1.5 Validator – vollständige Projektübergabe

Stand der Übergabe: 10.11.2026

Dieses Paket enthält den Projektcode und die im Projektordner vorhandenen Daten,
einschließlich Originalunterlagen, verarbeiteter Daten, gespeicherter Uploads,
Reviews, Analyseergebnisse und Dokumentation. Die bestehende `README.md` bleibt
als technische Projektübersicht erhalten.

## Einrichtung und Start

1. Das ZIP vollständig in einen lokalen Ordner entpacken.
2. Python mit Unterstützung für die Pakete aus `requirements.txt` installieren.
3. PowerShell im entpackten Ordner `G1_5_Validator` öffnen und ausführen:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run streamlit_app.py
```

Die Installation der Python-Pakete benötigt Internetzugang. Anschließend die App
unter http://localhost:8501 öffnen. Die Konfiguration in `.streamlit/config.toml`
bindet den Server an den lokalen Rechner.

## Inhalt und Daten

| Pfad | Inhalt |
| --- | --- |
| `streamlit_app.py`, `src/` | Anwendung, Parser und Fachlogik |
| `requirements.txt` | Python-Abhängigkeiten |
| `.streamlit/` | Konfiguration und Darstellung |
| `00_INPUT Documents/` | Originalunterlagen, historische OCLs und Standard-BOM |
| `Input OCL/`, `OCL Templates/` | Zusätzliche Checklisten und Vorlagen |
| `G1.5 machine model.xlsx` | Maschinenmodell |
| `VS08/`, `validator/` | Modellreferenzen, Prüfregeln und Validator-Dateien |
| `data/` | Verarbeitete Daten, Uploads und gespeicherte Reviews |
| `output/` | Analyseberichte, Exporte und gespeicherte Testergebnisse |
| `docs/` | Anleitungen und technische Dokumentation |
| `01_Prompt/`, `02_Validation/`, `Zusätzliche Infos/` | Spezifikation und ergänzende Quellen |
| `mockup/` | Browser-/Excel-Ansicht und von der App verwendete Daten |
| `tests/`, `tools/`, `deploy/` | Tests, Hilfsprogramme und Bereitstellung |
| `.pdf_tools/`, `.ocr_cache/`, `Markdown/`, `archive/` | Bestehende OCR-Werkzeuge, Konvertierungen und historische Bestände |
| `Konkurenz/` | Weitere vorhandene Projektunterlagen |

Weitere Dateien und Unterordner bleiben unter ihren bisherigen Namen erhalten.
`PAKET_MANIFEST.json` listet alle aufgenommenen Dateien mit Größe und SHA-256 auf.
Ausgenommen sind der gesamte Ordner `dist/` (bestehende Weitergabepakete und dieses
Archiv selbst), Git-Verwaltungsdaten, virtuelle Umgebungen sowie Python- und
Test-Caches. Die vorhandenen OCR-Daten in `.ocr_cache/` werden mitgeliefert.
Installierte Python-Pakete werden über `requirements.txt` neu eingerichtet;
mitgelieferte ältere Hilfswerkzeuge können vom ursprünglichen Rechner abhängen.

## Bedienung und Grenzen

Die App unterstützt Checklistenprüfung, Modellvalidierung und Stücklistenprüfung
bzw. -ableitung. Zur Bedienung siehe `docs/STREAMLIT_README.md`; die ausführliche
technische Beschreibung steht in
`docs/reports/G1_5_Validator_Technische_Dokumentation.md`.

Ein Beispiel für einen Test-Upload ist
`Input OCL/150-26_26000398_VS08NES-0003/OCL 150-26_26000398.pdf`.

Automatisch abgeleitete Stücklisten sind technische Entwürfe und benötigen die
in der Dokumentation beschriebene fachliche Prüfung. Nicht jede Vorlage und nicht
jeder Scan kann automatisch ausgewertet werden. Zwei bereits fehlende historische
PDF-Quellen sind laut Projekt-README in `output/source_reference_check.json`
dokumentiert; das ZIP enthält den vorhandenen Dateibestand.

Gespeicherte Uploads und Reviews liegen standardmäßig unter `data/uploads/`.
Eine gesetzte Umgebungsvariable `G15_UPLOAD_DIR` kann auf einen anderen Speicherort
verweisen. Außerhalb des Projektordners gespeicherte Dateien sind nicht enthalten.

## Weitere Aufrufe

```powershell
.\.venv\Scripts\python.exe run_historical_learning.py
.\.venv\Scripts\python.exe run_bom_prototype.py
.\.venv\Scripts\python.exe -m pytest -q -p no:cacheprovider --basetemp=output/test-results/pytest-current
```

Das Archiv enthält betriebliche Originaldaten und gespeicherte Bearbeitungsstände.
Bei einer Weitergabe gehören diese Daten zum Paketumfang.
