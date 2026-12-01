"""Import paired order OCL/BOM deliveries without assigning approval or guessed levels."""
from pathlib import Path
import hashlib
import json
import math
import re

import pandas as pd
from openpyxl import load_workbook

from .historical_learning import known
from .upload import review_upload, EXTRACTION_VERSION
from .ocl import NAMED_FIELDS
from .ocl_semantics import LABELS


def read_order_bom(path):
    workbook = load_workbook(path, read_only=True, data_only=True)
    try:
        sheet = workbook['DB']
        meta = next(sheet.values)
        if str(meta[2]).strip() != 'OdP' or str(meta[4]).strip() != 'Codice Articolo':
            raise ValueError('Unsupported order BOM metadata')
        odp, machine, variant = str(meta[3]).strip(), str(meta[5]).strip(), str(meta[7]).strip()
        header = next(sheet.iter_rows(min_row=3, max_row=3, values_only=True))
        if tuple(header[:4]) != ('Livello', 'Codice articolo', 'Descrizione', 'U.M.'):
            raise ValueError('Unsupported order BOM columns')
        rows, stack = [], {}
        for number, cells in enumerate(sheet.iter_rows(min_row=4, max_col=6, values_only=True), 4):
            level, code, description, unit, qty, part_type = cells
            if not code:
                continue
            match = re.fullmatch(r'\.*(\d+)', str(level or '').strip())
            depth = int(match[1]) if match else None
            parent = stack.get(depth - 1, '') if depth is not None and depth > 1 else ''
            hierarchy_status = ('missing_level' if depth is None else
                                'top_level_parent_not_declared' if depth == 1 else
                                'consistent' if parent else 'missing_parent')
            quantity_status = 'consistent'
            try:
                if not math.isfinite(float(qty)) or float(qty) <= 0:
                    quantity_status = 'non_positive_or_invalid'
            except (ValueError, TypeError):
                quantity_status = 'non_positive_or_invalid'
            oid = f'{odp}/row/{number}'
            rows.append(dict(odp=odp, machine_code=machine, execution_variant=variant,
                occurrence_id=oid, parent_occurrence_id=parent, source_row=number,
                source_level=str(level or ''), level=depth, code=str(code).strip(),
                description=str(description or ''), uom=str(unit or ''), qty=qty,
                part_type=str(part_type or ''), hierarchy_status=hierarchy_status,
                quantity_status=quantity_status, source_file=str(path),
                quantity_basis='local_per_parent_unconfirmed', approval='UNCONFIRMED'))
            if depth is None:
                # An unknown level must not silently provide a parent for later rows.
                stack = {}
            else:
                stack = {k: v for k, v in stack.items() if k < depth}
                stack[depth] = oid
        return odp, machine, variant, pd.DataFrame(rows)
    finally:
        workbook.close()


def import_packages(root):
    root = Path(root)
    target = root / 'data/processed/input_ocl'
    target.mkdir(parents=True, exist_ok=True)
    orders, ocl, occurrences, issues, inventory = [], [], [], [], []
    for folder in sorted((root / 'Input OCL').iterdir()):
        if not folder.is_dir():
            continue
        pdfs, boms = sorted(folder.glob('*.pdf')), sorted(folder.glob('*.xlsx'))
        if len(pdfs) != 1 or len(boms) != 1:
            issues.append(dict(package=folder.name, reason='Exactly one PDF and one XLSX required'))
            continue
        pdf, bom = pdfs[0], boms[0]
        print('Importing ' + folder.name, flush=True)
        try:
            odp, machine, variant, positions = read_order_bom(bom)
            if not re.fullmatch(r'[^_]+_' + re.escape(odp) + '_' + re.escape(machine + '-' + variant), folder.name):
                raise ValueError('Folder and workbook order/model/variant disagree')
            if not pdf.stem.endswith('_' + odp):
                raise ValueError('PDF filename and workbook order disagree')
            digest = hashlib.sha256(pdf.read_bytes()).hexdigest()
            cached = target / f'ocl_{digest}_v{EXTRACTION_VERSION}.json'
            if cached.exists():
                record = json.loads(cached.read_text(encoding='utf-8'))
            else:
                record = review_upload(pdf.read_bytes(), pdf.name, target / 'reviews')
                cached.write_text(json.dumps(record, ensure_ascii=False, indent=2), encoding='utf-8')
            fields = {}
            conflicts = set()
            for field in record['fields']:
                key, value = field['field'], str(field['value']).strip()
                if key not in set(NAMED_FIELDS.values()) | set(LABELS):
                    continue  # Generic Text1/Dropdown7 controls have no confirmed semantic meaning.
                value = {'Selected': 'Yes', 'Not selected': 'No'}.get(value, value)
                if key in fields and fields[key] != value:
                    conflicts.add(key)
                fields[key] = value
            for key in conflicts:
                fields[key] = 'Unknown'
            model_readable = known(fields.get('unit_model', ''))
            usable = not bool(re.search(r'G\s*2', fields.get('unit_model', ''), re.I))
            if conflicts:
                issues.append(dict(package=folder.name, reason='Conflicting OCL fields: ' + ';'.join(sorted(conflicts))))
            for warning in record['warnings']:
                issues.append(dict(package=folder.name, reason=warning))
            if not model_readable:
                issues.append(dict(package=folder.name, reason='No reliably extracted selected OCL model; retained for manual review'))
            positions['source_file'] = bom.relative_to(root).as_posix()
            occurrences.append(positions)
            orders.append(dict(odp=odp, machine_code=machine, usable=str(bool(usable)),
                ocl_file=pdf.relative_to(root).as_posix(), exclusion_reason='' if usable else 'selected_model_unresolved',
                execution_variant=variant, bom_file=bom.relative_to(root).as_posix(),
                structure_status='Imported occurrences; missing levels and undeclared top-level parents require review',
                source_kind='PAIRED_ORDER_PACKAGE'))
            ocl.append(dict(odp=odp, **fields))
            inventory.append(dict(odp=odp, machine_code=machine, execution_variant=variant,
                ocl_file=pdf.relative_to(root).as_posix(), bom_file=bom.relative_to(root).as_posix(),
                pdf_sha256=digest, bom_sha256=hashlib.sha256(bom.read_bytes()).hexdigest(),
                positions=len(positions), missing_levels=int(positions.hierarchy_status.eq('missing_level').sum()),
                quantity_issues=int(positions.quantity_status.ne('consistent').sum()),
                extracted_fields=len(fields), selected_model=fields.get('unit_model', ''),
                linked_by='PDF filename + workbook order + package model/variant',
                comparison_eligible=bool(model_readable and usable), approval='UNCONFIRMED'))
        except (ValueError, KeyError, OSError) as exc:
            issues.append(dict(package=folder.name, reason=str(exc)))
    orders = pd.DataFrame(orders, columns=['odp', 'machine_code', 'usable', 'ocl_file', 'exclusion_reason',
        'execution_variant', 'bom_file', 'structure_status', 'source_kind'])
    wide = pd.DataFrame(ocl) if ocl else pd.DataFrame(columns=['odp'])
    positions = pd.concat(occurrences, ignore_index=True) if occurrences else pd.DataFrame(columns=['odp', 'machine_code', 'code', 'qty'])
    frames = dict(orders=orders, ocl_wide=wide, bom_occurrences=positions,
                  inventory=pd.DataFrame(inventory), issues=pd.DataFrame(issues, columns=['package', 'reason']))
    for name, frame in frames.items():
        frame.to_csv(target / f'{name}.csv', index=False, encoding='utf-8-sig')
    return frames


