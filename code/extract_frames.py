import cv2
import numpy as np
import os
import sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

video_path = r"D:\toystory\src\videoshort\mangobebe\Xoai_VE_SAN_xe_lua_o_choi_e_be_choi_ap_chuot_ong_vai_vui_that_vui_rui_ne\Xoai_VE_SAN_xe_lua_o_choi_e_be_choi_ap_chuot_ong_vai_vui_that_vui_rui_ne.mp4"
output_dir = r"D:\toystory\src\videoshort\mangobebe\Xoai_VE_SAN_xe_lua_o_choi_e_be_choi_ap_chuot_ong_vai_vui_that_vui_rui_ne"
os.makedirs(output_dir, exist_ok=True)

cap = cv2.VideoCapture(video_path)
fps = cap.get(cv2.CAP_PROP_FPS)
duration = cap.get(cv2.CAP_PROP_FRAME_COUNT) / fps
print(f"Video: {video_path}")
print(f"FPS: {fps}, Duration: {duration:.1f}s")

timestamps = [0, 5, 10, 15, 20, 25, 30, 35, 40, 45]

for ts in timestamps:
    if ts >= duration:
        continue
    cap.set(cv2.CAP_PROP_POS_MSEC, ts * 1000)
    ret, frame = cap.read()
    if ret:
        filename = os.path.join(output_dir, f"frame_{ts}s.jpg")
        cv2.imwrite(filename, frame)
        print(f"Saved: {filename}")

cap.release()
print("\nDone extracting frames!")
