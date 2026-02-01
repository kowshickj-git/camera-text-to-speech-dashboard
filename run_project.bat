@echo off
REM ============================================================================
REM  Real Time Object Detection and Text To Speech System
REM  For Enhancing Accessibility of Visually Impaired
REM  One-Click Setup & Run Script
REM ============================================================================
REM  This script will:
REM    1. Check if Python is installed
REM    2. Create a virtual environment (if not exists)
REM    3. Activate the virtual environment
REM    4. Install/upgrade all dependencies
REM    5. Run the web dashboard application
REM ============================================================================

TITLE Real Time Object Detection and Text To Speech System

echo.
echo ==============================================================================
echo   REAL TIME OBJECT DETECTION AND TEXT TO SPEECH SYSTEM
echo   For Enhancing Accessibility of Visually Impaired
echo ==============================================================================
echo.

REM Change to script directory
cd /d "%~dp0"

REM ============================================================================
REM Step 1: Check if Python is installed
REM ============================================================================
echo [Step 1/5] Checking Python installation...

python --version >nul 2>&1
if %ERRORLEVEL% NEQ 0 (
    echo.
    echo ERROR: Python is not installed or not in PATH!
    echo.
    echo Please install Python 3.8 or later from:
    echo   https://www.python.org/downloads/
    echo.
    echo IMPORTANT: During installation, check "Add Python to PATH"
    echo.
    goto :error
)

REM Display Python version
for /f "tokens=*" %%i in ('python --version 2^>^&1') do set PYTHON_VERSION=%%i
echo           Found: %PYTHON_VERSION%
echo.

REM ============================================================================
REM Step 2: Create virtual environment if it doesn't exist
REM ============================================================================
echo [Step 2/5] Checking virtual environment...

if not exist "venv" (
    echo           Creating virtual environment...
    python -m venv venv
    if %ERRORLEVEL% NEQ 0 (
        echo ERROR: Failed to create virtual environment!
        goto :error
    )
    echo           Virtual environment created successfully.
) else (
    echo           Virtual environment already exists.
)
echo.

REM ============================================================================
REM Step 3: Activate virtual environment
REM ============================================================================
echo [Step 3/5] Activating virtual environment...

call venv\Scripts\activate.bat
if %ERRORLEVEL% NEQ 0 (
    echo ERROR: Failed to activate virtual environment!
    goto :error
)
echo           Virtual environment activated.
echo.

REM ============================================================================
REM Step 4: Upgrade pip and install dependencies
REM ============================================================================
echo [Step 4/5] Installing dependencies (this may take a few minutes)...
echo.

REM Upgrade pip first
echo           Upgrading pip...
python -m pip install --upgrade pip --quiet

REM Install requirements
echo           Installing packages from requirements.txt...
echo           (First run will download OCR models - please be patient)
echo.
pip install -r requirements.txt

if %ERRORLEVEL% NEQ 0 (
    echo.
    echo WARNING: Some packages may have failed to install.
    echo          The application will attempt to run anyway.
    echo.
)
echo.
echo           Dependencies installation complete.
echo.

REM ============================================================================
REM Step 5: Run the web dashboard application
REM ============================================================================
echo [Step 5/5] Starting Web Dashboard...
echo.
echo ==============================================================================
echo   WEB DASHBOARD STARTING
echo   - Open your browser to: http://127.0.0.1:5000
echo   - Press Ctrl+C in this window to stop the server
echo   - First run may take longer (downloading OCR models)
echo ==============================================================================
echo.

python app.py

REM Check if the application exited with an error
if %ERRORLEVEL% NEQ 0 (
    echo.
    echo Application exited with an error.
    goto :error
)

echo.
echo Application closed successfully.
goto :end

REM ============================================================================
REM Error Handler
REM ============================================================================
:error
echo.
echo ==============================================================================
echo   AN ERROR OCCURRED
echo ==============================================================================
echo.
echo Common solutions:
echo   1. Make sure Python 3.8+ is installed and added to PATH
echo   2. Check if your webcam is connected and not in use
echo   3. Try running as Administrator
echo   4. Delete the 'venv' folder and run this script again
echo.
echo Press any key to exit...
pause >nul
exit /b 1

REM ============================================================================
REM Normal Exit
REM ============================================================================
:end
echo.
echo Press any key to exit...
pause >nul
exit /b 0
