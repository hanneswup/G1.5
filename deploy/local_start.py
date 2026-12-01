"""Windows/local first-run setup in a private virtual environment."""
from pathlib import Path
import hashlib
import os
import subprocess
import sys
import venv


def main():
    root = Path(__file__).resolve().parent
    os.chdir(root)
    if sys.version_info < (3, 12):
        raise SystemExit('Bitte Python 3.12 oder neuer installieren (empfohlen: Python 3.12).')
    environment = root / '.venv'
    python = environment / ('Scripts/python.exe' if os.name == 'nt' else 'bin/python')
    if not python.exists():
        print('Lokale Python-Umgebung wird eingerichtet ...', flush=True)
        venv.EnvBuilder(with_pip=True).create(environment)
    requirement = root / 'requirements.txt'
    signature = hashlib.sha256(requirement.read_bytes()).hexdigest()
    marker = environment / 'g15-requirements.sha256'
    if not marker.exists() or marker.read_text().strip() != signature:
        print('Abhaengigkeiten werden installiert. Beim ersten Start ist Internet erforderlich.', flush=True)
        subprocess.run([str(python), '-m', 'pip', 'install', '-r', str(requirement)], check=True)
        marker.write_text(signature)
    print('G1.5 Validator startet: http://localhost:8501', flush=True)
    print('Zum Beenden dieses Fenster mit Strg+C stoppen.', flush=True)
    subprocess.run([str(python), '-m', 'streamlit', 'run', 'streamlit_app.py',
                    '--server.address=127.0.0.1', '--server.port=8501'], check=True)


if __name__ == '__main__':
    main()
