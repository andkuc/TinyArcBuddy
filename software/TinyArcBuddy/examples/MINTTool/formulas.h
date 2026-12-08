/*
 * =========================================================================================
 * TINY ARC BUDDY - MINT TOOL v2 COMPACT PROGMEM TABLES (19 Tools across 5 Categories)
 * Copyright (c) 2026 Andreas Kucher - MIT License
 * =========================================================================================
 */

#ifndef FORMULAS_H
#define FORMULAS_H

#include <avr/pgmspace.h>
#include <stdint.h>

#define MINT_CAT_COUNT 5

// Packed NUL-separated string pools (zero pointer-table overhead!)
const char kCatPool[] PROGMEM =
  "1.GEOMETRY\0" "2.PHYSICS\0" "3.ELECTRONICS\0" "4.ALGEBRA\0" "5.LAB & CONV\0";

// Low 5 bits = unit index (0..31); top 3 bits = format flags
#define UF_DEC0  0x80
#define UF_EXP2  0x40
#define UF_EXP3  0x20
#define U_MASK   0x1F

enum UnitId : uint8_t {
  U_NONE = 0,
  U_MM, U_CM, U_M, U_KM, U_S, U_H, U_G, U_KG,
  U_CM3, U_M3, U_MS, U_KMH, U_GCM3, U_KGM3,
  U_N, U_J, U_V, U_MA, U_MW, U_OHM, U_KOHM, U_PCT,
  U_DEGC, U_DEGF, U_K, U_ADC,
  U_DYN_GEO = 0x80,
  U_DYN_SPD_S,
  U_DYN_SPD_T,
  U_DYN_DEN_M,
  U_DYN_DEN_V
};

const char kUnitPool[] PROGMEM =
  "\0" "MM\0" "CM\0" "M\0" "KM\0" "S\0" "H\0" "G\0" "KG\0"
  "CM^3\0" "M^3\0" "M/S\0" "KM/H\0" "G/CM^3\0" "KG/M^3\0"
  "N\0" "J\0" "V\0" "MA\0" "MW\0" "OHM\0" "KOHM\0" "%\0"
  "`C\0" "`F\0" "K\0" "/1023\0";

#define UGRP_NONE 0
#define UGRP_GEO  1
#define UGRP_SPD  2
#define UGRP_DEN  3

enum PromptId : uint8_t {
  P_R = 0, P_H, P_A, P_B, P_S, P_T, P_M, P_V, P_F, P_SPD,
  P_RES, P_CURR, P_UIN, P_ULED, P_R1, P_R2,
  P_PCT, P_VALY, P_NUM, P_DEN, P_QA, P_QB, P_QC,
  P_A1, P_B1, P_C1, P_A2, P_B2, P_C2, P_TEMP
};

const char kPromptPool[] PROGMEM =
  "RAD R\0" "HGT H\0" "SIDE A\0" "SIDE B\0" "DIST S\0"
  "TIME T\0" "MASS M\0" "VOL V\0" "FORCE F\0" "SPEED V\0"
  "RES R\0" "CURR I\0" "U_IN\0" "LED VF\0" "R1\0" "R2\0"
  "PCT X\0" "VAL Y\0" "NUM A\0" "DEN B\0" "A*X^2\0" "B*X\0" "C\0"
  "A1\0" "B1\0" "C1\0" "A2\0" "B2\0" "C2\0" "TEMP\0";

const uint8_t kDynUnits[4][2] PROGMEM = {
  { U_M, U_KM },
  { U_S, U_H },
  { U_G, U_KG },
  { U_CM3, U_M3 }
};

const char kToolNamePool[] PROGMEM =
  "CIRCLE (A&U)\0" "RECT (A&U)\0" "PYTHAGORAS\0" "CYLINDER\0" "SPHERE\0"
  "SPEED V=S/T\0" "DENSITY M/V\0" "WORK W=F*S\0" "KIN. ENERGY\0"
  "OHM U=R*I\0" "LED RESISTOR\0" "VOLT DIVIDER\0"
  "PERCENTAGE\0" "FRACTION\0" "QUADRATIC\0" "2X2 LINEAR\0"
  "TEMP `C->`F/K\0" "DEC/BIN/HEX\0" "TONE LAB\0";

