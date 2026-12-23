#!/usr/bin/env python3
"""
Generates and validates the k-comp-configurator Driver Pack v3
(kcomp-driver-pack/3 + kcomp-driver-pack-l10n/3 in en, de, sq)
for the Tiny Arc Buddy (ATtiny85 @ 8 MHz) flat C v3 library.

Verifies:
  - Every declared entrypoint header and API function exists in software/TinyArcBuddy/src/
  - Zero policy-forbidden terms ("Arduino") and zero school names in pack texts
  - Deterministic SHA-256 pack-lock.json compatible with k-comp-configurator scripts/sync-sources.mjs
  - configurator/board.json compile.packageIndexUrl pins the release asset of compile.coreVersion
"""

import argparse
import hashlib
import json
import pathlib
import re
import sys

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent
LIB_SRC_DIR = REPO_ROOT / "software" / "TinyArcBuddy" / "src"
DEFAULT_OUT_DIR = REPO_ROOT / "dist" / "packs" / "tinyarcbuddy-avr-v1"

PACK_ID = "tinyarcbuddy-avr-v1"
PACK_VERSION = "3.0.0"
SOURCE_REPO = "https://github.com/andkuc/TinyArcBuddy"
SOURCE_REPO_SLUG = SOURCE_REPO.removeprefix("https://github.com/")


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


class _ForbiddenTermGuard:
    """Policy guard for pack/board texts without spelling out restricted names in source.

    Brand terms are matched by plain regex. Bus names are allowed: I2C is preferred, and if a
    part needs another bus (e.g. SPI), ask the maintainer first (README.md).
    Institution names are matched by the SHA-256 of each lowercased word, so they never appear
    in clear text in this repo.
    ``search()`` returns a regular ``re.Match`` (``group(0)`` = offending word) or ``None``.
    """

    _PLAIN_RE = re.compile(r"\bArduino\b", re.IGNORECASE)
    _WORD_RE = re.compile(r"\b\w+\b")
    _HASHED_WORDS = frozenset({
        "c13d35852f6c00caf2ab27f605b4f1a65ddaf979c56a999aa0c7dede8f07e126",
        "0759bd8dec1f1f9b2dc998b84badd4d58eda386c1a05ec4631b4b26116a61b81",
    })

    def search(self, text: str):
        plain = self._PLAIN_RE.search(text)
        hashed = None
        for word in self._WORD_RE.finditer(text):
            if sha256_text(word.group(0).lower()) in self._HASHED_WORDS:
                hashed = word
                break
        if plain and hashed:
            return plain if plain.start() <= hashed.start() else hashed
        return plain or hashed


FORBIDDEN_RE = _ForbiddenTermGuard()


