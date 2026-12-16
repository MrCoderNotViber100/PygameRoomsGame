@echo off
REM Pulls the newest code from GitHub and opens the game in its own window.
REM Run it from a terminal (play.bat) or just double-click it.
cd /d "%~dp0"

echo Getting the latest version from GitHub...
git pull
if errorlevel 1 (
    echo.
    echo Could not pull from GitHub. Starting the version you already have.
)

REM Use the "py" launcher if it exists, otherwise "python"
set PY=python
py --version >nul 2>&1
if not errorlevel 1 set PY=py

echo Checking pygame is installed...
%PY% -m pip install --quiet --disable-pip-version-check pygame

echo Starting the game...
%PY% game_script.py
if errorlevel 1 (
    echo.
    echo The game closed with an error. Read the message above.
    pause
)
