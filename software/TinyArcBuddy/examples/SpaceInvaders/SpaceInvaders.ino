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

int16_t shipX = 60;
int16_t laserX = -1;
int8_t  laserRow = -1;
bool isFired = false;

int16_t starX[3] = { 10, 60, 110 };
int8_t  starRow[3] = { 1, 4, 5 };
uint8_t starTick = 0;
uint8_t bunkerHP[3] = { 3, 3, 3 };

#define ALIEN_ROWS 3
#define ALIEN_COLS 5
uint8_t aliens[ALIEN_ROWS];
int16_t alienX = 10;
int8_t  alienRow = 2;
int8_t  alienDir = 2;
uint8_t aliveCount = 0;
bool animFrame = false;

int16_t bombX = -1;
int8_t  bombRow = -1;
bool isBombActive = false;

int16_t ufoX = -16;
bool ufoActive = false;
uint8_t ufoTick = 0;

int16_t powerX = -1;
int8_t  powerRow = -1;
bool powerActive = false;
uint8_t powerTick = 0;

unsigned long lastFrameTime = 0;
uint8_t laserTick = 0;
uint8_t alienTick = 0;
uint8_t bombTick = 0;
uint8_t marchIndex = 0;
const uint16_t marchNotes[4] PROGMEM = { 200, 150, 100, 60 };

static void drawHUD() {
  oledNumber(2, 0, score, 2);
  oledText(94, 0, F("L:"));
  oledNumber(108, 0, lives, 1);
}

static const uint8_t* bunkerSpriteFor(uint8_t hp) {
  if (hp == 3) return bunker_3;
  if (hp == 2) return bunker_2;
  if (hp == 1) return bunker_1;
  return NULL;
}

static bool hitBunker(int16_t x) {
  for (uint8_t i = 0; i < 3; i++) {
    int16_t bX = (int16_t)(15 + i * 43);
    if (bunkerHP[i] > 0 && x >= bX && x <= bX + 12) {
      bunkerHP[i]--;
      if (bunkerHP[i] == 0) oledErase(bX, 6, 12);
      else                  oledSprite(bX, 6, bunkerSpriteFor(bunkerHP[i]), 12);
      return true;
    }
  }
  return false;
}

static void resetLevel() {
  alienX = 10;
  alienRow = 2;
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
    oledSprite((int16_t)(15 + i * 43), 6, bunker_3, 12);
  }
}

void setup() {
  buddyInit();
  highScore = storageLoadScore(APP_ID_SPACEINVADERS);
}

