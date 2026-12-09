#!/usr/bin/env python3
"""
Generates and validates the k-comp-configurator Driver Pack v3
(kcomp-driver-pack/3 + kcomp-driver-pack-l10n/3 in en, de, sq)
for the Tiny Arc Buddy (ATtiny85 @ 8 MHz) modular v2 library.

Verifies:
  - Every declared entrypoint header and API function exists in software/TinyArcBuddy/src/
  - Zero policy-forbidden terms ("Arduino", "SPI") and zero school names in pack texts
  - Deterministic SHA-256 pack-lock.json compatible with k-comp-configurator sync-manifest.mjs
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
PACK_VERSION = "2.0.0"
SOURCE_REPO = "https://github.com/andkuc/TinyArcBuddy"
FORBIDDEN_RE = re.compile(r"\b(?:Arduino|SPI|HTL|Kaindorf)\b", re.IGNORECASE)


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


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
                "flashBytes": {"default": 920},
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
                    "macros": ["TAB_OLED_SDA", "TAB_OLED_SCL", "TAB_OLED_ADDR", "TAB_OLED_WIDTH", "TAB_OLED_HEIGHT"],
                    "functions": [
                        {
                            "name": "tabOledInit",
                            "sig": "void tabOledInit();",
                            "call": "tabOledInit();",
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
                            "name": "oledSetContrast",
                            "sig": "void oledSetContrast(uint8_t contrast);",
                            "call": "oledSetContrast(0xCF);",
                            "phase": "config",
                            "returns": "void",
                            "params": [{"name": "contrast", "type": "uint8_t"}],
                        },
                        {
                            "name": "oledSetInverted",
                            "sig": "void oledSetInverted(bool inverted);",
                            "call": "oledSetInverted(false);",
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
                        "setup": ["buddyInit();", "drawStringCenteredPGM(3, PSTR(\"HELLO!\"));"],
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
                "flashBytes": {"default": 360},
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
                    "updateFn": "tabInputUpdate()",
                    "maxPeriodMs": 20,
                    "blocking": False,
                    "delaySensitive": True,
                },
                "depends": [],
                "api": {
                    "macros": ["TAB_KEY_LEFT", "TAB_KEY_RIGHT", "TAB_KEY_FIRE", "TAB_FIRE_PRESS_THRESH"],
                    "functions": [
                        {
                            "name": "tabInputInit",
                            "sig": "void tabInputInit();",
                            "call": "tabInputInit();",
                            "phase": "init",
                            "returns": "void",
                            "params": [],
                        },
                        {
                            "name": "tabInputUpdate",
                            "sig": "void tabInputUpdate();",
                            "call": "tabInputUpdate();",
                            "phase": "update",
                            "returns": "void",
                            "params": [],
                        },
                        {
                            "name": "tabKeyPressed",
                            "sig": "uint8_t tabKeyPressed();",
                            "call": "uint8_t p = tabKeyPressed();",
                            "phase": "read",
                            "returns": "uint8_t",
                            "params": [],
                        },
                        {
                            "name": "tabKeyShortClick",
                            "sig": "uint8_t tabKeyShortClick();",
                            "call": "uint8_t c = tabKeyShortClick();",
                            "phase": "read",
                            "returns": "uint8_t",
                            "params": [],
                        },
                        {
                            "name": "tabKeyBack",
                            "sig": "bool tabKeyBack();",
                            "call": "bool back = tabKeyBack();",
                            "phase": "read",
                            "returns": "bool",
                            "params": [],
                        },
                        {
                            "name": "readFireRaw",
                            "sig": "uint16_t readFireRaw();",
                            "call": "uint16_t adc = readFireRaw();",
                            "phase": "read",
                            "returns": "uint16_t",
                            "params": [],
                        },
                    ],
                },
                "codeTemplates": {
                    "default": {
                        "includes": ["#include <TinyArcBuddy.h>"],
                        "setup": ["buddyInit();", "tabInputInit();"],
                        "loop": [
                            "tabInputUpdate();",
                            "if (tabKeyShortClick() & TAB_KEY_FIRE) {",
                            "  tabSfxOk();",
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
                "flashBytes": {"default": 210},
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
                    "macros": ["TAB_BUZZER", "TAB_AUDIO_DEFAULT_ON"],
                    "functions": [
                        {
                            "name": "tabAudioInit",
                            "sig": "void tabAudioInit();",
                            "call": "tabAudioInit();",
                            "phase": "init",
                            "returns": "void",
                            "params": [],
                        },
                        {
                            "name": "beep",
                            "sig": "void beep(int freq, int durationMs);",
                            "call": "beep(880, 60);",
                            "phase": "act",
                            "returns": "void",
                            "params": [
                                {"name": "freq", "type": "int"},
                                {"name": "durationMs", "type": "int"},
                            ],
                            "blocking": True,
                        },
                        {
                            "name": "playMelody",
                            "sig": "void playMelody(const int* notesPGM, const int* durationsPGM, uint8_t length);",
                            "call": "playMelody(notes, tempo, 4);",
                            "phase": "act",
                            "returns": "void",
                            "params": [
                                {"name": "notesPGM", "type": "const int*"},
                                {"name": "durationsPGM", "type": "const int*"},
                                {"name": "length", "type": "uint8_t"},
                            ],
                            "blocking": True,
                        },
                        {
                            "name": "tabAudioSetMuted",
                            "sig": "void tabAudioSetMuted(bool muted);",
                            "call": "tabAudioSetMuted(false);",
                            "phase": "config",
                            "returns": "void",
                            "params": [{"name": "muted", "type": "bool"}],
                        },
                    ],
                },
                "codeTemplates": {
                    "default": {
                        "includes": ["#include <TinyArcBuddy.h>"],
                        "setup": ["buddyInit();", "beep(880, 80);"],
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
                    "macros": ["APP_ID_BRICKBREAKER", "APP_ID_SPACEINVADERS", "APP_ID_TETRIS", "APP_ID_SNAKE"],
                    "functions": [
                        {
                            "name": "loadHighScore",
                            "sig": "int loadHighScore(uint8_t appId);",
                            "call": "int hi = loadHighScore(APP_ID_SNAKE);",
                            "phase": "read",
                            "returns": "int",
                            "params": [{"name": "appId", "type": "uint8_t"}],
                        },
                        {
                            "name": "saveHighScore",
                            "sig": "void saveHighScore(uint8_t appId, int score);",
                            "call": "saveHighScore(APP_ID_SNAKE, score);",
                            "phase": "act",
                            "returns": "void",
                            "params": [
                                {"name": "appId", "type": "uint8_t"},
                                {"name": "score", "type": "int"},
                            ],
                        },
                        {
                            "name": "tabLoadSettings",
                            "sig": "bool tabLoadSettings(TabSettings* out);",
                            "call": "tabLoadSettings(&cfg);",
                            "phase": "read",
                            "returns": "bool",
                            "params": [{"name": "out", "type": "TabSettings*"}],
                        },
                        {
                            "name": "tabSaveSettings",
                            "sig": "void tabSaveSettings(const TabSettings* settings);",
                            "call": "tabSaveSettings(&cfg);",
                            "phase": "act",
                            "returns": "void",
                            "params": [{"name": "settings", "type": "const TabSettings*"}],
                        },
                    ],
                },
                "codeTemplates": {
                    "default": {
                        "includes": ["#include <TinyArcBuddy.h>"],
                        "globals": ["int highScore = 0;"],
                        "setup": ["highScore = loadHighScore(APP_ID_SNAKE);"],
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
                "title": "0.96\" SSD1306 OLED (Bufferless)",
                "summary": "O(1)-RAM bit-banged I2C SSD1306 driver on PB3 (SDA) and PB4 (SCL) with ACK bus release for 3V CR2032 operation.",
                "cardinalityNote": "Fixed to the single onboard 128x64 OLED display.",
                "apiDocs": {
                    "tabOledInit": {"desc": "Initializes the SSD1306 controller in page addressing mode and clears the screen."},
                    "oledClear": {"desc": "Clears all 8 horizontal display pages (128x64 pixels)."},
                    "oledSetContrast": {"desc": "Sets the OLED segment current contrast (0x00..0xFF)."},
                    "oledSetInverted": {"desc": "Toggles hardware display inversion without redrawing pixels."},
                    "oledShake": {"desc": "Performs a short vertical display offset shake effect."},
                },
                "pitfalls": [
                    {
                        "id": "oled-no-framebuffer",
                        "severity": "warning",
                        "category": "memory",
                        "text": "The ATtiny85 has only 512 bytes of SRAM, so there is no 1 KB framebuffer. Draw directly to pages 0..7 and keep static text in PROGMEM.",
                    },
                    {
                        "id": "oled-pinout",
                        "severity": "critical",
                        "category": "wiring",
                        "text": "The Rev. 1.1 PCB uses the GND-VCC-SCL-SDA OLED header layout on PB4 (SCL) and PB3 (SDA).",
                    },
                ],
            },
            "tab_input": {
                "title": "3-Button Input Manager (LEFT, RIGHT, FIRE)",
                "summary": "Non-blocking debounced button manager with hysteresis ADC0 detection for the shared RESET/FIRE pin, short-click, long-press, auto-repeat, and L+R combo.",
                "cardinalityNote": "Fixed to PB0 (LEFT), PB2 (RIGHT), and PB5/ADC0 (FIRE).",
                "loopHint": "Call tabInputUpdate() regularly inside loop() (<= 20 ms) without long blocking delays.",
                "apiDocs": {
                    "tabInputInit": {"desc": "Initializes debounce state and ignores buttons held during startup."},
                    "tabInputUpdate": {"desc": "Samples all 3 buttons and updates press, release, click, long-press, repeat, and combo flags."},
                    "tabKeyPressed": {"desc": "Returns bitmask of buttons pressed on the current update tick."},
                    "tabKeyShortClick": {"desc": "Returns bitmask of buttons released before the long-press threshold."},
                    "tabKeyBack": {"desc": "Returns true on FIRE long-press or simultaneous LEFT+RIGHT combo."},
                    "readFireRaw": {"desc": "Reads the raw 10-bit ADC0 value (~1023 idle, ~892 pressed via 10k/68k divider)."},
                },
                "pitfalls": [
                    {
                        "id": "fire-reset-divider",
                        "severity": "critical",
                        "category": "physics",
                        "text": "PB5 is shared with the hardware RESET pin. Never pull PB5 straight to GND; the 10k/68k voltage divider keeps it safely above the reset threshold.",
                    }
                ],
            },
            "tab_audio": {
                "title": "Passive Buzzer Audio (PB1 / DIP S1)",
                "summary": "Compact square-wave tone and PROGMEM melody player on PB1 with software mute support.",
                "cardinalityNote": "Fixed to the onboard passive buzzer behind isolation switch S1.",
                "apiDocs": {
                    "tabAudioInit": {"desc": "Configures PB1 as output in safe LOW state."},
                    "beep": {"desc": "Plays a blocking square-wave tone at the given frequency (Hz) and duration (ms)."},
                    "playMelody": {"desc": "Plays a sequence of PROGMEM frequencies and durations."},
                    "tabAudioSetMuted": {"desc": "Enables or disables software audio muting."},
                },
                "pitfalls": [
                    {
                        "id": "buzzer-dip-s1-isp",
                        "severity": "critical",
                        "category": "wiring",
                        "text": "Switch DIP S1 to OFF before flashing via ICSP so the passive buzzer does not load MISO (PB1). Switch S1 back to ON for sound.",
                    }
                ],
            },
            "tab_storage": {
                "title": "EEPROM Highscore & Settings Storage",
                "summary": "App-ID tagged high score persistence and CRC-checked board settings inside the ATtiny85's 512-byte internal EEPROM.",
                "apiDocs": {
                    "loadHighScore": {"desc": "Loads the stored high score if the magic byte and appId match; returns 0 otherwise."},
                    "saveHighScore": {"desc": "Updates the EEPROM high score using wear-reducing eeprom_update calls."},
                    "tabLoadSettings": {"desc": "Loads versioned settings from EEPROM or fills defaults if invalid."},
                    "tabSaveSettings": {"desc": "Persists versioned settings with XOR checksum to EEPROM."},
                },
                "pitfalls": [
                    {
                        "id": "eeprom-wear",
                        "severity": "tip",
                        "category": "memory",
                        "text": "Save high scores only on Game Over or settings change, never on every loop tick, to preserve EEPROM write endurance.",
                    }
                ],
            },
        }
    elif locale == "de":
        drivers = {
            "tab_oled": {
                "title": "0,96\" SSD1306 OLED (Pufferlos)",
                "summary": "Pufferloser I2C-Bitbang-Treiber für das 128x64-OLED an PB3 (SDA) und PB4 (SCL) mit sauberem ACK-Hi-Z für 3V-CR2032-Betrieb.",
                "cardinalityNote": "Fest an das einzelne Onboard-OLED-Display gebunden.",
                "apiDocs": {
                    "tabOledInit": {"desc": "Initialisiert den SSD1306 im Page-Addressing-Modus und löscht den Bildschirm."},
                    "oledClear": {"desc": "Löscht alle 8 horizontalen Display-Seiten (128x64 Pixel)."},
                    "oledSetContrast": {"desc": "Stellt den OLED-Kontrast (0x00..0xFF) ein."},
                    "oledSetInverted": {"desc": "Invertiert die Anzeige per Hardware ohne Neuzeichnen."},
                    "oledShake": {"desc": "Erzeugt einen kurzen vertikalen Display-Shake-Effekt."},
                },
                "pitfalls": [
                    {
                        "id": "oled-no-framebuffer",
                        "severity": "warning",
                        "category": "memory",
                        "text": "Der ATtiny85 hat nur 512 Byte SRAM und keinen 1-KB-Framebuffer. Direkt in Pages 0..7 zeichnen und konstante Texte im PROGMEM ablegen.",
                    },
                    {
                        "id": "oled-pinout",
                        "severity": "critical",
                        "category": "wiring",
                        "text": "Die Rev.-1.1-Platine nutzt die Pinbelegung GND-VCC-SCL-SDA an PB4 (SCL) und PB3 (SDA).",
                    },
                ],
            },
            "tab_input": {
                "title": "3-Tasten-Eingabemanager (LEFT, RIGHT, FIRE)",
                "summary": "Nicht-blockierende Entprellung mit ADC0-Hysterese für den RESET/FIRE-Pin, Kurzklick, Langdruck, Auto-Repeat und L+R-Kombination.",
                "cardinalityNote": "Fest an PB0 (LEFT), PB2 (RIGHT) und PB5/ADC0 (FIRE) gebunden.",
                "loopHint": "tabInputUpdate() regelmäßig in loop() (<= 20 ms) ohne lange blockierende Pausen aufrufen.",
                "apiDocs": {
                    "tabInputInit": {"desc": "Initialisiert den Entprellzustand und ignoriert beim Start gehaltene Tasten."},
                    "tabInputUpdate": {"desc": "Liest alle 3 Tasten ein und aktualisiert Flanken-, Klick-, Langdruck-, Repeat- und Kombo-Flags."},
                    "tabKeyPressed": {"desc": "Liefert die Bitmaske der im aktuellen Takt neu gedrückten Tasten."},
                    "tabKeyShortClick": {"desc": "Liefert die Bitmaske kurz geklickter Tasten (vor Langdruck-Schwelle losgelassen)."},
                    "tabKeyBack": {"desc": "Liefert true bei langem Druck auf FIRE oder gleichzeitigem LEFT+RIGHT."},
                    "readFireRaw": {"desc": "Liest den 10-Bit-Rohwert an ADC0 (~1023 unbetätigt, ~892 gedrückt über 10k/68k-Teiler)."},
                },
                "pitfalls": [
                    {
                        "id": "fire-reset-divider",
                        "severity": "critical",
                        "category": "physics",
                        "text": "PB5 teilt sich den Pin mit RESET. PB5 niemals direkt nach GND ziehen; der 10k/68k-Spannungsteiler hält den Pegel sicher über der Reset-Schwelle.",
                    }
                ],
            },
            "tab_audio": {
                "title": "Passiver Buzzer (PB1 / DIP S1)",
                "summary": "Kompakter Rechteckton- und PROGMEM-Melodie-Player an PB1 mit Software-Stummschaltung.",
                "cardinalityNote": "Fest an den Onboard-Buzzer hinter dem Trennschalter S1 gebunden.",
                "apiDocs": {
                    "tabAudioInit": {"desc": "Konfiguriert PB1 als Ausgang im sicheren LOW-Zustand."},
                    "beep": {"desc": "Spielt einen blockierenden Rechteckton mit Frequenz (Hz) und Dauer (ms)."},
                    "playMelody": {"desc": "Spielt eine Noten- und Dauer-Sequenz direkt aus dem PROGMEM."},
                    "tabAudioSetMuted": {"desc": "Schaltet die Software-Stummschaltung ein oder aus."},
                },
                "pitfalls": [
                    {
                        "id": "buzzer-dip-s1-isp",
                        "severity": "critical",
                        "category": "wiring",
                        "text": "DIP-Schalter S1 vor dem Flashen über ICSP auf OFF stellen, damit der Buzzer MISO (PB1) nicht belastet. Danach wieder auf ON stellen.",
                    }
                ],
            },
            "tab_storage": {
                "title": "EEPROM Highscore- & Einstellungs-Speicher",
                "summary": "App-ID-markierte Highscores und CRC-gesicherte Geräteeinstellungen im 512-Byte-EEPROM des ATtiny85.",
                "apiDocs": {
                    "loadHighScore": {"desc": "Lädt den gespeicherten Highscore bei passender Signatur und App-ID; sonst 0."},
                    "saveHighScore": {"desc": "Speichert den Highscore verschleißarm via eeprom_update."},
                    "tabLoadSettings": {"desc": "Lädt versionierte Einstellungen oder setzt Standardwerte bei ungültiger Prüfsumme."},
                    "tabSaveSettings": {"desc": "Speichert versionierte Einstellungen inkl. Prüfsumme im EEPROM."},
                },
                "pitfalls": [
                    {
                        "id": "eeprom-wear",
                        "severity": "tip",
                        "category": "memory",
                        "text": "Highscores nur bei Game Over oder Einstellungsänderung schreiben, niemals in jedem Schleifendurchlauf.",
                    }
                ],
            },
        }
    else:  # sq
        drivers = {
            "tab_oled": {
                "title": "OLED 0.96\" SSD1306 (Pa buffer)",
                "summary": "Drejtues I2C pa framebuffer për ekranin 128x64 në PB3 (SDA) dhe PB4 (SCL), i optimizuar për bateri 3V CR2032.",
                "cardinalityNote": "I lidhur fiks me ekranin e integruar 128x64 OLED.",
                "apiDocs": {
                    "tabOledInit": {"desc": "Inicializon kontrolluesin SSD1306 në modalitetin e faqeve dhe pastron ekranin."},
                    "oledClear": {"desc": "Pastron të 8 faqet horizontale të ekranit (128x64 pikselë)."},
                    "oledSetContrast": {"desc": "Vendos kontrastin e ekranit OLED (0x00..0xFF)."},
                    "oledSetInverted": {"desc": "Kthen ngjyrat e ekranit në harduer pa rivizatuar pikselët."},
                    "oledShake": {"desc": "Kryen një efekt të shkurtër dridhjeje vertikale të ekranit."},
                },
                "pitfalls": [
                    {
                        "id": "oled-no-framebuffer",
                        "severity": "warning",
                        "category": "memory",
                        "text": "ATtiny85 ka vetëm 512 bajt SRAM, ndaj nuk ka framebuffer 1 KB. Vizatoni direkt në faqet 0..7 dhe ruani tekstet statike në PROGMEM.",
                    },
                    {
                        "id": "oled-pinout",
                        "severity": "critical",
                        "category": "wiring",
                        "text": "Pllaka Rev. 1.1 përdor renditjen GND-VCC-SCL-SDA në PB4 (SCL) dhe PB3 (SDA).",
                    },
                ],
            },
            "tab_input": {
                "title": "Menaxheri i 3 butonave (LEFT, RIGHT, FIRE)",
                "summary": "Filtrim jo-bllokues me histerezë ADC0 për pinin e përbashkët RESET/FIRE, klikim i shkurtër, mbajtje e gjatë dhe kombinim L+R.",
                "cardinalityNote": "I lidhur fiks me PB0 (LEFT), PB2 (RIGHT) dhe PB5/ADC0 (FIRE).",
                "loopHint": "Thirrni tabInputUpdate() rregullisht në loop() (<= 20 ms) pa vonesa të gjata bllokuese.",
                "apiDocs": {
                    "tabInputInit": {"desc": "Inicializon gjendjen e butonave dhe injoron butonat e shtypur gjatë nisjes."},
                    "tabInputUpdate": {"desc": "Lexon të 3 butonat dhe përditëson ngjarjet e klikimit, mbajtjes së gjatë dhe përsëritjes."},
                    "tabKeyPressed": {"desc": "Kthen maskën e butonave të shtypur në ciklin aktual."},
                    "tabKeyShortClick": {"desc": "Kthen maskën e butonave të lëshuar para pragut të mbajtjes së gjatë."},
                    "tabKeyBack": {"desc": "Kthen true kur mbahet FIRE gjatë ose shtypen bashkë LEFT+RIGHT."},
                    "readFireRaw": {"desc": "Lexon vlerën e papërpunuar 10-bit ADC0 (~1023 i lirë, ~892 i shtypur me ndarësin 10k/68k)."},
                },
                "pitfalls": [
                    {
                        "id": "fire-reset-divider",
                        "severity": "critical",
                        "category": "physics",
                        "text": "PB5 ndahet me pinin RESET. Mos e lidhni kurrë direkt me GND; ndarësi 10k/68k e mban tensionin mbi pragun e reset-it.",
                    }
                ],
            },
            "tab_audio": {
                "title": "Zilja pasive (PB1 / DIP S1)",
                "summary": "Gjenerator kompakt tonesh dhe melodish nga PROGMEM në PB1 me opsion heshtjeje në softuer.",
                "cardinalityNote": "I lidhur fiks me zilen pasive pas çelësit izolues S1.",
                "apiDocs": {
                    "tabAudioInit": {"desc": "Konfiguron PB1 si dalje në gjendje të sigurt LOW."},
                    "beep": {"desc": "Luan një ton bllokues me frekuencën (Hz) dhe kohëzgjatjen (ms) e dhënë."},
                    "playMelody": {"desc": "Luan një varg notash dhe kohëzgjatjesh direkt nga PROGMEM."},
                    "tabAudioSetMuted": {"desc": "Aktivizon ose çaktivizon heshtjen e zërit në softuer."},
                },
                "pitfalls": [
                    {
                        "id": "buzzer-dip-s1-isp",
                        "severity": "critical",
                        "category": "wiring",
                        "text": "Vendoseni çelësin DIP S1 në OFF para programimit ICSP që zilja të mos ngarkojë MISO (PB1). Kthejeni në ON pas programimit.",
                    }
                ],
            },
            "tab_storage": {
                "title": "Ruajtja EEPROM e rezultateve dhe cilësimeve",
                "summary": "Ruajtje e pikëve më të larta me App-ID dhe cilësime të mbrojtura me CRC në 512 bajt EEPROM të ATtiny85.",
                "apiDocs": {
                    "loadHighScore": {"desc": "Ngarkon rezultatin më të lartë nëse përputhen nënshkrimi dhe App-ID; përndryshe kthen 0."},
                    "saveHighScore": {"desc": "Përditëson rezultatin në EEPROM duke minimizuar ciklet e shkrimit."},
                    "tabLoadSettings": {"desc": "Ngarkon cilësimet e versionuara ose vendos vlerat parazgjedhje nëse janë të pavlefshme."},
                    "tabSaveSettings": {"desc": "Ruan cilësimet e versionuara me kontroll shume në EEPROM."},
                },
                "pitfalls": [
                    {
                        "id": "eeprom-wear",
                        "severity": "tip",
                        "category": "memory",
                        "text": "Ruani pikët vetëm në fund të lojës ose kur ndryshohen cilësimet, kurrë në çdo cikël të loop().",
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

    # 2. Verify locale parity & forbidden terms (zero "Arduino", "SPI", or school names)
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
        svg_unsafe = re.compile(r"<\s*(?:script|iframe|object|embed|foreignobject|filter)\b|javascript\s*:|\bon[a-z]+\s*=", re.IGNORECASE)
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


def main() -> int:
    parser = argparse.ArgumentParser(description="Build & validate Tiny Arc Buddy k-comp Driver Pack v3")
    parser.add_argument("--ref", default="main", help="Source git ref/tag recorded in pack-core.json")
    parser.add_argument("--out-dir", default=str(DEFAULT_OUT_DIR), help="Output directory for pack files")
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
        "sourceRef": args.ref,
        "driverCount": len(core["drivers"]),
        "locales": core["locales"],
        "files": files_lock,
    }
    lock_text = json.dumps(lock_payload, indent=2, ensure_ascii=False) + "\n"
    (out_dir / "pack-lock.json").write_text(lock_text, encoding="utf-8")

    print(
        f"Built & validated {PACK_ID} v{PACK_VERSION} "
        f"({len(core['drivers'])} drivers, locales: {', '.join(core['locales'])}) -> {out_dir}"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
