# ULTRON Studio

## Local video diffusion backend

ULTRON can generate the visual clip through a local ComfyUI server and then add Hindi narration/captions using Piper and FFmpeg.

- Set `ULTRON_VIDEO_BACKEND=comfyui`.
- Start ComfyUI at the configured `COMFYUI_URL` (default `http://127.0.0.1:8188`).
- Export a genuine video workflow with **Save (API Format)** to `workflows/comfyui_api_workflow.json`.
- Set `COMFYUI_PROMPT_NODE_ID` and `COMFYUI_PROMPT_INPUT` in `.env`.
- Optionally set the negative prompt node ID/input.
- ULTRON queues the workflow through `POST /prompt`, polls local history, downloads the generated video from `/view`, and passes it to the existing Piper/FFmpeg pipeline.
- The workflow must produce a video output node. Image-only workflows are not treated as video generation.

The checked-in `workflows/comfyui_api_workflow.example.json` is a placeholder to explain the expected setup; it is not a runnable workflow. Export your own compatible workflow.

## Resource constraints

No video model is bundled. Check GPU model, dedicated VRAM, available system RAM and disk before downloading weights. 8 GB system RAM and less than 10 GB free disk may be insufficient for current video diffusion models. ULTRON must report a missing/incompatible model rather than pretending a static background is AI-generated video.

## Hindi narration

Install Piper and FFmpeg locally. Configure `PIPER_EXE`, `PIPER_MODEL`, `FFMPEG_EXE` and `FFPROBE_EXE`. Model licensing is the user's responsibility.

## YouTube

Enable YouTube Data API v3, create Desktop OAuth credentials and save the downloaded JSON as `client_secrets.json` (ignored by Git). Install optional packages from `requirements-publishing.txt`. Uploads default to private.

## Instagram Reels

Requires an eligible professional account, Meta app permissions and an HTTPS MP4 URL reachable by Meta. A local path or localhost URL is not fetchable by Meta.

## Claude Code plugin

Run `claude --plugin-dir .` from the repository root. Skills are in `skills/`, slash commands in `commands/`, and the specialist agent in `agents/`. The plugin works with Claude Code, not as an installable extension inside the Claude.ai chat UI.
