/*
 * =========================================================================================
 * TINY ARC BUDDY - TEXT, NUMBER & SPRITE GRAPHICS ENGINE
 * Copyright (c) 2026 Andreas Kucher - MIT License
 * =========================================================================================
 */

#ifndef TAB_GFX_H
#define TAB_GFX_H

#include <stdint.h>
#include <stdbool.h>
#include <avr/pgmspace.h>
#include "tab_oled.h"

// Unified 5x7 PROGMEM font (60 glyphs: space, 0-9, A-Z, punctuation, '|' and degree via '`')
extern const uint8_t tabFont5x7[] PROGMEM;

// --- Characters & Strings ---
void drawCharEx(uint8_t x, uint8_t page, char c, bool inverted);
void drawChar(uint8_t x, uint8_t page, char c);
void drawChar2x(uint8_t x, uint8_t startPage, char c);

uint8_t drawStringW(uint8_t x, uint8_t page, const char* str);
uint8_t drawStringPGMW(uint8_t x, uint8_t page, const char* pgmStr);
void drawString(uint8_t x, uint8_t page, const char* str);
void drawStringCentered(uint8_t page, const char* str);
void drawStringPGM(uint8_t x, uint8_t page, const char* pgmStr);
void drawStringCenteredPGM(uint8_t page, const char* pgmStr);

// Full-width single-burst bar (centered PROGMEM string, optional inverted highlight)
void drawBarPGM(uint8_t page, const char* pgmStr, bool inverted = true);

// --- Compact Zero-itoa/ltoa Number Rendering (returns final X position) ---
uint8_t tabDrawUnsignedFixed(uint8_t x, uint8_t page, uint32_t val,
                             uint8_t decPlaces, uint8_t padSpaces = 0);
uint8_t tabDrawFixed(uint8_t x, uint8_t page, int32_t val,
                     uint8_t decPlaces, uint8_t padSpaces = 0);

// Legacy & convenience wrappers
void drawInt(uint8_t x, uint8_t page, int val, uint8_t padSpaces = 0);
void drawLong(uint8_t x, uint8_t page, long val, uint8_t padSpaces = 0);
void drawFixedPoint1(uint8_t x, uint8_t page, long val10);
void drawFixedPoint2(uint8_t x, uint8_t page, long val100);
void drawFixedPoint3(uint8_t x, uint8_t page, uint32_t val1000);
void clearRestOfLine(uint8_t x, uint8_t page);

// --- Primitives & Sprites ---
void drawHLine(uint8_t x, uint8_t page, uint8_t width, uint8_t bitMask = 0x08);
void drawSprite(int x, uint8_t page, const uint8_t* spritePGM, uint8_t width, uint8_t eraseMargin = 0);
void drawLargeSprite(uint8_t x, uint8_t startPage, const uint8_t* spritePGM, uint8_t width, uint8_t pages);
void drawFrame(uint8_t x, uint8_t startPage, uint8_t width, uint8_t pages);

#endif // TAB_GFX_H
