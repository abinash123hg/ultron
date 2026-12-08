# ULTRON Roadmap

## Implemented code
- [x] Local dashboard, SQLite and RSS research
- [x] Optional Ollama script generation
- [x] Windows daily task scheduling
- [x] Hindi narration adapter using Piper
- [x] Vertical MP4 renderer and timed captions using FFmpeg
- [x] Local ComfyUI API adapter for genuine video-diffusion workflows
- [x] Daily and Studio routes can select the ComfyUI backend
- [x] Video Studio review/approval UI
- [x] YouTube OAuth and Instagram Graph API adapters
- [x] Offline allowlisted voice command router
- [x] Claude Code plugin manifest, skills, commands and media agent

## Still requires local setup and end-to-end validation
- [ ] Install ComfyUI and a video-generation model compatible with the actual NVIDIA GPU/VRAM
- [ ] Export a real ComfyUI API workflow and configure prompt-node IDs
- [ ] Install FFmpeg, Piper and a licensed Hindi voice model
- [ ] Configure YouTube OAuth and Instagram professional-account publishing
- [ ] Run end-to-end video generation on the user's Windows PC

## Hardware
Target PC: 8 GB RAM, NVIDIA GPU (exact model/VRAM unknown), less than 10 GB free disk. Do not bundle model weights. Modern video-diffusion model packs may exceed the available disk and memory. Do not promise a specific model will run until GPU/VRAM is identified.

## Safety and rights
- No paid AI inference APIs for local generation.
- No credential scraping or platform-rule bypass.
- Public publishing requires explicit per-video approval.
- Use only properly licensed model weights, footage, voice and music.
