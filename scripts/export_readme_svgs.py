#!/usr/bin/env python3
"""
Tiny Arc Buddy - GitHub README Vector SVG Generator (Rev. 1.1)
Generates crisp, browser-safe (GitHub-friendly) SVGs in images/:
  1. images/TinyArcBuddy_Rev11.svg   (Hero assembled purple PCB with retro OLED splash & silver pads)
  2. images/Board_Rev11.svg          (Rev. 1.1 Front & Back bare PCB layout directly from Eagle .brd)
  3. images/Schematic_Rev11.svg      (Clean Rev. 1.1 circuit schematic matching hardware/TinyArcBuddy.sch)
"""

import pathlib
import sys
import xml.etree.ElementTree as ET

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent
IMG_DIR = REPO_ROOT / "images"

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import export_booklet_svgs as pcb_exp

SANS = "'Segoe UI', Roboto, Helvetica, Arial, sans-serif"
MONO = "Consolas, 'Liberation Mono', Menlo, monospace"


def add_web_font_fallbacks(svg_str: str) -> str:
    """Ensure SVGs rendered on GitHub in browsers fall back to clean sans/mono instead of Times."""
    svg_str = svg_str.replace('font-family="Titillium Web"', f'font-family="{SANS}"')
    svg_str = svg_str.replace('font-family="Consolas"', f'font-family="{MONO}"')
    return svg_str


def build_hero_svg(board: pcb_exp.EagleBoard) -> str:
    top_all = ["R1", "R2", "R3", "R4", "R5", "LEFT", "RIGHT", "JUMP", "IC1", "S1", "U$1", "LED1", "S4", "SP1"]
    svg = board.build_svg(
        top_all, [], bottom=False, with_chip=True,
        title="Tiny Arc Buddy Rev. 1.1 - Assembled Handheld Console",
        margin_x=3.5, margin_y=3.5, dim_installed=False,
    )
    return add_web_font_fallbacks(svg)


def build_board_layout_svg(board: pcb_exp.EagleBoard) -> str:
    """Clean side-by-side Front + Back bare PCB layout (Rev. 1.1) directly from Eagle .brd."""
    board.mx, board.my = 0.0, 0.0
    bw, bh = board.bw, board.bh  # 54.27 x 50.18 mm
    gap = 10.0
    pad_x, pad_top, pad_bot = 8.0, 14.0, 9.0
    tot_w = 2 * pad_x + 2 * bw + gap
    tot_h = pad_top + bh + pad_bot

    front_layers = "\n".join([
        board.render_pcb_layer(False),
        board.render_copper_layer(False),
        board.render_silkscreen_layer(False),
        board.render_pads_layer(False),
    ])
    back_layers = "\n".join([
        board.render_pcb_layer(True),
        board.render_copper_layer(True),
        board.render_silkscreen_layer(True),
        board.render_pads_layer(True),
    ])

    fx = pad_x
    bx = pad_x + bw + gap
    svg = f'''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="{tot_w:.1f}mm" height="{tot_h:.1f}mm" viewBox="0 0 {tot_w:.1f} {tot_h:.1f}">
  <title>Tiny Arc Buddy Rev. 1.1 - PCB Board Layout (Front &amp; Back)</title>
  <rect x="0.5" y="0.5" width="{tot_w-1:.1f}" height="{tot_h-1:.1f}" rx="4.0" fill="#F8FAFC" stroke="#CBD5E1" stroke-width="0.6"/>
  <text x="{tot_w/2:.1f}" y="6.8" text-anchor="middle" fill="#542282" font-family="{SANS}" font-weight="bold" font-size="4.0">Tiny Arc Buddy Rev. 1.1 · PCB Layout ({bw:.0f} × {bh:.0f} mm)</text>
  <text x="{fx + bw/2:.1f}" y="11.6" text-anchor="middle" fill="#334155" font-family="{SANS}" font-weight="bold" font-size="2.8">TOP / FRONT (Components, S1 DIP, JP1 ICSP)</text>
  <text x="{bx + bw/2:.1f}" y="11.6" text-anchor="middle" fill="#334155" font-family="{SANS}" font-weight="bold" font-size="2.8">BOTTOM / BACK (CR2032 Battery Holder)</text>
  <g transform="translate({fx:.2f},{pad_top:.2f})">
{front_layers}
  </g>
  <g transform="translate({bx:.2f},{pad_top:.2f})">
{back_layers}
  </g>
  <text x="{tot_w/2:.1f}" y="{tot_h - 3.0:.1f}" text-anchor="middle" fill="#64748B" font-family="{SANS}" font-size="2.3">2-Layer THT · Purple Solder Mask · Silver HASL Pads · Generated directly from hardware/TinyArcBuddy.brd</text>
</svg>
'''
    return add_web_font_fallbacks(svg)


