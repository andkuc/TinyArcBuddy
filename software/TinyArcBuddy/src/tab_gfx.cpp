/*
 * =========================================================================================
 * TINY ARC BUDDY - TEXT, NUMBER & SPRITE GRAPHICS ENGINE
 * Copyright (c) 2026 Andreas Kucher - MIT License
 * =========================================================================================
 */

#include "tab_gfx.h"
#include <string.h>

// Unified 5x7 pixel font (60 glyphs, 300 bytes in PROGMEM)
// Note: '`' renders as the degree symbol (deg) and '|' as a thin vertical separator.
const uint8_t tabFont5x7[] PROGMEM = {
  0x00, 0x00, 0x00, 0x00, 0x00, //  0: ' '
  0x3E, 0x51, 0x49, 0x45, 0x3E, //  1: '0'
  0x00, 0x42, 0x7F, 0x40, 0x00, //  2: '1'
  0x42, 0x61, 0x51, 0x49, 0x46, //  3: '2'
  0x21, 0x41, 0x45, 0x4B, 0x31, //  4: '3'
  0x18, 0x14, 0x12, 0x7F, 0x10, //  5: '4'
  0x27, 0x45, 0x45, 0x45, 0x39, //  6: '5'
  0x3C, 0x4A, 0x49, 0x49, 0x30, //  7: '6'
  0x01, 0x71, 0x09, 0x05, 0x03, //  8: '7'
  0x36, 0x49, 0x49, 0x49, 0x36, //  9: '8'
  0x06, 0x49, 0x49, 0x29, 0x1E, // 10: '9'
  0x7E, 0x11, 0x11, 0x11, 0x7E, // 11: 'A'
  0x7F, 0x49, 0x49, 0x49, 0x36, // 12: 'B'
  0x3E, 0x41, 0x41, 0x41, 0x22, // 13: 'C'
  0x7F, 0x41, 0x41, 0x22, 0x1C, // 14: 'D'
  0x7F, 0x49, 0x49, 0x49, 0x41, // 15: 'E'
  0x7F, 0x09, 0x09, 0x09, 0x01, // 16: 'F'
  0x3E, 0x41, 0x49, 0x49, 0x7A, // 17: 'G'
  0x7F, 0x08, 0x08, 0x08, 0x7F, // 18: 'H'
  0x00, 0x41, 0x7F, 0x41, 0x00, // 19: 'I'
  0x20, 0x40, 0x41, 0x3F, 0x01, // 20: 'J'
  0x7F, 0x08, 0x14, 0x22, 0x41, // 21: 'K'
  0x7F, 0x40, 0x40, 0x40, 0x40, // 22: 'L'
  0x7F, 0x02, 0x0C, 0x02, 0x7F, // 23: 'M'
  0x7F, 0x04, 0x08, 0x10, 0x7F, // 24: 'N'
  0x3E, 0x41, 0x41, 0x41, 0x3E, // 25: 'O'
  0x7F, 0x09, 0x09, 0x09, 0x06, // 26: 'P'
  0x3E, 0x41, 0x51, 0x21, 0x5E, // 27: 'Q'
  0x7F, 0x09, 0x19, 0x29, 0x46, // 28: 'R'
  0x46, 0x49, 0x49, 0x49, 0x31, // 29: 'S'
  0x01, 0x01, 0x7F, 0x01, 0x01, // 30: 'T'
  0x3F, 0x40, 0x40, 0x40, 0x3F, // 31: 'U'
  0x1F, 0x20, 0x40, 0x20, 0x1F, // 32: 'V'
  0x3F, 0x40, 0x38, 0x40, 0x3F, // 33: 'W'
  0x63, 0x14, 0x08, 0x14, 0x63, // 34: 'X'
  0x07, 0x08, 0x70, 0x08, 0x07, // 35: 'Y'
  0x61, 0x51, 0x49, 0x45, 0x43, // 36: 'Z'
  0x00, 0x05, 0x03, 0x00, 0x00, // 37: '\''
  0x32, 0x49, 0x79, 0x41, 0x3E, // 38: '@'
  0x00, 0x36, 0x36, 0x00, 0x00, // 39: ':'
  0x00, 0x60, 0x60, 0x00, 0x00, // 40: '.'
  0x08, 0x08, 0x08, 0x08, 0x08, // 41: '-'
  0x14, 0x14, 0x14, 0x14, 0x14, // 42: '='
  0x00, 0x1C, 0x22, 0x41, 0x00, // 43: '('
  0x00, 0x41, 0x22, 0x1C, 0x00, // 44: ')'
  0x00, 0x7F, 0x41, 0x41, 0x00, // 45: '['
  0x00, 0x41, 0x41, 0x7F, 0x00, // 46: ']'
  0x04, 0x02, 0x01, 0x02, 0x04, // 47: '^'
  0x23, 0x13, 0x08, 0x64, 0x62, // 48: '%'
  0x08, 0x08, 0x3E, 0x08, 0x08, // 49: '+'
  0x14, 0x08, 0x3E, 0x08, 0x14, // 50: '*'
  0x20, 0x10, 0x08, 0x04, 0x02, // 51: '/'
  0x00, 0x50, 0x30, 0x00, 0x00, // 52: ','
  0x40, 0x40, 0x40, 0x40, 0x40, // 53: '_'
  0x08, 0x14, 0x22, 0x41, 0x00, // 54: '<'
  0x00, 0x41, 0x22, 0x14, 0x08, // 55: '>'
  0x00, 0x00, 0x5F, 0x00, 0x00, // 56: '!'
  0x02, 0x01, 0x51, 0x09, 0x06, // 57: '?'
  0x06, 0x09, 0x09, 0x06, 0x00, // 58: '`' (degree symbol)
  0x00, 0x00, 0x7F, 0x00, 0x00  // 59: '|' (vertical divider)
};

