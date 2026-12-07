/*
 * =========================================================================================
 * TINY ARC BUDDY - TETRIS EDITION (8 MHz & 16 MHz Smooth, Wall-Kick & Soft-Drop)
 * =========================================================================================
 * Copyright (c) 2026 Andreas Kucher - MIT License
 *
 * Controls:
 *   LEFT         = Move Left
 *   RIGHT        = Move Right
 *   FIRE         = Rotate (with wall-kick)
 *   LEFT + RIGHT = Fast Drop
 * =========================================================================================
 */

#include <TinyArcBuddy.h>
#include "shapes.h"

// ==============================================================================
// ZONE 1: THE GAME RULES (Modify These!)
// ==============================================================================
#define OWNER_NAME        "ANNA"
#define BUILD_DATE        "25.04.2026"
#define EVENT_LINE1       "GIRLS' DAY"
#define EVENT_LINE2       "@ HTL KAINDORF"

#define STARTING_SPEED    750   // Milliseconds between drops
#define SPEED_UP_AMOUNT   50    // Faster per level
#define POINTS_PER_LINE   100
#define POINTS_MULTIPLIER 50

// --- Music Studio ---
const int levelUpMelody[] PROGMEM  = { 440, 554, 659, 880 };
const int levelUpTempo[]  PROGMEM  = { 100, 100, 100, 300 };

const int gameOverMelody[] PROGMEM = { 300, 250, 200, 150 };
const int gameOverTempo[]  PROGMEM = { 300, 300, 300, 600 };

// ==============================================================================
// ZONE 2: THE ENGINE
// ==============================================================================
uint8_t gameState = 0;
int highScore = 0;
int score = 0;
int linesCleared = 0;
int level = 1;

uint16_t board[16];
int pieceX = 3, pieceY = 0;
int pieceType = 0, pieceRot = 0;
int nextPiece = 0;
bool needsRedraw = true;

unsigned long lastDropTime = 0;
unsigned long lastMoveTime = 0;
bool leftWasPressed = false;
bool rightWasPressed = false;
bool fireWasPressed = false;

bool checkCollision(int tryX, int tryY, int tryRot, int type) {
  uint16_t shape = pgm_read_word(&shapes[type][tryRot]);
  for (int r = 0; r < 4; r++) {
    for (int c = 0; c < 4; c++) {
      if ((shape >> ((3 - r) * 4 + (3 - c))) & 1) {
        int bx = tryX + c;
        int by = tryY + r;
        if (bx < 0 || bx >= 10 || by >= 16) return true;
        if (by >= 0 && bitRead(board[by], bx)) return true;
      }
    }
  }
  return false;
}

void renderUI() {
  drawString(2, 1, "SCORE");
  drawInt(2, 2, score, 2);
  drawString(2, 5, "LEVEL");
  drawInt(2, 6, level, 1);
  drawString(92, 1, "NEXT");
}

void drawNextPiece() {
  uint16_t shape = pgm_read_word(&shapes[nextPiece][0]);
  for (int p = 1; p < 3; p++) {
    oledBeginData(92, (uint8_t)(p + 1));
    for (int c = 0; c < 4; c++) {
      uint8_t data = 0x00;
      if ((shape >> ((3 - (p * 2 - 2)) * 4 + (3 - c))) & 1) data |= 0x07;
      if ((shape >> ((3 - (p * 2 - 1)) * 4 + (3 - c))) & 1) data |= 0x70;
      i2cWrite(data); i2cWrite(data); i2cWrite(data); i2cWrite(0x00);
    }
    oledEndData();
  }
}

void renderPlayfield() {
  int ghostY = pieceY;
  while (!checkCollision(pieceX, ghostY + 1, pieceRot, pieceType)) ghostY++;
  uint16_t shape = pgm_read_word(&shapes[pieceType][pieceRot]);

  for (uint8_t p = 0; p < 8; p++) {
    oledBeginData(42, p);
    i2cWrite(0xFF); i2cWrite(0xFF); // Left wall

    for (uint8_t c = 0; c < 10; c++) {
      bool topOcc = bitRead(board[p * 2], c);
      bool botOcc = bitRead(board[p * 2 + 1], c);
      bool topGho = false, botGho = false;

      int prTop = p * 2 - pieceY;
      int prBot = (p * 2 + 1) - pieceY;
      int grTop = p * 2 - ghostY;
      int grBot = (p * 2 + 1) - ghostY;

      if (prTop >= 0 && prTop < 4 && c >= pieceX && c < pieceX + 4 && ((shape >> ((3 - prTop) * 4 + (3 - (c - pieceX)))) & 1)) topOcc = true;
      if (prBot >= 0 && prBot < 4 && c >= pieceX && c < pieceX + 4 && ((shape >> ((3 - prBot) * 4 + (3 - (c - pieceX)))) & 1)) botOcc = true;

      if (grTop >= 0 && grTop < 4 && c >= pieceX && c < pieceX + 4 && ((shape >> ((3 - grTop) * 4 + (3 - (c - pieceX)))) & 1)) topGho = true;
      if (grBot >= 0 && grBot < 4 && c >= pieceX && c < pieceX + 4 && ((shape >> ((3 - grBot) * 4 + (3 - (c - pieceX)))) & 1)) botGho = true;

      uint8_t data = 0x00;
      if (topOcc) data |= 0x07; else if (topGho) data |= 0x05;
      if (botOcc) data |= 0x70; else if (botGho) data |= 0x50;

      i2cWrite(data); i2cWrite(data); i2cWrite(data); i2cWrite(0x00);
    }

    i2cWrite(0xFF); i2cWrite(0xFF); // Right wall
    oledEndData();
  }
}

