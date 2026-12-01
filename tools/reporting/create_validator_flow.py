"""Reference-style flow chart; writes the current PNG and SVG overview."""
from pathlib import Path
from xml.sax.saxutils import escape
from PIL import Image, ImageDraw, ImageFont

OUT = Path(__file__).resolve().parents[2] / 'docs/figures'
OUT.mkdir(parents=True, exist_ok=True)
W, H = 1600, 1330
im = Image.new('RGB', (W,H), '#202323')
d = ImageDraw.Draw(im)
svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}"><rect width="100%" height="100%" fill="#202323"/>']


def text(x,y,s,size=24,color='#ECEEEE',bold=False):
    f=ImageFont.truetype('C:/Windows/Fonts/'+('arialbd.ttf' if bold else 'arial.ttf'),size)
    d.text((x,y),s,font=f,fill=color)
    svg.append(f'<text x="{x}" y="{y+size}" font-family="Arial,sans-serif" font-size="{size}" font-weight="{700 if bold else 400}" fill="{color}">{escape(s)}</text>')


def box(x,y,w,h,status,lines):
    border={'DONE':'#4F9E86','PARTIAL':'#D0AB55','OPEN':'#969D9D'}[status]
    d.rounded_rectangle((x,y,x+w,y+h),radius=22,fill='#3A3E3E',outline=border,width=3)
    svg.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="22" fill="#3A3E3E" stroke="{border}" stroke-width="3"/>')
    text(x+24,y+18,status,19,border,True)
    for i,line in enumerate(lines): text(x+24,y+53+i*31,line,24,bold=i==0)


def arrow(points,color='#8C9898'):
    d.line(points,fill=color,width=3)
    x,y=points[-1]; px,py=points[-2]
    if x>px: head=[(x,y),(x-12,y-7),(x-12,y+7)]
    elif x<px: head=[(x,y),(x+12,y-7),(x+12,y+7)]
    else: head=[(x,y),(x-7,y-12),(x+7,y-12)]
    d.polygon(head,fill=color)
    svg.append('<polyline points="'+' '.join(f'{x},{y}' for x,y in points)+f'" fill="none" stroke="{color}" stroke-width="3"/>')
    svg.append('<polygon points="'+' '.join(f'{x},{y}' for x,y in head)+f'" fill="{color}"/>')


text(60,36,'G1.5 VALIDATOR | Implementation status',38,bold=True)
text(60,91,'Order checklist + historical material evidence → configured order BOM',25,color='#BFC9C9')
text(60,130,'21 October 2026 · Current prototype scope: VS08PED',21,color='#9FAEAE')

# Two evidence paths merge before technical validation.
box(70,215,440,160,'DONE',['Extract order checklist','Model and selected options','Review extracted values'])
box(570,195,440,180,'DONE',['Preserve Super-BOM hierarchy','Parent / child occurrences','Phantom classification provisional'])
box(1070,215,460,160,'DONE',['Load historical order materials','Historical production orders','Material-code evidence'])
arrow([(290,375),(290,425)])
box(70,425,440,175,'PARTIAL',['Suggest commercial codes','Source conflicts and validity','require review'])
arrow([(790,375),(790,425)])
arrow([(1300,375),(1300,400),(820,400),(820,425)])
box(570,425,440,175,'DONE',['Compare historical material codes','Ambiguous and unmatched','codes remain open'])

arrow([(290,600),(290,640),(530,640),(530,695)])
arrow([(790,600),(790,640),(530,640)])
box(270,695,520,150,'OPEN',['Validate technical mapping rules','with Engineering','Option → material → occurrence'])
arrow([(530,845),(530,895)])
box(270,895,520,150,'OPEN',['Approve selection, replacement','and quantity rules','Including dependencies and exclusions'])
arrow([(530,1045),(530,1095)])
box(270,1095,520,140,'OPEN',['Generate configured order BOM','Apply rules and verify result'])

# Red callouts replace the hand-drawn arrows in the supplied reference.
arrow([(800,770),(930,770)],'#EC6A60')
text(957,714,'Technical review needed',27,bold=True)
text(957,758,'Confirm target parent and position;',23,color='#BEC9C9')
text(957,791,'resolve repeated material codes.',23,color='#BEC9C9')
arrow([(800,970),(930,970)],'#EC6A60')
text(957,914,'Confirmed baseline + rules',27,bold=True)
text(957,958,'Review 96 flagged source positions;',23,color='#BEC9C9')
text(957,991,'define changes and local quantities.',23,color='#BEC9C9')
arrow([(800,1165),(930,1165)],'#EC6A60')
text(957,1109,'Validate against approved cases',27,bold=True)
text(957,1153,'Compare with expected order BOMs;',23,color='#BEC9C9')
text(957,1186,'Engineering signs off the defined scope.',23,color='#BEC9C9')

text(60,1277,'Current output: supplied base BOM draft. Automatic technical option changes remain open.',23,color='#D8C18B')
svg.append('</svg>')
(OUT/'G1_5_Validator_Uebersicht.svg').write_text('\n'.join(svg),encoding='utf-8')
im.save(OUT/'G1_5_Validator_Uebersicht.png',dpi=(180,180))
print('Updated SVG and PNG overview.')
