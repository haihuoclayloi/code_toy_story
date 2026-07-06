import cv2
import pytesseract
import os
import sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

os.environ["TESSDATA_PREFIX"] = r"C:\Program Files\Tesseract-OCR\tessdata"
pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

video_path = r"D:\toystory\src\videoshort\mangobebe\Xoai_VE_SAN_xe_lua_o_choi_e_be_choi_ap_chuot_ong_vai_vui_that_vui_rui_ne\Xoai_VE_SAN_xe_lua_o_choi_e_be_choi_ap_chuot_ong_vai_vui_that_vui_rui_ne.mp4"

cap = cv2.VideoCapture(video_path)
fps = cap.get(cv2.CAP_PROP_FPS)
duration = cap.get(cv2.CAP_PROP_FRAME_COUNT) / fps

# Scan entire video every 0.5 seconds at top-left area
check_times = [i * 0.5 for i in range(int(duration * 2) + 1)]

print(f"Scanning EVERY 0.5s ({len(check_times)} frames) for MANGOBEBE...\n")

found_positions = []

for ts in check_times:
    cap.set(cv2.CAP_PROP_POS_MSEC, ts * 1000)
    ret, frame = cap.read()
    if not ret:
        continue
    
    h, w = frame.shape[:2]
    # Check top-left area (first scan found it at 119,304)
    top_left = frame[250:400, 100:350]
    # Check bottom-right area (found it at 661,535)
    bottom_right = frame[500:700, 630:800]
    
    for region, region_name in [(top_left, "top-left"), (bottom_right, "bottom-right")]:
        data = pytesseract.image_to_data(region, output_type=pytesseract.Output.DICT)
        for i, text in enumerate(data["text"]):
            if "MANGOBEBE" in text.upper():
                x = data["left"][i] + (100 if region_name == "top-left" else 630)
                y = data["top"][i] + (250 if region_name == "top-left" else 500)
                bw = data["width"][i]
                bh = data["height"][i]
                conf = data["conf"][i]
                found_positions.append((ts, x, y, bw, bh, conf, region_name))
                print(f"  {ts}s [{region_name}]: '{text}' at ({x}, {y}, {bw}, {bh}) conf={conf}")

cap.release()

print(f"\nTotal: {len(found_positions)} occurrences")
if found_positions:
    print("\nAll detections:")
    for pos in found_positions:
        print(f"  {pos[0]}s [{pos[6]}]: ({pos[1]}, {pos[2]}, {pos[3]}, {pos[4]}) conf={pos[5]}")

# Calculate time ranges
print("\nTime ranges:")
if found_positions:
    ranges = []
    current_start = found_positions[0][0]
    current_end = found_positions[0][0]
    for pos in found_positions[1:]:
        if pos[0] <= current_end + 1.0:  # within 1 second gap
            current_end = pos[0]
        else:
            ranges.append((current_start, current_end))
            current_start = pos[0]
            current_end = pos[0]
    ranges.append((current_start, current_end))
    for start, end in ranges:
        print(f"  {start}s - {end+0.5}s")
