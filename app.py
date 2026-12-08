from __future__ import annotations

import json
import os
import sqlite3
import sys
from contextlib import contextmanager
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

from media_pipeline import render_short
from ai_video_pipeline import generate_and_render_short
from publishing import upload_youtube, publish_instagram_reel

ROOT = Path(__file__).resolve().parent

def load_env_file() -> None:
    env_path = ROOT / ".env"
    if not env_path.exists():
        return
    for raw_line in env_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))

load_env_file()
DATA_DIR = ROOT / os.getenv("ULTRON_DATA_DIR", "data")
OUTPUT_DIR = ROOT / os.getenv("ULTRON_OUTPUT_DIR", "output")
DB_PATH = DATA_DIR / "ultron.sqlite3"
HOST = os.getenv("ULTRON_HOST", "127.0.0.1")
PORT = int(os.getenv("ULTRON_PORT", "8765"))
OLLAMA_URL = os.getenv("OLLAMA_URL", "http://127.0.0.1:11434").rstrip("/")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "qwen2.5:1.5b")
FEEDS = [x.strip() for x in os.getenv("RSS_FEEDS", "").split(",") if x.strip()]

DEFAULT_FEEDS = [
    "https://www.technologyreview.com/feed/",
    "https://www.theverge.com/rss/index.xml",
    "https://techcrunch.com/feed/",
]

def now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")

@contextmanager
def db():
    """Yield a database connection and always close it after the transaction."""
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()

def init_db() -> None:
    with db() as conn:
        conn.execute("""CREATE TABLE IF NOT EXISTS items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            link TEXT NOT NULL UNIQUE,
            source TEXT,
            published TEXT,
            summary TEXT,
            created_at TEXT NOT NULL
        )""")
        conn.execute("""CREATE TABLE IF NOT EXISTS drafts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            topic TEXT NOT NULL,
            script TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'draft',
            created_at TEXT NOT NULL
        )""")
        conn.execute("""CREATE TABLE IF NOT EXISTS events (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            kind TEXT NOT NULL,
            message TEXT NOT NULL,
            created_at TEXT NOT NULL
        )""")
        conn.execute("""CREATE TABLE IF NOT EXISTS videos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            draft_id INTEGER NOT NULL,
            video_path TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'rendered',
            approved INTEGER NOT NULL DEFAULT 0,
            platform_result TEXT,
            created_at TEXT NOT NULL
        )""")

def log_event(kind: str, message: str) -> None:
    with db() as conn:
        conn.execute("INSERT INTO events(kind,message,created_at) VALUES(?,?,?)", (kind, message, now()))

def fetch_feed(url: str) -> list[dict]:
    request = urllib.request.Request(url, headers={"User-Agent": "ULTRON-local-assistant/0.1"})
    with urllib.request.urlopen(request, timeout=12) as response:
        raw = response.read(2_000_000)
    root = ET.fromstring(raw)
    entries = []
    for node in root.findall(".//item")[:15]:
        title = (node.findtext("title") or "").strip()
        link = (node.findtext("link") or "").strip()
        summary = (node.findtext("description") or "").strip()
        published = (node.findtext("pubDate") or "").strip()
        if title and link:
            entries.append({"title": title, "link": link, "summary": summary[:1200], "published": published, "source": urlparse(url).netloc})
    # Atom support
    ns = {"a": "http://www.w3.org/2005/Atom"}
    for node in root.findall(".//a:entry", ns)[:15]:
        title = (node.findtext("a:title", default="", namespaces=ns) or "").strip()
        link_node = node.find("a:link", ns)
        link = link_node.attrib.get("href", "") if link_node is not None else ""
        summary = (node.findtext("a:summary", default="", namespaces=ns) or "").strip()
        published = (node.findtext("a:updated", default="", namespaces=ns) or "").strip()
        if title and link:
            entries.append({"title": title, "link": link, "summary": summary[:1200], "published": published, "source": urlparse(url).netloc})
    return entries

def research() -> dict:
    feeds = FEEDS or DEFAULT_FEEDS
    added, errors = 0, []
    for feed in feeds:
        try:
            for item in fetch_feed(feed):
                with db() as conn:
                    cur = conn.execute(
                        "INSERT OR IGNORE INTO items(title,link,source,published,summary,created_at) VALUES(?,?,?,?,?,?)",
                        (item["title"], item["link"], item["source"], item["published"], item["summary"], now()),
                    )
                    added += cur.rowcount
        except Exception as exc:
            errors.append(f"{urlparse(feed).netloc}: {exc}")
    log_event("research", f"Added {added} new stories; {len(errors)} feed errors")
    return {"added": added, "errors": errors}

