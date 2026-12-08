#!/usr/bin/env python3
"""
Tiny Arc Buddy - Resistor Bending Gauge & Lead Cutting Vector Guide Generator
Creates print-ready, Adobe-Illustrator-layered German SVG guides matching the
purple Tiny Arc Buddy PCB and soldering guide aesthetic:
  - docs/booklet-svgs/resistor_bending_guide.svg    (140 x 47 mm)
  - docs/booklet-svgs/lead_cutting_guide.svg        (140 x 49 mm)
  - docs/booklet-svgs/bending_and_cutting_full.svg  (140 x 94 mm)
"""

import pathlib

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT_DIR = REPO_ROOT / "docs" / "booklet-svgs"

SHARED_DEFS = '''  <defs>
    <!-- Purple Tiny Arc Buddy PCB -->
    <linearGradient id="pcbGrad" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#6B30A3"/>
      <stop offset="30%" stop-color="#542282"/>
      <stop offset="100%" stop-color="#3B155E"/>
    </linearGradient>
    <!-- Silver HASL pad -->
    <linearGradient id="padGrad" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#E2E8F0"/>
      <stop offset="55%" stop-color="#B8C5D6"/>
      <stop offset="100%" stop-color="#64748B"/>
    </linearGradient>
    <!-- Metallic wire / pin -->
    <linearGradient id="wireMetal" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#F8FAFC"/>
      <stop offset="50%" stop-color="#CBD5E1"/>
      <stop offset="100%" stop-color="#64748B"/>
    </linearGradient>
    <linearGradient id="pinVert" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#94A3B8"/>
      <stop offset="35%" stop-color="#F1F5F9"/>
      <stop offset="70%" stop-color="#CBD5E1"/>
      <stop offset="100%" stop-color="#64748B"/>
    </linearGradient>
    <!-- Shiny solder fillet -->
    <linearGradient id="solderShiny" x1="0.15" y1="0.1" x2="0.85" y2="0.95">
      <stop offset="0%" stop-color="#FFFFFF"/>
      <stop offset="28%" stop-color="#E2E8F0"/>
      <stop offset="68%" stop-color="#94A3B8"/>
      <stop offset="100%" stop-color="#64748B"/>
    </linearGradient>
    <!-- Neutral technical 5-step bar bending gauge (color-independent!) -->
    <linearGradient id="blueGaugeTop" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#64748B"/>
      <stop offset="50%" stop-color="#475569"/>
      <stop offset="100%" stop-color="#334155"/>
    </linearGradient>
    <linearGradient id="blueGaugeChannel" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#1E293B"/>
      <stop offset="50%" stop-color="#334155"/>
      <stop offset="100%" stop-color="#1E293B"/>
    </linearGradient>
    <!-- Flush cutter steel jaws -->
    <linearGradient id="steelGrad" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#E2E8F0"/>
      <stop offset="45%" stop-color="#94A3B8"/>
      <stop offset="100%" stop-color="#475569"/>
    </linearGradient>
    <!-- Flush cutter ergonomic blue/teal handles -->
    <linearGradient id="handleGrad" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#38BDF8"/>
      <stop offset="55%" stop-color="#0284C7"/>
      <stop offset="100%" stop-color="#0369A1"/>
    </linearGradient>
    <!-- Arrow markers -->
    <marker id="arrowOrange" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="4.2" markerHeight="4.2" orient="auto-start-reverse">
      <path d="M 1 1.5 L 8.5 5 L 1 8.5 z" fill="#EA580C"/>
    </marker>
    <marker id="arrowPurple" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="4" markerHeight="4" orient="auto-start-reverse">
      <path d="M 1 1.5 L 8.5 5 L 1 8.5 z" fill="#542282"/>
    </marker>
  </defs>'''


def draw_resistor_body(cx: float, cy: float, scale: float = 1.0) -> str:
    """High-contrast 5-band 10k 1% resistor body centered at (cx, cy)."""
    bands = ["#9A3412", "#09090B", "#09090B", "#EF4444", "#9A3412"]
    bxs = [-4.2, -2.5, -0.8, 0.9, 3.2]
    b_svg = "\n".join(
        f'      <rect x="{bx:.2f}" y="-2.15" width="1.15" height="4.30" fill="{col}"/>'
        for bx, col in zip(bxs, bands)
    )
    return f'''    <g transform="translate({cx:.2f},{cy:.2f}) scale({scale:.3f})">
      <rect x="-5.8" y="-2.25" width="11.6" height="4.50" rx="1.65" fill="#7DD3FC" stroke="#0369A1" stroke-width="0.45"/>
{b_svg}
      <rect x="-4.8" y="-1.75" width="9.6" height="0.60" rx="0.3" fill="#FFFFFF" opacity="0.28"/>
    </g>'''


