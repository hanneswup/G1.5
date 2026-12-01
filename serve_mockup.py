"""Serve the local mapper with PDF uploads: python serve_mockup.py."""
import argparse
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import json
import logging
from io import BytesIO
import re
from openpyxl import Workbook
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / 'src'))
from loris.upload import MAX_UPLOAD_BYTES, review_upload
from loris.upload_excel import add_upload_sheets


class MapperHandler(SimpleHTTPRequestHandler):
    def do_GET(self):
        from urllib.parse import urlsplit, parse_qs
        from loris.bom_view import vs08_catalog, vs08_bom, bom_json, bom_excel
        url = urlsplit(self.path)
        if url.path == '/api/vs08/logic':
            from loris.vs08_logic import profiles
            self.respond(200, profiles(ROOT))
            return
        if url.path == '/api/vs08/models':
            self.respond(200, vs08_catalog(ROOT))
            return
        if url.path in ('/api/vs08/bom', '/api/vs08/bom.xlsx', '/api/vs08/bom.csv'):
            query = parse_qs(url.query)
            try:
                metadata, frame = vs08_bom(ROOT, query.get('model', [''])[0], query.get('order', [None])[0])
            except ValueError as exc:
                self.respond(400, {'error': str(exc)})
                return
            if url.path == '/api/vs08/bom':
                self.respond(200, bom_json(metadata, frame))
                return
            excel = url.path.endswith('.xlsx')
            body = bom_excel(metadata, frame) if excel else frame.to_csv(index=False, sep=';').encode('utf-8-sig')
            self.send_response(200)
            self.send_header('Content-Type', 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
                             if excel else 'text/csv; charset=utf-8')
            # Names come from validated source metadata, never a filesystem path from the request.
            name = f"{metadata['kind']}_{metadata['machine_code']}_{metadata['odp'] or 'MASTER'}"
            self.send_header('Content-Disposition', f'attachment; filename="{name}.{ "xlsx" if excel else "csv"}"')
            self.send_header('Content-Length', str(len(body)))
            self.send_header('Cache-Control', 'no-store')
            self.end_headers()
            self.wfile.write(body)
            return
        match = re.fullmatch(r'/api/ocl-review/([a-f0-9]{32})\.xlsx', self.path)
        if not match:
            super().do_GET()
            return
        path = ROOT / 'data' / 'uploads' / match[1] / 'review.json'
        if not path.is_file():
            self.send_error(404)
            return
        workbook = Workbook()
        add_upload_sheets(workbook, [json.loads(path.read_text(encoding='utf-8'))])
        del workbook['Sheet']
        stream = BytesIO()
        workbook.save(stream)
        workbook.close()
        body = stream.getvalue()
        self.send_response(200)
        self.send_header('Content-Type', 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
        self.send_header('Content-Disposition', f'attachment; filename="OCL_{match[1]}.xlsx"')
        self.send_header('Content-Length', str(len(body)))
        self.send_header('Cache-Control', 'no-store')
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self):
        if self.path != '/api/ocl-upload':
            self.send_error(404)
            return
        # Browser uploads are same-origin; do not accept cross-site requests.
        if self.headers.get('Origin') not in (None, f'http://{self.headers.get("Host")}'):
            self.send_error(403)
            return
        try:
            size = int(self.headers.get('Content-Length', '0'))
            if size <= 0 or size > MAX_UPLOAD_BYTES:
                raise ValueError('Bitte eine PDF mit höchstens 25 MB auswählen.')
            filename = self.headers.get('X-Filename', '')
            from urllib.parse import unquote
            content = self.rfile.read(size)
            if len(content) != size:
                raise ValueError('Upload unvollständig. Bitte erneut versuchen.')
            result = review_upload(content, unquote(filename), ROOT / 'data' / 'uploads')
            self.respond(200, result)
        except ValueError as exc:
            self.respond(400, {'error': str(exc)})
        except Exception:
            logging.exception('Upload processing failed')
            self.respond(500, {'error': 'Die Auswertung ist fehlgeschlagen. Bitte erneut versuchen.'})

    def respond(self, status, result):
        body = json.dumps(result, ensure_ascii=False).encode('utf-8')
        self.send_response(status)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.send_header('Content-Length', str(len(body)))
        self.send_header('Cache-Control', 'no-store')
        self.end_headers()
        self.wfile.write(body)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--port', type=int, default=8765)
    args = parser.parse_args()
    server = ThreadingHTTPServer(('127.0.0.1', args.port), partial(MapperHandler, directory=str(ROOT / 'mockup')))
    print(f'Mapper öffnen: http://127.0.0.1:{args.port}', flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
