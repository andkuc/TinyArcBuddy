/*
 * =========================================================================================
 * TINY ARC BUDDY - 01: HELLO BUDDY (STARTER TEMPLATE)
 * =========================================================================================
 * Copyright (c) 2026 Andreas Kucher - MIT License
 *
 * A clean starter sketch for students who want to write their own Tiny Arc Buddy app!
 * =========================================================================================
 */

#include <TinyArcBuddy.h>

// ==============================================================================
// ZONE 1: APP SETTINGS (Modify These!)
// ==============================================================================
#define OWNER_NAME  "ANNA"
#define BUILD_DATE  "25.04.2026"
#define EVENT_LINE1 "GIRLS' DAY"
#define EVENT_LINE2 "@ HTL KAINDORF"

// ==============================================================================
// ZONE 2: YOUR OWN LITTLE PROGRAM!
// ==============================================================================
const uint8_t smileySprite[] PROGMEM = {
  0x3C, 0x42, 0x95, 0xA1, 0xA1, 0x95, 0x42, 0x3C
};

int posX = 60;
int counter = 0;

void setup() {
  buddyInit();
  showSplash("HELLO BUDDY!", 2000);
  showCredits(EVENT_LINE1, EVENT_LINE2, OWNER_NAME, BUILD_DATE);
  waitForFire();

  oledClear();
  drawStringCentered(0, "HELLO " OWNER_NAME "!");
  drawString(4, 2, "CLICKS:");
  drawInt(52, 2, counter, 3);
  drawSprite(posX, 5, smileySprite, 8, 2);
}

void loop() {
  if (readLeft() && posX > 2) {
    posX -= 2;
    drawSprite(posX, 5, smileySprite, 8, 2);
  }
  if (readRight() && posX < 118) {
    posX += 2;
    drawSprite(posX, 5, smileySprite, 8, 2);
  }
  if (readFire()) {
    counter++;
    drawInt(52, 2, counter, 3);
    beep(880 + (counter % 6) * 120, 40);
    while (readFire()) { delay(10); }
  }
  delay(25);
}
