@echo off
title SENTINEL - Learning Portal (127.0.0.1:5000)
cd /d "%~dp0"

set "ROOT=%~dp0..\SENTINEL"
set "APP=%ROOT%\vulnerable_app"
set "PY=%ROOT%\.venv\Scripts\python.exe"

if not exist "%PY%" (
  echo ERROR: Python venv not found at:
  echo   %PY%
  echo Create it first: cd SENTINEL ^&^& python -m venv .venv ^&^& .venv\Scripts\pip install -r requirements.txt
  pause
  exit /b 1
)

echo.
echo ============================================
echo  SENTINEL Learning Edition Portal
echo  URL:  http://127.0.0.1:5000
echo  Folder: vulnerable_app
echo ============================================
echo.
echo NOTE: Secured Portal also uses port 5000.
echo       Stop the other portal before starting this one.
echo.

REM Free port 5000 if something is already listening
for /f "tokens=5" %%P in ('netstat -ano ^| findstr ":5000" ^| findstr "LISTENING"') do (
  echo Stopping process on port 5000 ^(PID %%P^)...
  taskkill /PID %%P /F >nul 2>&1
)

cd /d "%APP%"
echo Starting...
start "" "http://127.0.0.1:5000/login"
"%PY%" app.py
echo.
echo Portal stopped.
pause
