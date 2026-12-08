# ULTRON

**Local-first personal assistant and daily technology-video production system for Windows.**

ULTRON uses Ollama for script drafting, SQLite for local history, RSS for research, Piper for Hindi narration, FFmpeg for MP4 assembly, and optionally ComfyUI with a locally installed video-diffusion model for genuine AI-generated clips.

## Features

- Local dashboard, SQLite history and RSS technology research
- Optional Ollama-powered script drafts
- Hindi narration with Piper
- Optional genuine text-to-video generation through a local ComfyUI API workflow
- 9:16 MP4 assembly with narration and timed subtitles
- Video Studio review and approval queue
- Official YouTube OAuth and Instagram Graph API adapters
- Offline allowlisted Vosk voice commands
- Windows daily task scheduling
- Claude Code plugin with skills, slash commands and a media-engineering agent

## Quick start

1. Open Command Prompt in this repository.
2. Run `setup.bat`.
3. Run `run.bat`.
4. Open http://127.0.0.1:8765 and http://127.0.0.1:8765/studio.

## Real AI video generation (optional local backend)

ULTRON now supports a local ComfyUI backend. ComfyUI runs on your PC; ULTRON sends a prompt to its local HTTP API, waits for the generated video, then adds Piper Hindi narration and captions with FFmpeg.

1. Install and start ComfyUI locally.
2. Install a compatible video-generation workflow/model that your exact GPU, VRAM, RAM and disk can support.
3. Export the workflow using **Save (API Format)**.
4. Save it as `workflows/comfyui_api_workflow.json` (the example JSON is only a placeholder).
5. Open the API workflow JSON and identify the text-prompt node ID and its input key.
6. Set `ULTRON_VIDEO_BACKEND=comfyui`, `COMFYUI_PROMPT_NODE_ID` and any optional negative-prompt node settings in your local `.env`.
7. Start ComfyUI, then start ULTRON. Render from Video Studio.

The adapter uses only the local ComfyUI endpoint; it does not call a paid generation API. The video model weights are not bundled or downloaded automatically. A reachable ComfyUI server alone does not mean a video model is installed: the workflow must include real video-generation nodes and a video output node.

**Hardware reality:** 8 GB system RAM and less than 10 GB free disk are severe constraints for modern text-to-video diffusion models. Your NVIDIA GPU model and VRAM are not yet known, so no specific diffusion model can honestly be guaranteed to run. Do not download multi-gigabyte model packs until you have checked the exact GPU/VRAM and remaining disk. When ComfyUI is not configured, the existing lightweight template renderer remains available, but it is not AI video generation.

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

From the repository root, run `claude --plugin-dir .` to load the local plugin for a Claude Code session. The `/ultron-create-short` command and ULTRON skills are then available. This requires Claude Code to be installed separately. It is not a plugin for the Claude.ai chat website.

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
