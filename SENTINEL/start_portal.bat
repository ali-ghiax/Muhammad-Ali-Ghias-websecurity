@echo off
setlocal
cd /d "%~dp0"

if not exist ".venv\Scripts\python.exe" (
  echo [SENTINEL] Virtual environment not found. Run: python -m venv .venv
  echo [SENTINEL] Then: .venv\Scripts\pip install -r requirements.txt
  exit /b 1
)

echo.
echo Select portal edition for port 5000:
echo   1^) Learning edition  (vulnerable_app)
echo   2^) Secured edition   (fixed_app)
echo.
set /p CHOICE=Enter 1 or 2: 

if "%CHOICE%"=="1" (
  echo [SENTINEL] Starting Learning Edition on http://127.0.0.1:5000
  cd vulnerable_app
  ..\.venv\Scripts\python.exe app.py
  goto :eof
)

if "%CHOICE%"=="2" (
  echo [SENTINEL] Starting Secured Edition on http://127.0.0.1:5000
  cd fixed_app
  ..\.venv\Scripts\python.exe app.py
  goto :eof
)

echo Invalid selection.
exit /b 1
