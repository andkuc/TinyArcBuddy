#!/usr/bin/env python3
"""
Tiny Arc Buddy - Educational Booklet Extra SVGs Generator
Generates 7 publication-grade, Adobe-Illustrator-layered vector SVGs for the 16-page A5 booklet:
  1. safety_rules.svg          (Page 2: 4 golden workshop safety rules)
  2. attiny85_inside.svg       (Page 3: X-ray cutaway of ATtiny85 CPU + Flash + SRAM + EEPROM + 8 pins)
  3. anatomy_board.svg         (Page 3: Annotated PCB overview with 6 callout pointers)
  4. resistor_color_table.svg  (Page 4: Compact 5-band 1% color code cheat sheet)
  5. app_previews.svg          (Page 13: 6 pixel-art OLED app preview cards)
  6. flash_prep_diagram.svg    (Page 14: Pre-flash switch check S4=OFF, S1=OFF + 6 ICSP pads)
  7. github_qr.svg             (Page 16: Real scannable ISO-18004 Version 3-M QR code for GitHub repo)
"""

import pathlib
import sys
import xml.etree.ElementTree as ET
from xml.sax.saxutils import escape

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT_DIR = REPO_ROOT / "docs" / "booklet-svgs"
SCRIPTS_DIR = REPO_ROOT / "scripts"
sys.path.insert(0, str(SCRIPTS_DIR))
import export_booklet_svgs as pcb_exp


# ==============================================================================
# PURE-PYTHON ISO/IEC 18004 QR CODE ENCODER (Version 3-M, 29x29, up to 42 bytes)
# ==============================================================================
def _gf_mul(a: int, b: int) -> int:
    res = 0
    while b:
        if b & 1:
            res ^= a
        a <<= 1
        if a & 0x100:
            a ^= 0x11D
        b >>= 1
    return res


def _rs_encode(data: list, ec_len: int) -> list:
    # Build generator polynomial prod_{i=0..ec_len-1} (x - alpha^i)
    gen = [1]
    p = 1
    for _ in range(ec_len):
        nxt = [0] * (len(gen) + 1)
        for j, coeff in enumerate(gen):
            nxt[j] ^= coeff
            nxt[j + 1] ^= _gf_mul(coeff, p)
        gen = nxt
        p = _gf_mul(p, 2)

    buf = list(data) + [0] * ec_len
    for i in range(len(data)):
        coef = buf[i]
        if coef != 0:
            for j in range(1, len(gen)):
                buf[i + j] ^= _gf_mul(gen[j], coef)
    return buf[len(data):]


def _qr_format_bits(ec_bits: int, mask_id: int) -> int:
    # ec_bits: M = 0b00, L = 0b01, H = 0b10, Q = 0b11
    data = (ec_bits << 3) | mask_id
    rem = data << 10
    for i in range(4, -1, -1):
        if rem & (1 << (i + 10)):
            rem ^= 0x537 << i
    return ((data << 10) | rem) ^ 0x5412


