# -*- coding: utf-8 -*-
"""
diagramkit.py
-------------
A tiny two-backend diagram renderer: build a list of primitives once, then emit
both an editable SVG and a high-DPI PNG from the same layout.

Why two backends rather than SVG + a converter: cairosvg cannot load libcairo on
this Windows machine, and Office 2010 does not import SVG at all. Measuring text
with the real TrueType font (Pillow) and using those metrics for both emitters
keeps the two outputs in agreement.
"""
import os

from PIL import Image, ImageDraw, ImageFont

FONT_DIR = r"C:\Windows\Fonts"
FONT_REG = os.path.join(FONT_DIR, "arial.ttf")
FONT_BOLD = os.path.join(FONT_DIR, "arialbd.ttf")
FONT_ITAL = os.path.join(FONT_DIR, "ariali.ttf")
FONT_MONO = os.path.join(FONT_DIR, "consola.ttf")
SVG_FAMILY = "Arial, Helvetica, sans-serif"
SVG_MONO = "Consolas, 'Courier New', monospace"

# ── palette ─────────────────────────────────────────────────────────────────
INK = "#1A1F2B"          # text and hard borders
MUTED = "#5B6472"        # secondary text
HAIR = "#C6CCD4"         # band separators
WHITE = "#FFFFFF"
ACCENT = "#B4222E"       # Somaiya red — reserved for emphasis and the L2 boundary

ACTOR = ("#EDEFF2", "#5B6472")
UI = ("#E8EFF7", "#2C5F8A")
BACKEND = ("#E7F0ED", "#2F6B5E")
AI = ("#F0EBF6", "#6B4C93")
CHAIN = ("#FBF1DE", "#A97722")
STORE = ("#EEF1F4", "#6B7480")
EXTERNAL = ("#F6F7F8", "#9AA3AF")
STAGE = ("#FFFFFF", "#2C5F8A")
NOTE = ("#FFF8E8", "#C9A227")

_font_cache = {}


def font(size, weight="regular"):
    path = {"regular": FONT_REG, "bold": FONT_BOLD, "italic": FONT_ITAL, "mono": FONT_MONO}[weight]
    key = (path, size)
    if key not in _font_cache:
        _font_cache[key] = ImageFont.truetype(path, size)
    return _font_cache[key]


_measure_img = Image.new("RGB", (8, 8))
_measure = ImageDraw.Draw(_measure_img)


def text_width(s, size, weight="regular"):
    return _measure.textlength(s, font=font(size, weight))


