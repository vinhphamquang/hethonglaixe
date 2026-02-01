@echo off
echo ========================================
echo   HE THONG PHAT HIEN LAN DUONG
echo   Autonomous Driving System
echo ========================================
echo.

echo [1/3] Kiem tra Python...
python --version
if errorlevel 1 (
    echo ERROR: Python chua duoc cai dat!
    echo Vui long cai dat Python tu https://www.python.org/
    pause
    exit /b 1
)

echo.
echo [2/3] Khoi dong Backend (FastAPI)...
start "Backend Server" cmd /k "python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload"

timeout /t 3 /nobreak >nul

echo.
echo [3/3] Khoi dong Frontend (Web Server)...
start "Frontend Server" cmd /k "cd frontend && python -m http.server 8080"

timeout /t 2 /nobreak >nul

echo.
echo ========================================
echo   KHOI DONG THANH CONG!
echo ========================================
echo.
echo Backend API: http://localhost:8000
echo Frontend Web: http://localhost:8080
echo API Docs: http://localhost:8000/docs
echo.
echo Mo trinh duyet va truy cap: http://localhost:8080
echo.

timeout /t 3 /nobreak >nul
start http://localhost:8080

echo.
echo Nhan phim bat ky de dong cua so nay...
pause >nul
