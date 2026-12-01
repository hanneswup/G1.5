from io import BytesIO
from pathlib import Path

import pytest
from openpyxl import load_workbook

from loris.bom_view import vs08_catalog, vs08_bom, bom_excel, bom_json

ROOT = Path(__file__).resolve().parents[1]


def test_vs08_exact_scope_and_order_bom_preserves_every_position():
    catalog = vs08_catalog(ROOT)
    assert len(catalog['models']) == 18
    assert not any(m.startswith('VS080') for m in catalog['models'])
    metadata, frame = vs08_bom(ROOT, 'VS08NES', '26000398')
    assert metadata['kind'] == 'SUPPLIED_ORDER_BOM'
    assert metadata['status'] == 'UNCONFIRMED'
    assert len(frame) == 636
    assert frame.occurrence_id.is_unique
    assert len(frame[frame.hierarchy_status.eq('missing_level')]) == 9
    assert len(frame[frame.quantity_status.ne('consistent')]) == 2
    workbook = load_workbook(BytesIO(bom_excel(metadata, frame)), read_only=True, data_only=True)
    assert workbook['BOM'].max_row - 1 == 636
    assert workbook['Read_me'].cell(2, 3).value == 'SUPPLIED_ORDER_BOM'
    workbook.close()
    assert len(bom_json(metadata, frame)['positions']) == 636


def test_missing_order_never_falls_back_to_super_bom():
    with pytest.raises(ValueError, match='No supplied BOM'):
        vs08_bom(ROOT, 'VS08PED', '26000398')
    with pytest.raises(ValueError, match='Unknown'):
        vs08_bom(ROOT, '../VS08NES')
    metadata, frame = vs08_bom(ROOT, 'VS08PED')
    assert metadata['kind'] == 'SUPER_BOM'
    assert metadata['status'] == 'UNCONFIGURED'
    assert len(frame) == 1219


def test_app_full_download_view_and_filter_do_not_change_source_count():
    from streamlit.testing.v1 import AppTest
    app = AppTest.from_file(str(ROOT / 'streamlit_app.py'), default_timeout=30).run()
    app.sidebar.radio[0].set_value('BOM explorer').run()
    assert not app.exception
    app.selectbox(key='vs08_model').set_value('VS08NES').run()
    assert not app.exception
    assert len(app.dataframe[0].value) == 636
    app.text_input(key='vs08_search').set_value('does-not-exist-123456789').run()
    assert app.dataframe[0].value.empty
    assert app.metric[0].value == '636'
    assert any('Downloads always contain' in item.value for item in app.caption)


def test_browser_api_downloads_full_bom_and_rejects_wrong_model():
    import importlib.util
    import json
    from http.server import ThreadingHTTPServer
    from threading import Thread
    from urllib.error import HTTPError
    from urllib.request import urlopen

    spec = importlib.util.spec_from_file_location('bom_test_server', ROOT / 'serve_mockup.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    server = ThreadingHTTPServer(('127.0.0.1', 0), module.MapperHandler)
    thread = Thread(target=server.serve_forever, daemon=True)
    thread.start()
    base = f'http://127.0.0.1:{server.server_port}'
    try:
        with urlopen(base + '/api/vs08/models') as response:
            assert len(json.load(response)['models']) == 18
        query = '?model=VS08NES&order=26000398'
        with urlopen(base + '/api/vs08/bom' + query) as response:
            assert len(json.load(response)['positions']) == 636
        with urlopen(base + '/api/vs08/bom.xlsx' + query) as response:
            workbook = load_workbook(BytesIO(response.read()), read_only=True)
            assert workbook['BOM'].max_row == 637
            workbook.close()
        with urlopen(base + '/api/vs08/bom.csv' + query) as response:
            import pandas as pd
            assert len(pd.read_csv(BytesIO(response.read()), sep=';')) == 636
        with pytest.raises(HTTPError) as error:
            urlopen(base + '/api/vs08/bom?model=VS08PED&order=26000398')
        assert error.value.code == 400
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=5)
