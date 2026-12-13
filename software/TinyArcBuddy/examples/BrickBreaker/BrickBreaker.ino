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
int16_t lives = STARTING_LIVES;
int16_t level = 1;

uint8_t currentLevel[BRICK_ROWS * BRICK_COLS];
int16_t bricksRemaining = 0;

int16_t paddleX = 56;
uint8_t paddleMode = 0;
int16_t paddleTimer = 0;

bool modActive = false;
int16_t modX = -1;
int8_t modRow = -1;
uint8_t modTick = 0;

// Fixed-Point Physics Engine (10x scaled)
int16_t ballX = 640;
int16_t ballY = 500;
int16_t ballDx = 8;
int16_t ballDy = -8;
int16_t oldDrawX = -1;
int16_t oldDrawY = -1;

unsigned long lastFrameTime = 0;

static void drawHUD() {
  oledText(8, 0, F("SCORE:"));
  oledNumber(48, 0, score, 2);
  oledText(94, 0, F("L:"));
  oledNumber(108, 0, lives, 1);
}

static const uint8_t* brickSpriteFor(uint8_t bType) {
  if (bType == 1) return brick_1;
  if (bType == 2) return brick_2;
  if (bType == 3) return brick_3;
  return brick_4;
}

static void loadLevel(int16_t lvlNum) {
  oledClear();
  drawHUD();

  uint8_t ptrIdx = (uint8_t)((lvlNum - 1) % 10);
  const uint8_t* lvlPtr = (const uint8_t*)pgm_read_word(&levelData[ptrIdx]);

  bricksRemaining = 0;
  modActive = false;
  paddleMode = 0;

  for (uint8_t i = 0; i < (BRICK_ROWS * BRICK_COLS); i++) {
    uint8_t bType = pgm_read_byte(&lvlPtr[i]);
    currentLevel[i] = bType;
    if (bType == 1 || bType == 2 || bType == 4) bricksRemaining++;

    uint8_t row = (uint8_t)(i / BRICK_COLS);
    uint8_t col = (uint8_t)(i % BRICK_COLS);
    if (bType > 0) {
      oledSprite((int16_t)(4 + col * 12), (uint8_t)(row + 1), brickSpriteFor(bType), 10);
    }
  }

  paddleX = 56;
  ballX = (int16_t)((paddleX + 6) * 10);
  ballY = 510;
  ballDx = (int16_t)(BASE_BALL_SPEED + (level / 2));
  ballDy = (int16_t)(-ballDx);

  oldDrawX = -1;
  oldDrawY = -1;
  oledSprite(paddleX, 7, custom_paddle, 16);
}

void setup() {
  buddyInit();
  highScore = storageLoadScore(APP_ID_BRICKBREAKER);
}