// Param flags: bit0 = dec1 (x10), bits1..3 = range idx, bit4 = defVal * 10
#define PF_DEC1  0x01
#define PF_R(r)  ((uint8_t)((r) << 1))
#define PF_D10   0x10

struct RangePreset {
  int16_t minVal;
  int16_t maxVal;
};

const RangePreset kRanges[8] PROGMEM = {
  {     0, 2000 }, // 0: 0.0..200.0 (dec1)
  {     1, 9999 }, // 1: 1..9999 (ohms)
  {     1,  500 }, // 2: 1..500 (mA / kOhm)
  {     0,  300 }, // 3: 0.0..30.0 V (dec1)
  {  -250,  250 }, // 4: -250..250 (algebra)
  {  -999,  999 }, // 5: -999..999 (fractions / pct)
  { -2730, 5000 }, // 6: -273.0..500.0 C (dec1)
  {     0,  150 }  // 7: 0..150 (3D volumes int / LED mA)
};

struct ParamDef {
  uint8_t promptId;
  uint8_t unitId;
  uint8_t flags;
  int8_t  defVal;
};

const ParamDef kParams[] PROGMEM = {
  // 0: CIRCLE
  { P_R,    U_DYN_GEO,   PF_DEC1 | PF_R(0), 50 },
  // 1: RECT
  { P_A,    U_DYN_GEO,   PF_DEC1 | PF_R(0), 40 },
  { P_B,    U_DYN_GEO,   PF_DEC1 | PF_R(0), 30 },
  // 3: PYTH
  { P_A,    U_DYN_GEO,   PF_DEC1 | PF_R(0), 30 },
  { P_B,    U_DYN_GEO,   PF_DEC1 | PF_R(0), 40 },
  // 5: CYLINDER (int 0..150 -> overflow-free in int32)
  { P_R,    U_DYN_GEO,   PF_R(7),           5 },
  { P_H,    U_DYN_GEO,   PF_R(7),           10 },
  // 7: SPHERE (int 0..150 -> overflow-free in int32)
  { P_R,    U_DYN_GEO,   PF_R(7),           5 },
  // 8: SPEED
  { P_S,    U_DYN_SPD_S, PF_DEC1 | PF_R(0) | PF_D10, 100 },
  { P_T,    U_DYN_SPD_T, PF_DEC1 | PF_R(0), 100 },
  // 10: DENSITY
  { P_M,    U_DYN_DEN_M, PF_DEC1 | PF_R(0) | PF_D10, 100 },
  { P_V,    U_DYN_DEN_V, PF_DEC1 | PF_R(0), 100 },
  // 12: WORK
  { P_F,    U_N,         PF_DEC1 | PF_R(0), 100 },
  { P_S,    U_M,         PF_DEC1 | PF_R(0), 50 },
  // 14: KINETIC (int 0..150)
  { P_M,    U_KG,        PF_R(7),           2 },
  { P_SPD,  U_MS,        PF_R(7),           10 },
  // 16: OHM U=R*I (default 680 Ohm, 2 mA)
  { P_RES,  U_OHM,       PF_R(1) | PF_D10,  68 },
  { P_CURR, U_MA,        PF_R(2),           2 },
  // 18: LED RES (default 3.0V, 1.8V, 2mA -> 600 Ohm -> E12 680 Ohm!)
  { P_UIN,  U_V,         PF_DEC1 | PF_R(3), 30 },
  { P_ULED, U_V,         PF_DEC1 | PF_R(3), 18 },
  { P_CURR, U_MA,        PF_R(7),           2 },
  // 21: VOLT DIV (default 3.0V, 10k, 68k -> 2.62V, ADC 892!)
  { P_UIN,  U_V,         PF_DEC1 | PF_R(3), 30 },
  { P_R1,   U_KOHM,      PF_R(2),           10 },
  { P_R2,   U_KOHM,      PF_R(2),           68 },
  // 24: PERCENT
  { P_PCT,  U_PCT,       PF_DEC1 | PF_R(0) | PF_D10, 20 },
  { P_VALY, U_NONE,      PF_R(5) | PF_D10,  15 },
  // 26: FRACTION
  { P_NUM,  U_NONE,      PF_R(5),           6 },
  { P_DEN,  U_NONE,      PF_R(5),           8 },
  // 28: QUADRATIC
  { P_QA,   U_NONE,      PF_R(4),           1 },
  { P_QB,   U_NONE,      PF_R(4),           -5 },
  { P_QC,   U_NONE,      PF_R(4),           6 },
  // 31: LIN 2X2
  { P_A1,   U_NONE,      PF_R(4),           2 },
  { P_B1,   U_NONE,      PF_R(4),           1 },
  { P_C1,   U_NONE,      PF_R(4),           5 },
  { P_A2,   U_NONE,      PF_R(4),           1 },
  { P_B2,   U_NONE,      PF_R(4),           -1 },
  { P_C2,   U_NONE,      PF_R(4),           1 },
  // 37: TEMP (default 25.0 C)
  { P_TEMP, U_DEGC,      PF_DEC1 | PF_R(6) | PF_D10, 25 }
};

