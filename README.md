# ULTRON

**Local-first personal assistant and daily technology-video production system.**

ULTRON uses Ollama for script drafting, SQLite for local history, RSS for research, Piper for Hindi narration, FFmpeg for MP4 assembly, and ComfyUI with a compatible video-diffusion model for genuine AI-generated clips.

## Features

- Local dashboard, SQLite history and RSS technology research
- Optional Ollama-powered script drafts
- Hindi narration with Piper
- Genuine text-to-video generation through a ComfyUI API workflow
- 9:16 MP4 assembly with narration and timed subtitles
- Video Studio review and approval queue
- Official YouTube OAuth and Instagram Graph API adapters
- Offline allowlisted Vosk voice commands
- Windows daily task scheduling
- Claude Code plugin with skills, slash commands and a media-engineering agent

## Quick start

1. Open a terminal in this repository.
2. Run `setup.bat`.
3. Run `run.bat`.
4. Open http://127.0.0.1:8765 and http://127.0.0.1:8765/studio.

## Where video generation runs

Claude Code is the workflow/orchestration interface; it is not itself a video-diffusion GPU. The actual video model must run on a machine or hosted GPU service that ULTRON can reach. The Claude Code plugin does not make Claude.ai chat or a Claude cloud session automatically provide a free GPU.

ULTRON currently integrates with a **ComfyUI HTTP API backend**. The adapter defaults to `http://127.0.0.1:8188`, which means the same machine as the ULTRON process. A remote backend is only usable if you deliberately configure a reachable endpoint and secure it appropriately; the current adapter does not implement remote authentication. Do not expose an unauthenticated ComfyUI server to the public internet.

To configure a local ComfyUI backend:

1. Install and start ComfyUI.
2. Install a video-generation workflow/model compatible with the actual GPU, VRAM, RAM and disk.
3. Export the workflow using **Save (API Format)**.
4. Save it as `workflows/comfyui_api_workflow.json`.
5. Set `ULTRON_VIDEO_BACKEND=comfyui`, `COMFYUI_URL`, `COMFYUI_PROMPT_NODE_ID` and any optional negative-prompt node settings in `.env`.
6. Start ComfyUI, then ULTRON. Render from Video Studio.

The checked-in `workflows/comfyui_api_workflow.example.json` is a placeholder, not a runnable workflow. Model weights are not bundled or downloaded automatically. A reachable ComfyUI server does not prove a video model is installed: the workflow must contain real video-generation nodes and a video output node.

### Hardware note for the currently reported PC

Reported hardware: **NVIDIA RTX 3050 Laptop GPU with 6 GB VRAM and 15.6 GB system RAM**. Available disk space was previously reported as under 10 GB. This is a tight configuration for modern text-to-video diffusion. No specific model or render time is guaranteed to work within 6 GB VRAM or finish in five minutes. Do not download large model packs until disk space and exact workflow requirements are checked.

ULTRON must report a missing/incompatible model rather than pretending a static background is AI-generated video. The lightweight template renderer is not AI video generation.

## Hindi voice and MP4

Install FFmpeg/FFprobe and Piper separately. Download a Hindi Piper ONNX model whose license permits your use, then configure `PIPER_MODEL` in `.env`. No model weights are committed to Git.

## Daily automation

Run `install_daily_task.bat` to schedule daily research and draft creation. If the local Piper voice and selected video backend are configured, ULTRON can render a video into the local review queue. The scheduler does not publish unattended.

## Claude Code plugin

This repository contains a Claude Code plugin at its root:

- `.claude-plugin/plugin.json`
- `skills/ultron-ai-video/SKILL.md`
- `skills/ultron-daily-shorts/SKILL.md`
- `skills/ultron-safe-publishing/SKILL.md`
- `commands/` and `agents/`

From the repository root, run `claude --plugin-dir .` to load the plugin for a Claude Code session. This requires Claude Code to be installed separately. The plugin can orchestrate work in the environment where Claude Code is running, but the ComfyUI video backend and local media tools must also be available to that environment. It is not a plugin for the Claude.ai chat website and does not supply GPU compute.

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
