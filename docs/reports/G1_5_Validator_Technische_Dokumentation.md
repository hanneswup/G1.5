# G1.5 Validator – Use Case und technische Dokumentation

Stand: 22. Oktober 2026. Technische Bestandsaufnahme anhand der lokalen Implementierung. Diese Dokumentation beschreibt das fachliche Ziel, den implementierten Prototyp und die noch fehlenden Voraussetzungen. Sie ist keine technische Produktionsfreigabe.

## 1. Ausgangslage und fachliches Ziel

Eine Order Checklist (OCL) beschreibt die bestellte Maschine und ihre ausgewählten Ausstattungen. Die Super-BOM enthält dagegen zahlreiche mögliche Baugruppen, Teile und Alternativen. Historische Produktionsaufträge zeigen, welche Materialcodes früher tatsächlich verwendet wurden. Der Use Case besteht darin, diese Daten nachvollziehbar zusammenzuführen und daraus langfristig eine technisch korrekte Auftragsstückliste abzuleiten.

Die Schwierigkeit ist die unterschiedliche Granularität: Eine Kundenoption kann mehrere technische Änderungen auslösen; ein kommerzieller Verkaufscode ist nicht automatisch ein technisches Bauteil. Ein Material kann an mehreren Stellen der Super-BOM vorkommen. Die Anwesenheit eines Codes im historischen Auftrag verrät deshalb weder seine eindeutige Einbauposition noch den technischen Grund seiner Verwendung.

Zielprozess: OCL erfassen → Eingaben bestätigen → gültige Basis auswählen → freigegebene technische Optionsregeln anwenden → Struktur und Mengen prüfen → Ergebnis gegen eine bestätigte Sollstückliste validieren → Engineering-Freigabe.

Der aktuelle Stand deckt Erfassung, Review, Referenzsuche, Master-/Historienvergleich, einen VS08PED-Basisentwurf und eine regelbasierte Rückwärtsübersetzung ab. Die automatische Vorwärtskonfiguration mit technischen Ergänzungen, Entfernungen und Ersetzungen fehlt noch. Im Entwurf wird die gelieferte Basis unverändert übernommen.

## 2. Begriffe und Datenidentität

| Begriff | Bedeutung im System |
| --- | --- |
| OCL | Order Checklist: Eingabedokument für Modell, technische Ausführung und Optionen. |
| Super-BOM | Mehrstufige Masterstückliste mit potenziellen Alternativen; ohne Auswahl keine eindeutige Auftragskonfiguration. |
| Basisstückliste | Gelieferte Grundkonfiguration ohne zusätzliche Optionen; muss fachlich bestätigt werden. |
| Auftragsstückliste | Für einen konkreten Auftrag tatsächlich benötigte technische Struktur einschließlich Mengen. |
| Vater / Father / Padre | Übergeordnetes Bauteil bzw. übergeordnete Baugruppe einer Position. |
| Sohn / Son / Figlio | Direkt enthaltenes Teil oder Unterbaugruppe. Eine Unterbaugruppe kann Sohn und zugleich Vater sein. |
| occurrence_id | Identität eines konkreten Vorkommens in der Struktur, nicht nur eines Materialcodes. |
| OdP | Produktionsauftragskennung; wird wie Materialcodes als Text behandelt. |
| Kommerzieller Code | Verkaufsseitige Option oder Maschinenreferenz, getrennt vom technischen Material. |
| SAP-Verkaufsreferenz | Verkaufsseitiger Materialbezug aus Referenzquellen; kein automatischer Engineering-BOM-Bestandteil. |

Beispiel: Maschine → Türbaugruppe → Dichtung. Die Türbaugruppe ist Sohn der Maschine und Vater der Dichtung. Derselbe Dichtungscode kann zusätzlich in einer zweiten Tür vorkommen. Eine technische Änderung benötigt dann das richtige Vorkommen; ein globaler Austausch aller gleichen Codes wäre möglicherweise falsch.

## 3. Drei getrennte Verarbeitungspfade

Pfad A – Datenanalyse: Quelldateien inventarisieren, Masterstruktur normalisieren, historische Materialien und OCLs verarbeiten, verwendbare Aufträge bestimmen und exakte Code-Differenzen ausgeben. Einstieg: run_pipeline.py bzw. src/loris/pipeline.py. Die Pipeline ist bis Phase 4 implementiert.

Pfad B – Vorwärtsgerichteter Review-Entwurf: Eine OCL auslesen und prüfen, kommerzielle Referenzen vorschlagen, die gelieferte VS08PED-Basis laden und historische Unterschiede danebenstellen. Einstieg: Streamlit-Seite BOM prototype und src/loris/prototype.py. Dieser Pfad konfiguriert die Basis noch nicht technisch um.

