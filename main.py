#!/usr/bin/env python3
"""THE WORLD IN ONE DAY v2 - Thursday 3 December 2026 front page.
Thursday leads first: Kyiv toll, Kim leaves China, November breaks 2C.
46 stories, 12 regions, 13 fully drawn scene panels (stories 1-13).
Deterministic 1024x1024 PNG. Stdlib + PIL only, no network, seed 20261203.
"""
import math
import os
import random
import shutil
from pathlib import Path

try:
    from PIL import Image, ImageDraw, ImageFont
    PIL_OK = True
except ImportError:  # pragma: no cover - fallback path
    PIL_OK = False

PAGE_W, PAGE_H = 1024, 1024
SEED = 20261203
PAPER = (247, 241, 226)
INK = (26, 26, 26)
NAVY = (20, 33, 60)
NAVY_DEEP = (12, 21, 40)
GOLD = (196, 140, 32)
GOLD_PALE = (228, 180, 76)
CREAM = (251, 245, 229)
FADED = (99, 89, 73)
LINECOL = (148, 128, 98)
CRIMSON = (164, 30, 30)
SKYDAY = (178, 202, 225)
SKYDEEP = (116, 150, 186)
SAND = (228, 214, 185)
PINE = (30, 92, 86)
EMBER = (255, 118, 58)

SERIF_PLAIN = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SERIF_STRONG = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS_PLAIN = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_STRONG = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def load_font(path, size):
    try:
        return ImageFont.truetype(path, size)
    except Exception:
        return ImageFont.load_default()


def split_lines(canvas, text, face, width):
    """Greedy word wrap measured in pixels; returns the wrapped lines."""
    words = text.split()
    out, current = [], ""
    for word in words:
        trial = (current + " " + word).strip()
        if canvas.textlength(trial, font=face) <= width or not current:
            current = trial
        else:
            out.append(current)
            current = word
    if current:
        out.append(current)
    return out


def block(canvas, x, y, width, text, face, fill=INK, gap=None, limit=None):
    """Draw a wrapped text block; returns the y just below the last line."""
    if gap is None:
        gap = face.size + 4
    lines = split_lines(canvas, text, face, width)
    if limit is not None:
        lines = lines[:limit]
    for line in lines:
        canvas.text((x, y), line, font=face, fill=fill)
        y += gap
    return y


def hrule(canvas, x0, y, x1, colour=LINECOL, thick=1):
    canvas.line([(x0, y), (x1, y)], fill=colour, width=thick)


def speckle(canvas, rng, width, height, total=64000):
    """Seeded print grain: faint dark and light specks across the page."""
    for _ in range(total):
        px = rng.randrange(width)
        py = rng.randrange(height)
        if rng.random() < 0.5:
            canvas.point((px, py), fill=(227, 217, 191))
        else:
            canvas.point((px, py), fill=(251, 247, 235))


def sky_bands(canvas, x, y, w, h, top, bottom, steps=6):
    """Vertical sky gradient painted as stacked bands."""
    for i in range(steps):
        t = i / (steps - 1)
        col = tuple(int(top[c] + (bottom[c] - top[c]) * t) for c in range(3))
        y0 = y + i * h // steps
        y1 = y + (i + 1) * h // steps
        canvas.rectangle([x, y0, x + w, y1], fill=col)


def tower_row(canvas, x, base, heights, width, colour, lit, rng):
    """A row of buildings with scattered lit windows; returns nothing."""
    cx = x
    for bh in heights:
        canvas.rectangle([cx, base - bh, cx + width - 3, base], fill=colour)
        for wy in range(base - bh + 7, base - 5, 13):
            for wx in range(cx + 4, cx + width - 8, 9):
                if rng.random() < 0.5:
                    canvas.point((wx, wy), fill=lit)
        cx += width

def scene_layer(painter, w, h, rng):
    """Render one scene onto its own layer, so paint can never bleed outside
    the scene's box and over neighbouring cells or strips."""
    layer = Image.new("RGB", (w, h), PAPER)
    art = ImageDraw.Draw(layer)
    painter(art, 0, 0, w, h, rng)
    return layer


