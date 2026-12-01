"""Normalize Level-0-delimited AS400 BOM blocks; preserve every occurrence."""
import re
from collections import Counter, defaultdict
import pandas as pd
from .decode import split_revision
from .io import clean, cached_excel, write_csv, md_table
from .validate import validate_tree

def numeric_level(value):
    match = re.fullmatch(r'[ .]*(\d+)', clean(value))
    if not match:
        raise ValueError(f'Invalid BOM level {value!r}')
    return int(match[1])

def normalize_master(raw):
    output, stack, machine = [], {}, ''
    child_positions = Counter()
    root_counts = Counter()
    for source_row, r in enumerate(raw.to_dict('records'), 2):
        code = clean(r.get('Figlio'))
        if not code:
            continue
        level = numeric_level(r['Livello'])
        if level == 0:
            machine = code
            stack = {}
            root_counts[machine] += 1
            occurrence = f'{machine}/root{root_counts[machine]:02d}'
            parent_id, parent_type = '', ''
        else:
            if level - 1 not in stack:
                raise ValueError(f'Cannot reconstruct parent: source row {source_row}, {code}, level {level}')
            parent = stack[level - 1]
            parent_id = parent['occurrence_id']
            parent_type = parent['node_type']
            child_positions[parent_id] += 1
            occurrence = f'{parent_id}/{child_positions[parent_id]:04d}'
        stack = {k: v for k, v in stack.items() if k < level}
        node_type = clean(r.get('Tp'))
        base, revision = split_revision(code)
        row = dict(machine_code=machine, occurrence_id=occurrence, parent_occurrence_id=parent_id,
                   level=level, seq=source_row - 1, source_row=source_row,
                   source_position=clean(r.get('Sequenza')), code=code,
                   declared_parent_code=clean(r.get('Padre')), description=clean(r.get('Descrizione')),
                   qty=clean(r.get('CU')), uom=clean(r.get('Unità di Misura')),
                   parent_type=parent_type, node_type=node_type, is_phantom=node_type == '0',
                   group='', variant='', variables='', code_base=base, revision=revision,
                   valid_from=clean(r.get('Data inizio validità')), valid_to=clean(r.get('Data fine validità')))
        output.append(row)
        stack[level] = row
    return pd.DataFrame(output)

def enrich_groups(master, groups):
    # Keep multiple candidate AS400 relations as data; never fan out BOM occurrences.
    indexed = defaultdict(list)
    for r in groups.to_dict('records'):
        key = (r['COD_PADRE'], r['COD_COMPONENTE'])
        indexed[key].append(dict(group=r['GR'], variant=r['VARIANTE'],
                                 source_position=r['SEQUENZA'], operation=r['OPERAZIONE']))
    import json
    candidates, status, selected_groups, selected_variants = [], [], [], []
    for r in master.itertuples():
        rows = indexed.get((r.declared_parent_code, r.code), [])
        exact = [x for x in rows if x['source_position'] == r.source_position]
        selected = exact or rows
        unique = list({json.dumps(x, sort_keys=True): x for x in selected}.values())
        candidates.append(json.dumps(unique, ensure_ascii=False))
        semantics = {(x['group'], x['variant']) for x in unique}
        if len(semantics) == 1:
            g, v = next(iter(semantics))
            selected_groups.append(g)
            selected_variants.append(v)
            status.append('exact_parent_child_position' if exact else 'unique_parent_child_fallback')
        else:
            selected_groups.append('')
            selected_variants.append('')
            status.append('ambiguous' if unique else 'unmatched')
    master = master.copy()
    master['group'] = selected_groups
    master['variant'] = selected_variants
    master['group_candidates'] = candidates
    master['group_match_status'] = status
    return master