enum MintToolId : uint8_t {
  TOOL_CIRCLE = 0, TOOL_RECT, TOOL_PYTH, TOOL_CYLINDER, TOOL_SPHERE,
  TOOL_SPEED, TOOL_DENSITY, TOOL_WORK, TOOL_KINETIC,
  TOOL_OHM_U, TOOL_LED_RES, TOOL_VDIV,
  TOOL_PERCENT, TOOL_FRACTION, TOOL_QUADRATIC, TOOL_LIN2X2,
  TOOL_TEMP, TOOL_BASE_LIVE, TOOL_TONE_LIVE,
  MINT_TOOL_COUNT
};

// Contiguous category start indices in kTools (eliminates 3 scan loops in loop()!)
const uint8_t kCatStart[MINT_CAT_COUNT + 1] PROGMEM = { 0, 5, 9, 12, 16, 19 };

struct ToolDef {
  uint8_t unitGrp;
  uint8_t paramIdx;
  uint8_t paramCnt;
};

const ToolDef kTools[MINT_TOOL_COUNT] PROGMEM = {
  // Cat 0: Geometry (0..4)
  { UGRP_GEO,  0,  1 },
  { UGRP_GEO,  1,  2 },
  { UGRP_GEO,  3,  2 },
  { UGRP_GEO,  5,  2 },
  { UGRP_GEO,  7,  1 },
  // Cat 1: Physics (5..8)
  { UGRP_SPD,  8,  2 },
  { UGRP_DEN,  10, 2 },
  { UGRP_NONE, 12, 2 },
  { UGRP_NONE, 14, 2 },
  // Cat 2: Electronics (9..11)
  { UGRP_NONE, 16, 2 },
  { UGRP_NONE, 18, 3 },
  { UGRP_NONE, 21, 3 },
  // Cat 3: Algebra (12..15)
  { UGRP_NONE, 24, 2 },
  { UGRP_NONE, 26, 2 },
  { UGRP_NONE, 28, 3 },
  { UGRP_NONE, 31, 6 },
  // Cat 4: Lab & Conv (16..18)
  { UGRP_NONE, 37, 1 },
  { UGRP_NONE, 0,  0 },
  { UGRP_NONE, 0,  0 }
};

const uint8_t kE12Series[12] PROGMEM = {
  10, 12, 15, 18, 22, 27, 33, 39, 47, 56, 68, 82
};

const uint16_t kOct4Freqs[12] PROGMEM = {
  262, 277, 294, 311, 330, 349, 370, 392, 415, 440, 466, 494
};

const char kNoteChars[25] PROGMEM = "C C+D D+E F F+G G+A A+B ";

const uint8_t kUGrpBase[3] PROGMEM = { U_MM, U_MS, U_GCM3 };

const char kFootNav[]  PROGMEM = "L/R  F:OK  HOLD:BK";
const char kFootRes[]  PROGMEM = "F:EDIT  HOLD:BACK";
const char kErrDiv0[]  PROGMEM = "DIV BY 0!";
const char kErrNoSol[] PROGMEM = "NO SOL.!";
const char kErrInf[]   PROGMEM = "INF. SOL.";

#endif // FORMULAS_H
