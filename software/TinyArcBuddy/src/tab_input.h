/*
 * =========================================================================================
 * TINY ARC BUDDY - DEBOUNCED 3-BUTTON INPUT MANAGER (LEFT, RIGHT, FIRE/ADC0)
 * Copyright (c) 2026 Andreas Kucher - MIT License
 * =========================================================================================
 */

#ifndef TAB_INPUT_H
#define TAB_INPUT_H

#include <stdint.h>
#include <stdbool.h>
#include "tab_hal.h"

// Button bitmasks for the non-blocking event API
#define TAB_KEY_NONE   0x00
#define TAB_KEY_LEFT   0x01
#define TAB_KEY_RIGHT  0x02
#define TAB_KEY_FIRE   0x04

// --- Raw / Legacy Direct Reads ---
bool readLeft();
bool readRight();
uint16_t readFireRaw();
bool readFire();
void waitForFire();
void waitForButtonsReleased();

// --- Non-Blocking Debounced Input Manager (k-comp LoopContract compatible) ---
void tabInputInit();
void tabInputUpdate();

uint8_t tabKeyDown();          // Currently held (debounced)
uint8_t tabKeyPressed();       // Rising edge on this update
uint8_t tabKeyReleased();      // Falling edge on this update
uint8_t tabKeyShortClick();    // Released before TAB_LONG_PRESS_MS (clean OK action)
uint8_t tabKeyLongPressed();   // Fired once when held >= TAB_LONG_PRESS_MS (clean BACK action)
uint8_t tabKeyRepeat();        // Fires on press + auto-repeat while held (LEFT/RIGHT)
bool tabKeyComboLR();          // Rising edge when LEFT + RIGHT are held together
uint16_t tabKeyHoldMs(uint8_t keyMask); // Hold duration in ms (clamped at 65535)

// Convenience: true on FIRE long-press OR LEFT+RIGHT combo
bool tabKeyBack();

#endif // TAB_INPUT_H