static const char kSymTable[23] PROGMEM = {
  '\'', '@', ':', '.', '-', '=', '(', ')', '[', ']', '^', '%',
  '+', '*', '/', ',', '_', '<', '>', '!', '?', '`', '|'
};

static uint8_t mapCharIndex(char c) {
  if (c >= '0' && c <= '9') return (uint8_t)(c - '0' + 1);
  if (c >= 'a' && c <= 'z') return (uint8_t)((c - 'a') + 11);
  if (c >= 'A' && c <= 'Z') return (uint8_t)((c - 'A') + 11);
  for (uint8_t i = 0; i < sizeof(kSymTable); i++) {
    if ((char)pgm_read_byte(&kSymTable[i]) == c) return (uint8_t)(37 + i);
  }
  return 0;
}

static void streamGlyph(char c, uint8_t invertMask) {
  uint8_t idx = mapCharIndex(c);
  if (idx == 0) {
    for (uint8_t i = 0; i < 6; i++) i2cWrite(invertMask);
    return;
  }
  uint16_t base = (uint16_t)idx * 5;
  for (uint8_t i = 0; i < 5; i++) {
    i2cWrite((uint8_t)(pgm_read_byte(&tabFont5x7[base + i]) ^ invertMask));
  }
  i2cWrite(invertMask);
}

void drawCharEx(uint8_t x, uint8_t page, char c, bool inverted) {
  if (x > 122 || page >= TAB_OLED_PAGES) return;
  oledBeginData(x, page);
  streamGlyph(c, inverted ? 0xFF : 0x00);
  oledEndData();
}

void drawChar(uint8_t x, uint8_t page, char c) {
  drawCharEx(x, page, c, false);
}

void drawChar2x(uint8_t x, uint8_t startPage, char c) {
  if (x > 116 || startPage > 6) return;
  uint8_t idx = mapCharIndex(c);
  uint16_t base = (uint16_t)idx * 5;

  for (uint8_t p = 0; p < 2; p++) {
    oledBeginData(x, startPage + p);
    for (uint8_t i = 0; i < 5; i++) {
      uint8_t col = pgm_read_byte(&tabFont5x7[base + i]);
      uint8_t d = 0;
      if (p == 0) {
        if (col & 0x01) d |= 0x03;
        if (col & 0x02) d |= 0x0C;
        if (col & 0x04) d |= 0x30;
        if (col & 0x08) d |= 0xC0;
      } else {
        if (col & 0x10) d |= 0x03;
        if (col & 0x20) d |= 0x0C;
        if (col & 0x40) d |= 0x30;
      }
      i2cWrite(d);
      i2cWrite(d);
    }
    i2cWrite(0x00);
    i2cWrite(0x00);
    oledEndData();
  }
}

uint8_t drawStringW(uint8_t x, uint8_t page, const char* str) {
  if (str == NULL || page >= TAB_OLED_PAGES) return x;
  if (x > 122) return x;
  oledBeginData(x, page);
  while (*str && x <= 122) {
    streamGlyph(*str++, 0x00);
    x += 6;
  }
  oledEndData();
  return x;
}

