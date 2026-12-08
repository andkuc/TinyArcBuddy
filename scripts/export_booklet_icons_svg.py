#!/usr/bin/env python3
"""
Tiny Arc Buddy - Cohesive Vector Icon Kit for A5 Booklet (Adobe InDesign 2027)
Generates 16 clean, print-ready, PDF/X-4-safe vector icons in:
  docs/booklet-svgs/icons/icon_*.svg

All icons use a crisp 20 x 20 mm viewBox, matching the Tiny Arc Buddy Deep Purple
(#542282), Warm Gold (#F59E0B), Emerald (#15803D), and Slate (#334155) palette.
Uses strictly Arial/bold (or pure vector paths) so Adobe InDesign PDF export
never reports missing fonts.
"""

import pathlib

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT_DIR = REPO_ROOT / "docs" / "booklet-svgs" / "icons"


def wrap_icon(body: str, bg_fill: str = "#F5F0FA", bg_stroke: str = "#D8B4FE") -> str:
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<svg xmlns="http://www.w3.org/2000/svg" width="20mm" height="20mm" viewBox="0 0 20 20">\n'
        '  <g id="Background">\n'
        f'    <rect x="0.8" y="0.8" width="18.4" height="18.4" rx="4.2" fill="{bg_fill}" stroke="{bg_stroke}" stroke-width="0.6"/>\n'
        '  </g>\n'
        '  <g id="Icon">\n'
        f'{body}\n'
        '  </g>\n'
        '</svg>\n'
    )


