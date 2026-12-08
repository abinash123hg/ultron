# ULTRON

**Local-first personal assistant and daily technology-video production system.**

ULTRON uses Ollama for script drafting, SQLite for local history, RSS for research, Piper for Hindi narration, FFmpeg for MP4 assembly, and ComfyUI with a compatible video-diffusion model for genuine AI-generated clips.

## Features

- Local dashboard, SQLite history and RSS technology research
- Optional Ollama-powered script drafts
- Hindi narration with Piper
- Genuine text-to-video generation through a ComfyUI API workflow
- 9:16 MP4 assembly with narration and timed subtitles
- Conservative RAM/VRAM preflight before queuing ComfyUI generation
- Low-memory ComfyUI Windows launcher
- Video Studio review/approval queue
- Official YouTube OAuth and Instagram Graph API adapters
- Offline allowlisted Vosk voice commands
- Windows daily task scheduling
- Claude Code plugin with skills, slash commands and a media-engineering agent

## Quick start

1. Open a terminal in this repository.
2. Run `setup.bat`.
3. Run `run.bat`.
4. Open http://127.0.0.1:8765 and http://127.0.0.1:8765/studio.

## Low-memory setup for RTX 3050 6GB / 15.6GB RAM

The reported target PC has an NVIDIA RTX 3050 Laptop GPU with 6 GB VRAM and 15.6 GB system RAM. Previously reported free disk space was under 10 GB.

1. Install ComfyUI and a compatible, small/quantized video workflow only after checking its full disk/RAM/VRAM requirements.
2. Edit `start_comfyui_low_memory.bat` and set `COMFYUI_DIR` to your ComfyUI folder (or set it in the environment).
3. Run `start_comfyui_low_memory.bat`. It starts ComfyUI with `--lowvram --reserve-vram 1.5 --cache-none`.
4. Keep at least 3 GB system RAM and 1.25 GB free VRAM before asking ULTRON to queue a generation. The defaults are configurable through `ULTRON_MIN_FREE_RAM_GB` and `ULTRON_MIN_FREE_VRAM_GB` in `.env`.
5. Close other memory-heavy applications before generation.

ULTRON checks currently available RAM and NVIDIA VRAM immediately before queueing a ComfyUI job and refuses to start if the free-memory floors are not met. This is a **preflight safety check, not a hard operating-system memory cap**: model execution can still allocate more memory later, and no application can promise that a diffusion workflow will never exceed all available RAM/VRAM. Keep Windows pagefile/system protection enabled and do not run other heavy applications during generation.

The MP4 renderer uses a lower 720x1280, 24-fps export preset and limits FFmpeg worker threads to reduce CPU/RAM pressure. This affects final encoding, not the memory requirements of the diffusion model itself.

With 6 GB VRAM, 15.6 GB RAM and under 10 GB free disk, some video models will not fit or may be too slow. No model or five-minute render time is guaranteed. Do not download large model packs until storage and exact workflow requirements are verified.

## Where video generation runs

Claude Code is the workflow/orchestration interface; it is not itself a video-diffusion GPU. The actual video model must run on a machine or hosted GPU service that ULTRON can reach. The Claude Code plugin does not make Claude.ai chat or a Claude cloud session automatically provide a free GPU.

ULTRON integrates with the ComfyUI HTTP API. The adapter defaults to `http://127.0.0.1:8188`, meaning the same machine as the ULTRON process. A remote backend is only usable if you deliberately configure a reachable endpoint and secure it appropriately; the current adapter does not implement remote authentication. Do not expose an unauthenticated ComfyUI server to the public internet.

To configure a local ComfyUI backend:

1. Export a genuine workflow using **Save (API Format)**.
2. Save it as `workflows/comfyui_api_workflow.json`.
3. Set `ULTRON_VIDEO_BACKEND=comfyui`, `COMFYUI_URL`, `COMFYUI_PROMPT_NODE_ID` and any optional negative-prompt node settings in `.env`.
4. Start ComfyUI with the low-memory launcher, then start ULTRON. Render from Video Studio.

The checked-in `workflows/comfyui_api_workflow.example.json` is a placeholder, not a runnable workflow. Model weights are not bundled or downloaded automatically. The workflow must contain genuine video-generation nodes and a video output node.

## Hindi voice and MP4

Install FFmpeg/FFprobe and Piper separately. Download a Hindi Piper ONNX model whose license permits your use, then configure `PIPER_MODEL` in `.env`. No model weights are committed to Git.

## Daily automation

Run `install_daily_task.bat` to schedule daily research and draft creation. If the local Piper voice and selected video backend are configured, ULTRON can render a video into the local review queue. The scheduler does not publish unattended.

## Claude Code plugin

This repository contains a Claude Code plugin at its root. From the repository root, run `claude --plugin-dir .` to load the plugin for a Claude Code session. This requires Claude Code to be installed separately. The plugin can orchestrate work in its current execution environment, but the ComfyUI video backend and local media tools must also be available to that environment. It is not a plugin for the Claude.ai chat website and does not supply GPU compute.

## Publishing

YouTube requires a Google Cloud project, YouTube Data API v3 and OAuth consent. Uploads default to private. Instagram Reels require an eligible professional account, Meta permissions and a publicly accessible HTTPS video URL. See `STUDIO.md`.

## Security and rights

- Keep OAuth client files, tokens and `.env` out of Git.
- Use only video, image, voice and music assets you own or are licensed to use.
- Verify news claims and retain source credits.
- Require explicit per-video approval before publishing.
- Keep the dashboard bound to `127.0.0.1`; do not expose it publicly.

## Tests

Run `python -m unittest discover -s tests -v`.
