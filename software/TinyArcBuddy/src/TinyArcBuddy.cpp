/*
 * =========================================================================================
 * TINY ARC BUDDY - EDUCATIONAL EMBEDDED PLATFORM
 * Copyright (c) 2026 Andreas Kucher - MIT License
 * =========================================================================================
 */

#include "TinyArcBuddy.h"
#include "TinyArcBuddyFont.h"
#include "TinyArcBuddyLogo.h"

static inline void i2cDelay() {
#if F_CPU >= 16000000L
  __asm__ __volatile__("nop\n\t nop\n\t");
#endif
}

// ------------------------------------------------------------------------------
// I2C BIT-BANGING & SSD1306 DRIVERS (Artifact-Free at 8 MHz & 16 MHz)
// ------------------------------------------------------------------------------
void i2cStart() {
  PORTB |= (1 << TAB_OLED_SDA);
  i2cDelay();
  PORTB |= (1 << TAB_OLED_SCL);
  i2cDelay();
  PORTB &= ~(1 << TAB_OLED_SDA);
  i2cDelay();
  PORTB &= ~(1 << TAB_OLED_SCL);
  i2cDelay();
}

void i2cStop() {
  PORTB &= ~(1 << TAB_OLED_SDA);
  i2cDelay();
  PORTB |= (1 << TAB_OLED_SCL);
  i2cDelay();
  PORTB |= (1 << TAB_OLED_SDA);
  i2cDelay();
}

void i2cWrite(uint8_t data) {
  for (uint8_t i = 0; i < 8; i++) {
    if (data & 0x80) PORTB |= (1 << TAB_OLED_SDA);
    else PORTB &= ~(1 << TAB_OLED_SDA);
    i2cDelay();
    PORTB |= (1 << TAB_OLED_SCL);
    i2cDelay();
    PORTB &= ~(1 << TAB_OLED_SCL);
    data <<= 1;
  }
  // ACK clock pulse
  PORTB |= (1 << TAB_OLED_SCL);
  i2cDelay();
  PORTB &= ~(1 << TAB_OLED_SCL);
  i2cDelay();
}

void oledCommand(uint8_t cmd) {
  i2cStart();
  i2cWrite(TAB_OLED_ADDR);
  i2cWrite(0x00);
  i2cWrite(cmd);
  i2cStop();
}

void oledSetCursor(uint8_t x, uint8_t page) {
  oledCommand(0xB0 + (page & 0x07));
  oledCommand(0x00 + (x & 0x0F));
  oledCommand(0x10 + ((x >> 4) & 0x0F));
}

void oledBeginData(uint8_t x, uint8_t page) {
  oledSetCursor(x, page);
  i2cStart();
  i2cWrite(TAB_OLED_ADDR);
  i2cWrite(0x40);
}

void oledEndData() {
  i2cStop();
}

void oledClearPage(uint8_t page) {
  oledBeginData(0, page);
  for (uint8_t x = 0; x < 128; x++) i2cWrite(0x00);
  oledEndData();
}