def ollama_generate(topic: str, context: str) -> str:
    prompt = (
        "Write a concise 35-50 second technology short-video script. "
        "Return: HOOK, ENGLISH ON-SCREEN SCRIPT, HINDI VOICEOVER in natural Hindi, "
        "FACTS TO VERIFY, SOURCE LINKS. Do not invent facts. If evidence is insufficient, say so.\n\n"
        f"TOPIC: {topic}\nSOURCES:\n{context}"
    )
    payload = json.dumps({"model": OLLAMA_MODEL, "prompt": prompt, "stream": False}).encode()
    request = urllib.request.Request(
        f"{OLLAMA_URL}/api/generate", data=payload,
        headers={"Content-Type": "application/json"}, method="POST"
    )
    with urllib.request.urlopen(request, timeout=180) as response:
        result = json.loads(response.read().decode())
    return result.get("response", "").strip()

def create_draft(topic: str) -> dict:
    with db() as conn:
        rows = conn.execute(
            "SELECT title,link,summary FROM items WHERE title LIKE ? OR summary LIKE ? ORDER BY id DESC LIMIT 6",
            (f"%{topic}%", f"%{topic}%"),
        ).fetchall()
    if not rows:
        with db() as conn:
            rows = conn.execute("SELECT title,link,summary FROM items ORDER BY id DESC LIMIT 6").fetchall()
    context = "\n".join(f"- {r['title']} | {r['link']} | {r['summary'][:350]}" for r in rows)
    if not context:
        raise ValueError("No research found. Run Research topics first.")
    script = ollama_generate(topic, context)
    with db() as conn:
        cur = conn.execute("INSERT INTO drafts(topic,script,created_at) VALUES(?,?,?)", (topic, script, now()))
        draft_id = cur.lastrowid
    log_event("draft", f"Generated draft #{draft_id} for {topic}")
    return {"id": draft_id, "topic": topic, "script": script}

def snapshot() -> dict:
    with db() as conn:
        items = [dict(r) for r in conn.execute("SELECT * FROM items ORDER BY id DESC LIMIT 12")]
        drafts = [dict(r) for r in conn.execute("SELECT id,topic,status,created_at FROM drafts ORDER BY id DESC LIMIT 8")]
        events = [dict(r) for r in conn.execute("SELECT * FROM events ORDER BY id DESC LIMIT 10")]
        videos = [dict(r) for r in conn.execute("SELECT * FROM videos ORDER BY id DESC LIMIT 12")]
    return {"items": items, "drafts": drafts, "events": events, "videos": videos, "ollama_model": OLLAMA_MODEL}

