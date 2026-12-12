#!/usr/bin/env python3
"""
Tiny Arc Buddy - 1:1 Lasercut Foam Inlay SVG Generator for 7.5 x 7.5 x 3 cm Black Boxes
Generates exact 1:1 mm laser-ready cut files directly from hardware/TinyArcBuddy.brd:
  1. docs/booklet-svgs/inlay_72x72_single.svg          (1x labeled proof + laser cut layer)
  2. docs/booklet-svgs/inlay_72x72_lasercut_12up.svg   (12-up pure #FF0000 0.1 mm cut sheet, 296 x 224 mm)

Laser convention (Trotec / Epilog / LightBurn):
  - Red hairline (#FF0000, 0.10 mm) = Cut through (EVA / PE foam 15-20 mm)
  - Blue dashed (#2563EB, 0.15 mm)  = Visual PCB reference only (omitted on 12-up sheet)
"""

import pathlib
import sys
import xml.etree.ElementTree as ET

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT_DIR = REPO_ROOT / "docs" / "booklet-svgs"

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import export_booklet_svgs as pcb_exp


def build_inlay_geometry(board):
    """Return exact dimensions and single-stroke SVG path for the 72x72 mm foam inlay."""
    box_w, box_h = 72.0, 72.0          # Snug interior of 75x75x30 mm 350gsm black folding box
    clearance = 0.50                   # +0.5 mm clearance per side for smooth insertion
    cut_w = board.bw + 2 * clearance   # ~55.27 mm
    cut_h = board.bh + 2 * clearance   # ~51.18 mm
    r_c = 4.2                          # Matching PCB rounded corners

    # Center horizontally; shift slightly down (+1.0 mm) to leave extra cushion above S4 slider lever
    px1 = (box_w - cut_w) / 2.0
    py1 = (box_h - cut_h) / 2.0 + 1.0
    px2 = px1 + cut_w
    py2 = py1 + cut_h

    # Exact S4 Power Slider Switch X position from Eagle .brd
    s4_el = board.elements["S4"]
    s4_sx, _ = board.to_svg(s4_el["x"], s4_el["y"], bottom=False)
    s4_x_local = px1 + clearance + (s4_sx - board.mx)
    sw_half = 5.5   # 11.0 mm wide notch covering full OFF..ON slider travel
    sw_depth = 3.4  # 3.4 mm deep notch for protruding lever
    sw_l = s4_x_local - sw_half
    sw_r = s4_x_local + sw_half

    # Gentle semicircular finger grip notches on left & right edges (depth 4.5 mm -> leaves ~3.8 mm solid wall)
    fg_cy = (py1 + py2) / 2.0 + 1.5
    fg_r = 5.5
    fg_depth = 4.2  # shallow arc chord half-height ~5.2 mm

    # Single continuous clockwise path for inner PCB cutout (with top S4 notch + left/right finger scoops!)
    # Top edge: (px1+r_c, py1) -> (sw_l, py1) -> up to (sw_l, py1-sw_depth) -> (sw_r, py1-sw_depth) -> (sw_r, py1) -> (px2-r_c, py1)
    # Right edge: top-right arc -> down to (px2, fg_cy-fg_r) -> outward right arc to (px2, fg_cy+fg_r) -> down to (px2, py2-r_c)
    # Bottom edge: bottom-right arc -> left to (px1+r_c, py2) -> bottom-left arc
    # Left edge: up to (px1, fg_cy+fg_r) -> outward left arc to (px1, fg_cy-fg_r) -> up to (px1, py1+r_c) -> top-left arc
    inner_path = (
        f"M {px1 + r_c:.2f},{py1:.2f} "
        f"L {sw_l:.2f},{py1:.2f} "
        f"L {sw_l:.2f},{py1 - sw_depth + 1.0:.2f} "
        f"A 1.0 1.0 0 0 1 {sw_l + 1.0:.2f},{py1 - sw_depth:.2f} "
        f"L {sw_r - 1.0:.2f},{py1 - sw_depth:.2f} "
        f"A 1.0 1.0 0 0 1 {sw_r:.2f},{py1 - sw_depth + 1.0:.2f} "
        f"L {sw_r:.2f},{py1:.2f} "
        f"L {px2 - r_c:.2f},{py1:.2f} "
        f"A {r_c:.2f} {r_c:.2f} 0 0 1 {px2:.2f},{py1 + r_c:.2f} "
        f"L {px2:.2f},{fg_cy - fg_r:.2f} "
        f"C {px2 + fg_depth:.2f},{fg_cy - fg_r:.2f} {px2 + fg_depth:.2f},{fg_cy + fg_r:.2f} {px2:.2f},{fg_cy + fg_r:.2f} "
        f"L {px2:.2f},{py2 - r_c:.2f} "
        f"A {r_c:.2f} {r_c:.2f} 0 0 1 {px2 - r_c:.2f},{py2:.2f} "
        f"L {px1 + r_c:.2f},{py2:.2f} "
        f"A {r_c:.2f} {r_c:.2f} 0 0 1 {px1:.2f},{py2 - r_c:.2f} "
        f"L {px1:.2f},{fg_cy + fg_r:.2f} "
        f"C {px1 - fg_depth:.2f},{fg_cy + fg_r:.2f} {px1 - fg_depth:.2f},{fg_cy - fg_r:.2f} {px1:.2f},{fg_cy - fg_r:.2f} "
        f"L {px1:.2f},{py1 + r_c:.2f} "
        f"A {r_c:.2f} {r_c:.2f} 0 0 1 {px1 + r_c:.2f},{py1:.2f} Z"
    )
    return {
        "box_w": box_w, "box_h": box_h,
        "px1": px1, "py1": py1, "cut_w": cut_w, "cut_h": cut_h,
        "clearance": clearance, "pcb_w": board.bw, "pcb_h": board.bh,
        "inner_path": inner_path,
    }


