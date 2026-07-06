import cv2
import numpy as np
from PIL import Image
import os
import sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

input_dir = r"D:\toystory\src\videoshort\joyodochoigo\input"
output_dir = os.path.join(input_dir, "output")
logo_path = r"D:\toystory\taphoadochoi.png"

os.makedirs(output_dir, exist_ok=True)

# Load and prepare logo (larger, with white background)
logo = Image.open(logo_path)
logo_size = (300, 40)
logo_resized = logo.resize(logo_size, Image.Resampling.LANCZOS)
bg = Image.new("RGBA", logo_size, (255, 255, 255, 255))
bg.paste(logo_resized, (0, 0), logo_resized)
print(f"Logo prepared: {logo_size[0]}x{logo_size[1]}")

# Logo position: top-left, similar to old videos
x, y = 119, 290

# Find all mp4 files
mp4_files = []
for root, dirs, files in os.walk(input_dir):
    # Skip output folder
    if os.path.abspath(root) == os.path.abspath(output_dir):
        continue
    for f in files:
        if f.lower().endswith('.mp4'):
            mp4_files.append(os.path.join(root, f))

print(f"Found {len(mp4_files)} videos to process\n")

for video_path in mp4_files:
    filename = os.path.basename(video_path)
    output_path = os.path.join(output_dir, filename)
    
    cap = cv2.VideoCapture(video_path)
    fps = cap.get(cv2.CAP_PROP_FPS)
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    duration = total_frames / fps
    
    fourcc = cv2.VideoWriter_fourcc(*"mp4v")
    out = cv2.VideoWriter(output_path, fourcc, fps, (width, height))
    
    frame_count = 0
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        
        current_time = frame_count / fps
        frame_count += 1
        
        # Convert BGR to RGB then to PIL Image
        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        frame_pil = Image.fromarray(frame_rgb).convert("RGBA")
        
        # Overlay logo for entire video
        frame_pil.paste(bg, (x, y), bg)
        
        # Convert back to BGR
        frame_bgr = cv2.cvtColor(np.array(frame_pil.convert("RGB")), cv2.COLOR_RGB2BGR)
        out.write(frame_bgr)
    
    cap.release()
    out.release()
    
    print(f"Done: {filename} ({duration:.1f}s, {total_frames} frames)")

print(f"\nAll {len(mp4_files)} videos processed!")
print(f"Output folder: {output_dir}")
