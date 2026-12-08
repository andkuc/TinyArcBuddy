/*
 * =========================================================================================
 * TINY ARC BUDDY - EEPROM STORAGE (APP-TAGGED HIGHSCORES & VERSIONED SETTINGS)
 * Copyright (c) 2026 Andreas Kucher - MIT License
 * =========================================================================================
 */

#ifndef TAB_STORAGE_H
#define TAB_STORAGE_H

#include <stddef.h>
#include <stdint.h>
#include <stdbool.h>
#include "tab_config.h"

// EEPROM memory map (ATtiny85: 512 bytes total)
//   0..3   : Legacy-compatible App-Tagged Highscore (Magic 0xAB, AppID, uint16 score)
//   16..23 : Versioned Board/User Settings block (Magic 0x54, Version 1, flags, contrast, crc)
#define TAB_EEPROM_SETTINGS_ADDR  16

#define TAB_SETTINGS_FLAG_MUTED   0x01

struct TabSettings {
  uint8_t flags;
  uint8_t contrast;
};

// Highscore API (100% v1 compatible)
int loadHighScore(uint8_t appId);
void saveHighScore(uint8_t appId, int score);

// Versioned settings API (returns false and populates defaults if uninitialized/corrupt)
bool tabLoadSettings(TabSettings* out);
void tabSaveSettings(const TabSettings* settings);

#endif // TAB_STORAGE_H
