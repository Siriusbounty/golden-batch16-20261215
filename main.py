#!/usr/bin/env python3
"""Deny Everything: a golden retriever enthroned on an exploded cushion.

Stdlib-only procedural editorial cartoon. Draws at 2x supersampling into a
pixel buffer, box-downsamples to 1024x1024, and writes a PNG by hand
(zlib + struct). No third-party imports.
"""
import math
import os
import random
import struct
import zlib

S = 1024          # output size
SS = 2            # supersampling factor
W = S * SS
buf = bytearray(W * W * 3)


def C(hexs):
    return (int(hexs[0:2], 16), int(hexs[2:4], 16), int(hexs[4:6], 16))


INK = C("3a2415")       # warm dark outline
WALL = C("f7e3c3")
WALL2 = C("f2d5ab")
FLOOR = C("b5794a")
FLOOR2 = C("a0683d")
TEAL = C("1e7a7e")
TEAL_D = C("14555c")
TEAL_L = C("2b969b")
FABRIC_IN = C("0f3f45")
GOLD = C("eda63f")
GOLD_L = C("f8c25e")
GOLD_D = C("c97e26")
EAR = C("b96a1e")
CREAM = C("ffedc4")
WHITE = C("ffffff")
FLUFF_SH = C("dbe7ec")
FLUFF_OL = C("a9bfc9")
PINK = C("e58a8a")
NOSE = C("33241c")


def _span(y, x0, x1, col):
    if y < 0 or y >= W:
        return
    x0 = max(0, x0)
    x1 = min(W - 1, x1)
    if x1 < x0:
        return
    i = (y * W + x0) * 3
    row = bytes(col) * (x1 - x0 + 1)
    buf[i:i + len(row)] = row


def rect(x0, y0, x1, y1, col):
    for y in range(int(y0 * SS), int(y1 * SS) + 1):
        _span(y, int(x0 * SS), int(x1 * SS), col)


def ellipse(cx, cy, rx, ry, col, rot=0.0):
    """Filled ellipse, optionally rotated (degrees). Row-span fill."""
    if rot == 0.0:
        for yy in range(int((cy - ry) * SS), int((cy + ry) * SS) + 1):
            dy = (yy / SS - cy) / ry
            if abs(dy) > 1:
                continue
            dx = rx * math.sqrt(1 - dy * dy)
            _span(yy, int((cx - dx) * SS), int((cx + dx) * SS), col)
        return
    a = math.radians(rot)
    ca, sa = math.cos(a), math.sin(a)
    R = max(rx, ry)
    for yy in range(int((cy - R) * SS), int((cy + R) * SS) + 1):
        py = yy / SS - cy
        # solve quadratic for x extent of rotated ellipse on this row
        # ((x ca + py sa)/rx)^2 + ((-x sa + py ca)/ry)^2 = 1
        A = (ca / rx) ** 2 + (sa / ry) ** 2
        B = 2 * py * (ca * sa / rx ** 2 - sa * ca / ry ** 2)
        Cc = (py * sa / rx) ** 2 + (py * ca / ry) ** 2 - 1
        disc = B * B - 4 * A * Cc
        if disc < 0:
            continue
        sq = math.sqrt(disc)
        x0 = cx + (-B - sq) / (2 * A)
        x1 = cx + (-B + sq) / (2 * A)
        _span(yy, int(x0 * SS), int(x1 * SS), col)


def ell_o(cx, cy, rx, ry, col, ow=6, rot=0.0):
    ellipse(cx, cy, rx + ow, ry + ow, INK, rot)
    ellipse(cx, cy, rx, ry, col, rot)


def circle(cx, cy, r, col):
    ellipse(cx, cy, r, r, col)


def polygon(pts, col):
    ys = [p[1] for p in pts]
    for yy in range(int(min(ys) * SS), int(max(ys) * SS) + 1):
        y = yy / SS
        xs = []
        n = len(pts)
        for i in range(n):
            x0, y0 = pts[i]
            x1, y1 = pts[(i + 1) % n]
            if (y0 <= y < y1) or (y1 <= y < y0):
                xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            _span(yy, int(xs[i] * SS), int(xs[i + 1] * SS), col)


def capsule(x0, y0, x1, y1, r, col):
    """Thick line segment with round caps."""
    dx, dy = x1 - x0, y1 - y0
    L = math.hypot(dx, dy) or 1
    nx, ny = -dy / L * r, dx / L * r
    polygon([(x0 + nx, y0 + ny), (x1 + nx, y1 + ny),
             (x1 - nx, y1 - ny), (x0 - nx, y0 - ny)], col)
    circle(x0, y0, r, col)
    circle(x1, y1, r, col)


def capsule_o(x0, y0, x1, y1, r, col, ow=6):
    capsule(x0, y0, x1, y1, r + ow, INK)
    capsule(x0, y0, x1, y1, r, col)


