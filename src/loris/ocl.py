"""Fixed-schema OCL extraction: AcroForm first, spatial text second, Markdown last."""
from __future__ import annotations
import json
import logging
import re
from pathlib import Path
import pandas as pd
from pypdf import PdfReader
import pdfplumber
from .io import clean, fingerprint, write_json, write_csv, md_table

# Field definitions are exported to data tables; no material/BOM selection lives here.
NAMED_FIELDS = {
    'Unit model': 'unit_model', 'Date': 'order_date', 'Quantity': 'quantity',
    'Packaging': 'packaging', 'Control panel language': 'control_panel_language',
    'User Manual language': 'user_manual_language', 'Destination country': 'destination_country',
    'Installation country': 'installation_country', 'Transport method': 'transport_method',
    'Steam feeding': 'steam_feeding', 'Group1': 'technical_area',
    'software setting': 'generator_purge', 'Group2': 'prion_cycle', 'Altitude': 'altitude',
    'elec conn': 'electrical_connection_position', 'elec supply': 'electrical_supply_position',
    'compressed air supply': 'compressed_air_position', 'steam supply': 'steam_supply_position',
    'blow off': 'blow_off', 'collection': 'blow_off_collection',
    'Softened': 'softened_water', 'Remoted steam generator type': 'remote_steam_generator',
    'Visual': 'visual_level', 'Eco 2': 'eco2', 'Jacket 316 L': 'jacket_316l',
    'Polishing': 'polishing', 'Remoted vacuum pump': 'remote_vacuum_pump',
    '316 Ti': 'vessel_316ti', 'Frame for vacuum pumps': 'vacuum_pump_frame',
    'Pressure reducer I and E': 'pressure_reducer', 'Barcode': 'barcode',
    'Connection to conveyors': 'conveyors', 'NCG sensor': 'ncg_sensor',
    'Validation': 'validation', 'IQ OQ FAT': 'iq_oq_fat',
}
RADIO_VALUES = [
    ('Steam feeding','/Standard','V'), ('Steam feeding','/Scelta1','E'),
    ('Steam feeding','/Scelta2','I'), ('Steam feeding','/Scelta3','M'),
    ('Steam feeding','/Scelta4','C'), ('Group1','/Right side','D'), ('Group1','/Scelta1','S'),
    ('software setting','/Scelta1','No'), ('software setting','/Scelta2','Yes'),
    ('Group2','/Scelta2','No'), ('Group2','/Scelta1','Yes'),
]

def primitive(v):
    if v is None:
        return ''
    if isinstance(v, (list, tuple)):
        return [primitive(x) for x in v]
    return str(v)

def template_format(text):
    normalized = re.sub(r'\s+', ' ', text).lower()
    if 'available options checklist' in normalized and ('steelco' in normalized):
        return 'new'
    if 'order check' in normalized or 'ordercheck' in normalized:
        return 'old'
    return 'unknown'

def extract_pdf_record(path, root, cache_dir, refresh=False):
    sha = fingerprint(path)
    target = cache_dir / (sha + '.json')
    if not refresh and target.exists():
        data = json.loads(target.read_text(encoding='utf-8'))
        data['file'] = path.relative_to(root).as_posix()
        return data
    data = dict(file=path.relative_to(root).as_posix(), sha256=sha, pages=0,
                fields={}, widgets=[], first_page_text='', format_method='pypdf', error='')
    try:
        reader = PdfReader(path, strict=False)
        data['pages'] = len(reader.pages)
        for name, field in (reader.get_fields() or {}).items():
            data['fields'][name] = {k: primitive(field.get(k)) for k in ('/V','/DV','/FT','/_States_','/Opt')}
        data['first_page_text'] = reader.pages[0].extract_text() or ''
        # Keep positional provenance of all controls for audit/re-mapping.
        for page_index, pg in enumerate(reader.pages):
            for ref in pg.get('/Annots', []):
                a = ref.get_object()
                if a.get('/Subtype') != '/Widget':
                    continue
                parent = a.get('/Parent')
                f = parent.get_object() if parent else a
                data['widgets'].append(dict(name=clean(f.get('/T',a.get('/T',''))),
                    page=page_index+1, state=clean(a.get('/AS')),
                    rect=[float(x) for x in a.get('/Rect', [])],
                    appearances=list(a.get('/AP',{}).get('/N',{}).keys())))
        if not data['first_page_text'].strip():
            with pdfplumber.open(path) as pdf:
                data['first_page_text'] = (pdf.pages[0].extract_text() or '') if pdf.pages else ''
                data['format_method'] = 'pdfplumber'
    except Exception as exc:
        data['error'] = f'{type(exc).__name__}: {exc}'
    if not data['first_page_text'].strip():
        md = root / 'Markdown' / (path.stem + '.md')
        if md.exists():
            data['first_page_text'] = md.read_text(encoding='utf-8').split('## Seite 2')[0]
            data['format_method'] = 'markdown_fallback'
    data['ocl_format'] = template_format(data['first_page_text'])
    write_json(target, data)
    return data

