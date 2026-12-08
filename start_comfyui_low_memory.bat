@echo off
setlocal
REM Start ComfyUI with conservative VRAM/cache settings for low-memory PCs.
REM Edit COMFYUI_DIR if your ComfyUI folder is elsewhere.
if "%COMFYUI_DIR%"=="" set "COMFYUI_DIR=C:\ComfyUI"
cd /d "%COMFYUI_DIR%"
if not exist "main.py" (
  echo [ULTRON] ComfyUI main.py was not found at "%COMFYUI_DIR%".
  echo Set COMFYUI_DIR to your actual ComfyUI installation folder.
  pause
  exit /b 1
)
echo [ULTRON] Starting ComfyUI in low-VRAM mode.
echo [ULTRON] This improves fit but does NOT enforce a hard RAM limit.
python main.py --lowvram --reserve-vram 1.5 --cache-none
pause
