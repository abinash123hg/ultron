# ULTRON Roadmap

## Implemented code (not a claim of end-to-end local validation)
- [x] Local dashboard, SQLite and RSS research
- [x] Optional Ollama script generation
- [x] Windows daily task scheduling
- [x] Hindi narration adapter using Piper
- [x] Vertical MP4 renderer and timed captions using FFmpeg
- [x] ComfyUI HTTP API adapter for video workflows
- [x] Daily and Studio routes can select the ComfyUI backend
- [x] Video Studio review/approval UI
- [x] YouTube OAuth and Instagram Graph API adapters
- [x] Offline allowlisted voice command router
- [x] Claude Code plugin manifest, skills, commands and media agent

## Still requires setup and end-to-end validation
- [ ] Install ComfyUI and a compatible video-generation model on an accessible GPU host
- [ ] Export and test a real ComfyUI API workflow with configured prompt-node IDs
- [ ] Install FFmpeg, Piper and a licensed Hindi voice model in the environment running ULTRON
- [ ] Configure YouTube OAuth and Instagram professional-account publishing
- [ ] Run and inspect a complete generated MP4 from source prompt through final render
- [ ] Validate remote backend security before supporting hosted ComfyUI deployments

## Reported target PC
- NVIDIA RTX 3050 Laptop GPU, 6 GB VRAM
- 15.6 GB system RAM
- Previously reported free disk: under 10 GB

These resources do not guarantee compatibility with current video-diffusion models. Do not promise a particular model, render speed, or 5-minute completion time without a successful benchmark on the target environment. Do not bundle model weights in Git.

## Execution boundary
Claude Code is an orchestration interface, not a free video-generation GPU. The ComfyUI model must run in the same environment as ULTRON or on a properly secured reachable host. A Claude cloud workspace cannot automatically access a user's PC localhost, GPU or model files.

## Safety and rights
- No paid AI inference APIs are required for the local ComfyUI path.
- No credential scraping or platform-rule bypass.
- Public publishing requires explicit per-video approval.
- Use only properly licensed model weights, footage, voice and music.
