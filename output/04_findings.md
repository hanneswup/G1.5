# Phase 4 – Unterschiede und Regellücke

50 konsistent zugeordnete OdPs; 27 exakte Maschinenmodelle.
Code-/Auftragspaare: BOTH 13,364; MASTER_ONLY 16,265; HISTORY_ONLY 3,052.
MASTER_ONLY-Anteil am Master-Codebestand: 54.9%.
Mittlerer exakter Jaccard-Overlap: 41.14%.

**Dies ist eine diagnostische Obermenge, keine gemessene Fehlerquote eines Konfigurators.** Ohne belastbare Auswahlwerte für AS400-Gruppen/Varianten bleiben alternative Masterzweige enthalten. MASTER_ONLY enthält auch Phantome, unterschiedliche historische Versionen und nicht benötigte Optionen. Die echte durch OCL-Regeln erklärbare Lücke ist erst nach fachlicher Zuordnung und Backtest bestimmbar.

1213 mögliche H-Revisionspaare separat markiert; exakte Codeklassen werden nicht durch Basiscode-Matches aufgehoben. Mengen werden in Run 1 profiliert, nicht global saldiert oder für die Code-Präsenzbewertung verrechnet.

## Aufträge

| odp | machine_code | BOTH | MASTER_ONLY | HISTORY_ONLY | master_codes | history_codes | overlap_pct | history_covered_pct | master_only_pct | baseline_status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 21003678 | VS06PED | 264 | 319 | 86 | 583 | 350 | 39.46 | 75.43 | 54.72 | UNFILTERED_MASTER_UPPER_BOUND |
| 21004475 | VS030PED | 257 | 298 | 73 | 555 | 330 | 40.92 | 77.88 | 53.69 | UNFILTERED_MASTER_UPPER_BOUND |
| 21004517 | VS08PED | 255 | 385 | 78 | 640 | 333 | 35.52 | 76.58 | 60.16 | UNFILTERED_MASTER_UPPER_BOUND |
| 21004536 | VS08PED | 256 | 384 | 77 | 640 | 333 | 35.7 | 76.88 | 60.0 | UNFILTERED_MASTER_UPPER_BOUND |
| 21004641 | VS06NED | 246 | 327 | 78 | 573 | 324 | 37.79 | 75.93 | 57.07 | UNFILTERED_MASTER_UPPER_BOUND |
| 21004669 | VS06PMD | 255 | 346 | 80 | 601 | 335 | 37.44 | 76.12 | 57.57 | UNFILTERED_MASTER_UPPER_BOUND |
| 22000135 | VS08PES | 260 | 378 | 78 | 638 | 338 | 36.31 | 76.92 | 59.25 | UNFILTERED_MASTER_UPPER_BOUND |
| 22000450 | VS030NED | 255 | 268 | 75 | 523 | 330 | 42.64 | 77.27 | 51.24 | UNFILTERED_MASTER_UPPER_BOUND |
| 22001889 | VS04PED | 269 | 356 | 81 | 625 | 350 | 38.1 | 76.86 | 56.96 | UNFILTERED_MASTER_UPPER_BOUND |
| 22001901 | VS12PID | 280 | 338 | 106 | 618 | 386 | 38.67 | 72.54 | 54.69 | UNFILTERED_MASTER_UPPER_BOUND |
| 22002183 | VS030PES | 262 | 269 | 76 | 531 | 338 | 43.16 | 77.51 | 50.66 | UNFILTERED_MASTER_UPPER_BOUND |
| 22002410 | VS08PES | 262 | 376 | 73 | 638 | 335 | 36.85 | 78.21 | 58.93 | UNFILTERED_MASTER_UPPER_BOUND |
| 22002487 | VS04NIS | 271 | 267 | 69 | 538 | 340 | 44.65 | 79.71 | 49.63 | UNFILTERED_MASTER_UPPER_BOUND |
| 22002523 | VS08PMD | 265 | 373 | 73 | 638 | 338 | 37.27 | 78.4 | 58.46 | UNFILTERED_MASTER_UPPER_BOUND |
| 22003353 | VS030NED | 258 | 265 | 72 | 523 | 330 | 43.36 | 78.18 | 50.67 | UNFILTERED_MASTER_UPPER_BOUND |
| 22003415 | VS06PES | 262 | 328 | 72 | 590 | 334 | 39.58 | 78.44 | 55.59 | UNFILTERED_MASTER_UPPER_BOUND |
| 22003456 | VS06PED | 261 | 322 | 75 | 583 | 336 | 39.67 | 77.68 | 55.23 | UNFILTERED_MASTER_UPPER_BOUND |
| 22003709 | VS06PES | 262 | 328 | 73 | 590 | 335 | 39.52 | 78.21 | 55.59 | UNFILTERED_MASTER_UPPER_BOUND |
| 22004125 | VS030PED | 272 | 283 | 65 | 555 | 337 | 43.87 | 80.71 | 50.99 | UNFILTERED_MASTER_UPPER_BOUND |
| 22004317 | VS08PED | 266 | 374 | 69 | 640 | 335 | 37.52 | 79.4 | 58.44 | UNFILTERED_MASTER_UPPER_BOUND |
| 23000366 | VS08PED | 278 | 362 | 75 | 640 | 353 | 38.88 | 78.75 | 56.56 | UNFILTERED_MASTER_UPPER_BOUND |
| 23000379 | VS08PES | 279 | 359 | 70 | 638 | 349 | 39.41 | 79.94 | 56.27 | UNFILTERED_MASTER_UPPER_BOUND |
| 23000587 | VS030NCD | 257 | 267 | 65 | 524 | 322 | 43.63 | 79.81 | 50.95 | UNFILTERED_MASTER_UPPER_BOUND |
| 23001602 | VS06PMD | 3 | 598 | 5 | 601 | 8 | 0.5 | 37.5 | 99.5 | UNFILTERED_MASTER_UPPER_BOUND |
| 23001669 | VS08PVD | 275 | 276 | 60 | 551 | 335 | 45.01 | 82.09 | 50.09 | UNFILTERED_MASTER_UPPER_BOUND |
| 23001937 | VS08NES | 263 | 328 | 62 | 591 | 325 | 40.28 | 80.92 | 55.5 | UNFILTERED_MASTER_UPPER_BOUND |
| 23002443 | VS06NED | 264 | 309 | 58 | 573 | 322 | 41.84 | 81.99 | 53.93 | UNFILTERED_MASTER_UPPER_BOUND |
| 23002508 | VS04PES | 287 | 357 | 49 | 644 | 336 | 41.41 | 85.42 | 55.43 | UNFILTERED_MASTER_UPPER_BOUND |
| 23002635 | VS12NED | 274 | 276 | 58 | 550 | 332 | 45.07 | 82.53 | 50.18 | UNFILTERED_MASTER_UPPER_BOUND |
| 23002639 | VS12NES | 274 | 275 | 57 | 549 | 331 | 45.21 | 82.78 | 50.09 | UNFILTERED_MASTER_UPPER_BOUND |
| 23002643 | VS12NES | 274 | 275 | 57 | 549 | 331 | 45.21 | 82.78 | 50.09 | UNFILTERED_MASTER_UPPER_BOUND |
| 23002650 | VS10PED | 281 | 352 | 55 | 633 | 336 | 40.84 | 83.63 | 55.61 | UNFILTERED_MASTER_UPPER_BOUND |
| 23002657 | VS10PES | 280 | 315 | 56 | 595 | 336 | 43.01 | 83.33 | 52.94 | UNFILTERED_MASTER_UPPER_BOUND |
| 23002664 | VS08NES | 267 | 324 | 56 | 591 | 323 | 41.27 | 82.66 | 54.82 | UNFILTERED_MASTER_UPPER_BOUND |
| 23002877 | VS04NES | 280 | 292 | 61 | 572 | 341 | 44.23 | 82.11 | 51.05 | UNFILTERED_MASTER_UPPER_BOUND |
| 23002895 | VS08NED | 267 | 346 | 57 | 613 | 324 | 39.85 | 82.41 | 56.44 | UNFILTERED_MASTER_UPPER_BOUND |
| 23003994 | VS08PED | 287 | 353 | 54 | 640 | 341 | 41.35 | 84.16 | 55.16 | UNFILTERED_MASTER_UPPER_BOUND |
| 23004002 | VS08PMS | 284 | 341 | 54 | 625 | 338 | 41.83 | 84.02 | 54.56 | UNFILTERED_MASTER_UPPER_BOUND |
| 23004118 | VS08PED | 280 | 360 | 72 | 640 | 352 | 39.33 | 79.55 | 56.25 | UNFILTERED_MASTER_UPPER_BOUND |
| 23004123 | VS08PES | 279 | 359 | 70 | 638 | 349 | 39.41 | 79.94 | 56.27 | UNFILTERED_MASTER_UPPER_BOUND |
| 23004128 | VS12PED | 282 | 341 | 54 | 623 | 336 | 41.65 | 83.93 | 54.74 | UNFILTERED_MASTER_UPPER_BOUND |
| 23004351 | VS08PED | 280 | 360 | 54 | 640 | 334 | 40.35 | 83.83 | 56.25 | UNFILTERED_MASTER_UPPER_BOUND |
| 23004426 | VS04PED | 293 | 332 | 48 | 625 | 341 | 43.54 | 85.92 | 53.12 | UNFILTERED_MASTER_UPPER_BOUND |
| 24000582 | VS08NED | 283 | 330 | 45 | 613 | 328 | 43.01 | 86.28 | 53.83 | UNFILTERED_MASTER_UPPER_BOUND |
| 24001080 | VS030NED | 295 | 228 | 18 | 523 | 313 | 54.53 | 94.25 | 43.59 | UNFILTERED_MASTER_UPPER_BOUND |
| 24001084 | VS08NED | 288 | 325 | 48 | 613 | 336 | 43.57 | 85.71 | 53.02 | UNFILTERED_MASTER_UPPER_BOUND |
| 24001205 | VS08PED | 294 | 346 | 33 | 640 | 327 | 43.68 | 89.91 | 54.06 | UNFILTERED_MASTER_UPPER_BOUND |
| 24001225 | VS030PMD | 304 | 218 | 17 | 522 | 321 | 56.4 | 94.7 | 41.76 | UNFILTERED_MASTER_UPPER_BOUND |
| 24001309 | VS10NVD | 285 | 193 | 29 | 478 | 314 | 56.21 | 90.76 | 40.38 | UNFILTERED_MASTER_UPPER_BOUND |
| 24002734 | VS06NED | 289 | 284 | 26 | 573 | 315 | 48.25 | 91.75 | 49.56 | UNFILTERED_MASTER_UPPER_BOUND |

