import os
import sys
import time
import json
import subprocess
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
sys.stderr.reconfigure(encoding="utf-8", errors="replace")

from playwright.sync_api import sync_playwright

OUTPUT_DIR = r"D:\toystory\src\videoshort\Taphochobe1"
REELS_URL = "https://www.facebook.com/Taphochobe1.official/reels/"
URLS_FILE = os.path.join(r"D:\toystory\src\videoshort", "reel_urls.json")
COOKIES_FILE = os.path.join(r"D:\toystory\src\videoshort", "fb_cookies.txt")
PLAYWRIGHT_PROFILE = os.path.join(r"D:\toystory\src\videoshort", "_playwright_fb_profile")

os.makedirs(OUTPUT_DIR, exist_ok=True)


def main():
    print("=== Auto Facebook Reels Downloader ===\n")

    with sync_playwright() as p:
        print("Launching browser...")
        context = p.chromium.launch_persistent_context(
            user_data_dir=PLAYWRIGHT_PROFILE,
            headless=False,
            args=["--disable-blink-features=AutomationControlled"],
            viewport={"width": 1280, "height": 900},
            locale="en-US",
        )
        page = context.new_page()

        # Check if already logged in
        page.goto("https://www.facebook.com/", wait_until="domcontentloaded", timeout=60000)
        time.sleep(3)

        if "login" in page.url.lower() or page.locator('input[name="email"], input#email').count() > 0:
            print("\n=== ACTION REQUIRED ===")
            print("Please log in to Facebook in the browser window.")
            print("Waiting up to 5 minutes for login...")
            for wait in range(300):
                time.sleep(1)
                if "login" not in page.url.lower() and page.locator('input[name="email"], input#email').count() == 0:
                    print("Login detected!")
                    time.sleep(2)
                    break
                if wait % 30 == 0 and wait > 0:
                    print(f"  Still waiting... ({wait}s)")
            else:
                print("Timeout waiting for login.")
                context.close()
                return []
            # After login, navigate back to reels
            page.goto(REELS_URL, wait_until="domcontentloaded", timeout=90000)
            time.sleep(8)
        else:
            print("Already logged in. Navigating to Reels page...")
            page.goto(REELS_URL, wait_until="domcontentloaded", timeout=60000)
            time.sleep(5)

        # Close dialogs
        try:
            for sel in [
                'div[aria-label="Close"]',
                'button[aria-label="Close"]',
                '[aria-label="Đóng"]',
                'div[role="dialog"] button',
            ]:
                btn = page.locator(sel).first
                if btn.count() > 0:
                    try:
                        btn.click(timeout=1500)
                        time.sleep(1)
                    except Exception:
                        pass
        except Exception:
            pass

        # Save HTML for debugging
        html_path = os.path.join(OUTPUT_DIR, "_fb_page_debug.html")
        try:
            html = page.content()
            with open(html_path, "w", encoding="utf-8") as f:
                f.write(html)
            print(f"Saved page HTML to {html_path} for debugging")
        except Exception:
            pass

        print("\nScrolling and extracting URLs...")
        urls = set()
        no_new_count = 0
        prev_count = 0

        for i in range(300):
            try:
                page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
            except Exception:
                time.sleep(1)
                continue
            time.sleep(1.2)
            try:
                page.evaluate("window.scrollBy(0, -400)")
            except Exception:
                pass
            time.sleep(0.4)
            try:
                page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
            except Exception:
                pass
            time.sleep(0.8)

            try:
                found = page.evaluate("""() => {
                    const all = new Set();
                    
                    // Strategy 1: Links with /reel/ or /videos/
                    document.querySelectorAll('a[href*="/reel/"], a[href*="/videos/"]').forEach(el => {
                        const href = el.getAttribute('href') || el.href || '';
                        let m = href.match(/(https:\/\/www\.facebook\.com\/[^\/]+\/(?:reel|videos)\/\d+)/);
                        if (!m) m = href.match(/^\/(?:reel|videos)\/(\d+)/);
                        if (m) {
                            if (href.startsWith('http')) all.add(m[1]);
                            else all.add('https://www.facebook.com/' + m[1]);
                        }
                    });
                    
                    // Strategy 2: data-href
                    document.querySelectorAll('[data-href*="/reel/"]').forEach(el => {
                        const href = el.getAttribute('data-href') || '';
                        let m = href.match(/(https:\/\/www\.facebook\.com\/[^\/]+\/reel\/\d+)/);
                        if (!m) m = href.match(/^\/(?:reel)\/(\d+)/);
                        if (m) {
                            if (href.startsWith('http')) all.add(m[1]);
                            else all.add('https://www.facebook.com/reel/' + m[1]);
                        }
                    });
                    
                    // Strategy 2: Any element with href containing /reel/
                    document.querySelectorAll('[href*="/reel/"]').forEach(el => {
                        const href = el.getAttribute('href') || '';
                        const m = href.match(/(https:\\/\\/www\\.facebook\\.com\\/[^\\/]+\\/reel\\/\\d+)/);
                        if (m) all.add(m[1]);
                    });
                    
                    // Strategy 3: Data-href
                    document.querySelectorAll('[data-href*="/reel/"]').forEach(el => {
                        const href = el.getAttribute('data-href') || '';
                        const m = href.match(/(https:\\/\\/www\\.facebook\\.com\\/[^\\/]+\\/reel\\/\\d+)/);
                        if (m) all.add(m[1]);
                    });
                    
                    // Strategy 4: JSON in page source
                    try {
                        const html = document.documentElement.outerHTML;
                        const jsonMatches = html.match(/"permalink_url":\\s*"(https:\\/\\/www\\.facebook\\.com\\/[^"]+\\/reel\\/\\d+)"/g) || [];
                        jsonMatches.forEach(m => {
                            const u = m.match(/"permalink_url":\\s*"([^"]+)"/);
                            if (u) all.add(u[1]);
                        });
                    } catch(e) {}
                    
                    // Strategy 5: Search all script tags
                    document.querySelectorAll('script').forEach(s => {
                        const t = s.textContent;
                        if (t.includes('/reel/')) {
                            const reels = t.match(/(https:\\/\\/www\\.facebook\\.com\\/[^\\/]+\\/reel\\/\\d+)/g) || [];
                            reels.forEach(r => all.add(r));
                        }
                    });
                    
                    // Strategy 6: Look in window.__INITIAL_DATA__ or similar
                    try {
                        const dataKeys = Object.keys(window).filter(k => 
                            k.includes('INITIAL') || k.includes('DATA') || k.includes('SERVER')
                        );
                        dataKeys.forEach(k => {
                            try {
                                const str = JSON.stringify(window[k]);
                                const reels = str.match(/(https:\\/\\/www\\.facebook\\.com\\/[^\\/]+\\/reel\\/\\d+)/g) || [];
                                reels.forEach(r => all.add(r));
                            } catch(e) {}
                        });
                    } catch(e) {}
                    
                    return Array.from(all);
                }""")
            except Exception:
                found = []

            urls.update(found or [])

            if (i + 1) % 10 == 0:
                print(f"  [Scroll {i+1}] Total URLs: {len(urls)}")

            if len(urls) == prev_count:
                no_new_count += 1
            else:
                no_new_count = 0
            prev_count = len(urls)

            if no_new_count >= 20:
                print(f"Stopping after {i+1} scrolls (no new URLs).")
                break

        # Save cookies
        cookies = context.cookies()
        save_cookies(cookies)

        # Save URLs
        url_list = sorted(urls)
        with open(URLS_FILE, "w", encoding="utf-8") as f:
            json.dump(url_list, f, indent=2, ensure_ascii=False)
        print(f"\nSaved {len(url_list)} URLs to {URLS_FILE}")

        context.close()

    if url_list:
        print("\n=== Starting download ===")
        download_videos(url_list)


