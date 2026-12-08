/*
 * =========================================================================================
 * TINY ARC BUDDY - HARDWARE ABSTRACTION LAYER (Rev. 1.1)
 * Copyright (c) 2026 Andreas Kucher - MIT License
 * =========================================================================================
 */

#ifndef TAB_HAL_H
#define TAB_HAL_H

#include <Arduino.h>
#include <avr/io.h>
#include "tab_config.h"

// Initialize GPIO directions, pull-downs, buzzer safe state, and ADC0 (FIRE)
void tabHalInit();

// Low-level bit-banged I2C master on PB3 (SDA) / PB4 (SCL)
// Releases SDA to Hi-Z during the 9th ACK clock pulse to avoid bus contention on 3V CR2032.
void i2cStart();
void i2cStop();
void i2cWrite(uint8_t data);

// Direct pin & ADC0 helpers
static inline bool tabHalReadLeftRaw() {
  return (PINB & (1 << TAB_BTN_LEFT)) != 0;
}

static inline bool tabHalReadRightRaw() {
  return (PINB & (1 << TAB_BTN_RIGHT)) != 0;
}

uint16_t tabHalReadFireAdc();

#endif // TAB_HAL_H