void oledClear() {
  for (uint8_t y = 0; y < 8; y++) {
    oledClearPage(y);
  }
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

void buddyInit() {
  DDRB |= (1 << TAB_OLED_SDA) | (1 << TAB_OLED_SCL) | (1 << TAB_BUZZER);
  PORTB &= ~(1 << TAB_BUZZER);

  // External 10k pull-downs on BTN_LEFT & BTN_RIGHT (Active-HIGH)
  DDRB &= ~((1 << TAB_BTN_LEFT) | (1 << TAB_BTN_RIGHT));
  PORTB &= ~((1 << TAB_BTN_LEFT) | (1 << TAB_BTN_RIGHT));

  // ADC0 (PB5 / RESET) for FIRE button voltage divider
  ADMUX = 0x00;
#if F_CPU >= 16000000L
  ADCSRA = (1 << ADEN) | (1 << ADPS2) | (1 << ADPS1) | (1 << ADPS0);
#else
  ADCSRA = (1 << ADEN) | (1 << ADPS2) | (1 << ADPS1);
#endif

  // SSD1306 128x64 OLED init
  oledCommand(0xAE); // Display OFF
  oledCommand(0x20); oledCommand(0x02); // Page Addressing Mode
  oledCommand(0xA1); // Segment Re-map
  oledCommand(0xC8); // COM Output Scan Direction
  oledCommand(0x8D); oledCommand(0x14); // Enable Charge Pump
  oledCommand(0xAF); // Display ON
  oledClear();
}

// ------------------------------------------------------------------------------
// TEXT & NUMBER RENDERING
// ------------------------------------------------------------------------------
static uint8_t mapCharIndex(char c) {
  if (c >= '0' && c <= '9') return (uint8_t)(c - '0' + 1);
  if (c >= 'a' && c <= 'z') return (uint8_t)((c - 'a') + 11);
  if (c >= 'A' && c <= 'Z') return (uint8_t)((c - 'A') + 11);
  switch (c) {
    case '\'': return 37;
    case '@':  return 38;
    case ':':  return 39;
    case '.':  return 40;
    case '-':  return 41;
    case '=':  return 42;
    case '(':  return 43;
    case ')':  return 44;
    case '[':  return 45;
    case ']':  return 46;
    case '^':  return 47;
    case '%':  return 48;
    case '+':  return 49;
    case '*':  return 50;
    case '/':  return 51;
    case ',':  return 52;
    case '_':  return 53;
    case '<':  return 54;
    case '>':  return 55;
    case '!':  return 56;
    case '?':  return 57;
    default:   return 0; // Space
  }
}

void drawChar(uint8_t x, uint8_t page, char c) {
  if (x > 122 || page > 7) return;
  uint8_t idx = mapCharIndex(c);

  oledBeginData(x, page);
  if (idx == 0) {
    for (uint8_t i = 0; i < 6; i++) i2cWrite(0x00);
  } else {
    uint16_t base = (uint16_t)idx * 5;
    for (uint8_t i = 0; i < 5; i++) i2cWrite(pgm_read_byte(&tabFont5x7[base + i]));
    i2cWrite(0x00);
  }
  oledEndData();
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

void drawString(uint8_t x, uint8_t page, const char* str) {
  while (*str && x <= 122) {
    drawChar(x, page, *str++);
    x += 6;
  }
}

void drawStringCentered(uint8_t page, const char* str) {
  uint8_t len = strlen(str);
  uint16_t px = (uint16_t)len * 6;
  uint8_t startX = (px >= 128) ? 0 : (uint8_t)((128 - px) / 2);
  drawString(startX, page, str);
}

void drawStringPGM(uint8_t x, uint8_t page, const char* pgmStr) {
  char c;
  while ((c = pgm_read_byte(pgmStr++)) != 0 && x <= 122) {
    drawChar(x, page, c);
    x += 6;
  }
}

void drawInt(uint8_t x, uint8_t page, int val, uint8_t padSpaces) {
  char buf[12];
  itoa(val, buf, 10);
  uint8_t len = strlen(buf);
  while (padSpaces > 0 && len < sizeof(buf) - 1) {
    buf[len++] = ' ';
    padSpaces--;
  }
  buf[len] = '\0';
  drawString(x, page, buf);
}

void drawLong(uint8_t x, uint8_t page, long val, uint8_t padSpaces) {
  char buf[16];
  ltoa(val, buf, 10);
  uint8_t len = strlen(buf);
  while (padSpaces > 0 && len < sizeof(buf) - 1) {
    buf[len++] = ' ';
    padSpaces--;
  }
  buf[len] = '\0';
  drawString(x, page, buf);
}

void drawFixedPoint2(uint8_t x, uint8_t page, long val100) {
  if (val100 < 0) {
    drawChar(x, page, '-');
    x += 6;
    val100 = -val100;
  }
  long whole = val100 / 100;
  uint8_t frac = (uint8_t)(val100 % 100);

  char buf[16];
  ltoa(whole, buf, 10);
  uint8_t len = strlen(buf);
  buf[len++] = '.';
  buf[len++] = (char)((frac / 10) + '0');
  buf[len++] = (char)((frac % 10) + '0');
  buf[len] = '\0';
  drawString(x, page, buf);
}

void drawFixedPoint3(uint8_t x, uint8_t page, uint32_t val1000) {
  uint32_t whole = val1000 / 1000UL;
  uint16_t frac = (uint16_t)(val1000 % 1000UL);

  char buf[16];
  ultoa(whole, buf, 10);
  uint8_t len = strlen(buf);
  buf[len++] = '.';
  buf[len++] = (char)((frac / 100) + '0');
  buf[len++] = (char)(((frac / 10) % 10) + '0');
  buf[len++] = (char)((frac % 10) + '0');
  buf[len] = '\0';
  drawString(x, page, buf);
}

void clearRestOfLine(uint8_t x, uint8_t page) {
  if (x >= 128 || page > 7) return;
  oledBeginData(x, page);
  for (uint8_t col = x; col < 128; col++) i2cWrite(0x00);
  oledEndData();
}

// ------------------------------------------------------------------------------
// SPRITES & SHAPES
// ------------------------------------------------------------------------------
void drawSprite(int x, uint8_t page, const uint8_t* spritePGM, uint8_t width, uint8_t eraseMargin) {
  if (page > 7) return;
  int startX = x - (int)eraseMargin;
  int endX = x + (int)width + (int)eraseMargin;
  if (endX <= 0 || startX >= 128) return;

  if (startX < 0) startX = 0;
  if (endX > 128) endX = 128;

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
    if (startPage + p > 7) break;
    oledBeginData(x, startPage + p);
    for (uint8_t i = 0; i < width; i++) {
      if ((uint16_t)x + i < 128) {
        i2cWrite(pgm_read_byte(&spritePGM[(uint16_t)p * width + i]));
      }
    }
    oledEndData();
  }
}

void drawFrame(uint8_t x, uint8_t startPage, uint8_t width, uint8_t pages) {
  if (width < 2 || pages < 1) return;
  for (uint8_t p = 0; p < pages; p++) {
    if (startPage + p > 7) break;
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

// ------------------------------------------------------------------------------
// AUDIO
// ------------------------------------------------------------------------------
void beep(int freq, int durationMs) {
  if (freq <= 0 || durationMs <= 0) return;
  uint16_t halfPeriod = (uint16_t)(500000UL / (uint16_t)freq);
  if (halfPeriod < 10) halfPeriod = 10;
  uint32_t loops = ((uint32_t)durationMs * 500UL) / halfPeriod;
  for (uint32_t i = 0; i < loops; i++) {
    PORTB |= (1 << TAB_BUZZER);
    delayMicroseconds(halfPeriod);
    PORTB &= ~(1 << TAB_BUZZER);
    delayMicroseconds(halfPeriod);
  }
  PORTB &= ~(1 << TAB_BUZZER);
}

void playMelody(const int* notesPGM, const int* durationsPGM, uint8_t length) {
  for (uint8_t i = 0; i < length; i++) {
    int note = (int)pgm_read_word(&notesPGM[i]);
    int dur = (int)pgm_read_word(&durationsPGM[i]);
    if (note > 0) beep(note, dur);
    else delay((unsigned long)dur);
    delay(20);
  }
}

// ------------------------------------------------------------------------------
// INPUT
// ------------------------------------------------------------------------------
bool readLeft() {
  return (PINB & (1 << TAB_BTN_LEFT)) != 0;
}

bool readRight() {
  return (PINB & (1 << TAB_BTN_RIGHT)) != 0;
}

uint16_t readFireRaw() {
  ADMUX = 0x00;
  ADCSRA |= (1 << ADSC);
  while (ADCSRA & (1 << ADSC)) { /* wait */ }
  return ADC;
}

bool readFire() {
  return readFireRaw() < TAB_FIRE_THRESH;
}

void waitForFire() {
  while (readFire()) { delay(10); }
  while (!readFire()) { delay(10); }
  randomSeed(micros());
  beep(1000, 80);
  while (readFire()) { delay(10); }
  delay(40);
}

// ------------------------------------------------------------------------------
// STANDARD WORKSHOP SCREENS & EEPROM HIGHSCORE
// ------------------------------------------------------------------------------
void showSplash(const char* appTitle, uint16_t durationMs) {
  oledClear();
  drawLargeSprite(48, 2, tabLogo32x32, 32, 4);
  drawStringCentered(7, appTitle);
  delay(durationMs);
}

void showCredits(const char* eventLine1, const char* eventLine2,
                 const char* ownerName, const char* buildDate,
                 int highScore, const char* prompt) {
  oledClear();
  drawString(3, 0, eventLine1);
  drawString(3, 1, eventLine2);
  drawString(3, 3, "BUILT BY:");
  drawString(60, 3, ownerName);
  drawString(3, 4, "ON ");
  drawString(24, 4, buildDate);

  if (highScore >= 0) {
    drawString(3, 6, "HI-SCORE:");
    drawInt(63, 6, highScore);
  }
  if (prompt != NULL) {
    drawStringCentered(7, prompt);
  }
}

int loadHighScore(uint8_t appId) {
  uint8_t magic = eeprom_read_byte((const uint8_t*)0);
  uint8_t storedId = eeprom_read_byte((const uint8_t*)1);
  if (magic != 0xAB || storedId != appId) return 0;
  int score = (int)eeprom_read_word((const uint16_t*)2);
  if (score < 0 || score > 9999) return 0;
  return score;
}

void saveHighScore(uint8_t appId, int score) {
  if (score < 0) score = 0;
  if (score > 9999) score = 9999;
  eeprom_update_byte((uint8_t*)0, 0xAB);
  eeprom_update_byte((uint8_t*)1, appId);
  eeprom_update_word((uint16_t*)2, (uint16_t)score);
}
