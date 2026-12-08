"""Optional offline voice command recognition with a strict action allowlist."""
from __future__ import annotations
import json, queue, re
from pathlib import Path

COMMANDS = {
    "research": ("research", "research topics", "find ai news", "खबर खोजो", "रिसर्च करो"),
    "status": ("status", "show status", "dashboard status", "स्टेटस दिखाओ"),
    "studio": ("studio", "open studio", "वीडियो स्टूडियो खोलो"),
    "help": ("help", "what can you do", "मदद"),
}

def resolve_command(text: str) -> str | None:
    normalized = re.sub(r"[^\w\s]", " ", text.lower())
    normalized = " ".join(normalized.split())
    for action, phrases in COMMANDS.items():
        if normalized in phrases:
            return action
    return None

def listen_once(model_path: str, seconds: int = 6) -> str:
    if not Path(model_path).is_dir():
        raise RuntimeError("Vosk model directory not found. Set VOSK_MODEL_PATH.")
    try:
        import sounddevice as sd
        from vosk import KaldiRecognizer, Model
    except ImportError as exc:
        raise RuntimeError("Install optional voice packages: pip install vosk sounddevice") from exc
    model = Model(model_path); recognizer = KaldiRecognizer(model, 16000); audio_queue: queue.Queue[bytes] = queue.Queue()
    def callback(indata, frames, time_info, status):
        if not status: audio_queue.put(bytes(indata))
    import time
    with sd.RawInputStream(samplerate=16000, blocksize=8000, dtype="int16", channels=1, callback=callback):
        deadline = time.monotonic() + max(2, min(seconds, 12))
        while time.monotonic() < deadline:
            try: chunk = audio_queue.get(timeout=0.5)
            except queue.Empty: continue
            if recognizer.AcceptWaveform(chunk):
                result = json.loads(recognizer.Result())
                if result.get("text"): return result["text"]
        return json.loads(recognizer.FinalResult()).get("text", "")