def draw_blue_gauge_topview(cx: float, cy: float) -> str:
    """Top-down view of the real 5-step blue bar bending gauge (narrow step 1 left -> wide step 5 right),
    with step 2 highlighted and a resistor placed transversely in a slot of step 2."""
    # 5 steps horizontally: total width = 34 mm (each step 6.8 mm wide)
    # Heights (widths of the gauge) grow from step 1 (5.6 mm) to step 5 (12.8 mm)
    step_w = 6.8
    x0 = cx - 2.5 * step_w  # left edge
    heights = [5.4, 7.2, 9.0, 10.8, 12.6]

    # Build stepped outer polygon path
    top_pts = []
    bot_pts = []
    for i, h in enumerate(heights):
        sx_l = x0 + i * step_w
        sx_r = sx_l + step_w
        top_pts.append(f"{sx_l:.2f},{cy - h/2:.2f}")
        top_pts.append(f"{sx_r:.2f},{cy - h/2:.2f}")
        bot_pts.insert(0, f"{sx_l:.2f},{cy + h/2:.2f}")
        bot_pts.insert(0, f"{sx_r:.2f},{cy + h/2:.2f}")
    poly_pts = " ".join(top_pts + bot_pts)

    # Inner recessed channel (for resistor body)
    ch_top, ch_bot = [], []
    for i, h in enumerate(heights):
        sx_l = x0 + i * step_w + (0.4 if i == 0 else 0.0)
        sx_r = x0 + (i + 1) * step_w - (0.4 if i == 4 else 0.0)
        ih = h - 2.4
        ch_top.append(f"{sx_l:.2f},{cy - ih/2:.2f}")
        ch_top.append(f"{sx_r:.2f},{cy - ih/2:.2f}")
        ch_bot.insert(0, f"{sx_l:.2f},{cy + ih/2:.2f}")
        ch_bot.insert(0, f"{sx_r:.2f},{cy + ih/2:.2f}")
    ch_pts = " ".join(ch_top + ch_bot)

    # Characteristic comb slots along top and bottom rails
    notches = []
    for i, h in enumerate(heights):
        sx_l = x0 + i * step_w
        for k in (1.4, 3.4, 5.4):
            nx = sx_l + k
            notches.append(f'      <line x1="{nx:.2f}" y1="{cy - h/2:.2f}" x2="{nx:.2f}" y2="{cy - h/2 + 1.15:.2f}" stroke="#0F172A" stroke-width="0.45"/>')
            notches.append(f'      <line x1="{nx:.2f}" y1="{cy + h/2 - 1.15:.2f}" x2="{nx:.2f}" y2="{cy + h/2:.2f}" stroke="#0F172A" stroke-width="0.45"/>')

    # Step 2 highlight frame (i = 1)
    s2_x = x0 + step_w
    s2_h = heights[1]
    res_x = s2_x + 3.4  # middle slot of step 2

    # Tiny vertical 5-band resistor placed transversely across step 2!
    bands = ["#9A3412", "#09090B", "#09090B", "#EF4444", "#9A3412"]
    bys = [-1.85, -1.05, -0.30, 0.45, 1.45]
    b_svg = "\n".join(
        f'      <rect x="{res_x - 1.05:.2f}" y="{cy + by:.2f}" width="2.10" height="0.52" fill="{col}"/>'
        for by, col in zip(bys, bands)
    )

    # Step numbers 1..5 cleanly below the gauge
    step_nums = []
    for i, h in enumerate(heights):
        tx = x0 + (i + 0.5) * step_w
        is_s2 = (i == 1)
        col = "#B45309" if is_s2 else "#64748B"
        fw = "bold" if is_s2 else "normal"
        step_nums.append(
            f'      <text x="{tx:.2f}" y="{cy + 9.2:.2f}" text-anchor="middle" fill="{col}" '
            f'font-family="Titillium Web" font-weight="{fw}" font-size="2.2">{i+1}</text>'
        )

    return f'''    <g>
      <!-- Neutral 5-step bar gauge body -->
      <polygon points="{poly_pts}" fill="url(#blueGaugeTop)" stroke="#1E293B" stroke-width="0.40" stroke-linejoin="round"/>
      <!-- Center channel -->
      <polygon points="{ch_pts}" fill="url(#blueGaugeChannel)" opacity="0.72"/>
      <!-- Side-wall wire slots -->
{chr(10).join(notches)}
      <!-- Highlighted Step 2 focus box -->
      <rect x="{s2_x - 0.35:.2f}" y="{cy - s2_h/2 - 0.55:.2f}" width="{step_w + 0.70:.2f}" height="{s2_h + 1.10:.2f}" rx="0.8"
            fill="#FFC400" fill-opacity="0.16" stroke="#F59E0B" stroke-width="0.55"/>
      <!-- Straight resistor wire sticking out top & bottom of Step 2 -->
      <line x1="{res_x:.2f}" y1="{cy - 8.8:.2f}" x2="{res_x:.2f}" y2="{cy + 8.6:.2f}" stroke="#1E293B" stroke-width="1.05" stroke-linecap="round"/>
      <line x1="{res_x:.2f}" y1="{cy - 8.8:.2f}" x2="{res_x:.2f}" y2="{cy + 8.6:.2f}" stroke="#E2E8F0" stroke-width="0.55" stroke-linecap="round"/>
      <!-- Resistor body sitting neatly inside Step 2 channel -->
      <rect x="{res_x - 1.10:.2f}" y="{cy - 2.35:.2f}" width="2.20" height="4.70" rx="0.75" fill="#7DD3FC" stroke="#0369A1" stroke-width="0.28"/>
{b_svg}
      <!-- Step 2 callout pill above -->
      <rect x="{s2_x - 3.0:.2f}" y="{cy - 12.6:.2f}" width="12.8" height="3.2" rx="1.2" fill="#F59E0B"/>
      <text x="{s2_x + 3.4:.2f}" y="{cy - 11.0 + 0.72:.2f}" text-anchor="middle" fill="#FFFFFF" font-family="Titillium Web" font-weight="bold" font-size="2.05">STUFE 2</text>
      <!-- Step numbers 1..5 -->
{chr(10).join(step_nums)}
    </g>'''