ICONS = {
    # 1. Soldering iron + solder wire
    "icon_soldering_iron.svg": wrap_icon('''    <!-- Soldering iron angled diagonally -->
    <g transform="translate(10,10) rotate(-42)">
      <!-- Handle -->
      <rect x="-1.6" y="1.0" width="3.2" height="6.8" rx="1.2" fill="#542282" stroke="#371357" stroke-width="0.45"/>
      <rect x="-1.6" y="2.2" width="3.2" height="1.1" fill="#F59E0B"/>
      <!-- Metal barrel -->
      <rect x="-0.85" y="-4.6" width="1.7" height="5.6" fill="#CBD5E1" stroke="#475569" stroke-width="0.4"/>
      <!-- Hot tip -->
      <polygon points="-0.85,-4.6 0.85,-4.6 0,-7.8" fill="#94A3B8" stroke="#334155" stroke-width="0.4"/>
      <!-- Tip glow -->
      <circle cx="0" cy="-7.6" r="1.2" fill="#F59E0B" opacity="0.55"/>
    </g>
    <!-- Small silver solder drop -->
    <path d="M 3.2 16.0 C 3.2 14.3 5.2 14.3 5.2 16.0 Z" fill="#94A3B8" stroke="#334155" stroke-width="0.4"/>''',
        bg_fill="#FEF3C7", bg_stroke="#F59E0B"),

    # 2. Soldering sponge / brass wool cleaner
    "icon_sponge.svg": wrap_icon('''    <!-- Brass wool / sponge holder tray -->
    <rect x="3.4" y="11.2" width="13.2" height="4.8" rx="1.2" fill="#475569" stroke="#1E293B" stroke-width="0.45"/>
    <!-- Yellow moist sponge / brass dome -->
    <path d="M 4.4 11.2 C 4.4 6.2 15.6 6.2 15.6 11.2 Z" fill="#FCD34D" stroke="#B45309" stroke-width="0.45"/>
    <!-- Sponge pores / brass curls -->
    <circle cx="7.4" cy="9.2" r="0.65" fill="#B45309" opacity="0.6"/>
    <circle cx="10.2" cy="8.1" r="0.75" fill="#B45309" opacity="0.6"/>
    <circle cx="12.8" cy="9.4" r="0.6" fill="#B45309" opacity="0.6"/>
    <circle cx="9.2" cy="10.0" r="0.5" fill="#B45309" opacity="0.55"/>
    <!-- Sparkle lines -->
    <line x1="10.0" y1="3.4" x2="10.0" y2="5.0" stroke="#F59E0B" stroke-width="0.65" stroke-linecap="round"/>
    <line x1="6.4" y1="4.4" x2="7.3" y2="5.6" stroke="#F59E0B" stroke-width="0.65" stroke-linecap="round"/>
    <line x1="13.6" y1="4.4" x2="12.7" y2="5.6" stroke="#F59E0B" stroke-width="0.65" stroke-linecap="round"/>''',
        bg_fill="#FEF3C7", bg_stroke="#F59E0B"),

    # 3. Color-neutral 5-step resistor bending gauge (Step 2 highlighted in gold)
    "icon_bending_gauge.svg": wrap_icon('''    <!-- Neutral grey 5-step bar gauge silhouette -->
    <polygon points="2.5,8.4 5.5,8.4 5.5,7.4 8.5,7.4 8.5,6.4 11.5,6.4 11.5,5.4 14.5,5.4 14.5,4.4 17.5,4.4 17.5,15.6 14.5,15.6 14.5,14.6 11.5,14.6 11.5,13.6 8.5,13.6 8.5,12.6 5.5,12.6 5.5,11.6 2.5,11.6"
             fill="#64748B" stroke="#1E293B" stroke-width="0.48" stroke-linejoin="round"/>
    <!-- Center channel -->
    <rect x="3.1" y="9.1" width="13.8" height="1.8" rx="0.4" fill="#334155"/>
    <!-- Step 2 gold highlight -->
    <rect x="5.3" y="7.1" width="3.4" height="5.8" rx="0.6" fill="#F59E0B" fill-opacity="0.35" stroke="#F59E0B" stroke-width="0.65"/>
    <!-- Vertical resistor sitting in Step 2 -->
    <line x1="7.0" y1="3.4" x2="7.0" y2="16.6" stroke="#E2E8F0" stroke-width="0.8" stroke-linecap="round"/>
    <rect x="6.0" y="7.8" width="2.0" height="4.4" rx="0.6" fill="#7DD3FC" stroke="#0369A1" stroke-width="0.35"/>
    <rect x="6.05" y="8.8" width="1.9" height="0.5" fill="#9A3412"/>
    <rect x="6.05" y="9.7" width="1.9" height="0.5" fill="#09090B"/>
    <rect x="6.05" y="10.6" width="1.9" height="0.5" fill="#EF4444"/>''',
        bg_fill="#F1F5F9", bg_stroke="#94A3B8"),

    # 3b. Light-blue silicone soldering mat (Hellblaue Lötmatte!)
    "icon_soldering_mat.svg": wrap_icon('''    <!-- Light-blue silicone soldering mat -->
    <rect x="2.4" y="4.2" width="15.2" height="11.6" rx="1.4" fill="#38BDF8" stroke="#0284C7" stroke-width="0.55"/>
    <!-- Molded top component pockets -->
    <rect x="3.5" y="5.2" width="2.6" height="2.2" rx="0.4" fill="#7DD3FC" stroke="#0284C7" stroke-width="0.35"/>
    <rect x="6.7" y="5.2" width="2.6" height="2.2" rx="0.4" fill="#7DD3FC" stroke="#0284C7" stroke-width="0.35"/>
    <rect x="9.9" y="5.2" width="2.6" height="2.2" rx="0.4" fill="#7DD3FC" stroke="#0284C7" stroke-width="0.35"/>
    <rect x="13.1" y="5.2" width="3.4" height="2.2" rx="0.4" fill="#7DD3FC" stroke="#0284C7" stroke-width="0.35"/>
    <!-- Central work pad area -->
    <rect x="3.5" y="8.2" width="9.0" height="5.2" rx="0.5" fill="#BAE6FD" stroke="#0284C7" stroke-width="0.32"/>
    <!-- Side screw / parts tray -->
    <rect x="13.1" y="8.2" width="3.4" height="5.2" rx="0.4" fill="#7DD3FC" stroke="#0284C7" stroke-width="0.35"/>
    <circle cx="14.8" cy="9.7" r="0.6" fill="#0284C7" opacity="0.45"/>
    <circle cx="14.8" cy="11.8" r="0.6" fill="#0284C7" opacity="0.45"/>
    <!-- Ruler ticks along bottom edge -->
    <g stroke="#0369A1" stroke-width="0.35" stroke-linecap="round">
      <line x1="4.0" y1="14.2" x2="4.0" y2="15.2"/>
      <line x1="6.0" y1="14.5" x2="6.0" y2="15.2"/>
      <line x1="8.0" y1="14.2" x2="8.0" y2="15.2"/>
      <line x1="10.0" y1="14.5" x2="10.0" y2="15.2"/>
      <line x1="12.0" y1="14.2" x2="12.0" y2="15.2"/>
      <line x1="14.0" y1="14.5" x2="14.0" y2="15.2"/>
      <line x1="16.0" y1="14.2" x2="16.0" y2="15.2"/>
    </g>''',
        bg_fill="#E0F2FE", bg_stroke="#38BDF8"),

    # 4. Electronic flush cutter (Seitenschneider)
    "icon_flush_cutter.svg": wrap_icon('''    <!-- Steel jaws -->
    <path d="M 9.6 9.5 L 7.2 4.0 C 8.4 3.4 9.8 4.4 10.0 6.8 Z" fill="#CBD5E1" stroke="#334155" stroke-width="0.45" stroke-linejoin="round"/>
    <path d="M 10.4 9.5 L 12.8 4.0 C 11.6 3.4 10.2 4.4 10.0 6.8 Z" fill="#94A3B8" stroke="#334155" stroke-width="0.45" stroke-linejoin="round"/>
    <!-- Pivot bolt -->
    <circle cx="10.0" cy="9.4" r="1.2" fill="#475569" stroke="#1E293B" stroke-width="0.4"/>
    <!-- Curved handles -->
    <path d="M 9.2 10.2 C 7.0 11.8 5.6 14.0 5.4 16.6" fill="none" stroke="#542282" stroke-width="2.1" stroke-linecap="round"/>
    <path d="M 10.8 10.2 C 13.0 11.8 14.4 14.0 14.6 16.6" fill="none" stroke="#542282" stroke-width="2.1" stroke-linecap="round"/>
    <!-- Small wire being snipped -->
    <line x1="7.2" y1="3.4" x2="12.8" y2="3.4" stroke="#F59E0B" stroke-width="0.65" stroke-dasharray="1.6 0.9"/>''',
        bg_fill="#F5F0FA", bg_stroke="#C4B5FD"),

    # 5. Tiny Arc Buddy Kit Box
    "icon_kit_box.svg": wrap_icon('''    <!-- Box base -->
    <rect x="3.5" y="7.4" width="13.0" height="8.6" rx="1.4" fill="#542282" stroke="#371357" stroke-width="0.5"/>
    <!-- Box lid -->
    <rect x="2.8" y="4.8" width="14.4" height="3.2" rx="1.0" fill="#7C3AED" stroke="#371357" stroke-width="0.5"/>
    <!-- Gold latch & emblem -->
    <rect x="8.6" y="7.2" width="2.8" height="2.2" rx="0.5" fill="#F59E0B" stroke="#92400E" stroke-width="0.35"/>
    <!-- Mini OLED & buttons emblem on box front -->
    <rect x="6.4" y="10.6" width="7.2" height="3.6" rx="0.6" fill="#0F172A" stroke="#F59E0B" stroke-width="0.35"/>
    <circle cx="8.2" cy="12.4" r="0.6" fill="#38BDF8"/>
    <circle cx="10.0" cy="12.4" r="0.6" fill="#F59E0B"/>
    <circle cx="11.8" cy="12.4" r="0.6" fill="#22C55E"/>''',
        bg_fill="#F5F0FA", bg_stroke="#C4B5FD"),

    # 6. Lead Engineer (Chef-Ingenieurin: friendly smiling girl portrait!)
    "icon_engineer.svg": wrap_icon('''    <!-- Soft circular portrait backdrop -->
    <circle cx="10.0" cy="10.0" r="8.0" fill="#FEF3C7" stroke="#F59E0B" stroke-width="0.5"/>
    <!-- Back hair / ponytail -->
    <ellipse cx="14.9" cy="9.2" rx="2.1" ry="3.0" transform="rotate(18 14.9 9.2)" fill="#78350F"/>
    <circle cx="10.0" cy="8.6" r="4.8" fill="#78350F"/>
    <!-- Shoulders / purple hoodie -->
    <path d="M 4.4 16.8 C 4.8 13.8 7.0 13.0 10.0 13.0 C 13.0 13.0 15.2 13.8 15.6 16.8 Z" fill="#542282"/>
    <!-- Neck -->
    <rect x="8.8" y="12.0" width="2.4" height="1.8" rx="0.8" fill="#FDBA8C"/>
    <!-- Face -->
    <circle cx="10.0" cy="9.2" r="3.9" fill="#FED7AA" stroke="#C2784A" stroke-width="0.25"/>
    <!-- Front hair bangs -->
    <path d="M 6.1 8.8 C 6.4 5.8 8.6 5.0 10.2 5.2 C 12.2 5.4 13.7 6.6 13.9 8.8 C 12.7 7.5 11.2 7.1 9.6 7.4 C 8.0 7.6 6.9 8.1 6.1 8.8 Z" fill="#78350F"/>
    <!-- Rosy cheeks -->
    <circle cx="7.7" cy="10.2" r="0.65" fill="#FB7185" opacity="0.45"/>
    <circle cx="12.3" cy="10.2" r="0.65" fill="#FB7185" opacity="0.45"/>
    <!-- Friendly sparkling eyes -->
    <circle cx="8.5" cy="9.1" r="0.58" fill="#1E293B"/>
    <circle cx="11.5" cy="9.1" r="0.58" fill="#1E293B"/>
    <circle cx="8.7" cy="8.9" r="0.2" fill="#FFFFFF"/>
    <circle cx="11.7" cy="8.9" r="0.2" fill="#FFFFFF"/>
    <!-- Warm big smile -->
    <path d="M 8.3 10.7 Q 10.0 12.2 11.7 10.7" fill="none" stroke="#9A3412" stroke-width="0.6" stroke-linecap="round"/>
    <!-- Tiny gold star badge on hoodie -->
    <circle cx="10.0" cy="15.1" r="0.7" fill="#F59E0B"/>''',
        bg_fill="#FFFBEB", bg_stroke="#F59E0B"),

    # 7. HTL Tutor / Senior Advisor (friendly smiling older mentor portrait with glasses!)
    "icon_tutor.svg": wrap_icon('''    <!-- Soft circular portrait backdrop -->
    <circle cx="10.0" cy="10.0" r="8.0" fill="#EDE9FE" stroke="#7C3AED" stroke-width="0.5"/>
    <!-- Shoulder-length dark auburn hair back -->
    <path d="M 5.0 9.6 C 4.8 5.2 7.2 3.8 10.0 3.8 C 12.8 3.8 15.2 5.2 15.0 9.6 L 15.2 13.6 C 14.0 14.2 6.0 14.2 4.8 13.6 Z" fill="#451A03"/>
    <!-- Shoulders / HTL blazer -->
    <path d="M 4.4 16.8 C 4.8 13.8 7.0 13.0 10.0 13.0 C 13.0 13.0 15.2 13.8 15.6 16.8 Z" fill="#0F766E"/>
    <polygon points="8.6,13.1 10.0,15.4 11.4,13.1" fill="#F8FAFC"/>
    <!-- Neck -->
    <rect x="8.8" y="12.0" width="2.4" height="1.8" rx="0.8" fill="#F5C6A5"/>
    <!-- Face -->
    <circle cx="10.0" cy="9.2" r="3.9" fill="#FDE2CC" stroke="#C2784A" stroke-width="0.25"/>
    <!-- Side-swept bangs -->
    <path d="M 6.1 8.6 C 6.5 5.4 9.0 4.9 10.8 5.2 C 12.6 5.5 13.8 6.8 13.9 8.6 C 12.6 7.0 10.4 6.6 8.3 7.4 C 7.2 7.8 6.5 8.2 6.1 8.6 Z" fill="#451A03"/>
    <!-- Rosy cheeks -->
    <circle cx="7.7" cy="10.3" r="0.65" fill="#FB7185" opacity="0.42"/>
    <circle cx="12.3" cy="10.3" r="0.65" fill="#FB7185" opacity="0.42"/>
    <!-- Stylish round mentor glasses -->
    <circle cx="8.4" cy="9.2" r="1.2" fill="#FFFFFF" fill-opacity="0.3" stroke="#542282" stroke-width="0.45"/>
    <circle cx="11.6" cy="9.2" r="1.2" fill="#FFFFFF" fill-opacity="0.3" stroke="#542282" stroke-width="0.45"/>
    <line x1="9.6" y1="9.2" x2="10.4" y2="9.2" stroke="#542282" stroke-width="0.45"/>
    <!-- Friendly eyes inside glasses -->
    <circle cx="8.4" cy="9.2" r="0.48" fill="#1E293B"/>
    <circle cx="11.6" cy="9.2" r="0.48" fill="#1E293B"/>
    <!-- Warm confident smile -->
    <path d="M 8.4 10.8 Q 10.0 12.2 11.6 10.8" fill="none" stroke="#9A3412" stroke-width="0.6" stroke-linecap="round"/>''',
        bg_fill="#F5F0FA", bg_stroke="#A78BFA"),

    # 8. Lightbulb ("Wofür ist das?" learning boxes!)
    "icon_lightbulb.svg": wrap_icon('''    <!-- Rays -->
    <line x1="10.0" y1="2.2" x2="10.0" y2="3.7" stroke="#F59E0B" stroke-width="0.8" stroke-linecap="round"/>
    <line x1="4.4" y1="4.5" x2="5.5" y2="5.6" stroke="#F59E0B" stroke-width="0.8" stroke-linecap="round"/>
    <line x1="15.6" y1="4.5" x2="14.5" y2="5.6" stroke="#F59E0B" stroke-width="0.8" stroke-linecap="round"/>
    <line x1="2.8" y1="9.2" x2="4.3" y2="9.2" stroke="#F59E0B" stroke-width="0.8" stroke-linecap="round"/>
    <line x1="17.2" y1="9.2" x2="15.7" y2="9.2" stroke="#F59E0B" stroke-width="0.8" stroke-linecap="round"/>
    <!-- Bulb glass -->
    <path d="M 10.0 4.6 C 7.2 4.6 5.4 6.6 5.4 9.0 C 5.4 10.8 6.5 11.9 7.3 13.2 L 7.5 14.1 L 12.5 14.1 L 12.7 13.2 C 13.5 11.9 14.6 10.8 14.6 9.0 C 14.6 6.6 12.8 4.6 10.0 4.6 Z"
          fill="#FDE047" stroke="#B45309" stroke-width="0.55"/>
    <!-- Filament -->
    <path d="M 8.6 11.6 L 9.3 8.8 L 10.0 10.2 L 10.7 8.8 L 11.4 11.6" fill="none" stroke="#B45309" stroke-width="0.55" stroke-linejoin="round"/>
    <!-- Screw base -->
    <rect x="7.6" y="14.1" width="4.8" height="2.4" rx="0.6" fill="#64748B" stroke="#334155" stroke-width="0.45"/>
    <line x1="7.8" y1="15.3" x2="12.2" y2="15.3" stroke="#E2E8F0" stroke-width="0.45"/>
    <path d="M 8.6 16.5 L 11.4 16.5 L 10.8 17.5 L 9.2 17.5 Z" fill="#334155"/>''',
        bg_fill="#F5F0FA", bg_stroke="#C4B5FD"),

    # 9. Warning triangle
    "icon_warning.svg": wrap_icon('''    <!-- Red-amber triangle -->
    <polygon points="10.0,3.2 17.0,16.0 3.0,16.0" fill="#FEE2E2" stroke="#DC2626" stroke-width="1.15" stroke-linejoin="round"/>
    <!-- Exclamation mark -->
    <line x1="10.0" y1="7.4" x2="10.0" y2="11.9" stroke="#DC2626" stroke-width="1.5" stroke-linecap="round"/>
    <circle cx="10.0" cy="14.0" r="0.95" fill="#DC2626"/>''',
        bg_fill="#FEF2F2", bg_stroke="#FCA5A5"),

    # 10. Checklist clipboard
    "icon_checklist.svg": wrap_icon('''    <!-- Clipboard body -->
    <rect x="4.2" y="4.2" width="11.6" height="13.2" rx="1.4" fill="#FFFFFF" stroke="#15803D" stroke-width="0.65"/>
    <!-- Top clip -->
    <rect x="7.4" y="2.8" width="5.2" height="2.4" rx="0.8" fill="#15803D"/>
    <!-- 3 checked rows -->
    <polyline points="5.8,7.9 6.6,8.7 8.1,7.0" fill="none" stroke="#15803D" stroke-width="0.85" stroke-linecap="round" stroke-linejoin="round"/>
    <line x1="9.4" y1="8.0" x2="14.0" y2="8.0" stroke="#475569" stroke-width="0.75" stroke-linecap="round"/>
    <polyline points="5.8,11.1 6.6,11.9 8.1,10.2" fill="none" stroke="#15803D" stroke-width="0.85" stroke-linecap="round" stroke-linejoin="round"/>
    <line x1="9.4" y1="11.2" x2="14.0" y2="11.2" stroke="#475569" stroke-width="0.75" stroke-linecap="round"/>
    <polyline points="5.8,14.3 6.6,15.1 8.1,13.4" fill="none" stroke="#15803D" stroke-width="0.85" stroke-linecap="round" stroke-linejoin="round"/>
    <line x1="9.4" y1="14.4" x2="13.0" y2="14.4" stroke="#475569" stroke-width="0.75" stroke-linecap="round"/>''',
        bg_fill="#DCFCE7", bg_stroke="#86EFAC"),

    # 11. 3-second stopwatch (Soldering rule!)
    "icon_stopwatch.svg": wrap_icon('''    <!-- Top crown -->
    <rect x="8.6" y="2.6" width="2.8" height="1.3" rx="0.4" fill="#542282"/>
    <line x1="10.0" y1="3.9" x2="10.0" y2="5.0" stroke="#542282" stroke-width="0.9"/>
    <!-- Watch circle -->
    <circle cx="10.0" cy="11.0" r="6.0" fill="#FFFFFF" stroke="#542282" stroke-width="0.95"/>
    <!-- 3-second highlight arc -->
    <path d="M 10.0 11.0 L 10.0 6.2 A 4.8 4.8 0 0 1 14.8 11.0 Z" fill="#FDE047"/>
    <!-- Hands -->
    <line x1="10.0" y1="11.0" x2="10.0" y2="6.8" stroke="#1E293B" stroke-width="0.85" stroke-linecap="round"/>
    <line x1="10.0" y1="11.0" x2="13.4" y2="11.0" stroke="#EA580C" stroke-width="0.85" stroke-linecap="round"/>
    <circle cx="10.0" cy="11.0" r="0.8" fill="#542282"/>
    <!-- Label 3s -->
    <text x="8.0" y="14.9" text-anchor="middle" fill="#542282" font-family="Titillium Web" font-weight="bold" font-size="3.4">3s</text>''',
        bg_fill="#FEF3C7", bg_stroke="#F59E0B"),

    # 12. Retro Gamepad / Controls
    "icon_gamepad.svg": wrap_icon('''    <!-- Controller body -->
    <rect x="2.8" y="6.2" width="14.4" height="8.2" rx="3.4" fill="#542282" stroke="#371357" stroke-width="0.55"/>
    <!-- D-Pad left -->
    <rect x="5.4" y="8.6" width="1.3" height="3.4" rx="0.25" fill="#F8FAFC"/>
    <rect x="4.35" y="9.65" width="3.4" height="1.3" rx="0.25" fill="#F8FAFC"/>
    <!-- Action buttons right -->
    <circle cx="12.6" cy="11.2" r="1.05" fill="#F59E0B"/>
    <circle cx="14.6" cy="9.4" r="1.05" fill="#22C55E"/>
    <!-- Center start/select -->
    <line x1="9.2" y1="11.6" x2="10.8" y2="11.6" stroke="#C4B5FD" stroke-width="0.8" stroke-linecap="round"/>''',
        bg_fill="#F5F0FA", bg_stroke="#C4B5FD"),

    # 13. Programming </> code icon
    "icon_code.svg": wrap_icon('''    <!-- Dark IDE screen -->
    <rect x="2.6" y="4.2" width="14.8" height="11.6" rx="1.8" fill="#0F172A" stroke="#542282" stroke-width="0.6"/>
    <!-- Window dots -->
    <circle cx="4.5" cy="5.8" r="0.5" fill="#EF4444"/>
    <circle cx="6.0" cy="5.8" r="0.5" fill="#F59E0B"/>
    <circle cx="7.5" cy="5.8" r="0.5" fill="#22C55E"/>
    <!-- </> vector glyphs -->
    <polyline points="7.4,9.2 5.2,11.2 7.4,13.2" fill="none" stroke="#38BDF8" stroke-width="1.15" stroke-linecap="round" stroke-linejoin="round"/>
    <line x1="10.8" y1="8.7" x2="9.2" y2="13.7" stroke="#F59E0B" stroke-width="1.1" stroke-linecap="round"/>
    <polyline points="12.6,9.2 14.8,11.2 12.6,13.2" fill="none" stroke="#38BDF8" stroke-width="1.15" stroke-linecap="round" stroke-linejoin="round"/>''',
        bg_fill="#EDE9FE", bg_stroke="#A78BFA"),

    # 14. Microcontroller Chip (ATtiny85 / Bus systems)
    "icon_chip.svg": wrap_icon('''    <!-- 4 left & 4 right metallic legs -->
    <g stroke="#64748B" stroke-width="1.0" stroke-linecap="round">
      <line x1="3.4" y1="6.4" x2="5.8" y2="6.4"/>
      <line x1="3.4" y1="8.8" x2="5.8" y2="8.8"/>
      <line x1="3.4" y1="11.2" x2="5.8" y2="11.2"/>
      <line x1="3.4" y1="13.6" x2="5.8" y2="13.6"/>
      <line x1="14.2" y1="6.4" x2="16.6" y2="6.4"/>
      <line x1="14.2" y1="8.8" x2="16.6" y2="8.8"/>
      <line x1="14.2" y1="11.2" x2="16.6" y2="11.2"/>
      <line x1="14.2" y1="13.6" x2="16.6" y2="13.6"/>
    </g>
    <!-- DIP-8 package -->
    <rect x="5.8" y="4.2" width="8.4" height="11.6" rx="1.2" fill="#1E293B" stroke="#0F172A" stroke-width="0.5"/>
    <!-- Top notch -->
    <path d="M 8.6 4.2 A 1.4 1.4 0 0 0 11.4 4.2" fill="#94A3B8"/>
    <!-- Inner golden core -->
    <rect x="7.8" y="7.6" width="4.4" height="4.8" rx="0.6" fill="#542282" stroke="#F59E0B" stroke-width="0.55"/>
    <circle cx="10.0" cy="10.0" r="1.0" fill="#F59E0B"/>''',
        bg_fill="#F5F0FA", bg_stroke="#C4B5FD"),

    # 15. Electronics circuit / resistor + LED
    "icon_circuit.svg": wrap_icon('''    <!-- Circuit loop -->
    <rect x="4.0" y="5.0" width="12.0" height="10.0" rx="1.6" fill="none" stroke="#542282" stroke-width="0.85"/>
    <!-- Top resistor symbol -->
    <rect x="7.0" y="3.8" width="6.0" height="2.4" rx="0.6" fill="#7DD3FC" stroke="#0369A1" stroke-width="0.45"/>
    <rect x="8.2" y="3.9" width="0.7" height="2.2" fill="#9A3412"/>
    <rect x="9.6" y="3.9" width="0.7" height="2.2" fill="#09090B"/>
    <rect x="11.0" y="3.9" width="0.7" height="2.2" fill="#EF4444"/>
    <!-- Bottom glowing green LED -->
    <circle cx="10.0" cy="15.0" r="2.2" fill="#22C55E" stroke="#15803D" stroke-width="0.5"/>
    <circle cx="9.4" cy="14.4" r="0.6" fill="#DCFCE7"/>
    <!-- Plus/Minus battery indicator on left -->
    <circle cx="4.0" cy="10.0" r="1.7" fill="#F59E0B" stroke="#92400E" stroke-width="0.4"/>
    <line x1="3.3" y1="10.0" x2="4.7" y2="10.0" stroke="#FFFFFF" stroke-width="0.55"/>
    <line x1="4.0" y1="9.3" x2="4.0" y2="10.7" stroke="#FFFFFF" stroke-width="0.55"/>''',
        bg_fill="#DCFCE7", bg_stroke="#86EFAC"),

    # 16. Trophy / Star medal
    "icon_trophy.svg": wrap_icon('''    <!-- Gold ribbon tails -->
    <polygon points="7.5,12.2 5.4,17.2 8.2,16.0 9.6,17.4 10.0,12.6" fill="#542282"/>
    <polygon points="12.5,12.2 14.6,17.2 11.8,16.0 10.4,17.4 10.0,12.6" fill="#7C3AED"/>
    <!-- Medal circle -->
    <circle cx="10.0" cy="8.8" r="5.0" fill="#F59E0B" stroke="#B45309" stroke-width="0.55"/>
    <circle cx="10.0" cy="8.8" r="3.8" fill="#FDE047"/>
    <!-- Center star -->
    <polygon points="10.0,5.8 10.8,7.7 12.9,7.9 11.3,9.3 11.8,11.3 10.0,10.2 8.2,11.3 8.7,9.3 7.1,7.9 9.2,7.7"
             fill="#B45309"/>''',
        bg_fill="#FEF3C7", bg_stroke="#F59E0B"),

    # 17. Octagonal Stop Sign (Sicherheit geht vor - Page 2)
    "icon_stop_sign.svg": wrap_icon('''    <!-- Classic red octagon -->
    <polygon points="7.2,3.0 12.8,3.0 17.0,7.2 17.0,12.8 12.8,17.0 7.2,17.0 3.0,12.8 3.0,7.2"
             fill="#DC2626" stroke="#FFFFFF" stroke-width="0.9" stroke-linejoin="round"/>
    <polygon points="7.5,3.7 12.5,3.7 16.3,7.5 16.3,12.5 12.5,16.3 7.5,16.3 3.7,12.5 3.7,7.5"
             fill="none" stroke="#FEE2E2" stroke-width="0.35" stroke-linejoin="round"/>
    <!-- Crisp white STOPP label -->
    <text x="10.0" y="11.45" text-anchor="middle" fill="#FFFFFF" font-family="Titillium Web" font-weight="bold" font-size="4.1">STOPP</text>''',
        bg_fill="#FEE2E2", bg_stroke="#EF4444"),

    # 18. Memory / Storage Icon (Das Gedächtnis: Speicher - Page 3)
    "icon_memory.svg": wrap_icon('''    <!-- Stacked memory modules (Flash + SRAM) -->
    <rect x="3.5" y="4.0" width="13.0" height="5.2" rx="1.2" fill="#2563EB" stroke="#1E3A8A" stroke-width="0.45"/>
    <circle cx="5.7" cy="6.6" r="0.85" fill="#93C5FD"/>
    <line x1="7.8" y1="6.6" x2="14.4" y2="6.6" stroke="#FFFFFF" stroke-width="0.85" stroke-linecap="round"/>
    <rect x="3.5" y="10.8" width="13.0" height="5.2" rx="1.2" fill="#15803D" stroke="#14532D" stroke-width="0.45"/>
    <circle cx="5.7" cy="13.4" r="0.85" fill="#86EFAC"/>
    <line x1="7.8" y1="13.4" x2="13.0" y2="13.4" stroke="#FFFFFF" stroke-width="0.85" stroke-linecap="round"/>''',
        bg_fill="#EFF6FF", bg_stroke="#93C5FD"),

    # 19. OLED Display Icon with Cute Arcade Computer (Das Gesicht - Page 3)
    "icon_display.svg": wrap_icon('''    <!-- Blue OLED board + dark screen -->
    <rect x="3.2" y="3.4" width="13.6" height="13.2" rx="1.4" fill="#1D4ED8" stroke="#1E3A8A" stroke-width="0.45"/>
    <rect x="4.5" y="5.6" width="11.0" height="8.8" rx="0.7" fill="#0B0F19"/>
    <!-- Cute mini Tiny Arc Buddy computer inside -->
    <rect x="7.3" y="6.6" width="5.4" height="6.8" rx="0.8" fill="none" stroke="#38BDF8" stroke-width="0.65"/>
    <rect x="8.3" y="7.5" width="3.4" height="2.6" rx="0.3" fill="none" stroke="#38BDF8" stroke-width="0.45"/>
    <circle cx="9.3" cy="8.7" r="0.32" fill="#38BDF8"/>
    <circle cx="10.7" cy="8.7" r="0.32" fill="#38BDF8"/>
    <line x1="8.7" y1="11.8" x2="9.9" y2="11.8" stroke="#38BDF8" stroke-width="0.48"/>
    <line x1="9.3" y1="11.2" x2="9.3" y2="12.4" stroke="#38BDF8" stroke-width="0.48"/>
    <circle cx="11.2" cy="11.6" r="0.38" fill="#38BDF8"/>''',
        bg_fill="#EFF6FF", bg_stroke="#60A5FA"),

    # 20. Senses Icon: Button + Sound Waves + LED (Die Sinne - Page 3)
    "icon_senses.svg": wrap_icon('''    <!-- Speaker cone left -->
    <polygon points="3.5,8.5 6.0,8.5 8.8,6.2 8.8,13.8 6.0,11.5 3.5,11.5" fill="#542282" stroke="#371357" stroke-width="0.4" stroke-linejoin="round"/>
    <!-- Sound waves -->
    <path d="M 10.4 8.2 Q 12.0 10.0 10.4 11.8" fill="none" stroke="#F59E0B" stroke-width="0.85" stroke-linecap="round"/>
    <path d="M 12.0 6.8 Q 14.4 10.0 12.0 13.2" fill="none" stroke="#F59E0B" stroke-width="0.85" stroke-linecap="round"/>
    <!-- Glowing green LED dot top-right -->
    <circle cx="15.2" cy="5.6" r="2.0" fill="#22C55E" stroke="#15803D" stroke-width="0.45"/>
    <circle cx="14.6" cy="5.0" r="0.55" fill="#DCFCE7"/>
    <!-- Tactile button bottom-right -->
    <rect x="13.0" y="12.6" width="4.4" height="4.0" rx="0.8" fill="#334155"/>
    <circle cx="15.2" cy="14.6" r="1.15" fill="#F8FAFC"/>''',
        bg_fill="#FEF3C7", bg_stroke="#F59E0B"),

    # 21. Festive Celebration / Party Popper Icon (Page 15)
    "icon_celebration.svg": wrap_icon('''    <!-- Gold party cone angled up-right -->
    <polygon points="3.6,16.4 6.6,8.4 11.8,13.6" fill="#F59E0B" stroke="#B45309" stroke-width="0.5" stroke-linejoin="round"/>
    <line x1="5.4" y1="12.0" x2="9.0" y2="15.0" stroke="#FEF3C7" stroke-width="0.7"/>
    <line x1="6.4" y1="9.8" x2="10.4" y2="13.8" stroke="#542282" stroke-width="0.65"/>
    <!-- Bursting confetti ribbons & stars -->
    <path d="M 9.6 8.2 Q 11.6 4.8 14.8 4.4" fill="none" stroke="#7C3AED" stroke-width="0.85" stroke-linecap="round"/>
    <path d="M 11.5 10.2 Q 14.6 8.8 16.8 9.8" fill="none" stroke="#EC4899" stroke-width="0.85" stroke-linecap="round"/>
    <path d="M 8.2 6.8 Q 8.4 4.2 10.0 3.0" fill="none" stroke="#22C55E" stroke-width="0.8" stroke-linecap="round"/>
    <!-- Sparkle stars & dots -->
    <polygon points="15.0,6.2 15.5,7.3 16.7,7.4 15.8,8.2 16.0,9.4 15.0,8.8 14.0,9.4 14.2,8.2 13.3,7.4 14.5,7.3" fill="#F59E0B"/>
    <circle cx="12.6" cy="3.8" r="0.8" fill="#EC4899"/>
    <circle cx="16.2" cy="12.4" r="0.8" fill="#38BDF8"/>
    <circle cx="13.2" cy="12.6" r="0.65" fill="#22C55E"/>''',
        bg_fill="#FEF3C7", bg_stroke="#F59E0B"),

    # 22. Glossary / Good-to-know Book Icon (Page 15)
    "icon_glossary.svg": wrap_icon('''    <!-- Open STEM reference book -->
    <path d="M 3.2 5.4 C 5.6 4.6 8.2 5.0 10.0 6.2 C 11.8 5.0 14.4 4.6 16.8 5.4 L 16.8 15.2 C 14.4 14.4 11.8 14.8 10.0 16.0 C 8.2 14.8 5.6 14.4 3.2 15.2 Z"
          fill="#FFFFFF" stroke="#542282" stroke-width="0.7" stroke-linejoin="round"/>
    <line x1="10.0" y1="6.2" x2="10.0" y2="16.0" stroke="#542282" stroke-width="0.6"/>
    <!-- Mini text lines inside pages -->
    <line x1="4.8" y1="8.0" x2="8.4" y2="8.4" stroke="#7C3AED" stroke-width="0.65" stroke-linecap="round"/>
    <line x1="4.8" y1="10.3" x2="8.4" y2="10.7" stroke="#94A3B8" stroke-width="0.55" stroke-linecap="round"/>
    <line x1="4.8" y1="12.6" x2="7.6" y2="12.9" stroke="#94A3B8" stroke-width="0.55" stroke-linecap="round"/>
    <line x1="11.6" y1="8.4" x2="15.2" y2="8.0" stroke="#F59E0B" stroke-width="0.65" stroke-linecap="round"/>
    <line x1="11.6" y1="10.7" x2="15.2" y2="10.3" stroke="#94A3B8" stroke-width="0.55" stroke-linecap="round"/>
    <line x1="11.6" y1="12.9" x2="14.4" y2="12.6" stroke="#94A3B8" stroke-width="0.55" stroke-linecap="round"/>''',
        bg_fill="#F5F0FA", bg_stroke="#A78BFA"),

    # 23. Cute Tiny Arc Buddy Retro Handheld Logo Icon (Page 3 top-left!)
    "icon_tiny_arc_buddy.svg": wrap_icon('''    <!-- Outer rounded handheld body in HTL purple -->
    <rect x="4.0" y="2.6" width="12.0" height="14.8" rx="2.0" fill="#542282" stroke="#371357" stroke-width="0.65"/>
    <!-- Dark OLED screen with cheerful cyan retro face -->
    <rect x="5.4" y="4.0" width="9.2" height="6.2" rx="0.8" fill="#0B0F19" stroke="#A78BFA" stroke-width="0.35"/>
    <!-- Eyes & happy smile -->
    <line x1="7.8" y1="5.7" x2="7.8" y2="7.1" stroke="#38BDF8" stroke-width="0.85" stroke-linecap="round"/>
    <line x1="12.2" y1="5.7" x2="12.2" y2="7.1" stroke="#38BDF8" stroke-width="0.85" stroke-linecap="round"/>
    <path d="M 7.8 8.0 Q 10.0 9.6 12.2 8.0" fill="none" stroke="#38BDF8" stroke-width="0.75" stroke-linecap="round"/>
    <!-- D-pad left -->
    <line x1="5.9" y1="13.6" x2="8.7" y2="13.6" stroke="#F8FAFC" stroke-width="0.9" stroke-linecap="round"/>
    <line x1="7.3" y1="12.2" x2="7.3" y2="15.0" stroke="#F8FAFC" stroke-width="0.9" stroke-linecap="round"/>
    <!-- Action buttons right (gold + green LED dot) -->
    <circle cx="11.8" cy="14.2" r="0.85" fill="#F59E0B"/>
    <circle cx="13.7" cy="12.8" r="0.85" fill="#F59E0B"/>
    <circle cx="6.2" cy="11.2" r="0.45" fill="#22C55E"/>''',
        bg_fill="#F5F0FA", bg_stroke="#A78BFA"),
}


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for name, svg in ICONS.items():
        (OUT_DIR / name).write_text(svg, encoding="utf-8")
    print(f"Generated {len(ICONS)} vector icons in {OUT_DIR}")


if __name__ == "__main__":
    main()
