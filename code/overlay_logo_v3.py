import cv2
import numpy as np
from PIL import Image
import os
import sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

video_path = r"D:\toystory\src\videoshort\mangobebe\Xoai_VE_SAN_xe_lua_o_choi_e_be_choi_ap_chuot_ong_vai_vui_that_vui_rui_ne\Xoai_VE_SAN_xe_lua_o_choi_e_be_choi_ap_chuot_ong_vai_vui_that_vui_rui_ne.mp4"
logo_path = r"D:\toystory\taphoadochoi.png"
output_path = r"D:\toystory\output\Xoai_VE_SAN_xe_lua_o_choi_e_be_choi_ap_chuot_ong_vai_vui_that_vui_rui_ne.mp4"

os.makedirs(os.path.dirname(output_path), exist_ok=True)

# Load logo
logo = Image.open(logo_path)
print(f"Logo size: {logo.size}")

# Logo positions and time ranges (x, y, width, height, start_time, end_time)
logo_positions = [
    (119, 304, 200, 22, 4, 16),
    (661, 535, 199, 21, 44, 46)
]

cap = cv2.VideoCapture(video_path)
fps = cap.get(cv2.CAP_PROP_FPS)
width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

print(f"Video: {width}x{height}, {fps} fps, {total_frames} frames")

# Prepare logo overlays for each position
overlays = []
for x, y, w, h, start_t, end_t in logo_positions:
    # Scale logo to match text size
    logo_resized = logo.resize((w, h), Image.Resampling.LANCZOS)
    # Create white background + logo
    bg = Image.new("RGBA", (w, h), (255, 255, 255, 255))
    bg.paste(logo_resized, (0, 0), logo_resized)
    overlays.append((bg, x, y, start_t, end_t))
    print(f"  Logo overlay at ({x},{y}) size {w}x{h} from {start_t}s to {end_t}s")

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

    # Apply overlays
    for bg, x, y, start_t, end_t in overlays:
        if start_t <= current_time <= end_t:
            frame_pil.paste(bg, (x, y), bg)

    # Convert back to BGR for OpenCV
    frame_bgr = cv2.cvtColor(np.array(frame_pil.convert("RGB")), cv2.COLOR_RGB2BGR)
    out.write(frame_bgr)

    if frame_count % 100 == 0:
        print(f"  Processed {frame_count}/{total_frames} frames")

cap.release()
out.release()

print(f"\nDone! Output saved to: {output_path}")