def make_qr_v3m(text: str):
    raw = text.encode("utf-8")
    assert len(raw) <= 42, "Text exceeds QR Version 3-M byte capacity"
    # Byte mode (0100) + 8-bit length + bytes + terminator + pad bytes to 44 codewords
    bits = [0, 1, 0, 0]
    for b in range(7, -1, -1):
        bits.append((len(raw) >> b) & 1)
    for byte in raw:
        for b in range(7, -1, -1):
            bits.append((byte >> b) & 1)
    # Terminator (up to 4 zeros)
    for _ in range(min(4, 44 * 8 - len(bits))):
        bits.append(0)
    while len(bits) % 8 != 0:
        bits.append(0)
    cw = []
    for i in range(0, len(bits), 8):
        v = 0
        for b in bits[i:i + 8]:
            v = (v << 1) | b
        cw.append(v)
    pad = [0xEC, 0x11]
    pi = 0
    while len(cw) < 44:
        cw.append(pad[pi])
        pi ^= 1
    ec = _rs_encode(cw, 26)
    all_cw = cw + ec
    stream = []
    for byte in all_cw:
        for b in range(7, -1, -1):
            stream.append((byte >> b) & 1)
    stream.extend([0] * 7)  # 7 remainder bits for Version 3

    N = 29
    grid = [[None] * N for _ in range(N)]
    is_func = [[False] * N for _ in range(N)]

    def set_func(r, c, val):
        if 0 <= r < N and 0 <= c < N:
            grid[r][c] = val
            is_func[r][c] = True

    # Finder patterns + separators
    for fr, fc in [(0, 0), (0, N - 7), (N - 7, 0)]:
        for dr in range(-1, 8):
            for dc in range(-1, 8):
                r, c = fr + dr, fc + dc
                if 0 <= r < N and 0 <= c < N:
                    in_outer = 0 <= dr <= 6 and 0 <= dc <= 6
                    val = False
                    if in_outer:
                        if dr in (0, 6) or dc in (0, 6) or (2 <= dr <= 4 and 2 <= dc <= 4):
                            val = True
                    set_func(r, c, val)

    # Alignment pattern at (22, 22)
    for dr in range(-2, 3):
        for dc in range(-2, 3):
            val = (max(abs(dr), abs(dc)) != 1)
            set_func(22 + dr, 22 + dc, val)

    # Timing patterns
    for i in range(8, N - 8):
        set_func(6, i, i % 2 == 0)
        set_func(i, 6, i % 2 == 0)

    # Reserve format info + dark module
    for i in range(9):
        if not is_func[8][i]:
            set_func(8, i, False)
        if not is_func[i][8]:
            set_func(i, 8, False)
    for i in range(N - 8, N):
        set_func(8, i, False)
        set_func(i, 8, False)
    set_func(4 * 3 + 9, 8, True)  # Dark module at (21, 8)

    # Place data bits in zigzag
    idx = 0
    col = N - 1
    up = True
    while col > 0:
        if col == 6:
            col -= 1
        rows = range(N - 1, -1, -1) if up else range(N)
        for r in rows:
            for dc in (0, -1):
                c = col + dc
                if not is_func[r][c]:
                    grid[r][c] = bool(stream[idx])
                    idx += 1
        col -= 2
        up = not up
    assert idx == 567, f"Expected 567 bits placed, got {idx}"

    # Evaluate all 8 masks & pick lowest penalty
    mask_fns = [
        lambda r, c: (r + c) % 2 == 0,
        lambda r, c: r % 2 == 0,
        lambda r, c: c % 3 == 0,
        lambda r, c: (r + c) % 3 == 0,
        lambda r, c: ((r // 2) + (c // 3)) % 2 == 0,
        lambda r, c: ((r * c) % 2 + (r * c) % 3) == 0,
        lambda r, c: (((r * c) % 2 + (r * c) % 3) % 2) == 0,
        lambda r, c: (((r + c) % 2 + (r * c) % 3) % 2) == 0,
    ]

    def apply_format(g, mask_id):
        fb = _qr_format_bits(0b00, mask_id)  # EC level M = 00
        # Bit 14 is MSB, Bit 0 is LSB
        coords1 = [(8, 0), (8, 1), (8, 2), (8, 3), (8, 4), (8, 5), (8, 7), (8, 8),
                   (7, 8), (5, 8), (4, 8), (3, 8), (2, 8), (1, 8), (0, 8)]
        coords2 = [(N - 1, 8), (N - 2, 8), (N - 3, 8), (N - 4, 8), (N - 5, 8), (N - 6, 8), (N - 7, 8),
                   (8, N - 8), (8, N - 7), (8, N - 6), (8, N - 5), (8, N - 4), (8, N - 3), (8, N - 2), (8, N - 1)]
        for i in range(15):
            bit = bool((fb >> (14 - i)) & 1)
            r1, c1 = coords1[i]
            r2, c2 = coords2[i]
            g[r1][c1] = bit
            g[r2][c2] = bit

    best_grid = None
    best_pen = 10**9
    for mid, mfn in enumerate(mask_fns):
        cand = [row[:] for row in grid]
        for r in range(N):
            for c in range(N):
                if not is_func[r][c] and mfn(r, c):
                    cand[r][c] = not cand[r][c]
        apply_format(cand, mid)
        # Penalty score (runs + 2x2 blocks + balance)
        pen = 0
        for r in range(N):
            run = 1
            for c in range(1, N):
                if cand[r][c] == cand[r][c - 1]:
                    run += 1
                else:
                    if run >= 5:
                        pen += 3 + (run - 5)
                    run = 1
            if run >= 5:
                pen += 3 + (run - 5)
        for c in range(N):
            run = 1
            for r in range(1, N):
                if cand[r][c] == cand[r - 1][c]:
                    run += 1
                else:
                    if run >= 5:
                        pen += 3 + (run - 5)
                    run = 1
            if run >= 5:
                pen += 3 + (run - 5)
        for r in range(N - 1):
            for c in range(N - 1):
                if cand[r][c] == cand[r][c + 1] == cand[r + 1][c] == cand[r + 1][c + 1]:
                    pen += 3
        dark = sum(1 for r in range(N) for c in range(N) if cand[r][c])
        pen += abs(dark * 100 // (N * N) - 50) // 5 * 10
        if pen < best_pen:
            best_pen = pen
            best_grid = cand

    return best_grid


# ==============================================================================
# 1. SAFETY RULES SVG (Page 2, 128 x 42 mm)
# ==============================================================================
def build_safety_rules_svg() -> str:
    w, h = 128.0, 42.0
    cards = [
        ("330 °C HEISS!", "Lötkolben nur am", "Griff halten!", "#DC2626", "#FEE2E2"),
        ("IMMER ABLEGEN", "Kolben sofort sicher", "in die Ablage legen!", "#D97706", "#FEF3C7"),
        ("DRAHT HALTEN", "Beim Abzwicken", "Drahtende festhalten!", "#2563EB", "#DBEAFE"),
        ("HÄNDE WASCHEN", "Nach dem Löten", "gründlich waschen!", "#16A34A", "#DCFCE7"),
    ]
    cw = 29.6
    gap = 2.5
    x0 = 1.0
    parts = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}mm" height="{h}mm" viewBox="0 0 {w} {h}">',
        '  <title>Tiny Arc Buddy - 4 Goldene Sicherheitsregeln</title>',
        '  <g id="Safety-Cards">',
    ]
    for i, (t1, l1, l2, acc, bg) in enumerate(cards):
        cx = x0 + i * (cw + gap)
        mx = cx + cw / 2.0
        parts.append(f'    <rect x="{cx:.2f}" y="1.0" width="{cw:.2f}" height="40.0" rx="2.6" fill="{bg}" stroke="{acc}" stroke-width="0.55"/>')
        parts.append(f'    <circle cx="{mx:.2f}" cy="13.0" r="8.2" fill="#FFFFFF" stroke="{acc}" stroke-width="0.55"/>')

        if i == 0:
            # Hot iron icon (red hot tip + grip)
            parts.append(f'    <g transform="translate({mx:.2f},13.0) rotate(-35)">')
            parts.append('      <rect x="-5.8" y="-1.7" width="6.2" height="3.4" rx="1.2" fill="#1E293B"/>')
            parts.append('      <rect x="0.4" y="-1.0" width="3.4" height="2.0" fill="#94A3B8"/>')
            parts.append('      <path d="M 3.8,-0.9 L 6.8,0 L 3.8,0.9 Z" fill="#EF4444"/>')
            parts.append('    </g>')
            parts.append(f'    <path d="M {mx+4.0:.2f},6.8 Q {mx+5.2:.2f},8.0 {mx+4.0:.2f},9.4" fill="none" stroke="#EF4444" stroke-width="0.55" stroke-linecap="round"/>')
        elif i == 1:
            # Clear soldering iron resting safely INSIDE a sturdy soldering cradle!
            # Sturdy base plate + yellow sponge recess
            parts.append(f'    <rect x="{mx-5.4:.2f}" y="16.2" width="10.8" height="2.4" rx="0.7" fill="#334155"/>')
            parts.append(f'    <rect x="{mx-4.4:.2f}" y="15.5" width="4.0" height="1.0" rx="0.3" fill="#FCD34D" stroke="#B45309" stroke-width="0.25"/>')
            # Angled protective spring funnel on right side of base
            parts.append(f'    <path d="M {mx+0.2:.2f},16.2 L {mx+2.4:.2f},10.6 L {mx+4.6:.2f},11.8 L {mx+3.0:.2f},16.2 Z" fill="#94A3B8" stroke="#475569" stroke-width="0.45" stroke-linejoin="round"/>')
            # Soldering iron parked safely tip-down inside the funnel!
            parts.append(f'    <g transform="translate({mx+1.2:.2f},11.4) rotate(125)">')
            parts.append('      <rect x="-5.8" y="-1.35" width="5.2" height="2.7" rx="1.0" fill="#542282" stroke="#1E293B" stroke-width="0.3"/>')
            parts.append('      <rect x="-0.6" y="-0.75" width="3.0" height="1.5" fill="#CBD5E1" stroke="#475569" stroke-width="0.25"/>')
            parts.append('      <polygon points="2.4,-0.65 4.8,0 2.4,0.65" fill="#64748B"/>')
            parts.append('    </g>')
            # Crisp small green OK checkmark top-left inside circle
            parts.append(f'    <circle cx="{mx-4.0:.2f}" cy="9.2" r="2.2" fill="#16A34A" stroke="#FFFFFF" stroke-width="0.35"/>')
            parts.append(f'    <polyline points="{mx-5.0:.2f},9.2 {mx-4.2:.2f},10.0 {mx-2.9:.2f},8.4" fill="none" stroke="#FFFFFF" stroke-width="0.75" stroke-linecap="round" stroke-linejoin="round"/>')
        elif i == 2:
            # Clear fingertips holding the top of a wire while flush-cutter snips below!
            # Vertical silver wire
            parts.append(f'    <line x1="{mx-1.2:.2f}" y1="7.2" x2="{mx-1.2:.2f}" y2="18.6" stroke="#475569" stroke-width="1.05" stroke-linecap="round"/>')
            # Cute stylized fingers pinching top wire end from the left
            parts.append(f'    <rect x="{mx-6.2:.2f}" y="7.6" width="5.6" height="2.3" rx="1.15" fill="#FDBA8C" stroke="#9A3412" stroke-width="0.38"/>')
            parts.append(f'    <rect x="{mx-5.6:.2f}" y="9.8" width="5.0" height="2.1" rx="1.05" fill="#FED7AA" stroke="#9A3412" stroke-width="0.38"/>')
            # Tiny dashed red cut line
            parts.append(f'    <line x1="{mx-3.6:.2f}" y1="14.2" x2="{mx+1.0:.2f}" y2="14.2" stroke="#DC2626" stroke-width="0.45" stroke-dasharray="1.0 0.7"/>')
            # Recognizable flush-cutter jaws coming in from right!
            parts.append(f'    <polygon points="{mx-0.5:.2f},14.2 {mx+2.5:.2f},12.6 {mx+2.9:.2f},14.0" fill="#CBD5E1" stroke="#334155" stroke-width="0.35" stroke-linejoin="round"/>')
            parts.append(f'    <polygon points="{mx-0.5:.2f},14.2 {mx+2.5:.2f},15.8 {mx+2.9:.2f},14.4" fill="#94A3B8" stroke="#334155" stroke-width="0.35" stroke-linejoin="round"/>')
            parts.append(f'    <path d="M {mx+2.7:.2f},13.4 L {mx+6.2:.2f},12.2" fill="none" stroke="#2563EB" stroke-width="1.35" stroke-linecap="round"/>')
            parts.append(f'    <path d="M {mx+2.7:.2f},15.0 L {mx+6.2:.2f},16.2" fill="none" stroke="#2563EB" stroke-width="1.35" stroke-linecap="round"/>')
            parts.append(f'    <circle cx="{mx+2.5:.2f}" cy="14.2" r="0.65" fill="#334155"/>')
        else:
            # Water drops / handwash icon
            parts.append(f'    <path d="M {mx-2.4:.2f},8.0 C {mx-2.4:.2f},8.0 {mx-5.2:.2f},12.2 {mx-5.2:.2f},14.2 A 2.8 2.8 0 0 0 {mx+0.4:.2f},14.2 C {mx+0.4:.2f},12.2 {mx-2.4:.2f},8.0 {mx-2.4:.2f},8.0 Z" fill="#38BDF8" stroke="#0284C7" stroke-width="0.45"/>')
            parts.append(f'    <path d="M {mx+3.0:.2f},10.2 C {mx+3.0:.2f},10.2 {mx+1.0:.2f},13.2 {mx+1.0:.2f},14.8 A 2.0 2.0 0 0 0 {mx+5.0:.2f},14.8 C {mx+5.0:.2f},13.2 {mx+3.0:.2f},10.2 {mx+3.0:.2f},10.2 Z" fill="#7DD3FC" stroke="#0284C7" stroke-width="0.4"/>')
            parts.append(f'    <circle cx="{mx+2.4:.2f}" cy="8.4" r="1.2" fill="#22C55E" opacity="0.65"/>')

        parts.append(f'    <text x="{mx:.2f}" y="26.2" text-anchor="middle" fill="{acc}" font-family="Titillium Web" font-weight="bold" font-size="2.85">{t1}</text>')
        parts.append(f'    <text x="{mx:.2f}" y="31.5" text-anchor="middle" fill="#1E293B" font-family="Titillium Web" font-weight="bold" font-size="2.35">{l1}</text>')
        parts.append(f'    <text x="{mx:.2f}" y="35.2" text-anchor="middle" fill="#1E293B" font-family="Titillium Web" font-weight="bold" font-size="2.35">{l2}</text>')

    parts.append("  </g>")
    parts.append("</svg>\n")
    return "\n".join(parts)


# ==============================================================================
# 2. ATTINY85 X-RAY CUTAWAY SVG (Page 3, 128 x 66 mm)
# ==============================================================================
def build_attiny85_inside_svg() -> str:
    w, h = 128.0, 62.5
    # Center chip body: x=33..95 (62 mm wide), y=10..56 (46 mm tall)
    cx1, cy1, cw, ch = 33.0, 10.0, 62.0, 46.0
    left_pins = [
        (1, "Pin 1 · Taste FIRE", "#DC2626"),
        (2, "Pin 2 · Display-Daten", "#2563EB"),
        (3, "Pin 3 · Display-Takt", "#2563EB"),
        (4, "Pin 4 · Minus (−)", "#475569"),
    ]
    right_pins = [
        (8, "Plus (+3V) · Pin 8", "#16A34A"),
        (7, "Taste RIGHT · Pin 7", "#D97706"),
        (6, "Ton (Buzzer) · Pin 6", "#7C3AED"),
        (5, "Taste LEFT · Pin 5", "#D97706"),
    ]
    pin_ys = [17.0, 27.5, 38.0, 48.5]

    parts = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}mm" height="{h}mm" viewBox="0 0 {w} {h}">',
        '  <title>Tiny Arc Buddy - Blick in den ATtiny85 (Gehirn &amp; Gedächtnis)</title>',
        '  <defs>',
        '    <linearGradient id="chipBody" x1="0" y1="0" x2="1" y2="1">',
        '      <stop offset="0%" stop-color="#1E293B"/>',
        '      <stop offset="100%" stop-color="#0F172A"/>',
        '    </linearGradient>',
        '    <linearGradient id="legMetal" x1="0" y1="0" x2="0" y2="1">',
        '      <stop offset="0%" stop-color="#F1F5F9"/>',
        '      <stop offset="55%" stop-color="#CBD5E1"/>',
        '      <stop offset="100%" stop-color="#64748B"/>',
        '    </linearGradient>',
        '  </defs>',
        '  <g id="Background">',
        f'    <rect x="0.5" y="0.5" width="{w-1:.1f}" height="{h-1:.1f}" rx="3.0" fill="#F8FAFC" stroke="#CBD5E1" stroke-width="0.55"/>',
        '    <text x="64.0" y="6.2" text-anchor="middle" fill="#542282" font-family="Titillium Web" font-weight="bold" font-size="3.45">IM INNEREN DES ATTINY85: GEHIRN, SPEICHER &amp; ANSCHLÜSSE</text>',
        '  </g>',
        '  <g id="Chip-Pins">',
    ]

    for py, (_, lbl, col) in zip(pin_ys, left_pins):
        parts.append(f'    <rect x="27.2" y="{py-1.8:.2f}" width="6.2" height="3.6" rx="0.5" fill="url(#legMetal)" stroke="#475569" stroke-width="0.32"/>')
        parts.append(f'    <rect x="2.2" y="{py-2.6:.2f}" width="23.5" height="5.2" rx="1.4" fill="{col}"/>')
        parts.append(f'    <text x="14.0" y="{py + 0.78:.2f}" text-anchor="middle" fill="#FFFFFF" font-family="Titillium Web" font-weight="bold" font-size="2.25">{escape(lbl)}</text>')

    for py, (_, lbl, col) in zip(pin_ys, right_pins):
        parts.append(f'    <rect x="94.6" y="{py-1.8:.2f}" width="6.2" height="3.6" rx="0.5" fill="url(#legMetal)" stroke="#475569" stroke-width="0.32"/>')
        parts.append(f'    <rect x="102.3" y="{py-2.6:.2f}" width="23.5" height="5.2" rx="1.4" fill="{col}"/>')
        parts.append(f'    <text x="114.0" y="{py + 0.78:.2f}" text-anchor="middle" fill="#FFFFFF" font-family="Titillium Web" font-weight="bold" font-size="2.25">{escape(lbl)}</text>')

    parts.append('  </g>')
    parts.append('  <g id="Chip-Body">')
    parts.append(f'    <rect x="{cx1+0.6:.1f}" y="{cy1+0.8:.1f}" width="{cw:.1f}" height="{ch:.1f}" rx="2.4" fill="#0F172A" opacity="0.18"/>')
    parts.append(f'    <rect x="{cx1:.1f}" y="{cy1:.1f}" width="{cw:.1f}" height="{ch:.1f}" rx="2.4" fill="url(#chipBody)" stroke="#334155" stroke-width="0.6"/>')
    # Top semicircular notch (Kerbe) + Pin 1 dot
    parts.append('    <path d="M 59.5,10.0 A 4.5 4.5 0 0 0 68.5,10.0 Z" fill="#FF6B00" stroke="#F8FAFC" stroke-width="0.4"/>')
    parts.append('    <circle cx="38.2" cy="14.6" r="1.4" fill="#E2E8F0"/>')
    parts.append('    <text x="41.0" y="15.5" fill="#94A3B8" font-family="Consolas" font-weight="bold" font-size="2.1">ATTINY85</text>')
    parts.append('  </g>')

    # Internal functional blocks (CPU, Flash, SRAM, EEPROM) with internal gold bus lines
    parts.append('  <g id="Chip-Internals">')
    # Subtle golden bus traces connecting blocks
    parts.append('    <line x1="62.5" y1="27.5" x2="66.0" y2="27.5" stroke="#FFC400" stroke-width="0.9"/>')
    parts.append('    <line x1="50.0" y1="36.0" x2="50.0" y2="39.5" stroke="#FFC400" stroke-width="0.9"/>')
    parts.append('    <line x1="78.5" y1="36.0" x2="78.5" y2="39.5" stroke="#FFC400" stroke-width="0.9"/>')

    # 1. CPU - Rechenwerk (top-left inside chip)
    parts.append('    <rect x="36.0" y="18.2" width="26.5" height="17.8" rx="1.8" fill="#542282" stroke="#C084FC" stroke-width="0.55"/>')
    parts.append('    <text x="49.25" y="22.0" text-anchor="middle" fill="#FFC400" font-family="Titillium Web" font-weight="bold" font-size="2.45">RECHENWERK (CPU)</text>')
    parts.append('    <text x="49.25" y="26.2" text-anchor="middle" fill="#FFFFFF" font-family="Titillium Web" font-weight="bold" font-size="3.3">8 MHz</text>')
    parts.append('    <text x="49.25" y="30.2" text-anchor="middle" fill="#E9D5FF" font-family="Titillium Web" font-size="1.95">Führt deinen C-Code</text>')
    parts.append('    <text x="49.25" y="33.0" text-anchor="middle" fill="#E9D5FF" font-family="Titillium Web" font-size="1.95">Schritt für Schritt aus</text>')

    # 2. FLASH - Programmspeicher (top-right inside chip)
    parts.append('    <rect x="65.5" y="18.2" width="26.5" height="17.8" rx="1.8" fill="#1D4ED8" stroke="#93C5FD" stroke-width="0.55"/>')
    parts.append('    <text x="78.75" y="22.0" text-anchor="middle" fill="#FDE047" font-family="Titillium Web" font-weight="bold" font-size="2.35">PROGRAMMSPEICHER</text>')
    parts.append('    <text x="78.75" y="26.2" text-anchor="middle" fill="#FFFFFF" font-family="Titillium Web" font-weight="bold" font-size="3.2">8 KB Flash</text>')
    parts.append('    <text x="78.75" y="30.2" text-anchor="middle" fill="#DBEAFE" font-family="Titillium Web" font-size="1.95">Hält dein Spiel gespeichert</text>')
    parts.append('    <text x="78.75" y="33.0" text-anchor="middle" fill="#DBEAFE" font-family="Titillium Web" font-size="1.95">– auch ohne Batterie!</text>')

    # 3. RAM - Arbeitsspeicher (bottom-left inside chip)
    parts.append('    <rect x="36.0" y="39.2" width="26.5" height="13.8" rx="1.8" fill="#0F766E" stroke="#5EEAD4" stroke-width="0.55"/>')
    parts.append('    <text x="49.25" y="42.8" text-anchor="middle" fill="#FEF08A" font-family="Titillium Web" font-weight="bold" font-size="2.2">ARBEITSSPEICHER (RAM)</text>')
    parts.append('    <text x="49.25" y="46.6" text-anchor="middle" fill="#FFFFFF" font-family="Titillium Web" font-weight="bold" font-size="2.85">512 Byte</text>')
    parts.append('    <text x="49.25" y="50.4" text-anchor="middle" fill="#CCFBF1" font-family="Titillium Web" font-size="1.88">Merkt sich Spielstand im Lauf</text>')

    # 4. Highscore-Speicher (bottom-right inside chip)
    parts.append('    <rect x="65.5" y="39.2" width="26.5" height="13.8" rx="1.8" fill="#B45309" stroke="#FCD34D" stroke-width="0.55"/>')
    parts.append('    <text x="78.75" y="42.8" text-anchor="middle" fill="#FEF08A" font-family="Titillium Web" font-weight="bold" font-size="2.25">HIGHSCORE-SPEICHER</text>')
    parts.append('    <text x="78.75" y="46.6" text-anchor="middle" fill="#FFFFFF" font-family="Titillium Web" font-weight="bold" font-size="2.85">512 Byte</text>')
    parts.append('    <text x="78.75" y="50.4" text-anchor="middle" fill="#FEF3C7" font-family="Titillium Web" font-size="1.88">Behält deinen Rekord!</text>')

    parts.append('  </g>')
    parts.append('  <g id="Reassurance-Note">')
    parts.append('    <text x="64.0" y="60.1" text-anchor="middle" fill="#475569" font-family="Titillium Web" font-style="italic" font-size="2.1">Alle 8 Beinchen verbinden den Chip mit Tasten, Display, Ton und Batterie – auswendig lernen musst du das nicht!</text>')
    parts.append('  </g>')
    parts.append("</svg>\n")
    return "\n".join(parts)


