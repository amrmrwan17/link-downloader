import ipaddress, json, os, re, socket, platform, secrets, shutil, stat, subprocess, sys, tempfile, threading, time, urllib.parse, urllib.request, uuid, webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import yt_dlp


# ---- SSRF guard: every outgoing connection (including redirects and extractor requests)
# must resolve to a public internet address. Private, loopback, link-local, CGNAT and
# cloud-metadata ranges are refused at connect time, which also defeats DNS rebinding.
_real_getaddrinfo = socket.getaddrinfo
def _is_public(ip):
    try:
        a = ipaddress.ip_address(ip.split("%")[0])
    except ValueError:
        return False
    if isinstance(a, ipaddress.IPv6Address) and a.ipv4_mapped:
        a = a.ipv4_mapped
    return a.is_global and not a.is_multicast
def _safe_getaddrinfo(host, *a, **k):
    res = _real_getaddrinfo(host, *a, **k)
    ok = [r for r in res if _is_public(r[4][0])]
    if not ok:
        raise OSError("blocked: address is not public")
    return ok
socket.getaddrinfo = _safe_getaddrinfo

PORT = 8765
PUBLIC = "--public" in sys.argv
KEY = secrets.token_urlsafe(9)          # secret in the link: only people with the link can use it
TMP = Path(tempfile.gettempdir()) / "link_downloader"; TMP.mkdir(exist_ok=True)
HERE = Path(__file__).resolve().parent
HAS_FFMPEG = shutil.which("ffmpeg") is not None
SLOT = threading.Semaphore(2)

PAGE = """<!doctype html><html lang=ar dir=rtl><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1">
<title>تحميل من لينك</title><style>
body{font-family:system-ui,Tahoma;background:#0e1116;color:#e6e6e6;max-width:640px;margin:40px auto;padding:0 16px}
input,select,button{width:100%;padding:12px;margin:6px 0;border-radius:8px;border:1px solid #333;background:#161b22;color:#fff;font-size:16px;box-sizing:border-box}
button{background:#2f81f7;border:0;cursor:pointer}.s{margin-top:14px;white-space:pre-wrap;word-break:break-all}a{color:#58a6ff}
</style><h2>⬇️ تحميل فيديو من لينك</h2>
<input id=u placeholder="الصق اللينك هنا" dir=ltr>
<select id=m><option value=video>فيديو</option><option value=audio>صوت فقط (MP3)</option></select>
<select id=q><option value=0>أعلى جودة متاحة</option><option value=2160>2160p</option><option value=1440>1440p</option><option value=1080>1080p</option><option value=720>720p</option><option value=480>480p</option><option value=360>360p</option></select>
<button id=b onclick=go()>جهّز الملف ونزّله</button><div class=s id=s></div>
<p style="font-size:13px;opacity:.7">الملف بيتحمّل على جهاز الكمبيوتر الأول وبعدها بينزل على جهازك. للفيديوهات اللي ليك حق فيها.</p>
<script>
const K=new URLSearchParams(location.search).get('k')||'';
async function go(){const s=document.getElementById('s');b.disabled=true;s.textContent='جاري التحضير... (ممكن ياخد دقايق للفيديوهات الكبيرة)';
try{const r=await fetch('/prep?k='+encodeURIComponent(K),{method:'POST',body:JSON.stringify({url:u.value.trim(),mode:m.value,q:+q.value})});
const j=await r.json();
if(j.error){s.textContent='❌ '+j.error}else{const a=document.createElement('a');a.href='/file/'+encodeURIComponent(j.id)+'?k='+encodeURIComponent(K);a.textContent=j.name;s.textContent='✅ ';s.appendChild(a);location.href=a.href}}
catch(e){s.textContent='❌ '+e}b.disabled=false}
</script></html>"""

def prep(url, mode, q):
    p = urllib.parse.urlparse(url)
    if p.scheme not in ("http", "https") or not p.hostname:
        return {"error": "لينك غير صالح"}
    try:
        socket.getaddrinfo(p.hostname, p.port or (443 if p.scheme == "https" else 80))
    except OSError:
        return {"error": "اللينك ده مش متاح أو عنوانه مش عام (محظور لأسباب أمان)"}
    with SLOT:
        jid = uuid.uuid4().hex; d = TMP / jid; d.mkdir()
        o = {"outtmpl": str(d / "%(title).120B.%(ext)s"), "quiet": True, "noplaylist": True}
        if mode == "audio":
            o["format"] = "bestaudio/best"
            if HAS_FFMPEG: o["postprocessors"] = [{"key": "FFmpegExtractAudio", "preferredcodec": "mp3"}]
        else:
            h = f"[height<={q}]" if q else ""
            if HAS_FFMPEG: o["format"] = f"bv*{h}+ba/b{h}"; o["merge_output_format"] = "mp4"
            else: o["format"] = f"b{h}[ext=mp4]/b{h}/b"
        try:
            with yt_dlp.YoutubeDL(o) as y: y.extract_info(url, download=True)
            fs = list(d.iterdir())
            return {"id": jid, "name": re.sub(r"[\x00-\x1f<>\"'&]", "_", fs[0].name)} if fs else {"error": "مفيش ملف اتحمّل"}
        except Exception as e:
            return {"error": re.sub(r"\x1b\[[0-9;]*m", "", str(e))[:400]}

