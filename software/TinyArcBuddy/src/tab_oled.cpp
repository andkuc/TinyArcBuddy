/*
 * =========================================================================================
 * TINY ARC BUDDY - BUFFERLESS SSD1306 OLED DRIVER (128x64, O(1) RAM)
 * Copyright (c) 2026 Andreas Kucher - MIT License
 * =========================================================================================
 */

#include "tab_oled.h"
#include <avr/pgmspace.h>

static const uint8_t kOledInitSeq[] PROGMEM = {
  0xAE,                   // Display OFF
  0x20, 0x02,             // Page Addressing Mode
  0xA1,                   // Segment Re-map (col 127 -> SEG0)
  0xC8,                   // COM Output Scan Direction (remapped)
  0x81, TAB_OLED_CONTRAST,// Contrast Control
  0x8D, 0x14,             // Enable Charge Pump
  0xAF                    // Display ON
};

void oledCommand(uint8_t cmd) {
  i2cStart();
  i2cWrite(TAB_OLED_ADDR);
  i2cWrite(0x00);
  i2cWrite(cmd);
  i2cStop();
}

void tabOledInit() {
  i2cStart();
  i2cWrite(TAB_OLED_ADDR);
  i2cWrite(0x00);
  for (uint8_t i = 0; i < sizeof(kOledInitSeq); i++) {
    i2cWrite(pgm_read_byte(&kOledInitSeq[i]));
  }
  i2cStop();
  oledClear();
}

void oledSetCursor(uint8_t x, uint8_t page) {
  i2cStart();
  i2cWrite(TAB_OLED_ADDR);
  i2cWrite(0x00);
  i2cWrite(0xB0 | (page & 0x07));
  i2cWrite(0x00 | (x & 0x0F));
  i2cWrite(0x10 | ((x >> 4) & 0x0F));
  i2cStop();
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

void oledFillPage(uint8_t page, uint8_t pattern) {
  if (page >= TAB_OLED_PAGES) return;
  oledBeginData(0, page);
  for (uint8_t x = 0; x < TAB_OLED_WIDTH; x++) {
    i2cWrite(pattern);
  }
  oledEndData();
}

void oledClearPage(uint8_t page) {
  oledFillPage(page, 0x00);
}

void oledClear() {
  for (uint8_t p = 0; p < TAB_OLED_PAGES; p++) {
    oledFillPage(p, 0x00);
  }
}

void oledSetContrast(uint8_t contrast) {
  oledCommand(0x81);
  oledCommand(contrast);
}

void oledSetInverted(bool inverted) {
  oledCommand(inverted ? 0xA7 : 0xA6);
}

void oledSetPower(bool on) {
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
