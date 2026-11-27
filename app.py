import json, os, shutil, threading, webbrowser, uuid
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import yt_dlp

OUT = Path.home() / "Downloads" / "LinkDownloader"
OUT.mkdir(parents=True, exist_ok=True)
JOBS = {}
HAS_FFMPEG = shutil.which("ffmpeg") is not None

PAGE = """<!doctype html><html lang=ar dir=rtl><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1">
<title>تحميل من لينك</title><style>
body{font-family:system-ui,Segoe UI,Tahoma;background:#0e1116;color:#e6e6e6;max-width:640px;margin:40px auto;padding:0 16px}
input,select,button{width:100%;padding:12px;margin:6px 0;border-radius:8px;border:1px solid #333;background:#161b22;color:#fff;font-size:16px}
button{background:#2f81f7;border:0;cursor:pointer}.s{margin-top:14px;white-space:pre-wrap;word-break:break-all}
</style><h2>⬇️ تحميل فيديو من لينك</h2>
<input id=u placeholder="الصق اللينك هنا" dir=ltr>
<select id=m><option value=video>فيديو (أعلى جودة)</option><option value=audio>صوت فقط (MP3)</option></select>
<select id=q><option value=0>أعلى جودة متاحة</option><option value=2160>2160p</option><option value=1440>1440p</option><option value=1080>1080p</option><option value=720>720p</option><option value=480>480p</option><option value=360>360p</option></select>
<button onclick=go()>نزّل</button><div class=s id=s></div>
<p style="font-size:13px;opacity:.7">الملفات بتتحفظ في: Downloads/LinkDownloader. استخدمه لفيديوهاتك أو اللي ليك حق فيها.</p>
<script>
async function go(){const s=document.getElementById('s');s.textContent='جاري التحميل...';
const r=await fetch('/start',{method:'POST',body:JSON.stringify({url:u.value.trim(),mode:m.value,q:q.value})});
const {id}=await r.json();
const t=setInterval(async()=>{const j=await (await fetch('/status?id='+id)).json();
s.textContent=j.msg;if(j.done){clearInterval(t);}},1000);}
</script></html>"""

def run(job, url, mode, q=0):
    def hook(d):
        if d["status"] == "downloading":
            JOBS[job]["msg"] = "جاري التحميل... " + d.get("_percent_str", "").strip()
    opts = {"outtmpl": str(OUT / "%(title).150B [%(id)s].%(ext)s"), "progress_hooks": [hook],
            "quiet": True, "noplaylist": True, "restrictfilenames": False}
    if mode == "audio":
        opts["format"] = "bestaudio/best"
        if HAS_FFMPEG:
            opts["postprocessors"] = [{"key": "FFmpegExtractAudio", "preferredcodec": "mp3"}]
    else:
        h = f"[height<={q}]" if q else ""
        opts["format"] = f"bv*{h}+ba/b{h}" if HAS_FFMPEG else f"b{h}[ext=mp4]/b{h}/b"
        if HAS_FFMPEG: opts["merge_output_format"] = "mp4"
    try:
        with yt_dlp.YoutubeDL(opts) as y:
            info = y.extract_info(url, download=True)
            name = Path(y.prepare_filename(info)).name
        JOBS[job] = {"done": True, "msg": "✅ تم. الملف في: " + str(OUT) + "\n" + name}
    except Exception as e:
        JOBS[job] = {"done": True, "msg": "❌ فشل: " + str(e)[:400]}

class H(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def send(self, body, ct="application/json"):
        b = body.encode(); self.send_response(200); self.send_header("Content-Type", ct + "; charset=utf-8")
        self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)
    def do_GET(self):
        if self.path.startswith("/status"):
            jid = self.path.split("id=")[-1]; self.send(json.dumps(JOBS.get(jid, {"done": True, "msg": "?"})))
        else: self.send(PAGE, "text/html")
    def do_POST(self):
        d = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        jid = uuid.uuid4().hex; JOBS[jid] = {"done": False, "msg": "بدأ..."}
        threading.Thread(target=run, args=(jid, d["url"], d["mode"], int(d.get("q", 0))), daemon=True).start()
        self.send(json.dumps({"id": jid}))

if __name__ == "__main__":
    srv = ThreadingHTTPServer(("127.0.0.1", 8765), H)
    print("افتح http://127.0.0.1:8765  (اقفل النافذة دي لإيقافه)")
    webbrowser.open("http://127.0.0.1:8765"); srv.serve_forever()
