"""Import paired PDFs/XLSX from Input OCL, preserving sources and review gaps."""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / 'src'))
from loris.input_packages import import_packages

if __name__ == '__main__':
    tables = import_packages(ROOT)
    print(tables['inventory'].to_string(index=False))
    print('Import issues/warnings:', len(tables['issues']))