Pfad C – Rückwärtsübersetzung: Eine ausgewählte Materialliste anhand freigegebener positiver Signaturen in kommerzielle Codes und anschließend OCL-Felder übersetzen. Einstieg: Streamlit-Seite Reverse validator, src/loris/reverse.py und alternativ run_validator.py. Dieser Motor ist ausführbar, benötigt aber freigegebene Mappingdaten.

Wichtig: Eine funktionierende Rückwärtsübersetzung ist kein Ersatz für einen Vorwärtskonfigurator. Aus der Aussage „Materialkombination A deutet auf Option B“ folgt keine vollständige Bauanweisung für B.

## 4. Architektur und Technologie

Die Anwendung ist eine lokale Python-Anwendung mit Streamlit-Oberfläche. Fachlogik liegt unter src/loris. Pandas verarbeitet tabellarische Daten; Parquet wird über PyArrow gelesen und geschrieben. Openpyxl liest und erzeugt XLSX-Dateien. Pypdf verarbeitet PDF-Formularobjekte, pdfplumber ergänzt Text- und Layoutinformationen. Pytest und Streamlit AppTest prüfen ausgewählte Logik- und Oberflächenabläufe.

Es gibt keine zentrale relationale Datenbank und keine gesonderte REST-API zwischen UI und Fachlogik. Streamlit ruft die Python-Funktionen direkt auf. Browserinteraktionen lösen Skript-Neuausführungen aus. Temporärer Bedienzustand liegt in st.session_state, persistente Uploadartefakte liegen im Dateisystem.

| Komponente | Zuständigkeit |
| --- | --- |
| streamlit_app.py | Navigation und Oberflächen für OCL, Auftragsvergleich, Referenzen, BOM-Prototyp und Rückwärtsvalidator. |
| io.py / pipeline.py | Quellensuche, Inventar, Caches, Ein-/Ausgabe und phasenweise Analyse. |
| decode.py | Maschinencode-Syntax, Decodifica-Mapping und Revisionskandidaten. |
| master_bom.py / validate.py | Strukturrekonstruktion, Vorkommensidentitäten und Strukturprüfungen. |
| ocl.py / ocl_semantics.py / upload.py | PDF-Extraktion, semantische Auswahlinterpretation und Uploadspeicherung. |
| web_review.py / commercial.py | Korrekturen, wirksame Feldwerte, kommerzielle Referenzen und Exporte. |
| diff.py / baseline.py / analysis.py | Codevergleich, explizite Variantenfilter und Analyseberichte. |
| prototype.py | VS08PED-Standardimport, Kompatibilität, Historienbelege und Entwurfsexport. |
| reverse.py / reverse_candidates.py | Freigegebene Materialsignaturen sowie getrennte beschreibende Kandidatenanalysen. |
| validator_workbook.py / run_validator.py | Excel-basierter Rückwärtsvalidator und unabhängige Python-Auswertung. |
| engine.py / rules.py | Vorwärtsmotor und allgemeine Vorwärtsregelableitung sind derzeit Platzhalter. |

## 5. Quellen, Speicherung und Provenienz

Die Hauptquellen sind der mehrstufige AS400-Master, historische Komponentenlisten, Cusano-Gruppen-/Variantenbeziehungen, OCL-PDFs, das Maschinenmodell-Workbook mit Decodifica sowie kommerzielle Referenzen. Für den Prototyp kommt die Datei 00_INPUT Documents/Standard BOM/BOM example without Optional.xlsx hinzu.

data/processed enthält normalisierte Tabellen, etwa master_bom.parquet, history.parquet, orders.csv, ocl_long.csv, ocl_wide.csv und Differenzberichte. output enthält Analyseberichte und Dokumentationen. validator enthält die gepflegten Rückwärtsregeln, den OCL-Katalog und Kandidaten-/Backtestdateien. mockup/data.js ist der vorhandene Snapshot für die Streamlit-Seite Order analysis.

Uploadverzeichnis: data/uploads/<zufällige UUID>/. Es enthält source.pdf, Extraktionsartefakte und review.json. Gespeicherte manuelle Prüfung steht separat in manual_review.json. Originalextraktion und manuelle Änderungen bleiben dadurch unterscheidbar. Ein erneuter Upload erzeugt grundsätzlich einen neuen Speicherbereich.

Die Analysepipeline verwendet Quellhashes und überprüft Quellen nach dem Lauf. Der Entwurfsexport hält den SHA-256 der Standarddatei fest. Das unterstützt Rückverfolgbarkeit, ist aber noch kein vollständig versioniertes Freigabesystem. Insbesondere bindet der Prototyp nicht automatisch alle Mappingstände und Quelldateiversionen zu einem unveränderlichen Release zusammen.

## 6. Maschinencode-Decodierung in decode.py

