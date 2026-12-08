"""Local ComfyUI API adapter for genuine diffusion-based video generation."""
from __future__ import annotations
import json, os, time, urllib.parse, urllib.request
from pathlib import Path
from typing import Any
from resource_guard import check_resource_budget

def _request(base: str, path: str, payload: dict | None = None, timeout: int = 60) -> dict:
    data = json.dumps(payload).encode() if payload is not None else None
    req = urllib.request.Request(
        base.rstrip("/") + path, data=data,
        headers={"Content-Type":"application/json"} if data is not None else {},
        method="POST" if data is not None else "GET",
    )
    with urllib.request.urlopen(req, timeout=timeout) as response:
        return json.loads(response.read().decode("utf-8"))

def check_comfyui(base_url: str = "http://127.0.0.1:8188") -> dict:
    try:
        data = _request(base_url, "/system_stats", timeout=8)
        return {"available": True, "system": data}
    except Exception as exc:
        return {"available": False, "error": str(exc)}

def _find_video(outputs: dict[str, Any]) -> dict:
    for node_id, output in outputs.items():
        for kind in ("videos", "gifs"):
            entries = output.get(kind, []) if isinstance(output, dict) else []
            for item in entries:
                if item.get("filename"):
                    return {"node_id": node_id, **item}
    raise RuntimeError("ComfyUI finished but no video/gif output was found. Ensure the workflow ends with a video Save node.")

def generate_video(prompt: str, workflow_path: str | Path, output_dir: str | Path, *,
                   base_url: str = "http://127.0.0.1:8188",
                   prompt_node_id: str = "", prompt_input: str = "text",
                   negative_prompt_node_id: str = "", negative_prompt_input: str = "text",
                   negative_prompt: str = "blurry, low quality, distorted text, watermark",
                   timeout_seconds: int = 1800) -> Path:
    workflow_file = Path(workflow_path)
    if not workflow_file.is_file():
        raise RuntimeError(f"ComfyUI API workflow JSON not found: {workflow_file}")
    workflow = json.loads(workflow_file.read_text(encoding="utf-8"))
    if not isinstance(workflow, dict) or not workflow:
        raise ValueError("Workflow must be a non-empty ComfyUI API-format JSON object.")
    if not prompt_node_id:
        raise RuntimeError("Set COMFYUI_PROMPT_NODE_ID to the text prompt node in your API workflow.")
    node = workflow.get(str(prompt_node_id))
    if not isinstance(node, dict) or not isinstance(node.get("inputs"), dict):
        raise ValueError(f"Prompt node {prompt_node_id!r} is missing from the workflow.")
    if prompt_input not in node["inputs"]:
        raise ValueError(f"Prompt input {prompt_input!r} not found in node {prompt_node_id}.")
    node["inputs"][prompt_input] = prompt
    if negative_prompt_node_id:
        neg = workflow.get(str(negative_prompt_node_id))
        if not isinstance(neg, dict) or not isinstance(neg.get("inputs"), dict):
            raise ValueError(f"Negative prompt node {negative_prompt_node_id!r} is missing.")
        if negative_prompt_input not in neg["inputs"]:
            raise ValueError(f"Negative prompt input {negative_prompt_input!r} not found.")
        neg["inputs"][negative_prompt_input] = negative_prompt

    # Refuse to queue a heavy model when free system RAM/VRAM is already low.\n    check_resource_budget(\n        min_free_ram_gb=float(os.getenv("ULTRON_MIN_FREE_RAM_GB", "3.0")),\n        min_free_vram_gb=float(os.getenv("ULTRON_MIN_FREE_VRAM_GB", "1.25")),\n    )\n    queued = _request(base_url, "/prompt", {"prompt": workflow}, timeout=30)
    prompt_id = queued.get("prompt_id")
    if not prompt_id:
        raise RuntimeError(f"ComfyUI did not return prompt_id: {queued}")
    deadline = time.monotonic() + max(60, min(timeout_seconds, 7200))
    history: dict = {}
    while time.monotonic() < deadline:
        time.sleep(3)
        history = _request(base_url, "/history/" + urllib.parse.quote(prompt_id), timeout=20)
        record = history.get(prompt_id, {})
        if record.get("status", {}).get("status_str") == "error":
            raise RuntimeError("ComfyUI workflow failed: " + json.dumps(record.get("status", {}))[:2000])
        outputs = record.get("outputs", {})
        if outputs:
            break
    else:
        raise TimeoutError(f"ComfyUI generation timed out. prompt_id={prompt_id}")
    item = _find_video(outputs)
    query = urllib.parse.urlencode({
        "filename": item["filename"],
        "subfolder": item.get("subfolder", ""),
        "type": item.get("type", "output"),
    })
    req = urllib.request.Request(base_url.rstrip("/") + "/view?" + query)
    with urllib.request.urlopen(req, timeout=120) as response:
        raw = response.read()
    suffix = Path(item["filename"]).suffix or ".mp4"
    if suffix.lower() not in {".mp4", ".webm", ".mov", ".mkv", ".gif"}:
        raise RuntimeError(f"ComfyUI output is not a recognized video format: {suffix}")
    target_dir = Path(output_dir); target_dir.mkdir(parents=True, exist_ok=True)
    destination = target_dir / f"comfy-{prompt_id}{suffix}"
    destination.write_bytes(raw)
    if destination.stat().st_size < 1024:
        destination.unlink(missing_ok=True)
        raise RuntimeError("ComfyUI returned an empty or invalid video.")
    return destination

def mux_narration(video_path: str | Path, audio_path: str | Path, output_path: str | Path,
                  ffmpeg: str = "ffmpeg", ffprobe: str = "ffprobe", subtitles_path: str | Path | None = None) -> dict:
    import subprocess, shutil
    ffmpeg_bin = shutil.which(ffmpeg) or (ffmpeg if Path(ffmpeg).is_file() else None)
    ffprobe_bin = shutil.which(ffprobe) or (ffprobe if Path(ffprobe).is_file() else None)
    if not ffmpeg_bin or not ffprobe_bin:
        raise RuntimeError("FFmpeg and FFprobe must be installed and available on PATH.")
    def run(args):
        result = subprocess.run(args, capture_output=True, text=True)
        if result.returncode: raise RuntimeError((result.stderr or result.stdout)[-2000:])
        return result.stdout.strip()
    duration = float(run([ffprobe_bin,"-v","error","-show_entries","format=duration","-of","default=noprint_wrappers=1:nokey=1",str(audio_path)]))
    vf = "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920"
    if subtitles_path:
        sub = str(Path(subtitles_path).resolve()).replace("\\","/").replace(":","\\:")
        vf += f",subtitles='{sub}':force_style='FontName=Arial,FontSize=22,PrimaryColour=&H00FFFFFF,OutlineColour=&H00101010,BorderStyle=1,Outline=2,Shadow=1,MarginV=170'"
    dest = Path(output_path); dest.parent.mkdir(parents=True, exist_ok=True)
    run([ffmpeg_bin,"-y","-stream_loop","-1","-i",str(video_path),"-i",str(audio_path),
         "-t",f"{duration:.2f}","-vf",vf,"-map","0:v:0","-map","1:a:0","-c:v","libx264",
         "-preset","ultrafast","-pix_fmt","yuv420p","-r","30","-c:a","aac","-b:a","128k",
         "-movflags","+faststart",str(dest)])
    if not dest.exists() or dest.stat().st_size < 1024: raise RuntimeError("FFmpeg did not produce a valid MP4.")
    return {"video_path":str(dest.resolve()),"duration_seconds":round(duration,2),"resolution":"1080x1920","format":"mp4"}