# ==============================================================================
# 3. ANATOMY BOARD SVG (Page 3, annotated PCB overview with 6 outside callouts)
# ==============================================================================
def build_anatomy_board_svg() -> str:
    board = pcb_exp.EagleBoard(pcb_exp.BRD_PATH)
    board.mx, board.my = 37.0, 8.0  # Total width ~127.6 mm, height ~65.5 mm
    top_all = ["R1", "R2", "R3", "R4", "R5", "LEFT", "RIGHT", "JUMP", "IC1", "S1", "U$1", "LED1", "S4", "SP1"]

    parts = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{board.svg_w:.2f}mm" height="{board.svg_h:.2f}mm" viewBox="0 0 {board.svg_w:.2f} {board.svg_h:.2f}">',
        '  <title>Tiny Arc Buddy - Anatomie der Platine</title>',
        board.render_pcb_layer(False),
        board.render_copper_layer(False),
        board.render_silkscreen_layer(False),
        board.render_pads_layer(False),
        '  <g id="Components-Installed">',
    ]
    for ename in top_all:
        parts.append(board.render_component(ename, opacity=1.0, bottom=False, with_chip=(ename == "IC1")))
    parts.append('  </g>')

    # Use clean 6 non-overlapping callouts (3 left, 3 right), dynamically derived from Eagle .brd
    el = board.elements
    callouts = [
        (el["LED1"]["x"],        el["LED1"]["y"],        "left",  "Power-LED",          "#16A34A", 10.0),
        (el["IC1"]["x"],         el["IC1"]["y"],         "left",  "Gehirn: ATtiny85",   "#542282", 29.5),
        (el["LEFT"]["x"],        el["LEFT"]["y"],        "left",  "3x Taster (Eingabe)","#D97706", 51.0),
        (el["S4"]["x"],          el["S4"]["y"] + 1.2,    "right", "Ein/Aus-Schalter",   "#0F766E", 10.0),
        (el["SP1"]["x"],         el["SP1"]["y"],         "right", "Stimme: Buzzer",     "#7C3AED", 25.0),
        (el["U$1"]["x"] + 7.6,   el["U$1"]["y"] - 17.0,  "right", "Gesicht: OLED",      "#1D4ED8", 44.0),
    ]

    parts.append('  <g id="Anatomy-Callouts">')
    bl, br = board.mx, board.mx + board.bw
    for tx_e, ty_e, side, lbl, col, badge_y in callouts:
        tx, ty = board.to_svg(tx_e, ty_e, False)
        bh = 5.2
        bw = 31.0
        if side == "left":
            bx = 2.0
            ax, ay = bx + bw, badge_y + bh / 2.0
            mid_x = bl - 2.2
            pts = f"{tx:.2f},{ty:.2f} {mid_x:.2f},{ty:.2f} {mid_x:.2f},{ay:.2f} {ax:.2f},{ay:.2f}"
        else:
            bx = board.svg_w - bw - 2.0
            ax, ay = bx, badge_y + bh / 2.0
            mid_x = br + 2.2
            pts = f"{tx:.2f},{ty:.2f} {mid_x:.2f},{ty:.2f} {mid_x:.2f},{ay:.2f} {ax:.2f},{ay:.2f}"

        parts.append(f'    <polyline points="{pts}" fill="none" stroke="#FFFFFF" stroke-width="1.2" stroke-linecap="round" stroke-linejoin="round"/>')
        parts.append(f'    <polyline points="{pts}" fill="none" stroke="{col}" stroke-width="0.55" stroke-linecap="round" stroke-linejoin="round"/>')
        parts.append(f'    <circle cx="{tx:.2f}" cy="{ty:.2f}" r="1.15" fill="{col}" stroke="#FFFFFF" stroke-width="0.45"/>')
        parts.append(f'    <rect x="{bx:.2f}" y="{badge_y:.2f}" width="{bw:.2f}" height="{bh:.2f}" rx="2.0" fill="{col}"/>')
        parts.append(f'    <text x="{bx+bw/2:.2f}" y="{badge_y+bh/2+0.86:.2f}" text-anchor="middle" fill="#FFFFFF" font-family="Titillium Web" font-weight="bold" font-size="2.45">{escape(lbl)}</text>')

    parts.append('  </g>')
    parts.append("</svg>\n")
    return "\n".join(parts)