def build_schematic_rev11_svg() -> str:
    """Publication-grade vector circuit schematic matching hardware/TinyArcBuddy.sch (Rev. 1.1) 1:1."""
    W, H = 920, 560

    def vcc_sym(x, y, lbl="VCC (3V)"):
        return (
            f'  <line x1="{x}" y1="{y}" x2="{x}" y2="{y-16}" stroke="#DC2626" stroke-width="2"/>\n'
            f'  <polyline points="{x-7},{y-12} {x},{y-20} {x+7},{y-12}" fill="none" stroke="#DC2626" stroke-width="2"/>\n'
            f'  <text x="{x}" y="{y-25}" text-anchor="middle" fill="#DC2626" font-family="{MONO}" font-weight="bold" font-size="11">{lbl}</text>'
        )

    def gnd_sym(x, y):
        return (
            f'  <line x1="{x}" y1="{y}" x2="{x}" y2="{y+14}" stroke="#334155" stroke-width="2"/>\n'
            f'  <line x1="{x-11}" y1="{y+14}" x2="{x+11}" y2="{y+14}" stroke="#334155" stroke-width="2.2"/>\n'
            f'  <line x1="{x-7}" y1="{y+19}" x2="{x+7}" y2="{y+19}" stroke="#334155" stroke-width="1.8"/>\n'
            f'  <line x1="{x-3}" y1="{y+24}" x2="{x+3}" y2="{y+24}" stroke="#334155" stroke-width="1.5"/>\n'
            f'  <text x="{x}" y="{y+36}" text-anchor="middle" fill="#475569" font-family="{MONO}" font-weight="bold" font-size="10">GND</text>'
        )

    def res_v(x, y_top, name, val, side="right"):
        # Vertical EU resistor centered at x, from y_top to y_top+40
        tx = x + 13 if side == "right" else x - 13
        anc = "start" if side == "right" else "end"
        return (
            f'  <rect x="{x-7}" y="{y_top}" width="14" height="38" rx="1.5" fill="#EFF6FF" stroke="#1D4ED8" stroke-width="1.8"/>\n'
            f'  <text x="{tx}" y="{y_top+16}" text-anchor="{anc}" fill="#1E293B" font-family="{MONO}" font-weight="bold" font-size="11">{name}</text>\n'
            f'  <text x="{tx}" y="{y_top+30}" text-anchor="{anc}" fill="#475569" font-family="{MONO}" font-size="10.5">{val}</text>'
        )

    def res_h(x_left, y, name, val):
        return (
            f'  <rect x="{x_left}" y="{y-7}" width="38" height="14" rx="1.5" fill="#EFF6FF" stroke="#1D4ED8" stroke-width="1.8"/>\n'
            f'  <text x="{x_left+19}" y="{y-12}" text-anchor="middle" fill="#1E293B" font-family="{MONO}" font-weight="bold" font-size="11">{name} · {val}</text>'
        )

    def net_tag(x, y, txt, col="#542282", anchor="middle"):
        bw = max(len(txt) * 7.2 + 12, 46)
        rx = x - bw / 2 if anchor == "middle" else (x if anchor == "start" else x - bw)
        cx = rx + bw / 2
        return (
            f'  <rect x="{rx:.1f}" y="{y-10}" width="{bw:.1f}" height="20" rx="5" fill="{col}"/>\n'
            f'  <text x="{cx:.1f}" y="{y+4}" text-anchor="middle" fill="#FFFFFF" font-family="{MONO}" font-weight="bold" font-size="10.5">{txt}</text>'
        )

    def btn_v(x, y_top, name):
        # Vertical tactile switch symbol from y_top to y_top+32
        return (
            f'  <circle cx="{x}" cy="{y_top}" r="2.8" fill="#FFFFFF" stroke="#0F172A" stroke-width="1.8"/>\n'
            f'  <circle cx="{x}" cy="{y_top+30}" r="2.8" fill="#FFFFFF" stroke="#0F172A" stroke-width="1.8"/>\n'
            f'  <line x1="{x+9}" y1="{y_top-1}" x2="{x+9}" y2="{y_top+31}" stroke="#0F172A" stroke-width="2.2"/>\n'
            f'  <line x1="{x+9}" y1="{y_top+15}" x2="{x+16}" y2="{y_top+15}" stroke="#0F172A" stroke-width="1.8"/>\n'
            f'  <line x1="{x+16}" y1="{y_top+9}" x2="{x+16}" y2="{y_top+21}" stroke="#0F172A" stroke-width="2"/>\n'
            f'  <text x="{x+22}" y="{y_top+19}" fill="#0F172A" font-family="{MONO}" font-weight="bold" font-size="11">{name}</text>'
        )

    parts = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
        '  <title>Tiny Arc Buddy Rev. 1.1 - Circuit Schematic</title>',
        # Outer white technical frame
        f'  <rect x="2" y="2" width="{W-4}" height="{H-4}" rx="12" fill="#FFFFFF" stroke="#CBD5E1" stroke-width="2"/>',
        f'  <rect x="2" y="2" width="{W-4}" height="44" rx="10" fill="#542282"/>',
        f'  <rect x="2" y="34" width="{W-4}" height="12" fill="#542282"/>',
        f'  <rect x="2" y="46" width="{W-4}" height="3" fill="#FFC400"/>',
        f'  <text x="24" y="30" fill="#FFFFFF" font-family="{SANS}" font-weight="bold" font-size="18">Tiny Arc Buddy · Rev. 1.1 Circuit Schematic</text>',
        f'  <text x="{W-24}" y="30" text-anchor="end" fill="#FDE047" font-family="{MONO}" font-weight="bold" font-size="12">ATtiny85 @ 8 MHz · 3V CR2032 · 1P DIP Audio Mute</text>',

        # Subtle functional zone boxes
        '  <!-- Zone 1: Power Supply & LED (Top-Left) -->',
        '  <rect x="18" y="64" width="268" height="202" rx="8" fill="#F8FAFC" stroke="#E2E8F0" stroke-width="1.5"/>',
        f'  <text x="30" y="84" fill="#542282" font-family="{SANS}" font-weight="bold" font-size="12">1. POWER &amp; STATUS LED</text>',

        # CR2032 Battery U$2
        '  <line x1="56" y1="144" x2="56" y2="122" stroke="#0F172A" stroke-width="2"/>',
        '  <line x1="42" y1="144" x2="70" y2="144" stroke="#0F172A" stroke-width="2.5"/>',
        '  <line x1="49" y1="152" x2="63" y2="152" stroke="#0F172A" stroke-width="4"/>',
        '  <line x1="56" y1="152" x2="56" y2="212" stroke="#0F172A" stroke-width="2"/>',
        f'  <text x="76" y="144" fill="#DC2626" font-family="{MONO}" font-weight="bold" font-size="11">+</text>',
        f'  <text x="76" y="160" fill="#1E293B" font-family="{MONO}" font-weight="bold" font-size="11">U$2</text>',
        f'  <text x="76" y="174" fill="#475569" font-family="{SANS}" font-size="10.5">CR2032 3V</text>',
        f'  <text x="76" y="187" fill="#DC2626" font-family="{SANS}" font-weight="bold" font-size="9.5">(Bottom Side)</text>',
        gnd_sym(56, 212),

        # Power Slider Switch S4
        '  <line x1="56" y1="122" x2="106" y2="122" stroke="#0F172A" stroke-width="2"/>',
        '  <circle cx="106" cy="122" r="3" fill="#FFFFFF" stroke="#0F172A" stroke-width="1.8"/>',
        '  <line x1="108" y1="120" x2="136" y2="110" stroke="#0F172A" stroke-width="2.2"/>',
        '  <circle cx="138" cy="122" r="3" fill="#FFFFFF" stroke="#0F172A" stroke-width="1.8"/>',
        f'  <text x="122" y="102" text-anchor="middle" fill="#1E293B" font-family="{MONO}" font-weight="bold" font-size="11">S4 (Power)</text>',
        '  <line x1="141" y1="122" x2="228" y2="122" stroke="#DC2626" stroke-width="2"/>',
        '  <circle cx="176" cy="122" r="3.2" fill="#DC2626"/>',
        vcc_sym(176, 122, "VCC (3V)"),

        # R1 680R + LED1 Green
        '  <line x1="228" y1="122" x2="228" y2="134" stroke="#DC2626" stroke-width="2"/>',
        res_v(228, 134, "R1", "680 Ω", "right"),
        '  <line x1="228" y1="172" x2="228" y2="188" stroke="#0F172A" stroke-width="2"/>',
        '  <polygon points="219,188 237,188 228,204" fill="#22C55E" stroke="#15803D" stroke-width="1.8"/>',
        '  <line x1="219" y1="204" x2="237" y2="204" stroke="#15803D" stroke-width="2.2"/>',
        f'  <text x="242" y="198" fill="#15803D" font-family="{MONO}" font-weight="bold" font-size="10.5">LED1</text>',
        f'  <text x="242" y="210" fill="#475569" font-family="{SANS}" font-size="9.5">Green</text>',
        '  <line x1="228" y1="204" x2="228" y2="212" stroke="#0F172A" stroke-width="2"/>',
        gnd_sym(228, 212),

        # Zone 2: MCU ATtiny85 (Center)
        '  <!-- Zone 2: ATtiny85 MCU (Center) -->',
        '  <rect x="304" y="64" width="312" height="248" rx="8" fill="#F5F0FA" stroke="#C4B5FD" stroke-width="1.8"/>',
        f'  <text x="460" y="84" text-anchor="middle" fill="#542282" font-family="{SANS}" font-weight="bold" font-size="12">2. MICROCONTROLLER (IC1 · DIL-8)</text>',

        # IC1 Body
        '  <rect x="394" y="124" width="132" height="156" rx="6" fill="#1E293B" stroke="#0F172A" stroke-width="2.2"/>',
        '  <path d="M 448,124 A 12,12 0 0 0 472,124 Z" fill="#F59E0B"/>',
        f'  <text x="460" y="160" text-anchor="middle" fill="#FFC400" font-family="{MONO}" font-weight="bold" font-size="14">ATtiny85</text>',
        f'  <text x="460" y="178" text-anchor="middle" fill="#CBD5E1" font-family="{MONO}" font-size="10.5">8 MHz Internal</text>',
        f'  <text x="460" y="194" text-anchor="middle" fill="#94A3B8" font-family="{SANS}" font-size="10">8 KB Flash · 512 B RAM</text>',

        # IC1 Left Pins (1, 2, 3, 4)
        '  <line x1="364" y1="150" x2="394" y2="150" stroke="#0F172A" stroke-width="2"/>',
        f'  <text x="402" y="154" fill="#F8FAFC" font-family="{MONO}" font-size="10">1 PB5/!RST</text>',
        net_tag(338, 150, "RESET", "#DC2626"),

        '  <line x1="364" y1="186" x2="394" y2="186" stroke="#2563EB" stroke-width="2"/>',
        f'  <text x="402" y="190" fill="#93C5FD" font-family="{MONO}" font-size="10">2 PB3</text>',
        net_tag(338, 186, "SDA", "#2563EB"),

        '  <line x1="364" y1="222" x2="394" y2="222" stroke="#2563EB" stroke-width="2"/>',
        f'  <text x="402" y="226" fill="#93C5FD" font-family="{MONO}" font-size="10">3 PB4</text>',
        net_tag(338, 222, "SCL", "#2563EB"),

        '  <line x1="364" y1="258" x2="394" y2="258" stroke="#334155" stroke-width="2"/>',
        f'  <text x="402" y="262" fill="#CBD5E1" font-family="{MONO}" font-size="10">4 GND</text>',
        net_tag(338, 258, "GND", "#475569"),

        # IC1 Right Pins (8, 7, 6, 5)
        '  <line x1="526" y1="150" x2="556" y2="150" stroke="#DC2626" stroke-width="2"/>',
        f'  <text x="518" y="154" text-anchor="end" fill="#FCA5A5" font-family="{MONO}" font-size="10">VCC 8</text>',
        net_tag(582, 150, "VCC", "#DC2626"),

        '  <line x1="526" y1="186" x2="556" y2="186" stroke="#D97706" stroke-width="2"/>',
        f'  <text x="518" y="190" text-anchor="end" fill="#FDE047" font-family="{MONO}" font-size="10">SCK/PB2 7</text>',
        net_tag(582, 186, "SCK", "#D97706"),

        '  <line x1="526" y1="222" x2="556" y2="222" stroke="#7C3AED" stroke-width="2"/>',
        f'  <text x="518" y="226" text-anchor="end" fill="#DDD6FE" font-family="{MONO}" font-size="10">MISO/PB1 6</text>',
        net_tag(582, 222, "MISO", "#7C3AED"),

        '  <line x1="526" y1="258" x2="556" y2="258" stroke="#D97706" stroke-width="2"/>',
        f'  <text x="518" y="262" text-anchor="end" fill="#FDE047" font-family="{MONO}" font-size="10">MOSI/PB0 5</text>',
        net_tag(582, 258, "MOSI", "#D97706"),

        # Zone 3: OLED Display & Audio (Right Column)
        '  <!-- Zone 3: OLED Display (Top-Right) -->',
        '  <rect x="634" y="64" width="268" height="148" rx="8" fill="#EFF6FF" stroke="#93C5FD" stroke-width="1.5"/>',
        f'  <text x="646" y="84" fill="#1D4ED8" font-family="{SANS}" font-weight="bold" font-size="12">3. OLED DISPLAY (U$1 · 0.96&quot;)</text>',
        '  <rect x="766" y="98" width="118" height="100" rx="6" fill="#1D4ED8" stroke="#1E3A8A" stroke-width="2"/>',
        '  <rect x="778" y="110" width="94" height="60" rx="3" fill="#0B0F19"/>',
        f'  <text x="825" y="136" text-anchor="middle" fill="#38BDF8" font-family="{MONO}" font-weight="bold" font-size="12">SSD1306</text>',
        f'  <text x="825" y="154" text-anchor="middle" fill="#93C5FD" font-family="{MONO}" font-size="10.5">128 × 64 I2C</text>',
        f'  <text x="825" y="188" text-anchor="middle" fill="#DBEAFE" font-family="{MONO}" font-size="9.5">GND-VCC-SCL-SDA</text>',

        '  <line x1="714" y1="112" x2="766" y2="112" stroke="#334155" stroke-width="2"/>',
        net_tag(682, 112, "GND", "#475569"),
        '  <line x1="714" y1="136" x2="766" y2="136" stroke="#DC2626" stroke-width="2"/>',
        net_tag(682, 136, "VCC", "#DC2626"),
        '  <line x1="714" y1="160" x2="766" y2="160" stroke="#2563EB" stroke-width="2"/>',
        net_tag(682, 160, "SCL", "#2563EB"),
        '  <line x1="714" y1="184" x2="766" y2="184" stroke="#2563EB" stroke-width="2"/>',
        net_tag(682, 184, "SDA", "#2563EB"),

        # Zone 4: Audio Buzzer + Rev. 1.1 1P DIP Switch S1 (Middle-Right)
        '  <!-- Zone 4: Audio + S1 ISP Mute DIP Switch (Rev. 1.1!) -->',
        '  <rect x="634" y="224" width="268" height="142" rx="8" fill="#FEF2F2" stroke="#FCA5A5" stroke-width="1.6"/>',
        f'  <text x="646" y="244" fill="#DC2626" font-family="{SANS}" font-weight="bold" font-size="12">4. AUDIO &amp; ISP MUTE (REV. 1.1)</text>',
        net_tag(668, 286, "MISO", "#7C3AED"),
        '  <line x1="696" y1="286" x2="722" y2="286" stroke="#7C3AED" stroke-width="2"/>',
        # S1 DIP switch highlighted box
        '  <rect x="716" y="264" width="52" height="36" rx="4" fill="#DC2626" fill-opacity="0.12" stroke="#DC2626" stroke-width="1.5" stroke-dasharray="4,2"/>',
        '  <circle cx="724" cy="286" r="3" fill="#FFFFFF" stroke="#0F172A" stroke-width="1.8"/>',
        '  <line x1="726" y1="284" x2="758" y2="274" stroke="#DC2626" stroke-width="2.4"/>',
        '  <circle cx="760" cy="286" r="3" fill="#FFFFFF" stroke="#0F172A" stroke-width="1.8"/>',
        f'  <text x="742" y="259" text-anchor="middle" fill="#DC2626" font-family="{MONO}" font-weight="bold" font-size="10.5">S1 (1P DIP)</text>',
        '  <line x1="763" y1="286" x2="824" y2="286" stroke="#0F172A" stroke-width="2"/>',
        # Passive Buzzer SP1
        '  <circle cx="848" cy="286" r="24" fill="#1E293B" stroke="#0F172A" stroke-width="2"/>',
        '  <circle cx="848" cy="286" r="7" fill="#090D16" stroke="#64748B" stroke-width="1.5"/>',
        f'  <text x="848" y="274" text-anchor="middle" fill="#FFFFFF" font-family="{MONO}" font-weight="bold" font-size="12">+</text>',
        f'  <text x="848" y="256" text-anchor="middle" fill="#1E293B" font-family="{MONO}" font-weight="bold" font-size="10.5">SP1 (Buzzer)</text>',
        '  <line x1="848" y1="310" x2="848" y2="320" stroke="#0F172A" stroke-width="2"/>',
        gnd_sym(848, 320),
        f'  <text x="646" y="340" fill="#991B1B" font-family="{SANS}" font-weight="bold" font-size="10">OFF during USBasp flashing</text>',
        f'  <text x="646" y="354" fill="#7F1D1D" font-family="{SANS}" font-size="10">ON for game melodies</text>',

        # Zone 5: 3 Tactile Buttons (Bottom-Left + Bottom-Center)
        '  <!-- Zone 5: Inputs (LEFT, RIGHT, FIRE) -->',
        '  <rect x="18" y="280" width="268" height="262" rx="8" fill="#FFFBEB" stroke="#FCD34D" stroke-width="1.5"/>',
        f'  <text x="30" y="300" fill="#B45309" font-family="{SANS}" font-weight="bold" font-size="12">5. INPUTS: LEFT &amp; RIGHT (ACTIVE-HIGH)</text>',

        # LEFT Button + R3 10k pull-down
        vcc_sym(64, 344, "VCC"),
        '  <line x1="64" y1="344" x2="64" y2="354" stroke="#DC2626" stroke-width="2"/>',
        btn_v(64, 354, "LEFT"),
        '  <line x1="64" y1="384" x2="64" y2="424" stroke="#D97706" stroke-width="2"/>',
        '  <circle cx="64" cy="404" r="3.2" fill="#D97706"/>',
        '  <line x1="64" y1="404" x2="94" y2="404" stroke="#D97706" stroke-width="2"/>',
        net_tag(118, 404, "MOSI", "#D97706"),
        res_v(64, 424, "R3", "10 kΩ", "right"),
        '  <line x1="64" y1="462" x2="64" y2="482" stroke="#0F172A" stroke-width="2"/>',
        gnd_sym(64, 482),

        # RIGHT Button + R2 10k pull-down
        vcc_sym(188, 344, "VCC"),
        '  <line x1="188" y1="344" x2="188" y2="354" stroke="#DC2626" stroke-width="2"/>',
        btn_v(188, 354, "RIGHT"),
        '  <line x1="188" y1="384" x2="188" y2="424" stroke="#D97706" stroke-width="2"/>',
        '  <circle cx="188" cy="404" r="3.2" fill="#D97706"/>',
        '  <line x1="188" y1="404" x2="216" y2="404" stroke="#D97706" stroke-width="2"/>',
        net_tag(240, 404, "SCK", "#D97706"),
        res_v(188, 424, "R2", "10 kΩ", "right"),
        '  <line x1="188" y1="462" x2="188" y2="482" stroke="#0F172A" stroke-width="2"/>',
        gnd_sym(188, 482),

        # Zone 6: FIRE Button on RESET/ADC0 (Bottom-Center)
        '  <!-- Zone 6: FIRE Button Analog Divider on PB5/RESET -->',
        '  <rect x="304" y="326" width="312" height="216" rx="8" fill="#FFFBEB" stroke="#FCD34D" stroke-width="1.5"/>',
        f'  <text x="316" y="346" fill="#B45309" font-family="{SANS}" font-weight="bold" font-size="12">6. FIRE BUTTON (ANALOG DIVIDER ON PB5/RESET)</text>',
        vcc_sym(376, 376, "VCC"),
        '  <line x1="376" y1="376" x2="376" y2="384" stroke="#DC2626" stroke-width="2"/>',
        res_v(376, 384, "R4", "10 kΩ", "right"),
        '  <line x1="376" y1="422" x2="376" y2="444" stroke="#DC2626" stroke-width="2"/>',
        '  <circle cx="376" cy="434" r="3.2" fill="#DC2626"/>',
        '  <line x1="376" y1="434" x2="346" y2="434" stroke="#DC2626" stroke-width="2"/>',
        net_tag(336, 434, "RESET", "#DC2626"),
        btn_v(376, 444, "FIRE / JUMP"),
        '  <line x1="376" y1="474" x2="376" y2="496" stroke="#0F172A" stroke-width="2"/>',
        '  <line x1="376" y1="496" x2="450" y2="496" stroke="#0F172A" stroke-width="2"/>',
        res_h(450, 496, "R5", "68 kΩ"),
        '  <line x1="488" y1="496" x2="538" y2="496" stroke="#0F172A" stroke-width="2"/>',
        gnd_sym(538, 496),
        f'  <text x="454" y="394" fill="#475569" font-family="{SANS}" font-size="10.5">Idle: ~3.0 V (ADC ≈ 1023)</text>',
        f'  <text x="454" y="410" fill="#475569" font-family="{SANS}" font-size="10.5">Pressed: ~2.6 V (ADC ≈ 890)</text>',
        f'  <text x="454" y="426" fill="#B45309" font-family="{SANS}" font-weight="bold" font-size="10">Safely above RESET threshold!</text>',

        # Zone 7: ICSP 6-Pin Pads JP1 (Bottom-Right)
        '  <!-- Zone 7: Unpopulated ICSP Header JP1 -->',
        '  <rect x="634" y="380" width="268" height="162" rx="8" fill="#F8FAFC" stroke="#CBD5E1" stroke-width="1.5"/>',
        f'  <text x="646" y="400" fill="#542282" font-family="{SANS}" font-weight="bold" font-size="12">7. ICSP PROGRAMMING (JP1 · UNPOP.)</text>',
        '  <rect x="742" y="416" width="52" height="92" rx="6" fill="#542282" stroke="#371357" stroke-width="1.8"/>',
        # 2x3 pads matching real JP1 Rev 1.1 orientation:
        # Left col: 6 GND, 4 MOSI, 2 VCC | Right col: 5 RST, 3 SCK, 1 MISO (square!)
        '  <circle cx="757" cy="434" r="6" fill="#CBD5E1" stroke="#FFFFFF" stroke-width="1.5"/>',
        '  <circle cx="757" cy="462" r="6" fill="#CBD5E1" stroke="#FFFFFF" stroke-width="1.5"/>',
        '  <circle cx="757" cy="490" r="6" fill="#CBD5E1" stroke="#FFFFFF" stroke-width="1.5"/>',
        '  <circle cx="779" cy="434" r="6" fill="#CBD5E1" stroke="#FFFFFF" stroke-width="1.5"/>',
        '  <circle cx="779" cy="462" r="6" fill="#CBD5E1" stroke="#FFFFFF" stroke-width="1.5"/>',
        '  <rect x="773" y="484" width="12" height="12" rx="1.5" fill="#CBD5E1" stroke="#FFC400" stroke-width="2"/>',

        '  <line x1="712" y1="434" x2="742" y2="434" stroke="#475569" stroke-width="1.8"/>',
        net_tag(682, 434, "6 GND", "#475569"),
        '  <line x1="712" y1="462" x2="742" y2="462" stroke="#D97706" stroke-width="1.8"/>',
        net_tag(682, 462, "4 MOSI", "#D97706"),
        '  <line x1="712" y1="490" x2="742" y2="490" stroke="#DC2626" stroke-width="1.8"/>',
        net_tag(682, 490, "2 VCC", "#DC2626"),

        '  <line x1="794" y1="434" x2="824" y2="434" stroke="#DC2626" stroke-width="1.8"/>',
        net_tag(856, 434, "5 RESET", "#DC2626"),
        '  <line x1="794" y1="462" x2="824" y2="462" stroke="#D97706" stroke-width="1.8"/>',
        net_tag(856, 462, "3 SCK", "#D97706"),
        '  <line x1="794" y1="490" x2="824" y2="490" stroke="#7C3AED" stroke-width="1.8"/>',
        net_tag(856, 490, "1 MISO", "#7C3AED"),

        f'  <text x="768" y="530" text-anchor="middle" fill="#475569" font-family="{SANS}" font-size="10">Plug-in 2×3 header via USBasp (S4=OFF, S1=OFF)</text>',
        '</svg>\n',
    ]
    return "\n".join(parts)


def main():
    IMG_DIR.mkdir(parents=True, exist_ok=True)
    board = pcb_exp.EagleBoard(pcb_exp.BRD_PATH)

    outputs = [
        ("TinyArcBuddy_Rev11.svg", build_hero_svg(board)),
        ("Board_Rev11.svg",        build_board_layout_svg(board)),
        ("Schematic_Rev11.svg",    build_schematic_rev11_svg()),
    ]
    for fname, content in outputs:
        ET.fromstring(content)
        (IMG_DIR / fname).write_text(content, encoding="utf-8")
    print(f"Generated & validated {len(outputs)} README Rev. 1.1 SVGs -> {IMG_DIR}")


if __name__ == "__main__":
    main()
