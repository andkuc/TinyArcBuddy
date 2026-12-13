/*
 * =========================================================================================
 * TINY ARC BUDDY - CONFIGURATION & HARDWARE DEFAULTS (Rev. 1.1)
 * Copyright (c) 2026 Andreas Kucher - MIT License
 * =========================================================================================
 * Any macro below can be overridden before #include <TinyArcBuddy.h>, via compiler -D flags,
 * or via an optional sketch-local "tab_user_config.h".
 * =========================================================================================
 */

#ifndef TAB_CONFIG_H
#define TAB_CONFIG_H

#include <Arduino.h>
#include <avr/pgmspace.h>
#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>

#if defined(__has_include)
  #if __has_include("tab_user_config.h")
    #include "tab_user_config.h"
  #endif
#endif

// -----------------------------------------------------------------------------------------
// Hardware Pin Mapping (Tiny Arc Buddy Rev. 1.0 & 1.1 - ATtiny85 @ 8 MHz)
// -----------------------------------------------------------------------------------------
#ifndef TAB_BTN_LEFT
  #define TAB_BTN_LEFT   PB0
#endif

#ifndef TAB_BUZZER
  #define TAB_BUZZER     PB1
#endif

#ifndef TAB_BTN_RIGHT
  #define TAB_BTN_RIGHT  PB2
#endif

#ifndef TAB_OLED_SDA
  #define TAB_OLED_SDA   PB3
#endif

#ifndef TAB_OLED_SCL
  #define TAB_OLED_SCL   PB4
#endif

// PB5 (RESET / ADC0): FIRE button via 10 kOhm pull-up / 68 kOhm pull-down voltage divider.
// Idle ~1023, pressed ~892 -> hysteresis thresholds avoid contact bounce and ADC noise.
#ifndef TAB_FIRE_PRESS_THRESH
  #define TAB_FIRE_PRESS_THRESH   945
#endif

#ifndef TAB_FIRE_RELEASE_THRESH
  #define TAB_FIRE_RELEASE_THRESH 970
#endif

// -----------------------------------------------------------------------------------------
// Display Configuration (0.96" SSD1306 Monochrome OLED, 128 x 64 pixels = 8 text rows)
// -----------------------------------------------------------------------------------------
#ifndef TAB_OLED_ADDR
  // 8-bit I2C write address (corresponds to 7-bit address 0x3C)
  #define TAB_OLED_ADDR           0x78
#endif

#ifndef TAB_OLED_CONTRAST
  #define TAB_OLED_CONTRAST       0xCF
#endif

#define TAB_OLED_WIDTH            128
#define TAB_OLED_HEIGHT           64
#define TAB_OLED_ROWS             8

// -----------------------------------------------------------------------------------------
// Input Timing Defaults (milliseconds)
// -----------------------------------------------------------------------------------------
#ifndef TAB_DEBOUNCE_MS
  #define TAB_DEBOUNCE_MS         20
#endif

#ifndef TAB_LONG_PRESS_MS
  #define TAB_LONG_PRESS_MS       550
#endif

#ifndef TAB_REPEAT_DELAY_MS
  #define TAB_REPEAT_DELAY_MS     320
#endif

#ifndef TAB_REPEAT_RATE_MS
  #define TAB_REPEAT_RATE_MS      75
#endif

// -----------------------------------------------------------------------------------------
// Audio Default (1 = enabled at boot, 0 = software-muted at boot)
// -----------------------------------------------------------------------------------------
#ifndef TAB_AUDIO_DEFAULT_ON
  #define TAB_AUDIO_DEFAULT_ON    1
#endif

// -----------------------------------------------------------------------------------------
// Unique EEPROM App IDs (keeps high scores separated between different apps)
// -----------------------------------------------------------------------------------------
#define APP_ID_BRICKBREAKER       0xB1
#define APP_ID_SPACEINVADERS      0x51
#define APP_ID_TETRIS             0x7E
#define APP_ID_SNAKE              0x5A
#define APP_ID_MINTTOOL           0x4D
#define APP_ID_PERIODICTABLE      0x50
#define APP_ID_CUSTOM             0xC0

// -----------------------------------------------------------------------------------------
// Flash String Support: F("TEXT") keeps constant text in Flash instead of precious SRAM.
// Beginners can simply pass normal strings ("TEXT"); large apps can pass F("TEXT") or
// FLASH_STR(progmemPtr) to the exact same oledText / oledBar / buddySplash functions.
// -----------------------------------------------------------------------------------------
#ifdef __cplusplus
class TabFlashStr;

#ifndef F
  #define F(str) (reinterpret_cast<const TabFlashStr*>(PSTR(str)))
#endif

#ifndef FLASH_STR
  #define FLASH_STR(ptr) (reinterpret_cast<const TabFlashStr*>(ptr))
#endif
#endif

#endif // TAB_CONFIG_H