export_mapping liest das Blatt Decodifica mit openpyxl im read_only-/data_only-Modus. Die Einträge a bis e werden in die Felder model, capacity, doors, steam und utility überführt. Kapazitätsangaben werden aus STU-Texten extrahiert; für die übrigen Bedeutungen werden Code-Gleichheitsmuster ausgewertet. Das Ergebnis wird als machine_decode_mapping.csv ausgegeben.

decode_machine erwartet das Muster ([A-Z]{2})(\d{2,3})([A-Z])([A-Z])([A-Z]). Es zerlegt den Code in Modellpräfix, Kapazitätssegment, Tür-, Dampf- und Seitenkennung. Jede Kennung wird gegen das Mapping geprüft; ungültige Syntax und nicht unterstützte Ausprägungen führen zu ValueError.

Zwei- und dreistellige Kapazitätssegmente werden nur für die Anzeige unterschiedlich ausgewertet. Bei drei Ziffern verwendet der Code eine Ganzzahldivision durch zehn. Der Originalcode bleibt als machine_code und das Originalsegment als capacity_segment erhalten. Es wird beim Mastervergleich kein automatischer Alias zwischen beispielsweise VS080… und VS08… erzeugt.

Die Zuordnung zwischen Legenda-Anzeigen und Decodifica-Codes enthält bekannte Abweichungen, die separat protokolliert werden. split_revision behandelt bei H-Codes den letzten alphabetischen Buchstaben als Revisionskandidaten. Das ist eine vereinfachte Heuristik; mehrteilige Fertigungssuffixe sind fachlich zu klären und begründen keine automatische Teilegleichheit.

## 7. Rekonstruktion der Super-BOM

normalize_master liest die Zeilen in Quellreihenfolge. Level 0 startet einen Maschinenblock und setzt einen Ebenen-Stack zurück. Bei Level n wird das zuletzt aktive Vorkommen auf Level n−1 als struktureller Vater verwendet. Ist dieses nicht vorhanden, bricht die Normalisierung mit einem Fehler ab.

Jede Position bekommt einen eigenen Pfad: zum Beispiel VS08PED/root01/0001/0002. root01 unterscheidet Wurzeln desselben Maschinenblocks; lokale Kinderordinale bilden den Pfad. Gleichnamige Materialien werden nicht zusammengeführt. seq, source_row und source_position bewahren Reihenfolge, Zeilennachweis und AS400-Sequenz.

declared_parent_code enthält zusätzlich den expliziten Padre-Code aus der Quelle. validate_tree prüft unter anderem doppelte Vorkommensidentitäten, nichttextuelle Codes, Reihenfolge, Wurzeln mit Vater, fehlende Väter, Ebenensprünge und Abweichungen zwischen strukturellem und deklariertem Vater.

node_type stammt aus Tp. is_phantom ist derzeit genau dann wahr, wenn Tp den Textwert 0 hat. parent_type bezeichnet den Typ des unmittelbaren strukturellen Vaters. Die Interpretation als Phantom ist vorläufig; eine endgültige fachliche Semantik und daraus folgende Auflösungsregeln sind noch nicht freigegeben.

enrich_groups verbindet Cusano-Beziehungen über Vater-/Kind-Code und bevorzugt identische Quellsequenzen. Eindeutige Ersatztreffer ohne Sequenzgleichheit werden gesondert markiert; mehrere Kandidaten bleiben als Daten erhalten. Der Import vervielfacht dadurch keine Stücklistenvorkommen.

filter_baseline schließt Varianten nur bei expliziter Gruppenauswahl und exakt bestätigtem Parent-Child-Position-Match aus. Untergeordnete Positionen eines ausgeschlossenen Vorfahren werden ebenfalls ausgeschlossen. Ohne belegte Auswahl bleibt die Baseline eine ungefilterte Obermenge möglicher Alternativen.

## 8. PDF-Upload und Extraktionslogik

review_upload prüft die PDF-Dateiendung, den Header %PDF- und die maximale Dateigröße von 25 MiB. Der Dateiname wird auf den letzten Pfadbestandteil reduziert. Die Datei wird in einem UUID-Verzeichnis gespeichert. Nicht lesbare bzw. ungeeignete PDFs führen zu einer Fehlermeldung; die Routine garantiert dabei keine automatische Bereinigung bereits angelegter Uploadverzeichnisse.

EXTRACTION_VERSION ist derzeit 2. Der Extraktionsdatensatz enthält unter anderem id, filename, sha256, pages, ocl_format, model, fields, warnings, first_page_text und raw_form_fields. Für bekannte Vorlagen werden Formularnamen auf semantische Feldnamen abgebildet. Bei nicht akzeptierten Vorlagen bleiben Werte Rohdaten und erfordern Review.

Der semantische Parser kombiniert Formularzustände mit gedruckten Beschriftungen. Pypdf liefert Widgets und Zustände wie /V, /AS und /AP. Pdfplumber liefert Text, Tabellenbegrenzungen und Koordinaten. PDF-Koordinaten werden in Seitenpositionen umgerechnet; die zugehörige Tabellenzeile wird ausgeschnitten und mit bekannten Beschriftungsankern verglichen.