def build_pack_core(source_ref: str) -> dict:
    return {
        "schema": "kcomp-driver-pack/3",
        "packId": PACK_ID,
        "packVersion": PACK_VERSION,
        "codeProfileId": "board-driver-cpp",
        "language": "cpp",
        "ecosystem": "tinyarcbuddy-avr",
        "license": "MIT",
        "sourceRepo": SOURCE_REPO,
        "sourceRef": source_ref,
        "locales": ["en", "de", "sq"],
        "supportedMcus": ["attiny85"],
        "drivers": [
            {
                "driverId": "tab_oled",
                "library": "TinyArcBuddy",
                "entrypoint": "tab_oled.h",
                "domainCode": "01",
                "componentIds": ["onboard_oled"],
                "targets": ["attiny85"],
                "compatByMcu": {"attiny85": "verified"},
                "cardinality": {
                    "maxInstances": 1,
                    "multiInstanceMode": "singleton",
                    "reasonCode": "fixed_onboard_hardware",
                },
                "sramBytes": {"default": 0},
                "flashBytes": {"default": 980},
                "mcuResources": {
                    "fixedPinsByMcu": {"attiny85": ["PB3", "PB4"]},
                    "exclusiveGroups": ["tab-i2c-bitbang"],
                },
                "conflictsWith": [],
                "pinConstraints": [
                    {
                        "pinId": "sda",
                        "requiredCapabilities": ["digital_out"],
                        "fixedPinByMcu": {"attiny85": "PB3"},
                        "noteCode": "bitbang_i2c_sda",
                    },
                    {
                        "pinId": "scl",
                        "requiredCapabilities": ["digital_out"],
                        "fixedPinByMcu": {"attiny85": "PB4"},
                        "noteCode": "bitbang_i2c_scl",
                    },
                ],
                "loopContract": {
                    "required": False,
                    "blocking": False,
                    "delaySensitive": False,
                },
                "depends": [],
                "api": {
                    "macros": [
                        "TAB_OLED_WIDTH",
                        "TAB_OLED_HEIGHT",
                        "TAB_OLED_ROWS",
                        "TAB_OLED_SDA",
                        "TAB_OLED_SCL",
                        "TAB_OLED_ADDR",
                    ],
                    "functions": [
                        {
                            "name": "oledInit",
                            "sig": "void oledInit();",
                            "call": "oledInit();",
                            "phase": "init",
                            "returns": "void",
                            "params": [],
                        },
                        {
                            "name": "oledClear",
                            "sig": "void oledClear();",
                            "call": "oledClear();",
                            "phase": "act",
                            "returns": "void",
                            "params": [],
                        },
                        {
                            "name": "oledClearRow",
                            "sig": "void oledClearRow(uint8_t row);",
                            "call": "oledClearRow(3);",
                            "phase": "act",
                            "returns": "void",
                            "params": [{"name": "row", "type": "uint8_t"}],
                        },
                        {
                            "name": "oledText",
                            "sig": "uint8_t oledText(uint8_t x, uint8_t row, const char* text);",
                            "call": "oledText(4, 2, \"HELLO!\");",
                            "phase": "act",
                            "returns": "uint8_t",
                            "params": [
                                {"name": "x", "type": "uint8_t"},
                                {"name": "row", "type": "uint8_t"},
                                {"name": "text", "type": "const char*"},
                            ],
                        },
                        {
                            "name": "oledTextCenter",
                            "sig": "void oledTextCenter(uint8_t row, const char* text);",
                            "call": "oledTextCenter(0, \"HELLO!\");",
                            "phase": "act",
                            "returns": "void",
                            "params": [
                                {"name": "row", "type": "uint8_t"},
                                {"name": "text", "type": "const char*"},
                            ],
                        },
                        {
                            "name": "oledBar",
                            "sig": "void oledBar(uint8_t row, const char* text, bool inverted = true);",
                            "call": "oledBar(0, \"MENU\", true);",
                            "phase": "act",
                            "returns": "void",
                            "params": [
                                {"name": "row", "type": "uint8_t"},
                                {"name": "text", "type": "const char*"},
                                {"name": "inverted", "type": "bool"},
                            ],
                        },
                        {
                            "name": "oledNumber",
                            "sig": "uint8_t oledNumber(uint8_t x, uint8_t row, int32_t value, uint8_t clearChars = 0);",
                            "call": "oledNumber(52, 2, score, 3);",
                            "phase": "act",
                            "returns": "uint8_t",
                            "params": [
                                {"name": "x", "type": "uint8_t"},
                                {"name": "row", "type": "uint8_t"},
                                {"name": "value", "type": "int32_t"},
                                {"name": "clearChars", "type": "uint8_t"},
                            ],
                        },
                        {
                            "name": "oledFixed",
                            "sig": "uint8_t oledFixed(uint8_t x, uint8_t row, int32_t scaledValue, uint8_t decimals, uint8_t clearChars = 0);",
                            "call": "oledFixed(4, 3, 314, 2);",
                            "phase": "act",
                            "returns": "uint8_t",
                            "params": [
                                {"name": "x", "type": "uint8_t"},
                                {"name": "row", "type": "uint8_t"},
                                {"name": "scaledValue", "type": "int32_t"},
                                {"name": "decimals", "type": "uint8_t"},
                                {"name": "clearChars", "type": "uint8_t"},
                            ],
                        },
                        {
                            "name": "oledSprite",
                            "sig": "void oledSprite(int16_t x, uint8_t row, const uint8_t* spritePGM, uint8_t width, uint8_t eraseMargin = 0);",
                            "call": "oledSprite(60, 5, smiley, 8, 2);",
                            "phase": "act",
                            "returns": "void",
                            "params": [
                                {"name": "x", "type": "int16_t"},
                                {"name": "row", "type": "uint8_t"},
                                {"name": "spritePGM", "type": "const uint8_t*"},
                                {"name": "width", "type": "uint8_t"},
                                {"name": "eraseMargin", "type": "uint8_t"},
                            ],
                        },
                        {
                            "name": "oledErase",
                            "sig": "void oledErase(int16_t x, uint8_t row, uint8_t width);",
                            "call": "oledErase(60, 5, 8);",
                            "phase": "act",
                            "returns": "void",
                            "params": [
                                {"name": "x", "type": "int16_t"},
                                {"name": "row", "type": "uint8_t"},
                                {"name": "width", "type": "uint8_t"},
                            ],
                        },
                        {
                            "name": "oledProgress",
                            "sig": "void oledProgress(uint8_t x, uint8_t row, uint8_t width, uint8_t percent);",
                            "call": "oledProgress(4, 4, 120, 50);",
                            "phase": "act",
                            "returns": "void",
                            "params": [
                                {"name": "x", "type": "uint8_t"},
                                {"name": "row", "type": "uint8_t"},
                                {"name": "width", "type": "uint8_t"},
                                {"name": "percent", "type": "uint8_t"},
                            ],
                        },
                        {
                            "name": "oledFrame",
                            "sig": "void oledFrame(uint8_t x, uint8_t topRow, uint8_t width, uint8_t rows);",
                            "call": "oledFrame(32, 1, 64, 5);",
                            "phase": "act",
                            "returns": "void",
                            "params": [
                                {"name": "x", "type": "uint8_t"},
                                {"name": "topRow", "type": "uint8_t"},
                                {"name": "width", "type": "uint8_t"},
                                {"name": "rows", "type": "uint8_t"},
                            ],
                        },
                        {
                            "name": "oledBlock",
                            "sig": "void oledBlock(int16_t x, int16_t y, uint8_t width, uint8_t height, bool on);",
                            "call": "oledBlock(62, 30, 4, 4, true);",
                            "phase": "act",
                            "returns": "void",
                            "params": [
                                {"name": "x", "type": "int16_t"},
                                {"name": "y", "type": "int16_t"},
                                {"name": "width", "type": "uint8_t"},
                                {"name": "height", "type": "uint8_t"},
                                {"name": "on", "type": "bool"},
                            ],
                        },
                        {
                            "name": "oledContrast",
                            "sig": "void oledContrast(uint8_t contrast);",
                            "call": "oledContrast(0xCF);",
                            "phase": "config",
                            "returns": "void",
                            "params": [{"name": "contrast", "type": "uint8_t"}],
                        },
                        {
                            "name": "oledInvert",
                            "sig": "void oledInvert(bool inverted);",
                            "call": "oledInvert(false);",
                            "phase": "config",
                            "returns": "void",
                            "params": [{"name": "inverted", "type": "bool"}],
                        },
                        {
                            "name": "oledShake",
                            "sig": "void oledShake();",
                            "call": "oledShake();",
                            "phase": "act",
                            "returns": "void",
                            "params": [],
                            "blocking": True,
                            "maxBlockingMs": 240,
                        },
                    ],
                },
                "codeTemplates": {
                    "default": {
                        "includes": ["#include <TinyArcBuddy.h>"],
                        "setup": ["oledInit();", "oledTextCenter(3, \"HELLO!\");"],
                        "loop": [],
                    }
                },
            },
            {
                "driverId": "tab_input",
                "library": "TinyArcBuddy",
                "entrypoint": "tab_input.h",
                "domainCode": "01",
                "componentIds": ["onboard_buttons"],
                "targets": ["attiny85"],
                "compatByMcu": {"attiny85": "verified"},
                "cardinality": {
                    "maxInstances": 1,
                    "multiInstanceMode": "singleton",
                    "reasonCode": "fixed_onboard_hardware",
                },
                "sramBytes": {"default": 18},
                "flashBytes": {"default": 380},
                "mcuResources": {
                    "fixedPinsByMcu": {"attiny85": ["PB0", "PB2", "PB5"]},
                },
                "conflictsWith": [],
                "pinConstraints": [
                    {
                        "pinId": "left",
                        "requiredCapabilities": ["digital_in"],
                        "fixedPinByMcu": {"attiny85": "PB0"},
                        "noteCode": "active_high_10k_pulldown",
                    },
                    {
                        "pinId": "right",
                        "requiredCapabilities": ["digital_in"],
                        "fixedPinByMcu": {"attiny85": "PB2"},
                        "noteCode": "active_high_10k_pulldown",
                    },
                    {
                        "pinId": "fire",
                        "requiredCapabilities": ["analog_in"],
                        "fixedPinByMcu": {"attiny85": "PB5"},
                        "noteCode": "reset_adc0_10k_68k_divider",
                    },
                ],
                "loopContract": {
                    "required": True,
                    "updateFn": "btnUpdate()",
                    "maxPeriodMs": 20,
                    "blocking": False,
                    "delaySensitive": True,
                },
                "depends": [],
                "api": {
                    "macros": ["BTN_LEFT", "BTN_RIGHT", "BTN_FIRE", "TAB_FIRE_PRESS_THRESH"],
                    "functions": [
                        {
                            "name": "btnInit",
                            "sig": "void btnInit();",
                            "call": "btnInit();",
                            "phase": "init",
                            "returns": "void",
                            "params": [],
                        },
                        {
                            "name": "btnUpdate",
                            "sig": "void btnUpdate();",
                            "call": "btnUpdate();",
                            "phase": "update",
                            "returns": "void",
                            "params": [],
                        },
                        {
                            "name": "btnHeld",
                            "sig": "bool btnHeld(uint8_t btn);",
                            "call": "if (btnHeld(BTN_LEFT)) {}",
                            "phase": "read",
                            "returns": "bool",
                            "params": [{"name": "btn", "type": "uint8_t"}],
                        },
                        {
                            "name": "btnPressed",
                            "sig": "bool btnPressed(uint8_t btn);",
                            "call": "if (btnPressed(BTN_FIRE)) {}",
                            "phase": "read",
                            "returns": "bool",
                            "params": [{"name": "btn", "type": "uint8_t"}],
                        },
                        {
                            "name": "btnClicked",
                            "sig": "bool btnClicked(uint8_t btn);",
                            "call": "if (btnClicked(BTN_FIRE)) {}",
                            "phase": "read",
                            "returns": "bool",
                            "params": [{"name": "btn", "type": "uint8_t"}],
                        },
                        {
                            "name": "btnLongPressed",
                            "sig": "bool btnLongPressed(uint8_t btn);",
                            "call": "if (btnLongPressed(BTN_FIRE)) {}",
                            "phase": "read",
                            "returns": "bool",
                            "params": [{"name": "btn", "type": "uint8_t"}],
                        },
                        {
                            "name": "btnRepeat",
                            "sig": "bool btnRepeat(uint8_t btn);",
                            "call": "if (btnRepeat(BTN_RIGHT)) {}",
                            "phase": "read",
                            "returns": "bool",
                            "params": [{"name": "btn", "type": "uint8_t"}],
                        },
                        {
                            "name": "btnBack",
                            "sig": "bool btnBack();",
                            "call": "if (btnBack()) {}",
                            "phase": "read",
                            "returns": "bool",
                            "params": [],
                        },
                        {
                            "name": "btnWaitFire",
                            "sig": "void btnWaitFire();",
                            "call": "btnWaitFire();",
                            "phase": "act",
                            "returns": "void",
                            "params": [],
                            "blocking": True,
                        },
                        {
                            "name": "btnFireAdc",
                            "sig": "uint16_t btnFireAdc();",
                            "call": "uint16_t adc = btnFireAdc();",
                            "phase": "read",
                            "returns": "uint16_t",
                            "params": [],
                        },
                    ],
                },
                "codeTemplates": {
                    "default": {
                        "includes": ["#include <TinyArcBuddy.h>"],
                        "setup": ["btnInit();"],
                        "loop": [
                            "btnUpdate();",
                            "if (btnClicked(BTN_FIRE)) {",
                            "  // Action on FIRE click",
                            "}",
                        ],
                    }
                },
            },
            {
                "driverId": "tab_audio",
                "library": "TinyArcBuddy",
                "entrypoint": "tab_audio.h",
                "domainCode": "01",
                "componentIds": ["onboard_buzzer"],
                "targets": ["attiny85"],
                "compatByMcu": {"attiny85": "verified"},
                "cardinality": {
                    "maxInstances": 1,
                    "multiInstanceMode": "singleton",
                    "reasonCode": "fixed_onboard_hardware",
                },
                "sramBytes": {"default": 1},
                "flashBytes": {"default": 220},
                "mcuResources": {
                    "dips": [1],
                    "fixedPinsByMcu": {"attiny85": ["PB1"]},
                },
                "conflictsWith": [],
                "pinConstraints": [
                    {
                        "pinId": "sig",
                        "requiredCapabilities": ["digital_out"],
                        "fixedPinByMcu": {"attiny85": "PB1"},
                        "noteCode": "onboard_dip_s1_isp_isolation",
                    }
                ],
                "loopContract": {
                    "required": False,
                    "blocking": True,
                    "maxBlockingMs": 500,
                    "delaySensitive": False,
                },
                "depends": [],
                "api": {
                    "macros": [
                        "TAB_BUZZER",
                        "NOTE_C4",
                        "NOTE_D4",
                        "NOTE_E4",
                        "NOTE_G4",
                        "NOTE_A4",
                        "NOTE_C5",
                        "NOTE_PAUSE",
                        "TAB_MELODY_LEN",
                    ],
                    "functions": [
                        {
                            "name": "soundInit",
                            "sig": "void soundInit();",
                            "call": "soundInit();",
                            "phase": "init",
                            "returns": "void",
                            "params": [],
                        },
                        {
                            "name": "soundTone",
                            "sig": "void soundTone(uint16_t freqHz, uint16_t durationMs);",
                            "call": "soundTone(NOTE_C5, 100);",
                            "phase": "act",
                            "returns": "void",
                            "params": [
                                {"name": "freqHz", "type": "uint16_t"},
                                {"name": "durationMs", "type": "uint16_t"},
                            ],
                            "blocking": True,
                        },
                        {
                            "name": "soundMelody",
                            "sig": "void soundMelody(const TabNote* notesPGM, uint8_t length);",
                            "call": "soundMelody(myMelody, TAB_MELODY_LEN(myMelody));",
                            "phase": "act",
                            "returns": "void",
                            "params": [
                                {"name": "notesPGM", "type": "const TabNote*"},
                                {"name": "length", "type": "uint8_t"},
                            ],
                            "blocking": True,
                        },
                        {
                            "name": "soundClick",
                            "sig": "void soundClick();",
                            "call": "soundClick();",
                            "phase": "act",
                            "returns": "void",
                            "params": [],
                            "blocking": True,
                        },
                        {
                            "name": "soundOk",
                            "sig": "void soundOk();",
                            "call": "soundOk();",
                            "phase": "act",
                            "returns": "void",
                            "params": [],
                            "blocking": True,
                        },
                        {
                            "name": "soundBack",
                            "sig": "void soundBack();",
                            "call": "soundBack();",
                            "phase": "act",
                            "returns": "void",
                            "params": [],
                            "blocking": True,
                        },
                        {
                            "name": "soundError",
                            "sig": "void soundError();",
                            "call": "soundError();",
                            "phase": "act",
                            "returns": "void",
                            "params": [],
                            "blocking": True,
                        },
                        {
                            "name": "soundMute",
                            "sig": "void soundMute(bool muted);",
                            "call": "soundMute(false);",
                            "phase": "config",
                            "returns": "void",
                            "params": [{"name": "muted", "type": "bool"}],
                        },
                    ],
                },
                "codeTemplates": {
                    "default": {
                        "includes": ["#include <TinyArcBuddy.h>"],
                        "setup": ["soundInit();", "soundTone(NOTE_C5, 100);"],
                        "loop": [],
                    }
                },
            },
            {
                "driverId": "tab_storage",
                "library": "TinyArcBuddy",
                "entrypoint": "tab_storage.h",
                "domainCode": "02",
                "componentIds": ["onboard_eeprom"],
                "targets": ["attiny85"],
                "compatByMcu": {"attiny85": "verified"},
                "cardinality": {
                    "maxInstances": 1,
                    "multiInstanceMode": "singleton",
                    "reasonCode": "internal_mcu_eeprom",
                },
                "sramBytes": {"default": 0},
                "flashBytes": {"default": 160},
                "mcuResources": {},
                "conflictsWith": [],
                "pinConstraints": [],
                "loopContract": {
                    "required": False,
                    "blocking": False,
                    "delaySensitive": False,
                },
                "depends": [],
                "api": {
                    "macros": [
                        "APP_ID_BRICKBREAKER",
                        "APP_ID_SPACEINVADERS",
                        "APP_ID_TETRIS",
                        "APP_ID_SNAKE",
                        "APP_ID_CUSTOM",
                    ],
                    "functions": [
                        {
                            "name": "storageLoadScore",
                            "sig": "int16_t storageLoadScore(uint8_t appId);",
                            "call": "int16_t hi = storageLoadScore(APP_ID_CUSTOM);",
                            "phase": "read",
                            "returns": "int16_t",
                            "params": [{"name": "appId", "type": "uint8_t"}],
                        },
                        {
                            "name": "storageSaveScore",
                            "sig": "void storageSaveScore(uint8_t appId, int16_t score);",
                            "call": "storageSaveScore(APP_ID_CUSTOM, score);",
                            "phase": "act",
                            "returns": "void",
                            "params": [
                                {"name": "appId", "type": "uint8_t"},
                                {"name": "score", "type": "int16_t"},
                            ],
                        },
                        {
                            "name": "storageLoadSettings",
                            "sig": "bool storageLoadSettings(TabSettings* out);",
                            "call": "storageLoadSettings(&cfg);",
                            "phase": "read",
                            "returns": "bool",
                            "params": [{"name": "out", "type": "TabSettings*"}],
                        },
                        {
                            "name": "storageSaveSettings",
                            "sig": "void storageSaveSettings(const TabSettings* settings);",
                            "call": "storageSaveSettings(&cfg);",
                            "phase": "act",
                            "returns": "void",
                            "params": [{"name": "settings", "type": "const TabSettings*"}],
                        },
                    ],
                },
                "codeTemplates": {
                    "default": {
                        "includes": ["#include <TinyArcBuddy.h>"],
                        "globals": ["int16_t highScore = 0;"],
                        "setup": ["highScore = storageLoadScore(APP_ID_CUSTOM);"],
                        "loop": [],
                    }
                },
            },
        ],
    }