uint8_t drawStringPGMW(uint8_t x, uint8_t page, const char* pgmStr) {
  if (pgmStr == NULL || page >= TAB_OLED_PAGES) return x;
  if (x > 122) return x;
  oledBeginData(x, page);
  char c;
  while ((c = (char)pgm_read_byte(pgmStr++)) != '\0' && x <= 122) {
    streamGlyph(c, 0x00);
    x += 6;
  }
  oledEndData();
  return x;
}

void drawString(uint8_t x, uint8_t page, const char* str) {
  drawStringW(x, page, str);
}

void drawStringPGM(uint8_t x, uint8_t page, const char* pgmStr) {
  drawStringPGMW(x, page, pgmStr);
}

void drawStringCentered(uint8_t page, const char* str) {
  if (str == NULL) return;
  uint8_t len = (uint8_t)strlen(str);
  uint16_t px = (uint16_t)len * 6;
  uint8_t startX = (px >= TAB_OLED_WIDTH) ? 0 : (uint8_t)((TAB_OLED_WIDTH - px) / 2);
  drawStringW(startX, page, str);
}

void drawStringCenteredPGM(uint8_t page, const char* pgmStr) {
  if (pgmStr == NULL) return;
  uint8_t len = (uint8_t)strlen_P(pgmStr);
  uint16_t px = (uint16_t)len * 6;
  uint8_t startX = (px >= TAB_OLED_WIDTH) ? 0 : (uint8_t)((TAB_OLED_WIDTH - px) / 2);
  drawStringPGMW(startX, page, pgmStr);
}

static void fillI2c(uint8_t count, uint8_t pattern) {
  while (count--) i2cWrite(pattern);
}

void drawBarPGM(uint8_t page, const char* pgmStr, bool inverted) {
  if (page >= TAB_OLED_PAGES || pgmStr == NULL) return;
  uint8_t mask = inverted ? 0xFF : 0x00;
  uint8_t len = (uint8_t)strlen_P(pgmStr);
  if (len > 21) len = 21;
  uint8_t textPx = (uint8_t)(len * 6);
  uint8_t startX = (uint8_t)((TAB_OLED_WIDTH - textPx) / 2);

  oledBeginData(0, page);
  fillI2c(startX, mask);
  for (uint8_t i = 0; i < len; i++) {
    streamGlyph((char)pgm_read_byte(pgmStr + i), mask);
  }
  fillI2c((uint8_t)(TAB_OLED_WIDTH - startX - textPx), mask);
  oledEndData();
}

static uint8_t drawNumCore(uint8_t x, uint8_t page, uint32_t val,
                           bool negative, uint8_t decPlaces, uint8_t padSpaces) {
  if (page >= TAB_OLED_PAGES || x > 122) return x;
  char digits[11];
  uint8_t count = 0;

  do {
    digits[count++] = (char)('0' + (val % 10UL));
    val /= 10UL;
  } while (val > 0UL || count <= decPlaces);

  oledBeginData(x, page);
  if (negative) {
    streamGlyph('-', 0x00);
    x += 6;
  }
  for (int8_t i = (int8_t)count - 1; i >= 0; i--) {
    if (x > 122) break;
    streamGlyph(digits[i], 0x00);
    x += 6;
    if (decPlaces > 0 && i == (int8_t)decPlaces && x <= 122) {
      streamGlyph('.', 0x00);
      x += 6;
    }
  }
  while (padSpaces > 0 && x <= 122) {
    streamGlyph(' ', 0x00);
    x += 6;
    padSpaces--;
  }
  oledEndData();
  return x;
}

uint8_t tabDrawUnsignedFixed(uint8_t x, uint8_t page, uint32_t val,
                             uint8_t decPlaces, uint8_t padSpaces) {
  return drawNumCore(x, page, val, false, decPlaces, padSpaces);
}

uint8_t tabDrawFixed(uint8_t x, uint8_t page, int32_t val,
                     uint8_t decPlaces, uint8_t padSpaces) {
  bool neg = (val < 0);
  uint32_t mag = neg ? ((uint32_t)(-(val + 1)) + 1UL) : (uint32_t)val;
  return drawNumCore(x, page, mag, neg, decPlaces, padSpaces);
}

