#!/usr/bin/env python3
"""
Tiny Arc Buddy - Vector Soldering Guide SVG Generator
Creates original, print-ready, Adobe-Illustrator-layered German soldering guides
matching the purple Tiny Arc Buddy PCB aesthetic:
  - docs/booklet-svgs/soldering_guide_full.svg     (140 x 88 mm - complete combined guide)
  - docs/booklet-svgs/soldering_4steps.svg         (140 x 46 mm - 4 soldering steps + tip)
  - docs/booklet-svgs/soldering_joints_check.svg   (140 x 42 mm - 6 solder joint quality checks)
"""

import pathlib

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT_DIR = REPO_ROOT / "docs" / "booklet-svgs"

SHARED_DEFS = '''  <defs>
    <!-- Purple Tiny Arc Buddy PCB surface gradient -->
    <linearGradient id="pcbGrad" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#6B30A3"/>
      <stop offset="28%" stop-color="#542282"/>
      <stop offset="100%" stop-color="#3B155E"/>
    </linearGradient>
    <!-- Silver HASL pad gradient -->
    <linearGradient id="padGrad" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#E2E8F0"/>
      <stop offset="55%" stop-color="#B8C5D6"/>
      <stop offset="100%" stop-color="#64748B"/>
    </linearGradient>
    <!-- Metallic lead pin -->
    <linearGradient id="pinGrad" x1="0" y1="0" x2="1" y2="0">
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
    <!-- Dull cold joint solder -->
    <linearGradient id="solderDull" x1="0.2" y1="0.1" x2="0.8" y2="0.9">
      <stop offset="0%" stop-color="#CBD5E1"/>
      <stop offset="55%" stop-color="#94A3B8"/>
      <stop offset="100%" stop-color="#475569"/>
    </linearGradient>
    <!-- Overheated/burnt joint -->
    <linearGradient id="solderBurnt" x1="0.2" y1="0.1" x2="0.8" y2="0.95">
      <stop offset="0%" stop-color="#64748B"/>
      <stop offset="50%" stop-color="#334155"/>
      <stop offset="100%" stop-color="#0F172A"/>
    </linearGradient>
    <!-- Soldering iron barrel -->
    <linearGradient id="ironMetal" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#64748B"/>
      <stop offset="38%" stop-color="#F1F5F9"/>
      <stop offset="72%" stop-color="#94A3B8"/>
      <stop offset="100%" stop-color="#334155"/>
    </linearGradient>
    <!-- Heated iron tip -->
    <linearGradient id="ironTipHot" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#CBD5E1"/>
      <stop offset="65%" stop-color="#F59E0B"/>
      <stop offset="100%" stop-color="#EA580C"/>
    </linearGradient>
    <!-- Solder wire -->
    <linearGradient id="wireGrad" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#94A3B8"/>
      <stop offset="45%" stop-color="#F8FAFC"/>
      <stop offset="100%" stop-color="#64748B"/>
    </linearGradient>
    <!-- Perfect joint glow -->
    <radialGradient id="perfectGlow" cx="50%" cy="55%" r="50%">
      <stop offset="0%" stop-color="#FEF08A" stop-opacity="0.95"/>
      <stop offset="60%" stop-color="#FDE047" stop-opacity="0.45"/>
      <stop offset="100%" stop-color="#FDE047" stop-opacity="0"/>
    </radialGradient>
  </defs>'''


