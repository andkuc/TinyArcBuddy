/*
 * =========================================================================================
 * TINY ARC BUDDY - TETRIS SHAPES
 * Copyright (c) 2026 Andreas Kucher - MIT License
 * =========================================================================================
 */

#ifndef SHAPES_H
#define SHAPES_H

#include <avr/pgmspace.h>
#include <stdint.h>

// 7 Tetrominos x 4 rotations (4x4 bitmasks)
const uint16_t shapes[7][4] PROGMEM = {
  { 0x0F00, 0x2222, 0x00F0, 0x4444 }, // I
  { 0x0660, 0x0660, 0x0660, 0x0660 }, // O
  { 0x0E40, 0x4C40, 0x4E00, 0x4640 }, // T
  { 0x06C0, 0x4620, 0x0360, 0x4620 }, // S
  { 0x0C60, 0x2640, 0x0630, 0x2640 }, // Z
  { 0x08E0, 0x6440, 0x0E20, 0x44C0 }, // J
  { 0x02E0, 0x4460, 0x0E80, 0xC440 }  // L
};

#endif
