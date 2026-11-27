@echo off
cd /d "%~dp0"
python -m pip install -U "yt-dlp[default]"
python app.py
pause
