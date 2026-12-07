/*
 * =========================================================================================
 * TINY ARC BUDDY - SNAKE EDITION
 * =========================================================================================
 * Copyright (c) 2026 Andreas Kucher - MIT License
 *
 * 3-Button Controls:
 *   LEFT  = Turn Counter-Clockwise
 *   RIGHT = Turn Clockwise
 *   FIRE  = Start / Restart
 * =========================================================================================
 */

#include <TinyArcBuddy.h>

// ==============================================================================
// ZONE 1: THE GAME RULES (Modify These!)
// ==============================================================================
#define OWNER_NAME      "ANNA"
#define BUILD_DATE      "25.04.2026"
#define EVENT_LINE1     "GIRLS' DAY"
#define EVENT_LINE2     "@ HTL KAINDORF"

#define START_SPEED_MS  180   // Lower = faster snake
#define MIN_SPEED_MS    75
#define SPEED_STEP_MS   5     // Speed increase per apple
#define APPLE_POINTS    10

// --- Music Studio ---
const int gameOverMelody[] PROGMEM = { 300, 250, 200, 150 };
const int gameOverTempo[]  PROGMEM = { 200, 200, 200, 450 };

// ==============================================================================
// ZONE 2: THE ENGINE
// ==============================================================================
// Grid: 32 cols x 14 rows (each cell = 4x4 px, pages 1..7; page 0 = HUD)
#define GRID_W    32
#define GRID_H    14
#define MAX_LEN   64

uint8_t snakeX[MAX_LEN];
uint8_t snakeY[MAX_LEN];
uint8_t snakeLen = 4;
int8_t  dir = 0; // 0=Right, 1=Down, 2=Left, 3=Up

uint8_t foodX = 20;
uint8_t foodY = 7;

int score = 0;
int highScore = 0;
uint8_t gameState = 0;

unsigned long lastStep = 0;
bool leftLatch = false;
bool rightLatch = false;
int8_t pendingTurn = 0; // -1 = left, +1 = right

void drawHUD() {
  drawString(2, 0, "SCORE:");
  drawInt(40, 0, score, 2);
  drawString(86, 0, "HI:");
  drawInt(106, 0, highScore, 1);
}

bool cellHasSnake(uint8_t cx, uint8_t cy) {
  for (uint8_t i = 0; i < snakeLen; i++) {
    if (snakeX[i] == cx && snakeY[i] == cy) return true;
  }
  return false;
}

void spawnFood() {
  for (uint8_t tries = 0; tries < 50; tries++) {
    uint8_t fx = (uint8_t)random(GRID_W);
    uint8_t fy = (uint8_t)random(GRID_H);
    if (!cellHasSnake(fx, fy)) {
      foodX = fx;
      foodY = fy;
      return;
    }
  }
  // Fallback scan
  for (uint8_t y = 0; y < GRID_H; y++) {
    for (uint8_t x = 0; x < GRID_W; x++) {
      if (!cellHasSnake(x, y)) { foodX = x; foodY = y; return; }
    }
  }
}

void renderGrid() {
  for (uint8_t p = 0; p < 7; p++) {
    uint8_t rowTop = p * 2;
    uint8_t rowBot = rowTop + 1;
    oledBeginData(0, p + 1);

    for (uint8_t c = 0; c < GRID_W; c++) {
      uint8_t topMask = 0x00;
      uint8_t botMask = 0x00;

      bool topSnake = cellHasSnake(c, rowTop);
      bool botSnake = cellHasSnake(c, rowBot);
      bool topFood  = (foodX == c && foodY == rowTop);
      bool botFood  = (foodX == c && foodY == rowBot);

      if (topSnake) topMask = 0x07;
      if (botSnake) botMask = 0x70;

      for (uint8_t px = 0; px < 4; px++) {
        uint8_t b = 0x00;
        if (px < 3) {
          b |= topMask | botMask;
        }
        if (topFood && (px == 0 || px == 2)) b |= 0x02;
        if (topFood && px == 1) b |= 0x07;
        if (botFood && (px == 0 || px == 2)) b |= 0x20;
        if (botFood && px == 1) b |= 0x70;
        i2cWrite(b);
      }
    }
    oledEndData();
  }
}

void resetGame() {
  score = 0;
  snakeLen = 4;
  dir = 0;
  pendingTurn = 0;
  for (uint8_t i = 0; i < snakeLen; i++) {
    snakeX[i] = 10 - i;
    snakeY[i] = 7;
  }
  spawnFood();
  oledClear();
  drawHUD();
  renderGrid();
  lastStep = millis();
}

void setup() {
  buddyInit();
  highScore = loadHighScore(APP_ID_SNAKE);
}

void loop() {
  if (gameState == 0) {
    showSplash("SNAKE", 2500);
    gameState = 1;
  }

  if (gameState == 1) {
    showCredits(EVENT_LINE1, EVENT_LINE2, OWNER_NAME, BUILD_DATE, highScore);
    waitForFire();
    randomSeed(micros());
    resetGame();
    gameState = 2;
  }

  if (gameState == 2) {
    bool lNow = readLeft();
    if (lNow && !leftLatch) pendingTurn = -1;
    leftLatch = lNow;

    bool rNow = readRight();
    if (rNow && !rightLatch) pendingTurn = 1;
    rightLatch = rNow;

    int stepMs = START_SPEED_MS - ((int)(snakeLen - 4) * SPEED_STEP_MS);
    if (stepMs < MIN_SPEED_MS) stepMs = MIN_SPEED_MS;

    unsigned long now = millis();
    if (now - lastStep >= (unsigned long)stepMs) {
      lastStep = now;

      if (pendingTurn != 0) {
        dir = (dir + pendingTurn + 4) % 4;
        pendingTurn = 0;
      }

      int8_t nx = (int8_t)snakeX[0];
      int8_t ny = (int8_t)snakeY[0];
      if (dir == 0) nx++;
      else if (dir == 1) ny++;
      else if (dir == 2) nx--;
      else ny--;

      // Wall collision
      if (nx < 0 || nx >= GRID_W || ny < 0 || ny >= GRID_H) {
        gameState = 3;
        return;
      }

      bool ate = ((uint8_t)nx == foodX && (uint8_t)ny == foodY);

      // Self collision (ignore tail tip if not growing)
      uint8_t checkLen = ate ? snakeLen : (uint8_t)(snakeLen - 1);
      for (uint8_t i = 0; i < checkLen; i++) {
        if (snakeX[i] == (uint8_t)nx && snakeY[i] == (uint8_t)ny) {
          gameState = 3;
          return;
        }
      }

      if (ate && snakeLen < MAX_LEN) {
        snakeLen++;
      }
      for (uint8_t i = snakeLen - 1; i > 0; i--) {
        snakeX[i] = snakeX[i - 1];
        snakeY[i] = snakeY[i - 1];
      }
      snakeX[0] = (uint8_t)nx;
      snakeY[0] = (uint8_t)ny;

      if (ate) {
        score += APPLE_POINTS;
        if (score > highScore) highScore = score;
        beep(1400, 25);
        spawnFood();
        drawHUD();
      }

      renderGrid();
    }
  }

  if (gameState == 3) {
    if (score >= highScore && score > 0) {
      highScore = score;
      saveHighScore(APP_ID_SNAKE, highScore);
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
