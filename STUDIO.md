# ULTRON Studio

## Video generation architecture

Claude Code can orchestrate ULTRON commands and inspect project files. It does not supply a free text-to-video GPU. The actual diffusion model must run on a computer or hosted GPU backend reachable by ULTRON.

ULTRON currently uses the ComfyUI HTTP API:

- Set `ULTRON_VIDEO_BACKEND=comfyui`.
- Set `COMFYUI_URL` to the ComfyUI API endpoint (default: `http://127.0.0.1:8188`).
- Export a genuine video workflow with **Save (API Format)** to `workflows/comfyui_api_workflow.json`.
- Set `COMFYUI_PROMPT_NODE_ID` and `COMFYUI_PROMPT_INPUT` in `.env`.
- Optionally set the negative prompt node ID/input.
- ULTRON queues the workflow through `POST /prompt`, polls local history, downloads the generated video from `/view`, and passes it to the Piper/FFmpeg pipeline.
- The workflow must produce a video output node. Image-only workflows are not treated as video generation.

The checked-in `workflows/comfyui_api_workflow.example.json` is a placeholder, not a runnable workflow. Export a real API-format workflow.

### Remote/Claude execution

A remote ComfyUI endpoint may be configured only when it is reachable from the environment running ULTRON. The current adapter does not implement API-key authentication or secure remote transport. Do not expose a bare ComfyUI port to the public internet. A Claude Code cloud workspace does not automatically have access to your PC's localhost, GPU, model files, or installed FFmpeg/Piper tools.

## Hardware constraints

Currently reported PC: NVIDIA RTX 3050 Laptop GPU with 6 GB VRAM and 15.6 GB system RAM; previously reported free disk was under 10 GB. These resources do not guarantee compatibility with a modern video-diffusion workflow. Check the model's exact VRAM, RAM, disk and license requirements before installing. A 5-minute generation target cannot be promised.

No video model is bundled. ULTRON must report a missing/incompatible model rather than silently using a static background while calling it AI video.

## Hindi narration

Install Piper and FFmpeg locally. Configure `PIPER_EXE`, `PIPER_MODEL`, `FFMPEG_EXE` and `FFPROBE_EXE`. Model licensing is the user's responsibility.

## YouTube

Enable YouTube Data API v3, create Desktop OAuth credentials and save the downloaded JSON as `client_secrets.json` (ignored by Git). Install optional packages from `requirements-publishing.txt`. Uploads default to private.

## Instagram Reels

Requires an eligible professional account, Meta app permissions and an HTTPS MP4 URL reachable by Meta. A local path or localhost URL is not fetchable by Meta.

## Claude Code plugin

Run `claude --plugin-dir .` from the repository root. Skills are in `skills/`, slash commands in `commands/`, and the specialist agent in `agents/`. The plugin works with Claude Code, not as an installable extension inside the Claude.ai chat UI. It orchestrates tools in its current execution environment; it does not provide video-generation compute.
