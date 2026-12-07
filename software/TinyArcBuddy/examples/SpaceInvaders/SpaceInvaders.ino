/*
 * =========================================================================================
 * TINY ARC BUDDY - SPACE INVADERS EDITION
 * =========================================================================================
 * Copyright (c) 2026 Andreas Kucher - MIT License
 * =========================================================================================
 */

#include <TinyArcBuddy.h>
#include "graphics.h"

// ==============================================================================
// ZONE 1: THE GAME RULES (Modify These!)
// ==============================================================================
#define OWNER_NAME        "ANNA"
#define BUILD_DATE        "25.04.2026"
#define EVENT_LINE1       "GIRLS' DAY"
#define EVENT_LINE2       "@ HTL KAINDORF"

#define STARTING_LIVES    3
#define ALIEN_POINTS      10
#define UFO_POINTS        50
#define POWERUP_CHANCE    5     // % chance an alien drops an extra life
#define UFO_CHANCE        5     // per-1000 chance per frame

#define GAME_FPS          30
#define SHIP_SPEED        2
#define LASER_SPEED       4
#define ALIEN_BASE_SPEED  5
#define ALIEN_SLOW_FACTOR 1
#define BOMB_CHANCE       2
#define LEVEL_SPEED_BOOST 1
#define LEVEL_BOMB_BOOST  2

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
int lives = STARTING_LIVES;
int level = 1;

int shipX = 60;
int laserX = -1;
int laserPage = -1;
bool isFired = false;

int starX[3] = { 10, 60, 110 };
int starPage[3] = { 1, 4, 7 };
int starTick = 0;
uint8_t bunkerHP[3] = { 3, 3, 3 };

#define ALIEN_ROWS 3
#define ALIEN_COLS 5
uint8_t aliens[ALIEN_ROWS];
int alienX = 10;
int alienPage = 2;
int alienDir = 2;
int aliveCount = 0;
bool animFrame = false;

int bombX = -1;
int bombPage = -1;
bool isBombActive = false;

int ufoX = -16;
bool ufoActive = false;
int ufoTick = 0;

int powerX = -1;
int powerPage = -1;
bool powerActive = false;
int powerTick = 0;

unsigned long lastFrameTime = 0;
int laserTick = 0;
int alienTick = 0;
int bombTick = 0;
uint8_t marchIndex = 0;
const int marchNotes[4] = { 200, 150, 100, 60 };

void drawUI() {
  drawInt(2, 0, score, 2);
  drawString(94, 0, "L:");
  drawInt(108, 0, lives, 1);
}

const uint8_t* bunkerSpriteFor(uint8_t hp) {
  if (hp == 3) return bunker_3;
  if (hp == 2) return bunker_2;
  if (hp == 1) return bunker_1;
  return NULL;
}

bool hitBunker(int x) {
  for (uint8_t i = 0; i < 3; i++) {
    int bX = 15 + i * 43;
    if (bunkerHP[i] > 0 && x >= bX && x <= bX + 12) {
      bunkerHP[i]--;
      drawSprite(bX, 6, bunkerSpriteFor(bunkerHP[i]), 12, 0);
      return true;
    }
  }
  return false;
}

void resetLevel() {
  alienX = 10;
  alienPage = 2;
  alienDir = 2;
  aliveCount = ALIEN_ROWS * ALIEN_COLS;
  for (uint8_t i = 0; i < ALIEN_ROWS; i++) aliens[i] = 0b00011111;
  for (uint8_t i = 0; i < 3; i++) bunkerHP[i] = 3;

  isFired = false;
  isBombActive = false;
  ufoActive = false;
  powerActive = false;
  oledClear();

  for (uint8_t i = 0; i < 3; i++) {
    drawSprite(15 + i * 43, 6, bunker_3, 12, 0);
  }
}

void setup() {
  buddyInit();
  highScore = loadHighScore(APP_ID_SPACEINVADERS);
}

