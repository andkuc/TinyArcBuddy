/*
 * =========================================================================================
 * TINY ARC BUDDY - OLED DISPLAY, TEXT, NUMBERS & GRAPHICS (128 x 64, Bufferless)
 * Copyright (c) 2026 Andreas Kucher - MIT License
 * =========================================================================================
 * Coordinate system:
 *   x   = 0..127 (horizontal pixel column, left to right)
 *   row = 0..7   (8 horizontal text rows, each 8 pixels tall, top to bottom)
 *
 * Font notes:
 *   - Built-in 5x7 font (each character is 6 pixels wide including spacing -> 21 chars/row)
 *   - Lowercase letters 'a'..'z' are automatically rendered as uppercase 'A'..'Z'
 *   - Backtick '`' renders the degree symbol (deg); '|' renders a thin vertical divider
 * =========================================================================================
 */

#ifndef TAB_OLED_H
#define TAB_OLED_H

#include "tab_config.h"

// -----------------------------------------------------------------------------------------
// Display Control
// -----------------------------------------------------------------------------------------
void oledInit();
void oledClear();
void oledClearRow(uint8_t row);
void oledClearFrom(uint8_t x, uint8_t row);
void oledFillRow(uint8_t row, uint8_t pattern);
void oledContrast(uint8_t contrast);
void oledInvert(bool inverted);
void oledPower(bool on);
void oledShake();

// -----------------------------------------------------------------------------------------
// Characters & Text (return final X position for easy chaining)
// -----------------------------------------------------------------------------------------
uint8_t oledChar(uint8_t x, uint8_t row, char c);
uint8_t oledCharInverted(uint8_t x, uint8_t row, char c);
uint8_t oledCharBig(uint8_t x, uint8_t topRow, char c);

uint8_t oledText(uint8_t x, uint8_t row, const char* text);
uint8_t oledText(uint8_t x, uint8_t row, const TabFlashStr* text);

void oledTextCenter(uint8_t row, const char* text);
void oledTextCenter(uint8_t row, const TabFlashStr* text);

// Full-width centered banner bar (inverted = white bar with black text)
void oledBar(uint8_t row, const char* text, bool inverted = true);
void oledBar(uint8_t row, const TabFlashStr* text, bool inverted = true);

// -----------------------------------------------------------------------------------------
// Numbers (return final X position; clearChars erases trailing leftover digits)
// -----------------------------------------------------------------------------------------
uint8_t oledNumber(uint8_t x, uint8_t row, int32_t value, uint8_t clearChars = 0);
uint8_t oledFixed(uint8_t x, uint8_t row, int32_t scaledValue, uint8_t decimals, uint8_t clearChars = 0);
uint8_t oledUFixed(uint8_t x, uint8_t row, uint32_t scaledValue, uint8_t decimals, uint8_t clearChars = 0);

// -----------------------------------------------------------------------------------------
// Sprites & Shapes
// -----------------------------------------------------------------------------------------
void oledSprite(int16_t x, uint8_t row, const uint8_t* spritePGM, uint8_t width, uint8_t eraseMargin = 0);
void oledSpriteLarge(uint8_t x, uint8_t topRow, const uint8_t* spritePGM, uint8_t width, uint8_t rows);
void oledErase(int16_t x, uint8_t row, uint8_t width);

void oledHLine(uint8_t x, uint8_t row, uint8_t width, uint8_t bitMask = 0x08);
void oledFrame(uint8_t x, uint8_t topRow, uint8_t width, uint8_t rows);
void oledProgress(uint8_t x, uint8_t row, uint8_t width, uint8_t percent);

// Draws or erases a pixel-exact filled block (height 1..8 px) at any Y (0..63)
void oledBlock(int16_t x, int16_t y, uint8_t width, uint8_t height, bool on);

// -----------------------------------------------------------------------------------------
// Fast Column Stream (for dense bufferless playfields like Snake & Tetris)
// -----------------------------------------------------------------------------------------
void oledStreamStart(uint8_t x, uint8_t row);
void oledStreamByte(uint8_t columnBits);
void oledStreamEnd();
void oledCommand(uint8_t cmd);

#endif // TAB_OLED_H
