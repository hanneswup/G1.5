# OCL zu BOM

Die BOM-Ansicht verwendet keine Standard-BOM. Datenquelle ist
`validator/forward_mappings.csv` oder eine hochgeladene CSV gleicher Struktur.
Die Datei enthält zunächst nur die Spalten: Vorhandene historische Kandidaten
sind keine fachlich freigegebenen Vorwärtszuordnungen.

Jede Zeile beschreibt eine Materialposition: rule_id, exakter machine_code,
revision, conditions als JSON-Objekt mit OCL-Feldnamen und exakten Stringwerten,
occurrence_id, parent_occurrence_id (leer an der Wurzel), code, description,
qty (positive Menge pro Elternposition), uom, approval und evidence.
Nur APPROVED-Zeilen mit Quellenbeleg und manuell bestätigten Bedingungen
werden übernommen. Bedingungen innerhalb einer Zeile gelten gemeinsam.
Auch Modellmerkmale müssen in den Bedingungen enthalten sein: Die manuelle
Auswahl des Mapping-Geltungsbereichs bestätigt keine Modellkompatibilität.

Fehlende Feldzuordnungen, unbestätigte Bedingungen und ungültige Daten werden
ausgewiesen. Doppelte Positionskennungen, fehlende Eltern und Zyklen halten
die BOM zurück. Unterschiedliche Positionskennungen erhalten wiederholte
Materialien. Historische Materialien werden nicht automatisch ergänzt.

## Vollständigkeitsprüfung und valide Ausgabe

`validator/forward_profiles.json` enthält eine Liste fachlich freigegebener
Vollständigkeitsprofile. Alternativ kann die JSON-Datei in der App hochgeladen
werden. Die initiale Liste ist leer, weil noch keine Vollständigkeitsfreigaben
vorliegen. Ein Profil hat beispielsweise folgende Struktur (nur Schema-Beispiel):

```json
{
  "machine_code": "VS08PED",
  "revision": "1",
  "configuration": {"unit_model": "VS 8/2", "steam_feeding": "E"},
  "ignored_fields": ["customer_name"],
  "required_occurrences": ["machine", "machine/assembly", "machine/assembly/part"],
  "mapping_sha256": "SHA256 des exakt geprüften Mapping-Geltungsbereichs",
  "approval": "APPROVED",
  "approved_by": "Name der fachlich verantwortlichen Person",
  "evidence": "Referenz auf den dokumentierten Vollständigkeitsnachweis"
}
```

`configuration` muss sämtliche BOM-bestimmenden Felder mit exakten Werten
enthalten. `ignored_fields` darf ausschließlich fachlich geprüfte Felder ohne
Einfluss auf die BOM enthalten. Alle Eingabefelder müssen explizit klassifiziert
sein, alle Konfigurationsfelder manuell bestätigt. Eine Auswahl des Modells in
der Oberfläche allein reicht nicht. `required_occurrences` ist das vollständige,
geprüfte Positionsinventar dieser Konfiguration, keine Ersatz-Standard-BOM.
Materialien, Mengen und Elternpositionen kommen weiterhin aus den Regeln.

Der Hash wird in der Ergebnisübersicht ausgegeben und kann mit
`loris.forward.mapping_digest` für die nach Modell und Revision gefilterten
Mappingzeilen berechnet werden. Er bindet die fachliche Prüfung an Materialien,
Mengen, Bedingungen, Hierarchie und Belege. Änderungen erfordern eine erneute
Prüfung und Freigabe des Profils.

Nur ein eindeutig passendes, freigegebenes Profil, ein unveränderter Regelstand,
exakt vollständige Positionsauswahl und ein fehlerfreier Baum mit genau einer
Maschinenwurzel (Menge 1) erlauben Status `VALID`. Nur dann wird
`validated_bom` befüllt und der Download „Download valid BOM“ angeboten.
Sonst bleiben die valide Tabelle leer und der Status `INCOMPLETE`; Entwurf,
Prüfungen und Lücken stehen im Diagnoseexport bereit.

`VALID` bedeutet Übereinstimmung mit den bereitgestellten freigegebenen Daten.
Die Anwendung authentifiziert keine Freigabepersonen und ersetzt keinen
technischen Nachweis. CSV und JSON sind vertrauenswürdige Engineering-Eingaben;
das Eintragen von APPROVED allein ist keine fachliche Validierung.

Die alten Standard-BOM-Funktionen und der bisherige Beispielgenerator bleiben
als Legacy-Werkzeuge erhalten; die neue App-Ansicht verwendet sie nicht zur
Stücklistenerzeugung.
