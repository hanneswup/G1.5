"""G1.5 review app. Start: python -m streamlit run streamlit_app.py."""
import hashlib
import json
from pathlib import Path
import sys

import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / 'src'))
from loris.upload import review_upload, EXTRACTION_VERSION
from loris.web_review import review_rows, save_review, excel_review
from loris.commercial import commercial_assessment, reference_bundle
from loris.deployment import upload_storage, require_access

STORAGE = upload_storage(ROOT)
st.set_page_config(page_title='G1.5 · Orderchecklist', page_icon='📋', layout='wide')
st.logo(str(ROOT / 'assets' / 'steelcobelimed-logo.png'), size='large')
st.markdown("""<style>
[data-testid="stSidebar"] { background: #ffffff; border-right: 1px solid #dce8ee; }
[data-testid="stSidebar"] h1, h1, h2, h3 { color: #064b79; }
[data-testid="stMainBlockContainer"] { padding-top: 2rem; }
.stButton button[kind="primary"], .stFormSubmitButton button[kind="primary"] {
    background: linear-gradient(110deg, #00509b, #008e78); border: none; color: white;
}
.brand-rule { height: 5px; background: linear-gradient(90deg, #00509b, #00a078); border-radius: 3px; margin-bottom: 1.8rem; }
</style>""", unsafe_allow_html=True)
require_access(st)

# Keep the selected language in the browser session, independently of the data.
if 'language' not in st.session_state:
    st.image(str(ROOT / 'assets' / 'steelcobelimed-logo.png'), width=420)
    st.markdown('<div class="brand-rule"></div>', unsafe_allow_html=True)
    st.title('G1.5 Validator')
    st.subheader('Choose your language / Scegli la lingua')
    en, it = st.columns(2)
    if en.button('English', use_container_width=True):
        st.session_state['language'] = 'en'
        st.rerun()
    if it.button('Italiano', use_container_width=True):
        st.session_state['language'] = 'it'
        st.rerun()
    st.stop()

from loris.translations import translate

def tr(text):
    return translate(text, st.session_state['language'])

if st.sidebar.button(tr('Change language')):
    del st.session_state['language']
    st.rerun()


@st.cache_data
def snapshot(content):
    return json.loads(content.removeprefix('window.REVIEW_DATA=').rstrip(';\r\n'))


@st.cache_data
def processed_snapshot(version):
    """Rebuild the same snapshot from the tables used by mockup/build_data.py."""
    source = ROOT / 'data' / 'processed'
    orders = pd.read_csv(source / 'diff_per_order.csv', dtype=str).fillna('')
    diffs = pd.read_csv(source / 'diff.csv', dtype=str).fillna('')
    ocl = pd.read_csv(source / 'ocl_long.csv', dtype=str).fillna('')
    master = pd.read_parquet(source / 'master_bom.parquet').fillna('')
    data = {'orders': orders.to_dict('records'), 'models': {}, 'diff': {}, 'ocl': {}}
    columns = ['occurrence_id', 'parent_occurrence_id', 'level', 'code',
               'description', 'is_phantom', 'source_row']
    for model in orders.machine_code.unique():
        data['models'][model] = master.loc[master.machine_code.eq(model), columns].to_dict('records')
    for odp in orders.odp:
        data['diff'][odp] = diffs.loc[diffs.odp.eq(odp), ['code', 'class', 'occurrence_count']].to_dict('records')
        data['ocl'][odp] = ocl.loc[ocl.odp.eq(odp), ['field', 'value', 'source_method', 'source_file']].to_dict('records')
    return data