Checkboxen erhalten Selected, Not selected oder Unknown. Ein gesetzter Appearance-State wird nur akzeptiert, wenn er mit dem Rohwert vereinbar ist. Ein explizites /Off wird unter passenden Appearance-Bedingungen als nicht gewählt erkannt. Fehlende oder widersprüchliche Zustände bleiben unbekannt.

Radiogruppen sind für bekannte Alternativen definiert, etwa steam_feeding mit V/E/I/E/V/E/I und technical_area mit Right/Left. Die tatsächlichen Alternativwerte sind einzelne Zeichenfolgen, insbesondere E/V und E/I. Gedrucktes Layout und erwartete Auswahlmöglichkeiten werden mitgeprüft. Wiederholte Optionszeilen werden durch zusätzliche Identitäten erhalten, statt still zusammengeführt zu werden.

Der Parser ist deterministisch und vorlagenabhängig; er ist kein universeller Dokumentenversteher. Für Scans steht derzeit keine OCR zur Verfügung. Layoutabweichungen, fehlende Formulardaten und unbekannte Revisionen können manuelle Eingaben erfordern. Ein fehlender Wert ist keine bestätigte Abwahl.

## 9. Manuelle Prüfung und wirksame Werte

review_rows erzeugt editierbare Zeilen und ergänzt bekannte, im PDF fehlende Felder. Technische Angaben stehen vor administrativen Informationen. save_review überprüft Anzahl und Reihenfolge der Feldstruktur. Bestätigte leere Werte, Unknown und rohe Auswahlzustände beginnend mit / werden zurückgewiesen; bestätigte Checkboxoptionen müssen Selected oder Not selected sein.

effective_fields verwendet nur bestätigte manuelle Einträge als Überschreibung der Extraktion. Unbestätigte Änderungen sind somit kein wirksamer Ersatz. Bestätigte Einträge für zuvor fehlende Felder werden ergänzt. Jeder Wert trägt eine Review-Herkunft, etwa Manually confirmed oder Extracted; not confirmed.

Die Speicherung schreibt zunächst eine temporäre JSON-Datei und ersetzt dann manual_review.json. Das reduziert das Risiko einer unvollständigen Einzeldatei beim Schreiben, ist jedoch kein mehrbenutzerfähiges Transaktions- oder Konfliktmanagement. Es gibt keine digitale Unterschrift oder rollenbasierte fachliche Freigabe.

## 10. Kommerzielle Referenzen und ihre Grenzen

commercial_assessment normalisiert das OCL-Modell, ermittelt seine Modellfamilie und prüft bekannte semantische Felder gegen Beschreibungsmuster im Referenzkatalog. Die Daten stammen aus den registrierten Verkaufsoptionen und Preislisteninformationen. Workbook- und PDF-Nachweise werden in den Vorschlägen mitgeführt.

Explizit nicht gewählte Optionen werden übersprungen. Unbekannte oder nicht bestätigte Auswahlzustände führen zu Lückenhinweisen. Ein fehlender Heizungswert wird nicht als V angenommen. Modellgeltung und Quellenkonflikte werden sichtbar gemacht. Treffen ausgewählte Codes auf katalogisierte Ausschlüsse, wird ein Selection Conflict ausgewiesen; eine technische Konfliktlösung erfolgt nicht automatisch.

Der Referenzkatalog hat einen Gültigkeitsbezug auf 2026. Daraus folgt keine rückwirkende Freigabe historischer Aufträge. Die Standardbeschreibung im hochgeladenen PDF bleibt von der Standardbeschreibung des Referenzkatalogs getrennt.

Für kommerzielle Vorschläge erzeugt die App Engineering-BOM-Lücken mit leerem technischem Bestandteil und leerer Menge. Genau diese Leerstelle bezeichnet die fehlende fachliche Beziehung zwischen Verkaufsoption und technischer Umsetzung.

## 11. Historischer Materialvergleich

compare_codes bildet für einen Auftrag die Vereinigung aus Mastercodes und historischen Codes. BOTH bedeutet Code auf beiden Seiten, MASTER_ONLY nur in der Baseline und HISTORY_ONLY nur im Auftrag. Zusätzlich bleiben Mastervorkommens-IDs, Vatercodes, Phantomhinweise und Vorkommensanzahlen erhalten.

Ein BOTH-Treffer ist ein exakter Code-Präsenztreffer, keine bestätigte Einbauposition. Mehrere Mastervorkommen erzeugen Mehrdeutigkeit. MASTER_ONLY ist wegen offener Alternativen nicht automatisch ein überflüssiges Teil. HISTORY_ONLY ist nicht automatisch ein fehlendes Optionsmaterial. Revisionskandidaten werden separat ausgewiesen und nicht zur erzwungenen Codegleichheit verwendet.

