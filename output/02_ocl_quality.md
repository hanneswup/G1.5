# Phase 2 – OCL-Qualität

118 OdPs im geforderten neuen Format (ohne explizite G2-Auswahl); 1251 extrahierte Feldwerte. 262 andere/unbekannte Formate protokolliert.

Priorität: AcroForm /V → pdfplumber mit festen Feldnamen und expliziten Trennzeichen → Markdown mit fester Unit-model-Zeile. Nicht markierte Optionen und gedruckte Standardtexte werden nicht als ausgewählte Optionen interpretiert. Fehlende /V-Werte bleiben unbekannt.

Feste Feldliste aus den AcroForm-Namen der bestätigten neuen Vorlagen: ocl_field_catalog.csv. Unbenannte Checkboxen bleiben rohe Exportwerte und benötigen fachliche Zuordnung. Die vier Kern-Radiogruppen wurden mit ihren Widgetpositionen und gedruckten Labels abgeglichen; andere Radiowerte bleiben raw.

Nur exakt „Available options checklist“ + „Steelco“ im Seitenkopf gilt als neu. Revisionsnummer oder Jahreszahl allein genügt nicht. „Order check list VS …“ wird entsprechend dem Auftrag nicht aufgenommen. Bei Scans ohne lesbaren Seitenkopf wird das Format als unknown protokolliert. Die Bildanzahl ist kein verlässliches Kriterium (Logos/zusammengesetzte Bilder).

## Füllraten und Werte