HTML = """<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>ULTRON · Local Assistant</title><style>
:root{color-scheme:dark;font-family:Inter,Segoe UI,Arial,sans-serif;background:#090b10;color:#edf1f7}
*{box-sizing:border-box}body{margin:0;background:radial-gradient(ellipse at 15% 0%,#17212c 0,transparent 42%),#090b10}
main{max-width:1120px;margin:auto;padding:34px 22px 60px}.top{display:flex;justify-content:space-between;align-items:center;gap:16px}
h1{font-size:30px;letter-spacing:.16em;margin:0}.muted{color:#91a0b1;font-size:13px}.pill{border:1px solid #315b4d;color:#8be0b5;padding:7px 11px;border-radius:99px;font-size:12px}
.hero{margin:28px 0;padding:26px;border:1px solid #25303d;border-radius:18px;background:linear-gradient(135deg,#111b25,#0d1118)}
.hero h2{font-size:24px;margin:0 0 8px}.grid{display:grid;grid-template-columns:1fr 1fr;gap:16px}
.panel{border:1px solid #202a36;border-radius:16px;padding:18px;background:#0d1219;min-width:0}
.panel h3{margin:0 0 14px;font-size:15px}.actions{display:flex;gap:10px;flex-wrap:wrap}
button{background:#d9e6f2;color:#101820;border:0;border-radius:9px;padding:11px 15px;font-weight:650;cursor:pointer}
button.secondary{background:#1b2733;color:#dce6f0;border:1px solid #344454}
input{width:100%;background:#080d13;color:#edf1f7;border:1px solid #334151;border-radius:9px;padding:12px;margin:8px 0}
.item{padding:12px 0;border-top:1px solid #202a36}.item:first-child{border-top:0}.item a{color:#c7def3;text-decoration:none}.item a:hover{text-decoration:underline}
.small{font-size:12px;color:#8795a5;line-height:1.5}.status{white-space:pre-wrap;line-height:1.5;color:#b8c7d6;max-height:240px;overflow:auto}
@media(max-width:760px){.grid{grid-template-columns:1fr}.top{align-items:flex-start;flex-direction:column}}
</style></head><body><main>
<div class="top"><div><h1>ULTRON</h1><div class="muted">LOCAL PERSONAL ASSISTANT · DAILY CONTENT WORKFLOW</div></div><span class="pill">LOCALHOST ONLY · NO PAID AI API</span></div>
<section class="hero"><h2>Your local command center</h2><div class="muted">Research technology stories, draft a short with your local model, and keep every output on this PC.</div><p class="small">Model: <b id="model">checking…</b> · Publishing: disabled until official account authorization is configured.</p>
<div class="actions"><button onclick="runResearch()">Research topics</button><button class="secondary" onclick="refresh()">Refresh dashboard</button><a href="/studio" style="display:inline-block;padding:11px 15px;border:1px solid #344454;border-radius:9px;color:#dce6f0;text-decoration:none">Open Video Studio</a></div></section>
<div class="grid"><section class="panel"><h3>Generate a video script</h3><div class="muted">Uses researched source links and your local Ollama model.</div><input id="topic" placeholder="e.g. useful free AI tools"><div class="actions"><button onclick="generate()">Generate script</button></div><div id="result" class="status"></div></section>
<section class="panel"><h3>Recent research</h3><div id="items" class="small">No stories yet. Run research.</div></section>
<section class="panel"><h3>Draft history</h3><div id="drafts" class="small">No drafts yet.</div></section>
<section class="panel"><h3>Activity log</h3><div id="events" class="small">No activity yet.</div></section></div>
<p class="small" style="margin-top:18px">Safety: verify claims, use media you own or are licensed to use, and review drafts before publication. This dashboard binds to 127.0.0.1 by default.</p>
</main><script>
async function api(path,body){const r=await fetch(path,{method:body?'POST':'GET',headers:{'Content-Type':'application/json'},body:body?JSON.stringify(body):undefined});const d=await r.json();if(!r.ok)throw new Error(d.error||'Request failed');return d}
function esc(s){return String(s||'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]))}
async function refresh(){try{const d=await api('/api/status');document.getElementById('model').textContent=d.ollama_model;document.getElementById('items').innerHTML=d.items.map(x=>'<div class="item"><a target="_blank" rel="noopener" href="'+esc(x.link)+'">'+esc(x.title)+'</a><div class="small">'+esc(x.source)+' · '+esc(x.published)+'</div></div>').join('')||'No stories yet.';
document.getElementById('drafts').innerHTML=d.drafts.map(x=>'<div class="item">#'+x.id+' · '+esc(x.topic)+' <span class="small">('+esc(x.status)+')</span></div>').join('')||'No drafts yet.';
document.getElementById('events').innerHTML=d.events.map(x=>'<div class="item">'+esc(x.created_at)+'<br>'+esc(x.kind)+': '+esc(x.message)+'</div>').join('')||'No activity yet.';}catch(e){document.getElementById('events').textContent=e.message}}
async function runResearch(){const el=document.getElementById('result');el.textContent='Researching RSS feeds…';try{const d=await api('/api/research',{});el.textContent='Added '+d.added+' new stories. '+(d.errors.length?d.errors.join('\n'):'No feed errors.');await refresh()}catch(e){el.textContent=e.message}}
async function generate(){const topic=document.getElementById('topic').value.trim();const el=document.getElementById('result');if(!topic){el.textContent='Enter a topic first.';return}el.textContent='Generating with local Ollama…';try{const d=await api('/api/generate',{topic});el.textContent=d.script;await refresh()}catch(e){el.textContent=e.message+'\nCheck that Ollama is running and the configured model is downloaded.'}}
refresh();
</script></body></html>"""

