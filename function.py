import cv2
import pytesseract
import serial
import time
import os
import threading

# --- การตั้งค่าสีใน Terminal ---
class Color:
    HEADER = '\033[95m'
    BLUE   = '\033[94m'
    GREEN  = '\033[92m'
    YELLOW = '\033[93m'
    RED    = '\033[91m'
    END    = '\033[0m'
    BOLD   = '\033[1m'
    CYAN   = '\033[96m'

# --- ตั้งค่า Serial ---
PORT = 'COM4'
BAUD = 115200

# --- ESP32 Serial Connection ---
try:
    ser = serial.Serial(PORT, BAUD, timeout=1)
    print(f"{Color.BLUE}Connecting to {PORT}...{Color.END}")
    time.sleep(2)
    if ser.is_open:
        print(f"{Color.GREEN}{Color.BOLD}Connected to ESP32!{Color.END}")
except Exception as e:
    ser = None
    print(f"{Color.RED}Can't connect to Serial: {e} (Simulation Mode){Color.END}")

# # ============================================
# #    Thread อ่าน Response จาก ESP32
# #    ข้อความที่ Arduino Serial.print() จะขึ้น
# #    ใน Python Terminal โดยอัตโนมัติ
# # ============================================
# def serial_reader():
#     while True:
#         try:
#             if ser and ser.is_open and ser.in_waiting > 0:
#                 line = ser.readline().decode('utf-8', errors='ignore').strip()
#                 if line:
#                     print(f"{Color.YELLOW}  [ESP32] {line}{Color.END}")
#         except:
#             pass
#         time.sleep(0.05)

# reader_thread = threading.Thread(target=serial_reader, daemon=True)
# reader_thread.start()
# # ============================================

def send_to_esp(val_byte):
    if ser and ser.is_open:
        msg = f"LED:{val_byte}\n"
        ser.write(msg.encode()) #endcode ส่งผ่าน Serial
        ser.flush()

def send_to_lcd(line1, line2=""):
    msg = f"LCD:{line1}|{line2}\n"
    print(f"{Color.CYAN}  [LCD TX] {repr(msg)}{Color.END}")
    if ser and ser.is_open:
        ser.write(msg.encode('utf-8'))
        ser.flush()
    else:
        print(f"{Color.RED}  [LCD TX] Serial not connected!{Color.END}")

# --- Set สีของ Dec , Hex , Bin ---
def print_bases(label, char, val):
    binary = bin(val)[2:].zfill(8)                  #แปลงเป็น Binary
    hexa   = hex(val).upper().replace('0X', '0x')   #แปลงเป็น Hex
    print(f" {label} '{Color.BOLD}{char}{Color.END}' -> "
          f"{Color.CYAN}Dec: {val:<3}{Color.END} | "
          f"{Color.YELLOW}Hex: {hexa:<4}{Color.END} | "
          f"{Color.GREEN}Bin: {binary}{Color.END}")

# --- แสดง LCD Preview ใน Terminal ---
def print_lcd_preview(line1, line2):
    w  = 16
    l1 = line1[:w].ljust(w)
    l2 = line2[:w].ljust(w)
    print(f"\n{Color.CYAN}  ┌──────────────────┐")
    print(f"  │ {Color.BOLD}{l1}{Color.CYAN} │")
    print(f"  │ {Color.BOLD}{l2}{Color.CYAN} │")
    print(f"  └──────────────────┘{Color.END}")

# ============================================
#    ทดสอบ LCD โดยตรง (ไม่ต้องทำ AND/OR)
# ============================================
def test_lcd():
    print(f"\n{Color.YELLOW}=== LCD Test ==={Color.END}")
    line1 = input("  Line 1 (max 16 chars): ").strip()[:16]
    line2 = input("  Line 2 (max 16 chars): ").strip()[:16]
    send_to_lcd(line1, line2)
    print_lcd_preview(line1, line2)
    time.sleep(0.5)   # รอ ESP32 reply

