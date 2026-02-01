@echo off
REM ============================================================================
REM  CHECK SYSTEM REQUIREMENTS
REM  Verifies if the system is ready to run the application
REM ============================================================================

TITLE System Check - Text to Speech System

COLOR 0B
echo.
echo ==============================================================================
echo   SYSTEM REQUIREMENTS CHECK
echo   Text to Speech System for Visually Impaired
echo ==============================================================================
echo.

set ERRORS=0

REM Check Python
echo [1/4] Checking Python...
where python >nul 2>&1
if %ERRORLEVEL% EQU 0 (
    for /f "tokens=*" %%i in ('python --version 2^>^&1') do echo       PASS: %%i
) else (
    echo       FAIL: Python not found!
    set /a ERRORS+=1
)
echo.

REM Check pip
echo [2/4] Checking pip...
python -m pip --version >nul 2>&1
if %ERRORLEVEL% EQU 0 (
    for /f "tokens=1,2" %%i in ('python -m pip --version 2^>^&1') do echo       PASS: %%i %%j
) else (
    echo       FAIL: pip not found!
    set /a ERRORS+=1
)
echo.

REM Check virtual environment
echo [3/4] Checking virtual environment...
if exist "venv\Scripts\activate.bat" (
    echo       PASS: Virtual environment exists
) else (
    echo       INFO: Virtual environment not created yet
    echo             Run START_HERE.bat to create it
)
echo.

REM Check webcam (basic check)
echo [4/4] Checking for webcam...
wmic path Win32_PnPEntity where "Caption like '%%camera%%' or Caption like '%%webcam%%' or Caption like '%%video%%'" get Caption 2>nul | findstr /i "camera webcam video" >nul
if %ERRORLEVEL% EQU 0 (
    echo       PASS: Camera device detected
) else (
    echo       INFO: Could not detect camera (may still work)
)
echo.

REM Summary
echo ==============================================================================
if %ERRORS% EQU 0 (
    COLOR 0A
    echo   RESULT: System is ready!
    echo   Run START_HERE.bat to launch the application.
) else (
    COLOR 0C
    echo   RESULT: %ERRORS% issue(s) found.
    echo   Please fix the issues above before running the application.
)
echo ==============================================================================
echo.

pause