void loop() {
  unsigned long now = millis();

  // STATE 0: SPLASH
  if (gameState == 0) {
    buddySplash(F("BRICK BREAKER"), 2500);
    gameState = 1;
  }

  // STATE 1: CREDITS & HIGH SCORE
  if (gameState == 1) {
    buddyCredits(EVENT_LINE1, EVENT_LINE2, OWNER_NAME, BUILD_DATE, highScore);
    btnWaitFire();
    randomSeed(micros());
    score = 0;
    lives = STARTING_LIVES;
    level = 1;
    gameState = 2;
  }

  // STATE 2: LEVEL START
  if (gameState == 2) {
    loadLevel(level);
    oledBar(5, F("READY?"), false);
    delay(900);
    oledClearRow(5);
    lastFrameTime = millis();
    gameState = 3;
  }

  // STATE 3: PLAYING
  if (gameState == 3) {
    buddyUpdate();
    if (now - lastFrameTime < (1000 / GAME_FPS)) return;
    lastFrameTime = now;

    // --- Paddle Movement ---
    uint8_t pW = (paddleMode == 1) ? 24 : 16;

    if (btnHeld(BTN_LEFT)) {
      paddleX -= PADDLE_SPEED;
      if (paddleX < 0) paddleX = 0;
    }
    if (btnHeld(BTN_RIGHT)) {
      paddleX += PADDLE_SPEED;
      if (paddleX > 128 - (int16_t)pW) paddleX = (int16_t)(128 - pW);
    }

    const uint8_t* pSprite = (paddleMode == 1) ? custom_paddle_wide : custom_paddle;
    oledSprite(paddleX, 7, pSprite, pW, PADDLE_SPEED);

    // --- Power-Up Timer ---
    if (paddleMode == 1) {
      paddleTimer--;
      if (paddleTimer <= 0) {
        paddleMode = 0;
        oledErase(paddleX, 7, 24);
        soundTone(500, 40);
      }
    }

    if (modActive) {
      modTick++;
      if (modTick > 2) {
        modTick = 0;
        oledErase(modX, (uint8_t)modRow, 8);
        modRow++;
        if (modRow == 7) {
          if (modX + 8 >= paddleX && modX <= paddleX + (int16_t)pW) {
            paddleMode = 1;
            paddleTimer = 300;
            if (paddleX > 128 - 24) paddleX = 128 - 24;
            soundTone(1000, 30);
            soundTone(1500, 30);
            oledErase((int16_t)(paddleX - 4), 7, 32);
          }
          modActive = false;
        } else if (modRow > 7) {
          modActive = false;
        } else {
          oledSprite(modX, (uint8_t)modRow, fx_powerup, 8);
        }
      }
    }

    // --- Ball Physics ---
    ballX += ballDx;
    ballY += ballDy;

    int16_t drawX = (int16_t)(ballX / 10);
    int16_t drawY = (int16_t)(ballY / 10);
    int16_t ballRight = (int16_t)(drawX + 3);
    int16_t ballBottom = (int16_t)(drawY + 3);

    // Wall Bounces
    if (drawX <= 0)        { ballDx = (int16_t)abs(ballDx);  ballX = 10;   soundTone(600, 3); }
    if (ballRight >= 127)  { ballDx = (int16_t)-abs(ballDx); ballX = 1230; soundTone(600, 3); }
    if (drawY <= 9)        { ballDy = (int16_t)abs(ballDy);  ballY = 100;  soundTone(600, 3); }

    // Floor (Lost Life)
    if (drawY >= 60) {
      lives--;
      soundTone(150, 280);
      delay(400);
      oledBlock(oldDrawX, oldDrawY, 4, 4, false);
      drawHUD();
      paddleMode = 0;

      if (lives <= 0) {
        gameState = 4;
      } else {
        oledErase(paddleX, 7, 24);
        paddleX = 56;
        ballX = (int16_t)((paddleX + 6) * 10);
        ballY = 510;
        ballDx = (int16_t)(BASE_BALL_SPEED + (level / 2));
        ballDy = (int16_t)(-ballDx);
        oldDrawX = -1;
        oldDrawY = -1;
        delay(400);
      }
    }

    // Paddle Bounce
    if (ballBottom >= 52 && drawY <= 54 && ballDy > 0) {
      if (ballRight >= paddleX && drawX <= paddleX + (int16_t)pW) {
        ballDy = (int16_t)(-ballDy);
        ballY = 480;
        int16_t hitPos = (int16_t)((drawX + 2) - (paddleX + (int16_t)(pW / 2)));
        ballDx = hitPos;
        if (ballDx > 12) ballDx = 12;
        if (ballDx < -12) ballDx = -12;
        if (ballDx == 0) ballDx = (random(2) == 0) ? 4 : -4;
        soundTone(800, 8);
      }
    }

    // Brick Collisions
    bool bouncedX = false;
    bool bouncedY = false;

    if (ballBottom >= 8 && drawY <= 39) {
      for (uint8_t row = 0; row < BRICK_ROWS; row++) {
        for (uint8_t col = 0; col < BRICK_COLS; col++) {
          uint8_t idx = (uint8_t)(row * BRICK_COLS + col);
          uint8_t bType = currentLevel[idx];

          if (bType > 0) {
            int16_t brickLeft = (int16_t)(4 + col * 12);
            int16_t brickRight = (int16_t)(brickLeft + 9);
            int16_t brickTop = (int16_t)(8 + row * 8);
            int16_t brickBottom = (int16_t)(brickTop + 7);

            if (ballRight >= brickLeft && drawX <= brickRight &&
                ballBottom >= brickTop && drawY <= brickBottom) {

              int16_t oldX = (oldDrawX == -1) ? drawX : oldDrawX;
              int16_t oldY = (oldDrawY == -1) ? drawY : oldDrawY;

              if (oldX + 3 < brickLeft || oldX > brickRight) {
                if (!bouncedX) { ballDx = (int16_t)(-ballDx); bouncedX = true; }
              }
              if (oldY + 3 < brickTop || oldY > brickBottom) {
                if (!bouncedY) { ballDy = (int16_t)(-ballDy); bouncedY = true; }
              }
              if (!bouncedX && !bouncedY) {
                ballDx = (int16_t)(-ballDx);
                ballDy = (int16_t)(-ballDy);
                bouncedX = true;
                bouncedY = true;
              }

              ballX += ballDx;
              ballY += ballDy;
              drawX = (int16_t)(ballX / 10);
              drawY = (int16_t)(ballY / 10);

              soundTone(1500, 8);

              if (bType == 1 || bType == 4) {
                currentLevel[idx] = 0;
                bricksRemaining--;
                score += BRICK_POINTS;
                oledErase((int16_t)(brickLeft - 1), (uint8_t)(row + 1), 12);
                drawHUD();

                if (bType == 4 && !modActive) {
                  modActive = true;
                  modX = (int16_t)(brickLeft + 1);
                  modRow = (int8_t)(row + 1);
                  modTick = 0;
                }
              } else if (bType == 2) {
                currentLevel[idx] = 1;
                score += (BRICK_POINTS / 2);
                oledSprite(brickLeft, (uint8_t)(row + 1), brick_1, 10);
                drawHUD();
              }

              // Repair adjacent bricks
              if (col > 0 && currentLevel[idx - 1] > 0) {
                oledSprite((int16_t)(4 + (col - 1) * 12), (uint8_t)(row + 1),
                           brickSpriteFor(currentLevel[idx - 1]), 10);
              }
              if (col < BRICK_COLS - 1 && currentLevel[idx + 1] > 0) {
                oledSprite((int16_t)(4 + (col + 1) * 12), (uint8_t)(row + 1),
                           brickSpriteFor(currentLevel[idx + 1]), 10);
              }

              if (bricksRemaining == 0) {
                soundMelody(levelUpMelody, TAB_MELODY_LEN(levelUpMelody));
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
      if (oldDrawX != -1) oledBlock(oldDrawX, oldDrawY, 4, 4, false);
      oledBlock(drawX, drawY, 4, 4, true);
      oldDrawX = drawX;
      oldDrawY = drawY;
    }
  }

  // STATE 4: GAME OVER
  if (gameState == 4) {
    if (score > highScore) {
      highScore = score;
      storageSaveScore(APP_ID_BRICKBREAKER, highScore);
    }
    buddyGameOver(score, gameOverMelody, TAB_MELODY_LEN(gameOverMelody));
    gameState = 1;
  }
}
