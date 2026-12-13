/*
 * =========================================================================================
 * TINY ARC BUDDY - OLED DISPLAY, TEXT, NUMBERS & GRAPHICS (128 x 64, Bufferless)
 * Copyright (c) 2026 Andreas Kucher - MIT License
 * =========================================================================================
 */

#include "tab_oled.h"
#include "tab_hal_priv.h"
#include <string.h>

// -----------------------------------------------------------------------------------------
// SSD1306 Initialization Sequence (Page Addressing Mode, 128 x 64)
// -----------------------------------------------------------------------------------------
static const uint8_t kOledInitSeq[] PROGMEM = {
  0xAE,                    // Display OFF
  0x20, 0x02,              // Page Addressing Mode
  0xA1,                    // Segment Re-map (col 127 -> SEG0)
  0xC8,                    // COM Output Scan Direction (remapped)
  0x81, TAB_OLED_CONTRAST, // Contrast Control
  0x8D, 0x14,              // Enable Charge Pump
  0xAF                     // Display ON
};

// -----------------------------------------------------------------------------------------
// Unified 5x7 Pixel Font (60 glyphs, 300 bytes in PROGMEM)
// Note: '`' renders the degree symbol (deg) and '|' a thin vertical divider.
// -----------------------------------------------------------------------------------------
static const uint8_t kFont5x7[] PROGMEM = {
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

static void fillBytes(uint8_t count, uint8_t pattern) {
  while (count--) tabI2cWrite(pattern);
}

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
    fillBytes(6, invertMask);
    return;
  }
  uint16_t base = (uint16_t)idx * 5;
  for (uint8_t i = 0; i < 5; i++) {
    tabI2cWrite((uint8_t)(pgm_read_byte(&kFont5x7[base + i]) ^ invertMask));
  }
  tabI2cWrite(invertMask);
}

// -----------------------------------------------------------------------------------------
// Display Control & Column Streaming
// -----------------------------------------------------------------------------------------
void oledCommand(uint8_t cmd) {
  tabI2cStart();
  tabI2cWrite(TAB_OLED_ADDR);
  tabI2cWrite(0x00);
  tabI2cWrite(cmd);
  tabI2cStop();
}

void oledInit() {
  // Ensure I2C lines start as outputs in idle HIGH state (works standalone without buddyInit)
  DDRB |= (1 << TAB_OLED_SDA) | (1 << TAB_OLED_SCL);
  PORTB |= (1 << TAB_OLED_SDA) | (1 << TAB_OLED_SCL);

  tabI2cStart();
  tabI2cWrite(TAB_OLED_ADDR);
  tabI2cWrite(0x00);
  for (uint8_t i = 0; i < sizeof(kOledInitSeq); i++) {
    tabI2cWrite(pgm_read_byte(&kOledInitSeq[i]));
  }
  tabI2cStop();
  oledClear();
}

void oledStreamStart(uint8_t x, uint8_t row) {
  tabI2cStart();
  tabI2cWrite(TAB_OLED_ADDR);
  tabI2cWrite(0x00);
  tabI2cWrite((uint8_t)(0xB0 | (row & 0x07)));
  tabI2cWrite((uint8_t)(0x00 | (x & 0x0F)));
  tabI2cWrite((uint8_t)(0x10 | ((x >> 4) & 0x0F)));
  tabI2cStop();

  tabI2cStart();
  tabI2cWrite(TAB_OLED_ADDR);
  tabI2cWrite(0x40);
}

void oledStreamByte(uint8_t columnBits) {
  tabI2cWrite(columnBits);
}

void oledStreamEnd() {
  tabI2cStop();
}

void oledFillRow(uint8_t row, uint8_t pattern) {
  if (row >= TAB_OLED_ROWS) return;
  oledStreamStart(0, row);
  fillBytes(TAB_OLED_WIDTH, pattern);
  oledStreamEnd();
}

void oledClearRow(uint8_t row) {
  oledFillRow(row, 0x00);
}

void oledClearFrom(uint8_t x, uint8_t row) {
  if (x >= TAB_OLED_WIDTH || row >= TAB_OLED_ROWS) return;
  oledStreamStart(x, row);
  fillBytes((uint8_t)(TAB_OLED_WIDTH - x), 0x00);
  oledStreamEnd();
}