| field | filled_orders | denominator | fill_rate | distinct_values |
| --- | --- | --- | --- | --- |
| altitude | 47 | 118 | 0.3983 | ["/Scelta1", "/Scelta3"] |
| barcode | 28 | 118 | 0.2373 | ["None"] |
| blow_off | 43 | 118 | 0.3644 | ["/Scelta1", "/Scelta2"] |
| blow_off_collection | 32 | 118 | 0.2712 | ["/Scelta3", "/Scelta4"] |
| compressed_air_position | 28 | 118 | 0.2373 | ["/Scelta6", "/Scelta9"] |
| control_panel_language | 77 | 118 | 0.6525 | ["CHINESE", "CROATIAN", "DUTCH", "ENGLISH", "E__N__G__L__I_S H", "FRENCH", "GERMAN", "ITALIAN", "RUSSIAN", "SPANISH", "SWEDISH"] |
| conveyors | 28 | 118 | 0.2373 | ["None", "Unloading side"] |
| destination_country | 47 | 118 | 0.3983 | ["Bangladesh", "Brazil", "Costa Rica", "Croatia", "Czech Rep.", "Ecuador", "France", "Germany", "INDIA", "ISRAEL", "India", "Ireland", "Italy", "Lebanon", "MEXICO", "Netherlands", "SPAIN", "Tunisie", "UK", "Yemen"] |
| eco2 | 2 | 118 | 0.0169 | ["Yes"] |
| electrical_connection_position | 28 | 118 | 0.2373 | ["/Scelta3", "/Scelta4"] |
| electrical_supply_position | 28 | 118 | 0.2373 | ["/Scelta5", "/Scelta8"] |
| form_10_hmi | 0 | 118 | 0.0 | [] |
| form_316_l | 0 | 118 | 0.0 | [] |
| form_4d_sensor | 0 | 118 | 0.0 | [] |
| form_4d_setup | 0 | 118 | 0.0 | [] |
| form_7_remoted | 0 | 118 | 0.0 | [] |
| form_915 | 0 | 118 | 0.0 | [] |
| form_950 | 0 | 118 | 0.0 | [] |
| form_above_2000_meters_asl | 4 | 118 | 0.0339 | ["2.240", "2500", "2800", "Approximately 25 meters"] |
| form_acoustic | 0 | 118 | 0.0 | [] |
| form_autom_air_detector | 0 | 118 | 0.0 | [] |
| form_autostart | 0 | 118 | 0.0 | [] |
| form_back_paneling | 0 | 118 | 0.0 | [] |
| form_base_tray | 0 | 118 | 0.0 | [] |
| form_blow_off_valves | 0 | 118 | 0.0 | [] |
| form_check_box1 | 0 | 118 | 0.0 | [] |
| form_check_box21 | 0 | 118 | 0.0 | [] |
| form_check_box22 | 0 | 118 | 0.0 | [] |
| form_check_box23 | 0 | 118 | 0.0 | [] |
| form_check_box24 | 0 | 118 | 0.0 | [] |
| form_check_box25 | 0 | 118 | 0.0 | [] |
| form_check_box26 | 0 | 118 | 0.0 | [] |
| form_check_box28 | 0 | 118 | 0.0 | [] |
| form_check_box29 | 0 | 118 | 0.0 | [] |
| form_check_box30 | 0 | 118 | 0.0 | [] |
| form_check_box31 | 9 | 118 | 0.0763 | ["Yes"] |
| form_check_box32 | 4 | 118 | 0.0339 | ["Yes"] |
| form_check_box33 | 4 | 118 | 0.0339 | ["Yes"] |
| form_check_box35 | 3 | 118 | 0.0254 | ["Yes"] |
| form_check_box36 | 5 | 118 | 0.0424 | ["Yes"] |
| form_check_box37 | 0 | 118 | 0.0 | [] |
| form_check_box38 | 2 | 118 | 0.0169 | ["Yes"] |
| form_check_box39 | 17 | 118 | 0.1441 | ["Yes"] |
| form_check_box40 | 3 | 118 | 0.0254 | ["No", "Yes"] |
| form_check_box41 | 0 | 118 | 0.0 | [] |
| form_check_box42 | 0 | 118 | 0.0 | [] |
| form_check_box43 | 1 | 118 | 0.0085 | ["Yes"] |
| form_check_box44 | 0 | 118 | 0.0 | [] |
| form_check_box45 | 15 | 118 | 0.1271 | ["Yes"] |
| form_check_box450 | 6 | 118 | 0.0508 | ["No", "Yes"] |
| form_check_box46 | 30 | 118 | 0.2542 | ["No", "Yes"] |
| form_check_box47 | 10 | 118 | 0.0847 | ["No", "Yes"] |
| form_check_box48 | 1 | 118 | 0.0085 | ["No"] |
| form_check_box489 | 0 | 118 | 0.0 | [] |
| form_check_box490 | 1 | 118 | 0.0085 | ["Yes"] |
| form_check_box55 | 0 | 118 | 0.0 | [] |
| form_check_box65 | 0 | 118 | 0.0 | [] |
| form_check_box66 | 0 | 118 | 0.0 | [] |
| form_checkbox_51 | 2 | 118 | 0.0169 | ["2", "x"] |
| form_degassing | 0 | 118 | 0.0 | [] |
| form_floor_anchoring | 0 | 118 | 0.0 | [] |
| form_frame_for_stacking | 0 | 118 | 0.0 | [] |
| form_free_contacts | 0 | 118 | 0.0 | [] |
| form_gasket_compressed_air | 0 | 118 | 0.0 | [] |
| form_gauges_set | 0 | 118 | 0.0 | [] |
| form_indiopendent_recorder | 0 | 118 | 0.0 | [] |
| form_p_ressure_reducer_2 | 0 | 118 | 0.0 | [] |
| form_performance | 0 | 118 | 0.0 | [] |
| form_pipework | 0 | 118 | 0.0 | [] |
| form_pressure_reducer_1 | 0 | 118 | 0.0 | [] |
| form_price_list_year | 47 | 118 | 0.3983 | ["2021", "2022", "2023"] |
| form_quantity_start_up_kit | 0 | 118 | 0.0 | [] |
| form_r_l_top_paneling | 0 | 118 | 0.0 | [] |
| form_thermocouple | 0 | 118 | 0.0 | [] |
| form_ups | 0 | 118 | 0.0 | [] |
| generator_purge | 47 | 118 | 0.3983 | ["No", "Yes"] |
| installation_country | 47 | 118 | 0.3983 | ["Bangladesh", "Brazil", "Costa Rica", "Croatia", "Czech Rep.", "Ecuador", "France", "Georgia", "Germany", "INDIA", "ISRAEL", "India", "Italy", "Lebanon", "MEXICO", "Netherlands", "Pakistan", "SPAIN", "Tunisie", "UK", "Yemen"] |
| iq_oq_fat | 4 | 118 | 0.0339 | ["Yes"] |
| jacket_316l | 3 | 118 | 0.0254 | ["No", "Yes"] |
| ncg_sensor | 1 | 118 | 0.0085 | ["Yes"] |
| order_date | 47 | 118 | 0.3983 | ["01/01/2021", "01/01/2022", "01/09/2022", "02/04/2024", "02/05/2022", "04/03/2024", "05/10/2021", "06/06/2022", "06/10/2023", "06/12/2022", "07/03/2024", "07/06/2023", "07/07/2023", "07/08/2023", "08/03/2023", "08/05/2023", "09/023/2022", "10/03/2022", "10/09/2024", "11.10.2022", "12/07/2023", "12/08/2024", "12/10/2022", "13/05/2022", "14.09.2023", "14/08/2022", "15/07/2022", "16/09/2022", "17/10/2022", "17/12/2020", "18.01.2024", "20/01/2022", "20/03/2024", "21/03/2023", "22/03/2022", "22/03/2024", "25/02/2022", "25/05/2021", "25/05/2023", "26.05.2023", "26/04/2023", "26/06/2023", "26/10/2021", "29/05/2023"] |
| packaging | 75 | 118 | 0.6356 | ["Wooden cage (Standard)", "Wooden cage + Barrier bag"] |
| polishing | 2 | 118 | 0.0169 | ["No", "Yes"] |
| pressure_reducer | 0 | 118 | 0.0 | [] |
| prion_cycle | 47 | 118 | 0.3983 | ["No", "Yes"] |
| quantity | 47 | 118 | 0.3983 | ["1", "2", "3"] |
| remote_steam_generator | 28 | 118 | 0.2373 | ["None"] |
| remote_vacuum_pump | 28 | 118 | 0.2373 | ["None"] |
| softened_water | 28 | 118 | 0.2373 | ["/Scelta2", "/Scelta4"] |
| steam_feeding | 43 | 118 | 0.3644 | ["E", "I", "M", "V"] |
| steam_supply_position | 28 | 118 | 0.2373 | ["/Scelta5", "/Scelta6"] |
| technical_area | 28 | 118 | 0.2373 | ["D", "S"] |
| transport_method | 47 | 118 | 0.3983 | ["Sea", "Truck (Standard)"] |
| unit_model | 71 | 118 | 0.6017 | ["VS 1/1 - Single Door Version", "VS 10/1", "VS 10/2", "VS 12/1", "VS 12/2", "VS 2/1 - Single Door Version", "VS 2/2 - Double Door Version", "VS 3/1", "VS 3/2", "VS 4/1", "VS 4/2", "VS 6/1", "VS 6/2", "VS 8/1", "VS 8/2"] |
| user_manual_language | 76 | 118 | 0.6441 | ["CHINESE", "CROATIAN", "DUTCH", "ENGLISH", "FRENCH", "GERMAN", "ITALIAN", "RUSSIAN", "SPANISH", "SWEDISH"] |
| vacuum_pump_frame | 0 | 118 | 0.0 | [] |
| validation | 1 | 118 | 0.0085 | ["Yes"] |
| vessel_316ti | 0 | 118 | 0.0 | [] |
| visual_level | 1 | 118 | 0.0085 | ["No"] |