def run_master(paths, processed, output, refresh=False):
    raw = cached_excel(paths['master'], 'Output', processed / 'master_source.parquet', refresh)
    groups = cached_excel(paths['groups'], 'Query1', processed / 'groups_source.parquet', refresh)
    bom = enrich_groups(normalize_master(raw), groups)
    issues = validate_tree(bom)
    write_csv(issues, processed / 'master_tree_issues.csv')
    bom.to_parquet(processed / 'master_bom.parquet', index=False)
    machines = bom.groupby('machine_code', sort=False).agg(rows=('code','size'), max_depth=('level','max'),
                                                         phantoms=('is_phantom','sum'))
    machines['phantom_share'] = machines.phantoms / machines.rows
    expected = cached_excel(paths['master'], 'Input', processed / 'master_machine_list.parquet', refresh)
    expected_codes = set(expected.iloc[:, 0].loc[expected.iloc[:, 0].ne('')])
    negative = bom[pd.to_numeric(bom.qty, errors='coerce').lt(0)].copy()
    nodes=bom.set_index('occurrence_id').to_dict('index')
    f_codes, f_ids = [], []
    for row in negative.itertuples():
        parent_id=row.parent_occurrence_id
        found_code, found_id='', ''
        while parent_id:
            parent=nodes[parent_id]
            if parent['code'].startswith('F'):
                found_code,found_id=parent['code'],parent_id
                break
            parent_id=parent['parent_occurrence_id']
        f_codes.append(found_code); f_ids.append(found_id)
    negative['f_ancestor_code']=f_codes
    negative['f_ancestor_occurrence_id']=f_ids
    write_csv(negative, processed / 'master_negative_quantities.csv')
    repeated = bom.groupby(['machine_code', 'code']).agg(occurrences=('occurrence_id','size'),
                                                       distinct_parents=('parent_occurrence_id','nunique')).reset_index()
    repeated = repeated[repeated.distinct_parents.gt(1)]
    write_csv(repeated, processed / 'master_repeated_codes.csv')
    write_csv(machines.reset_index(), processed / 'master_machine_profile.csv')
    roots = bom[bom.level.eq(0)]
    write_csv(roots[['machine_code','source_row','seq','occurrence_id']], processed / 'master_blocks.csv')
    lines = ['# Phase 3 – Master-BOM-Profil', '',
             f'{len(bom):,} Vorkommen, {len(machines)} Maschinenblöcke. {len(roots)} Level-0-Zeilen; Input-Liste: {len(expected_codes)} Maschinen.',
             f'Input ohne Output: {sorted(expected_codes-set(machines.index))}; Output ohne Input: {sorted(set(machines.index)-expected_codes)}.',
             f'Strukturfehler: {len(issues)}. Prüfdatei: data/processed/master_tree_issues.csv.', '',
             'occurrence_id = exakter Maschinencode / Wurzelordinal / Pfad lokaler Kinderpositionen. seq erhält die originale globale Reihenfolge; source_position erhält die AS400-Sequenz als Text. Doppelte Codes werden nicht zusammengeführt.', '',
             'Tp wird provisorisch als Materialtyp der aktuellen Zeile gelesen; is_phantom = Tp == 0. parent_type ist der Typ des strukturellen Elternvorkommens, nicht der Typ des Kindes. Weitere Linking-Typen sind mangels Definition unbekannt.', '',
             'Gruppen/Varianten werden ausschließlich über Cusano-Eltern-/Kindbeziehungen angereichert. Gleiche Sequenz bevorzugt; eindeutige Beziehung ohne Sequenz wird separat markiert. Mehrdeutige Kandidaten bleiben erhalten, ohne die BOM zu vervielfachen. Variablen fehlen in den Quellen.', '',
             f'Negative Mengen: {len(negative)}, davon negative F-Materialzeilen: {negative.code.str.startswith("F").sum()}; unter einem F-Vorfahren: {negative.f_ancestor_code.ne("").sum()}. Die nächstgelegenen F-Codes und ihre Vorkommens-IDs stehen in master_negative_quantities.csv. Keine Löschung oder globale Verrechnung in Run 1.', '',
             md_table(negative[['machine_code','code','qty','declared_parent_code','f_ancestor_code']], 30), '',
             f'Codes unter mehreren Elternvorkommen: {len(repeated)} Maschinen-/Code-Kombinationen.', '',
             md_table(repeated.sort_values('occurrences', ascending=False), 25), '',
             '## Gruppenabdeckung', '',
             f'{bom["group"].ne("").sum()} Vorkommen mit nichtleerem Gruppen-/Variantenwert; Treffer auf Beziehungen mit leeren Kennzeichen sind keine Variantenauswahl.', '',
             md_table(bom.group_match_status.value_counts().rename_axis('status').reset_index(name='occurrences')), '',
             '## Maschinen', '', md_table(machines.reset_index(), len(machines))]
    (output / '03_master_bom_profile.md').write_text('\n'.join(lines), encoding='utf-8')
    if len(issues):
        print(f'WARNING: {len(issues)} source structural issues; affected machines cannot be used without review.', flush=True)
    return bom