void oledClear() {
  for (uint8_t r = 0; r < TAB_OLED_ROWS; r++) {
    oledFillRow(r, 0x00);
  }
}

void oledContrast(uint8_t contrast) {
  oledCommand(0x81);
  oledCommand(contrast);
}

void oledInvert(bool inverted) {
  oledCommand(inverted ? 0xA7 : 0xA6);
}

void oledPower(bool on) {
  oledCommand(on ? 0xAF : 0xAE);
}

void oledShake() {
  for (uint8_t i = 0; i < 4; i++) {
    oledCommand(0xD3);
    oledCommand(0x02);
    delay(30);
    oledCommand(0xD3);
    oledCommand(0x00);
    delay(30);
  }
}

// -----------------------------------------------------------------------------------------
// Characters & Text
// -----------------------------------------------------------------------------------------
static uint8_t drawCharCore(uint8_t x, uint8_t row, char c, uint8_t invertMask) {
  if (x > 122 || row >= TAB_OLED_ROWS) return x;
  oledStreamStart(x, row);
  streamGlyph(c, invertMask);
  oledStreamEnd();
  return (uint8_t)(x + 6);
}

uint8_t oledChar(uint8_t x, uint8_t row, char c) {
  return drawCharCore(x, row, c, 0x00);
}

uint8_t oledCharInverted(uint8_t x, uint8_t row, char c) {
  return drawCharCore(x, row, c, 0xFF);
}

uint8_t oledCharBig(uint8_t x, uint8_t topRow, char c) {
  if (x > 116 || topRow > 6) return x;
  uint8_t idx = mapCharIndex(c);
  uint16_t base = (uint16_t)idx * 5;

  for (uint8_t p = 0; p < 2; p++) {
    oledStreamStart(x, (uint8_t)(topRow + p));
    for (uint8_t i = 0; i < 5; i++) {
      uint8_t col = pgm_read_byte(&kFont5x7[base + i]);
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
      tabI2cWrite(d);
      tabI2cWrite(d);
    }
    tabI2cWrite(0x00);
    tabI2cWrite(0x00);
    oledStreamEnd();
  }
  return (uint8_t)(x + 12);
}

uint8_t oledText(uint8_t x, uint8_t row, const char* text) {
  if (text == NULL || row >= TAB_OLED_ROWS || x > 122) return x;
  oledStreamStart(x, row);
  while (*text && x <= 122) {
    streamGlyph(*text++, 0x00);
    x += 6;
  }
  oledStreamEnd();
  return x;
}

uint8_t oledText(uint8_t x, uint8_t row, const TabFlashStr* text) {
  if (text == NULL || row >= TAB_OLED_ROWS || x > 122) return x;
  const char* p = reinterpret_cast<const char*>(text);
  oledStreamStart(x, row);
  char c;
  while ((c = (char)pgm_read_byte(p++)) != '\0' && x <= 122) {
    streamGlyph(c, 0x00);
    x += 6;
  }
  oledStreamEnd();
  return x;
}

void oledTextCenter(uint8_t row, const char* text) {
  if (text == NULL) return;
  uint8_t len = (uint8_t)strlen(text);
  uint16_t px = (uint16_t)len * 6;
  uint8_t startX = (px >= TAB_OLED_WIDTH) ? 0 : (uint8_t)((TAB_OLED_WIDTH - px) / 2);
  oledText(startX, row, text);
}

void oledTextCenter(uint8_t row, const TabFlashStr* text) {
  if (text == NULL) return;
  const char* p = reinterpret_cast<const char*>(text);
  uint8_t len = (uint8_t)strlen_P(p);
  uint16_t px = (uint16_t)len * 6;
  uint8_t startX = (px >= TAB_OLED_WIDTH) ? 0 : (uint8_t)((TAB_OLED_WIDTH - px) / 2);
  oledText(startX, row, text);
}

void oledBar(uint8_t row, const char* text, bool inverted) {
  if (row >= TAB_OLED_ROWS || text == NULL) return;
  uint8_t mask = inverted ? 0xFF : 0x00;
  uint8_t len = (uint8_t)strlen(text);
  if (len > 21) len = 21;
  uint8_t textPx = (uint8_t)(len * 6);
  uint8_t startX = (uint8_t)((TAB_OLED_WIDTH - textPx) / 2);

  oledStreamStart(0, row);
  fillBytes(startX, mask);
  for (uint8_t i = 0; i < len; i++) {
    streamGlyph(text[i], mask);
  }
  fillBytes((uint8_t)(TAB_OLED_WIDTH - startX - textPx), mask);
  oledStreamEnd();
}

