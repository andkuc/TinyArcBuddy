/*
 * =========================================================================================
 * TINY ARC BUDDY - BRICK BREAKER LEVELS
 * Copyright (c) 2026 Andreas Kucher - MIT License
 * =========================================================================================
 */

#ifndef LEVELS_H
#define LEVELS_H

#include <avr/pgmspace.h>
#include <stdint.h>

// 0 = Empty | 1 = Normal | 2 = Tough | 3 = Metal | 4 = Power-Up Brick
#define BRICK_ROWS 4
#define BRICK_COLS 10

const uint8_t level1[] PROGMEM = {
  1, 1, 1, 1, 4, 4, 1, 1, 1, 1,
  1, 1, 1, 1, 1, 1, 1, 1, 1, 1,
  1, 1, 1, 1, 1, 1, 1, 1, 1, 1,
  0, 0, 0, 0, 0, 0, 0, 0, 0, 0
};

const uint8_t level2[] PROGMEM = {
  1, 0, 1, 0, 1, 0, 1, 0, 1, 0,
  0, 1, 0, 1, 0, 1, 0, 1, 0, 1,
  1, 0, 1, 0, 1, 0, 1, 0, 1, 0,
  0, 1, 0, 1, 0, 1, 0, 1, 0, 1
};

const uint8_t level3[] PROGMEM = {
  0, 0, 1, 1, 0, 0, 1, 1, 0, 0,
  0, 0, 1, 1, 0, 0, 1, 1, 0, 0,
  1, 0, 0, 0, 4, 4, 0, 0, 0, 1,
  0, 1, 1, 1, 1, 1, 1, 1, 1, 0
};

const uint8_t level4[] PROGMEM = {
  2, 2, 2, 2, 2, 2, 2, 2, 2, 2,
  1, 1, 1, 1, 1, 1, 1, 1, 1, 1,
  1, 1, 1, 1, 1, 1, 1, 1, 1, 1,
  0, 0, 0, 0, 0, 0, 0, 0, 0, 0
};

const uint8_t level5[] PROGMEM = {
  2, 2, 2, 2, 2, 2, 2, 2, 2, 2,
  2, 0, 0, 0, 0, 0, 0, 0, 0, 2,
  2, 0, 1, 1, 4, 4, 1, 1, 0, 2,
  2, 0, 1, 1, 1, 1, 1, 1, 0, 2
};

const uint8_t level6[] PROGMEM = {
  1, 1, 3, 1, 1, 1, 1, 3, 1, 1,
  1, 1, 3, 1, 1, 1, 1, 3, 1, 1,
  1, 1, 3, 1, 1, 1, 1, 3, 1, 1,
  1, 1, 1, 1, 1, 1, 1, 1, 1, 1
};

const uint8_t level7[] PROGMEM = {
  0, 2, 0, 0, 2, 2, 0, 0, 2, 0,
  2, 2, 2, 2, 2, 2, 2, 2, 2, 2,
  2, 0, 2, 2, 2, 2, 2, 2, 0, 2,
  2, 0, 0, 0, 4, 4, 0, 0, 0, 2
};

const uint8_t level8[] PROGMEM = {
  3, 1, 1, 0, 0, 0, 0, 1, 1, 3,
  0, 3, 1, 1, 0, 0, 1, 1, 3, 0,
  0, 0, 3, 1, 1, 1, 1, 3, 0, 0,
  0, 0, 0, 3, 2, 2, 3, 0, 0, 0
};

const uint8_t level9[] PROGMEM = {
  3, 3, 3, 3, 3, 3, 3, 3, 3, 3,
  3, 2, 2, 2, 2, 2, 2, 2, 2, 3,
  3, 2, 1, 1, 4, 4, 1, 1, 2, 3,
  3, 0, 0, 0, 0, 0, 0, 0, 0, 3
};

const uint8_t level10[] PROGMEM = {
  3, 2, 3, 2, 3, 3, 2, 3, 2, 3,
  2, 3, 2, 3, 2, 2, 3, 2, 3, 2,
  3, 2, 3, 2, 3, 3, 2, 3, 2, 3,
  2, 1, 1, 4, 4, 4, 4, 1, 1, 2
};

const uint8_t* const levelData[10] PROGMEM = {
  level1, level2, level3, level4, level5,
  level6, level7, level8, level9, level10
};

#endif
