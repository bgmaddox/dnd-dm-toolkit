@echo off
setlocal enabledelayedexpansion

echo ------------------------------------------
echo    DM Toolkit: Portable Launcher (Windows)
echo ------------------------------------------

:: 1. Find a working Python — try py launcher first, then python3, then python.
::    We verify each one actually runs (not just that the command exists),
::    because Windows App Execution Aliases make "python" appear to exist
::    but open the Microsoft Store instead of running Python.

set PYTHON_EXE=

py --version >nul 2>nul
if !ERRORLEVEL! equ 0 (
    set PYTHON_EXE=py
    goto :python_found
)

python3 --version >nul 2>nul
if !ERRORLEVEL! equ 0 (
    set PYTHON_EXE=python3
    goto :python_found
)

python --version >nul 2>nul
if !ERRORLEVEL! equ 0 (
    set PYTHON_EXE=python
    goto :python_found
)

echo ERROR: Python is not installed or not in your PATH.
echo.
echo Please download and install Python 3.13 from: https://www.python.org/downloads/
echo IMPORTANT: During installation, check "Add Python to PATH"
echo.
echo If Python is already installed, try disabling the Microsoft Store alias:
echo   Settings ^> Apps ^> Advanced app settings ^> App execution aliases
echo   Then turn OFF "App Installer" entries for python.exe and python3.exe
echo.
start https://www.python.org/downloads/
pause
exit /b 1

:python_found
echo Found Python: %PYTHON_EXE%

:: 2. Create virtual environment if it doesn't exist yet
if not exist .venv (
    echo Creating virtual environment...
    %PYTHON_EXE% -m venv .venv
    if !ERRORLEVEL! neq 0 (
        echo ERROR: Failed to create virtual environment.
        echo Try running this bat file as Administrator, or check your Python installation.
        pause
        exit /b 1
    )
)

:: 3. Install/update requirements using the venv's own Python (avoids PATH issues)
echo Checking dependencies...
.venv\Scripts\python -m pip install --quiet -r requirements.txt
if !ERRORLEVEL! neq 0 (
    echo WARNING: Some dependencies may not have installed correctly.
    echo The toolkit will still attempt to start.
    echo.
)

:: 4. Start the server using the venv's Python directly
echo Starting toolkit...
set PORTABLE=1
.venv\Scripts\python server.py

if !ERRORLEVEL! neq 0 (
    echo.
    echo Server stopped unexpectedly.
    pause
)
