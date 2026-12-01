"""Render a diagram of implemented capabilities and remaining validation work."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from xml.sax.saxutils import escape

OUT = Path(__file__).resolve().parents[2] / 'docs/figures'
OUT.mkdir(parents=True, exist_ok=True)
W, H = 1680, 1510
im = Image.new('RGB', (W, H), '#F5F7FA')
draw = ImageDraw.Draw(im)
svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}"><rect width="100%" height="100%" fill="#F5F7FA"/>']


def font(size, bold=False):
    return ImageFont.truetype(str(Path('C:/Windows/Fonts') / ('arialbd.ttf' if bold else 'arial.ttf')), size)


def text(x, y, value, size=24, color='#22384A', bold=False):
    draw.text((x, y), value, font=font(size, bold), fill=color)
    svg.append(f'<text x="{x}" y="{y+size}" font-family="Arial,sans-serif" font-size="{size}" font-weight="{700 if bold else 400}" fill="{color}">{escape(value)}</text>')


def rect(x,y,w,h,fill,stroke=None):
    draw.rounded_rectangle((x,y,x+w,y+h),radius=16,fill=fill,outline=stroke,width=2)
    svg.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="16" fill="{fill}" stroke="{stroke or fill}" stroke-width="2"/>')


def arrow(x1,y1,x2,y2):
    draw.line((x1,y1,x2,y2), fill='#7F91A0',width=4)
    points = [(x2,y2),(x2-12,y2-8),(x2-12,y2+8)] if x2!=x1 else [(x2,y2),(x2-8,y2-12),(x2+8,y2-12)]
    draw.polygon(points,fill='#7F91A0')
    svg.append(f'<path d="M{x1} {y1} L{x2} {y2}" stroke="#7F91A0" stroke-width="4"/><polygon points="'+' '.join(f'{x},{y}' for x,y in points)+'" fill="#7F91A0"/>')


def box(x,y,title,lines,state='done',w=480,h=180):
    fill, border, label = {'done':('#E8F3EE','#68A58B','VERFÜGBAR'), 'open':('#FFF3DA','#D4AA50','OFFEN'), 'goal':('#E8EFF9','#7393BD','ZIEL')}[state]
    rect(x,y,w,h,fill,border)
    text(x+22,y+17,label,17,bold=True)
    text(x+22,y+49,title,27,bold=True)
    for index,line in enumerate(lines): text(x+22,y+94+index*30,line,22)


text(60,42,'G1.5 Validator',46,bold=True)
text(60,106,'Was bereits funktioniert – und was bis zur fachlichen Freigabe fehlt',27)
text(60,151,'Stand: 21. Oktober 2026  |  Stücklistenprototyp: VS08PED',21,color='#607384')

text(60,212,'1   Vorhandene Funktionen in Streamlit',29,bold=True)
box(60,270,'OCL auslesen und prüfen',['PDF-Felder und Auswahlzustände','Korrigieren, bestätigen und speichern'])
box(600,270,'Kommerzielle Referenzen',['Codes und SAP-Verkaufsreferenzen','Vorschläge und Quellenkonflikte'])
box(1140,270,'Basisstückliste und Vergleich',['869 Positionen für VS08PED','Historie und offene Zuordnungen'])
arrow(548,360,590,360)
arrow(1088,360,1130,360)
rect(60,478,1560,98,'#FFFFFF','#D9E1E8')
text(82,493,'Zusätzlich: Rückwärtsvalidator',24,bold=True)
text(82,532,'Materialauswahl → freigegebene Regeln → kommerzielle Codes → OCL-Werte; fehlende Regeln bleiben offen.',23)

text(60,623,'2   Voraussetzungen für eine technisch richtige Konfiguration',29,bold=True)
box(60,682,'Basisdaten bestätigen',['96 auffällige Positionen prüfen','Vaterteile, Ebenen und Mengen'],state='open')
box(600,682,'Optionsregeln freigeben',['Hinzufügen, entfernen, ersetzen','Menge, Position, Modell und Nachweis'],state='open')
box(1140,682,'Abhängigkeiten festlegen',['Zulässige Kombinationen und Konflikte','Pflichtangaben und gültiger Stand'],state='open')
arrow(548,772,590,772)
arrow(1088,772,1130,772)

text(60,909,'3   Umsetzung und fachlicher Nachweis',29,bold=True)
box(60,969,'Konfiguration umsetzen',['Regeln auf Stückliste anwenden','Strukturprüfung und Änderungsprotokoll'],state='open')
box(600,969,'Mit Sollstücklisten testen',['Materialien, Mengen, Positionen prüfen','Optionen und Fehlerfälle abdecken'],state='open')
box(1140,969,'Engineering nimmt ab',['Bestätigter Modell- und Optionsumfang','Nachvollziehbare fachliche Freigabe'],state='goal')
arrow(548,1059,590,1059)
arrow(1088,1059,1130,1059)

rect(60,1190,1560,132,'#17364D')
text(84,1208,'Aktuell: prüfbarer Basisentwurf, noch keine automatisch konfigurierte Produktionsstückliste.',25,color='#FFFFFF',bold=True)
text(84,1257,'17 zuletzt bestandene Softwaretests ersetzen keine technische Prüfung durch Engineering.',24,color='#E3EBF0')
text(60,1363,'Nächster Schritt: VS08PED-Basis bereinigen und einen realen Auftrag gegen eine bestätigte Sollstückliste prüfen.',23,bold=True)
text(60,1410,'Danach: weitere Optionen und Modelle ergänzen; für Teambetrieb Hosting, Zugriff und Sicherungen einrichten.',22,color='#607384')

svg.append('</svg>')
im.save(OUT / 'G1_5_Validator_Uebersicht.png', dpi=(180,180))
(OUT / 'G1_5_Validator_Uebersicht.svg').write_text('\n'.join(svg),encoding='utf-8')
print(OUT / 'G1_5_Validator_Uebersicht.png')
