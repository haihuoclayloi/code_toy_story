import cv2
import pytesseract
import os
import sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

os.environ["TESSDATA_PREFIX"] = r"C:\Program Files\Tesseract-OCR\tessdata"
pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

input_dir = r"D:\toystory\src\videoshort\joyodochoigo\input"

# Find first mp4
for root, dirs, files in os.walk(input_dir):
    for f in files:
        if f.lower().endswith('.mp4'):
            video_path = os.path.join(root, f)
            print(f"Testing video: {video_path}")
            cap = cv2.VideoCapture(video_path)
            fps = cap.get(cv2.CAP_PROP_FPS)
            duration = cap.get(cv2.CAP_PROP_FRAME_COUNT) / fps
            print(f"Duration: {duration:.1f}s, FPS: {fps}")
            
            # Check a few frames
            for ts in [0, 2, 5, 10, 15, 20, 25, 30]:
                cap.set(cv2.CAP_PROP_POS_MSEC, ts * 1000)
                ret, frame = cap.read()
                if ret:
                    data = pytesseract.image_to_data(frame, output_type=pytesseract.Output.DICT)
                    for i, text in enumerate(data["text"]):
                        if "MANGOBEBE" in text.upper():
                            print(f"  {ts}s: '{text}' at ({data['left'][i]}, {data['top'][i]}, {data['width'][i]}, {data['height'][i]})")
            cap.release()
            break
    else:
        continue
    break
