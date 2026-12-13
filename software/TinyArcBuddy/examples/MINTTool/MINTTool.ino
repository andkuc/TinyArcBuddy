/*
 * =========================================================================================
 * TINY ARC BUDDY - MINT TOOL (Geometry, Physics, Electronics, Algebra & Lab Engine)
 * =========================================================================================
 * Copyright (c) 2026 Andreas Kucher - MIT License
 *
 * 3-Button Controls:
 *   LEFT / RIGHT           = Select / Change Value (hold for smooth acceleration)
 *   FIRE (short click)     = Confirm / Next / Edit values again
 *   FIRE (hold) or L + R   = Back one step
 * =========================================================================================
 */

#include <TinyArcBuddy.h>
#include "formulas.h"

// ==============================================================================
// ZONE 1: APP SETTINGS (Modify These!)
// ==============================================================================
#define OWNER_NAME  "ANNA"
#define BUILD_DATE  "25.04.2026"
#define EVENT_LINE1 "GIRLS' DAY"
#define EVENT_LINE2 "@ HTL KAINDORF"

// ==============================================================================
// ZONE 2: ULTRA-COMPACT DATA-DRIVEN ENGINE
// ==============================================================================
enum AppState : uint8_t {
  ST_SPLASH = 0, ST_CREDITS, ST_CAT, ST_TOOL, ST_UNIT,
  ST_INPUT, ST_RESULT, ST_LIVE_BASE, ST_LIVE_TONE
};

static AppState sState = ST_SPLASH;
static bool sRedraw = true;

static uint8_t sCat = 0;
static uint8_t sTool = 0;
static uint8_t sUnitGrp = UGRP_NONE;
static uint8_t sUnitIdx = 0;

static int16_t sVals[6];
static uint8_t sStep = 0;
static uint8_t sStepCnt = 0;

static uint8_t sLiveByte = 42;
static uint8_t sLiveNote = 9; // A4 = 440 Hz

static const TabFlashStr* __attribute__((noinline)) poolStr(const char* pool, uint8_t idx) {
  while (idx > 0) {
    while (pgm_read_byte(pool++) != 0) {}
    idx--;
  }
  return FLASH_STR(pool);
}

static inline uint8_t toolUGrp(uint8_t t)            { return pgm_read_byte(&kTools[t].unitGrp); }
static inline uint8_t toolPIdx(uint8_t t)            { return pgm_read_byte(&kTools[t].paramIdx); }
static inline uint8_t toolPCnt(uint8_t t)            { return pgm_read_byte(&kTools[t].paramCnt); }
static inline const TabFlashStr* catName(uint8_t c)  { return poolStr(kCatPool, c); }
static inline const TabFlashStr* toolName(uint8_t t) { return poolStr(kToolNamePool, t); }
static inline const TabFlashStr* unitStr(uint8_t u)  { return poolStr(kUnitPool, u & U_MASK); }

static void __attribute__((noinline)) sfx(uint8_t kind) {
  static const uint16_t kFreq[4] PROGMEM = { 1100, 1600, 700, 240 };
  static const uint8_t  kDur[4]  PROGMEM = { 6,    24,   24,  110 };
  soundTone(pgm_read_word(&kFreq[kind]), pgm_read_byte(&kDur[kind]));
}

static void __attribute__((noinline)) goState(AppState st) {
  sState = st;
  sRedraw = true;
  oledClear();
}

static void __attribute__((noinline)) drawMenu(const TabFlashStr* hdr, const TabFlashStr* item,
                                               uint8_t pos, uint8_t tot) {
  oledHeader(hdr, pos, tot);
  oledBar(4, item, true);
  oledFooter(FLASH_STR(kFootNav));
}

static uint8_t __attribute__((noinline)) cycleIdx(uint8_t cur, uint8_t count, bool goLeft, bool goRight) {
  if (goLeft)  { sfx(0); sRedraw = true; return (cur > 0) ? (uint8_t)(cur - 1) : (uint8_t)(count - 1); }
  if (goRight) { sfx(0); sRedraw = true; return (cur + 1 < count) ? (uint8_t)(cur + 1) : 0; }
  return cur;
}