Der vorhandene Analyse-Snapshot in output/run_status.json nennt 50 verwendbare Aufträge und 27 exakte Maschinenmodelle. Die dort ausgewiesenen 13.364 BOTH-, 16.265 MASTER_ONLY- und 3.052 HISTORY_ONLY-Einträge sind Diagnosezahlen des gespeicherten Laufs. Sie sind weder Positionsgenauigkeit noch Erfolgsquote eines fertigen Konfigurators. Die Pipeline wurde für diese Dokumentation nicht neu ausgeführt.

## 12. VS08PED-Prototyp im technischen Detail

load_standard erwartet im ersten Arbeitsblatt exakt die Spalten Level, Father, Sequence, Son, Son description, Quantity und U.M. Es liest gecachte Werte mit data_only=True; es berechnet keine Excel-Formeln neu. Unlesbare Ebenen, mehrere Wurzeln und eine fehlende Level-0-Wurzel führen zu Fehlern.

Die Struktur wird wiederum über einen Stack aufgebaut. Die Identität lautet hier standard/<Quellzeile>; sie ist von den Masterpfaden getrennt. Ein Widerspruch zum angegebenen Father wird als parent_mismatch markiert. Fehlende, nicht numerische oder negative Mengen unterhalb der Wurzel erhalten quantity_status=review_required. Diese Prüfungen sind keine vollständige numerische und fachliche Mengenvalidierung.

build_draft akzeptiert aktuell nur die Standardwurzel VS08PED. Die Kompatibilitätsprüfung erwartet unit_model=VS 8/2, steam_feeding=E und technical_area=Right. Verglichen wird ohne Leerzeichen und ohne Beachtung der Groß-/Kleinschreibung. Fehlende oder abweichende Werte erzeugen review_required. Eine unpassende OCL blockiert den Basisentwurf nicht vollständig; der Status bleibt Engineering-Review und darf nicht als passende Konfiguration missverstanden werden.

Der historische Vergleichsauftrag muss exakt VS08PED entsprechen. Verglichen werden eindeutige Codes, nicht Mengen. historical_only_candidate bezeichnet historische Zusatzcodes; standard_only bezeichnet Codes nur in der Basis. Die Mastervorkommensanzahl führt zu ambiguous, unique_code_match oder no_master_match. Ein eindeutiger Codetreffer ist weiterhin keine freigegebene technische Regel.

Die Basis enthält 869 Positionen einschließlich Wurzel. 95 Positionen weisen Hierarchiewidersprüche und 32 prüfbedürftige Mengen auf; wegen Überschneidungen sind insgesamt 96 unterschiedliche Positionen markiert. Diese Werte stammen aus der vorherigen Prüfung der gelieferten Standarddatei und beschreiben keine pauschal bestätigten fachlichen Fehler.

| Ausgabetabelle | Inhalt |
| --- | --- |
| summary | ENGINEERING_REVIEW_REQUIRED, Maschine, Vergleichsauftrag, OCL-Datei und Prüfumfang. |
| draft | Unveränderte Standardpositionen einschließlich Mengen und Statusspalten. |
| source_issues | Vereinigung der auffälligen Hierarchie- und Mengenpositionen. |
| compatibility | Drei modellbezogene Soll-Ist-Prüfungen. |
| selections | Wirksame extrahierte bzw. bestätigt korrigierte OCL-Werte. |
| commercial | Kommerzielle Referenzvorschläge. |
| open_mappings | Nicht gelieferte technische Beziehungen zu den Referenzen. |
| historical_evidence | Code-Differenzen und Mehrdeutigkeit des Masterabgleichs. |
| source | Im XLSX zusätzlich Quelldatei, SHA-256 und Hinweis auf lokale Mengen. |

export_draft schreibt XLSX in einen BytesIO-Puffer, aktiviert Filter und fixiert Kopfzeilen. Zeichenfolgen werden explizit als Textzellen behandelt. Lokale Mengen pro Vater werden nicht über Ebenen addiert. Es gibt weder eine Explosion auf Gesamtbedarf noch eine automatische technische Stücklistenänderung.

## 13. Rückwärtsvalidator: Datenmodell und Algorithmus

translate_bom erhält machine_code, bom, master, rules und catalog sowie input_kind, selection_complete und required_fields. Die BOM benötigt code und selected=YES/NO; occurrence_id ist optional. Der Master wird auf das exakte Modell begrenzt. Nur ausgewählte, im Modellmaster bekannte Codes können Regeln auslösen.

| Regeltabelle | Spalten |
| --- | --- |
| RULE_COLUMNS | rule_id, machine_code, material_1, material_2, material_3, commercial_code, approval, evidence |
| CATALOG_COLUMNS | commercial_code, ocl_field, ocl_value, approval, evidence |

