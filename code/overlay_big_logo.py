import cv2
import numpy as np
from PIL import Image
import os

video_path = r"D:\toystory\src\videoshort\mangobebe\Xoai_VE_SAN_xe_lua_o_choi_e_be_choi_ap_chuot_ong_vai_vui_that_vui_rui_ne\Xoai_VE_SAN_xe_lua_o_choi_e_be_choi_ap_chuot_ong_vai_vui_that_vui_rui_ne.mp4"
logo_path = r"D:\toystory\taphoadochoi.png"
output_path = r"D:\toystory\src\videoshort\mangobebe\Xoai_VE_SAN_xe_lua_o_choi_e_be_choi_ap_chuot_ong_vai_vui_that_vui_rui_ne\output.mp4"

os.makedirs(os.path.dirname(output_path), exist_ok=True)

# Load logo
logo = Image.open(logo_path)
print(f"Logo size: {logo.size}")

# Logo overlays: format is (bg_image, x, y, start_time, end_time)
# Top-left: (119, 304) size 200x20 → make BIGGER: 300x40 with white background
# Bottom-right: (661, 535) size 200x20 → make BIGGER: 300x40 with white background
# Based on full scan, also cover 0-45.5s to be safe

logo_size = (300, 40)
logo_positions = [
    # (x, y, start_time, end_time)
    (119, 290, 0, 45.5),   # top-left, cover entire video
    (650, 525, 43, 45.5),  # bottom-right area
]

# Prepare overlays
overlays = []
for x, y, start_t, end_t in logo_positions:
    logo_resized = logo.resize(logo_size, Image.Resampling.LANCZOS)
    bg = Image.new("RGBA", logo_size, (255, 255, 255, 255))
    bg.paste(logo_resized, (0, 0), logo_resized)
    overlays.append((bg, x, y, start_t, end_t))
    print(f"  Overlay at ({x},{y}) size {logo_size[0]}x{logo_size[1]} from {start_t}s to {end_t}s")

cap = cv2.VideoCapture(video_path)
fps = cap.get(cv2.CAP_PROP_FPS)
width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

print(f"\nVideo: {width}x{height}, {fps} fps, {total_frames} frames")
print("Processing frames...")

fourcc = cv2.VideoWriter_fourcc(*"mp4v")
out = cv2.VideoWriter(output_path, fourcc, fps, (width, height))

frame_count = 0
while True:
    ret, frame = cap.read()
    if not ret:
        break

    current_time = frame_count / fps
    frame_count += 1

    # Convert to PIL
    frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    frame_pil = Image.fromarray(frame_rgb).convert("RGBA")

    # Apply overlays
    for bg, x, y, start_t, end_t in overlays:
        if start_t <= current_time <= end_t:
            frame_pil.paste(bg, (x, y), bg)

    # Convert back to BGR
    frame_bgr = cv2.cvtColor(np.array(frame_pil.convert("RGB")), cv2.COLOR_RGB2BGR)
    out.write(frame_bgr)

    if frame_count % 100 == 0:
        print(f"  Processed {frame_count}/{total_frames} frames ({current_time:.1f}s)")

cap.release()
out.release()

print(f"\nDone! Output: {output_path}")
