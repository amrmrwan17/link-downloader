#!/bin/sh
cd "$(dirname "$0")"
python3 -m pip install -U yt-dlp
python3 app.py --public