# --- Logic Panel ---
def logic_panel(selected_msg):
    slot_a = None
    while True:
        print(f"\n{Color.HEADER}==========================================")
        print(f"      BITWISE LOGIC CONTROL PANEL")
        print(f"=========================================={Color.END}")

        if slot_a:
            print_bases("Current Slot A:", slot_a, ord(slot_a))
        else:
            print(f"Slot A (Main): {Color.RED}Empty{Color.END}")

        print(f"Current Sentence: {Color.CYAN}{selected_msg}{Color.END}")
        print("-" * 45)

        for idx, c in enumerate(selected_msg):
            print(f"{Color.BLUE}{idx+1}{Color.END}:{c}", end="  ")

        print(f"\n\n{Color.YELLOW}Actions:{Color.END}")
        print(f" [ 1-{len(selected_msg)} ] : Select as Slot A")
        print(f" [ -1 ] : Send all chars one by one")
        print(f" [ a  ] : AND Logic")
        print(f" [ o  ] : OR Logic")
        print(f" [ t  ] : Test LCD")
        print(f" [ r  ] : Clear")
        print(f" [ b  ] : Back to Words List")

        choice = input(f"{Color.BOLD}Enter Action: {Color.END}").strip().lower()

        if choice == 'b':
            break

        elif choice == 'r':
            slot_a = None
            send_to_esp(0)
            send_to_lcd("** CLEARED **", "")
            print(f"{Color.YELLOW}Slot A Reset.{Color.END}")

        elif choice == 't':
            test_lcd()

        # ============================================
        #    Stream — LCD แสดงทีละตัวพร้อม LED
        # ============================================
        elif choice == '-1':
            print(f"{Color.CYAN}Streaming characters to ESP32...{Color.END}")
            for char in selected_msg:
                val    = ord(char)
                hexa   = hex(val)[2:].upper()
                binary = bin(val)[2:].zfill(8)

                print_bases("Streaming:", char, val)
                send_to_esp(val)

                # LCD แสดงตัวอักษรนั้น ๆ
                lcd_line1 = f"'{char}' Dec:{val}"
                lcd_line2 = f"Hex:{hexa} {binary}"
                send_to_lcd(lcd_line1, lcd_line2)
                print_lcd_preview(lcd_line1, lcd_line2)
                time.sleep(1)
            print(f"{Color.GREEN}Finished.{Color.END}")

        # ============================================
        #    เลือกตัวอักษร — LED + LCD พร้อมกัน
        # ============================================
        elif choice.isdigit() and 1 <= int(choice) <= len(selected_msg):
            slot_a = selected_msg[int(choice) - 1]
            val_a  = ord(slot_a)
            hexa   = hex(val_a)[2:].upper()
            binary = bin(val_a)[2:].zfill(8)

            send_to_esp(val_a)   # LED

            # LCD แสดง Dec Hex Bin
            lcd_line1 = f"Char:'{slot_a}' Dec:{val_a}"
            lcd_line2 = f"Hex:{hexa} {binary}"
            send_to_lcd(lcd_line1, lcd_line2)
            print_lcd_preview(lcd_line1, lcd_line2)

            print(f"\n{Color.GREEN}>>> Selected Slot A: '{slot_a}' (Dec: {val_a}){Color.END}")

        # ============================================
        # AND / OR Logic — LCD แสดงเฉพาะ Logic
        # ============================================
        elif choice in ['a', 'o'] and slot_a:
            try:
                idx2_input = input(
                    f"Select index to {Color.BOLD}{choice.upper()}{Color.END} with '{slot_a}': "
                )
                idx2   = int(idx2_input) - 1
                char_b = selected_msg[idx2]
                val_a, val_b = ord(slot_a), ord(char_b)

                op_name = "AND" if choice == 'a' else "OR"
                result  = (val_a & val_b) if choice == 'a' else (val_a | val_b)

                print(f"\n{Color.BOLD}{Color.GREEN}--- Comparison Logic ({op_name}) ---{Color.END}")
                print_bases("Value A (Main):  ", slot_a, val_a)
                print_bases("Value B (Target):", char_b, val_b)
                print(f" {' ' * 14} {'-' * 35}")
                print_bases("RESULT           :",
                             chr(result) if 32 <= result <= 126 else "?", result)
                print(f"{Color.BOLD}{Color.GREEN}-----------------------------------{Color.END}")

                send_to_esp(result)   # LED

                # LCD แสดงเฉพาะ Logic + Result
                binary_result = bin(result)[2:].zfill(8)
                result_char = chr(result) if 32 <= result <= 126 else '?'
                lcd_line1 = f"'{slot_a}' {op_name} '{char_b}'='{result_char}'"
                lcd_line2 = f"Dec:{result} {binary_result}"

                send_to_lcd(lcd_line1, lcd_line2)
                print_lcd_preview(lcd_line1, lcd_line2)
                time.sleep(0.5)

            except Exception as e:
                print(f"{Color.RED}Error: {e}{Color.END}")

        else:
            print(f"{Color.RED}Please select Slot A first!{Color.END}")

