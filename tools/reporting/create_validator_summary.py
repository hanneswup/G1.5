"""Create a self-contained Word handoff using standard OOXML only."""
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
from xml.sax.saxutils import escape
import xml.etree.ElementTree as ET

OUT = Path(__file__).resolve().parents[2] / 'docs/reports/G1_5_Validator_Status_und_Fertigstellung.docx'
OUT.parent.mkdir(parents=True, exist_ok=True)
parts = []


def paragraph(text, style=None):
    properties = f'<w:pPr><w:pStyle w:val="{style}"/></w:pPr>' if style else ''
    parts.append(f'<w:p>{properties}<w:r><w:t xml:space="preserve">{escape(text)}</w:t></w:r></w:p>')


def heading(text):
    paragraph(text, 'Heading1')


def table(headers, rows):
    body = []
    for index, row in enumerate([headers] + rows):
        cells = []
        for value in row:
            formatting = '<w:rPr><w:b/></w:rPr>' if index == 0 else ''
            shading = '<w:shd w:fill="E8EFF5"/>' if index == 0 else ''
            cells.append(f'<w:tc><w:tcPr>{shading}</w:tcPr><w:p><w:r>{formatting}<w:t>{escape(value)}</w:t></w:r></w:p></w:tc>')
        body.append('<w:tr>' + ''.join(cells) + '</w:tr>')
    parts.append('<w:tbl><w:tblPr><w:tblW w:w="0" w:type="auto"/><w:tblBorders>' +
                 ''.join(f'<w:{edge} w:val="single" w:sz="4" w:color="D2DCE5"/>' for edge in ['top','left','bottom','right','insideH','insideV']) +
                 '</w:tblBorders></w:tblPr>' + ''.join(body) + '</w:tbl>')


paragraph('G1.5 Validator', 'Title')
paragraph('Funktionsumfang, offene Punkte und Weg zur fachlichen Abnahme', 'Subtitle')
paragraph('Stand: 21. Oktober 2026 | Grundlage: aktueller Prototyp, Meeting vom 21. Oktober 2026 und gelieferte VS08PED-Basisstückliste')
heading('1. Aktueller Status')
paragraph('Der Validator kann Daten auslesen, prüfen, vergleichen und offene Zuordnungen sichtbar machen. Die wichtigsten Nutzerabläufe sind in Streamlit verfügbar. Eine technisch bestätigte, vollständige Produktionsstückliste wird aus einer OCL derzeit noch nicht automatisch konfiguriert.')
paragraph('Der vorhandene Stücklistenentwurf übernimmt die gelieferte Grundkonfiguration für VS08PED. Optionen werden noch nicht automatisch als technische Ergänzungen, Entfernungen oder Ersetzungen angewendet. Die fehlenden Beziehungen werden zur Prüfung ausgewiesen.')
heading('2. Funktionen in Streamlit')
table(['Bereich', 'Verfügbare Funktionen'], [
    ['New checklist', 'Unterstützte PDF-Formulare auslesen; Felder und Auswahlzustände anzeigen; Werte korrigieren, bestätigen und speichern; Excel- und JSON-Export.'],
    ['Order analysis', 'Historische Aufträge mit Masterstücklisten vergleichen; Materialien suchen; fehlende und mehrdeutige Treffer sowie einzelne Stücklistenpositionen prüfen; CSV-Export.'],
    ['Commercial references', 'Kommerzielle Codes, Beschreibungen, SAP-Verkaufsreferenzen, Modellgeltung und Quellenkonflikte durchsuchen. Die Referenzen ersetzen keine freigegebenen technischen Regeln.'],
    ['BOM prototype', 'Beispiel laden oder PDF direkt hochladen; OCL-Felder prüfen und korrigieren; VS08PED-Basis mit 869 Positionen anzeigen; Kompatibilität, historische Unterschiede, offene Zuordnungen und Quelldatenprobleme prüfen; optionaler Excel-Export.'],
    ['Reverse validator', 'Materialien aus historischem Auftrag, CSV oder manueller Eingabe prüfen; Auswahl bestätigen; Regeln und OCL-Katalog in der Sitzung bearbeiten; kommerzielle Codes und OCL-Werte ableiten; Status, Probleme, Regelprotokoll, Abdeckung sowie vorhandene Kandidaten und Backtests anzeigen.']])
