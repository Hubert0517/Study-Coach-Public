@echo off
setlocal
title NoteRill - Study Workspace

:: Move to the directory containing this .bat file
cd /d "%~dp0"

:: Also support a launcher placed one directory above the project
if not exist "app.py" (
    if exist "NoteRill\app.py" (
        cd /d "%~dp0NoteRill"
    ) else if exist "StudyCoach\app.py" (
        cd /d "%~dp0StudyCoach"
    ) else (
        echo [Error] Could not find app.py. Please place this .bat file next to app.py.
        pause
        exit /b 1
    )
)

:: Create virtual environment on first run
if not exist ".venv\Scripts\python.exe" (
    echo [1/3] Creating Python virtual environment ^(.venv^)...
    where py >nul 2>nul
    if %errorlevel% equ 0 (
        py -3 -m venv .venv
    ) else (
        python -m venv .venv
    )
    if not exist ".venv\Scripts\python.exe" (
        echo [Error] Failed to create virtual environment. Please ensure Python 3.11+ is installed.
        pause
        exit /b 1
    )
)

:: Install dependencies if Streamlit is not yet installed in .venv
".venv\Scripts\python.exe" -c "import streamlit" >nul 2>nul
if %errorlevel% neq 0 (
    echo [2/3] Installing required packages from requirements.txt...
    ".venv\Scripts\python.exe" -m pip install --upgrade pip
    ".venv\Scripts\python.exe" -m pip install -r requirements.txt
    if %errorlevel% neq 0 (
        echo [Error] Dependency installation failed. Check your internet connection and try again.
        pause
        exit /b 1
    )
)

echo [3/3] Starting NoteRill in your browser...
".venv\Scripts\python.exe" -m streamlit run app.py --server.headless false

if %errorlevel% neq 0 (
    echo.
    echo [Error] NoteRill exited with an error.
    pause
)
