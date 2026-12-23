#!/usr/bin/env python3
"""Caught Red-Pawed: a guilty dog beside the ruined Christmas dinner.

Pure-stdlib procedural illustration. Renders at 2x and box-downsamples
for anti-aliasing, then writes a 1024x1024 PNG with a hand-rolled encoder.
"""
import math
import os
import random
import struct
import zlib

W = H = 1024
SS = 2                      # supersample factor
SW, SH = W * SS, H * SS
buf = bytearray(SW * SH * 3)
rng = random.Random(20261225)


def C(hexstr):
    return bytes((int(hexstr[0:2], 16), int(hexstr[2:4], 16), int(hexstr[4:6], 16)))


# palette
WALL_TOP, WALL_BOT = C("f7e3c2"), C("eecfa3")
FLOOR, FLOOR_D = C("9c6642"), C("7d4f30")
GREEN, GREEN_D, GREEN_L = C("1e6b3a"), C("144d29"), C("2e8b4f")
RED, RED_D = C("c0272d"), C("8f1d22")
GOLD, CREAM, WHITE = C("f2b632"), C("fff3d6"), C("ffffff")
BROWN, GRAVY, CRAN = C("6b3f22"), C("7a4a21"), C("a41623")
DOG, DOG_D, DOG_L = C("d99a4e"), C("b5772f"), C("f3cf9a")
INK = C("2b1d12")
GRAY, GRAY_L = C("8d99ae"), C("d9dee6")


def hline(y, x0, x1, col):
    y = int(y)
    if y < 0 or y >= SH:
        return
    x0 = max(0, int(x0)); x1 = min(SW - 1, int(x1))
    if x1 < x0:
        return
    i = (y * SW + x0) * 3
    buf[i:i + (x1 - x0 + 1) * 3] = col * (x1 - x0 + 1)


def rect(x, y, w, h, col):
    for yy in range(int(y * SS), int((y + h) * SS)):
        hline(yy, x * SS, (x + w) * SS - 1, col)


def ellipse(cx, cy, rx, ry, col):
    cx, cy, rx, ry = cx * SS, cy * SS, rx * SS, ry * SS
    for yy in range(int(cy - ry), int(cy + ry) + 1):
        t = (yy - cy) / ry
        if abs(t) > 1:
            continue
        dx = rx * math.sqrt(1 - t * t)
        hline(yy, cx - dx, cx + dx, col)


def rellipse(cx, cy, rx, ry, deg, col):
    """Rotated ellipse, solved row by row."""
    cx, cy, rx, ry = cx * SS, cy * SS, rx * SS, ry * SS
    a = math.radians(deg)
    ca, sa = math.cos(a), math.sin(a)
    ext = math.sqrt((rx * ca) ** 2 + (ry * sa) ** 2)
    exty = math.sqrt((rx * sa) ** 2 + (ry * ca) ** 2)
    for yy in range(int(cy - exty), int(cy + exty) + 1):
        dy = yy - cy
        # ((dx*ca+dy*sa)/rx)^2 + ((-dx*sa+dy*ca)/ry)^2 = 1  -> quadratic in dx
        A = (ca / rx) ** 2 + (sa / ry) ** 2
        B = 2 * dy * ca * sa * (1 / rx ** 2 - 1 / ry ** 2)
        Cc = (dy * sa / rx) ** 2 + (dy * ca / ry) ** 2 - 1
        disc = B * B - 4 * A * Cc
        if disc < 0:
            continue
        sq = math.sqrt(disc)
        hline(yy, cx + (-B - sq) / (2 * A), cx + (-B + sq) / (2 * A), col)


def poly(points, col):
    pts = [(x * SS, y * SS) for x, y in points]
    ys = [p[1] for p in pts]
    for yy in range(int(min(ys)), int(max(ys)) + 1):
        xs = []
        for i in range(len(pts)):
            x1, y1 = pts[i]
            x2, y2 = pts[(i + 1) % len(pts)]
            if (y1 <= yy < y2) or (y2 <= yy < y1):
                xs.append(x1 + (yy - y1) * (x2 - x1) / (y2 - y1))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            hline(yy, xs[i], xs[i + 1], col)


def line(x1, y1, x2, y2, width, col):
    dx, dy = x2 - x1, y2 - y1
    ln = math.hypot(dx, dy) or 1
    nx, ny = -dy / ln * width / 2, dx / ln * width / 2
    poly([(x1 + nx, y1 + ny), (x2 + nx, y2 + ny),
          (x2 - nx, y2 - ny), (x1 - nx, y1 - ny)], col)
    ellipse(x1, y1, width / 2, width / 2, col)
    ellipse(x2, y2, width / 2, width / 2, col)


