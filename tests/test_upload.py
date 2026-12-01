import json
from pathlib import Path
from threading import Thread
from functools import partial
from http.server import ThreadingHTTPServer
from urllib.request import Request, urlopen
from urllib.error import HTTPError

import pytest
from pypdf import PdfWriter

from loris.upload import review_upload
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import serve_mockup


def test_invalid_uploads_do_not_create_files(tmp_path):
    for content, filename in [(b'not a pdf', 'test.pdf'), (b'%PDF-', '../test.txt')]:
        with pytest.raises(ValueError):
            review_upload(content, filename, tmp_path)
    assert not list(tmp_path.iterdir())


def test_scan_saved_with_review_warning(tmp_path):
    source = tmp_path / 'blank.pdf'
    writer = PdfWriter()
    writer.add_blank_page(width=100, height=100)
    writer.write(source)
    result = review_upload(source.read_bytes(), '../../blank.pdf', tmp_path / 'uploads')
    assert result['filename'] == 'blank.pdf'
    assert result['ocl_format'] == 'unknown'
    assert result['fields'] == []
    assert result['warnings']
    saved = tmp_path / 'uploads' / result['id']
    assert (saved / 'source.pdf').read_bytes() == source.read_bytes()
    assert json.loads((saved / 'review.json').read_text(encoding='utf-8')) == result


def test_real_form_extraction(tmp_path):
    root = Path(__file__).resolve().parents[1]
    source = root / '00_INPUT Documents' / 'OCL' / 'OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP' / '21001397_21-000508_21004536.pdf'
    result = review_upload(source.read_bytes(), source.name, tmp_path)
    assert result['pages'] > 0
    assert result['fields']
    assert result['ocl_format'] == 'new'
    assert result['status'] == 'review_required'
    assert all('raw_value' in field for field in result['fields'])


def test_image_only_original_is_reviewable(tmp_path):
    source = next((Path(__file__).resolve().parents[1] / '00_INPUT Documents/OCL').rglob('21000091_21-000015_21000298.pdf'))
    result = review_upload(source.read_bytes(), source.name, tmp_path)
    assert result['pages'] == 3
    assert result['ocl_format'] == 'unknown'
    assert result['warnings']


def test_http_upload_and_origin_check(tmp_path, monkeypatch):
    monkeypatch.setattr(serve_mockup, 'ROOT', tmp_path)
    source = tmp_path / 'blank.pdf'
    writer = PdfWriter()
    writer.add_blank_page(width=100, height=100)
    writer.write(source)
    server = ThreadingHTTPServer(('127.0.0.1', 0), partial(serve_mockup.MapperHandler, directory=str(tmp_path)))
    thread = Thread(target=server.serve_forever, daemon=True)
    thread.start()
    url = f'http://127.0.0.1:{server.server_port}/api/ocl-upload'
    try:
        request = Request(url, data=source.read_bytes(), headers={'X-Filename': 'blank.pdf'})
        with urlopen(request) as response:
            result = json.load(response)
            assert result['pages'] == 1
        from io import BytesIO
        from openpyxl import load_workbook
        with urlopen(url.replace('/api/ocl-upload', f'/api/ocl-review/{result["id"]}.xlsx')) as response:
            workbook = load_workbook(BytesIO(response.read()))
            assert workbook['New OCL']['B7'].value == 'blank.pdf'
            assert workbook['New OCL Notes']['C7'].value
            workbook.close()
        request = Request(url, data=b'%PDF-', headers={'Origin': 'https://example.com'})
        with pytest.raises(HTTPError) as error:
            urlopen(request)
        assert error.value.code == 403
    finally:
        server.shutdown()
        server.server_close()
        thread.join()