def draw_blue_gauge_cross_section(cx: float, base_y: float) -> str:
    """End-on cross-section of Step 2 of the blue bar bending gauge (U-channel with two side walls)
    showing the resistor resting in the channel and both leads bent 90 deg down along the outer walls."""
    w = 16.4   # outer width of Step 2 (RM 10 mm)
    h = 11.2   # height of blue gauge block
    wall = 2.6 # side wall thickness
    ch_d = 4.6 # channel depth
    x_l, x_r = cx - w / 2.0, cx + w / 2.0
    y_top = base_y - h
    # U-channel profile path
    u_path = (
        f"M {x_l:.2f},{y_top:.2f} "
        f"L {x_l + wall:.2f},{y_top:.2f} "
        f"L {x_l + wall:.2f},{y_top + ch_d:.2f} "
        f"L {x_r - wall:.2f},{y_top + ch_d:.2f} "
        f"L {x_r - wall:.2f},{y_top:.2f} "
        f"L {x_r:.2f},{y_top:.2f} "
        f"L {x_r:.2f},{base_y:.2f} "
        f"L {x_l:.2f},{base_y:.2f} Z"
    )
    ry = y_top + 1.6  # wire sits in the slot of the two side walls!
    lead_path = (
        f"M {x_l - 0.6:.2f},{base_y - 0.8:.2f} "
        f"L {x_l - 0.6:.2f},{ry + 1.1:.2f} Q {x_l - 0.6:.2f},{ry:.2f} {x_l + 0.6:.2f},{ry:.2f} "
        f"L {x_r - 0.6:.2f},{ry:.2f} Q {x_r + 0.6:.2f},{ry:.2f} {x_r + 0.6:.2f},{ry + 1.1:.2f} "
        f"L {x_r + 0.6:.2f},{base_y - 0.8:.2f}"
    )
    return f'''    <g>
      <!-- U-profile cross-section (Step 2) -->
      <path d="{u_path}" fill="url(#blueGaugeTop)" stroke="#1E293B" stroke-width="0.42" stroke-linejoin="round"/>
      <!-- Subtle slot grooves on both walls -->
      <rect x="{x_l:.2f}" y="{y_top:.2f}" width="{wall:.2f}" height="2.2" fill="#0F172A" opacity="0.32"/>
      <rect x="{x_r - wall:.2f}" y="{y_top:.2f}" width="{wall:.2f}" height="2.2" fill="#0F172A" opacity="0.32"/>
      <text x="{cx:.2f}" y="{base_y - 2.7 + 0.77:.2f}" text-anchor="middle" fill="#F1F5F9" font-family="Titillium Web" font-weight="bold" font-size="2.2">Stufe 2</text>
      <!-- Bent resistor leads hugging the blue outer walls -->
      <path d="{lead_path}" fill="none" stroke="#1E293B" stroke-width="1.35" stroke-linecap="round" stroke-linejoin="round"/>
      <path d="{lead_path}" fill="none" stroke="url(#wireMetal)" stroke-width="0.80" stroke-linecap="round" stroke-linejoin="round"/>
      <!-- Resistor body centered inside the U-channel -->
{draw_resistor_body(cx, ry, scale=0.80)}
      <!-- 90-degree downward bend arrows on both sides -->
      <path d="M {x_l - 5.8:.2f},{ry - 1.2:.2f} Q {x_l - 3.8:.2f},{ry + 1.8:.2f} {x_l - 2.3:.2f},{ry + 6.0:.2f}" fill="none" stroke="#EA580C" stroke-width="0.68" marker-end="url(#arrowOrange)"/>
      <path d="M {x_r + 5.8:.2f},{ry - 1.2:.2f} Q {x_r + 3.8:.2f},{ry + 1.8:.2f} {x_r + 2.3:.2f},{ry + 6.0:.2f}" fill="none" stroke="#EA580C" stroke-width="0.68" marker-end="url(#arrowOrange)"/>
      <text x="{x_l - 5.4:.2f}" y="{ry - 2.6:.2f}" text-anchor="middle" fill="#EA580C" font-family="Titillium Web" font-weight="bold" font-size="2.35">90°</text>
      <text x="{x_r + 5.4:.2f}" y="{ry - 2.6:.2f}" text-anchor="middle" fill="#EA580C" font-family="Titillium Web" font-weight="bold" font-size="2.35">90°</text>
    </g>'''


