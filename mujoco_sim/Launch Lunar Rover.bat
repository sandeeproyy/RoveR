@echo off
rem Double-click this file to open the lunar rover simulation launcher.
rem It works from any folder and does not need a terminal.
cd /d "%~dp0"

where pythonw >nul 2>nul
if %errorlevel%==0 (
    start "" pythonw launcher.py
    exit /b 0
)

where python >nul 2>nul
if %errorlevel%==0 (
    start "Lunar rover simulation" python launcher.py
    exit /b 0
)

echo Python was not found on PATH.
echo Install Python 3.10+ from https://www.python.org/downloads/ and tick
echo "Add python.exe to PATH", then run:  pip install -r requirements.txt
pause
