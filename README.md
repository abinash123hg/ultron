# ULTRON

**A local-first personal assistant and daily technology-video production system for Windows.**

ULTRON is designed for modest hardware (starting with 8 GB RAM) and avoids paid AI inference APIs. It uses Ollama when available, SQLite for local state, RSS for news discovery, Piper for Hindi narration, and FFmpeg for vertical MP4 assembly.

## Features

- Local dashboard and SQLite history
- RSS technology-news research
- Optional Ollama-powered script drafts
- Hindi narration through a separately installed Piper voice model
- 9:16 MP4 rendering with timed subtitles through FFmpeg
- Studio page for reviewing drafts, rendering, approval and publishing actions
- YouTube Data API OAuth upload adapter (private by default)
- Instagram Graph API Reels adapter (requires a publicly reachable HTTPS MP4 URL)
- Optional offline Vosk voice-command listener with a strict allowlist
- Windows daily task scheduling

## Requirements

- Windows 10/11 and Python 3.11+
- Optional Ollama with a small model such as qwen2.5:1.5b
- FFmpeg and FFprobe on PATH
- Piper executable and a compatible Hindi ONNX voice model
- Optional Vosk model and sounddevice for microphone commands

No paid AI inference API is required. RSS research and platform publishing need internet access. TTS and video rendering are local. Model files and optional publishing dependencies are not bundled to conserve disk space.

## Quick start

1. Open Command Prompt in this repository.
2. Run setup.bat.
3. Run run.bat.
4. Open http://127.0.0.1:8765 for the dashboard.
5. Open http://127.0.0.1:8765/studio for video production and publishing controls.

## Video production setup

Read STUDIO.md. Install FFmpeg and Piper, download a Hindi voice model whose license permits your use, then set PIPER_MODEL in your local .env. Generate a script with a HINDI VOICEOVER section. The Studio page can render a 1080x1920 MP4 and SRT captions. Without a user-supplied background video it uses a generated grid background; no copyrighted music or stock footage is bundled.

## Daily automation

Run install_daily_task.bat to schedule a daily 9:00 AM research and draft job. If Piper, its Hindi model and FFmpeg are configured, the daily job also renders an MP4 and places it in the local review queue. It does not publish unattended.

## Publishing

YouTube requires a Google Cloud project, YouTube Data API v3 and OAuth consent. ULTRON uploads privately by default; a different visibility setting requires an explicit per-video approval.

Instagram Reels require an eligible professional account, Meta permissions and an HTTPS media URL that Meta can fetch. A local file path or localhost URL is not enough. See STUDIO.md.

Platform account age, eligibility and developer requirements still apply. ULTRON does not bypass authentication, quotas or platform rules.

## Security and media rights

- Keep OAuth client files, tokens and .env out of Git.
- Use only videos, images, voices and music that you own or are licensed to use.
- Verify news claims and preserve source credits.
- Public posting is never triggered by the daily scheduler; review and approve each video.
- The local dashboard binds to 127.0.0.1 by default. Do not expose it to the public internet.

## Tests

Run: python -m unittest discover -s tests -v
