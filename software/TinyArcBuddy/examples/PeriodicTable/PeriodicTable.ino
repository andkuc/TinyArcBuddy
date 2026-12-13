/*
 * =========================================================================================
 * TINY ARC BUDDY - PERIODIC TABLE POCKET REFERENCE (All 118 Elements)
 * =========================================================================================
 * Copyright (c) 2026 Andreas Kucher - MIT License
 *
 * 3-Button Controls:
 *   LEFT / RIGHT       = Previous / Next Element (hold to scroll fast)
 *   FIRE (short click) = Open / Close Element Data Card
 *   FIRE (hold) / L+R  = Back to Carousel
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
  oledSprite(10, 3, icon_left, 8);
  oledSprite(110, 3, icon_right, 8);

  // Element card frame
  oledFrame(40, 1, 48, 6);

  // Atomic number
  oledNumber(44, 2, (int16_t)(currentElement + 1));

  // Big 2x element symbol
  char sym1 = (char)pgm_read_byte(&syms[currentElement][0]);
  char sym2 = (char)pgm_read_byte(&syms[currentElement][1]);

  if (sym2 == '\0') {
    oledCharBig(58, 3, sym1);
  } else {
    oledCharBig(52, 3, sym1);
    oledCharBig(64, 3, sym2);
  }

  // Element name directly from Flash (zero RAM buffer!)
  oledBar(7, FLASH_STR(names[currentElement]), false);
}

static void renderDetails() {
  oledClear();
  oledBar(0, F("DATA CARD"), true);

  oledText(0, 1, F("NAME: "));
  oledText(36, 1, FLASH_STR(names[currentElement]));

  oledText(0, 2, F("NUM : "));
  oledNumber(36, 2, (int16_t)(currentElement + 1));

  oledText(0, 3, F("TYPE: "));
  uint8_t cCode = pgm_read_byte(&catCodes[currentElement]);
  const char* catPtr = (const char*)pgm_read_word(&categoryDict[cCode]);
  oledText(36, 3, FLASH_STR(catPtr));

  oledText(0, 4, F("MASS: "));
  uint32_t mass = pgm_read_dword(&masses[currentElement]);
  oledUFixed(36, 4, mass, 3);

  oledText(0, 5, F("MELT: "));
  uint16_t melt = pgm_read_word(&meltingK[currentElement]);
  if (melt == 0) {
    oledText(36, 5, F("UNKNOWN"));
  } else {
    uint8_t x = oledNumber(36, 5, (int16_t)melt);
    oledText(x, 5, F(" K"));
  }

  oledText(0, 6, F("YEAR: "));
  uint16_t year = pgm_read_word(&discoverYear[currentElement]);
  if (year == 0) oledText(36, 6, F("ANCIENT"));
  else           oledNumber(36, 6, (int16_t)year);

  oledFooter(F("> FIRE TO EXIT <"));
}

void setup() {
  buddyInit();
}

void loop() {
  // STATE 0: SPLASH
  if (appState == 0) {
    buddySplash(F("PERIODIC TABLE"), 2500);
    appState = 1;
    return;
  }

  // STATE 1: CREDITS
  if (appState == 1) {
    buddyCredits(EVENT_LINE1, EVENT_LINE2, OWNER_NAME, BUILD_DATE);
    btnWaitFire();
    appState = 2;
    renderCarousel();
    return;
  }

  buddyUpdate();

  // STATE 2: CAROUSEL VIEW
  if (appState == 2) {
    if (btnRepeat(BTN_LEFT)) {
      if (currentElement > 0) {
        currentElement--;
        soundTone(2000, 10);
        renderCarousel();
      } else {
        soundTone(150, 25);
      }
    } else if (btnRepeat(BTN_RIGHT)) {
      if (currentElement < ELEMENT_COUNT - 1) {
        currentElement++;
        soundTone(2000, 10);
        renderCarousel();
      } else {
        soundTone(150, 25);
      }
    } else if (btnClicked(BTN_FIRE)) {
      soundTone(1500, 40);
      appState = 3;
      renderDetails();
    }
  }

  // STATE 3: DETAILS VIEW
  else if (appState == 3) {
    if (btnClicked(BTN_FIRE) || btnBack()) {
      soundTone(1000, 40);
      appState = 2;
      renderCarousel();
    }
  }
}