void lockPiece() {
  uint16_t shape = pgm_read_word(&shapes[pieceType][pieceRot]);
  for (int r = 0; r < 4; r++) {
    for (int c = 0; c < 4; c++) {
      if ((shape >> ((3 - r) * 4 + (3 - c))) & 1) {
        if (pieceY + r >= 0) bitSet(board[pieceY + r], pieceX + c);
      }
    }
  }

  int linesNow = 0;
  for (int r = 15; r >= 0; r--) {
    bool full = true;
    for (int c = 0; c < 10; c++) {
      if (!bitRead(board[r], c)) { full = false; break; }
    }
    if (full) {
      linesNow++;
      for (int i = r; i > 0; i--) board[i] = board[i - 1];
      board[0] = 0;
      r++;
    }
  }

  if (linesNow > 0) {
    beep(1500, 80);
    linesCleared += linesNow;
    score += (POINTS_PER_LINE * linesNow) + (POINTS_MULTIPLIER * linesNow * linesNow);
    if (linesCleared >= level * 10) {
      level++;
      playMelody(levelUpMelody, levelUpTempo, 4);
    }
    renderUI();
  } else {
    beep(400, 18);
  }

  pieceX = 3; pieceY = 0; pieceRot = 0;
  pieceType = nextPiece;
  nextPiece = (int)random(7);
  drawNextPiece();
  needsRedraw = true;

  if (checkCollision(pieceX, pieceY, pieceRot, pieceType)) {
    gameState = 3;
  }
}

void setup() {
  buddyInit();
  highScore = loadHighScore(APP_ID_TETRIS);
}

void loop() {
  unsigned long currentMillis = millis();

  // STATE 0: SPLASH
  if (gameState == 0) {
    showSplash("TETRIS", 2500);
    gameState = 1;
  }

  // STATE 1: CREDITS & HIGH SCORE
  if (gameState == 1) {
    showCredits(EVENT_LINE1, EVENT_LINE2, OWNER_NAME, BUILD_DATE, highScore);
    waitForFire();
    randomSeed(micros());

    score = 0; linesCleared = 0; level = 1;
    for (int i = 0; i < 16; i++) board[i] = 0;

    pieceType = (int)random(7);
    nextPiece = (int)random(7);
    pieceX = 3; pieceY = 0; pieceRot = 0;

    oledClear();
    renderUI();
    drawNextPiece();
    needsRedraw = true;
    lastDropTime = millis();
    lastMoveTime = millis();
    gameState = 2;
  }

  // STATE 2: PLAYING
  if (gameState == 2) {
    bool leftNow = readLeft();
    bool rightNow = readRight();
    bool softDrop = leftNow && rightNow;

    if (!softDrop) {
      if (leftNow && (!leftWasPressed || currentMillis - lastMoveTime > 140)) {
        if (!checkCollision(pieceX - 1, pieceY, pieceRot, pieceType)) {
          pieceX--;
          beep(800, 5);
          needsRedraw = true;
        }
        lastMoveTime = currentMillis;
      }
      if (rightNow && (!rightWasPressed || currentMillis - lastMoveTime > 140)) {
        if (!checkCollision(pieceX + 1, pieceY, pieceRot, pieceType)) {
          pieceX++;
          beep(800, 5);
          needsRedraw = true;
        }
        lastMoveTime = currentMillis;
      }
    }
    leftWasPressed = leftNow;
    rightWasPressed = rightNow;

    bool fireNow = readFire();
    if (fireNow && !fireWasPressed) {
      int newRot = (pieceRot + 1) & 0x03;
      // Basic wall-kick: try center, then -1, then +1
      int kicks[3] = { 0, -1, 1 };
      for (uint8_t k = 0; k < 3; k++) {
        if (!checkCollision(pieceX + kicks[k], pieceY, newRot, pieceType)) {
          pieceX += kicks[k];
          pieceRot = newRot;
          beep(1200, 5);
          needsRedraw = true;
          break;
        }
      }
    }
    fireWasPressed = fireNow;

    int currentDropSpeed = STARTING_SPEED - ((level - 1) * SPEED_UP_AMOUNT);
    if (currentDropSpeed < 100) currentDropSpeed = 100;
    if (softDrop) currentDropSpeed = 60;

    if (currentMillis - lastDropTime >= (unsigned long)currentDropSpeed) {
      if (!checkCollision(pieceX, pieceY + 1, pieceRot, pieceType)) {
        pieceY++;
        needsRedraw = true;
      } else {
        lockPiece();
      }
      lastDropTime = currentMillis;
    }

    if (needsRedraw && gameState == 2) {
      renderPlayfield();
      needsRedraw = false;
    }
  }

  // STATE 3: GAME OVER
  if (gameState == 3) {
    if (score > highScore) {
      highScore = score;
      saveHighScore(APP_ID_TETRIS, highScore);
    }

    oledClear();
    drawStringCentered(2, "GAME OVER");
    drawString(30, 4, "SCORE:");
    drawInt(72, 4, score);

    playMelody(gameOverMelody, gameOverTempo, 4);
    delay(600);
    drawStringCentered(6, "> PRESS FIRE <");
    waitForFire();
    gameState = 1;
  }
}
