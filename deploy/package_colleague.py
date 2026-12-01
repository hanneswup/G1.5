"""Build the local colleague distribution; reuse the reviewed runtime allowlist."""
from pathlib import Path
import hashlib
import json
from zipfile import ZipFile, ZIP_DEFLATED
from package import ROOT, sources

GUIDE = '''G1.5 VALIDATOR - STARTANLEITUNG

1. Diese ZIP zuerst vollstaendig entpacken, zum Beispiel unter Dokumente.
   Die App nicht direkt aus der ZIP starten.
2. Python 3.12 installieren, falls noch nicht vorhanden. Bei der Installation
   die Option "Add Python to PATH" aktivieren (gegebenenfalls IT fragen).
3. START_VALIDATOR.bat doppelklicken.
   Beim ersten Start werden Abhaengigkeiten aus dem Internet in eine lokale
   .venv-Umgebung installiert. Dafuer wird keine globale Paketinstallation
   vorgenommen. Das kann einige Minuten dauern.
4. Falls der Browser nicht automatisch startet: http://localhost:8501 oeffnen.
5. Die gewuenschte Funktion links auswaehlen. Eigene OCLs koennen unter
   "New checklist" oder "BOM prototype" hochgeladen werden.
6. Zum Beenden im gestarteten Fenster Strg+C druecken.

ALTERNATIVE START IM TERMINAL
python local_start.py

INHALT UND GRENZEN
Dieses Paket enthaelt historische Auftragsdaten, Referenzen, Leerformulare,
die VS08PED-Basisstueckliste und ausgewaehlte historische Beispiel-PDFs.
Bisherige Uploads und Zugangsdaten des Absenders sind nicht enthalten.
Eigene Uploads und Reviews werden lokal unter data/uploads gespeichert.
Die Daten werden fuer den App-Betrieb nicht in eine Cloud uebertragen.
Die Erstinstallation benoetigt Internet fuer Python-Pakete.

Es handelt sich um einen technischen Pruefprototyp, nicht um eine fachlich
freigegebene automatische Produktionskonfiguration. Mehr dazu unter docs/.
Der Prototyp unterstuetzt nur die gelieferte VS08PED-Basis fuer BOM-Entwuerfe.

Das ist eine eigenstaendige Kopie. Aenderungen beim Absender werden nicht
automatisch uebernommen. Die Weitergabe der enthaltenen Unternehmensdaten
sollte auf den vorgesehenen Empfaengerkreis begrenzt bleiben.

Das Paket benoetigt lokal weder Railway noch GitHub noch Docker.
'''


def main():
    output = ROOT / 'dist/G1_5_Validator_Fuer_Kollegin.zip'
    output.parent.mkdir(exist_ok=True)
    prefix = 'G1_5_Validator/'
    payload = {}
    for path in sources():
        name = path.relative_to(ROOT).as_posix()
        if name.startswith('deploy/'):
            continue
        payload[name] = path.read_bytes()
    payload['requirements.txt'] = (ROOT/'deploy/requirements.txt').read_bytes()
    payload['START_VALIDATOR.bat'] = (ROOT/'deploy/local_start.bat').read_bytes()
    payload['local_start.py'] = (ROOT/'deploy/local_start.py').read_bytes()
    payload['BITTE_ZUERST_LESEN.txt'] = GUIDE.encode('utf-8-sig')
    payload['docs/STREAMLIT_README.md'] = (ROOT/'docs/STREAMLIT_README.md').read_bytes()
    for folder in ['docs/reports','docs/figures']:
        for path in (ROOT/folder).glob('*'):
            if path.suffix in ('.docx','.png','.svg'):
                payload[path.relative_to(ROOT).as_posix()] = path.read_bytes()
    manifest = [dict(path=name, bytes=len(data), sha256=hashlib.sha256(data).hexdigest())
                for name,data in sorted(payload.items())]
    payload['PAKETINHALT.json'] = json.dumps(manifest,ensure_ascii=False,indent=2).encode('utf-8')
    with ZipFile(output,'w',ZIP_DEFLATED) as archive:
        for name,data in sorted(payload.items()):
            archive.writestr(prefix+name,data)
    with ZipFile(output) as archive:
        assert archive.testzip() is None
        for entry in archive.namelist():
            assert '/uploads/' not in entry and 'secrets.toml' not in entry
            if entry.endswith('.py'):
                compile(archive.read(entry),entry,'exec')
        for name in ('START_VALIDATOR.bat','local_start.py','requirements.txt','streamlit_app.py','BITTE_ZUERST_LESEN.txt'):
            assert prefix+name in archive.namelist()
    print(f'{output}\n{len(payload)} files; {output.stat().st_size/1048576:.1f} MiB; ZIP integrity and Python syntax verified.')


if __name__ == '__main__':
    main()
