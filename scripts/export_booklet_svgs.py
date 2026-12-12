#!/usr/bin/env python3
"""
Tiny Arc Buddy - Eagle (.brd) to Print-Ready Booklet SVG Exporter (Option D)
Generates 1:1 mm, Adobe-Illustrator-layered SVGs directly from hardware/TinyArcBuddy.brd:
  - Spotlight effect: previously installed parts softly dimmed, current step in 100% full color
  - Clean solid rounded focus frames (zero noisy dashed pad circles)
  - Outside callout badges with precision leader lines (zero overlap over PCB components)
  - 4 Masters (incl. 1:1 foam inlay cutout) + 12 Workshop Steps + 13 Component Icons + preview.html
"""

import math
import pathlib
import xml.etree.ElementTree as ET
from xml.sax.saxutils import escape

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent
BRD_PATH = REPO_ROOT / "hardware" / "TinyArcBuddy.brd"
OUT_DIR = REPO_ROOT / "docs" / "booklet-svgs"
COMP_DIR = OUT_DIR / "components"

# Color Palette (Complementary Purple PCB + Warm Gold Highlight, Print & CMYK Friendly)
COL_PCB_FILL    = "#542282"
COL_PCB_EDGE    = "#371357"
COL_COPPER_TOP  = "#6B30A3"
COL_COPPER_BOT  = "#431A6B"
COL_SILK        = "#F6F6FA"
COL_PAD_METAL   = "#D8E0EA"
COL_PAD_RING    = "#7C8A9E"
COL_DRILL       = "#1C1824"
COL_FOCUS_GOLD  = "#FFC400"

# 5-Band 1% Metal-Film Resistor Color Codes (high-contrast print colors on light-blue body)
RESISTOR_BODY_FILL   = "#7DD3FC"
RESISTOR_BODY_STROKE = "#0369A1"
RESISTOR_BANDS = {
    "10k":  (["#9A3412", "#09090B", "#09090B", "#EF4444", "#9A3412"], "Braun - Schwarz - Schwarz - Rot - Braun"),
    "68k":  (["#1D4ED8", "#CBD5E1", "#09090B", "#EF4444", "#9A3412"], "Blau - Grau - Schwarz - Rot - Braun"),
    "680R": (["#1D4ED8", "#CBD5E1", "#09090B", "#09090B", "#9A3412"], "Blau - Grau - Schwarz - Schwarz - Braun"),
}


def transform_eagle(px: float, py: float, ex: float, ey: float, rot_str: str):
    mirror = rot_str.startswith("M")
    r = rot_str.lstrip("MS").lstrip("R")
    angle = float(r) if r else 0.0
    rad = math.radians(angle)
    rx = px * math.cos(rad) - py * math.sin(rad)
    ry = px * math.sin(rad) + py * math.cos(rad)
    if mirror:
        rx = -rx
    return (ex + rx, ey + ry)


def eagle_rot_angle(rot_str: str) -> float:
    r = rot_str.lstrip("MS").lstrip("R")
    return float(r) if r else 0.0