Eine Regel ist eine positive AND-Signatur aus bis zu drei Materialien. Alle belegten Materialien müssen vorhanden sein. Mehrere Regeln können denselben kommerziellen Code erzeugen und wirken dann als alternative Auslöser. Die Ausgabe wird je kommerziellem Code dedupliziert. Mengen, Abwesenheit, Reihenfolge und Einbauposition sind keine Signaturbedingungen dieses Motors.

validate_mapping verlangt eindeutige belegte Regel-IDs, ein exaktes Modell und material_1. Zulässige Zustände sind CANDIDATE, APPROVED und REJECTED. APPROVED-Regeln benötigen kommerziellen Code und Nachweis. Freigegebene Katalogzeilen benötigen Code, Feld, Wert und Nachweis. Widersprüchliche Werte für denselben Code und dasselbe OCL-Feld werden als ungültiges Mapping zurückgewiesen.

Unbekanntes Modell, ungültige oder doppelte Vorkommens-IDs, eine leere Auswahl, fehlende Vollständigkeitsbestätigung und FULL_SUPERBOM erzeugen Fehler. Unbekannte ausgewählte Materialcodes erzeugen Review-Hinweise und lösen keine Regeln aus. Eine freigegebene Signatur mit Materialien außerhalb des Modellmasters ist ungültig.

Nach dem Regelabgleich übersetzt der Katalog kommerzielle Codes in OCL-Felder. Mehrere unterschiedliche Werte desselben Felds ergeben OCL_CONFLICT. Fehlende erforderliche Felder erhalten UNRESOLVED. Der Rückgabedatensatz ReverseResult enthält status, commercial_codes, ocl, rule_log, issues und coverage.

| Ergebnisstatus | Bedeutung |
| --- | --- |
| BLOCKED | Mindestens ein Fehler, etwa unbestätigte Auswahl, ungültige Vorkommensdaten oder ein OCL-Konflikt. |
| REVIEW | Keine blockierenden Fehler, aber offene Punkte wie fehlende Regeln, unbekannte Codes oder Pflichtfelder. |
| READY_FOR_TEST | Für die gelieferte Auswahl und die angegebenen Pflichtfelder wurden keine Probleme gemeldet. Keine Engineering- oder Produktionsfreigabe. |

Die Pflichtfeldliste beeinflusst die Aussagekraft. Eine leere Liste kann keine fachlich vollständige OCL garantieren. Ein Nachweistext ist technisch erforderlich, wird aber nicht automatisch auf fachliche Richtigkeit geprüft. Freigabestatus im Editor ist keine geschützte Genehmigung durch eine berechtigte Engineering-Rolle.

## 14. Kandidatenanalysen und Backtest

reverse_candidates.py leitet beschreibende Zusammenhänge zwischen Materialanwesenheit und bestimmten OCL-Werten ab. Fehlende, widersprüchliche und rohe /…-Auswahlwerte werden nicht als verlässliche Ziellabels übernommen. Die Analyse bleibt innerhalb exakter Modelle.

leave_one_out entfernt den betrachteten Auftrag aus den Trainingsdaten und leitet Kandidaten für diesen Durchgang neu ab. Damit wird dieser direkte Informationsübertrag vermieden. MATCH, MISMATCH, CONFLICT und UNRESOLVED beschreiben Vorhersagen gegenüber extrahierten historischen OCL-Werten; diese Werte sind keine zertifizierte Ground Truth.

Die Streamlit-Seite zeigt die vorhandenen candidate_rules.csv- und candidate_backtest.csv-Dateien. Sie startet dort keine neue Kandidatenableitung und keinen neuen Backtest. Das erfolgt über den entsprechenden Python-/Prepare-Ablauf. Kandidaten werden nicht automatisch zu APPROVED-Regeln.

## 15. Streamlit-Bedienung und Zustandsverwaltung

New checklist bietet PDF-Upload, Feldereditor, kommerzielle Referenzen, getrennte Standardbeschreibungen, technische Lücken und Rohdaten. Order analysis verwendet den bestehenden JSON-Snapshot aus mockup/data.js und zeigt keinen automatisch laufend neu berechneten Gesamtbestand. Commercial references durchsucht die registrierten Katalogdaten.

BOM prototype vereinigt Standardvorschau, gebündeltes Beispiel, aktuelle OCL und direkten Upload. Das Beispiel kann zur Feldprüfung geladen werden. Nach Änderungen gespeicherter Reviewwerte fordert der Entwurf eine Neuberechnung an. Hierzu wird ein SHA-256-Fingerprint des serialisierten Reviewdatensatzes im Sitzungszustand mit dem Ergebnis verglichen. Der Fingerprint versioniert jedoch nicht sämtliche externen Quellen; Quelldateiänderungen erfordern weiterhin kontrollierte Neuerzeugung.

