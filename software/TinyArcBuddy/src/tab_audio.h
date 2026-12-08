/*
 * =========================================================================================
 * TINY ARC BUDDY - PASSIVE BUZZER AUDIO ENGINE (PB1 / DIP S1)
 * Copyright (c) 2026 Andreas Kucher - MIT License
 * =========================================================================================
 */

#ifndef TAB_AUDIO_H
#define TAB_AUDIO_H

#include <stdint.h>
#include <stdbool.h>
#include "tab_hal.h"

void tabAudioInit();
void tabAudioSetMuted(bool muted);
bool tabAudioIsMuted();

void beep(int freq, int durationMs);
void playMelody(const int* notesPGM, const int* durationsPGM, uint8_t length);

// Compact UI sound effects
static inline void tabSfxTick()  { beep(1100, 8);  }
static inline void tabSfxOk()    { beep(1600, 28); }
static inline void tabSfxBack()  { beep(700, 28);  }
static inline void tabSfxError() { beep(240, 120); }

#endif // TAB_AUDIO_H
