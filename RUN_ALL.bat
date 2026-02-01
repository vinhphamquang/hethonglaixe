@echo off
title Autonomous Driving System
color 0A

echo ========================================
echo   HE THONG LAI XE TU DONG
echo ========================================
echo.

echo [1/2] Starting Backend Server...
start "Backend Server" cmd /k "python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload"
timeout /t 5 >nul

echo [2/2] Starting Frontend Server...
cd frontend
start "Frontend Server" cmd /k "python -m http.server 8080"
cd ..

echo.
echo ========================================
echo   SERVERS STARTED!
echo ========================================
echo.
echo Backend:  http://localhost:8000
echo Frontend: http://localhost:8080
echo API Docs: http://localhost:8000/docs
echo Video:    http://localhost:8080/video.html
echo.
echo Press any key to open browser...
pause >nul

start http://localhost:8080/video.html

echo.
echo System is running!
echo Close this window to stop all servers.
pause