# ==============================================================================
# 4. RESISTOR 5-BAND COLOR TABLE SVG (Page 4, 128 x 38 mm)
# ==============================================================================
def build_resistor_color_table_svg() -> str:
    w, h = 128.0, 38.0
    rows = [
        ("680 Ω",  "1×", ["#1D4ED8", "#CBD5E1", "#09090B", "#09090B", "#9A3412"], "Blau · Grau · Schwarz · Schwarz · Braun", "6 – 8 – 0 × 1 Ω"),
        ("10 kΩ",  "3×", ["#9A3412", "#09090B", "#09090B", "#EF4444", "#9A3412"], "Braun · Schwarz · Schwarz · Rot · Braun", "1 – 0 – 0 × 100 Ω"),
        ("68 kΩ",  "1×", ["#1D4ED8", "#CBD5E1", "#09090B", "#EF4444", "#9A3412"], "Blau · Grau · Schwarz · Rot · Braun", "6 – 8 – 0 × 100 Ω"),
    ]
    parts = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}mm" height="{h}mm" viewBox="0 0 {w} {h}">',
        '  <title>Tiny Arc Buddy - 5-Band Farbcode-Spickzettel</title>',
        '  <g id="Table-Frame">',
        f'    <rect x="0.5" y="0.5" width="{w-1:.1f}" height="{h-1:.1f}" rx="2.5" fill="#FFFFFF" stroke="#CBD5E1" stroke-width="0.55"/>',
        f'    <rect x="0.5" y="0.5" width="{w-1:.1f}" height="7.2" rx="2.2" fill="#542282"/>',
        '    <text x="64.0" y="5.1" text-anchor="middle" fill="#FFFFFF" font-family="Titillium Web" font-weight="bold" font-size="2.8">WIDERSTANDS-FARBCODE SPICKZETTEL (1% METALLFILM)</text>',
        '  </g>',
        '  <g id="Resistor-Rows">',
    ]
    for idx, (val, qty, bands, col_txt, math_txt) in enumerate(rows):
        ry = 11.8 + idx * 8.6
        if idx % 2 == 1:
            parts.append(f'    <rect x="1.5" y="{ry-3.5:.2f}" width="{w-3:.1f}" height="8.2" rx="1.0" fill="#F8FAFC"/>')
        # Value & Qty
        parts.append(f'    <text x="4.5" y="{ry-0.4:.2f}" fill="#542282" font-family="Titillium Web" font-weight="bold" font-size="3.1">{escape(val)}</text>')
        parts.append(f'    <text x="4.5" y="{ry+2.6:.2f}" fill="#64748B" font-family="Titillium Web" font-weight="bold" font-size="2.0">{escape(qty)}</text>')
        # Mini crisp resistor graphic
        rx = 24.5
        parts.append(f'    <line x1="{rx-3.5:.2f}" y1="{ry+0.4:.2f}" x2="{rx+22.5:.2f}" y2="{ry+0.4:.2f}" stroke="#94A3B8" stroke-width="1.0" stroke-linecap="round"/>')
        parts.append(f'    <rect x="{rx:.2f}" y="{ry-2.4:.2f}" width="19.0" height="5.6" rx="2.0" fill="#7DD3FC" stroke="#0369A1" stroke-width="0.45"/>')
        for bx, col in zip([2.2, 5.2, 8.2, 11.2, 15.3], bands):
            st = ' stroke="#475569" stroke-width="0.22"' if col == "#CBD5E1" else ""
            parts.append(f'    <rect x="{rx+bx:.2f}" y="{ry-2.25:.2f}" width="1.9" height="5.3" fill="{col}"{st}/>')
        # Color names & math
        parts.append(f'    <text x="51.0" y="{ry-0.2:.2f}" fill="#1E293B" font-family="Titillium Web" font-weight="bold" font-size="2.35">{escape(col_txt)}</text>')
        parts.append(f'    <text x="51.0" y="{ry+2.7:.2f}" fill="#64748B" font-family="Titillium Web" font-size="2.05">{escape(math_txt)} (±1%)</text>')

    parts.append('  </g>')
    parts.append("</svg>\n")
    return "\n".join(parts)


