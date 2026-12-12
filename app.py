
import os
import re
import tempfile
from pathlib import Path
from flask import Flask, render_template_string, request, send_file, jsonify
import yt_dlp

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 2 * 1024 * 1024

TIKTOK_RE = re.compile(r"^https?://(www\.|m\.|vm\.)?tiktok\.com/", re.I)

HTML = """
<!doctype html>
<html lang="id">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>TikGrab — TikTok Downloader</title>
<link rel="stylesheet" href="/static/style.css">
</head>
<body>
<main class="shell">
<nav class="nav"><div class="logo">TG</div><span>TikGrab</span><small>PERSONAL TOOL</small></nav>
<section class="hero">
<div class="eyebrow">SIMPLE · FAST · PRIVATE</div>
<h1>Save your favorite<br><span>TikTok videos.</span></h1>
<p>Tempel tautan video TikTok publik untuk mengunduhnya.</p>
<form id="form">
<label for="url">Tautan TikTok</label>
<div class="input-row">
<input id="url" type="url" placeholder="https://www.tiktok.com/@user/video/..." required>
<button id="submit" type="submit">Unduh</button>
</div>
</form>
<div id="status" class="status"></div>
<div class="note">Gunakan hanya untuk konten yang kamu miliki atau diizinkan untuk diunduh.</div>
</section>
<footer>© TikGrab · Personal use</footer>
</main>
<script>
const form = document.querySelector('#form');
const input = document.querySelector('#url');
const button = document.querySelector('#submit');
const status = document.querySelector('#status');

form.addEventListener('submit', async (event) => {
event.preventDefault();
button.disabled = true;
button.textContent = 'Memproses...';
status.textContent = 'Sedang mengambil video. Tunggu sebentar.';
try {
const response = await fetch('/api/download', {
method: 'POST',
headers: {'Content-Type': 'application/json'},
body: JSON.stringify({url: input.value.trim()})
});
if (!response.ok) {
const result = await response.json();
throw new Error(result.error || 'Unduhan gagal.');
}
const blob = await response.blob();
const objectUrl = URL.createObjectURL(blob);
const link = document.createElement('a');
link.href = objectUrl;
link.download = 'TikGrab-video.mp4';
document.body.appendChild(link);
link.click();
link.remove();
URL.revokeObjectURL(objectUrl);
status.textContent = 'Berhasil! File video mulai diunduh.';
} catch (error) {
status.textContent = error.message;
} finally {
button.disabled = false;
button.textContent = 'Unduh';
}
});
</script>
</body>
</html>
"""

@app.get("/")
def home():
    return render_template_string(HTML)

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
        return jsonify(
            error="Tidak dapat mengunduh video. Pastikan tautan publik dan coba lagi."
        ), 422


@app.get("/health")
def health():
    return {"status": "ok"}


if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=int(os.environ.get("PORT", 8080))
    )
