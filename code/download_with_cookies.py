import os
import sys
import yt_dlp

FACEBOOK_REELS_URL = "https://www.facebook.com/tiemsachTaphochobe1/reels/"
OUTPUT_DIR = r"D:\toystory\src\videoshort"
DEFAULT_COOKIES = os.path.join(OUTPUT_DIR, "fb_cookies.txt")

os.makedirs(OUTPUT_DIR, exist_ok=True)


def main():
    cookies_file = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_COOKIES
    if not os.path.exists(cookies_file):
        print(f"ERROR: Cookie file not found: {cookies_file}")
        sys.exit(1)

    ydl_opts = {
        "outtmpl": os.path.join(OUTPUT_DIR, "%(title)s [%(id)s].%(ext)s"),
        "format": "bestvideo+bestaudio/best",
        "merge_output_format": "mp4",
        "quiet": False,
        "no_warnings": False,
        "cookiefile": cookies_file,
        "ignoreerrors": True,
        "nooverwrites": True,
        "continuedl": True,
    }

    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(FACEBOOK_REELS_URL, download=True)
        if info:
            entries = info.get("entries") if isinstance(info, dict) else None
            if entries:
                print(f"Playlist title: {info.get('title')}")
                print(f"Total reels found: {len(entries)}")
            else:
                print(f"Downloaded: {info.get('title')}")


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"ERROR: {e}", file=sys.stderr)
        sys.exit(1)
