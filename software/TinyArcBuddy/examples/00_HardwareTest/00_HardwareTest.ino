/*
 * =========================================================================================
 * TINY ARC BUDDY - 00: HARDWARE SELF-TEST
 * =========================================================================================
 * Copyright (c) 2026 Andreas Kucher - MIT License
 *
 * Ideal for pre-flashing onto the 50 workshop ATtiny85 chips!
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

bool leftOk  = false;
bool rightOk = false;
bool fireOk  = false;
bool donePlayed = false;

void drawStatus() {
  drawString(4, 0, "HARDWARE TEST");
  drawString(4, 2, "LEFT : ");
  drawString(52, 2, readLeft()  ? "[PRESSED]" : (leftOk  ? "[OK]     " : "[WAIT]   "));
  drawString(4, 3, "RIGHT: ");
  drawString(52, 3, readRight() ? "[PRESSED]" : (rightOk ? "[OK]     " : "[WAIT]   "));
  drawString(4, 4, "FIRE : ");
  drawString(52, 4, readFire()  ? "[PRESSED]" : (fireOk  ? "[OK]     " : "[WAIT]   "));

  drawString(4, 5, "ADC0 : ");
  drawInt(52, 5, (int)readFireRaw(), 3);

  if (leftOk && rightOk && fireOk) {
    drawStringCentered(7, "ALL TESTS OK!");
  } else {
    drawStringCentered(7, "PRESS ALL 3 BTNS");
  }
}

void setup() {
  buddyInit();
  showSplash("SELF-TEST", 1200);
  beep(660, 60);
  beep(880, 60);
  oledClear();
  drawStatus();
}

void loop() {
  if (readLeft()) {
    leftOk = true;
    beep(600, 40);
  }
  if (readRight()) {
    rightOk = true;
    beep(900, 40);
  }
  if (readFire()) {
    fireOk = true;
    beep(1200, 40);
  }

  drawStatus();

  if (leftOk && rightOk && fireOk && !donePlayed) {
    donePlayed = true;
    playMelody(okMelody, okTempo, 4);
  }

  delay(50);
}
