# Loris Box – Review Run 1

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
