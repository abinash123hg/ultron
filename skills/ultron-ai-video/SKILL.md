---
name: ultron-ai-video
description: Generate vertical AI videos for ULTRON using an available ComfyUI video diffusion backend, then add Hindi narration, captions and MP4 export. Use when asked to create Shorts, Reels, text-to-video or image-to-video.
---

# ULTRON AI Video

1. Read the project's README.md and STUDIO.md first.
2. Identify the environment where Claude Code and ULTRON are running. Do not assume Claude.ai chat or a cloud workspace can access the user's PC.
3. Check the configured ComfyUI endpoint health at `{COMFYUI_URL}/system_stats` (default `http://127.0.0.1:8188/system_stats`).
4. Confirm the configured API workflow JSON exists and its prompt-node ID/input key are correct.
5. Confirm the workflow contains genuine video-generation nodes and a video output node. A placeholder JSON or image-only workflow is not sufficient.
6. Never claim a real video diffusion model is installed merely because ComfyUI is reachable.
7. Use the ULTRON ComfyUI adapter to queue the prompt, wait for completion, and save the generated clip under output/.
8. Generate Hindi narration with the configured Piper voice and burn timed captions using FFmpeg.
9. Review the resulting MP4 dimensions, duration, audio stream and output file size.
10. Never upload or publish automatically. Require the user's explicit approval for each video.
11. If the model cannot fit available RAM/VRAM/disk, or the backend is unreachable from the current execution environment, explain the blocker and stop. Do not fake video with a static background.
12. Do not promise a render duration before benchmarking the actual model and hardware.
13. Respect licenses for model weights, voice models, images, video and audio.
