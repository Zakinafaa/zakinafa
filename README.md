# TikGrab

Personal TikTok public-video downloader built with Flask and yt-dlp.

## Run locally
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python app.py
```
Open http://localhost:8080

## Deploy on Railway
Connect this GitHub repository to Railway. Railway detects the Dockerfile automatically.

## Notes
- Supports public TikTok video URLs only.
- Does not bypass private accounts, login restrictions, DRM, or access controls.
- Use only for content you own or have permission to download.
- TikTok may change its delivery methods; yt-dlp may need updates.