def scan_pdfs(root, processed, output, refresh=False):
    cache_dir = processed / 'pdf_cache'
    cache_dir.mkdir(exist_ok=True)
    handler = logging.FileHandler(output / 'pdf_parser_warnings.log', mode='w', encoding='utf-8')
    logger = logging.getLogger('pypdf')
    logger.handlers = [handler]
    logger.propagate = False
    records = []
    # Input OCL directory is authoritative; root PDFs are earlier duplicate copies.
    paths = sorted(p for p in (root / '00_INPUT Documents' / 'OCL').rglob('*.pdf')
                   if re.fullmatch(r'\d+_[^_]+_\d{8}\.pdf',p.name,re.I))
    for i, path in enumerate(paths,1):
        r = extract_pdf_record(path, root, cache_dir, refresh)
        r['odp'] = path.stem.rsplit('_',1)[1]
        records.append(r)
        if i % 25 == 0:
            print(f'OCL scan: {i}/{len(paths)}', flush=True)
    # Flattened documents may retain printed labels and overlay text but no form fields.
    options={}
    for record in records:
        if record['ocl_format']=='new':
            for name, info in record['fields'].items():
                options.setdefault(name.casefold(),set()).update(str(x) for x in info.get('/Opt',[]) if x)
    catalog=pd.DataFrame([dict(form_name=k,field=v) for k,v in NAMED_FIELDS.items()])
    for record in records:
        if record['ocl_format']=='new' and not get_named(record['fields'],'Unit model'):
            try:
                record['fixed_values']=fixed_text_fallback(root/record['file'],catalog,options)
            except Exception as exc:
                record['fixed_values']=[]
                record['fallback_error']=str(exc)
    write_json(processed / 'pdf_records.json', records)
    handler.close()
    logger.handlers = []
    logger.addHandler(logging.NullHandler())
    return records

def get_named(fields, name):
    for key, value in fields.items():
        if key.casefold() == name.casefold():
            return clean(value.get('/V'))
    return ''

def selected_model(record):
    return get_named(record['fields'], 'Unit model') or next((v for f,v,_ in record.get('fixed_values',[]) if f=='unit_model'),'')

def model_dimensions(value):
    m = re.fullmatch(r'\s*VS\s*(3|4|6|8|10|12)\s*/\s*([12])\s*', value, re.I)
    return (m[1],m[2]) if m else None

def radio_value(record, name, mappings):
    value = get_named(record['fields'], name)
    mapping = mappings.get((name,value))
    if mapping is None:
        return ''
    # Only apply the template-specific export-state meaning if the widget structure agrees.
    widgets = [w for w in record['widgets'] if w['name'] == name]
    if not any(value in w['appearances'] for w in widgets):
        return ''
    return mapping

def export_catalog(records, processed):
    new = [r for r in records if r['ocl_format']=='new']
    keys = sorted({k for r in new for k in r['fields'] if r['fields'][k]['/FT'] != '/Btn' or
                   any(w['name']==k and len(w['appearances'])<=8 for w in r['widgets'])})
    lower = {k.casefold():v for k,v in NAMED_FIELDS.items()}
    catalog = []
    for key in keys:
        if key in ('Button1','Print as PDF') or key.lower() in ('notes','discount','discount_2','customer name','document filled in by','delivery address','project reference & location','order number'):
            continue
        # Unmapped controls are retained explicitly as raw fields, not assigned guessed meanings.
        field = lower.get(key.casefold(), 'form_' + re.sub('[^a-z0-9]+','_',key.lower()).strip('_'))
        catalog.append(dict(form_name=key, field=field,
                            interpretation='named_template_field' if not field.startswith('form_') else 'raw_export_state_REVIEW'))
    frame = pd.DataFrame(catalog, columns=['form_name','field','interpretation'])
    write_csv(frame, processed / 'ocl_field_catalog.csv')
    radio = pd.DataFrame(RADIO_VALUES, columns=['form_name','export_state','value'])
    radio['evidence'] = '22001254_22-000500_22003761.pdf; page 2 widget positions and adjacent printed labels'
    write_csv(radio, processed / 'ocl_radio_values.csv')
    return frame, {(x.form_name,x.export_state):x.value for x in radio.itertuples()}