def build_bending_content(offset_y: float = 0.0) -> str:
    """3-step resistor bending guide matching the real blue 5-step bar gauge (Step 2 = RM 10 mm)."""
    parts = ['  <g id="Section-Resistor-Bending">']

    xs = [31.0, 73.5, 115.0]

    # Step number badges (1, 2, 3)
    for idx, cx in enumerate(xs, start=1):
        bx = cx - 16.5 if idx == 1 else (cx - 15.2 if idx == 2 else cx - 15.0)
        by = offset_y + 4.8
        parts.append(f'    <circle cx="{bx:.2f}" cy="{by:.2f}" r="3.0" fill="#542282" stroke="#FFFFFF" stroke-width="0.4"/>')
        parts.append(
            f'    <text x="{bx:.2f}" y="{by + 1.22:.2f}" text-anchor="middle" '
            f'fill="#FFFFFF" font-family="Titillium Web" font-weight="bold" font-size="3.5">{idx}</text>'
        )

    # --- STEP 1: Top-down view of blue 5-step bar gauge with resistor in Step 2 ---
    parts.append(draw_blue_gauge_topview(xs[0] + 1.0, offset_y + 15.2))

    # --- STEP 2: End-on cross-section of Step 2 bending leads 90 deg down ---
    parts.append(draw_blue_gauge_cross_section(xs[1], offset_y + 24.4))

    # --- STEP 3: Insert flat onto purple PCB & splay leads underneath ---
    x3 = xs[2]
    pcb_y3 = offset_y + 15.2
    pcb_h3 = 3.2
    parts.append(f'    <rect x="{x3-15.5:.2f}" y="{pcb_y3:.2f}" width="31.0" height="{pcb_h3:.2f}" rx="0.6" fill="url(#pcbGrad)" stroke="#371357" stroke-width="0.40"/>')
    for dx in (-8.2, 8.2):
        parts.append(f'    <rect x="{x3+dx-1.45:.2f}" y="{pcb_y3-0.35:.2f}" width="2.9" height="{pcb_h3+0.70:.2f}" rx="0.25" fill="url(#padGrad)" stroke="#1E293B" stroke-width="0.26"/>')
    ry3 = pcb_y3 - 2.35
    splay_path = (
        f'M {x3-11.8:.2f},{pcb_y3+pcb_h3+5.4:.2f} '
        f'L {x3-8.2:.2f},{pcb_y3+pcb_h3+0.3:.2f} '
        f'L {x3-8.2:.2f},{ry3+0.9:.2f} Q {x3-8.2:.2f},{ry3:.2f} {x3-7.2:.2f},{ry3:.2f} '
        f'L {x3+7.2:.2f},{ry3:.2f} Q {x3+8.2:.2f},{ry3:.2f} {x3+8.2:.2f},{ry3+0.9:.2f} '
        f'L {x3+8.2:.2f},{pcb_y3+pcb_h3+0.3:.2f} '
        f'L {x3+11.8:.2f},{pcb_y3+pcb_h3+5.4:.2f}'
    )
    parts.append(f'    <path d="{splay_path}" fill="none" stroke="#1E293B" stroke-width="1.35" stroke-linecap="round" stroke-linejoin="round"/>')
    parts.append(f'    <path d="{splay_path}" fill="none" stroke="url(#wireMetal)" stroke-width="0.80" stroke-linecap="round" stroke-linejoin="round"/>')
    parts.append(draw_resistor_body(x3, ry3, scale=0.80))
    parts.append(f'    <path d="M {x3-6.8:.2f},{pcb_y3+pcb_h3+4.5:.2f} Q {x3-9.0:.2f},{pcb_y3+pcb_h3+4.3:.2f} {x3-10.5:.2f},{pcb_y3+pcb_h3+3.4:.2f}" fill="none" stroke="#EA580C" stroke-width="0.55" marker-end="url(#arrowOrange)"/>')
    parts.append(f'    <path d="M {x3+6.8:.2f},{pcb_y3+pcb_h3+4.5:.2f} Q {x3+9.0:.2f},{pcb_y3+pcb_h3+4.3:.2f} {x3+10.5:.2f},{pcb_y3+pcb_h3+3.4:.2f}" fill="none" stroke="#EA580C" stroke-width="0.55" marker-end="url(#arrowOrange)"/>')
    parts.append(f'    <text x="{x3:.2f}" y="{pcb_y3+pcb_h3+4.7:.2f}" text-anchor="middle" fill="#475569" font-family="Titillium Web" font-weight="bold" font-size="2.0">leicht spreizen</text>')

    # Captions strip below diagrams
    cap_y = offset_y + 28.4
    captions = [
        ("In Stufe 2 einlegen", "Quer in den Biege-Kanal"),
        ("90° nach unten biegen", "An beiden Außenkanten"),
        ("Flach einsetzen", "Unten leicht spreizen (hält fest!)"),
    ]
    for cx, (l1, l2) in zip(xs, captions):
        parts.append(f'    <text x="{cx:.2f}" y="{cap_y:.2f}" text-anchor="middle" fill="#1E293B" font-family="Titillium Web" font-weight="bold" font-size="2.55">{l1}</text>')
        parts.append(f'    <text x="{cx:.2f}" y="{cap_y+3.0:.2f}" text-anchor="middle" fill="#475569" font-family="Titillium Web" font-size="2.15">{l2}</text>')

    # Bottom yellow tip banner
    tip_y = offset_y + 34.4
    parts.append(f'    <rect x="9.0" y="{tip_y:.2f}" width="126.5" height="6.8" rx="1.5" fill="#FEF3C7" stroke="#F59E0B" stroke-width="0.35"/>')
    parts.append(
        f'    <text x="72.2" y="{tip_y+2.5:.2f}" text-anchor="middle" fill="#92400E" font-family="Titillium Web" font-weight="bold" font-size="2.30">'
        f'Profi-Tipp: Widerstände haben keine Polung – egal, wie herum sie stecken!</text>'
    )
    parts.append(
        f'    <text x="72.2" y="{tip_y+5.2:.2f}" text-anchor="middle" fill="#92400E" font-family="Titillium Web" font-size="2.18">'
        f'Alle 5 Widerstände auf der Platine nutzen genau die 2. Stufe (10 mm Abstand) der Biegelehre.</text>'
    )

    parts.append("  </g>")
    return "\n".join(parts)


