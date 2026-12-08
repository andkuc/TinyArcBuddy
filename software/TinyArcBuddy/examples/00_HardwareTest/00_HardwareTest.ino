/*
 * =========================================================================================
 * TINY ARC BUDDY - 00: HARDWARE SELF-TEST
 * =========================================================================================
 * Copyright (c) 2026 Andreas Kucher - MIT License
 *
 * Ideal for pre-flashing onto workshop ATtiny85 chips!
 * Tests: OLED display, Buzzer (turn 1P DIP switch ON!), LEFT, RIGHT, and FIRE (ADC0).
 * =========================================================================================
 */

#include <TinyArcBuddy.h>

// ==============================================================================
// ZONE 1: APP SETTINGS (Modify These!)
// ==============================================================================
#define OWNER_NAME  "HTL KAINDORF"
#define BUILD_DATE  "25.04.2026"

// ==============================================================================
// ZONE 2: TEST ENGINE
// ==============================================================================
const int okMelody[] PROGMEM = { 523, 659, 784, 1047 };
const int okTempo[]  PROGMEM = { 80,  80,  80,  220  };

static const char kPressed[] PROGMEM = "[PRESSED]";
static const char kOk[]      PROGMEM = "[OK]     ";
static const char kWait[]    PROGMEM = "[WAIT]   ";

static bool leftOk = false;
static bool rightOk = false;
static bool fireOk = false;
static bool donePlayed = false;

static void drawBtnRow(uint8_t page, const char* lblPGM, bool down, bool ok) {
  drawStringPGM(4, page, lblPGM);
  drawStringPGM(52, page, down ? kPressed : (ok ? kOk : kWait));
}

static void drawStatus() {
  drawBarPGM(0, PSTR("HARDWARE TEST"), true);
  drawBtnRow(2, PSTR("LEFT : "), readLeft(),  leftOk);
  drawBtnRow(3, PSTR("RIGHT: "), readRight(), rightOk);
  drawBtnRow(4, PSTR("FIRE : "), readFire(),  fireOk);

  drawStringPGM(4, 5, PSTR("ADC0 : "));
  drawInt(52, 5, (int)readFireRaw(), 3);

  drawBarPGM(7, (leftOk && rightOk && fireOk) ? PSTR("ALL TESTS OK!")
                                              : PSTR("PRESS ALL 3 BTNS"), false);
}

void setup() {
  buddyInit();
  tabInputInit();
  showSplashPGM(PSTR("SELF-TEST"), 1200);
  beep(660, 60);
  beep(880, 60);
  oledClear();
  drawStatus();
}

void loop() {
  tabInputUpdate();
  uint8_t pressed = tabKeyPressed();

  if (pressed & TAB_KEY_LEFT)  { leftOk  = true; beep(600, 40);  }
  if (pressed & TAB_KEY_RIGHT) { rightOk = true; beep(900, 40);  }
  if (pressed & TAB_KEY_FIRE)  { fireOk  = true; beep(1200, 40); }

  drawStatus();

  if (leftOk && rightOk && fireOk && !donePlayed) {
    donePlayed = true;
    playMelody(okMelody, okTempo, 4);
  }

  delay(40);
}
