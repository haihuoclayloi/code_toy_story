import os
import sys
import json
import re
import webbrowser
import time

FACEBOOK_REELS_URL = "https://www.facebook.com/tiemsachTaphochobe1/reels/"
OUTPUT_DIR = r"D:\toystory\src\videoshort"
URLS_FILE = os.path.join(OUTPUT_DIR, "reel_urls.json")

os.makedirs(OUTPUT_DIR, exist_ok=True)

JS_EXTRACTOR = r"""
(() => {
    const urls = new Set();
    document.querySelectorAll('a').forEach(a => {
        const m = a.href.match(/(https:\/\/www\.facebook\.com\/[^/]+\/(?:reel|videos)\/\d+)/);
        if (m) urls.add(m[1]);
    });
    return Array.from(urls);
})()
"""

print("[*] Opening browser...", flush=True)
webbrowser.open(FACEBOOK_REELS_URL)
print(f"[*] Please open this URL if not already opened:\n    {FACEBOOK_REELS_URL}\n")
print("[*] Steps:", flush=True)
print("    1. Scroll down to load all Reels.", flush=True)
print("    2. Press F12, go to Console tab.", flush=True)
print('''    3. Paste the JS below and press Enter:
       (() => { const urls = new Set(); document.querySelectorAll('a').forEach(a => { const m = a.href.match(/(https:\/\/www\.facebook\.com\/[^/]+\/(?:reel|videos)\\/d+)/); if (m) urls.add(m[1]); }); return Array.from(urls); })()
''', flush=True)
print('    4. Copy the output array and paste back here, then press Enter twice.\n', flush=True)

lines = []
print("Paste URLs here (empty line to finish):", flush=True)
while True:
    try:
        line = input()
    except EOFError:
        break
    if not line.strip():
        break
    lines.append(line.strip())

text = "\n".join(lines)
print("[*] Raw input lines:", text, flush=True)

hrefs = re.findall(r"(https://www\.facebook\.com/[^/]+/(?:reel|videos)/\d+)", text)
urls = list(dict.fromkeys(hrefs))

print(f"[*] Found {len(urls)} reel(s)", flush=True)
with open(URLS_FILE, "w", encoding="utf-8") as f:
    json.dump(urls, f, ensure_ascii=False, indent=2)
print(f"[*] Saved to {URLS_FILE}", flush=True)