def draw_solder_cone(cx: float, base_y: float, lead_top_y: float, damaged: bool = False) -> str:
    """Draw a solder fillet on PCB pad at (cx, base_y) with lead extending up to lead_top_y."""
    out = []
    # Gold pad
    out.append(f'    <ellipse cx="{cx:.2f}" cy="{base_y:.2f}" rx="4.0" ry="1.65" fill="url(#padGrad)" stroke="#1E293B" stroke-width="0.35"/>')
    # Lead pin
    pin_h = base_y - lead_top_y
    out.append(f'    <rect x="{cx-0.95:.2f}" y="{lead_top_y:.2f}" width="1.9" height="{pin_h:.2f}" fill="url(#pinVert)" stroke="#1E293B" stroke-width="0.32"/>')
    out.append(f'    <ellipse cx="{cx:.2f}" cy="{lead_top_y:.2f}" rx="0.95" ry="0.40" fill="#E2E8F0" stroke="#1E293B" stroke-width="0.28"/>')
    # Solder cone
    if not damaged:
        out.append(
            f'    <path d="M {cx-3.9:.2f},{base_y+0.2:.2f} Q {cx-1.4:.2f},{base_y-1.4:.2f} {cx-0.95:.2f},{base_y-4.2:.2f} '
            f'L {cx+0.95:.2f},{base_y-4.2:.2f} Q {cx+1.4:.2f},{base_y-1.4:.2f} {cx+3.9:.2f},{base_y+0.2:.2f} '
            f'A 3.9 1.6 0 0 1 {cx-3.9:.2f},{base_y+0.2:.2f} Z" '
            f'fill="url(#solderShiny)" stroke="#1E293B" stroke-width="0.36"/>'
        )
        out.append(
            f'    <path d="M {cx-2.1:.2f},{base_y:.2f} Q {cx-0.9:.2f},{base_y-1.3:.2f} {cx-0.55:.2f},{base_y-3.6:.2f}" '
            f'fill="none" stroke="#FFFFFF" stroke-width="0.55" stroke-linecap="round" opacity="0.85"/>'
        )
    else:
        # Chipped / cracked solder joint cut too low!
        out.append(
            f'    <path d="M {cx-3.9:.2f},{base_y+0.2:.2f} Q {cx-2.0:.2f},{base_y-1.0:.2f} {cx-1.6:.2f},{base_y-2.1:.2f} '
            f'L {cx-0.4:.2f},{base_y-1.7:.2f} L {cx+0.5:.2f},{base_y-2.3:.2f} L {cx+1.7:.2f},{base_y-1.8:.2f} '
            f'Q {cx+2.2:.2f},{base_y-0.8:.2f} {cx+3.9:.2f},{base_y+0.2:.2f} '
            f'A 3.9 1.6 0 0 1 {cx-3.9:.2f},{base_y+0.2:.2f} Z" '
            f'fill="url(#solderShiny)" stroke="#1E293B" stroke-width="0.36"/>'
        )
        # Crack line
        out.append(f'    <path d="M {cx-0.4:.2f},{base_y-1.7:.2f} L {cx-0.9:.2f},{base_y-0.3:.2f} L {cx+0.3:.2f},{base_y+0.5:.2f}" fill="none" stroke="#DC2626" stroke-width="0.45"/>')
    return "\n".join(out)


