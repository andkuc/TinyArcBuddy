/*
 * =========================================================================================
 * TINY ARC BUDDY - 3-BUTTON INPUT MANAGER (LEFT, RIGHT, FIRE/ADC0)
 * Copyright (c) 2026 Andreas Kucher - MIT License
 * =========================================================================================
 */

#include "tab_input.h"
#include "tab_audio.h"
#include "tab_hal_priv.h"

static bool sFireState = false;
static bool sComboLR = false;
static bool sComboLRConsumed = false;

static uint8_t sRawPrev = 0;
static uint16_t sDebounceTs = 0;

static uint8_t sDown = 0;
static uint8_t sPressed = 0;
static uint8_t sReleased = 0;
static uint8_t sClicked = 0;
static uint8_t sLongPressed = 0;
static uint8_t sLongConsumed = 0;
static uint8_t sRepeat = 0;

static uint16_t sHoldTs = 0;
static uint16_t sRepeatTs = 0;
static uint16_t sLastNow = 0;

uint16_t btnFireAdc() {
  return tabHalReadFireAdc();
}

static bool sampleFireRaw() {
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
  if (tabHalReadLeft())  m |= BTN_LEFT;
  if (tabHalReadRight()) m |= BTN_RIGHT;
  if (sampleFireRaw())   m |= BTN_FIRE;
  return m;
}

bool btnRawHeld(uint8_t btn) {
  return (sampleRawMask() & btn) != 0;
}

void btnInit() {
  // Configure PB0 (LEFT) & PB2 (RIGHT) as inputs (external 10 kOhm pull-downs)
  DDRB &= ~((1 << TAB_BTN_LEFT) | (1 << TAB_BTN_RIGHT));
  PORTB &= ~((1 << TAB_BTN_LEFT) | (1 << TAB_BTN_RIGHT));

  // Enable ADC0 (PB5 / RESET) for the 10 kOhm / 68 kOhm FIRE voltage divider
  ADMUX = 0x00;
#if F_CPU >= 16000000L
  ADCSRA = (1 << ADEN) | (1 << ADPS2) | (1 << ADPS1) | (1 << ADPS0);
#else
  ADCSRA = (1 << ADEN) | (1 << ADPS2) | (1 << ADPS1);
#endif

  sFireState = false;
  sRawPrev = sampleRawMask();
  sDown = sRawPrev;
  sLastNow = (uint16_t)millis();
  sDebounceTs = sLastNow;
  sHoldTs = sLastNow;
  sRepeatTs = sLastNow;
  sPressed = sReleased = sClicked = sLongPressed = sRepeat = 0;
  sLongConsumed = sDown;
  sComboLR = false;
  sComboLRConsumed = ((sDown & (BTN_LEFT | BTN_RIGHT)) == (BTN_LEFT | BTN_RIGHT));
}

void btnWaitRelease() {
  delay(TAB_DEBOUNCE_MS);
  while (sampleRawMask() != 0) { delay(10); }
  delay(TAB_DEBOUNCE_MS);
  btnInit();
}

void btnWaitFire() {
  while (sampleFireRaw())  { delay(10); }
  while (!sampleFireRaw()) { delay(10); }
  soundTone(1000, 80);
  while (sampleFireRaw())  { delay(10); }
  delay(40);
  btnInit();
}

void btnUpdate() {
  uint16_t now = (uint16_t)millis();
  sLastNow = now;
  uint8_t raw = sampleRawMask();

  sPressed = sReleased = sClicked = sLongPressed = sRepeat = 0;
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
        sClicked = (uint8_t)(sReleased & ~sLongConsumed);
      }
      sLongConsumed &= (uint8_t)~sReleased;
    }
  }

  uint8_t lr = (uint8_t)(sDown & (BTN_LEFT | BTN_RIGHT));
  bool bothLR = (lr == (BTN_LEFT | BTN_RIGHT));
  if (bothLR) {
    if (!sComboLRConsumed) {
      sComboLR = true;
      sComboLRConsumed = true;
      sLongConsumed |= (BTN_LEFT | BTN_RIGHT);
    }
    sRepeat &= (uint8_t)~(BTN_LEFT | BTN_RIGHT);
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

bool btnHeld(uint8_t btn)        { return (sDown & btn) != 0; }
bool btnPressed(uint8_t btn)     { return (sPressed & btn) != 0; }
bool btnReleased(uint8_t btn)    { return (sReleased & btn) != 0; }
bool btnClicked(uint8_t btn)     { return (sClicked & btn) != 0; }
bool btnLongPressed(uint8_t btn) { return (sLongPressed & btn) != 0; }
bool btnRepeat(uint8_t btn)      { return (sRepeat & btn) != 0; }
bool btnComboLR()                { return sComboLR; }

uint16_t btnHoldMs(uint8_t btn) {
  return (sDown & btn) ? (uint16_t)(sLastNow - sHoldTs) : 0;
}

bool btnBack() {
  return ((sLongPressed & BTN_FIRE) != 0) || sComboLR;
}
