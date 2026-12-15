#!/usr/bin/env python3
"""Deny Everything: a golden retriever, an exploded sofa cushion, no regrets.

Pure-stdlib editorial cartoon. Draws at 2x with scanline-filled vector shapes,
downsamples for anti-aliasing, and writes a 1024x1024 PNG to /output/entry.png
(or ./entry.png when /output is not writable, for local runs).
"""
import math
import os
import struct
import zlib

S = 2                 # supersample factor
W = H = 1024 * S

INK    = (38, 50, 56)
WALL   = (246, 227, 189)
WALL_D = (238, 210, 160)
FLOOR  = (183, 111, 69)
FLOOR_D = (160, 92, 55)
RUG    = (217, 95, 75)
RUG_D  = (190, 74, 58)
CREAM  = (255, 240, 210)
SOFA   = (23, 115, 110)
SOFA_L = (33, 145, 136)
SOFA_D = (15, 85, 81)
SOFA_X = (10, 63, 60)
GOLD   = (233, 168, 76)
GOLD_L = (244, 192, 106)
GOLD_D = (198, 127, 46)
EAR    = (185, 111, 39)
EAR_D  = (158, 90, 30)
FLUFF  = (255, 255, 255)
FLUFF_S = (216, 232, 236)
FLUFF_O = (120, 150, 155)
RED    = (214, 69, 65)
PINK   = (240, 150, 140)

buf = bytearray(W * H * 3)


def span(y, x0, x1, color):
    if y < 0 or y >= H:
        return
    x0 = max(0, x0); x1 = min(W - 1, x1)
    if x1 < x0:
        return
    i = (y * W + x0) * 3
    buf[i:i + (x1 - x0 + 1) * 3] = bytes(color) * (x1 - x0 + 1)


def fill_poly(pts, color):
    """Scanline polygon fill; pts in 1024-space."""
    p = [(x * S, y * S) for x, y in pts]
    ys = [q[1] for q in p]
    y0 = max(0, int(math.floor(min(ys))))
    y1 = min(H - 1, int(math.ceil(max(ys))))
    n = len(p)
    for y in range(y0, y1 + 1):
        yc = y + 0.5
        xs = []
        for i in range(n):
            x1, yy1 = p[i]
            x2, yy2 = p[(i + 1) % n]
            if (yy1 <= yc < yy2) or (yy2 <= yc < yy1):
                xs.append(x1 + (yc - yy1) * (x2 - x1) / (yy2 - yy1))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            span(y, int(math.ceil(xs[i])), int(math.floor(xs[i + 1])), color)


def ellipse_pts(cx, cy, rx, ry, rot=0.0, n=56):
    ca, sa = math.cos(rot), math.sin(rot)
    out = []
    for i in range(n):
        a = 2 * math.pi * i / n
        ex, ey = rx * math.cos(a), ry * math.sin(a)
        out.append((cx + ex * ca - ey * sa, cy + ex * sa + ey * ca))
    return out


def ellipse(cx, cy, rx, ry, color, outline=None, ow=6, rot=0.0):
    if outline:
        fill_poly(ellipse_pts(cx, cy, rx + ow / 2, ry + ow / 2, rot), outline)
    fill_poly(ellipse_pts(cx, cy, rx, ry, rot), color)


def stroke(pts, width, color, closed=False):
    """Thick polyline: quads per segment + discs at joints."""
    seq = list(pts) + ([pts[0]] if closed else [])
    hw = width / 2
    for (x1, y1), (x2, y2) in zip(seq, seq[1:]):
        dx, dy = x2 - x1, y2 - y1
        ln = math.hypot(dx, dy) or 1
        nx, ny = -dy / ln * hw, dx / ln * hw
        fill_poly([(x1 + nx, y1 + ny), (x2 + nx, y2 + ny),
                   (x2 - nx, y2 - ny), (x1 - nx, y1 - ny)], color)
    for x, y in seq:
        fill_poly(ellipse_pts(x, y, hw, hw, n=20), color)


def poly(pts, color, outline=None, ow=6):
    fill_poly(pts, color)
    if outline:
        stroke(pts, ow, outline, closed=True)


def rrect_pts(x0, y0, x1, y1, r):
    pts = []
    for cx, cy, a0 in ((x1 - r, y0 + r, -90), (x1 - r, y1 - r, 0),
                       (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180)):
        for i in range(9):
            a = math.radians(a0 + i * 11.25)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