def build_l10n(locale: str) -> dict:
    if locale == "en":
        drivers = {
            "tab_oled": {
                "title": "0.96\" OLED Display (128x64)",
                "summary": "Draws text, numbers, sprites, frames, blocks, and progress bars directly onto 8 rows (0..7) without needing screen RAM.",
                "cardinalityNote": "Fixed to the onboard 128x64 OLED display on PB3 (SDA) and PB4 (SCL).",
                "apiDocs": {
                    "oledInit": {"desc": "Starts the OLED display and clears the screen."},
                    "oledClear": {"desc": "Erases the entire screen (all 8 rows)."},
                    "oledClearRow": {"desc": "Erases one full text row (0..7)."},
                    "oledText": {"desc": "Writes text at pixel column x (0..127) and row (0..7); accepts \"TEXT\" or F(\"TEXT\")."},
                    "oledTextCenter": {"desc": "Writes centered text on the given row (0..7)."},
                    "oledBar": {"desc": "Draws a full-width centered banner bar (inverted = white bar with black text)."},
                    "oledNumber": {"desc": "Displays an integer; optional clearChars erases leftover digits on the right."},
                    "oledFixed": {"desc": "Displays a scaled integer as a decimal number (e.g. 314 with 2 decimals -> 3.14)."},
                    "oledSprite": {"desc": "Draws an 8-pixel-tall PROGMEM sprite; optional eraseMargin clears movement trails."},
                    "oledErase": {"desc": "Clears a horizontal area of the given pixel width on one row."},
                    "oledProgress": {"desc": "Draws a framed progress bar (0..100%) on one row."},
                    "oledFrame": {"desc": "Draws a rectangular border box spanning one or more rows."},
                    "oledBlock": {"desc": "Draws or erases a filled rectangle (1..8 px tall) at any pixel y (0..63)."},
                    "oledContrast": {"desc": "Sets display brightness (0..255)."},
                    "oledInvert": {"desc": "Swaps black and white pixels across the whole screen."},
                    "oledShake": {"desc": "Plays a short screen-shake effect (great for game hits)."},
                },
                "pitfalls": [
                    {
                        "id": "oled-no-framebuffer",
                        "severity": "warning",
                        "category": "memory",
                        "text": "The chip only has 512 bytes of RAM, so there is no full-screen image buffer. Draw directly into rows 0..7 and wrap fixed text in F(\"TEXT\") in larger apps.",
                    },
                    {
                        "id": "oled-leftover-digits",
                        "severity": "tip",
                        "category": "memory",
                        "text": "When overwriting a longer number like 100 with 9, the trailing zeros stay on screen unless you pass clearChars to oledNumber(x, row, value, 2) or clear the row.",
                    },
                ],
            },
            "tab_input": {
                "title": "3 Buttons (LEFT, RIGHT, FIRE)",
                "summary": "Reads all three game buttons cleanly and detects held buttons, single presses, short clicks, long presses, auto-repeat, and LEFT+RIGHT.",
                "cardinalityNote": "Fixed to PB0 (LEFT), PB2 (RIGHT), and PB5/ADC0 (FIRE).",
                "loopHint": "Call btnUpdate() regularly inside loop() (about <= 20 ms) without long delay() pauses.",
                "apiDocs": {
                    "btnInit": {"desc": "Prepares all 3 buttons and ignores any button already held at startup."},
                    "btnUpdate": {"desc": "Reads all 3 buttons and updates held, press, click, long-press, and repeat states."},
                    "btnHeld": {"desc": "Returns true as long as the chosen button (BTN_LEFT, BTN_RIGHT, BTN_FIRE) is held down."},
                    "btnPressed": {"desc": "Returns true once in the exact moment the button is pressed."},
                    "btnClicked": {"desc": "Returns true once after a short click (ideal for OK / confirm)."},
                    "btnLongPressed": {"desc": "Returns true once when a button is held longer than half a second."},
                    "btnRepeat": {"desc": "Fires on press and repeats while held (ideal for menus and changing numbers)."},
                    "btnBack": {"desc": "Returns true on a long FIRE hold or when LEFT and RIGHT are pressed together."},
                    "btnWaitFire": {"desc": "Waits with a short beep until FIRE is pressed and released."},
                    "btnFireAdc": {"desc": "Reads the raw voltage value on FIRE (~1023 idle, ~892 pressed; useful for testing)."},
                },
                "pitfalls": [
                    {
                        "id": "buttons-missing-update",
                        "severity": "critical",
                        "category": "timing",
                        "text": "If btnUpdate() is missing from loop() or delayed by long delay() pauses, btnPressed(), btnClicked(), and btnLongPressed() will miss inputs or feel sluggish.",
                    },
                    {
                        "id": "buttons-edge-vs-held",
                        "severity": "tip",
                        "category": "timing",
                        "text": "btnPressed() and btnClicked() are only true for a single loop() pass (great for counting or jumping). Use btnHeld() for smooth continuous movement.",
                    },
                ],
            },
            "tab_audio": {
                "title": "Passive Buzzer (Mini Speaker)",
                "summary": "Plays retro sound effects, tones using musical NOTE_* names, and compact melodies on PB1 behind mute switch S1.",
                "cardinalityNote": "Fixed to the onboard passive buzzer on PB1 behind DIP switch S1.",
                "apiDocs": {
                    "soundInit": {"desc": "Prepares the buzzer pin PB1 in a quiet, safe state."},
                    "soundTone": {"desc": "Plays a tone at the given frequency or NOTE_* constant for durationMs milliseconds."},
                    "soundMelody": {"desc": "Plays a PROGMEM array of TabNote { note, ms } entries."},
                    "soundClick": {"desc": "Plays a very short menu tick sound."},
                    "soundOk": {"desc": "Plays a friendly confirmation beep."},
                    "soundBack": {"desc": "Plays a lower back/cancel beep."},
                    "soundError": {"desc": "Plays a deep error tone."},
                    "soundMute": {"desc": "Mutes or unmutes all sound output in software."},
                },
                "pitfalls": [
                    {
                        "id": "buzzer-dip-s1-isp",
                        "severity": "critical",
                        "category": "wiring",
                        "text": "Switch DIP S1 to OFF before flashing via USBasp so the buzzer does not disturb programming. Switch S1 back to ON afterwards or the buzzer stays silent.",
                    },
                    {
                        "id": "buzzer-blocking-tone",
                        "severity": "warning",
                        "category": "timing",
                        "text": "soundTone() and soundMelody() pause the sketch while playing. Keep in-game effects short (10..40 ms) so motion and buttons stay responsive.",
                    },
                ],
            },
            "tab_storage": {
                "title": "Permanent EEPROM Storage (512 B)",
                "summary": "Saves App-ID tagged high scores and settings inside the chip's 512-byte permanent memory so data survives battery swaps.",
                "apiDocs": {
                    "storageLoadScore": {"desc": "Loads the saved high score for the given App ID, or returns 0 if none is stored yet."},
                    "storageSaveScore": {"desc": "Saves a high score (0..9999) for the given App ID without wearing out unchanged bytes."},
                    "storageLoadSettings": {"desc": "Loads saved device settings or fills default values if none are stored yet."},
                    "storageSaveSettings": {"desc": "Saves device settings with an integrity check into EEPROM."},
                },
                "pitfalls": [
                    {
                        "id": "eeprom-wear",
                        "severity": "tip",
                        "category": "memory",
                        "text": "Permanent memory supports a finite number of writes. Save high scores only on Game Over or a new record, never on every loop() pass.",
                    }
                ],
            },
        }
    elif locale == "de":
        drivers = {
            "tab_oled": {
                "title": "0,96\" OLED-Display (128x64)",
                "summary": "Zeichnet Texte, Zahlen, Figuren, Rahmen, Blöcke und Fortschrittsbalken direkt in 8 Zeilen (0..7) ohne Bildspeicher im RAM.",
                "cardinalityNote": "Fest mit dem Onboard-OLED (128x64) an PB3 (SDA) und PB4 (SCL) verbunden.",
                "apiDocs": {
                    "oledInit": {"desc": "Startet das OLED-Display und löscht den Bildschirm."},
                    "oledClear": {"desc": "Löscht den gesamten Bildschirm (alle 8 Zeilen)."},
                    "oledClearRow": {"desc": "Löscht eine komplette Textzeile (0..7)."},
                    "oledText": {"desc": "Schreibt Text ab Spalte x (0..127) in Zeile row (0..7); akzeptiert \"TEXT\" oder F(\"TEXT\")."},
                    "oledTextCenter": {"desc": "Schreibt Text zentriert in die gewählte Zeile (0..7)."},
                    "oledBar": {"desc": "Zeichnet einen zentrierten Balken über die ganze Breite (inverted = weißer Balken mit schwarzem Text)."},
                    "oledNumber": {"desc": "Zeigt eine ganze Zahl an; optional löscht clearChars alte Ziffern rechts dahinter."},
                    "oledFixed": {"desc": "Zeigt eine skalierte Zahl mit Komma an (z. B. 314 mit 2 Nachkommastellen -> 3.14)."},
                    "oledSprite": {"desc": "Zeichnet eine 8 Pixel hohe Figur aus dem PROGMEM; eraseMargin löscht Spuren beim Bewegen."},
                    "oledErase": {"desc": "Löscht einen rechteckigen Bereich mit der angegebenen Breite in einer Zeile."},
                    "oledProgress": {"desc": "Zeichnet einen gerahmten Fortschrittsbalken (0..100 %) in einer Zeile."},
                    "oledFrame": {"desc": "Zeichnet einen rechteckigen Rahmen über eine oder mehrere Zeilen."},
                    "oledBlock": {"desc": "Zeichnet oder löscht ein ausgefülltes Rechteck (1..8 px hoch) an beliebiger Position y (0..63)."},
                    "oledContrast": {"desc": "Stellt die Helligkeit des Displays ein (0..255)."},
                    "oledInvert": {"desc": "Vertauscht Schwarz und Weiß auf dem gesamten Bildschirm."},
                    "oledShake": {"desc": "Lässt den Bildschirm kurz wackeln (ideal bei Treffern im Spiel)."},
                },
                "pitfalls": [
                    {
                        "id": "oled-no-framebuffer",
                        "severity": "warning",
                        "category": "memory",
                        "text": "Der Chip hat nur 512 Byte RAM und keinen großen Bildspeicher. Zeichne direkt in Zeilen 0..7 und schreibe feste Texte in größeren Programmen mit F(\"TEXT\").",
                    },
                    {
                        "id": "oled-leftover-digits",
                        "severity": "tip",
                        "category": "memory",
                        "text": "Wenn du eine längere Zahl wie 100 mit 9 überschreibst, bleiben alte Nullen stehen. Nutze clearChars bei oledNumber(x, row, wert, 2) oder lösche vorher die Zeile.",
                    },
                ],
            },
            "tab_input": {
                "title": "3 Taster (LEFT, RIGHT, FIRE)",
                "summary": "Liest die drei Tasten sauber ein und erkennt Halten, einzelnes Drücken, Kurzklick, Langdruck, automatisches Weiterzählen und LEFT+RIGHT.",
                "cardinalityNote": "Fest mit PB0 (LEFT), PB2 (RIGHT) und PB5/ADC0 (FIRE) verbunden.",
                "loopHint": "btnUpdate() regelmäßig in loop() (etwa <= 20 ms) ohne lange delay()-Pausen aufrufen.",
                "apiDocs": {
                    "btnInit": {"desc": "Bereitet alle 3 Taster vor und ignoriert Tasten, die beim Einschalten schon gedrückt sind."},
                    "btnUpdate": {"desc": "Liest alle 3 Taster neu ein und aktualisiert Halten, Drücken, Klick, Langdruck und Repeat."},
                    "btnHeld": {"desc": "Gibt true zurück, solange die gewählte Taste (BTN_LEFT, BTN_RIGHT, BTN_FIRE) gedrückt bleibt."},
                    "btnPressed": {"desc": "Gibt genau einmal true zurück, in dem Moment, in dem die Taste gedrückt wird."},
                    "btnClicked": {"desc": "Gibt einmal true zurück nach einem kurzen Klick (ideal für OK / Bestätigen)."},
                    "btnLongPressed": {"desc": "Gibt einmal true zurück, wenn eine Taste länger als eine halbe Sekunde gehalten wird."},
                    "btnRepeat": {"desc": "Löst beim Drücken aus und wiederholt sich beim Gedrückthalten (ideal für Menüs und Zahlen)."},
                    "btnBack": {"desc": "Gibt true zurück bei langem Druck auf FIRE oder wenn LEFT und RIGHT gleichzeitig gedrückt werden."},
                    "btnWaitFire": {"desc": "Wartet mit kurzem Bestätigungston, bis FIRE einmal gedrückt und wieder losgelassen wurde."},
                    "btnFireAdc": {"desc": "Liest den Spannungswert am FIRE-Pin (ca. 1023 ungedrückt, ca. 892 gedrückt – nützlich zum Testen)."},
                },
                "pitfalls": [
                    {
                        "id": "buttons-missing-update",
                        "severity": "critical",
                        "category": "timing",
                        "text": "Wenn btnUpdate() in loop() fehlt oder durch lange delay()-Pausen verzögert wird, reagieren btnPressed(), btnClicked() und btnLongPressed() gar nicht oder nur träge.",
                    },
                    {
                        "id": "buttons-edge-vs-held",
                        "severity": "tip",
                        "category": "timing",
                        "text": "btnPressed() und btnClicked() sind nur für einen einzigen loop()-Durchlauf true (ideal zum Zählen oder Springen). Für flüssiges Bewegen nutze btnHeld().",
                    },
                ],
            },
            "tab_audio": {
                "title": "Passiver Buzzer (Mini-Lautsprecher)",
                "summary": "Spielt Retro-Soundeffekte, Töne mit musikalischen NOTE_*-Namen und kompakte Melodien über PB1 hinter dem Stumm-Schalter S1.",
                "cardinalityNote": "Fest mit dem Onboard-Buzzer an PB1 hinter dem DIP-Schalter S1 verbunden.",
                "apiDocs": {
                    "soundInit": {"desc": "Bereitet den Buzzer-Anschluss PB1 in einem ruhigen, sicheren Zustand vor."},
                    "soundTone": {"desc": "Spielt einen Ton mit der angegebenen Frequenz oder NOTE_*-Konstante für durationMs Millisekunden."},
                    "soundMelody": {"desc": "Spielt eine Melodie aus TabNote { Note, Dauer }-Einträgen direkt aus dem PROGMEM."},
                    "soundClick": {"desc": "Spielt ein sehr kurzes Menü-Klicken."},
                    "soundOk": {"desc": "Spielt einen kurzen Bestätigungston."},
                    "soundBack": {"desc": "Spielt einen tieferen Zurück-Ton."},
                    "soundError": {"desc": "Spielt einen tiefen Fehler-Ton."},
                    "soundMute": {"desc": "Schaltet alle Töne per Software stumm oder wieder ein."},
                },
                "pitfalls": [
                    {
                        "id": "buzzer-dip-s1-isp",
                        "severity": "critical",
                        "category": "wiring",
                        "text": "Stelle DIP-Schalter S1 vor dem Flashen über USBasp auf OFF, damit der Buzzer die Übertragung nicht stört. Danach wieder auf ON stellen – sonst bleibt er stumm.",
                    },
                    {
                        "id": "buzzer-blocking-tone",
                        "severity": "warning",
                        "category": "timing",
                        "text": "soundTone() und soundMelody() pausieren das Programm, solange der Ton läuft. Halte Spiel-Effekte kurz (10..40 ms), damit alles flüssig bleibt.",
                    },
                ],
            },
            "tab_storage": {
                "title": "Dauerspeicher EEPROM (512 B)",
                "summary": "Speichert Highscores mit App-ID und Einstellungen im 512-Byte-Dauerspeicher des Chips – bleibt auch beim Batteriewechsel erhalten.",
                "apiDocs": {
                    "storageLoadScore": {"desc": "Lädt den gespeicherten Highscore für die angegebene App-ID oder liefert 0, falls noch keiner existiert."},
                    "storageSaveScore": {"desc": "Speichert den Highscore (0..9999) für die App-ID und überspringt unveränderte Bytes."},
                    "storageLoadSettings": {"desc": "Lädt gespeicherte Einstellungen oder füllt Standardwerte, falls noch nichts gespeichert wurde."},
                    "storageSaveSettings": {"desc": "Speichert Einstellungen mit Prüfsummen-Schutz dauerhaft im EEPROM."},
                },
                "pitfalls": [
                    {
                        "id": "eeprom-wear",
                        "severity": "tip",
                        "category": "memory",
                        "text": "Der Dauerspeicher verträgt nicht unendlich viele Schreibvorgänge. Speichere Highscores nur bei Game Over oder neuem Rekord – niemals in jedem loop()-Durchlauf.",
                    }
                ],
            },
        }
    else:  # sq
        drivers = {
            "tab_oled": {
                "title": "Ekran OLED 0.96\" (128x64)",
                "summary": "Vizaton tekste, numra, figura, korniza, blloqe dhe shirita progresi direkt në 8 rreshta (0..7) pa pasur nevojë për memorie ekrani në RAM.",
                "cardinalityNote": "I lidhur fiks me ekranin OLED 128x64 në PB3 (SDA) dhe PB4 (SCL).",
                "apiDocs": {
                    "oledInit": {"desc": "Nis ekranin OLED dhe pastron të gjithë pamjen."},
                    "oledClear": {"desc": "Pastron të gjithë ekranin (të 8 rreshtat)."},
                    "oledClearRow": {"desc": "Pastron një rresht të plotë teksti (0..7)."},
                    "oledText": {"desc": "Shkruan tekst në kolonën x (0..127) dhe rreshtin row (0..7); pranon \"TEXT\" ose F(\"TEXT\")."},
                    "oledTextCenter": {"desc": "Shkruan tekst të qendërzuar në rreshtin e zgjedhur (0..7)."},
                    "oledBar": {"desc": "Vizaton një shirit të qendërzuar në gjithë gjerësinë (inverted = shirit i bardhë me tekst të zi)."},
                    "oledNumber": {"desc": "Shfaq një numër të plotë; clearChars pastron shifrat e vjetra djathtas."},
                    "oledFixed": {"desc": "Shfaq një numër me presje dhjetore (p.sh. 314 me 2 shifra -> 3.14)."},
                    "oledSprite": {"desc": "Vizaton një figurë 8 pikselë të lartë nga PROGMEM; eraseMargin fshin gjurmët gjatë lëvizjes."},
                    "oledErase": {"desc": "Pastron një zonë horizontale me gjerësinë e dhënë në një rresht."},
                    "oledProgress": {"desc": "Vizaton një shirit progresi me kornizë (0..100%) në një rresht."},
                    "oledFrame": {"desc": "Vizaton një kornizë drejtkëndëshe në një ose më shumë rreshta."},
                    "oledBlock": {"desc": "Vizaton ose fshin një drejtkëndësh të mbushur (1..8 px i lartë) në çdo pozicion y (0..63)."},
                    "oledContrast": {"desc": "Vendos ndriçimin e ekranit (0..255)."},
                    "oledInvert": {"desc": "Ndërron pikat e bardha dhe të zeza në gjithë ekranin."},
                    "oledShake": {"desc": "Kryen një efekt të shkurtër dridhjeje të ekranit (ideal për goditje në lojë)."},
                },
                "pitfalls": [
                    {
                        "id": "oled-no-framebuffer",
                        "severity": "warning",
                        "category": "memory",
                        "text": "Çipi ka vetëm 512 bajt RAM dhe nuk ka memorie të plotë figure. Vizato direkt në rreshtat 0..7 dhe vendos tekstet fikse brenda F(\"TEXT\") në programe më të mëdha.",
                    },
                    {
                        "id": "oled-leftover-digits",
                        "severity": "tip",
                        "category": "memory",
                        "text": "Kur zëvendëson 100 me 9, zerot e vjetra mbeten në ekran nëse nuk përdor clearChars te oledNumber(x, row, vlera, 2) ose nuk pastron rreshtin.",
                    },
                ],
            },
            "tab_input": {
                "title": "3 Butona (LEFT, RIGHT, FIRE)",
                "summary": "Lexon pastër tre butonat e lojës dhe njeh mbajtjen, shtypjen e vetme, klikimin e shkurtër, mbajtjen e gjatë, përsëritjen dhe LEFT+RIGHT.",
                "cardinalityNote": "I lidhur fiks me PB0 (LEFT), PB2 (RIGHT) dhe PB5/ADC0 (FIRE).",
                "loopHint": "Thirr btnUpdate() rregullisht në loop() (rreth <= 20 ms) pa vonesa të gjata me delay().",
                "apiDocs": {
                    "btnInit": {"desc": "Përgatit të 3 butonat dhe injoron butonat që janë të shtypur gjatë ndezjes."},
                    "btnUpdate": {"desc": "Lexon të 3 butonat dhe përditëson mbajtjen, shtypjen, klikimin, mbajtjen e gjatë dhe përsëritjen."},
                    "btnHeld": {"desc": "Kthen true për sa kohë mbahet i shtypur butoni i zgjedhur (BTN_LEFT, BTN_RIGHT, BTN_FIRE)."},
                    "btnPressed": {"desc": "Kthen true vetëm një herë në çastin kur shtypet butoni."},
                    "btnClicked": {"desc": "Kthen true një herë pas një klikimi të shkurtër (ideal për OK / Konfirmo)."},
                    "btnLongPressed": {"desc": "Kthen true një herë kur butoni mbahet i shtypur më shumë se gjysmë sekonde."},
                    "btnRepeat": {"desc": "Aktivizohet në shtypje dhe përsëritet gjatë mbajtjes (ideal për meny dhe numra)."},
                    "btnBack": {"desc": "Kthen true kur mbahet gjatë FIRE ose kur shtypen bashkë LEFT dhe RIGHT."},
                    "btnWaitFire": {"desc": "Pret me një tingull të shkurtër derisa FIRE të shtypet dhe të lëshohet."},
                    "btnFireAdc": {"desc": "Lexon vlerën e tensionit në FIRE (~1023 i lirë, ~892 i shtypur; i dobishëm për testim)."},
                },
                "pitfalls": [
                    {
                        "id": "buttons-missing-update",
                        "severity": "critical",
                        "category": "timing",
                        "text": "Nëse btnUpdate() mungon në loop() ose vonohet nga delay() të gjata, btnPressed(), btnClicked() dhe btnLongPressed() humbasin shtypjet ose reagojnë ngadalë.",
                    },
                    {
                        "id": "buttons-edge-vs-held",
                        "severity": "tip",
                        "category": "timing",
                        "text": "btnPressed() dhe btnClicked() janë true vetëm për një cikël të loop() (për numërim ose kërcim). Përdor btnHeld() për lëvizje të vazhdueshme.",
                    },
                ],
            },
            "tab_audio": {
                "title": "Zilja pasive (Mini-altoparlant)",
                "summary": "Luan efekte zanore retro, tone me emra notash NOTE_* dhe melodi kompakte në PB1 pas çelësit S1.",
                "cardinalityNote": "E lidhur fiks me zilen pasive në PB1 pas çelësit DIP S1.",
                "apiDocs": {
                    "soundInit": {"desc": "Përgatit pinin e ziles PB1 në gjendje të qetë dhe të sigurt."},
                    "soundTone": {"desc": "Luan një ton me frekuencën ose konstanten NOTE_* për durationMs milisekonda."},
                    "soundMelody": {"desc": "Luan një varg me TabNote { nota, kohëzgjatja } direkt nga PROGMEM."},
                    "soundClick": {"desc": "Luan një klikim shumë të shkurtër për meny."},
                    "soundOk": {"desc": "Luan një tingull të shkurtër konfirmimi."},
                    "soundBack": {"desc": "Luan një tingull më të ulët për kthim mbrapa."},
                    "soundError": {"desc": "Luan një tingull të thellë gabimi."},
                    "soundMute": {"desc": "Hesht ose aktivizon zërin në softuer."},
                },
                "pitfalls": [
                    {
                        "id": "buzzer-dip-s1-isp",
                        "severity": "critical",
                        "category": "wiring",
                        "text": "Vendos çelësin DIP S1 në OFF para programimit me USBasp që zilja të mos pengojë ngarkimin. Ktheje në ON më pas, përndryshe mbetet pa zë.",
                    },
                    {
                        "id": "buzzer-blocking-tone",
                        "severity": "warning",
                        "category": "timing",
                        "text": "soundTone() dhe soundMelody() e ndalin shkurt programin derisa luhet toni. Mbaji efektet e lojës të shkurtra (10..40 ms) që lëvizja të mbetet e rrjedhshme.",
                    },
                ],
            },
            "tab_storage": {
                "title": "Memoria e përhershme EEPROM (512 B)",
                "summary": "Ruan pikët më të larta me App-ID dhe cilësimet në 512 bajtët e memories së përhershme të çipit – ruhen edhe pas ndërrimit të baterisë.",
                "apiDocs": {
                    "storageLoadScore": {"desc": "Ngarkon rezultatin e ruajtur për App-ID e dhënë, ose kthen 0 nëse nuk ka ende rezultat."},
                    "storageSaveScore": {"desc": "Ruan rezultatin (0..9999) për App-ID pa rishkruar bajtet e pandryshuara."},
                    "storageLoadSettings": {"desc": "Ngarkon cilësimet e ruajtura ose vendos vlerat bazë nëse nuk janë ruajtur ende."},
                    "storageSaveSettings": {"desc": "Ruan cilësimet me kontroll integriteti në EEPROM."},
                },
                "pitfalls": [
                    {
                        "id": "eeprom-wear",
                        "severity": "tip",
                        "category": "memory",
                        "text": "Memoria e përhershme ka një numër të kufizuar shkrimesh. Ruaj rezultatin vetëm në fund të lojës ose në rekord të ri, kurrë në çdo cikël të loop().",
                    }
                ],
            },
        }

    return {
        "schema": "kcomp-driver-pack-l10n/3",
        "packId": PACK_ID,
        "locale": locale,
        "drivers": drivers,
    }