## Nicht vollständig parsbare neue OCLs

| odp | file | reason |
| --- | --- | --- |
| 21003910 | 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/21001246_21-000444_21003910.pdf | new format but no reliably selected model extracted |
| 21004013 | 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/21001286_21-000453_21004013.pdf | new format but no reliably selected model extracted |
| 21004377 | 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/21001373_21-000480_21004377.pdf | new format but no reliably selected model extracted |
| 21004526 | 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/21001394_21-000506_21004526.pdf | new format but no reliably selected model extracted |
| 21004794 | 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/21001507_21-000528_21004794.pdf | new format but no reliably selected model extracted |
| 22000117 | 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/22000080_22-000012_22000117.pdf | new format but no reliably selected model extracted |
| 22000252 | 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/22000095_22-000029_22000252.pdf | new format but no reliably selected model extracted |
| 22000262 | 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/22000096_22-000030_22000262.pdf | new format but no reliably selected model extracted |
| 22000278 | 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/22000104_22-000031_22000278.pdf | new format but no reliably selected model extracted |
| 22000387 | 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/22000170_22-000044_22000387.pdf | new format but no reliably selected model extracted |
| 22000957 | 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/22000271_22-000117_22000957.pdf | new format but no reliably selected model extracted |
| 22001193 | 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/22000333_22-000162_22001193.pdf | new format but no reliably selected model extracted |
| 22001600 | 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/22000524_22-000226_22001600.pdf | new format but no reliably selected model extracted |
| 22002396 | 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/22000725_22-000347_22002396.pdf | new format but no reliably selected model extracted |
| 22002826 | 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/22000909_22-000395_22002826.pdf | new format but no reliably selected model extracted |
| 22002836 | 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/22000910_22-000397_22002836.pdf | new format but no reliably selected model extracted |
| 22002852 | 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/22000912_22-000400_22002852.pdf | new format but no reliably selected model extracted |
| 22002975 | 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/22000939_22-000416_22002975.pdf | new format but no reliably selected model extracted |
| 22003919 | 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/22001322_22-000522_22003919.pdf | new format but no reliably selected model extracted |
| 22003964 | 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/22001331_22-000530_22003964.pdf | new format but no reliably selected model extracted |
| 22004121 | 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/22001446_22-000535_22004121.pdf | new format but no reliably selected model extracted |
| 23004519 | 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/22001447_23-000536_23004519.pdf | new format but no reliably selected model extracted |
| 23004547 | 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/22001447_23-000537_23004547.pdf | new format but no reliably selected model extracted |
| 23004551 | 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/22001447_23-000538_23004551.pdf | new format but no reliably selected model extracted |
| 22004193 | 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/22001531_22-000544_22004193.pdf | new format but no reliably selected model extracted |
| 22004221 | 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/22001537_22-000548_22004221.pdf | new format but no reliably selected model extracted |
| 22004235 | 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/22001541_22-000550_22004235.pdf | new format but no reliably selected model extracted |
| 22004256 | 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/22001583_22-000553_22004256.pdf | new format but no reliably selected model extracted |
| 22004288 | 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/22001604_22-000560_22004288.pdf | new format but no reliably selected model extracted |
| 23000490 | 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/23000267_23-000052_23000490.pdf | new format but no reliably selected model extracted |
| 23000601 | 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/23000356_23-000067_23000601.pdf | new format but no reliably selected model extracted |
| 23001882 | 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/23000667_23-000232_23001882.pdf | new format but no reliably selected model extracted |
| 23002002 | 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/23000749_23-000246_23002002.pdf | new format but no reliably selected model extracted |
| 23002383 | 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/23000839_23-000291_23002383.pdf | new format but no reliably selected model extracted |
| 23002706 | 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/23001007_23-000322_23002706.pdf | new format but no reliably selected model extracted |
| 23002712 | 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/23001009_23-000324_23002712.pdf | new format but no reliably selected model extracted |
| 23002765 | 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/23001074_23-000328_23002765.pdf | new format but no reliably selected model extracted |
| 23002769 | 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/23001075_23-000329_23002769.pdf | new format but no reliably selected model extracted |
| 23002892 | 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/23001154_23-000347_23002892.pdf | new format but no reliably selected model extracted |
| 23004005 | 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/23001216_23-000484_23004005.pdf | new format but no reliably selected model extracted |
| 23004013 | 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/23001216_23-000485_23004013.pdf | new format but no reliably selected model extracted |
| 23004153 | 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/23001362_23-000498_23004153.pdf | new format but no reliably selected model extracted |
| 23004213 | 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/23001399_23-000503_23004213.pdf | new format but no reliably selected model extracted |
| 23004456 | 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/23001545_23-000527_23004456.pdf | new format but no reliably selected model extracted |
| 24000139 | 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/24000114_24-000010_24000139.pdf | new format but no reliably selected model extracted |
| 24000178 | 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/24000139_24-000013_24000178.pdf | new format but no reliably selected model extracted |
| 25000423 | 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/25000260_25-000140_25000423.pdf | new format but no reliably selected model extracted |

Vollständige Ausschlussliste: data/processed/ocl_skipped.csv. Parserwarnungen: output/pdf_parser_warnings.log. Formular-Defaults können gespeicherte Standardwerte sein; keine Aussage, ob der Kunde sie aktiv bestätigt hat.