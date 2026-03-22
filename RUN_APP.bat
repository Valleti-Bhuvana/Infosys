@echo off
title StockAI - Launch System
setlocal enabledelayedexpansion

:: Colors
set "GREEN=[92m"
set "CYAN=[96m"
set "YELLOW=[93m"
set "RED=[91m"
set "RESET=[0m"

echo !CYAN!====================================================!RESET!
echo !CYAN!         STOCKAI - PREDICTIVE TRADING ENGINE        !RESET!
echo !CYAN!====================================================!RESET!
echo.

:: Check for Python
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo !RED!ERROR: Python not found!RESET!
    pause
    exit /b
)

:: Kill existing processes on ports 8000 and 3000 to prevent "Address already in use"
echo !YELLOW!Cleaning up previous sessions...!RESET!
for /f "tokens=5" %%a in ('netstat -aon ^| findstr :8000 ^| findstr LISTENING') do taskkill /f /pid %%a >nul 2>&1
for /f "tokens=5" %%a in ('netstat -aon ^| findstr :3000 ^| findstr LISTENING') do taskkill /f /pid %%a >nul 2>&1

:: 1. Start Backend API
echo !GREEN![1/3] Starting Backend Intelligence Node...!RESET!
start "StockAI - Backend" /min cmd /c "cd backend && venv\Scripts\python -m uvicorn app:app --port 8000"

:: 2. Start Scheduler
echo !GREEN![2/3] Starting Background Automation Engine...!RESET!
start "StockAI - Scheduler" /min cmd /c "cd backend && venv\Scripts\python scheduler.py"

:: 3. Start Frontend
echo !GREEN![3/3] Deploying Frontend Interface...!RESET!
start "StockAI - Frontend" /min cmd /c "cd frontend && python -m http.server 3000"

echo.
echo !YELLOW!Waking up neural networks...!RESET!
timeout /t 3 >nul

:: Open Dashboard
start http://localhost:3000

echo !CYAN!----------------------------------------------------!RESET!
echo !GREEN!STOCKAI IS NOW LIVE AT http://localhost:3000!RESET!
echo !CYAN!----------------------------------------------------!RESET!
echo.
echo You can close this window. The background engines are running.
echo To stop everything, use the Task Manager or run this script again.
echo.
timeout /t 5
exit
