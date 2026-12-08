/*
 * =========================================================================================
 * TINY ARC BUDDY - OVERFLOW-SAFE INTEGER & FIXED-POINT MATH HELPERS
 * Copyright (c) 2026 Andreas Kucher - MIT License
 * =========================================================================================
 */

#include "tab_math.h"

uint32_t tabIsqrt32(uint32_t n) {
  uint32_t root = 0;
  uint32_t bit = 1UL << 30;
  while (bit > n) bit >>= 2;
  while (bit != 0) {
    if (n >= root + bit) {
      n -= root + bit;
      root = (root >> 1) + bit;
    } else {
      root >>= 1;
    }
    bit >>= 2;
  }
  // Round to nearest integer: if remainder > root, round up
  if (n > root) root++;
  return root;
}

uint32_t tabGcd32(uint32_t a, uint32_t b) {
  while (b != 0) {
    uint32_t t = a % b;
    a = b;
    b = t;
  }
  return a;
}

bool tabMulDivU32(uint32_t a, uint32_t b, uint32_t den, uint32_t* out) {
  if (den == 0 || out == NULL) return false;
  if (a == 0 || b == 0) {
    *out = 0;
    return true;
  }

  // 32x32 -> 64-bit product split into (hi, lo)
  uint32_t hi = 0;
  uint32_t lo = 0;
  uint32_t m = b;
  for (uint8_t i = 0; i < 32; i++) {
    uint32_t carry = (lo & 0x80000000UL) ? 1UL : 0UL;
    lo <<= 1;
    hi = (hi << 1) | carry;
    if (m & 0x80000000UL) {
      uint32_t prev = lo;
      lo += a;
      if (lo < prev) hi++;
    }
    m <<= 1;
  }

  // Add den / 2 for nearest-integer rounding
  uint32_t half = den >> 1;
  uint32_t prev = lo;
  lo += half;
  if (lo < prev) hi++;

  // Overflow check: quotient must fit in signed 32-bit positive range (<= 0x7FFFFFFF)
  // If hi >= den, quotient >= 2^32.
  if (hi >= den) return false;

  // 64 / 32 restoring division (quotient guaranteed < 2^32)
  uint32_t rem = hi;
  uint32_t q = 0;
  for (uint8_t i = 0; i < 32; i++) {
    uint8_t remTop = (rem & 0x80000000UL) ? 1 : 0;
    rem = (rem << 1) | ((lo & 0x80000000UL) ? 1UL : 0UL);
    lo <<= 1;
    q <<= 1;
    if (remTop || rem >= den) {
      rem -= den;
      q |= 1UL;
    }
  }

  if (q > 0x7FFFFFFFUL) return false;
  *out = q;
  return true;
}

bool tabMulDivS32(int32_t a, int32_t b, int32_t den, int32_t* out) {
  if (den == 0 || out == NULL) return false;
  bool neg = ((a < 0) ^ (b < 0) ^ (den < 0));
  uint32_t ua = (a < 0) ? ((uint32_t)(-(a + 1)) + 1UL) : (uint32_t)a;
  uint32_t ub = (b < 0) ? ((uint32_t)(-(b + 1)) + 1UL) : (uint32_t)b;
  uint32_t ud = (den < 0) ? ((uint32_t)(-(den + 1)) + 1UL) : (uint32_t)den;

  uint32_t uq = 0;
  if (!tabMulDivU32(ua, ub, ud, &uq)) return false;
  *out = neg ? -(int32_t)uq : (int32_t)uq;
  return true;
}
