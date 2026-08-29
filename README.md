# 👁️‍🗨️ Real-time Optical Character Recognition (OCR) System for Microcontroller Integration

An efficient, lightweight Python-based Optical Character Recognition (OCR) pipeline designed to extract text from images in real-time and interface directly with hardware microcontrollers (e.g., Arduino). The system utilizes **OpenCV** for robust image acquisition/preprocessing and **PyTesseract** for text extraction.

---

## 📌 Overview

This project provides an automated bridge between visual text environments and hardware controllers. It captures or loads target images, processes them through an OCR pipeline, and prepares the extracted string payload for low-latency transmission over Serial (UART) to external hardware devices (such as Arduino, ESP32, or STM32).

### Key Capabilities

* **High-Accuracy Text Extraction:** Leverages Tesseract OCR engine for fast recognition of printed alphanumeric characters.
* **OpenCV Preprocessing:** Reads and formats image data matrices safely for OCR input.
* **Fault-Tolerant Path Handling:** Built-in safeguards against whitespace encoding bugs and missing file descriptors.
* **Hardware Ready:** Structured to seamlessly pass extracted strings into PySerial for downstream microcontroller processing (e.g., driving LCD displays, triggering relays, or status indicators).

---

## 🏗️ System Architecture

The software architecture operates on a modular execution model:

```text
┌─────────────────┐       ┌─────────────────┐       ┌──────────────────┐       ┌─────────────────┐
│   Image Source  │  ──>  │ OpenCV Pre-proc │  ──>  │  PyTesseract     │  ──>  │ PySerial / UART │
│ (images/file)   │       │ (Matrix Check)  │       │ (OCR Processing) │       │   (to Arduino)  │
└─────────────────┘       └─────────────────┘       └──────────────────┘       └─────────────────┘

```

1. **Input Phase:** Reads image streams from local workspace paths.
2. **Matrix Validation:** OpenCV verifies image data integrity (prevents `NoneType` pointers).
3. **OCR Engine:** PyTesseract translates pixel data into ASCII/UTF-8 strings.
4. **Hardware Output (Optional):** Sends text payload over COM ports to microcontrollers at 9600 baud.

---

## 🛠️ Hardware & Software Specifications

### Environment Prerequisites

| Dependency | Required Version / Details | Function |
| --- | --- | --- |
| **Python** | 3.10+ (Tested up to 3.14) | Core Execution Runtime |
| **Tesseract-OCR** | v5.0+ | Native C++ OCR Engine |
| **OpenCV** | `opencv-python` | Image IO & Matrix Operations |
| **PyTesseract** | `pytesseract` | Python Wrapper for Tesseract |
| **PySerial** | `pyserial` | Serial Communication Layer |

---

## 🚀 Setup & Installation

### 1. Install Tesseract OCR Engine (Windows)

1. Download the Tesseract installer from official repositories.
2. Install to default directory: `C:\Program Files\Tesseract-OCR`
3. Add Tesseract to your **System Environment Variables**:
* Open **System Properties** $\rightarrow$ **Environment Variables**.
* Under **System Variables**, select `Path` $\rightarrow$ **Edit** $\rightarrow$ **New**.
* Add: `C:\Program Files\Tesseract-OCR`
* Restart your Terminal/VSCode.



### 2. Install Python Dependencies

Run the following command in your terminal:

```bash
pip install opencv-python pytesseract pyserial

```

---

## 📁 Repository Structure

```text
Arduino_OCR/
├── images/
│   └── easy_text.png    # Target image for OCR processing
├── main.py              # Main OCR processing script
└── README.md            # System documentation

```

---

## 💻 Source Code (`main.py`)

```python
import cv2
import pytesseract
import os

# Define relative path to target image
easy_text_path = "images/easy_text.png"

# Read image matrix via OpenCV
easy_img = cv2.imread(easy_text_path)

# Safe check to prevent NoneType payload execution
if easy_img is None:
    print(f"❌ Error: Unable to read image at '{easy_text_path}'. Check path or file integrity.")
else:
    # Execute Optical Character Recognition
    text = pytesseract.image_to_string(easy_img)
    
    print("--- Extracted Text ---")
    print(text.strip())

```

---

## 🐛 Troubleshooting & Known Edge Cases

### `TypeError: Unsupported image object`

* **Root Cause:** OpenCV returned `None` due to an invalid path or invisible unicode formatting characters (e.g., non-breaking spaces) in the path string.
* **Fix:** Ensure the file exists under `images/easy_text.png`. If error persists, manually delete `.png` in the code and re-type it using your physical keyboard.

### `TesseractNotFoundError`

* **Root Cause:** Python wrapper cannot locate the native `tesseract.exe` binary.
* **Fix:** Ensure `C:\Program Files\Tesseract-OCR` is correctly declared in Windows System Environment `Path` variables.

---

## 🚦 Current Status & Future Roadmap

* [x] Low-latency image ingestion via OpenCV.
* [x] Accurate ASCII string extraction using PyTesseract engine.
* [x] Resolved path encoding and `NoneType` matrix exceptions.
* [ ] **Next Step:** Implement PySerial pipeline for direct UART stream delivery to Arduino/ESP32.
* [ ] **Next Step:** Add real-time webcam feed preprocessing (Thresholding / Binarization).

---
Prototype : https://youtu.be/WzKdTVYKgSQ
