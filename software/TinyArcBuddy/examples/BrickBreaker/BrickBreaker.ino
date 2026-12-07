/*
 * =========================================================================================
 * TINY ARC BUDDY - BRICK BREAKER EDITION
 * =========================================================================================
 * Copyright (c) 2026 Andreas Kucher - MIT License
 * =========================================================================================
 */

#include <TinyArcBuddy.h>
#include "graphics.h"
#include "levels.h"

// ==============================================================================
// ZONE 1: THE GAME RULES (Modify These!)
// ==============================================================================
#define OWNER_NAME      "ANNA"
#define BUILD_DATE      "25.04.2026"
#define EVENT_LINE1     "GIRLS' DAY"
#define EVENT_LINE2     "@ HTL KAINDORF"

#define STARTING_LIVES  3
#define BRICK_POINTS    10
#define PADDLE_SPEED    4
#define GAME_FPS        30
#define BASE_BALL_SPEED 8

// --- Music Studio (Frequencies in Hz, Tempo in ms) ---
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
int lives = STARTING_LIVES;
int level = 1;

uint8_t currentLevel[BRICK_ROWS * BRICK_COLS];
int bricksRemaining = 0;

int paddleX = 56;
int paddleMode = 0;
int paddleTimer = 0;

bool modActive = false;
int modX = -1;
int modPage = -1;
int modTick = 0;

// Fixed-Point Physics Engine (10x scaled)
int ballX = 640;
int ballY = 500;
int ballDx = 8;
int ballDy = -8;
int oldDrawX = -1;
int oldDrawY = -1;

unsigned long lastFrameTime = 0;

void drawUI() {
  drawString(8, 0, "SCORE:");
  drawInt(48, 0, score, 2);
  drawString(94, 0, "L:");
  drawInt(108, 0, lives, 1);
}

void renderBall(int x, int y, bool erase) {
  if (x < 0 || x > 124 || y < 0 || y > 60) return;
  uint8_t page1 = (uint8_t)(y / 8);
  uint8_t page2 = (uint8_t)((y + 3) / 8);
  uint8_t shift1 = (uint8_t)(y % 8);
  uint8_t shift2 = (uint8_t)(8 - shift1);
  const uint8_t mask = 0b00001111;

  for (uint8_t p = page1; p <= page2; p++) {
    oledBeginData((uint8_t)x, p);
    for (uint8_t i = 0; i < 4; i++) {
      uint8_t col = mask;
      if (p == page1) col <<= shift1;
      else col >>= shift2;
      i2cWrite(erase ? 0x00 : col);
    }
    oledEndData();
  }
}

const uint8_t* brickSpriteFor(uint8_t bType) {
  if (bType == 1) return brick_1;
  if (bType == 2) return brick_2;
  if (bType == 3) return brick_3;
  return brick_4;
}

void loadLevel(int lvlNum) {
  oledClear();
  drawUI();

  int ptrIdx = (lvlNum - 1) % 10;
  const uint8_t* lvlPtr = (const uint8_t*)pgm_read_word(&levelData[ptrIdx]);

  bricksRemaining = 0;
  modActive = false;
  paddleMode = 0;

  for (int i = 0; i < (BRICK_ROWS * BRICK_COLS); i++) {
    uint8_t bType = pgm_read_byte(&lvlPtr[i]);
    currentLevel[i] = bType;
    if (bType == 1 || bType == 2 || bType == 4) bricksRemaining++;

    int row = i / BRICK_COLS;
    int col = i % BRICK_COLS;
    if (bType > 0) {
      drawSprite(4 + (col * 12), (uint8_t)(row + 1), brickSpriteFor(bType), 10, 0);
    }
  }

  paddleX = 56;
  ballX = (paddleX + 6) * 10;
  ballY = 510;
  ballDx = BASE_BALL_SPEED + (level / 2);
  ballDy = -(BASE_BALL_SPEED + (level / 2));

  oldDrawX = -1;
  oldDrawY = -1;
  drawSprite(paddleX, 7, custom_paddle, 16, 0);
}