static void __attribute__((noinline)) loadDefaults() {
  sStepCnt = toolPCnt(sTool);
  uint8_t base = toolPIdx(sTool);
  for (uint8_t i = 0; i < sStepCnt; i++) {
    int16_t v = (int8_t)pgm_read_byte(&kParams[base + i].defVal);
    if (pgm_read_byte(&kParams[base + i].flags) & PF_D10) v = (int16_t)((v << 3) + (v << 1));
    sVals[i] = v;
  }
  sStep = 0;
}

static uint8_t resolveUnit(uint8_t code) {
  if (code < 0x80) return code;
  if (code == U_DYN_GEO) return (uint8_t)(U_MM + sUnitIdx);
  return pgm_read_byte(&kDynUnits[code - U_DYN_SPD_S][sUnitIdx]);
}

static uint16_t gcd16(uint16_t a, uint16_t b) {
  while (b != 0) { uint16_t t = a % b; a = b; b = t; }
  return a ? a : 1;
}

static uint16_t nextE12(uint16_t ohms) {
  if (ohms <= 10) return 10;
  for (uint16_t mult = 1; mult <= 1000; mult *= 10) {
    for (uint8_t i = 0; i < 12; i++) {
      uint16_t cand = (uint16_t)pgm_read_byte(&kE12Series[i]) * mult;
      if (cand >= ohms) return cand;
    }
  }
  return ohms;
}

static int32_t __attribute__((noinline)) detIdx(uint8_t i0, uint8_t i1) {
  return (int32_t)sVals[i0] * sVals[i1 + 3] - (int32_t)sVals[i0 + 3] * sVals[i1];
}

static int32_t __attribute__((noinline)) div100(int32_t n, int32_t d) {
  return (n * 100L) / d;
}

static void __attribute__((noinline)) drawOut(uint8_t row, char lbl, int32_t val, uint8_t uFlags) {
  uint8_t x = oledChar(oledChar(2, row, lbl), row, '=');
  x = oledFixed(x, row, val, (uFlags & UF_DEC0) ? 0 : 2);
  uint8_t uid = uFlags & U_MASK;
  if (uid != U_NONE) {
    x = oledText(oledChar(x, row, ' '), row, unitStr(uid));
  }
  if (uFlags & (UF_EXP2 | UF_EXP3)) {
    x = oledChar(oledChar(x, row, '^'), row, (uFlags & UF_EXP2) ? '2' : '3');
  }
  oledClearFrom(x, row);
}

static void __attribute__((noinline)) out1(char lbl, int32_t val, uint8_t u) { drawOut(3, lbl, val, u); }
static void __attribute__((noinline)) out2(char lbl, int32_t val, uint8_t u) { drawOut(5, lbl, val, u); }