def star(cx, cy, r, col, rot=-90):
    pts = []
    for i in range(10):
        rr = r if i % 2 == 0 else r * 0.45
        a = math.radians(rot + i * 36)
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    poly(pts, col)


def splatter(cx, cy, spread, col, n=26, rmax=7):
    for _ in range(n):
        a = rng.uniform(0, 6.283)
        d = rng.uniform(0, spread)
        r = rng.uniform(1.5, rmax) * (1 - d / (spread * 1.6))
        ellipse(cx + d * math.cos(a), cy + d * math.sin(a) * 0.45, r, r * 0.7, col)


# ---------------------------------------------------------------- scene
def background():
    for yy in range(SH):
        t = yy / SH
        if yy < 660 * SS:  # wall gradient
            f = yy / (660 * SS)
            col = bytes(int(WALL_TOP[i] + (WALL_BOT[i] - WALL_TOP[i]) * f) for i in range(3))
        else:              # floor
            col = FLOOR
        hline(yy, 0, SW - 1, col)
    rect(0, 640, 1024, 22, C("d9b382"))            # skirting board
    for i in range(9):                              # floor planks
        y = 690 + i * 42
        line(0, y, 1024, y, 3, FLOOR_D)
    for x in range(-200, 1200, 170):                # perspective seams
        line(x, 662, x - 90, 1024, 3, FLOOR_D)
    # crooked picture frame + wreath on the empty wall (knocked askew)
    poly([(716, 150), (884, 196), (852, 340), (684, 294)], BROWN)
    poly([(730, 168), (868, 206), (842, 322), (704, 284)], C("bfe3ea"))
    poly([(730, 268), (790, 200), (842, 322), (704, 284)], GREEN_L)  # wonky painted hills
    ellipse(806, 216, 20, 20, GOLD)
    for i in range(18):
        a = i / 18 * 6.283
        ellipse(946 + 52 * math.cos(a), 150 + 52 * math.sin(a), 17, 17, GREEN)
    for i in range(8):
        a = i / 8 * 6.283 + 0.4
        ellipse(946 + 52 * math.cos(a), 150 + 52 * math.sin(a), 7, 7, RED)
    poly([(946, 206), (922, 240), (946, 232), (970, 240)], RED)      # bow
    # rug under the crime scene
    ellipse(540, 880, 430, 118, RED_D)
    ellipse(540, 880, 398, 102, RED)
    ellipse(540, 880, 350, 84, C("d64545"))
    # garland of lights across the top
    cols = [RED, GOLD, GREEN_L, C("3a86ff"), C("ff70a6")]
    for i in range(25):
        x = 20 + i * 41
        y = 38 + 46 * math.sin(i / 24 * math.pi) ** 1.5 + (18 if i % 2 else 0)
        if i:
            px = 20 + (i - 1) * 41
            py = 38 + 46 * math.sin((i - 1) / 24 * math.pi) ** 1.5 + (18 if (i - 1) % 2 else 0)
            line(px, py - 8, x, y - 8, 3, GREEN_D)
        ellipse(x, y, 9, 12, cols[i % len(cols)])
        ellipse(x - 3, y - 4, 3, 4, WHITE)


def tree():
    cx = 148
    rect(cx - 16, 612, 32, 54, BROWN)
    for i, (w, y) in enumerate([(215, 640), (180, 520), (140, 405), (98, 300)]):
        poly([(cx - w, y), (cx + w, y), (cx, y - 190)], GREEN if i % 2 else GREEN_D)
    star(cx, 128, 34, GOLD)
    cols = [RED, GOLD, C("3a86ff"), C("ff70a6"), WHITE]
    for i in range(46):
        y = rng.uniform(190, 610)
        half = 30 + (y - 150) * 0.36
        x = cx + rng.uniform(-half, half)
        ellipse(x, y, 10, 10, cols[i % len(cols)])
        ellipse(x - 3, y - 3, 3, 3, WHITE)
    for i in range(7):  # tinsel swags
        y = 250 + i * 56
        half = 40 + (y - 150) * 0.34
        for t in range(21):
            f = t / 20
            ellipse(cx - half + 2 * half * f, y + 20 * math.sin(f * math.pi), 4, 4, GOLD)
    # presents
    for x, y, w, col in [(38, 648, 74, RED), (118, 662, 62, C("3a86ff")), (196, 650, 56, GREEN_L)]:
        rect(x, y, w, 52, col)
        rect(x + w / 2 - 6, y, 12, 52, GOLD)
        rect(x, y + 20, w, 10, GOLD)


