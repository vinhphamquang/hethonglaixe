@echo off
echo Stopping old backend...
taskkill /F /IM python.exe 2>nul
timeout /t 2 >nul

echo Starting new backend...
start cmd /k "python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload"

echo Backend restarted!
timeout /t 3
