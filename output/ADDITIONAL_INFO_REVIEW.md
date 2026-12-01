# Abgleich der zusätzlichen Informationen

Stand: 19.10.2026. Geprüft: Gesprächstranskript vom 16.10.2026, `Q3_26__CPQ__Update.pdf` (14.10.2026, 12 Seiten) und `immagine.png` im Ordner `Zusätzliche Infos`.

## Ergebnis

Aktualisierung vom 19.10.2026: Auf Nutzerwunsch werden Negativmengen vorerst vernachlässigt. Ihre Verrechnungs- und Entfernungseffekte werden nicht angewendet; Q04 ist zurückgestellt und kein Hindernis für das aktuelle Mapping. Die ursprünglichen Quellen bleiben erhalten.

Die Unterlagen helfen wesentlich beim Verständnis des Ziels und der Arbeitsreihenfolge. Sie liefern jedoch keine freigegebenen technischen Zuordnungsregeln. Keine der Fragen Q01–Q12 ist damit vollständig beantwortet.

## Was jetzt klarer ist

| Erkenntnis | Beleg | Konsequenz |
| --- | --- | --- |
| Zuerst die flachen historischen Materiallisten je Produktionsauftrag in der Super-BOM verorten; anschließend diese auftragsbezogene Struktur über den Auftrags-Identifier mit der OCL vergleichen und Muster suchen. | Gespräch 0:14–2:32 | Der nächste praktische Arbeitsschritt ist ein überprüfbares Struktur-Mapping je Auftrag. Eine vollständig vorgegebene OCL-Regeltabelle muss dafür nicht bereits vorliegen. |
| Die Übertragbarkeit der Muster ist offen und muss mit weiteren Daten validiert werden. | Gespräch 1:43–2:50 und 6:42–6:58 | Kandidaten mit Fallzahlen und Unsicherheiten ausweisen; keine belastbaren Regeln aus wenigen Übereinstimmungen behaupten. |
| Der fachliche Zweck ist die Übersetzung vertrieblicher Angaben in die technische Grundlage der Produktionsaufträge. Bisher werden laut Gespräch passende alte BOMs angepasst. | Gespräch 7:57–8:49 | Die Analyse soll das bislang manuelle Erfahrungswissen nachvollziehbar machen. |
| G1.5 hat einen eigenen Übersetzungspfad und offene Umsetzungsschritte. | PDF S. 4 und 6 | S. 6 zeigt ausdrücklich den G1.5 Mapper und das von Hannes und Simone zu entwickelnde Mapping auf Basis historischer Daten. Die Präsentation ist daher auch direkt für G1.5 relevant, obwohl im Gespräch zunächst G2 als Beispiel genannt wird. |
| Die drei Sichten sind OCL, Super-BOM mit Phantomknoten und tatsächlich verbrauchte Einzelkomponenten. | `immagine.png` | Das Bild veranschaulicht die Verbindung, enthält aber keine ausführbare Zuordnung der gezeigten HVA-, F- und H-Codes. |

## Abgleich mit den offenen Fragen

| Fragen | Beitrag der neuen Unterlagen | Verbleibende Lücke |
| --- | --- | --- |
| Q02: OCL → Gruppen/Varianten | Der Arbeitsauftrag ist klarer: Zuordnungen zunächst aus historischen Fällen als Kandidaten erarbeiten und fachlich validieren. | Keine konkrete OCL-/GR-/VARIANTE-Tabelle; keine Definition exklusiver oder additiver Gruppen. |
| Q03–Q05: Phantom, Negativmengen, Zwischeneltern | Bild nennt Phantomknoten; PDF S. 4 nennt Bereinigung negativer Werte in AS400. | Weder Typdefinitionen noch Ausführungsregeln oder Vorrang bei widersprüchlichen Anweisungen. |
| Q07: Historische Materialien und Masterstruktur | Gespräch bestätigt die historische Materialliste als Ausgangspunkt und fordert die Verortung in der Super-BOM. | Keine fehlenden offiziellen Elternbeziehungen; keine Erklärung der HISTORY_ONLY-Fälle. Mehrfach vorkommende Codes bleiben mehrdeutig. |
| Q01/Q09: OCL-Formate und bestätigte Auswahl | OCL bleibt zentrale Eingangsquelle. | Keine Freigabe weiterer Vorlagen und keine bestätigten Kundenwerte oder Default-Regel. |
| Q06/Q08/Q10/Q11/Q12 | Keine belastbare zusätzliche Definition. | Decodifica, Revisionen, Datumsbezug, Modellalias und geprüfte Soll-BOM bleiben offen. |

## Bedeutung für den vorhandenen Stand

Run 1 liefert bereits Masterhierarchien mit Vorkommens-IDs und einen Codevergleich mit der Historie. `src/loris/diff.py` führt bei einem Code sämtliche passenden Mastervorkommen auf. Das belegt mögliche Positionen, aber noch nicht, welches Vorkommen im historischen Auftrag tatsächlich verwendet wurde. `src/loris/baseline.py` behält ohne explizite Variantenwahl die ungefilterte Master-Obermenge bei.

Damit liegt eine Grundlage für den im Gespräch beschriebenen ersten Schritt vor; eine verifizierte historische Auftragsstruktur ist noch nicht fertig. Insbesondere bedeutet ein Code-Treffer an mehreren Masterpositionen nicht, dass alle diese Positionen verbaut waren.

## Empfohlener nächster Schritt

Eine überprüfbare Strukturansicht je Auftrag erstellen: historischer Materialcode, passende Mastervorkommen, Elternpfad, Ebene und Status (eindeutiger Treffer, mehrere mögliche Vorkommen, kein exakter Treffer). Für nicht verbrauchte Zwischenknoten zwischen strukturellem Kontext und nachgewiesenem Verbrauch unterscheiden. Keine Elternbeziehungen für HISTORY_ONLY-Materialien erfinden.

Zunächst einen gut dokumentierten Fall mit Simone fachlich prüfen; die Darstellung danach auf die auswertbaren Aufträge erweitern. Anschließend OCL-Muster innerhalb gleicher Modelle untersuchen und als Regelkandidaten mit Fallzahlen vorlegen. Q02 bleibt für die fachliche Freigabe der Regeln zentral, muss aber die vorbereitende Verortung der historischen Materialien nicht vollständig blockieren.

Diese Sichtung ändert keine Berechnungslogik, Kennzahlen oder Freigaben von Run 1.