def polyline(pts, r, col):
    for i in range(len(pts) - 1):
        capsule(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], r, col)


def arc(cx, cy, rx, ry, a0, a1, r, col):
    pts = []
    steps = max(8, int(abs(a1 - a0) / 6))
    for i in range(steps + 1):
        a = math.radians(a0 + (a1 - a0) * i / steps)
        pts.append((cx + rx * math.cos(a), cy + ry * math.sin(a)))
    polyline(pts, r, col)


def rrect(x0, y0, x1, y1, rad, col):
    rect(x0 + rad, y0, x1 - rad, y1, col)
    rect(x0, y0 + rad, x1, y1 - rad, col)
    for cx, cy in ((x0 + rad, y0 + rad), (x1 - rad, y0 + rad),
                   (x0 + rad, y1 - rad), (x1 - rad, y1 - rad)):
        circle(cx, cy, rad, col)


def rrect_o(x0, y0, x1, y1, rad, col, ow=6):
    rrect(x0 - ow, y0 - ow, x1 + ow, y1 + ow, rad + ow, INK)
    rrect(x0, y0, x1, y1, rad, col)


def puff(cx, cy, r, seed=0):
    """One cotton fluff puff: shaded scalloped cloud."""
    rng = random.Random(seed)
    lobes = []
    for i in range(7):
        a = i / 7 * 2 * math.pi
        lobes.append((cx + math.cos(a) * r * 0.55,
                      cy + math.sin(a) * r * 0.45, r * (0.42 + rng.random() * 0.18)))
    for lx, ly, lr in lobes:
        circle(lx, ly + 4, lr, FLUFF_OL)
    circle(cx, cy + 4, r * 0.62, FLUFF_OL)
    for lx, ly, lr in lobes:
        circle(lx, ly, lr * 0.88, WHITE)
    circle(cx, cy, r * 0.58, WHITE)
    # short cotton-fibre strokes, kept off-centre so puffs don't grin
    arc(cx - r * 0.28, cy + r * 0.22, r * 0.3, r * 0.2, 30, 120, 3.2, FLUFF_SH)
    arc(cx + r * 0.3, cy - r * 0.05, r * 0.24, r * 0.16, 200, 300, 3.2, FLUFF_SH)


