/*
 * =========================================================================================
 * TINY ARC BUDDY - WORKSHOP SCREENS & UI CHROME
 * Copyright (c) 2026 Andreas Kucher - MIT License
 * =========================================================================================
 */

#ifndef TAB_UI_H
#define TAB_UI_H

#include "tab_audio.h"
#include "tab_input.h"
#include "tab_oled.h"

// Shared 32x32 splash logo (128 bytes in PROGMEM)
extern const uint8_t tabLogo32x32[] PROGMEM;

// Standard workshop screens
void buddySplash(const char* appTitle, uint16_t durationMs = 2000);
void buddySplash(const TabFlashStr* appTitle, uint16_t durationMs = 2000);

void buddyCredits(const char* eventLine1, const char* eventLine2,
                  const char* ownerName, const char* buildDate,
                  int16_t highScore = -1, const char* prompt = NULL);

void buddyGameOver(int16_t score, const TabNote* melodyPGM = NULL, uint8_t melodyLen = 0);

// Reusable header (row 0 + thin divider on row 1) and footer (row 7)
void oledHeader(const char* title, uint8_t index1Based = 0, uint8_t total = 0);
void oledHeader(const TabFlashStr* title, uint8_t index1Based = 0, uint8_t total = 0);
void oledFooter(const char* hint);
void oledFooter(const TabFlashStr* hint);

#endif // TAB_UI_H