def draw_iron(tip_x: float, tip_y: float) -> str:
    """Draw a sleek angled soldering iron whose tip touches (tip_x, tip_y)."""
    return f'''    <g transform="translate({tip_x:.2f},{tip_y:.2f}) rotate(27)">
      <!-- Tapered hot chisel tip -->
      <path d="M 0,0 L -1.55,-5.8 L 1.55,-5.8 Z" fill="url(#ironTipHot)" stroke="#1E293B" stroke-width="0.38" stroke-linejoin="round"/>
      <!-- Mid shaft -->
      <rect x="-1.65" y="-12.5" width="3.3" height="6.8" rx="0.3" fill="url(#ironMetal)" stroke="#1E293B" stroke-width="0.38"/>
      <!-- Collar nut -->
      <rect x="-2.35" y="-14.6" width="4.7" height="2.2" rx="0.45" fill="#475569" stroke="#1E293B" stroke-width="0.38"/>
      <!-- Upper barrel (extends cleanly to top card edge) -->
      <rect x="-2.05" y="-26.0" width="4.1" height="11.5" rx="0.3" fill="url(#ironMetal)" stroke="#1E293B" stroke-width="0.38"/>
    </g>'''


def draw_pin(cx: float, base_y: float, height: float = 6.2) -> str:
    """Draw a cylindrical component lead emerging from pad center (cx, base_y)."""
    top_y = base_y - height
    return f'''    <g>
      <rect x="{cx-1.35:.2f}" y="{top_y:.2f}" width="2.7" height="{height:.2f}" fill="url(#pinGrad)" stroke="#1E293B" stroke-width="0.38"/>
      <ellipse cx="{cx:.2f}" cy="{top_y:.2f}" rx="1.35" ry="0.62" fill="#E2E8F0" stroke="#1E293B" stroke-width="0.36"/>
    </g>'''


def draw_pad(cx: float, cy: float) -> str:
    return f'''    <g>
      <ellipse cx="{cx:.2f}" cy="{cy:.2f}" rx="4.2" ry="1.85" fill="url(#padGrad)" stroke="#1E293B" stroke-width="0.38"/>
      <ellipse cx="{cx:.2f}" cy="{cy:.2f}" rx="1.95" ry="0.88" fill="#1E142B"/>
    </g>'''


def draw_perfect_fillet(cx: float, base_y: float) -> str:
    """Concave shiny volcano solder joint centered at (cx, base_y)."""
    return f'''    <g>
      <!-- Concave volcano skirt -->
      <path d="M {cx-4.1:.2f},{base_y+0.3:.2f}
               Q {cx-1.7:.2f},{base_y-1.6:.2f} {cx-1.35:.2f},{base_y-5.2:.2f}
               L {cx+1.35:.2f},{base_y-5.2:.2f}
               Q {cx+1.7:.2f},{base_y-1.6:.2f} {cx+4.1:.2f},{base_y+0.3:.2f}
               A 4.1 1.75 0 0 1 {cx-4.1:.2f},{base_y+0.3:.2f} Z"
            fill="url(#solderShiny)" stroke="#1E293B" stroke-width="0.40" stroke-linejoin="round"/>
      <!-- Specular sheen -->
      <path d="M {cx-2.4:.2f},{base_y+0.1:.2f} Q {cx-1.2:.2f},{base_y-1.5:.2f} {cx-0.8:.2f},{base_y-4.4:.2f}"
            fill="none" stroke="#FFFFFF" stroke-width="0.65" stroke-linecap="round" opacity="0.85"/>
      <!-- Exposed lead tip -->
      <ellipse cx="{cx:.2f}" cy="{base_y-5.4:.2f}" rx="1.35" ry="0.62" fill="#E2E8F0" stroke="#1E293B" stroke-width="0.36"/>
    </g>'''


