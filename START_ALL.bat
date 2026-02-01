@echo off
echo ========================================
echo Starting Backend and Frontend Servers
echo ========================================

echo.
echo [1/2] Starting Backend (Port 8000)...
start "Backend Server" cmd /k "python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload"

timeout /t 3 >nul

echo.
echo [2/2] Starting Frontend (Port 8080)...
start "Frontend Server" cmd /k "cd frontend && python -m http.server 8080"

timeout /t 3 >nul

echo.
echo ========================================
echo Servers Started Successfully!
echo ========================================
echo.
echo Backend:  http://localhost:8000
echo Frontend: http://localhost:8080
echo API Docs: http://localhost:8000/docs
echo.
echo Opening browser...
timeout /t 2 >nul

start http://localhost:8080

echo.
echo Press any key to stop all servers...
pause >nul

echo.
echo Stopping servers...
taskkill /F /FI "WINDOWTITLE eq Backend Server*" 2>nul
taskkill /F /FI "WINDOWTITLE eq Frontend Server*" 2>nul

echo Done!
