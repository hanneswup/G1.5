"""Create a searchable, dependency-free PDF of the local competitor review."""
from pathlib import Path
import textwrap

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'docs/reports/G1_5_Vergleich_Konkurrenz_2026-11-03.pdf'

PAGES = [
('Bewertung und Untersuchungsumfang', [
('G1.5 Validator – Vergleich mit der Konkurrenz', 'title'),
('Technische und fachliche Bewertung | Stand: 3. November 2026', 'sub'),
('Gesamturteil', 'h'),
('Die Konkurrenz ist bei der automatischen Konfiguration derzeit weiter. Unsere Lösung ist stärker bei der Prüfung der Eingaben, der Rückverfolgbarkeit und dem Umgang mit ungeklärten Entscheidungen. Für das Ziel „OCL eingeben und direkt eine auftragsspezifische Stückliste erhalten“ bietet der andere Anbieter aktuell den breiteren Funktionsumfang. Eine nachgewiesen produktionsfähige Stückliste liefert seine Datei dadurch noch nicht automatisch.', 'p'),
('Was untersucht wurde', 'h'),
('Konkurrenz: Konkurenz/Configuratore_G15_v0.4.xlsx. Untersucht wurden Tabellenstruktur, Eingaben, Regeln, Validierungen, Formeln, technische Daten und gespeicherte Ergebnisse. Unsere Vergleichsbasis umfasst die aktuelle Python-/Streamlit-Implementierung, insbesondere order_bom.py, forward.py, decode.py, validate.py und die zugehörige Dokumentation.', 'p'),
('Die Konkurrenzdatei wurde ausgelesen, jedoch nicht in Excel neu berechnet. Aussagen über das Beispielergebnis beziehen sich auf den gespeicherten Stand; Aussagen zur Berechnungslogik auf die hinterlegten Formeln. Laufzeit, interaktive Bedienbarkeit und Excel-Kompatibilität wurden nicht praktisch getestet. Der Vergleich betrifft die vorliegende Datei, nicht weitere mögliche Leistungen des Anbieters.', 'p'),
('Wichtigste Entscheidung', 'h'),
('Wir sollten die fachliche Rollenlogik und den breiteren Regelumfang als Vorbild nutzen. Gleichzeitig sollten wir unsere Quellenbelege, offenen Punkte, konkreten Einbaupositionen und Freigabeschranken erhalten. Der größte nächste Nutzen liegt in mehr geprüftem Konfigurationswissen und einer automatischen Baugruppenauswahl.', 'p'),
('Prüfergebnis unserer Software', 'h'),
('Gezielt ausgeführt wurden tests/test_order_bom.py, tests/test_forward.py und tests/test_pipeline.py: 43 Tests bestanden. Das bestätigt das geprüfte Programmverhalten. Die fachliche Vollständigkeit der erzeugten Stücklisten erfordert weiterhin einen unabhängigen Sollvergleich.', 'p'),
]),
('Funktionsumfang des anderen Anbieters', [
('Aufbau und Arbeitsweise', 'title'),
('Die Datei ist ein formelbasierter Excel-Konfigurator. Die OCL-Werte werden manuell eingetragen. Das Modell wird berechnet und gegen die AS400-Masterdaten geprüft. Regeln übersetzen OCL-Merkmale in technische Rollen; die Rollen bestimmen modellabhängige Baugruppen. Aus den gewählten Zweigen entsteht die Ergebnisstückliste.', 'p'),
('Hinterlegter Umfang', 'h'),
('99 Maschinenmodelle verschiedener Größen; 89.851 Master-Datenzeilen; 47 Konfigurationsfelder; 45 Fachregeln, davon 33 zur Auswahl von Baugruppen, 9 für Warnungen und 3 für Informationen. Hinzu kommen 26 Validierungen. Die Regelkonfidenz verteilt sich auf 23 hohe, 17 mittlere und 5 niedrige Einstufungen. Diese Zahlen belegen Umfang, keine fachliche Richtigkeit.', 'p'),
('Wesentliche Tabellen', 'h'),
('INPUT_CONFIG: Eingaben, Defaults, effektive Werte und Meldungen. RULES_ENGINE: Bedingungen, Aktionen, Rollen, Konfidenz und Evidenz. VALIDATIONS: Unverträglichkeiten und Pflichtrollen. SELEZIONE_L1: alternative Baugruppen und Auswahlstatus. LOG: angewendete Regeln. BOM_RESULT: konfigurierte Ergebnisansicht. D_MASTER und weitere D_-Blätter: technische Referenzdaten.', 'p'),
('Ergebnisansichten', 'h'),
('COMPLETA: vollständige Explosion laut Dateibeschreibung. NETTA: Mengenverrechnung und Ausblendung negativer beziehungsweise vollständig kompensierter Positionen. ODP: AS400-orientierte Ansicht mit Phantomlogik. L1: erste Baugruppenebene. Die genaue Eignung jeder Ansicht für einen ERP-Prozess muss fachlich bestätigt werden.', 'p'),
('Weitere nützliche Funktionen', 'h'),
('Die Gruppen-/Variantenkombination wird zu einer Konfigurationskennung zusammengeführt und mit vorhandenen AS400-Konfigurationen verglichen. Anwender sehen, ob eine Kombination bereits vorhanden ist oder neu angelegt werden muss. Historische Materialhäufigkeiten unterstützen die Prüfung. Laut README arbeitet die Datei ohne Makros; die Berechnung erfolgt über Formeln.', 'p'),
('Praktischer Nutzen', 'h'),
('Die Lösung ermöglicht einen kurzen Weg von manuell erfassten Merkmalen zur ausgewählten Baugruppenstruktur. Besonders der breite Regelkatalog und der AS400-Abgleich sind gegenüber unserer aktuellen Auftragsableitung relevante Vorteile.', 'p'),
]),
('Direkter Vergleich und übernehmenswerte Ansätze', [
('Stärken im direkten Vergleich', 'title'),
('OCL-Erfassung: Bei der Konkurrenz werden Werte manuell übertragen. Unsere Anwendung liest unterstützte PDF-Vorlagen aus und ermöglicht anschließend eine dokumentierte Prüfung. Vorteil bei uns; unbekannte Vorlagen und nicht unterstützte Inhalte bleiben manuell zu prüfen.', 'p'),
('Automatische Auswahl: Die Konkurrenz enthält einen breiteren Regelkatalog für Baugruppen. Unsere aktuelle Auftragsableitung bietet begrenzte Vorschläge und verlangt zahlreiche explizite Entscheidungen. Hier ist die Konkurrenz weiter.', 'p'),
('Modellabdeckung: Die Konkurrenz enthält 99 Modelle. Unser aktueller VS08-Prüfworkflow behandelt 20 exakte Codes; VS080 wird in der Auftragsableitung gesperrt. Die breitere Datenhaltung im Repository bedeutet keine gleichwertige automatische Konfigurationsabdeckung.', 'p'),
('Erklärbarkeit: Beide Lösungen machen Regeln und Entscheidungen sichtbar. Unsere Lösung dokumentiert zusätzlich Quellenpositionen, Reviewstände, Prüfer, offene Punkte und hashgebundene Eingabestände. Das ist für spätere Nachprüfung wertvoll.', 'p'),
('Betrieb: Eine Excel-Datei lässt sich für vorhandene Excel-Anwender einfach weitergeben. Unsere Python-/Streamlit-Struktur ist besser für automatisierte Verarbeitung und gezielte Softwaretests geeignet. Eine belastbare Messung von Bedienaufwand oder Leistung erfolgte nicht.', 'p'),
('Die Rollenlogik übernehmen', 'h'),
('Die stärkste Architekturidee lautet: OCL-Merkmal -> technische Rolle -> modellabhängige Baugruppenposition. Beispiele: 316L-Mantel -> CORPO = INOX316; elektrische Versorgung -> TENSIONE; Fördertechnikvorbereitung -> PREDISP_MAC. Dadurch werden fachliche Bedeutung und konkrete Materialzuordnung getrennt gepflegt.', 'p'),
('Unsere Auftragsableitung enthält derzeit neun explizite Material-/Beschreibungszuordnungen für einige Optionen. Eine Rollenebene würde das Erweitern auf weitere Modelle erleichtern. Konkrete Vorkommen, Mengen, Quellen und Freigaben müssen dabei weiterhin erhalten bleiben.', 'p'),
('Den tatsächlichen Arbeitsprozess abbilden', 'h'),
('Die Konkurrenz unterscheidet Angaben aus der OCL, Angaben aus Notizen, Planerentscheidungen, reine Softwarefunktionen und Optionen ohne Masterzweig. Diesen umfassenderen Eingabekatalog sollten wir übernehmen. Auch AS400-Konfigurationsabgleich und eine kompakte Baugruppenübersicht bieten direkten Anwendernutzen.', 'p'),
]),
('Konkrete Schwächen und Risiken der Konkurrenz', [
('Befunde mit technischem Bezug', 'title'),
('1. „OK“ trotz nicht erfüllter Anforderungen', 'h'),
('Im gespeicherten Beispiel ist VS06PVS ausgewählt. Die Fördertechnikvorbereitung DOPPIO wird als nicht verfügbar gemeldet; vorhanden sei nur SINGOLO. Auch SETTO_P3 = CON_PANNELLI ist nicht verfügbar; genannt wird SALDATO. Trotzdem zeigt BOM_RESULT!C6 „OK“. Die Statusformel berücksichtigt blockierende Fehler, aber nicht diese Warnungen. Eine nicht erfüllte Anforderung sollte einen eindeutigen unvollständigen Konfigurationsstatus erzeugen.', 'p'),
('2. Fehlende Eingaben werden häufig durch Defaults ersetzt', 'h'),
('Hinterlegt sind unter anderem eine Tür, Direktdampf, Technikseite rechts, 400 V / 50 Hz und für viele Optionen „Nein“. Das spart Arbeit, vermischt jedoch fehlend, ungeprüft, abgewählt und bestätigter Standard. Die effektiven Werte werden zwar angezeigt, eine technische Bestätigung folgt daraus nicht.', 'p'),
('Die Rollenwertformel enthält zudem eine modellabhängige Ersatzwahl: Bei leerer Eingabe und unpassendem Default kann unter bestimmten Bedingungen der einzige vorhandene Rollenwert eingesetzt werden. Das kann sinnvoll sein, muss aber sichtbar und bestätigt sein. Einziger Masterwert bedeutet nicht automatisch passender Auftragswert.', 'p'),
('3. Konfidenz ist keine Freigabeschranke', 'h'),
('Fünf Regeln sind niedrig abgesichert. Dazu gehören beispielsweise HMI-Ausführungen, Luftdichtungen und Schreibervorbereitung. Die Auswahlformeln verwenden Aktivierung und Bedingungen; die Konfidenz verhindert die automatische Auswahl nicht. Semantische Vermutungen können damit die Stückliste verändern.', 'p'),
('4. Nettoverrechnung über gleiche Materialnummern', 'h'),
('CALC_BOM verrechnet negative Mengen in NETTA mit positiven Positionen derselben Materialnummer. Der Verrechnungsschlüssel unterscheidet dabei nicht konkrete Einbauposition, Elternbaugruppe und Einheit. Vollständig kompensierte Baugruppen können einschließlich untergeordneter Positionen ausgeblendet werden. Bei mehrfach verbauten Materialien kann dies die falsche Einbaustelle treffen. Die fachliche Zulässigkeit ist aus der Datei nicht nachgewiesen.', 'p'),
('5. Historie beweist keine Vollständigkeit', 'h'),
('Materialhäufigkeiten und Evidenztexte helfen beim Prüfen. Sie ersetzen keinen unabhängigen Sollnachweis für Positionen, Mengen und Revisionen. Auch häufig beobachtete Kombinationen können für eine neue Konfiguration unzutreffend sein.', 'p'),
]),
('Unsere Lösung: Stärken und offene Lücken', [
('Was wir erhalten und verbessern sollten', 'title'),
('Stärken der aktuellen Auftragsableitung', 'h'),
('Das Ergebnis ist an Masterstand, OCL-/Reviewstand, Entscheidungen, Prüfer und Maschinenanzahl gebunden. Wiederholte Materialien bleiben getrennte Einbauvorkommen. Mengen werden entlang der Elternhierarchie berechnet. Fehlerhafte Hierarchien blockieren die Ableitung. Unbekannte Optionen und ungeklärte Mengen bleiben als offene Punkte sichtbar.', 'p'),
('Die Status BLOCKED, INCOMPLETE_DRAFT und ENGINEERING_DRAFT grenzen Entwürfe klar ab. ENGINEERING_DRAFT ist keine Produktionsfreigabe. Historische Auftragsstücklisten werden nicht als neu konfigurierte Ergebnisse ausgegeben. Quellen- und Entscheidungsbelege erleichtern spätere Prüfungen.', 'p'),
('Größte Schwäche: fehlende freigegebene Fachinhalte', 'h'),
('validator/forward_mappings.csv enthält derzeit nur die Kopfzeile. validator/forward_profiles.json enthält eine leere Liste. Der strenge Vorwärtsmechanismus ist implementiert, aber die erforderlichen freigegebenen Zuordnungen und Vollständigkeitsprofile fehlen. Technische Infrastruktur allein erzeugt deshalb noch keine freigegebene automatische Konfiguration.', 'p'),
('Parallel existiert die Auftragsableitung aus Master und auftragsbezogenen Entscheidungen. Sie erzeugt tatsächliche Entwürfe, benötigt aber mehr technische Anwenderentscheidungen als die Konkurrenz. Ein Vorschlag oder eine Bestätigung für einen einzelnen Auftrag ist noch keine allgemein freigegebene Regel.', 'p'),
('Wir haben gegenwärtig mehr Prüfmechanik als freigegebenes Konfigurationswissen. Die Konkurrenz formalisiert mehr Auswahlwissen, setzt dessen Unsicherheit aber weniger konsequent in Ergebnisstatus um.', 'p'),
('Punkt zur geöffneten Datei decode.py', 'h'),
('Der generische Decoder interpretiert dreistellige Kapazitätssegmente rechnerisch. Der neuere VS08-Workflow behandelt VS080 dagegen bewusst gesondert; die Auftragsableitung unterstützt diese Codes nicht. Diese Behandlung sollte vereinheitlicht werden. Der generische Syntax-/Kapazitätsdecoder und die fachliche Zulässigkeit eines exakten Modells müssen konsistente Aussagen liefern.', 'p'),
('Weitere Abhängigkeiten', 'h'),
('Vollständige Automatisierung benötigt unter anderem Regeln für Werkstoffe, Spannung, Generatorausführungen, Anschlüsse, Optionen, Mengenbasis und Revisionen. Fehlende Angaben sollten erst nach bestätigter Standardentscheidung automatisch ergänzt werden. Für negative Mengen brauchen wir eine fachlich definierte Interpretation vor einer ERP-Ausgabe.', 'p'),
]),
('Prioritäten, Abnahme und Quellen', [
('Empfohlene nächsten Schritte', 'title'),
('Priorität 1: Gemeinsamen Benchmark aufbauen', 'h'),
('Reale Aufträge mit unabhängig bestätigten Sollstücklisten auswählen. Beide Lösungen mit denselben bestätigten Merkmalen prüfen. Verglichen werden konkrete Positionen, Elternbeziehungen, Materialien, Mengen und Einheiten. Ein bloßer Materialnummernvergleich reicht nicht. Modell- und Revisionsstand müssen zum Soll passen.', 'p'),
('Priorität 2: Rollenmodell und geprüfte Regeln ergänzen', 'h'),
('Eine pflegbare Rollenebene einführen und die Konkurrenzregeln einzeln als Kandidaten prüfen. Zuerst Werkstoffe, Spannung, Generatoren, Anschlüsse und wichtige Optionsabhängigkeiten abdecken. Für jede Regel Geltungsbereich, konkrete Vorkommen, Mengen, Nachweis und Freigabe festhalten. Niedrige Konfidenz darf nicht stillschweigend produktiv werden.', 'p'),
('Priorität 3: Eingaben und Ergebnisstatus schärfen', 'h'),
('Unbekannt, abgewählt und bestätigten Standard getrennt führen. Nicht erfüllte Anforderungen müssen im Gesamtstatus sichtbar bleiben. Softwarefunktionen und planerische Entscheidungen explizit erfassen. AS400-Konfigurationsabgleich und kompakte Baugruppenprüfung ergänzen.', 'p'),
('Priorität 4: Mengen und ERP-Ausgabe fachlich absichern', 'h'),
('Negative Mengen, Ausgleichsbeziehungen, Einheiten, Phantomlogik und Ausgabeansichten separat bestätigen. Keine materialnummernweite Verrechnung als zulässig voraussetzen. Erst danach eine verbindliche ERP-Ausgabe definieren und gegen erwartete Ergebnisse prüfen.', 'p'),
('Abnahmefälle', 'h'),
('Mindestens prüfen: Standardauftrag; einzelne aktivierte Option; Optionskombination; unzulässige Kombination; fehlende Pflichtangabe; nicht verfügbarer Wunsch; wiederholtes Material in mehreren Baugruppen; negative Menge; Revisionwechsel. Erwartung ist jeweils entweder der bestätigte Sollumfang oder ein eindeutiger offener beziehungsweise blockierter Status.', 'p'),
('Lokale Quellen und Nachweise', 'h'),
('Konkurrenz: Konkurenz/Configuratore_G15_v0.4.xlsx, insbesondere README, INPUT_CONFIG, RULES_ENGINE, VALIDATIONS, BOM_RESULT und CALC_BOM. Eigene Quellen: src/loris/order_bom.py, forward.py, decode.py und validate.py; validator/forward_mappings.csv und forward_profiles.json; docs/STREAMLIT_README.md, ORDER_BOM_DERIVATION.md, FORWARD_BOM.md und HISTORICAL_LEARNING.md.', 'p'),
('Testnachweis: 43 bestandene Tests aus test_order_bom.py, test_forward.py und test_pipeline.py. Auswertung auf Grundlage des am 3. November 2026 vorliegenden lokalen Projektstands; keine unabhängige fachliche Produktionsabnahme.', 'p'),
]),
]


