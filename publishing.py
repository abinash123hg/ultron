"""Official platform publishing adapters. Credentials remain local and untracked."""
from __future__ import annotations
import json, os, time, urllib.parse, urllib.request
from pathlib import Path

def upload_youtube(video_path: str, title: str, description: str = "", tags: list[str] | None = None,
                   privacy_status: str = "private", client_secrets: str = "client_secrets.json",
                   token_file: str = "data/youtube_token.json") -> dict:
    if privacy_status not in {"private", "unlisted", "public"}: raise ValueError("Invalid privacy_status")
    if not Path(video_path).is_file(): raise FileNotFoundError(video_path)
    try:
        from google.auth.transport.requests import Request
        from google.oauth2.credentials import Credentials
        from google_auth_oauthlib.flow import InstalledAppFlow
        from googleapiclient.discovery import build
        from googleapiclient.http import MediaFileUpload
    except ImportError as exc:
        raise RuntimeError("Install optional YouTube packages using requirements-publishing.txt") from exc
    scopes = ["https://www.googleapis.com/auth/youtube.upload"]; creds = None
    token = Path(token_file); token.parent.mkdir(parents=True, exist_ok=True)
    if token.exists(): creds = Credentials.from_authorized_user_file(str(token), scopes)
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token: creds.refresh(Request())
        else:
            secret = Path(client_secrets)
            if not secret.is_file(): raise RuntimeError(f"OAuth client file not found: {secret}")
            flow = InstalledAppFlow.from_client_secrets_file(str(secret), scopes)
            creds = flow.run_local_server(port=0, access_type="offline", prompt="consent")
        token.write_text(creds.to_json(), encoding="utf-8")
    youtube = build("youtube", "v3", credentials=creds)
    body = {"snippet": {"title": title[:100], "description": description[:5000],
            "tags": (tags or [])[:500], "categoryId": "28"},
            "status": {"privacyStatus": privacy_status, "selfDeclaredMadeForKids": False}}
    request = youtube.videos().insert(part="snippet,status", body=body,
        media_body=MediaFileUpload(video_path, chunksize=-1, resumable=True))
    response = None
    while response is None: _, response = request.next_chunk()
    return {"platform": "youtube", "video_id": response.get("id"),
            "url": f"https://www.youtube.com/watch?v={response.get('id')}", "privacy_status": privacy_status}

def _graph_request(url: str, data: dict | None = None) -> dict:
    encoded = urllib.parse.urlencode(data or {}).encode() if data is not None else None
    req = urllib.request.Request(url, data=encoded, method="POST" if encoded else "GET")
    with urllib.request.urlopen(req, timeout=45) as response: return json.loads(response.read().decode("utf-8"))

def publish_instagram_reel(video_url: str, caption: str, *, ig_user_id: str | None = None,
                           access_token: str | None = None, api_version: str = "v23.0",
                           share_to_feed: bool = True, poll_seconds: int = 15) -> dict:
    ig_user_id = ig_user_id or os.getenv("INSTAGRAM_USER_ID", "")
    access_token = access_token or os.getenv("INSTAGRAM_ACCESS_TOKEN", "")
    if not ig_user_id or not access_token: raise RuntimeError("Set Instagram account ID and access token in local .env.")
    parsed = urllib.parse.urlparse(video_url)
    if parsed.scheme != "https" or not parsed.netloc:
        raise ValueError("Instagram needs an HTTPS MP4 URL reachable by Meta; localhost paths are not supported.")
    base = f"https://graph.facebook.com/{api_version}/{ig_user_id}"
    container = _graph_request(f"{base}/media", {"media_type": "REELS", "video_url": video_url,
        "caption": caption[:2200], "share_to_feed": str(share_to_feed).lower(), "access_token": access_token})
    creation_id = container.get("id")
    if not creation_id: raise RuntimeError(f"Instagram did not return a container ID: {container}")
    deadline = time.time() + max(30, min(poll_seconds, 60) * 20)
    while time.time() < deadline:
        status = _graph_request(f"{base}/{creation_id}?"+urllib.parse.urlencode(
            {"fields": "status_code,status", "access_token": access_token}))
        code = status.get("status_code")
        if code == "FINISHED": break
        if code in {"ERROR", "EXPIRED"}: raise RuntimeError(f"Instagram processing failed: {status}")
        time.sleep(max(5, min(poll_seconds, 60)))
    else: raise TimeoutError("Instagram container processing timed out.")
    published = _graph_request(f"{base}/media_publish", {"creation_id": creation_id, "access_token": access_token})
    return {"platform": "instagram", "media_id": published.get("id"), "status": "published"}
