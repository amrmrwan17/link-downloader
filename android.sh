#!/data/data/com.termux/files/usr/bin/bash
# Link Downloader: one-command setup for Termux (Android)
set -e
echo "== تجهيز الحزم (أول مرة بياخد كام دقيقة) =="
pkg update -y
pkg install -y python ffmpeg cloudflared curl
pip install -U yt-dlp
mkdir -p "$HOME/link-downloader"
cd "$HOME/link-downloader"
curl -fsSL -o app.py https://raw.githubusercontent.com/amrmrwan17/link-downloader/main/app.py
termux-wake-lock 2>/dev/null || true
echo
echo "== بيشتغل. افتح اللينك المحلي أو العام اللي هيظهر تحت في متصفح الموبايل =="
echo "الملفات بتنزل من المتصفح في مجلد Download في الموبايل."
echo "سيب Termux مفتوح. اكتب: cd ~/link-downloader && python app.py  لتشغيله تاني."
python app.py