# ==============================================================================
# 5. APP PREVIEWS SVG (Page 13, 128 x 78 mm - 6 OLED pixel-art mockups)
# ==============================================================================
def build_app_previews_svg() -> str:
    w, h = 128.0, 78.0
    apps = [
        ("BrickBreaker",  "10 Level · Power-Ups",   "brick"),
        ("SpaceInvaders", "Aliens · Bunker · UFO",  "invaders"),
        ("Tetris",        "Klassiker · Ghost-Mode", "tetris"),
        ("Snake",         "3-Tasten Arcade-Snake",  "snake"),
        ("MINTTool",      "14 Mathe/Physik-Rechner","mint"),
        ("PeriodicTable", "Alle 118 Elemente!",     "ptable"),
    ]
    # Symmetric card grid inside 128 x 78 mm viewBox:
    # 0.5 + 3*40.2 + 2*3.2 = 127.5 (+0.25 stroke = 127.75 < 128.0 -> never clips right border!)
    cw, ch = 40.2, 36.5
    gx, gy = 3.2, 3.5
    parts = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}mm" height="{h}mm" viewBox="0 0 {w} {h}">',
        '  <title>Tiny Arc Buddy - App-Katalog OLED Vorschau</title>',
        '  <g id="App-Cards">',
    ]
    for idx, (name, sub, kind) in enumerate(apps):
        col_i = idx % 3
        row_i = idx // 3
        cx = 0.5 + col_i * (cw + gx)
        cy = 0.75 + row_i * (ch + gy)
        # Card frame
        parts.append(f'    <rect x="{cx:.2f}" y="{cy:.2f}" width="{cw:.2f}" height="{ch:.2f}" rx="2.4" fill="#FFFFFF" stroke="#CBD5E1" stroke-width="0.5"/>')
        # Mini OLED bezel
        ox, oy, ow, oh = cx + 2.8, cy + 2.5, cw - 5.6, 20.5
        parts.append(f'    <rect x="{ox:.2f}" y="{oy:.2f}" width="{ow:.2f}" height="{oh:.2f}" rx="1.4" fill="#0B0F19" stroke="#334155" stroke-width="0.5"/>')

        # Crisp pixel-art OLED preview per app (cyan #38BDF8 on deep black)
        if kind == "brick":
            for r in range(3):
                for c in range(6):
                    if not (r == 2 and c in (2, 3)):
                        parts.append(f'    <rect x="{ox+2.5+c*5.0:.2f}" y="{oy+3.0+r*2.4:.2f}" width="4.2" height="1.7" fill="none" stroke="#38BDF8" stroke-width="0.45"/>')
            parts.append(f'    <rect x="{ox+12.0:.2f}" y="{oy+17.2:.2f}" width="9.5" height="1.5" rx="0.4" fill="#38BDF8"/>')
            parts.append(f'    <rect x="{ox+16.5:.2f}" y="{oy+12.8:.2f}" width="1.6" height="1.6" fill="#FFFFFF"/>')
        elif kind == "invaders":
            for r in range(2):
                for c in range(5):
                    ax, ay = ox + 4.0 + c * 5.6, oy + 3.2 + r * 3.8
                    parts.append(f'    <rect x="{ax:.2f}" y="{ay:.2f}" width="3.2" height="2.0" rx="0.3" fill="#38BDF8"/>')
                    parts.append(f'    <rect x="{ax+0.6:.2f}" y="{ay+0.5:.2f}" width="0.6" height="0.6" fill="#0B0F19"/>')
                    parts.append(f'    <rect x="{ax+2.0:.2f}" y="{ay+0.5:.2f}" width="0.6" height="0.6" fill="#0B0F19"/>')
            for b in range(3):
                parts.append(f'    <rect x="{ox+4.8+b*10.5:.2f}" y="{oy+13.4:.2f}" width="4.2" height="1.8" rx="0.4" fill="#38BDF8"/>')
            parts.append(f'    <path d="M {ox+15.2:.2f},{oy+18.5:.2f} L {ox+17.5:.2f},{oy+16.2:.2f} L {ox+19.8:.2f},{oy+18.5:.2f} Z" fill="#FFFFFF"/>')
            parts.append(f'    <line x1="{ox+17.5:.2f}" y1="{oy+11.2:.2f}" x2="{ox+17.5:.2f}" y2="{oy+14.8:.2f}" stroke="#FFFFFF" stroke-width="0.55"/>')
        elif kind == "tetris":
            # Playfield walls
            parts.append(f'    <line x1="{ox+11.0:.2f}" y1="{oy+1.2:.2f}" x2="{ox+11.0:.2f}" y2="{oy+19.3:.2f}" stroke="#38BDF8" stroke-width="0.7"/>')
            parts.append(f'    <line x1="{ox+24.0:.2f}" y1="{oy+1.2:.2f}" x2="{ox+24.0:.2f}" y2="{oy+19.3:.2f}" stroke="#38BDF8" stroke-width="0.7"/>')
            # Stacked blocks & falling T-piece
            for bx, by in [(12,17),(14.2,17),(16.4,17),(20.8,17),(12,14.8),(20.8,14.8),(15.5,6.0),(17.7,6.0),(19.9,6.0),(17.7,8.2)]:
                parts.append(f'    <rect x="{ox+bx:.2f}" y="{oy+by:.2f}" width="1.9" height="1.9" fill="#38BDF8"/>')
            parts.append(f'    <text x="{ox+2.0:.2f}" y="{oy+6.0:.2f}" fill="#38BDF8" font-family="Consolas" font-weight="bold" font-size="2.1">SCR</text>')
            parts.append(f'    <text x="{ox+25.5:.2f}" y="{oy+6.0:.2f}" fill="#38BDF8" font-family="Consolas" font-weight="bold" font-size="2.1">NXT</text>')
        elif kind == "snake":
            parts.append(f'    <text x="{ox+2.0:.2f}" y="{oy+3.8:.2f}" fill="#38BDF8" font-family="Consolas" font-weight="bold" font-size="2.1">SCORE:40</text>')
            pts = f"{ox+6.5:.2f},{oy+14.5:.2f} {ox+16.0:.2f},{oy+14.5:.2f} {ox+16.0:.2f},{oy+9.0:.2f} {ox+24.0:.2f},{oy+9.0:.2f}"
            parts.append(f'    <polyline points="{pts}" fill="none" stroke="#38BDF8" stroke-width="2.1" stroke-linecap="square" stroke-linejoin="miter"/>')
            parts.append(f'    <circle cx="{ox+29.5:.2f}" cy="{oy+13.5:.2f}" r="1.2" fill="#FFFFFF"/>')
        elif kind == "mint":
            parts.append(f'    <text x="{ox+ow/2:.2f}" y="{oy+4.8:.2f}" text-anchor="middle" fill="#38BDF8" font-family="Consolas" font-weight="bold" font-size="2.2">--- RESULT ---</text>')
            parts.append(f'    <text x="{ox+3.2:.2f}" y="{oy+11.2:.2f}" fill="#FFFFFF" font-family="Consolas" font-weight="bold" font-size="2.7">VOL V= 314.00</text>')
            parts.append(f'    <text x="{ox+3.2:.2f}" y="{oy+16.5:.2f}" fill="#38BDF8" font-family="Consolas" font-size="2.2">UNIT: CM^3</text>')
        else:  # ptable
            parts.append(f'    <rect x="{ox+10.5:.2f}" y="{oy+2.2:.2f}" width="13.8" height="14.5" fill="none" stroke="#38BDF8" stroke-width="0.55"/>')
            parts.append(f'    <text x="{ox+12.0:.2f}" y="{oy+5.4:.2f}" fill="#38BDF8" font-family="Consolas" font-weight="bold" font-size="2.3">79</text>')
            parts.append(f'    <text x="{ox+17.4:.2f}" y="{oy+12.8:.2f}" text-anchor="middle" fill="#FFFFFF" font-family="Consolas" font-weight="bold" font-size="6.4">Au</text>')
            parts.append(f'    <text x="{ox+17.4:.2f}" y="{oy+19.3:.2f}" text-anchor="middle" fill="#38BDF8" font-family="Consolas" font-weight="bold" font-size="2.2">GOLD</text>')

        # App title & subtitle
        parts.append(f'    <text x="{cx+cw/2:.2f}" y="{cy+28.2:.2f}" text-anchor="middle" fill="#542282" font-family="Titillium Web" font-weight="bold" font-size="3.1">{escape(name)}</text>')
        parts.append(f'    <text x="{cx+cw/2:.2f}" y="{cy+32.8:.2f}" text-anchor="middle" fill="#475569" font-family="Titillium Web" font-size="2.15">{escape(sub)}</text>')

    parts.append('  </g>')
    parts.append("</svg>\n")
    return "\n".join(parts)


