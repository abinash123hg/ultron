# ULTRON Studio

## Hindi narration and MP4 generation

Install FFmpeg and Piper locally. Download a Hindi Piper voice model and review its model card/license. Piper needs an ONNX model and matching .onnx.json configuration.

Set PIPER_EXE, PIPER_MODEL, FFMPEG_EXE and FFPROBE_EXE in .env. An optional user-owned vertical background video can be configured with ULTRON_BACKGROUND_VIDEO. Without it, ULTRON renders a generated grid background. Music is not bundled.

The Studio workflow extracts a HINDI VOICEOVER section, generates WAV narration locally, creates timed SRT captions, then renders a 1080x1920 H.264/AAC MP4 under output/.

## Offline voice commands

Optional packages: pip install vosk sounddevice. Download a Vosk Hindi or English model and set VOSK_MODEL_PATH. The command router accepts only a fixed allowlist and never executes arbitrary spoken shell text.

## YouTube

Enable YouTube Data API v3 in a Google Cloud project, create Desktop OAuth credentials, and save the downloaded JSON as client_secrets.json in the repository root (ignored by Git). Install optional packages from requirements-publishing.txt. First upload opens Google's OAuth consent in the browser; the refresh token stays under data/. Default upload privacy is private. Public visibility requires an explicit per-video approval.

## Instagram Reels

Instagram Graph API publishing requires an eligible professional account, Meta app permissions, and an HTTPS video URL accessible to Meta. A local MP4 path or localhost URL is not fetchable by Meta. Configure INSTAGRAM_USER_ID and INSTAGRAM_ACCESS_TOKEN only after arranging an authorized HTTPS media host. ULTRON will not expose your PC or upload local files to an unknown host.

## Safety and account security

Publishing requires a per-video approval record. Keep OAuth tokens and client secrets out of Git. Platform account age, eligibility and developer requirements still apply. Use only media and voices with licenses that allow your intended use.
