/*
 * =========================================================================================
 * TINY ARC BUDDY - PASSIVE BUZZER AUDIO ENGINE (PB1 / DIP S1)
 * Copyright (c) 2026 Andreas Kucher - MIT License
 * =========================================================================================
 */

#include "tab_audio.h"
#include "tab_hal_priv.h"

static bool sAudioMuted = (TAB_AUDIO_DEFAULT_ON == 0);

void soundInit() {
  DDRB |= (1 << TAB_BUZZER);
  PORTB &= ~(1 << TAB_BUZZER);
  sAudioMuted = (TAB_AUDIO_DEFAULT_ON == 0);
}

void soundMute(bool muted) {
  sAudioMuted = muted;
  if (muted) {
    PORTB &= ~(1 << TAB_BUZZER);
  }
}

bool soundIsMuted() {
  return sAudioMuted;
}

void soundTone(uint16_t freqHz, uint16_t durationMs) {
  if (sAudioMuted || freqHz == 0 || durationMs == 0) return;

  // Compute half-period in microseconds (clamped to audible/safe range)
  if (freqHz < 40) freqHz = 40;
  uint16_t halfPeriod = (uint16_t)(500000UL / freqHz);
  if (halfPeriod < 10) halfPeriod = 10;

  // Time-bounded loop using millis() avoids a second 32-bit division
  uint16_t start = (uint16_t)millis();
  while ((uint16_t)((uint16_t)millis() - start) < durationMs) {
    PORTB |= (1 << TAB_BUZZER);
    delayMicroseconds(halfPeriod);
    PORTB &= ~(1 << TAB_BUZZER);
    delayMicroseconds(halfPeriod);
  }
  PORTB &= ~(1 << TAB_BUZZER);
}

void soundMelody(const TabNote* notesPGM, uint8_t length) {
  if (sAudioMuted || notesPGM == NULL) return;
  for (uint8_t i = 0; i < length; i++) {
    uint16_t freq = pgm_read_word(&notesPGM[i].freq);
    uint16_t dur  = pgm_read_word(&notesPGM[i].durationMs);
    if (freq > 0) soundTone(freq, dur);
    else delay(dur);
    delay(20);
  }
}
