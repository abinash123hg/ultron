@echo off
setlocal
cd /d "%~dp0"
echo [ULTRON] Checking Python...
py -3 --version
if errorlevel 1 (
  echo Python 3.11 or newer is required. Install from https://www.python.org/downloads/windows/
  pause
  exit /b 1
)
if not exist ".venv\Scripts\python.exe" (
  py -3 -m venv .venv
  if errorlevel 1 exit /b 1
)
call ".venv\Scripts\activate.bat"
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
if not exist ".env" copy ".env.example" ".env" >nul
if not exist "data" mkdir data
if not exist "output" mkdir output
echo.
echo [ULTRON] Setup complete.
echo Next: run run.bat, then open http://127.0.0.1:8765
pause
