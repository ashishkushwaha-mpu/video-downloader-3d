@echo off
REM 3D Video Downloader - Windows Setup Script
REM Run this to set up the development environment

setlocal enabledelayedexpansion

echo.
echo ========================================
echo 3D Video Downloader - Setup Script
echo ========================================
echo.

REM Check Python
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python 3 is not installed
    echo Please download from https://www.python.org/downloads/
    echo Make sure to check "Add Python to PATH"
    pause
    exit /b 1
)

echo [OK] Python is installed
python --version

REM Navigate to backend
echo.
echo [INFO] Setting up backend...
cd /d "%~dp0backend"

REM Create virtual environment
if not exist "venv" (
    echo [INFO] Creating virtual environment...
    python -m venv venv
    echo [OK] Virtual environment created
) else (
    echo [OK] Virtual environment already exists
)

REM Activate virtual environment
call venv\Scripts\activate.bat
echo [OK] Virtual environment activated

REM Install dependencies
echo [INFO] Installing dependencies...
pip install --upgrade pip >nul 2>&1
pip install -r requirements.txt >nul 2>&1
echo [OK] Dependencies installed

REM Create .env if needed
if not exist ".env" (
    echo [INFO] Creating .env file...
    copy .env.example .env
    echo [OK] .env file created
) else (
    echo [OK] .env file already exists
)

REM Create temp directory
if not exist "temp" (
    mkdir temp
    echo [OK] Temp directory created
) else (
    echo [OK] Temp directory already exists
)

echo.
echo ========================================
echo Setup Complete!
echo ========================================
echo.
echo NEXT STEPS:
echo.
echo 1. Start Backend:
echo    cd backend
echo    venv\Scripts\activate
echo    python app.py
echo.
echo 2. Start Frontend (in new terminal):
echo    cd frontend
echo    python -m http.server 3000
echo.
echo 3. Open in Browser:
echo    http://localhost:3000
echo.
echo For more info, see QUICKSTART.md
echo.
pause