def validate_against_headers_and_policy(core: dict, l10n_map: dict[str, dict]) -> list[str]:
    errors: list[str] = []

    # 1. Verify every driver entrypoint and function exists in software/TinyArcBuddy/src/
    for drv in core["drivers"]:
        ep = LIB_SRC_DIR / drv["entrypoint"]
        if not ep.is_file():
            errors.append(f"Missing entrypoint header: {ep}")
            continue
        header_text = ep.read_text(encoding="utf-8")
        for fn in drv["api"]["functions"]:
            name = fn["name"]
            if not re.search(rf"\b{re.escape(name)}\s*\(", header_text):
                errors.append(f"{drv['driverId']}: function '{name}' not declared in {drv['entrypoint']}")

    # 2. Verify locale parity & forbidden terms (zero "Arduino" or school names)
    core_ids = {d["driverId"] for d in core["drivers"]}
    for loc, payload in l10n_map.items():
        if set(payload["drivers"].keys()) != core_ids:
            errors.append(f"pack-l10n.{loc}: driver keys do not match pack-core")
        for d in core["drivers"]:
            did = d["driverId"]
            entry = payload["drivers"].get(did, {})
            api_docs = entry.get("apiDocs", {})
            for fn in d["api"]["functions"]:
                if fn["name"] not in api_docs:
                    errors.append(f"pack-l10n.{loc}: missing apiDocs for {did}.{fn['name']}")
        raw_json = json.dumps(payload, ensure_ascii=False)
        m = FORBIDDEN_RE.search(raw_json)
        if m:
            errors.append(f"pack-l10n.{loc}: forbidden policy term '{m.group(0)}' found")

    raw_core = json.dumps(core, ensure_ascii=False)
    m = FORBIDDEN_RE.search(raw_core)
    if m:
        errors.append(f"pack-core: forbidden policy term '{m.group(0)}' found")

    # 3. Validate configurator/ standalone board bundle if present
    cfg_dir = REPO_ROOT / "configurator"
    if cfg_dir.is_dir():
        svg_unsafe = re.compile(
            r"<\s*(?:script|iframe|object|embed|foreignobject|filter)\b|javascript\s*:|\bon[a-z]+\s*=",
            re.IGNORECASE,
        )
        board_json_path = cfg_dir / "board.json"
        board_svg_path = cfg_dir / "board.svg"
        if not board_json_path.is_file():
            errors.append("configurator/board.json: missing")
        else:
            raw_board = board_json_path.read_text(encoding="utf-8")
            board = json.loads(raw_board)
            if board.get("schema") != "kcomp-board/1":
                errors.append(f"configurator/board.json: expected schema kcomp-board/1, got {board.get('schema')}")
            m = FORBIDDEN_RE.search(raw_board)
            if m:
                errors.append(f"configurator/board.json: forbidden policy term '{m.group(0)}' found")
            # The configurator's compile service installs exactly this core; an index URL on a branch
            # (e.g. .../main/...) silently moves with every release, so it must pin the release asset.
            compile_cfg = board.get("compile") or {}
            core_version = compile_cfg.get("coreVersion")
            expected_index_url = (
                f"https://github.com/{SOURCE_REPO_SLUG}/releases/download/v{core_version}/package_tinyarcbuddy_index.json"
            )
            if compile_cfg.get("packageIndexUrl") != expected_index_url:
                errors.append(
                    "configurator/board.json: compile.packageIndexUrl must pin the release asset of "
                    f"compile.coreVersion {core_version} ({expected_index_url}), "
                    f"got {compile_cfg.get('packageIndexUrl')}"
                )
        if not board_svg_path.is_file():
            errors.append("configurator/board.svg: missing")
        else:
            raw_svg = board_svg_path.read_text(encoding="utf-8")
            if 'id="kcomp-board-root"' not in raw_svg:
                errors.append("configurator/board.svg: missing #kcomp-board-root group")
            if svg_unsafe.search(raw_svg):
                errors.append("configurator/board.svg: contains unsafe SVG/XSS or <filter> element")
            m = FORBIDDEN_RE.search(raw_svg)
            if m:
                errors.append(f"configurator/board.svg: forbidden policy term '{m.group(0)}' found")
        for extra in ("presets.json", "l10n.de.json", "l10n.sq.json"):
            ep = cfg_dir / extra
            if ep.is_file():
                txt = ep.read_text(encoding="utf-8")
                json.loads(txt)
                m = FORBIDDEN_RE.search(txt)
                if m:
                    errors.append(f"configurator/{extra}: forbidden policy term '{m.group(0)}' found")

    return errors


