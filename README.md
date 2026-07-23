จัดให้ครับ! นี่คือไฟล์ `README.md` แบบสวยงาม ครบครัน และอ่านง่าย พร้อมนำไปแปะใน Repository บน GitHub/GitLab ได้ทันทีครับ

---

# 📄 README.md

```markdown
# 🔍 Python OCR with Tesseract & OpenCV

ระบบอ่านข้อความจากภาพ (Optical Character Recognition - OCR) อย่างง่ายด้วย Python โดยใช้ **OpenCV** ในการโหลดภาพ และ **PyTesseract** ในการแปลงข้อความจากภาพออกมาเป็น Text

---

## 🛠️ Prerequisites (สิ่งที่ต้องมีในเครื่อง)

1. **Python 3.x**
2. **Tesseract-OCR Engine** (สำหรับ Windows)
   * ดาวน์โหลดและติดตั้ง Tesseract OCR จากนั้นนำ Path ไปใส่ใน **System Environment Variables**:
     ```text
     C:\Program Files\Tesseract-OCR
     ```

---

## 📦 Installation (การติดตั้ง Libraries)

เปิด Terminal / Command Prompt แล้วสั่งรันคำสั่งต่อไปนี้:

```bash
pip install opencv-python pytesseract numpy pillow

```

---

## 📁 Directory Structure (โครงสร้างโฟลเดอร์)

จัดวางโครงสร้างไฟล์ในโปรเจกต์ดังนี้:

```text
Arduino_OCR/
├── images/
│   └── easy_text.png    # ไฟล์รูปภาพที่ต้องการทำ OCR
└── main.py              # ไฟล์สคริปต์หลัก

```

> **⚠️ ข้อควรระวังในการ Copy Code:**
> หากพิมพ์หรือก๊อปปี้ชื่อไฟล์ เช่น `"images/easy_text.png"` แล้วเจอ Error `TypeError: Unsupported image object` ให้ลอง **ลบส่วนนามสกุล `.png` แล้วพิมพ์ใหม่ด้วยตัวเอง** เพื่อป้องกันปัญหาตัวอักษรล่องหน (Non-breaking space / Unicode formatting) ที่อาจติดมาจากหน้าเว็บ

---

## 🚀 Usage (วิธีใช้งาน)

1. วางไฟล์รูปภาพไว้ในโฟลเดอร์ `images/easy_text.png`
2. สั่งรันไฟล์ `main.py`:

```bash
python main.py

```

---

## 💻 Source Code (`main.py`)

```python
import cv2
import pytesseract

# Read image
easy_text_path = "images/easy_text.png"
easy_img = cv2.imread(easy_text_path)

# Convert to text
text = pytesseract.image_to_string(easy_img)
print(text)

```

---

## 🐛 Troubleshooting & Common Errors

* **`TypeError: Unsupported image object`**
* เกิดจาก `cv2.imread()` หาไฟล์ไม่เจอแล้วส่งค่า `None` ให้ Tesseract
* **วิธีแก้:** ตรวจสอบว่ามีโฟลเดอร์ `images` และไฟล์ภาพอยู่จริง หรือลองลบข้อความสตริงชื่อไฟล์ในโค้ดแล้วพิมพ์ใหม่ด้วยตัวเอง


* **`TesseractNotFoundError`**
* เกิดจาก Python หาตัวโปรแกรม Tesseract ในเครื่องไม่เจอ
* **วิธีแก้:** ตรวจสอบการตั้งค่า System Path ของ Windows ให้ครอบคลุม `C:\Program Files\Tesseract-OCR`



```

```
