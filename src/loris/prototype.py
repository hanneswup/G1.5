"""Reviewable standard BOM draft and historical evidence, without inferred option rules."""
from io import BytesIO
import hashlib
import re

import pandas as pd
from openpyxl import load_workbook

from .commercial import commercial_assessment, effective_fields


def load_standard(path):
    workbook = load_workbook(path, read_only=True, data_only=True)
    records, stack = [], {}
    try:
        sheet = workbook.worksheets[0]
        if list(next(sheet.values)) != ['Level', 'Father', 'Sequence', 'Son', 'Son description', 'Quantity', 'U.M.']:
            raise ValueError('Unsupported standard BOM columns.')
        for row_number, row in enumerate(sheet.iter_rows(min_row=2, values_only=True), 2):
            level, father, sequence, code, description, qty, uom = row
            if code is None:
                continue
            match = re.fullmatch(r'[ .]*(\d+)\s*', str(level))
            if not match:
                raise ValueError(f'Invalid level at source row {row_number}.')
            depth = int(match[1])
            parent = stack.get(depth - 1)
            parent_issue = bool(depth and (parent is None or parent['code'] != str(father).strip()))
            if not depth and records:
                raise ValueError('Only one root is supported.')
            quantity_issue = bool(depth and (qty is None or not isinstance(qty, (int, float)) or qty < 0))
            record = dict(source_row=row_number, occurrence_id=f'standard/{row_number}',
                          parent_occurrence_id=parent['occurrence_id'] if parent else '',
                          level=depth, father=str(father or '').strip(), sequence=str(sequence or '').strip(),
                          code=str(code).strip(), description=str(description or '').strip(),
                          qty=qty, uom=str(uom or '').strip(),
                          hierarchy_status='parent_mismatch' if parent_issue else 'consistent',
                          quantity_status='review_required' if quantity_issue else 'consistent',
                          status='supplied_standard')
            records.append(record)
            stack = {key: value for key, value in stack.items() if key < depth}
            stack[depth] = record
        if not records or records[0]['level'] != 0:
            raise ValueError('Standard BOM root is missing.')
    finally:
        workbook.close()
    return pd.DataFrame(records)


def build_draft(standard, record, history=None, master=None, order=''):
    """Keep source occurrences; historical differences are evidence, never additions."""
    assessment = commercial_assessment(record)
    fields = {f['field']: str(f['value']).strip() for f in effective_fields(record)}
    machine = standard.iloc[0]['code']
    # The supplied example is specific to capacity, doors, heating and technical side.
    if machine != 'VS08PED':
        raise ValueError('This prototype supports the supplied VS08PED standard only.')
    expected = {'unit_model': 'VS 8/2', 'steam_feeding': 'E', 'technical_area': 'Right'}
    compatibility = []
    for key, wanted in expected.items():
        actual = assessment['model'] if key == 'unit_model' else fields.get(key, '')
        compatible = actual.replace(' ', '').casefold() == wanted.replace(' ', '').casefold()
        compatibility.append(dict(field=key, expected=wanted, actual=actual,
                                  status='match' if compatible else 'review_required'))
    evidence = []
    if history is not None and order:
        selected = history[history.odp.astype(str).eq(str(order))]
        if selected.empty or set(selected.machine_code) != {machine}:
            raise ValueError('Historical order must have the exact standard machine code.')
        standard_codes = set(standard.code)
        history_codes = set(selected.code)
        counts = master[master.machine_code.eq(machine)].code.value_counts() if master is not None else pd.Series(dtype=int)
        for code in sorted(standard_codes | history_codes):
            count = int(counts.get(code, 0))
            evidence.append(dict(code=code, in_standard=code in standard_codes,
                                 in_history=code in history_codes,
                                 comparison='both' if code in standard_codes & history_codes else
                                 'historical_only_candidate' if code in history_codes else 'standard_only',
                                 master_occurrences=count,
                                 assignment='ambiguous' if count > 1 else 'unique_code_match' if count else 'no_master_match'))
    summary = dict(status='ENGINEERING_REVIEW_REQUIRED', machine_code=machine, order=str(order),
                   checklist=record.get('filename', ''), standard_occurrences=len(standard),
                   compatibility='match' if all(r['status'] == 'match' for r in compatibility) else 'review_required',
                   scope='Supplied standard BOM draft. Option changes and historical quantities are not applied.')
    return dict(summary=pd.DataFrame([summary]), draft=standard.copy(),
                source_issues=standard[standard.hierarchy_status.ne('consistent') |
                                       standard.quantity_status.ne('consistent')].copy(),
                compatibility=pd.DataFrame(compatibility),
                selections=pd.DataFrame(effective_fields(record)),
                commercial=pd.DataFrame(assessment['suggestions']),
                open_mappings=pd.DataFrame(assessment['bom_gaps']),
                historical_evidence=pd.DataFrame(evidence))


def export_draft(tables, source_path):
    result = BytesIO()
    with pd.ExcelWriter(result, engine='openpyxl') as writer:
        for name, frame in tables.items():
            frame.to_excel(writer, sheet_name=name[:31], index=False)
        pd.DataFrame([dict(file=source_path.name if source_path else "Per-table evidence; no standard BOM used",
                           sha256=hashlib.sha256(source_path.read_bytes()).hexdigest() if source_path else "",
                           quantity_basis='Local quantity per parent; do not sum across levels.')]).to_excel(
                               writer, sheet_name='source', index=False)
        for sheet in writer.book:
            sheet.freeze_panes = 'A2'
            sheet.auto_filter.ref = sheet.dimensions
            for row in sheet:
                for cell in row:
                    if isinstance(cell.value, str):
                        cell.data_type = 's'
    return result.getvalue()