void oledBar(uint8_t row, const TabFlashStr* text, bool inverted) {
  if (row >= TAB_OLED_ROWS || text == NULL) return;
  const char* p = reinterpret_cast<const char*>(text);
  uint8_t mask = inverted ? 0xFF : 0x00;
  uint8_t len = (uint8_t)strlen_P(p);
  if (len > 21) len = 21;
  uint8_t textPx = (uint8_t)(len * 6);
  uint8_t startX = (uint8_t)((TAB_OLED_WIDTH - textPx) / 2);

  oledStreamStart(0, row);
  fillBytes(startX, mask);
  for (uint8_t i = 0; i < len; i++) {
    streamGlyph((char)pgm_read_byte(p + i), mask);
  }
  fillBytes((uint8_t)(TAB_OLED_WIDTH - startX - textPx), mask);
  oledStreamEnd();
}

// -----------------------------------------------------------------------------------------
// Numbers
// -----------------------------------------------------------------------------------------
static uint8_t drawNum32Core(uint8_t x, uint8_t row, uint32_t val,
                             bool negative, uint8_t decimals, uint8_t clearChars) {
  if (row >= TAB_OLED_ROWS || x > 122) return x;
  char digits[11];
  uint8_t count = 0;

  do {
    digits[count++] = (char)('0' + (val % 10UL));
    val /= 10UL;
  } while (val > 0UL || count <= decimals);

  oledStreamStart(x, row);
  if (negative) {
    streamGlyph('-', 0x00);
    x += 6;
  }
  for (int8_t i = (int8_t)count - 1; i >= 0; i--) {
    if (x > 122) break;
    streamGlyph(digits[i], 0x00);
    x += 6;
    if (decimals > 0 && i == (int8_t)decimals && x <= 122) {
      streamGlyph('.', 0x00);
      x += 6;
    }
  }
  while (clearChars > 0 && x <= 122) {
    streamGlyph(' ', 0x00);
    x += 6;
    clearChars--;
  }
  oledStreamEnd();
  return x;
}

uint8_t oledUFixed(uint8_t x, uint8_t row, uint32_t scaledValue, uint8_t decimals, uint8_t clearChars) {
  return drawNum32Core(x, row, scaledValue, false, decimals, clearChars);
}

uint8_t oledFixed(uint8_t x, uint8_t row, int32_t scaledValue, uint8_t decimals, uint8_t clearChars) {
  bool neg = (scaledValue < 0);
  uint32_t mag = neg ? ((uint32_t)(-(scaledValue + 1)) + 1UL) : (uint32_t)scaledValue;
  return drawNum32Core(x, row, mag, neg, decimals, clearChars);
}

uint8_t oledNumber(uint8_t x, uint8_t row, int32_t value, uint8_t clearChars) {
  return oledFixed(x, row, value, 0, clearChars);
}

// -----------------------------------------------------------------------------------------
// Sprites & Shapes
// -----------------------------------------------------------------------------------------
void oledSprite(int16_t x, uint8_t row, const uint8_t* spritePGM, uint8_t width, uint8_t eraseMargin) {
  if (row >= TAB_OLED_ROWS) return;
  int16_t startX = x - (int16_t)eraseMargin;
  int16_t endX = x + (int16_t)width + (int16_t)eraseMargin;
  if (endX <= 0 || startX >= TAB_OLED_WIDTH) return;

  if (startX < 0) startX = 0;
  if (endX > TAB_OLED_WIDTH) endX = TAB_OLED_WIDTH;

  oledStreamStart((uint8_t)startX, row);
  for (int16_t col = startX; col < endX; col++) {
    int16_t spriteIdx = col - x;
    if (spritePGM != NULL && spriteIdx >= 0 && spriteIdx < (int16_t)width) {
      tabI2cWrite(pgm_read_byte(&spritePGM[spriteIdx]));
    } else {
      tabI2cWrite(0x00);
    }
  }
  oledStreamEnd();
}