# --- หา path ไม่เจอ ---
def select_word_menu(img_path):
    img = cv2.imread(img_path)
    if img is None:
        print("Error: File not found")
        return

    print(f"{Color.BLUE}Processing OCR...{Color.END}")
    raw_text = pytesseract.image_to_string(img)
    lines    = [line.strip() for line in raw_text.split('\n') if line.strip()]

    data = pytesseract.image_to_data(img, output_type=pytesseract.Output.DICT)
    for i in range(len(data['text'])):
        if int(data['conf'][i]) > 30:
            x, y, w, h = data['left'][i], data['top'][i], data['width'][i], data['height'][i]
            cv2.rectangle(img, (x, y), (x + w, y + h), (0, 255, 0), 2)

    cv2.imwrite("output_images/test_output.png", img)
    print(f"{Color.GREEN}Visual output: output_images/test_output.png{Color.END}")

    if not lines:
        print(f"{Color.RED}No text detected!{Color.END}")
        return

    while True:
        print(f"\n{Color.HEADER}=== SELECT A SENTENCE FROM: {os.path.basename(img_path)} ==={Color.END}")
        for i, line in enumerate(lines):
            print(f"{Color.GREEN}[{i + 1}]{Color.END} : {line}")
        print(f"{Color.RED}[0] : Back{Color.END}")

        choice = input(f"\n{Color.BOLD}Select Line Number: {Color.END}").strip()
        if choice == '0': break
        if choice.isdigit() and 1 <= int(choice) <= len(lines):
            logic_panel(lines[int(choice) - 1])

# --- กล้อง capture ---
def capture_image():
    cap = cv2.VideoCapture(0)

    #   เช็คว่ากล้องเปิดได้จริง
    if not cap.isOpened():
        print(f"{Color.RED}Error: ไม่พบกล้อง หรือกล้องถูกใช้งานอยู่!{Color.END}")
        return False

    if not os.path.exists("input_images"):
        os.makedirs("input_images")

    save_path = "input_images/captured_frame.jpg"
    print(f"{Color.CYAN}Camera Ready — กด [S] ถ่ายภาพ | [Q] ยกเลิก{Color.END}")

    while True:
        ret, frame = cap.read()

        #   เช็คว่าอ่าน Frame ได้
        if not ret or frame is None:
            print(f"{Color.RED}Error: อ่าน Frame ไม่ได้!{Color.END}")
            break

        #   วาด Text บอก Control บนหน้าต่างกล้อง
        display = frame.copy()
        cv2.putText(display, "S : Capture",
                    (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)
        cv2.putText(display, "Q : Cancel",
                    (10, 65), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 255), 2)

        cv2.imshow("Camera Capture", display)
        key = cv2.waitKey(1) & 0xFF

        #   กด S หรือ s → บันทึก
        if key in [ord('s'), ord('S')]:
            cv2.imwrite(save_path, frame)

            # แสดง "CAPTURED!" 1 วิ
            cv2.putText(display, "CAPTURED!",
                        (10, 110), cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0, 255, 255), 3)
            cv2.imshow("Camera Capture", display)
            cv2.waitKey(1000)

            cap.release()
            cv2.destroyAllWindows()
            print(f"{Color.GREEN}✔ บันทึกภาพแล้ว: {save_path}{Color.END}")
            return True

        #   กด Q หรือ q → ยกเลิก พร้อม feedback
        elif key in [ord('q'), ord('Q')]:
            print(f"{Color.YELLOW}ยกเลิกการถ่ายภาพ (กลับเมนูหลัก){Color.END}")
            break

    cap.release()
    cv2.destroyAllWindows()
    return False


# --- Main Menu ---
def main():
    while True:
        print(f"\n{Color.CYAN}--- IMAGE SOURCE ---{Color.END}")
        print(f"{Color.GREEN}[1]{Color.END} Camera")
        print(f"{Color.GREEN}[2]{Color.END} Local File")
        print(f"{Color.RED}[0]{Color.END} Exit")
        mode = input("Choose: ").strip()
        if mode == '0': break
        elif mode == '1':
            if capture_image(): select_word_menu("input_images/captured_frame.jpg")
        elif mode == '2':
            select_word_menu("input_images/yo.png") #input path

if __name__ == "__main__":
    main()