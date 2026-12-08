/*
 * =========================================================================================
 * TINY ARC BUDDY - DEBOUNCED 3-BUTTON INPUT MANAGER (LEFT, RIGHT, FIRE/ADC0)
 * Copyright (c) 2026 Andreas Kucher - MIT License
 * =========================================================================================
 */

#include "tab_input.h"
#include "tab_audio.h"

static bool sFireState = false;
static bool sComboLR = false;
static bool sComboLRConsumed = false;

static uint8_t sRawPrev = 0;
static uint16_t sDebounceTs = 0;

static uint8_t sDown = 0;
static uint8_t sPressed = 0;
static uint8_t sReleased = 0;
static uint8_t sShortClick = 0;
static uint8_t sLongPressed = 0;
static uint8_t sLongConsumed = 0;
static uint8_t sRepeat = 0;

static uint16_t sHoldTs = 0;
static uint16_t sRepeatTs = 0;
static uint16_t sLastNow = 0;

bool readLeft() {
  return tabHalReadLeftRaw();
}

bool readRight() {
  return tabHalReadRightRaw();
}

uint16_t readFireRaw() {
  return tabHalReadFireAdc();
}

bool readFire() {
  uint16_t adc = tabHalReadFireAdc();
  if (sFireState) {
    if (adc > TAB_FIRE_RELEASE_THRESH) sFireState = false;
  } else {
    if (adc < TAB_FIRE_PRESS_THRESH) sFireState = true;
  }
  return sFireState;
}

static uint8_t sampleRawMask() {
  uint8_t m = 0;
  if (readLeft())  m |= TAB_KEY_LEFT;
  if (readRight()) m |= TAB_KEY_RIGHT;
  if (readFire())  m |= TAB_KEY_FIRE;
  return m;
}

void tabInputInit() {
  sFireState = false;
  sRawPrev = sampleRawMask();
  sDown = sRawPrev;
  sLastNow = (uint16_t)millis();
  sDebounceTs = sLastNow;
  sHoldTs = sLastNow;
  sRepeatTs = sLastNow;
  sPressed = sReleased = sShortClick = sLongPressed = sRepeat = 0;
  sLongConsumed = sDown;
  sComboLR = false;
  sComboLRConsumed = ((sDown & (TAB_KEY_LEFT | TAB_KEY_RIGHT)) == (TAB_KEY_LEFT | TAB_KEY_RIGHT));
}

void waitForButtonsReleased() {
  delay(TAB_DEBOUNCE_MS);
  while (sampleRawMask() != 0) { delay(10); }
  delay(TAB_DEBOUNCE_MS);
  tabInputInit();
}

void waitForFire() {
  while (readFire()) { delay(10); }
  while (!readFire()) { delay(10); }
  beep(1000, 80);
  while (readFire()) { delay(10); }
  delay(40);
}

void tabInputUpdate() {
  uint16_t now = (uint16_t)millis();
  sLastNow = now;
  uint8_t raw = sampleRawMask();

  sPressed = sReleased = sShortClick = sLongPressed = sRepeat = 0;
  sComboLR = false;

  if (raw != sRawPrev) {
    sRawPrev = raw;
    sDebounceTs = now;
  } else if ((uint16_t)(now - sDebounceTs) >= TAB_DEBOUNCE_MS) {
    uint8_t prev = sDown;
    sDown = raw;
    sPressed = (uint8_t)(sDown & ~prev);
    sReleased = (uint8_t)(prev & ~sDown);

    if (sPressed) {
      sHoldTs = now;
      sRepeatTs = now;
      sLongConsumed &= (uint8_t)~sPressed;
      sRepeat = sPressed;
    }
    if (sReleased) {
      if (!sComboLRConsumed) {
        sShortClick = (uint8_t)(sReleased & ~sLongConsumed);
      }
      sLongConsumed &= (uint8_t)~sReleased;
    }
  }

  uint8_t lr = (uint8_t)(sDown & (TAB_KEY_LEFT | TAB_KEY_RIGHT));
  bool bothLR = (lr == (TAB_KEY_LEFT | TAB_KEY_RIGHT));
  if (bothLR) {
    if (!sComboLRConsumed) {
      sComboLR = true;
      sComboLRConsumed = true;
      sLongConsumed |= (TAB_KEY_LEFT | TAB_KEY_RIGHT);
    }
    sRepeat &= (uint8_t)~(TAB_KEY_LEFT | TAB_KEY_RIGHT);
  } else if (lr == 0) {
    sComboLRConsumed = false;
  }

  if (sDown != 0) {
    uint16_t held = (uint16_t)(now - sHoldTs);
    if (held >= TAB_LONG_PRESS_MS) {
      sLongPressed = (uint8_t)(sDown & ~sLongConsumed);
      sLongConsumed |= sLongPressed;
    }
    if (!bothLR && held >= TAB_REPEAT_DELAY_MS && (uint16_t)(now - sRepeatTs) >= TAB_REPEAT_RATE_MS) {
      sRepeatTs = now;
      sRepeat |= sDown;
    }
  }
}

uint8_t  tabKeyDown()        { return sDown; }
uint8_t  tabKeyPressed()     { return sPressed; }
uint8_t  tabKeyReleased()    { return sReleased; }
uint8_t  tabKeyShortClick()  { return sShortClick; }
uint8_t  tabKeyLongPressed() { return sLongPressed; }
uint8_t  tabKeyRepeat()      { return sRepeat; }
bool     tabKeyComboLR()     { return sComboLR; }

uint16_t tabKeyHoldMs(uint8_t keyMask) {
  return (sDown & keyMask) ? (uint16_t)(sLastNow - sHoldTs) : 0;
}

bool tabKeyBack() {
  return ((sLongPressed & TAB_KEY_FIRE) != 0) || sComboLR;
}
