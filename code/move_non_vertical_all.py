import os
import sys
import subprocess
import json
import shutil

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
sys.stderr.reconfigure(encoding="utf-8", errors="replace")

BASE_DIR = r"D:\toystory\src\videoshort"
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
    moved_folders = 0
    skipped_folders = 0
    errors = 0

    for channel in os.listdir(BASE_DIR):
        channel_path = os.path.join(BASE_DIR, channel)
        if not os.path.isdir(channel_path):
            continue
        if os.path.abspath(channel_path) == os.path.abspath(DEST_DIR):
            continue
        if channel_path.startswith(os.path.abspath(DEST_DIR)):
            continue

        for video_folder in os.listdir(channel_path):
            video_path = os.path.join(channel_path, video_folder)
            if not os.path.isdir(video_path):
                continue

            mp4_files = [f for f in os.listdir(video_path) if f.lower().endswith('.mp4')]
            if not mp4_files:
                continue

            has_non_9x16 = False
            for mp4 in mp4_files:
                mp4_path = os.path.join(video_path, mp4)
                info = get_video_info(mp4_path)
                if not info:
                    has_non_9x16 = True
                    errors += 1
                    break
                w, h = info
                if not is_9x16(w, h):
                    has_non_9x16 = True
                    break

            if has_non_9x16:
                target_parent = os.path.join(DEST_DIR, channel)
                os.makedirs(target_parent, exist_ok=True)
                target_path = os.path.join(target_parent, video_folder)
                if os.path.exists(target_path):
                    base, ext = os.path.splitext(video_folder)
                    target_path = os.path.join(target_parent, f"{base}_copy")
                try:
                    shutil.move(video_path, target_path)
                    print(f"Moved: {channel}/{video_folder}")
                    moved_folders += 1
                except Exception as e:
                    print(f"  ERROR moving {video_path}: {e}")
                    errors += 1
            else:
                skipped_folders += 1

    print(f"\nDone. Moved folders: {moved_folders}, Skipped (all 9:16): {skipped_folders}, Errors: {errors}")


if __name__ == "__main__":
    main()