def checklist(show_upload=True):
    st.title(tr('Review a new order checklist'))
    st.write(tr('Extract selected options, review model-specific commercial references and identify engineering BOM gaps.'))
    uploaded = st.file_uploader(tr('Order checklist PDF'), type=['pdf'], key='pdf_upload',
                                help='Maximum 25 MB. Form fields are extracted first; scans require manual review.') if show_upload else None
    signature = None
    if uploaded is not None:
        content = uploaded.getvalue()
        signature = hashlib.sha256(content).hexdigest() + uploaded.name
        if st.button(tr('Extract PDF'), type='primary'):
            try:
                if (st.session_state.get('upload_signature') != signature or
                        st.session_state.get('active_review', {}).get('extraction_version') != EXTRACTION_VERSION):
                    with st.spinner(tr('Extracting checklist...')):
                        result = review_upload(content, uploaded.name, STORAGE)
                    st.session_state['active_review'] = result
                    st.session_state['upload_signature'] = signature
            except (ValueError, OSError) as exc:
                st.error(str(exc))
                return
    record = st.session_state.get('active_review')
    if not record:
        st.info(tr('Select a checklist PDF and click Extract PDF.'))
        return
    if record.get('extraction_version') != EXTRACTION_VERSION:
        st.info('This checklist uses an earlier extraction version. Upload the PDF and click Extract PDF to obtain printed option labels and selection states.')
    if signature is not None and signature != st.session_state.get('upload_signature'):
        st.info('A different PDF is selected. Click Extract PDF before reviewing it.')
        return
    st.subheader(record['filename'])
    columns = st.columns(4)
    formats = {'new': 'Steelco / Available options', 'old': 'Other OCL template', 'unknown': 'Unknown',
               'flat_rev04': 'Steelco / Rev.04 flattened (review required)',
               'flat_rev03': 'Steelco / Rev.03 base features (review required)'}
    for col, label, value in zip(columns, ['Pages', 'Template', 'Extracted fields', 'Model'],
                                 [record['pages'], formats[record['ocl_format']], len(record['fields']), record['model'] or 'Not detected']):
        col.metric(label, value)
    for warning in record['warnings']:
        st.warning(warning)
    if record.get('template_reference'):
        st.caption('Blank template: ' + record['template_reference']['filename'])
    st.caption('Review field values before confirming them. Confirmed fields do not assign an order or generate a configured BOM.')
    review_tab, commercial_tab, standard_tab, bom_tab, source_tab = st.tabs([tr(x) for x in
        ['Review fields', 'Commercial codes', 'Standard configuration', 'Engineering BOM gaps', 'Raw data and sources']])
    with review_tab:
        # Keep technical inputs first and preserve saved edits after schema updates.
        saved = {r['field']: r for r in record.get('manual_review', [])}
        rows = [dict(r, **{k: v for k, v in saved.get(r['field'], {}).items()
                           if k in ('value', 'confirmed', 'note')}) for r in review_rows(record)]
        group = st.selectbox(tr('Field group'), ['All fields', 'Base unit and technical specifications',
                                             'Product features', 'Order specifications', 'Raw / administrative'], format_func=tr)
        categories = {'Base unit and technical specifications': ['Base unit', 'Technical specification'],
                      'Product features': ['Product feature'], 'Order specifications': ['Order specification'],
                      'Raw / administrative': ['Raw / administrative', 'Unclassified']}
        full_frame = pd.DataFrame(rows)
        shown = full_frame if group == 'All fields' else full_frame[full_frame['category'].isin(categories[group])]
        st.caption('Use Selected / Not selected / Unknown for options. Confirm a meaningful value before using a manual correction. Save before changing the field group.')
        with st.form(f'review_{record["id"]}'):
            edited = st.data_editor(shown, hide_index=True, width='stretch',
                                    disabled=['field', 'extracted', 'label', 'category', 'page'],
                                    key=f'fields_{record["id"]}_{group}',
                                    column_order=['category', 'label', 'extracted', 'value', 'confirmed', 'note', 'page', 'field'],
                                    column_config={
                                        'field': 'Field', 'extracted': 'Extracted value',
                                        'label': 'Description', 'category': 'Category', 'page': 'PDF page',
                                        'value': st.column_config.TextColumn('Reviewed value'),
                                        'confirmed': st.column_config.CheckboxColumn('Confirmed'), 'note': 'Review note'})
            submitted = st.form_submit_button(tr('Save review'), type='primary')
        if submitted:
            try:
                full_frame.loc[edited.index, ['value', 'confirmed', 'note']] = edited[['value', 'confirmed', 'note']]
                record = save_review(record, full_frame, STORAGE)
                st.session_state['active_review'] = record
                st.success('Review saved on the app server. Original extracted values are preserved.')
            except (ValueError, OSError) as exc:
                st.error(str(exc))
        if 'manual_review' not in record:
            st.info('Save reviewed values first to include them in the export.')
        else:
            count = sum(r['confirmed'] for r in record['manual_review'])
            st.caption(f'{count} fields confirmed. Downloads contain the latest saved review.')
        left, right = st.columns(2)
        left.download_button('Download Excel review', excel_review(record),
                             file_name=f'OCL_{record["id"]}.xlsx',
                             mime='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
        right.download_button('Download JSON review', json.dumps(record, ensure_ascii=False, indent=2),
                              file_name=f'OCL_{record["id"]}.json', mime='application/json')
    assessment = commercial_assessment(record)
    with commercial_tab:
        st.subheader('Selected options and commercial reference codes')
        st.caption(f'Model: {assessment["model"] or "Unknown"} · {assessment["door_configuration"]} · Capacity: {assessment["capacity_stu"] or "Unknown"} STU')
        st.warning(assessment['version_warning'])
        st.caption('Only confirmed manual corrections override extracted values. Catalogue matches are suggestions; they are not approved configuration rules. Prices are not used as field values.')
        if assessment['suggestions']:
            frame = pd.DataFrame(assessment['suggestions'])
            st.dataframe(frame, hide_index=True, width='stretch', column_order=[
                'field', 'selected_value', 'commercial_code', 'description', 'sap_sales_material',
                'reference_status', 'review_basis', 'model', 'workbook_evidence', 'pdf_evidence',
                'catalogue_revision', 'include_when', 'exclude_when', 'notes'])
            st.download_button('Download commercial references as CSV', frame.to_csv(index=False).encode('utf-8-sig'),
                               file_name=f'Commercial_{record["id"]}.csv', mime='text/csv')
        else:
            st.info('No model-specific commercial references can be derived from the current fields.')
        if assessment['gaps']:
            st.subheader('Unresolved selections and mapping gaps')
            st.dataframe(pd.DataFrame(assessment['gaps']), hide_index=True, width='stretch')
        conflicts = [r for r in assessment['source_conflicts'] if isinstance(r, dict)]
        if conflicts:
            with st.expander('Known conflicts in the source catalogue'):
                st.dataframe(pd.DataFrame(conflicts), hide_index=True, width='stretch')
    with standard_tab:
        st.subheader('Standard configuration in the uploaded PDF')
        if assessment['source_standard_configuration']:
            st.text(assessment['source_standard_configuration'])
            st.caption('Source: uploaded PDF, page 1. Retained separately from the 2026 catalogue.')
        else:
            st.info('No standard configuration could be reliably extracted from this document.')
        st.subheader('Model standard in the 2026 reference catalogue')
        for standard in assessment['catalogue_standard_configuration']:
            st.text(standard['text'])
            st.caption(f'{standard["source_file"]}, page {standard["page"]} · {standard["family"]} · {standard["catalogue_revision"]}')
        if not assessment['catalogue_standard_configuration']:
            st.info('No standard configuration is available for this model in the reference catalogue.')
        st.caption('A standard feature is not evidence of a specific technical component or quantity. Order-specific selections may modify the standard.')
    with bom_tab:
        st.warning(assessment['bom_status'])
        st.write('The SAP IDs below are sales-material references. No approved link to engineering assemblies, components, installation positions or quantities has been supplied.')
        st.dataframe(pd.DataFrame(assessment['bom_gaps']), hide_index=True, width='stretch')
        st.caption('This is a list of unresolved engineering relationships, not a production order BOM. Existing source BOMs are available in BOM explorer.')
    with source_tab:
        st.dataframe(pd.DataFrame(record['fields']), hide_index=True, width='stretch')
        with st.expander('Original PDF form fields (unchanged)'):
            st.json(record.get('raw_form_fields', {}), expanded=False)
        st.text_area('Extracted text from the first page', record['first_page_text'], height=280, disabled=True)
        st.caption(f'SHA256: {record["sha256"]}')
    from loris.vs08_logic import checklist_configuration
    context = checklist_configuration(record)
    if context['model']:
        st.info('Model suggested by checklist features: ' + context['model'] + '. Check it against the order.')
    else:
        st.info('Review the model, steam supply and utility room side before selecting an exact VS08 model.')
    st.button(tr('Continue to model validation'), on_click=navigate,
              args=('Model validation', context['model']))
    st.button(tr('Derive order BOM from this checklist'), type='primary', on_click=navigate_order_bom)


def navigate(page, model=None):
    st.session_state['workspace'] = page
    if model:
        st.session_state['vs08_logic_model' if page == 'Model validation' else 'vs08_model'] = model
        if page == 'BOM explorer':
            st.session_state['bom_mode'] = 'Source BOMs'
            from loris.bom_view import vs08_catalog
            filename = st.session_state.get('active_review', {}).get('filename', '')
            matches = [row['odp'] for row in vs08_catalog(ROOT)['orders']
                       if row['machine_code'] == model and row['odp'] in filename]
            if len(matches) == 1:
                st.session_state[f'vs08_source_{model}'] = matches[0]


def navigate_order_bom():
    st.session_state['workspace'] = 'BOM explorer'
    st.session_state['bom_mode'] = 'Generate order BOM'


def vs08_logic_page():
    from loris.vs08_logic import profiles, validate_configuration, checklist_configuration, STEAM

    st.title(tr('Validate a VS08 model'))
    st.write(tr('Check the checklist features against the exact model code, then inspect the supporting BOM.'))
    try:
        data = profiles(ROOT)
    except (OSError, ValueError, KeyError) as exc:
        st.error(f'VS08 source files could not be loaded: {exc}')
        return
    record = st.session_state.get('active_review')
    context = checklist_configuration(record) if record else None
    if context:
        st.caption('Active checklist: ' + record['filename'] + '. Confirmed saved edits override extracted values.')
        if not context['model']:
            st.warning('An exact supported model could not be established. Review the checklist and select the intended model below.')
    else:
        st.info('No checklist loaded. Enter the actual order features below to test a model.')
    model = st.selectbox(tr('Exact model'), list(data), index=None if context else 0,
                         placeholder='Select the exact model', key='vs08_logic_model')
    if model is None:
        st.info('Resolve the checklist model or select the exact model to inspect.')
        return
    p = data[model]
    st.write(f"Expected: {p['doors']} door(s) | {p['steam_description']} | Utility room: {p['side']}")
    identity = (record['id'] + hashlib.sha256(json.dumps(context, sort_keys=True).encode()).hexdigest()[:12]
                if record else 'manual') + '_' + model
    def initial(options, value):
        return options.index(value) if value in options else None
    doors = st.selectbox(tr('Actual number of doors'), [1, 2], index=initial([1, 2], context['doors'] if context else None),
                         placeholder='Select number of doors', key='logic_doors_' + identity)
    steam = st.selectbox(tr('Actual steam supply'), list(STEAM), index=initial(list(STEAM), context['steam'] if context else None),
                         placeholder='Select steam supply', format_func=lambda value: STEAM[value], key='logic_steam_' + identity)
    side = st.selectbox(tr('Actual utility room side'), ['Right', 'Left'], index=initial(['Right', 'Left'], context['side'] if context else None),
                        placeholder='Select utility room side', key='logic_side_' + identity)
    missing = [label for label, value in [('Number of doors', doors), ('Steam supply', steam), ('Utility room side', side)] if value is None]
    if missing:
        st.warning('Missing values: ' + ', '.join(missing) + '. Model validation is incomplete.')
    else:
        check = validate_configuration(model, doors, steam, side)
        if check['issues']:
            for issue in check['issues']:
                st.error(issue)
        else:
            st.success(check['status'])
    if p['alias_unconfirmed']:
        st.warning('VS080 is not a confirmed alias for VS08. A separate technical reference is required.')
    st.caption('This checks model features. Optional components, quantities and the complete configured BOM still require validation.')
    st.button(tr('Derive order BOM'), type='primary', on_click=navigate_order_bom)
    from loris.bom_view import vs08_catalog
    if model in vs08_catalog(ROOT)['models']:
        st.button(tr('Open matching BOM'), on_click=navigate, args=('BOM explorer', model))
    else:
        st.info('No exact-model master BOM is available for this model.')
    with st.expander('Model rules and source'):
        st.caption(p['source'])
        for check in p['checks']:
            st.write('- ' + check)
    st.subheader(tr('Evidence and open checks'))
    cols = st.columns(3)
    cols[0].metric('Master positions in uploaded source', p['master_positions'])
    cols[1].metric('Historical orders', p['history_orders'])
    cols[2].metric('Described reference orders', len(p['orders']))
    for finding in p['findings']:
        st.warning(finding)
    st.info('Next step: ' + p['next_step'])
    if p['orders']:
        with st.expander('Reference orders and detected conflicts'):
            st.dataframe(pd.DataFrame(p['orders']), hide_index=True, width='stretch')
    with st.expander('Historical material candidates'):
        st.caption('Frequency is a review hint, not a confirmed installation rule. Quantities are not netted.')
        st.dataframe(pd.DataFrame(p['material_candidates']), hide_index=True, width='stretch')
    with st.expander('All 20 models'):
        st.dataframe(pd.DataFrame([dict(Model=m, Doors=v['doors'], Steam=v['steam_description'],
            Side=v['side'], Master_positions=v['master_positions'], Historical_orders=v['history_orders'],
            Next_step=v['next_step']) for m, v in data.items()]), hide_index=True, width='stretch')
    st.download_button('Download model rules and evidence', json.dumps(data, ensure_ascii=False, indent=2),
                       'VS08_validation_rules.json', mime='application/json')


def source_bom_page():
    from loris.bom_view import vs08_catalog, vs08_bom, bom_excel

    st.title(tr('Explore VS08 BOMs'))
    st.write(tr('Inspect supplied order BOMs or the master scope, including alternatives.'))
    catalog = vs08_catalog(ROOT)
    record = st.session_state.get('active_review', {})
    model = st.selectbox(tr('Exact model'), catalog['models'], index=None if record else 0,
                         placeholder='Select the exact model', key='vs08_model')
    if model is None:
        st.warning('The active checklist model is unresolved. Select an exact model explicitly to browse references.')
        return
    if record:
        from loris.vs08_logic import checklist_configuration
        active_model = checklist_configuration(record)['model']
        st.caption('Active checklist: ' + record['filename'] + ' | Detected model: ' + (active_model or 'Unresolved'))
        if active_model != model:
            st.warning('You are browsing a different reference model. This BOM does not belong to the active checklist.')
    available = [row for row in catalog['orders'] if row['machine_code'] == model]
    sources = ['Master / Super-BOM'] + [row['odp'] for row in available]
    matches = [row['odp'] for row in available if row['odp'] in record.get('filename', '')]
    source_key = f'vs08_source_{model}'
    if st.session_state.get('_checklist_source_pending') == model:
        st.session_state[source_key] = matches[0] if len(matches) == 1 else sources[0]
        del st.session_state['_checklist_source_pending']
    ocl_source = 'Derive from uploaded OCL'
    choices = [ocl_source] + sources if record and active_model == model else sources
    selection = st.selectbox(tr('BOM source'), choices, index=None if source_key in st.session_state else choices.index(matches[0]) if len(matches) == 1 else choices.index(sources[1]) if available else choices.index(sources[0]),
                             key=f'vs08_source_{model}',
                             format_func=lambda value: 'Order ' + value if value not in (sources[0], ocl_source) else value)
    if selection == ocl_source:
        from loris.order_bom_ui import order_bom_page
        order_bom_page(ROOT, STORAGE)
        return
    metadata, frame = vs08_bom(ROOT, model, None if selection == sources[0] else selection)
    st.warning(metadata['note'])
    st.metric('Positions in the full source', len(frame))
    st.caption('Downloads include every source position, quantity, unit, parent relationship and source reference.')
    query = st.text_input(tr('Search material or description'), key='vs08_search')
    visible = frame
    if query:
        visible = frame[frame.code.astype(str).str.contains(query, case=False, regex=False) |
                        frame.description.astype(str).str.contains(query, case=False, regex=False)]
    st.dataframe(visible, hide_index=True, width='stretch', height=500)
    st.caption(f'{len(visible)} of {len(frame)} positions displayed. Downloads always contain the full scope.')
    name = f"{metadata['kind']}_{model}_{metadata['odp'] or 'MASTER'}"
    st.download_button(tr('Download BOM as Excel'), bom_excel(metadata, frame), name + '.xlsx',
                       mime='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    st.download_button(tr('Download BOM as CSV'), frame.to_csv(index=False, sep=';').encode('utf-8-sig'), name + '.csv', mime='text/csv')
    if not available:
        st.info('No supplied order BOM is available for this exact model. The master scope is not a configured order BOM.')
    if record:
        st.button('Derive a new BOM from the uploaded OCL', type='primary', on_click=navigate_order_bom)
    st.button(tr('Validate this model'), on_click=navigate, args=('Model validation', model))


def vs08_bom_page():
    mode = st.radio(tr('BOM workspace'), ['Generate order BOM', 'Source BOMs'],
                    index=0 if st.session_state.get('active_review') else 1, horizontal=True, key='bom_mode', format_func=tr)
    if mode == 'Generate order BOM':
        from loris.order_bom_ui import order_bom_page
        order_bom_page(ROOT, STORAGE)
    else:
        source_bom_page()


if st.session_state.get('active_review'):
    from loris.vs08_logic import sync_checklist_model
    sync_checklist_model(st.session_state, st.session_state['active_review'])

st.sidebar.title('VS08 Validator')
PAGES = ['Checklist review', 'Model validation', 'BOM explorer']
if st.session_state.get('workspace') not in PAGES:
    st.session_state['workspace'] = PAGES[0]
page = st.sidebar.radio(tr('Workspace'), PAGES, key='workspace', format_func=tr)
st.sidebar.caption(tr('1. Review the checklist. 2. Validate the model. 3. Derive the order BOM.'))
if page == 'Checklist review':
    checklist()
elif page == 'Model validation':
    vs08_logic_page()
else:
    vs08_bom_page()
