#!/data/data/com.termux/files/usr/bin/bash
# Link Downloader: one-command setup for Termux (Android). Pinned release v1.1.
# Local only by default. For an optional public link add:  bash -s -- --public
set -e
TAG=v1.1
echo "== تجهيز الحزم (أول مرة بياخد كام دقيقة) =="
pkg update -y
pkg install -y python ffmpeg curl
[ "$1" = "--public" ] && pkg install -y cloudflared
pip install -U yt-dlp
mkdir -p "$HOME/link-downloader"
cd "$HOME/link-downloader"
curl -fsSL -o app.py "https://raw.githubusercontent.com/amrmrwan17/link-downloader/$TAG/app.py"
termux-wake-lock 2>/dev/null || true
echo
echo "== افتح اللينك المحلي اللي هيظهر تحت في متصفح الموبايل. الملفات بتنزل في Download =="
echo "سيب Termux مفتوح. لتشغيله تاني: cd ~/link-downloader && python app.py"
python app.py "$@"
