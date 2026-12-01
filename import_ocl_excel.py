"""Select an OCL PDF and add its review to the mapper workbook."""
import argparse
import json
from pathlib import Path
import sys

from openpyxl import load_workbook

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / 'src'))
from loris.upload import review_upload
from loris.upload_excel import add_upload_sheets


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('pdf', nargs='?', type=Path)
    parser.add_argument('--workbook', type=Path, default=ROOT / 'mockup' / 'G1_5_Mapper_Mockup_EN.xlsx')
    args = parser.parse_args()
    pdf = args.pdf
    if pdf is None:
        from tkinter import Tk, filedialog
        app = Tk()
        app.withdraw()
        selected = filedialog.askopenfilename(title='Orderchecklist auswählen', filetypes=[('PDF', '*.pdf')])
        app.destroy()
        if not selected:
            return
        pdf = Path(selected)
    workbook = load_workbook(args.workbook)
    try:
        review_upload(pdf.read_bytes(), pdf.name, ROOT / 'data' / 'uploads')
        reviews = [json.loads(p.read_text(encoding='utf-8')) for p in sorted((ROOT / 'data' / 'uploads').glob('*/review.json'))]
        add_upload_sheets(workbook, reviews)
        # Save atomically so a failed write cannot truncate the existing workbook.
        temporary = args.workbook.with_name(args.workbook.stem + '.importing.xlsx')
        workbook.save(temporary)
        temporary.replace(args.workbook)
    finally:
        workbook.close()
    print(f'Orderchecklist importiert: {args.workbook}')


if __name__ == '__main__':
    main()
