@echo off
setlocal
cd /d "%~dp0"
py -3.12 -c "import sys" >nul 2>&1
if not errorlevel 1 (
    py -3.12 local_start.py
) else (
    python local_start.py
)
if errorlevel 1 (
    echo.
    echo Start fehlgeschlagen. Bitte Python 3.12 installieren und die Fehlermeldung oben pruefen.
    pause
)
endlocal
