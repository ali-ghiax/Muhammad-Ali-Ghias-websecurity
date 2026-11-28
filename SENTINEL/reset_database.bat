@echo off
setlocal
cd /d "%~dp0"

if not exist ".venv\Scripts\python.exe" (
  echo [SENTINEL] Virtual environment not found. Run: python -m venv .venv
  exit /b 1
)

echo.
echo WARNING: This resets laboratory portal user databases only.
echo Assessment evidence in pentest_tool\security_results.db is preserved.
echo.
set /p CONFIRM=Type YES to continue: 
if /I not "%CONFIRM%"=="YES" (
  echo Cancelled.
  exit /b 0
)

echo [SENTINEL] Resetting learning portal users...
cd vulnerable_app
..\.venv\Scripts\python.exe seed.py --reset
cd ..

echo [SENTINEL] Resetting secured portal users...
cd fixed_app
..\.venv\Scripts\python.exe seed.py --reset
cd ..

echo [SENTINEL] Portal databases reset complete. Evidence database untouched.