## Top 20 variierende Komponenten

| code | MASTER_ONLY | BOTH | HISTORY_ONLY | eligible_orders | variation_support | varies_within_machine |
| --- | --- | --- | --- | --- | --- | --- |
| I23583 | 25 | 25 | 0 | 50 | 25 | True |
| H0174200C | 24 | 26 | 0 | 50 | 24 | True |
| H2014400B | 26 | 24 | 0 | 50 | 24 | True |
| H2082800B | 24 | 26 | 0 | 50 | 24 | True |
| I26734 | 26 | 24 | 0 | 50 | 24 | True |
| I26735 | 26 | 24 | 0 | 50 | 24 | True |
| I18028 | 24 | 25 | 0 | 49 | 24 | True |
| H0200300A | 25 | 23 | 0 | 48 | 23 | True |
| I26736 | 24 | 23 | 0 | 47 | 23 | True |
| H2014300B | 19 | 31 | 0 | 50 | 19 | True |
| I25351 | 19 | 24 | 5 | 43 | 19 | True |
| H0142400C | 19 | 23 | 0 | 42 | 19 | True |
| H4037300E | 18 | 24 | 0 | 42 | 18 | True |
| H5010300B | 15 | 35 | 0 | 50 | 15 | True |
| I09726 | 33 | 15 | 0 | 48 | 15 | True |
| I25867 | 14 | 36 | 0 | 50 | 14 | True |
| I26451 | 36 | 14 | 0 | 50 | 14 | True |
| H0033700B | 13 | 37 | 0 | 50 | 13 | True |
| I02291 | 13 | 28 | 0 | 41 | 13 | True |
| H0211600A | 13 | 24 | 0 | 37 | 13 | True |

