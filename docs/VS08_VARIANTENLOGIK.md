# VS08: Variantenlogik

In Streamlit unter **VS08 Variantenlogik**, in der lokalen Browser-App oberhalb der BOM-Ansicht.
Die 20 Untereinheiten bleiben exakt getrennt, insbesondere VS080 und VS08.

Die Regeln stammen aus `VS08/VS08.xlsx`, Blatt `Legende`:
N/P = eine/zwei Türen; E/I/M/V/C = elektrisch/indirekt/elektrisch plus Direktdampf/Direktdampf/elektrisch plus indirekt; D/S = Technikseite rechts/links.
Die zusätzliche Null in VS080 ist nicht erklärt. Die drei letzten Zeichen werden als vorläufige Merkmalsprüfung verwendet, die Variante bleibt klärungsbedürftig.

Die App prüft die eingegebenen Merkmale, zeigt Masterumfang und historische Abdeckung und prüft die beschriebenen Aufträge aus dem Blatt `Orders`. Checklisten, kommerzielle Optionen und Kommentare bleiben am konkreten Auftrag erhalten. Der Widerspruch bei Auftrag 24001205 wird sichtbar.

Materialkandidaten werden je exaktem Modell anhand der unterschiedlichen historischen Aufträge gezählt. Eine historische Zeile mit Menge null zählt als Beobachtung, nicht als Einbaunachweis. Mengenwerte werden getrennt angezeigt und nicht verrechnet. Wiederholte Materialcodes werden hier nur für die Häufigkeitsanalyse zusammengefasst; dies ersetzt keine positionsbezogene BOM. Häufigkeit bestätigt weder Basisumfang noch Optionsbedingungen oder aktuelle Gültigkeit.

Der neue Masterexport beginnt bei VS08NED ohne Wurzel. Die vorhandenen Positionen werden gezählt und als möglicherweise unvollständig markiert. Die bestehende BOM-Downloadansicht nutzt weiterhin ihre bisherige Datenbasis und wird durch diese Analyse nicht überschrieben.

Jede Untereinheit enthält einen exportierten Stand `Prueflogik.json`. Aktualisieren: `python export_vs08_logic.py`. Die App liest die Excel-Quellen direkt und erneuert ihren Cache bei Änderungen an diesen Dateien. Server nach Codeänderungen neu starten; Browser aktualisieren.

Diese Funktion prüft Modellmerkmale und organisiert die technische Validierung. Eine vollständige automatische OCL-zu-BOM-Ableitung erfordert weiterhin belegte Regeln für jede optionale Position, Mengenbasis, Revisionen und unabhängige Soll-BOMs.