def wreckage():
    # ---- tipped dining table (right side, top slanting down toward dog)
    poly([(612, 470), (1006, 560), (1006, 596), (612, 512)], C("8a5a33"))   # tabletop edge
    poly([(612, 470), (1006, 560), (1006, 566), (612, 478)], C("a9743f"))
    # tablecloth sliding off
    poly([(640, 462), (920, 528), (880, 640), (800, 596), (742, 668), (700, 580), (646, 610)], WHITE)
    poly([(640, 462), (920, 528), (906, 566), (652, 502)], CREAM)
    for x1, y1, x2, y2 in [(700, 500, 706, 584), (776, 520, 756, 630), (848, 540, 830, 612)]:
        line(x1, y1, x2, y2, 7, GRAY_L)              # cloth folds
    splatter(790, 560, 46, GRAVY, 16, 7)             # gravy soaked into cloth
    splatter(700, 520, 30, CRAN, 10, 5)
    line(660, 512, 640, 690, 20, C("6e4525"))       # legs
    line(968, 592, 992, 742, 20, C("6e4525"))
    line(700, 524, 706, 640, 14, C("6e4525"))
    # plates still sliding on the cloth
    for x, y in [(716, 508), (842, 540)]:
        rellipse(x, y, 44, 15, 13, WHITE)
        rellipse(x, y, 30, 9, 13, GRAY_L)
    # fallen candlestick + puddle of wax
    line(930, 700, 1000, 668, 10, GOLD)
    ellipse(1010, 664, 16, 12, CREAM)
    ellipse(990, 716, 44, 12, CREAM)
    # toppled chair on its side (far right)
    line(880, 800, 990, 760, 16, C("6e4525"))
    line(892, 838, 1002, 798, 16, C("6e4525"))
    line(880, 800, 892, 838, 14, C("6e4525"))
    line(990, 760, 1002, 798, 14, C("6e4525"))
    line(880, 800, 820, 856, 14, C("6e4525"))
    line(892, 838, 838, 896, 14, C("6e4525"))
    rect(906, 762, 70, 14, RED)                     # chair cushion askew

    # ---- overturned roast turkey on the floor
    ellipse(742, 792, 150, 42, GRAVY)               # gravy lake
    ellipse(742, 788, 128, 34, C("8f5a26"))
    rellipse(738, 742, 104, 66, -14, C("b06a2c"))   # body, upside down
    rellipse(720, 722, 76, 44, -14, C("c97e38"))
    rellipse(700, 706, 40, 20, -20, C("e09a4e"))    # crispy highlight
    for dx, dy, ang in [(-58, -52, -38), (66, -44, 30)]:   # drumsticks in the air
        rellipse(738 + dx, 742 + dy, 42, 26, ang, C("c97e38"))
        ex = 738 + dx + 44 * math.cos(math.radians(ang)) * (1 if dx > 0 else -1)
        ey = 742 + dy - 34
        line(738 + dx, 742 + dy, ex, ey, 13, CREAM)  # bone
        ellipse(ex, ey, 13, 13, WHITE)
        ellipse(ex + 12, ey + 6, 11, 11, WHITE)
    splatter(640, 806, 90, GRAVY, 30, 8)
    splatter(880, 828, 80, CRAN, 30, 7)             # cranberry splatter
    ellipse(884, 822, 52, 16, CRAN)
    ellipse(884, 818, 36, 10, C("c1273a"))

    # scattered plates, peas, sprouts, broken crackers
    for x, y, r in [(560, 838, 52), (952, 884, 46), (636, 908, 40)]:
        ellipse(x, y, r, r * 0.34, WHITE)
        ellipse(x, y, r * 0.68, r * 0.22, GRAY_L)
    ellipse(560, 834, 20, 8, CRAN)
    for _ in range(70):                              # peas everywhere
        x = rng.uniform(430, 990); y = rng.uniform(760, 950)
        ellipse(x, y, 7, 7, GREEN_L)
        ellipse(x - 2, y - 2, 2, 2, C("7ed491"))
    for x, y in [(500, 790), (910, 770), (600, 760)]:  # sprouts
        ellipse(x, y, 15, 15, GREEN)
        ellipse(x, y, 9, 9, GREEN_L)
    for x, y, a in [(520, 700, 24), (880, 700, -30)]:  # snapped crackers
        rellipse(x, y, 34, 13, a, RED)
        rellipse(x + 40, y + 16, 30, 12, a + 40, GOLD)
        star(x + 18, y + 26, 10, GOLD)
    # gravy pawprint trail: table -> dog
    for i in range(6):
        x = 648 - i * 34
        y = 812 + (26 if i % 2 else -6) + i * 6
        ellipse(x, y, 13, 10, GRAVY)
        for t in (-12, 0, 12):
            ellipse(x + t, y - 13, 5, 6, GRAVY)


