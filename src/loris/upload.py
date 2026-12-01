"""Local OCL upload review using the pipeline's PDF extraction rules."""
from pathlib import Path
from uuid import uuid4
import re

import pandas as pd

from .io import write_json
from .ocl import (NAMED_FIELDS, RADIO_VALUES, extract_pdf_record,
                  fixed_text_fallback, radio_value, selected_model)
from .ocl_semantics import semantic_fields, category, LABELS

MAX_UPLOAD_BYTES = 25 * 1024 * 1024
EXTRACTION_VERSION = 5


def review_upload(content: bytes, filename: str, storage: Path) -> dict:
    filename = filename.replace('\\', '/').rsplit('/', 1)[-1]
    if not filename.lower().endswith('.pdf') or not content.startswith(b'%PDF-'):
        raise ValueError('Please select a valid PDF file.')
    if len(content) > MAX_UPLOAD_BYTES:
        raise ValueError('The PDF must not exceed 25 MB.')
    folder = storage / uuid4().hex
    folder.mkdir(parents=True)
    path = folder / 'source.pdf'
    path.write_bytes(content)
    record = extract_pdf_record(path, folder, folder)
    if record['error']:
        raise ValueError('The PDF could not be read. Please use an unencrypted, valid PDF.')
    warnings = []
    fields = []
    mappings = {(name, state): value for name, state, value in RADIO_VALUES}
    known = {name.casefold(): field for name, field in NAMED_FIELDS.items()}
    accepted = record['ocl_format'] == 'new'
    flat = None
    flat_format = 'flat_rev04'
    if not record['fields'] and record['ocl_format'] == 'old':
        from .ocl_flat import read_flat_checklist
        flat = read_flat_checklist(path)
        if flat is None:
            from .ocl_rev03 import read_rev03_features
            flat = read_rev03_features(path)
            flat_format = 'flat_rev03'
        if flat is not None:
            fields, flat_warnings = flat
            warnings.extend(flat_warnings)
    for name, info in record['fields'].items():
        raw = info.get('/V', '')
        if not raw or info.get('/FT') == '/Sig':
            continue
        decoded = radio_value(record, name, mappings) if accepted else ''
        fields.append(dict(field=known.get(name.casefold(), name) if accepted else name,
                           value=decoded or raw, raw_value=raw, form_name=name,
                           source_method='pypdf_form_radio_label' if decoded else 'pypdf_form_raw'))
    if accepted and not selected_model(record):
        catalog = pd.DataFrame([dict(form_name=k, field=v) for k, v in NAMED_FIELDS.items()])
        try:
            fixed = fixed_text_fallback(path, catalog)
            existing = {item['field'] for item in fields}
            for field, value, method in fixed:
                if field not in existing:
                    fields.append(dict(field=field, value=value, raw_value=value,
                                       form_name=field, source_method=method))
        except Exception:
            warnings.append('Additional text extraction could not be completed.')
    if not accepted and flat is None:
        warnings.append('This template is not approved for automatic G1.5 interpretation. Form values are shown as raw values only.')
    if accepted:
        try:
            semantic, semantic_warnings = semantic_fields(path)
            replaced = {item['form_name'] for item in semantic}
            fields = [item for item in fields if item['form_name'] not in replaced] + semantic
            warnings.extend(semantic_warnings)
        except Exception:
            warnings.append('Printed labels and checkbox states could not be verified. Raw values require manual review.')
    for item in fields:
        item.setdefault('semantic_key', item['field'])
        item.setdefault('label', LABELS.get(item['field'], item['field'].replace('_', ' ').title()))
        item.setdefault('category', category(item['field']))
        item.setdefault('selection_state', 'Unknown' if str(item['value']).startswith('/') else 'Value provided')
        item.setdefault('page', next((w['page'] for w in record['widgets'] if w['name'] == item['form_name']), None))
        item.setdefault('evidence', '')
    if not fields:
        warnings.append('No form values or reliable field values were detected. Scans require manual review; OCR is not available yet.')
    model = next((item['value'] for item in fields if item['field'] == 'unit_model'), '')
    if model and re.search(r'G\s*2', str(model), re.I):
        warnings.append('G2 model detected: no automatic G1.5 assignment.')
    result = dict(id=folder.name, filename=filename, sha256=record['sha256'],
                  pages=record['pages'], ocl_format=flat_format if flat is not None else record['ocl_format'],
                  model=model, fields=fields, warnings=warnings,
                  first_page_text=record['first_page_text'],
                  status='review_required')
    result['extraction_version'] = EXTRACTION_VERSION
    from .ocl_templates import match_template
    template = match_template(record['first_page_text'])
    result['template_reference'] = ({key: template[key] for key in ('filename','sha256','support')}
                                    if template else None)
    result['raw_form_fields'] = record['fields']
    standard = re.search(r'Standard configuration\s*:\s*(.*?)(?=Unit model|Destination country|STEELCO S\.p\.A|\Z)',
                         record['first_page_text'], re.I | re.S)
    result['source_standard_configuration'] = standard[1].strip() if accepted and standard else ''
    from .commercial import commercial_assessment
    result['commercial_assessment'] = commercial_assessment(result)
    write_json(folder / 'review.json', result)
    return result
