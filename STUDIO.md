# ULTRON Studio

## Low-memory target configuration

Target hardware reported by the user: NVIDIA RTX 3050 Laptop GPU (6 GB VRAM), 15.6 GB system RAM, and under 10 GB free disk at last check.

- Start ComfyUI using `start_comfyui_low_memory.bat`.
- The launcher uses `--lowvram --reserve-vram 1.5 --cache-none`.
- Before queuing a video job, ULTRON checks available system RAM and NVIDIA free VRAM.
- Defaults: at least 3.0 GB available system RAM and 1.25 GB free VRAM. Tune with `ULTRON_MIN_FREE_RAM_GB` and `ULTRON_MIN_FREE_VRAM_GB`.
- If either floor is not met, ULTRON stops before queueing and explains the memory shortage.
- Final MP4 encoding uses 720x1280 at 24 fps with two FFmpeg threads and one filter thread.

**Important:** these checks and launch flags reduce risk; they are not hard memory quotas. A model/workflow can allocate additional memory after it starts. Do not run other heavy applications, keep Windows virtual memory/pagefile enabled, and stop if Windows becomes unstable. A strict promise that total use can never exceed 15.6 GB cannot be made by this Python preflight alone.

The small free-disk budget is a separate blocker. Video model weights, ComfyUI dependencies and temporary clips can exceed 10 GB. Check full model size before downloading. ULTRON does not bundle model weights.

## Video generation architecture

Claude Code can orchestrate ULTRON commands and inspect project files. It does not supply a free text-to-video GPU. The actual diffusion model must run on a computer or hosted GPU backend reachable by ULTRON.

ULTRON uses the ComfyUI HTTP API. Export a genuine video workflow with **Save (API Format)** to `workflows/comfyui_api_workflow.json`, then set `COMFYUI_PROMPT_NODE_ID` and `COMFYUI_PROMPT_INPUT` in `.env`. The workflow must produce a video output node. The checked-in example JSON is a placeholder, not a runnable workflow.

The current adapter defaults to `http://127.0.0.1:8188`. A remote endpoint must be reachable from the environment running ULTRON. The adapter does not implement API-key authentication; do not expose a bare ComfyUI port to the public internet.

## Hindi narration

Install Piper and FFmpeg locally. Configure `PIPER_EXE`, `PIPER_MODEL`, `FFMPEG_EXE` and `FFPROBE_EXE`. Model licensing is the user's responsibility.

## Publishing

YouTube requires YouTube Data API v3 and OAuth consent; uploads default to private. Instagram Reels require an eligible professional account, Meta permissions and an HTTPS MP4 URL reachable by Meta. A local path or localhost URL is not fetchable by Meta.

## Claude Code plugin

Run `claude --plugin-dir .` from the repository root. The plugin orchestrates tools in its current execution environment; it does not provide video-generation compute or access the user's PC unless that environment can reach it.
