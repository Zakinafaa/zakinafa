
import os
import re
import tempfile
from pathlib import Path
from flask import Flask, render_template, request, send_file, jsonify
import yt_dlp

BASE_DIR = Path(__file__).resolve().parent

app = Flask(
    __name__,
    template_folder=str(BASE_DIR / "templates"),
    static_folder=str(BASE_DIR / "static")
)

app.config["MAX_CONTENT_LENGTH"] = 2 * 1024 * 1024

TIKTOK_RE = re.compile(r"^https?://(www\.|m\.|vm\.)?tiktok\.com/", re.I)

@app.get("/")
def home():
    return render_template("index.html")

@app.post("/api/download")
def download():
    data = request.get_json(silent=True) or request.form
    url = (data.get("url") or "").strip()

    if not TIKTOK_RE.match(url):
        return jsonify(error="Masukkan tautan TikTok yang valid."), 400

    temp_dir = tempfile.mkdtemp(prefix="tikgrab_")
    output = str(Path(temp_dir) / "%(id)s.%(ext)s")

    opts = {
        "outtmpl": output,
        "format": "best[ext=mp4]/best",
        "noplaylist": True,
        "quiet": True,
        "no_warnings": True,
        "merge_output_format": "mp4",
        "max_filesize": 150 * 1024 * 1024,
    }

    try:
        with yt_dlp.YoutubeDL(opts) as ydl:
            info = ydl.extract_info(url, download=True)
            filename = Path(ydl.prepare_filename(info))

            if not filename.exists():
                candidates = list(Path(temp_dir).glob("*"))
                if not candidates:
                    raise RuntimeError("File hasil unduhan tidak ditemukan.")
                filename = candidates[0]

        return send_file(
            filename,
            as_attachment=True,
            download_name=f"TikGrab-{info.get('id', 'video')}{filename.suffix}",
            mimetype="video/mp4"
        )
    except Exception:
        return jsonify(error="Tidak dapat mengunduh video. Pastikan tautan publik dan coba lagi."), 422

@app.get("/health")
def health():
    return {"status": "ok"}

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 8080)))
