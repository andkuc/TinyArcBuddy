/*
 * =========================================================================================
 * TINY ARC BUDDY - OVERFLOW-SAFE INTEGER & FIXED-POINT MATH HELPERS
 * Copyright (c) 2026 Andreas Kucher - MIT License
 * =========================================================================================
 */

#ifndef TAB_MATH_H
#define TAB_MATH_H

#include <stddef.h>
#include <stdint.h>
#include <stdbool.h>

// Exact rounded integer square root (0..4294967295 -> 0..65535)
uint32_t tabIsqrt32(uint32_t n);

// Euclidean greatest common divisor
uint32_t tabGcd32(uint32_t a, uint32_t b);

// Overflow-safe rounded unsigned multiply-divide: out = round((a * b) / den)
// Uses 64-bit shift-and-subtract intermediate without pulling in libgcc 64-bit division bloat.
// Returns false on den == 0 or if the quotient exceeds 0x7FFFFFFF (safe int32 range).
bool tabMulDivU32(uint32_t a, uint32_t b, uint32_t den, uint32_t* out);

// Signed overflow-safe rounded multiply-divide: out = round((a * b) / den)
bool tabMulDivS32(int32_t a, int32_t b, int32_t den, int32_t* out);

#endif // TAB_MATH_H
