/*
 * =========================================================================================
 * TINY ARC BUDDY - EDUCATIONAL EMBEDDED PLATFORM (Flat C API v3)
 * Copyright (c) 2026 Andreas Kucher - MIT License
 * =========================================================================================
 * One consistent, beginner-friendly flat C API for all onboard components:
 *   buddy*   -> System start, update loop & workshop screens
 *   oled*    -> 128x64 OLED display (text, numbers, sprites, shapes, bars)
 *   btn*     -> 3-button controls (BTN_LEFT, BTN_RIGHT, BTN_FIRE)
 *   sound*   -> Passive buzzer tones, musical NOTE_* constants & melodies
 *   storage* -> Internal 512 B EEPROM high scores & device settings
 *   math*    -> Overflow-safe integer & fixed-point helpers
 * =========================================================================================
 */

#ifndef TINY_ARC_BUDDY_H
#define TINY_ARC_BUDDY_H

#include "tab_config.h"
#include "tab_oled.h"
#include "tab_input.h"
#include "tab_audio.h"
#include "tab_storage.h"
#include "tab_math.h"
#include "tab_ui.h"

// Initializes all onboard hardware: OLED display, 3 buttons, and passive buzzer.
void buddyInit();

// Updates debounced button state & events (call once per loop() iteration).
static inline void buddyUpdate() {
  btnUpdate();
}

#endif // TINY_ARC_BUDDY_H