def write_pack(out_dir: pathlib.Path, core: dict, l10n_map: dict[str, dict], source_ref: str) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    files_lock = {}
    core_text = json.dumps(core, indent=2, ensure_ascii=False) + "\n"
    (out_dir / "pack-core.json").write_text(core_text, encoding="utf-8")
    files_lock["pack-core.json"] = {
        "bytes": len(core_text.encode("utf-8")),
        "sha256": sha256_text(core_text),
    }

    for loc, payload in l10n_map.items():
        fname = f"pack-l10n.{loc}.json"
        txt = json.dumps(payload, indent=2, ensure_ascii=False) + "\n"
        (out_dir / fname).write_text(txt, encoding="utf-8")
        files_lock[fname] = {
            "bytes": len(txt.encode("utf-8")),
            "sha256": sha256_text(txt),
        }

    lock_payload = {
        "schema": "kcomp-driver-pack-lock/1",
        "packId": PACK_ID,
        "packVersion": PACK_VERSION,
        "sourceRepo": SOURCE_REPO,
        "sourceRef": source_ref,
        "driverCount": len(core["drivers"]),
        "locales": core["locales"],
        "files": files_lock,
    }
    lock_text = json.dumps(lock_payload, indent=2, ensure_ascii=False) + "\n"
    (out_dir / "pack-lock.json").write_text(lock_text, encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description="Build & validate Tiny Arc Buddy k-comp Driver Pack v3")
    parser.add_argument("--ref", default="main", help="Source git ref/tag recorded in pack-core.json")
    parser.add_argument("--out-dir", default=str(DEFAULT_OUT_DIR), help="Output directory for pack files")
    parser.add_argument(
        "--sync-configurator",
        action="store_true",
        help="Also write the validated driver pack into configurator/pack/",
    )
    parser.add_argument("--check", action="store_true", help="Validate without failing on missing dist/ output")
    args = parser.parse_args()

    core = build_pack_core(args.ref)
    l10n_map = {loc: build_l10n(loc) for loc in core["locales"]}

    errors = validate_against_headers_and_policy(core, l10n_map)
    if errors:
        for e in errors:
            print(f"ERROR: {e}", file=sys.stderr)
        return 1

    out_dir = pathlib.Path(args.out_dir)
    write_pack(out_dir, core, l10n_map, args.ref)
    print(
        f"Built & validated {PACK_ID} v{PACK_VERSION} "
        f"({len(core['drivers'])} drivers, locales: {', '.join(core['locales'])}) -> {out_dir}"
    )

    if args.sync_configurator:
        cfg_pack_dir = REPO_ROOT / "configurator" / "pack"
        write_pack(cfg_pack_dir, core, l10n_map, args.ref)
        print(f"Synced validated pack -> {cfg_pack_dir}")

    return 0


if __name__ == "__main__":
    sys.exit(main())