def draw_flush_cutter(cut_x: float, cut_y: float) -> str:
    """Draw a sleek electronics flush side-cutter positioned from the right at (cut_x, cut_y) with flat face down."""
    return f'''    <g transform="translate({cut_x:.2f},{cut_y:.2f})">
      <!-- Steel jaw (flat bottom face parallel to PCB!) -->
      <path d="M 0.2,0.0 L 14.2,0.0 L 16.5,-2.5 L 14.0,-5.4 L 7.2,-4.6 L 0.2,-0.8 Z"
            fill="url(#steelGrad)" stroke="#1E293B" stroke-width="0.38" stroke-linejoin="round"/>
      <!-- Bevel edge highlight (shows bevel is on TOP, flat face is DOWN!) -->
      <path d="M 1.0,-0.6 L 9.5,-3.6 L 13.2,-4.4" fill="none" stroke="#F8FAFC" stroke-width="0.45" opacity="0.8"/>
      <!-- Pivot rivet -->
      <circle cx="12.2" cy="-2.4" r="1.15" fill="#475569" stroke="#1E293B" stroke-width="0.32"/>
      <!-- Upper ergonomic blue handle -->
      <path d="M 15.2,-4.0 C 20.5,-6.2 26.5,-7.6 31.5,-7.6 C 32.6,-7.6 32.8,-5.2 31.4,-4.8 C 26.2,-4.4 20.5,-3.2 15.5,-2.2 Z"
            fill="url(#handleGrad)" stroke="#0C4A6E" stroke-width="0.38"/>
      <!-- Lower ergonomic blue handle -->
      <path d="M 15.0,-0.5 C 20.5,0.6 26.5,1.2 31.4,0.8 C 32.7,0.7 32.6,-1.6 31.3,-1.8 C 26.4,-2.0 20.6,-1.8 15.4,-2.0 Z"
            fill="url(#handleGrad)" stroke="#0C4A6E" stroke-width="0.38"/>
      <!-- Flat-side indicator line right below blade -->
      <line x1="0.4" y1="0.85" x2="13.5" y2="0.85" stroke="#16A34A" stroke-width="0.45" stroke-dasharray="1.2,0.7"/>
    </g>'''


