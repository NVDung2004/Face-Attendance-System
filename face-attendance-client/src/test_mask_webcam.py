# import sys
# import os
# import cv2
# sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
# from ai_processor import AIProcessor
# ai = AIProcessor()

# cap = cv2.VideoCapture(0)  # Mở webcam

# while True:
#     ret, frame = cap.read()
#     if not ret:
#         print("Không lấy được frame từ webcam!")
#         break

#     # Resize nhỏ lại cho nhanh (nếu cần)
#     display = frame.copy()
#     face_img = cv2.resize(frame, (160, 160))

#     # Detect mask
#     has_mask = ai.detect_mask_yolo(face_img)
#     label = "Mask" if has_mask else "No Mask"
#     color = (0, 255, 0) if has_mask else (0, 0, 255)
#     cv2.putText(display, label, (30, 50), cv2.FONT_HERSHEY_SIMPLEX, 1.5, color, 3)

#     cv2.imshow("Mask Detection (press Q to quit)", display)
#     if cv2.waitKey(1) & 0xFF == ord('q'):
#         break

# cap.release()
# cv2.destroyAllWindows()