static void __attribute__((noinline)) renderResult() {
  oledClear();
  oledHeader(toolName(sTool));

  int32_t v0 = sVals[0], v1 = sVals[1], v2 = sVals[2];
  uint8_t geoU = (uint8_t)(U_MM + sUnitIdx);
  const TabFlashStr* err = NULL;

  switch (sTool) {
    case TOOL_CIRCLE:
      out1('A', (314L * v0 * v0) / 100L, geoU | UF_EXP2);
      out2('U', (v0 * 628L) / 10L,       geoU);
      break;

    case TOOL_RECT:
    case TOOL_WORK:
      out1((sTool == TOOL_WORK) ? 'W' : 'A', v0 * v1, (sTool == TOOL_WORK) ? U_J : (geoU | UF_EXP2));
      if (sTool == TOOL_RECT) out2('U', 20L * (v0 + v1), geoU);
      break;

    case TOOL_PYTH:
      out1('C', (int32_t)mathSqrt((uint32_t)(v0 * v0 + v1 * v1) * 100UL), geoU);
      out2('A', (v0 * v1) >> 1,                                           geoU | UF_EXP2);
      break;

    case TOOL_CYLINDER:
      out1('V', 314L * v0 * v0 * v1,   geoU | UF_EXP3);
      out2('O', 628L * v0 * (v0 + v1), geoU | UF_EXP2);
      break;

    case TOOL_SPHERE:
      out1('V', 419L * v0 * v0 * v0, geoU | UF_EXP3);
      out2('O', 1256L * v0 * v0,     geoU | UF_EXP2);
      break;

    case TOOL_SPEED:
    case TOOL_DENSITY:
    case TOOL_FRACTION:
      if (v1 == 0) { err = FLASH_STR(kErrDiv0); break; }
      {
        int32_t q = div100(v0, v1);
        if (sTool == TOOL_SPEED) {
          bool isMs = (sUnitIdx == 0);
          out1('V', q, isMs ? U_MS : U_KMH);
          out2(' ', (q * (isMs ? 36L : 10L)) / (isMs ? 10L : 36L), isMs ? U_KMH : U_MS);
        } else if (sTool == TOOL_DENSITY) {
          out1('P', q, (sUnitIdx == 0) ? U_GCM3 : U_KGM3);
        } else {
          out1('D', q, U_NONE);
          int32_t n = v0, d = v1;
          if (d < 0) { n = -n; d = -d; }
          int32_t g = (int32_t)gcd16((uint16_t)(n < 0 ? -n : n), (uint16_t)d);
          uint8_t x = oledChar(oledChar(2, 5, 'S'), 5, '=');
          x = oledFixed(x, 5, n / g, 0);
          x = oledFixed(oledChar(x, 5, '/'), 5, d / g, 0);
          oledClearFrom(x, 5);
        }
      }
      break;

    case TOOL_KINETIC:
      out1('E', 50L * v0 * v1 * v1, U_J);
      break;

    case TOOL_OHM_U:
    case TOOL_PERCENT: {
      int32_t val = (v0 * v1) / 10L;
      if (sTool == TOOL_OHM_U) {
        out1('U', val,      U_V);
        out2('P', val * v1, U_MW);
      } else {
        out1('V', val,             U_NONE);
        out2('+', v1 * 100L + val, U_NONE);
      }
      break;
    }

    case TOOL_LED_RES:
      if (v0 <= v1 || v2 == 0) { err = F("CHECK U/I!"); break; }
      {
        int32_t r = div100((v0 - v1) * 100L, v2);
        out1('R', r, U_OHM);
        out2('E', (int32_t)nextE12((uint16_t)((r + 99L) / 100L)), U_OHM | UF_DEC0);
      }
      break;

    case TOOL_VDIV: {
      int32_t sum = v1 + v2;
      out1('U', (v0 * 10L * v2) / sum, U_V);
      out2('A', (1023L * v2) / sum,    U_ADC | UF_DEC0);
      break;
    }

    case TOOL_QUADRATIC:
      if (v0 == 0) {
        if (v1 == 0) err = FLASH_STR((v2 == 0) ? kErrInf : kErrNoSol);
        else out1('X', div100(-v2, v1), U_NONE);
      } else {
        int32_t d = v1 * v1 - 4L * v0 * v2;
        int32_t den = v0 << 1;
        int32_t nb100 = -v1 * 100L;
        if (d < 0) err = F("NO ROOT");
        else if (d == 0) out1('X', nb100 / den, U_NONE);
        else {
          int32_t rt = (int32_t)mathSqrt((uint32_t)d * 10000UL);
          out1('1', (nb100 + rt) / den, U_NONE);
          out2('2', (nb100 - rt) / den, U_NONE);
        }
      }
      break;

    case TOOL_LIN2X2: {
      int32_t D  = detIdx(0, 1);
      int32_t Dx = detIdx(2, 1);
      int32_t Dy = detIdx(0, 2);
      if (D == 0) err = FLASH_STR((Dx == 0 && Dy == 0) ? kErrInf : kErrNoSol);
      else {
        out1('X', div100(Dx, D), U_NONE);
        out2('Y', div100(Dy, D), U_NONE);
      }
      break;
    }

    case TOOL_TEMP:
      out1('F', v0 * 18L + 3200L,  U_DEGF);
      out2('K', v0 * 10L + 27315L, U_K);
      break;
  }

  if (err != NULL) {
    oledBar(3, err, false);
    sfx(3);
  }
  oledFooter(FLASH_STR(kFootRes));
}

static uint16_t noteFreq(uint8_t idx) {
  bool hi = (idx >= 12);
  uint16_t f = pgm_read_word(&kOct4Freqs[hi ? (idx - 12) : idx]);
  return hi ? (uint16_t)(f << 1) : f;
}

