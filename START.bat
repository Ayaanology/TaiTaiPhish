
@echo off
title FraudURL Launcher
color 0B

echo.
echo  ==========================================
echo          FRAUDURL - LOCAL DASHBOARD
echo  ==========================================
echo.
echo  Starting your application...
echo.

:: Check required folders
if not exist "%~dp0backend\main.py" (
    echo ERROR: backend\main.py not found!
    pause
    exit /b 1
)

if not exist "%~dp0frontend\package.json" (
    echo ERROR: frontend\package.json not found!
    pause
    exit /b 1
)

:: Check Python
where python >nul 2>nul
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH.
    pause
    exit /b 1
)

:: Check Node.js and npm
where npm >nul 2>nul
if errorlevel 1 (
    echo ERROR: npm is not installed or not in PATH.
    pause
    exit /b 1
)

:: Start backend
echo [1/3] Starting Python backend...
start "FraudURL Backend" /D "%~dp0" cmd /k "python -m uvicorn backend.main:app --reload --port 8000"

:: Start frontend
echo [2/3] Starting React frontend...
start "FraudURL Frontend" /D "%~dp0frontend" cmd /k "npm run dev"

:: Wait for servers to initialize
echo.
echo [3/3] Waiting for application to start...
timeout /t 7 /nobreak >nul

:: Open browser
echo Opening FraudURL dashboard...
start "" "http://localhost:5173"

echo.
echo ==========================================
echo       FRAUDURL LAUNCH COMMAND SENT!
echo ==========================================
echo.
echo Frontend: http://localhost:5173
echo Backend:  http://127.0.0.1:8000
echo API Docs: http://127.0.0.1:8000/docs
echo.
echo Keep both server windows open!
echo You can close this launcher window.
echo.
pause
