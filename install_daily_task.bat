@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  echo Run setup.bat first.
  pause
  exit /b 1
)
schtasks /Create /F /SC DAILY /ST 09:00 /TN "ULTRON Daily Draft" /TR "\"%~dp0daily_run.bat\""
if errorlevel 1 (
  echo Could not create the scheduled task. Try running this file as your Windows user.
  pause
  exit /b 1
)
echo Scheduled: ULTRON will research and create one local script draft daily at 09:00.
echo This task does NOT publish videos.
pause
