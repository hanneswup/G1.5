"""Decode model positions with the workbook's Decodifica as authority."""
import re
import pandas as pd
from openpyxl import load_workbook
from .io import clean, write_csv

def export_mapping(path, processed):
    w = load_workbook(path, read_only=True, data_only=True)
    rows = list(w['Decodifica'].values)
    records = []
    for row in rows:
        if len(row) < 12:
            continue
        index, description, _, meaning = map(clean, row[8:12])
        if index not in ('a', 'b', 'c', 'd', 'e'):
            continue
        if index == 'a':
            records.append(dict(field='model', code=clean(row[10]), meaning=meaning))
        elif index == 'b':
            for capacity in re.findall(r'-\s*(\d+)\s*STU', meaning):
                records.append(dict(field='capacity', code=capacity, meaning=f'{capacity} STU'))
        else:
            field = {'c': 'doors', 'd': 'steam', 'e': 'utility'}[index]
            for line in meaning.splitlines():
                m = re.match(r'\s*([A-Z]+)\s*=\s*(.*)', line)
                if m:
                    records.append(dict(field=field, code=m[1], meaning=m[2]))
    w.close()
    frame = pd.DataFrame(records).drop_duplicates(['field', 'code'])
    write_csv(frame, processed / 'machine_decode_mapping.csv')
    discrepancies = pd.DataFrame([
        dict(issue='STEAM_ALIASES', source='Legenda', value='EV / EI', authoritative='Decodifica M / C', action='Use M / C in AS400 codes; EV/EI are display labels.'),
        dict(issue='MISSING_DOOR_CODE', source='Legenda', value='second door row has no P', authoritative='Decodifica P = 2 doors', action='Use Decodifica.'),
        dict(issue='MISSING_UTILITY', source='Legenda', value='D incomplete; S absent', authoritative='Decodifica D=right, S=left', action='Use Decodifica.'),
        dict(issue='VARIABLE_CODE_WIDTH', source='master/history', value='VS030… versus VS04…, VS06…, VS08…', authoritative='literal source code', action='Parse numeric capacity segment; never pad or rewrite source machine codes for matching.')])
    write_csv(discrepancies, processed / 'decode_discrepancies.csv')
    return frame

def decode_machine(code, mapping):
    text = clean(code)
    match = re.fullmatch(r'([A-Z]{2})(\d{2,3})([A-Z])([A-Z])([A-Z])', text)
    if not match:
        raise ValueError(f'Invalid machine code syntax: {text!r}')
    model, raw_capacity, doors, steam, utility = match.groups()
    values = dict(model=model, capacity=str(int(raw_capacity) // 10) if len(raw_capacity) == 3 else str(int(raw_capacity)),
                  doors=doors, steam=steam, utility=utility)
    for field, value in values.items():
        if value not in set(mapping.loc[mapping.field.eq(field), 'code']):
            raise ValueError(f'Unsupported {field}={value} in {text}')
    return dict(machine_code=text, model=model, capacity_stu=values['capacity'],
                doors='1' if doors == 'N' else '2', steam=steam, utility=utility,
                capacity_segment=raw_capacity)

def split_revision(code):
    text = clean(code)
    if text.startswith('H') and len(text) > 1 and text[-1].isalpha():
        return text[:-1], text[-1]
    return text, ''