def build_cutting_content(offset_y: float = 0.0) -> str:
    """Lead-cutting guide: proper flush cutter angle + safety hold + 3-way quality check."""
    parts = ['  <g id="Section-Lead-Cutting">']

    # --- LEFT HALF: How to cut properly (flush cutter + safety hold) ---
    pcb_y = offset_y + 22.8
    pcb_h = 13.2
    pad_y = pcb_y + 2.2
    cx_cut = 25.0

    # Left purple PCB block
    parts.append(f'    <rect x="9.0" y="{pcb_y:.2f}" width="58.5" height="{pcb_h:.2f}" rx="2.0" fill="url(#pcbGrad)" stroke="#371357" stroke-width="0.45"/>')
    parts.append(f'    <line x1="10.5" y1="{pcb_y+0.4:.2f}" x2="66.0" y2="{pcb_y+0.4:.2f}" stroke="#A855F7" stroke-width="0.35" opacity="0.45"/>')

    # Solder cone + long uncut lead going up
    parts.append(draw_solder_cone(cx_cut, pad_y, pad_y - 18.0, damaged=False))

    # Dashed red cut line ~0.9 mm above the solder cone tip (base_y - 5.1)
    cut_y = pad_y - 5.0
    parts.append(f'    <line x1="{cx_cut-6.5:.2f}" y1="{cut_y:.2f}" x2="{cx_cut+3.0:.2f}" y2="{cut_y:.2f}" stroke="#EF4444" stroke-width="0.42" stroke-dasharray="1.1,0.7"/>')

    # Flush cutter coming in from the right right at cut_y
    parts.append(draw_flush_cutter(cx_cut + 1.0, cut_y))

    # Safety hold callout at top of wire (plenty of clearance above cutter handles!)
    parts.append(f'    <circle cx="{cx_cut:.2f}" cy="{pad_y-16.8:.2f}" r="2.9" fill="#FEF3C7" stroke="#F59E0B" stroke-width="0.45" opacity="0.95"/>')
    parts.append(f'    <text x="{cx_cut:.2f}" y="{pad_y-16.8+1.12:.2f}" text-anchor="middle" fill="#B45309" font-family="Titillium Web" font-weight="bold" font-size="3.2">!</text>')
    parts.append(f'    <line x1="{cx_cut+3.2:.2f}" y1="{pad_y-16.8:.2f}" x2="{cx_cut+9.0:.2f}" y2="{pad_y-16.8:.2f}" stroke="#F59E0B" stroke-width="0.45"/>')
    parts.append(f'    <text x="{cx_cut+10.0:.2f}" y="{pad_y-17.8:.2f}" fill="#92400E" font-family="Titillium Web" font-weight="bold" font-size="2.35">Drahtende festhalten!</text>')
    parts.append(f'    <text x="{cx_cut+10.0:.2f}" y="{pad_y-15.1:.2f}" fill="#475569" font-family="Titillium Web" font-size="2.05">(fliegt sonst weg!)</text>')

    # Callout on left purple PCB
    parts.append(f'    <text x="38.2" y="{pcb_y+6.6:.2f}" text-anchor="middle" fill="#FFFFFF" font-family="Titillium Web" font-weight="bold" font-size="2.55">Flache Seite zur Platine!</text>')
    parts.append(f'    <text x="38.2" y="{pcb_y+9.8:.2f}" text-anchor="middle" fill="#FFD166" font-family="Titillium Web" font-weight="bold" font-size="2.25">Knapp über dem Zinn abzwicken (~1 mm)</text>')

    # --- RIGHT HALF: 3-Way Result Comparison (Perfekt / Zu lang / Ins Zinn geschnitten) ---
    parts.append(f'    <rect x="71.5" y="{pcb_y:.2f}" width="64.0" height="{pcb_h:.2f}" rx="2.0" fill="url(#pcbGrad)" stroke="#371357" stroke-width="0.45"/>')
    parts.append(f'    <line x1="73.0" y1="{pcb_y+0.4:.2f}" x2="134.0" y2="{pcb_y+0.4:.2f}" stroke="#A855F7" stroke-width="0.35" opacity="0.45"/>')

    rxs = [82.5, 103.5, 124.5]

    # 1. Perfekt (~1 mm above cone)
    parts.append(draw_solder_cone(rxs[0], pad_y, pad_y - 5.3, damaged=False))
    parts.append(f'    <circle cx="{rxs[0]:.2f}" cy="{offset_y+7.2:.2f}" r="2.6" fill="#16A34A"/>')
    parts.append(f'    <path d="M {rxs[0]-1.1:.2f},{offset_y+7.2:.2f} L {rxs[0]-0.2:.2f},{offset_y+8.1:.2f} L {rxs[0]+1.3:.2f},{offset_y+6.2:.2f}" fill="none" stroke="#FFFFFF" stroke-width="0.62" stroke-linecap="round" stroke-linejoin="round"/>')

    # 2. Zu lang (tall lead protruding)
    parts.append(draw_solder_cone(rxs[1], pad_y, pad_y - 12.2, damaged=False))
    parts.append(f'    <circle cx="{rxs[1]:.2f}" cy="{offset_y+7.2:.2f}" r="2.3" fill="#DC2626"/>')
    parts.append(f'    <path d="M {rxs[1]-0.9:.2f},{offset_y+6.3:.2f} L {rxs[1]+0.9:.2f},{offset_y+8.1:.2f} M {rxs[1]+0.9:.2f},{offset_y+6.3:.2f} L {rxs[1]-0.9:.2f},{offset_y+8.1:.2f}" stroke="#FFFFFF" stroke-width="0.58" stroke-linecap="round"/>')

    # 3. Ins Zinn geschnitten (cracked joint!)
    parts.append(draw_solder_cone(rxs[2], pad_y, pad_y - 2.3, damaged=True))
    parts.append(f'    <circle cx="{rxs[2]:.2f}" cy="{offset_y+7.2:.2f}" r="2.3" fill="#DC2626"/>')
    parts.append(f'    <path d="M {rxs[2]-0.9:.2f},{offset_y+6.3:.2f} L {rxs[2]+0.9:.2f},{offset_y+8.1:.2f} M {rxs[2]+0.9:.2f},{offset_y+6.3:.2f} L {rxs[2]-0.9:.2f},{offset_y+8.1:.2f}" stroke="#FFFFFF" stroke-width="0.58" stroke-linecap="round"/>')

    r_labels = [
        ("Perfekt!",  "~1 mm kurz",  "#86EFAC"),
        ("Zu lang!",  "Kurzschluss", "#FCA5A5"),
        ("Zu tief!",  "Zinn gerissen","#FCA5A5"),
    ]
    for rx, (l1, l2, col) in zip(rxs, r_labels):
        parts.append(f'    <text x="{rx:.2f}" y="{pcb_y+6.8:.2f}" text-anchor="middle" fill="{col}" font-family="Titillium Web" font-weight="bold" font-size="2.55">{l1}</text>')
        parts.append(f'    <text x="{rx:.2f}" y="{pcb_y+10.0:.2f}" text-anchor="middle" fill="#E2E8F0" font-family="Titillium Web" font-size="2.15">{l2}</text>')

    # Bottom safety banner
    tip_y = pcb_y + pcb_h + 2.2
    parts.append(f'    <rect x="9.0" y="{tip_y:.2f}" width="126.5" height="6.4" rx="1.5" fill="#FEE2E2" stroke="#EF4444" stroke-width="0.35"/>')
    parts.append(
        f'    <text x="72.2" y="{tip_y+3.3+0.80:.2f}" text-anchor="middle" fill="#991B1B" font-family="Titillium Web" font-weight="bold" font-size="2.30">'
        f'Sicherheit: Beim Abzwicken immer das abgeschnittene Drahtende festhalten &amp; Richtung Tisch halten!</text>'
    )

    parts.append("  </g>")
    return "\n".join(parts)


