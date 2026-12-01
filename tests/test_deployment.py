import hashlib
from pathlib import Path

from streamlit.testing.v1 import AppTest

from loris.deployment import upload_storage

ROOT = Path(__file__).resolve().parents[1]


def test_cloud_requires_secret_before_showing_business_data(monkeypatch):
    monkeypatch.setenv('G15_CLOUD', '1')
    monkeypatch.delenv('G15_PASSWORD_SHA256', raising=False)
    app = AppTest.from_file(str(ROOT/'streamlit_app.py'),default_timeout=30).run()
    assert not app.exception
    assert app.error
    assert not app.dataframe
    assert not app.sidebar.radio


def test_cloud_password_login_and_logout(monkeypatch):
    monkeypatch.setenv('G15_CLOUD','1')
    monkeypatch.setenv('G15_PASSWORD_SHA256', hashlib.sha256(b'test-only-long-password').hexdigest())
    app = AppTest.from_file(str(ROOT/'streamlit_app.py'),default_timeout=30).run()
    assert not app.exception
    assert not app.sidebar.radio
    app.text_input[0].set_value('wrong-password')
    app.button[0].click().run()
    assert app.error
    assert not app.sidebar.radio
    app.text_input[0].set_value('test-only-long-password')
    app.button[0].click().run()
    assert not app.exception
    assert app.sidebar.radio
    next(button for button in app.sidebar.button if button.label=='Sign out').click().run()
    assert not app.sidebar.radio
    assert app.title[0].value=='G1.5 Validator · Login'


def test_cloud_upload_path_is_configurable(monkeypatch,tmp_path):
    monkeypatch.setenv('G15_UPLOAD_DIR',str(tmp_path/'persistent/uploads'))
    assert upload_storage(ROOT)==tmp_path/'persistent/uploads'
