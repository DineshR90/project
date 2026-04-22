@echo off
REM Flask Expense Tracker - Quick Start Script for Windows

echo.
echo ====================================
echo Flask Expense Tracker - Setup
echo ====================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo Error: Python is not installed or not in PATH
    echo Please install Python 3.8+ from https://www.python.org
    pause
    exit /b 1
)

echo ✓ Python found
echo.

REM Create virtual environment if it doesn't exist
if not exist "venv" (
    echo Creating virtual environment...
    python -m venv venv
    echo ✓ Virtual environment created
) else (
    echo ✓ Virtual environment already exists
)

echo.
echo Activating virtual environment...
call venv\Scripts\activate.bat

echo ✓ Virtual environment activated
echo.

echo Installing dependencies...
pip install -r requirements.txt

if errorlevel 1 (
    echo Error: Failed to install dependencies
    pause
    exit /b 1
)

echo ✓ Dependencies installed
echo.

echo ====================================
echo Setup Complete!
echo ====================================
echo.
echo To start the application, run:
echo   python run.py
echo.
echo The app will be available at:
echo   http://127.0.0.1:5000
echo.

pause
