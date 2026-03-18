import cv2
import pytesseract
import serial
import time
import os

# --- การตั้งค่าสีใน Terminal ---
class Color:
    HEADER = '\033[95m'
    BLUE = '\033[94m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    END = '\033[0m'
    BOLD = '\033[1m'
    CYAN = '\033[96m'
# -------------------

# --- ตั้งค่า Serial ---
PORT = 'COM4' 
BAUD = 115200
# -------------------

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

def send_to_esp(val_byte):
    if ser and ser.is_open:
        ser.write(bytes([val_byte]))
        ser.flush()
# -------------------

# --- Set สีของ Dec , Hex , Bin ---
def print_bases(label, char, val):
    binary = bin(val)[2:].zfill(8)
    hexa = hex(val).upper().replace('0X', '0x')
    print(f" {label} '{Color.BOLD}{char}{Color.END}' -> "
          f"{Color.CYAN}Dec: {val:<3}{Color.END} | "
          f"{Color.YELLOW}Hex: {hexa:<4}{Color.END} | "
          f"{Color.GREEN}Bin: {binary}{Color.END}")
# -------------------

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
        print(f" [ a ] : AND Logic")
        print(f" [ o ] : OR Logic")
        print(f" [ r ] : Clear")
        print(f" [ b ] : Back to Words List")
        
        choice = input(f"{Color.BOLD}Enter Action: {Color.END}").strip().lower()

        if choice == 'b': break
        elif choice == 'r':
            slot_a = None
            send_to_esp(0)
            print(f"{Color.YELLOW}Slot A Reset.{Color.END}")
        elif choice == '-1':
            print(f"{Color.CYAN}Streaming characters to ESP32...{Color.END}")
            for char in selected_msg:
                val = ord(char)
                print_bases("Streaming:", char, val)
                send_to_esp(val)
                time.sleep(1)
            print(f"{Color.GREEN}Finished.{Color.END}")
        elif choice.isdigit() and 1 <= int(choice) <= len(selected_msg):
            slot_a = selected_msg[int(choice)-1]
            val_a = ord(slot_a)
            send_to_esp(val_a)
            print(f"\n{Color.GREEN}>>> Selected Slot A: '{slot_a}' (Dec: {val_a}){Color.END}")
            
        elif choice in ['a', 'o'] and slot_a:
            try:
                idx2_input = input(f"Select index to {Color.BOLD}{choice.upper()}{Color.END} with '{slot_a}': ")
                idx2 = int(idx2_input) - 1
                char_b = selected_msg[idx2]
                val_a, val_b = ord(slot_a), ord(char_b)
                
                # คำนวณ
                op_name = "AND" if choice == 'a' else "OR"
                result = (val_a & val_b) if choice == 'a' else (val_a | val_b)
                
                # --- ส่วนที่เพิ่มให้ดูง่ายขึ้น ---
                print(f"\n{Color.BOLD}{Color.GREEN}--- Comparison Logic ({op_name}) ---{Color.END}")
                print_bases("Value A (Main):", slot_a, val_a)
                print_bases("Value B (Target):", char_b, val_b)
                print(f" {' ' * 14} {'-' * 35}") # ขีดเส้นคั่นบิต
                print_bases("RESULT        :", chr(result) if 32 <= result <= 126 else "?", result)
                print(f"{Color.BOLD}{Color.GREEN}-----------------------------------{Color.END}")
                
                send_to_esp(result)
            except Exception as e: 
                print(f"{Color.RED}Error: {e}{Color.END}")
        else:
            print(f"{Color.RED}Please select Slot A first!{Color.END}")
# -------------------

# --- หา path ไม่เจอ ---
def select_word_menu(img_path):
    img = cv2.imread(img_path)
    if img is None:
        print("Error: File not found")
        return
# -------------------

# --- ส่วนของการสร้าง test_output.png พร้อม Bounding Boxes ---
    print(f"{Color.BLUE}Processing OCR...{Color.END}")
    # ใช้ image_to_string เพื่อเอาประโยค และ image_to_data เพื่อวาดกรอบ
    raw_text = pytesseract.image_to_string(img)
    lines = [line.strip() for line in raw_text.split('\n') if line.strip()]
    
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
# -------------------

# --- เลือกประโยค ---
    while True:
        print(f"\n{Color.HEADER}=== SELECT A SENTENCE FROM: {os.path.basename(img_path)} ==={Color.END}")
        # แสดงผลเป็นประโยคยาวๆ ตาม format ที่คุณต้องการ
        for i, line in enumerate(lines):
            print(f"{Color.GREEN}[{i + 1}]{Color.END} : {line}")
        
        print(f"{Color.RED}[0] : Back{Color.END}")
        
        choice = input(f"\n{Color.BOLD}Select Line Number: {Color.END}").strip()
        if choice == '0': break
        if choice.isdigit() and 1 <= int(choice) <= len(lines):
            logic_panel(lines[int(choice)-1])
# -------------------

# --- กล้อง capture รูป ---
def capture_image():
    cap = cv2.VideoCapture(0)
    if not os.path.exists("input_images"): os.makedirs("input_images")
    while True:
        ret, frame = cap.read()
        cv2.imshow("Capture (Press 's')", frame)
        key = cv2.waitKey(1) & 0xFF
        if key == ord('s'):
            cv2.imwrite("input_images/captured_frame.jpg", frame)
            cap.release()
            cv2.destroyAllWindows()
            return True
        elif key == ord('q'): break
    cap.release()
    cv2.destroyAllWindows()
    return False
# -------------------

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
            select_word_menu("input_images/yo.png")

if __name__ == "__main__":
    main()
# -------------------