static void __attribute__((noinline)) renderLive(bool isTone) {
  if (!isTone) {
    oledHeader(toolName(TOOL_BASE_LIVE));
    out1('D', sLiveByte, UF_DEC0);
    uint8_t x = oledChar(oledChar(2, 4, 'H'), 4, '=');
    for (uint8_t sh = 4; ; sh = 0) {
      uint8_t n = (uint8_t)((sLiveByte >> sh) & 0x0F);
      x = oledChar(x, 4, (char)(n < 10 ? ('0' + n) : ('A' + n - 10)));
      if (sh == 0) break;
    }
    oledClearFrom(x, 4);
    x = oledChar(oledChar(2, 5, 'B'), 5, '=');
    for (int8_t b = 7; b >= 0; b--) {
      x = oledChar(x, 5, (sLiveByte & (1U << b)) ? '1' : '0');
    }
    oledClearFrom(x, 5);
  } else {
    oledHeader(toolName(TOOL_TONE_LIVE), (uint8_t)(sLiveNote + 1), 24);
    bool hi = (sLiveNote >= 12);
    uint8_t semi = hi ? (uint8_t)(sLiveNote - 12) : sLiveNote;
    uint8_t x = oledChar(oledChar(2, 3, 'N'), 3, '=');
    x = oledChar(x, 3, (char)pgm_read_byte(&kNoteChars[semi * 2]));
    char acc = (char)pgm_read_byte(&kNoteChars[semi * 2 + 1]);
    if (acc != ' ') x = oledChar(x, 3, acc);
    oledClearFrom(oledChar(x, 3, hi ? '5' : '4'), 3);
    out2('F', noteFreq(sLiveNote), UF_DEC0);
  }
  oledFooter(FLASH_STR(kFootNav));
}

static uint8_t holdHi(bool isR) {
  return (uint8_t)(btnHoldMs(isR ? BTN_RIGHT : BTN_LEFT) >> 8);
}

void setup() {
  buddyInit();
}

static const char kTitle[] PROGMEM = "MINT TOOL";