Reverse validator lädt historische Materialien, akzeptiert CSVs mit code/selected oder manuelle Zeilen. Der CSV-Import liest Zeichenfolgen und versucht die Trennzeichenerkennung. Regeln und Katalog können in der Sitzung editiert und heruntergeladen werden. Die gepflegten CSV-Quelldateien werden dadurch nicht überschrieben. Bei aktivierter Run-validation-Option wird mit den aktuellen Eingaben bei jeder Skript-Neuausführung neu ausgewertet.

Nicht jede Backendfunktion ist bereits ein Streamlit-Arbeitsablauf. Die vollständige Quellinventarisierung, Pipeline-Neuberechnung, neue Kandidatenableitung, Excel-Workbook-Auswertung und analytische Batchberichte werden weiterhin über Python ausgeführt. Die UI bietet die wesentlichen Reviewpfade und vorhandene Analyseansichten, aber keine vollständige Datenadministration.

## 16. Was in dieser Zusammenarbeit ergänzt wurde

Ergänzt wurden src/loris/prototype.py für den Standardimport und Entwurf, run_bom_prototype.py für das reproduzierbare Beispiel sowie die Seite BOM prototype in streamlit_app.py. Die gelieferte Standarddatei wurde in den Projektunterordner Standard BOM übernommen. Die Importprüfung erhält auffällige Quellwerte und zeigt sie gesondert, statt Daten still zu reparieren.

Anschließend wurde die direkte OCL-Erfassung und Reviewoberfläche in den Prototyp-Ablauf integriert. Ergebnisübersicht, Kennzahlen, Kompatibilität, technische Lücken und historische Unterschiede können in Streamlit angesehen werden. Downloads sind für die Betrachtung nicht erforderlich.

Zusätzlich wurde die bestehende Rückwärtslogik über eine neue Streamlit-Seite zugänglich gemacht: Materialeingabe, Sitzungstabellen für Regeln und Katalog, Pflichtfelder, Ergebnisstatus, OCL-Ausgabe, Regelprotokoll, Abdeckung sowie Kandidaten-/Backtestansicht. Die grundlegende Rückwärtsengine war bereits vorhanden und wurde nicht als neu entwickelte vollständige Konfiguration ausgegeben.

Tests für Standardimport, Erhalt wiederholter Positionen, Trennung historischer Zusatzcodes, Mehrdeutigkeit, Export und Streamlit-Bedienung wurden ergänzt. STREAMLIT_README.md wurde erweitert. Außerdem entstanden Word-Zusammenfassungen, Beispielexport und die Statusgrafik. decode.py wurde in diesen beschriebenen Ergänzungsschritten nicht um eine neue Konfigurationslogik erweitert.

## 17. Tests, Nachweise und technische Grenzen

Der zuletzt im Gespräch ausgeführte kombinierte Lauf von tests/test_streamlit_app.py und tests/test_reverse.py hatte 17 bestandene Tests. Zuvor wurde auch die Standard-/Prototyplogik gezielt getestet. Diese Angaben beziehen sich auf die dokumentierten vorherigen Läufe; für die Erstellung dieses Dokuments wurden die Tests nicht erneut ausgeführt.

Tests decken ausgewählte Oberflächenpfade und deterministische Prüfregeln ab. Sie bestätigen weder alle möglichen PDFs noch die technische Richtigkeit sämtlicher Komponenten, Optionen, Mengen oder Einbaupositionen. Es fehlen bestätigte Sollstücklisten und eine vollständige Abnahme für einen festgelegten Modell-/Optionsumfang.

engine.configure und rules.derive_rules werfen weiterhin NotImplementedError. Die Meldungen stammen aus der ursprünglichen Phasenbegrenzung; technisch entscheidend ist, dass der allgemeine Vorwärtsmotor nicht implementiert ist. Der VS08PED-Entwurf umgeht diese Lücke nicht, sondern stellt bewusst die Basis und Prüfinformationen bereit.

Weitere Grenzen sind die vorläufige Phantomsemantik, ungeklärte negative Mengen, unbestätigte Wiederergänzung von Zwischeneltern, vereinfachte Revisionsheuristiken und fehlende zeitabhängige Masterauswahl. Die im Prototyp ausgegebenen drei Kompatibilitätschecks bilden keine vollständige technische Modellvalidierung ab.

## 18. Weg zur fachlichen Fertigstellung

