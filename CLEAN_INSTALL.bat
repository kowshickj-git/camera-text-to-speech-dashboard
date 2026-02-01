@echo off
REM ============================================================================
REM  CLEAN INSTALL SCRIPT
REM  Removes old virtual environment and reinstalls everything fresh
REM ============================================================================

TITLE Clean Install - Text to Speech System

COLOR 0E
echo.
echo ==============================================================================
echo   CLEAN INSTALL - TEXT TO SPEECH SYSTEM
echo ==============================================================================
echo.
echo   This will:
echo   1. Delete the existing virtual environment
echo   2. Create a fresh virtual environment
echo   3. Reinstall all dependencies
echo.
echo   Use this if you're having issues with the application.
echo.
echo ==============================================================================
echo.

set /p confirm="Are you sure you want to clean install? (Y/N): "
if /i not "%confirm%"=="Y" (
    echo.
    echo Cancelled. No changes made.
    pause
    exit /b 0
)

cd /d "%~dp0"

echo.
echo [Step 1/3] Removing old virtual environment...
if exist "venv" (
    rmdir /s /q venv
    echo           Removed successfully.
) else (
    echo           No existing environment found.
)
echo.

echo [Step 2/3] Removing Python cache files...
for /d /r %%d in (__pycache__) do @if exist "%%d" rmdir /s /q "%%d"
echo           Cache cleared.
echo.

echo [Step 3/3] Starting fresh installation...
echo.
call START_HERE.bat

exit /b 0
