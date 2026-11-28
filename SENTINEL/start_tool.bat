@echo off
setlocal
cd /d "%~dp0"

if not exist ".venv\Scripts\python.exe" (
  echo [SENTINEL] Virtual environment not found. Run: python -m venv .venv
  echo [SENTINEL] Then: .venv\Scripts\pip install -r requirements.txt
  exit /b 1
)

echo [SENTINEL] Starting assessment dashboard on http://127.0.0.1:5001
cd pentest_tool
..\.venv\Scripts\python.exe app.py
