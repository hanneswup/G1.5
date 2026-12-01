from pathlib import Path
from loris.ocl_rev03 import read_rev03_features

SOURCE = Path(__file__).resolve().parents[1] / 'Input OCL/150-26_26000398_VS08NES-0003/OCL 150-26_26000398.pdf'


def test_supplied_rev03_base_features_have_page_and_box_evidence():
    fields, warnings = read_rev03_features(SOURCE)
    assert {f['field']: f['value'] for f in fields} == {
        'unit_model': 'VS 8/1', 'steam_feeding': 'E', 'technical_area': 'Left'}
    assert all(f['page'] and f['widget_rects'] and f['evidence'] for f in fields)
    assert any('options and other order requirements have not been extracted' in w for w in warnings)


def test_removing_checkmarks_never_implies_default_configuration(monkeypatch):
    from pdfplumber.page import Page
    chars = Page.chars
    monkeypatch.setattr(Page, 'chars', property(lambda page: [c for c in chars.fget(page)
                        if c['text'] not in ('\u2714', '\u2713')]))
    fields, _ = read_rev03_features(SOURCE)
    assert all(f['value'] == 'Unknown' for f in fields)