class EagleBoard:
    def __init__(self, brd_path: pathlib.Path):
        self.root = ET.parse(brd_path).getroot()
        self.plain = self.root.find(".//board/plain")
        self.packages = {}
        self.elements = {}
        self.holes = []
        self.traces = {"1": [], "16": []}
        self.vias = []

        xs, ys = [], []
        for w in self.plain.findall("wire"):
            if w.attrib.get("layer") == "20":
                xs.extend([float(w.attrib["x1"]), float(w.attrib["x2"])])
                ys.extend([float(w.attrib["y1"]), float(w.attrib["y2"])])
        self.xmin, self.xmax = min(xs), max(xs)
        self.ymin, self.ymax = min(ys), max(ys)
        self.bw = self.xmax - self.xmin
        self.bh = self.ymax - self.ymin

        # Active canvas margins (updated per render call; mx_r/my_b default to mx/my)
        self.mx = 4.0
        self.my = 4.0
        self.mx_r = None
        self.my_b = None

        for h in self.plain.findall("hole"):
            self.holes.append((float(h.attrib["x"]), float(h.attrib["y"]), float(h.attrib["drill"])))

        for lib in self.root.findall(".//board/libraries/library"):
            lname = lib.attrib["name"]
            for pkg in lib.findall("packages/package"):
                pads = []
                for p in pkg.findall("pad"):
                    d = float(p.attrib["drill"])
                    diam = float(p.attrib.get("diameter", 0))
                    if diam == 0:
                        diam = max(d + 0.55, d * 1.6)
                    pads.append({
                        "name": p.attrib["name"],
                        "x": float(p.attrib["x"]),
                        "y": float(p.attrib["y"]),
                        "drill": d,
                        "diam": diam,
                        "shape": p.attrib.get("shape", "round"),
                        "rot": p.attrib.get("rot", "R0"),
                    })
                wires = [
                    (float(w.attrib["x1"]), float(w.attrib["y1"]),
                     float(w.attrib["x2"]), float(w.attrib["y2"]),
                     w.attrib.get("layer", ""), float(w.attrib.get("width", 0.15)),
                     float(w.attrib.get("curve", 0)))
                    for w in pkg.findall("wire")
                ]
                circles = [
                    (float(c.attrib["x"]), float(c.attrib["y"]),
                     float(c.attrib["radius"]), c.attrib.get("layer", ""),
                     float(c.attrib.get("width", 0.15)))
                    for c in pkg.findall("circle")
                ]
                self.packages[(lname, pkg.attrib["name"])] = {
                    "pads": pads, "wires": wires, "circles": circles
                }

        for el in self.root.findall(".//board/elements/element"):
            ename = el.attrib["name"]
            self.elements[ename] = {
                "name": ename,
                "lib": el.attrib["library"],
                "pkg": el.attrib["package"],
                "val": el.attrib.get("value", ""),
                "x": float(el.attrib["x"]),
                "y": float(el.attrib["y"]),
                "rot": el.attrib.get("rot", "R0"),
            }

        for sig in self.root.findall(".//board/signals/signal"):
            for w in sig.findall("wire"):
                lay = w.attrib.get("layer", "")
                if lay in ("1", "16"):
                    self.traces[lay].append((
                        float(w.attrib["x1"]), float(w.attrib["y1"]),
                        float(w.attrib["x2"]), float(w.attrib["y2"]),
                        float(w.attrib.get("width", 0.6))
                    ))
            for v in sig.findall("via"):
                self.vias.append((
                    float(v.attrib["x"]), float(v.attrib["y"]),
                    float(v.attrib["drill"]),
                    float(v.attrib.get("diameter", 1.42))
                ))

    @property
    def svg_w(self):
        mr = self.mx if self.mx_r is None else self.mx_r
        return self.bw + self.mx + mr

    @property
    def svg_h(self):
        mb = self.my if self.my_b is None else self.my_b
        return self.bh + self.my + mb

    def pad_center(self, ename: str):
        el = self.elements[ename]
        pdata = self.packages[(el["lib"], el["pkg"])]
        pts = [transform_eagle(p["x"], p["y"], el["x"], el["y"], el["rot"]) for p in pdata["pads"]]
        xs = [p[0] for p in pts]
        ys = [p[1] for p in pts]
        return ((min(xs) + max(xs)) / 2.0, (min(ys) + max(ys)) / 2.0)

    def to_svg(self, x: float, y: float, bottom: bool = False):
        if bottom:
            return (self.xmax - x + self.mx, self.ymax - y + self.my)
        return (x - self.xmin + self.mx, self.ymax - y + self.my)

    def render_pcb_layer(self, bottom: bool = False) -> str:
        x, y, w, h, r = self.mx, self.my, self.bw, self.bh, 4.0
        lines = ['  <g id="PCB-Board">']
        lines.append(
            f'    <rect x="{x+0.45:.3f}" y="{y+0.55:.3f}" width="{w:.3f}" height="{h:.3f}" '
            f'rx="{r:.2f}" ry="{r:.2f}" fill="#1E0B30" opacity="0.20"/>'
        )
        lines.append(
            f'    <rect x="{x:.3f}" y="{y:.3f}" width="{w:.3f}" height="{h:.3f}" '
            f'rx="{r:.2f}" ry="{r:.2f}" fill="{COL_PCB_FILL}" stroke="{COL_PCB_EDGE}" stroke-width="0.45"/>'
        )
        for hx, hy, hd in self.holes:
            sx, sy = self.to_svg(hx, hy, bottom)
            lines.append(
                f'    <circle cx="{sx:.3f}" cy="{sy:.3f}" r="{hd/2 + 0.55:.3f}" '
                f'fill="{COL_PAD_METAL}" stroke="{COL_PAD_RING}" stroke-width="0.15"/>'
            )
            lines.append(
                f'    <circle cx="{sx:.3f}" cy="{sy:.3f}" r="{hd/2:.3f}" fill="#FFFFFF" stroke="{COL_PCB_EDGE}" stroke-width="0.18"/>'
            )
        lines.append("  </g>")
        return "\n".join(lines)

    def render_copper_layer(self, bottom: bool = False) -> str:
        primary = "16" if bottom else "1"
        secondary = "1" if bottom else "16"
        lines = ['  <g id="Copper-Traces" stroke-linecap="round" stroke-linejoin="round">']
        for x1, y1, x2, y2, width in self.traces[secondary]:
            sx1, sy1 = self.to_svg(x1, y1, bottom)
            sx2, sy2 = self.to_svg(x2, y2, bottom)
            lines.append(
                f'    <line x1="{sx1:.3f}" y1="{sy1:.3f}" x2="{sx2:.3f}" y2="{sy2:.3f}" '
                f'stroke="{COL_COPPER_BOT}" stroke-width="{width:.3f}" opacity="0.42"/>'
            )
        for x1, y1, x2, y2, width in self.traces[primary]:
            sx1, sy1 = self.to_svg(x1, y1, bottom)
            sx2, sy2 = self.to_svg(x2, y2, bottom)
            lines.append(
                f'    <line x1="{sx1:.3f}" y1="{sy1:.3f}" x2="{sx2:.3f}" y2="{sy2:.3f}" '
                f'stroke="{COL_COPPER_TOP}" stroke-width="{width:.3f}" opacity="0.70"/>'
            )
        for vx, vy, vd, vdiam in self.vias:
            sx, sy = self.to_svg(vx, vy, bottom)
            lines.append(f'    <circle cx="{sx:.3f}" cy="{sy:.3f}" r="{vdiam/2:.3f}" fill="{COL_PAD_METAL}" opacity="0.82"/>')
            lines.append(f'    <circle cx="{sx:.3f}" cy="{sy:.3f}" r="{vd/2:.3f}" fill="{COL_DRILL}"/>')
        lines.append("  </g>")
        return "\n".join(lines)

    def render_silkscreen_layer(self, bottom: bool = False) -> str:
        target_layer = "22" if bottom else "21"
        lines = ['  <g id="Silkscreen">']

        for poly in self.plain.findall("polygon"):
            if poly.attrib.get("layer") != target_layer:
                continue
            pts = []
            for v in poly.findall("vertex"):
                sx, sy = self.to_svg(float(v.attrib["x"]), float(v.attrib["y"]), bottom)
                pts.append(f"{sx:.2f},{sy:.2f}")
            if len(pts) >= 3:
                lines.append(f'    <polygon points="{" ".join(pts)}" fill="{COL_SILK}"/>')

        for w in self.plain.findall("wire"):
            if w.attrib.get("layer") != target_layer:
                continue
            sx1, sy1 = self.to_svg(float(w.attrib["x1"]), float(w.attrib["y1"]), bottom)
            sx2, sy2 = self.to_svg(float(w.attrib["x2"]), float(w.attrib["y2"]), bottom)
            sw = max(0.18, float(w.attrib.get("width", 0.2)))
            lines.append(
                f'    <line x1="{sx1:.3f}" y1="{sy1:.3f}" x2="{sx2:.3f}" y2="{sy2:.3f}" '
                f'stroke="{COL_SILK}" stroke-width="{sw:.2f}" stroke-linecap="round"/>'
            )

        for t in self.plain.findall("text"):
            if t.attrib.get("layer") != target_layer:
                continue
            sx, sy = self.to_svg(float(t.attrib["x"]), float(t.attrib["y"]), bottom)
            fsize = float(t.attrib.get("size", 1.0)) * 1.25
            txt = escape(t.text or "")
            lines.append(
                f'    <text x="{sx:.2f}" y="{sy:.2f}" fill="{COL_SILK}" '
                f'font-family="Titillium Web" font-weight="bold" '
                f'font-size="{fsize:.2f}">{txt}</text>'
            )

        for ename, el in self.elements.items():
            is_bottom_part = el["rot"].startswith("M")
            if is_bottom_part != bottom:
                continue
            pdata = self.packages[(el["lib"], el["pkg"])]
            for x1, y1, x2, y2, lay, sw, curve in pdata["wires"]:
                if lay != "21":
                    continue
                ax1, ay1 = transform_eagle(x1, y1, el["x"], el["y"], el["rot"])
                ax2, ay2 = transform_eagle(x2, y2, el["x"], el["y"], el["rot"])
                sx1, sy1 = self.to_svg(ax1, ay1, bottom)
                sx2, sy2 = self.to_svg(ax2, ay2, bottom)
                lines.append(
                    f'    <line x1="{sx1:.3f}" y1="{sy1:.3f}" x2="{sx2:.3f}" y2="{sy2:.3f}" '
                    f'stroke="{COL_SILK}" stroke-width="0.20" stroke-linecap="round" opacity="0.85"/>'
                )
            for cx, cy, rad, lay, sw in pdata["circles"]:
                if lay != "21":
                    continue
                ax, ay = transform_eagle(cx, cy, el["x"], el["y"], el["rot"])
                sx, sy = self.to_svg(ax, ay, bottom)
                lines.append(
                    f'    <circle cx="{sx:.3f}" cy="{sy:.3f}" r="{rad:.3f}" '
                    f'fill="none" stroke="{COL_SILK}" stroke-width="0.22" opacity="0.85"/>'
                )

        if not bottom:
            for rname in ("R1", "R2", "R3", "R4", "R5"):
                el = self.elements[rname]
                sx, sy = self.to_svg(el["x"], el["y"], False)
                lines.append(
                    f'    <text x="{sx:.2f}" y="{sy+0.55:.2f}" text-anchor="middle" fill="{COL_SILK}" '
                    f'font-family="Titillium Web" font-weight="bold" font-size="1.45" opacity="0.9">{escape(el["val"])}</text>'
                )
            s1 = self.elements["S1"]
            sx_off, sy_off = self.to_svg(s1["x"] - 3.3, s1["y"] - 3.35, False)
            sx_on, sy_on = self.to_svg(s1["x"] + 3.0, s1["y"] - 3.35, False)
            lines.append(
                f'    <text x="{sx_off:.2f}" y="{sy_off:.2f}" text-anchor="middle" fill="{COL_SILK}" '
                f'font-family="Titillium Web" font-weight="bold" font-size="1.35">OFF</text>'
            )
            lines.append(
                f'    <text x="{sx_on:.2f}" y="{sy_on:.2f}" text-anchor="middle" fill="{COL_SILK}" '
                f'font-family="Titillium Web" font-weight="bold" font-size="1.35">ON</text>'
            )
            u1 = self.elements["U$1"]
            for lbl, dx in [("GND", -3.81), ("VCC", -1.27), ("SCL", 1.27), ("SDA", 3.81)]:
                sx, sy = self.to_svg(u1["x"] + dx, u1["y"] - 5.8, False)
                lines.append(
                    f'    <text x="{sx:.2f}" y="{sy:.2f}" text-anchor="middle" fill="{COL_SILK}" '
                    f'font-family="Titillium Web" font-weight="bold" font-size="1.15" '
                    f'transform="rotate(-90 {sx:.2f} {sy:.2f})">{lbl}</text>'
                )
            sp1 = self.elements["SP1"]
            sx, sy = self.to_svg(sp1["x"] + 2.75, sp1["y"] + 3.25, False)
            lines.append(
                f'    <text x="{sx:.2f}" y="{sy + 0.74:.2f}" text-anchor="middle" fill="{COL_SILK}" '
                f'font-family="Titillium Web" font-weight="bold" font-size="2.1">+</text>'
            )
            jp1 = self.elements["JP1"]
            sx, sy = self.to_svg(jp1["x"] + 2.2, jp1["y"] - 0.5, False)
            lines.append(
                f'    <text x="{sx:.2f}" y="{sy:.2f}" fill="{COL_SILK}" '
                f'font-family="Titillium Web" font-weight="bold" font-size="1.2">1</text>'
            )

        lines.append("  </g>")
        return "\n".join(lines)

    def render_pads_layer(self, bottom: bool = False) -> str:
        lines = ['  <g id="Solder-Pads">']
        for ename, el in self.elements.items():
            pdata = self.packages[(el["lib"], el["pkg"])]
            for pad in pdata["pads"]:
                ax, ay = transform_eagle(pad["x"], pad["y"], el["x"], el["y"], el["rot"])
                sx, sy = self.to_svg(ax, ay, bottom)
                r = pad["diam"] / 2.0
                dr = pad["drill"] / 2.0
                if pad["shape"] == "long":
                    ang = eagle_rot_angle(el["rot"]) + eagle_rot_angle(pad["rot"])
                    if el["rot"].startswith("M") != bottom:
                        ang = -ang
                    pw = pad["diam"] * 1.45
                    ph = pad["diam"] * 0.92
                    lines.append(
                        f'    <rect x="{sx - pw/2:.3f}" y="{sy - ph/2:.3f}" width="{pw:.3f}" height="{ph:.3f}" '
                        f'rx="{ph/2:.3f}" ry="{ph/2:.3f}" fill="{COL_PAD_METAL}" stroke="{COL_PAD_RING}" stroke-width="0.14" '
                        f'transform="rotate({-ang:.1f} {sx:.3f} {sy:.3f})"/>'
                    )
                else:
                    lines.append(
                        f'    <circle cx="{sx:.3f}" cy="{sy:.3f}" r="{r:.3f}" '
                        f'fill="{COL_PAD_METAL}" stroke="{COL_PAD_RING}" stroke-width="0.14"/>'
                    )
                lines.append(f'    <circle cx="{sx:.3f}" cy="{sy:.3f}" r="{dr:.3f}" fill="{COL_DRILL}"/>')
        lines.append("  </g>")
        return "\n".join(lines)

    def render_component(self, ename: str, opacity: float = 1.0, bottom: bool = False, with_chip: bool = False, with_battery: bool = False) -> str:
        el = self.elements[ename]
        sx, sy = self.to_svg(el["x"], el["y"], bottom)
        gid = f'comp-{ename.replace("$", "")}'
        op_attr = f' opacity="{opacity:.2f}"' if opacity < 0.99 else ""
        out = [f'    <g id="{gid}"{op_attr}>']

        if ename in ("R1", "R2", "R3", "R4", "R5"):
            val = el["val"]
            bands = RESISTOR_BANDS.get(val, RESISTOR_BANDS["10k"])[0]
            out.append(f'      <line x1="{sx-5.08:.2f}" y1="{sy:.2f}" x2="{sx+5.08:.2f}" y2="{sy:.2f}" stroke="#CBD5E1" stroke-width="0.65" stroke-linecap="round"/>')
            out.append(f'      <rect x="{sx-3.3:.2f}" y="{sy-1.20:.2f}" width="6.6" height="2.4" rx="0.85" fill="{RESISTOR_BODY_FILL}" stroke="{RESISTOR_BODY_STROKE}" stroke-width="0.24"/>')
            bx_positions = [-2.40, -1.40, -0.45, 0.50, 1.80]
            for bx, col in zip(bx_positions, bands):
                stroke_attr = ' stroke="#475569" stroke-width="0.10"' if col == "#CBD5E1" else ""
                out.append(f'      <rect x="{sx+bx:.2f}" y="{sy-1.14:.2f}" width="0.68" height="2.28" fill="{col}"{stroke_attr}/>')
            out.append(f'      <rect x="{sx-2.8:.2f}" y="{sy-0.96:.2f}" width="5.6" height="0.30" rx="0.15" fill="#FFFFFF" opacity="0.24"/>')

        elif ename == "S1":
            # Clean red 1P DIP switch without extra ON text (PCB silkscreen already shows OFF / ON!)
            out.append(f'      <rect x="{sx-4.9:.2f}" y="{sy-2.0:.2f}" width="9.8" height="4.0" rx="0.45" fill="#DC2626" stroke="#7F1D1D" stroke-width="0.24"/>')
            out.append(f'      <rect x="{sx-3.5:.2f}" y="{sy-0.95:.2f}" width="7.0" height="1.9" rx="0.25" fill="#1F2937"/>')
            out.append(f'      <rect x="{sx-3.2:.2f}" y="{sy-0.80:.2f}" width="2.4" height="1.6" rx="0.2" fill="#F8FAFC" stroke="#94A3B8" stroke-width="0.18"/>')

        elif ename == "IC1":
            for dy in (-3.81, -1.27, 1.27, 3.81):
                out.append(f'      <circle cx="{sx-3.81:.2f}" cy="{sy+dy:.2f}" r="0.65" fill="#CBD5E1" stroke="#475569" stroke-width="0.16"/>')
                out.append(f'      <circle cx="{sx+3.81:.2f}" cy="{sy+dy:.2f}" r="0.65" fill="#CBD5E1" stroke="#475569" stroke-width="0.16"/>')
            out.append(f'      <rect x="{sx-4.55:.2f}" y="{sy-5.05:.2f}" width="9.1" height="10.1" rx="0.4" fill="#1E293B" stroke="#0F172A" stroke-width="0.25"/>')
            if not with_chip:
                out.append(f'      <rect x="{sx-2.1:.2f}" y="{sy-3.6:.2f}" width="4.2" height="7.2" rx="0.3" fill="#475569" opacity="0.55"/>')
                for dy in (-3.81, -1.27, 1.27, 3.81):
                    out.append(f'      <circle cx="{sx-3.81:.2f}" cy="{sy+dy:.2f}" r="0.45" fill="#CBD5E1"/>')
                    out.append(f'      <circle cx="{sx+3.81:.2f}" cy="{sy+dy:.2f}" r="0.45" fill="#CBD5E1"/>')
                out.append(f'      <path d="M {sx-1.3:.2f} {sy-5.05:.2f} A 1.3 1.3 0 0 0 {sx+1.3:.2f} {sy-5.05:.2f} Z" fill="#F8FAFC" stroke="#0F172A" stroke-width="0.18"/>')
            else:
                out.append(f'      <rect x="{sx-3.35:.2f}" y="{sy-4.7:.2f}" width="6.7" height="9.4" rx="0.35" fill="#111827" stroke="#334155" stroke-width="0.22"/>')
                out.append(f'      <path d="M {sx-1.15:.2f} {sy-4.7:.2f} A 1.15 1.15 0 0 0 {sx+1.15:.2f} {sy-4.7:.2f} Z" fill="#475569"/>')
                out.append(f'      <circle cx="{sx-2.0:.2f}" cy="{sy-3.2:.2f}" r="0.55" fill="#E2E8F0"/>')
                out.append(f'      <text x="{sx+0.4:.2f}" y="{sy+0.3:.2f}" text-anchor="middle" fill="#CBD5E1" font-family="Consolas" font-weight="bold" font-size="1.45" transform="rotate(-90 {sx+0.4:.2f} {sy+0.3:.2f})">ATtiny85</text>')

        elif ename in ("LEFT", "RIGHT", "JUMP"):
            for dx in (-3.25, 3.25):
                for dy in (-2.26, 2.26):
                    out.append(f'      <rect x="{sx+dx-0.55:.2f}" y="{sy+dy-0.45:.2f}" width="1.1" height="0.9" rx="0.15" fill="#CBD5E1" stroke="#475569" stroke-width="0.15"/>')
            out.append(f'      <rect x="{sx-3.05:.2f}" y="{sy-3.05:.2f}" width="6.1" height="6.1" rx="0.45" fill="#334155" stroke="#0F172A" stroke-width="0.24"/>')
            out.append(f'      <rect x="{sx-2.65:.2f}" y="{sy-2.65:.2f}" width="5.3" height="5.3" rx="0.3" fill="#CBD5E1" stroke="#64748B" stroke-width="0.16"/>')
            for dx in (-2.05, 2.05):
                for dy in (-2.05, 2.05):
                    out.append(f'      <circle cx="{sx+dx:.2f}" cy="{sy+dy:.2f}" r="0.42" fill="#334155"/>')
            out.append(f'      <circle cx="{sx:.2f}" cy="{sy:.2f}" r="1.75" fill="#1E293B" stroke="#0F172A" stroke-width="0.22"/>')
            out.append(f'      <circle cx="{sx-0.45:.2f}" cy="{sy-0.45:.2f}" r="0.55" fill="#FFFFFF" opacity="0.22"/>')

        elif ename == "LED1":
            out.append(f'      <path d="M {sx-1.75:.2f} {sy+1.45:.2f} L {sx+1.75:.2f} {sy+1.45:.2f} A 2.15 2.15 0 1 0 {sx-1.75:.2f} {sy+1.45:.2f} Z" fill="#22C55E" stroke="#14532D" stroke-width="0.24"/>')
            out.append(f'      <circle cx="{sx:.2f}" cy="{sy-0.1:.2f}" r="1.45" fill="#4ADE80" opacity="0.8"/>')
            out.append(f'      <circle cx="{sx-0.55:.2f}" cy="{sy-0.65:.2f}" r="0.45" fill="#FFFFFF" opacity="0.65"/>')

        elif ename == "S4":
            out.append(f'      <rect x="{sx-1.4:.2f}" y="{sy-5.4:.2f}" width="2.8" height="3.2" rx="0.3" fill="#1E293B" stroke="#0F172A" stroke-width="0.22"/>')
            out.append(f'      <rect x="{sx-5.8:.2f}" y="{sy-2.3:.2f}" width="11.6" height="4.6" rx="0.4" fill="#CBD5E1" stroke="#475569" stroke-width="0.24"/>')
            out.append(f'      <rect x="{sx-4.5:.2f}" y="{sy-1.6:.2f}" width="9.0" height="3.2" rx="0.2" fill="#94A3B8" opacity="0.5"/>')

        elif ename == "SP1":
            out.append(f'      <circle cx="{sx:.2f}" cy="{sy:.2f}" r="6.0" fill="#1E293B" stroke="#0F172A" stroke-width="0.28"/>')
            out.append(f'      <circle cx="{sx:.2f}" cy="{sy:.2f}" r="5.1" fill="none" stroke="#334155" stroke-width="0.25"/>')
            out.append(f'      <circle cx="{sx:.2f}" cy="{sy:.2f}" r="1.45" fill="#090D16" stroke="#475569" stroke-width="0.2"/>')
            out.append(f'      <text x="{sx:.2f}" y="{sy-2.6:.2f}" text-anchor="middle" fill="#F8FAFC" font-family="Titillium Web" font-weight="bold" font-size="2.1">+</text>')

        elif ename == "U$1":
            ox = sx - 12.50
            oy = sy + 0.0
            out.append(f'      <rect x="{ox:.2f}" y="{oy:.2f}" width="25.0" height="25.0" rx="0.7" fill="#1D4ED8" stroke="#1E3A8A" stroke-width="0.26"/>')
            for hx in (ox + 1.8, ox + 23.2):
                for hy in (oy + 1.8, oy + 23.2):
                    out.append(f'      <circle cx="{hx:.2f}" cy="{hy:.2f}" r="1.05" fill="#CBD5E1" stroke="#1E3A8A" stroke-width="0.14"/>')
                    out.append(f'      <circle cx="{hx:.2f}" cy="{hy:.2f}" r="0.65" fill="{COL_PCB_FILL}"/>')
            for dx in (-3.81, -1.27, 1.27, 3.81):
                out.append(f'      <circle cx="{sx+dx:.2f}" cy="{sy+1.81:.2f}" r="0.80" fill="#E2E8F0" stroke="#475569" stroke-width="0.16"/>')
            out.append(f'      <rect x="{ox+0.9:.2f}" y="{oy+3.9:.2f}" width="23.2" height="16.0" rx="0.35" fill="#0B0F19" stroke="#334155" stroke-width="0.20"/>')
            out.append(f'      <rect x="{ox+2.0:.2f}" y="{oy+5.0:.2f}" width="21.0" height="12.2" fill="#0F172A"/>')
            # Tiny Arc Buddy retro handheld splash logo (matches tabLogo32x32!)
            out.append(f'      <rect x="{sx-4.4:.2f}" y="{oy+6.4:.2f}" width="8.8" height="9.4" rx="1.15" fill="none" stroke="#38BDF8" stroke-width="0.62"/>')
            out.append(f'      <rect x="{sx-3.1:.2f}" y="{oy+7.5:.2f}" width="6.2" height="4.2" rx="0.35" fill="none" stroke="#38BDF8" stroke-width="0.42"/>')
            out.append(f'      <line x1="{sx-1.35:.2f}" y1="{oy+8.7:.2f}" x2="{sx-1.35:.2f}" y2="{oy+9.6:.2f}" stroke="#38BDF8" stroke-width="0.52" stroke-linecap="round"/>')
            out.append(f'      <line x1="{sx+1.35:.2f}" y1="{oy+8.7:.2f}" x2="{sx+1.35:.2f}" y2="{oy+9.6:.2f}" stroke="#38BDF8" stroke-width="0.52" stroke-linecap="round"/>')
            out.append(f'      <path d="M {sx-1.45:.2f} {oy+10.3:.2f} Q {sx:.2f} {oy+11.35:.2f} {sx+1.45:.2f} {oy+10.3:.2f}" fill="none" stroke="#38BDF8" stroke-width="0.45" stroke-linecap="round"/>')
            # Mini D-pad (+) left & 2 buttons right
            out.append(f'      <line x1="{sx-2.9:.2f}" y1="{oy+13.7:.2f}" x2="{sx-1.1:.2f}" y2="{oy+13.7:.2f}" stroke="#38BDF8" stroke-width="0.55" stroke-linecap="round"/>')
            out.append(f'      <line x1="{sx-2.0:.2f}" y1="{oy+12.8:.2f}" x2="{sx-2.0:.2f}" y2="{oy+14.6:.2f}" stroke="#38BDF8" stroke-width="0.55" stroke-linecap="round"/>')
            out.append(f'      <circle cx="{sx+1.45:.2f}" cy="{oy+14.0:.2f}" r="0.48" fill="#38BDF8"/>')
            out.append(f'      <circle cx="{sx+2.75:.2f}" cy="{oy+13.2:.2f}" r="0.48" fill="#38BDF8"/>')
            out.append(f'      <rect x="{sx-4.2:.2f}" y="{oy+19.9:.2f}" width="8.4" height="5.0" fill="#B45309" stroke="#78350F" stroke-width="0.16"/>')

        elif ename == "U$2" and bottom:
            ang = 15.0
            out.append(f'      <g transform="translate({sx:.2f},{sy:.2f}) rotate({ang:.1f})">')
            out.append('        <circle cx="0" cy="0" r="11.1" fill="#1E293B" stroke="#0F172A" stroke-width="0.3"/>')
            if not with_battery:
                out.append('        <circle cx="0" cy="0" r="9.6" fill="#334155"/>')
            else:
                out.append('        <circle cx="0" cy="0" r="9.8" fill="#E2E8F0" stroke="#64748B" stroke-width="0.3"/>')
                out.append('        <circle cx="0" cy="0" r="8.6" fill="#F1F5F9" stroke="#CBD5E1" stroke-width="0.22"/>')
            out.append('        <rect x="-3.4" y="9.0" width="6.8" height="7.4" rx="0.6" fill="#1E293B" stroke="#0F172A" stroke-width="0.25"/>')
            out.append('        <rect x="-2.0" y="10.0" width="4.0" height="5.2" rx="0.4" fill="#CBD5E1"/>')
            if not with_battery:
                out.append('        <path d="M -8.2 -2.5 L 8.2 -2.5 L 6.5 3.5 L -6.5 3.5 Z" fill="#E2E8F0" stroke="#64748B" stroke-width="0.22"/>')
                out.append('        <text x="0" y="1.4" text-anchor="middle" fill="#1E293B" font-family="Titillium Web" font-weight="bold" font-size="2.6">CR2032 +</text>')
            else:
                out.append('        <text x="0" y="-3.2" text-anchor="middle" fill="#334155" font-family="Titillium Web" font-weight="bold" font-size="3.6">+</text>')
                out.append('        <text x="0" y="1.2" text-anchor="middle" fill="#334155" font-family="Titillium Web" font-weight="bold" font-size="2.6">CR2032</text>')
                out.append('        <text x="0" y="4.5" text-anchor="middle" fill="#475569" font-family="Titillium Web" font-weight="bold" font-size="2.2">3V LITHIUM</text>')
                out.append('        <path d="M -7.8 -7.8 L 7.8 -7.8 L 5.8 -4.8 L -5.8 -4.8 Z" fill="#CBD5E1" stroke="#64748B" stroke-width="0.2" opacity="0.9"/>')
            out.append("      </g>")

        out.append("    </g>")
        return "\n".join(out)

    def component_focus_box_svg(self, ename: str, bottom: bool = False):
        """Return (kind, geometry) for a clean solid rounded focus frame around a component."""
        el = self.elements[ename]
        sx, sy = self.to_svg(el["x"], el["y"], bottom)
        if ename == "SP1":
            return ("circle", (sx, sy, 7.1))
        if ename == "U$2" and bottom:
            return ("circle", (sx, sy, 12.3))
        if ename == "LED1":
            return ("circle", (sx, sy, 3.3))
        if ename == "S1":
            return ("rect", (sx - 5.9, sy - 3.0, 11.8, 6.0, 1.4))
        if ename == "IC1":
            return ("rect", (sx - 5.6, sy - 6.1, 11.2, 12.2, 1.5))
        if ename in ("LEFT", "RIGHT", "JUMP"):
            return ("rect", (sx - 4.4, sy - 4.0, 8.8, 8.0, 1.5))
        if ename == "S4":
            return ("rect", (sx - 6.8, sy - 6.2, 13.6, 9.4, 1.6))
        if ename == "U$1":
            return ("rect", (sx - 13.5, sy - 1.0, 27.0, 27.0, 1.6))
        # Resistor default
        return ("rect", (sx - 6.6, sy - 2.1, 13.2, 4.2, 1.2))

    def render_focus_frames_and_callout(self, active_parts, callout=None, bottom: bool = False) -> str:
        """Option D: Clean solid focus frame(s) + outside callout pill with precision leader line."""
        lines = ['  <g id="Step-Highlights">']

        # 1. Focus frame(s): group all 5 resistors into ONE clean frame
        if set(active_parts) == {"R1", "R2", "R3", "R4", "R5"}:
            r_xs = [self.elements[r]["x"] for r in ("R1", "R2", "R3", "R4", "R5")]
            r_ys = [self.elements[r]["y"] for r in ("R1", "R2", "R3", "R4", "R5")]
            r_cx = sum(r_xs) / len(r_xs)
            sx, sy_top = self.to_svg(r_cx, max(r_ys), bottom)
            _, sy_bot = self.to_svg(r_cx, min(r_ys), bottom)
            rx, ry, rw, rh = sx - 6.8, sy_top - 2.4, 13.6, (sy_bot - sy_top) + 4.8
            lines.append(f'    <rect x="{rx:.2f}" y="{ry:.2f}" width="{rw:.2f}" height="{rh:.2f}" rx="1.8" fill="{COL_FOCUS_GOLD}" opacity="0.14"/>')
            lines.append(f'    <rect x="{rx:.2f}" y="{ry:.2f}" width="{rw:.2f}" height="{rh:.2f}" rx="1.8" fill="none" stroke="#1E0B30" stroke-width="1.25" opacity="0.50"/>')
            lines.append(f'    <rect x="{rx:.2f}" y="{ry:.2f}" width="{rw:.2f}" height="{rh:.2f}" rx="1.8" fill="none" stroke="{COL_FOCUS_GOLD}" stroke-width="0.72"/>')
        else:
            for ename in active_parts:
                kind, geom = self.component_focus_box_svg(ename, bottom)
                if kind == "circle":
                    cx, cy, cr = geom
                    lines.append(f'    <circle cx="{cx:.2f}" cy="{cy:.2f}" r="{cr:.2f}" fill="{COL_FOCUS_GOLD}" opacity="0.13"/>')
                    lines.append(f'    <circle cx="{cx:.2f}" cy="{cy:.2f}" r="{cr:.2f}" fill="none" stroke="#1E0B30" stroke-width="1.25" opacity="0.50"/>')
                    lines.append(f'    <circle cx="{cx:.2f}" cy="{cy:.2f}" r="{cr:.2f}" fill="none" stroke="{COL_FOCUS_GOLD}" stroke-width="0.72"/>')
                else:
                    rx, ry, rw, rh, rad = geom
                    lines.append(f'    <rect x="{rx:.2f}" y="{ry:.2f}" width="{rw:.2f}" height="{rh:.2f}" rx="{rad:.2f}" fill="{COL_FOCUS_GOLD}" opacity="0.13"/>')
                    lines.append(f'    <rect x="{rx:.2f}" y="{ry:.2f}" width="{rw:.2f}" height="{rh:.2f}" rx="{rad:.2f}" fill="none" stroke="#1E0B30" stroke-width="1.25" opacity="0.50"/>')
                    lines.append(f'    <rect x="{rx:.2f}" y="{ry:.2f}" width="{rw:.2f}" height="{rh:.2f}" rx="{rad:.2f}" fill="none" stroke="{COL_FOCUS_GOLD}" stroke-width="0.72"/>')

        # 2. Outside Callout Badge + Elbow Leader Line (completely outside the purple PCB!)
        if callout:
            tx_e, ty_e, side, label, badge_col = callout
            tx, ty = self.to_svg(tx_e, ty_e, bottom)

            bh = 4.6
            bw = max(len(label) * 1.48 + 4.0, 12.0)

            board_left = self.mx
            board_right = self.mx + self.bw
            board_top = self.my
            board_bot = self.my + self.bh

            if side == "right":
                bx = board_right + 2.4
                by = max(1.0, min(self.svg_h - bh - 1.0, ty - bh / 2.0))
                ax, ay = bx, by + bh / 2.0
                mid_x = board_right + 1.2
                pts = f"{tx:.2f},{ty:.2f} {mid_x:.2f},{ty:.2f} {mid_x:.2f},{ay:.2f} {ax:.2f},{ay:.2f}"
            elif side == "left":
                bx = max(0.8, board_left - 2.4 - bw)
                by = max(1.0, min(self.svg_h - bh - 1.0, ty - bh / 2.0))
                ax, ay = bx + bw, by + bh / 2.0
                mid_x = board_left - 1.2
                pts = f"{tx:.2f},{ty:.2f} {mid_x:.2f},{ty:.2f} {mid_x:.2f},{ay:.2f} {ax:.2f},{ay:.2f}"
            elif side == "top":
                bx = max(1.0, min(self.svg_w - bw - 1.0, tx - bw / 2.0))
                by = max(1.0, board_top - 2.4 - bh)
                ax, ay = bx + bw / 2.0, by + bh
                mid_y = board_top - 1.2
                pts = f"{tx:.2f},{ty:.2f} {tx:.2f},{mid_y:.2f} {ax:.2f},{mid_y:.2f} {ax:.2f},{ay:.2f}"
            else:  # bottom
                bx = max(1.0, min(self.svg_w - bw - 1.0, tx - bw / 2.0))
                by = min(self.svg_h - bh - 1.0, board_bot + 2.4)
                ax, ay = bx + bw / 2.0, by
                mid_y = board_bot + 1.2
                pts = f"{tx:.2f},{ty:.2f} {tx:.2f},{mid_y:.2f} {ax:.2f},{mid_y:.2f} {ax:.2f},{ay:.2f}"

            # Crisp white-halo leader line + colored inner stroke
            lines.append(
                f'    <polyline points="{pts}" fill="none" stroke="#FFFFFF" stroke-width="1.15" '
                f'stroke-linecap="round" stroke-linejoin="round" opacity="0.92"/>'
            )
            lines.append(
                f'    <polyline points="{pts}" fill="none" stroke="{badge_col}" stroke-width="0.52" '
                f'stroke-linecap="round" stroke-linejoin="round"/>'
            )
            # Precision target dot
            lines.append(f'    <circle cx="{tx:.2f}" cy="{ty:.2f}" r="1.05" fill="{badge_col}" stroke="#FFFFFF" stroke-width="0.45"/>')
            # Outside pill badge
            lines.append(f'    <rect x="{bx+0.25:.2f}" y="{by+0.35:.2f}" width="{bw:.2f}" height="{bh:.2f}" rx="2.3" fill="#0F172A" opacity="0.16"/>')
            lines.append(f'    <rect x="{bx:.2f}" y="{by:.2f}" width="{bw:.2f}" height="{bh:.2f}" rx="2.3" fill="{badge_col}"/>')
            lines.append(
                f'    <text x="{bx + bw/2:.2f}" y="{by + bh/2 + 0.78:.2f}" text-anchor="middle" '
                f'fill="#FFFFFF" font-family="Titillium Web" font-weight="bold" font-size="2.25">{escape(label)}</text>'
            )

        lines.append("  </g>")
        return "\n".join(lines)

    def build_svg(self, installed, active, bottom=False, with_chip=False, with_battery=False,
                  callout=None, title="", margin_x=4.0, margin_y=4.0, dim_installed=True,
                  margin_r=None, margin_b=None) -> str:
        self.mx = margin_x
        self.my = margin_y
        self.mx_r = margin_r
        self.my_b = margin_b

        parts = [
            '<?xml version="1.0" encoding="UTF-8"?>',
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.svg_w:.2f}mm" height="{self.svg_h:.2f}mm" '
            f'viewBox="0 0 {self.svg_w:.2f} {self.svg_h:.2f}">',
            f'  <title>{escape(title)}</title>',
            self.render_pcb_layer(bottom),
            self.render_copper_layer(bottom),
            self.render_silkscreen_layer(bottom),
            self.render_pads_layer(bottom),
        ]

        # Previously installed components (softly dimmed during active steps -> Spotlight effect!)
        if installed:
            inst_op = 0.48 if (dim_installed and active) else 1.0
            parts.append('  <g id="Components-Installed">')
            for ename in installed:
                is_bot = self.elements[ename]["rot"].startswith("M")
                if is_bot == bottom:
                    parts.append(self.render_component(
                        ename, opacity=inst_op, bottom=bottom,
                        with_chip=(ename == "IC1" and with_chip),
                        with_battery=(ename == "U$2" and with_battery)
                    ))
            parts.append("  </g>")

        # Active step components in 100% full color + clean Option-D focus frames & outside callouts
        if active:
            parts.append('  <g id="Components-Current-Step">')
            for ename in active:
                is_bot = self.elements[ename]["rot"].startswith("M")
                if is_bot == bottom:
                    parts.append(self.render_component(
                        ename, opacity=1.0, bottom=bottom,
                        with_chip=(ename == "IC1" and with_chip),
                        with_battery=(ename == "U$2" and with_battery)
                    ))
            parts.append("  </g>")
            parts.append(self.render_focus_frames_and_callout(active, callout=callout, bottom=bottom))

        # Clean top-right "RÜCKSEITE" indicator outside the PCB for bottom views
        if bottom:
            bx = self.mx + self.bw - 20.5
            by = max(1.0, self.my - 5.8)
            parts.append('  <g id="Side-Badge">')
            parts.append(f'    <rect x="{bx:.2f}" y="{by:.2f}" width="20.5" height="4.0" rx="1.4" fill="#1E293B"/>')
            parts.append(f'    <text x="{bx+10.25:.2f}" y="{by+2.0+0.70:.2f}" text-anchor="middle" fill="#FFFFFF" font-family="Titillium Web" font-weight="bold" font-size="2.0">RÜCKSEITE</text>')
            parts.append("  </g>")

        parts.append("</svg>\n")
        return "\n".join(parts)

    def build_inlay_cutout_svg(self) -> str:
        w_tot = self.bw + 10.0
        h_tot = self.bh + 10.0
        ox, oy = 5.0, 5.0
        pad = 0.6
        return f'''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="{w_tot:.2f}mm" height="{h_tot:.2f}mm" viewBox="0 0 {w_tot:.2f} {h_tot:.2f}">
  <title>Tiny Arc Buddy - 1:1 Laser Cutout for Foam Transport Inlay</title>
  <g id="PCB-Exact-Outline">
    <rect x="{ox:.3f}" y="{oy:.3f}" width="{self.bw:.3f}" height="{self.bh:.3f}" rx="4.0" ry="4.0"
          fill="none" stroke="#2563EB" stroke-width="0.15" stroke-dasharray="1.5,1.0"/>
  </g>
  <g id="Laser-Cut-Foam-0.6mm-Clearance">
    <rect x="{ox - pad:.3f}" y="{oy - pad:.3f}" width="{self.bw + 2*pad:.3f}" height="{self.bh + 2*pad:.3f}" rx="4.6" ry="4.6"
          fill="none" stroke="#FF0000" stroke-width="0.10"/>
  </g>
</svg>
'''