paragraph('Die Bearbeitung der Rückwärtsregeln erfolgt in der Browsersitzung. CSV-Downloads sichern die bearbeiteten Tabellen; die gepflegten Quelldateien werden dadurch nicht automatisch überschrieben. Eine vollständige, nicht ausgewählte Superstückliste wird von der Rückwärtsübersetzung blockiert.')
heading('3. Was „fertig und valide“ bedeutet')
paragraph('Der Fertigstellungsumfang muss festgelegt sein: zum Beispiel VS08PED mit definierten Optionen und einem bestimmten Daten- und Revisionsstand. Ein für diesen Umfang bestätigter Validator ist nicht automatisch für alle Maschinenmodelle gültig.')
paragraph('Softwaretests bestätigen das geprüfte Programmverhalten. Fachliche Validität bedeutet zusätzlich, dass die richtigen Materialien mit den richtigen Mengen an den richtigen Positionen entstehen und dass ungeklärte oder widersprüchliche Eingaben erkannt werden.')
heading('4. Basisstückliste bereinigen und bestätigen')
paragraph('Die Datei „BOM example without Optional.xlsx“ enthält 869 Positionen einschließlich der obersten Maschinenposition. Beim Import wurden 96 unterschiedliche Positionen markiert: 95 mit Widersprüchen zwischen Hierarchie und angegebenem Vaterteil sowie 32 mit prüfbedürftigen Mengen. Einige Positionen haben beide Auffälligkeiten; die Zahlen sind deshalb nicht zu addieren.')
paragraph('Diese Markierungen sind Prüfhinweise und kein Beweis, dass alle betreffenden Positionen fachlich falsch sind. Engineering muss Vater-Kind-Zuordnungen, Ebenen, Mengen und gegebenenfalls die Bedeutung negativer Mengen bestätigen. Zudem muss die Datei als vollständige Grundkonfiguration ohne zusätzliche Optionen bestätigt werden. Originalwerte bleiben im Entwurf erhalten.')
heading('5. Technische Optionsregeln bereitstellen')
paragraph('Die entscheidende fehlende Verbindung lautet: OCL-Auswahl → technische Änderungsregel → Materialien, Mengen und Einbaupositionen. Ein kommerzieller Code oder eine SAP-Verkaufsreferenz legt diese technischen Änderungen allein nicht fest.')
table(['Bestandteil einer Regel', 'Benötigte Festlegung'], [
    ['Geltungsbereich', 'Exaktes Maschinenmodell, relevante Ausführung und gültiger Revisionsstand.'],
    ['Bedingung', 'OCL-Auswahl oder Kombination von Auswahlwerten, welche die Regel auslöst.'],
    ['Aktion', 'Material hinzufügen, entfernen oder ersetzen.'],
    ['Ziel und Material', 'Konkrete Baugruppe bzw. Vorkommensposition und technischer Materialcode.'],
    ['Menge und Einheit', 'Benötigte Menge sowie deren Bezug, beispielsweise pro Vaterbaugruppe.'],
    ['Abhängigkeiten', 'Erforderliche Voraussetzungen, Ausschlüsse und Wechselwirkungen.'],
    ['Nachweis und Freigabe', 'Technische Quelle, fachlich verantwortliche Person und bestätigter Gültigkeitsstand.']])
