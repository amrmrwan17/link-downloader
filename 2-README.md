# Link Downloader / تحميل من لينك

**عربي:** نزّل الملفات، شغّل `run.bat` (ويندوز) أو `run.command` (ماك/لينكس). محتاج Python 3.9+ (و ffmpeg اختياري لأعلى جودة وMP3). هيطلعلك لينك عام (trycloudflare) تفتحه من أي جهاز، تلزق لينك الفيديو، تختار الجودة، والملف ينزل على جهازك. الموقع شغال طول ما النافذة مفتوحة والكمبيوتر شغال. اللينك فيه مفتاح سري، متشاركوش.
يوتيوب بيشتغل لأن التحميل بيتم من كمبيوترك. استخدمه للفيديوهات اللي ليك حق فيها.

**English:** Run `run.bat` (Windows) or `run.command` (Mac/Linux). Needs Python 3.9+ (ffmpeg optional). It starts a local app and a free Cloudflare quick tunnel, prints a public link with a secret key, and you can paste video links (YouTube and most sites), pick quality or MP3, and the file downloads to whatever device opens the link. Works only while your PC and the window are on. Don't share the link. Use it for videos you have rights to.

## Android (Termux) / أندرويد

**عربي:** 1) نزّل Termux من F-Droid (مش من Play Store). 2) افتحه والصق الأمر ده مرة واحدة واضغط Enter:

```
pkg install -y curl && curl -fsSL https://raw.githubusercontent.com/amrmrwan17/link-downloader/main/android.sh | bash
```

بعد ما يخلص هيطبع لينك محلي ولينك عام. افتح أي واحد في متصفح الموبايل، الصق لينك الفيديو، والملف ينزل في مجلد Download. سيب Termux مفتوح (ومن إشعارات Termux فعّل Acquire wakelock). لو التحميل بيتقطع، اسمح لـ Termux بعدم توفير البطارية.

**English:** Install Termux from F-Droid, paste the command above once. It installs python, ffmpeg, cloudflared and yt-dlp, starts the app and prints a local and a public link. Open one in your phone browser; downloads land in your Download folder. Keep Termux open.