void setup() {
  buddyInit();
  highScore = loadHighScore(APP_ID_BRICKBREAKER);
}

void loop() {
  unsigned long currentMillis = millis();

  // STATE 0: SPLASH
  if (gameState == 0) {
    showSplash("BRICK BREAKER", 2500);
    gameState = 1;
  }

  // STATE 1: CREDITS & HIGH SCORE
  if (gameState == 1) {
    showCredits(EVENT_LINE1, EVENT_LINE2, OWNER_NAME, BUILD_DATE, highScore);
    waitForFire();
    randomSeed(micros());
    score = 0;
    lives = STARTING_LIVES;
    level = 1;
    gameState = 2;
  }

  // STATE 2: LEVEL START
  if (gameState == 2) {
    loadLevel(level);
    drawStringCentered(5, "READY?");
    delay(900);
    drawStringCentered(5, "      ");
    lastFrameTime = millis();
    gameState = 3;
  }

  // STATE 3: PLAYING
  if (gameState == 3) {
    if (currentMillis - lastFrameTime < (1000 / GAME_FPS)) return;
    lastFrameTime = currentMillis;

    // --- Paddle Movement ---
    int pW = (paddleMode == 1) ? 24 : 16;

    if (readLeft()) {
      paddleX -= PADDLE_SPEED;
      if (paddleX < 0) paddleX = 0;
    }
    if (readRight()) {
      paddleX += PADDLE_SPEED;
      if (paddleX > 128 - pW) paddleX = 128 - pW;
    }

    const uint8_t* pSprite = (paddleMode == 1) ? custom_paddle_wide : custom_paddle;
    drawSprite(paddleX, 7, pSprite, (uint8_t)pW, PADDLE_SPEED);

    // --- Power-Up Timer ---
    if (paddleMode == 1) {
      paddleTimer--;
      if (paddleTimer <= 0) {
        paddleMode = 0;
        drawSprite(paddleX, 7, NULL, 24, 0);
        beep(500, 40);
      }
    }

    if (modActive) {
      modTick++;
      if (modTick > 2) {
        modTick = 0;
        drawSprite(modX, (uint8_t)modPage, NULL, 8, 0);
        modPage++;
        if (modPage == 7) {
          if (modX + 8 >= paddleX && modX <= paddleX + pW) {
            paddleMode = 1;
            paddleTimer = 300;
            if (paddleX > 128 - 24) paddleX = 128 - 24;
            beep(1000, 30);
            beep(1500, 30);
            drawSprite(paddleX - 4, 7, NULL, 32, 0);
          }
          modActive = false;
        } else if (modPage > 7) {
          modActive = false;
        } else {
          drawSprite(modX, (uint8_t)modPage, fx_powerup, 8, 0);
        }
      }
    }

    // --- AABB Ball Physics ---
    ballX += ballDx;
    ballY += ballDy;

    int drawX = ballX / 10;
    int drawY = ballY / 10;
    int ballRight = drawX + 3;
    int ballBottom = drawY + 3;

    // Wall Bounces
    if (drawX <= 0) { ballDx = abs(ballDx); ballX = 10; beep(600, 3); }
    if (ballRight >= 127) { ballDx = -abs(ballDx); ballX = 1230; beep(600, 3); }
    if (drawY <= 9) { ballDy = abs(ballDy); ballY = 100; beep(600, 3); }

    // Floor (Death)
    if (drawY >= 60) {
      lives--;
      beep(150, 280);
      delay(400);
      renderBall(oldDrawX, oldDrawY, true);
      drawUI();
      paddleMode = 0;

      if (lives <= 0) {
        gameState = 4;
      } else {
        drawSprite(paddleX, 7, NULL, 24, 0);
        paddleX = 56;
        ballX = (paddleX + 6) * 10;
        ballY = 510;
        ballDx = BASE_BALL_SPEED + (level / 2);
        ballDy = -(BASE_BALL_SPEED + (level / 2));
        oldDrawX = -1;
        oldDrawY = -1;
        delay(400);
      }
    }

    // Paddle Bounce
    if (ballBottom >= 52 && drawY <= 54 && ballDy > 0) {
      if (ballRight >= paddleX && drawX <= paddleX + pW) {
        ballDy = -ballDy;
        ballY = 480;
        int hitPos = (drawX + 2) - (paddleX + pW / 2);
        ballDx = hitPos;
        if (ballDx > 12) ballDx = 12;
        if (ballDx < -12) ballDx = -12;
        if (ballDx == 0) ballDx = (random(2) == 0) ? 4 : -4;
        beep(800, 8);
      }
    }

    // AABB Brick Collisions
    bool bouncedX = false;
    bool bouncedY = false;

    if (ballBottom >= 8 && drawY <= 39) {
      for (int row = 0; row < BRICK_ROWS; row++) {
        for (int col = 0; col < BRICK_COLS; col++) {
          int idx = row * BRICK_COLS + col;
          uint8_t bType = currentLevel[idx];

          if (bType > 0) {
            int brickLeft = 4 + (col * 12);
            int brickRight = brickLeft + 9;
            int brickTop = 8 + (row * 8);
            int brickBottom = brickTop + 7;

            if (ballRight >= brickLeft && drawX <= brickRight &&
                ballBottom >= brickTop && drawY <= brickBottom) {

              int oldX = (oldDrawX == -1) ? drawX : oldDrawX;
              int oldY = (oldDrawY == -1) ? drawY : oldDrawY;

              if (oldX + 3 < brickLeft || oldX > brickRight) {
                if (!bouncedX) { ballDx = -ballDx; bouncedX = true; }
              }
              if (oldY + 3 < brickTop || oldY > brickBottom) {
                if (!bouncedY) { ballDy = -ballDy; bouncedY = true; }
              }
              if (!bouncedX && !bouncedY) {
                ballDx = -ballDx;
                ballDy = -ballDy;
                bouncedX = true;
                bouncedY = true;
              }

              ballX += ballDx;
              ballY += ballDy;
              drawX = ballX / 10;
              drawY = ballY / 10;

              beep(1500, 8);

              if (bType == 1 || bType == 4) {
                currentLevel[idx] = 0;
                bricksRemaining--;
                score += BRICK_POINTS;
                drawSprite(brickLeft - 1, (uint8_t)(row + 1), NULL, 12, 0);
                drawUI();

                if (bType == 4 && !modActive) {
                  modActive = true;
                  modX = brickLeft + 1;
                  modPage = row + 1;
                  modTick = 0;
                }
              } else if (bType == 2) {
                currentLevel[idx] = 1;
                score += (BRICK_POINTS / 2);
                drawSprite(brickLeft, (uint8_t)(row + 1), brick_1, 10, 0);
                drawUI();
              }

              // Repair adjacent bricks
              if (col > 0 && currentLevel[idx - 1] > 0) {
                drawSprite(4 + ((col - 1) * 12), (uint8_t)(row + 1), brickSpriteFor(currentLevel[idx - 1]), 10, 0);
              }
              if (col < BRICK_COLS - 1 && currentLevel[idx + 1] > 0) {
                drawSprite(4 + ((col + 1) * 12), (uint8_t)(row + 1), brickSpriteFor(currentLevel[idx + 1]), 10, 0);
              }

              if (bricksRemaining == 0) {
                playMelody(levelUpMelody, levelUpTempo, 4);
                level++;
                gameState = 2;
                return;
              }
            }
          }
        }
      }
    }

    if (gameState == 3) {
      if (oldDrawX != -1) renderBall(oldDrawX, oldDrawY, true);
      renderBall(drawX, drawY, false);
      oldDrawX = drawX;
      oldDrawY = drawY;
    }
  }

  // STATE 4: GAME OVER
  if (gameState == 4) {
    if (score > highScore) {
      highScore = score;
      saveHighScore(APP_ID_BRICKBREAKER, highScore);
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