void loop() {
  unsigned long currentMillis = millis();

  // STATE 0: SPLASH
  if (gameState == 0) {
    oledClear();
    drawSprite(16, 3, alienA_frame1, 8, 0);
    drawSprite(104, 3, alienA_frame2, 8, 0);
    drawLargeSprite(48, 2, tabLogo32x32, 32, 4);
    drawStringCentered(7, "SPACE INVADERS");
    delay(2500);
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
    resetLevel();
    gameState = 2;
    lastFrameTime = millis();
  }

  // STATE 2: PLAYING
  if (gameState == 2) {
    if (currentMillis - lastFrameTime < (1000 / GAME_FPS)) return;
    lastFrameTime = currentMillis;

    // --- Starfield ---
    starTick++;
    if (starTick > 3) {
      starTick = 0;
      for (uint8_t i = 0; i < 3; i++) {
        drawSprite(starX[i], (uint8_t)starPage[i], NULL, 1, 0);
        starPage[i]++;
        if (starPage[i] > 5) {
          starPage[i] = 1;
          starX[i] = (int)random(0, 127);
        }
        drawSprite(starX[i], (uint8_t)starPage[i], fx_star, 1, 0);
      }
    }

    // --- Player ---
    if (readLeft() && shipX > 2) shipX -= SHIP_SPEED;
    if (readRight() && shipX < 118) shipX += SHIP_SPEED;
    drawSprite(shipX, 7, custom_ship, 8, SHIP_SPEED);
    drawUI();

    // --- Player Laser ---
    if (readFire() && !isFired) {
      laserX = shipX + 3;
      beep(800, 18);
      if (!hitBunker(laserX)) {
        laserPage = 6;
        isFired = true;
        laserTick = 0;
        drawSprite(laserX, 6, fx_laser, 2, 0);
      }
    }

    if (isFired) {
      laserTick++;
      if (laserTick >= LASER_SPEED) {
        laserTick = 0;
        drawSprite(laserX, (uint8_t)laserPage, NULL, 2, 0);
        laserPage--;

        // UFO Hit
        if (ufoActive && laserPage == 1 && laserX >= ufoX && laserX <= ufoX + 16) {
          ufoActive = false;
          isFired = false;
          score += UFO_POINTS;
          drawSprite(ufoX, 1, fx_explosion, 8, 2);
          beep(2000, 40);
          delay(25);
          drawSprite(ufoX, 1, NULL, 16, 2);
        }

        // Alien Hit
        if (isFired && laserPage >= alienPage && laserPage < alienPage + ALIEN_ROWS) {
          int row = laserPage - alienPage;
          for (int c = 0; c < ALIEN_COLS; c++) {
            if (aliens[row] & (1 << c)) {
              int ax = alienX + (c * 12);
              if (laserX >= ax - 1 && laserX <= ax + 8) {
                aliens[row] &= ~(1 << c);
                aliveCount--;
                isFired = false;
                score += (ALIEN_POINTS * level);
                drawSprite(ax, (uint8_t)laserPage, fx_explosion, 8, 0);
                beep(2000, 25);
                delay(25);
                drawSprite(ax, (uint8_t)laserPage, NULL, 8, 0);

                if (!powerActive && random(100) < POWERUP_CHANCE) {
                  powerActive = true;
                  powerX = ax + 1;
                  powerPage = laserPage;
                }
                break;
              }
            }
          }
        }

        if (isFired) {
          if (laserPage < 1) isFired = false;
          else drawSprite(laserX, (uint8_t)laserPage, fx_laser, 2, 0);
        }
      }
    }

    // --- Aliens ---
    alienTick++;
    int currentAlienSpeed = ALIEN_BASE_SPEED + (aliveCount * ALIEN_SLOW_FACTOR) - (level * LEVEL_SPEED_BOOST);
    if (currentAlienSpeed < 1) currentAlienSpeed = 1;

    if (alienTick >= currentAlienSpeed) {
      alienTick = 0;
      animFrame = !animFrame;
      alienX += alienDir;

      if (alienX > 66 || alienX < 2) {
        alienDir = -alienDir;
        alienX += alienDir;
        alienPage++;
        oledClear();
        for (uint8_t i = 0; i < 3; i++) {
          if (bunkerHP[i] > 0) drawSprite(15 + i * 43, 6, bunkerSpriteFor(bunkerHP[i]), 12, 0);
        }
        if (alienPage + ALIEN_ROWS > 7) {
          gameState = 3;
          return;
        }
      }

      for (int r = 0; r < ALIEN_ROWS; r++) {
        const uint8_t* sp = (r == 0) ? (animFrame ? alienA_frame1 : alienA_frame2)
                                     : (animFrame ? alienB_frame1 : alienB_frame2);
        for (int c = 0; c < ALIEN_COLS; c++) {
          if (aliens[r] & (1 << c)) {
            drawSprite(alienX + (c * 12), (uint8_t)(alienPage + r), sp, 8, 2);
          }
        }
      }

      beep(marchNotes[marchIndex], 12);
      marchIndex = (marchIndex + 1) & 0x03;

      int currentBombChance = BOMB_CHANCE + (level * LEVEL_BOMB_BOOST);
      if (currentBombChance > 50) currentBombChance = 50;
      if (!isBombActive && random(100) < currentBombChance) {
        int randCol = (int)random(ALIEN_COLS);
        for (int r = ALIEN_ROWS - 1; r >= 0; r--) {
          if (aliens[r] & (1 << randCol)) {
            bombX = alienX + (randCol * 12) + 3;
            bombPage = alienPage + r + 1;
            isBombActive = true;
            bombTick = 0;
            break;
          }
        }
      }

      if (aliveCount == 0) {
        level++;
        playMelody(levelUpMelody, levelUpTempo, 4);
        oledClear();
        drawString(36, 3, "LEVEL ");
        drawInt(72, 3, level);
        delay(1200);
        resetLevel();
      }
    }

    // --- Enemy Bombs ---
    if (isBombActive) {
      bombTick++;
      if (bombTick >= (LASER_SPEED * 2)) {
        bombTick = 0;
        drawSprite(bombX, (uint8_t)bombPage, NULL, 3, 0);
        bombPage++;

        if (bombPage == 6 && hitBunker(bombX)) {
          isBombActive = false;
        }

        if (isBombActive && bombPage == 7 && bombX + 2 >= shipX && bombX <= shipX + 8) {
          drawSprite(shipX, 7, fx_explosion, 8, 2);
          oledShake();
          lives--;
          isBombActive = false;
          if (lives <= 0) gameState = 3;
        } else if (bombPage > 7) {
          isBombActive = false;
        } else if (isBombActive) {
          drawSprite(bombX, (uint8_t)bombPage, fx_bomb, 3, 0);
        }
      }
    }

    // --- Mystery UFO ---
    if (!ufoActive && random(1000) < UFO_CHANCE) {
      ufoActive = true;
      ufoX = 126;
      beep(1500, 25);
    }
    if (ufoActive) {
      ufoTick++;
      if (ufoTick > 1) {
        ufoTick = 0;
        ufoX -= 2;
        if (ufoX < -16) {
          ufoActive = false;
          drawSprite(0, 1, NULL, 16, 0);
        } else {
          drawSprite(ufoX, 1, ufo_sprite, 16, 2);
        }
      }
    }

    // --- Extra Life Power-Up ---
    if (powerActive) {
      powerTick++;
      if (powerTick > 3) {
        powerTick = 0;
        drawSprite(powerX, (uint8_t)powerPage, NULL, 7, 0);
        powerPage++;
        if (powerPage == 7 && powerX + 7 >= shipX && powerX <= shipX + 8) {
          lives++;
          powerActive = false;
          beep(1000, 80);
          beep(1500, 80);
        } else if (powerPage > 7) {
          powerActive = false;
        } else {
          drawSprite(powerX, (uint8_t)powerPage, fx_heart, 7, 0);
        }
      }
    }
  }

  // STATE 3: GAME OVER
  if (gameState == 3) {
    if (score > highScore) {
      highScore = score;
      saveHighScore(APP_ID_SPACEINVADERS, highScore);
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
