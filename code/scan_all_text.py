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

# Check every 1 second
check_times = list(range(0, int(duration) + 1, 1))

print(f"Scanning {len(check_times)} frames for text...\n")

for ts in check_times:
    cap.set(cv2.CAP_PROP_POS_MSEC, ts * 1000)
    ret, frame = cap.read()
    if not ret:
        continue

    # Crop top region where watermarks typically appear (y: 0-500, full width)
    h, w = frame.shape[:2]
    top_region = frame[0:400, 0:w]
    
    gray = cv2.cvtColor(top_region, cv2.COLOR_BGR2GRAY)
    
    # Try with different PSM modes
    for psm in [6, 3, 11]:
        custom_config = f'--psm {psm}'
        data = pytesseract.image_to_data(gray, config=custom_config, output_type=pytesseract.Output.DICT)
        
        for i, text in enumerate(data["text"]):
            if text.strip():
                x = data["left"][i]
                y = data["top"][i]
                bw = data["width"][i]
                bh = data["height"][i]
                conf = data["conf"][i]
                if conf > 30:  # Only show confident detections
                    print(f"  {ts}s (PSM{psm}): '{text}' at ({x}, {y}, {bw}, {bh}) conf={conf}")

cap.release()
