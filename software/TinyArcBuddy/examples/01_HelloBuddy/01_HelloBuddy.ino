/*
 * =========================================================================================
 * TINY ARC BUDDY - 01: HELLO BUDDY (STARTER TEMPLATE)
 * =========================================================================================
 * Copyright (c) 2026 Andreas Kucher - MIT License
 *
 * Your starting point for writing your own Tiny Arc Buddy app!
 *   - Screen size: 128 pixels wide (x = 0..127) and 8 text rows tall (row = 0..7)
 *   - Controls:    LEFT / RIGHT move the smiley, FIRE counts clicks and plays a note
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
// 8x8 pixel smiley sprite (each byte is one vertical column of 8 pixels)
const uint8_t smileySprite[] PROGMEM = {
  0x3C, 0x42, 0x95, 0xA1, 0xA1, 0x95, 0x42, 0x3C
};

// Musical scale played one note at a time when pressing FIRE
const uint16_t clickNotes[] PROGMEM = {
  NOTE_C5, NOTE_D5, NOTE_E5, NOTE_F5, NOTE_G5, NOTE_A5
};

int16_t posX = 60;
int16_t clicks = 0;

void setup() {
  buddyInit();
  buddySplash("HELLO BUDDY!", 2000);
  buddyCredits(EVENT_LINE1, EVENT_LINE2, OWNER_NAME, BUILD_DATE);
  btnWaitFire();

  oledClear();
  oledTextCenter(0, "HELLO " OWNER_NAME "!");
  oledHLine(0, 1, 128);
  oledText(4, 2, "CLICKS:");
  oledNumber(52, 2, clicks, 3);
  oledProgress(4, 3, 120, 0);
  oledSprite(posX, 5, smileySprite, 8, 2);
  oledFooter("L/R:MOVE  F:CLICK");
}

void loop() {
  buddyUpdate();

  // Hold LEFT or RIGHT to move the smiley smoothly across row 5
  if (btnHeld(BTN_LEFT) && posX > 2) {
    posX -= 2;
    oledSprite(posX, 5, smileySprite, 8, 2);
  }
  if (btnHeld(BTN_RIGHT) && posX < 118) {
    posX += 2;
    oledSprite(posX, 5, smileySprite, 8, 2);
  }

  // Press FIRE once to count up, fill the bar, and play a note
  if (btnPressed(BTN_FIRE)) {
    clicks++;
    oledNumber(52, 2, clicks, 3);
    oledProgress(4, 3, 120, (uint8_t)((clicks * 10) % 110));

    uint16_t note = pgm_read_word(&clickNotes[(clicks - 1) % 6]);
    soundTone(note, 45);
  }

  delay(20);
}
