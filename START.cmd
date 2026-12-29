@echo off
cd /d "%~dp0"
py -3.11 -V >nul 2>&1
if not errorlevel 1 (
 py -3.11 run.py
 exit /b
)
py -3.12 -V >nul 2>&1
if not errorlevel 1 (
 py -3.12 run.py
 exit /b
)
python run.py || start "" "START.html"