def write_standalone_components():
    COMP_DIR.mkdir(parents=True, exist_ok=True)
    generated = []

    def save_comp(fname, title, w, h, body):
        svg = (
            f'<?xml version="1.0" encoding="UTF-8"?>\n'
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}mm" height="{h}mm" viewBox="0 0 {w} {h}">\n'
            f'  <title>{escape(title)}</title>\n'
            f'{body}\n'
            f'</svg>\n'
        )
        (COMP_DIR / fname).write_text(svg, encoding="utf-8")
        generated.append((fname, title))

    for key, fname, title in [
        ("10k",  "comp_resistor_10k.svg",  "Widerstand 10 kOhm (1%, 3x)"),
        ("68k",  "comp_resistor_68k.svg",  "Widerstand 68 kOhm (1%, 1x)"),
        ("680R", "comp_resistor_680r.svg", "Widerstand 680 Ohm (1%, 1x)"),
    ]:
        bands, desc = RESISTOR_BANDS[key]
        band_rects = "\n".join(
            f'    <rect x="{bx}" y="3.7" width="2.7" height="11.6" fill="{col}"'
            + (' stroke="#475569" stroke-width="0.35"' if col == "#CBD5E1" else "")
            + "/>"
            for bx, col in zip([14.2, 18.6, 23.0, 27.4, 33.8], bands)
        )
        body = f'''  <g id="Resistor">
    <line x1="2" y1="9.5" x2="48" y2="9.5" stroke="#94A3B8" stroke-width="2.2" stroke-linecap="round"/>
    <rect x="10.5" y="3.5" width="29.0" height="12.0" rx="4.0" fill="{RESISTOR_BODY_FILL}" stroke="{RESISTOR_BODY_STROKE}" stroke-width="0.8"/>
{band_rects}
    <rect x="12.8" y="4.6" width="24.4" height="1.5" rx="0.7" fill="#FFFFFF" opacity="0.24"/>
    <text x="25" y="21.2" text-anchor="middle" fill="#334155" font-family="Titillium Web" font-weight="bold" font-size="2.25">{escape(desc)}</text>
  </g>'''
        save_comp(fname, title, 50, 24, body)

    save_comp("comp_dip_switch.svg", "1-fach DIP-Schalter (Sound ON/OFF)", 40, 20, '''  <g id="DIP-Switch">
    <rect x="5" y="3.0" width="30" height="14.0" rx="1.8" fill="#DC2626" stroke="#7F1D1D" stroke-width="0.75"/>
    <!-- Clean centered switch cavity (no cluttered ON text!) -->
    <rect x="9.5" y="6.5" width="21.0" height="7.0" rx="0.9" fill="#1F2937"/>
    <rect x="10.8" y="7.3" width="7.4" height="5.4" rx="0.7" fill="#F8FAFC" stroke="#94A3B8" stroke-width="0.5"/>
  </g>''')

    pins = "\n".join(
        f'    <circle cx="{px}" cy="{py}" r="1.45" fill="#CBD5E1" stroke="#475569" stroke-width="0.4"/>'
        for px in (12, 28) for py in (5.8, 10.8, 15.8, 20.8)
    )
    save_comp("comp_dil8_socket.svg", "DIL-8 Sockel (Kerbe oben!)", 40, 29, f'''  <g id="DIL8-Socket">
    <rect x="9" y="2.8" width="22" height="21" rx="1.2" fill="#1E293B" stroke="#0F172A" stroke-width="0.7"/>
    <rect x="15.5" y="5.8" width="9" height="15" rx="0.8" fill="#475569"/>
{pins}
    <path d="M 16.8 2.8 A 3.2 3.2 0 0 0 23.2 2.8 Z" fill="#FF6B00" stroke="#FFFFFF" stroke-width="0.5"/>
    <text x="20" y="27.6" text-anchor="middle" fill="#D97706" font-family="Titillium Web" font-weight="bold" font-size="2.75">Kerbe oben!</text>
  </g>''')

    save_comp("comp_tactile_button.svg", "Drucktaster 6x6 mm (3x)", 36, 25, '''  <g id="Tactile-Button">
    <rect x="7.5" y="2.5" width="21" height="20" rx="1.8" fill="#334155" stroke="#0F172A" stroke-width="0.7"/>
    <rect x="9.3" y="4.3" width="17.4" height="16.4" rx="1.1" fill="#CBD5E1" stroke="#64748B" stroke-width="0.5"/>
    <circle cx="11.8" cy="6.8" r="1.15" fill="#334155"/><circle cx="24.2" cy="6.8" r="1.15" fill="#334155"/>
    <circle cx="11.8" cy="18.2" r="1.15" fill="#334155"/><circle cx="24.2" cy="18.2" r="1.15" fill="#334155"/>
    <circle cx="18" cy="12.5" r="5.6" fill="#1E293B" stroke="#0F172A" stroke-width="0.7"/>
  </g>''')

    save_comp("comp_led_3mm.svg", "LED 3 mm (+ langes Bein!)", 40, 34, '''  <g id="LED-3mm">
    <line x1="16" y1="15" x2="16" y2="29.5" stroke="#94A3B8" stroke-width="1.5" stroke-linecap="round"/>
    <line x1="24" y1="15" x2="24" y2="24.0" stroke="#94A3B8" stroke-width="1.5" stroke-linecap="round"/>
    <path d="M 13 14.2 L 13 8.2 A 7 7 0 0 1 27 8.2 L 27 14.2 Z" fill="#22C55E" stroke="#14532D" stroke-width="0.7"/>
    <rect x="11.5" y="13.8" width="16.2" height="2.4" rx="0.6" fill="#16A34A" stroke="#14532D" stroke-width="0.6"/>
    <text x="9.5" y="27.2" text-anchor="middle" fill="#DC2626" font-family="Titillium Web" font-weight="bold" font-size="4.6">+</text>
    <text x="9.5" y="31.5" text-anchor="middle" fill="#DC2626" font-family="Titillium Web" font-weight="bold" font-size="2.75">lang</text>
    <text x="31.0" y="23.5" text-anchor="middle" fill="#334155" font-family="Titillium Web" font-weight="bold" font-size="4.6">−</text>
    <text x="31.0" y="27.6" text-anchor="middle" fill="#334155" font-family="Titillium Web" font-weight="bold" font-size="2.55">kurz</text>
  </g>''')

    save_comp("comp_slider_switch.svg", "Power-Schiebeschalter", 40, 24, '''  <g id="Slider-Switch">
    <rect x="16.0" y="2.0" width="8.0" height="7.2" rx="0.9" fill="#1E293B" stroke="#0F172A" stroke-width="0.6"/>
    <rect x="5.5" y="8.5" width="29.0" height="10.8" rx="1.1" fill="#CBD5E1" stroke="#475569" stroke-width="0.75"/>
    <line x1="11" y1="19.3" x2="11" y2="23.2" stroke="#94A3B8" stroke-width="1.45"/>
    <line x1="20" y1="19.3" x2="20" y2="23.2" stroke="#94A3B8" stroke-width="1.45"/>
    <line x1="29" y1="19.3" x2="29" y2="23.2" stroke="#94A3B8" stroke-width="1.45"/>
  </g>''')

    save_comp("comp_buzzer.svg", "Passiver Buzzer 12 mm", 36, 26, '''  <g id="Buzzer">
    <circle cx="18" cy="13.0" r="11.2" fill="#1E293B" stroke="#0F172A" stroke-width="0.8"/>
    <circle cx="18" cy="13.0" r="2.8" fill="#090D16" stroke="#475569" stroke-width="0.6"/>
    <text x="18" y="7.4" text-anchor="middle" fill="#F8FAFC" font-family="Titillium Web" font-weight="bold" font-size="4.4">+</text>
  </g>''')

    save_comp("comp_cr2032_holder.svg", "CR2032 Halter (RÜCKSEITE!)", 40, 33, '''  <g id="CR2032-Holder">
    <circle cx="20" cy="12.5" r="10.5" fill="#1E293B" stroke="#0F172A" stroke-width="0.7"/>
    <circle cx="20" cy="12.5" r="8.8" fill="#334155"/>
    <rect x="16" y="20.5" width="8" height="5.8" rx="0.8" fill="#1E293B"/>
    <path d="M 11.5 10.0 L 28.5 10.0 L 26.8 15.5 L 13.2 15.5 Z" fill="#E2E8F0" stroke="#64748B" stroke-width="0.5"/>
    <text x="20" y="13.9" text-anchor="middle" fill="#1E293B" font-family="Titillium Web" font-weight="bold" font-size="2.7">CR2032 +</text>
    <text x="20" y="30.8" text-anchor="middle" fill="#DC2626" font-family="Titillium Web" font-weight="bold" font-size="2.75">AUF RÜCKSEITE!</text>
  </g>''')

    save_comp("comp_oled_096.svg", "0,96-Zoll OLED Display", 40, 34, '''  <g id="OLED-096">
    <rect x="5" y="2.0" width="30" height="30" rx="1.4" fill="#1D4ED8" stroke="#1E3A8A" stroke-width="0.75"/>
    <circle cx="13.5" cy="4.8" r="1.05" fill="#E2E8F0"/><circle cx="17.8" cy="4.8" r="1.05" fill="#E2E8F0"/>
    <circle cx="22.2" cy="4.8" r="1.05" fill="#E2E8F0"/><circle cx="26.5" cy="4.8" r="1.05" fill="#E2E8F0"/>
    <rect x="6.8" y="7.8" width="26.4" height="18.4" rx="0.7" fill="#0B0F19" stroke="#334155" stroke-width="0.5"/>
    <!-- Cute Tiny Arc Buddy retro handheld splash logo -->
    <rect x="13.8" y="10.2" width="12.4" height="13.4" rx="1.6" fill="none" stroke="#38BDF8" stroke-width="0.9"/>
    <rect x="15.6" y="11.8" width="8.8" height="6.0" rx="0.5" fill="none" stroke="#38BDF8" stroke-width="0.6"/>
    <line x1="18.1" y1="13.5" x2="18.1" y2="14.9" stroke="#38BDF8" stroke-width="0.75" stroke-linecap="round"/>
    <line x1="21.9" y1="13.5" x2="21.9" y2="14.9" stroke="#38BDF8" stroke-width="0.75" stroke-linecap="round"/>
    <path d="M 17.9 15.9 Q 20.0 17.4 22.1 15.9" fill="none" stroke="#38BDF8" stroke-width="0.65" stroke-linecap="round"/>
    <line x1="15.9" y1="20.6" x2="18.5" y2="20.6" stroke="#38BDF8" stroke-width="0.75" stroke-linecap="round"/>
    <line x1="17.2" y1="19.3" x2="17.2" y2="21.9" stroke="#38BDF8" stroke-width="0.75" stroke-linecap="round"/>
    <circle cx="22.0" cy="21.0" r="0.7" fill="#38BDF8"/>
    <circle cx="23.8" cy="19.9" r="0.7" fill="#38BDF8"/>
  </g>''')

    save_comp("comp_cr2032_battery.svg", "3V Knopfzelle CR2032 (+ oben!)", 36, 26, '''  <g id="CR2032-Battery">
    <circle cx="18" cy="13.0" r="11.2" fill="#CBD5E1" stroke="#475569" stroke-width="0.75"/>
    <circle cx="18" cy="13.0" r="9.6" fill="#F1F5F9" stroke="#94A3B8" stroke-width="0.4"/>
    <text x="18" y="9.2" text-anchor="middle" fill="#1E293B" font-family="Titillium Web" font-weight="bold" font-size="4.8">+</text>
    <text x="18" y="14.6" text-anchor="middle" fill="#1E293B" font-family="Titillium Web" font-weight="bold" font-size="3.3">CR2032</text>
    <text x="18" y="18.4" text-anchor="middle" fill="#475569" font-family="Titillium Web" font-weight="bold" font-size="2.45">3V LITHIUM</text>
  </g>''')

    ic_pins = "\n".join(
        f'    <rect x="{px}" y="{py}" width="2.4" height="1.4" fill="#CBD5E1" stroke="#475569" stroke-width="0.3"/>'
        for px in (9.6, 28.0) for py in (5.5, 9.5, 13.5, 17.5)
    )
    save_comp("comp_attiny85.svg", "ATtiny85 Mikrocontroller (DIP-8)", 40, 28, f'''  <g id="ATtiny85">
{ic_pins}
    <rect x="12" y="3.0" width="16" height="19" rx="0.9" fill="#111827" stroke="#334155" stroke-width="0.7"/>
    <path d="M 17.2 3.0 A 2.8 2.8 0 0 0 22.8 3.0 Z" fill="#FF6B00"/>
    <circle cx="15.2" cy="6.5" r="1.1" fill="#F8FAFC"/>
    <text x="20" y="14.0" text-anchor="middle" fill="#E2E8F0" font-family="Consolas" font-weight="bold" font-size="2.7">ATtiny85</text>
    <text x="20" y="26.4" text-anchor="middle" fill="#D97706" font-family="Titillium Web" font-weight="bold" font-size="2.75">Kerbe oben!</text>
  </g>''')

    # 14th kit item: Lead-free solder wire coil (Lötzinn)
    save_comp("comp_solder_wire.svg", "Lötzinn (bleifrei)", 40, 26, '''  <g id="Solder-Wire">
    <!-- Protruding shiny solder wire tail (right) -->
    <path d="M 27.5 14.5 C 32.0 14.5 34.5 10.5 36.8 6.8" fill="none" stroke="#475569" stroke-width="2.1" stroke-linecap="round"/>
    <path d="M 27.5 14.5 C 32.0 14.5 34.5 10.5 36.8 6.8" fill="none" stroke="#E2E8F0" stroke-width="1.2" stroke-linecap="round"/>
    <!-- Concentric wound metallic silver solder wire rings -->
    <circle cx="18.0" cy="13.2" r="10.2" fill="none" stroke="#475569" stroke-width="2.3"/>
    <circle cx="18.0" cy="13.2" r="10.2" fill="none" stroke="#CBD5E1" stroke-width="1.35"/>
    <circle cx="18.0" cy="13.2" r="8.1" fill="none" stroke="#475569" stroke-width="2.2"/>
    <circle cx="18.0" cy="13.2" r="8.1" fill="none" stroke="#F1F5F9" stroke-width="1.3"/>
    <circle cx="18.0" cy="13.2" r="6.0" fill="none" stroke="#475569" stroke-width="2.1"/>
    <circle cx="18.0" cy="13.2" r="6.0" fill="none" stroke="#CBD5E1" stroke-width="1.25"/>
    <!-- Specular highlights on coil -->
    <path d="M 11.2 7.2 A 9.2 9.2 0 0 1 17.5 4.0" fill="none" stroke="#FFFFFF" stroke-width="0.65" stroke-linecap="round" opacity="0.85"/>
    <path d="M 13.0 9.0 A 6.8 6.8 0 0 1 17.5 6.4" fill="none" stroke="#FFFFFF" stroke-width="0.55" stroke-linecap="round" opacity="0.8"/>
    <!-- Small binding clip holding the coil neat -->
    <rect x="7.0" y="11.6" width="5.8" height="3.2" rx="0.7" fill="#542282" stroke="#371357" stroke-width="0.35"/>
  </g>''')

    # Combined 3-resistor reference card for Step 1 (shows all 3 resistor types & 5-band codes!)
    all3_specs = [
        ("680R (1x)", "680R", "Blau-Grau-Schw.-Schw.-Br."),
        ("10k (3x)",  "10k",  "Braun-Schw.-Schw.-Rot-Br."),
        ("68k (1x)",  "68k",  "Blau-Grau-Schw.-Rot-Br."),
    ]
    all3_parts = []
    for idx, (hdr_lbl, key, col_short) in enumerate(all3_specs):
        bands, _ = RESISTOR_BANDS[key]
        ox = 1.0 + idx * 24.5
        all3_parts.append(f'    <rect x="{ox:.1f}" y="0.6" width="23.2" height="16.8" rx="1.6" fill="#F8FAFC" stroke="#CBD5E1" stroke-width="0.35"/>')
        all3_parts.append(f'    <text x="{ox+11.6:.1f}" y="4.2" text-anchor="middle" fill="#542282" font-family="Consolas" font-weight="bold" font-size="2.7">{hdr_lbl}</text>')
        all3_parts.append(f'    <line x1="{ox+1.6:.1f}" y1="9.2" x2="{ox+21.6:.1f}" y2="9.2" stroke="#94A3B8" stroke-width="0.85" stroke-linecap="round"/>')
        all3_parts.append(f'    <rect x="{ox+4.6:.1f}" y="6.6" width="14.0" height="5.2" rx="1.8" fill="#7DD3FC" stroke="#0369A1" stroke-width="0.38"/>')
        for bpos, col in zip([1.7, 3.9, 6.1, 8.3, 11.4], bands):
            st = ' stroke="#475569" stroke-width="0.16"' if col == "#CBD5E1" else ""
            all3_parts.append(f'    <rect x="{ox+4.6+bpos:.2f}" y="6.75" width="1.35" height="4.9" fill="{col}"{st}/>')
        all3_parts.append(f'    <text x="{ox+11.6:.1f}" y="15.3" text-anchor="middle" fill="#334155" font-family="Titillium Web" font-size="1.62">{col_short}</text>')
    save_comp("comp_resistors_all3.svg", "Alle 3 Widerstandswerte (680R, 10k, 68k)", 74.2, 18.0,
              '  <g id="Resistors-All3">\n' + "\n".join(all3_parts) + '\n  </g>')

    # --------------------------------------------------------------------------
    # Clean text-free, tightly-cropped mini component icons for step title bars
    # (No frame, no +/-/text labels -> sit cleanly inline right next to titles!)
    # --------------------------------------------------------------------------
    r_bands = RESISTOR_BANDS["10k"][0]
    r_mini_bands = "\n".join(
        f'    <rect x="{bx:.2f}" y="1.6" width="1.35" height="6.8" fill="{col}"/>'
        for bx, col in zip([7.6, 9.8, 12.0, 14.2, 17.5], r_bands)
    )
    save_comp("mini_resistor.svg", "Mini: Widerstand", 26, 10, f'''  <g id="Mini-Resistor">
    <line x1="1.0" y1="5.0" x2="25.0" y2="5.0" stroke="#64748B" stroke-width="1.35" stroke-linecap="round"/>
    <rect x="5.6" y="1.5" width="14.8" height="7.0" rx="2.4" fill="{RESISTOR_BODY_FILL}" stroke="{RESISTOR_BODY_STROKE}" stroke-width="0.65"/>
{r_mini_bands}
    <rect x="7.0" y="2.2" width="12.0" height="0.9" rx="0.45" fill="#FFFFFF" opacity="0.28"/>
  </g>''')

    save_comp("mini_tactile_button.svg", "Mini: Drucktaster", 20, 20, '''  <g id="Mini-Tactile-Button">
    <rect x="1.2" y="1.2" width="17.6" height="17.6" rx="1.6" fill="#334155" stroke="#0F172A" stroke-width="0.7"/>
    <rect x="2.8" y="2.8" width="14.4" height="14.4" rx="1.0" fill="#CBD5E1" stroke="#475569" stroke-width="0.5"/>
    <circle cx="5.0" cy="5.0" r="1.0" fill="#334155"/><circle cx="15.0" cy="5.0" r="1.0" fill="#334155"/>
    <circle cx="5.0" cy="15.0" r="1.0" fill="#334155"/><circle cx="15.0" cy="15.0" r="1.0" fill="#334155"/>
    <circle cx="10.0" cy="10.0" r="4.8" fill="#1E293B" stroke="#0F172A" stroke-width="0.7"/>
  </g>''')

    mini_sock_pins = "\n".join(
        f'    <circle cx="{px}" cy="{py}" r="1.25" fill="#CBD5E1" stroke="#475569" stroke-width="0.4"/>'
        for px in (4.2, 13.8) for py in (4.2, 8.2, 12.2, 16.2)
    )
    save_comp("mini_dil8_socket.svg", "Mini: DIL-8 Sockel", 18, 20, f'''  <g id="Mini-DIL8-Socket">
    <rect x="1.4" y="1.0" width="15.2" height="18.0" rx="1.1" fill="#1E293B" stroke="#0F172A" stroke-width="0.7"/>
    <rect x="6.2" y="3.6" width="5.6" height="12.8" rx="0.7" fill="#475569"/>
{mini_sock_pins}
    <path d="M 6.4 1.0 A 2.6 2.6 0 0 0 11.6 1.0 Z" fill="#FF6B00" stroke="#FFFFFF" stroke-width="0.45"/>
  </g>''')

    save_comp("mini_dip_switch.svg", "Mini: 1P DIP-Schalter", 26, 13, '''  <g id="Mini-DIP-Switch">
    <rect x="1.0" y="1.0" width="24.0" height="11.0" rx="1.5" fill="#DC2626" stroke="#7F1D1D" stroke-width="0.7"/>
    <rect x="4.6" y="3.7" width="16.8" height="5.6" rx="0.8" fill="#1F2937"/>
    <rect x="5.6" y="4.3" width="6.0" height="4.4" rx="0.6" fill="#F8FAFC" stroke="#64748B" stroke-width="0.45"/>
  </g>''')

    save_comp("mini_cr2032_holder.svg", "Mini: CR2032 Batteriehalter", 20, 22, '''  <g id="Mini-CR2032-Holder">
    <circle cx="10.0" cy="9.5" r="8.4" fill="#1E293B" stroke="#0F172A" stroke-width="0.7"/>
    <circle cx="10.0" cy="9.5" r="6.8" fill="#334155"/>
    <rect x="6.8" y="15.8" width="6.4" height="5.0" rx="0.8" fill="#1E293B" stroke="#0F172A" stroke-width="0.5"/>
    <path d="M 3.4 7.6 L 16.6 7.6 L 15.2 11.8 L 4.8 11.8 Z" fill="#E2E8F0" stroke="#475569" stroke-width="0.5"/>
  </g>''')

    save_comp("mini_oled_096.svg", "Mini: 0,96-Zoll OLED Display", 20, 20, '''  <g id="Mini-OLED">
    <rect x="1.0" y="1.0" width="18.0" height="18.0" rx="1.1" fill="#1D4ED8" stroke="#1E3A8A" stroke-width="0.65"/>
    <circle cx="6.2" cy="2.8" r="0.7" fill="#E2E8F0"/><circle cx="8.7" cy="2.8" r="0.7" fill="#E2E8F0"/>
    <circle cx="11.3" cy="2.8" r="0.7" fill="#E2E8F0"/><circle cx="13.8" cy="2.8" r="0.7" fill="#E2E8F0"/>
    <rect x="2.2" y="4.6" width="15.6" height="11.2" rx="0.5" fill="#0B0F19" stroke="#334155" stroke-width="0.45"/>
    <rect x="6.2" y="6.1" width="7.6" height="8.2" rx="1.0" fill="none" stroke="#38BDF8" stroke-width="0.75"/>
    <rect x="7.4" y="7.1" width="5.2" height="3.6" rx="0.35" fill="none" stroke="#38BDF8" stroke-width="0.5"/>
    <circle cx="9.1" cy="8.7" r="0.45" fill="#38BDF8"/><circle cx="10.9" cy="8.7" r="0.45" fill="#38BDF8"/>
    <circle cx="11.3" cy="12.5" r="0.5" fill="#38BDF8"/><line x1="7.6" y1="12.4" x2="9.4" y2="12.4" stroke="#38BDF8" stroke-width="0.6" stroke-linecap="round"/>
  </g>''')

    save_comp("mini_led_3mm.svg", "Mini: LED 3 mm", 14, 24, '''  <g id="Mini-LED">
    <line x1="4.8" y1="11.5" x2="4.8" y2="22.8" stroke="#64748B" stroke-width="1.4" stroke-linecap="round"/>
    <line x1="9.2" y1="11.5" x2="9.2" y2="17.8" stroke="#64748B" stroke-width="1.4" stroke-linecap="round"/>
    <path d="M 2.6 10.6 L 2.6 5.6 A 4.4 4.4 0 0 1 11.4 5.6 L 11.4 10.6 Z" fill="#22C55E" stroke="#14532D" stroke-width="0.65"/>
    <rect x="1.6" y="10.2" width="10.4" height="2.0" rx="0.5" fill="#16A34A" stroke="#14532D" stroke-width="0.55"/>
    <path d="M 4.4 5.2 A 2.4 2.4 0 0 1 6.8 3.2" fill="none" stroke="#BBF7D0" stroke-width="0.65" stroke-linecap="round"/>
  </g>''')

    save_comp("mini_slider_switch.svg", "Mini: Power-Schiebeschalter", 26, 18, '''  <g id="Mini-Slider-Switch">
    <rect x="10.0" y="1.0" width="6.0" height="5.5" rx="0.7" fill="#1E293B" stroke="#0F172A" stroke-width="0.6"/>
    <rect x="1.4" y="6.0" width="23.2" height="7.8" rx="0.9" fill="#CBD5E1" stroke="#334155" stroke-width="0.75"/>
    <line x1="6.0" y1="13.8" x2="6.0" y2="17.0" stroke="#64748B" stroke-width="1.4" stroke-linecap="round"/>
    <line x1="13.0" y1="13.8" x2="13.0" y2="17.0" stroke="#64748B" stroke-width="1.4" stroke-linecap="round"/>
    <line x1="20.0" y1="13.8" x2="20.0" y2="17.0" stroke="#64748B" stroke-width="1.4" stroke-linecap="round"/>
  </g>''')

    save_comp("mini_buzzer.svg", "Mini: Passiver Buzzer", 20, 20, '''  <g id="Mini-Buzzer">
    <circle cx="10.0" cy="10.0" r="8.8" fill="#1E293B" stroke="#0F172A" stroke-width="0.75"/>
    <circle cx="10.0" cy="10.0" r="7.2" fill="none" stroke="#475569" stroke-width="0.45"/>
    <circle cx="10.0" cy="10.0" r="2.4" fill="#090D16" stroke="#64748B" stroke-width="0.55"/>
  </g>''')

    save_comp("mini_cr2032_battery.svg", "Mini: CR2032 Knopfzelle", 20, 20, '''  <g id="Mini-CR2032-Battery">
    <circle cx="10.0" cy="10.0" r="8.8" fill="#CBD5E1" stroke="#334155" stroke-width="0.8"/>
    <circle cx="10.0" cy="10.0" r="7.2" fill="#F1F5F9" stroke="#64748B" stroke-width="0.45"/>
    <path d="M 5.4 6.2 A 6.2 6.2 0 0 1 11.2 4.0" fill="none" stroke="#FFFFFF" stroke-width="0.85" stroke-linecap="round"/>
  </g>''')

    mini_ic_pins = "\n".join(
        f'    <rect x="{px}" y="{py}" width="2.4" height="1.35" fill="#CBD5E1" stroke="#334155" stroke-width="0.35"/>'
        for px in (1.0, 16.6) for py in (3.4, 7.2, 11.0, 14.8)
    )
    save_comp("mini_attiny85.svg", "Mini: ATtiny85 Mikrocontroller", 20, 20, f'''  <g id="Mini-ATtiny85">
{mini_ic_pins}
    <rect x="3.4" y="1.0" width="13.2" height="18.0" rx="0.9" fill="#111827" stroke="#334155" stroke-width="0.7"/>
    <path d="M 7.5 1.0 A 2.5 2.5 0 0 0 12.5 1.0 Z" fill="#FF6B00"/>
    <circle cx="6.2" cy="4.2" r="1.05" fill="#F8FAFC"/>
  </g>''')

    return generated


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    board = EagleBoard(BRD_PATH)

    # 1. Master SVGs (compact 4 mm margin, full brightness)
    top_all = ["R1", "R2", "R3", "R4", "R5", "LEFT", "RIGHT", "JUMP", "IC1", "S1", "U$1", "LED1", "S4", "SP1"]
    masters = [
        ("master_pcb_bare.svg", "Master PCB (unbestueckt, Vorderseite)",
         board.build_svg([], [], bottom=False, title="Tiny Arc Buddy Bare PCB", margin_x=4.0, margin_y=4.0, dim_installed=False)),
        ("master_pcb_top.svg", "Master PCB (komplett bestueckt, Vorderseite)",
         board.build_svg(top_all, [], bottom=False, with_chip=True, title="Tiny Arc Buddy Complete Top", margin_x=4.0, margin_y=4.0, dim_installed=False)),
        ("master_pcb_bottom.svg", "Master PCB (Rueckseite mit CR2032)",
         board.build_svg(["U$2"], [], bottom=True, with_battery=True, title="Tiny Arc Buddy Complete Bottom", margin_x=4.0, margin_y=7.0, dim_installed=False)),
        ("inlay_cutout_outline.svg", "Laser-Cutout 1:1 fuer Schaumstoff-Inlay", board.build_inlay_cutout_svg()),
    ]
    for fname, _, content in masters:
        (OUT_DIR / fname).write_text(content, encoding="utf-8")

    # 2. 12 Step-by-Step SVGs (Option D: Spotlight + Solid Gold Frames + Outside Callouts with Leader Lines)
    # All 11 assembly steps share IDENTICAL canvas margins (left=25.0, right=2.0, top=8.4, bottom=2.0 -> 81.0x60.4 mm)
    # and callouts are placed exclusively on the left or top side so the purple 54x50 mm PCB sits at the
    # EXACT same scale and (X, Y) alignment across ALL 11 cards in the booklet!
    el = board.elements
    r_xs = [el[r]["x"] for r in ("R1", "R2", "R3", "R4", "R5")]
    r_ys = [el[r]["y"] for r in ("R1", "R2", "R3", "R4", "R5")]
    r_cx = sum(r_xs) / len(r_xs)

    steps_spec = [
        ("step_01_resistors.svg",       "Schritt 1: Alle 5 Widerstaende (3x 10k, 1x 68k, 1x 680R)", ["R1", "R2", "R3", "R4", "R5"], False, False, False, (r_cx + 4.8,             max(r_ys) + 2.4,        "top",    "5 WIDERST.",      "#D97706")),
        ("step_02_buttons.svg",         "Schritt 2: 3x Drucktaster (LEFT, RIGHT, FIRE)",             ["LEFT", "RIGHT", "JUMP"],      False, False, False, (el["LEFT"]["x"] - 3.5,  el["LEFT"]["y"],        "left",   "3x TASTER",       "#D97706")),
        ("step_03_dil8_socket.svg",     "Schritt 3: DIL-8 Sockel (Kerbe OBEN!)",                     ["IC1"],                        False, False, False, (el["IC1"]["x"],         el["IC1"]["y"] + 5.0,   "left",   "KERBE OBEN!",     "#DC2626")),
        ("step_04_dip_switch.svg",      "Schritt 4: 1P DIP-Schalter (S1 - ON rechts!)",              ["S1"],                         False, False, False, (el["S1"]["x"] + 2.9,    el["S1"]["y"] - 2.1,    "left",   "ON RECHTS!",      "#DC2626")),
        ("step_05_cr2032_holder.svg",   "Schritt 5: CR2032 Batteriehalter (RÜCKSEITE!)",             ["U$2"],                        True,  False, False, (el["U$2"]["x"] + 11.0,  el["U$2"]["y"],         "left",   "RÜCKSEITE!",      "#DC2626")),
        ("step_06_oled.svg",            "Schritt 6: 0,96-Zoll OLED Display",                         ["U$1"],                        False, False, False, (el["U$1"]["x"],         el["U$1"]["y"] - 1.8,   "top",    "GERADE LÖTEN",    "#D97706")),
        ("step_07_led.svg",             "Schritt 7: LED 3 mm (+ langes Bein OBEN!)",                 ["LED1"],                       False, False, False, (el["LED1"]["x"],        el["LED1"]["y"] + 1.3,  "left",   "+ LANG OBEN!",    "#DC2626")),
        ("step_08_slider_switch.svg",   "Schritt 8: Power-Schiebeschalter (S4)",                     ["S4"],                         False, False, False, (el["S4"]["x"],          el["S4"]["y"] + 2.3,    "top",    "POWER-SCHALTER",  "#D97706")),
        ("step_09_buzzer.svg",          "Schritt 9: Passiver Buzzer (+ OBEN!)",                      ["SP1"],                        False, False, False, (el["SP1"]["x"],         el["SP1"]["y"] + 3.6,   "top",    "+ OBEN!",         "#DC2626")),
        ("step_10_insert_battery.svg",  "Schritt 10: CR2032 Batterie einsetzen (+ sichtbar!)",       ["U$2"],                        True,  False, True,  (el["U$2"]["x"] + 11.0,  el["U$2"]["y"],         "left",   "+ SICHTBAR!",     "#16A34A")),
        ("step_11_insert_attiny85.svg", "Schritt 11: ATtiny85 mit Tutorin einsetzen (Kerbe!)",       ["IC1"],                        False, True,  False, (el["IC1"]["x"],         el["IC1"]["y"] + 4.7,   "left",   "MIT TUTORIN!",    "#DC2626")),
        ("step_12_finished.svg",        "Schritt 12: Fertiger Tiny Arc Buddy!",                      [],                             False, True,  True,  None),
    ]

    # Uniform fixed canvas for all 11 assembly steps -> 100% identical PCB scale & alignment!
    STEP_ML, STEP_MR, STEP_MT, STEP_MB = 25.0, 2.0, 8.4, 2.0

    installed_so_far = []
    step_list = []
    for fname, title, active, is_bottom, with_chip, with_bat, callout in steps_spec:
        if fname == "step_10_insert_battery.svg":
            prev = [p for p in installed_so_far if p != "U$2"]
            svg = board.build_svg(prev, ["U$2"], bottom=True, with_battery=True, callout=callout, title=title, margin_x=STEP_ML, margin_y=STEP_MT, margin_r=STEP_MR, margin_b=STEP_MB)
        elif fname == "step_11_insert_attiny85.svg":
            prev = [p for p in installed_so_far if p != "IC1"]
            svg = board.build_svg(prev, ["IC1"], bottom=False, with_chip=True, callout=callout, title=title, margin_x=STEP_ML, margin_y=STEP_MT, margin_r=STEP_MR, margin_b=STEP_MB)
        elif fname == "step_12_finished.svg":
            svg = board.build_svg(installed_so_far, [], bottom=False, with_chip=True, with_battery=True, callout=None, title=title, margin_x=4.0, margin_y=4.0, dim_installed=False)
        else:
            svg = board.build_svg(installed_so_far, active, bottom=is_bottom, with_chip=with_chip, with_battery=with_bat, callout=callout, title=title, margin_x=STEP_ML, margin_y=STEP_MT, margin_r=STEP_MR, margin_b=STEP_MB)
            for p in active:
                if p not in installed_so_far:
                    installed_so_far.append(p)
        (OUT_DIR / fname).write_text(svg, encoding="utf-8")
        step_list.append((fname, title))

    comp_list = write_standalone_components()

    def card(src, label):
        return f'    <div class="card"><img src="{src}" alt="{escape(label)}"/><p>{escape(label)}</p></div>'

    master_cards = "\n".join(card(f, t) for f, t, _ in masters)
    step_cards = "\n".join(card(f, t) for f, t in step_list)
    comp_cards = "\n".join(card(f"components/{f}", t) for f, t in comp_list)

    html = f'''<!DOCTYPE html>
<html lang="de">
<head>
<meta charset="UTF-8"/>
<title>Tiny Arc Buddy – Booklet SVG Vorschau (Option D)</title>
<style>
  body {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; background: #f8fafc; color: #0f172a; margin: 0; padding: 28px; }}
  h1 {{ margin-top: 0; color: #542282; }}
  h2 {{ margin-top: 32px; border-bottom: 2px solid #e2e8f0; padding-bottom: 6px; }}
  .grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(260px, 1fr)); gap: 18px; }}
  .card {{ background: #ffffff; border: 1px solid #e2e8f0; border-radius: 12px; padding: 14px; text-align: center; box-shadow: 0 2px 6px rgba(15,23,42,0.05); }}
  .card img {{ max-width: 100%; height: 190px; object-fit: contain; }}
  .card p {{ margin: 10px 0 0; font-size: 13px; font-weight: 600; color: #334155; }}
</style>
</head>
<body>
  <h1>Tiny Arc Buddy – Booklet SVG Assets (Option D: Spotlight + Außen-Callouts)</h1>
  <p>Alle SVGs im Maßstab 1:1 mm mit getrennten Adobe-Illustrator-Ebenen (<code>PCB-Board</code>, <code>Copper-Traces</code>, <code>Silkscreen</code>, <code>Solder-Pads</code>, <code>Components-Installed</code>, <code>Components-Current-Step</code>, <code>Step-Highlights</code>).</p>

  <h2>Master-Grafiken &amp; Schaumstoff-Inlay</h2>
  <div class="grid">
{master_cards}
  </div>

  <h2>12 Schritt-fuer-Schritt Aufbau-SVGs</h2>
  <div class="grid">
{step_cards}
  </div>

  <h2>13 Einzel-Bauteil-SVGs (fuer InDesign / Bauteil-Legende)</h2>
  <div class="grid">
{comp_cards}
  </div>
</body>
</html>
'''
    (OUT_DIR / "preview.html").write_text(html, encoding="utf-8")
    print(f"Exported Option D: {len(masters)} masters, {len(step_list)} steps, {len(comp_list)} components -> {OUT_DIR}")


if __name__ == "__main__":
    main()
