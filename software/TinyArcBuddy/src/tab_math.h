/*
 * =========================================================================================
 * TINY ARC BUDDY - OVERFLOW-SAFE INTEGER & FIXED-POINT MATH HELPERS
 * Copyright (c) 2026 Andreas Kucher - MIT License
 * =========================================================================================
 */

#ifndef TAB_MATH_H
#define TAB_MATH_H

#include "tab_config.h"

// Exact rounded integer square root (0..4294967295 -> 0..65535)
uint32_t mathSqrt(uint32_t n);

// Euclidean greatest common divisor
uint32_t mathGcd(uint32_t a, uint32_t b);

// Overflow-safe rounded multiply-divide: out = round((a * b) / den)
bool mathMulDivU32(uint32_t a, uint32_t b, uint32_t den, uint32_t* out);
bool mathMulDivS32(int32_t a, int32_t b, int32_t den, int32_t* out);

#endif // TAB_MATH_H