def dog():
    cx = 392
    # tail tucked, tip thumping guiltily, tinsel caught on it
    rellipse(cx - 168, 838, 96, 30, 24, DOG_D)
    rellipse(cx - 216, 806, 44, 22, 24, DOG_L)
    for i in range(6):
        ellipse(cx - 230 + i * 22, 800 + i * 9, 6, 6, GOLD)
    # haunches + body
    ellipse(cx - 118, 806, 92, 96, DOG)
    ellipse(cx + 118, 806, 92, 96, DOG)
    rellipse(cx, 700, 150, 178, 0, DOG)
    ellipse(cx, 740, 96, 128, DOG_L)                # belly
    # hind paws splayed, gravy on them
    for s in (-1, 1):
        rellipse(cx + s * 150, 892, 62, 30, s * -14, DOG_L)
        for t in (-30, 0, 30):
            ellipse(cx + s * 150 + t, 878, 10, 12, DOG_D)
        ellipse(cx + s * 150, 896, 26, 12, GRAVY)
    # left front leg planted; right paw raised in a shrug
    rellipse(cx - 104, 790, 40, 104, 8, DOG)
    ellipse(cx - 116, 892, 46, 26, DOG_L)
    ellipse(cx - 116, 898, 30, 14, GRAVY)
    # (raised shrug paw is drawn last, in front of everything)
    # drumstick "hidden" behind his back, bone poking out
    rellipse(cx - 176, 668, 52, 34, 32, C("c97e38"))
    line(cx - 206, 640, cx - 238, 600, 14, CREAM)
    ellipse(cx - 240, 596, 14, 14, WHITE)
    ellipse(cx - 226, 588, 12, 12, WHITE)

    # ---- head: big, ears flattened sideways in shame
    rellipse(cx - 158, 402, 58, 118, 34, DOG_D)      # ears pinned flat
    rellipse(cx + 158, 402, 58, 118, -34, DOG_D)
    rellipse(cx - 150, 420, 34, 84, 34, C("8f5a26"))
    rellipse(cx + 150, 420, 34, 84, -34, C("8f5a26"))
    ellipse(cx, 420, 168, 152, DOG)
    ellipse(cx, 356, 150, 96, DOG)                  # forehead dome
    # Santa hat: tall cone flopping to the side, pom-pom at the tip
    poly([(cx - 118, 312), (cx + 98, 298), (cx + 196, 178), (cx + 214, 196),
          (cx + 96, 248), (cx - 30, 276)], RED)
    poly([(cx - 118, 312), (cx - 30, 276), (cx + 40, 300), (cx - 40, 318)], RED_D)
    ellipse(cx + 208, 192, 31, 31, WHITE)            # pom-pom
    ellipse(cx + 197, 181, 12, 12, CREAM)
    rellipse(cx - 10, 306, 126, 24, -5, WHITE)       # fluffy brim
    rellipse(cx - 10, 314, 126, 16, -5, CREAM)
    # muzzle
    ellipse(cx, 502, 104, 74, DOG_L)
    ellipse(cx, 470, 58, 40, DOG_L)
    # gravy + cranberry all over the muzzle (the evidence)
    splatter(cx - 52, 520, 52, GRAVY, 22, 9)
    splatter(cx + 58, 512, 44, CRAN, 16, 7)
    rellipse(cx - 30, 548, 44, 16, 8, GRAVY)        # gravy beard drip
    ellipse(cx - 58, 566, 9, 16, GRAVY)
    ellipse(cx + 6, 560, 8, 13, GRAVY)
    # nose with a cranberry blob on it
    ellipse(cx, 462, 42, 30, INK)
    ellipse(cx - 14, 452, 13, 8, C("5a4636"))
    ellipse(cx + 26, 444, 13, 11, CRAN)
    # wavy guilty mouth + one tooth
    pts = [(cx - 62 + i * 12, 526 + (6 if i % 2 else -3)) for i in range(11)]
    for i in range(len(pts) - 1):
        line(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], 7, INK)
    poly([(cx + 34, 530), (cx + 52, 530), (cx + 43, 556)], WHITE)
    # wide side-eye: pupils slammed to the far left, away from the mess
    for s in (-1, 1):
        ex = cx + s * 74
        ellipse(ex, 398, 46, 52, WHITE)
        ellipse(ex - 26, 390, 17, 20, INK)          # pupil looking away
        ellipse(ex - 32, 382, 6, 7, WHITE)
        # raised guilty brows, slanted up in the middle
        line(ex - 42, 344 - (12 if s < 0 else 0), ex + 38, 332 + (0 if s < 0 else 10), 12, BROWN)
    # sweat drop of pure panic
    ellipse(cx + 168, 330, 13, 20, C("7ec8e3"))
    poly([(cx + 156, 322), (cx + 180, 322), (cx + 168, 292)], C("7ec8e3"))
    # tinsel draped round his neck like a scarf of shame
    for i in range(15):
        f = i / 14
        x = cx - 120 + 240 * f
        y = 578 + 44 * math.sin(f * math.pi)
        ellipse(x, y, 9, 9, GOLD if i % 2 else RED)
    ellipse(cx + 96, 640, 12, 12, GOLD)             # bauble caught in tinsel
    ellipse(cx + 92, 636, 4, 4, WHITE)
    # raised shrug paw, front and centre: "who, me?"
    line(cx + 104, 648, cx + 208, 548, 88, DOG_D)    # outline/shadow pass
    line(cx + 104, 648, cx + 208, 548, 76, DOG)
    ellipse(cx + 216, 534, 54, 48, DOG_D)
    ellipse(cx + 216, 530, 50, 44, DOG_L)            # paw, pads facing viewer
    ellipse(cx + 216, 544, 21, 17, C("c96f6f"))
    for t in (-34, -12, 12, 34):
        ellipse(cx + 216 + t, 504, 11, 14, C("c96f6f"))
    splatter(cx + 216, 536, 36, GRAVY, 12, 5)        # gravy on the "innocent" paw


