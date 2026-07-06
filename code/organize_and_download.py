import os
import sys
import json

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
sys.stderr.reconfigure(encoding="utf-8", errors="replace")

OUTPUT_DIR = r"D:\toystory\src\videoshort\Taphochobe1"
URLS_FILE = os.path.join(r"D:\toystory\src\videoshort", "reel_urls.json")
COOKIES_FILE = os.path.join(r"D:\toystory\src\videoshort", "fb_cookies.txt")

def sanitize(name):
    return "".join(c if c.isalnum() or c in " ()[]-_#." else "_" for c in name).strip() or "video"

with open(URLS_FILE, "r", encoding="utf-8") as f:
    urls = json.load(f)

import yt_dlp

ydl_opts = {
    "outtmpl": os.path.join(OUTPUT_DIR, "%(title)s [%(id)s].%(ext)s"),
    "format": "bestvideo+bestaudio/best",
    "merge_output_format": "mp4",
    "quiet": False,
    "no_warnings": False,
    "cookiefile": COOKIES_FILE,
    "ignoreerrors": True,
    "nooverwrites": False,
    "continuedl": True,
    "retries": 5,
    "fragment_retries": 5,
    "concurrent_fragment_downloads": 4,
}

downloaded = 0
with yt_dlp.YoutubeDL(ydl_opts) as ydl:
    for i, url in enumerate(urls, 1):
        print(f"\n[{i}/{len(urls)}] {url}")
        try:
            info = ydl.extract_info(url, download=True)
            if info:
                title = sanitize(info.get("title") or "Video")
                vid = info.get("id") or "unknown"
                folder = os.path.join(OUTPUT_DIR, f"{title} [{vid}]")
                os.makedirs(folder, exist_ok=True)
                filename = ydl.prepare_filename(info)
                base, _ = os.path.splitext(filename)
                src = None
                for ext in [".mp4", ".mkv", ".webm"]:
                    candidate = base + ext
                    if os.path.exists(candidate):
                        src = candidate
                        break
                if src and os.path.exists(src):
                    dst = os.path.join(folder, f"{title} [{vid}].mp4")
                    if os.path.abspath(src) != os.path.abspath(dst):
                        if os.path.exists(dst):
                            os.remove(dst)
                        os.rename(src, dst)
                    desc = info.get("description") or info.get("title") or ""
                    desc_file = os.path.join(folder, "desc.txt")
                    with open(desc_file, "w", encoding="utf-8") as df:
                        df.write(desc)
                    downloaded += 1
                else:
                    print("  File not found after download")
            else:
                print("  No info returned")
        except Exception as e:
            print(f"  FAILED: {e}", file=sys.stderr)

print(f"\nDone. Downloaded: {downloaded}/{len(urls)}")