def save_cookies(cookies):
    lines = ["# Netscape HTTP Cookie File", ""]
    for c in cookies:
        if "facebook.com" not in c.get("domain", ""):
            continue
        domain = c.get("domain", ".").lstrip(".")
        include_sub = "TRUE"
        path = c.get("path", "/")
        secure = "TRUE" if c.get("secure") else "FALSE"
        expiry = str(int(c.get("expires", 0)))
        name = c.get("name", "")
        value = c.get("value", "")
        lines.append(f".{domain}\t{include_sub}\t{path}\t{secure}\t{expiry}\t{name}\t{value}")
    with open(COOKIES_FILE, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(lines) + "\n")
    print(f"Exported cookies to {COOKIES_FILE}")


def sanitize_filename(name):
    invalid = r'<>:"/\|?*'
    for ch in invalid:
        name = name.replace(ch, "_")
    return name.strip() or "video"


def organize_download(filepath, info_dict):
    title = sanitize_filename(info_dict.get("title") or "Video")
    video_id = info_dict.get("id") or "unknown"
    folder_name = f"{title} [{video_id}]"
    folder_path = os.path.join(OUTPUT_DIR, folder_name)
    os.makedirs(folder_path, exist_ok=True)

    desc = info_dict.get("description") or info_dict.get("title") or ""
    desc_path = os.path.join(folder_path, "desc.txt")
    with open(desc_path, "w", encoding="utf-8") as f:
        f.write(desc)

    dest_path = os.path.join(folder_path, f"{title} [{video_id}].mp4")
    if os.path.exists(filepath) and os.path.abspath(filepath) != os.path.abspath(dest_path):
        if os.path.exists(dest_path):
            os.remove(dest_path)
        os.rename(filepath, dest_path)

    print(f"Organized: {folder_name}")


def download_videos(urls):
    import yt_dlp

    temp_out = os.path.join(OUTPUT_DIR, "%(title)s [%(id)s].%(ext)s")

    ydl_opts = {
        "outtmpl": temp_out,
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
                    filename = ydl.prepare_filename(info)
                    if os.path.exists(filename):
                        organize_download(filename, info)
                        downloaded += 1
                    else:
                        base, _ = os.path.splitext(filename)
                        for ext in [".mp4", ".mkv", ".webm"]:
                            alt = base + ext
                            if os.path.exists(alt):
                                organize_download(alt, info)
                                downloaded += 1
                                break
                        else:
                            print("  File not found after download")
                else:
                    print("  No info returned")
            except Exception as e:
                print(f"  FAILED: {e}", file=sys.stderr)

    print(f"\nDone. Downloaded: {downloaded}/{len(urls)}")


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"ERROR: {e}", file=sys.stderr)
        import traceback
        traceback.print_exc()
        sys.exit(1)
