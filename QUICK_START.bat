@echo off
REM ============================================================================
REM  QUICK START SCRIPT
REM  For systems that already have dependencies installed
REM ============================================================================

TITLE Quick Start - Text to Speech System

cd /d "%~dp0"

echo.
echo ==============================================================================
echo   QUICK START - TEXT TO SPEECH SYSTEM
echo ==============================================================================
echo.

REM Check if venv exists
if not exist "venv\Scripts\activate.bat" (
    echo Virtual environment not found!
    echo Please run START_HERE.bat first for initial setup.
    echo.
    pause
    exit /b 1
)

REM Activate and run
call venv\Scripts\activate.bat
echo Starting web dashboard...
echo.
echo Open browser to: http://127.0.0.1:5000
echo Press Ctrl+C to stop
echo.

start "" http://127.0.0.1:5000
python app.py

pause
