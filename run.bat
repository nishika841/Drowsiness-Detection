@echo off
REM Quick setup and launch script for Windows
REM Drowsiness Detection System

echo.
echo ============================================================
echo   AI Driver Drowsiness Detection System - Setup & Launch
echo ============================================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo Error: Python is not installed or not in PATH
    echo Please install Python 3.8+ from https://www.python.org/
    pause
    exit /b 1
)

echo [1/5] Python found: 
python --version

REM Check if venv exists
if not exist "venv" (
    echo.
    echo [2/5] Creating virtual environment...
    python -m venv venv
    if %errorlevel% neq 0 (
        echo Error creating virtual environment
        pause
        exit /b 1
    )
    echo ✓ Virtual environment created
) else (
    echo [2/5] Virtual environment already exists
)

REM Activate virtual environment
echo.
echo [3/5] Activating virtual environment...
call venv\Scripts\activate.bat
if %errorlevel% neq 0 (
    echo Error activating virtual environment
    pause
    exit /b 1
)
echo ✓ Virtual environment activated

REM Install requirements
echo.
echo [4/5] Installing dependencies...
echo This may take a few minutes on first run...
pip install -r requirements.txt -q
if %errorlevel% neq 0 (
    echo Error installing dependencies
    echo Try running: pip install -r requirements.txt
    pause
    exit /b 1
)
echo ✓ Dependencies installed

REM Launch the system
echo.
echo [5/5] Launching Drowsiness Detection System...
echo.
echo ============================================================
python drowsiness_detector.py

REM If the script exits, keep the window open
pause