class Handler(BaseHTTPRequestHandler):
    def _send(self, status: int, payload: bytes, content_type: str) -> None:
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(payload)))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(payload)

    def do_GET(self) -> None:
        path = urlparse(self.path).path
        if path == "/":
            self._send(200, HTML.encode(), "text/html; charset=utf-8")
        elif path == "/api/status":
            self._send(200, json.dumps(snapshot()).encode(), "application/json")
        elif path == "/studio":
            self._send(200, (ROOT / "studio.html").read_bytes(), "text/html; charset=utf-8")
        else:
            self._send(404, b'{"error":"Not found"}', "application/json")

    def do_POST(self) -> None:
        path = urlparse(self.path).path
        try:
            length = min(int(self.headers.get("Content-Length", "0")), 100_000)
            body = json.loads(self.rfile.read(length) or b"{}")
            if path == "/api/research":
                result = research()
            elif path == "/api/generate":
                topic = str(body.get("topic", "")).strip()[:200]
                if not topic:
                    raise ValueError("Topic is required")
                result = create_draft(topic)
            elif path == "/api/produce":
                draft_id = int(body.get("draft_id", 0))
                with db() as conn:
                    draft = conn.execute("SELECT * FROM drafts WHERE id=?", (draft_id,)).fetchone()
                if not draft:
                    raise ValueError("Draft not found")
                stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
                output_file = OUTPUT_DIR / f"ultron-{draft_id}-{stamp}.mp4"
                backend = os.getenv("ULTRON_VIDEO_BACKEND", "template").lower()
                render_args = {
                    "piper_exe": os.getenv("PIPER_EXE", "piper"),
                    "piper_model": os.getenv("PIPER_MODEL", ""),
                    "ffmpeg_exe": os.getenv("FFMPEG_EXE", "ffmpeg"),
                    "ffprobe_exe": os.getenv("FFPROBE_EXE", "ffprobe"),
                }
                if backend == "comfyui":
                    rendered = generate_and_render_short(
                        draft["script"], draft["topic"], output_file,
                        workflow_path=os.getenv("COMFYUI_WORKFLOW", "workflows/comfyui_api_workflow.json"),
                        base_url=os.getenv("COMFYUI_URL", "http://127.0.0.1:8188"),
                        prompt_node_id=os.getenv("COMFYUI_PROMPT_NODE_ID", ""),
                        prompt_input=os.getenv("COMFYUI_PROMPT_INPUT", "text"),
                        negative_prompt_node_id=os.getenv("COMFYUI_NEGATIVE_PROMPT_NODE_ID", ""),
                        negative_prompt_input=os.getenv("COMFYUI_NEGATIVE_PROMPT_INPUT", "text"),
                        timeout_seconds=int(os.getenv("COMFYUI_TIMEOUT_SECONDS", "1800")),
                        clip_dir=OUTPUT_DIR / "generated-clips",
                        **render_args,
                    )
                elif backend == "template":
                    rendered = render_short(
                        draft["script"], draft["topic"], output_file,
                        background_video=os.getenv("ULTRON_BACKGROUND_VIDEO", ""),
                        **render_args,
                    )
                else:
                    raise ValueError("ULTRON_VIDEO_BACKEND must be 'comfyui' or 'template'.")
                with db() as conn:
                    cur = conn.execute(
                        "INSERT INTO videos(draft_id,video_path,status,created_at) VALUES(?,?,?,?)",
                        (draft_id, rendered["video_path"], "rendered", now()),
                    )
                    video_id = cur.lastrowid
                log_event("render", f"Rendered video #{video_id} from draft #{draft_id}")
                result = {"id": video_id, **rendered}
            elif path == "/api/approve":
                video_id = int(body.get("video_id", 0))
                with db() as conn:
                    cur = conn.execute("UPDATE videos SET approved=1,status='approved' WHERE id=?", (video_id,))
                if not cur.rowcount:
                    raise ValueError("Video not found")
                log_event("approval", f"Approved video #{video_id} for platform upload")
                result = {"video_id": video_id, "message": "Video approved for publishing."}
            elif path == "/api/publish/youtube":
                video_id = int(body.get("video_id", 0))
                with db() as conn:
                    video = conn.execute("SELECT * FROM videos WHERE id=?", (video_id,)).fetchone()
                    draft = conn.execute("SELECT topic FROM drafts WHERE id=?", (video["draft_id"],)).fetchone() if video else None
                if not video or not video["approved"]:
                    raise ValueError("Approve this video before uploading.")
                result = upload_youtube(
                    video["video_path"], str(body.get("title") or draft["topic"]),
                    str(body.get("description", "")), privacy_status=str(body.get("privacy_status", "private")),
                    client_secrets=os.getenv("YOUTUBE_CLIENT_SECRETS", "client_secrets.json"),
                    token_file=os.getenv("YOUTUBE_TOKEN_FILE", "data/youtube_token.json"),
                )
                with db() as conn:
                    conn.execute("UPDATE videos SET status='youtube_uploaded',platform_result=? WHERE id=?",
                                 (json.dumps(result), video_id))
                log_event("youtube", f"Uploaded approved video #{video_id}")
            elif path == "/api/publish/instagram":
                video_id = int(body.get("video_id", 0))
                with db() as conn:
                    video = conn.execute("SELECT * FROM videos WHERE id=?", (video_id,)).fetchone()
                if not video or not video["approved"]:
                    raise ValueError("Approve this video before publishing.")
                result = publish_instagram_reel(
                    str(body.get("video_url", "")), str(body.get("caption", "")),
                    ig_user_id=os.getenv("INSTAGRAM_USER_ID", ""),
                    access_token=os.getenv("INSTAGRAM_ACCESS_TOKEN", ""),
                    api_version=os.getenv("INSTAGRAM_API_VERSION", "v23.0"),
                )
                with db() as conn:
                    conn.execute("UPDATE videos SET status='instagram_published',platform_result=? WHERE id=?",
                                 (json.dumps(result), video_id))
                log_event("instagram", f"Published approved video #{video_id} as an Instagram Reel")
            else:
                self._send(404, b'{"error":"Not found"}', "application/json")
                return
            self._send(200, json.dumps(result).encode(), "application/json")
        except (ValueError, urllib.error.URLError, TimeoutError, ET.ParseError) as exc:
            self._send(400, json.dumps({"error": str(exc)}).encode(), "application/json")
        except Exception as exc:
            self._send(500, json.dumps({"error": str(exc)}).encode(), "application/json")

    def log_message(self, fmt: str, *args) -> None:
        print(f"[ULTRON] {self.address_string()} - {fmt % args}")