# ==============================================================================
# 6. FLASH PREP DIAGRAM SVG (Page 14, S4=OFF, S1=OFF, JP1 ICSP contact!)
# ==============================================================================
def build_flash_prep_diagram_svg() -> str:
    board = pcb_exp.EagleBoard(pcb_exp.BRD_PATH)
    board.mx, board.my = 38.0, 9.0
    top_all = ["R1", "R2", "R3", "R4", "R5", "LEFT", "RIGHT", "JUMP", "IC1", "S1", "U$1", "LED1", "S4", "SP1"]

    parts = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{board.svg_w:.2f}mm" height="{board.svg_h:.2f}mm" viewBox="0 0 {board.svg_w:.2f} {board.svg_h:.2f}">',
        '  <title>Tiny Arc Buddy - Vor dem Programmieren pruefen</title>',
        board.render_pcb_layer(False),
        board.render_copper_layer(False),
        board.render_silkscreen_layer(False),
        board.render_pads_layer(False),
        '  <g id="Components-Installed">',
    ]
    for ename in top_all:
        op = 1.0 if ename in ("S1", "S4") else 0.55
        parts.append(board.render_component(ename, opacity=op, bottom=False, with_chip=(ename == "IC1")))
    parts.append('  </g>')

    # 3 crisp highlight boxes on S4 (Power OFF), S1 (Sound OFF), JP1 (ICSP pads) - dynamic from Eagle .brd!
    parts.append('  <g id="Flash-Prep-Highlights">')
    el = board.elements
    jp_ex, jp_ey = board.pad_center("JP1")
    s1_ex, s1_ey = el["S1"]["x"], el["S1"]["y"]
    s4_ex, s4_ey = el["S4"]["x"], el["S4"]["y"]

    # JP1 ICSP highlight
    jx, jy = board.to_svg(jp_ex, jp_ey, False)
    parts.append(f'    <rect x="{jx-3.6:.2f}" y="{jy-4.9:.2f}" width="7.2" height="9.8" rx="1.4" fill="#FFC400" opacity="0.22"/>')
    parts.append(f'    <rect x="{jx-3.6:.2f}" y="{jy-4.9:.2f}" width="7.2" height="9.8" rx="1.4" fill="none" stroke="#FFC400" stroke-width="0.75"/>')
    # S1 highlight
    s1x, s1y = board.to_svg(s1_ex, s1_ey, False)
    parts.append(f'    <rect x="{s1x-5.9:.2f}" y="{s1y-3.0:.2f}" width="11.8" height="6.0" rx="1.4" fill="#EF4444" opacity="0.18"/>')
    parts.append(f'    <rect x="{s1x-5.9:.2f}" y="{s1y-3.0:.2f}" width="11.8" height="6.0" rx="1.4" fill="none" stroke="#EF4444" stroke-width="0.75"/>')
    # S4 highlight
    s4x, s4y = board.to_svg(s4_ex, s4_ey, False)
    parts.append(f'    <rect x="{s4x-6.8:.2f}" y="{s4y-6.2:.2f}" width="13.6" height="9.4" rx="1.5" fill="#EF4444" opacity="0.18"/>')
    parts.append(f'    <rect x="{s4x-6.8:.2f}" y="{s4y-6.2:.2f}" width="13.6" height="9.4" rx="1.5" fill="none" stroke="#EF4444" stroke-width="0.75"/>')

    # 3 Outside numbered callout pills
    bl, br = board.mx, board.mx + board.bw
    items = [
        (s4_ex, s4_ey + 1.0, "right", "1. Power auf OFF!",      "#DC2626", 11.5),
        (s1_ex, s1_ey,       "left",  "2. Sound auf OFF!",      "#DC2626", 40.5),
        (jp_ex, jp_ey,       "left",  "3. USBasp hier anlegen", "#2563EB", 20.0),
    ]
    for tx_e, ty_e, side, lbl, col, by in items:
        tx, ty = board.to_svg(tx_e, ty_e, False)
        bw, bh = 33.0, 5.4
        if side == "left":
            bx = 2.0
            ax, ay = bx + bw, by + bh / 2.0
            mx = bl - 2.2
            pts = f"{tx:.2f},{ty:.2f} {mx:.2f},{ty:.2f} {mx:.2f},{ay:.2f} {ax:.2f},{ay:.2f}"
        else:
            bx = board.svg_w - bw - 2.0
            ax, ay = bx, by + bh / 2.0
            mx = br + 2.2
            pts = f"{tx:.2f},{ty:.2f} {mx:.2f},{ty:.2f} {mx:.2f},{ay:.2f} {ax:.2f},{ay:.2f}"
        parts.append(f'    <polyline points="{pts}" fill="none" stroke="#FFFFFF" stroke-width="1.2" stroke-linecap="round" stroke-linejoin="round"/>')
        parts.append(f'    <polyline points="{pts}" fill="none" stroke="{col}" stroke-width="0.55" stroke-linecap="round" stroke-linejoin="round"/>')
        parts.append(f'    <circle cx="{tx:.2f}" cy="{ty:.2f}" r="1.15" fill="{col}" stroke="#FFFFFF" stroke-width="0.45"/>')
        parts.append(f'    <rect x="{bx:.2f}" y="{by:.2f}" width="{bw:.2f}" height="{bh:.2f}" rx="2.1" fill="{col}"/>')
        parts.append(f'    <text x="{bx+bw/2:.2f}" y="{by+bh/2+0.82:.2f}" text-anchor="middle" fill="#FFFFFF" font-family="Titillium Web" font-weight="bold" font-size="2.35">{escape(lbl)}</text>')

    parts.append('  </g>')
    parts.append("</svg>\n")
    return "\n".join(parts)