def load_learning_inputs(root):
    root = Path(root)
    source = root / 'data/processed'
    orders = pd.read_csv(source / 'orders.csv', dtype=str, keep_default_na=False)
    ocl = pd.read_csv(source / 'ocl_wide.csv', dtype=str, keep_default_na=False)
    history = pd.read_parquet(source / 'history.parquet')
    delivery = source / 'input_ocl'
    if (delivery / 'orders.csv').exists():
        extra = pd.read_csv(delivery / 'orders.csv', dtype=str, keep_default_na=False)
        extra_ocl = pd.read_csv(delivery / 'ocl_wide.csv', dtype=str, keep_default_na=False)
        extra_history = pd.read_csv(delivery / 'bom_occurrences.csv', dtype=str, keep_default_na=False)
        # A delivery enriches the same order; retain provenance and reject model conflicts.
        overlap = set(extra.odp) & set(orders.odp.astype(str))
        for odp in sorted(overlap):
            previous = orders[orders.odp.eq(odp)]
            supplied = extra[extra.odp.eq(odp)]
            if len(previous) != 1 or len(supplied) != 1:
                raise ValueError('Ambiguous order delivery: ' + odp)
            machine = supplied.iloc[0].machine_code
            old_machine = previous.iloc[0].machine_code
            historical_models = set(history.loc[history.odp.astype(str).eq(odp), 'machine_code'])
            if (old_machine and old_machine != machine) or historical_models - {machine}:
                raise ValueError('Conflicting machine codes for imported order: ' + odp)
            if previous.iloc[0].usable.casefold() == 'true':
                raise ValueError('Previously usable OCL would be replaced; reconcile explicitly: ' + odp)
            extra.loc[extra.odp.eq(odp), 'previous_ocl_file'] = previous.iloc[0].ocl_file
            extra.loc[extra.odp.eq(odp), 'previous_history_rows'] = str(int(history.odp.astype(str).eq(odp).sum()))
        orders = pd.concat([orders[~orders.odp.isin(overlap)], extra], ignore_index=True).fillna('')
        ocl = pd.concat([ocl[~ocl.odp.isin(overlap)], extra_ocl], ignore_index=True).fillna('')
        history = pd.concat([history[~history.odp.astype(str).isin(overlap)], extra_history], ignore_index=True).fillna('')
    return orders, ocl, history


def analyze_available_data(root):
    from .historical_learning import analyze
    tables = analyze(*load_learning_inputs(root))
    source = Path(root) / 'data/processed/input_ocl'
    if (source / 'inventory.csv').exists():
        tables['input_packages'] = pd.read_csv(source / 'inventory.csv', dtype=str, keep_default_na=False)
        tables['input_bom_positions'] = pd.read_csv(source / 'bom_occurrences.csv', dtype=str, keep_default_na=False)
        tables['input_review_issues'] = pd.read_csv(source / 'issues.csv', dtype=str, keep_default_na=False)
    return tables