def daily_run() -> int:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    init_db()
    result = research()
    with db() as conn:
        row = conn.execute("SELECT title FROM items ORDER BY id DESC LIMIT 1").fetchone()
    if not row:
        print("No RSS stories found; check feed connectivity.")
        return 1
    try:
        draft = create_draft(row["title"])
    except Exception as exc:
        print(f"Research completed, but local script generation failed: {exc}")
        return 1
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    output = OUTPUT_DIR / f"daily-script-{stamp}.md"
    output.write_text(
        f"# {draft['topic']}\\n\\n{draft['script']}\\n\\n"
        f"Research items added: {result['added']}\\n",
        encoding="utf-8",
    )
    print(f"Draft saved locally: {output}")
    piper_model = os.getenv("PIPER_MODEL", "")
    if piper_model and Path(piper_model).is_file():
        try:
            video_path = OUTPUT_DIR / f"ultron-daily-{stamp}.mp4"
            backend = os.getenv("ULTRON_VIDEO_BACKEND", "template").lower()
            render_args = {
                "piper_exe": os.getenv("PIPER_EXE", "piper"),
                "piper_model": piper_model,
                "ffmpeg_exe": os.getenv("FFMPEG_EXE", "ffmpeg"),
                "ffprobe_exe": os.getenv("FFPROBE_EXE", "ffprobe"),
            }
            if backend == "comfyui":
                rendered = generate_and_render_short(
                    draft["script"], draft["topic"], video_path,
                    workflow_path=os.getenv("COMFYUI_WORKFLOW", "workflows/comfyui_api_workflow.json"),
                    base_url=os.getenv("COMFYUI_URL", "http://127.0.0.1:8188"),
                    prompt_node_id=os.getenv("COMFYUI_PROMPT_NODE_ID", ""),
                    prompt_input=os.getenv("COMFYUI_PROMPT_INPUT", "text"),
                    negative_prompt_node_id=os.getenv("COMFYUI_NEGATIVE_PROMPT_NODE_ID", ""),
                    negative_prompt_input=os.getenv("COMFYUI_NEGATIVE_PROMPT_INPUT", "text"),
                    timeout_seconds=int(os.getenv("COMFYUI_TIMEOUT_SECONDS", "1800")),
                    clip_dir=OUTPUT_DIR / "generated-clips",
                    **render_args,
                )
            else:
                rendered = render_short(
                    draft["script"], draft["topic"], video_path,
                    background_video=os.getenv("ULTRON_BACKGROUND_VIDEO", ""),
                    **render_args,
                )
            with db() as conn:
                conn.execute(
                    "INSERT INTO videos(draft_id,video_path,status,created_at) VALUES(?,?,?,?)",
                    (draft["id"], rendered["video_path"], "rendered_pending_review", now()),
                )
            log_event("render", f"Daily video rendered: {rendered['video_path']}")
            print(f"MP4 ready for review: {rendered['video_path']}")
        except Exception as exc:
            print(f"Video rendering skipped: {exc}")
    print("Daily automation creates local drafts/videos only; it does not publish.")
    return 0

def main() -> None:
    if "--daily" in sys.argv:
        raise SystemExit(daily_run())
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    init_db()
    server = ThreadingHTTPServer((HOST, PORT), Handler)
    print(f"ULTRON running at http://{HOST}:{PORT}")
    print("Press Ctrl+C to stop. Keep HOST at 127.0.0.1 for local-only access.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopping ULTRON…")
    finally:
        server.server_close()

if __name__ == "__main__":
    main()
