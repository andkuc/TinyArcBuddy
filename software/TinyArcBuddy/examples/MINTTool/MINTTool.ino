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
  char buf[8];
  itoa(val, buf, 10);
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
  }

  // STATE 1: CREDITS
  if (appState == 1) {
    showCredits(EVENT_LINE1, EVENT_LINE2, OWNER_NAME, BUILD_DATE, -1, "> PRESS FIRE <");
    waitForFire();
    appState = 2;
    needsRedraw = true;
    oledClear();
  }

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

    if (readLeft() && !leftWasPressed) {
      activeCat = (activeCat > 0) ? activeCat - 1 : 2;
      beep(1000, 18); needsRedraw = true;
    }
    leftWasPressed = readLeft();

    if (readRight() && !rightWasPressed) {
      activeCat = (activeCat < 2) ? activeCat + 1 : 0;
      beep(1000, 18); needsRedraw = true;
    }
    rightWasPressed = readRight();

    if (readFire() && !fireWasPressed) {
      beep(1500, 40);
      for (int i = 0; i < 14; i++) {
        if (pgm_read_byte(&toolCats[i]) == (uint8_t)activeCat) { activeTool = i; break; }
      }
      appState = 3; needsRedraw = true; oledClear(); delay(180);
    }
    fireWasPressed = readFire();
  }

  // STATE 3: TOOL SELECT
  if (appState == 3) {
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

    if (readLeft() && !leftWasPressed) {
      do { activeTool = (activeTool > 0) ? activeTool - 1 : 13; }
      while (pgm_read_byte(&toolCats[activeTool]) != (uint8_t)activeCat);
      beep(1000, 18); needsRedraw = true;
    }
    leftWasPressed = readLeft();

    if (readRight() && !rightWasPressed) {
      do { activeTool = (activeTool < 13) ? activeTool + 1 : 0; }
      while (pgm_read_byte(&toolCats[activeTool]) != (uint8_t)activeCat);
      beep(1000, 18); needsRedraw = true;
    }
    rightWasPressed = readRight();

    if (readFire() && !fireWasPressed) {
      beep(2000, 40);
      activeUnitGroup = pgm_read_byte(&toolUnitGroup[activeTool]);
      for (uint8_t i = 0; i < 6; i++) inputVals[i] = 0;

      if (activeUnitGroup == 3) {
        inputStep = 0; currentInput = 0; appState = 5;
      } else {
        selectedUnitIdx = 0; appState = 4;
      }
      needsRedraw = true; oledClear(); delay(180);
    }
    fireWasPressed = readFire();
  }

  // STATE 4: UNIT SELECTION
  if (appState == 4) {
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
    if (readLeft() && !leftWasPressed) {
      selectedUnitIdx = (selectedUnitIdx > 0) ? selectedUnitIdx - 1 : gSize - 1;
      beep(1000, 18); needsRedraw = true;
    }
    leftWasPressed = readLeft();

    if (readRight() && !rightWasPressed) {
      selectedUnitIdx = (selectedUnitIdx < gSize - 1) ? selectedUnitIdx + 1 : 0;
      beep(1000, 18); needsRedraw = true;
    }
    rightWasPressed = readRight();

    if (readFire() && !fireWasPressed) {
      beep(2000, 40);
      inputStep = 0; currentInput = 0;
      appState = 5; needsRedraw = true; oledClear(); delay(180);
    }
    fireWasPressed = readFire();
  }

  // STATE 5: NUMBER INPUT ENGINE
  if (appState == 5) {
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
        char buf[8];
        itoa(currentInput, buf, 10);
        drawString(bx, 5, buf); bx += (uint8_t)(strlen(buf) * 6);
        drawChar(bx, 5, ']'); bx += 6;
        clearRestOfLine(bx, 5);
      }
      needsRedraw = false;
    }

    int minVal = allowNegativeInput() ? -250 : 0;
    const int maxVal = 250;

    if (readLeft()) {
      if (!leftWasPressed) {
        if (currentInput > minVal) currentInput--;
        lastMoveTime = currentMillis; beep(800, 5); needsRedraw = true;
      } else if (currentMillis - lastMoveTime > 300) {
        currentInput -= 5;
        if (currentInput < minVal) currentInput = minVal;
        delay(40); beep(800, 5); needsRedraw = true;
      }
    }
    leftWasPressed = readLeft();

    if (readRight()) {
      if (!rightWasPressed) {
        if (currentInput < maxVal) currentInput++;
        lastMoveTime = currentMillis; beep(1200, 5); needsRedraw = true;
      } else if (currentMillis - lastMoveTime > 300) {
        currentInput += 5;
        if (currentInput > maxVal) currentInput = maxVal;
        delay(40); beep(1200, 5); needsRedraw = true;
      }
    }
    rightWasPressed = readRight();

    if (readFire() && !fireWasPressed) {
      beep(2000, 40);
      inputVals[inputStep] = currentInput;
      inputStep++;
      currentInput = 0;
      needsRedraw = true;
      delay(180);

      if (inputStep >= pgm_read_byte(&toolInputCounts[activeTool])) {
        appState = 6;
        oledClear();
      }
    }
    fireWasPressed = readFire();
  }

  // STATE 6: RESULT
  if (appState == 6) {
    if (needsRedraw) {
      drawStringCentered(0, "--- RESULT ---");
      long res1 = 0, res2 = 0;
      bool hasRes2 = false, error = false;

      if (activeTool == 0) {
        res1 = 314L * inputVals[0] * inputVals[0] * inputVals[1];
        drawString(4, 3, "VOL V =");
      } else if (activeTool == 1) {
        long sqSum = (long)inputVals[0] * inputVals[0] + (long)inputVals[1] * inputVals[1];
        res1 = isqrt(sqSum * 10000L);
        drawString(4, 3, "SIDE C=");
      } else if (activeTool == 2) {
        res1 = 314L * inputVals[0] * inputVals[0];
        drawString(4, 3, "AREA A=");
      } else if (activeTool == 3) {
        res1 = 419L * inputVals[0] * inputVals[0] * inputVals[0];
        drawString(4, 3, "VOL V =");
      } else if (activeTool == 4) {
        res1 = (long)inputVals[0] * inputVals[1] * 100L;
        drawString(4, 3, "AREA A=");
      } else if (activeTool == 5) {
        if (inputVals[1] == 0) error = true;
        else res1 = ((long)inputVals[0] * 100L) / inputVals[1];
        drawString(4, 3, "SPD V =");
      } else if (activeTool == 6) {
        res1 = (long)inputVals[0] * inputVals[1] * 100L;
        drawString(4, 3, "VOLT U=");
      } else if (activeTool == 7) {
        if (inputVals[1] == 0) error = true;
        else res1 = ((long)inputVals[0] * 100L) / inputVals[1];
        drawString(4, 3, "DENS P=");
      } else if (activeTool == 8) {
        res1 = (long)inputVals[0] * inputVals[1] * 100L;
        drawString(4, 3, "WORK W=");
      } else if (activeTool == 9) {
        res1 = 50L * inputVals[0] * inputVals[1] * inputVals[1];
        drawString(4, 3, "ENGY E=");
      } else if (activeTool == 10) {
        long D = (long)inputVals[0] * inputVals[4] - (long)inputVals[3] * inputVals[1];
        if (D == 0) error = true;
        else {
          long Dx = (long)inputVals[2] * inputVals[4] - (long)inputVals[5] * inputVals[1];
          long Dy = (long)inputVals[0] * inputVals[5] - (long)inputVals[3] * inputVals[2];
          res1 = (Dx * 100L) / D;
          res2 = (Dy * 100L) / D;
          hasRes2 = true;
          drawString(10, 2, "X =");
          drawString(10, 4, "Y =");
        }
      } else if (activeTool == 11) {
        res1 = (long)inputVals[0] * inputVals[1];
        drawString(4, 3, "RES =");
      } else if (activeTool == 12) {
        if (inputVals[1] == 0) error = true;
        else res1 = ((long)inputVals[0] * 100L) / inputVals[1];
        drawString(4, 3, "DEC =");
      } else if (activeTool == 13) {
        long disc = (long)inputVals[1] * inputVals[1] - (4L * inputVals[0] * inputVals[2]);
        if (disc < 0 || inputVals[0] == 0) error = true;
        else {
          long root = isqrt(disc * 10000L);
          res1 = ((-inputVals[1] * 100L) + root) / (2L * inputVals[0]);
          res2 = ((-inputVals[1] * 100L) - root) / (2L * inputVals[0]);
          hasRes2 = true;
          drawString(10, 2, "X1 =");
          drawString(10, 4, "X2 =");
        }
      }

      if (error) {
        drawStringCentered(3, "MATH ERROR!");
        drawStringCentered(4, "(DIV ZERO/NEG)");
      } else if (hasRes2) {
        drawFixedPoint2(40, 2, res1);
        drawFixedPoint2(40, 4, res2);
      } else {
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
          if (activeTool == 6) drawString(10, 5, "UNIT: V (VOLT)");
          if (activeTool == 8 || activeTool == 9) drawString(10, 5, "UNIT: J (JOULE)");
        }
      }

      drawStringCentered(7, "> FIRE TO MENU <");
      needsRedraw = false;
    }

    if (readFire()) {
      beep(1000, 40);
      appState = 2;
      needsRedraw = true;
      oledClear();
      while (readFire()) { delay(10); }
    }
  }
}
