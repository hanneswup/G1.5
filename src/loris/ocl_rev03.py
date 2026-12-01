"""Bounded text-checkmark reader for the supplied letter-size VS8 Rev.03 layout.

Extracts only model, steam supply and utility side. Options remain unresolved.
"""
import re
import pdfplumber
from .ocl_semantics import category


def read_rev03_features(path):
    with pdfplumber.open(path) as pdf:
        if len(pdf.pages) < 2:
            return None
        first, second = pdf.pages[:2]
        header = first.extract_text() or ''
        if not (re.search(r'Order\s+check\s+list\s+VS\s+8\b', header, re.I)
                and re.search(r'Rev\.\s*03\b', header) and 'STEELCO' in header.upper()
                and abs(first.width - 612) < 1 and abs(first.height - 792) < 1
                and abs(second.width - 612) < 1 and abs(second.height - 792) < 1):
            return None
        fields = []
        def boxes(page):
            result = []
            for r in page.rects:
                if 7 < r['width'] < 17 and 7 < r['height'] < 17:
                    if not any(abs(r['x0']-x['x0']) < 2 and abs(r['top']-x['top']) < 2 for x in result):
                        result.append(r)
            return result
        def marked(page, box):
            return any(c['text'] in ('\u2714', '\u2713') and
                       box['x0'] <= (c['x0']+c['x1'])/2 <= box['x1'] and
                       box['top'] <= (c['top']+c['bottom'])/2 <= box['bottom']
                       for c in page.chars)
        def add(key, value, page, controls):
            fields.append(dict(field=key, semantic_key=key, value=value, raw_value=value,
                form_name=key, label={'unit_model':'Unit model', 'steam_feeding':'Steam supply mode',
                                     'technical_area':'Utility room side'}[key], category=category(key),
                page=page, selection_state='Unknown' if value == 'Unknown' else 'Value provided',
                source_method='rev03_bounded_text_checkmark',
                evidence='Printed label and bounded checkmark; manual confirmation required.',
                widget_rects=[[b['x0'],b['top'],b['x1'],b['bottom']] for b in controls]))
        models = []
        model_boxes = []
        for b in boxes(first):
            row = first.crop((35,max(0,b['top']-3),b['x0'],min(first.height,b['bottom']+3))).extract_text() or ''
            match = re.search(r'VS\s*8\s*/\s*([12])\b', row)
            if match:
                model_boxes.append(b)
                if marked(first, b):
                    models.append('VS 8/' + match[1])
        add('unit_model', models[0] if len(model_boxes)==2 and len(models)==1 else 'Unknown', 1, model_boxes)
        words = second.extract_words()
        for prefix, end_prefix, key, choices in [
            ('Steam feeding system', 'Technical area', 'steam_feeding', ['V','E','I','E/V','E/I']),
            ('Technical area', 'Software setting', 'technical_area', ['Right','Left'])]:
            def anchor(text):
                hits = []
                for word in words:
                    if word['text'] != text.split()[0]:
                        continue
                    line = second.crop((word['x0'],word['top']-1,second.width-25,word['bottom']+2)).extract_text() or ''
                    if line.startswith(text):
                        hits.append(word['top'])
                return hits[0] if len(hits)==1 else None
            top, end = anchor(prefix), anchor(end_prefix)
            controls = sorted([b for b in boxes(second) if top is not None and end is not None and top < b['top'] < end], key=lambda b:b['x0'])
            selected = [i for i,b in enumerate(controls) if marked(second,b)]
            value = choices[selected[0]] if len(controls)==len(choices) and len(selected)==1 else 'Unknown'
            add(key, value, 2, controls)
        return fields, ['Flattened Rev.03 checklist: only model, steam supply and utility side are extracted from bounded text checkmarks. Confirm these values manually; options and other order requirements have not been extracted.']
