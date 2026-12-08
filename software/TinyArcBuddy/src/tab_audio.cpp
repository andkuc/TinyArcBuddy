/*
 * =========================================================================================
 * TINY ARC BUDDY - PASSIVE BUZZER AUDIO ENGINE (PB1 / DIP S1)
 * Copyright (c) 2026 Andreas Kucher - MIT License
 * =========================================================================================
 */

#include "tab_audio.h"
#include <avr/pgmspace.h>

static bool sAudioMuted = (TAB_AUDIO_DEFAULT_ON == 0);

void tabAudioInit() {
  DDRB |= (1 << TAB_BUZZER);
  PORTB &= ~(1 << TAB_BUZZER);
  sAudioMuted = (TAB_AUDIO_DEFAULT_ON == 0);
}

void tabAudioSetMuted(bool muted) {
  sAudioMuted = muted;
  if (muted) {
    PORTB &= ~(1 << TAB_BUZZER);
  }
}

bool tabAudioIsMuted() {
  return sAudioMuted;
}

void beep(int freq, int durationMs) {
  if (sAudioMuted || freq <= 0 || durationMs <= 0) return;

  // Compute half-period in microseconds (clamped to audible/safe range)
  uint16_t f = (uint16_t)freq;
  if (f < 40) f = 40;
  uint16_t halfPeriod = (uint16_t)(500000UL / f);
  if (halfPeriod < 10) halfPeriod = 10;

  // Time-bounded loop using millis() avoids a second 32-bit division
  uint16_t start = (uint16_t)millis();
  uint16_t dur = (uint16_t)durationMs;
  while ((uint16_t)((uint16_t)millis() - start) < dur) {
    PORTB |= (1 << TAB_BUZZER);
    delayMicroseconds(halfPeriod);
    PORTB &= ~(1 << TAB_BUZZER);
    delayMicroseconds(halfPeriod);
  }
  PORTB &= ~(1 << TAB_BUZZER);
}

void playMelody(const int* notesPGM, const int* durationsPGM, uint8_t length) {
  for (uint8_t i = 0; i < length; i++) {
    int note = (int)pgm_read_word(&notesPGM[i]);
    int dur = (int)pgm_read_word(&durationsPGM[i]);
    if (note > 0) beep(note, dur);
    else delay((unsigned long)dur);
    delay(20);
  }
}
