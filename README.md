# ULTRON

**A local-first personal AI assistant and daily technology-video production system for Windows.**

ULTRON is designed for modest hardware (starting with 8 GB RAM) and avoids paid AI inference APIs. It uses Ollama when available, SQLite for local state, RSS for news discovery, and FFmpeg for video assembly.

## Current status

This repository is an initial, safe foundation — not a finished autonomous publisher.

- Local dashboard and task runner
- Local SQLite task/history storage
- RSS-based AI/technology topic discovery
- Optional Ollama-powered English scripts
- Hindi narration integration point (Piper is optional)
- FFmpeg video assembly from user-provided media
- Windows Task Scheduler setup helper
- Publishing adapters are intentionally gated until the account owner configures official platform credentials and consent

## Requirements

- Windows 10/11
- Python 3.11+
- Optional: Ollama with a small model such as `qwen2.5:1.5b`
- Optional: FFmpeg on PATH
- Optional: Piper TTS and a compatible Hindi voice model

No paid AI API key is required. RSS discovery needs an internet connection. Local model inference and local video assembly can run on-device.

## Quick start

1. Open Command Prompt in this repository.
2. Create and activate a virtual environment:

   ```bat
   py -3 -m venv .venv
   .venv\Scripts\activate
   ```

3. Install dependencies:

   ```bat
   python -m pip install -r requirements.txt
   ```

4. Copy configuration:

   ```bat
   copy .env.example .env
   ```

5. Start ULTRON:

   ```bat
   python app.py
   ```

6. Open http://127.0.0.1:8765

## First milestone

Use **Research topics** to collect candidate stories, then **Generate script** to draft a short. Review factual claims and media rights before rendering or publishing.

## Publishing

YouTube publishing requires a Google Cloud project, YouTube Data API access, and OAuth consent. Instagram publishing requires an eligible professional account, Meta app permissions, and a media URL accessible to Meta. These are platform requirements, not paid AI APIs.

ULTRON does not bypass platform authentication, quotas, or publishing rules. Publishing remains disabled until credentials are deliberately configured. Keep tokens private and never commit them.

## Safety and rights

- Review news claims against original sources.
- Use media you created, licensed, or have permission to use.
- Do not automate engagement, spam, or platform-rule evasion.
- Start with a local draft/approval queue before enabling scheduled publishing.
- Never commit OAuth tokens, passwords, or personal account data.

## Roadmap

See [ROADMAP.md](ROADMAP.md) for staged implementation.