def rrect(x0, y0, x1, y1, r, color, outline=None, ow=6):
    poly(rrect_pts(x0, y0, x1, y1, r), color, outline, ow)


def bez(p0, p1, p2, p3, n=28):
    out = []
    for i in range(n + 1):
        t = i / n; u = 1 - t
        out.append((u**3 * p0[0] + 3 * u * u * t * p1[0] + 3 * u * t * t * p2[0] + t**3 * p3[0],
                    u**3 * p0[1] + 3 * u * u * t * p1[1] + 3 * u * t * t * p2[1] + t**3 * p3[1]))
    return out


def arc(cx, cy, rx, ry, a0, a1, n=32):
    return [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
             cy + ry * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


def cloud(cx, cy, scale, puffs, shade=True):
    """A stuffing cloud: union of puffs, one soft outline, pale underside."""
    for dx, dy, r in puffs:
        fill_poly(ellipse_pts(cx + dx * scale, cy + dy * scale,
                              r * scale + 3.5, r * scale * 0.82 + 3.5), FLUFF_O)
    for dx, dy, r in puffs:
        fill_poly(ellipse_pts(cx + dx * scale, cy + dy * scale,
                              r * scale, r * scale * 0.82), FLUFF)
    if shade:
        for dx, dy, r in puffs[::2]:
            fill_poly(ellipse_pts(cx + dx * scale, cy + (dy + r * 0.42) * scale,
                                  r * scale * 0.62, r * scale * 0.34), FLUFF_S)


PUFFS = [(-52, 8, 34), (-24, -14, 42), (8, -20, 46), (40, -8, 38),
         (58, 12, 30), (24, 14, 40), (-14, 16, 42)]
PUFFS_S = [(-30, 6, 24), (-6, -12, 30), (20, -6, 27), (36, 10, 20), (2, 12, 28)]


def fluff_bit(cx, cy, s=1.0):
    cloud(cx, cy, s, PUFFS_S)


# ---------------------------------------------------------------- scene
def draw():
    # wall + floor
    fill_poly([(0, 0), (1024, 0), (1024, 1024), (0, 1024)], WALL)
    for x in range(64, 1024, 128):                      # faint wall stripes
        fill_poly([(x, 0), (x + 34, 0), (x + 34, 762), (x, 762)], WALL_D)
    fill_poly([(0, 762), (1024, 762), (1024, 1024), (0, 1024)], FLOOR)
    stroke([(0, 762), (1024, 762)], 7, INK)
    for y in (822, 886, 952):
        stroke([(0, y), (1024, y)], 4, FLOOR_D)
    for x, y in ((150, 822), (560, 822), (330, 886), (790, 886), (120, 952), (640, 952)):
        stroke([(x, y), (x, y + 60)], 4, FLOOR_D)
    # rug
    ellipse(512, 912, 448, 104, RUG, INK, 6)
    ellipse(512, 912, 402, 84, RUG_D)
    ellipse(512, 912, 356, 66, RUG)
    for x in range(190, 850, 66):
        ellipse(x, 912, 9, 6, CREAM)

    # tilted picture frame, top right, with a paw print and fluff on top
    fr = [(742, 92), (942, 66), (958, 244), (758, 272)]
    poly(fr, (146, 92, 52), INK, 6)
    poly([(766, 116), (920, 94), (932, 222), (780, 246)], (214, 236, 232))
    ellipse(850, 196, 34, 27, SOFA, rot=-0.1)
    for dx, dy in ((-46, -34), (-16, -48), (16, -48), (46, -32)):
        ellipse(850 + dx, 196 + dy, 13, 17, SOFA, rot=dx * 0.006)
    fluff_bit(848, 66, 0.62)

    # stray floating fluff, back layer
    for cx, cy, s in ((118, 300, 0.55), (914, 348, 0.6), (176, 176, 0.42),
                      (652, 120, 0.45), (70, 520, 0.5), (958, 560, 0.52)):
        fluff_bit(cx, cy, s)

    # ---------------- sofa
    ellipse(512, 872, 440, 52, (120, 66, 40))           # floor shadow
    for x in (176, 806):                                # legs
        poly([(x, 812), (x + 42, 812), (x + 36, 878), (x + 6, 878)], (110, 66, 38), INK, 5)
    rrect(128, 332, 896, 700, 64, SOFA, INK, 8)         # backrest
    rrect(168, 366, 472, 628, 44, SOFA_L, SOFA_X, 5)    # back cushions
    rrect(552, 366, 856, 628, 44, SOFA_L, SOFA_X, 5)
    for cx in (320, 704):                               # cushion buttons
        for cy in (452, 548):
            ellipse(cx, cy, 10, 10, SOFA_X)
            stroke(arc(cx, cy, 26, 18, 20, 160), 4, SOFA)
            stroke(arc(cx, cy, 26, 18, 200, 340), 4, SOFA)
    rrect(140, 636, 884, 842, 40, SOFA_D, INK, 8)       # seat base
    rrect(196, 620, 452, 762, 36, SOFA_L, SOFA_X, 6)    # intact side cushions
    rrect(572, 620, 828, 762, 36, SOFA_L, SOFA_X, 6)
    stroke([(222, 736), (426, 736)], 5, SOFA)           # cushion seams
    stroke([(598, 736), (802, 736)], 5, SOFA)
    # burst centre: dark crater + jagged stuffing starburst behind the dog
    ellipse(512, 700, 196, 96, SOFA_X)
    burst = []
    for i in range(28):
        a = 2 * math.pi * i / 28
        r = 1.0 if i % 2 == 0 else 0.72
        burst.append((512 + 292 * r * math.cos(a), 672 + 168 * r * math.sin(a)))
    poly(burst, FLUFF, FLUFF_O, 6)
    # arms (front of seat sides)
    rrect(84, 512, 252, 828, 58, SOFA, INK, 8)
    rrect(772, 512, 940, 828, 58, SOFA, INK, 8)
    ellipse(168, 556, 74, 44, SOFA_L, SOFA_X, 5)
    ellipse(856, 556, 74, 44, SOFA_L, SOFA_X, 5)
    fluff_bit(168, 512, 0.72)                           # fluff landed on arms
    fluff_bit(856, 506, 0.78)

    # explosion halo puffs around where the dog will sit
    cloud(262, 470, 1.05, PUFFS)
    cloud(762, 462, 1.05, PUFFS)
    cloud(300, 618, 0.95, PUFFS)
    cloud(728, 620, 0.95, PUFFS)

    # ---------------- dog: tail first (wagging, right side)
    tail = bez((618, 742), (760, 760), (846, 690), (838, 596))
    stroke(tail, 74, INK)
    stroke(tail, 60, GOLD)
    stroke(bez((640, 726), (758, 736), (826, 678), (824, 606)), 26, GOLD_L)
    for r in (30, 50):                                  # wag arcs beside the tail tip
        stroke(arc(884, 556, r, r * 1.05, -78, -18), 6, INK)

    # haunches + body, sitting squarely in the crater
    ellipse(376, 726, 104, 92, GOLD, INK, 7, rot=0.35)
    ellipse(648, 726, 104, 92, GOLD, INK, 7, rot=-0.35)
    body = (bez((512, 452), (392, 470), (362, 620), (386, 776), 20) +
            bez((386, 776), (430, 826), (594, 826), (638, 776), 14)[1:] +
            bez((638, 776), (662, 620), (632, 470), (512, 452), 20)[1:])
    poly(body, GOLD, INK, 8)
    chest = (bez((512, 520), (438, 548), (428, 680), (462, 788), 18) +
             bez((462, 788), (492, 812), (532, 812), (562, 788), 10)[1:] +
             bez((562, 788), (596, 680), (586, 548), (512, 520), 18)[1:])
    fill_poly(chest, CREAM)
    # front legs planted neatly together, very proper; tops merge into the body
    for cx in (450, 574):
        left = bez((cx - 27, 668), (cx - 33, 742), (cx - 27, 796), (cx - 23, 830), 14)
        right = bez((cx + 27, 668), (cx + 33, 742), (cx + 27, 796), (cx + 23, 830), 14)
        fill_poly(left + right[::-1] + [(cx, 634)], GOLD)   # pointed top, no hard edge
        stroke(left, 7, INK)
        stroke(right, 7, INK)
        stroke(bez((cx - 13, 664), (cx - 15, 740), (cx - 11, 792), (cx - 9, 820)), 9, GOLD_L)

    # ears: long, floppy, darker
    for sgn in (-1, 1):
        ear = (bez((512 + sgn * 108, 268), (512 + sgn * 196, 300),
                   (512 + sgn * 206, 452), (512 + sgn * 162, 548), 20) +
               bez((512 + sgn * 162, 548), (512 + sgn * 118, 560),
                   (512 + sgn * 104, 430), (512 + sgn * 108, 268), 16)[1:])
        poly(ear, EAR, INK, 8)
        inner = bez((512 + sgn * 140, 330), (512 + sgn * 176, 410),
                    (512 + sgn * 172, 492), (512 + sgn * 146, 530), 16)
        stroke(inner, 16, EAR_D)

    # head, held high
    ellipse(512, 372, 156, 142, GOLD_L, INK, 8)
    ellipse(512, 300, 118, 74, GOLD_L)                  # forehead dome
    stroke([(486, 238), (500, 206), (516, 234), (534, 204), (544, 238)], 9, GOLD_D)  # tuft
    # muzzle
    ellipse(512, 448, 92, 64, CREAM, INK, 6)
    ellipse(512, 420, 40, 29, INK)                      # nose
    ellipse(498, 410, 13, 8, (255, 255, 255))           # nose shine
    stroke([(512, 448), (512, 472)], 6, INK)
    # the denial: a flat, smug little smirk, off to one side
    stroke(bez((512, 472), (492, 488), (462, 490), (448, 478)), 7, INK)
    stroke(bez((512, 472), (536, 492), (574, 490), (586, 470)), 7, INK)
    ellipse(414, 452, 26, 15, PINK)                     # blush
    ellipse(610, 452, 26, 15, PINK)
    # eyes: wide, innocent, looking pointedly elsewhere (to the left)
    for cx in (446, 578):
        ellipse(cx, 362, 30, 34, (255, 255, 255), INK, 6)
        ellipse(cx - 13, 356, 15, 19, INK)
        ellipse(cx - 18, 348, 5, 7, (255, 255, 255))
    # raised brows, one higher than the other: who, me?
    stroke(arc(446, 314, 40, 24, 195, 340), 9, GOLD_D)
    stroke(arc(578, 328, 40, 20, 200, 345), 9, GOLD_D)
    fluff_bit(606, 490, 0.44)                           # evidence, still in his mouth
    # a piece of evidence worn as a hat
    fluff_bit(596, 238, 0.66)
    fluff_bit(408, 508, 0.4)                            # and on one ear

    # collar + tag
    stroke(arc(512, 496, 104, 62, 18, 162), 26, RED)
    stroke(arc(512, 496, 104, 62, 18, 162), 26, RED)
    ellipse(512, 562, 21, 21, (244, 197, 66), INK, 5)
    ellipse(512, 562, 7, 7, (214, 160, 40))

    # ---------------- foreground fluff: the drift he is enthroned on
    cloud(512, 812, 1.5, PUFFS)
    cloud(300, 796, 1.1, PUFFS)
    cloud(724, 796, 1.1, PUFFS)
    # paws, placed precisely on top of the evidence
    for cx in (450, 574):
        ellipse(cx, 840, 48, 28, GOLD_L, INK, 7)
        for dx in (-16, 16):
            stroke(bez((cx + dx, 820), (cx + dx - 3, 834), (cx + dx - 3, 846),
                       (cx + dx, 856)), 5, GOLD_D)
    # floor drifts + last floating bits
    cloud(150, 930, 1.05, PUFFS)
    cloud(880, 936, 1.0, PUFFS)
    cloud(512, 962, 0.9, PUFFS)
    for cx, cy, s in ((238, 884, 0.5), (792, 880, 0.5), (96, 700, 0.45),
                      (930, 712, 0.45), (340, 238, 0.4), (700, 300, 0.38)):
        fluff_bit(cx, cy, s)

    speech()


# ---------------------------------------------------------------- lettering
def oval(cx, cy, rx, ry, a0=0, a1=360):
    return arc(cx, cy, rx, ry, a0, a1, 36)


GLYPHS = {
    'W': [[(0, 0), (0.24, 1), (0.5, 0.34), (0.76, 1), (1, 0)]],
    'h': [[(0.12, 0), (0.12, 1)],
          [(0.12, 0.62), (0.2, 0.46), (0.52, 0.42), (0.8, 0.5), (0.88, 0.66), (0.88, 1)]],
    'a': [[(0.86, 0.44), (0.86, 1)],
          [(0.84, 0.56), (0.62, 0.42), (0.3, 0.44), (0.12, 0.64), (0.16, 0.88),
           (0.42, 1.0), (0.7, 0.96), (0.86, 0.8)]],
    't': [[(0.5, 0.08), (0.46, 0.8), (0.56, 0.97), (0.78, 0.96)],
          [(0.14, 0.42), (0.86, 0.42)]],
    'c': [[(0.88, 0.56), (0.66, 0.42), (0.34, 0.44), (0.14, 0.66), (0.2, 0.9),
           (0.48, 1.0), (0.8, 0.94), (0.9, 0.84)]],
    'u': [[(0.14, 0.44), (0.14, 0.82), (0.34, 0.99), (0.64, 0.97), (0.86, 0.8), (0.86, 0.44)],
          [(0.86, 0.72), (0.86, 1)]],
    's': [[(0.86, 0.54), (0.62, 0.42), (0.3, 0.46), (0.18, 0.62), (0.36, 0.76),
           (0.72, 0.82), (0.84, 0.92), (0.62, 1.02), (0.26, 0.98), (0.12, 0.88)]],
    'i': [[(0.5, 0.46), (0.5, 1)]],
    'o': [[(0.5, 0.42), (0.82, 0.48), (0.9, 0.72), (0.74, 0.96), (0.4, 1.0),
           (0.14, 0.88), (0.12, 0.62), (0.28, 0.46), (0.5, 0.42)]],
    'n': [[(0.12, 0.44), (0.12, 1)],
          [(0.12, 0.62), (0.24, 0.46), (0.56, 0.42), (0.82, 0.52), (0.88, 0.68), (0.88, 1)]],
    '?': [[(0.22, 0.2), (0.4, 0.04), (0.68, 0.06), (0.84, 0.24), (0.72, 0.44),
           (0.5, 0.56), (0.5, 0.72)]],
}
DOTS = {'i': (0.5, 0.24), '?': (0.5, 0.94)}


def text(s, cx, cy, size, color=INK, width=9):
    adv = size * 0.72
    x = cx - adv * len(s) / 2
    for ch in s:
        if ch != ' ':
            for line in GLYPHS[ch]:
                stroke([(x + px * size * 0.62, cy - size / 2 + py * size) for px, py in line],
                       width, color)
            if ch in DOTS:
                px, py = DOTS[ch]
                ellipse(x + px * size * 0.62, cy - size / 2 + py * size,
                        width * 0.62, width * 0.62, color)
        x += adv


def speech():
    # bubble, top left, tail down to the dog's head
    poly([(352, 196), (428, 268), (300, 214)], (255, 255, 255), INK, 6)
    rrect(56, 58, 468, 216, 52, (255, 255, 255), INK, 7)
    fill_poly([(330, 196), (420, 196), (428, 268), (352, 196)], (255, 255, 255))
    stroke([(352, 196), (428, 268)], 6, INK)
    stroke([(300, 214), (428, 268)], 6, INK)
    text("What", 262, 108, 58)
    text("cushion?", 262, 170, 58)


# ---------------------------------------------------------------- output
def write_png(path):
    # downsample 2x2 -> 1024x1024
    raw = bytearray()
    for y in range(1024):
        raw.append(0)
        r0 = (2 * y) * W * 3
        r1 = (2 * y + 1) * W * 3
        for x in range(1024):
            i0 = r0 + 6 * x
            i1 = r1 + 6 * x
            raw.append((buf[i0] + buf[i0 + 3] + buf[i1] + buf[i1 + 3]) >> 2)
            raw.append((buf[i0 + 1] + buf[i0 + 4] + buf[i1 + 1] + buf[i1 + 4]) >> 2)
            raw.append((buf[i0 + 2] + buf[i0 + 5] + buf[i1 + 2] + buf[i1 + 5]) >> 2)

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", 1024, 1024, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


def main():
    draw()
    out = "/output/entry.png"
    try:
        os.makedirs("/output", exist_ok=True)
        size = write_png(out)
    except OSError:
        out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
        size = write_png(out)
    print(f"wrote {out}: 1024x1024 PNG, {size} bytes")


if __name__ == "__main__":
    main()
