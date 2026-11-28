@echo off
title SENTINEL - Security Assurance Console (127.0.0.1:5001)
cd /d "%~dp0"

set "ROOT=%~dp0..\SENTINEL"
set "APP=%ROOT%\pentest_tool"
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
echo  SENTINEL Security Assurance Console
echo  URL:  http://127.0.0.1:5001
echo  Folder: pentest_tool
echo ============================================
echo.
echo This console tests the portal on port 5000.
echo Start Learning or Secured Portal first for live checks.
echo.

REM Free port 5001 if something is already listening
for /f "tokens=5" %%P in ('netstat -ano ^| findstr ":5001" ^| findstr "LISTENING"') do (
  echo Stopping process on port 5001 ^(PID %%P^)...
  taskkill /PID %%P /F >nul 2>&1
)

cd /d "%APP%"
echo Starting...
start "" "http://127.0.0.1:5001/"
"%PY%" app.py
echo.
echo Console stopped.
pause
