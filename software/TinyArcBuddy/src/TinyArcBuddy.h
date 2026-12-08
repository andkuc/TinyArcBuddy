/*
 * =========================================================================================
 * TINY ARC BUDDY - EDUCATIONAL EMBEDDED PLATFORM (v2 Modular Umbrella Header)
 * Copyright (c) 2026 Andreas Kucher - MIT License
 * =========================================================================================
 */

#ifndef TINY_ARC_BUDDY_H
#define TINY_ARC_BUDDY_H

#include "tab_config.h"
#include "tab_hal.h"
#include "tab_oled.h"
#include "tab_gfx.h"
#include "tab_input.h"
#include "tab_audio.h"
#include "tab_storage.h"
#include "tab_math.h"
#include "tab_ui.h"

// Unified initialization: HAL + Audio + OLED
// Note: Call tabInputInit() if using the non-blocking tabInputUpdate() event manager.
static inline void buddyInit() {
  tabHalInit();
  tabAudioInit();
  tabOledInit();
}

#endif // TINY_ARC_BUDDY_H
