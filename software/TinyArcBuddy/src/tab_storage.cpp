/*
 * =========================================================================================
 * TINY ARC BUDDY - EEPROM STORAGE (HIGH SCORES & DEVICE SETTINGS)
 * Copyright (c) 2026 Andreas Kucher - MIT License
 * =========================================================================================
 */

#include "tab_storage.h"
#include <avr/eeprom.h>

static const uint8_t kHighScoreMagic = 0xAB;
static const uint8_t kSettingsMagic  = 0x54;
static const uint8_t kSettingsVer    = 0x01;

int16_t storageLoadScore(uint8_t appId) {
  uint8_t magic = eeprom_read_byte((const uint8_t*)0);
  uint8_t storedId = eeprom_read_byte((const uint8_t*)1);
  if (magic != kHighScoreMagic || storedId != appId) return 0;
  int16_t score = (int16_t)eeprom_read_word((const uint16_t*)2);
  if (score < 0 || score > 9999) return 0;
  return score;
}

void storageSaveScore(uint8_t appId, int16_t score) {
  if (score < 0) score = 0;
  if (score > 9999) score = 9999;
  eeprom_update_byte((uint8_t*)0, kHighScoreMagic);
  eeprom_update_byte((uint8_t*)1, appId);
  eeprom_update_word((uint16_t*)2, (uint16_t)score);
}

static uint8_t calcSettingsCrc(uint8_t flags, uint8_t contrast) {
  return (uint8_t)(kSettingsMagic ^ kSettingsVer ^ flags ^ contrast ^ 0xA5);
}

bool storageLoadSettings(TabSettings* out) {
  if (out == NULL) return false;
  uint8_t magic    = eeprom_read_byte((const uint8_t*)(TAB_EEPROM_SETTINGS_ADDR + 0));
  uint8_t ver      = eeprom_read_byte((const uint8_t*)(TAB_EEPROM_SETTINGS_ADDR + 1));
  uint8_t flags    = eeprom_read_byte((const uint8_t*)(TAB_EEPROM_SETTINGS_ADDR + 2));
  uint8_t contrast = eeprom_read_byte((const uint8_t*)(TAB_EEPROM_SETTINGS_ADDR + 3));
  uint8_t crc      = eeprom_read_byte((const uint8_t*)(TAB_EEPROM_SETTINGS_ADDR + 4));

  if (magic != kSettingsMagic || ver != kSettingsVer || crc != calcSettingsCrc(flags, contrast)) {
    out->flags = (TAB_AUDIO_DEFAULT_ON == 0) ? TAB_SETTINGS_FLAG_MUTED : 0;
    out->contrast = TAB_OLED_CONTRAST;
    return false;
  }

  out->flags = flags;
  out->contrast = contrast;
  return true;
}

void storageSaveSettings(const TabSettings* settings) {
  if (settings == NULL) return;
  eeprom_update_byte((uint8_t*)(TAB_EEPROM_SETTINGS_ADDR + 0), kSettingsMagic);
  eeprom_update_byte((uint8_t*)(TAB_EEPROM_SETTINGS_ADDR + 1), kSettingsVer);
  eeprom_update_byte((uint8_t*)(TAB_EEPROM_SETTINGS_ADDR + 2), settings->flags);
  eeprom_update_byte((uint8_t*)(TAB_EEPROM_SETTINGS_ADDR + 3), settings->contrast);
  eeprom_update_byte((uint8_t*)(TAB_EEPROM_SETTINGS_ADDR + 4),
                     calcSettingsCrc(settings->flags, settings->contrast));
}
