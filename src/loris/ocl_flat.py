"""Conservative vector/text reader for flattened Steelco VS Rev.04 checklists.

This is not OCR. It recognises bounded vector checkmarks, retaining page/box
evidence. No selection is inferred from a printed catalogue description.
"""
import re
import pdfplumber
from contextlib import ExitStack
from .ocl_semantics import OPTIONS, category
from .ocl_templates import match_template


def mark_state(page, box):
    x0, top, x1, bottom = box
    def inside(item, inset=1.5):
        return (item['x0'] >= x0 + inset and item['x1'] <= x1 - inset and
                item['top'] >= top + inset and item['bottom'] <= bottom - inset)
    lines = [line for line in page.lines if inside(line, .2) and
             line['x1'] - line['x0'] > 1 and line['bottom'] - line['top'] > 1]
    # Two connected diagonal strokes (a tick or cross), not a single stray line.
    for first in lines:
        for second in lines:
            if first is not second and any(abs(a[0]-b[0]) < 1 and abs(a[1]-b[1]) < 1
                                          for a in first['pts'] for b in second['pts']):
                return 'Selected'
    curves = [curve for curve in page.curves if inside(curve, .2) and curve.get('fill') and
              curve['x1']-curve['x0'] > 3 and curve['bottom']-curve['top'] > 4 and
              len(curve.get('pts', [])) >= 8 and
              curve.get('non_stroking_color') in (0, (0, 0, 0))]
    if curves:
        return 'Selected'
    objects = page.chars + page.images + page.lines + page.curves
    if any(inside(item) for item in objects):
        return 'Unknown'
    return 'Not selected'


