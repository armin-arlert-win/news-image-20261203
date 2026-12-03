"""Render entry.png (1024x1024) for news-image-20261203.

Python + Pillow, drawn straight onto the pixel canvas from the
structured data in stories.py. No network, no clock in the image:
two runs must be byte-identical.

Layout (top to bottom): masthead, six-number strip, region chips,
UTC timeline, 3 leads, 10 cards, world map + ALSO list, DATE CHECK,
HOW SURE, footer. A solver trims the ALSO list from the bottom until
everything fits; fonts never shrink below their floors.
"""

import math
import os
import sys
from collections import Counter

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stories as S

W, H = 1024, 1024
M = 24                      # side margin
CW = W - 2 * M              # content width = 976
BOTTOM_LIMIT = 1018

PAPER = (247, 243, 234)
PAPER2 = (238, 232, 219)
INK = (28, 28, 28)
MUTED = (110, 104, 92)
RED = (178, 32, 44)
DARK = (32, 38, 48)
LINE = (190, 182, 168)
SEA = (168, 196, 214)
LAND = (214, 200, 160)
LAND_EDGE = (150, 132, 96)
WHITE = (255, 255, 255)
GOLD = (201, 162, 39)

REGION_COLORS = {
    "EUROPE": (46, 90, 160),
    "MIDDLE EAST": (178, 96, 24),
    "AFRICA": (120, 90, 30),
    "EAST ASIA": (168, 32, 64),
    "SOUTH ASIA": (128, 60, 150),
    "S & SE ASIA": (24, 130, 110),
    "N. AMERICA": (32, 110, 170),
    "LATIN AMERICA": (40, 140, 90),
    "OCEANIA": (90, 140, 200),
    "WORLD & SPACE": (90, 70, 130),
}

BADGE_COLORS = {
    "OFFICIAL": (24, 110, 70),
    "CONFIRMED": (32, 90, 170),
    "REPORTED": (178, 110, 20),
    "CLAIM": (150, 60, 60),
}

LIB = "/usr/share/fonts/truetype/liberation"
DEJ = "/usr/share/fonts/truetype/dejavu"


def _load(family, style, size):
    for base, fname in (
        (LIB, "Liberation%s-%s.ttf" % (family, style)),
        (DEJ, "DejaVu%s-%s.ttf" % (family, style)),
    ):
        p = os.path.join(base, fname)
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    raise RuntimeError("no font found for %s-%s %d" % (family, style, size))


_cache = {}


def font(kind, size):
    """kind: 'serif' | 'serifb' | 'sans' | 'sansb' | 'sansi' | 'sansbi'."""
    key = (kind, size)
    if key not in _cache:
        mapping = {
            "serif": ("Serif", "Regular"),
            "serifb": ("Serif", "Bold"),
            "sans": ("Sans", "Regular"),
            "sansb": ("Sans", "Bold"),
            "sansi": ("Sans", "Italic"),
            "sansbi": ("Sans", "BoldItalic"),
        }
        fam, sty = mapping[kind]
        _cache[key] = _load(fam, sty, size)
    return _cache[key]


def tw(text, fnt):
    return fnt.getlength(text)


def wrap(text, fnt, width):
    """Greedy word wrap; returns a list of lines (never empty)."""
    words = text.split()
    lines, cur = [], ""
    for wd in words:
        trial = wd if not cur else cur + " " + wd
        if tw(trial, fnt) <= width or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = wd
    if cur:
        lines.append(cur)
    return lines or [""]


def fit(text, fnt, width, max_lines):
    """Wrap text; return (lines, ok) where ok is False if it overflows."""
    lines = wrap(text, fnt, width)
    return lines, len(lines) <= max_lines


def ellipsize(text, fnt, width):
    if tw(text, fnt) <= width:
        return text
    out = text
    while out and tw(out + "\u2026", fnt) > width:
        out = out[:-1]
    return out + "\u2026"


def text(d, x, y, s, fnt, fill=INK, anchor="la"):
    d.text((x, y), s, font=fnt, fill=fill, anchor=anchor)


def draw_lines(d, x, y, lines, fnt, fill=INK, leading=None, align="left",
               width=None):
    if leading is None:
        leading = fnt.size + 3
    for i, ln in enumerate(lines):
        if align == "center":
            text(d, x + width / 2, y + i * leading, ln, fnt, fill, "ma")
        else:
            text(d, x, y + i * leading, ln, fnt, fill)
    return y + len(lines) * leading


def rrect(d, box, radius, fill=None, outline=None, width=1):
    d.rounded_rectangle(box, radius=radius, fill=fill, outline=outline,
                        width=width)


