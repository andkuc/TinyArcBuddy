/*
 * =========================================================================================
 * TINY ARC BUDDY - WORKSHOP SCREENS & UI CHROME
 * Copyright (c) 2026 Andreas Kucher - MIT License
 * =========================================================================================
 */

#include "tab_ui.h"

// Tiny Arc Buddy Splash Logo (32x32 pixels, 4 rows = 128 bytes in PROGMEM)
// Positioned at row 1 with +2 px internal offset -> screen y = 12..39 (balanced above row 7 title)
const uint8_t tabLogo32x32[] PROGMEM = {
  0x00, 0x00, 0xC0, 0xE0, 0x30, 0x30, 0x30, 0x30, 0x30, 0x30, 0x30, 0x30, 0x30, 0x30, 0x30, 0x30,
  0x30, 0x30, 0x30, 0x30, 0x30, 0x30, 0x30, 0x30, 0x30, 0x30, 0x30, 0x30, 0xE0, 0xC0, 0x00, 0x00,
  0x00, 0x00, 0xFF, 0xFF, 0x00, 0x00, 0xFF, 0x01, 0x01, 0x01, 0x01, 0xB1, 0x81, 0x01, 0x01, 0x01,
  0x01, 0x01, 0x01, 0x81, 0xB1, 0x01, 0x01, 0x01, 0x01, 0xFF, 0x00, 0x00, 0xFF, 0xFF, 0x00, 0x00,
  0x00, 0x00, 0xFF, 0xFF, 0x00, 0x00, 0x0F, 0x08, 0x08, 0x08, 0x08, 0x08, 0x08, 0x09, 0x09, 0x09,
  0x09, 0x09, 0x09, 0x08, 0x08, 0x08, 0x08, 0x08, 0x08, 0x0F, 0x00, 0x00, 0xFF, 0xFF, 0x00, 0x00,
  0x00, 0x00, 0x3F, 0x7F, 0xC0, 0xC0, 0xC0, 0xC4, 0xC4, 0xDF, 0xC4, 0xC4, 0xC0, 0xC0, 0xC0, 0xC0,
  0xC0, 0xC0, 0xC0, 0xC0, 0xC8, 0xD0, 0xC0, 0xC2, 0xC4, 0xC0, 0xC0, 0xC0, 0x7F, 0x3F, 0x00, 0x00
};

void buddySplash(const char* appTitle, uint16_t durationMs) {
  oledClear();
  oledSpriteLarge(48, 1, tabLogo32x32, 32, 4);
  oledTextCenter(7, appTitle);
  delay(durationMs);
}

void buddySplash(const TabFlashStr* appTitle, uint16_t durationMs) {
  oledClear();
  oledSpriteLarge(48, 1, tabLogo32x32, 32, 4);
  oledBar(7, appTitle, false);
  delay(durationMs);
}

void buddyCredits(const char* eventLine1, const char* eventLine2,
                  const char* ownerName, const char* buildDate,
                  int16_t highScore, const char* prompt) {
  oledClear();
  oledText(3, 0, eventLine1);
  oledText(3, 1, eventLine2);
  oledText(3, 3, F("BUILT BY:"));
  oledText(60, 3, ownerName);
  oledText(3, 4, F("ON "));
  oledText(24, 4, buildDate);

  if (highScore >= 0) {
    oledText(3, 6, F("HI-SCORE:"));
    oledNumber(63, 6, highScore);
  }
  if (prompt != NULL) {
    oledTextCenter(7, prompt);
  } else {
    oledBar(7, F("> PRESS FIRE <"), false);
  }
}

void buddyGameOver(int16_t score, const TabNote* melodyPGM, uint8_t melodyLen) {
  oledClear();
  oledBar(2, F("GAME OVER"), false);
  oledText(30, 4, F("SCORE:"));
  oledNumber(72, 4, score);
  if (melodyPGM != NULL && melodyLen > 0) {
    soundMelody(melodyPGM, melodyLen);
  }
  delay(600);
  oledBar(6, F("> PRESS FIRE <"), false);
  btnWaitFire();
}

static void drawHeaderCounter(uint8_t index1Based, uint8_t total) {
  if (total > 0) {
    uint8_t cx = (total >= 10 || index1Based >= 10) ? 96 : 108;
    cx = oledNumber(cx, 0, (int16_t)index1Based);
    cx = oledChar(cx, 0, '/');
    oledNumber(cx, 0, (int16_t)total);
  }
  oledFillRow(1, 0x02);
}

void oledHeader(const char* title, uint8_t index1Based, uint8_t total) {
  uint8_t x = oledText(2, 0, title);
  oledClearFrom(x, 0);
  drawHeaderCounter(index1Based, total);
}

void oledHeader(const TabFlashStr* title, uint8_t index1Based, uint8_t total) {
  uint8_t x = oledText(2, 0, title);
  oledClearFrom(x, 0);
  drawHeaderCounter(index1Based, total);
}

void oledFooter(const char* hint) {
  oledBar(7, hint, false);
}

void oledFooter(const TabFlashStr* hint) {
  oledBar(7, hint, false);
}
