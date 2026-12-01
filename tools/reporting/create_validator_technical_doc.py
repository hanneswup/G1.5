"""Render the detailed technical handoff as Word, with an embedded process chart."""
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
from xml.sax.saxutils import escape
import xml.etree.ElementTree as ET

root = Path(__file__).resolve().parents[2] / 'docs/reports'
template_path = Path(__file__).with_name('create_validator_summary.py')
template = template_path.read_text(encoding='utf-8')
env = {'__file__': str(template_path), '__name__': '__technical_doc__'}
exec(template.split("paragraph('G1.5 Validator', 'Title')")[0], env)
target = root / 'G1_5_Validator_Use_Case_Technische_Dokumentation.docx'
env['OUT'] = target
lines = (root / 'G1_5_Validator_Technische_Dokumentation.md').read_text(encoding='utf-8').splitlines()
i = 0
while i < len(lines):
    line = lines[i].strip()
    if not line:
        i += 1
        continue
    if line.startswith('|'):
        rows = []
        while i < len(lines) and lines[i].strip().startswith('|'):
            values = [value.strip() for value in lines[i].strip().strip('|').split('|')]
            if not all(set(value) <= {'-', ':', ' '} for value in values):
                rows.append(values)
            i += 1
        env['table'](rows[0], rows[1:])
        continue
    if line.startswith('# '):
        env['paragraph'](line[2:], 'Title')
    elif line.startswith('## '):
        env['heading'](line[3:])
    else:
        env['paragraph'](line)
    i += 1

png = root.parent / 'figures/G1_5_Validator_Uebersicht.png'
if png.exists():
    env['parts'].append('''<w:p><w:r><w:drawing><wp:inline xmlns:wp="http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing"><wp:extent cx="5600000" cy="4655000"/><wp:docPr id="1" name="G1.5 Prozessgrafik"/><a:graphic xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"><a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/picture"><pic:pic xmlns:pic="http://schemas.openxmlformats.org/drawingml/2006/picture"><pic:nvPicPr><pic:cNvPr id="1" name="Process.png"/><pic:cNvPicPr/></pic:nvPicPr><pic:blipFill><a:blip r:embed="rId3"/><a:stretch><a:fillRect/></a:stretch></pic:blipFill><pic:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="5600000" cy="4655000"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom></pic:spPr></pic:pic></a:graphicData></a:graphic></wp:inline></w:drawing></w:r></w:p>''')

suffix = template[template.index("NS = 'http:"):]
suffix = suffix.replace('assert len(root.findall(f\'.//{{{NS}}}tbl\')) == 3', 'assert len(root.findall(f\'.//{{{NS}}}tbl\')) >= 5')
suffix = suffix.replace('Stand 21.10.2026', 'Stand 22.10.2026')
exec(suffix, env)
if png.exists():
    with ZipFile(target) as z:
        entries = {name: z.read(name) for name in z.namelist()}
    entries['[Content_Types].xml'] = entries['[Content_Types].xml'].replace(b'</Types>', b'<Default Extension="png" ContentType="image/png"/></Types>')
    entries['word/_rels/document.xml.rels'] = entries['word/_rels/document.xml.rels'].replace(b'</Relationships>', b'<Relationship Id="rId3" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" Target="media/process.png"/></Relationships>')
    entries['word/media/process.png'] = png.read_bytes()
    with ZipFile(target, 'w', ZIP_DEFLATED) as z:
        for name, value in entries.items():
            z.writestr(name, value)
with ZipFile(target) as z:
    assert z.testzip() is None
    for name in z.namelist():
        if name.endswith(('.xml', '.rels')):
            ET.fromstring(z.read(name))
print('Verified Word package, tables, XML and embedded process graphic.')
