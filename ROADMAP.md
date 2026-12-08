# ULTRON Roadmap

## Phase 1 — Local foundation
- [x] Local-only dashboard bound to loopback by default
- [x] SQLite task and research storage
- [x] RSS topic discovery
- [x] Optional local Ollama script generation
- [x] No paid inference API dependency

## Phase 2 — Production
- [ ] Piper Hindi narration adapter with model/license checks
- [ ] FFmpeg vertical video renderer and caption templates
- [ ] Local media library with attribution/license notes
- [ ] Automated quality checks and preview workflow

## Phase 3 — Scheduling
- [ ] Daily Windows Task Scheduler integration
- [ ] Retry policy, logs, and duplicate-topic prevention
- [ ] Configurable publishing calendar

## Phase 4 — Official publishing
- [ ] YouTube Data API OAuth integration
- [ ] Instagram Graph API integration for eligible professional accounts
- [ ] Explicit account-owner consent and credential validation
- [ ] Dry-run mode, upload status, and failure recovery

## Hardware constraints

The initial target is Windows with 8 GB RAM and less than 10 GB free disk. Keep the base install small, avoid bundling models, and download only one small local model when storage is confirmed. Video generation should use FFmpeg and user-owned/licensed media rather than a large local text-to-video model.

## Non-goals

- No paid AI inference APIs
- No credential scraping or browser-cookie extraction
- No platform-rule bypass or fake engagement
- No automatic use of unlicensed music, footage, or images
