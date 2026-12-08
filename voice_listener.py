"""Offline microphone listener for the allowlisted ULTRON commands."""
import json, urllib.request
from voice_commands import listen_once, resolve_command

MODEL = "models/vosk-model-small-hi-0.22"
BASE = "http://127.0.0.1:8765"

def post(path, payload=None):
    data = json.dumps(payload or {}).encode()
    req = urllib.request.Request(BASE + path, data=data, headers={"Content-Type":"application/json"})
    with urllib.request.urlopen(req, timeout=60) as response:
        return json.loads(response.read().decode())

if __name__ == "__main__":
    print("Listening for one local ULTRON command...")
    spoken = listen_once(MODEL)
    print("Heard:", spoken)
    action = resolve_command(spoken)
    if action == "research":
        print(post("/api/research"))
    elif action == "studio":
        import webbrowser
        webbrowser.open(BASE + "/studio")
    elif action == "status":
        print(post("/api/status"))
    elif action == "help":
        print("Allowed commands: research, status, open studio, help.")
    else:
        print("Command not recognized. No action was taken.")