def build_4steps_content(offset_y: float = 0.0) -> str:
    """Render the 4-step soldering strip + maintenance tip."""
    pcb_y = offset_y + 18.5
    pcb_h = 15.2
    pad_y = pcb_y + 2.3
    xs = [25.0, 56.5, 88.0, 119.5]

    parts = [f'  <g id="Section-4-Steps">']

    # PCB strip background
    parts.append(
        f'    <rect x="8.0" y="{pcb_y:.2f}" width="128.0" height="{pcb_h:.2f}" rx="2.0" '
        f'fill="url(#pcbGrad)" stroke="#371357" stroke-width="0.45"/>'
    )
    # Subtle top bevel highlight on PCB
    parts.append(
        f'    <line x1="9.5" y1="{pcb_y+0.4:.2f}" x2="134.5" y2="{pcb_y+0.4:.2f}" '
        f'stroke="#A855F7" stroke-width="0.35" opacity="0.45"/>'
    )

    # --- STEP 1: Heat part & pad ---
    x1 = xs[0]
    parts.append(draw_pad(x1, pad_y))
    parts.append(draw_pin(x1, pad_y, 6.4))
    # Subtle heat waves
    parts.append(f'    <path d="M {x1-3.8:.2f},{pad_y-2.5:.2f} Q {x1-4.8:.2f},{pad_y-4.0:.2f} {x1-3.8:.2f},{pad_y-5.5:.2f}" fill="none" stroke="#F97316" stroke-width="0.45" stroke-linecap="round"/>')
    parts.append(f'    <path d="M {x1-5.2:.2f},{pad_y-2.0:.2f} Q {x1-6.2:.2f},{pad_y-3.5:.2f} {x1-5.2:.2f},{pad_y-5.0:.2f}" fill="none" stroke="#FB923C" stroke-width="0.38" stroke-linecap="round"/>')
    parts.append(draw_iron(x1 + 1.55, pad_y - 0.2))

    # --- STEP 2: Add solder (wire routed cleanly to the right of badge 2!) ---
    x2 = xs[1]
    parts.append(draw_pad(x2, pad_y))
    parts.append(draw_pin(x2, pad_y, 6.4))
    # Solder wire curving in cleanly between badge 2 and the pin
    parts.append(
        f'    <path d="M {x2-5.4:.2f},{offset_y-2.0:.2f} C {x2-4.6:.2f},{offset_y+7.0:.2f} {x2-3.2:.2f},{pad_y-4.5:.2f} {x2-1.4:.2f},{pad_y-0.5:.2f}" '
        f'fill="none" stroke="#1E293B" stroke-width="1.65" stroke-linecap="round"/>'
    )
    parts.append(
        f'    <path d="M {x2-5.4:.2f},{offset_y-2.0:.2f} C {x2-4.6:.2f},{offset_y+7.0:.2f} {x2-3.2:.2f},{pad_y-4.5:.2f} {x2-1.4:.2f},{pad_y-0.5:.2f}" '
        f'fill="none" stroke="url(#wireGrad)" stroke-width="1.0" stroke-linecap="round"/>'
    )
    # Molten solder starting to pool around pin
    parts.append(
        f'    <path d="M {x2-2.6:.2f},{pad_y+0.4:.2f} Q {x2:.2f},{pad_y-2.4:.2f} {x2+2.6:.2f},{pad_y+0.4:.2f} '
        f'A 2.6 1.15 0 0 1 {x2-2.6:.2f},{pad_y+0.4:.2f} Z" fill="url(#solderShiny)" stroke="#1E293B" stroke-width="0.34"/>'
    )
    parts.append(draw_iron(x2 + 1.65, pad_y - 0.3))

    # --- STEP 3: Continue heating 1 sec ---
    x3 = xs[2]
    parts.append(draw_pad(x3, pad_y))
    parts.append(draw_perfect_fillet(x3, pad_y))
    parts.append(draw_iron(x3 + 2.3, pad_y - 1.0))

    # --- STEP 4: Let cool, don't blow ---
    x4 = xs[3]
    parts.append(draw_pad(x4, pad_y))
    parts.append(draw_perfect_fillet(x4, pad_y))

    # Numbered step badges (1..4) drawn LAST so they are always cleanly on top!
    for idx, cx in enumerate(xs, start=1):
        bx = cx - 9.8 if idx == 2 else cx - 8.2
        by = offset_y + 9.2
        parts.append(f'    <circle cx="{bx:.2f}" cy="{by:.2f}" r="3.4" fill="#542282" stroke="#FFFFFF" stroke-width="0.45"/>')
        parts.append(
            f'    <text x="{bx:.2f}" y="{by + 1.36:.2f}" text-anchor="middle" '
            f'fill="#FFFFFF" font-family="Titillium Web" font-weight="bold" font-size="3.9">{idx}</text>'
        )

    # Step captions on purple PCB
    captions = [
        ("Pad &amp; Beinchen", "erhitzen", "1–2 Sek."),
        ("Lötzinn an", "heiße Stelle", "zugeben"),
        ("Zinn weg,", "kurz halten", "1 Sek."),
        ("Abkühlen", "lassen", "Nicht pusten!"),
    ]
    for cx, (l1, l2, l3) in zip(xs, captions):
        parts.append(
            f'    <text x="{cx:.2f}" y="{pcb_y+6.8:.2f}" text-anchor="middle" fill="#FFFFFF" '
            f'font-family="Titillium Web" font-weight="bold" font-size="2.55">{l1}</text>'
        )
        parts.append(
            f'    <text x="{cx:.2f}" y="{pcb_y+9.8:.2f}" text-anchor="middle" fill="#FFFFFF" '
            f'font-family="Titillium Web" font-weight="bold" font-size="2.55">{l2}</text>'
        )
        parts.append(
            f'    <text x="{cx:.2f}" y="{pcb_y+12.8:.2f}" text-anchor="middle" fill="#FFD166" '
            f'font-family="Titillium Web" font-style="italic" font-weight="bold" font-size="2.35">{l3}</text>'
        )

    # Maintenance tip banner below PCB strip
    tip_y = pcb_y + pcb_h + 2.4
    parts.append(
        f'    <rect x="8.0" y="{tip_y:.2f}" width="128.0" height="6.8" rx="1.5" '
        f'fill="#FEF3C7" stroke="#F59E0B" stroke-width="0.35"/>'
    )
    parts.append(
        f'    <text x="72.0" y="{tip_y+2.5:.2f}" text-anchor="middle" fill="#92400E" '
        f'font-family="Titillium Web" font-weight="bold" font-size="2.35">'
        f'Profi-Tipp: Lötspitze vor dem Start &amp; alle paar Lötstellen am Schwamm abstreifen</text>'
    )
    parts.append(
        f'    <text x="72.0" y="{tip_y+5.2:.2f}" text-anchor="middle" fill="#92400E" '
        f'font-family="Titillium Web" font-size="2.25">'
        f'und ganz dünn verzinnen – so fließt die Wärme sofort!</text>'
    )

    parts.append("  </g>")
    return "\n".join(parts)