void loop() {
  if (sState == ST_SPLASH) {
    buddySplash(FLASH_STR(kTitle), 2000);
    sState = ST_CREDITS;
    return;
  }
  if (sState == ST_CREDITS) {
    buddyCredits(EVENT_LINE1, EVENT_LINE2, OWNER_NAME, BUILD_DATE);
    btnWaitFire();
    goState(ST_CAT);
    return;
  }

  buddyUpdate();
  bool pressL  = btnPressed(BTN_LEFT);
  bool pressR  = btnPressed(BTN_RIGHT);
  bool repL    = btnRepeat(BTN_LEFT);
  bool repR    = btnRepeat(BTN_RIGHT);
  bool clickF  = btnClicked(BTN_FIRE);
  bool doDraw  = sRedraw;
  sRedraw      = false;

  // Unified BACK handler for all states (FIRE hold or LEFT+RIGHT)
  if (btnBack() && sState != ST_CAT) {
    sfx(2);
    if (sState == ST_TOOL) goState(ST_CAT);
    else if (sState == ST_INPUT && sStep > 0) { sStep--; sRedraw = true; oledClear(); }
    else if (sState == ST_INPUT && sUnitGrp != UGRP_NONE) goState(ST_UNIT);
    else goState(ST_TOOL);
    return;
  }

  if (sState == ST_CAT) {
    if (doDraw) drawMenu(FLASH_STR(kTitle), catName(sCat), (uint8_t)(sCat + 1), MINT_CAT_COUNT);
    sCat = cycleIdx(sCat, MINT_CAT_COUNT, pressL, pressR);
    if (clickF) {
      sfx(1);
      sTool = pgm_read_byte(&kCatStart[sCat]);
      goState(ST_TOOL);
    }
  } else if (sState == ST_TOOL) {
    uint8_t cStart = pgm_read_byte(&kCatStart[sCat]);
    uint8_t cCnt   = (uint8_t)(pgm_read_byte(&kCatStart[sCat + 1]) - cStart);
    if (doDraw) {
      drawMenu(catName(sCat), toolName(sTool), (uint8_t)(sTool - cStart + 1), cCnt);
    }
    sTool = (uint8_t)(cStart + cycleIdx((uint8_t)(sTool - cStart), cCnt, pressL, pressR));
    if (clickF) {
      sfx(1);
      if (sTool >= TOOL_BASE_LIVE) {
        goState((AppState)(ST_LIVE_BASE + (sTool - TOOL_BASE_LIVE)));
      } else {
        sUnitGrp = toolUGrp(sTool);
        sUnitIdx = 0;
        if (sUnitGrp == UGRP_NONE) { loadDefaults(); goState(ST_INPUT); }
        else                       { goState(ST_UNIT); }
      }
    }
  } else if (sState == ST_UNIT) {
    uint8_t gSize = (sUnitGrp == UGRP_GEO) ? 3 : 2;
    if (doDraw) {
      uint8_t uid = (uint8_t)(pgm_read_byte(&kUGrpBase[sUnitGrp - 1]) + sUnitIdx);
      drawMenu(toolName(sTool), unitStr(uid), (uint8_t)(sUnitIdx + 1), gSize);
    }
    sUnitIdx = cycleIdx(sUnitIdx, gSize, pressL, pressR);
    if (clickF) { sfx(1); loadDefaults(); goState(ST_INPUT); }
  } else if (sState == ST_INPUT) {
    uint8_t pi  = (uint8_t)(toolPIdx(sTool) + sStep);
    uint8_t flg = pgm_read_byte(&kParams[pi].flags);

    if (doDraw) {
      uint8_t prId = pgm_read_byte(&kParams[pi].promptId);
      uint8_t uId  = resolveUnit(pgm_read_byte(&kParams[pi].unitId));
      oledHeader(toolName(sTool), (uint8_t)(sStep + 1), sStepCnt);
      uint8_t px = oledText(4, 2, poolStr(kPromptPool, prId));
      if (uId != U_NONE) {
        px = oledText(oledChar(px, 2, ' '), 2, unitStr(uId));
      }
      oledClearFrom(px, 2);

      uint8_t bx = oledChar(oledFixed(oledChar(24, 4, '['), 4, sVals[sStep], flg & PF_DEC1), 4, ']');
      oledClearFrom(bx, 4);
      oledFooter(FLASH_STR(kFootNav));
    }

    if (repL || repR) {
      uint8_t rIdx = (uint8_t)((flg >> 1) & 0x07);
      int16_t minV = (int16_t)pgm_read_word(&kRanges[rIdx].minVal);
      int16_t maxV = (int16_t)pgm_read_word(&kRanges[rIdx].maxVal);
      uint8_t h = holdHi(repR);
      int16_t delta = (h < 2) ? 1 : ((h < 6) ? 10 : 50);
      int16_t next = (int16_t)(sVals[sStep] + (repR ? delta : -delta));
      if (next < minV) next = minV;
      if (next > maxV) next = maxV;
      if (next != sVals[sStep]) {
        sVals[sStep] = next;
        sfx(0);
        sRedraw = true;
      }
    } else if (clickF) {
      sfx(1);
      sStep++;
      if (sStep >= sStepCnt) goState(ST_RESULT);
      else sRedraw = true;
    }
  } else if (sState == ST_RESULT) {
    if (doDraw) renderResult();
    if (clickF) { sfx(1); sStep = 0; goState(ST_INPUT); }
  } else if (sState == ST_LIVE_BASE || sState == ST_LIVE_TONE) {
    bool isTone = (sState == ST_LIVE_TONE);
    if (doDraw) renderLive(isTone);
    if (repL || repR) {
      if (!isTone) {
        uint8_t step = (holdHi(repR) >= 4) ? 8 : 1;
        sLiveByte = repR ? (uint8_t)(sLiveByte + step) : (uint8_t)(sLiveByte - step);
        sfx(0);
        sRedraw = true;
      } else {
        sLiveNote = cycleIdx(sLiveNote, 24, repL, repR);
        soundTone(noteFreq(sLiveNote), 90);
      }
    } else if (isTone && clickF) {
      soundTone(noteFreq(sLiveNote), 280);
    }
  }
}
