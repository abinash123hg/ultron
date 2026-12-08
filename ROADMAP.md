# ULTRON Roadmap

## Implemented foundation
- [x] Local dashboard, SQLite and RSS research
- [x] Optional Ollama script generation
- [x] Windows daily task scheduling
- [x] Hindi narration adapter using Piper
- [x] Vertical MP4 renderer and timed SRT captions using FFmpeg
- [x] Studio UI for draft selection, rendering and approval
- [x] YouTube Data API OAuth upload adapter
- [x] Instagram Graph API Reels adapter with public HTTPS media URL requirement
- [x] Offline allowlisted voice command router and Vosk listener
- [x] GitHub Actions tests

## Remaining deployment requirements
- [ ] Install FFmpeg and Piper on the user's Windows PC
- [ ] Download a Hindi Piper ONNX voice model and review its license
- [ ] Configure Google OAuth Desktop credentials for YouTube
- [ ] Configure Meta app permissions and HTTPS media hosting for Instagram
- [ ] Run full end-to-end tests on the user's PC with actual local models

## Hardware constraints

Target: Windows with 8 GB RAM and less than 10 GB free disk. Keep model files optional and outside Git. Do not bundle large models. Use local voice synthesis and FFmpeg instead of a large text-to-video model.

## Safety and rights

- No paid AI inference APIs.
- No credential scraping or browser-cookie extraction.
- No platform-rule bypass or fake engagement.
- Public posting requires explicit per-video approval.
- No unlicensed music, footage, images or voice models.
