/*
 * =========================================================================================
 * TINY ARC BUDDY - 00: HARDWARE SELF-TEST
 * =========================================================================================
 * Copyright (c) 2026 Andreas Kucher - MIT License
 *
 * Ideal for pre-flashing onto workshop ATtiny85 chips!
 * Tests: OLED display, Buzzer (set DIP switch S1 to ON!), LEFT, RIGHT, and FIRE (ADC0).
 * =========================================================================================
 */

#include <TinyArcBuddy.h>

// ==============================================================================
// ZONE 1: APP SETTINGS (Modify These!)
// ==============================================================================
#define OWNER_NAME  "HTL KAINDORF"
#define BUILD_DATE  "25.04.2026"
#define EVENT_LINE1 "WORKSHOP"
#define EVENT_LINE2 "TINY ARC BUDDY"

// ==============================================================================
// ZONE 2: TEST ENGINE
// ==============================================================================
const TabNote okMelody[] PROGMEM = {
  { NOTE_C5, 80 }, { NOTE_E5, 80 }, { NOTE_G5, 80 }, { NOTE_C6, 220 }
};

static const char kPressed[] PROGMEM = "[PRESSED]";
static const char kOk[]      PROGMEM = "[OK]     ";
static const char kWait[]    PROGMEM = "[WAIT]   ";

static bool leftOk = false;
static bool rightOk = false;
static bool fireOk = false;
static bool donePlayed = false;

static void drawButtonRow(uint8_t row, const TabFlashStr* label, bool down, bool ok) {
  oledText(4, row, label);
  oledText(52, row, FLASH_STR(down ? kPressed : (ok ? kOk : kWait)));
}

static void drawStatus() {
  oledBar(0, F("HARDWARE TEST"), true);
  drawButtonRow(2, F("LEFT : "), btnRawHeld(BTN_LEFT),  leftOk);
  drawButtonRow(3, F("RIGHT: "), btnRawHeld(BTN_RIGHT), rightOk);
  drawButtonRow(4, F("FIRE : "), btnRawHeld(BTN_FIRE),  fireOk);

  oledText(4, 5, F("ADC0 : "));
  oledNumber(52, 5, (int16_t)btnFireAdc(), 3);

  oledFooter((leftOk && rightOk && fireOk) ? F("ALL TESTS OK!")
                                           : F("PRESS ALL 3 BTNS"));
}

void setup() {
  buddyInit();
  buddySplash(F("SELF-TEST"), 1200);
  soundTone(NOTE_E5, 60);
  soundTone(NOTE_A5, 60);
  oledClear();
  drawStatus();
}

void loop() {
  buddyUpdate();

  if (btnPressed(BTN_LEFT))  { leftOk  = true; soundTone(NOTE_D5, 40); }
  if (btnPressed(BTN_RIGHT)) { rightOk = true; soundTone(NOTE_G5, 40); }
  if (btnPressed(BTN_FIRE))  { fireOk  = true; soundTone(NOTE_C6, 40); }

  drawStatus();

  if (leftOk && rightOk && fireOk && !donePlayed) {
    donePlayed = true;
    soundMelody(okMelody, TAB_MELODY_LEN(okMelody));
  }

  delay(30);
}