variation_support = min(BOTH-Aufträge, MASTER_ONLY-Aufträge), nur innerhalb von Aufträgen, in deren Master das Material existiert. Innerhalb desselben exakten Maschinenmodells variierende Materialien werden bevorzugt. Wechsel zwischen Maschinen ist sonst ein Confounder.

## Variierende Zweige

| machine_code | branch_occurrence_id | branch_code | orders | min_history_share | max_history_share | mean_history_share | range |
| --- | --- | --- | --- | --- | --- | --- | --- |
| VS08PED | VS08PED/root01/0026 | H5010300B | 8 | 0.0 | 1.0 | 0.75 | 1.0 |
| VS08PES | VS08PES/root01/0026 | H5010300B | 4 | 0.0 | 1.0 | 0.5 | 1.0 |
| VS06NED | VS06NED/root01/0020 | H5072471A | 3 | 0.0 | 1.0 | 0.6666666666666666 | 1.0 |
| VS04PED | VS04PED/root01/0027 | H5072470A | 2 | 0.0 | 1.0 | 0.5 | 1.0 |
| VS06PED | VS06PED/root01/0022 | H5072471A | 2 | 0.0 | 1.0 | 0.5 | 1.0 |
| VS06PMD | VS06PMD/root01/0024 | H8006100B | 2 | 0.0 | 1.0 | 0.5 | 1.0 |
| VS06PMD | VS06PMD/root01/0025 | I09182 | 2 | 0.0 | 1.0 | 0.5 | 1.0 |
| VS08PED | VS08PED/root01/0032 | I86150 | 8 | 0.09090909090909091 | 0.9090909090909091 | 0.29545454545454547 | 0.8181818181818181 |
| VS08PED | VS08PED/root01/0033 | I86152 | 8 | 0.09090909090909091 | 0.9090909090909091 | 0.29545454545454547 | 0.8181818181818181 |
| VS08PES | VS08PES/root01/0031 | I86150 | 4 | 0.09090909090909091 | 0.9090909090909091 | 0.29545454545454547 | 0.8181818181818181 |
| VS08PES | VS08PES/root01/0032 | I86152 | 4 | 0.09090909090909091 | 0.9090909090909091 | 0.29545454545454547 | 0.8181818181818181 |
| VS06PED | VS06PED/root01/0027 | I86150 | 2 | 0.09090909090909091 | 0.9090909090909091 | 0.5 | 0.8181818181818181 |
| VS06PED | VS06PED/root01/0028 | I86152 | 2 | 0.09090909090909091 | 0.9090909090909091 | 0.5 | 0.8181818181818181 |
| VS08PED | VS08PED/root01/0034 | I86200 | 8 | 0.0 | 0.8 | 0.1 | 0.8 |
| VS08PES | VS08PES/root01/0033 | I86200 | 4 | 0.0 | 0.8 | 0.2 | 0.8 |
| VS030NED | VS030NED/root01/0024 | I86200 | 3 | 0.0 | 0.8 | 0.26666666666666666 | 0.8 |
| VS08NED | VS08NED/root01/0029 | I86200 | 3 | 0.0 | 0.8 | 0.26666666666666666 | 0.8 |
| VS04PED | VS04PED/root01/0033 | I86200 | 2 | 0.0 | 0.8 | 0.4 | 0.8 |
| VS06PED | VS06PED/root01/0029 | I86200 | 2 | 0.0 | 0.8 | 0.4 | 0.8 |
| VS06PMD | VS06PMD/root01/0031 | I86303 | 2 | 0.0 | 0.7941176470588235 | 0.39705882352941174 | 0.7941176470588235 |

