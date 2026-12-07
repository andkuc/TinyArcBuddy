/*
 * =========================================================================================
 * TINY ARC BUDDY - EDUCATIONAL EMBEDDED PLATFORM
 * Copyright (c) 2026 Andreas Kucher - MIT License
 * =========================================================================================
 */

#ifndef TINY_ARC_BUDDY_H
#define TINY_ARC_BUDDY_H

#include <Arduino.h>
#include <avr/io.h>
#include <avr/pgmspace.h>
#include <avr/eeprom.h>

// Hardware pin mapping (Tiny Arc Buddy Rev 1.0 & 1.1)
#define TAB_BTN_LEFT   PB0
#define TAB_BUZZER     PB1
#define TAB_BTN_RIGHT  PB2
#define TAB_OLED_SDA   PB3
#define TAB_OLED_SCL   PB4
// PB5 (RESET / ADC0) is FIRE button via 10k/68k voltage divider

#define TAB_OLED_ADDR  0x78
#define TAB_FIRE_THRESH 950

// Unique EEPROM App IDs (prevents stale highscores across apps)
#define APP_ID_BRICKBREAKER  0xB1
#define APP_ID_SPACEINVADERS 0x51
#define APP_ID_TETRIS        0x7E
#define APP_ID_SNAKE         0x5A

// Shared 32x32 splash logo (defined in TinyArcBuddyLogo.h / TinyArcBuddy.cpp)
extern const uint8_t tabLogo32x32[] PROGMEM;

// --- Initialization ---
void buddyInit();

// --- Low-Level Artifact-Free I2C & SSD1306 ---
void i2cStart();
void i2cStop();
void i2cWrite(uint8_t data);
void oledCommand(uint8_t cmd);
void oledSetCursor(uint8_t x, uint8_t page);
void oledBeginData(uint8_t x, uint8_t page);
void oledEndData();
void oledClear();
void oledClearPage(uint8_t page);
void oledShake();

// --- Text & Numbers ---
void drawChar(uint8_t x, uint8_t page, char c);
void drawChar2x(uint8_t x, uint8_t startPage, char c);
void drawString(uint8_t x, uint8_t page, const char* str);
void drawStringCentered(uint8_t page, const char* str);
void drawStringPGM(uint8_t x, uint8_t page, const char* pgmStr);
void drawInt(uint8_t x, uint8_t page, int val, uint8_t padSpaces = 0);
void drawLong(uint8_t x, uint8_t page, long val, uint8_t padSpaces = 0);
void drawFixedPoint2(uint8_t x, uint8_t page, long val100);
void drawFixedPoint3(uint8_t x, uint8_t page, uint32_t val1000);
void clearRestOfLine(uint8_t x, uint8_t page);

// --- Sprites & Shapes ---
void drawSprite(int x, uint8_t page, const uint8_t* spritePGM, uint8_t width, uint8_t eraseMargin = 0);
void drawLargeSprite(uint8_t x, uint8_t startPage, const uint8_t* spritePGM, uint8_t width, uint8_t pages);
void drawFrame(uint8_t x, uint8_t startPage, uint8_t width, uint8_t pages);

// --- Audio ---
void beep(int freq, int durationMs);
void playMelody(const int* notesPGM, const int* durationsPGM, uint8_t length);

// --- Input ---
bool readLeft();
bool readRight();
uint16_t readFireRaw();
bool readFire();
void waitForFire();

// --- Standard Workshop Screens ---
void showSplash(const char* appTitle, uint16_t durationMs = 2500);
void showCredits(const char* eventLine1, const char* eventLine2,
                 const char* ownerName, const char* buildDate,
                 int highScore = -1, const char* prompt = "> PRESS FIRE");

// --- Highscore EEPROM (with App-ID Signature) ---
int loadHighScore(uint8_t appId);
void saveHighScore(uint8_t appId, int score);

#endif
