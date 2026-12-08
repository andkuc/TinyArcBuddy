/*
 * =========================================================================================
 * TINY ARC BUDDY - STANDARD WORKSHOP SCREENS & UI CHROME
 * Copyright (c) 2026 Andreas Kucher - MIT License
 * =========================================================================================
 */

#include "tab_ui.h"

// Tiny Arc Buddy Splash Logo (32x32 pixels, 4 pages = 128 bytes in PROGMEM)
const uint8_t tabLogo32x32[] PROGMEM = {
  0x00, 0x00, 0xF0, 0xF8, 0x0C, 0x0C, 0xCC, 0x4C, 0x4C, 0x4C, 0x4C, 0x4C, 0x4C, 0x4C, 0x4C, 0x4C,
  0x4C, 0x4C, 0x4C, 0x4C, 0x4C, 0x4C, 0x4C, 0x4C, 0x4C, 0xCC, 0x0C, 0x0C, 0xF8, 0xF0, 0x00, 0x00,
  0x00, 0x00, 0xFF, 0xFF, 0x00, 0x00, 0xFF, 0x00, 0x00, 0x00, 0x00, 0x2C, 0x20, 0x40, 0x40, 0x40,
  0x40, 0x40, 0x40, 0x20, 0x2C, 0x00, 0x00, 0x00, 0x00, 0xFF, 0x00, 0x00, 0xFF, 0xFF, 0x00, 0x00,
  0x00, 0x00, 0xFF, 0xFF, 0x00, 0x00, 0x03, 0x02, 0x02, 0xC2, 0x02, 0x02, 0x02, 0x02, 0x02, 0x02,
  0x02, 0x02, 0x02, 0x02, 0x02, 0x02, 0x02, 0x82, 0x02, 0x03, 0x00, 0x00, 0xFF, 0xFF, 0x00, 0x00,
  0x00, 0x00, 0x0F, 0x1F, 0x30, 0x30, 0x30, 0x31, 0x31, 0x37, 0x31, 0x31, 0x30, 0x30, 0x30, 0x30,
  0x30, 0x30, 0x30, 0x30, 0x32, 0x34, 0x30, 0x30, 0x31, 0x30, 0x30, 0x30, 0x1F, 0x0F, 0x00, 0x00
};

void showSplash(const char* appTitle, uint16_t durationMs) {
  oledClear();
  drawLargeSprite(48, 2, tabLogo32x32, 32, 4);
  drawStringCentered(7, appTitle);
  delay(durationMs);
}

void showSplashPGM(const char* appTitlePGM, uint16_t durationMs) {
  oledClear();
  drawLargeSprite(48, 2, tabLogo32x32, 32, 4);
  drawBarPGM(7, appTitlePGM, false);
  delay(durationMs);
}

void showCredits(const char* eventLine1, const char* eventLine2,
                 const char* ownerName, const char* buildDate,
                 int highScore, const char* prompt) {
  oledClear();
  drawString(3, 0, eventLine1);
  drawString(3, 1, eventLine2);
  drawStringPGM(3, 3, PSTR("BUILT BY:"));
  drawString(60, 3, ownerName);
  drawStringPGM(3, 4, PSTR("ON "));
  drawString(24, 4, buildDate);

  if (highScore >= 0) {
    drawStringPGM(3, 6, PSTR("HI-SCORE:"));
    drawInt(63, 6, highScore);
  }
  if (prompt != NULL) {
    drawStringCentered(7, prompt);
  } else {
    drawBarPGM(7, PSTR("> PRESS FIRE <"), false);
  }
}

void showGameOver(int score, const int* melodyPGM,
                  const int* tempoPGM, uint8_t melodyLen) {
  oledClear();
  drawBarPGM(2, PSTR("GAME OVER"), false);
  drawStringPGM(30, 4, PSTR("SCORE:"));
  drawInt(72, 4, score);
  if (melodyPGM != NULL && tempoPGM != NULL && melodyLen > 0) {
    playMelody(melodyPGM, tempoPGM, melodyLen);
  }
  delay(600);
  drawBarPGM(6, PSTR("> PRESS FIRE <"), false);
  waitForFire();
}

void drawHeaderPGM(const char* titlePGM, uint8_t index1Based, uint8_t total) {
  uint8_t x = drawStringPGMW(2, 0, titlePGM);
  clearRestOfLine(x, 0);
  if (total > 0) {
    uint8_t cx = (total >= 10 || index1Based >= 10) ? 96 : 108;
    cx = tabDrawFixed(cx, 0, index1Based, 0, 0);
    drawChar(cx, 0, '/');
    tabDrawFixed((uint8_t)(cx + 6), 0, total, 0, 0);
  }
  oledFillPage(1, 0x02);
}

void drawFooterPGM(const char* hintPGM) {
  drawBarPGM(7, hintPGM, false);
}
