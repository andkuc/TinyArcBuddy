#ifndef EEPROM_h
#define EEPROM_h

#include <avr/eeprom.h>
#include <stdint.h>

struct EEPROMClass {
  uint8_t read(int idx) const {
    return eeprom_read_byte((const uint8_t*)idx);
  }
  void write(int idx, uint8_t val) const {
    eeprom_write_byte((uint8_t*)idx, val);
  }
  void update(int idx, uint8_t val) const {
    eeprom_update_byte((uint8_t*)idx, val);
  }
  uint16_t length() const {
    return E2END + 1;
  }

  template <typename T>
  T& get(int idx, T& t) const {
    eeprom_read_block((void*)&t, (const void*)idx, sizeof(T));
    return t;
  }

  template <typename T>
  const T& put(int idx, const T& t) const {
    eeprom_update_block((const void*)&t, (void*)idx, sizeof(T));
    return t;
  }
};

static EEPROMClass EEPROM;

#endif