def wrap_svg(w: float, h: float, title: str, side_label: str, inner: str) -> str:
    return f'''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="{w:.1f}mm" height="{h:.1f}mm" viewBox="0 0 {w:.1f} {h:.1f}">
  <title>{title}</title>
{SHARED_DEFS}
  <g id="Background">
    <rect x="0.5" y="0.5" width="{w-1.0:.1f}" height="{h-1.0:.1f}" rx="3.0" fill="#FFFFFF" stroke="#CBD5E1" stroke-width="0.6"/>
  </g>
  <g id="Side-Title">
    <text x="4.8" y="{h/2 + 1.12:.1f}" text-anchor="middle" fill="#542282"
          font-family="Titillium Web" font-weight="bold" font-size="3.2"
          transform="rotate(-90 4.8 {h/2:.1f})">{side_label}</text>
  </g>
{inner}
</svg>
'''


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    # 1. Resistor Bending Gauge Guide (140 x 46 mm)
    (OUT_DIR / "resistor_bending_guide.svg").write_text(
        wrap_svg(140.0, 46.0, "Tiny Arc Buddy - Widerstände biegen (Biegelehre 10 mm Abstand)",
                 "WIDERSTÄNDE BIEGEN", build_bending_content(offset_y=2.0)),
        encoding="utf-8",
    )

    # 2. Lead Cutting Guide (140 x 48 mm)
    (OUT_DIR / "lead_cutting_guide.svg").write_text(
        wrap_svg(140.0, 48.0, "Tiny Arc Buddy - Beinchen ablängen (Seitenschneider)",
                 "BEINCHEN ABLÄNGEN", build_cutting_content(offset_y=1.5)),
        encoding="utf-8",
    )

    # 3. Combined Prep & Finish Guide (140 x 93 mm)
    divider = '  <line x1="9.0" y1="45.8" x2="135.5" y2="45.8" stroke="#E2E8F0" stroke-width="0.5" stroke-dasharray="2,1.5"/>\n'
    full_inner = build_bending_content(offset_y=2.0) + "\n" + divider + build_cutting_content(offset_y=46.5)
    (OUT_DIR / "bending_and_cutting_full.svg").write_text(
        wrap_svg(140.0, 93.0, "Tiny Arc Buddy - Biegen &amp; Ablängen (Komplett)",
                 "BIEGEN &amp; ABLÄNGEN", full_inner),
        encoding="utf-8",
    )

    # Append to preview.html if not already listed
    preview_path = OUT_DIR / "preview.html"
    if preview_path.exists():
        html = preview_path.read_text(encoding="utf-8")
        if "resistor_bending_guide.svg" not in html:
            section = '''
  <h2>Biegelehre &amp; Beinchen ablängen (Tiny-Arc-Buddy-Stil, Illustrator-ready)</h2>
  <div class="grid" style="grid-template-columns: repeat(auto-fill, minmax(360px, 1fr));">
    <div class="card"><img src="bending_and_cutting_full.svg" alt="Biegen &amp; Ablängen Komplett" style="height:240px;"/><p>Biegen &amp; Ablängen Komplett (140 x 93 mm)</p></div>
    <div class="card"><img src="resistor_bending_guide.svg" alt="Widerstände biegen" style="height:180px;"/><p>Widerstände biegen mit Biegelehre RM 10 mm (140 x 46 mm)</p></div>
    <div class="card"><img src="lead_cutting_guide.svg" alt="Beinchen ablängen" style="height:180px;"/><p>Beinchen ablängen mit Seitenschneider (140 x 48 mm)</p></div>
  </div>
</body>'''
            html = html.replace("</body>", section)
            preview_path.write_text(html, encoding="utf-8")

    print("Generated resistor_bending_guide.svg, lead_cutting_guide.svg, bending_and_cutting_full.svg")


if __name__ == "__main__":
    main()