def fixed_text_fallback(path, catalog, options=None):
    # No general-purpose free-text interpretation: only explicit values next to fixed labels.
    results = []
    allowed = {r.form_name:r.field for r in catalog.itertuples() if r.field in
               ('unit_model','packaging','control_panel_language','user_manual_language','order_date')}
    options=options or {}
    with pdfplumber.open(path) as pdf:
        page = pdf.pages[0]
        text = page.extract_text(x_tolerance=2,y_tolerance=3) or ''
        for label, field in allowed.items():
            # A value must be written explicitly after a delimiter; blank underlines are not values.
            match = re.search(r'(?im)^\s*'+re.escape(label)+r'\s*[:_]\s*([^\n]+)',text)
            if match:
                value = match[1].strip(' _')
                if value and not any(other.casefold() in value.casefold() for other in allowed if other!=label):
                    if field!='unit_model' or re.fullmatch(r'VS\s*\d+\s*/\s*[12](?:\s+H)?(?:\s+G2)?',value,re.I):
                        results.append((field,value,'pdfplumber_fixed_label'))
            if any(f==field for f,_,_ in results):
                continue
            anchors=page.search(r'(?i)(?<![A-Za-z])'+re.escape(label)+r'(?![A-Za-z])',regex=True)
            if not anchors:
                continue
            anchor=anchors[0]
            # Locate the next fixed label on the same printed row, not a fixed cell coordinate.
            neighbors=[]
            for other in ('Quantity','Installation country','User manual language'):
                for candidate in page.search(r'(?i)(?<![A-Za-z])'+re.escape(other)+r'(?![A-Za-z])',regex=True):
                    if candidate['x0']>anchor['x1'] and abs(candidate['top']-anchor['top'])<12:
                        neighbors.append(candidate['x0'])
            box=(anchor['x1']+1,max(0,anchor['top']-8),min(neighbors)-3 if neighbors else page.width-25,
                 min(page.height,anchor['bottom']+8))
            if box[2]<=box[0]:
                continue
            value=page.crop(box).extract_text(x_tolerance=2,y_tolerance=3) or ''
            value=re.sub(r'[_:]+','',value)
            value=re.sub(r'\s+',' ',value).strip()
            if field=='unit_model':
                if re.fullmatch(r'VS\s*\d+\s*/\s*[12](?:\s+H)?(?:\s+G\s*2)?',value,re.I):
                    results.append((field,value,'pdfplumber_label_region'))
            elif value and value.casefold() in {x.casefold() for x in options.get(label.casefold(),[])}:
                results.append((field,value,'pdfplumber_label_region'))
    return results