FONT = {
    "I": ["01110", "00100", "00100", "00100", "00100", "00100", "01110"],
    "T": ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
    "W": ["10001", "10001", "10001", "10101", "10101", "11011", "10001"],
    "A": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    "S": ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
    "N": ["10001", "11001", "10101", "10011", "10001", "10001", "10001"],
    "'": ["00100", "00100", "01000", "00000", "00000", "00000", "00000"],
    "M": ["10001", "11011", "10101", "10101", "10001", "10001", "10001"],
    "E": ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    ".": ["00000", "00000", "00000", "00000", "00000", "01100", "01100"],
    " ": ["00000"] * 7,
}


def caption():
    text = "IT WASN'T ME."
    rect(212, 936, 600, 66, RED_D)
    rect(212, 936, 600, 8, GOLD)
    rect(212, 994, 600, 8, GOLD)
    scale = 6
    tw = len(text) * 6 * scale - scale
    x = 512 - tw / 2
    for ch in text:
        glyph = FONT[ch]
        for r, row in enumerate(glyph):
            for c, bit in enumerate(row):
                if bit == "1":
                    rect(x + c * scale, 946 + r * scale, scale, scale, CREAM)
        x += 6 * scale


def downsample():
    out = bytearray(W * H * 3)
    for y in range(H):
        r0 = (2 * y) * SW * 3
        r1 = (2 * y + 1) * SW * 3
        o = y * W * 3
        for x in range(W):
            i0 = r0 + 6 * x
            i1 = r1 + 6 * x
            out[o] = (buf[i0] + buf[i0 + 3] + buf[i1] + buf[i1 + 3]) >> 2
            out[o + 1] = (buf[i0 + 1] + buf[i0 + 4] + buf[i1 + 1] + buf[i1 + 4]) >> 2
            out[o + 2] = (buf[i0 + 2] + buf[i0 + 5] + buf[i1 + 2] + buf[i1 + 5]) >> 2
            o += 3
    return out


def write_png(path, pixels):
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)
        raw += pixels[y * stride:(y + 1) * stride]

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)


def main():
    background()
    tree()
    wreckage()
    dog()
    caption()
    out = os.environ.get("OUTPUT_PATH", "/output/entry.png")
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    write_png(out, downsample())


if __name__ == "__main__":
    main()