def paint_kyiv(canvas, x, y, w, h, rng):
    """Scene 1: Kyiv at night — skyline, a burning mall, smoke, rescue lights."""
    sky_bands(canvas, x, y, w, h, (16, 24, 46), (52, 66, 96))
    for _ in range(26):
        sx = x + rng.randrange(w)
        sy = y + rng.randrange(h // 2)
        canvas.point((sx, sy), fill=GOLD_PALE)
    base = y + h - 26
    tower_row(canvas, x + 6, base, [46, 70, 54, 88, 62, 78, 50], 34,
              (34, 48, 76), GOLD_PALE, rng)
    # burning shopping mall, right side
    mx, mw = x + w - 118, 108
    canvas.rectangle([mx, base - 34, mx + mw, base], fill=(58, 44, 40))
    canvas.rectangle([mx, base - 40, mx + mw, base - 34], fill=(90, 60, 44))
    for fx in range(mx + 8, mx + mw - 8, 18):
        canvas.polygon([(fx, base - 34), (fx + 8, base - 48),
                        (fx + 16, base - 34)], fill=EMBER)
    canvas.ellipse([mx + 30, base - 62, mx + 78, base - 40], fill=(120, 110, 104))
    canvas.ellipse([mx + 44, base - 78, mx + 84, base - 56], fill=(150, 142, 134))
    canvas.ellipse([mx + 58, base - 92, mx + 92, base - 72], fill=(170, 162, 152))
    canvas.rectangle([x, base, x + w, y + h], fill=(18, 26, 44))
    canvas.text((x + 10, y + h - 52), "24", font=load_font(SERIF_STRONG, 44),
                fill=CREAM)
    canvas.text((x + 78, y + h - 26), "DEAD ACROSS UKRAINE",
                font=load_font(SANS_STRONG, 11), fill=GOLD_PALE)


def paint_train(canvas, x, y, w, h, rng):
    """Scene 2: Kim's green armoured train leaving Tianjin at dusk."""
    sky_bands(canvas, x, y, w, h, (216, 178, 122), (140, 96, 74))
    canvas.ellipse([x + w - 74, y + 8, x + w - 26, y + 56], fill=(245, 214, 140))
    # Tianjin skyline behind the train
    base = y + h - 46
    tower_row(canvas, x + 8, base, [58, 84, 48, 96, 66, 40], 44,
              (96, 74, 66), (245, 214, 140), rng)
    canvas.rectangle([x, base, x + w, y + h], fill=(52, 44, 40))
    ty = y + h - 40
    canvas.rectangle([x + 14, ty, x + w - 14, ty + 26], fill=(26, 68, 44))
    canvas.rectangle([x + 14, ty, x + w - 14, ty + 6], fill=(16, 48, 32))
    for i in range(7):
        wx = x + 28 + i * 42
        canvas.rectangle([wx, ty + 10, wx + 26, ty + 21], fill=(242, 226, 172))
    for i in range(2):
        fx = x + 70 + i * 130
        canvas.polygon([(fx, ty - 18), (fx + 22, ty - 18), (fx + 22, ty - 3)],
                       fill=CRIMSON)
        canvas.line([(fx, ty - 18), (fx, ty)], fill=CREAM, width=2)
    canvas.rectangle([x, ty + 28, x + w, ty + 31], fill=(30, 30, 30))
    for i in range(8):
        canvas.ellipse([x + 22 + i * 38, ty + 32, x + 34 + i * 38, ty + 42],
                       fill=(22, 22, 22))
    canvas.text((x + 10, y + 6), "TIANJIN  •  HEADING HOME",
                font=load_font(SANS_STRONG, 11), fill=CREAM)


def paint_climate(canvas, x, y, w, h, rng):
    """Scene 3: a warming globe — red heat bands over a blue Earth, big 2.05."""
    sky_bands(canvas, x, y, w, h, (24, 40, 72), (70, 90, 120))
    cx, cy, r = x + w // 2, y + h // 2 + 6, min(w, h) // 2 - 14
    canvas.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(46, 110, 150))
    canvas.ellipse([cx - r, cy - r, cx + r, cy - r + 26], fill=(220, 230, 235))
    canvas.ellipse([cx - r + 12, cy - 8, cx - r + 62, cy + 26], fill=(52, 140, 90))
    canvas.ellipse([cx + 8, cy + 18, cx + 66, cy + 52], fill=(52, 140, 90))
    canvas.ellipse([cx - r, cy + r - 30, cx + r, cy + r], fill=(220, 230, 235))
    for i, ang in enumerate(range(-60, 241, 30)):
        rad = math.radians(ang)
        ox = int((r + 8) * math.cos(rad))
        oy = int((r + 8) * math.sin(rad))
        canvas.line([(cx + ox, cy + oy),
                     (cx + int((r + 20) * math.cos(rad)),
                      cy + int((r + 20) * math.sin(rad)))],
                    fill=EMBER if i % 2 == 0 else GOLD, width=3)
    canvas.ellipse([cx - r, cy - r, cx + r, cy + r], outline=CREAM, width=2)
    canvas.text((x + 10, y + h - 30), "2.05°C  •  FIRST MONTH EVER",
                font=load_font(SANS_STRONG, 11), fill=CREAM)


