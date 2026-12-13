/*
 * =========================================================================================
 * TINY ARC BUDDY - INTERNAL HARDWARE ABSTRACTION LAYER (Rev. 1.1)
 * Copyright (c) 2026 Andreas Kucher - MIT License
 * =========================================================================================
 * Internal header used only by library implementation files (.cpp).
 * Not included in TinyArcBuddy.h so beginners stay free of register and I2C details.
 * =========================================================================================
 */

#ifndef TAB_HAL_PRIV_H
#define TAB_HAL_PRIV_H

#include <avr/io.h>
#include "tab_config.h"

void tabHalInit();

// Bit-banged I2C master on PB3 (SDA) / PB4 (SCL) with Hi-Z ACK release for 3V CR2032
void tabI2cStart();
void tabI2cStop();
void tabI2cWrite(uint8_t data);

static inline bool tabHalReadLeft() {
  return (PINB & (1 << TAB_BTN_LEFT)) != 0;
}

static inline bool tabHalReadRight() {
  return (PINB & (1 << TAB_BTN_RIGHT)) != 0;
}

uint16_t tabHalReadFireAdc();

#endif // TAB_HAL_PRIV_H
