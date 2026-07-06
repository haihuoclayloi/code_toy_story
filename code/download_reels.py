import os
import sys
import json
import re
import yt_dlp

OUTPUT_DIR = r"D:\toystory\src\videoshort"
URLS_FILE = os.path.join(OUTPUT_DIR, "reel_urls.json")

os.makedirs(OUTPUT_DIR, exist_ok=True)


def load_urls():
    if not os.path.exists(URLS_FILE):
        return []
    with open(URLS_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)
    if isinstance(data, list):
        return [u for u in data if isinstance(u, str) and u.strip()]
    if isinstance(data, dict):
        if "urls" in data and isinstance(data["urls"], list):
            return [u for u in data["urls"] if isinstance(u, str) and u.strip()]
        return [data.get("url")]
    return []


def main():
    urls = load_urls()
    if not urls:
        print(f"ERROR: No URLs found in {URLS_FILE}")
        sys.exit(1)
    print(f"Found {len(urls)} reel URLs in {URLS_FILE}")
    ydl_opts = {
        "outtmpl": os.path.join(OUTPUT_DIR, "%(title)s [%(id)s].%(ext)s"),
        "format": "bestvideo+bestaudio/best",
        "merge_output_format": "mp4",
        "quiet": False,
        "no_warnings": False,
        "ignoreerrors": True,
        "nooverwrites": True,
        "continuedl": True,
    }
    downloaded = 0
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        for i, url in enumerate(urls, 1):
            print(f"\n[{i}/{len(urls)}] Downloading: {url}")
            try:
                ydl.download([url])
                downloaded += 1
            except Exception as e:
                print(f"  FAILED: {e}", file=sys.stderr)
    print(f"\nDone. Downloaded {downloaded}/{len(urls)} videos to {OUTPUT_DIR}")


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"ERROR: {e}", file=sys.stderr)
        sys.exit(1)