paragraph('Beispiel – ausschließlich zur Erklärung, keine reale G1.5-Regel: Eine Auswahl „Anschluss von oben“ könnte das Entfernen einer Standardleitung, das Hinzufügen einer anderen Leitung und zusätzliche Halter erfordern. Welche Änderungen tatsächlich gelten, muss technisch belegt werden.')
paragraph('Wiederholte Materialcodes brauchen eine eindeutige Zielposition. Der Materialcode allein reicht nicht aus, wenn dasselbe Teil in mehreren Baugruppen vorkommt.')
heading('6. Abhängigkeiten und unvollständige Angaben behandeln')
paragraph('Der Regelumfang muss definieren, welche Optionen sich gegenseitig benötigen oder ausschließen, nur für bestimmte Modelle zulässig sind oder eine Standardausstattung ersetzen. Gemeinsam verwendete Zusatzbaugruppen dürfen nicht unbeabsichtigt doppelt ergänzt werden.')
paragraph('Unbekannte oder nicht ausgelesene Auswahlwerte dürfen nicht als „Nein“ gelten. Standardwerte dürfen nur dann eingesetzt werden, wenn sie für die betreffende Konfiguration und den gültigen Stand bestätigt sind. Nicht unterstützte Formulare und Scans erfordern manuelle Prüfung; OCR ist derzeit nicht verfügbar.')
heading('7. Konfigurationslogik im Code vervollständigen')
paragraph('Nach der fachlichen Festlegung müssen die Regeln im Programm umgesetzt werden. Der vollständige Ablauf soll die OCL und Pflichtangaben prüfen, die passende bestätigte Basis auswählen, Regeln auswerten, Konflikte erkennen und die technischen Änderungen an den richtigen Vorkommenspositionen anwenden.')
paragraph('Anschließend müssen Mengen und Struktur geprüft und die Ergebnisse nachvollziehbar ausgegeben werden. Jede Änderung sollte auf die auslösende OCL-Auswahl, die angewendete Regel und den technischen Nachweis zurückgeführt werden können. Der automatische Vergleich mit bestätigten Sollstücklisten ist ebenfalls noch zu ergänzen.')
heading('8. Historische Daten und Rückwärtsübersetzung richtig einordnen')
paragraph('Historische Unterschiede sind Ansatzpunkte zur Untersuchung, aber keine automatisch gültigen Optionsregeln. Ein zusätzliches Material kann durch eine Option, Sonderausführung, Revision, technische Änderung oder einen Datenfehler entstanden sein.')
paragraph('Flache historische Materiallisten können nicht ohne bestätigte Mengenlogik mit lokalen Mengen einer mehrstufigen Stückliste verglichen werden. „Zwei pro Baugruppe“ ist nicht zwingend „zwei pro Maschine“. Der aktuelle Vergleich übernimmt historische Zusatzmaterialien deshalb nicht automatisch in die Basisstückliste.')
paragraph('Die Rückwärtsrichtung lautet: ausgewählte Materialien → kommerzielle Codes → OCL-Werte. Die vorhandene Logik verwendet freigegebene positive Materialkombinationen innerhalb eines exakten Modells. Sie arbeitet mit Materialanwesenheit; Mengen haben keine Konfigurationswirkung. Sie rekonstruiert keine vollständige Baugruppenstruktur. Fehlende freigegebene Zuordnungen bleiben offen.')
heading('9. Weitere Maschinenmodelle ergänzen')
paragraph('Der Stücklistenprototyp unterstützt die gelieferte VS08PED-Basis. Historische Vergleichsdaten für weitere Modelle bedeuten noch keine vollständige Konfigurationsfähigkeit dieser Modelle. Benötigt werden bestätigte Grundlagen und passende Regeln für Kapazität, Türzahl, Dampf- bzw. Heizungsversorgung, technische Seite und Revisionsstand. Gemeinsame Regeln können erst nach bestätigter Modellgeltung wiederverwendet werden.')
heading('10. Fachliche Validierung und Abnahme')
paragraph('Für jeden bestätigten Testfall werden die Original-OCL, die fachlich bestätigten OCL-Werte, der gültige Modell- und Regelstand sowie eine korrekte Sollstückliste benötigt. So lassen sich PDF-Auswertung, Basisauswahl, Regelauslösung und das endgültige Ergebnis getrennt prüfen.')
paragraph('Die Prüfung muss Materialien, Mengen und Positionen umfassen. Zusätzlich sind Optionskombinationen, fehlende Angaben, widersprüchliche Eingaben, unbekannte Materialien und Modell- oder Revisionsabweichungen zu testen. Der konkrete Testumfang und zulässige Abweichungen müssen vor der Abnahme vereinbart werden.')
paragraph('Zuletzt wurden 17 Tests der Streamlit-Oberfläche und der Rückwärtsvalidator-Logik erfolgreich ausgeführt. Das ist kein vollständiger Nachweis aller Repository-Funktionen und keine technische Freigabe der Stücklisten. Dafür fehlen die bestätigten Sollfälle und die fachliche Abnahme durch Engineering.')
heading('11. Empfohlene Umsetzungsschritte und Zuständigkeiten')
table(['Schritt', 'Ergebnis / Verantwortung'], [
    ['1. Umfang festlegen', 'Projekt und Engineering definieren zunächst VS08PED, Optionsumfang und gültigen Stand.'],
    ['2. Basis bestätigen', 'Engineering prüft die 96 markierten Positionen und bestätigt die Grundkonfiguration.'],
    ['3. Referenzauftrag wählen', 'Engineering stellt eine reale OCL mit bestätigter Sollstückliste bereit.'],
    ['4. Optionsregeln dokumentieren', 'Engineering bestätigt Änderungen, Positionen, Mengen, Abhängigkeiten und Nachweise.'],
    ['5. Regeln implementieren', 'Entwicklung ergänzt Konfigurationsablauf, Konfliktprüfung und Änderungsprotokoll.'],
    ['6. Soll-Ist-Vergleich durchführen', 'Entwicklung und Engineering prüfen den Referenzauftrag und beheben Abweichungen.'],
    ['7. Testumfang erweitern', 'Weitere Optionen, Kombinationen und Fehlerfälle prüfen; anschließend fachliche Abnahme.'],
    ['8. Modelle und Betrieb erweitern', 'Weitere bestätigte Modellgrundlagen ergänzen und dauerhaften Teambetrieb einrichten.']])
