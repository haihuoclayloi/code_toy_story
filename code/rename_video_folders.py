import os
import sys
import re
import unicodedata

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
sys.stderr.reconfigure(encoding="utf-8", errors="replace")

BASE_DIR = r"D:\toystory\src\videoshort"
CHANNELS = ["joyodochoigo", "mangobebe", "tiemsachkawi", "toyandjoy"]
MAX_LEN = 150


def remove_diacritics(text):
    nfkd = unicodedata.normalize("NFKD", text)
    return "".join(c for c in nfkd if not unicodedata.combining(c))


def sanitize(name):
    name = remove_diacritics(name)
    name = re.sub(r"[^a-zA-Z0-9_]", "_", name)
    name = re.sub(r"_+", "_", name).strip("_")
    return name or "video"


def get_desc_text(desc_path):
    try:
        with open(desc_path, "r", encoding="utf-8") as f:
            lines = f.read().strip().splitlines()
        meaningful = []
        for line in lines:
            line = line.strip()
            if not line:
                continue
            if line.startswith("#"):
                break
            meaningful.append(line)
        text = " ".join(meaningful).strip()
        return text if text else None
    except Exception:
        return None


def main():
    for channel in CHANNELS:
        channel_path = os.path.join(BASE_DIR, channel)
        if not os.path.isdir(channel_path):
            continue

        renamed = 0
        errors = 0

        for folder in os.listdir(channel_path):
            folder_path = os.path.join(channel_path, folder)
            if not os.path.isdir(folder_path):
                continue

            desc_path = os.path.join(folder_path, "desc.txt")
            if not os.path.exists(desc_path):
                continue

            mp4_files = [f for f in os.listdir(folder_path) if f.lower().endswith('.mp4')]
            if not mp4_files:
                continue

            if folder.startswith("Video") or re.search(r'\[\d+\]$', folder):
                desc_text = get_desc_text(desc_path)
                if not desc_text:
                    continue

                safe_name = sanitize(desc_text)
                if len(safe_name) > MAX_LEN:
                    safe_name = safe_name[:MAX_LEN].rstrip("_")

                if not safe_name:
                    continue

                new_folder = safe_name
                if folder == new_folder:
                    continue

                if new_folder.lower() == "video":
                    new_folder = f"Video_{safe_name[:50]}"

                new_folder_path = os.path.join(channel_path, new_folder)
                if os.path.exists(new_folder_path):
                    new_folder = f"{safe_name}_copy2"
                    new_folder_path = os.path.join(channel_path, new_folder)
                    if os.path.exists(new_folder_path):
                        new_folder = f"{safe_name}_copy3"
                        new_folder_path = os.path.join(channel_path, new_folder)

                try:
                    os.rename(folder_path, new_folder_path)
                    print(f"Renamed: {folder} -> {new_folder}")
                    renamed += 1
                except Exception as e:
                    print(f"  ERROR: {folder}: {e}")
                    errors += 1
                    continue

                for mp4 in mp4_files:
                    old_mp4 = os.path.join(new_folder_path, mp4)
                    safe_mp4_name = safe_name + ".mp4"
                    new_mp4 = os.path.join(new_folder_path, safe_mp4_name)
                    if os.path.abspath(old_mp4).lower() == os.path.abspath(new_mp4).lower():
                        continue
                    try:
                        if os.path.exists(new_mp4):
                            base, ext = os.path.splitext(new_mp4)
                            new_mp4 = f"{base}_copy{ext}"
                        os.rename(old_mp4, new_mp4)
                        print(f"  Video: {mp4} -> {os.path.basename(new_mp4)}")
                    except Exception as e:
                        print(f"    ERROR video: {e}")

                new_desc = os.path.join(new_folder_path, "desc.txt")
                if os.path.exists(new_desc):
                    try:
                        with open(new_desc, "r", encoding="utf-8") as f:
                            content = f.read()
                        content = re.sub(r'\[\d+\]$', '', content).strip()
                        with open(new_desc, "w", encoding="utf-8") as f:
                            f.write(content + "\n")
                    except Exception:
                        pass

        print(f"\n{channel}: Renamed {renamed}, Errors: {errors}")


if __name__ == "__main__":
    main()
