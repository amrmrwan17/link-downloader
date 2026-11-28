# Link Downloader / تحميل من لينك

**عربي:** نزّل الملفات، شغّل `run.bat` (ويندوز) أو `run.command` (ماك/لينكس). محتاج Python 3.9+ (و ffmpeg اختياري لأعلى جودة وMP3). بيفتح صفحة على جهازك فقط (127.0.0.1)، تلزق لينك الفيديو، تختار الجودة، والملف ينزل. يوتيوب بيشتغل لأن التحميل من كمبيوترك.
**لينك عام (اختياري):** شغّل `run_public.bat` أو `run_public.command` بدلها، هيطبع لينك trycloudflare فيه مفتاح سري تفتحه من أي جهاز. شغال طول ما الكمبيوتر والنافذة شغالين. متشاركش اللينك مع حد.
الأمان: التطبيق بيرفض أي لينك عنوانه داخلي (شبكتك المنزلية، localhost، عناوين الميتاداتا) حتى لو جه عن طريق redirect. للفيديوهات اللي ليك حق فيها.

**English:** Run `run.bat` (Windows) or `run.command` (Mac/Linux); needs Python 3.9+ (ffmpeg optional). It serves a page on your own machine only. Paste a video link, pick quality or MP3, file downloads. For an optional public link run `run_public.bat` / `run_public.command` (free Cloudflare quick tunnel, secret key in the link, works only while your PC is on; don't share it). The app refuses any address that is not on the public internet (private, loopback, link-local, metadata), including via redirects.

## Android (Termux) / أندرويد

**عربي:** 1) نزّل Termux من F-Droid (مش Play Store). 2) افتحه والصق الأمر ده مرة واحدة (نسخة ثابتة v1.1):

```
pkg install -y curl && curl -fsSL https://raw.githubusercontent.com/amrmrwan17/link-downloader/v1.1/android.sh | bash
```

افتح اللينك المحلي اللي هيظهر في متصفح الموبايل، الصق لينك الفيديو، والملف ينزل في Download. سيب Termux مفتوح. للينك عام اختياري: نفس الأمر لكن آخره `| bash -s -- --public`.

**English:** Install Termux from F-Droid, paste the command once (pinned to release v1.1). Open the local link in your phone browser. Add `bash -s -- --public` at the end for an optional public link.
