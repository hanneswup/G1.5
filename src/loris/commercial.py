"""Source-backed commercial suggestions, with explicit version and BOM gaps."""
import csv
from functools import lru_cache
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[2]
REFERENCE = ROOT / 'data' / 'processed' / 'commercial_references'
CATALOG_REVISION = '2026 / Rev.25'

# Match catalogue descriptions to semantic fields. No matching by price or checkbox ID.
PATTERNS = {
    'visual_level': r'^Visual water level', 'eco2': r'^ECO 2',
    'jacket_316l': r'^Chamber jacket', 'polishing': r'^Chamber and doors polish',
    'vessel_316ti': r'316Ti', 'vacuum_pump_frame': r'^Frame for stacking',
    'pressure_reducer': r'^Pressure reducer for indirect',
    'clean_steam_reducer': r'^Pressure reducer for clean',
    'ir_sensor': r'^4D IR SENSOR', 'ir_sensor_setup': r'^Set up for 4D IR SENSOR',
    'ncg_sensor': r'^NCG', 'thermocouple_fitting': r'^Thermocouple fitting',
    'steam_quality_pipework': r'^Pipework for testing clean steam',
    'degassing': r'^Degassing system', 'air_detector': r'^Automatic air detector',
    'unloading_hmi': r'^7.*touch screen HMI', 'autostart': r'^Autostart function',
    'acoustic_signal': r'^Acoustic signal', 'ups': r'^UPS',
    'alarm_contacts': r'^Potential free contacts', 'barcode': r'^Barcode handscanner',
    'technical_gauges': r'^Technical area.s gauges', 'independent_recorder': r'^Independent recorder',
    'side_paneling': r'^Right and left side paneling', 'back_paneling': r'^Back paneling',
    'floor_anchoring': r'^Floor anchoring', 'drip_tray': r'(?:Tray for water dripping|Stainless steel base tray)',
    'conveyors': r'^Set up for controlling a (?:loading|conveyor)',
}


def normalize_model(value):
    text = str(value).upper().strip()
    if re.search(r'G\s*2', text):
        return ''
    match = re.fullmatch(r'VS\s*(\d+)\s*(H)?\s*/\s*([12])\s*(H)?', text)
    return f'VS {match[1]}{" H" if match[2] or match[4] else ""}/{match[3]}' if match else ''


def models_in(text):
    return {normalize_model(m[0]) for m in re.finditer(r'VS\s*\d+\s*H?\s*/\s*[12](?:\s*H)?', text, re.I)} - {''}


def family_of(model):
    return model.rsplit('/', 1)[0] if model else ''


@lru_cache(maxsize=1)
def reference_bundle():
    if not (REFERENCE / 'sales_options_source.csv').exists() or not (REFERENCE / 'pricelist_text.txt').exists():
        return dict(sales=[], prices=[], standards=[], issues=['Commercial reference files are missing.'])
    with (REFERENCE / 'sales_options_source.csv').open(encoding='utf-8-sig', newline='') as stream:
        sales = list(csv.DictReader(stream))
    text = (REFERENCE / 'pricelist_text.txt').read_text(encoding='utf-8')
    prices, standards = [], []
    for match in re.finditer(r'PDF PAGE (\d+)\n(.*?)(?=\n\nPDF PAGE |\Z)', text, re.S):
        page, body = int(match[1]), match[2]
        family_match = re.search(r'\b(VS\s+\d+(?:\s+H)?)\s+Rev\.', body)
        if not family_match:
            continue
        family = re.sub(r'\s+', ' ', family_match[1])
        for line in body.splitlines():
            code_match = re.search(r'\b(HV[DE]A\d{4})\b', line)
            if not code_match:
                continue
            prefix, suffix = line[:code_match.start()].strip(), line[code_match.end():].strip()
            description = prefix if prefix.startswith('VS ') else suffix
            description = re.sub(r'\s+[\d.]+,\d{2}\s*€.*$', '', description).strip()
            prices.append(dict(commercial_code=code_match[1], description=description,
                               family=family, page=page, source_file='Pricelist VS 1.5.pdf',
                               catalogue_revision=CATALOG_REVISION))
        block = re.search(r'\bStandard:\s*(.*?)(?=BUILT TO ORDER OPTIONS|\Z)', body, re.S)
        if block:
            standards.append(dict(family=family, page=page, text=block[1].strip(),
                                  source_file='Pricelist VS 1.5.pdf', catalogue_revision=CATALOG_REVISION))
    issues = []
    for sale in sales:
        scope = models_in(sale['include_when'])
        pages = [p for p in prices if p['commercial_code'] == sale['commercial_code']]
        families = {p['family'] for p in pages}
        if scope and families and not {family_of(m) for m in scope}.issubset(families):
            issues.append(dict(commercial_code=sale['commercial_code'], issue='Model applicability differs between sources',
                               workbook_scope=sale['include_when'], pricelist_scope=', '.join(sorted(families)),
                               workbook_row=sale['source_row'], workbook_sheet=sale['source_sheet'],
                               pdf_pages=', '.join(str(p['page']) for p in pages)))
    return dict(sales=sales, prices=prices, standards=standards, issues=issues)


def effective_fields(record):
    overrides = {r['field']: r for r in record.get('manual_review', []) if r['confirmed']}
    result = []
    for field in record['fields']:
        row = dict(field)
        override = overrides.get(field['field'])
        row.update(value=override['value'] if override else field['value'],
                   review_basis='Manually confirmed' if override else 'Extracted; not confirmed')
        result.append(row)
    # Confirmed entries supplied for previously missing fields are usable too.
    present = {f['field'] for f in result}
    for key, row in overrides.items():
        if key not in present:
            result.append(dict(field=key, semantic_key=key, value=row['value'],
                               label=key.replace('_', ' ').title(), review_basis='Manually confirmed'))
    return result


