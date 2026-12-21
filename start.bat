@echo off
rem Starts this copy of the website. Set PORT first to use a different port.
cd /d "%~dp0"
if not defined PORT set PORT=5000
if not exist .venv\Scripts\python.exe (
  python -m venv .venv || exit /b 1
  .venv\Scripts\python -m pip install -q --disable-pip-version-check -r requirements.txt || exit /b 1
)
echo Open http://localhost:%PORT%
.venv\Scripts\python app.py
