/*
 * =========================================================================================
 * TINY ARC BUDDY - MINT TOOL (Geometry, Physics & Algebra Pocket Engine)
 * =========================================================================================
 * Copyright (c) 2026 Andreas Kucher - MIT License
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
// ZONE 2: THE ENGINE
// ==============================================================================
uint8_t appState = 0;
bool needsRedraw = true;

int activeCat = 0;
int activeTool = 0;
int activeUnitGroup = 0;
int selectedUnitIdx = 0;

int inputVals[6];
int currentInput = 0;
int inputStep = 0;

unsigned long lastMoveTime = 0;
bool leftWasPressed = false;
bool rightWasPressed = false;
bool fireWasPressed = false;

long isqrt(long n) {
  if (n <= 0) return 0;
  long root = 0;
  long bit = 1L << 30;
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
  return root;
}

void drawEqElem(uint8_t& x, uint8_t page, int val, bool isActive, char varName) {
  drawChar(x, page, isActive ? '[' : ' '); x += 6;
  char buf[12];
  ltoa((long)val, buf, 10);
  drawString(x, page, buf);
  x += (uint8_t)(strlen(buf) * 6);
  drawChar(x, page, isActive ? ']' : ' '); x += 6;
  if (varName != ' ') {
    drawChar(x, page, varName);
    x += 6;
  }
}

// Returns the input unit label for the current tool & input step
const char* getInputUnitPGM() {
  if (activeUnitGroup == 0) {
    // Geometry: mm / cm / m
    const char* const* gArray = (const char* const*)pgm_read_word(&unitGroups[0]);
    return (const char*)pgm_read_word(&gArray[selectedUnitIdx]);
  }
  if (activeUnitGroup == 1) {
    // Speed: m/s -> [m],[s] | km/h -> [km],[h]
    return (selectedUnitIdx == 0)
             ? (inputStep == 0 ? u_m : u_s)
             : (inputStep == 0 ? u_km : u_h);
  }
  if (activeUnitGroup == 2) {
    // Density: kg/m3 -> [kg],[m3] | g/cm3 -> [g],[cm3]
    return (selectedUnitIdx == 0)
             ? (inputStep == 0 ? u_kg : u_m3)
             : (inputStep == 0 ? u_g : u_cm3);
  }
  return NULL;
}

bool allowNegativeInput() {
  // Algebra tools (10..13) allow negative numbers; Geometry & Physics require >= 0
  return activeCat == 2;
}

void waitFireRelease() {
  delay(20);
  while (readFire()) { delay(10); }
  delay(20);
  fireWasPressed = false;
}

void setup() {
  buddyInit();
}

void loop() {
  unsigned long currentMillis = millis();

  // STATE 0: SPLASH
  if (appState == 0) {
    showSplash("MINT TOOL", 2500);
    appState = 1;
    needsRedraw = true;
    oledClear();
    return;
  }

  // STATE 1: CREDITS
  if (appState == 1) {
    showCredits(EVENT_LINE1, EVENT_LINE2, OWNER_NAME, BUILD_DATE, -1, "> PRESS FIRE <");
    waitForFire();
    fireWasPressed = false;
    leftWasPressed = false;
    rightWasPressed = false;
    appState = 2;
    needsRedraw = true;
    oledClear();
    return;
  }

  // Sample all 3 buttons ONCE per loop (prevents missed edges!)
  bool leftNow = readLeft();
  bool rightNow = readRight();
  bool fireNow = readFire();

  // STATE 2: CATEGORY MENU
  if (appState == 2) {
    if (needsRedraw) {
      drawString(8, 1, "SELECT CATEGORY:");
      const char* catStr = (const char*)pgm_read_word(&catStrings[activeCat]);
      uint8_t x = 14;
      drawStringPGM(x, 4, catStr);
      x += (uint8_t)(strlen_P(catStr) * 6);
      clearRestOfLine(x, 4);
      drawStringCentered(7, "< L/R   FIRE >");
      needsRedraw = false;
    }

    if (leftNow && !leftWasPressed) {
      activeCat = (activeCat > 0) ? activeCat - 1 : 2;
      beep(1000, 18); needsRedraw = true;
    }
    if (rightNow && !rightWasPressed) {
      activeCat = (activeCat < 2) ? activeCat + 1 : 0;
      beep(1000, 18); needsRedraw = true;
    }
    if (fireNow && !fireWasPressed) {
      beep(1500, 40);
      for (int i = 0; i < 14; i++) {
        if (pgm_read_byte(&toolCats[i]) == (uint8_t)activeCat) { activeTool = i; break; }
      }
      appState = 3; needsRedraw = true; oledClear();
      waitFireRelease();
      return;
    }
  }

  // STATE 3: TOOL SELECT
  else if (appState == 3) {
    if (needsRedraw) {
      drawString(8, 1, "SELECT TOOL:");
      const char* toolStr = (const char*)pgm_read_word(&toolStrings[activeTool]);
      uint8_t x = 8;
      drawStringPGM(x, 4, toolStr);
      x += (uint8_t)(strlen_P(toolStr) * 6);
      clearRestOfLine(x, 4);
      drawStringCentered(7, "< L/R   FIRE >");
      needsRedraw = false;
    }

    if (leftNow && !leftWasPressed) {
      do { activeTool = (activeTool > 0) ? activeTool - 1 : 13; }
      while (pgm_read_byte(&toolCats[activeTool]) != (uint8_t)activeCat);
      beep(1000, 18); needsRedraw = true;
    }
    if (rightNow && !rightWasPressed) {
      do { activeTool = (activeTool < 13) ? activeTool + 1 : 0; }
      while (pgm_read_byte(&toolCats[activeTool]) != (uint8_t)activeCat);
      beep(1000, 18); needsRedraw = true;
    }
    if (fireNow && !fireWasPressed) {
      beep(2000, 40);
      activeUnitGroup = pgm_read_byte(&toolUnitGroup[activeTool]);
      for (uint8_t i = 0; i < 6; i++) inputVals[i] = 0;

      if (activeUnitGroup == 3) {
        inputStep = 0; currentInput = 0; appState = 5;
      } else {
        selectedUnitIdx = 0; appState = 4;
      }
      needsRedraw = true; oledClear();
      waitFireRelease();
      return;
    }
  }

  // STATE 4: UNIT SELECTION
  else if (appState == 4) {
    if (needsRedraw) {
      drawString(10, 1, "SELECT UNIT:");
      const char* const* gArray = (const char* const*)pgm_read_word(&unitGroups[activeUnitGroup]);
      const char* uStr = (const char*)pgm_read_word(&gArray[selectedUnitIdx]);

      drawChar(36, 4, '[');
      uint8_t uX = 42;
      drawStringPGM(uX, 4, uStr);
      uX += (uint8_t)(strlen_P(uStr) * 6);
      drawChar(uX, 4, ']'); uX += 6;
      clearRestOfLine(uX, 4);
      needsRedraw = false;
    }

    uint8_t gSize = pgm_read_byte(&groupSizes[activeUnitGroup]);
    if (leftNow && !leftWasPressed) {
      selectedUnitIdx = (selectedUnitIdx > 0) ? selectedUnitIdx - 1 : gSize - 1;
      beep(1000, 18); needsRedraw = true;
    }
    if (rightNow && !rightWasPressed) {
      selectedUnitIdx = (selectedUnitIdx < gSize - 1) ? selectedUnitIdx + 1 : 0;
      beep(1000, 18); needsRedraw = true;
    }
    if (fireNow && !fireWasPressed) {
      beep(2000, 40);
      inputStep = 0; currentInput = 0;
      appState = 5; needsRedraw = true; oledClear();
      waitFireRelease();
      return;
    }
  }

  // STATE 5: NUMBER INPUT ENGINE
  else if (appState == 5) {
    if (needsRedraw) {
      if (activeTool == 10) {
        drawString(8, 0, "2X2 LINEAR SYS:");

        uint8_t cx = 2;
        drawEqElem(cx, 3, (inputStep == 0 ? currentInput : inputVals[0]), inputStep == 0, 'X');
        drawChar(cx, 3, '+'); cx += 6;
        drawEqElem(cx, 3, (inputStep == 1 ? currentInput : inputVals[1]), inputStep == 1, 'Y');
        drawChar(cx, 3, '='); cx += 6;
        drawEqElem(cx, 3, (inputStep == 2 ? currentInput : inputVals[2]), inputStep == 2, ' ');
        clearRestOfLine(cx, 3);

        cx = 2;
        drawEqElem(cx, 5, (inputStep == 3 ? currentInput : inputVals[3]), inputStep == 3, 'X');
        drawChar(cx, 5, '+'); cx += 6;
        drawEqElem(cx, 5, (inputStep == 4 ? currentInput : inputVals[4]), inputStep == 4, 'Y');
        drawChar(cx, 5, '='); cx += 6;
        drawEqElem(cx, 5, (inputStep == 5 ? currentInput : inputVals[5]), inputStep == 5, ' ');
        clearRestOfLine(cx, 5);
      } else {
        const char* const* promptList = (const char* const*)pgm_read_word(&toolPrompts[activeTool]);
        const char* activePrompt = (const char*)pgm_read_word(&promptList[inputStep]);
        drawString(8, 1, "ENTER VALUE:");

        uint8_t px = 6;
        drawStringPGM(px, 3, activePrompt);
        px += (uint8_t)(strlen_P(activePrompt) * 6);

        const char* uStr = getInputUnitPGM();
        if (uStr != NULL) {
          drawChar(px, 3, '['); px += 6;
          drawStringPGM(px, 3, uStr);
          px += (uint8_t)(strlen_P(uStr) * 6);
          drawChar(px, 3, ']'); px += 6;
        }
        clearRestOfLine(px, 3);

        uint8_t bx = 24;
        drawChar(bx, 5, '['); bx += 6;
        char buf[12];
        ltoa((long)currentInput, buf, 10);
        drawString(bx, 5, buf); bx += (uint8_t)(strlen(buf) * 6);
        drawChar(bx, 5, ']'); bx += 6;
        clearRestOfLine(bx, 5);
      }
      needsRedraw = false;
    }

    int minVal = allowNegativeInput() ? -250 : 0;
    const int maxVal = 250;

    if (leftNow) {
      if (!leftWasPressed) {
        if (currentInput > minVal) currentInput--;
        lastMoveTime = currentMillis; beep(800, 5); needsRedraw = true;
      } else if (currentMillis - lastMoveTime > 300) {
        currentInput -= 5;
        if (currentInput < minVal) currentInput = minVal;
        delay(40); beep(800, 5); needsRedraw = true;
      }
    }

    if (rightNow) {
      if (!rightWasPressed) {
        if (currentInput < maxVal) currentInput++;
        lastMoveTime = currentMillis; beep(1200, 5); needsRedraw = true;
      } else if (currentMillis - lastMoveTime > 300) {
        currentInput += 5;
        if (currentInput > maxVal) currentInput = maxVal;
        delay(40); beep(1200, 5); needsRedraw = true;
      }
    }

    if (fireNow && !fireWasPressed) {
      beep(2000, 40);
      inputVals[inputStep] = currentInput;
      inputStep++;
      currentInput = 0;
      needsRedraw = true;

      if (inputStep >= pgm_read_byte(&toolInputCounts[activeTool])) {
        appState = 6;
        oledClear();
      }
      waitFireRelease();
      return;
    }
  }

  // STATE 6: RESULT
  else if (appState == 6) {
    if (needsRedraw) {
      drawStringCentered(0, "--- RESULT ---");
      long res1 = 0, res2 = 0;
      bool hasRes2 = false, error = false;
      long v0 = inputVals[0], v1 = inputVals[1], v2 = inputVals[2];

      switch (activeTool) {
        case 0:  res1 = 314L * v0 * v0 * v1; break;
        case 1:  res1 = isqrt((v0 * v0 + v1 * v1) * 10000L); break;
        case 2:  res1 = 314L * v0 * v0; break;
        case 3:  res1 = 419L * v0 * v0 * v0; break;
        case 4:
        case 6:
        case 8:  res1 = v0 * v1 * 100L; break;
        case 5:
        case 7:
        case 12:
          if (v1 == 0) error = true;
          else res1 = (v0 * 100L) / v1;
          break;
        case 9:  res1 = 50L * v0 * v1 * v1; break;
        case 10: {
          long D = v0 * inputVals[4] - (long)inputVals[3] * v1;
          if (D == 0) error = true;
          else {
            long Dx = v2 * inputVals[4] - (long)inputVals[5] * v1;
            long Dy = v0 * inputVals[5] - (long)inputVals[3] * v2;
            res1 = (Dx * 100L) / D;
            res2 = (Dy * 100L) / D;
            hasRes2 = true;
            drawString(10, 2, "X =");
            drawString(10, 4, "Y =");
          }
          break;
        }
        case 11: res1 = v0 * v1; break;
        case 13: {
          long disc = v1 * v1 - (4L * v0 * v2);
          if (disc < 0 || v0 == 0) error = true;
          else {
            long root = isqrt(disc * 10000L);
            res1 = ((-v1 * 100L) + root) / (2L * v0);
            res2 = ((-v1 * 100L) - root) / (2L * v0);
            hasRes2 = true;
            drawString(10, 2, "X1 =");
            drawString(10, 4, "X2 =");
          }
          break;
        }
      }

      if (error) {
        drawStringCentered(3, "MATH ERROR!");
        drawStringCentered(4, "(DIV ZERO/NEG)");
      } else if (hasRes2) {
        drawFixedPoint2(40, 2, res1);
        drawFixedPoint2(40, 4, res2);
      } else {
        drawStringPGM(4, 3, (const char*)pgm_read_word(&resultLabels[activeTool]));
        drawFixedPoint2(50, 3, res1);
        if (activeUnitGroup != 3) {
          const char* const* gArray = (const char* const*)pgm_read_word(&unitGroups[activeUnitGroup]);
          const char* uStr = (const char*)pgm_read_word(&gArray[selectedUnitIdx]);
          drawString(10, 5, "UNIT: ");
          uint8_t ux = 46;
          drawStringPGM(ux, 5, uStr);
          ux += (uint8_t)(strlen_P(uStr) * 6);
          if (activeTool == 0 || activeTool == 3) drawString(ux, 5, "^3");
          if (activeTool == 2 || activeTool == 4) drawString(ux, 5, "^2");
        } else {
          if (activeTool == 6) drawString(10, 5, "UNIT: V");
          if (activeTool == 8 || activeTool == 9) drawString(10, 5, "UNIT: J");
        }
      }

      drawStringCentered(7, "> FIRE TO MENU <");
      needsRedraw = false;
    }

    if (fireNow && !fireWasPressed) {
      beep(1000, 40);
      appState = 2;
      needsRedraw = true;
      oledClear();
      waitFireRelease();
      return;
    }
  }

  leftWasPressed = leftNow;
  rightWasPressed = rightNow;
  fireWasPressed = fireNow;
  delay(15);
}
