/*
 * =========================================================================================
 * TINY ARC BUDDY - PERIODIC TABLE POCKET REFERENCE (All 118 Elements)
 * =========================================================================================
 * Copyright (c) 2026 Andreas Kucher - MIT License
 * =========================================================================================
 */

#include <TinyArcBuddy.h>
#include "elements.h"

// ==============================================================================
// ZONE 1: APP SETTINGS (Modify These!)
// ==============================================================================
#define OWNER_NAME   "ANNA"
#define BUILD_DATE   "25.04.2026"
#define EVENT_LINE1  "GIRLS' DAY"
#define EVENT_LINE2  "@ HTL KAINDORF"

#define SCROLL_DELAY 140

// ==============================================================================
// ZONE 2: THE ENGINE
// ==============================================================================
const uint8_t icon_left[] PROGMEM  = { 0x18, 0x3C, 0x7E, 0xFF, 0xFF, 0x18, 0x18, 0x18 };
const uint8_t icon_right[] PROGMEM = { 0x18, 0x18, 0x18, 0xFF, 0xFF, 0x7E, 0x3C, 0x18 };

uint8_t appState = 0;
int currentElement = 0;

unsigned long lastMoveTime = 0;
bool leftWasPressed = false;
bool rightWasPressed = false;
bool fireWasPressed = false;

void renderCarousel() {
  oledClear();

  // Navigation arrows
  drawLargeSprite(10, 3, icon_left, 8, 1);
  drawLargeSprite(110, 3, icon_right, 8, 1);

  // Programmatic border card (saves ~250 B Flash vs bitmap!)
  drawFrame(40, 1, 48, 6);

  // Atomic Number
  drawInt(44, 2, currentElement + 1);

  // Big 2x Element Symbol
  char sym1 = (char)pgm_read_byte(&syms[currentElement][0]);
  char sym2 = (char)pgm_read_byte(&syms[currentElement][1]);

  if (sym2 == '\0') {
    drawChar2x(58, 3, sym1);
  } else {
    drawChar2x(52, 3, sym1);
    drawChar2x(64, 3, sym2);
  }

  // Element Name (16-byte buffer safely holds 14-char names like "Rutherfordium")
  char tempName[16];
  strcpy_P(tempName, names[currentElement]);
  drawStringCentered(7, tempName);
}

void renderDetails() {
  oledClear();

  drawStringCentered(0, "--- DATA CARD ---");

  drawString(0, 1, "NAME: ");
  drawStringPGM(36, 1, names[currentElement]);

  drawString(0, 2, "NUM : ");
  drawInt(36, 2, currentElement + 1);

  drawString(0, 3, "TYPE: ");
  uint8_t cCode = pgm_read_byte(&catCodes[currentElement]);
  const char* catPtr = (const char*)pgm_read_word(&categoryDict[cCode]);
  drawStringPGM(36, 3, catPtr);

  drawString(0, 4, "MASS: ");
  uint32_t mass = pgm_read_dword(&masses[currentElement]);
  drawFixedPoint3(36, 4, mass);

  drawString(0, 5, "MELT: ");
  uint16_t melt = pgm_read_word(&meltingK[currentElement]);
  if (melt == 0) {
    drawString(36, 5, "UNKNOWN");
  } else {
    drawInt(36, 5, (int)melt);
    char buf[8];
    itoa((int)melt, buf, 10);
    drawString((uint8_t)(36 + strlen(buf) * 6), 5, " K");
  }

  drawString(0, 6, "YEAR: ");
  uint16_t year = pgm_read_word(&discoverYear[currentElement]);
  if (year == 0) drawString(36, 6, "ANCIENT");
  else drawInt(36, 6, (int)year);

  drawStringCentered(7, "> FIRE TO EXIT <");
}

void setup() {
  buddyInit();
}

void loop() {
  unsigned long currentMillis = millis();

  // STATE 0: SPLASH
  if (appState == 0) {
    showSplash("PERIODIC TABLE", 2500);
    appState = 1;
  }

  // STATE 1: CREDITS
  if (appState == 1) {
    showCredits(EVENT_LINE1, EVENT_LINE2, OWNER_NAME, BUILD_DATE, -1, "> PRESS FIRE <");
    waitForFire();
    appState = 2;
    renderCarousel();
    lastMoveTime = millis();
  }

  // STATE 2: CAROUSEL VIEW
  if (appState == 2) {
    bool leftNow = readLeft();
    if (leftNow && (!leftWasPressed || currentMillis - lastMoveTime > SCROLL_DELAY)) {
      if (currentElement > 0) {
        currentElement--;
        beep(2000, 10);
        renderCarousel();
      } else {
        beep(150, 25);
      }
      lastMoveTime = currentMillis;
    }
    leftWasPressed = leftNow;

    bool rightNow = readRight();
    if (rightNow && (!rightWasPressed || currentMillis - lastMoveTime > SCROLL_DELAY)) {
      if (currentElement < ELEMENT_COUNT - 1) {
        currentElement++;
        beep(2000, 10);
        renderCarousel();
      } else {
        beep(150, 25);
      }
      lastMoveTime = currentMillis;
    }
    rightWasPressed = rightNow;

    bool fireNow = readFire();
    if (fireNow && !fireWasPressed) {
      beep(1500, 40);
      appState = 3;
      renderDetails();
    }
    fireWasPressed = fireNow;
  }

  // STATE 3: DETAILS VIEW
  if (appState == 3) {
    bool fireNow = readFire();
    if (fireNow && !fireWasPressed) {
      beep(1000, 40);
      appState = 2;
      renderCarousel();
    }
    fireWasPressed = fireNow;
    delay(10);
  }
}