def wrap(s, size, max_w, weight="regular"):
    """Greedy wrap to a pixel width using real font metrics."""
    words, lines, cur = s.split(), [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if text_width(trial, size, weight) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


class Canvas:
    def __init__(self, w, h, bg=WHITE):
        self.w, self.h, self.bg = w, h, bg
        self.items = []

    # -- primitives ---------------------------------------------------------
    def box(self, x, y, w, h, fill=WHITE, stroke=INK, width=1.6, r=8, dash=None):
        self.items.append(("box", dict(x=x, y=y, w=w, h=h, fill=fill, stroke=stroke,
                                       width=width, r=r, dash=dash)))
        return (x, y, w, h)

    def text(self, x, y, s, size=14, weight="regular", color=INK, anchor="start"):
        """y is the TOP of the line. anchor: start | middle | end."""
        self.items.append(("text", dict(x=x, y=y, s=s, size=size, weight=weight,
                                        color=color, anchor=anchor)))

    def line(self, pts, color=MUTED, width=1.6, dash=None, arrow=True, back_arrow=False):
        self.items.append(("line", dict(pts=pts, color=color, width=width, dash=dash,
                                        arrow=arrow, back_arrow=back_arrow)))

    # -- composites ---------------------------------------------------------
    def titled_box(self, x, y, w, h, title, lines=(), fill=WHITE, stroke=INK,
                   title_size=15, body_size=12, r=8, dash=None, width=1.6,
                   title_color=None, body_color=MUTED, mono_body=False, pad=11):
        self.box(x, y, w, h, fill=fill, stroke=stroke, width=width, r=r, dash=dash)
        ty = y + pad
        for ln in wrap(title, title_size, w - 2 * pad, "bold"):
            self.text(x + w / 2, ty, ln, title_size, "bold",
                      title_color or stroke, "middle")
            ty += title_size + 3
        if lines:
            ty += 3
            bw = "mono" if mono_body else "regular"
            for raw in lines:
                for ln in wrap(raw, body_size, w - 2 * pad, bw):
                    self.text(x + pad, ty, ln, body_size, bw, body_color, "start")
                    ty += body_size + 3.5
        return ty

    def chip(self, x, y, s, size=11, fill=NOTE[0], stroke=NOTE[1], color=INK, mono=False):
        weight = "mono" if mono else "regular"
        tw = text_width(s, size, weight)
        w, h = tw + 16, size + 11
        self.box(x, y, w, h, fill=fill, stroke=stroke, width=1.1, r=h / 2)
        self.text(x + w / 2, y + 5.5, s, size, weight, color, "middle")
        return w, h

    def band_label(self, x, y, s, size=10.5):
        self.text(x, y, s.upper(), size, "bold", MUTED, "start")

    def edge_label(self, x, y, s, size=10.5, color=MUTED, anchor="middle", boxed=True):
        if boxed:
            tw = text_width(s, size)
            self.box(x - tw / 2 - 5, y - 3, tw + 10, size + 8, fill=WHITE,
                     stroke="none", width=0, r=3)
        self.text(x, y + 1, s, size, "regular", color, anchor)

    # -- emit ---------------------------------------------------------------
    def to_svg(self):
        out = [
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{self.h}" '
            f'viewBox="0 0 {self.w} {self.h}" font-family="{SVG_FAMILY}">',
            f'<rect width="{self.w}" height="{self.h}" fill="{self.bg}"/>',
        ]
        for kind, p in self.items:
            if kind == "box":
                dash = f' stroke-dasharray="{p["dash"]}"' if p["dash"] else ""
                stroke = "none" if p["stroke"] == "none" else p["stroke"]
                out.append(
                    f'<rect x="{p["x"]:.1f}" y="{p["y"]:.1f}" width="{p["w"]:.1f}" '
                    f'height="{p["h"]:.1f}" rx="{p["r"]:.1f}" fill="{p["fill"]}" '
                    f'stroke="{stroke}" stroke-width="{p["width"]}"{dash}/>')
            elif kind == "text":
                fam = SVG_MONO if p["weight"] == "mono" else SVG_FAMILY
                wt = ' font-weight="700"' if p["weight"] == "bold" else ""
                st = ' font-style="italic"' if p["weight"] == "italic" else ""
                anchor = {"start": "start", "middle": "middle", "end": "end"}[p["anchor"]]
                # SVG y is the baseline; approximate the ascent for the same top edge.
                out.append(
                    f'<text x="{p["x"]:.1f}" y="{p["y"] + p["size"] * 0.82:.1f}" '
                    f'font-family="{fam}" font-size="{p["size"]}"{wt}{st} '
                    f'fill="{p["color"]}" text-anchor="{anchor}">{esc(p["s"])}</text>')
            elif kind == "line":
                pts = " ".join(f"{x:.1f},{y:.1f}" for x, y in p["pts"])
                dash = f' stroke-dasharray="{p["dash"]}"' if p["dash"] else ""
                out.append(
                    f'<polyline points="{pts}" fill="none" stroke="{p["color"]}" '
                    f'stroke-width="{p["width"]}" stroke-linejoin="round" '
                    f'stroke-linecap="round"{dash}/>')
                if p["arrow"]:
                    out.append(self._svg_head(p["pts"][-2], p["pts"][-1], p["color"]))
                if p["back_arrow"]:
                    out.append(self._svg_head(p["pts"][1], p["pts"][0], p["color"]))
        out.append("</svg>")
        return "\n".join(out)

    @staticmethod
    def _head_points(a, b, size=9.0):
        import math
        ang = math.atan2(b[1] - a[1], b[0] - a[0])
        spread = math.radians(24)
        return [
            b,
            (b[0] - size * math.cos(ang - spread), b[1] - size * math.sin(ang - spread)),
            (b[0] - size * math.cos(ang + spread), b[1] - size * math.sin(ang + spread)),
        ]

    def _svg_head(self, a, b, color):
        pts = " ".join(f"{x:.1f},{y:.1f}" for x, y in self._head_points(a, b))
        return f'<polygon points="{pts}" fill="{color}"/>'

    def to_png(self, path, scale=2):
        img = Image.new("RGB", (int(self.w * scale), int(self.h * scale)), self.bg)
        d = ImageDraw.Draw(img)
        S = scale
        for kind, p in self.items:
            if kind == "box":
                xy = [p["x"] * S, p["y"] * S, (p["x"] + p["w"]) * S, (p["y"] + p["h"]) * S]
                stroke = None if p["stroke"] == "none" else p["stroke"]
                r = max(0, p["r"] * S)
                if p["dash"]:
                    d.rounded_rectangle(xy, radius=r, fill=p["fill"])
                    self._dashed_rect(d, xy, r, stroke, p["width"] * S, p["dash"], S)
                else:
                    d.rounded_rectangle(xy, radius=r, fill=p["fill"], outline=stroke,
                                        width=max(1, int(round(p["width"] * S))))
            elif kind == "text":
                f = font(max(1, int(round(p["size"] * S))), p["weight"])
                anchor = {"start": "la", "middle": "ma", "end": "ra"}[p["anchor"]]
                d.text((p["x"] * S, p["y"] * S), p["s"], font=f, fill=p["color"], anchor=anchor)
            elif kind == "line":
                pts = [(x * S, y * S) for x, y in p["pts"]]
                w = max(1, int(round(p["width"] * S)))
                if p["dash"]:
                    for a, b in zip(pts, pts[1:]):
                        self._dashed_seg(d, a, b, p["color"], w, p["dash"], S)
                else:
                    d.line(pts, fill=p["color"], width=w, joint="curve")
                if p["arrow"]:
                    d.polygon(self._head_points(pts[-2], pts[-1], 9.0 * S), fill=p["color"])
                if p["back_arrow"]:
                    d.polygon(self._head_points(pts[1], pts[0], 9.0 * S), fill=p["color"])
        img.save(path, "PNG")
        return path

    @staticmethod
    def _dash_pattern(dash, S):
        parts = [float(v) * S for v in str(dash).replace(",", " ").split()]
        return parts if len(parts) >= 2 else [parts[0], parts[0]]

    def _dashed_seg(self, d, a, b, color, width, dash, S):
        import math
        on, off = self._dash_pattern(dash, S)[:2]
        total = math.hypot(b[0] - a[0], b[1] - a[1])
        if total == 0:
            return
        ux, uy = (b[0] - a[0]) / total, (b[1] - a[1]) / total
        pos, draw = 0.0, True
        while pos < total:
            seg = min(on if draw else off, total - pos)
            if draw:
                d.line([(a[0] + ux * pos, a[1] + uy * pos),
                        (a[0] + ux * (pos + seg), a[1] + uy * (pos + seg))],
                       fill=color, width=width)
            pos += seg
            draw = not draw

    def _dashed_rect(self, d, xy, r, color, width, dash, S):
        x0, y0, x1, y1 = xy
        w = max(1, int(round(width)))
        for a, b in (((x0 + r, y0), (x1 - r, y0)), ((x1, y0 + r), (x1, y1 - r)),
                     ((x1 - r, y1), (x0 + r, y1)), ((x0, y1 - r), (x0, y0 + r))):
            self._dashed_seg(d, a, b, color, w, dash, S)
        for box, s, e in ((( x0, y0, x0 + 2 * r, y0 + 2 * r), 180, 270),
                          ((x1 - 2 * r, y0, x1, y0 + 2 * r), 270, 360),
                          ((x1 - 2 * r, y1 - 2 * r, x1, y1), 0, 90),
                          ((x0, y1 - 2 * r, x0 + 2 * r, y1), 90, 180)):
            d.arc(box, s, e, fill=color, width=w)


def save(canvas, stem, outdir, scale=2):
    svg_path = os.path.join(outdir, stem + ".svg")
    png_path = os.path.join(outdir, stem + ".png")
    with open(svg_path, "w", encoding="utf-8") as f:
        f.write(canvas.to_svg())
    canvas.to_png(png_path, scale=scale)
    return svg_path, png_path
