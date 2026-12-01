# VS08: vollständige Ableitung

Ziel ist eine aus der OCL abgeleitete BOM für jede zulässige VS08-Konfiguration.
Die Auswertung umfasst alle in den vorhandenen Daten exakt benannten VS08-Modelle.
VS080 wird mangels bestätigter Gleichwertigkeit separat behandelt.

Die Excel-Datei enthält Modellabdeckung, konkrete Lücken, jede Masterposition,
historische Materialkandidaten sowie verfügbare OCL-Werte und Regeln.
Ein eindeutiger Materialcode ist nur ein Positionskandidat, kein Einbaunachweis.
Historische Mengen sind unverändert; negative Mengen werden nicht verrechnet.
Rohwerte aus OCL-Extraktionen gelten nicht automatisch als bestätigte Auswahl.

100 Prozent bedeutet für jede zulässige Konfiguration: alle Positionen,
Materialien, Mengen, Einheiten, Elternbeziehungen und Alternativen stimmen mit
einer unabhängig geprüften Soll-BOM überein. Ein Nachbau einer Referenz oder
reine Materialcode-Abdeckung weist das nicht nach.

Erforderliche Arbeit:
1. Zulässige Optionen, Werte, Kombinationen und technische Revisionen je Modell festlegen.
2. OCL-Auswahlen mit belegten Bedingungen auf Masterpositionen abbilden.
3. Basisumfang, Alternativen und zusätzliche Optionen mit Hierarchie und Mengen klären.
4. Fehlende und mehrdeutige historische Positionen anhand technischer Belege auflösen.
5. Vollständigkeitsprofile und unabhängige Soll-BOMs für die Konfigurationen prüfen.
6. Die Vorwärtsableitung gegen diese Soll-BOMs vergleichen und offene Abweichungen schließen.

Der Bericht vergibt keine technische Freigabe und weist keinen Prozentwert aus,
solange die vollständige Menge zulässiger Konfigurationen und ihre Soll-BOMs fehlen.
Reproduktion: `python audit_vs08_derivability.py`.
