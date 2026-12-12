#!/usr/bin/env python3
"""
Tiny Arc Buddy - Tutor Guide (A4) Vector SVG Generator (Iteration 2)
Creates print-ready, Titillium Web + Consolas vector diagrams for the 1-page A4 HTL Kaindorf Tutor Guide:
  1. docs/booklet-svgs/tutor_usbasp_jumpers.svg  (90 x 54 mm - Real HW-437 USBasp: JP1 yellow jumper on 5V, JP3 populated & open)
  2. docs/booklet-svgs/tutor_icsp_pinout.svg     (90 x 76 mm - Rev 1.1 PCB Power=OFF / Sound=OFF + zoomed 6-pin ICSP pinout, no designators)

Zero dominant-baseline usage, zero unsupported glyphs (only Titillium Web + Consolas).
"""

import pathlib
import sys
import xml.etree.ElementTree as ET

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT_DIR = REPO_ROOT / "docs" / "booklet-svgs"

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import export_booklet_svgs as pcb_exp


def build_usbasp_jumpers_svg() -> str:
    """90 x 54 mm top-down vector diagram faithfully matching the USBASP V2.0 layout (per reference photos):
    - USB-A plug on left, blue USBASP V2.0 PCB, straight 0-deg ATmega8 chip in center
    - Top-left above R2/R1/R3: JP3 (Slow SCK) - 2-pin header populated & jumperable, normal OPEN
    - Center-right of ATmega8: R (red) & G (green) SMD LEDs; below ATmega8: 12 MHz silver crystal
    - Bottom-middle (right of crystal): JP2 (Self Programming) - OPEN
    - Bottom-right (left of 10-pin ISP box): JP1 (VTarget 5V / 3.3V) - 3-pin header with Jumper on 5V (left 2 pins)!
    - Far right: black right-angle 10-pin shrouded ISP connector protruding right
    """
    w, h = 90.0, 54.0
    parts = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w:.1f}mm" height="{h:.1f}mm" viewBox="0 0 {w:.1f} {h:.1f}">',
        '  <title>USBasp V2.0 Jumper-Einstellung (JP1 = 5V, JP2 offen, JP3 bestückt &amp; offen)</title>',
        '  <defs>',
        '    <linearGradient id="usbMetal" x1="0" y1="0" x2="0" y2="1">',
        '      <stop offset="0%" stop-color="#F1F5F9"/>',
        '      <stop offset="50%" stop-color="#CBD5E1"/>',
        '      <stop offset="100%" stop-color="#94A3B8"/>',
        '    </linearGradient>',
        '    <linearGradient id="bluePcb" x1="0" y1="0" x2="1" y2="1">',
        '      <stop offset="0%" stop-color="#1D4ED8"/>',
        '      <stop offset="100%" stop-color="#1E3A8A"/>',
        '    </linearGradient>',
        '    <linearGradient id="silverPad" x1="0" y1="0" x2="1" y2="1">',
        '      <stop offset="0%" stop-color="#F8FAFC"/>',
        '      <stop offset="60%" stop-color="#CBD5E1"/>',
        '      <stop offset="100%" stop-color="#64748B"/>',
        '    </linearGradient>',
        '    <linearGradient id="yellowCap" x1="0" y1="0" x2="0" y2="1">',
        '      <stop offset="0%" stop-color="#FDE047"/>',
        '      <stop offset="55%" stop-color="#FACC15"/>',
        '      <stop offset="100%" stop-color="#CA8A04"/>',
        '    </linearGradient>',
        '  </defs>',

        '  <g id="Background">',
        f'    <rect x="0.4" y="0.4" width="{w-0.8:.1f}" height="{h-0.8:.1f}" rx="2.4" fill="#F8FAFC" stroke="#CBD5E1" stroke-width="0.45"/>',
        '  </g>',

        # --- USB-A Male Connector (left) ---
        '  <g id="USB-Connector">',
        '    <rect x="3.2" y="21.0" width="14.6" height="12.0" rx="0.8" fill="url(#usbMetal)" stroke="#475569" stroke-width="0.5"/>',
        '    <rect x="6.4" y="23.0" width="3.4" height="2.6" rx="0.3" fill="#334155"/>',
        '    <rect x="6.4" y="28.4" width="3.4" height="2.6" rx="0.3" fill="#334155"/>',
        '    <text x="10.5" y="36.8" text-anchor="middle" fill="#475569" font-family="Titillium Web" font-weight="bold" font-size="2.25">USB-PC</text>',
        '  </g>',

        # --- USBASP V2.0 Blue PCB Body (x=17.6..69.0, y=14.0..39.8) ---
        '  <g id="USBasp-V2-PCB">',
        '    <rect x="17.6" y="14.0" width="51.4" height="25.8" rx="1.2" fill="url(#bluePcb)" stroke="#0F172A" stroke-width="0.55"/>',
        # Silkscreen USBASP V2.0 top-right (matching reference photo!)
        '    <text x="54.2" y="17.6" text-anchor="middle" fill="#E0E7FF" font-family="Consolas" font-weight="bold" font-size="2.25">USBASP V2.0</text>',

        # --- JP3 (Slow SCK): TOP-LEFT above R2/R1/R3! Populated 2-pin header (normal OPEN) ---
        '    <g id="JP3-TopLeft">',
        '      <rect x="20.6" y="14.7" width="6.8" height="4.2" rx="0.5" fill="#0F172A" stroke="#93C5FD" stroke-width="0.4"/>',
        '      <rect x="21.9" y="16.1" width="1.4" height="1.4" rx="0.2" fill="#F8FAFC" stroke="#475569" stroke-width="0.25"/>',
        '      <rect x="24.7" y="16.1" width="1.4" height="1.4" rx="0.2" fill="#F8FAFC" stroke="#475569" stroke-width="0.25"/>',
        '      <text x="24.0" y="21.1" text-anchor="middle" fill="#E0E7FF" font-family="Consolas" font-weight="bold" font-size="1.75">JP3</text>',
        '    </g>',

        # SMD resistors R2, R1, R3 + Fuse F1 & caps C1, C3 on left side (matching photo!)
        '    <rect x="21.6" y="22.0" width="3.8" height="1.6" rx="0.2" fill="#0F172A" stroke="#CBD5E1" stroke-width="0.2"/>',
        '    <rect x="21.6" y="24.4" width="3.8" height="1.6" rx="0.2" fill="#0F172A" stroke="#CBD5E1" stroke-width="0.2"/>',
        '    <rect x="21.6" y="26.8" width="3.8" height="1.6" rx="0.2" fill="#0F172A" stroke="#CBD5E1" stroke-width="0.2"/>',
        '    <rect x="20.2" y="31.2" width="1.8" height="3.8" rx="0.2" fill="#B45309"/>',
        '    <rect x="22.8" y="31.2" width="2.0" height="3.8" rx="0.2" fill="#92400E"/>',
        '    <rect x="25.6" y="31.8" width="1.6" height="3.2" rx="0.2" fill="#B45309"/>',

        # Straight (0-deg) ATmega8 TQFP-32 chip in center (matching photo!)
        '    <g id="ATmega8">',
    ]
    for k in range(6):
        pos = 31.8 + k * 1.48
        parts.append(f'      <rect x="{pos:.2f}" y="17.2" width="0.65" height="1.2" fill="#CBD5E1"/>')
        parts.append(f'      <rect x="{pos:.2f}" y="28.1" width="0.65" height="1.2" fill="#CBD5E1"/>')
        vpos = 19.6 + k * 1.48
        parts.append(f'      <rect x="29.4" y="{vpos:.2f}" width="1.2" height="0.65" fill="#CBD5E1"/>')
        parts.append(f'      <rect x="40.3" y="{vpos:.2f}" width="1.2" height="0.65" fill="#CBD5E1"/>')

    parts.extend([
        '      <rect x="30.5" y="18.3" width="9.9" height="9.9" rx="0.5" fill="#1E293B" stroke="#0F172A" stroke-width="0.42"/>',
        '      <circle cx="32.3" cy="20.1" r="0.6" fill="#94A3B8"/>',
        '      <text x="35.45" y="23.9" text-anchor="middle" fill="#CBD5E1" font-family="Consolas" font-weight="bold" font-size="1.65">ATmega8</text>',
        '    </g>',

        # Red (R) & Green (G) SMD LEDs right of ATmega8 (matching photo!)
        '    <rect x="44.8" y="19.8" width="3.2" height="1.9" rx="0.35" fill="#EF4444" stroke="#7F1D1D" stroke-width="0.25"/>',
        '    <text x="43.3" y="21.4" text-anchor="middle" fill="#E0E7FF" font-family="Consolas" font-weight="bold" font-size="1.65">R</text>',
        '    <rect x="44.8" y="23.2" width="3.2" height="1.9" rx="0.35" fill="#22C55E" stroke="#14532D" stroke-width="0.25"/>',
        '    <text x="43.3" y="24.8" text-anchor="middle" fill="#E0E7FF" font-family="Consolas" font-weight="bold" font-size="1.65">G</text>',

        # Horizontal Silver 12 MHz Crystal right BELOW ATmega8 (matching photo!)
        '    <rect x="29.2" y="32.6" width="11.4" height="4.8" rx="2.2" fill="url(#silverPad)" stroke="#475569" stroke-width="0.4"/>',
        '    <text x="34.9" y="35.6" text-anchor="middle" fill="#334155" font-family="Consolas" font-weight="bold" font-size="1.65">12 MHz</text>',

        # --- JP2 (Self Programming): BOTTOM-MIDDLE right of crystal (OPEN!) ---
        '    <g id="JP2-BottomMid">',
        '      <rect x="42.4" y="33.3" width="6.2" height="4.0" rx="0.5" fill="none" stroke="#93C5FD" stroke-width="0.4"/>',
        '      <circle cx="44.1" cy="35.3" r="0.95" fill="url(#silverPad)" stroke="#0F172A" stroke-width="0.22"/>',
        '      <circle cx="46.9" cy="35.3" r="0.95" fill="url(#silverPad)" stroke="#0F172A" stroke-width="0.22"/>',
        '      <text x="45.5" y="32.4" text-anchor="middle" fill="#E0E7FF" font-family="Consolas" font-weight="bold" font-size="1.75">JP2</text>',
        '    </g>',

        # --- JP1 (VTarget 5V / 3.3V): BOTTOM-RIGHT next to ISP header - YELLOW JUMPER ON 5V (left 2 pins)! ---
        '    <g id="JP1-BottomRight">',
        '      <text x="52.6" y="32.2" text-anchor="middle" fill="#FDE047" font-family="Consolas" font-weight="bold" font-size="1.85">5V</text>',
        '      <text x="58.6" y="32.2" text-anchor="middle" fill="#BFDBFE" font-family="Consolas" font-size="1.65">3.3V</text>',
        '      <rect x="50.0" y="33.0" width="10.2" height="4.8" rx="0.6" fill="#0F172A" stroke="#FDE047" stroke-width="0.5"/>',
        '      <!-- 3 pins left-to-right: 5V (left), Center (mid), 3.3V (right) -->',
        '      <rect x="51.2" y="34.7" width="1.4" height="1.4" rx="0.2" fill="#F8FAFC"/>',
        '      <rect x="54.4" y="34.7" width="1.4" height="1.4" rx="0.2" fill="#F8FAFC"/>',
        '      <rect x="57.6" y="34.7" width="1.4" height="1.4" rx="0.2" fill="#F8FAFC" stroke="#475569" stroke-width="0.25"/>',
        '      <!-- Bright YELLOW Jumper Cap bridging LEFT 2 pins (5V)! -->',
        '      <rect x="50.6" y="33.5" width="5.8" height="3.8" rx="0.6" fill="url(#yellowCap)" stroke="#854D0E" stroke-width="0.45"/>',
        '      <text x="53.5" y="36.05" text-anchor="middle" fill="#0F172A" font-family="Consolas" font-weight="bold" font-size="1.85">5V</text>',
        '    </g>',

        # --- 5 horizontal solder fillets leading into right-angle 10-Pin ISP Box ---
    ])
    for row in range(5):
        py = 18.8 + row * 4.1
        parts.append(f'    <ellipse cx="64.5" cy="{py:.2f}" rx="1.6" ry="0.8" fill="url(#silverPad)" stroke="#475569" stroke-width="0.22"/>')

    parts.extend([
        # --- Right-Angle 10-Pin Black Shrouded ISP Connector (protruding right, matching photo!) ---
        '    <rect x="66.2" y="13.2" width="10.2" height="27.4" rx="0.8" fill="#0F172A" stroke="#334155" stroke-width="0.5"/>',
        '    <rect x="70.8" y="15.0" width="5.6" height="23.8" rx="0.3" fill="#1E293B"/>',
        # Keying slot cutout on right middle edge (matching photo!)
        '    <rect x="72.4" y="24.2" width="4.2" height="5.4" fill="#F8FAFC"/>',
        '    <line x1="71.2" y1="25.6" x2="75.6" y2="25.6" stroke="#CBD5E1" stroke-width="0.65"/>',
        '    <line x1="71.2" y1="28.2" x2="75.6" y2="28.2" stroke="#CBD5E1" stroke-width="0.65"/>',
        '    <text x="82.6" y="25.2" text-anchor="middle" fill="#1E293B" font-family="Titillium Web" font-weight="bold" font-size="2.25">ISP</text>',
        '    <text x="82.6" y="28.1" text-anchor="middle" fill="#475569" font-family="Titillium Web" font-size="1.95">(10 auf</text>',
        '    <text x="82.6" y="30.6" text-anchor="middle" fill="#475569" font-family="Titillium Web" font-size="1.95">6 Pin)</text>',
        '  </g>',

        # --- Clean Outside Callouts (Top = JP3, Bottom-Left = JP2, Bottom-Right = JP1 5V!) ---
        '  <g id="Callouts">',
        # TOP: JP3 (Slow SCK) - populated & normal OPEN
        '    <polyline points="24.0,14.7 24.0,9.6" fill="none" stroke="#475569" stroke-width="0.65"/>',
        '    <circle cx="24.0" cy="14.7" r="0.85" fill="#475569" stroke="#FFFFFF" stroke-width="0.3"/>',
        '    <rect x="11.0" y="3.0" width="66.0" height="6.6" rx="3.3" fill="#475569"/>',
        '    <text x="44.0" y="7.15" text-anchor="middle" fill="#FFFFFF" font-family="Titillium Web" font-weight="bold" font-size="2.35">JP3 (Slow SCK): Stiftleiste bestückt – normal OFFEN</text>',

        # BOTTOM-LEFT: JP2 (Self-Programming) - OPEN
        '    <polyline points="45.5,37.3 45.5,41.6 24.0,41.6 24.0,44.0" fill="none" stroke="#475569" stroke-width="0.6"/>',
        '    <circle cx="45.5" cy="37.3" r="0.8" fill="#475569" stroke="#FFFFFF" stroke-width="0.28"/>',
        '    <rect x="4.5" y="44.0" width="37.5" height="6.4" rx="3.2" fill="#475569"/>',
        '    <text x="23.25" y="48.05" text-anchor="middle" fill="#FFFFFF" font-family="Titillium Web" font-weight="bold" font-size="2.25">JP2 (Self-Prog): OFFEN</text>',

        # BOTTOM-RIGHT: JP1 (VTarget) - 5V ACTIVE (bright green!)
        '    <polyline points="53.5,37.8 53.5,41.6 65.5,41.6 65.5,44.0" fill="none" stroke="#16A34A" stroke-width="0.75"/>',
        '    <circle cx="53.5" cy="37.8" r="0.9" fill="#16A34A" stroke="#FFFFFF" stroke-width="0.32"/>',
        '    <rect x="44.5" y="44.0" width="42.5" height="6.4" rx="3.2" fill="#16A34A"/>',
        '    <text x="65.75" y="48.05" text-anchor="middle" fill="#FFFFFF" font-family="Titillium Web" font-weight="bold" font-size="2.35">JP1 (VTarget): Jumper auf 5V!</text>',
        '  </g>',
        '</svg>\n',
    ])
    return "\n".join(parts)


