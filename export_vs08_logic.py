"""Export current per-variant evidence: python export_vs08_logic.py."""
import json
from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / 'src'))
from loris.vs08_logic import profiles

if __name__ == '__main__':
    for model, profile in profiles(ROOT).items():
        target = ROOT / 'VS08' / model
        target.mkdir(exist_ok=True)
        (target / 'Prueflogik.json').write_text(json.dumps(profile, ensure_ascii=False, indent=2), encoding='utf-8')
    print('20 Variantenprofile aktualisiert.')
