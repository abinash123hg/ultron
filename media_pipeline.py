"""Local Hindi TTS + vertical MP4 rendering. Requires Piper and FFmpeg installed separately."""
from __future__ import annotations
import re, shutil, subprocess, tempfile
from pathlib import Path

def extract_hindi_voiceover(script: str) -> str:
    patterns = [
        r"(?im)^\s*(?:#{1,6}\s*)?(?:HINDI\s+VOICEOVER|HINDI\s+NARRATION|VOICEOVER\s*\(HINDI\))\s*:?\s*$",
        r"(?im)^\s*(?:#{1,6}\s*)?हिंदी\s+(?:वॉइसओवर|नरेशन)\s*:?\s*$",
    ]
    match = None
    for pattern in patterns:
        match = re.search(pattern, script)
        if match:
            break
    if not match:
        hindi = re.findall(r"[\u0900-\u097F][^\n]+", script)
        if hindi:
            return " ".join(x.strip() for x in hindi)
        raise ValueError("No Hindi voiceover section found.")
    tail = script[match.end():]
    stop = re.search(r"(?im)^\s*(?:#{1,6}\s*)?(?:FACTS TO VERIFY|SOURCE LINKS|ENGLISH ON-SCREEN SCRIPT|HOOK|NOTES)\b.*$", tail)
    text = tail[:stop.start()] if stop else tail
    text = re.sub(r"(?m)^\s*[-*•]\s*", "", text)
    text = re.sub(r"\s+", " ", text).strip()
    if not text:
        raise ValueError("Hindi voiceover section is empty.")
    return text

def _run(command: list[str], input_text: str | None = None) -> str:
    result = subprocess.run(command, input=input_text, text=True, capture_output=True, check=False)
    if result.returncode:
        raise RuntimeError((result.stderr or result.stdout or "Command failed").strip()[-2500:])
    return result.stdout.strip()

def _duration(ffprobe: str, audio: Path) -> float:
    raw = _run([ffprobe, "-v", "error", "-show_entries", "format=duration",
                "-of", "default=noprint_wrappers=1:nokey=1", str(audio)])
    return max(2.0, float(raw))

def _srt_time(seconds: float) -> str:
    ms = int(max(0, seconds) * 1000)
    h, ms = divmod(ms, 3600000); m, ms = divmod(ms, 60000); s, ms = divmod(ms, 1000)
    return f"{h:02}:{m:02}:{s:02},{ms:03}"

def build_srt(title: str, narration: str, duration: float) -> str:
    sentences = [s.strip() for s in re.split(r"(?<=[।!?])\s*", narration) if s.strip()] or [narration]
    weights = [max(1, len(s)) for s in sentences]
    total, cursor = sum(weights), 0.25
    lines = [f"1\n{_srt_time(0)} --> {_srt_time(min(2.8, duration))}\n{{\\an8}}{title[:90]}\n"]
    for index, (sentence, weight) in enumerate(zip(sentences, weights), start=2):
        end = min(duration, cursor + max(1.0, (duration - 0.4) * weight / total))
        lines.append(f"{index}\n{_srt_time(cursor)} --> {_srt_time(end)}\n{{\\an2}}{sentence}\n")
        cursor = end
    return "\n".join(lines)

def render_short(script: str, title: str, output_file: str | Path, *,
                 piper_exe: str = "piper", piper_model: str = "",
                 ffmpeg_exe: str = "ffmpeg", ffprobe_exe: str = "ffprobe",
                 background_video: str = "") -> dict:
    piper = shutil.which(piper_exe) if not Path(piper_exe).is_file() else piper_exe
    ffmpeg = shutil.which(ffmpeg_exe) if not Path(ffmpeg_exe).is_file() else ffmpeg_exe
    ffprobe = shutil.which(ffprobe_exe) if not Path(ffprobe_exe).is_file() else ffprobe_exe
    if not piper: raise RuntimeError("Piper executable not found. Set PIPER_EXE.")
    if not ffmpeg or not ffprobe: raise RuntimeError("FFmpeg/FFprobe not found. Install FFmpeg and add it to PATH.")
    if not piper_model or not Path(piper_model).is_file(): raise RuntimeError("Hindi Piper ONNX model not found. Set PIPER_MODEL.")
    narration = extract_hindi_voiceover(script)
    destination = Path(output_file).resolve(); destination.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="ultron-render-") as temp:
        tempdir = Path(temp); wav = tempdir / "narration.wav"; srt = tempdir / "captions.srt"
        _run([str(piper), "--model", str(Path(piper_model).resolve()), "--output_file", str(wav)], narration)
        duration = _duration(str(ffprobe), wav)
        srt.write_text(build_srt(title, narration, duration), encoding="utf-8-sig")
        subpath = str(srt).replace("\\", "/").replace(":", r"\:")
        subfilter = f"subtitles='{subpath}':force_style='FontName=Arial,FontSize=18,PrimaryColour=&H00FFFFFF,OutlineColour=&H00101010,BorderStyle=1,Outline=2,Shadow=1,MarginV=170'"
        if background_video and Path(background_video).is_file():
            command = [str(ffmpeg), "-y", "-stream_loop", "-1", "-i", str(Path(background_video).resolve()),
                "-i", str(wav), "-t", f"{duration:.2f}", "-vf",
                f"scale=720:1280:force_original_aspect_ratio=increase,crop=720:1280,{subfilter}",
                "-map", "0:v:0", "-map", "1:a:0", "-c:v", "libx264", "-preset", "ultrafast", "-threads", "2", "-filter_threads", "1",
                "-pix_fmt", "yuv420p", "-r", "24", "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", str(destination)]
        else:
            command = [str(ffmpeg), "-y", "-f", "lavfi", "-i",
                f"color=c=0x101820:s=720x1280:r=24:d={duration:.2f}", "-i", str(wav),
                "-vf", f"drawgrid=width=100:height=100:thickness=1:color=white@0.06,{subfilter}",
                "-map", "0:v:0", "-map", "1:a:0", "-shortest", "-c:v", "libx264",
                "-preset", "ultrafast", "-threads", "2", "-filter_threads", "1", "-pix_fmt", "yuv420p", "-r", "24",
                "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", str(destination)]
        _run(command)
    if not destination.exists() or destination.stat().st_size < 1024:
        raise RuntimeError("FFmpeg completed but no valid MP4 was produced.")
    return {"video_path": str(destination), "voiceover": narration, "duration_seconds": round(duration, 2),
            "size_bytes": destination.stat().st_size, "format": "mp4", "resolution": "720x1280"}