def read_flat_checklist(path):
    fields, warnings = [], ['Flattened Rev.04 checklist: vector/text extraction only; review all values. Image-only or outlined text cannot be read automatically.']
    def add(key, value, page, box=None, evidence='', label=None):
        fields.append(dict(field=key, semantic_key=key, value=value, raw_value=value,
                           form_name=key, label=label or key.replace('_', ' ').title(),
                           category=category(key), page=page, widget_rect=box,
                           selection_state=value if value in ('Selected','Not selected','Unknown') else 'Value provided',
                           source_method='flattened_vector_and_text', evidence=evidence))
    with ExitStack() as stack:
        pdf = stack.enter_context(pdfplumber.open(path))
        first = pdf.pages[0]
        header = first.extract_text() or ''
        if not (re.search(r'Order\s+check\s+list\s+VS\s+\d+', header, re.I) and
                'Rev.04' in header and 'STEELCO' in header.upper()):
            return None
        if abs(first.width - 595.32) > 3 or abs(first.height - 841.92) > 3:
            return None
        match = match_template(header)
        if match and not match['support'].startswith('Rev.04'):
            return None
        if re.search(r'Order\s+check\s+list\s+VS\s+\d+\s+G2', header, re.I):
            return None
        baseline = stack.enter_context(pdfplumber.open(match['path'])) if match else None
        if match:
            warnings.append('Blank template reference: '+match['filename']+' (SHA-256 '+match['sha256']+'). Pre-existing template marks are not customer selections.')
        else:
            warnings.append('No unique blank template reference found; all extracted choices require review.')
        for index, page in enumerate(pdf.pages):
            squares = [r for r in page.rects if 7 < r['width'] < 17 and 7 < r['height'] < 17]
            # De-duplicate drawn borders.
            squares = list({(round(r['x0']),round(r['top'])):r for r in squares}.values())
            states=[]
            for r in squares:
                state=mark_state(page,(r['x0'],r['top'],r['x1'],r['bottom']))
                if baseline:
                    controls = [] if index>=len(baseline.pages) else [b for b in baseline.pages[index].rects
                        if abs(b['x0']-r['x0'])<2 and abs(b['top']-r['top'])<2 and
                        abs(b['width']-r['width'])<2 and abs(b['height']-r['height'])<2]
                    if len(controls)!=1:
                        state='Unknown'
                    elif mark_state(baseline.pages[index],(controls[0]['x0'],controls[0]['top'],controls[0]['x1'],controls[0]['bottom']))!='Not selected':
                        state='Unknown'
                        warning=f'Page {index+1}: mark already present or unclear in blank template; not accepted as a customer selection.'
                        if warning not in warnings: warnings.append(warning)
                states.append((r,state))
            words = page.extract_words()
            if index == 0:
                models = []
                for r, state in states:
                    row = page.crop((35, max(0,r['top']-3),r['x0'],r['bottom']+3)).extract_text() or ''
                    match = re.search(r'VS\s*(\d+)\s*/\s*([12])', row)
                    if match and state == 'Selected':
                        models.append(f'VS {match[1]}/{match[2]}')
                add('unit_model', models[0] if len(models)==1 else 'Unknown', 1,
                    evidence='Selected model checkbox; no default from the printed model list.')
                if len(models)!=1:
                    warnings.append('No unique selected single/double-door model detected. Confirm Unit Model manually.')
                # Text entries within explicitly bounded page-one form boxes only.
                anchors = {'Quantity:':'quantity', 'Destination country:':'destination_country',
                           'Installation country':'installation_country', 'Packaging:':'packaging',
                           'Control panel Language:':'control_panel_language', 'User manual language:':'user_manual_language',
                           'Date:':'order_date', 'Transport method:':'transport_method'}
                for label,key in anchors.items():
                    label_words = label.split()
                    for word in words:
                        if word['text'] != label_words[0]:
                            continue
                        line = page.crop((word['x0'],word['top']-1,min(page.width,word['x0']+230),word['bottom']+2)).extract_text() or ''
                        if not line.lower().startswith(label.lower()):
                            continue
                        boxes = [r for r in page.rects + page.curves if r['width']>40 and 12<r['height']<35 and
                                 abs(r['x0']-word['x0'])<12 and 0<=r['top']-word['bottom']<12]
                        if boxes:
                            r=min(boxes,key=lambda r:r['top'])
                            value=page.crop((r['x0']+1,r['top']+1,r['x1']-1,r['bottom']-1)).extract_text() or ''
                            add(key,value.strip() or 'Unknown',1,evidence=f'Bounded entry below {label}')
                        break
            elif index in (1,2):
                # Labels anchor groups; only accept the expected number of boxes.
                groups = [('Steam feeding system','steam_feeding',['V','E','I','E/V','E/I']),
                          ('Technical area','technical_area',['Right','Left']),
                          ('Software setting','generator_purge',['Not included','Included']),
                          ('Prion Cycle','prion_cycle',['Not included','Included']),
                          ('Altitude of','altitude',['Below 2000 m','Above 2000 m']),
                          ('Network connection','network_connection',['Not needed','RJ45 with NAT']),
                          ('Position of the softened','softened_water',['From the top','From the bottom']),
                          ('Position of the RO','generator_water_position',['From the top','From the bottom']),
                          ('Position of the collection','blow_off_collection',['To the bottom','To the top'])]
                anchors=[]
                for prefix,key,choices in groups:
                    for word in words:
                        if word['text']!=prefix.split()[0]: continue
                        line=page.crop((word['x0'],word['top']-1,page.width-25,word['bottom']+2)).extract_text() or ''
                        if line.startswith(prefix):
                            anchors.append((word['top'],key,choices));break
                anchors.sort()
                for n,(top,key,choices) in enumerate(anchors):
                    end=anchors[n+1][0] if n+1<len(anchors) else 770
                    controls=sorted([(r,s) for r,s in states if top<r['top']<end],key=lambda pair:pair[0]['x0'])
                    selected=[j for j,(_,s) in enumerate(controls) if s=='Selected']
                    valid=len(controls)==len(choices) and len(selected)==1 and all(s!='Unknown' for _,s in controls)
                    add(key,choices[selected[0]] if valid else 'Unknown',index+1,
                        evidence=f'{len(controls)} boxes; states: '+', '.join(s for _,s in controls))
            else:
                code_words=[w for w in words if re.fullmatch(r'HV[DE]A\d{4}|99\w{6,}',w['text']) and w['x0']<110]
                for r,state in states:
                    if not 450<r['x0']<500: continue
                    preceding=[w for w in code_words if w['top']<=r['bottom']]
                    if not preceding: continue
                    code=max(preceding,key=lambda w:w['top'])
                    following=[w['top'] for w in code_words if w['top']>code['top']+2]
                    end=min(following) if following else min(780,r['bottom']+50)
                    if r['top']-code['top']>85 or end<r['top']: continue
                    description=page.crop((110,max(0,code['top']-1),475,end-1)).extract_text() or ''
                    key=next((k for k,_,pattern,_ in OPTIONS if re.search(pattern,description,re.I)), 'catalogue_'+code['text'])
                    if any(f['field']==key for f in fields): key+='_'+code['text']
                    add(key,state,index+1,[r['x0'],r['top'],r['x1'],r['bottom']],
                        code['text']+' '+description,label=description.split('\n')[0] or code['text'])
        heating = {f['evidence'].split()[0] for f in fields if f['value']=='Selected' and f['evidence'].startswith(('HVDA0111 ','HVDA0112 ','HVDA0113 ','HVDA0114 '))}
        steam=next((f['value'] for f in fields if f['field']=='steam_feeding'),'Unknown')
        expected={'HVDA0111':'E','HVDA0112':'I','HVDA0113':'E/V','HVDA0114':'E/I'}
        if heating and ({expected[c] for c in heating}!={steam}):
            warnings.append('CONFLICT: steam feeding selection differs from selected heating catalogue option. Resolve manually before technical use.')
    return fields,warnings
