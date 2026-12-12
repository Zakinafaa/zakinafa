import os
import re
import tempfile
from pathlib import Path
from flask import Flask, render_template_string, request, send_file, jsonify
import yt_dlp

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 2 * 1024 * 1024


TIKTOK_RE = re.compile(
    r"^https?://(?:www\.|m\.|vm\.|vt\.)?tiktok\.com/",
    re.I
)

HTML = """
<!doctype html>
<html lang="id">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="theme-color" content="#0b0911">
<title>ZAKI SAYANG NAFA — TikTok Downloader</title>
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Manrope:wght@500;600;700;800&display=swap');
:root{color-scheme:dark;--bg:#0b0911;--panel:#12101b;--muted:#aaa5ba;--purple:#9254f5;--purple2:#7136dc;--line:rgba(180,145,255,.19)}
*{box-sizing:border-box}
body{margin:0;min-height:100vh;background:radial-gradient(ellipse at 50% 5%,rgba(111,54,196,.17),transparent 42%),radial-gradient(ellipse at 0% 100%,rgba(88,48,151,.12),transparent 35%),var(--bg);color:#f8f6fc;font-family:'DM Sans',sans-serif;display:flex;flex-direction:column}
header{width:100%;border-bottom:1px solid rgba(255,255,255,.07);background:rgba(10,8,16,.65);backdrop-filter:blur(14px)}
.nav{max-width:1100px;margin:auto;padding:22px 28px;display:flex;align-items:center;gap:16px}
.mark{width:43px;height:43px;border-radius:14px;display:grid;place-items:center;background:linear-gradient(145deg,#a45cff,#6429c7);box-shadow:0 6px 24px rgba(133,69,232,.25);font-size:23px;font-weight:800}
.brand{font-family:Manrope,sans-serif;font-weight:800;font-size:19px;letter-spacing:.3px}
.brand span{color:#a879ff}
.subbrand{font-size:10px;letter-spacing:3.2px;color:#aaa2bd;margin-top:3px}
main{width:min(790px,calc(100% - 36px));margin:auto;flex:1;display:flex;align-items:center;justify-content:center;padding:76px 0 70px}
.hero{text-align:center;width:100%;animation:rise .7s ease both}
@keyframes rise{from{opacity:0;transform:translateY(12px)}to{opacity:1;transform:translateY(0)}}
.crown{width:46px;height:46px;margin:0 auto 20px;color:#a878ff}
.eyebrow{display:inline-flex;align-items:center;gap:8px;border:1px solid var(--line);border-radius:99px;padding:8px 14px;color:#c5a8ff;font-size:11px;font-weight:700;letter-spacing:1.8px}
h1{font-family:Manrope,sans-serif;font-size:clamp(34px,7vw,58px);line-height:1.12;letter-spacing:-2px;margin:23px 0 12px;font-weight:800}
h1 span{color:#a879ff}
.lead{margin:0 auto;color:#b6b0c4;font-size:15px;line-height:1.7;max-width:540px}
form{margin:38px auto 0;max-width:720px;text-align:left}
label{display:block;color:#c9c2d7;font-size:12px;font-weight:600;margin:0 0 10px 4px}
.input-wrap{display:flex;gap:10px;padding:8px;border:1px solid rgba(177,140,255,.27);border-radius:18px;background:rgba(22,18,32,.88);box-shadow:0 12px 38px rgba(0,0,0,.2);transition:border-color .2s,box-shadow .2s}
.input-wrap:focus-within{border-color:#9860f3;box-shadow:0 0 0 4px rgba(143,83,238,.11)}
input{min-width:0;flex:1;background:transparent;border:0;outline:0;color:#fff;padding:0 13px;font:500 14px 'DM Sans',sans-serif}
input::placeholder{color:#777186}
button{border:0;border-radius:13px;padding:15px 25px;background:linear-gradient(110deg,#a14ff3,#7138df);color:#fff;font:700 14px 'DM Sans',sans-serif;cursor:pointer;white-space:nowrap;box-shadow:0 5px 20px rgba(126,59,222,.25);transition:transform .2s,filter .2s}
button:hover{filter:brightness(1.1);transform:translateY(-1px)}
button:disabled{opacity:.65;cursor:wait;transform:none}
.status{min-height:24px;margin:15px 4px 0;text-align:center;color:#c7b2f5;font-size:13px}
.features{display:flex;justify-content:center;gap:0;flex-wrap:wrap;margin:24px auto 0;color:#bdb5ce;font-size:12px}
.feature{padding:0 22px;border-right:1px solid rgba(255,255,255,.13)}
.feature:last-child{border:0}
.feature b{color:#a879ff;margin-right:7px;font-size:14px}
.note{margin:36px auto 0;padding:12px 17px;border:1px solid rgba(255,255,255,.08);border-radius:99px;color:#898397;font-size:11px;line-height:1.5;max-width:590px}
footer{text-align:center;color:#777186;font-size:11px;padding:20px 16px 25px;border-top:1px solid rgba(255,255,255,.06)}
footer span{color:#a879ff}
@media(max-width:600px){
 .nav{padding:17px 19px}.mark{width:39px;height:39px;border-radius:12px}.brand{font-size:16px}.subbrand{font-size:9px;letter-spacing:2.5px}
 main{padding:58px 0 52px}.crown{margin-bottom:16px}h1{letter-spacing:-1.3px;margin-top:20px}.lead{font-size:14px}
 form{margin-top:30px}.input-wrap{display:grid;grid-template-columns:1fr;padding:8px;border-radius:16px;gap:7px}input{height:48px;padding:0 12px}button{width:100%;padding:15px}
 .features{gap:12px 0;font-size:11px}.feature{padding:0 12px}.note{border-radius:14px;margin-top:28px}
}
</style>
</head>
<body>
<header>
  <nav class="nav">
    <div class="mark">♪</div>
    <div>
      <div class="brand">ZAKI <span>SAYANG</span> NAFA</div>
      <div class="subbrand">TIKTOK DOWNLOADER</div>
    </div>
  </nav>
</header>
<main>
<section class="hero">
  <svg class="crown" viewBox="0 0 48 48" fill="none" aria-hidden="true">
    <path d="M7 16l9 8 8-14 8 14 9-8-4 22H11L7 16Z" stroke="currentColor" stroke-width="2.4" stroke-linejoin="round"/>
    <path d="M11 32h26" stroke="currentColor" stroke-width="2.4" stroke-linecap="round"/>
    <circle cx="7" cy="14" r="2.5" fill="currentColor"/><circle cx="24" cy="8" r="2.5" fill="currentColor"/><circle cx="41" cy="14" r="2.5" fill="currentColor"/>
  </svg>
  <div class="eyebrow">SIMPLE <span>·</span> FAST <span>·</span> PRIVATE</div>
  <h1>Download video<br><span>TikTok</span> dengan mudah.</h1>
  <p class="lead">Tempel tautan video TikTok publik untuk mengunduhnya dengan cepat dan praktis.</p>
  <form id="form">
    <label for="url">Tautan video TikTok</label>
    <div class="input-wrap">
      <input id="url" type="url" placeholder="Tempel tautan TikTok di sini..." required>
      <button id="submit" type="submit">↓ &nbsp; Unduh</button>
    </div>
  </form>
  <div id="status" class="status" role="status" aria-live="polite"></div>
  <div class="features">
    <div class="feature"><b>✦</b> Proses cepat</div>
    <div class="feature"><b>◇</b> Mudah digunakan</div>
    <div class="feature"><b>▣</b> Support HP</div>
  </div>
  <div class="note">Gunakan hanya untuk video yang kamu miliki atau mendapat izin untuk diunduh.</div>
</section>
</main>
<footer>© 2026 ZAKI SAYANG NAFA <span>♥</span> · Made with care</footer>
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
    link.download = 'ZakiSayangNafa-video.mp4';
    document.body.appendChild(link);
    link.click();
    link.remove();
    URL.revokeObjectURL(objectUrl);
    status.textContent = 'Berhasil! File video mulai diunduh.';
  } catch (error) {
    status.textContent = error.message;
  } finally {
    button.disabled = false;
    button.textContent = '↓  Unduh';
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
            download_name=f"ZakiSayangNafa-{info.get('id', 'video')}{filename.suffix}",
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