def commercial_assessment(record, bundle=None):
    bundle = bundle if bundle is not None else reference_bundle()
    fields = effective_fields(record)
    values = {f['field']: f['value'] for f in fields}
    model = normalize_model(values.get('unit_model', record.get('model', '')))
    family = family_of(model)
    suggestions, gaps = [], []
    conflicts = {r['commercial_code']: r for r in bundle['issues'] if isinstance(r, dict)}
    for field in fields:
        key = field.get('semantic_key', field['field'])
        value = str(field['value']).strip()
        is_base = key == 'unit_model'
        is_heating = key == 'steam_feeding'
        if not (is_base or is_heating or key in PATTERNS):
            if field.get('category') == 'Technical specification':
                gaps.append(dict(field=field['field'], detail=f'Technical selection "{value}" retained; no individual commercial code or engineering BOM rule supplied.'))
            elif field.get('category') == 'Product feature' and value not in ('Not selected', 'No'):
                gaps.append(dict(field=field['field'], detail='Selected or unknown feature has no verified commercial mapping. Review its source description.'))
            continue
        if value == 'Not selected':
            continue
        pattern = PATTERNS.get(key)
        if not is_base and not is_heating and value not in ('Selected', 'Yes', 'Included'):
            if key not in ('barcode', 'conveyors') or value in ('', 'None', 'Unknown', 'No'):
                if value not in ('None', 'No'):
                    gaps.append(dict(field=field['field'], detail='No confirmed selected state; no commercial code derived.'))
                continue
        if not model:
            gaps.append(dict(field=field['field'], detail='Model missing, unsupported or G2; no G1.5 commercial mapping.'))
            continue
        if is_heating and value == 'V':
            gaps.append(dict(field=field['field'], detail='V is described as the base clean-steam configuration; no separate option code inferred.'))
            continue
        if is_heating and value not in ('E', 'I', 'E/V', 'E/I'):
            gaps.append(dict(field=field['field'], detail='Steam supply alternative is unknown.'))
            continue
        candidates = []
        for sale in bundle['sales']:
            if not sale['commercial_code'].startswith(('HVDA', 'HVEA')):
                continue
            catalogue = [p for p in bundle['prices'] if p['commercial_code'] == sale['commercial_code']]
            in_sheet = model in models_in(sale['include_when'])
            in_pdf = any(p['family'] == family for p in catalogue)
            if is_base:
                matches = normalize_model(sale['description']) == model
            elif is_heating:
                matches = sale['description'].strip().casefold() == f'Steam supply mode {value}'.casefold() and (in_sheet or in_pdf)
            else:
                matches = bool(re.search(pattern, sale['description'], re.I)) and (in_sheet or in_pdf)
            if matches:
                candidates.append((sale, catalogue, in_sheet, in_pdf))
        if not candidates:
            gaps.append(dict(field=field['field'], detail='No matching model-specific commercial reference found.'))
        for sale, catalogue, in_sheet, in_pdf in candidates:
            code = sale['commercial_code']
            conflict = code in conflicts or not in_pdf or (not is_base and not in_sheet)
            suggestions.append(dict(field=field['field'], selected_value=value,
                                    description=sale['description'], commercial_code=code,
                                    sap_sales_material=sale['sap_material_or_value'], model=model,
                                    reference_status='SOURCE CONFLICT' if conflict else 'REFERENCE MATCH - NOT APPROVED',
                                    review_basis=field['review_basis'], catalogue_revision=CATALOG_REVISION,
                                    workbook_scope=sale['include_when'],
                                    workbook_evidence=f"{sale['source_file']} / {sale['source_sheet']} / row {sale['source_row']}",
                                    pdf_evidence='; '.join(f"{p['source_file']} / page {p['page']} / {p['family']}" for p in catalogue),
                                    include_when=sale['include_when'], exclude_when=sale['exclude_when'], notes=sale['notes']))
    # Explicit exclusions from the workbook are checked as references, not silently enforced.
    selected_codes = {r['commercial_code'] for r in suggestions}
    for row in suggestions:
        excluded = set(re.findall(r'\bHV[DE]A\d{4}\b', row['exclude_when'])) - {row['commercial_code']}
        overlap = excluded & selected_codes
        if overlap:
            row['reference_status'] = 'SELECTION CONFLICT'
            gaps.append(dict(field=row['field'], detail='Catalogue exclusion conflicts with: ' + ', '.join(sorted(overlap))))
    standards = [s for s in bundle['standards'] if s['family'] == family]
    source_standard = record.get('source_standard_configuration', '')
    dates = [str(values.get('order_date', ''))]
    years = re.findall(r'\b20\d{2}\b', ' '.join(dates))
    version_warning = ('The reference catalogue is valid 16 February–31 December 2026. '
                       'Matches are reference suggestions, not a verified historical configuration.')
    if years and any(y != '2026' for y in years):
        version_warning += f' The uploaded document is dated {values.get("order_date")}; catalogue applicability requires review.'
    bom = [dict(commercial_code=r['commercial_code'], description=r['description'],
                sap_sales_material=r['sap_sales_material'], technical_component='', quantity='',
                status='UNRESOLVED - engineering BOM relationship missing') for r in suggestions]
    return dict(model=model, suggestions=suggestions, gaps=gaps,
                door_configuration=('Single door' if model.endswith('/1') else 'Double door') if model else 'Unknown',
                capacity_stu=re.search(r'\d+', model)[0] if model else '',
                source_standard_configuration=source_standard,
                catalogue_standard_configuration=standards, source_conflicts=bundle['issues'],
                version_warning=version_warning, bom_gaps=bom,
                bom_status='NOT READY - technical mapping and quantities not approved')