void drawInt(uint8_t x, uint8_t page, int val, uint8_t padSpaces) {
  if (page >= TAB_OLED_PAGES || x > 122) return;
  uint16_t mag;
  if (val < 0) {
    drawChar(x, page, '-');
    x += 6;
    mag = (uint16_t)(-(val + 1)) + 1U;
  } else {
    mag = (uint16_t)val;
  }
  char digits[6];
  uint8_t count = 0;
  do {
    digits[count++] = (char)('0' + (mag % 10U));
    mag /= 10U;
  } while (mag > 0U);

  oledBeginData(x, page);
  for (int8_t i = (int8_t)count - 1; i >= 0 && x <= 122; i--) {
    streamGlyph(digits[i], 0x00);
    x += 6;
  }
  while (padSpaces > 0 && x <= 122) {
    streamGlyph(' ', 0x00);
    x += 6;
    padSpaces--;
  }
  oledEndData();
}

void drawLong(uint8_t x, uint8_t page, long val, uint8_t padSpaces) {
  tabDrawFixed(x, page, (int32_t)val, 0, padSpaces);
}

void drawFixedPoint1(uint8_t x, uint8_t page, long val10) {
  tabDrawFixed(x, page, (int32_t)val10, 1, 0);
}

void drawFixedPoint2(uint8_t x, uint8_t page, long val100) {
  tabDrawFixed(x, page, (int32_t)val100, 2, 0);
}

void drawFixedPoint3(uint8_t x, uint8_t page, uint32_t val1000) {
  tabDrawUnsignedFixed(x, page, val1000, 3, 0);
}

void clearRestOfLine(uint8_t x, uint8_t page) {
  if (x >= TAB_OLED_WIDTH || page >= TAB_OLED_PAGES) return;
  oledBeginData(x, page);
  fillI2c((uint8_t)(TAB_OLED_WIDTH - x), 0x00);
  oledEndData();
}

void drawHLine(uint8_t x, uint8_t page, uint8_t width, uint8_t bitMask) {
  if (page >= TAB_OLED_PAGES || x >= TAB_OLED_WIDTH || width == 0) return;
  uint8_t endX = (uint16_t)x + width > TAB_OLED_WIDTH ? TAB_OLED_WIDTH : (uint8_t)(x + width);
  oledBeginData(x, page);
  for (uint8_t col = x; col < endX; col++) i2cWrite(bitMask);
  oledEndData();
}

void drawSprite(int x, uint8_t page, const uint8_t* spritePGM, uint8_t width, uint8_t eraseMargin) {
  if (page >= TAB_OLED_PAGES) return;
  int startX = x - (int)eraseMargin;
  int endX = x + (int)width + (int)eraseMargin;
  if (endX <= 0 || startX >= TAB_OLED_WIDTH) return;

  if (startX < 0) startX = 0;
  if (endX > TAB_OLED_WIDTH) endX = TAB_OLED_WIDTH;

  oledBeginData((uint8_t)startX, page);
  for (int col = startX; col < endX; col++) {
    int spriteIdx = col - x;
    if (spritePGM != NULL && spriteIdx >= 0 && spriteIdx < (int)width) {
      i2cWrite(pgm_read_byte(&spritePGM[spriteIdx]));
    } else {
      i2cWrite(0x00);
    }
  }
  oledEndData();
}

void drawLargeSprite(uint8_t x, uint8_t startPage, const uint8_t* spritePGM, uint8_t width, uint8_t pages) {
  for (uint8_t p = 0; p < pages; p++) {
    if (startPage + p >= TAB_OLED_PAGES) break;
    oledBeginData(x, startPage + p);
    for (uint8_t i = 0; i < width; i++) {
      if ((uint16_t)x + i < TAB_OLED_WIDTH) {
        i2cWrite(pgm_read_byte(&spritePGM[(uint16_t)p * width + i]));
      }
    }
    oledEndData();
  }
}

void drawFrame(uint8_t x, uint8_t startPage, uint8_t width, uint8_t pages) {
  if (width < 2 || pages < 1) return;
  for (uint8_t p = 0; p < pages; p++) {
    if (startPage + p >= TAB_OLED_PAGES) break;
    oledBeginData(x, startPage + p);
    uint8_t edgeByte = 0xFF;
    uint8_t midByte = 0x00;
    if (p == 0) {
      edgeByte = 0xFE;
      midByte = 0x02;
    } else if (p == pages - 1) {
      edgeByte = 0x7F;
      midByte = 0x40;
    }
    i2cWrite(edgeByte);
    for (uint8_t i = 1; i < width - 1; i++) i2cWrite(midByte);
    i2cWrite(edgeByte);
    oledEndData();
  }
}
