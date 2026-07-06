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

# Check every second for first 20s, every 2s for rest
check_times = list(range(0, 21)) + list(range(20, int(duration) + 1, 2))

print(f"Scanning {len(check_times)} frames for '{logo_text}'...\n")

found_positions = []

for ts in check_times:
    cap.set(cv2.CAP_PROP_POS_MSEC, ts * 1000)
    ret, frame = cap.read()
    if not ret:
        continue

    # Use default psm, try both gray and color
    for img in [cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY), frame]:
        data = pytesseract.image_to_data(img, output_type=pytesseract.Output.DICT)
        for i, text in enumerate(data["text"]):
            if logo_text.upper() in text.upper():
                x = data["left"][i]
                y = data["top"][i]
                w = data["width"][i]
                h = data["height"][i]
                conf = data["conf"][i]
                found_positions.append((ts, x, y, w, h, conf))
                print(f"  {ts}s [{('gray' if len(img.shape)==2 else 'color')}]: '{text}' at ({x}, {y}, {w}, {h}) conf={conf}")

cap.release()

print(f"\nTotal: {len(found_positions)} occurrences")
if found_positions:
    print("\nAll detections:")
    for pos in found_positions:
        print(f"  {pos[0]}s: ({pos[1]}, {pos[2]}, {pos[3]}, {pos[4]}) conf={pos[5]}")
