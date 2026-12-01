"""Start the single cloud instance; refuse accidental passwordless deployment."""
import os
from pathlib import Path
import subprocess
import sys


def main():
    digest = os.environ.get('G15_PASSWORD_SHA256', '')
    if len(digest) != 64 or any(c not in '0123456789abcdef' for c in digest):
        raise SystemExit('Missing or invalid G15_PASSWORD_SHA256. Configure the access secret before deployment.')
    upload_dir = Path(os.environ.get('G15_UPLOAD_DIR', '/persistent/uploads'))
    upload_dir.mkdir(parents=True, exist_ok=True)
    port = int(os.environ.get('PORT', '8501'))
    os.environ['G15_CLOUD'] = '1'
    raise SystemExit(subprocess.call([
        sys.executable, '-m', 'streamlit', 'run', 'streamlit_app.py',
        '--server.address=0.0.0.0', f'--server.port={port}',
        '--server.headless=true', '--browser.gatherUsageStats=false',
    ]))


if __name__ == '__main__':
    main()
