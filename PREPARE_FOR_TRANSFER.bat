@echo off
REM ============================================================================
REM  PREPARE FOR TRANSFER
REM  Cleans up the project for transfer to another computer
REM ============================================================================

TITLE Prepare for Transfer - Text to Speech System

COLOR 0E
echo.
echo ==============================================================================
echo   PREPARE PROJECT FOR TRANSFER
echo ==============================================================================
echo.
echo   This will remove temporary files to reduce folder size.
echo   The receiving computer will need to run START_HERE.bat
echo   to reinstall dependencies.
echo.
echo   Files to be removed:
echo   - venv/ folder (virtual environment)
echo   - __pycache__/ folders (Python cache)
echo   - *.pyc files (compiled Python)
echo.
echo ==============================================================================
echo.

set /p confirm="Prepare for transfer? (Y/N): "
if /i not "%confirm%"=="Y" (
    echo.
    echo Cancelled. No changes made.
    pause
    exit /b 0
)

cd /d "%~dp0"

echo.
echo Cleaning up...

REM Remove virtual environment
if exist "venv" (
    echo Removing virtual environment...
    rmdir /s /q venv
)

REM Remove Python cache
echo Removing Python cache files...
for /d /r %%d in (__pycache__) do @if exist "%%d" rmdir /s /q "%%d"
del /s /q *.pyc >nul 2>&1

REM Remove EasyOCR model cache (optional - large files)
echo.
set /p removemodels="Also remove OCR models cache? This saves space but requires re-download. (Y/N): "
if /i "%removemodels%"=="Y" (
    if exist "%USERPROFILE%\.EasyOCR" (
        echo Removing EasyOCR models...
        rmdir /s /q "%USERPROFILE%\.EasyOCR"
    )
)

echo.
echo ==============================================================================
echo   TRANSFER INSTRUCTIONS
echo ==============================================================================
echo.
echo   1. Copy this entire folder to a USB drive or cloud storage
echo.
echo   2. On the new computer:
echo      a. Paste the folder anywhere
echo      b. Make sure Python 3.8+ is installed
echo      c. Double-click START_HERE.bat
echo      d. Wait for automatic setup (5-10 minutes first time)
echo      e. Open browser to http://127.0.0.1:5000
echo.
echo   The folder is now ready for transfer!
echo.
echo ==============================================================================
echo.

pause
