import cv2
import pytesseract
import os
import sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

os.environ["TESSDATA_PREFIX"] = r"C:\Program Files\Tesseract-OCR\tessdata"
pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

video_path = r"D:\toystory\src\videoshort\mangobebe\Xoai_VE_SAN_xe_lua_o_choi_e_be_choi_ap_chuot_ong_vai_vui_that_vui_rui_ne\Xoai_VE_SAN_xe_lua_o_choi_e_be_choi_ap_chuot_ong_vai_vui_that_vui_rui_ne.mp4"
logo_text = "MANGOBEBE"

cap = cv2.VideoCapture(video_path)
fps = cap.get(cv2.CAP_PROP_FPS)
duration = cap.get(cv2.CAP_PROP_FRAME_COUNT) / fps

# Check every 2 seconds throughout the video
check_times = list(range(0, int(duration) + 1, 2))

print(f"Scanning {len(check_times)} frames throughout the video...\n")

found_positions = []

for ts in check_times:
    cap.set(cv2.CAP_PROP_POS_MSEC, ts * 1000)
    ret, frame = cap.read()
    if not ret:
        continue

    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    data = pytesseract.image_to_data(gray, output_type=pytesseract.Output.DICT)

    for i, text in enumerate(data["text"]):
        if logo_text.upper() in text.upper():
            x = data["left"][i]
            y = data["top"][i]
            w = data["width"][i]
            h = data["height"][i]
            conf = data["conf"][i]
            found_positions.append((ts, x, y, w, h, conf))
            print(f"  {ts}s: '{text}' at ({x}, {y}, {w}, {h}) conf={conf}")

cap.release()

print(f"\nTotal occurrences: {len(found_positions)}")

# Determine time ranges
if found_positions:
    print("\nDetected time ranges:")
    current_start = found_positions[0][0]
    current_end = found_positions[0][0]
    for pos in found_positions[1:]:
        if pos[0] == current_end + 2:
            current_end = pos[0]
        else:
            print(f"  {current_start}s - {current_end + 2}s")
            current_start = pos[0]
            current_end = pos[0]
    print(f"  {current_start}s - {current_end + 2}s")