def build_icsp_pinout_svg() -> str:
    """90 x 76 mm diagram combining Rev 1.1 PCB switch check (Power=OFF, Sound=OFF, 6-Pin ICSP) + exact zoomed pinout.
    Zero PCB component designators (no S1, S4, JP1).
    """
    w, h = 90.0, 76.0

    board = pcb_exp.EagleBoard(pcb_exp.BRD_PATH)
    board.mx, board.my = 0.0, 0.0
    top_all = ["R1", "R2", "R3", "R4", "R5", "LEFT", "RIGHT", "JUMP", "IC1", "S1", "U$1", "LED1", "S4", "SP1"]

    sc = 0.68
    bx0, by0 = 26.8, 5.8

    def bpt(ex, ey):
        sx, sy = board.to_svg(ex, ey, bottom=False)
        return bx0 + sx * sc, by0 + sy * sc

    pcb_layers = [
        board.render_pcb_layer(False),
        board.render_copper_layer(False),
        board.render_silkscreen_layer(False),
        board.render_pads_layer(False),
        '    <g id="Components-Installed">',
    ]
    for ename in top_all:
        pcb_layers.append(board.render_component(ename, opacity=0.95, bottom=False, with_chip=(ename == "IC1")))
    pcb_layers.append('    </g>')

    s4_el = board.elements["S4"]
    s1_el = board.elements["S1"]
    jp_ex, jp_ey = board.pad_center("JP1")
    s4x, s4y = bpt(s4_el["x"], s4_el["y"] + 1.4)
    s1x, s1y = bpt(s1_el["x"], s1_el["y"])
    jpx, jpy = bpt(jp_ex, jp_ey)

    parts = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w:.1f}mm" height="{h:.1f}mm" viewBox="0 0 {w:.1f} {h:.1f}">',
        '  <title>Tiny Arc Buddy Rev. 1.1 - Schalter-Check &amp; 6-Pin ICSP-Belegung</title>',
        '  <defs>',
        '    <linearGradient id="padSilver" x1="0" y1="0" x2="1" y2="1">',
        '      <stop offset="0%" stop-color="#F8FAFC"/>',
        '      <stop offset="55%" stop-color="#CBD5E1"/>',
        '      <stop offset="100%" stop-color="#64748B"/>',
        '    </linearGradient>',
        '  </defs>',

        '  <g id="Background">',
        f'    <rect x="0.4" y="0.4" width="{w-0.8:.1f}" height="{h-0.8:.1f}" rx="2.4" fill="#F8FAFC" stroke="#CBD5E1" stroke-width="0.45"/>',
        '  </g>',

        # --- TOP HALF: Rev 1.1 Board with Power=OFF, Sound=OFF, 6-Pin ICSP callouts ---
        f'  <g id="PCB-Scaled" transform="translate({bx0:.2f},{by0:.2f}) scale({sc:.4f})">',
        "\n".join(pcb_layers),
        '  </g>',

        '  <g id="PCB-Callouts">',
        f'    <rect x="{s4x-4.8:.2f}" y="{s4y-3.4:.2f}" width="9.6" height="6.8" rx="1.2" fill="#DC2626" fill-opacity="0.16" stroke="#DC2626" stroke-width="0.65"/>',
        f'    <rect x="{s1x-3.8:.2f}" y="{s1y-2.5:.2f}" width="7.6" height="5.0" rx="1.0" fill="#DC2626" fill-opacity="0.16" stroke="#DC2626" stroke-width="0.65"/>',
        f'    <rect x="{jpx-2.6:.2f}" y="{jpy-3.2:.2f}" width="5.2" height="6.4" rx="0.9" fill="#FFC400" fill-opacity="0.22" stroke="#D97706" stroke-width="0.7"/>',

        # Badge 1 (top-right): 1. Power = OFF
        f'    <polyline points="{s4x+4.8:.2f},{s4y:.2f} 64.5,{s4y:.2f}" fill="none" stroke="#DC2626" stroke-width="0.65"/>',
        f'    <rect x="64.5" y="{s4y-3.1:.2f}" width="23.5" height="6.2" rx="2.8" fill="#DC2626"/>',
        f'    <text x="76.25" y="{s4y+0.88:.2f}" text-anchor="middle" fill="#FFFFFF" font-family="Titillium Web" font-weight="bold" font-size="2.25">1. Power = OFF</text>',

        # Badge 2 (bottom-left): 2. Sound = OFF
        f'    <polyline points="{s1x-3.8:.2f},{s1y:.2f} 24.5,{s1y:.2f}" fill="none" stroke="#DC2626" stroke-width="0.65"/>',
        f'    <rect x="1.8" y="{s1y-3.1:.2f}" width="22.8" height="6.2" rx="2.8" fill="#DC2626"/>',
        f'    <text x="13.2" y="{s1y+0.88:.2f}" text-anchor="middle" fill="#FFFFFF" font-family="Titillium Web" font-weight="bold" font-size="2.25">2. Sound = OFF</text>',

        # Badge 3 (top-left): 3. 6-Pin ICSP
        f'    <polyline points="{jpx-2.6:.2f},{jpy:.2f} 24.5,{jpy:.2f}" fill="none" stroke="#D97706" stroke-width="0.65"/>',
        f'    <rect x="1.8" y="{jpy-3.1:.2f}" width="22.8" height="6.2" rx="2.8" fill="#D97706"/>',
        f'    <text x="13.2" y="{jpy+0.88:.2f}" text-anchor="middle" fill="#FFFFFF" font-family="Titillium Web" font-weight="bold" font-size="2.25">3. 6-Pin ICSP</text>',
        f'    <line x1="{jpx:.2f}" y1="{jpy+3.2:.2f}" x2="45.0" y2="43.5" stroke="#D97706" stroke-width="0.55" stroke-dasharray="1.3,0.9"/>',
        '  </g>',

        # --- BOTTOM HALF: Zoomed 2x3 ICSP Pinout Box ---
        '  <g id="ICSP-Zoom-Box">',
        '    <rect x="2.3" y="43.5" width="85.4" height="30.4" rx="2.2" fill="#542282" stroke="#371357" stroke-width="0.55"/>',
        '    <text x="45.0" y="47.4" text-anchor="middle" fill="#FFC400" font-family="Titillium Web" font-weight="bold" font-size="2.55">ZOOM: 6-PIN ICSP-KONTAKTE (VORDERSEITE)</text>',
        '    <rect x="36.2" y="49.2" width="17.6" height="19.6" rx="1.6" fill="#3B155E" stroke="#A78BFA" stroke-width="0.45"/>',
    ]

    left_pins = [
        (6, "6 · GND",       "#475569", 53.0),
        (4, "4 · MOSI",      "#2563EB", 59.0),
        (2, "2 · VCC (+5V)", "#DC2626", 65.0),
    ]
    right_pins = [
        (5, "5 · RESET",     "#7C3AED", 53.0),
        (3, "3 · SCK",       "#2563EB", 59.0),
        (1, "1 · MISO (P1)", "#D97706", 65.0),
    ]

    for pnum, lbl, col, py in left_pins:
        parts.append(f'    <circle cx="41.0" cy="{py:.1f}" r="2.05" fill="url(#padSilver)" stroke="#FFFFFF" stroke-width="0.35"/>')
        parts.append(f'    <circle cx="41.0" cy="{py:.1f}" r="0.95" fill="#1C1824"/>')
        parts.append(f'    <line x1="34.2" y1="{py:.1f}" x2="38.8" y2="{py:.1f}" stroke="#E9D5FF" stroke-width="0.45"/>')
        parts.append(f'    <rect x="5.2" y="{py-2.3:.1f}" width="29.0" height="4.6" rx="1.4" fill="{col}"/>')
        parts.append(f'    <text x="19.7" y="{py+0.78:.2f}" text-anchor="middle" fill="#FFFFFF" font-family="Consolas" font-weight="bold" font-size="2.25">{lbl}</text>')

    for pnum, lbl, col, py in right_pins:
        if pnum == 1:
            parts.append(f'    <rect x="46.85" y="{py-2.15:.2f}" width="4.3" height="4.3" rx="0.45" fill="url(#padSilver)" stroke="#FFC400" stroke-width="0.65"/>')
            parts.append(f'    <circle cx="49.0" cy="{py:.1f}" r="0.95" fill="#1C1824"/>')
        else:
            parts.append(f'    <circle cx="49.0" cy="{py:.1f}" r="2.05" fill="url(#padSilver)" stroke="#FFFFFF" stroke-width="0.35"/>')
            parts.append(f'    <circle cx="49.0" cy="{py:.1f}" r="0.95" fill="#1C1824"/>')
        parts.append(f'    <line x1="51.2" y1="{py:.1f}" x2="55.8" y2="{py:.1f}" stroke="#E9D5FF" stroke-width="0.45"/>')
        parts.append(f'    <rect x="55.8" y="{py-2.3:.1f}" width="29.0" height="4.6" rx="1.4" fill="{col}"/>')
        parts.append(f'    <text x="70.3" y="{py+0.78:.2f}" text-anchor="middle" fill="#FFFFFF" font-family="Consolas" font-weight="bold" font-size="2.25">{lbl}</text>')

    parts.extend([
        '    <text x="45.0" y="72.2" text-anchor="middle" fill="#F8FAFC" font-family="Titillium Web" font-weight="bold" font-size="2.0">Pin 1 (MISO, unten rechts): Markierung / roter Draht des 2×3-Steckers hier!</text>',
        '  </g>',
        '</svg>\n',
    ])
    return "\n".join(parts)


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    files = [
        ("tutor_usbasp_jumpers.svg", build_usbasp_jumpers_svg()),
        ("tutor_icsp_pinout.svg",    build_icsp_pinout_svg()),
    ]
    for fname, content in files:
        ET.fromstring(content)
        (OUT_DIR / fname).write_text(content, encoding="utf-8")
    print(f"Generated & validated {len(files)} Tutor Guide SVGs -> {OUT_DIR}")


if __name__ == "__main__":
    main()
