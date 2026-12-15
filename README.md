# Text2Hex: OCR to Binary and Hex Display

Text2Hex reads text from a camera or image with **Tesseract OCR**, then shows each character's 8-bit binary value on **8 LEDs** and its decimal, hex and binary values on a **16x2 LCD**, driven by an **ESP32**.

ถอดรหัสอักษรสู่เลขฐานสอง 8 digits (โปรเจกต์กลุ่ม วิชา 01236249 Fundamental of Digital System Design ปี 1 เทอม 2 สจล.)

---

## Demo & Poster

**Presentation:** [Watch on YouTube](https://youtu.be/WzKdTVYKgSQ)

<a href="docs/poster.png"><img src="docs/poster.png" width="480" alt="Text2Hex project poster"></a>

---

## Overview

Reading binary and hexadecimal values from text is hard to picture when first learning digital systems. Text2Hex makes it visible: pick a character from a real image and see its bits light up, then combine two characters with AND or OR and compare the result.

### Key Features

* **Two Image Sources:** Capture from a webcam or read an image file.
* **Text Detection:** Lists the detected lines and saves an image with a box around each detected word.
* **Base Conversion:** Shows decimal, hex and 8-bit binary for a selected character.
* **Bitwise Logic:** Applies AND or OR to two characters from the same line.
* **Streaming:** Sends every character in a line to the display, one per second.
* **Simulation Mode:** Runs in the terminal with an LCD preview when no ESP32 is connected.

---

## System Architecture

![System overview](docs/system-overview.png)

1. **Input:** OpenCV captures a frame or loads an image.
2. **OCR:** Tesseract extracts the text, and the user selects a line and a character.
3. **Processing:** Python converts the character or calculates the AND/OR result.
4. **Output:** The values go to the ESP32 over USB serial at 115200 baud, which updates the LEDs and LCD.

| Serial Message | Example | Action |
| --- | --- | --- |
| `LED:<value>` | `LED:83` | Shows the value in binary on the LEDs |
| `LCD:<line1>\|<line2>` | `LCD:Char:'S' Dec:83\|Hex:53 01010011` | Writes both LCD lines |

<details>
<summary>Flowchart</summary>

![Flowchart](docs/flowchart.png)

</details>

---

## Example Output

Selecting `S` and applying AND with `t`:

```text
--- Comparison Logic (AND) ---
 Value A (Main):   'S' -> Dec: 83  | Hex: 0x53 | Bin: 01010011
 Value B (Target): 't' -> Dec: 116 | Hex: 0x74 | Bin: 01110100
                -----------------------------------
 RESULT           : 'P' -> Dec: 80  | Hex: 0x50 | Bin: 01010000

  ┌──────────────────┐
  │ 'S' AND 't'='P'  │
  │ Dec:80 01010000  │
  └──────────────────┘
```

Words detected in the sample image:

![OCR result with detected words outlined](output_images/test_output.png)

---

## Hardware

| Component | Connection |
| --- | --- |
| **ESP32 WROOM 32D** | USB to the computer |
| **16x2 I2C LCD** | SDA = GPIO21, SCL = GPIO22, address `0x27` |
| **8 LEDs with resistors** | See below |

| Bit | 7 (MSB) | 6 | 5 | 4 | 3 | 2 | 1 | 0 (LSB) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **GPIO** | 23 | 27 | 26 | 19 | 18 | 5 | 4 | 2 |

These pins come from the firmware. The circuit drawing on the poster uses different LED pins, so follow this table when wiring.

---

## Repository Structure

```text
Arduino_OCR/
├── function.py                  # Main program: OCR, conversion, logic and serial
├── test_camera.py               # Standalone webcam capture test
├── Arduino/Arduino_OCR/         # ESP32 firmware
├── input_images/                # Sample and captured images
├── output_images/               # OCR result with detected words outlined
├── docs/                        # Poster and diagrams
├── pyproject.toml               # Python dependencies
└── uv.lock
```

---

## Getting Started

### 1. Upload the firmware

1. Open `Arduino/Arduino_OCR/Arduino_OCR.ino` in the [Arduino IDE](https://www.arduino.cc/en/software).
2. Install the ESP32 board package and the **LiquidCrystal_I2C** library.
3. Upload to the ESP32, then close the Serial Monitor so Python can use the port.

### 2. Run the program

1. Install [Tesseract OCR](https://github.com/tesseract-ocr/tesseract) and add it to your system `PATH`.
2. Set `PORT` in `function.py` to your ESP32 port (default `COM4`).
3. From the repository folder, install the dependencies and start the program:

```bash
pip install opencv-python pytesseract pyserial
python function.py
```

Choose `1` for the camera (press `S` to capture, `Q` to cancel) or `2` for the sample image. To read another image, change the path in `main()`.

### Controls

| Input | Action |
| --- | --- |
| `1`, `2`, ... | Select a character as Slot A and display it |
| `a` / `o` | AND / OR Slot A with another character |
| `-1` | Stream the whole line |
| `t` | Send custom text to the LCD |
| `r` | Clear the LEDs, LCD and Slot A |
| `b` | Back to the list of lines |

---

## Troubleshooting

* **`TesseractNotFoundError`:** Tesseract is not installed or not in `PATH`. Restart the terminal after changing `PATH`.
* **"Can't connect to Serial":** Check `PORT` and close the Serial Monitor. The program continues in Simulation Mode.

## Known Limitations

* Accuracy depends on the image. Tesseract can misread case, spacing and symbols.
* The display is designed for 8-bit values. Characters above 255, such as curly quotes or Thai letters, do not display correctly.
* A `|` character breaks the LCD layout because the serial message uses it as a separator.

## Future Improvements

* Replace Tesseract with a custom-trained machine learning model.
* Support more languages.

---

## Author

* **GitHub:** [@arcdoesntexist](https://github.com/arcdoesntexist)
* **Team:** Group project by three students, credited on the [poster](docs/poster.png)
* **Program:** IoT System and Information Engineering, KMITL
