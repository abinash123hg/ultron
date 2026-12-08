---
name: ultron-daily-shorts
description: Operate ULTRON's local daily technology-news-to-Shorts workflow, including RSS research, source-grounded script drafting, video rendering, review queues and Windows scheduling. Use when asked to automate daily AI news or technology Shorts.
---

# ULTRON Daily Shorts

1. Use RSS sources configured in .env and preserve source URLs in the script.
2. Generate a concise script with a clear HOOK, ENGLISH ON-SCREEN SCRIPT, HINDI VOICEOVER, FACTS TO VERIFY and SOURCE LINKS.
3. Do not invent dates, product releases, benchmark numbers or quotes. Mark uncertain facts for review.
4. Render a real AI video only when a configured local ComfyUI workflow and model are available. Otherwise mark the render as blocked; do not label a template background as generated video.
5. Save all drafts and MP4s locally in output/ and register them in the SQLite review queue.
6. Windows scheduling may research and render, but must never publish publicly without explicit per-video user approval.
7. Avoid duplicate stories and retain source attribution.