def build_joints_check_content(offset_y: float = 0.0) -> str:
    """Render the 6-joint quality check strip."""
    pcb_y = offset_y + 14.0
    pcb_h = 17.5
    pad_y = pcb_y + 2.6
    xs = [19.5, 40.0, 60.5, 81.0, 101.5, 123.5]

    parts = ['  <g id="Section-Joints-Check">']

    # PCB strip background
    parts.append(
        f'    <rect x="8.0" y="{pcb_y:.2f}" width="128.0" height="{pcb_h:.2f}" rx="2.0" '
        f'fill="url(#pcbGrad)" stroke="#371357" stroke-width="0.45"/>'
    )
    parts.append(
        f'    <line x1="9.5" y1="{pcb_y+0.4:.2f}" x2="134.5" y2="{pcb_y+0.4:.2f}" '
        f'stroke="#A855F7" stroke-width="0.35" opacity="0.45"/>'
    )

    # 1. PERFECT!
    x1 = xs[0]
    parts.append(f'    <circle cx="{x1:.2f}" cy="{pad_y-3.5:.2f}" r="8.2" fill="url(#perfectGlow)"/>')
    parts.append(draw_pad(x1, pad_y))
    parts.append(draw_perfect_fillet(x1, pad_y))
    # Green check badge
    parts.append(f'    <circle cx="{x1:.2f}" cy="{offset_y+4.2:.2f}" r="2.7" fill="#16A34A"/>')
    parts.append(f'    <path d="M {x1-1.2:.2f},{offset_y+4.2:.2f} L {x1-0.3:.2f},{offset_y+5.1:.2f} L {x1+1.4:.2f},{offset_y+3.2:.2f}" fill="none" stroke="#FFFFFF" stroke-width="0.65" stroke-linecap="round" stroke-linejoin="round"/>')

    # 2. TOO MUCH SOLDER (ball)
    x2 = xs[1]
    parts.append(draw_pad(x2, pad_y))
    parts.append(f'    <circle cx="{x2:.2f}" cy="{pad_y-2.6:.2f}" r="4.8" fill="url(#solderShiny)" stroke="#1E293B" stroke-width="0.40"/>')
    parts.append(f'    <ellipse cx="{x2-1.5:.2f}" cy="{pad_y-4.5:.2f}" rx="1.4" ry="0.9" fill="#FFFFFF" opacity="0.65" transform="rotate(-25 {x2-1.5:.2f} {pad_y-4.5:.2f})"/>')

    # 3. NOT ENOUGH SOLDER
    x3 = xs[2]
    parts.append(draw_pad(x3, pad_y))
    parts.append(draw_pin(x3, pad_y, 6.2))
    parts.append(
        f'    <path d="M {x3-2.7:.2f},{pad_y+0.3:.2f} Q {x3-1.4:.2f},{pad_y-1.6:.2f} {x3-1.35:.2f},{pad_y-2.2:.2f} '
        f'L {x3+1.35:.2f},{pad_y-2.2:.2f} Q {x3+1.4:.2f},{pad_y-1.6:.2f} {x3+2.7:.2f},{pad_y+0.3:.2f} '
        f'A 2.7 1.05 0 0 1 {x3-2.7:.2f},{pad_y+0.3:.2f} Z" fill="url(#solderShiny)" stroke="#1E293B" stroke-width="0.34"/>'
    )

    # 4. COLD JOINT (bulging dull lump not wetting pad)
    x4 = xs[3]
    parts.append(draw_pad(x4, pad_y))
    parts.append(
        f'    <path d="M {x4-3.1:.2f},{pad_y-0.2:.2f} C {x4-4.2:.2f},{pad_y-2.8:.2f} {x4-2.8:.2f},{pad_y-5.0:.2f} {x4:.2f},{pad_y-5.0:.2f} '
        f'C {x4+2.8:.2f},{pad_y-5.0:.2f} {x4+4.2:.2f},{pad_y-2.8:.2f} {x4+3.1:.2f},{pad_y-0.2:.2f} '
        f'Q {x4:.2f},{pad_y+0.9:.2f} {x4-3.1:.2f},{pad_y-0.2:.2f} Z" fill="url(#solderDull)" stroke="#1E293B" stroke-width="0.40"/>'
    )
    parts.append(f'    <ellipse cx="{x4:.2f}" cy="{pad_y-5.2:.2f}" rx="1.35" ry="0.58" fill="#CBD5E1" stroke="#1E293B" stroke-width="0.36"/>')

    # 5. TOO MUCH HEAT (burnt pad & dark dull solder)
    x5 = xs[4]
    # Scorched dark halo on PCB
    parts.append(f'    <ellipse cx="{x5:.2f}" cy="{pad_y+0.2:.2f}" rx="5.6" ry="2.5" fill="#0F172A" opacity="0.65"/>')
    parts.append(
        f'    <path d="M {x5-4.0:.2f},{pad_y+0.3:.2f} Q {x5-1.7:.2f},{pad_y-1.6:.2f} {x5-1.35:.2f},{pad_y-5.2:.2f} '
        f'L {x5+1.35:.2f},{pad_y-5.2:.2f} Q {x5+1.7:.2f},{pad_y-1.6:.2f} {x5+4.0:.2f},{pad_y+0.3:.2f} '
        f'A 4.0 1.7 0 0 1 {x5-4.0:.2f},{pad_y+0.3:.2f} Z" fill="url(#solderBurnt)" stroke="#090D16" stroke-width="0.40"/>'
    )
    parts.append(f'    <ellipse cx="{x5:.2f}" cy="{pad_y-5.4:.2f}" rx="1.35" ry="0.60" fill="#64748B" stroke="#090D16" stroke-width="0.36"/>')

    # 6. SHORT / BRIDGE (two pins fused together)
    x6a, x6b = xs[5] - 3.9, xs[5] + 3.9
    parts.append(draw_pad(x6a, pad_y))
    parts.append(draw_pad(x6b, pad_y))
    parts.append(
        f'    <path d="M {x6a-3.6:.2f},{pad_y+0.3:.2f} Q {x6a-1.6:.2f},{pad_y-1.5:.2f} {x6a-1.3:.2f},{pad_y-5.0:.2f} '
        f'L {x6a+1.3:.2f},{pad_y-5.0:.2f} Q {xs[5]:.2f},{pad_y-2.1:.2f} {x6b-1.3:.2f},{pad_y-5.0:.2f} '
        f'L {x6b+1.3:.2f},{pad_y-5.0:.2f} Q {x6b+1.6:.2f},{pad_y-1.5:.2f} {x6b+3.6:.2f},{pad_y+0.3:.2f} '
        f'Q {xs[5]:.2f},{pad_y+1.8:.2f} {x6a-3.6:.2f},{pad_y+0.3:.2f} Z" '
        f'fill="url(#solderShiny)" stroke="#1E293B" stroke-width="0.40" stroke-linejoin="round"/>'
    )
    parts.append(f'    <ellipse cx="{x6a:.2f}" cy="{pad_y-5.2:.2f}" rx="1.3" ry="0.58" fill="#E2E8F0" stroke="#1E293B" stroke-width="0.35"/>')
    parts.append(f'    <ellipse cx="{x6b:.2f}" cy="{pad_y-5.2:.2f}" rx="1.3" ry="0.58" fill="#E2E8F0" stroke="#1E293B" stroke-width="0.35"/>')

    # Red X badges above the 5 bad joints
    for cx in xs[1:]:
        cy = offset_y + 4.2
        parts.append(f'    <circle cx="{cx:.2f}" cy="{cy:.2f}" r="2.3" fill="#DC2626"/>')
        parts.append(f'    <path d="M {cx-0.95:.2f},{cy-0.95:.2f} L {cx+0.95:.2f},{cy+0.95:.2f} M {cx+0.95:.2f},{cy-0.95:.2f} L {cx-0.95:.2f},{cy+0.95:.2f}" stroke="#FFFFFF" stroke-width="0.60" stroke-linecap="round"/>')

    # Labels under each joint
    labels = [
        ("Perfekt!",   "Glänzender", "Vulkan",     "#86EFAC"),
        ("Zu viel",    "Lötzinn",    "(Kugel)",    "#FFFFFF"),
        ("Zu wenig",   "Lötzinn",    "",           "#FFFFFF"),
        ("Kalte",      "Lötstelle",  "(matt)",     "#FFFFFF"),
        ("Zu heiß",    "verbrannt",  "",           "#FFFFFF"),
        ("Kurzschluss","(Brücke)",   "",           "#FCA5A5"),
    ]
    for cx, (l1, l2, l3, col) in zip(xs, labels):
        parts.append(
            f'    <text x="{cx:.2f}" y="{pcb_y+7.8:.2f}" text-anchor="middle" fill="{col}" '
            f'font-family="Titillium Web" font-weight="bold" font-size="2.55">{l1}</text>'
        )
        if l2:
            parts.append(
                f'    <text x="{cx:.2f}" y="{pcb_y+10.8:.2f}" text-anchor="middle" fill="#E2E8F0" '
                f'font-family="Titillium Web" font-weight="bold" font-size="2.25">{l2}</text>'
            )
        if l3:
            parts.append(
                f'    <text x="{cx:.2f}" y="{pcb_y+13.6:.2f}" text-anchor="middle" fill="#CBD5E1" '
                f'font-family="Titillium Web" font-size="2.10">{l3}</text>'
            )

    parts.append("  </g>")
    return "\n".join(parts)


