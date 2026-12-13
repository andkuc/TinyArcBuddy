/*
 * =========================================================================================
 * TINY ARC BUDDY - TETRIS EDITION (8 MHz Smooth, Ghost Piece, Wall-Kick & Fast Drop)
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
const TabNote levelUpMelody[] PROGMEM = {
  { NOTE_A4, 100 }, { NOTE_CS5, 100 }, { NOTE_E5, 100 }, { NOTE_A5, 300 }
};

const TabNote gameOverMelody[] PROGMEM = {
  { NOTE_D4, 250 }, { NOTE_C4, 250 }, { NOTE_G3, 250 }, { NOTE_D3, 550 }
};

// ==============================================================================
// ZONE 2: THE ENGINE
// ==============================================================================
uint8_t gameState = 0;
int16_t highScore = 0;
int16_t score = 0;
int16_t linesCleared = 0;
int16_t level = 1;

uint16_t board[16];
int8_t pieceX = 3, pieceY = 0;
uint8_t pieceType = 0, pieceRot = 0;
uint8_t nextPiece = 0;
bool needsRedraw = true;

unsigned long lastDropTime = 0;

static bool checkCollision(int8_t tryX, int8_t tryY, uint8_t tryRot, uint8_t type) {
  uint16_t shape = pgm_read_word(&shapes[type][tryRot]);
  for (int8_t r = 0; r < 4; r++) {
    for (int8_t c = 0; c < 4; c++) {
      if ((shape >> ((3 - r) * 4 + (3 - c))) & 1) {
        int8_t bx = (int8_t)(tryX + c);
        int8_t by = (int8_t)(tryY + r);
        if (bx < 0 || bx >= 10 || by >= 16) return true;
        if (by >= 0 && bitRead(board[by], bx)) return true;
      }
    }
  }
  return false;
}

static void renderUI() {
  oledText(2, 1, F("SCORE"));
  oledNumber(2, 2, score, 2);
  oledText(2, 5, F("LEVEL"));
  oledNumber(2, 6, level, 1);
  oledText(92, 1, F("NEXT"));
}

static void drawNextPiece() {
  uint16_t shape = pgm_read_word(&shapes[nextPiece][0]);
  for (uint8_t r = 0; r < 2; r++) {
    oledStreamStart(92, (uint8_t)(r + 2));
    for (uint8_t c = 0; c < 4; c++) {
      uint8_t data = 0x00;
      if ((shape >> ((3 - (r * 2)) * 4 + (3 - c))) & 1)     data |= 0x07;
      if ((shape >> ((3 - (r * 2 + 1)) * 4 + (3 - c))) & 1) data |= 0x70;
      oledStreamByte(data);
      oledStreamByte(data);
      oledStreamByte(data);
      oledStreamByte(0x00);
    }
    oledStreamEnd();
  }
}

static void renderPlayfield() {
  int8_t ghostY = pieceY;
  while (!checkCollision(pieceX, (int8_t)(ghostY + 1), pieceRot, pieceType)) ghostY++;
  uint16_t shape = pgm_read_word(&shapes[pieceType][pieceRot]);

  for (uint8_t row = 0; row < 8; row++) {
    oledStreamStart(42, row);
    oledStreamByte(0xFF);
    oledStreamByte(0xFF); // Left wall

    for (uint8_t c = 0; c < 10; c++) {
      bool topOcc = bitRead(board[row * 2], c);
      bool botOcc = bitRead(board[row * 2 + 1], c);
      bool topGho = false, botGho = false;

      int8_t prTop = (int8_t)(row * 2 - pieceY);
      int8_t prBot = (int8_t)(row * 2 + 1 - pieceY);
      int8_t grTop = (int8_t)(row * 2 - ghostY);
      int8_t grBot = (int8_t)(row * 2 + 1 - ghostY);
      int8_t pc    = (int8_t)(c - pieceX);

      if (pc >= 0 && pc < 4) {
        if (prTop >= 0 && prTop < 4 && ((shape >> ((3 - prTop) * 4 + (3 - pc))) & 1)) topOcc = true;
        if (prBot >= 0 && prBot < 4 && ((shape >> ((3 - prBot) * 4 + (3 - pc))) & 1)) botOcc = true;
        if (grTop >= 0 && grTop < 4 && ((shape >> ((3 - grTop) * 4 + (3 - pc))) & 1)) topGho = true;
        if (grBot >= 0 && grBot < 4 && ((shape >> ((3 - grBot) * 4 + (3 - pc))) & 1)) botGho = true;
      }

      uint8_t data = 0x00;
      if (topOcc) data |= 0x07; else if (topGho) data |= 0x05;
      if (botOcc) data |= 0x70; else if (botGho) data |= 0x50;

      oledStreamByte(data);
      oledStreamByte(data);
      oledStreamByte(data);
      oledStreamByte(0x00);
    }

    oledStreamByte(0xFF);
    oledStreamByte(0xFF); // Right wall
    oledStreamEnd();
  }
}

static void lockPiece() {
  uint16_t shape = pgm_read_word(&shapes[pieceType][pieceRot]);
  for (int8_t r = 0; r < 4; r++) {
    for (int8_t c = 0; c < 4; c++) {
      if ((shape >> ((3 - r) * 4 + (3 - c))) & 1) {
        if (pieceY + r >= 0) bitSet(board[pieceY + r], pieceX + c);
      }
    }
  }

  int16_t linesNow = 0;
  for (int8_t r = 15; r >= 0; r--) {
    bool full = true;
    for (uint8_t c = 0; c < 10; c++) {
      if (!bitRead(board[r], c)) { full = false; break; }
    }
    if (full) {
      linesNow++;
      for (int8_t i = r; i > 0; i--) board[i] = board[i - 1];
      board[0] = 0;
      r++;
    }
  }

  if (linesNow > 0) {
    soundTone(1500, 80);
    linesCleared += linesNow;
    score += (int16_t)((POINTS_PER_LINE * linesNow) + (POINTS_MULTIPLIER * linesNow * linesNow));
    if (linesCleared >= level * 10) {
      level++;
      soundMelody(levelUpMelody, TAB_MELODY_LEN(levelUpMelody));
    }
    renderUI();
  } else {
    soundTone(400, 18);
  }

  pieceX = 3;
  pieceY = 0;
  pieceRot = 0;
  pieceType = nextPiece;
  nextPiece = (uint8_t)random(7);
  drawNextPiece();
  needsRedraw = true;

  if (checkCollision(pieceX, pieceY, pieceRot, pieceType)) {
    gameState = 3;
  }
}

void setup() {
  buddyInit();
  highScore = storageLoadScore(APP_ID_TETRIS);
}

void loop() {
  unsigned long now = millis();

  // STATE 0: SPLASH
  if (gameState == 0) {
    buddySplash(F("TETRIS"), 2500);
    gameState = 1;
  }

  // STATE 1: CREDITS & HIGH SCORE
  if (gameState == 1) {
    buddyCredits(EVENT_LINE1, EVENT_LINE2, OWNER_NAME, BUILD_DATE, highScore);
    btnWaitFire();
    randomSeed(micros());

    score = 0;
    linesCleared = 0;
    level = 1;
    for (uint8_t i = 0; i < 16; i++) board[i] = 0;

    pieceType = (uint8_t)random(7);
    nextPiece = (uint8_t)random(7);
    pieceX = 3;
    pieceY = 0;
    pieceRot = 0;

    oledClear();
    renderUI();
    drawNextPiece();
    needsRedraw = true;
    lastDropTime = millis();
    gameState = 2;
  }

  // STATE 2: PLAYING
  if (gameState == 2) {
    buddyUpdate();
    bool softDrop = btnHeld(BTN_LEFT) && btnHeld(BTN_RIGHT);

    if (!softDrop) {
      if (btnRepeat(BTN_LEFT) && !checkCollision((int8_t)(pieceX - 1), pieceY, pieceRot, pieceType)) {
        pieceX--;
        soundTone(800, 5);
        needsRedraw = true;
      }
      if (btnRepeat(BTN_RIGHT) && !checkCollision((int8_t)(pieceX + 1), pieceY, pieceRot, pieceType)) {
        pieceX++;
        soundTone(800, 5);
        needsRedraw = true;
      }
    }

    if (btnPressed(BTN_FIRE)) {
      uint8_t newRot = (uint8_t)((pieceRot + 1) & 0x03);
      static const int8_t kicks[3] = { 0, -1, 1 };
      for (uint8_t k = 0; k < 3; k++) {
        if (!checkCollision((int8_t)(pieceX + kicks[k]), pieceY, newRot, pieceType)) {
          pieceX = (int8_t)(pieceX + kicks[k]);
          pieceRot = newRot;
          soundTone(1200, 5);
          needsRedraw = true;
          break;
        }
      }
    }

    int16_t currentDropSpeed = (int16_t)(STARTING_SPEED - ((level - 1) * SPEED_UP_AMOUNT));
    if (currentDropSpeed < 100) currentDropSpeed = 100;
    if (softDrop) currentDropSpeed = 60;

    if (now - lastDropTime >= (unsigned long)currentDropSpeed) {
      if (!checkCollision(pieceX, (int8_t)(pieceY + 1), pieceRot, pieceType)) {
        pieceY++;
        needsRedraw = true;
      } else {
        lockPiece();
      }
      lastDropTime = now;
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
      storageSaveScore(APP_ID_TETRIS, highScore);
    }
    buddyGameOver(score, gameOverMelody, TAB_MELODY_LEN(gameOverMelody));
    gameState = 1;
  }
}