def extract_ocl(records, root, orders, processed, output):
    catalog, mappings = export_catalog(records, processed)
    rows, problems = [], []
    for record in records:
        if record['ocl_format']!='new':
            continue
        if 'G2' in selected_model(record).upper():
            continue
        odp = record['odp']
        values = {}
        for definition in catalog.itertuples():
            raw = get_named(record['fields'],definition.form_name)
            if not raw:
                continue  # absent value is unknown, not an unchecked/false option
            value = radio_value(record,definition.form_name,mappings) or raw
            if value in ('/Sì','/Yes','/On'):
                value = 'Yes'
            elif value == '/Off':
                value = 'No'
            method = 'pypdf_form_radio_label' if (definition.form_name,raw) in mappings else 'pypdf_form'
            values[definition.field]=(value,method,definition.form_name,raw)
        for field,value,method in record.get('fixed_values',[]):
            if field not in values:
                values[field]=(value,method,'fixed_label_region',value)
        if not values.get('unit_model'):
            try:
                for field,value,method in fixed_text_fallback(root / record['file'],catalog):
                    if field not in values:
                        values[field]=(value,method,'fixed_label',value)
            except Exception as exc:
                problems.append(dict(odp=odp,file=record['file'],reason=f'pdfplumber: {exc}'))
        # Markdown is only a constrained fallback; no checkbox inference or text mining.
        if not values.get('unit_model'):
            md = root / 'Markdown' / (Path(record['file']).stem+'.md')
            if md.exists():
                text=md.read_text(encoding='utf-8')
                m=re.search(r'(?im)^Unit model\s*:\s*(VS\s*(?:3|4|6|8|10|12)\s*/\s*[12])\s*$',text)
                if m:
                    values['unit_model']=(m[1],'markdown_fixed_label','Unit model',m[1])
        if not values.get('unit_model'):
            problems.append(dict(odp=odp,file=record['file'],reason='new format but no reliably selected model extracted'))
        for field,(value,method,name,raw) in values.items():
            rows.append(dict(odp=odp,field=field,value=value,source_method=method,
                             source_file=record['file'],form_name=name,raw_value=raw))
    long=pd.DataFrame(rows,columns=['odp','field','value','source_method','source_file','form_name','raw_value'])
    write_csv(long,processed/'ocl_long.csv')
    duplicate=long.groupby(['odp','field']).value.nunique() if len(long) else pd.Series(dtype=int)
    if duplicate.gt(1).any():
        raise ValueError('Conflicting OCL values for the same OdP/field; explicit review needed.')
    wide=long.pivot_table(index='odp',columns='field',values='value',aggfunc='first').fillna('').reset_index() if len(long) else pd.DataFrame(columns=['odp'])
    new_odps=pd.DataFrame({'odp':sorted({r['odp'] for r in records if r['ocl_format']=='new' and 'G2' not in selected_model(r).upper()})})
    wide=new_odps.merge(wide,on='odp',how='left').fillna('')
    write_csv(wide,processed/'ocl_wide.csv')
    write_csv(pd.DataFrame(problems,columns=['odp','file','reason']),processed/'ocl_parse_issues.csv')
    quality=[]
    for field in sorted(set(catalog.field)):
        part=long[long.field.eq(field)]
        quality.append(dict(field=field,filled_orders=part.odp.nunique(),denominator=len(new_odps),
                            fill_rate=round(part.odp.nunique()/len(new_odps),4) if len(new_odps) else 0,
                            distinct_values=json.dumps(sorted(set(part.value)),ensure_ascii=False)))
    q=pd.DataFrame(quality)
    write_csv(q,processed/'ocl_field_quality.csv')
    excluded=pd.DataFrame([dict(odp=r['odp'],file=r['file'],format=r['ocl_format'],
        reason=r['error'] or ('unreadable/scanned: format not confirmed' if r['ocl_format']=='unknown' else 'not the required Available options checklist format'))
        for r in records if r['ocl_format']!='new'])
    write_csv(excluded,processed/'ocl_skipped.csv')
    lines=['# Phase 2 – OCL-Qualität','',f'{len(new_odps)} OdPs im geforderten neuen Format (ohne explizite G2-Auswahl); {len(long)} extrahierte Feldwerte. {len(excluded)} andere/unbekannte Formate protokolliert.','',
           'Priorität: AcroForm /V → pdfplumber mit festen Feldnamen und expliziten Trennzeichen → Markdown mit fester Unit-model-Zeile. Nicht markierte Optionen und gedruckte Standardtexte werden nicht als ausgewählte Optionen interpretiert. Fehlende /V-Werte bleiben unbekannt.','',
           'Feste Feldliste aus den AcroForm-Namen der bestätigten neuen Vorlagen: ocl_field_catalog.csv. Unbenannte Checkboxen bleiben rohe Exportwerte und benötigen fachliche Zuordnung. Die vier Kern-Radiogruppen wurden mit ihren Widgetpositionen und gedruckten Labels abgeglichen; andere Radiowerte bleiben raw.','',
           'Nur exakt „Available options checklist“ + „Steelco“ im Seitenkopf gilt als neu. Revisionsnummer oder Jahreszahl allein genügt nicht. „Order check list VS …“ wird entsprechend dem Auftrag nicht aufgenommen. Bei Scans ohne lesbaren Seitenkopf wird das Format als unknown protokolliert. Die Bildanzahl ist kein verlässliches Kriterium (Logos/zusammengesetzte Bilder).','',
           '## Füllraten und Werte','',md_table(q,len(q)),'','## Nicht vollständig parsbare neue OCLs','',md_table(pd.DataFrame(problems,columns=['odp','file','reason']),len(problems)), '',
           'Vollständige Ausschlussliste: data/processed/ocl_skipped.csv. Parserwarnungen: output/pdf_parser_warnings.log. Formular-Defaults können gespeicherte Standardwerte sein; keine Aussage, ob der Kunde sie aktiv bestätigt hat.']
    (output/'02_ocl_quality.md').write_text('\n'.join(lines),encoding='utf-8')
    return long,wide
