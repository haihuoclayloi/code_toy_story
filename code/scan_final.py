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

# Scan: every 0.3s, only top-left and bottom-right regions
check_times = [i * 0.3 for i in range(int(duration / 0.3) + 1)]

print(f"Scanning {len(check_times)} frames...\n")

found_positions = []

for ts in check_times:
    cap.set(cv2.CAP_PROP_POS_MSEC, ts * 1000)
    ret, frame = cap.read()
    if not ret:
        continue
    
    # Region 1: top-left (around 119, 304) - wider search area
    r1 = frame[270:370, 100:350]
    # Region 2: bottom-right (around 661, 535) - wider search area
    r2 = frame[510:600, 620:800]
    
    for idx, (region, ox, oy) in enumerate([(r1, 100, 270), (r2, 620, 510)]):
        data = pytesseract.image_to_data(region, output_type=pytesseract.Output.DICT)
        for i, text in enumerate(data["text"]):
            if "MANGOBEBE" in text.upper():
                x = data["left"][i] + ox
                y = data["top"][i] + oy
                w = data["width"][i]
                h = data["height"][i]
                conf = data["conf"][i]
                tag = "top-left" if idx == 0 else "bottom-right"
                found_positions.append((round(ts, 1), x, y, w, h, conf, tag))
                print(f"  {round(ts,1)}s [{tag}]: '{text}' at ({x}, {y}, {w}, {h}) conf={conf}")

cap.release()

print(f"\nTotal: {len(found_positions)} occurrences")
if found_positions:
    print("\nAll detections:")
    for pos in found_positions:
        print(f"  {pos[0]}s [{pos[6]}]: ({pos[1]}, {pos[2]}, {pos[3]}, {pos[4]}) conf={pos[5]}")

# Merge into time ranges
print("\nTime ranges:")
if found_positions:
    by_region = {}
    for pos in found_positions:
        tag = pos[6]
        if tag not in by_region:
            by_region[tag] = []
        by_region[tag].append(pos[0])
    for tag, times in by_region.items():
        times = sorted(set(times))
        start = times[0]
        end = times[0]
        ranges = []
        for t in times[1:]:
            if t <= end + 0.6:
                end = t
            else:
                ranges.append((start, end))
                start = t
                end = t
        ranges.append((start, end))
        print(f"  [{tag}]:")
        for r in ranges:
            print(f"    {r[0]}s - {r[1]+0.3}s")