void loop() {
  unsigned long now = millis();

  // STATE 0: SPLASH
  if (gameState == 0) {
    oledClear();
    oledSprite(16, 3, alienA_frame1, 8);
    oledSprite(104, 3, alienA_frame2, 8);
    oledSpriteLarge(48, 1, tabLogo32x32, 32, 4);
    oledBar(7, F("SPACE INVADERS"), false);
    delay(2500);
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
    resetLevel();
    gameState = 2;
    lastFrameTime = millis();
  }

  // STATE 2: PLAYING
  if (gameState == 2) {
    buddyUpdate();
    if (now - lastFrameTime < (1000 / GAME_FPS)) return;
    lastFrameTime = now;

    // --- Starfield ---
    starTick++;
    if (starTick > 3) {
      starTick = 0;
      for (uint8_t i = 0; i < 3; i++) {
        oledErase(starX[i], (uint8_t)starRow[i], 1);
        starRow[i]++;
        if (starRow[i] > 5) {
          starRow[i] = 1;
          starX[i] = (int16_t)random(0, 127);
        }
        oledSprite(starX[i], (uint8_t)starRow[i], fx_star, 1);
      }
    }

    // --- Player Ship ---
    if (btnHeld(BTN_LEFT) && shipX > 2)    shipX -= SHIP_SPEED;
    if (btnHeld(BTN_RIGHT) && shipX < 118) shipX += SHIP_SPEED;
    oledSprite(shipX, 7, custom_ship, 8, SHIP_SPEED);
    drawHUD();

    // --- Player Laser ---
    if (btnHeld(BTN_FIRE) && !isFired) {
      laserX = (int16_t)(shipX + 3);
      soundTone(800, 18);
      if (!hitBunker(laserX)) {
        laserRow = 6;
        isFired = true;
        laserTick = 0;
        oledSprite(laserX, 6, fx_laser, 2);
      }
    }

    if (isFired) {
      laserTick++;
      if (laserTick >= LASER_SPEED) {
        laserTick = 0;
        oledErase(laserX, (uint8_t)laserRow, 2);
        laserRow--;

        // UFO Hit
        if (ufoActive && laserRow == 1 && laserX >= ufoX && laserX <= ufoX + 16) {
          ufoActive = false;
          isFired = false;
          score += UFO_POINTS;
          oledSprite(ufoX, 1, fx_explosion, 8, 2);
          soundTone(2000, 40);
          delay(25);
          oledErase(ufoX, 1, 18);
        }

        // Alien Hit
        if (isFired && laserRow >= alienRow && laserRow < alienRow + ALIEN_ROWS) {
          int8_t row = (int8_t)(laserRow - alienRow);
          for (uint8_t c = 0; c < ALIEN_COLS; c++) {
            if (aliens[row] & (1 << c)) {
              int16_t ax = (int16_t)(alienX + c * 12);
              if (laserX >= ax - 1 && laserX <= ax + 8) {
                aliens[row] &= (uint8_t)~(1 << c);
                aliveCount--;
                isFired = false;
                score += (int16_t)(ALIEN_POINTS * level);
                oledSprite(ax, (uint8_t)laserRow, fx_explosion, 8);
                soundTone(2000, 25);
                delay(25);
                oledErase(ax, (uint8_t)laserRow, 8);

                if (!powerActive && random(100) < POWERUP_CHANCE) {
                  powerActive = true;
                  powerX = (int16_t)(ax + 1);
                  powerRow = laserRow;
                }
                break;
              }
            }
          }
        }

        if (isFired) {
          if (laserRow < 1) isFired = false;
          else oledSprite(laserX, (uint8_t)laserRow, fx_laser, 2);
        }
      }
    }

    // --- Aliens ---
    alienTick++;
    int16_t currentAlienSpeed = (int16_t)(ALIEN_BASE_SPEED + (aliveCount * ALIEN_SLOW_FACTOR)
                                          - (level * LEVEL_SPEED_BOOST));
    if (currentAlienSpeed < 1) currentAlienSpeed = 1;

    if (alienTick >= (uint8_t)currentAlienSpeed) {
      alienTick = 0;
      animFrame = !animFrame;
      alienX += alienDir;

      if (alienX > 66 || alienX < 2) {
        alienDir = (int8_t)(-alienDir);
        alienX += alienDir;
        alienRow++;
        oledClear();
        for (uint8_t i = 0; i < 3; i++) {
          if (bunkerHP[i] > 0) {
            oledSprite((int16_t)(15 + i * 43), 6, bunkerSpriteFor(bunkerHP[i]), 12);
          }
        }
        if (alienRow + ALIEN_ROWS > 7) {
          gameState = 3;
          return;
        }
      }

      for (uint8_t r = 0; r < ALIEN_ROWS; r++) {
        const uint8_t* sp = (r == 0) ? (animFrame ? alienA_frame1 : alienA_frame2)
                                     : (animFrame ? alienB_frame1 : alienB_frame2);
        for (uint8_t c = 0; c < ALIEN_COLS; c++) {
          if (aliens[r] & (1 << c)) {
            oledSprite((int16_t)(alienX + c * 12), (uint8_t)(alienRow + r), sp, 8, 2);
          }
        }
      }

      soundTone(pgm_read_word(&marchNotes[marchIndex]), 12);
      marchIndex = (uint8_t)((marchIndex + 1) & 0x03);

      int16_t currentBombChance = (int16_t)(BOMB_CHANCE + (level * LEVEL_BOMB_BOOST));
      if (currentBombChance > 50) currentBombChance = 50;
      if (!isBombActive && random(100) < currentBombChance) {
        uint8_t randCol = (uint8_t)random(ALIEN_COLS);
        for (int8_t r = ALIEN_ROWS - 1; r >= 0; r--) {
          if (aliens[r] & (1 << randCol)) {
            bombX = (int16_t)(alienX + randCol * 12 + 3);
            bombRow = (int8_t)(alienRow + r + 1);
            isBombActive = true;
            bombTick = 0;
            break;
          }
        }
      }

      if (aliveCount == 0) {
        level++;
        soundMelody(levelUpMelody, TAB_MELODY_LEN(levelUpMelody));
        oledClear();
        uint8_t x = oledText(36, 3, F("LEVEL "));
        oledNumber(x, 3, level);
        delay(1200);
        resetLevel();
      }
    }

    // --- Enemy Bombs ---
    if (isBombActive) {
      bombTick++;
      if (bombTick >= (LASER_SPEED * 2)) {
        bombTick = 0;
        oledErase(bombX, (uint8_t)bombRow, 3);
        bombRow++;

        if (bombRow == 6 && hitBunker(bombX)) {
          isBombActive = false;
        }

        if (isBombActive && bombRow == 7 && bombX + 2 >= shipX && bombX <= shipX + 8) {
          oledSprite(shipX, 7, fx_explosion, 8, 2);
          oledShake();
          lives--;
          isBombActive = false;
          if (lives <= 0) gameState = 3;
        } else if (bombRow > 7) {
          isBombActive = false;
        } else if (isBombActive) {
          oledSprite(bombX, (uint8_t)bombRow, fx_bomb, 3);
        }
      }
    }

    // --- Mystery UFO ---
    if (!ufoActive && random(1000) < UFO_CHANCE) {
      ufoActive = true;
      ufoX = 126;
      soundTone(1500, 25);
    }
    if (ufoActive) {
      ufoTick++;
      if (ufoTick > 1) {
        ufoTick = 0;
        ufoX -= 2;
        if (ufoX < -16) {
          ufoActive = false;
          oledErase(0, 1, 16);
        } else {
          oledSprite(ufoX, 1, ufo_sprite, 16, 2);
        }
      }
    }

    // --- Extra Life Power-Up ---
    if (powerActive) {
      powerTick++;
      if (powerTick > 3) {
        powerTick = 0;
        oledErase(powerX, (uint8_t)powerRow, 7);
        powerRow++;
        if (powerRow == 7 && powerX + 7 >= shipX && powerX <= shipX + 8) {
          lives++;
          powerActive = false;
          soundTone(1000, 80);
          soundTone(1500, 80);
        } else if (powerRow > 7) {
          powerActive = false;
        } else {
          oledSprite(powerX, (uint8_t)powerRow, fx_heart, 7);
        }
      }
    }
  }

  // STATE 3: GAME OVER
  if (gameState == 3) {
    if (score > highScore) {
      highScore = score;
      storageSaveScore(APP_ID_SPACEINVADERS, highScore);
    }
    buddyGameOver(score, gameOverMelody, TAB_MELODY_LEN(gameOverMelody));
    gameState = 1;
  }
}
