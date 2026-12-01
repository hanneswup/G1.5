"""Read printed option labels and widget states together, never checkbox IDs alone."""
import re
from collections import defaultdict

import pdfplumber
from pypdf import PdfReader

# Anchors describe printed labels, not revision-specific checkbox numbers.
OPTIONS = [
    ('visual_level', 'Visual water level indicator', r'^Visual water level', 'Product feature'),
    ('eco2', 'ECO 2 water saving system', r'^ECO 2', 'Product feature'),
    ('jacket_316l', 'Chamber jacket in AISI 316L', r'^Chamber jacket made', 'Product feature'),
    ('polishing', 'Chamber and doors polish finishing', r'^Chamber and doors polish', 'Product feature'),
    ('vessel_316ti', 'Chamber, jacket and doors in AISI 316Ti', r'^Chamber,? jacket and doors made', 'Product feature'),
    ('vacuum_pump_frame', 'Frame for two vacuum pumps', r'^Frame for stacking', 'Product feature'),
    ('pressure_reducer', 'Pressure reducer for indirect steam', r'^Pressure reducer for indirect', 'Product feature'),
    ('clean_steam_reducer', 'Pressure reducer for clean steam', r'^Pressure reducer for clean', 'Product feature'),
    ('ir_sensor', '4D IR sensor', r'^4D IR SENSOR', 'Product feature'),
    ('ir_sensor_setup', 'Set up for 4D IR sensor', r'^Set up for 4D IR SENSOR', 'Product feature'),
    ('ncg_sensor', 'NCG sensor', r'^NCG.*SENSOR', 'Product feature'),
    ('thermocouple_fitting', 'Thermocouple fitting', r'^Thermocouple fitting', 'Product feature'),
    ('steam_quality_pipework', 'Pipework for testing clean steam quality', r'^Pipework for testing clean steam', 'Product feature'),
    ('degassing', 'Degassing system for process water', r'^Degassing system', 'Product feature'),
    ('air_detector', 'Automatic air detector system', r'^Automatic air detector', 'Product feature'),
    ('unloading_hmi', '7-inch touch screen HMI on unloading side', r'^7.*touch screen HMI', 'Product feature'),
    ('autostart', 'Autostart function', r'^Autostart function option', 'Product feature'),
    ('acoustic_signal', 'Acoustic signal for end cycle and alarms', r'^Acoustic signal', 'Product feature'),
    ('ups', 'UPS - Uninterruptible power supply', r'^UPS', 'Product feature'),
    ('alarm_contacts', 'Potential free contacts for alarms', r'^Potential free contacts', 'Product feature'),
    ('technical_gauges', 'Technical area gauges and door warning buzzer', r'^Technical area.s gauges', 'Product feature'),
    ('independent_recorder', 'Independent temperature and pressure recorder', r'^Independent recorder', 'Product feature'),
    ('side_paneling', 'Right and left side paneling', r'^Right and left side paneling', 'Product feature'),
    ('back_paneling', 'Back paneling for single door version', r'^Back paneling', 'Product feature'),
    ('floor_anchoring', 'Floor anchoring brackets', r'^Floor anchoring', 'Product feature'),
    ('shipping_disassembly', 'Disassembly for shipment / on-site transport', r'^Disassembl', 'Product feature'),
    ('drip_tray', 'Stainless steel tray for water dripping', r'^Stainless steel base tray', 'Product feature'),
    ('consumables', 'Consumables start-up kit', r'^Consumables start.up kit', 'Order specification'),
    ('validation', 'Validation test', r'^Validation test', 'Product feature'),
    ('iq_oq_fat', 'IQ - OQ - FAT', r'^IQ.*OQ.*FAT', 'Product feature'),
]
RADIOS = {
    'Steam feeding': ('steam_feeding', 'Steam supply mode', ['V', 'E', 'I', 'E/V', 'E/I']),
    'Group1': ('technical_area', 'Technical area side', ['Right', 'Left']),
    'software setting': ('generator_purge', 'Automatic generator purge', ['Not included', 'Included']),
    'Group2': ('prion_cycle', 'Prion cycle', ['Not included', 'Included']),
    'Altitude': ('altitude', 'Installation altitude', ['Below 2000 m', 'Above 2000 m']),
    'elec conn': ('electrical_connection_position', 'Electrical connection', ['From the top', 'From the bottom']),
    'elec supply': ('electrical_supply_position', 'Electrical supply position', ['From the top', 'From the bottom']),
    'compressed air supply': ('compressed_air_position', 'Compressed air supply position', ['From the top', 'From the bottom']),
    'steam supply': ('steam_supply_position', 'Steam supply position', ['From the top', 'From the bottom']),
    'collection': ('blow_off_collection', 'Safety valve blow-off collection', ['To the bottom', 'To the top']),
    'blow off': ('blow_off', 'Water supply position', ['From the top', 'From the bottom']),
    'Softened': ('softened_water', 'Softened water supply position', ['From the top', 'From the bottom']),
}
LABELS = {key: label for key, label, _, _ in OPTIONS}
LABELS.update({values[0]: values[1] for values in RADIOS.values()})
ORDER_FIELDS = {'order_date', 'quantity', 'packaging', 'control_panel_language',
                'user_manual_language', 'destination_country', 'installation_country', 'transport_method'}