def pill(d, x, y, label, fnt, fg, bg=None, pad_x=6, pad_y=2):
    w = int(tw(label, fnt)) + 2 * pad_x
    h = fnt.size + 2 * pad_y
    if bg is not None:
        rrect(d, [x, y, x + w, y + h], h // 2, fill=bg)
    text(d, x + pad_x, y + pad_y - 1, label, fnt, fg)
    return w


def vgrad(img, box, top, bottom):
    """Vertical gradient painted into box (x0, y0, x1, y1)."""
    x0, y0, x1, y1 = box
    hgt = max(1, y1 - y0)
    for yy in range(y0, y1):
        t = (yy - y0) / hgt
        col = tuple(int(top[i] + (bottom[i] - top[i]) * t) for i in range(3))
        img.paste(col, (x0, yy, x1, yy + 1))


def stars(d, x, y, w, h, n, color=(255, 255, 255)):
    """Deterministic starfield: no randomness in the image."""
    for i in range(n):
        sx = x + (i * 67 + 13) % max(1, w - 4) + 2
        sy = y + (i * 37 + 7) % max(1, h - 4) + 2
        r = 1 if i % 3 else 2
        d.ellipse([sx - r, sy - r, sx + r, sy + r], fill=color)


def burst(d, cx, cy, r, color=(255, 190, 60)):
    for k in range(8):
        ang = k * math.pi / 4
        x2 = cx + r * math.cos(ang)
        y2 = cy + r * math.sin(ang)
        d.line([cx, cy, x2, y2], fill=color, width=2)
    d.ellipse([cx - r // 2, cy - r // 2, cx + r // 2, cy + r // 2],
              fill=(255, 220, 110))


# ---- normalised scene coordinates (242 x 66 grid, jolly-style) ----
def X(x, u, w):
    return x + u * w / 242.0


def Y(y, v, h):
    return y + v * h / 66.0


def scene_senate(d, x, y, w, h):
    """Senate witness table, Capitol dome, falling chart, chip crate."""
    d.rectangle([x, y, x + w, y + h], fill=(40, 48, 66))
    # Capitol dome, top right (kept below the banner strip)
    dx, dy = X(x, 168, w), Y(y, 14, h)
    d.ellipse([dx, dy, dx + w * 0.24, dy + h * 0.26], fill=(210, 208, 196))
    d.rectangle([dx - 4, dy + h * 0.19, dx + w * 0.24 + 4, dy + h * 0.26],
                fill=(210, 208, 196))
    for i in range(5):
        cx = dx + 6 + i * (w * 0.24 - 12) / 4
        d.rectangle([cx, dy + h * 0.26, cx + 3, dy + h * 0.38],
                    fill=(190, 188, 176))
    d.rectangle([dx - 8, dy + h * 0.38, dx + w * 0.24 + 8, dy + h * 0.44],
                fill=(170, 168, 156))
    # falling chart, upper left
    pts = [(X(x, 12, w), Y(y, 14, h)), (X(x, 40, w), Y(y, 20, h)),
           (X(x, 68, w), Y(y, 16, h)), (X(x, 96, w), Y(y, 30, h)),
           (X(x, 124, w), Y(y, 44, h))]
    d.line(pts, fill=(230, 70, 60), width=3)
    d.polygon([(pts[-1][0], pts[-1][1]), (pts[-1][0] - 8, pts[-1][1] - 2),
               (pts[-1][0] - 2, pts[-1][1] + 8)], fill=(230, 70, 60))
    # witness table
    d.rectangle([X(x, 10, w), Y(y, 48, h), X(x, 150, w), Y(y, 62, h)],
                fill=(96, 64, 40))
    d.rectangle([X(x, 10, w), Y(y, 48, h), X(x, 150, w), Y(y, 51, h)],
                fill=(120, 82, 52))
    # witness figure
    d.ellipse([X(x, 66, w), Y(y, 34, h), X(x, 82, w), Y(y, 44, h)],
              fill=(214, 178, 140))
    d.polygon([(X(x, 60, w), Y(y, 48, h)), (X(x, 88, w), Y(y, 48, h)),
               (X(x, 82, w), Y(y, 40, h)), (X(x, 66, w), Y(y, 40, h))],
              fill=(30, 30, 36))
    # microphone
    d.line([X(x, 96, w), Y(y, 48, h), X(x, 104, w), Y(y, 38, h)],
           fill=(200, 200, 200), width=2)
    d.ellipse([X(x, 101, w), Y(y, 34, h), X(x, 108, w), Y(y, 39, h)],
              fill=(220, 220, 220))
    # chip crate, bottom right, stencilled CHINA
    cx0, cy0 = X(x, 168, w), Y(y, 40, h)
    d.rectangle([cx0, cy0, cx0 + w * 0.24, cy0 + h * 0.26], fill=(90, 110, 70))
    d.rectangle([cx0, cy0, cx0 + w * 0.24, cy0 + h * 0.05], fill=(70, 88, 54))
    d.line([cx0, cy0 + h * 0.13, cx0 + w * 0.24, cy0 + h * 0.13],
           fill=(60, 76, 46), width=2)
    for i in range(3):
        d.rectangle([cx0 + 6 + i * 10, cy0 + h * 0.17, cx0 + 12 + i * 10,
                     cy0 + h * 0.23], fill=(30, 40, 90))


def scene_clipper(d, x, y, w, h):
    """Golden-winged craft sweeping past blue Earth, arc to Jupiter."""
    d.rectangle([x, y, x + w, y + h], fill=(10, 14, 26))
    stars(d, x, y, w, h, 26)
    # Earth, bottom left, fully in frame
    ex, ey, er = X(x, 30, w), Y(y, 46, h), h * 0.34
    d.ellipse([ex - er, ey - er, ex + er, ey + er], fill=(46, 110, 190))
    d.ellipse([ex - er * 0.55, ey - er * 0.75, ex + er * 0.1, ey - er * 0.2],
              fill=(90, 160, 220))
    d.arc([ex - er, ey - er, ex + er, ey + er], 200, 330, fill=(200, 230, 250),
          width=2)
    d.arc([ex - er * 0.7, ey - er * 0.4, ex + er * 0.7, ey + er * 0.5], 20,
          160, fill=(220, 240, 250), width=2)
    # trajectory arc to Jupiter
    pts = []
    for i in range(21):
        t = i / 20.0
        px = X(x, 66 + 138 * t, w)
        py = Y(y, 48 - 24 * t - 6 * math.sin(t * math.pi), h)
        pts.append((px, py))
    d.line(pts, fill=(240, 200, 90), width=2)
    for i in range(0, 21, 4):
        px, py = pts[i]
        d.ellipse([px - 1.5, py - 1.5, px + 1.5, py + 1.5], fill=(240, 200, 90))
    # Jupiter, top right, big enough to read
    jx, jy, jr = X(x, 208, w), Y(y, 27, h), h * 0.17
    d.ellipse([jx - jr, jy - jr, jx + jr, jy + jr], fill=(214, 164, 110))
    d.arc([jx - jr, jy - jr * 0.4, jx + jr, jy + jr * 0.4], 0, 180,
          fill=(170, 110, 70), width=2)
    # spacecraft: gold solar wings + silver body, centred in the open band
    bx, by = X(x, 128, w), Y(y, 32, h)
    d.rectangle([bx - w * 0.22, by - 4, bx - 8, by + 4], fill=(220, 180, 60))
    d.rectangle([bx + 8, by - 4, bx + w * 0.22, by + 4], fill=(220, 180, 60))
    for i in range(5):
        gx = bx - w * 0.22 + 3 + i * (w * 0.22 - 11) / 4
        d.line([gx, by - 4, gx, by + 4], fill=(180, 140, 40), width=1)
        gx2 = bx + 8 + 3 + i * (w * 0.22 - 11) / 4
        d.line([gx2, by - 4, gx2, by + 4], fill=(180, 140, 40), width=1)
    d.polygon([(bx - 8, by - 8), (bx + 8, by - 8), (bx + 12, by + 8),
               (bx - 12, by + 8)], fill=(200, 205, 215))
    d.rectangle([bx - 16, by - 3, bx - 8, by + 3], fill=(150, 155, 165))
    d.rectangle([bx + 8, by - 3, bx + 16, by + 3], fill=(150, 155, 165))


def scene_kyiv(d, x, y, w, h):
    """Kyiv opera district at dusk: burning car, Berlin Wall slab, rescue lights."""
    d.rectangle([x, y, x + w, y + h], fill=(52, 44, 66))
    # dusk band across the open middle
    d.rectangle([x, y + h * 0.30, x + w, y + h * 0.48], fill=(150, 84, 60))
    # street (drawn early so the car sits on it)
    d.rectangle([x, y + h * 0.68, x + w, y + h], fill=(24, 22, 28))
    for i in range(5):
        d.rectangle([X(x, 10 + i * 48, w), Y(y, 57, h),
                     X(x, 30 + i * 48, w), Y(y, 58.5, h)],
                    fill=(200, 180, 90))
    # building silhouettes, bases on the dusk band
    for i, (bx, bw, bh) in enumerate([(0, 34, 22), (40, 26, 30), (72, 30, 20),
                                      (108, 24, 26), (138, 30, 18),
                                      (176, 28, 28), (210, 32, 20)]):
        top = 46 - bh
        d.rectangle([X(x, bx, w), Y(y, top, h), X(x, bx + bw, w),
                     Y(y, 46, h)], fill=(30, 26, 40))
        for wy in range(2, int(bh) - 4, 8):
            for wx in range(4, int(bw) - 4, 8):
                if (i + wx + wy) % 3 == 0:
                    d.rectangle([X(x, bx + wx, w), Y(y, top + wy, h),
                                 X(x, bx + wx + 3, w),
                                 Y(y, top + wy + 4, h)],
                                fill=(240, 200, 90))
    # Berlin Wall slab, right, fully in the open band
    sx0, sy0 = X(x, 186, w), Y(y, 20, h)
    d.rectangle([sx0, sy0, sx0 + w * 0.20, sy0 + h * 0.30], fill=(150, 148, 140))
    d.rectangle([sx0, sy0, sx0 + w * 0.20, sy0 + 3], fill=(170, 168, 160))
    for gy in (7, 15):
        d.rectangle([sx0 + 4, sy0 + gy, sx0 + w * 0.09, sy0 + gy + 4],
                    fill=(60, 120, 180))
        d.rectangle([sx0 + w * 0.11, sy0 + gy, sx0 + w * 0.20 - 4,
                     sy0 + gy + 4], fill=(200, 60, 50))
    # drone fragment at the slab's foot
    fx, fy = X(x, 196, w), Y(y, 52, h)
    d.polygon([(fx, fy - 5), (fx + 14, fy), (fx, fy + 3), (fx - 10, fy + 2)],
              fill=(80, 82, 88))
    d.line([fx - 12, fy - 2, fx + 16, fy - 3], fill=(60, 60, 64), width=2)
    # burning car, left, on the street line
    cx0, cy0 = X(x, 22, w), Y(y, 44, h)
    d.polygon([(cx0, cy0), (cx0 + 8, cy0 - 7), (cx0 + 30, cy0 - 7),
               (cx0 + 40, cy0), (cx0 + 40, cy0 + 5), (cx0, cy0 + 5)],
              fill=(24, 24, 28))
    d.ellipse([cx0 + 8, cy0 + 3, cx0 + 14, cy0 + 8], fill=(10, 10, 10))
    d.ellipse([cx0 + 28, cy0 + 3, cx0 + 34, cy0 + 8], fill=(10, 10, 10))
    for k, (fx2, fh) in enumerate([(cx0 + 6, 12), (cx0 + 16, 17),
                                   (cx0 + 26, 10)]):
        d.polygon([(fx2, cy0 - 5), (fx2 + 5, cy0 - 5 - fh),
                   (fx2 + 10, cy0 - 5)],
                  fill=(255, 150, 40) if k % 2 else (255, 210, 80))
    # rescue light beams
    for bx in (120, 150):
        d.polygon([(X(x, bx, w), Y(y, 54, h)), (X(x, bx - 7, w), Y(y, 26, h)),
                   (X(x, bx + 7, w), Y(y, 26, h))],
                  fill=(255, 230, 140))


def scene_tanker(d, x, y, w, h):
    """Oil tanker at sea, sea mine with red blink, oil slick."""
    d.rectangle([x, y, x + w, y + h], fill=(120, 160, 190))
    d.rectangle([x, y, x + w, y + h * 0.30], fill=(200, 210, 220))
    # sun
    d.ellipse([X(x, 200, w), Y(y, 6, h), X(x, 224, w), Y(y, 22, h)],
              fill=(255, 220, 130))
    # sea
    d.rectangle([x, y + h * 0.30, x + w, y + h], fill=(36, 84, 122))
    for i in range(6):
        yy = Y(y, 34 + i * 5, h)
        d.line([x + (i * 40) % w, yy, x + w, yy], fill=(70, 130, 170), width=1)
    # tanker hull + containers
    hx0, hy0 = X(x, 30, w), Y(y, 30, h)
    d.polygon([(hx0, hy0 + h * 0.16), (hx0 + w * 0.55, hy0 + h * 0.16),
               (hx0 + w * 0.62, hy0 + h * 0.26), (hx0, hy0 + h * 0.26)],
              fill=(30, 34, 40))
    for i, col in enumerate([(200, 60, 50), (60, 120, 180), (220, 160, 50),
                             (60, 150, 90)]):
        d.rectangle([hx0 + 8 + i * w * 0.11, hy0 + h * 0.02,
                     hx0 + 8 + (i + 1) * w * 0.11 - 3, hy0 + h * 0.16],
                    fill=col)
    d.rectangle([hx0 + w * 0.56, hy0 - h * 0.06, hx0 + w * 0.62,
                 hy0 + h * 0.16], fill=(220, 220, 220))
    # funnel smoke
    for i in range(3):
        d.ellipse([hx0 + w * 0.58 + i * 4, hy0 - h * 0.14 - i * 4,
                   hx0 + w * 0.58 + i * 4 + 10, hy0 - h * 0.14 - i * 4 + 8],
                  fill=(200, 200, 200))
    # sea mine, right
    mx, my, mr = X(x, 196, w), Y(y, 50, h), h * 0.12
    for k in range(8):
        ang = k * math.pi / 4
        d.line([mx, my, mx + (mr + 5) * math.cos(ang),
                my + (mr + 5) * math.sin(ang)], fill=(20, 20, 22), width=2)
    d.ellipse([mx - mr, my - mr, mx + mr, my + mr], fill=(18, 18, 20))
    d.ellipse([mx - 2, my - 2, mx + 2, my + 2], fill=(230, 50, 40))
    # oil slick
    d.ellipse([hx0 + w * 0.10, hy0 + h * 0.28, hx0 + w * 0.45,
               hy0 + h * 0.34], fill=(20, 30, 44))
    d.ellipse([mx - w * 0.10, my + h * 0.10, mx + w * 0.10, my + h * 0.16],
              fill=(20, 30, 44))


def scene_parliament(d, x, y, w, h):
    """NATO hall: rows of desks in arcs, flags, podium, big screen."""
    d.rectangle([x, y, x + w, y + h], fill=(46, 58, 82))
    # big screen
    d.rectangle([X(x, 88, w), Y(y, 4, h), X(x, 154, w), Y(y, 20, h)],
                fill=(20, 28, 44), outline=(150, 160, 180))
    d.polygon([(X(x, 96, w), Y(y, 16, h)), (X(x, 120, w), Y(y, 8, h)),
               (X(x, 146, w), Y(y, 17, h))], fill=(120, 170, 230))
    # flag row
    flag_cols = [(30, 60, 160), (200, 60, 50), (240, 200, 60), (60, 150, 90),
                 (220, 220, 220), (150, 60, 150)]
    for i, col in enumerate(flag_cols):
        fx = X(x, 12 + i * 36, w)
        d.rectangle([fx, Y(y, 24, h), fx + 26, Y(y, 38, h)], fill=col)
        d.line([fx, Y(y, 24, h), fx, Y(y, 46, h)], fill=(200, 200, 200),
               width=1)
    # desk arcs with delegates
    for row, (vy, n) in enumerate([(44, 7), (54, 9)]):
        for i in range(n):
            px = X(x, 14 + i * (214 / max(1, n - 1)), w)
            py = Y(y, vy, h)
            d.ellipse([px - 4, py - 6, px + 4, py + 2], fill=(214, 178, 140))
            d.rectangle([px - 7, py + 2, px + 7, py + 8], fill=(30, 34, 44))
    d.rectangle([x, Y(y, 62, h), x + w, y + h], fill=(30, 38, 54))
    # podium
    d.polygon([(X(x, 108, w), Y(y, 52, h)), (X(x, 134, w), Y(y, 52, h)),
               (X(x, 128, w), Y(y, 64, h)), (X(x, 114, w), Y(y, 64, h))],
              fill=(90, 62, 40))
    d.ellipse([X(x, 116, w), Y(y, 40, h), X(x, 126, w), Y(y, 48, h)],
              fill=(214, 178, 140))


def scene_flood(d, x, y, w, h):
    """Rain over flooded tents: grey sky, diagonal rain, half-submerged tents."""
    d.rectangle([x, y, x + w, y + h], fill=(96, 108, 122))
    d.rectangle([x, y, x + w, y + h * 0.30], fill=(70, 80, 96))
    # rain streaks
    for i in range(30):
        rx = x + (i * 41 + 9) % w
        ry = y + (i * 23 + 4) % int(h * 0.55)
        d.line([rx, ry, rx - 5, ry + 10], fill=(200, 212, 226), width=1)
    # flood water
    d.rectangle([x, y + h * 0.52, x + w, y + h], fill=(52, 96, 128))
    for i in range(5):
        yy = Y(y, 56 + i * 2, h)
        d.arc([x + i * 30 - 20, yy, x + i * 30 + 60, yy + 6], 0, 180,
              fill=(140, 190, 220), width=1)
    # tents, half-submerged and tilted
    tent_cols = [(210, 200, 170), (180, 170, 140), (220, 210, 185)]
    for i, (tx, twd, tilt) in enumerate([(16, 56, -4), (86, 62, 5),
                                         (164, 58, -3)]):
        px0 = X(x, tx, w)
        py0 = Y(y, 44, h)
        top = (px0 + twd / 2 + tilt, py0 - h * 0.22)
        d.polygon([(px0, py0), top, (px0 + twd, py0)], fill=tent_cols[i])
        d.polygon([(px0, py0), top, (px0 + twd, py0),
                   (px0 + twd, py0 + 4), (px0, py0 + 4)],
                  fill=(140, 130, 105))
        d.line([top, (px0 + twd / 2, py0)], fill=(120, 110, 88), width=1)
    # a floating crate
    d.rectangle([X(x, 120, w), Y(y, 58, h), X(x, 140, w), Y(y, 62, h)],
                fill=(150, 110, 60))


def scene_scales(d, x, y, w, h):
    """Courthouse columns and golden scales of justice."""
    d.rectangle([x, y, x + w, y + h], fill=(44, 44, 52))
    # columns
    for i in range(4):
        cx = X(x, 14 + i * 58, w)
        d.rectangle([cx, Y(y, 6, h), cx + 12, Y(y, 58, h)], fill=(190, 186, 172))
        d.rectangle([cx - 3, Y(y, 4, h), cx + 15, Y(y, 8, h)],
                    fill=(210, 206, 192))
        d.rectangle([cx - 3, Y(y, 56, h), cx + 15, Y(y, 60, h)],
                    fill=(210, 206, 192))
    # scales, centre
    cx, cy = X(x, 121, w), Y(y, 16, h)
    d.rectangle([cx - 1, cy, cx + 1, Y(y, 52, h)], fill=(220, 180, 70))
    d.ellipse([cx - 3, cy - 3, cx + 3, cy + 3], fill=(220, 180, 70))
    d.line([X(x, 66, w), cy + 4, X(x, 176, w), cy + 4], fill=(220, 180, 70),
           width=3)
    for px, drop in ((X(x, 66, w), 0), (X(x, 176, w), 4)):
        d.line([px, cy + 4, px - 12, cy + 26], fill=(220, 180, 70), width=1)
        d.line([px, cy + 4, px + 12, cy + 26], fill=(220, 180, 70), width=1)
        d.arc([px - 16, cy + 22, px + 16, cy + 34], 0, 180,
              fill=(220, 180, 70), width=2)
    d.rectangle([X(x, 104, w), Y(y, 52, h), X(x, 138, w), Y(y, 56, h)],
                fill=(200, 160, 60))
    d.rectangle([X(x, 96, w), Y(y, 56, h), X(x, 146, w), Y(y, 60, h)],
                fill=(220, 180, 70))


def scene_flags(d, x, y, w, h):
    """Two state flags on poles, red carpet, Great Hall silhouette."""
    d.rectangle([x, y, x + w, y + h], fill=(30, 44, 66))
    # Great Hall silhouette
    d.rectangle([X(x, 60, w), Y(y, 30, h), X(x, 182, w), Y(y, 52, h)],
                fill=(24, 34, 52))
    for i in range(8):
        cx = X(x, 70 + i * 13, w)
        d.rectangle([cx, Y(y, 36, h), cx + 5, Y(y, 48, h)], fill=(90, 100, 120))
    d.polygon([(X(x, 60, w), Y(y, 30, h)), (X(x, 121, w), Y(y, 18, h)),
               (X(x, 182, w), Y(y, 30, h))], fill=(24, 34, 52))
    # red carpet
    d.polygon([(X(x, 96, w), Y(y, 52, h)), (X(x, 146, w), Y(y, 52, h)),
               (X(x, 168, w), Y(y, 64, h)), (X(x, 74, w), Y(y, 64, h))],
              fill=(170, 30, 40))
    # China flag, left pole
    fx, fy = X(x, 22, w), Y(y, 8, h)
    d.rectangle([fx, fy, fx + 52, fy + h * 0.42], fill=(206, 40, 44))
    d.line([fx, fy, fx, Y(y, 58, h)], fill=(200, 200, 200), width=2)
    d.polygon([(fx + 10, fy + 8), (fx + 13, fy + 15), (fx + 20, fy + 15),
               (fx + 14, fy + 19), (fx + 16, fy + 26), (fx + 10, fy + 22),
               (fx + 4, fy + 26), (fx + 6, fy + 19), (fx, fy + 15),
               (fx + 7, fy + 15)], fill=(255, 220, 60))
    # North Korea flag, right pole
    gx, gy = X(x, 168, w), Y(y, 8, h)
    d.rectangle([gx, gy, gx + 52, gy + h * 0.42], fill=(40, 80, 170))
    d.rectangle([gx, gy + h * 0.14, gx + 52, gy + h * 0.28], fill=(255, 255, 255))
    d.rectangle([gx, gy + h * 0.17, gx + 52, gy + h * 0.25], fill=(206, 40, 44))
    d.line([gx, gy, gx, Y(y, 58, h)], fill=(200, 200, 200), width=2)
    d.ellipse([gx + 20, gy + h * 0.16, gx + 32, gy + h * 0.26],
              fill=(255, 255, 255))
    d.polygon([(gx + 26, gy + h * 0.17), (gx + 28, gy + h * 0.21),
               (gx + 32, gy + h * 0.21), (gx + 29, gy + h * 0.24),
               (gx + 30, gy + h * 0.28), (gx + 26, gy + h * 0.25),
               (gx + 22, gy + h * 0.28), (gx + 23, gy + h * 0.24),
               (gx + 20, gy + h * 0.21), (gx + 24, gy + h * 0.21)],
              fill=(206, 40, 44))


def scene_chart_rise(d, x, y, w, h):
    """Rising market chart: grid, green line, arrow, bars."""
    d.rectangle([x, y, x + w, y + h], fill=(18, 40, 34))
    for i in range(1, 4):
        yy = Y(y, i * 16, h)
        d.line([x + 4, yy, x + w - 4, yy], fill=(50, 90, 76), width=1)
    for i in range(1, 6):
        xx = X(x, i * 40, w)
        d.line([xx, y + 4, xx, y + h - 4], fill=(50, 90, 76), width=1)
    # bars
    bars = [(20, 30), (52, 22), (84, 34), (116, 18), (148, 28), (180, 12),
            (212, 20)]
    for bx, bh in bars:
        d.rectangle([X(x, bx, w), Y(y, 56 - bh, h), X(x, bx + 18, w),
                     Y(y, 56, h)], fill=(40, 120, 80))
    # rising line
    pts = [(X(x, 14, w), Y(y, 46, h)), (X(x, 52, w), Y(y, 40, h)),
           (X(x, 90, w), Y(y, 42, h)), (X(x, 128, w), Y(y, 30, h)),
           (X(x, 166, w), Y(y, 32, h)), (X(x, 204, w), Y(y, 16, h)),
           (X(x, 228, w), Y(y, 10, h))]
    d.line(pts, fill=(90, 220, 140), width=3)
    d.polygon([(pts[-1][0], pts[-1][1]), (pts[-1][0] - 10, pts[-1][1] - 1),
               (pts[-1][0] - 3, pts[-1][1] + 9)], fill=(90, 220, 140))
    for px, py in pts[1:-1]:
        d.ellipse([px - 2, py - 2, px + 2, py + 2], fill=(140, 240, 180))


def scene_chart_split(d, x, y, w, h):
    """Split chart: red fall left, green rise right, chip in the middle."""
    d.rectangle([x, y, x + w, y + h], fill=(28, 30, 40))
    d.line([X(x, 121, w), y, X(x, 121, w), y + h], fill=(90, 90, 100), width=1)
    # falling line, left half
    pts = [(X(x, 10, w), Y(y, 14, h)), (X(x, 40, w), Y(y, 22, h)),
           (X(x, 70, w), Y(y, 20, h)), (X(x, 100, w), Y(y, 40, h)),
           (X(x, 116, w), Y(y, 52, h))]
    d.line(pts, fill=(230, 70, 60), width=3)
    d.polygon([(pts[-1][0], pts[-1][1]), (pts[-1][0] - 9, pts[-1][1] - 3),
               (pts[-1][0] - 1, pts[-1][1] + 8)], fill=(230, 70, 60))
    # rising line, right half
    pts2 = [(X(x, 126, w), Y(y, 50, h)), (X(x, 156, w), Y(y, 42, h)),
            (X(x, 186, w), Y(y, 44, h)), (X(x, 216, w), Y(y, 24, h)),
            (X(x, 232, w), Y(y, 14, h))]
    d.line(pts2, fill=(90, 220, 140), width=3)
    d.polygon([(pts2[-1][0], pts2[-1][1]), (pts2[-1][0] - 10, pts2[-1][1] - 1),
               (pts2[-1][0] - 3, pts2[-1][1] + 9)], fill=(90, 220, 140))
    # chip square, centre bottom
    cx0, cy0 = X(x, 106, w), Y(y, 52, h)
    d.rectangle([cx0, cy0, cx0 + 30, cy0 + 12], fill=(30, 40, 60),
                outline=(150, 160, 180))
    for i in range(4):
        d.line([cx0 + 5 + i * 7, cy0, cx0 + 5 + i * 7, cy0 - 4],
               fill=(150, 160, 180), width=1)
        d.line([cx0 + 5 + i * 7, cy0 + 12, cx0 + 5 + i * 7, cy0 + 16],
               fill=(150, 160, 180), width=1)
    d.rectangle([cx0 + 10, cy0 + 3, cx0 + 20, cy0 + 9], fill=(90, 140, 200))


def scene_summit(d, x, y, w, h):
    """Round summit table with four flags; one chair pushed away."""
    d.rectangle([x, y, x + w, y + h], fill=(196, 170, 120))
    d.rectangle([x, y, x + w, y + h * 0.30], fill=(150, 180, 210))
    # skyline
    for i, (bx, bw, bh) in enumerate([(8, 26, 18), (40, 20, 26), (66, 30, 14),
                                      (180, 24, 22), (210, 22, 16)]):
        d.rectangle([X(x, bx, w), Y(y, 30 - bh, h), X(x, bx + bw, w),
                     Y(y, 30, h)], fill=(120, 140, 170))
    # round table
    d.ellipse([X(x, 46, w), Y(y, 34, h), X(x, 196, w), Y(y, 60, h)],
              fill=(96, 62, 38))
    d.ellipse([X(x, 46, w), Y(y, 34, h), X(x, 196, w), Y(y, 46, h)],
              fill=(130, 88, 54))
    # four small flags around the table
    flag_cols = [(200, 60, 50), (40, 90, 170), (60, 150, 90), (220, 200, 60)]
    for i, col in enumerate(flag_cols):
        fx = X(x, 62 + i * 32, w)
        fy = Y(y, 26 + (i % 2) * 4, h)
        d.rectangle([fx, fy, fx + 20, fy + 11], fill=col)
        d.line([fx, fy, fx, fy + 18], fill=(220, 220, 220), width=1)
    # one empty chair, pushed back, bottom right
    d.rectangle([X(x, 196, w), Y(y, 52, h), X(x, 222, w), Y(y, 62, h)],
                fill=(70, 50, 34))
    d.rectangle([X(x, 198, w), Y(y, 44, h), X(x, 220, w), Y(y, 52, h)],
                fill=(80, 58, 40))
    # delegates
    for px in (X(x, 70, w), X(x, 120, w), X(x, 168, w)):
        d.ellipse([px - 5, Y(y, 26, h), px + 5, Y(y, 34, h)],
                  fill=(214, 178, 140))


def scene_storm(d, x, y, w, h):
    """Storm clouds, slanting rain, flooded street, half-submerged car."""
    d.rectangle([x, y, x + w, y + h], fill=(52, 60, 72))
    # clouds
    for cx, cy, cr in [(40, 10, 22), (80, 6, 26), (130, 12, 24),
                       (180, 8, 26), (216, 14, 18)]:
        d.ellipse([X(x, cx - cr, w), Y(y, cy, h), X(x, cx + cr, w),
                   Y(y, cy + cr // 2, h)], fill=(38, 44, 54))
    # lightning
    d.polygon([(X(x, 150, w), Y(y, 14, h)), (X(x, 142, w), Y(y, 30, h)),
               (X(x, 150, w), Y(y, 30, h)), (X(x, 142, w), Y(y, 44, h)),
               (X(x, 158, w), Y(y, 26, h)), (X(x, 150, w), Y(y, 26, h))],
              fill=(255, 230, 90))
    # rain
    for i in range(36):
        rx = x + (i * 37 + 11) % w
        ry = y + (i * 29 + 6) % int(h * 0.7)
        d.line([rx, ry, rx - 6, ry + 12], fill=(190, 205, 220), width=1)
    # hills
    d.polygon([(x, Y(y, 46, h)), (X(x, 60, w), Y(y, 34, h)),
               (X(x, 120, w), Y(y, 46, h))], fill=(44, 52, 60))
    d.polygon([(X(x, 120, w), Y(y, 46, h)), (X(x, 190, w), Y(y, 32, h)),
               (x + w, Y(y, 46, h))], fill=(40, 48, 56))
    # flood water
    d.rectangle([x, y + h * 0.52, x + w, y + h], fill=(44, 84, 116))
    for i in range(5):
        yy = Y(y, 56 + i * 2, h)
        d.arc([x + i * 34 - 16, yy, x + i * 34 + 64, yy + 6], 0, 180,
              fill=(130, 180, 210), width=1)
    # half-submerged car
    cx0, cy0 = X(x, 60, w), Y(y, 46, h)
    d.polygon([(cx0, cy0), (cx0 + 8, cy0 - 8), (cx0 + 32, cy0 - 8),
               (cx0 + 42, cy0), (cx0 + 42, cy0 + 5), (cx0, cy0 + 5)],
              fill=(150, 40, 40))
    d.ellipse([cx0 + 8, cy0 + 3, cx0 + 15, cy0 + 9], fill=(12, 12, 12))
    # rescue light
    d.polygon([(X(x, 200, w), Y(y, 62, h)), (X(x, 192, w), Y(y, 34, h)),
               (X(x, 208, w), Y(y, 34, h))], fill=(255, 230, 140))


def scene_knesset(d, x, y, w, h):
    """Knesset chamber: semicircular seat rows, podium, flag, seat bars."""
    d.rectangle([x, y, x + w, y + h], fill=(52, 58, 78))
    # flag, top right
    fx, fy = X(x, 186, w), Y(y, 6, h)
    d.rectangle([fx, fy, fx + 44, fy + 22], fill=(255, 255, 255))
    d.line([fx, fy + 6, fx + 44, fy + 6], fill=(30, 80, 170), width=3)
    d.line([fx, fy + 16, fx + 44, fy + 16], fill=(30, 80, 170), width=3)
    d.line([fx, fy, fx, fy + 30], fill=(200, 200, 200), width=2)
    # seat arcs
    for row, (vy, n, col) in enumerate([(30, 9, (90, 100, 130)),
                                        (42, 11, (110, 120, 150)),
                                        (54, 13, (130, 140, 170))]):
        for i in range(n):
            px = X(x, 18 + i * (206 / max(1, n - 1)), w)
            py = Y(y, vy, h)
            d.ellipse([px - 4, py - 4, px + 4, py + 4], fill=col)
    # podium
    d.polygon([(X(x, 108, w), Y(y, 44, h)), (X(x, 134, w), Y(y, 44, h)),
               (X(x, 128, w), Y(y, 60, h)), (X(x, 114, w), Y(y, 60, h))],
              fill=(96, 66, 42))
    d.ellipse([X(x, 116, w), Y(y, 34, h), X(x, 126, w), Y(y, 42, h)],
              fill=(214, 178, 140))
    # seat-count bars, bottom
    d.rectangle([X(x, 14, w), Y(y, 62, h), X(x, 110, w), Y(y, 64, h)],
                fill=(40, 110, 170))
    d.rectangle([X(x, 112, w), Y(y, 62, h), X(x, 204, w), Y(y, 64, h)],
                fill=(120, 120, 130))


SCENES = {
    "senate": scene_senate,
    "clipper": scene_clipper,
    "kyiv": scene_kyiv,
    "tanker": scene_tanker,
    "parliament": scene_parliament,
    "flood": scene_flood,
    "scales": scene_scales,
    "flags": scene_flags,
    "chart_rise": scene_chart_rise,
    "chart_split": scene_chart_split,
    "summit": scene_summit,
    "storm": scene_storm,
    "knesset": scene_knesset,
}


# ---- world map: hand-drawn continent outlines (lon, lat) ----
CONTINENTS = [
    [(-168, 66), (-145, 70), (-125, 71), (-110, 70), (-95, 69), (-85, 66),
     (-80, 70), (-70, 62), (-60, 55), (-55, 48), (-65, 44), (-70, 42),
     (-75, 38), (-80, 32), (-81, 26), (-85, 30), (-90, 21), (-95, 19),
     (-100, 16), (-105, 20), (-110, 24), (-115, 30), (-122, 37),
     (-124, 44), (-126, 50), (-135, 58), (-150, 61), (-162, 58)],
    [(-79, 9), (-75, 5), (-72, 2), (-68, -2), (-60, -4), (-50, -2),
     (-41, -6), (-35, -9), (-38, -15), (-41, -22), (-48, -27), (-55, -33),
     (-62, -38), (-68, -46), (-70, -52), (-73, -44), (-73, -34),
     (-75, -24), (-79, -14), (-81, -6), (-80, 2)],
    [(-11, 33), (-6, 35), (5, 37), (11, 37), (20, 32), (30, 31), (33, 28),
     (37, 22), (43, 12), (51, 11), (48, 2), (41, -6), (38, -14),
     (34, -22), (30, -29), (25, -34), (18, -35), (15, -28), (12, -18),
     (13, -8), (9, 4), (1, 6), (-8, 5), (-13, 8), (-17, 12), (-16, 20),
     (-15, 27)],
    [(-10, 36), (-9, 43), (-2, 48), (-4, 50), (1, 51), (5, 54), (8, 58),
     (12, 58), (18, 56), (21, 55), (24, 59), (28, 61), (30, 66), (36, 68),
     (46, 69), (58, 69), (68, 72), (80, 73), (95, 76), (110, 76),
     (125, 73), (140, 72), (155, 70), (170, 67), (178, 65), (170, 60),
     (162, 56), (158, 50), (150, 45), (142, 40), (136, 35), (130, 33),
     (127, 36), (122, 38), (120, 32), (116, 24), (110, 20), (106, 10),
     (102, 8), (99, 12), (96, 16), (92, 21), (88, 22), (83, 18), (79, 13),
     (76, 9), (74, 14), (71, 20), (67, 24), (62, 25), (57, 26), (52, 27),
     (49, 30), (45, 29), (41, 31), (37, 36), (33, 36), (28, 37), (24, 38),
     (21, 39), (18, 40), (15, 44), (12, 44), (8, 43), (3, 42), (0, 39),
     (-2, 37), (-6, 36)],
    [(113, -22), (114, -30), (115, -35), (120, -34), (125, -33), (129, -32),
     (132, -32), (135, -35), (137, -38), (140, -38), (143, -39), (147, -39),
     (150, -37), (153, -32), (153, -27), (151, -24), (148, -20), (145, -15),
     (142, -11), (138, -12), (136, -15), (133, -12), (130, -13), (127, -14),
     (124, -16), (121, -19), (117, -21)],
]
# islands as (lon, lat, rx_deg, ry_deg)
ISLANDS = [
    (-42, 74, 11, 5), (-2, 54, 2.5, 4), (139, 37, 2, 6),
    (172, -41, 1.5, 4), (47, -19, 2.5, 5), (113, -2, 4, 2),
    (100, 0, 3, 2), (122, -3, 2.5, 2),
]
MAP_LAT_TOP, MAP_LAT_BOT = 84, -50


def draw_map(d, x, y, w, h, stories13):
    """World map with pins at real lon/lat and spiral-placed number badges."""
    d.rectangle([x, y, x + w, y + h], fill=SEA)
    sx = w / 360.0
    sy = h / (MAP_LAT_TOP - MAP_LAT_BOT)

    def px(lon):
        return x + (lon + 180) * sx

    def py(lat):
        return y + (MAP_LAT_TOP - lat) * sy

    # graticule
    for lon in range(-150, 181, 30):
        d.line([px(lon), y, px(lon), y + h], fill=(150, 180, 200), width=1)
    for lat in range(-30, 85, 30):
        d.line([x, py(lat), x + w, py(lat)], fill=(150, 180, 200), width=1)
    # continents
    for poly in CONTINENTS:
        pts = [(px(lon), py(lat)) for lon, lat in poly]
        d.polygon(pts, fill=LAND, outline=LAND_EDGE)
    for lon, lat, rx, ry in ISLANDS:
        d.ellipse([px(lon) - rx * sx, py(lat) - ry * sy,
                   px(lon) + rx * sx, py(lat) + ry * sy],
                  fill=LAND, outline=LAND_EDGE)
    # pins + spiral badges (min 17px apart, leader lines)
    placed = []
    for st in stories13:
        pinx, piny = px(st["lon"]), py(st["lat"])
        pinx = max(x + 3, min(x + w - 3, pinx))
        piny = max(y + 3, min(y + h - 3, piny))
        bx, by = pinx, piny
        found = False
        for radius in range(11, 46, 6):
            for k in range(12):
                ang = k * math.pi / 6
                cx = pinx + radius * math.cos(ang)
                cy = piny + radius * math.sin(ang) * 0.7
                cx = max(x + 9, min(x + w - 9, cx))
                cy = max(y + 9, min(y + h - 9, cy))
                if all((cx - ox) ** 2 + (cy - oy) ** 2 >= 17 ** 2
                       for ox, oy in placed):
                    bx, by, found = cx, cy, True
                    break
            if found:
                break
        placed.append((bx, by))
        d.line([pinx, piny, bx, by], fill=(90, 60, 40), width=1)
        d.ellipse([pinx - 2, piny - 2, pinx + 2, piny + 2], fill=INK)
        col = REGION_COLORS[st["region"]]
        d.ellipse([bx - 8, by - 8, bx + 8, by + 8], fill=col,
                  outline=WHITE, width=1)
        num = str(st["n"])
        nf = font("sansb", 10)
        text(d, bx, by - 1, num, nf, WHITE, "ma")


def draw_art_panel(d, x, y, w, h, st):
    """Draw a scene + banner strip (top) + caption strip (bottom)."""
    SCENES[st["scene"]](d, x, y, w, h)
    # banner strip
    bh = 17
    d.rectangle([x, y, x + w, y + bh], fill=(20, 20, 24))
    bf = font("sansb", 10)
    banner = ellipsize(st.get("banner", ""), bf, w - 8)
    text(d, x + 4, y + 3, banner, bf, WHITE)
    # caption strip
    ch = 13
    d.rectangle([x, y + h - ch, x + w, y + h], fill=(20, 20, 24))
    cf = font("sans", 8)
    cap = ellipsize(st.get("caption", ""), cf, w - 8)
    text(d, x + 4, y + h - ch + 2, cap, cf, (220, 220, 220))
    # small stat badge, top-right corner of the art (below the banner)
    small = st.get("badge_small")
    if small:
        sf = font("sansb", 9)
        bw = int(tw(small, sf)) + 10
        rrect(d, [x + w - bw - 4, y + bh + 4, x + w - 4, y + bh + 17],
              6, fill=(255, 255, 255))
        text(d, x + w - bw + 1, y + bh + 6, small, sf, RED)


# ---- layout measurement (mirrors build() exactly) ----
LEAD_ART_H = 84
CARD_ART_W = 132
ALSO_PITCH = 14
CARD_GAP = 4


def lead_height(st):
    colw = (CW - 2 * 12) // 3
    hl, _ = fit(st["headline"], font("serifb", 27), colw, 2)
    dt, _ = fit(st["detail"], font("sans", 13), colw, 2)
    wy, _ = fit(st["why"], font("sansi", 11), colw, 2)
    return 12 + 3 + LEAD_ART_H + 4 + 30 * len(hl) + 4 + 15 * len(dt) \
        + 3 + 13 * len(wy)


def card_text_height(st):
    twd = 482 - CARD_ART_W - 8 - 8
    hl, _ = fit(st["headline"], font("sansb", 16), twd, 2)
    bd, _ = fit(st["detail"], font("sans", 12), twd, 2)
    return 11 + 2 + 18 * len(hl) + 2 + 14 * len(bd)


def also_height(n_also):
    return 13 + ALSO_PITCH * ((n_also + 1) // 2)


def datecheck_height():
    fnt = font("sans", 11)
    items = " \u00b7 ".join(S.DATE_CHECK)
    lines = wrap("DATE CHECK \u2014 LEFT OUT AS OTHER DAYS' NEWS:  " + items,
                 fnt, CW)
    ny = wrap("NOT YET:  " + " \u00b7 ".join(S.NOT_YET), fnt, CW)
    return 13 * (len(lines) + len(ny)) + 6


def measure_total(n_also):
    """Exact bottom y for n_also ALSO items; must match build()."""
    leads = S.STORIES[:3]
    cards = S.STORIES[3:13]
    lead_h = max(lead_height(s) for s in leads)
    card_rows = 0
    for i in range(0, 10, 2):
        rh = max(card_text_height(cards[i]), card_text_height(cards[i + 1]),
                 58)
        card_rows += rh + CARD_GAP
    card_rows -= CARD_GAP
    map_h = max(140, also_height(n_also))
    # 6 + masthead 80 + strip 37 + chips 16 + timeline 34
    #   + leads (lead_h+6) + cards (card_rows + 6)
    #   + map (13 + map_h + 8) + datecheck + howsure 12 + footer 13
    total = (6 + 80 + 37 + 16 + 34 + (lead_h + 6) + (card_rows + 6)
             + (13 + map_h + 8) + datecheck_height() + 12 + 13)
    return total, lead_h, card_rows, map_h


def choose_also_count():
    n = len(S.STORIES) - 13
    while n > 0:
        total, _, _, _ = measure_total(n)
        if total <= BOTTOM_LIMIT:
            return n
        n -= 1
    return 0


def shown_stories(n_also):
    return S.STORIES[:13 + n_also]


def pick_stats(shown):
    by_n = {s["n"]: s for s in shown if s.get("stat")}
    preferred = [2, 3, 4, 6, 17, 35]
    fallbacks = [18, 9, 12]
    chosen = [n for n in preferred if n in by_n]
    for n in fallbacks:
        if len(chosen) >= 6:
            break
        if n in by_n and n not in chosen:
            chosen.append(n)
    chosen = sorted(chosen)[:6]
    return [(by_n[n]["stat"][0], by_n[n]["stat"][1]) for n in chosen]


def build():
    n_also = choose_also_count()
    shown = shown_stories(n_also)
    counts = Counter(s["region"] for s in shown)
    fields = sorted({s["field"] for s in shown})
    stats = pick_stats(shown)

    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    y = 6

    # ---- masthead ----
    d.rectangle([M, y, M + CW, y + 3], fill=RED)
    y += 6
    tf = font("serifb", 34)
    text(d, W // 2, y, "THE WORLD IN ONE DAY", tf, INK, "ma")
    y += 39
    counts_line = ("%d STORIES \u00b7 %d REGIONS \u00b7 %d FIELDS \u00b7 "
                   "EVERY ONE FIRST REPORTED %s"
                   % (len(shown), len(counts), len(fields), S.DAY_SHORT))
    cf = font("sansb", 12)
    text(d, W // 2, y, counts_line, cf, RED, "ma")
    y += 15
    df = font("sansi", 11)
    text(d, W // 2, y, S.DEK, df, MUTED, "ma")
    y += 14
    d.line([M, y, M + CW, y], fill=INK, width=2)
    y += 6

    # ---- six-number strip ----
    strip_h = 34
    cell_w = CW // 6
    for i, (val, lab) in enumerate(stats):
        cx0 = M + i * cell_w
        if i:
            d.line([cx0, y + 4, cx0, y + strip_h - 4], fill=LINE, width=1)
        vf = font("serifb", 19)
        text(d, cx0 + cell_w // 2, y, val, vf, INK, "ma")
        lf = font("sans", 9)
        lab_lines = wrap(lab, lf, cell_w - 8)
        draw_lines(d, cx0 + 4, y + 21, lab_lines[:1], lf, MUTED,
                   leading=11, align="center", width=cell_w - 8)
    y += strip_h + 3

    # ---- region chips ----
    chip_f = font("sansb", 10)
    cx = M
    for region in sorted(counts, key=lambda r: -counts[r]):
        col = REGION_COLORS[region]
        label = "%s %d" % (region, counts[region])
        wch = int(tw(label, chip_f)) + 20
        d.ellipse([cx + 2, y + 3, cx + 10, y + 11], fill=col)
        text(d, cx + 13, y + 2, label, chip_f, INK)
        cx += wch + 8
    y += 15 + 1

    # ---- UTC timeline ----
    lf = font("sansb", 10)
    text(d, M, y, "THE DAY IN UTC", lf, RED)
    line_y = y + 18
    d.line([M, line_y, M + CW, line_y], fill=LINE, width=2)
    step = CW / len(S.TIMELINE)
    tf9 = font("sansb", 9)
    lf9 = font("sans", 9)
    for i, (tm, lab) in enumerate(S.TIMELINE):
        cxm = M + step * i + step / 2
        d.ellipse([cxm - 3, line_y - 3, cxm + 3, line_y + 3], fill=RED)
        text(d, cxm, line_y - 13, tm, tf9, INK, "ma")
        lab2 = ellipsize(lab, lf9, step - 6)
        text(d, cxm, line_y + 5, lab2, lf9, MUTED, "ma")
    y = line_y + 16

    # ---- 3 leads ----
    lead_h = max(lead_height(s) for s in S.STORIES[:3])
    colw = (CW - 2 * 12) // 3
    for i, st in enumerate(S.STORIES[:3]):
        lx = M + i * (colw + 12)
        ly = y
        col = REGION_COLORS[st["region"]]
        kf = font("sansb", 10)
        d.ellipse([lx + 1, ly + 2, lx + 9, ly + 10], fill=col)
        kicker = "%s \u00b7 %s" % (st["region"], st["place"])
        text(d, lx + 12, ly + 1, kicker, kf, INK)
        pill(d, lx + colw - 62, ly - 1, st["badge"], font("sansb", 9),
             WHITE, bg=BADGE_COLORS[st["badge"]])
        ly += 12 + 3
        draw_art_panel(d, lx, ly, colw, LEAD_ART_H, st)
        ly += LEAD_ART_H + 4
        hl, _ = fit(st["headline"], font("serifb", 27), colw, 2)
        ly = draw_lines(d, lx, ly, hl, font("serifb", 27), INK, leading=30)
        ly += 4
        dt, _ = fit(st["detail"], font("sans", 13), colw, 2)
        ly = draw_lines(d, lx, ly, dt, font("sans", 13), INK, leading=15)
        ly += 3
        wy, _ = fit(st["why"], font("sansi", 11), colw, 2)
        draw_lines(d, lx, ly, wy, font("sansi", 11), MUTED, leading=13)
    y += lead_h + 6

    # ---- 10 cards, 2 columns x 5 rows ----
    cards = S.STORIES[3:13]
    for row in range(5):
        pair = cards[row * 2: row * 2 + 2]
        rh = max(card_text_height(pair[0]), card_text_height(pair[1]), 58)
        for j, st in enumerate(pair):
            cx0 = M + j * (482 + 12)
            d.rectangle([cx0, y, cx0 + 482, y + rh], fill=PAPER2)
            draw_art_panel(d, cx0, y, CARD_ART_W, rh, st)
            tx = cx0 + CARD_ART_W + 8
            twd = 482 - CARD_ART_W - 8 - 8
            kf = font("sansb", 9)
            col = REGION_COLORS[st["region"]]
            d.ellipse([tx, y + 2, tx + 7, y + 9], fill=col)
            kicker = "%s \u00b7 %s" % (st["region"], st["source"])
            text(d, tx + 10, y + 1,
                 ellipsize(kicker, kf, twd - 10), kf, MUTED)
            ty = y + 11 + 2
            hl, _ = fit(st["headline"], font("sansb", 16), twd, 2)
            ty = draw_lines(d, tx, ty, hl, font("sansb", 16), INK,
                            leading=18)
            ty += 2
            bd, _ = fit(st["detail"], font("sans", 12), twd, 2)
            draw_lines(d, tx, ty, bd, font("sans", 12), INK, leading=14)
        y += rh + CARD_GAP
    y += 2

    # ---- map + ALSO ----
    total, lead_h2, card_rows, map_h = measure_total(n_also)
    map_x, map_w = M, 496
    also_x, also_w = M + 496 + 12, CW - 496 - 12
    hf = font("sansb", 11)
    text(d, map_x, y, "WHERE IT HAPPENED \u00b7 STORIES 1\u201313", hf, INK)
    text(d, also_x, y, "ALSO ON THURSDAY \u2014 %d MORE STORIES" % n_also,
         hf, INK)
    y += 13
    draw_map(d, map_x, y, map_w, map_h, S.STORIES[:13])
    af = font("sans", 12)
    abf = font("sansb", 12)
    col_w = also_w // 2
    for i, st in enumerate(S.STORIES[13:13 + n_also]):
        col_i = i % 2
        row_i = i // 2
        ax = also_x + col_i * col_w
        ay = y + row_i * ALSO_PITCH
        col = REGION_COLORS[st["region"]]
        num = "%d" % st["n"]
        text(d, ax, ay, num, abf, col)
        nx = ax + int(tw(num, abf)) + 4
        rest = "%s \u2014 %s" % (st["place"], st["headline"])
        text(d, nx, ay, ellipsize(rest, af, col_w - (nx - ax) - 2), af, INK)
    d.line([map_x, y + map_h + 4, map_x + map_w, y + map_h + 4], fill=LINE,
           width=1)
    text(d, map_x, y + map_h + 8,
         "1\u201313 = the drawn stories \u00b7 positions approximate",
         font("sansi", 9), MUTED)
    y += map_h + 8

    # ---- DATE CHECK ----
    fnt = font("sans", 11)
    items = " \u00b7 ".join(S.DATE_CHECK)
    lines = wrap("DATE CHECK \u2014 LEFT OUT AS OTHER DAYS' NEWS:  " + items,
                 fnt, CW)
    y = draw_lines(d, M, y, lines, fnt, INK, leading=13)
    ny = wrap("NOT YET:  " + " \u00b7 ".join(S.NOT_YET), fnt, CW)
    y = draw_lines(d, M, y + 2, ny, fnt, MUTED, leading=13)
    y += 4

    # ---- HOW SURE + footer ----
    hs = " \u00b7 ".join("%s %s" % (k, v) for k, v in S.HOW_SURE)
    hsf = font("sans", 10)
    text(d, M, y, "HOW SURE \u2014 " + ellipsize(hs, hsf, CW), hsf, MUTED)
    y += 12
    d.line([M, y, M + CW, y], fill=LINE, width=1)
    y += 3
    ff = font("sans", 10)
    foot = ("Sources: %s.  Drawings original, made for this page.  "
            "Every story first reported %s."
            % (S.FOOTER_SOURCES, S.DAY_SHORT))
    text(d, M, y, ellipsize(foot, ff, CW), ff, MUTED)
    y += 10

    img.save("entry.png", optimize=True)
    return {"shown": len(shown), "also": n_also, "regions": len(counts),
            "fields": len(fields), "bottom": y, "predicted": total}


if __name__ == "__main__":
    info = build()
    print("built entry.png: shown=%d also=%d regions=%d fields=%d "
          "bottom=%d predicted=%d"
          % (info["shown"], info["also"], info["regions"], info["fields"],
             info["bottom"], info["predicted"]))
