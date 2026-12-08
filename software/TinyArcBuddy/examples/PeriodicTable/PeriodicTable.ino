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

static uint8_t appState = 0;
static uint8_t currentElement = 0;

static void renderCarousel() {
  oledClear();

  // Navigation arrows
  drawLargeSprite(10, 3, icon_left, 8, 1);
  drawLargeSprite(110, 3, icon_right, 8, 1);

  // Programmatic border card
  drawFrame(40, 1, 48, 6);

  // Atomic Number
  drawInt(44, 2, (int)currentElement + 1);

  // Big 2x Element Symbol
  char sym1 = (char)pgm_read_byte(&syms[currentElement][0]);
  char sym2 = (char)pgm_read_byte(&syms[currentElement][1]);

  if (sym2 == '\0') {
    drawChar2x(58, 3, sym1);
  } else {
    drawChar2x(52, 3, sym1);
    drawChar2x(64, 3, sym2);
  }

  // Element Name directly from PROGMEM (zero RAM buffer!)
  drawBarPGM(7, names[currentElement], false);
}

static void renderDetails() {
  oledClear();
  drawBarPGM(0, PSTR("DATA CARD"), true);

  drawStringPGM(0, 1, PSTR("NAME: "));
  drawStringPGM(36, 1, names[currentElement]);

  drawStringPGM(0, 2, PSTR("NUM : "));
  drawInt(36, 2, (int)currentElement + 1);

  drawStringPGM(0, 3, PSTR("TYPE: "));
  uint8_t cCode = pgm_read_byte(&catCodes[currentElement]);
  const char* catPtr = (const char*)pgm_read_word(&categoryDict[cCode]);
  drawStringPGM(36, 3, catPtr);

  drawStringPGM(0, 4, PSTR("MASS: "));
  uint32_t mass = pgm_read_dword(&masses[currentElement]);
  drawFixedPoint3(36, 4, mass);

  drawStringPGM(0, 5, PSTR("MELT: "));
  uint16_t melt = pgm_read_word(&meltingK[currentElement]);
  if (melt == 0) {
    drawStringPGM(36, 5, PSTR("UNKNOWN"));
  } else {
    uint8_t x = tabDrawUnsignedFixed(36, 5, melt, 0, 0);
    drawStringPGM(x, 5, PSTR(" K"));
  }

  drawStringPGM(0, 6, PSTR("YEAR: "));
  uint16_t year = pgm_read_word(&discoverYear[currentElement]);
  if (year == 0) drawStringPGM(36, 6, PSTR("ANCIENT"));
  else drawInt(36, 6, (int)year);

  drawFooterPGM(PSTR("> FIRE TO EXIT <"));
}

void setup() {
  buddyInit();
}

void loop() {
  // STATE 0: SPLASH
  if (appState == 0) {
    showSplashPGM(PSTR("PERIODIC TABLE"), 2500);
    appState = 1;
    return;
  }

  // STATE 1: CREDITS
  if (appState == 1) {
    showCredits(EVENT_LINE1, EVENT_LINE2, OWNER_NAME, BUILD_DATE);
    waitForFire();
    tabInputInit();
    appState = 2;
    renderCarousel();
    return;
  }

  tabInputUpdate();
  uint8_t repeat = tabKeyRepeat();
  uint8_t clicked = tabKeyShortClick();

  // STATE 2: CAROUSEL VIEW
  if (appState == 2) {
    if (repeat & TAB_KEY_LEFT) {
      if (currentElement > 0) {
        currentElement--;
        beep(2000, 10);
        renderCarousel();
      } else {
        beep(150, 25);
      }
    } else if (repeat & TAB_KEY_RIGHT) {
      if (currentElement < ELEMENT_COUNT - 1) {
        currentElement++;
        beep(2000, 10);
        renderCarousel();
      } else {
        beep(150, 25);
      }
    } else if (clicked & TAB_KEY_FIRE) {
      beep(1500, 40);
      appState = 3;
      renderDetails();
    }
  }

  // STATE 3: DETAILS VIEW
  else if (appState == 3) {
    if ((clicked & TAB_KEY_FIRE) || tabKeyBack()) {
      beep(1000, 40);
      appState = 2;
      renderCarousel();
    }
  }
}
