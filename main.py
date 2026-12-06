#!/usr/bin/env python3
"""THE WORLD REGISTER -- front page summing up the world news of
Sunday 6 December 2026, drawn entirely in code.

Python 3 standard library only (no PIL, no network, no randomness,
no clock). Writes a deterministic 1024x1024 PNG to
$MAKEFUN_OUTPUT_DIR/entry.png (default /output/entry.png).

Run:  MAKEFUN_OUTPUT_DIR=out python3 main.py
"""

import os
import struct
import zlib

W, H = 1024, 1024

# Palette: warm newsprint, black ink, one oxide-red accent.
PAPER = (247, 241, 227)
INK = (24, 22, 20)
RED = (179, 58, 50)
SEA = (96, 130, 158)
SEA_DARK = (62, 92, 118)
CONCRETE = (205, 200, 190)
SMOKE = (150, 146, 138)
SMOKE_LIGHT = (185, 180, 172)
FLAME = (214, 110, 44)
WHITE = (250, 248, 242)

# ---------------------------------------------------------------- font
# 5x7 bitmap font. Each glyph is 7 rows of 5 bits, '1' = ink.
FONT = {
    'A': ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    'B': ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    'C': ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    'D': ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    'E': ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    'F': ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    'G': ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    'H': ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    'I': ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    'J': ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    'K': ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    'L': ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    'M': ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    'N': ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    'O': ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    'P': ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    'Q': ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    'R': ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    'S': ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    'T': ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    'U': ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    'V': ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    'W': ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    'X': ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    'Y': ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    'Z': ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    '0': ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    '1': ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    '2': ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    '3': ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    '4': ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    '5': ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    '6': ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    '7': ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    '8': ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    '9': ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    ' ': ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    ',': ("00000", "00000", "00000", "00000", "00100", "00100", "01000"),
    '.': ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ':': ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ';': ("00000", "01100", "01100", "00000", "00100", "00100", "01000"),
    '-': ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '%': ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    '$': ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    '/': ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    '&': ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    '|': ("00100", "00100", "00100", "00100", "00100", "00100", "00100"),
}

buf = bytearray(W * H * 3)


def fill(c):
    row = bytes(c) * W
    for y in range(H):
        i = y * W * 3
        buf[i:i + W * 3] = row


