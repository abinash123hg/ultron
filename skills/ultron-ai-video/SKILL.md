---
name: ultron-ai-video
description: Generate vertical AI videos for ULTRON using a locally running ComfyUI video diffusion workflow, then add Hindi narration, captions and MP4 export. Use when asked to create Shorts, Reels, text-to-video, image-to-video or AI video.
---

# ULTRON AI Video

1. Read the project's README.md and STUDIO.md first.
2. Check local ComfyUI health at http://127.0.0.1:8188/system_stats.
3. Confirm the configured API workflow JSON exists and its prompt-node ID/input key are correct.
4. Never claim a real video diffusion model is installed merely because ComfyUI is reachable. The workflow must contain actual video-generation nodes and a video output node.
5. Use the ULTRON local ComfyUI adapter to queue the prompt, wait for completion, and save the generated clip under output/.
6. Generate Hindi narration with the configured local Piper voice and burn timed captions using FFmpeg.
7. Review the resulting MP4 dimensions, duration, audio stream and output file size.
8. Never upload or publish automatically. Require the user's explicit approval for each video.
9. If the model cannot fit the available RAM/VRAM/disk, explain the constraint and do not silently substitute a static background while calling it AI video.
10. Respect licenses for model weights, voice models, images, video and audio.
