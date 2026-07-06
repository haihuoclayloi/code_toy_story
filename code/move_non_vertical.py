import os
import sys
import subprocess
import json
import shutil

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
sys.stderr.reconfigure(encoding="utf-8", errors="replace")

BASE_DIR = r"D:\toystory\src\videoshort\Taphochobe1"
DEST_DIR = os.path.join(BASE_DIR, "not_9x16")
os.makedirs(DEST_DIR, exist_ok=True)


def get_video_info(path):
    try:
        result = subprocess.run(
            [
                "ffprobe",
                "-v", "error",
                "-select_streams", "v:0",
                "-show_entries", "stream=width,height",
                "-of", "json",
                path,
            ],
            capture_output=True,
            text=True,
            timeout=30,
        )
        data = json.loads(result.stdout)
        streams = data.get("streams", [])
        if not streams:
            return None
        w = streams[0].get("width", 0)
        h = streams[0].get("height", 0)
        return w, h
    except Exception as e:
        print(f"  ERROR reading {path}: {e}")
        return None


def is_9x16(w, h):
    if w <= 0 or h <= 0:
        return False
    ratio = w / h
    return abs(ratio - 9 / 16) < 0.1


def main():
    moved = 0
    skipped = 0
    errors = 0

    for root, dirs, files in os.walk(BASE_DIR):
        if root == DEST_DIR:
            continue
        for file in files:
            if not file.lower().endswith(".mp4"):
                continue
            full_path = os.path.join(root, file)
            info = get_video_info(full_path)
            if not info:
                errors += 1
                continue
            w, h = info
            if is_9x16(w, h):
                skipped += 1
            else:
                rel = os.path.relpath(root, BASE_DIR)
                target_dir = os.path.join(DEST_DIR, rel)
                os.makedirs(target_dir, exist_ok=True)
                target_path = os.path.join(target_dir, file)
                if os.path.exists(target_path):
                    base, ext = os.path.splitext(file)
                    target_path = os.path.join(target_dir, f"{base}_copy{ext}")
                shutil.move(full_path, target_path)
                desc_file = os.path.join(root, os.path.splitext(file)[0] + ".txt")
                if os.path.exists(desc_file):
                    target_desc = os.path.join(target_dir, os.path.splitext(file)[0] + ".txt")
                    if os.path.exists(target_desc):
                        base_desc, ext_desc = os.path.splitext(target_desc)
                        target_desc = f"{base_desc}_copy{ext_desc}"
                    shutil.move(desc_file, target_desc)
                moved += 1
                print(f"Moved: {file} ({w}x{h})")

    print(f"\nDone. Moved: {moved}, Skipped (9:16): {skipped}, Errors: {errors}")


if __name__ == "__main__":
    main()
