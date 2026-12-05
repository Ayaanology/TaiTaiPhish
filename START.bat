@echo off
title FraudURL Local Dashboard
cd /d "%~dp0"
echo Starting FraudURL backend...
start "FraudURL API" cmd /k "python -m uvicorn backend.main:app --reload --port 8000"
timeout /t 3 /nobreak >nul
echo Starting FraudURL frontend...
cd frontend
start "FraudURL Frontend" cmd /k "npm run dev"
timeout /t 3 /nobreak >nul
start http://localhost:3000
