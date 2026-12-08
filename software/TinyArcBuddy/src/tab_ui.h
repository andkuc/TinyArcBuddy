/*
 * =========================================================================================
 * TINY ARC BUDDY - STANDARD WORKSHOP SCREENS & UI CHROME
 * Copyright (c) 2026 Andreas Kucher - MIT License
 * =========================================================================================
 */

#ifndef TAB_UI_H
#define TAB_UI_H

#include <stdint.h>
#include <stdbool.h>
#include <avr/pgmspace.h>
#include "tab_gfx.h"
#include "tab_audio.h"
#include "tab_input.h"

// Shared 32x32 splash logo (128 bytes in PROGMEM)
extern const uint8_t tabLogo32x32[] PROGMEM;

// Standard workshop screens (static chrome labels stored in PROGMEM -> saves SRAM)
void showSplash(const char* appTitle, uint16_t durationMs = 2500);
void showSplashPGM(const char* appTitlePGM, uint16_t durationMs = 2500);

void showCredits(const char* eventLine1, const char* eventLine2,
                 const char* ownerName, const char* buildDate,
                 int highScore = -1, const char* prompt = NULL);

void showGameOver(int score, const int* melodyPGM = NULL,
                  const int* tempoPGM = NULL, uint8_t melodyLen = 0);

// Reusable header (page 0 + divider on page 1) and footer (page 7) helpers
void drawHeaderPGM(const char* titlePGM, uint8_t index1Based = 0, uint8_t total = 0);
void drawFooterPGM(const char* hintPGM);

#endif // TAB_UI_H
