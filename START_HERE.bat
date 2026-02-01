@echo off
REM ============================================================================
REM  Real Time Object Detection and Text To Speech System
REM  For Enhancing Accessibility of Visually Impaired
REM  
REM  ONE-CLICK SETUP AND RUN SCRIPT
REM ============================================================================
REM  This script will automatically:
REM    1. Check if Python is installed
REM    2. Create a virtual environment (if not exists)
REM    3. Activate the virtual environment
REM    4. Install all required dependencies
REM    5. Launch the web dashboard
REM    6. Open the browser automatically
REM ============================================================================

TITLE Real Time Object Detection and Text To Speech System

COLOR 0A
echo.
echo ==============================================================================
echo.
echo   REAL TIME OBJECT DETECTION AND TEXT TO SPEECH SYSTEM
echo   For Enhancing Accessibility of Visually Impaired
echo.
echo ==============================================================================
echo.
echo   This script will set up and run the application automatically.
echo   Please wait while the system initializes...
echo.
echo ==============================================================================
echo.

REM Change to script directory (important for portability)
cd /d "%~dp0"

REM ============================================================================
REM Step 1: Check if Python is installed
REM ============================================================================
echo [Step 1/6] Checking Python installation...

where python >nul 2>&1
if %ERRORLEVEL% NEQ 0 (
    echo.
    echo ======================================================================
    echo   ERROR: Python is NOT installed or NOT in system PATH!
    echo ======================================================================
    echo.
    echo   Please install Python 3.8 or later:
    echo.
    echo   1. Go to: https://www.python.org/downloads/
    echo   2. Download Python 3.10 or later
    echo   3. Run the installer
    echo   4. IMPORTANT: Check the box "Add Python to PATH"
    echo   5. Click "Install Now"
    echo   6. Restart your computer
    echo   7. Run this script again
    echo.
    echo ======================================================================
    goto :error
)

REM Check Python version
python --version >nul 2>&1
if %ERRORLEVEL% NEQ 0 (
    echo           ERROR: Python command failed!
    goto :error
)

REM Display Python version
for /f "tokens=*" %%i in ('python --version 2^>^&1') do set PYTHON_VERSION=%%i
echo           Found: %PYTHON_VERSION%
echo.

REM ============================================================================
REM Step 2: Check if pip is available
REM ============================================================================
echo [Step 2/6] Checking pip installation...

python -m pip --version >nul 2>&1
if %ERRORLEVEL% NEQ 0 (
    echo           Installing pip...
    python -m ensurepip --upgrade
)
echo           pip is available.
echo.

REM ============================================================================
REM Step 3: Create virtual environment if it doesn't exist
REM ============================================================================
echo [Step 3/6] Setting up virtual environment...

if not exist "venv" (
    echo           Creating new virtual environment...
    echo           This may take a minute...
    python -m venv venv
    if %ERRORLEVEL% NEQ 0 (
        echo.
        echo ERROR: Failed to create virtual environment!
        echo Try running: python -m pip install --upgrade virtualenv
        goto :error
    )
    echo           Virtual environment created successfully.
) else (
    echo           Virtual environment already exists.
)
echo.

REM ============================================================================
REM Step 4: Activate virtual environment
REM ============================================================================
echo [Step 4/6] Activating virtual environment...

if not exist "venv\Scripts\activate.bat" (
    echo ERROR: Virtual environment is corrupted!
    echo Deleting and recreating...
    rmdir /s /q venv
    python -m venv venv
)

call venv\Scripts\activate.bat
if %ERRORLEVEL% NEQ 0 (
    echo ERROR: Failed to activate virtual environment!
    goto :error
)
echo           Virtual environment activated.
echo.

REM ============================================================================
REM Step 5: Install dependencies
REM ============================================================================
echo [Step 5/6] Installing dependencies...
echo.
echo           This may take 5-10 minutes on first run.
echo           Please be patient - downloading AI models...
echo.

REM Upgrade pip first
echo           [5.1] Upgrading pip...
python -m pip install --upgrade pip --quiet --disable-pip-version-check

REM Install requirements
echo           [5.2] Installing required packages...
pip install -r requirements.txt

if %ERRORLEVEL% NEQ 0 (
    echo.
    echo WARNING: Some packages may have failed to install.
    echo Retrying with --no-cache-dir option...
    pip install -r requirements.txt --no-cache-dir
)

echo.
echo           Dependencies installed successfully.
echo.

REM ============================================================================
REM Step 6: Launch the application
REM ============================================================================
echo [Step 6/6] Launching Web Dashboard...
echo.
echo ==============================================================================
echo.
echo   WEB DASHBOARD IS STARTING!
echo.
echo   INSTRUCTIONS:
echo   -------------
echo   1. Wait for "Running on http://127.0.0.1:5000" message
echo   2. Open your web browser
echo   3. Go to: http://127.0.0.1:5000
echo   4. Point your camera at text to detect and speak
echo.
echo   TO STOP: Press Ctrl+C in this window
echo.
echo ==============================================================================
echo.

REM Try to open browser automatically after a delay
start "" cmd /c "timeout /t 5 /nobreak >nul && start http://127.0.0.1:5000"

REM Run the Flask application
python app.py

REM If we get here, the app has stopped
echo.
echo Application stopped.
goto :end

REM ============================================================================
REM Error Handler
REM ============================================================================
:error
COLOR 0C
echo.
echo ==============================================================================
echo   SETUP FAILED - TROUBLESHOOTING GUIDE
echo ==============================================================================
echo.
echo   Common solutions:
echo.
echo   1. PYTHON NOT FOUND:
echo      - Install Python from https://www.python.org/downloads/
echo      - During installation, CHECK "Add Python to PATH"
echo      - Restart your computer after installation
echo.
echo   2. CAMERA NOT WORKING:
echo      - Close other apps using camera (Zoom, Teams, Skype)
echo      - Check Windows Settings - Privacy - Camera
echo      - Try unplugging and replugging USB camera
echo.
echo   3. INSTALLATION ERRORS:
echo      - Delete the 'venv' folder in this directory
echo      - Run this script again
echo      - Ensure you have internet connection for first run
echo.
echo   4. PORT ALREADY IN USE:
echo      - Close other applications using port 5000
echo      - Or restart your computer
echo.
echo ==============================================================================
echo.
echo Press any key to exit...
pause >nul
exit /b 1

REM ============================================================================
REM Normal Exit
REM ============================================================================
:end
COLOR 07
echo.
echo ==============================================================================
echo   Application closed successfully.
echo   Run this script again to restart.
echo ==============================================================================
echo.
echo Press any key to exit...
pause >nul
exit /b 0
