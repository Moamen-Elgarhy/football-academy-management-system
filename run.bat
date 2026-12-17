@echo off
cd /d "%~dp0"
python main.py
if errorlevel 1 python3 main.py
pause