def write_single_proof(g) -> str:
    pad = 8.0
    tot_w = g["box_w"] + 2 * pad
    tot_h = g["box_h"] + 2 * pad + 8.0
    ox, oy = pad, pad
    return f'''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="{tot_w:.2f}mm" height="{tot_h:.2f}mm" viewBox="0 0 {tot_w:.2f} {tot_h:.2f}">
  <title>Tiny Arc Buddy - 1:1 Lasercut Schaumstoff-Inlay (72 x 72 mm für 7,5 x 7,5 x 3 cm Box)</title>
  <g id="Reference-Only" transform="translate({ox:.2f},{oy:.2f})">
    <!-- Exact PCB footprint (blue dashed - do NOT cut!) -->
    <rect x="{g['px1'] + g['clearance']:.2f}" y="{g['py1'] + g['clearance']:.2f}" width="{g['pcb_w']:.2f}" height="{g['pcb_h']:.2f}" rx="4.0" ry="4.0"
          fill="none" stroke="#2563EB" stroke-width="0.18" stroke-dasharray="1.6,1.0"/>
    <text x="{g['box_w']/2:.2f}" y="{g['box_h']/2 + 0.5:.2f}" text-anchor="middle" fill="#2563EB" font-family="Titillium Web" font-weight="bold" font-size="3.2">Tiny Arc Buddy PCB ({f"{g['pcb_w']:.1f} × {g['pcb_h']:.1f} mm".replace(".", ",")})</text>
    <text x="{g['box_w']/2:.2f}" y="{g['box_h'] + 5.8:.2f}" text-anchor="middle" fill="#475569" font-family="Titillium Web" font-size="2.6">Rot (#FF0000, 0,1 mm) = Lasercut (EVA/PE-Schaumstoff 15–20 mm) · Außenmaß 72 × 72 mm</text>
  </g>
  <g id="Laser-Cut-Hairlines" transform="translate({ox:.2f},{oy:.2f})">
    <!-- Outer 72x72 mm foam block with R1.5 corner relief -->
    <rect x="0.00" y="0.00" width="{g['box_w']:.2f}" height="{g['box_h']:.2f}" rx="1.50" ry="1.50"
          fill="none" stroke="#FF0000" stroke-width="0.10"/>
    <!-- Inner PCB cutout + Power slider notch + Left/Right finger scoops -->
    <path d="{g['inner_path']}" fill="none" stroke="#FF0000" stroke-width="0.10"/>
  </g>
</svg>
'''


def write_sheet_12up(g) -> str:
    cols, rows = 4, 3
    gap = 2.0
    margin = 4.0
    tot_w = 2 * margin + cols * g["box_w"] + (cols - 1) * gap  # 302.0 mm
    tot_h = 2 * margin + rows * g["box_h"] + (rows - 1) * gap  # 228.0 mm

    items = []
    for r in range(rows):
        for c in range(cols):
            tx = margin + c * (g["box_w"] + gap)
            ty = margin + r * (g["box_h"] + gap)
            items.append(f'    <g transform="translate({tx:.2f},{ty:.2f})">')
            items.append(f'      <rect x="0.00" y="0.00" width="{g["box_w"]:.2f}" height="{g["box_h"]:.2f}" rx="1.50" ry="1.50" fill="none" stroke="#FF0000" stroke-width="0.10"/>')
            items.append(f'      <path d="{g["inner_path"]}" fill="none" stroke="#FF0000" stroke-width="0.10"/>')
            items.append('    </g>')

    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{tot_w:.2f}mm" height="{tot_h:.2f}mm" viewBox="0 0 {tot_w:.2f} {tot_h:.2f}">\n'
        '  <title>Tiny Arc Buddy - 12x Lasercut Schaumstoff-Inlay Platte (72 x 72 mm, 4x3 Nutzen)</title>\n'
        '  <g id="Laser-Cut-12up">\n'
        + "\n".join(items) + "\n"
        '  </g>\n'
        '</svg>\n'
    )


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    board = pcb_exp.EagleBoard(pcb_exp.BRD_PATH)
    g = build_inlay_geometry(board)

    single_svg = write_single_proof(g)
    sheet_svg  = write_sheet_12up(g)
    ET.fromstring(single_svg)
    ET.fromstring(sheet_svg)

    (OUT_DIR / "inlay_72x72_single.svg").write_text(single_svg, encoding="utf-8")
    (OUT_DIR / "inlay_72x72_lasercut_12up.svg").write_text(sheet_svg, encoding="utf-8")
    print(f"Generated & validated 1:1 lasercut inlays (72x72 mm, cutout {g['cut_w']:.2f}x{g['cut_h']:.2f} mm) -> {OUT_DIR}")


if __name__ == "__main__":
    main()
