import subprocess
import os
import sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

video_path = r"D:\toystory\src\videoshort\mangobebe\Xoai_VE_SAN_xe_lua_o_choi_e_be_choi_ap_chuot_ong_vai_vui_that_vui_rui_ne\Xoai_VE_SAN_xe_lua_o_choi_e_be_choi_ap_chuot_ong_vai_vui_that_vui_rui_ne.mp4"
logo_path = r"D:\toystory\taphoadochoi.png"
output_path = r"D:\toystory\output\Xoai_VE_SAN_xe_lua_o_choi_e_be_choi_ap_chuot_ong_vai_vui_that_vui_rui_ne.mp4"

# Detect positions (from earlier scan)
# At ~4-16s: MANGOBEBE at (119, 304, 200, 20)
# At ~44-46s: MANGOBEBE at (661, 535, 199, 19)

# Use white background rectangle + logo overlay
# The logo will be scaled to match the text size, with white background behind it

filter_complex = (
    f"[1:v]scale=200:20[logo];"
    f"color=c=white:s=200x20[bg1];"
    f"[bg1][logo]overlay=0:0[logo1];"
    f"[1:v]scale=199:19[logo2];"
    f"color=c=white:s=199x19[bg2];"
    f"[bg2][logo2]overlay=0:0[logo2_final];"
    f"[0:v][logo1]overlay=119:304:enable='between(t,4,16)'[tmp1];"
    f"[tmp1][logo2_final]overlay=661:535:enable='between(t,44,46)'"
)

cmd = [
    "ffmpeg",
    "-i", video_path,
    "-i", logo_path,
    "-filter_complex", filter_complex,
    "-c:a", "copy",
    "-y", output_path
]

print("Running ffmpeg with white background + logo overlay...")
result = subprocess.run(cmd, capture_output=True, text=True)

if result.returncode == 0:
    print(f"Success! Output saved to: {output_path}")
else:
    print(f"Error: {result.stderr}")
    sys.exit(1)