| Arbeitspaket | Benötigtes Ergebnis und Zuständigkeit |
| --- | --- |
| Umfang festlegen | Projekt und Engineering definieren Modell, Optionen, Quellenrevision und Abnahmekriterien. |
| Basis bereinigen | Engineering prüft die 96 Positionen und bestätigt die Grundkonfiguration. |
| Regeln spezifizieren | Pro Option Aktionen, Vorkommensziel, Menge, Einheit, Bedingungen, Ausschlüsse und technische Nachweise festlegen. |
| Motor implementieren | Entwicklung setzt deterministische Vorwärtsänderungen und ein vollständiges Entscheidungsprotokoll um. |
| Struktur und Mengen validieren | Vorkommensbezogene Negativmengen-/Phantomlogik und Elternbeziehungen fachlich klären und technisch prüfen. |
| Sollfälle bereitstellen | Engineering liefert reale OCLs mit bestätigten Sollstücklisten und gültigem Stand. |
| End-to-End prüfen | Extraktion, Konfiguration und Ergebnis positions- und mengenbezogen vergleichen; Fehler- und Kombinationsfälle ergänzen. |
| Freigeben und erweitern | Engineering nimmt den vereinbarten Umfang ab; danach weitere Modelle und Optionen aufnehmen. |

Ein freizugebender technischer Regeldatensatz sollte zusätzlich zu den vorhandenen Rückwärtsregeln mindestens condition, action, target_occurrence_id, target_code, replacement_code, quantity, uom, applicable_model, revision, evidence und approval abbilden. Diese Felder beschreiben einen benötigten zukünftigen Entwurf und keine bereits implementierte Vorwärtsregel-API.

## 19. Dauerhafter Betrieb

Start aus dem Projektordner: python -m streamlit run streamlit_app.py. Lokaler Zugriff: http://127.0.0.1:8501, solange der Server läuft. localhost ist kein allgemeiner Teamlink. Für Netzwerkbetrieb müssen Host, Erreichbarkeit und Zugriff geregelt sein.

Der lokale Prototyp hat keine eigene Anmeldung und kein Engineering-Rollenmodell. Für Teambetrieb werden geeignete zentrale Bereitstellung, HTTPS und Zugriffsschutz, persistenter Speicher, Backups, Uploadverwaltung und ein versionierter Freigabeprozess benötigt. Die heutigen Dateischreibvorgänge und Sitzungstabellen ersetzen kein Mehrbenutzer- und Revisionsmanagement.

Die UI liest größere Parquetbestände teilweise bei Neuausführungen erneut. Vor breiterem Einsatz sollten Lastverhalten und zielgerichtetes Caching geprüft werden. Eine Bereinigung bzw. Archivierung wiederholter Uploads ist ebenfalls zu definieren. Es wurde hier weder externes Hosting eingerichtet noch eine Produktivbereitstellung durchgeführt.

## 20. Konkreter nächster Durchstich

Zuerst VS08PED mit einem begrenzten, klar benannten Optionsumfang fertigstellen. Dafür Basis bestätigen, einen realen Referenzauftrag samt Sollstückliste auswählen und dessen technische Optionsänderungen mit Engineering dokumentieren. Danach diese Regeln implementieren und das Ergebnis an genau den richtigen Vorkommenspositionen und Mengen abgleichen. Erst nach weiteren Kombinationen und Fehlerfällen den definierten Umfang fachlich abnehmen.

Das zentrale Fertigstellungskriterium ist nicht ein grüner Bildschirm, sondern eine reproduzierbare technische Aussage: Für diese bestätigten Eingaben, diesen gültigen Datenstand und diese freigegebenen Regeln entstehen nachweislich die richtigen Materialien, Mengen und Positionen.

## Anhang A – Einstiegspunkte für technische Prüfung

| Thema | Lokaler Code bzw. Artefakt |
| --- | --- |
| Oberfläche | streamlit_app.py: checklist, orders, prototype, reverse_validator, references |
| Codeidentität | src/loris/decode.py: export_mapping, decode_machine, split_revision |
| Master und Struktur | src/loris/master_bom.py: normalize_master, enrich_groups; validate.py: validate_tree |
| PDF und Review | src/loris/upload.py: review_upload; ocl_semantics.py: semantic_fields, widget_state; web_review.py: save_review |
| Wirksame Werte | src/loris/commercial.py: effective_fields, commercial_assessment |
| Entwurf | src/loris/prototype.py: load_standard, build_draft, export_draft |
| Rückwärtsübersetzung | src/loris/reverse.py: validate_mapping, translate_bom, ReverseResult |
| Kandidaten | src/loris/reverse_candidates.py: observations, derive_candidates, leave_one_out |
| Prüfungen | tests/test_prototype.py, tests/test_streamlit_app.py, tests/test_reverse.py |
| Gespeicherte Analyse | output/run_status.json; data/processed/; validator/candidate_backtest.csv |

## Anhang B – Prozessgrafik

Die beigefügte Grafik zeigt den zuletzt dokumentierten Prozessstand vom 21. Oktober 2026. DONE bezeichnet implementierte Arbeitsschritte, nicht die fachliche Abnahme aller Daten. PARTIAL bezeichnet eingeschränkte Referenzzuordnung. OPEN bezeichnet ausstehende technische Regelvalidierung, Freigabe und Vorwärtskonfiguration.
