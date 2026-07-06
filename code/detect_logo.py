import cv2
import pytesseract
import os
import sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

os.environ["TESSDATA_PREFIX"] = r"C:\Program Files\Tesseract-OCR\tessdata"
pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

video_dir = r"D:\toystory\src\videoshort\mangobebe\Xoai_VE_SAN_xe_lua_o_choi_e_be_choi_ap_chuot_ong_vai_vui_that_vui_rui_ne"
logo_text = "MANGOBEBE"

frames = sorted([f for f in os.listdir(video_dir) if f.startswith("frame_") and f.endswith(".jpg")])

print(f"Analyzing {len(frames)} frames for '{logo_text}'...\n")

for frame_file in frames:
    frame_path = os.path.join(video_dir, frame_file)
    img = cv2.imread(frame_path)
    if img is None:
        continue

    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    data = pytesseract.image_to_data(gray, output_type=pytesseract.Output.DICT)

    found = False
    for i, text in enumerate(data["text"]):
        if logo_text.upper() in text.upper():
            x = data["left"][i]
            y = data["top"][i]
            w = data["width"][i]
            h = data["height"][i]
            conf = data["conf"][i]
            print(f"{frame_file}: FOUND '{text}' at ({x}, {y}, {w}, {h}) conf={conf}")
            found = True

    if not found:
        print(f"{frame_file}: NOT FOUND")