# ==============================================================================
# 7. REAL SCANNABLE VECTOR QR CODE SVG (Page 16, 36 x 42 mm)
# ==============================================================================
def build_github_qr_svg(url: str = "https://github.com/andkuc/TinyArcBuddy") -> str:
    grid = make_qr_v3m(url)
    N = len(grid)
    quiet = 3
    mod = 1.0  # 1 mm per module -> (29 + 6) = 35 mm square
    size = (N + 2 * quiet) * mod
    h = size + 6.0

    rects = []
    for r in range(N):
        for c in range(N):
            if grid[r][c]:
                x = (c + quiet) * mod
                y = (r + quiet) * mod
                rects.append(f'    <rect x="{x:.2f}" y="{y:.2f}" width="{mod:.2f}" height="{mod:.2f}"/>')

    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{size:.1f}mm" height="{h:.1f}mm" viewBox="0 0 {size:.1f} {h:.1f}">\n'
        f'  <title>QR-Code: {escape(url)}</title>\n'
        '  <g id="QR-Background">\n'
        f'    <rect x="0.3" y="0.3" width="{size-0.6:.1f}" height="{h-0.6:.1f}" rx="2.0" fill="#FFFFFF" stroke="#CBD5E1" stroke-width="0.5"/>\n'
        '  </g>\n'
        '  <g id="QR-Modules" fill="#1E0B30">\n'
        + "\n".join(rects) + "\n"
        '  </g>\n'
        '  <g id="QR-Caption">\n'
        f'    <text x="{size/2:.1f}" y="{size+2.5:.1f}" text-anchor="middle" fill="#542282" font-family="Titillium Web" font-weight="bold" font-size="2.3">github.com/andkuc/TinyArcBuddy</text>\n'
        '  </g>\n'
        '</svg>\n'
    )


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    outputs = [
        ("safety_rules.svg",         "4 Goldene Sicherheitsregeln (S. 2)",                build_safety_rules_svg()),
        ("attiny85_inside.svg",      "Röntgenblick ATtiny85: Gehirn & Gedächtnis (S. 3)", build_attiny85_inside_svg()),
        ("anatomy_board.svg",        "Anatomie der Platine (S. 3)",                       build_anatomy_board_svg()),
        ("resistor_color_table.svg", "5-Band Farbcode-Spickzettel (S. 4)",                build_resistor_color_table_svg()),
        ("app_previews.svg",         "App-Katalog: 6 OLED-Vorschauen (S. 13)",            build_app_previews_svg()),
        ("flash_prep_diagram.svg",   "Schalter-Check vorm Programmieren (S. 14)",         build_flash_prep_diagram_svg()),
        ("github_qr.svg",            "Scannbarer GitHub QR-Code (S. 16)",                 build_github_qr_svg()),
    ]
    for fname, _, content in outputs:
        path = OUT_DIR / fname
        path.write_text(content, encoding="utf-8")
        ET.parse(path)  # Strict XML validation!

    preview_path = OUT_DIR / "preview.html"
    if preview_path.exists():
        html = preview_path.read_text(encoding="utf-8")
        if "attiny85_inside.svg" not in html:
            cards = "\n".join(
                f'    <div class="card"><img src="{f}" alt="{escape(t)}" style="height:210px;"/><p>{escape(t)}</p></div>'
                for f, t, _ in outputs
            )
            section = f'''
  <h2>Zusatz-Infografiken für das 16-Seiten-A5-Booklet</h2>
  <div class="grid" style="grid-template-columns: repeat(auto-fill, minmax(320px, 1fr));">
{cards}
  </div>
</body>'''
            html = html.replace("</body>", section)
            preview_path.write_text(html, encoding="utf-8")

    print(f"Generated & validated {len(outputs)} booklet extra SVGs -> {OUT_DIR}")


if __name__ == "__main__":
    main()
