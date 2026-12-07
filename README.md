# Tiny Arc Buddy: Embedded STEM Education Platform

![Tiny Arc Buddy](images/TinyArcBuddy.png)

An open-source, ATtiny85-based handheld console designed as a dual-purpose platform: a low-level embedded engineering reference and a hands-on STEM educational tool. It is based on the ATtiny85 Tiny Arcade Console by lonesoulsurfer (https://www.instructables.com/Tiny-Arcade-Game-Attiny85).

Developed at **HTL Kaindorf** for STEM workshops, this project demystifies hardware assembly and embedded firmware development for 8th-grade middle school students.

---

## 🧠 Pedagogical Approach

The Tiny Arc Buddy provides a frictionless, high-impact introduction to STEM without requiring prior programming or electronics experience:

* **Peer-to-Peer Mentoring:** Middle school students act as "Lead Engineers" doing the hands-on soldering and coding, guided by older HTL students acting as "Senior Advisors."
* **Tangible Milestones:** Hardware assembly progresses from low-profile to high-profile through-hole components with clear visual checkpoints.
* **Immediate Feedback Loop:** Every app shares a standardized `ZONE 1: APP SETTINGS` block (`OWNER_NAME`, `BUILD_DATE`, `EVENT_LINE1`, `EVENT_LINE2`). Students personalize the code and flash it directly via USBasp using the custom **Tiny Arc Buddy** Arduino Board Package.
* **Curriculum Alignment:** In addition to classic arcade games, the platform includes a 14-tool MINT calculator (geometry, physics, algebra) and a full 118-element Periodic Table reference.

---

## ⚡ Hardware Architecture (Rev. 1.1)

| **Front Board Layout** | **Schematic Diagram** |
| :---: | :---: |
| ![Board Layout](images/Board.png) | ![Circuit Schematic](images/Schematics.png) |

Designed around strict BOM constraints, beginner-friendly through-hole technology (THT), and coin-cell operation (53.6 × 49.5 mm PCB):

* **MCU:** Microchip ATtiny85-20PU (8 KB Flash, 512 Bytes SRAM).
* **Clock:** 8 MHz Internal Oscillator (recommended for 3V CR2032; 16 MHz PLL optionally selectable in the Board Package).
* **Display:** 0.96" I²C SSD1306 Monochrome OLED (`128 × 64`, pinout **`GND – VCC – SCL – SDA`**).
* **Inputs:**
  * `BTN_LEFT` (`PB0`) – Active-HIGH tactile button with external 10 kΩ pull-down (`R3`).
  * `BTN_RIGHT` (`PB2`) – Active-HIGH tactile button with external 10 kΩ pull-down (`R2`).
  * `BTN_FIRE` (`PB5` / `ADC0`) – Active-LOW analog divider (`R4` 10 kΩ pull-up / `R5` 68 kΩ to GND) to share the RESET pin safely.
* **Audio:** Passive Buzzer (`SP1`) driven by `PB1` (`MISO`) via a **1-position THT DIP switch (`S1`)** for ISP isolation and hardware mute.
* **Programming:** 6-pin ICSP header (`JP1`) for USBasp.
* **Power:** 3V CR2032 coin cell with an SS12F23 (`S4`) slider switch and 2 mA power LED (`LED1`).

> ⚠️ **Programming Note (Rev. 1.1):** Set the 1-position DIP switch **`S1` to `OFF`** (and switch power `S4` to `OFF` / remove the CR2032) before flashing via USBasp. Switch `S1` back to `ON` afterwards to enable sound.

---

## 📑 Bill of Materials (BOM)

| Qty | Component | Designator / Notes |
| :--- | :--- | :--- |
| **1** | Custom PCB | Tiny Arc Buddy Rev. 1.1 (53.6 × 49.5 mm) |
| **1** | ATtiny85-20PU | Microcontroller (DIP-8 package) |
| **1** | DIL-8 Socket | IC Socket for ATtiny85 (`IC1`) |
| **1** | SSD1306 OLED Display | 0.96" I²C Monochrome 128×64 (`GND-VCC-SCL-SDA`!) |
| **3** | Resistor 10 kΩ (1%) | Pull-downs & RESET pull-up (`R2`, `R3`, `R4`) |
| **1** | Resistor 68 kΩ (1%) | FIRE button voltage divider (`R5`) |
| **1** | Resistor 680 Ω (1%) | LED current limiter (`R1`) |
| **3** | Tactile Push Buttons | 6×6 mm THT Push Buttons (`LEFT`, `RIGHT`, `JUMP`/`FIRE`) |
| **1** | Slider Switch | SS12F23 / EG1213 Power Switch (`S4`) |
| **1** | 1-Pos. DIP Switch (THT) | Epoxy-sealed, raised actuator, RM 7.62 mm (`S1`, Sound/ISP Mute) |
| **1** | 2×3 Pin Header (2.54 mm) | 6-pin ICSP Programming Header (`JP1`) |
| **1** | LED 3 mm (2 mA) | Power Indicator (`LED1`) |
| **1** | CR2032 Battery Holder | **Mount on BOTTOM side of PCB!** (`U$2`) |
| **1** | CR2032 3V Battery | Coin Cell Power Source |
| **1** | Passive Buzzer (12 mm) | AL60P footprint (`SP1`) |
| **Tool** | USBasp Programmer | Used with 6-pin ICSP cable for flashing ATtiny85 |

---

## 🚀 Quick Start (Arduino IDE All-in-One Board Package)

The repository provides a dedicated **All-in-One Arduino Board Package** (`Tiny Arc Buddy Boards`) that bundles the ATtiny85 core, pre-configured USBasp upload/fuse settings, the unified `TinyArcBuddy` library, and all apps as built-in examples:

1. Open **Arduino IDE → File → Preferences** and add this **Additional Boards Manager URL**:
   ```text
   https://raw.githubusercontent.com/andkuc/TinyArcBuddy/main/package_tinyarcbuddy_index.json
   ```
2. Open **Tools → Board → Boards Manager**, search for **`Tiny Arc Buddy`**, and click **Install**.
3. Select **Tools → Board → Tiny Arc Buddy Boards → Tiny Arc Buddy (ATtiny85)**.
   * **Clock:** `8 MHz (Internal - Recommended / CR2032)` *(default)* or `16 MHz (Internal PLL - Experimental)`.
   * **Programmer:** `USBasp (Tiny Arc Buddy)` *(use `USBasp Slow` if flashing a factory-fresh 1 MHz chip fails)*.
4. **First-time chip setup:** Set `S1` (Buzzer DIP) to `OFF`, connect USBasp, and run **Tools → Burn Bootloader** once to configure the 8 MHz internal clock fuses.
5. Open any app via **File → Examples → TinyArcBuddy**, edit `OWNER_NAME` & `BUILD_DATE` in `ZONE 1`, and click **Upload** (flashes directly via USBasp!).

---

## 🎮 Included Examples (`File → Examples → TinyArcBuddy`)

| Example | Description |
| :--- | :--- |
| **`00_HardwareTest`** | Interactive self-test for OLED, Buzzer, `LEFT`, `RIGHT`, and `FIRE` (with live ADC0 readout) – ideal for pre-flashing workshop chips. |
| **`01_HelloBuddy`** | Minimal starter template for students writing their own Tiny Arc Buddy sketch. |
| **`BrickBreaker`** | 10-level Brick Breaker with 4 brick types, wide-paddle power-up, and EEPROM high score. |
| **`SpaceInvaders`** | Wave-based Space Invaders with destructible bunkers, UFO bonus, extra lives, and hardware screen shake. |
| **`Tetris`** | Smooth 8 MHz Tetris with ghost piece, next-piece preview, wall-kick rotation, and `LEFT+RIGHT` fast drop. |
| **`Snake`** | Classic 3-button arcade Snake with progressive speed and EEPROM high score. |
| **`MINTTool`** | 14-tool STEM pocket calculator (Geometry, Physics, Algebra incl. 2×2 linear systems & quadratic equations). |
| **`PeriodicTable`** | Complete 118-element PROGMEM database with 2× symbol carousel and detailed data cards. |

---

## ⚙️ Software Engineering & Memory Optimization

Standard SSD1306 libraries require a 1 KB framebuffer, exceeding the ATtiny85's 512 bytes of SRAM. The unified [`TinyArcBuddy`](software/TinyArcBuddy/src/TinyArcBuddy.h) library solves this with:

* **Bufferless Artifact-Free I²C Engine:** Direct-port bit-banged I²C (`i2cStart()`, `i2cWrite()`, `i2cStop()`) supporting both 8 MHz and 16 MHz with $O(1)$ RAM.
* **Unified 5×7 PROGMEM Font:** 58 glyphs including math operators, brackets, arrows, and automatic lowercase-to-uppercase mapping so student names like `"Anna"` always render cleanly.
* **Fixed-Point Arithmetic:** Scaled integer math (`drawFixedPoint2`, `drawFixedPoint3`, `isqrt`) without `<math.h>` float bloat.
* **App-Tagged EEPROM High Scores:** 2-byte magic/app-ID header prevents stale scores when switching games.
* **Automated CI:** [`.github/workflows/ci.yml`](.github/workflows/ci.yml) builds the All-in-One Board Package and compiles every example for 8 MHz & 16 MHz, verifying Flash (< 8 KB) and SRAM (< 512 B) budgets on every push.

---

## 🗂️ Repository Structure

```text
.
├── board-package/              # Arduino ATtiny85 core, boards.txt, platform.txt, programmers.txt
├── software/
│   └── TinyArcBuddy/           # Unified Arduino Library (src/ + all 8 examples/)
├── hardware/                   # Eagle .sch/.brd & Gerber manufacturing files
├── docs/                       # DevelopersGuide, TutorGuide, AssortmentBox
├── images/                     # Board renders, schematics, logos, photos
├── scripts/
│   └── build_package.py        # Builds All-in-One .zip & package_tinyarcbuddy_index.json
├── .github/workflows/          # CI firmware build checks & automated tag releases
├── package_tinyarcbuddy_index.json
└── README.md
```

---

## 📜 Copyright & Licensing

The **Tiny Arc Buddy** is an open educational project developed by Andreas Kucher:

* **Software:** [MIT License](LICENSE) (*Copyright (c) 2026 Andreas Kucher*)
* **Hardware:** CERN Open Hardware Licence Version 2 – Permissive (**CERN-OHL-P**)
* **Documentation:** Creative Commons Attribution 4.0 International (**CC BY 4.0**)
