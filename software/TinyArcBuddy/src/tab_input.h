/*
 * =========================================================================================
 * TINY ARC BUDDY - 3-BUTTON INPUT MANAGER (LEFT, RIGHT, FIRE/ADC0)
 * Copyright (c) 2026 Andreas Kucher - MIT License
 * =========================================================================================
 * Usage in every sketch:
 *   - buddyInit() automatically initializes the buttons.
 *   - Call buddyUpdate() (or btnUpdate()) once per loop() iteration.
 *   - Check buttons with simple, readable calls:
 *       if (btnHeld(BTN_LEFT))      -> true while button is held down
 *       if (btnPressed(BTN_FIRE))   -> true once right when pressed
 *       if (btnClicked(BTN_FIRE))   -> true once after a short click (OK)
 *       if (btnRepeat(BTN_RIGHT))   -> fires on press + repeats while held
 *       if (btnBack())              -> true on FIRE long-press or LEFT+RIGHT
 * =========================================================================================
 */

#ifndef TAB_INPUT_H
#define TAB_INPUT_H

#include "tab_config.h"

// Button identifiers (can also be combined with | if needed)
enum TabButton : uint8_t {
  BTN_NONE  = 0x00,
  BTN_LEFT  = 0x01,
  BTN_RIGHT = 0x02,
  BTN_FIRE  = 0x04
};

// Lifecycle
void btnInit();
void btnUpdate();

// Clean debounced state & event queries (no bitwise '&' required!)
bool btnHeld(uint8_t btn);
bool btnPressed(uint8_t btn);
bool btnReleased(uint8_t btn);
bool btnClicked(uint8_t btn);
bool btnLongPressed(uint8_t btn);
bool btnRepeat(uint8_t btn);

// Multi-button & navigation helpers
bool btnComboLR();
bool btnBack();
uint16_t btnHoldMs(uint8_t btn);

// Blocking wait helpers (great for start / game-over screens)
void btnWaitFire();
void btnWaitRelease();

// Direct hardware reads (for self-tests & diagnostics)
bool btnRawHeld(uint8_t btn);
uint16_t btnFireAdc();

#endif // TAB_INPUT_H