def set_px(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        buf[i] = c[0]
        buf[i + 1] = c[1]
        buf[i + 2] = c[2]


def fill_rect(x0, y0, x1, y1, c):
    x0 = max(0, x0)
    y0 = max(0, y0)
    x1 = min(W, x1)
    y1 = min(H, y1)
    if x1 <= x0 or y1 <= y0:
        return
    row = bytes(c) * (x1 - x0)
    n = len(row)
    for y in range(y0, y1):
        i = (y * W + x0) * 3
        buf[i:i + n] = row


def hline(x0, x1, y, c):
    fill_rect(x0, y, x1, y + 1, c)


def vline(x, y0, y1, c):
    fill_rect(x, y0, x + 1, y1, c)


def rect_outline(x0, y0, x1, y1, c, t=1):
    fill_rect(x0, y0, x1, y0 + t, c)
    fill_rect(x0, y1 - t, x1, y1, c)
    fill_rect(x0, y0, x0 + t, y1, c)
    fill_rect(x1 - t, y0, x1, y1, c)


def line(x0, y0, x1, y1, c):
    dx = abs(x1 - x0)
    dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    while True:
        set_px(x0, y0, c)
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy


def thick_line(x0, y0, x1, y1, c, t=2):
    for ox in range(t):
        for oy in range(t):
            line(x0 + ox, y0 + oy, x1 + ox, y1 + oy, c)


def circle(cx, cy, r, c):
    # Outline circle, deterministic 720-step parametric walk.
    import math
    for k in range(720):
        a = 2.0 * math.pi * k / 720.0
        set_px(int(round(cx + r * math.cos(a))),
               int(round(cy + r * math.sin(a))), c)


def fill_circle(cx, cy, r, c):
    for dy in range(-r, r + 1):
        dx = int((r * r - dy * dy) ** 0.5)
        hline(cx - dx, cx + dx + 1, cy + dy, c)


def fill_triangle(x0, y0, x1, y1, x2, y2, c):
    pts = sorted(((x0, y0), (x1, y1), (x2, y2)), key=lambda p: p[1])
    (ax, ay), (bx, by), (cx, cy) = pts
    if ay == cy:
        return
    for y in range(ay, cy + 1):
        if y < by:
            t1 = (y - ay) / (by - ay) if by != ay else 0.0
            xa = ax + (bx - ax) * t1
        else:
            t1 = (y - by) / (cy - by) if cy != by else 0.0
            xa = bx + (cx - bx) * t1
        t2 = (y - ay) / (cy - ay)
        xb = ax + (cx - ax) * t2
        lo, hi = (xa, xb) if xa < xb else (xb, xa)
        hline(int(round(lo)), int(round(hi)) + 1, y, c)


def polyline(points, c, t=1):
    for (x0, y0), (x1, y1) in zip(points, points[1:]):
        if t == 1:
            line(x0, y0, x1, y1, c)
        else:
            thick_line(x0, y0, x1, y1, c, t)


# ------------------------------------------------------------------ text

def text_width(t, s):
    return len(t) * 6 * s - s if t else 0


def draw_glyph(ch, x, y, s, c):
    g = FONT.get(ch)
    if g is None:
        return
    for r, row in enumerate(g):
        for col, bit in enumerate(row):
            if bit == '1':
                fill_rect(x + col * s, y + r * s,
                          x + (col + 1) * s, y + (r + 1) * s, c)


def draw_text(t, x, y, s, c, align='l'):
    if align == 'c':
        x -= text_width(t, s) // 2
    elif align == 'r':
        x -= text_width(t, s)
    for ch in t:
        draw_glyph(ch, x, y, s, c)
        x += 6 * s


def wrap(t, s, maxw):
    lines = []
    cur = ''
    for word in t.split(' '):
        trial = word if not cur else cur + ' ' + word
        if text_width(trial, s) <= maxw:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines

# ------------------------------------------------------------- lead art

def draw_pier_scene(x0, y0, x1, y1):
    """Farasan Port pier: cracked concrete deck, cargo crane, concentric
    impact rings over the Red Sea. Geometric editorial illustration."""
    # Sea.
    fill_rect(x0, 430, x1, y1, SEA)
    for wy in (448, 468, 488, 508, 528):
        for wx in range(x0 + 14, x1 - 30, 64):
            hline(wx, wx + 34, wy, SEA_DARK)
    # Pier pillars.
    for px in (100, 220, 340, 460, 560):
        fill_rect(px, 428, px + 18, 500, CONCRETE)
        rect_outline(px, 428, px + 18, 500, INK)
    # Pier deck.
    fill_rect(60, 398, 620, 428, CONCRETE)
    rect_outline(60, 398, 620, 428, INK, 2)
    hline(60, 620, 412, INK)
    # Impact point: smoke, cracks, concentric rings.
    fill_circle(272, 382, 12, SMOKE)
    fill_circle(300, 364, 16, SMOKE_LIGHT)
    fill_circle(330, 384, 11, SMOKE)
    polyline([(300, 413), (280, 405), (260, 410), (246, 402)], INK, 2)
    polyline([(300, 413), (320, 404), (340, 408), (356, 400)], INK, 2)
    polyline([(300, 413), (296, 400), (310, 394)], INK, 2)
    polyline([(300, 413), (282, 420), (262, 424)], INK, 2)
    polyline([(300, 413), (322, 420), (344, 424)], INK, 2)
    for r in (34, 58, 82, 106):
        circle(300, 413, r, RED)
    # Debris.
    for (dx, dy, dw, dh) in ((180, 402, 10, 4), (210, 418, 7, 5),
                             (392, 404, 12, 4), (420, 418, 8, 5),
                             (150, 420, 9, 4), (470, 402, 10, 5)):
        fill_rect(dx, dy, dx + dw, dy + dh, INK)
    # Cargo crane: mast, jib, counter-jib, hook, red container.
    fill_rect(497, 282, 503, 398, INK)
    fill_rect(485, 388, 515, 398, INK)
    thick_line(500, 286, 612, 340, INK, 3)
    thick_line(500, 286, 438, 332, INK, 3)
    vline(600, 340, 378, INK)
    vline(601, 340, 378, INK)
    fill_rect(576, 378, 626, 398, RED)
    rect_outline(576, 378, 626, 398, INK, 2)
    # Label.
    draw_text("FARASAN PORT", x0 + 8, y0 + 8, 2, RED)
    hline(x0 + 8, x0 + 8 + text_width("FARASAN PORT", 2), y0 + 26, INK)


def draw_tanker_inset(x0, y0, x1, y1):
    """Inset: tanker silhouette with angled fire and layered smoke,
    struck off the UAE coast. A separate scene, not the pier."""
    rect_outline(x0, y0, x1, y1, INK, 2)
    # Sea.
    fill_rect(x0 + 2, 470, x1 - 2, y1 - 2, SEA)
    for wy in (492, 512, 530):
        for wx in range(x0 + 20, x1 - 40, 56):
            hline(wx, wx + 30, wy, SEA_DARK)
    # Smoke, layered.
    fill_circle(862, 372, 14, SMOKE)
    fill_circle(886, 346, 18, SMOKE_LIGHT)
    fill_circle(910, 370, 13, SMOKE)
    fill_circle(886, 320, 12, SMOKE)
    # Fire: outer flame, inner flame.
    fill_triangle(856, 465, 886, 392, 916, 465, FLAME)
    fill_circle(886, 428, 15, FLAME)
    fill_triangle(870, 465, 886, 414, 902, 465, RED)
    # Hull with red waterline and slanted bow.
    fill_rect(700, 465, 950, 500, INK)
    fill_triangle(950, 465, 986, 482, 950, 500, INK)
    fill_rect(700, 465, 950, 472, RED)
    # Deckhouse and funnel.
    fill_rect(740, 425, 800, 465, WHITE)
    rect_outline(740, 425, 800, 465, INK, 2)
    for wx in (748, 764, 780):
        fill_rect(wx, 436, wx + 10, 446, INK)
    fill_rect(828, 420, 860, 465, INK)
    fill_rect(828, 420, 860, 430, RED)
    # Mast.
    vline(922, 432, 465, INK)
    vline(923, 432, 465, INK)
    # Labels.
    draw_text("OFF UAE", x0 + 8, y0 + 8, 2, RED)
    hline(x0 + 8, x0 + 8 + text_width("OFF UAE", 2), y0 + 26, INK)
    draw_text("TANKER STRUCK 15 NM EAST OF DIBBA", 830, 528, 1, PAPER, 'c')


# ------------------------------------------------------------- newspaper

def draw_columns(y_top, y_bottom):
    """Two columns, five short bold headlines, one per story."""
    draw_text("WORLD", 28, y_top, 2, RED)
    hline(28, 996, y_top + 20, INK)
    vline(512, y_top + 30, y_bottom, INK)
    items_left = [
        ("DOHA", "DOHA TALKS STALL AS GULF TENSIONS RISE"),
        ("UKRAINE", "MI6: 600,000 RUSSIAN TROOPS KILLED IN UKRAINE"),
        ("HORMUZ", "F-16 DOWN NEAR HORMUZ, PILOT RESCUED"),
    ]
    items_right = [
        ("KYIV", "KYIV STRUCK FIFTH DAY, DAM HIT"),
        ("PAKISTAN", "REKO DIQ MINE SEIZED, HOSTAGES TAKEN"),
    ]
    y = y_top + 34
    for kicker, head in items_left:
        draw_item(28, 498, y, kicker, head)
        y += 92
    y = y_top + 34
    for kicker, head in items_right:
        draw_item(526, 996, y, kicker, head)
        y += 92
    # Footnote box: events of 5 Dec, first reported widely on 6 Dec.
    bx0, by0, bx1, by1 = 526, y_top + 218, 996, y_bottom
    rect_outline(bx0, by0, bx1, by1, INK, 2)
    fill_rect(bx0, by0, bx0 + 8, by1, RED)
    draw_text("REPORTED 6 DECEMBER 2026", bx0 + 24, by0 + 12, 2, RED)
    for i, ln in enumerate(("EVENTS OF 5 DECEMBER,",
                            "FIRST REPORTED WIDELY",
                            "ON 6 DECEMBER 2026.")):
        draw_text(ln, bx0 + 24, by0 + 40 + i * 20, 2, INK)


def draw_item(x0, x1, y, kicker, head):
    fill_rect(x0, y + 2, x0 + 8, y + 10, RED)
    draw_text(kicker, x0 + 14, y, 2, RED)
    lines = wrap(head, 3, x1 - x0)
    for i, ln in enumerate(lines):
        draw_text(ln, x0, y + 22 + i * 22, 3, INK)

# ------------------------------------------------------------- page build

def build():
    fill(PAPER)
    # Outer frame.
    rect_outline(10, 10, 1014, 1014, INK, 3)

    # Masthead (12%).
    draw_text("THE WORLD REGISTER", 512, 30, 8, INK, 'c')
    hline(28, 996, 100, INK)
    fill_rect(28, 100, 996, 103, INK)
    hline(28, 996, 108, INK)
    dw = text_width("SUNDAY, 6 DECEMBER 2026", 3)
    draw_text("SUNDAY, 6 DECEMBER 2026", 512, 118, 3, INK, 'c')
    fill_rect(512 - dw // 2 - 22, 122, 512 - dw // 2 - 10, 134, RED)
    fill_rect(512 + dw // 2 + 10, 122, 512 + dw // 2 + 22, 134, RED)

    # Lead headline + deck (16%).
    draw_text("MISSILE HITS SAUDI PORT PIER", 512, 152, 5, INK, 'c')
    deck = ("HOUTHI STRIKE HITS FARASAN PORT ON SAUDI ARABIA'S RED SEA "
            "COAST; TANKER STRUCK OFF UAE SUFFERS ENGINE-ROOM FIRE.")
    lines = wrap(deck, 2, 940)
    for i, ln in enumerate(lines):
        draw_text(ln, 512, 198 + i * 18, 2, INK, 'c')
    hline(28, 996, 240, INK)

    # Lead illustration (30%).
    draw_pier_scene(28, 252, 640, 548)
    draw_tanker_inset(664, 252, 996, 548)

    # News columns (32%).
    draw_columns(566, 888)

    # Markets ticker (10%).
    fill_rect(28, 902, 996, 984, INK)
    ticker = ("BITCOIN BELOW $41,000   |   NVIDIA DELAYS FILING   |   "
              "S&P -1.47%")
    draw_text(ticker, 512, 936, 2, PAPER, 'c')

    # Footer.
    draw_text("SUNDAY 6 DECEMBER 2026 - WORLD NEWS IN ONE IMAGE",
              512, 994, 1, INK, 'c')


# ------------------------------------------------------------- PNG encoder

def chunk(tag, data):
    out = struct.pack(">I", len(data)) + tag + data
    out += struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
    return out


def encode_png():
    raw = bytearray()
    for y in range(H):
        raw.append(0)  # filter: none
        raw += buf[y * W * 3:(y + 1) * W * 3]
    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", ihdr)
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    return png


def main():
    build()
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as f:
        f.write(encode_png())


if __name__ == "__main__":
    main()