def literal(value):
    raw = value.encode('cp1252', errors='replace')
    return b'(' + raw.replace(b'\\', b'\\\\').replace(b'(', b'\\(').replace(b')', b'\\)') + b')'


def build():
    objects = [None, None]
    def add(value):
        objects.append(value)
        return len(objects)
    regular = add(b'<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica /Encoding /WinAnsiEncoding >>')
    bold = add(b'<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold /Encoding /WinAnsiEncoding >>')
    page_ids = []
    for number, (label, blocks) in enumerate(PAGES, 1):
        commands = []
        def line(text, y, size=10.5, strong=False, color='0.12 0.16 0.20'):
            commands.append(f'BT /F{2 if strong else 1} {size} Tf {color} rg 1 0 0 1 48 {y:.2f} Tm '.encode() + literal(text) + b' Tj ET')
        line('G1.5 VALIDATOR  |  WETTBEWERBSVERGLEICH', 806, 8, True, '0.22 0.35 0.46')
        y = 772
        for content, style in blocks:
            size, leading, width = (20, 25, 45) if style == 'title' else (10, 14, 91) if style == 'sub' else (12, 17, 76) if style == 'h' else (10.5, 14.5, 94)
            if style == 'h': y -= 7
            for value in textwrap.wrap(content, width=width, break_long_words=False, break_on_hyphens=False):
                line(value, y, size, style in ('title', 'h'))
                y -= leading
            y -= 9 if style != 'title' else 14
        if y < 58:
            raise ValueError(f'Page {number} overflow: {y}')
        line(f'3. November 2026  |  {label}', 32, 8, color='0.40 0.44 0.48')
        commands.append(f'BT /F1 8 Tf 0.40 0.44 0.48 rg 1 0 0 1 505 32 Tm '.encode() + literal(f'{number} / {len(PAGES)}') + b' Tj ET')
        stream = b'\n'.join(commands)
        stream_id = add(b'<< /Length ' + str(len(stream)).encode() + b' >>\nstream\n' + stream + b'\nendstream')
        page_ids.append(add(f'<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595.28 841.89] /Resources << /Font << /F1 {regular} 0 R /F2 {bold} 0 R >> >> /Contents {stream_id} 0 R >>'.encode()))
    objects[0] = b'<< /Type /Catalog /Pages 2 0 R >>'
    objects[1] = f'<< /Type /Pages /Count {len(page_ids)} /Kids [ '.encode() + b' '.join(f'{x} 0 R'.encode() for x in page_ids) + b' ] >>'
    pdf = bytearray(b'%PDF-1.4\n%\xe2\xe3\xcf\xd3\n')
    offsets = [0]
    for i, obj in enumerate(objects, 1):
        offsets.append(len(pdf))
        pdf += f'{i} 0 obj\n'.encode() + obj + b'\nendobj\n'
    start = len(pdf)
    pdf += f'xref\n0 {len(objects)+1}\n0000000000 65535 f \n'.encode()
    pdf += b''.join(f'{x:010d} 00000 n \n'.encode() for x in offsets[1:])
    pdf += f'trailer\n<< /Size {len(objects)+1} /Root 1 0 R >>\nstartxref\n{start}\n%%EOF\n'.encode()
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_bytes(pdf)
    print(f'{OUT}\n{len(PAGES)} pages; {len(pdf)} bytes; searchable text')


if __name__ == '__main__':
    build()