void oledErase(int16_t x, uint8_t row, uint8_t width) {
  oledSprite(x, row, NULL, width, 0);
}

void oledSpriteLarge(uint8_t x, uint8_t topRow, const uint8_t* spritePGM, uint8_t width, uint8_t rows) {
  if (spritePGM == NULL) return;
  for (uint8_t r = 0; r < rows; r++) {
    if (topRow + r >= TAB_OLED_ROWS) break;
    oledStreamStart(x, (uint8_t)(topRow + r));
    for (uint8_t i = 0; i < width; i++) {
      if ((uint16_t)x + i < TAB_OLED_WIDTH) {
        tabI2cWrite(pgm_read_byte(&spritePGM[(uint16_t)r * width + i]));
      }
    }
    oledStreamEnd();
  }
}

void oledHLine(uint8_t x, uint8_t row, uint8_t width, uint8_t bitMask) {
  if (row >= TAB_OLED_ROWS || x >= TAB_OLED_WIDTH || width == 0) return;
  uint8_t endX = ((uint16_t)x + width > TAB_OLED_WIDTH) ? TAB_OLED_WIDTH : (uint8_t)(x + width);
  oledStreamStart(x, row);
  fillBytes((uint8_t)(endX - x), bitMask);
  oledStreamEnd();
}

void oledFrame(uint8_t x, uint8_t topRow, uint8_t width, uint8_t rows) {
  if (width < 2 || rows < 1) return;
  for (uint8_t r = 0; r < rows; r++) {
    if (topRow + r >= TAB_OLED_ROWS) break;
    oledStreamStart(x, (uint8_t)(topRow + r));
    uint8_t edgeByte = 0xFF;
    uint8_t midByte = 0x00;
    if (r == 0 && rows == 1) {
      edgeByte = 0x7E;
      midByte = 0x42;
    } else if (r == 0) {
      edgeByte = 0xFE;
      midByte = 0x02;
    } else if (r == rows - 1) {
      edgeByte = 0x7F;
      midByte = 0x40;
    }
    tabI2cWrite(edgeByte);
    fillBytes((uint8_t)(width - 2), midByte);
    tabI2cWrite(edgeByte);
    oledStreamEnd();
  }
}

void oledProgress(uint8_t x, uint8_t row, uint8_t width, uint8_t percent) {
  if (row >= TAB_OLED_ROWS || x >= TAB_OLED_WIDTH || width < 4) return;
  if ((uint16_t)x + width > TAB_OLED_WIDTH) width = (uint8_t)(TAB_OLED_WIDTH - x);
  if (percent > 100) percent = 100;

  uint8_t inner = (uint8_t)(width - 2);
  uint8_t filled = (uint8_t)(((uint16_t)inner * percent) / 100U);

  oledStreamStart(x, row);
  tabI2cWrite(0x7E);
  fillBytes(filled, 0x7E);
  fillBytes((uint8_t)(inner - filled), 0x42);
  tabI2cWrite(0x7E);
  oledStreamEnd();
}

void oledBlock(int16_t x, int16_t y, uint8_t width, uint8_t height, bool on) {
  if (width == 0 || height == 0 || height > 8) return;
  if (x < 0 || x >= TAB_OLED_WIDTH || y < 0 || y > (TAB_OLED_HEIGHT - height)) return;

  uint8_t endX = ((uint16_t)x + width > TAB_OLED_WIDTH) ? TAB_OLED_WIDTH : (uint8_t)(x + width);
  uint8_t count = (uint8_t)(endX - x);
  uint8_t row1 = (uint8_t)(y >> 3);
  uint8_t row2 = (uint8_t)((y + height - 1) >> 3);
  uint8_t shift1 = (uint8_t)(y & 7);
  uint8_t shift2 = (uint8_t)(8 - shift1);
  uint8_t mask = (height == 8) ? 0xFF : (uint8_t)((1U << height) - 1U);

  for (uint8_t r = row1; r <= row2; r++) {
    uint8_t pattern = 0x00;
    if (on) {
      pattern = (r == row1) ? (uint8_t)(mask << shift1) : (uint8_t)(mask >> shift2);
    }
    oledStreamStart((uint8_t)x, r);
    fillBytes(count, pattern);
    oledStreamEnd();
  }
}