class H(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def ok(self):
        return urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query).get("k", [""])[0] == KEY
    def send(self, code, body, ct):
        b = body if isinstance(body, bytes) else body.encode()
        self.send_response(code); self.send_header("Content-Type", ct); self.send_header("Content-Length", str(len(b)))
        self.end_headers(); self.wfile.write(b)
    def do_GET(self):
        if not self.ok(): return self.send(403, "forbidden", "text/plain")
        path = urllib.parse.urlparse(self.path).path
        if path.startswith("/file/"):
            jid = path.split("/file/")[1]; d = TMP / jid
            if not jid.isalnum() or not d.is_dir(): return self.send(404, "not found", "text/plain")
            f = next(d.iterdir())
            self.send_response(200); self.send_header("Content-Type", "application/octet-stream")
            self.send_header("Content-Length", str(f.stat().st_size))
            self.send_header("Content-Disposition", "attachment; filename*=UTF-8''" + urllib.parse.quote(f.name))
            self.end_headers()
            with open(f, "rb") as fh: shutil.copyfileobj(fh, self.wfile)
        else: self.send(200, PAGE, "text/html; charset=utf-8")
    def do_POST(self):
        if not self.ok(): return self.send(403, "forbidden", "text/plain")
        d = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        self.send(200, json.dumps(prep(d.get("url", ""), d.get("mode", "video"), int(d.get("q", 0)))), "application/json")

def cloudflared():
    sysname, mach = platform.system(), platform.machine().lower()
    arch = "arm64" if ("arm" in mach or "aarch" in mach) else "amd64"
    base = "https://github.com/cloudflare/cloudflared/releases/latest/download/"
    if sysname == "Windows": name, asset = "cloudflared.exe", f"cloudflared-windows-{arch}.exe"
    elif sysname == "Darwin": name, asset = "cloudflared", f"cloudflared-darwin-{arch}.tgz"
    else: name, asset = "cloudflared", f"cloudflared-linux-{arch}"
    found = shutil.which("cloudflared")
    if found: return found
    exe = HERE / name
    if not exe.exists():
        print("بنحمّل cloudflared (مرة واحدة)...")
        tmp = HERE / asset; urllib.request.urlretrieve(base + asset, tmp)
        if asset.endswith(".tgz"):
            import tarfile
            with tarfile.open(tmp) as t: t.extract("cloudflared", HERE)
            tmp.unlink()
        else: tmp.rename(exe)
        exe.chmod(exe.stat().st_mode | stat.S_IEXEC)
    return str(exe)

def tunnel():
    try: exe = cloudflared()
    except Exception as e:
        print("مقدرتش أنزّل cloudflared:", e); return
    pr = subprocess.Popen([exe, "tunnel", "--no-autoupdate", "--url", f"http://127.0.0.1:{PORT}"],
                          stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    for line in pr.stdout:
        m = re.search(r"https://[a-z0-9-]+\.trycloudflare\.com", line)
        if m:
            link = f"{m.group(0)}/?k={KEY}"
            print("\n==============================\nاللينك العام (ابعته لنفسك وافتحه من أي جهاز، لو مفتحش استنى 10 ثواني وحاول تاني):\n" + link + "\n==============================\n")
            try: (HERE / "public_link.txt").write_text(link)
            except Exception: pass
            break
    for _ in pr.stdout: pass

if __name__ == "__main__":
    srv = ThreadingHTTPServer(("127.0.0.1", PORT), H)
    local = f"http://127.0.0.1:{PORT}/?k={KEY}"
    print("محلي:", local, "\nسيب النافذة دي مفتوحة. اقفلها لإيقاف الموقع.")
    if PUBLIC:
        threading.Thread(target=tunnel, daemon=True).start()
    else:
        print("وضع محلي فقط. للينك عام (اختياري) شغّل run_public.bat / run_public.command")
    try: webbrowser.open(local)
    except Exception: pass
    srv.serve_forever()
