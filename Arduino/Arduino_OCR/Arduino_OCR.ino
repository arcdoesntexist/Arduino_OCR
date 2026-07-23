#include <Wire.h>
#include <LiquidCrystal_I2C.h>

int ledPins[] = {2, 4, 5, 18, 19, 26, 27, 23};

LiquidCrystal_I2C lcd(0x27, 16, 2);

String inputBuffer = "";

void setup() {
  Serial.begin(115200);

  for (int i = 0; i < 8; i++) {
    pinMode(ledPins[i], OUTPUT);
    digitalWrite(ledPins[i], LOW);
  }

  Wire.begin(21, 22);
  lcd.init();
  lcd.backlight();
  lcd.clear();
  lcd.setCursor(0, 0);
  lcd.print("  System Ready  ");
  lcd.setCursor(0, 1);
  lcd.print(" Waiting data.. ");

  Serial.println("=== Display Ready ===");
}

// ============================================
void displayOnLED(byte result) {
  for (int i = 0; i < 8; i++) {
    digitalWrite(ledPins[i], bitRead(result, i));
  }
  Serial.print("[LED] 0b");
  Serial.println(result, BIN);
}

// ============================================
void displayOnLCD(String data) {
  // format: LCD:<line1>|<line2>
  String payload = data.substring(4);
  int    sepIdx  = payload.indexOf('|');
  String line1   = (sepIdx >= 0) ? payload.substring(0, sepIdx)  : payload;
  String line2   = (sepIdx >= 0) ? payload.substring(sepIdx + 1) : "";

  while (line1.length() < 16) line1 += ' ';
  while (line2.length() < 16) line2 += ' ';

  lcd.clear();
  lcd.setCursor(0, 0);
  lcd.print(line1.substring(0, 16));
  lcd.setCursor(0, 1);
  lcd.print(line2.substring(0, 16));

  Serial.println("[LCD] +-----------------+");
  Serial.print  ("[LCD] | "); Serial.print(line1.substring(0,16)); Serial.println(" |");
  Serial.print  ("[LCD] | "); Serial.print(line2.substring(0,16)); Serial.println(" |");
  Serial.println("[LCD] +-----------------+");
}

// ============================================
//  ✅ ทุก message จบด้วย \n → ไม่มี collision
// ============================================
void processInput(String data) {

  
  data.trim();
  if (data.length() == 0) return;

  if (data.startsWith("LED:")) {
    // format: LED:65
    byte result = (byte)data.substring(4).toInt();
    displayOnLED(result);

  } else if (data.startsWith("LCD:")) {
    // format: LCD:<line1>|<line2>
    displayOnLCD(data);
  }
}

// ============================================
void loop() {
  while (Serial.available() > 0) {
    char c        = (char)Serial.read();
    inputBuffer  += c;

    if (c == '\n') {
      processInput(inputBuffer);
      inputBuffer = "";
    }
  }
}
