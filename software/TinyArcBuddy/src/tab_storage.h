/*
 * =========================================================================================
 * TINY ARC BUDDY - EEPROM STORAGE (HIGH SCORES & DEVICE SETTINGS)
 * Copyright (c) 2026 Andreas Kucher - MIT License
 * =========================================================================================
 * ATtiny85 internal EEPROM (512 bytes, survives battery swaps):
 *   0..3   : App-tagged High Score (Magic 0xAB, AppID, uint16 score)
 *   16..20 : Versioned Settings block (Magic 0x54, Version 1, flags, contrast, XOR CRC)
 * =========================================================================================
 */

#ifndef TAB_STORAGE_H
#define TAB_STORAGE_H

#include "tab_config.h"

#define TAB_EEPROM_SETTINGS_ADDR  16
#define TAB_SETTINGS_FLAG_MUTED   0x01

struct TabSettings {
  uint8_t flags;
  uint8_t contrast;
};

int16_t storageLoadScore(uint8_t appId);
void    storageSaveScore(uint8_t appId, int16_t score);

bool    storageLoadSettings(TabSettings* out);
void    storageSaveSettings(const TabSettings* settings);

#endif // TAB_STORAGE_H
