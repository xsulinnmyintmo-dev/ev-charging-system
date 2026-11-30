@echo off
echo ===================================================
echo Starting EV Car Charging Management System (Backend)
echo ===================================================
cd /d "%~dp0backend"
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
pause
