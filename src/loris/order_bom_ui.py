"""Streamlit order-BOM workflow; calculations live in order_bom.py."""
import hashlib
import json
from pathlib import Path
import re
import streamlit as st
from .order_bom import load_master, selection_plan, derive_order_bom, export_order_bom, DECISIONS
from .vs08_logic import checklist_configuration, MODELS


def order_bom_page(root, storage):
    st.subheader('Derive an order BOM')
    record = st.session_state.get('active_review')
    if not record:
        st.info('Upload a checklist on Checklist review first. This workflow derives from a master; it does not copy an existing order BOM.')
        return
    context = checklist_configuration(record)
    st.caption('Checklist: ' + record['filename'])
    options = [m for m in MODELS if not m.startswith('VS080')]
    default = options.index(context['model']) if context['model'] in options else 0
    model = st.selectbox('Order BOM model', options, index=default, key='order_bom_model_' + record['id'])
    if model is None:
        st.error('The checklist model is unresolved. Review the base features before deriving a BOM.')
        return
    if context['model'] != model:
        st.error('Resolve the checklist base features first: the exact checklist model must match this master model.')
    try:
        master = load_master(root, model)
    except (OSError, ValueError) as exc:
        st.error(str(exc))
        return
    st.warning('Engineering draft: source-description links and proposed base branches require review. Confirm selections for this order; no reusable engineering rules are approved automatically.')
    match = re.search(r'_(\d{6,})\b', Path(record['filename']).stem)
    prefix = record['id'] + '_' + model
    order = st.text_input('Production order / draft reference (verify)', value=match[1] if match else '', key='order_ref_' + prefix)
    units = st.number_input('Number of machines in this order', min_value=1, value=1, step=1, key='order_units_' + prefix)
    st.caption('Quantities are calculated per machine and for the whole order. Repeated material codes remain separate installation occurrences.')
    plan = selection_plan(master, record)
    configuration_token = hashlib.sha256(json.dumps(record.get('manual_review', []) + record['fields'], sort_keys=True).encode()).hexdigest()[:12]
    if st.session_state.get('order_input_token_' + prefix) != configuration_token:
        st.session_state['order_ack_' + prefix] = False
        st.session_state['order_requirements_' + prefix] = False
        st.session_state['order_input_token_' + prefix] = configuration_token
    st.write('Review every top-level assembly. Include/Exclude applies to its entire subtree. Unresolved branches are omitted and reported as gaps. Add a technical note when choosing an unresolved branch or changing a suggestion.')
    decisions = st.data_editor(plan, hide_index=True, width='stretch',
        key='branch_editor_' + prefix + configuration_token,
        disabled=[c for c in plan.columns if c not in ('decision','note')],
        column_config={'decision':st.column_config.SelectboxColumn('Order decision', options=DECISIONS, required=True),
                       'note':st.column_config.TextColumn('Order-specific technical reason / evidence'),
                       'field':'Checklist condition', 'suggested':'Suggested decision'})
    reviewer = st.text_input('Reviewed by', key='order_reviewer_' + prefix)
    acknowledged = st.checkbox('I have checked the base features and all assembly decisions against this order.', key='order_ack_' + prefix)
    requirements = st.checkbox('I have reviewed every PDF page, electrical supply, connections, options and revision for this order.', key='order_requirements_' + prefix)
    if not st.checkbox('Generate order BOM from the current decisions', key='order_generate_' + prefix):
        return
    tables = derive_order_bom(master, record, model, order, int(units), decisions,
                              reviewer=reviewer, reviewed=acknowledged, requirements_reviewed=requirements)
    summary = tables['summary'].iloc[0]
    if summary.status == 'BLOCKED':
        st.error('Generation blocked. Resolve the input and confirmation issues below.')
    elif summary.status == 'INCOMPLETE_DRAFT':
        st.warning('Order-specific draft generated with open checks. Unresolved branches are not included. This is not a complete production BOM.')
    else:
        st.success('Order-specific engineering draft generated from the reviewed selections. Engineering release remains required.')
    st.metric('Derived positions', int(summary.positions))
    st.caption('Changing the order, quantity, checklist review or decisions recalculates this result. The source order BOMs are not used in generation.')
    st.dataframe(tables['summary'], hide_index=True, width='stretch')
    st.dataframe(tables['order_bom'], hide_index=True, width='stretch', height=420)
    if not tables['open_checks'].empty:
        st.subheader('Open checks')
        st.dataframe(tables['open_checks'], hide_index=True, width='stretch')
    with st.expander('Position decisions, source and frozen configuration'):
        for name in ('selection_audit','position_audit','configuration','checklist_review','provenance'):
            st.write(name.replace('_',' ').title())
            st.dataframe(tables[name], hide_index=True, width='stretch')
    if summary.status == 'BLOCKED':
        return
    excel = export_order_bom(tables)
    digest = summary.configuration_sha256
    st.download_button('Download derived order BOM and audit (Excel)', excel,
                       f'Order_BOM_{model}_{digest[:12]}.xlsx',
                       mime='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    if st.button('Save this order BOM snapshot', key='order_save_' + prefix):
        try:
            destination = Path(storage) / 'order_boms' / digest
            destination.mkdir(parents=True, exist_ok=True)
            (destination / 'Order_BOM.xlsx').write_bytes(excel)
            snapshot = {name:json.loads(frame.to_json(orient='records')) for name,frame in tables.items()}
            (destination / 'snapshot.json').write_text(json.dumps(snapshot,ensure_ascii=False,indent=2),encoding='utf-8')
            st.success('Order BOM snapshot saved. Configuration ID: ' + digest[:12])
        except OSError as exc:
            st.error('Could not save the snapshot: ' + str(exc))