Zweigkennzahlen sind historischer Codeanteil je Level-1-Vorkommen. Ein historischer Code kann unter mehreren Eltern vorkommen; diese Anteile beweisen keine bestimmte Vorkommensauswahl.

## Erste OCL-Zusammenhänge

Vollständige Kontingenztabellen der Top-20-Komponenten stehen in data/processed/ocl_component_contingencies.csv und im Excel-Blatt OCL contingency. Tabellen sind nach exaktem Maschinencode geschichtet. Fehlwerte bleiben __MISSING__, nicht No. Roh benannte Checkboxen benötigen eine Labelzuordnung. Es wurden keine Regeln, Signifikanz- oder Kausalitätsbehauptungen daraus erzeugt.

| code | machine_code | field | value | BOTH | MASTER_ONLY | interpretation | note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| I23583 | VS030NED | altitude | /Scelta3 | 1 | 1 | named_template_field | descriptive only; missing != No; stratified by exact machine |
| I23583 | VS030PED | altitude | /Scelta1 | 0 | 2 | named_template_field | descriptive only; missing != No; stratified by exact machine |
| I23583 | VS030PES | altitude | /Scelta3 | 0 | 1 | named_template_field | descriptive only; missing != No; stratified by exact machine |
| I23583 | VS030PMD | altitude | /Scelta3 | 1 | 0 | named_template_field | descriptive only; missing != No; stratified by exact machine |
| I23583 | VS04NIS | altitude | /Scelta3 | 0 | 1 | named_template_field | descriptive only; missing != No; stratified by exact machine |
| I23583 | VS04PED | altitude | /Scelta3 | 1 | 0 | named_template_field | descriptive only; missing != No; stratified by exact machine |
| I23583 | VS04PES | altitude | /Scelta3 | 1 | 0 | named_template_field | descriptive only; missing != No; stratified by exact machine |
| I23583 | VS06NED | altitude | /Scelta3 | 2 | 1 | named_template_field | descriptive only; missing != No; stratified by exact machine |
| I23583 | VS06PED | altitude | /Scelta1 | 0 | 1 | named_template_field | descriptive only; missing != No; stratified by exact machine |
| I23583 | VS06PES | altitude | /Scelta3 | 0 | 2 | named_template_field | descriptive only; missing != No; stratified by exact machine |
| I23583 | VS06PMD | altitude | /Scelta3 | 0 | 1 | named_template_field | descriptive only; missing != No; stratified by exact machine |
| I23583 | VS08NED | altitude | /Scelta3 | 2 | 0 | named_template_field | descriptive only; missing != No; stratified by exact machine |
| I23583 | VS08PED | altitude | /Scelta3 | 1 | 1 | named_template_field | descriptive only; missing != No; stratified by exact machine |
| I23583 | VS08PES | altitude | /Scelta3 | 0 | 2 | named_template_field | descriptive only; missing != No; stratified by exact machine |
| I23583 | VS08PMD | altitude | /Scelta3 | 0 | 1 | named_template_field | descriptive only; missing != No; stratified by exact machine |
| I23583 | VS08PVD | altitude | /Scelta3 | 0 | 1 | named_template_field | descriptive only; missing != No; stratified by exact machine |
| I23583 | VS10NVD | altitude | /Scelta1 | 1 | 0 | named_template_field | descriptive only; missing != No; stratified by exact machine |
| I23583 | VS030NED | barcode | None | 1 | 1 | named_template_field | descriptive only; missing != No; stratified by exact machine |
| I23583 | VS030PED | barcode | None | 0 | 2 | named_template_field | descriptive only; missing != No; stratified by exact machine |
| I23583 | VS030PES | barcode | None | 0 | 1 | named_template_field | descriptive only; missing != No; stratified by exact machine |
| I23583 | VS030PMD | barcode | None | 1 | 0 | named_template_field | descriptive only; missing != No; stratified by exact machine |
| I23583 | VS04NIS | barcode | None | 0 | 1 | named_template_field | descriptive only; missing != No; stratified by exact machine |
| I23583 | VS04PED | barcode | None | 1 | 0 | named_template_field | descriptive only; missing != No; stratified by exact machine |
| I23583 | VS04PES | barcode | None | 1 | 0 | named_template_field | descriptive only; missing != No; stratified by exact machine |
| I23583 | VS06NED | barcode | None | 2 | 1 | named_template_field | descriptive only; missing != No; stratified by exact machine |
| I23583 | VS06PED | barcode | None | 0 | 1 | named_template_field | descriptive only; missing != No; stratified by exact machine |
| I23583 | VS06PES | barcode | None | 0 | 2 | named_template_field | descriptive only; missing != No; stratified by exact machine |
| I23583 | VS06PMD | barcode | None | 0 | 1 | named_template_field | descriptive only; missing != No; stratified by exact machine |
| I23583 | VS08NED | barcode | None | 2 | 0 | named_template_field | descriptive only; missing != No; stratified by exact machine |
| I23583 | VS08PED | barcode | None | 1 | 1 | named_template_field | descriptive only; missing != No; stratified by exact machine |
| I23583 | VS08PES | barcode | None | 0 | 2 | named_template_field | descriptive only; missing != No; stratified by exact machine |
| I23583 | VS08PMD | barcode | None | 0 | 1 | named_template_field | descriptive only; missing != No; stratified by exact machine |
| I23583 | VS08PVD | barcode | None | 0 | 1 | named_template_field | descriptive only; missing != No; stratified by exact machine |
| I23583 | VS10NVD | barcode | None | 1 | 0 | named_template_field | descriptive only; missing != No; stratified by exact machine |
| I23583 | VS030NED | blow_off | /Scelta2 | 1 | 1 | named_template_field | descriptive only; missing != No; stratified by exact machine |
| I23583 | VS030PED | blow_off | /Scelta1 | 0 | 1 | named_template_field | descriptive only; missing != No; stratified by exact machine |
| I23583 | VS030PED | blow_off | /Scelta2 | 0 | 1 | named_template_field | descriptive only; missing != No; stratified by exact machine |
| I23583 | VS030PES | blow_off | /Scelta2 | 0 | 1 | named_template_field | descriptive only; missing != No; stratified by exact machine |
| I23583 | VS030PMD | blow_off | /Scelta2 | 1 | 0 | named_template_field | descriptive only; missing != No; stratified by exact machine |
| I23583 | VS04NIS | blow_off | /Scelta1 | 0 | 1 | named_template_field | descriptive only; missing != No; stratified by exact machine |
| I23583 | VS04PED | blow_off | /Scelta2 | 1 | 0 | named_template_field | descriptive only; missing != No; stratified by exact machine |
| I23583 | VS04PES | blow_off | /Scelta2 | 1 | 0 | named_template_field | descriptive only; missing != No; stratified by exact machine |
| I23583 | VS06NED | blow_off | /Scelta2 | 2 | 1 | named_template_field | descriptive only; missing != No; stratified by exact machine |
| I23583 | VS06PED | blow_off | /Scelta2 | 0 | 1 | named_template_field | descriptive only; missing != No; stratified by exact machine |
| I23583 | VS06PES | blow_off | /Scelta2 | 0 | 2 | named_template_field | descriptive only; missing != No; stratified by exact machine |
| I23583 | VS06PMD | blow_off | /Scelta2 | 0 | 1 | named_template_field | descriptive only; missing != No; stratified by exact machine |
| I23583 | VS08NED | blow_off | /Scelta2 | 2 | 0 | named_template_field | descriptive only; missing != No; stratified by exact machine |
| I23583 | VS08PED | blow_off | /Scelta2 | 1 | 1 | named_template_field | descriptive only; missing != No; stratified by exact machine |
| I23583 | VS08PES | blow_off | /Scelta1 | 0 | 1 | named_template_field | descriptive only; missing != No; stratified by exact machine |
| I23583 | VS08PES | blow_off | /Scelta2 | 0 | 1 | named_template_field | descriptive only; missing != No; stratified by exact machine |

## Vorschlag für Phasen 5–7

5: Gruppen-/Variantenwahl und noch rohe OCL-Kontrollen fachlich zuordnen; Regeln pro Vorkommen aus konsistenten Aufträgen ableiten. Varianten/Modelle stratifizieren, Fallzahlen und jüngste belastbare Historie ausweisen; unklare Regeln REVIEW.
6: Festgelegte Reihenfolge der Konfigurationsschritte implementieren; Alternativen, negative Mengen und zulässige Zwischeneltern zuerst fachlich klären. Jede Änderung mit Vorkommens-ID und Begründung protokollieren.
7: Leave-one-out ohne Testauftrags-Leakage durchführen; Strukturprüfungen auf allen Zweigen und Precision/Recall/F1 auf exakten Codes sowie Revisionsabweichungen getrennt berichten.

**Run 1 endet hier. Phasen 5–8 sind nicht ausgeführt.**