paragraph('Technische Richtigkeit muss durch belastbare Unterlagen oder Engineering bestätigt werden. Softwareentwicklung kann diese Bestätigung nicht aus historischen Zusammenhängen allein ersetzen.')
heading('12. Nutzung und dauerhafter Betrieb')
paragraph('Lokaler Aufruf: http://127.0.0.1:8501. Voraussetzung ist eine laufende Streamlit-Instanz. Start aus dem Projektordner: python -m streamlit run streamlit_app.py. Die Adresse funktioniert auf dem Rechner, auf dem die App läuft; sie ist kein allgemeiner Teamlink.')
paragraph('Für dauerhaften Teambetrieb fehlen noch ein geeigneter zentraler Betrieb, geregelter Benutzerzugriff, dauerhafte Speicherung, Sicherungen sowie ein kontrollierter Prozess für Regeländerungen und Freigaben. Auch die Trennung von bearbeiteten Entwürfen und freigegebenen Regelständen muss festgelegt werden.')
paragraph('Fertigstellungskriterium: Für den vereinbarten Umfang sind Basis und Regeln bestätigt, die technische Konfiguration ist umgesetzt, bestätigte Testfälle liefern die erwarteten Ergebnisse, ungeklärte Eingaben werden erkennbar behandelt und Engineering hat den Umfang abgenommen.')

NS = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'
document = f'''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:document xmlns:w="{NS}" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"><w:body>{''.join(parts)}
<w:sectPr><w:footerReference w:type="default" r:id="rId2"/><w:pgSz w:w="11906" w:h="16838"/><w:pgMar w:top="1134" w:right="1134" w:bottom="1134" w:left="1134"/></w:sectPr></w:body></w:document>'''
styles = f'''<?xml version="1.0" encoding="UTF-8"?><w:styles xmlns:w="{NS}">
<w:docDefaults><w:rPrDefault><w:rPr><w:rFonts w:ascii="Calibri" w:hAnsi="Calibri"/><w:sz w:val="22"/><w:lang w:val="de-DE"/></w:rPr></w:rPrDefault><w:pPrDefault><w:pPr><w:spacing w:after="140" w:line="276" w:lineRule="auto"/></w:pPr></w:pPrDefault></w:docDefaults>
<w:style w:type="paragraph" w:default="1" w:styleId="Normal"><w:name w:val="Normal"/></w:style>
<w:style w:type="paragraph" w:styleId="Title"><w:name w:val="Title"/><w:basedOn w:val="Normal"/><w:rPr><w:b/><w:color w:val="17364D"/><w:sz w:val="44"/></w:rPr></w:style>
<w:style w:type="paragraph" w:styleId="Subtitle"><w:name w:val="Subtitle"/><w:basedOn w:val="Normal"/><w:rPr><w:color w:val="516575"/><w:sz w:val="26"/></w:rPr></w:style>
<w:style w:type="paragraph" w:styleId="Heading1"><w:name w:val="heading 1"/><w:basedOn w:val="Normal"/><w:pPr><w:keepNext/><w:spacing w:before="300" w:after="160"/><w:outlineLvl w:val="0"/></w:pPr><w:rPr><w:b/><w:color w:val="17364D"/><w:sz w:val="28"/></w:rPr></w:style></w:styles>'''
content_types = '''<?xml version="1.0" encoding="UTF-8"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/><Override PartName="/word/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.styles+xml"/><Override PartName="/word/footer1.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.footer+xml"/></Types>'''
root_rels = '''<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/></Relationships>'''
doc_rels = '''<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/><Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/footer" Target="footer1.xml"/></Relationships>'''
footer = f'''<w:ftr xmlns:w="{NS}"><w:p><w:pPr><w:jc w:val="right"/></w:pPr><w:r><w:t>G1.5 Validator | Stand 21.10.2026 | Seite </w:t></w:r><w:fldSimple w:instr="PAGE"/></w:p></w:ftr>'''
with ZipFile(OUT, 'w', ZIP_DEFLATED) as archive:
    for name, content in {'[Content_Types].xml':content_types, '_rels/.rels':root_rels,
                           'word/document.xml':document, 'word/styles.xml':styles,
                           'word/_rels/document.xml.rels':doc_rels, 'word/footer1.xml':footer}.items():
        ET.fromstring(content)
        archive.writestr(name, content.encode('utf-8'))
with ZipFile(OUT) as archive:
    assert archive.testzip() is None
    root = ET.fromstring(archive.read('word/document.xml'))
    assert len(root.findall(f'.//{{{NS}}}tbl')) == 3
print(OUT)
print(f'Validated OOXML package: {OUT.stat().st_size} bytes')
