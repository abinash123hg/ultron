"""High-level bridge from local ComfyUI video diffusion to ULTRON's narrated MP4."""
from __future__ import annotations
import re
from pathlib import Path
from comfyui_video import generate_video
from media_pipeline import render_short

def build_visual_prompt(topic: str, script: str) -> str:
    """Create a scene-oriented prompt without asking the video model to render text."""
    clean = re.sub(r"\s+", " ", script).strip()
    clean = re.sub(r"https?://\S+", "", clean)
    return (
        "Create a polished vertical 9:16 short-form technology explainer video. "
        f"Subject and story: {topic}. "
        f"Visual context: {clean[:1100]}. "
        "Show a coherent sequence of cinematic illustrative shots, clean modern technology visuals, "
        "natural motion, consistent subjects, professional lighting and smooth camera movement. "
        "No captions, no subtitles, no logos, no watermarks, no readable text. "
        "Compose important subjects in the center safe area for a vertical mobile video."
    )

def generate_and_render_short(script: str, title: str, output_file: str | Path, *,
                              workflow_path: str | Path,
                              base_url: str = "http://127.0.0.1:8188",
                              prompt_node_id: str = "",
                              prompt_input: str = "text",
                              negative_prompt_node_id: str = "",
                              negative_prompt_input: str = "text",
                              timeout_seconds: int = 1800,
                              clip_dir: str | Path = "output/generated-clips",
                              piper_exe: str = "piper",
                              piper_model: str = "",
                              ffmpeg_exe: str = "ffmpeg",
                              ffprobe_exe: str = "ffprobe") -> dict:
    clip = generate_video(
        build_visual_prompt(title, script), workflow_path, clip_dir,
        base_url=base_url, prompt_node_id=prompt_node_id,
        prompt_input=prompt_input,
        negative_prompt_node_id=negative_prompt_node_id,
        negative_prompt_input=negative_prompt_input,
        timeout_seconds=timeout_seconds,
    )
    rendered = render_short(
        script, title, output_file, piper_exe=piper_exe,
        piper_model=piper_model, ffmpeg_exe=ffmpeg_exe,
        ffprobe_exe=ffprobe_exe, background_video=str(clip),
    )
    rendered["video_backend"] = "comfyui_local_diffusion"
    rendered["generated_clip"] = str(clip.resolve())
    return rendered