def scene():
    # ---- room -------------------------------------------------------
    rect(0, 0, S, 712, WALL)
    # wallpaper dots, very subtle
    for gx in range(48, S, 96):
        for gy in range(44, 700, 96):
            circle(gx + (48 if (gy // 96) % 2 else 0), gy, 7, WALL2)
    rect(0, 712, S, S, FLOOR)
    for i, fy in enumerate(range(712, S, 62)):
        rect(0, fy, S, fy + 5, FLOOR2)
        rect((i * 317) % S, fy, (i * 317) % S + 5, fy + 62, FLOOR2)
    rect(0, 700, S, 714, C("d9b98c"))          # skirting
    ellipse(512, 918, 430, 66, C("8f5a33"))    # floor shadow under sofa

    # ---- sofa back, split into two leaning halves -------------------
    # left half of the backrest, tilted open like a burst shell
    polygon([(128, 780), (118, 420), (150, 368), (430, 352), (468, 470),
             (420, 560), (470, 640), (410, 780)], INK)
    polygon([(140, 768), (131, 428), (158, 381), (422, 366), (454, 468),
             (406, 558), (454, 640), (400, 768)], TEAL)
    polygon([(896, 780), (906, 420), (874, 368), (594, 352), (556, 470),
             (604, 560), (554, 640), (614, 780)], INK)
    polygon([(884, 768), (893, 428), (866, 381), (602, 366), (570, 468),
             (618, 558), (570, 640), (624, 768)], TEAL)
    # button tufts on the surviving backrest
    for bx, by in ((235, 470), (330, 455), (250, 600), (345, 590),
                   (789, 470), (694, 455), (774, 600), (679, 590)):
        circle(bx, by, 11, TEAL_D)
        circle(bx - 3, by - 3, 4, TEAL_L)
    # torn inner lining visible in the split behind the dog
    polygon([(452, 470), (512, 420), (572, 470), (548, 660), (512, 700),
             (476, 660)], FABRIC_IN)

    # ---- sofa base + arms -------------------------------------------
    rrect_o(150, 726, 874, 902, 34, TEAL_D)
    rrect(150, 726, 874, 790, 30, TEAL)
    rrect_o(66, 528, 238, 888, 58, TEAL)
    rrect_o(786, 528, 958, 888, 58, TEAL)
    ellipse(152, 566, 72, 34, TEAL_L)          # arm highlights
    ellipse(872, 566, 72, 34, TEAL_L)
    rect(120, 892, 168, 946, INK)              # feet
    rect(856, 892, 904, 946, INK)

    # ---- the exploded cushion: fluff throne mound --------------------
    for cx, cy, r, sd in ((300, 748, 118, 11), (724, 748, 118, 12),
                          (512, 716, 150, 13), (392, 772, 120, 14),
                          (632, 772, 120, 15), (512, 792, 140, 16),
                          (212, 788, 84, 17), (812, 788, 84, 18)):
        puff(cx, cy, r, sd)

    # torn cushion flaps draped over the mound, burst seams stitched
    flap_l = [(168, 664), (318, 612), (402, 682), (338, 716), (414, 778),
              (318, 830), (216, 812), (168, 740)]
    polyline(flap_l + [flap_l[0]], 7, INK)
    polygon(flap_l, TEAL)
    polygon([(196, 700), (300, 664), (356, 716), (300, 748), (356, 790),
             (272, 800), (210, 772)], FABRIC_IN)   # dark torn lining
    flap_r = [(856, 664), (706, 612), (622, 682), (686, 716), (610, 778),
              (706, 830), (808, 812), (856, 740)]
    polyline(flap_r + [flap_r[0]], 7, INK)
    polygon(flap_r, TEAL)
    polygon([(828, 700), (724, 664), (668, 716), (724, 748), (668, 790),
             (752, 800), (814, 772)], FABRIC_IN)
    # stuffing bursting out behind the dog's shoulders
    puff(292, 470, 74, 21)
    puff(732, 470, 74, 22)
    puff(250, 586, 62, 23)
    puff(774, 586, 62, 24)
    # burst seam split across the sofa base front, fluff poking out
    seam = [(300, 858), (380, 838), (452, 862), (528, 840), (604, 864),
            (680, 842), (736, 858)]
    polyline(seam, 13, FABRIC_IN)
    polyline(seam, 5, INK)
    for sx, sy in ((356, 850), (512, 852), (652, 854)):
        puff(sx, sy, 34, int(sx))
    for sx in range(316, 724, 34):             # popped stitches
        capsule(sx, 826, sx + 14, 826, 3.4, CREAM)
        capsule(sx, 882, sx + 14, 882, 3.4, CREAM)
    # front drift of stuffing the dog is enthroned in
    puff(512, 886, 72, 71)
    puff(392, 894, 56, 72)
    puff(632, 894, 56, 73)
    # dashed stitching along the burst seams
    for pts in (flap_l, flap_r):
        for i in range(len(pts) - 1):
            x0, y0 = pts[i]
            x1, y1 = pts[i + 1]
            for t in (0.18, 0.42, 0.66, 0.9):
                sx = x0 + (x1 - x0) * t
                sy = y0 + (y1 - y0) * t
                # pull stitches slightly inside the flap
                sx += (512 - sx) * 0.045
                sy += (760 - sy) * 0.045
                capsule(sx - 7, sy, sx + 7, sy, 3.2, CREAM)


def dog():
    # ---- tail, curled round the right haunch with a fluffy tip -------
    capsule_o(648, 800, 796, 846, 34, GOLD)
    capsule(668, 788, 788, 830, 16, GOLD_L)
    puff(812, 838, 40, 31)

    # ---- haunches + seated body --------------------------------------
    ell_o(356, 764, 104, 92, GOLD, 7, rot=-18)
    ell_o(668, 764, 104, 92, GOLD, 7, rot=18)
    # hind paws peeking out at the front of the fluff
    ell_o(330, 848, 66, 34, GOLD_L, 6, rot=-8)
    ell_o(694, 848, 66, 34, GOLD_L, 6, rot=8)
    for tx in (306, 336, 366):
        capsule(tx, 826, tx, 850, 4, INK)
    for tx in (658, 688, 718):
        capsule(tx, 826, tx, 850, 4, INK)

    # torso: proud upright chest
    ell_o(512, 648, 168, 196, GOLD, 7)
    ellipse(512, 676, 108, 150, CREAM)         # cream chest bib
    # a few soft chest-fur tufts at the top of the bib only
    for fy, wdt in ((566, 62), (604, 76)):
        polyline([(512 - wdt, fy), (512 - wdt // 2, fy + 22), (512, fy),
                  (512 + wdt // 2, fy + 22), (512 + wdt, fy)], 4.5, GOLD_D)

    # ---- left front leg planted regally on the fluff -----------------
    capsule_o(420, 640, 398, 812, 42, GOLD)
    ell_o(394, 836, 58, 32, GOLD_L, 6)
    for tx in (368, 396, 424):
        capsule(tx, 818, tx, 842, 4, INK)

    # ---- right front leg RAISED in a solemn oath ---------------------
    capsule_o(596, 616, 728, 552, 44, GOLD)    # upper arm reaching out
    capsule_o(728, 552, 776, 402, 40, GOLD)    # forearm straight up
    # the oath paw, pads to the viewer
    ell_o(784, 340, 58, 68, GOLD_L, 7, rot=6)
    ellipse(784, 364, 31, 25, PINK)            # main pad
    for tx, ty in ((742, 306), (772, 290), (804, 292), (828, 314)):
        ellipse(tx, ty, 13, 17, PINK, rot=6)   # toe beans
    puff(716, 486, 34, 32)                     # fluff stuck to the elbow

    # ---- ears: long, floppy, utterly unbothered ----------------------
    ell_o(352, 392, 62, 150, EAR, 7, rot=14)
    ell_o(672, 392, 62, 150, EAR, 7, rot=-14)
    ellipse(360, 420, 34, 104, GOLD_D, rot=14)
    ellipse(664, 420, 34, 104, GOLD_D, rot=-14)

    # ---- head ---------------------------------------------------------
    ell_o(512, 368, 172, 158, GOLD, 7)
    ellipse(512, 306, 128, 84, GOLD_L)         # forehead light
    ell_o(408, 452, 74, 62, GOLD_L, 0)         # cheeks
    ell_o(616, 452, 74, 62, GOLD_L, 0)
    # muzzle
    ell_o(512, 468, 92, 66, CREAM, 6)
    ell_o(512, 428, 44, 30, NOSE, 0)           # nose
    ellipse(496, 418, 15, 9, C("6b5546"))      # nose shine
    capsule(512, 456, 512, 482, 5, INK)        # philtrum
    # smug asymmetric smirk, curling up on his left
    arc(486, 478, 30, 20, 15, 130, 6, INK)
    arc(546, 472, 34, 24, 30, 165, 6, INK)
    capsule(578, 462, 592, 446, 6, INK)        # smirk flick

    # ---- eyes: half-lidded, glancing sideways, denying everything ----
    for ex, brow_y in ((438, 322), (586, 306)):
        ell_o(ex, 368, 34, 30, WHITE, 5)
        circle(ex + 13, 372, 15, NOSE)         # pupils slid to the side
        circle(ex + 18, 366, 5, WHITE)
        # heavy lowered lid
        polygon([(ex - 38, 344), (ex + 38, 344), (ex + 38, 358),
                 (ex - 38, 364)], GOLD)
        capsule(ex - 36, 362, ex + 36, 356, 6, INK)   # lid line
        # raised innocent brow (one higher than the other)
        arc(ex, brow_y + 26, 40, 26, 195, 345, 8, EAR)

    # ---- crown of fluff, worn like royalty ---------------------------
    for cx, cy, r, sd in ((420, 228, 52, 41), (486, 196, 62, 42),
                          (556, 202, 58, 43), (616, 240, 46, 44),
                          (512, 232, 56, 45)):
        puff(cx, cy, r, sd)
    puff(356, 300, 36, 46)                     # one puff sliding off an ear


def scatter():
    # airborne fluff drifting round the crime scene
    for cx, cy, r, sd in ((150, 210, 46, 51), (268, 118, 36, 52),
                          (742, 132, 40, 53), (884, 238, 52, 54),
                          (112, 392, 38, 55), (918, 430, 34, 56),
                          (640, 84, 30, 57), (392, 76, 34, 58),
                          (846, 120, 28, 59), (180, 96, 28, 60)):
        puff(cx, cy, r, sd)
    # fluff drifts on the floor
    for cx, cy, r, sd in ((150, 952, 58, 61), (330, 976, 48, 62),
                          (700, 972, 52, 63), (884, 948, 60, 64),
                          (512, 986, 44, 65), (92, 872, 40, 66),
                          (936, 868, 42, 67)):
        puff(cx, cy, r, sd)
    # tiny stray wisps
    rng = random.Random(7)
    for i in range(46):
        x = rng.uniform(40, 984)
        y = rng.uniform(50, 980)
        if 330 < x < 700 and 180 < y < 860:
            continue                            # keep the dog clean
        puff(x, y, rng.uniform(9, 18), 100 + i)



def write_png(path):
    raw = bytearray()
    for y in range(S):
        raw.append(0)
        row0 = (2 * y) * W * 3
        row1 = (2 * y + 1) * W * 3
        for x in range(S):
            i0 = row0 + 2 * x * 3
            i1 = row1 + 2 * x * 3
            for ch in range(3):
                raw.append((buf[i0 + ch] + buf[i0 + 3 + ch] +
                            buf[i1 + ch] + buf[i1 + 3 + ch] + 2) // 4)

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xffffffff)

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", S, S, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)


def main():
    scene()
    dog()
    scatter()
    out = "/output/entry.png" if os.path.isdir("/output") else "entry.png"
    write_png(out)
    print("wrote", out)


if __name__ == "__main__":
    main()
