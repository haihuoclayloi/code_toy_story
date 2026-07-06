import subprocess
import os
import sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

video_path = r"D:\toystory\src\videoshort\mangobebe\Xoai_VE_SAN_xe_lua_o_choi_e_be_choi_ap_chuot_ong_vai_vui_that_vui_rui_ne\Xoai_VE_SAN_xe_lua_o_choi_e_be_choi_ap_chuot_ong_vai_vui_that_vui_rui_ne.mp4"
logo_path = r"D:\toystory\taphoadochoi.png"
output_path = os.path.join(os.path.dirname(video_path), "output.mp4")

# Logo positions and time ranges
# Position 1: top-left, visible 4s-16s
# Position 2: bottom-right, visible 44s-46s

# Create a scaled logo that matches the text size (approximately 200x20)
# We'll use ffmpeg to do the overlay

filter_complex = (
    f"[1:v]scale=200:20[logo];"
    f"[0:v][logo]overlay=119:304:enable='between(t,4,16)'[tmp];"
    f"[tmp][logo]overlay=661:535:enable='between(t,44,46)'"
)

cmd = [
    "ffmpeg", "-i", video_path, "-i", logo_path,
    "-filter_complex", filter_complex,
    "-c:a", "copy",
    "-y", output_path
]

print("Running ffmpeg...")
print(f"Command: {' '.join(cmd)}\n")

result = subprocess.run(cmd, capture_output=True, text=True)

if result.returncode == 0:
    print(f"\nSuccess! Output saved to: {output_path}")
else:
    print(f"\nError: {result.stderr}")
    sys.exit(1)
