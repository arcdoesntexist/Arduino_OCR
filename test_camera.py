import cv2
import os

# 1. ตั้งชื่อโฟลเดอร์และชื่อไฟล์ที่ต้องการ
target_folder = "input_images"
target_file = "captured_frame.jpg"
target_path = os.path.join(target_folder, target_file)

# สร้างโฟลเดอร์ถ้ายังไม่มี
if not os.path.exists(target_folder):
    os.makedirs(target_folder)
    print(f"สร้างโฟลเดอร์ {target_folder} เรียบร้อยแล้ว")

cap = cv2.VideoCapture(0)

print("กด 's' เพื่อ Capture (ไฟล์เก่าจะถูกลบทันที) | กด 'q' เพื่อออก")

while True:
    ret, frame = cap.read()
    if not ret:
        break

    cv2.imshow('Camera Feed', frame)
    key = cv2.waitKey(1) & 0xFF

    if key == ord('s'):
        # 2. ตรวจสอบและลบไฟล์เก่าทิ้งก่อน (เพื่อให้แน่ใจว่าเป็นไฟล์ใหม่สดๆ)
        if os.path.exists(target_path):
            try:
                os.remove(target_path)
                print("--- ลบไฟล์เก่าออกแล้ว ---")
            except PermissionError:
                print("ไฟล์กำลังถูกใช้งานอยู่ ไม่สามารถลบได้")

        # 3. บันทึกไฟล์ใหม่ลงไปในชื่อเดิม
        cv2.imwrite(target_path, frame)
        print(f"บันทึกไฟล์ใหม่ที่: {target_path}")

    elif key == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()