def wrap_svg(w: float, h: float, title: str, side_label: str, inner: str) -> str:
    return f'''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="{w:.1f}mm" height="{h:.1f}mm" viewBox="0 0 {w:.1f} {h:.1f}">
  <title>{title}</title>
{SHARED_DEFS}
  <defs>
    <clipPath id="cardClip">
      <rect x="0.8" y="0.8" width="{w-1.6:.1f}" height="{h-1.6:.1f}" rx="2.7"/>
    </clipPath>
  </defs>
  <g id="Background">
    <rect x="0.5" y="0.5" width="{w-1.0:.1f}" height="{h-1.0:.1f}" rx="3.0" fill="#FFFFFF"/>
  </g>
  <g id="Content" clip-path="url(#cardClip)">
    <g id="Side-Title">
      <text x="4.6" y="{h/2 + 1.18:.1f}" text-anchor="middle" fill="#542282"
            font-family="Titillium Web" font-weight="bold" font-size="3.4"
            transform="rotate(-90 4.6 {h/2:.1f})">{side_label}</text>
    </g>
{inner}
  </g>
  <g id="Card-Border">
    <rect x="0.5" y="0.5" width="{w-1.0:.1f}" height="{h-1.0:.1f}" rx="3.0" fill="none" stroke="#CBD5E1" stroke-width="0.6"/>
  </g>
</svg>
'''


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    # 1. Complete combined guide (140 x 84 mm)
    full_inner = build_4steps_content(offset_y=2.0) + "\n" + build_joints_check_content(offset_y=47.5)
    (OUT_DIR / "soldering_guide_full.svg").write_text(
        wrap_svg(140.0, 83.0, "Tiny Arc Buddy - Lötanleitung (Komplett)", "SO LÖTEST DU WIE EIN PROFI", full_inner),
        encoding="utf-8",
    )

    # 2. Split: 4 steps only (140 x 47 mm)
    (OUT_DIR / "soldering_4steps.svg").write_text(
        wrap_svg(140.0, 47.0, "Tiny Arc Buddy - 4 Schritte beim Löten", "4 SCHRITTE", build_4steps_content(offset_y=2.0)),
        encoding="utf-8",
    )

    # 3. Split: 6 solder joints check only (140 x 36 mm)
    (OUT_DIR / "soldering_joints_check.svg").write_text(
        wrap_svg(140.0, 36.0, "Tiny Arc Buddy - Lötstellen-Check", "LÖT-CHECK", build_joints_check_content(offset_y=2.0)),
        encoding="utf-8",
    )

    # Append soldering guides into preview.html if not already present
    preview_path = OUT_DIR / "preview.html"
    if preview_path.exists():
        html = preview_path.read_text(encoding="utf-8")
        if "soldering_guide_full.svg" not in html:
            section = '''
  <h2>Lötanleitung (Tiny-Arc-Buddy-Stil, Illustrator-ready)</h2>
  <div class="grid" style="grid-template-columns: repeat(auto-fill, minmax(360px, 1fr));">
    <div class="card"><img src="soldering_guide_full.svg" alt="Lötanleitung Komplett" style="height:240px;"/><p>Lötanleitung Komplett (140 x 83 mm)</p></div>
    <div class="card"><img src="soldering_4steps.svg" alt="4 Lötschritte" style="height:180px;"/><p>4 Lötschritte + Tipp (140 x 47 mm)</p></div>
    <div class="card"><img src="soldering_joints_check.svg" alt="Lötstellen-Check" style="height:160px;"/><p>Lötstellen-Check: 6 Profile (140 x 36 mm)</p></div>
  </div>
</body>'''
            html = html.replace("</body>", section)
            preview_path.write_text(html, encoding="utf-8")

    print("Generated soldering_guide_full.svg, soldering_4steps.svg, soldering_joints_check.svg")


if __name__ == "__main__":
    main()
