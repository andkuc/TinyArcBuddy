/*
 * =========================================================================================
 * TINY ARC BUDDY - BUFFERLESS SSD1306 OLED DRIVER (128x64, O(1) RAM)
 * Copyright (c) 2026 Andreas Kucher - MIT License
 * =========================================================================================
 */

#ifndef TAB_OLED_H
#define TAB_OLED_H

#include <stdint.h>
#include <stdbool.h>
#include "tab_hal.h"

#define TAB_OLED_WIDTH  128
#define TAB_OLED_HEIGHT 64
#define TAB_OLED_PAGES  8

void tabOledInit();
void oledCommand(uint8_t cmd);
void oledSetCursor(uint8_t x, uint8_t page);
void oledBeginData(uint8_t x, uint8_t page);
void oledEndData();
void oledClear();
void oledClearPage(uint8_t page);
void oledFillPage(uint8_t page, uint8_t pattern);
void oledSetContrast(uint8_t contrast);
void oledSetInverted(bool inverted);
void oledSetPower(bool on);
void oledShake();

#endif // TAB_OLED_H
