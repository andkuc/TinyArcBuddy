/*
 * =========================================================================================
 * TINY ARC BUDDY - MINT TOOL FORMULAS & UNITS DICTIONARY
 * Copyright (c) 2026 Andreas Kucher - MIT License
 * =========================================================================================
 */

#ifndef FORMULAS_H
#define FORMULAS_H

#include <avr/pgmspace.h>
#include <stdint.h>

// 1. Main Categories
const char cat0[] PROGMEM = "1. GEOMETRY";
const char cat1[] PROGMEM = "2. PHYSICS";
const char cat2[] PROGMEM = "3. ALGEBRA";
const char* const catStrings[] PROGMEM = { cat0, cat1, cat2 };

// 2. The 14 Tools
const char t0[]  PROGMEM = "CYLINDER VOL.";
const char t1[]  PROGMEM = "TRIANGLE HYP.";
const char t2[]  PROGMEM = "CIRCLE AREA";
const char t3[]  PROGMEM = "SPHERE VOL.";
const char t4[]  PROGMEM = "RECT. AREA";

const char t5[]  PROGMEM = "SPEED (V=S/T)";
const char t6[]  PROGMEM = "OHM'S LAW U=RI";
const char t7[]  PROGMEM = "DENSITY P=M/V";
const char t8[]  PROGMEM = "WORK (W=F*S)";
const char t9[]  PROGMEM = "KIN. ENERGY";

const char t10[] PROGMEM = "2X2 EQUATIONS";
const char t11[] PROGMEM = "PERCENT OF Y";
const char t12[] PROGMEM = "FRACTION->DEC";
const char t13[] PROGMEM = "QUADRATIC EQ.";

const char* const toolStrings[] PROGMEM = {
  t0, t1, t2, t3, t4, t5, t6, t7, t8, t9, t10, t11, t12, t13
};

const uint8_t toolCats[] PROGMEM        = { 0, 0, 0, 0, 0, 1, 1, 1, 1, 1, 2, 2, 2, 2 };
const uint8_t toolInputCounts[] PROGMEM = { 2, 2, 1, 1, 2, 2, 2, 2, 2, 2, 6, 2, 2, 3 };

// 3. Unit Strings
const char u_mm[]   PROGMEM = "MM";
const char u_cm[]   PROGMEM = "CM";
const char u_m[]    PROGMEM = "M";
const char u_km[]   PROGMEM = "KM";
const char u_s[]    PROGMEM = "S";
const char u_h[]    PROGMEM = "H";
const char u_kg[]   PROGMEM = "KG";
const char u_g[]    PROGMEM = "G";
const char u_m3[]   PROGMEM = "M^3";
const char u_cm3[]  PROGMEM = "CM^3";

const char u_ms[]   PROGMEM = "M/S";
const char u_kmh[]  PROGMEM = "KM/H";
const char u_kgm3[] PROGMEM = "KG/M^3";
const char u_gcm3[] PROGMEM = "G/CM^3";

const char* const group_geo[] PROGMEM = { u_mm, u_cm, u_m };
const char* const group_spd[] PROGMEM = { u_ms, u_kmh };
const char* const group_den[] PROGMEM = { u_kgm3, u_gcm3 };

// Tool -> Unit Group: 0=Geo, 1=Speed, 2=Density, 3=None/Fixed
const uint8_t toolUnitGroup[] PROGMEM = {
  0, 0, 0, 0, 0,
  1, 3, 2, 3, 3,
  3, 3, 3, 3
};
const uint8_t groupSizes[] PROGMEM = { 3, 2, 2, 0 };
const char* const* const unitGroups[] PROGMEM = { group_geo, group_spd, group_den };

// 4. Input Prompts
const char p_r[]   PROGMEM = "RADIUS R ";
const char p_h[]   PROGMEM = "HEIGHT H ";
const char p_a[]   PROGMEM = "SIDE A ";
const char p_b[]   PROGMEM = "SIDE B ";
const char p_s[]   PROGMEM = "DIST. S ";
const char p_t[]   PROGMEM = "TIME T ";
const char p_R[]   PROGMEM = "RES. R [OHM]:";
const char p_I[]   PROGMEM = "CURR. I [A]:";
const char p_m[]   PROGMEM = "MASS M ";
const char p_V[]   PROGMEM = "VOL. V ";
const char p_F[]   PROGMEM = "FORCE F [N]:";
const char p_w[]   PROGMEM = "DIST. S [M]:";
const char p_kg[]  PROGMEM = "MASS M [KG]:";
const char p_v[]   PROGMEM = "SPD V [M/S]:";
const char p_pct[] PROGMEM = "PERCENT X%:";
const char p_Y[]   PROGMEM = "OF VALUE Y:";
const char p_num[] PROGMEM = "NUMERATOR:";
const char p_den[] PROGMEM = "DENOMINATOR:";
const char p_qa[]  PROGMEM = "EQ: A =";
const char p_qb[]  PROGMEM = "EQ: B =";
const char p_qc[]  PROGMEM = "EQ: C =";

const char* const prompts_0[]  PROGMEM = { p_r, p_h };
const char* const prompts_1[]  PROGMEM = { p_a, p_b };
const char* const prompts_2[]  PROGMEM = { p_r };
const char* const prompts_3[]  PROGMEM = { p_r };
const char* const prompts_4[]  PROGMEM = { p_a, p_b };
const char* const prompts_5[]  PROGMEM = { p_s, p_t };
const char* const prompts_6[]  PROGMEM = { p_R, p_I };
const char* const prompts_7[]  PROGMEM = { p_m, p_V };
const char* const prompts_8[]  PROGMEM = { p_F, p_w };
const char* const prompts_9[]  PROGMEM = { p_kg, p_v };
const char* const prompts_10[] PROGMEM = { p_a, p_b, p_h, p_a, p_b, p_h };
const char* const prompts_11[] PROGMEM = { p_pct, p_Y };
const char* const prompts_12[] PROGMEM = { p_num, p_den };
const char* const prompts_13[] PROGMEM = { p_qa, p_qb, p_qc };

const char* const* const toolPrompts[] PROGMEM = {
  prompts_0, prompts_1, prompts_2, prompts_3, prompts_4,
  prompts_5, prompts_6, prompts_7, prompts_8, prompts_9,
  prompts_10, prompts_11, prompts_12, prompts_13
};

// 5. Result Labels (PROGMEM lookup saves Flash & SRAM)
const char r_vol[]  PROGMEM = "VOL V =";
const char r_hyp[]  PROGMEM = "SIDE C=";
const char r_area[] PROGMEM = "AREA A=";
const char r_spd[]  PROGMEM = "SPD V =";
const char r_volt[] PROGMEM = "VOLT U=";
const char r_dens[] PROGMEM = "DENS P=";
const char r_work[] PROGMEM = "WORK W=";
const char r_engy[] PROGMEM = "ENGY E=";
const char r_res[]  PROGMEM = "RES =";
const char r_dec[]  PROGMEM = "DEC =";

const char* const resultLabels[] PROGMEM = {
  r_vol, r_hyp, r_area, r_vol, r_area,
  r_spd, r_volt, r_dens, r_work, r_engy,
  r_res, r_res, r_dec, r_res
};

#endif