def paint_court(canvas, x, y, w, h, rng):
    """Scene 4: Seoul courtroom — columns, bench, gavel, five-year sentence."""
    sky_bands(canvas, x, y, w, h, (58, 52, 66), (30, 28, 38))
    for i in range(4):
        colx = x + 22 + i * (w - 44) // 3
        canvas.rectangle([colx, y + 12, colx + 16, y + h - 40], fill=(210, 196, 160))
        canvas.rectangle([colx - 4, y + 8, colx + 20, y + 14], fill=GOLD_PALE)
        canvas.rectangle([colx - 4, y + h - 46, colx + 20, y + h - 40],
                         fill=GOLD_PALE)
    canvas.rectangle([x + w // 2 - 66, y + h - 62, x + w // 2 + 66, y + h - 34],
                     fill=(96, 58, 40))
    canvas.rectangle([x + w // 2 - 66, y + h - 62, x + w // 2 + 66, y + h - 56],
                     fill=(150, 100, 60))
    gx, gy = x + w // 2 - 20, y + h - 84
    canvas.line([(gx, gy), (gx + 40, gy - 22)], fill=GOLD_PALE, width=5)
    canvas.rectangle([gx + 26, gy - 34, gx + 46, gy - 16], fill=GOLD_PALE)
    canvas.rectangle([gx - 8, gy + 2, gx + 48, gy + 6], fill=CREAM)
    canvas.text((x + 10, y + h - 28), "5 YEARS  •  UPHELD",
                font=load_font(SANS_STRONG, 11), fill=CREAM)

def paint_boat(canvas, x, y, w, h, rng):
    """Scene 5: the Atlantic off Mauritania — waves, a capsized boat, a life ring."""
    sky_bands(canvas, x, y, w, h, (150, 180, 200), (210, 200, 170))
    canvas.rectangle([x, y + h * 2 // 5, x + w, y + h], fill=(26, 68, 96))
    for i in range(4):
        wy = y + h * 2 // 5 + 12 + i * 16
        for wx in range(x, x + w, 26):
            canvas.arc([wx, wy, wx + 24, wy + 12], 180, 360, fill=(150, 190, 210),
                       width=2)
    # capsized wooden boat, hull up
    bx, by = x + w // 2 - 66, y + h - 62
    canvas.pieslice([bx, by - 26, bx + 132, by + 26], 180, 360, fill=(110, 72, 40))
    canvas.rectangle([bx + 8, by - 4, bx + 124, by + 4], fill=(70, 44, 24))
    for i in range(5):
        px = bx + 14 + i * 24
        canvas.ellipse([px, by - 34, px + 10, by - 24], fill=(240, 220, 180))
    # orange life ring floating nearby
    rx, ry = x + w - 52, y + h - 40
    canvas.ellipse([rx, ry, rx + 26, ry + 26], outline=EMBER, width=6)
    canvas.ellipse([rx + 8, ry + 8, rx + 18, ry + 18], outline=CREAM, width=2)
    canvas.text((x + 10, y + 6), "395 ABOARD  •  171 SURVIVED",
                font=load_font(SANS_STRONG, 10), fill=NAVY)


def paint_capitol(canvas, x, y, w, h, rng):
    """Scene 6: the US Capitol dome over a signed bill — Epstein files act II."""
    sky_bands(canvas, x, y, w, h, (176, 200, 222), (226, 214, 184))
    canvas.ellipse([x + w - 62, y + 8, x + w - 22, y + 48], fill=(245, 224, 160))
    cx = x + w // 2
    base = y + h - 30
    canvas.rectangle([x + 30, base - 26, x + w - 30, base], fill=(232, 226, 210))
    canvas.rectangle([x + 44, base - 44, x + w - 44, base - 26], fill=(222, 214, 194))
    for i in range(7):
        colx = x + 56 + i * ((w - 112) // 6)
        canvas.rectangle([colx, base - 44, colx + 8, base - 26], fill=(250, 246, 232))
    canvas.pieslice([cx - 52, base - 96, cx + 52, base - 8], 180, 360,
                    fill=(240, 236, 220))
    canvas.rectangle([cx - 4, base - 108, cx + 4, base - 92], fill=(240, 236, 220))
    canvas.ellipse([cx - 5, base - 114, cx + 5, base - 104], fill=GOLD)
    canvas.rectangle([x, base, x + w, y + h], fill=(58, 66, 60))
    # the bill, bottom left
    canvas.rectangle([x + 10, y + h - 34, x + 108, y + h - 8], fill=CREAM)
    for i in range(3):
        canvas.line([(x + 16, y + h - 28 + i * 6), (x + 102, y + h - 28 + i * 6)],
                    fill=FADED, width=1)
    canvas.text((x + 116, y + h - 28), "419–4  •  UNANIMOUS",
                font=load_font(SANS_STRONG, 10), fill=CREAM)


def paint_clipper(canvas, x, y, w, h, rng):
    """Scene 7: Europa Clipper slingshots past Earth — black sky, blue limb."""
    canvas.rectangle([x, y, x + w, y + h], fill=(8, 12, 26))
    for _ in range(34):
        sx = x + rng.randrange(w)
        sy = y + rng.randrange(h)
        canvas.point((sx, sy), fill=CREAM)
    ex, ey, er = x + 34, y + h - 8, 86
    canvas.ellipse([ex - er, ey - er, ex + er, ey + er], fill=(52, 110, 168))
    canvas.ellipse([ex - er, ey - er, ex + er, ey + er], outline=(120, 180, 220),
                   width=2)
    canvas.ellipse([ex - er + 22, ey - er + 18, ex - er + 58, ey - er + 44],
                   fill=(70, 140, 90))
    # spacecraft with long solar wings, top right
    sx, sy = x + w - 96, y + 34
    canvas.rectangle([sx, sy, sx + 34, sy + 12], fill=(200, 200, 200))
    canvas.rectangle([sx - 52, sy + 2, sx, sy + 10], fill=(40, 90, 160))
    canvas.rectangle([sx + 34, sy + 2, sx + 86, sy + 10], fill=(40, 90, 160))
    for i in range(3):
        canvas.line([(sx - 50 + i * 18, sy + 2), (sx - 50 + i * 18, sy + 10)],
                    fill=CREAM, width=1)
        canvas.line([(sx + 36 + i * 18, sy + 2), (sx + 36 + i * 18, sy + 10)],
                    fill=CREAM, width=1)
    canvas.arc([x + 20, y + 10, x + w - 10, y + h - 10], 300, 60,
               fill=GOLD_PALE, width=2)
    canvas.text((x + 10, y + h - 26), "3,200 KM  •  20:14 UTC",
                font=load_font(SANS_STRONG, 10), fill=CREAM)


def paint_riyadh(canvas, x, y, w, h, rng):
    """Scene 8: Riyadh before dawn — tower, intercept burst, smoke trail."""
    sky_bands(canvas, x, y, w, h, (20, 26, 48), (70, 60, 80))
    for _ in range(18):
        sx = x + rng.randrange(w)
        sy = y + rng.randrange(h // 2)
        canvas.point((sx, sy), fill=GOLD_PALE)
    base = y + h - 24
    tower_row(canvas, x + 6, base, [60, 92, 70, 110, 58, 84], 40,
              (40, 44, 70), GOLD_PALE, rng)
    # intercept burst high over the city
    bx, by = x + w - 78, y + 26
    for ang in range(0, 360, 30):
        rad = math.radians(ang)
        canvas.line([(bx, by),
                     (bx + int(30 * math.cos(rad)), by + int(30 * math.sin(rad)))],
                    fill=EMBER, width=3)
    canvas.ellipse([bx - 9, by - 9, bx + 9, by + 9], fill=(255, 190, 90))
    canvas.ellipse([bx - 4, by + 12, bx + 26, by + 40], fill=(150, 142, 134))
    canvas.ellipse([bx - 16, by + 34, bx + 12, by + 58], fill=(170, 162, 152))
    canvas.rectangle([x, base, x + w, y + h], fill=(22, 26, 42))
    canvas.text((x + 10, y + h - 26), "02:00  •  4 HURT",
                font=load_font(SANS_STRONG, 11), fill=CREAM)

def paint_omaha(canvas, x, y, w, h, rng):
    """Scene 9: Omaha at dusk — skyline, a rising market line, big 96."""
    sky_bands(canvas, x, y, w, h, (26, 34, 62), (90, 80, 70))
    canvas.ellipse([x + w - 66, y + 10, x + w - 22, y + 54], fill=GOLD_PALE)
    base = y + h - 26
    tower_row(canvas, x + 6, base, [50, 76, 58, 96, 66, 82, 48], 36,
              (38, 54, 88), GOLD_PALE, rng)
    pts = [(x + 8, base - 18), (x + 56, base - 38), (x + 112, base - 26),
           (x + 168, base - 52), (x + 224, base - 40), (x + w - 12, base - 66)]
    canvas.line(pts, fill=GOLD, width=3)
    canvas.ellipse([pts[-1][0] - 5, pts[-1][1] - 5, pts[-1][0] + 5, pts[-1][1] + 5],
                   fill=GOLD)
    canvas.rectangle([x, base, x + w, y + h], fill=(20, 30, 54))
    canvas.text((x + 10, y + h - 48), "96", font=load_font(SERIF_STRONG, 40),
                fill=CREAM)
    canvas.text((x + 74, y + h - 26), "OMAHA  •  1930–2026",
                font=load_font(SANS_STRONG, 10), fill=GOLD_PALE)


def paint_reel(canvas, x, y, w, h, rng):
    """Scene 10: a London stage — film reel, clapperboard, 1933–2026."""
    canvas.rectangle([x, y, x + w, y + h], fill=(50, 38, 44))
    canvas.ellipse([x + 14, y + 8, x + 100, y + 94], outline=CREAM, width=4)
    canvas.ellipse([x + 42, y + 36, x + 72, y + 66], outline=GOLD_PALE, width=3)
    for ang in range(0, 360, 60):
        rad = math.radians(ang)
        dx = int(28 * math.cos(rad))
        dy = int(28 * math.sin(rad))
        canvas.ellipse([x + 57 + dx - 6, y + 51 + dy - 6,
                        x + 57 + dx + 6, y + 51 + dy + 6],
                       outline=SKYDAY, width=2)
    canvas.rectangle([x + 128, y + 16, x + w - 12, y + 44], fill=(28, 28, 28))
    for i in range(5):
        sx = x + 134 + i * 32
        canvas.polygon([(sx, y + 16), (sx + 16, y + 16), (sx + 8, y + 44),
                        (sx - 8, y + 44)],
                       fill=CREAM if i % 2 == 0 else (28, 28, 28))
    canvas.rectangle([x + 128, y + 44, x + w - 12, y + 74], fill=(24, 24, 24),
                     outline=CREAM, width=2)
    canvas.text((x + 136, y + 52), "1933–2026", font=load_font(SERIF_STRONG, 16),
                fill=GOLD_PALE)
    canvas.text((x + 10, y + h - 26), "LONDON  •  100+ FILMS",
                font=load_font(SANS_STRONG, 10), fill=CREAM)


def paint_parliament(canvas, x, y, w, h, rng):
    """Scene 11: New Delhi — parliament dome and a 363–166 vote tally."""
    sky_bands(canvas, x, y, w, h, (210, 170, 120), (150, 110, 80))
    canvas.ellipse([x + 30, y + 10, x + 66, y + 46], fill=(245, 220, 150))
    cx = x + w // 2
    base = y + h - 26
    canvas.rectangle([x + 24, base - 24, x + w - 24, base], fill=(176, 150, 110))
    for i in range(6):
        colx = x + 36 + i * ((w - 72) // 5)
        canvas.rectangle([colx, base - 24, colx + 7, base], fill=(240, 232, 210))
    canvas.pieslice([cx - 44, base - 66, cx + 44, base - 6], 180, 360,
                    fill=(196, 168, 124))
    canvas.rectangle([cx - 3, base - 76, cx + 3, base - 62], fill=(196, 168, 124))
    canvas.rectangle([x, base, x + w, y + h], fill=(64, 52, 40))
    canvas.text((x + 10, y + h - 26), "363–166  •  850 SEATS",
                font=load_font(SANS_STRONG, 10), fill=CREAM)


def paint_quake(canvas, x, y, w, h, rng):
    """Scene 12: southern Mexico — cracked street, tilted houses, seismograph."""
    sky_bands(canvas, x, y, w, h, (200, 170, 130), (160, 120, 90))
    base = y + h - 26
    for i, tilt in enumerate([-6, 4, -3, 6]):
        hx = x + 14 + i * (w // 4)
        canvas.polygon([(hx, base - 52), (hx + 34, base - 52 - tilt),
                        (hx + 34, base), (hx, base)], fill=(150, 110, 80))
        canvas.polygon([(hx - 4, base - 52), (hx + 17, base - 66 - tilt),
                        (hx + 38, base - 52)], fill=(120, 80, 60))
    canvas.rectangle([x, base, x + w, y + h], fill=(90, 76, 62))
    canvas.line([(x + 10, y + h - 12), (x + w // 3, y + h - 20),
                 (x + w // 2, y + h - 8), (x + 2 * w // 3, y + h - 16),
                 (x + w - 10, y + h - 10)], fill=(30, 24, 18), width=2)
    # seismograph trace across the top
    pts = [(x + 8 + i * 12, y + 14 + (10 if i % 3 else -8) * (1 if i % 5 else 3))
           for i in range(24)]
    canvas.line(pts, fill=CRIMSON, width=2)
    canvas.text((x + 10, y + h - 44), "M6.8", font=load_font(SERIF_STRONG, 22),
                fill=CREAM)


def paint_bus(canvas, x, y, w, h, rng):
    """Scene 13: a Myanmar mountain road — bus, hills, dawn light."""
    sky_bands(canvas, x, y, w, h, (190, 200, 180), (120, 140, 110))
    canvas.ellipse([x + w - 64, y + 8, x + w - 24, y + 48], fill=(245, 224, 150))
    canvas.polygon([(x, y + h - 40), (x + w // 3, y + 40),
                    (x + 2 * w // 3, y + h - 40)], fill=(70, 110, 70))
    canvas.polygon([(x + w // 3, y + h - 40), (x + 2 * w // 3, y + 30),
                    (x + w, y + h - 40)], fill=(90, 130, 80))
    canvas.rectangle([x, y + h - 40, x + w, y + h], fill=(110, 92, 66))
    canvas.polygon([(x, y + h - 40), (x + w, y + h - 22), (x + w, y + h),
                    (x, y + h)], fill=(80, 66, 48))
    bx, by = x + w // 2 - 70, y + h - 62
    canvas.rectangle([bx, by, bx + 140, by + 26], fill=(180, 60, 44))
    canvas.rectangle([bx, by - 8, bx + 140, by], fill=(150, 48, 36))
    for i in range(6):
        wx = bx + 10 + i * 22
        canvas.rectangle([wx, by + 5, wx + 15, by + 16], fill=(220, 230, 235))
    for i in range(2):
        canvas.ellipse([bx + 18 + i * 96, by + 26, bx + 34 + i * 96, by + 36],
                       fill=(24, 24, 24))
    canvas.text((x + 10, y + 6), "AT LEAST 24 DEAD",
                font=load_font(SANS_STRONG, 10), fill=NAVY)


def small_court(canvas, x, y, w, h, rng):
    """Small scene 4: Seoul courtroom — columns, bench, gavel."""
    canvas.rectangle([x, y, x + w, y + h], fill=(58, 52, 66))
    for i in range(5):
        colx = x + 12 + i * (w - 24) // 4
        canvas.rectangle([colx, y + 6, colx + 10, y + h - 16], fill=(210, 196, 160))
    canvas.rectangle([x + w // 2 - 40, y + h - 16, x + w // 2 + 40, y + h - 6],
                     fill=(96, 58, 40))
    gx, gy = x + w // 2 - 12, y + h - 26
    canvas.line([(gx, gy), (gx + 24, gy - 12)], fill=GOLD_PALE, width=3)
    canvas.rectangle([gx + 16, gy - 18, gx + 28, gy - 8], fill=GOLD_PALE)


def small_boat(canvas, x, y, w, h, rng):
    """Small scene 5: the Atlantic — waves, capsized hull, life ring."""
    canvas.rectangle([x, y, x + w, y + h], fill=(150, 180, 200))
    canvas.rectangle([x, y + h // 2, x + w, y + h], fill=(26, 68, 96))
    for i in range(3):
        wy = y + h // 2 + 6 + i * 10
        for wx in range(x, x + w, 22):
            canvas.arc([wx, wy, wx + 20, wy + 10], 180, 360,
                       fill=(150, 190, 210), width=2)
    bx, by = x + w // 2 - 44, y + h - 18
    canvas.pieslice([bx, by - 18, bx + 88, by + 18], 180, 360, fill=(110, 72, 40))
    rx, ry = x + w - 34, y + h - 22
    canvas.ellipse([rx, ry, rx + 18, ry + 18], outline=EMBER, width=4)


def small_capitol(canvas, x, y, w, h, rng):
    """Small scene 6: the Capitol dome over its base."""
    sky_bands(canvas, x, y, w, h, (176, 200, 222), (226, 214, 184))
    cx = x + w // 2
    base = y + h - 8
    canvas.rectangle([x + 20, base - 14, x + w - 20, base], fill=(232, 226, 210))
    for i in range(6):
        colx = x + 34 + i * ((w - 68) // 5)
        canvas.rectangle([colx, base - 14, colx + 6, base], fill=(250, 246, 232))
    canvas.pieslice([cx - 34, base - 46, cx + 34, base - 6], 180, 360,
                    fill=(240, 236, 220))
    canvas.rectangle([cx - 3, base - 52, cx + 3, base - 42], fill=(240, 236, 220))


def small_clipper(canvas, x, y, w, h, rng):
    """Small scene 7: Clipper past Earth — black sky, blue limb, spacecraft."""
    canvas.rectangle([x, y, x + w, y + h], fill=(8, 12, 26))
    for _ in range(22):
        sx = x + rng.randrange(w)
        sy = y + rng.randrange(h)
        canvas.point((sx, sy), fill=CREAM)
    ex, ey, er = x + 26, y + h + 22, 62
    canvas.ellipse([ex - er, ey - er, ex + er, ey + er], fill=(52, 110, 168))
    canvas.ellipse([ex - er, ey - er, ex + er, ey + er],
                   outline=(120, 180, 220), width=2)
    sx, sy = x + w - 74, y + 12
    canvas.rectangle([sx, sy, sx + 24, sy + 8], fill=(200, 200, 200))
    canvas.rectangle([sx - 36, sy + 1, sx, sy + 7], fill=(40, 90, 160))
    canvas.rectangle([sx + 24, sy + 1, sx + 60, sy + 7], fill=(40, 90, 160))


def small_riyadh(canvas, x, y, w, h, rng):
    """Small scene 8: Riyadh before dawn — towers, intercept burst, smoke."""
    sky_bands(canvas, x, y, w, h, (20, 26, 48), (70, 60, 80))
    base = y + h - 8
    tower_row(canvas, x + 6, base, [22, 34, 26, 40, 24, 30], 30,
              (40, 44, 70), GOLD_PALE, rng)
    bx, by = x + w - 44, y + 14
    for ang in range(0, 360, 30):
        rad = math.radians(ang)
        canvas.line([(bx, by),
                     (bx + int(14 * math.cos(rad)), by + int(14 * math.sin(rad)))],
                    fill=EMBER, width=2)
    canvas.ellipse([bx - 5, by - 5, bx + 5, by + 5], fill=(255, 190, 90))
    canvas.ellipse([bx - 8, by + 10, bx + 14, by + 26], fill=(150, 142, 134))


def small_omaha(canvas, x, y, w, h, rng):
    """Small scene 9: Omaha dusk — skyline, rising market line, 96."""
    sky_bands(canvas, x, y, w, h, (26, 34, 62), (90, 80, 70))
    canvas.ellipse([x + w - 44, y + 4, x + w - 16, y + 32], fill=GOLD_PALE)
    base = y + h - 10
    tower_row(canvas, x + 6, base, [18, 28, 22, 34, 24, 30, 18], 26,
              (38, 54, 88), GOLD_PALE, rng)
    pts = [(x + 6, base - 8), (x + 60, base - 18), (x + 120, base - 12),
           (x + w - 8, base - 26)]
    canvas.line(pts, fill=GOLD, width=2)
    canvas.text((x + 6, y + h - 22), "96", font=load_font(SERIF_STRONG, 20),
                fill=CREAM)


def small_reel(canvas, x, y, w, h, rng):
    """Small scene 10: film reel and clapperboard on a dark stage."""
    canvas.rectangle([x, y, x + w, y + h], fill=(50, 38, 44))
    canvas.ellipse([x + 8, y + 4, x + 52, y + 48], outline=CREAM, width=3)
    canvas.ellipse([x + 22, y + 18, x + 38, y + 34], outline=GOLD_PALE, width=2)
    for ang in range(0, 360, 60):
        rad = math.radians(ang)
        dx = int(14 * math.cos(rad))
        dy = int(14 * math.sin(rad))
        canvas.ellipse([x + 30 + dx - 3, y + 26 + dy - 3,
                        x + 30 + dx + 3, y + 26 + dy + 3],
                       outline=SKYDAY, width=1)
    canvas.rectangle([x + 66, y + 8, x + w - 8, y + 24], fill=(28, 28, 28))
    for i in range(4):
        sx = x + 70 + i * 28
        canvas.polygon([(sx, y + 8), (sx + 14, y + 8), (sx + 7, y + 24),
                        (sx - 7, y + 24)],
                       fill=CREAM if i % 2 == 0 else (28, 28, 28))
    canvas.rectangle([x + 66, y + 24, x + w - 8, y + 44], fill=(24, 24, 24),
                     outline=CREAM, width=1)


def small_parliament(canvas, x, y, w, h, rng):
    """Small scene 11: New Delhi — parliament dome and columns."""
    sky_bands(canvas, x, y, w, h, (210, 170, 120), (150, 110, 80))
    cx = x + w // 2
    base = y + h - 8
    canvas.rectangle([x + 16, base - 12, x + w - 16, base], fill=(176, 150, 110))
    for i in range(6):
        colx = x + 26 + i * ((w - 52) // 5)
        canvas.rectangle([colx, base - 12, colx + 5, base], fill=(240, 232, 210))
    canvas.pieslice([cx - 28, base - 34, cx + 28, base - 4], 180, 360,
                    fill=(196, 168, 124))


def small_quake(canvas, x, y, w, h, rng):
    """Small scene 12: Mexico — tilted houses, cracked street, red trace."""
    sky_bands(canvas, x, y, w, h, (200, 170, 130), (160, 120, 90))
    base = y + h - 8
    for i, tilt in enumerate([-4, 3, -2, 4]):
        hx = x + 10 + i * (w // 4)
        canvas.polygon([(hx, base - 22), (hx + 26, base - 22 - tilt),
                        (hx + 26, base), (hx, base)], fill=(150, 110, 80))
    pts = [(x + 6 + i * 10, y + 8 + (6 if i % 3 else -5) * (1 if i % 5 else 2))
           for i in range(18)]
    canvas.line(pts, fill=CRIMSON, width=2)
    canvas.text((x + 6, y + h - 20), "M6.8", font=load_font(SERIF_STRONG, 15),
                fill=CREAM)


def small_bus(canvas, x, y, w, h, rng):
    """Small scene 13: a Myanmar mountain road — bus, hills, dawn light."""
    sky_bands(canvas, x, y, w, h, (190, 200, 180), (120, 140, 110))
    canvas.ellipse([x + w - 40, y + 4, x + w - 12, y + 32], fill=(245, 224, 150))
    canvas.polygon([(x, y + h - 14), (x + w // 3, y + 16),
                    (x + 2 * w // 3, y + h - 14)], fill=(70, 110, 70))
    canvas.rectangle([x, y + h - 14, x + w, y + h], fill=(110, 92, 66))
    bx, by = x + w // 2 - 52, y + h - 30
    canvas.rectangle([bx, by, bx + 104, by + 18], fill=(180, 60, 44))
    for i in range(5):
        wx = bx + 8 + i * 20
        canvas.rectangle([wx, by + 4, wx + 12, by + 12], fill=(220, 230, 235))
    for i in range(2):
        canvas.ellipse([bx + 14 + i * 72, by + 18, bx + 26 + i * 72, by + 26],
                       fill=(24, 24, 24))


SCENE_SMALL = {
    4: small_court, 5: small_boat, 6: small_capitol, 7: small_clipper,
    8: small_riyadh, 9: small_omaha, 10: small_reel, 11: small_parliament,
    12: small_quake, 13: small_bus,
}

SCENE_PAINT = {
    1: paint_kyiv, 2: paint_train, 3: paint_climate, 4: paint_court,
    5: paint_boat, 6: paint_capitol, 7: paint_clipper, 8: paint_riyadh,
    9: paint_omaha, 10: paint_reel, 11: paint_parliament, 12: paint_quake,
    13: paint_bus,
}

# The three Thursday leads across the top strip.
LEADS = [
    {
        "num": 1, "region": "KYIV, UKRAINE",
        "head": "KYIV COUNTS 24 DEAD",
        "body": ("Wednesday's strikes killed at least 24 across Ukraine — "
                 "10 in Kyiv, six at Kharkiv's bus station. Thursday: a "
                 "missile hit a Kyiv mall, killing four."),
        "src": "AFP  •  REUTERS  —  WED + THU",
        "tag": "CONFIRMED",
    },
    {
        "num": 2, "region": "BEIJING  •  TIANJIN",
        "head": "KIM LEAVES CHINA",
        "body": ("North Korea's leader ends his first state visit to China "
                 "since 1982: Beijing talks, tea at Zhongnanhai, a Tianjin "
                 "tour — then the armoured train home. Beijing confirmed on "
                 "Thursday the visit had ended."),
        "src": "KCNA  •  XINHUA  •  AP  —  THU",
        "tag": "CONFIRMED",
    },
    {
        "num": 3, "region": "GLOBAL  •  CLIMATE",
        "head": "NOVEMBER BREAKS 2°C",
        "body": ("The first month ever to average above 2°C: November ran "
                 "2.05°C over pre-industrial levels, Copernicus said. "
                 "28 November alone peaked at 2.3°C."),
        "src": "COPERNICUS  •  ERA5  —  WED",
        "tag": "CONFIRMED",
    },
]

# Pictured stories 4-13: (num, region, head, fact, source, tag)
GRID = [
    (4, "SEOUL", "FIVE YEARS, UPHELD",
     "Kim Keon Hee's 5-year term upheld.",
     "AP • REUTERS — THU", "CONFIRMED"),
    (5, "MAURITANIA", "224 DEAD OFF MAURITANIA",
     "395 aboard, 171 survived; 224 dead.",
     "BBC • REUTERS — TUE", "REPORTED"),
    (6, "WASHINGTON", "EPSTEIN BILL TO TRUMP",
     "Bill passes Senate; awaits signature.",
     "XINHUA • AP — WED", "CONFIRMED"),
    (7, "SPACE", "CLIPPER FLIES BY EARTH",
     "Flyby 20:14 UTC; Jupiter arrival 2030.",
     "NASA — THU", "CONFIRMED"),
    (8, "RIYADH", "MISSILE DEBRIS HITS RIYADH",
     "Missile shot down; debris hits a tower.",
     "REUTERS — THU", "CONFIRMED"),
    (9, "OMAHA", "BUFFETT DIES AT 96",
     "Announced Tue; shares rose on Wed.",
     "BERKSHIRE • REUTERS", "CONFIRMED"),
    (10, "LONDON", "MICHAEL CAINE DIES AT 93",
     "Two Oscars, 100+ films; died at home.",
     "FAMILY • AP — TUE", "CONFIRMED"),
    (11, "NEW DELHI", "INDIA VOTES 363–166",
     "Lok Sabha passes 850-seat plan.",
     "REUTERS — TUE", "CONFIRMED"),
    (12, "MEXICO", "M6.8 SHAKES MEXICO",
     "Quake shakes south, felt in capital.",
     "REPORTS — THU", "REPORTED"),
    (13, "MYANMAR", "BUS CRASH KILLS 24",
     "At least 24 killed, incl. students.",
     "REPORTS — THU", "REPORTED"),
]

NUMBERS = [
    ("24", "KYIV DEAD"),
    ("224", "BOAT DEAD"),
    ("2.05°C", "NOVEMBER"),
    ("5 YRS", "KIM KEON HEE"),
    ("96", "BUFFETT, AGE"),
    ("93", "CAINE, AGE"),
    ("481", "TRADE SECRETS"),
    ("363–166", "INDIA VOTE"),
    ("6.8", "MEXICO QUAKE"),
    ("3,200 KM", "CLIPPER"),
]

# Numbered list 14-46: (num, head, fact) — one line each, kept short.
LISTED = [
    (14, "HASAN EXECUTION BACK ON", "Court lifts halt; firing squad set Thu"),
    (15, "IRAN USED STARLINK", "In attacks on US forces, WaPo reports"),
    (16, "UN: WAR CRIMES IN LEBANON", "UN: Israel committed war crimes"),
    (17, "SIX OUTPOSTS DEMOLISHED", "Rare crackdown on settlers"),
    (18, "GERMANY'S €6.7BN SPACE PLAN", "€6.7bn space-defence package"),
    (19, "HUANG ON CAPITOL HILL", "Nvidia chief grilled over China chips"),
    (20, "APPLE v OPENAI: 481 SECRETS", "Apple calls it 'tip of iceberg'"),
    (21, "CHINA'S ORBITAL WEAPON TEST", "Oct test, Pentagon confirms"),
    (22, "DOW'S 7TH STRAIGHT GAIN", "Dow 51,257 +0.63%; S&P −0.04%"),
    (23, "SEJONG STABBING", "Ex-official kills 1; safety review"),
    (24, "SYRIA AID", "Trump clears US military assistance for Syria"),
    (25, "SUDAN TALKS", "UAE pulls out of the Sudan peace group"),
    (26, "BEIRUT PROTESTS", "Hezbollah supporters out 2nd evening"),
    (27, "MEXICO POLITICS", "Lawmakers camp in electoral HQ"),
    (28, "NOBEL PRIZE", "Peace chief gets no new term"),
    (29, "SENEGAL", "TikTok asked to drop migrant-boat content"),
    (30, "LIBYA ROW", "Russia: Kyiv used Albanian coast vs its ships"),
    (31, "SHADOW FLEET", "EU boards Russian tanker off Oman"),
    (32, "NATO ON UKRAINE", "Russia struggling at front, hits cities"),
    (33, "UKRAINE GAINS", "Airborne troops retake 875 sq km"),
    (34, "FAMINE WARNING", "UN: hunger red in 3 African states"),
    (35, "YEMEN", "Renewed war, record hunger; UNSC meets"),
    (36, "PAKISTAN", "Troops begin deploying to Saudi Arabia"),
    (37, "ISRAEL POLITICS", "Eisenkot bid wobbles on Arab row"),
    (38, "EU FAR RIGHT", "Conservatives refuse cordon sanitaire"),
    (39, "HYBRID WAR", "Russian sabotage and drones divide NATO"),
    (40, "FRANCE", "Minister slams NATO-exit pitches by Le Pen"),
    (41, "CYBER", "Hackers breach US Air Force Cloud One"),
    (42, "PANTONE 2027", "'Aqua Splash' is the Color of the Year"),
    (43, "BANGLADESH", "Ousted Hasina sets 16 Dec for her return"),
    (44, "SINNER OUT", "Surgeon: 4–6 months; Aus Open missed"),
    (45, "ATP FINALS", "Alcaraz beats Zverev in the Turin final"),
    (46, "EUROPEAN FOOTBALL", "Liverpool 3–0 Brugge; Real 5–1 PSV"),
]

TIMELINE = [
    ("TUE 1 DEC 02:00", "Migrant boat capsizes off Mauritania; 224 dead"),
    ("TUE 1 DEC 14:00", "Kim's train reaches Beijing; Buffett dies, 96"),
    ("TUE 1 DEC", "Lok Sabha passes delimitation, 363–166"),
    ("WED 2 DEC 11:47", "Senate passes Epstein bill II, unanimous"),
    ("WED 2 DEC", "Kyiv wave kills 24; November 2.05°C reported"),
    ("THU 3 DEC 02:00", "Riyadh missile debris; 4 hurt in Olaya"),
    ("THU 3 DEC 20:14", "Clipper flies by Earth, 3,200 km up"),
]

# Schematic map pins (x, y in the map band), stories 1-13, spread apart.
PINS = [
    (1, 310, 855), (2, 465, 850), (3, 250, 925), (4, 485, 875),
    (5, 130, 915), (6, 120, 865), (7, 400, 930), (8, 350, 890),
    (9, 150, 885), (10, 270, 850), (11, 405, 880), (12, 95, 900),
    (13, 440, 905),
]

def paint_masthead(canvas):
    canvas.rectangle([0, 0, PAGE_W, 70], fill=NAVY)
    canvas.rectangle([0, 70, PAGE_W, 73], fill=GOLD)
    title_face = load_font(SERIF_STRONG, 40)
    title = "THE WORLD IN ONE DAY"
    tw = canvas.textlength(title, font=title_face)
    canvas.text(((PAGE_W - tw) / 2, 5), title, font=title_face, fill=CREAM)
    small = load_font(SANS_STRONG, 12)
    left = "THURSDAY 3 DECEMBER 2026"
    canvas.text((14, 50), left, font=small, fill=GOLD_PALE)
    right = "46 STORIES  •  12 REGIONS  •  13 DRAWN SCENES  •  TIMES UTC"
    rw = canvas.textlength(right, font=small)
    canvas.text((PAGE_W - 14 - rw, 50), right, font=small, fill=CREAM)


def paint_lead(img, canvas, x, y, w, story, rng):
    """One of the three big Thursday leads: scene, headline, body, source."""
    h = 222
    canvas.rectangle([x, y, x + w, y + h], outline=INK, width=2)
    img.paste(scene_layer(SCENE_PAINT[story["num"]], w - 4, 100, rng),
              (x + 2, y + 2))
    tx = x + 10
    ty = y + 108
    canvas.text((tx, ty), "%d  •  %s" % (story["num"], story["region"]),
                font=load_font(SANS_STRONG, 11), fill=CRIMSON)
    block(canvas, tx, ty + 15, w - 20, story["head"],
          load_font(SERIF_STRONG, 20), gap=23, limit=1)
    block(canvas, tx, ty + 40, w - 20, story["body"],
          load_font(SERIF_PLAIN, 11), gap=13, limit=4)
    canvas.text((tx, y + h - 16), story["src"], font=load_font(SANS_PLAIN, 9),
                fill=FADED)
    tag = "  " + story["tag"] + "  "
    tf = load_font(SANS_STRONG, 9)
    tw = canvas.textlength(tag, font=tf)
    canvas.rectangle([x + w - 10 - tw, y + h - 19, x + w - 10, y + h - 5],
                     fill=PINE)
    canvas.text((x + w - 10 - tw, y + h - 17), tag, font=tf, fill=CREAM)


def paint_numbers(canvas):
    y, h = 300, 42
    canvas.rectangle([0, y, PAGE_W, y + h], fill=NAVY)
    canvas.rectangle([0, y, PAGE_W, y + 2], fill=GOLD)
    cw = PAGE_W // len(NUMBERS)
    for i, (num, label) in enumerate(NUMBERS):
        cx = i * cw + cw // 2
        nf = load_font(SANS_STRONG, 17)
        nw = canvas.textlength(num, font=nf)
        canvas.text((cx - nw / 2, y + 5), num, font=nf, fill=GOLD_PALE)
        lf = load_font(SANS_PLAIN, 8)
        lw = canvas.textlength(label, font=lf)
        canvas.text((cx - lw / 2, y + 27), label, font=lf, fill=CREAM)
        if i:
            canvas.line([(i * cw, y + 7), (i * cw, y + h - 7)],
                        fill=(70, 88, 120), width=1)


def paint_grid(img, canvas, rng):
    y0 = 346
    canvas.text((10, y0), "THIRTEEN SCENES FROM THE DAY  —  STORIES 4–13",
                font=load_font(SANS_STRONG, 11), fill=NAVY)
    hrule(canvas, 10, y0 + 15, 1014, colour=GOLD, thick=2)
    xs = [10, 209, 408, 607, 806]
    ys = [366, 478]
    for i, (num, region, head, fact, src, tag) in enumerate(GRID):
        x = xs[i % 5]
        y = ys[i // 5]
        w, h = 198, 108
        canvas.rectangle([x, y, x + w, y + h], outline=INK, width=1)
        img.paste(scene_layer(SCENE_SMALL[num], w - 2, 58, rng), (x + 1, y + 1))
        canvas.text((x + 6, y + 62), "%d  %s" % (num, region),
                    font=load_font(SANS_STRONG, 9), fill=CRIMSON)
        block(canvas, x + 6, y + 74, w - 12, head, load_font(SANS_STRONG, 11),
              gap=13, limit=1)
        canvas.text((x + 6, y + 88), fact, font=load_font(SANS_PLAIN, 8),
                    fill=INK)
        canvas.text((x + 6, y + h - 11), src, font=load_font(SANS_PLAIN, 7),
                    fill=FADED)
        tw = canvas.textlength(tag, font=load_font(SANS_STRONG, 7))
        canvas.text((x + w - 6 - tw, y + h - 11), tag,
                    font=load_font(SANS_STRONG, 7), fill=PINE)


def paint_list(canvas):
    y0 = 592
    canvas.text((10, y0), "THE REST OF THE DAY  —  STORIES 14–46",
                font=load_font(SANS_STRONG, 11), fill=NAVY)
    hrule(canvas, 10, y0 + 15, 1014, colour=GOLD, thick=2)
    cols = [10, 348, 686]
    for idx, (num, head, fact) in enumerate(LISTED):
        col = idx // 11
        row = idx % 11
        x = cols[col]
        y = y0 + 21 + row * 17
        text = "%d %s — %s" % (num, head, fact)
        canvas.text((x, y), text, font=load_font(SANS_PLAIN, 9), fill=INK)


def paint_map(canvas, rng):
    y0, y1 = 806, 956
    canvas.rectangle([10, y0, 556, y1], outline=INK, width=1)
    canvas.text((18, y0 + 4), "THE WORLD — PINS 1–13 (SCHEMATIC)",
                font=load_font(SANS_STRONG, 10), fill=NAVY)
    blobs = [(60, 846, 190, 890), (200, 900, 250, 940), (270, 842, 330, 872),
             (290, 890, 360, 940), (350, 844, 520, 896), (460, 912, 520, 940)]
    for (bx0, by0, bx1, by1) in blobs:
        canvas.ellipse([bx0, by0, bx1, by1], fill=SAND, outline=NAVY, width=1)
    for (num, px, py) in PINS:
        canvas.ellipse([px - 8, py - 8, px + 8, py + 8], fill=NAVY,
                       outline=GOLD, width=1)
        t = str(num)
        tf = load_font(SANS_STRONG, 9)
        tw = canvas.textlength(t, font=tf)
        canvas.text((px - tw / 2, py - 6), t, font=tf, fill=CREAM)


def paint_timeline(canvas):
    x0 = 570
    canvas.text((x0, 806), "UTC TIMELINE — THE DAY AS IT HAPPENED",
                font=load_font(SANS_STRONG, 11), fill=NAVY)
    hrule(canvas, x0, 822, 1014, colour=GOLD, thick=2)
    y = 828
    for when, what in TIMELINE:
        canvas.text((x0, y), when, font=load_font(SANS_STRONG, 10), fill=CRIMSON)
        tw = canvas.textlength(when, font=load_font(SANS_STRONG, 10))
        canvas.text((x0 + tw + 8, y), what, font=load_font(SANS_PLAIN, 10),
                    fill=INK)
        y += 18


def paint_footer(canvas):
    canvas.rectangle([0, 962, PAGE_W, PAGE_H], fill=NAVY)
    canvas.rectangle([0, 962, PAGE_W, 964], fill=GOLD)
    lines = [
        "DATE CHECK — This page sums up THURSDAY 3 DECEMBER 2026: Thursday's events, "
        "plus Tue/Wed events first reported in Thursday's editions.",
        "EXCLUDED: Alaska M7.5 quake + tsunami warning (Sun 29 Nov)  •  "
        "Sinner's surgery itself (24 Nov — only the 3 Dec surgeon outlook is kept).",
        "NOTE: Mauritania toll per BBC/local official (earlier reports said 100+)  •  "
        "Epstein bill II awaits the president's signature — not yet law.",
        "TAGS: CONFIRMED = official source  •  REPORTED = reported, not "
        "independently verified  •  CLAIM = one side's claim.",
    ]
    y = 968
    for line in lines:
        canvas.text((14, y), line, font=load_font(SANS_PLAIN, 10), fill=CREAM)
        y += 13

def compose_page():
    """Compose the full 1024x1024 front page and return the PIL image."""
    rng = random.Random(SEED)
    img = Image.new("RGB", (PAGE_W, PAGE_H), PAPER)
    canvas = ImageDraw.Draw(img)
    # Grain goes UNDER the content: paper texture without speckling the
    # text, the navy bands or the drawn scenes.
    speckle(canvas, rng, PAGE_W, PAGE_H, total=220000)
    paint_masthead(canvas)
    for i, story in enumerate(LEADS):
        paint_lead(img, canvas, 10 + i * 338, 74, 328, story, rng)
    paint_numbers(canvas)
    paint_grid(img, canvas, rng)
    paint_list(canvas)
    paint_map(canvas, rng)
    paint_timeline(canvas)
    paint_footer(canvas)
    return img


def render(out_dir):
    """Render entry.png into out_dir; returns the output path."""
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    target = out / "entry.png"
    if PIL_OK:
        img = compose_page()
        img.save(target, format="PNG")
    else:
        # No PIL: fall back to the bundled render of this same program.
        bundled = Path(__file__).resolve().parent / "entry.png"
        shutil.copyfile(bundled, target)
    return target


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    path = render(out_dir)
    print(f"wrote {path} ({path.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
