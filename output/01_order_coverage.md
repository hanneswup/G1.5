# Phase 1 – Auftragsabdeckung

| metric | count |
| --- | --- |
| OCL PDFs | 411 |
| OCL OdPs | 411 |
| History OdPs | 2629 |
| Union OdPs | 2885 |
| New OCL + history + exact G1.5 master | 74 |
| Usable after consistency checks | 50 |
| Usable machine codes | 27 |

Die letzte Nummer des OCL-Dateinamens wird als Text-OdP verwendet. Maschinen werden über den exakten Historiencode mit dem Master verbunden. Keine unscharfen, revidierten oder umformatierten Maschinencodes. Für Aufträge ohne Historie ist nur ein eindeutiger Attributabgleich mit einem existierenden Master erlaubt; diese Aufträge sind nicht für Regelfindung nutzbar.

Regelfindung erfordert zusätzlich ein eindeutig ausgewähltes G1.5-OCL-Modell ohne Konflikt mit Historie/Versorgung/Technikseite. Unbekannte/gescannte Formate bleiben ausgeschlossen. Modellfamilie aus Historie wird als solche gekennzeichnet und ersetzt keine OCL-Auswahl.

## Ausschlussgründe (kombiniert)

| reason | orders |
| --- | --- |
| no_ocl | 2474 |
| ocl_old;family_G2;no_history;no_exact_master | 66 |
| ocl_old | 62 |
| ocl_unknown;family_UNKNOWN;no_history;no_exact_master | 60 |
| ocl_old;family_UNKNOWN;no_history;no_exact_master | 54 |
| usable | 50 |
| family_G2;no_history;no_exact_master;selected_model_unresolved | 41 |
| family_UNKNOWN;no_history;no_exact_master;selected_model_unresolved | 28 |
| selected_model_unresolved | 24 |
| ocl_unknown | 19 |
| no_history | 3 |
| no_history;no_exact_master | 3 |
| ocl_unknown;family_G2;no_history;no_exact_master | 1 |

## Nutzbare OdPs

| odp | machine_code | selected_ocl_model | order_date |
| --- | --- | --- | --- |
| 21003678 | VS06PED | VS 6/2 |  |
| 21004475 | VS030PED | VS 3/2 |  |
| 21004517 | VS08PED | VS 8/2 |  |
| 21004536 | VS08PED | VS 8/2 |  |
| 21004641 | VS06NED | VS 6/1 |  |
| 21004669 | VS06PMD | VS 6/2 |  |
| 22000135 | VS08PES | VS 8/2 |  |
| 22000450 | VS030NED | VS 3/1 |  |
| 22001889 | VS04PED | VS 4/2 |  |
| 22001901 | VS12PID | VS 12/2 |  |
| 22002183 | VS030PES | VS 3/2 |  |
| 22002410 | VS08PES | VS 8/2 |  |
| 22002487 | VS04NIS | VS 4/1 |  |
| 22002523 | VS08PMD | VS 8/2 |  |
| 22003353 | VS030NED | VS 3/1 |  |
| 22003415 | VS06PES | VS 6/2 |  |
| 22003456 | VS06PED | VS 6/2 |  |
| 22003709 | VS06PES | VS 6/2 |  |
| 22004125 | VS030PED | VS 3/2 |  |
| 22004317 | VS08PED | VS 8/2 |  |
| 23000366 | VS08PED | VS 8/2 |  |
| 23000379 | VS08PES | VS 8/2 |  |
| 23000587 | VS030NCD | VS 3/1 |  |
| 23001602 | VS06PMD | VS 6/2 |  |
| 23001669 | VS08PVD | VS 8/2 |  |
| 23001937 | VS08NES | VS 8/1 |  |
| 23002443 | VS06NED | VS 6/1 |  |
| 23002508 | VS04PES | VS 4/2 |  |
| 23002635 | VS12NED | VS 12/1 |  |
| 23002639 | VS12NES | VS 12/1 |  |
| 23002643 | VS12NES | VS 12/1 |  |
| 23002650 | VS10PED | VS 10/2 |  |
| 23002657 | VS10PES | VS 10/2 |  |
| 23002664 | VS08NES | VS 8/1 |  |
| 23002877 | VS04NES | VS 4/1 |  |
| 23002895 | VS08NED | VS 8/1 |  |
| 23003994 | VS08PED | VS 8/2 |  |
| 23004002 | VS08PMS | VS 8/2 |  |
| 23004118 | VS08PED | VS 8/2 |  |
| 23004123 | VS08PES | VS 8/2 |  |
| 23004128 | VS12PED | VS 12/2 |  |
| 23004351 | VS08PED | VS 8/2 |  |
| 23004426 | VS04PED | VS 4/2 |  |
| 24000582 | VS08NED | VS 8/1 |  |
| 24001080 | VS030NED | VS 3/1 |  |
| 24001084 | VS08NED | VS 8/1 |  |
| 24001205 | VS08PED | VS 8/2 |  |
| 24001225 | VS030PMD | VS 3/2 |  |
| 24001309 | VS10NVD | VS 10/1 |  |
| 24002734 | VS06NED | VS 6/1 |  |

Vollständige Schlüsseltabelle: data/processed/orders.csv. Leeres order_date bedeutet nicht eindeutig normalisierbares oder nicht vorhandenes Datum; Jahreszahlen aus OdPs werden nicht als echtes Datum ausgegeben.