def category(field):
    if field in ORDER_FIELDS:
        return 'Order specification'
    if field == 'unit_model':
        return 'Base unit'
    if field in {v[0] for v in RADIOS.values()}:
        return 'Technical specification'
    if field in {'barcode', 'conveyors', 'remote_steam_generator', 'remote_vacuum_pump'}:
        return 'Product feature'
    if field == 'above 2000 meters asl':
        return 'Technical specification'
    return next((c for k, _, _, c in OPTIONS if k == field), 'Raw / administrative')


def widget_state(widget):
    state, raw = widget['state'], widget['raw_value']
    appearances = widget['appearances']
    if state and state != '/Off' and state in appearances:
        return 'Selected' if not raw or raw == state else 'Unknown'
    if state == '/Off' and '/Off' in appearances and raw in ('', '/Off'):
        return 'Not selected'
    return 'Unknown'


def semantic_fields(path):
    reader = PdfReader(path, strict=False)
    grouped = defaultdict(list)
    with pdfplumber.open(path) as pdf:
        if len(pdf.pages) != len(reader.pages):
            return [], []
        results, warnings = [], []
        for page_index, page in enumerate(reader.pages):
            printed = pdf.pages[page_index]
            for ref in page.get('/Annots', []):
                annotation = ref.get_object()
                if annotation.get('/Subtype') != '/Widget':
                    continue
                parent = annotation.get('/Parent')
                field = parent.get_object() if parent else annotation
                name = str(field.get('/T', annotation.get('/T', '')))
                field_type = field.get('/FT', annotation.get('/FT'))
                if field_type != '/Btn' and not (field_type == '/Tx' and re.search(r'check\s*box', name, re.I)):
                    continue
                flags = int(field.get('/Ff', 0))
                if flags & (1 << 16):  # push buttons are not configuration choices
                    continue
                rect = [float(v) for v in annotation.get('/Rect', [])]
                if len(rect) != 4:
                    continue
                top = float(page.mediabox.height) - rect[3]
                bottom = float(page.mediabox.height) - rect[1]
                appearances = annotation.get('/AP', {}).get('/N', {})
                widget = dict(name=name, state=str(annotation.get('/AS', '')),
                              raw_value=str(field.get('/V') or ''),
                              appearances=list(appearances.keys()) if hasattr(appearances, 'keys') else [],
                              page=page_index + 1, top=top, bottom=bottom, x=rect[0], rect=rect)
                grouped[name].append(widget)
                if name in RADIOS:
                    continue
                # Multi-line cells often centre the checkbox beside continuation
                # text. Read the entire bounded table row, not that continuation.
                centre = (top + bottom) / 2
                borders = sorted({edge['top'] for edge in printed.edges
                                  if edge.get('orientation') == 'h' and edge['x0'] < 200
                                  and edge['x1'] > rect[0] - 70})
                above = [y for y in borders if y < centre]
                below = [y for y in borders if y > centre]
                candidates = []
                if above and below and min(below) - max(above) < 110:
                    row_text = printed.crop((80, max(above) + .5, rect[0] - 2, min(below) - .5)).extract_text() or ''
                    row_text = re.sub(r'\s+', ' ', row_text).strip()
                    for key, label, pattern, group in OPTIONS:
                        if re.search(pattern, row_text, re.I):
                            candidates.append((max(above), key, label, row_text, group))
                            break
                if not candidates or rect[0] < printed.width * .65:
                    continue
                # Prefer the first line inside the widget row; avoid adjacent-row text.
                anchor = min(candidates, key=lambda a: abs(a[0] - (top + 3)))
                _, key, label, text, group = anchor
                status = widget_state(widget)
                # Repeated names/rows are retained as separate controls, never silently merged.
                identity = key
                if any(r['field'] == identity for r in results):
                    identity = f'{key}_page{page_index+1}_{round(top)}'
                results.append(dict(field=identity, semantic_key=key, label=label,
                                    category=group, value=status, selection_state=status,
                                    raw_value=widget['raw_value'], form_name=name,
                                    source_method='printed_label_and_widget_state', page=page_index+1,
                                    evidence=text, widget_rect=rect))
        for name, definition in RADIOS.items():
            widgets = grouped.get(name, [])
            if not widgets:
                continue
            key, label, choices = definition
            widgets.sort(key=lambda w: (w['page'], w['x'], w['top']))
            selected = [i for i, w in enumerate(widgets) if widget_state(w) == 'Selected']
            evidence = []
            for widget in widgets:
                pg = pdf.pages[widget['page'] - 1]
                box = (min(widget['x'] + 19, pg.width - 1), max(0, widget['top'] - 3),
                       min(pg.width, widget['x'] + (80 if len(choices) == 5 else 245)),
                       min(pg.height, widget['bottom'] + 3))
                evidence.append(pg.crop(box).extract_text() or '')
            # Only decode a familiar printed layout with the expected alternatives.
            joined = ' '.join(evidence).lower()
            layout_ok = len(widgets) == len(choices) and (
                ('e/v' in joined and 'e/i' in joined) if name == 'Steam feeding' else
                ('right' in joined and 'left' in joined) if name == 'Group1' else
                ('not included' in joined and 'included' in joined) if name in ('software setting', 'Group2') else
                ('below' in joined and 'above' in joined) if name == 'Altitude' else
                ('top' in joined and 'bottom' in joined))
            if layout_ok:
                if name == 'Steam feeding':
                    layout_ok = all(re.search(r'(?m)(?:^|\s)' + re.escape(choice) + r'(?:\s|$)', text)
                                    for choice, text in zip(choices, evidence))
                else:
                    expected_words = (['right', 'left'] if name == 'Group1' else
                                      ['not included', 'included'] if name in ('software setting', 'Group2') else
                                      ['below', 'above'] if name == 'Altitude' else
                                      ['bottom', 'top'] if name == 'collection' else ['top', 'bottom'])
                    layout_ok = all(word in text.lower() for word, text in zip(expected_words, evidence))
            # Parent export state must agree with the selected appearance state.
            value = choices[selected[0]] if layout_ok and len(selected) == 1 else 'Unknown'
            if value == 'Unknown':
                warnings.append(f'{label}: no unique, verified selected alternative; review the PDF.')
            results.append(dict(field=key, semantic_key=key, label=label, category='Technical specification',
                                value=value, selection_state='Unknown' if value == 'Unknown' else 'Selected',
                                raw_value=widgets[0]['raw_value'], form_name=name,
                                source_method='printed_alternatives_and_widget_state', page=widgets[0]['page'],
                                evidence=' | '.join(evidence), widget_rect=[]))
    return results, warnings
