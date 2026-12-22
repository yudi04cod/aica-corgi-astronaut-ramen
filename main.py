"""Corgi Astronaut Slurping Ramen in Zero Gravity.

Draws one original square picture (1024x1024 PNG) with Pillow: a cheerful
corgi in a tiny spacesuit floats inside a spacecraft beside a round window
overlooking Earth, slurping instant ramen through the snack hatch of its
glass helmet while broth spheres, noodle loops and crumbs drift around it.
Writes entry.png into MAKEFUN_OUTPUT_DIR when set (local runs), otherwise
/output. Fully deterministic (fixed seed).
"""

import math
import os
import random

from PIL import Image, ImageDraw, ImageFont

S = 2  # supersample, then downscale for smooth edges
W = 1024

# palette
INK = (43, 32, 40)
WALL_TOP = (23, 66, 84)
WALL_BOT = (10, 32, 48)
SPACE = (7, 14, 38)
EARTH = (38, 110, 205)
EARTH_LT = (96, 175, 240)
LAND = (74, 178, 120)
METAL = (168, 182, 196)
METAL_DK = (96, 112, 130)
ORANGE = (232, 138, 52)
ORANGE_DK = (196, 102, 34)
CREAM = (255, 246, 231)
WHITE = (250, 250, 252)
SUIT_SH = (203, 214, 228)
PINK = (244, 141, 160)
RED = (214, 58, 58)
NOODLE = (250, 205, 105)
NOODLE_DK = (232, 168, 66)
BROTH = (245, 166, 66)
GREEN = (86, 176, 92)
CYAN = (140, 225, 245)


def P(x, y):
    return (x * S, y * S)


def box(x0, y0, x1, y1):
    return [x0 * S, y0 * S, x1 * S, y1 * S]


def ell(d, cx, cy, rx, ry, **kw):
    d.ellipse(box(cx - rx, cy - ry, cx + rx, cy + ry), **kw)


def circ(d, cx, cy, r, **kw):
    ell(d, cx, cy, r, r, **kw)


def rrect(d, x0, y0, x1, y1, r, **kw):
    d.rounded_rectangle(box(x0, y0, x1, y1), radius=r * S, **kw)


def line(d, pts, fill, w):
    d.line([P(x, y) for x, y in pts], fill=fill, width=int(w * S), joint="curve")
    for x, y in (pts[0], pts[-1]):
        circ(d, x, y, w / 2, fill=fill)


def smooth(pts, closed=False, steps=14):
    """Catmull-Rom spline through pts."""
    p = list(pts)
    if closed:
        p = [p[-1]] + p + [p[0], p[1]]
    else:
        p = [p[0]] + p + [p[-1]]
    out = []
    for i in range(len(p) - 3):
        p0, p1, p2, p3 = p[i], p[i + 1], p[i + 2], p[i + 3]
        for j in range(steps):
            t = j / steps
            t2, t3 = t * t, t * t * t
            out.append(tuple(
                0.5 * ((2 * p1[k]) + (-p0[k] + p2[k]) * t
                       + (2 * p0[k] - 5 * p1[k] + 4 * p2[k] - p3[k]) * t2
                       + (-p0[k] + 3 * p1[k] - 3 * p2[k] + p3[k]) * t3)
                for k in (0, 1)))
    out.append(p[-2])
    return out


def poly(d, pts, closed=True, **kw):
    sp = smooth(pts, closed=closed)
    d.polygon([P(x, y) for x, y in sp], **kw)
    return sp


def blob(d, cx, cy, rx, ry, wobble, fill, seed=0.0, outline=None, ow=0):
    pts = []
    for i in range(40):
        a = i / 40 * 2 * math.pi
        r = 1 + wobble * math.sin(3 * a + seed) + wobble * 0.6 * math.sin(5 * a + seed * 2)
        pts.append((cx + rx * r * math.cos(a), cy + ry * r * math.sin(a)))
    d.polygon([P(x, y) for x, y in pts], fill=fill)
    if outline:
        d.line([P(x, y) for x, y in pts + [pts[0]]], fill=outline,
               width=int(ow * S), joint="curve")


def font(size):
    for path in ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
                 "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"):
        try:
            return ImageFont.truetype(path, int(size * S))
        except OSError:
            continue
    return ImageFont.load_default()


def text(d, cx, cy, s, size, fill, anchor="mm"):
    d.text(P(cx, cy), s, font=font(size), fill=fill, anchor=anchor)


def star4(d, cx, cy, r, fill):
    pts = []
    for i in range(8):
        a = i * math.pi / 4 - math.pi / 2
        rr = r if i % 2 == 0 else r * 0.32
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    d.polygon([P(x, y) for x, y in pts], fill=fill)


def droplet(d, cx, cy, r, fill=BROTH):
    circ(d, cx, cy, r, fill=fill)
    ell(d, cx - r * 0.35, cy - r * 0.4, r * 0.32, r * 0.2, fill=(255, 240, 210))


def paw_print(d, cx, cy, s, fill):
    ell(d, cx, cy + s * 0.25, s * 0.55, s * 0.45, fill=fill)
    for dx, dy in ((-0.62, -0.25), (-0.22, -0.5), (0.22, -0.5), (0.62, -0.25)):
        ell(d, cx + dx * s, cy + dy * s, s * 0.2, s * 0.27, fill=fill)


def draw():
    rng = random.Random(20261223)
    img = Image.new("RGB", (W * S, W * S), WALL_BOT)
    d = ImageDraw.Draw(img, "RGBA")

    # ---- cabin wall: vertical gradient + panels + rivets
    for y in range(W * S):
        t = y / (W * S)
        c = tuple(int(WALL_TOP[i] + (WALL_BOT[i] - WALL_TOP[i]) * t) for i in range(3))
        d.line([(0, y), (W * S, y)], fill=c)
    for x in (128, 896):
        line(d, [(x, 0), (x, 1024)], (255, 255, 255, 26), 3)
    for y in (140, 884):
        line(d, [(0, y), (1024, y)], (255, 255, 255, 20), 3)
    for x in range(64, 1024, 128):
        for y in (70, 954):
            circ(d, x, y, 6, fill=(255, 255, 255, 40))
    # warm glow behind corgi
    for r in range(430, 120, -20):
        ell(d, 440, 540, r, r * 0.95, fill=(255, 190, 110, 5))

    # ---- round window with Earth (upper right, behind corgi)
    wx, wy, wr = 648, 348, 302
    circ(d, wx, wy, wr + 26, fill=METAL_DK)
    circ(d, wx, wy, wr + 12, fill=METAL)
    circ(d, wx, wy, wr, fill=SPACE)
    win = Image.new("L", (W * S, W * S), 0)
    ImageDraw.Draw(win).ellipse(box(wx - wr, wy - wr, wx + wr, wy + wr), fill=255)
    scene = Image.new("RGBA", (W * S, W * S), (0, 0, 0, 0))
    sd = ImageDraw.Draw(scene)
    for _ in range(150):  # stars
        a, rr = rng.uniform(0, 2 * math.pi), wr * math.sqrt(rng.uniform(0, 1))
        x, y = wx + rr * math.cos(a), wy + rr * math.sin(a)
        r = rng.choice((1.6, 2.2, 3.0))
        circ(sd, x, y, r, fill=(255, 255, 255, rng.randint(120, 255)))
    star4(sd, 520, 170, 13, (255, 255, 255, 230))
    star4(sd, 856, 250, 10, (255, 255, 255, 200))
    # Earth: big limb rising from bottom of the window
    ex, ey, er = 690, 700, 330
    circ(sd, ex, ey, er, fill=EARTH)
    blob(sd, 560, 520, 120, 62, 0.16, LAND, seed=1.3)
    blob(sd, 790, 470, 96, 54, 0.18, LAND, seed=4.1)
    blob(sd, 700, 600, 130, 58, 0.15, (62, 160, 105), seed=2.6)
    for cx, cy, rx, ry, sd_ in ((520, 470, 90, 20, 0.5), (760, 545, 110, 22, 2.0),
                                (640, 430, 70, 16, 3.4), (860, 620, 90, 20, 1.1)):
        blob(sd, cx, cy, rx*0.72, ry*0.8, 0.22, (255, 255, 255, 150), seed=sd_)
    sd.arc(box(ex - er, ey - er, ex + er, ey + er), 180, 360,
           fill=EARTH_LT + (255,), width=int(6 * S))
    sd.arc(box(ex - er - 16, ey - er - 16, ex + er + 16, ey + er + 16), 190, 350,
           fill=(140, 210, 255, 90), width=int(22 * S))
    img.paste(Image.composite(scene, Image.new("RGBA", scene.size, (0, 0, 0, 0)), win),
              (0, 0), win)
    d = ImageDraw.Draw(img, "RGBA")
    circ(d, wx, wy, wr, outline=(220, 235, 245), width=int(5 * S))
    for i in range(12):  # porthole bolts
        a = i / 12 * 2 * math.pi
        circ(d, wx + (wr + 19) * math.cos(a), wy + (wr + 19) * math.sin(a), 8,
             fill=METAL_DK, outline=(210, 222, 235), width=int(2 * S))

    # wall plaque, top-left
    rrect(d, 52, 52, 330, 128, 16, fill=(13, 44, 60), outline=(120, 200, 220), width=int(3 * S))
    text(d, 191, 80, "NO GRAVITY,", 30, (190, 235, 250))
    text(d, 191, 112, "NO PROBLEM", 30, (255, 205, 120))
    # blinking wall lights
    for i, c in enumerate((RED, (250, 200, 80), GREEN)):
        circ(d, 78 + i * 44, 176, 11, fill=c)
        circ(d, 75 + i * 44, 172, 4, fill=(255, 255, 255, 200))

    # ---- drifting background bits
    droplet(d, 150, 300, 13)
    droplet(d, 105, 470, 9)
    droplet(d, 905, 760, 12)
    star4(d, 120, 640, 12, (255, 225, 150, 220))
    star4(d, 930, 120, 11, (255, 255, 255, 200))
    # floating bone treat, top-left of corgi
    bx, by = 168, 262
    line(d, [(bx - 34, by + 20), (bx + 34, by - 20)], CREAM, 22)
    for dx, dy in ((-42, 12), (-30, 32), (30, -32), (42, -12)):
        circ(d, bx + dx, by + dy, 15, fill=CREAM)
    line(d, [(bx - 34, by + 20), (bx + 34, by - 20)], (230, 210, 180), 4)

    # ================= CORGI =================
    # fluffy tail wagging out the left of the suit
    blob(d, 252, 806, 62, 46, 0.14, ORANGE, seed=0.8, outline=INK, ow=5)
    blob(d, 232, 818, 34, 26, 0.14, CREAM, seed=2.2)

    # stubby legs kicking (drawn before body so hips tuck under)
    for (hx, hy, fx, fy, ang) in ((360, 852, 300, 952, -18), (512, 852, 586, 940, 22)):
        line(d, [(hx, hy), (fx, fy)], WHITE, 74)
        line(d, [(hx, hy), (fx, fy)], SUIT_SH, 74)  # shade pass redrawn thinner below
        line(d, [(hx - 8, hy - 6), (fx - 8, fy - 10)], WHITE, 56)
        # orange boot
        ell(d, fx, fy + 8, 52, 34, fill=ORANGE, outline=INK, width=int(5 * S))
        ell(d, fx - 6, fy - 2, 40, 20, fill=ORANGE_DK)
        line(d, [(fx - 46, fy + 26), (fx + 46, fy + 26)], INK, 7)

    # suit body: chubby rounded torso
    ell(d, 436, 716, 196, 178, fill=WHITE, outline=INK, width=int(6 * S))
    ell(d, 436, 760, 150, 128, fill=(240, 245, 250))          # belly light
    # orange belt + collar ring
    d.pieslice(box(436 - 196, 716 - 178, 436 + 196, 716 + 178), 18, 162,
               fill=ORANGE)
    ell(d, 436, 716, 196, 178, outline=INK, width=int(6 * S))
    rrect(d, 396, 812, 476, 862, 12, fill=(250, 200, 90), outline=INK, width=int(5 * S))
    paw_print(d, 436, 838, 20, ORANGE_DK)
    # chest control panel
    rrect(d, 356, 682, 516, 782, 20, fill=(52, 74, 96), outline=INK, width=int(5 * S))
    for i, c in enumerate((RED, (250, 200, 80), GREEN, CYAN)):
        circ(d, 392 + i * 34, 712, 12, fill=c, outline=INK, width=int(3 * S))
        circ(d, 388 + i * 34, 708, 4, fill=(255, 255, 255, 210))
    rrect(d, 380, 740, 492, 764, 8, fill=(150, 235, 220))
    line(d, [(390, 752), (420, 752), (436, 742), (452, 760), (468, 752), (484, 752)],
         (20, 110, 90), 4)
    # mission patch
    circ(d, 300, 730, 32, fill=(38, 90, 160), outline=(250, 200, 90), width=int(5 * S))
    paw_print(d, 300, 732, 16, CREAM)
    star4(d, 324, 708, 8, (255, 230, 150))

    # left arm waving hello
    line(d, [(300, 660), (196, 566)], WHITE, 66)
    line(d, [(292, 648), (200, 562)], (240, 245, 250), 44)
    line(d, [(224, 586), (206, 566)], ORANGE, 68)   # cuff
    circ(d, 186, 548, 40, fill=ORANGE, outline=INK, width=int(5 * S))  # paw
    for dx, dy in ((-24, -26), (0, -34), (24, -26)):
        circ(d, 186 + dx, 548 + dy, 15, fill=ORANGE, outline=INK, width=int(4 * S))
    ell(d, 186, 556, 20, 15, fill=PINK)              # paw pad
    for dx in (-22, 0, 22):
        ell(d, 186 + dx, 528, 8, 10, fill=PINK)

    # right arm reaching to the chopsticks
    line(d, [(578, 676), (668, 626)], WHITE, 66)
    line(d, [(576, 664), (660, 618)], (240, 245, 250), 44)
    line(d, [(648, 634), (664, 626)], ORANGE, 68)   # cuff

    # ---- head inside the bubble
    hx, hy = 430, 428
    # ears: tall corgi triangles, tips near bubble top
    for sgn in (-1, 1):
        ex = hx + sgn * 108
        poly(d, [(ex - sgn * 58, hy - 88), (ex + sgn * 6, hy - 216),
                 (ex + sgn * 66, hy - 78), (ex + sgn * 30, hy - 40)],
             fill=ORANGE, outline=INK, width=int(6 * S))
        poly(d, [(ex - sgn * 26, hy - 92), (ex + sgn * 4, hy - 178),
                 (ex + sgn * 38, hy - 86)], fill=PINK)
    # face
    ell(d, hx, hy, 172, 152, fill=ORANGE, outline=INK, width=int(6 * S))
    # white blaze up the forehead
    poly(d, [(hx - 34, hy - 148), (hx + 34, hy - 148), (hx + 20, hy - 40),
             (hx - 20, hy - 40)], fill=CREAM)
    # cheek fluff
    blob(d, hx - 148, hy + 66, 44, 38, 0.16, ORANGE, seed=1.0)
    blob(d, hx + 148, hy + 66, 44, 38, 0.16, ORANGE, seed=3.0)
    # muzzle
    ell(d, hx, hy + 78, 102, 74, fill=CREAM)
    # blush
    ell(d, hx - 118, hy + 52, 30, 17, fill=(248, 160, 150, 190))
    ell(d, hx + 118, hy + 52, 30, 17, fill=(248, 160, 150, 190))
    # eyes: big, pupils darting right toward the noodles
    for sgn in (-1, 1):
        ex = hx + sgn * 72
        ell(d, ex, hy - 18, 27, 34, fill=WHITE, outline=INK, width=int(4 * S))
        circ(d, ex + 11, hy - 14, 17, fill=(52, 34, 26))
        circ(d, ex + 17, hy - 22, 6, fill=WHITE)
        circ(d, ex + 5, hy - 4, 3.5, fill=(255, 255, 255, 220))
        # raised happy brow
        d.arc(box(ex - 30, hy - 92, ex + 30, hy - 44), 200, 330,
              fill=ORANGE_DK, width=int(8 * S))
    # nose
    ell(d, hx, hy + 44, 30, 21, fill=(46, 34, 40))
    ell(d, hx - 10, hy + 37, 10, 6, fill=(255, 255, 255, 190))
    # open slurping mouth, noodle strand lands here
    poly(d, [(hx - 52, hy + 84), (hx + 58, hy + 80), (hx + 40, hy + 132),
             (hx - 30, hy + 134)], fill=(122, 44, 52), outline=INK, width=int(5 * S))
    # tongue lolling out the side
    poly(d, [(hx + 26, hy + 118), (hx + 78, hy + 112), (hx + 84, hy + 162),
             (hx + 44, hy + 172), (hx + 24, hy + 148)], fill=PINK,
         outline=INK, width=int(5 * S))
    line(d, [(hx + 54, hy + 124), (hx + 56, hy + 158)], (220, 110, 135), 4)
    # freckle dots
    for dx, dy in ((-58, 66), (-44, 76), (52, 64), (64, 76)):
        circ(d, hx + dx, hy + dy, 3.5, fill=(200, 150, 110))

    # ---- glass helmet bubble + collar ring + snack hatch
    circ(d, hx, hy - 6, 222, fill=(170, 225, 250, 34))
    circ(d, hx, hy - 6, 222, outline=(190, 235, 252, 235), width=int(9 * S))
    d.arc(box(hx - 196, hy - 202, hx + 196, hy + 190), 128, 212,
          fill=(255, 255, 255, 220), width=int(13 * S))     # glass shine
    d.arc(box(hx - 176, hy - 182, hx + 176, hy + 170), 140, 178,
          fill=(255, 255, 255, 130), width=int(7 * S))
    # collar ring where bubble meets suit
    d.arc(box(hx - 168, hy + 96, hx + 168, hy + 252), 12, 168,
          fill=METAL, width=int(30 * S))
    d.arc(box(hx - 182, hy + 82, hx + 182, hy + 266), 12, 168,
          fill=INK, width=int(4 * S))
    for i in range(5):
        a = math.radians(35 + i * 27)
        circ(d, hx + 168 * math.cos(a), hy + 174 + 78 * math.sin(a), 7, fill=METAL_DK)

    # ================= RAMEN, floating free =================
    cx, cy = 762, 756          # cup centre (rim)
    # escaped noodle loops + broth spheres drifting up-left
    for (lx, ly, lr) in ((636, 470, 30), (712, 420, 22), (838, 520, 26)):
        d.ellipse(box(lx - lr, ly - lr * 0.72, lx + lr, ly + lr * 0.72),
                  outline=NOODLE, width=int(9 * S))
        d.ellipse(box(lx - lr * 0.55, ly - lr * 0.4, lx + lr * 0.55, ly + lr * 0.4),
                  outline=NOODLE_DK, width=int(6 * S))
    for (dx, dy, r) in ((668, 540, 15), (724, 492, 11), (806, 452, 13),
                        (880, 610, 10), (700, 660, 9), (856, 690, 14), (612, 596, 8)):
        droplet(d, dx, dy, r)
    # steam curls rising and breaking into spheres
    for sx in (700, 762, 824):
        pts = [(sx + 16 * math.sin(t * 2.4), cy - 66 - t * 92) for t in
               [i / 16 for i in range(17)]]
        line(d, pts, (255, 255, 255, 65), 7)

    # cup body (trapezoid, slightly jaunty)
    poly(d, [(cx - 108, cy), (cx + 108, cy), (cx + 78, cy + 168),
             (cx - 78, cy + 168)], closed=False, fill=RED)
    d.polygon([P(cx - 108, cy), P(cx + 108, cy), P(cx + 78, cy + 168),
               P(cx - 78, cy + 168)], outline=INK, width=int(6 * S))
    # white label band with paw + RAMEN
    d.polygon([P(cx - 99, cy + 46), P(cx + 99, cy + 46), P(cx + 90, cy + 122),
               P(cx - 90, cy + 122)], fill=CREAM)
    text(d, cx, cy + 78, "RAMEN", 37, RED)
    paw_print(d, cx - 82, cy + 84, 13, ORANGE)
    paw_print(d, cx + 82, cy + 84, 13, ORANGE)
    text(d, cx, cy + 146, "ZERO-G FLAVOUR", 19, CREAM)
    # rim + broth surface
    ell(d, cx, cy, 112, 34, fill=(255, 252, 246), outline=INK, width=int(6 * S))
    ell(d, cx, cy, 98, 27, fill=BROTH)
    # noodle mound
    for (mx, my, mr) in ((-52, -6, 34), (0, -14, 40), (52, -6, 34), (-24, 4, 30), (26, 4, 30)):
        blob(d, cx + mx, cy + my, mr, mr * 0.55, 0.12, NOODLE, seed=mx)
    for i in range(7):  # noodle squiggles on the mound
        sx = cx - 66 + i * 22
        pts = [(sx + 8 * math.sin(t * 5 + i), cy - 16 + t * 26) for t in
               [j / 10 for j in range(11)]]
        line(d, pts, NOODLE_DK, 4)
    # halved egg + narutomaki + spring onions
    ell(d, cx - 58, cy - 18, 27, 20, fill=WHITE, outline=INK, width=int(4 * S))
    circ(d, cx - 58, cy - 18, 11, fill=(250, 176, 60))
    circ(d, cx + 60, cy - 16, 19, fill=WHITE, outline=INK, width=int(4 * S))
    d.arc(box(cx + 48, cy - 28, cx + 72, cy - 4), 0, 300, fill=PINK, width=int(6 * S))
    d.arc(box(cx + 54, cy - 22, cx + 66, cy - 10), 60, 360, fill=PINK, width=int(5 * S))
    for dx, dy in ((-16, -24), (14, -30), (34, -12), (-36, -8), (2, -4)):
        circ(d, cx + dx, cy + dy, 6, fill=GREEN, outline=(52, 130, 62), width=int(2 * S))

    # ---- chopsticks + the great slurp
    tip = (728, 620)            # chopstick tips gripping the bundle
    grip = (620, 544)           # where the paw holds them
    for off in (-13, 13):
        line(d, [(grip[0] + off * 0.4, grip[1] + off), (tip[0] + off * 0.25, tip[1] + off * 0.55)],
             (146, 96, 54), 11)
        line(d, [(grip[0] + off * 0.4, grip[1] + off), (tip[0] + off * 0.25, tip[1] + off * 0.55)],
             (196, 142, 88), 5)
    # noodle bundle hanging from tips down into the cup
    for i in range(6):
        ox = -26 + i * 11
        pts = [(tip[0] + ox + 13 * math.sin(t * 4.2 + i * 1.3), tip[1] + 6 + t * 128)
               for t in [j / 18 for j in range(19)]]
        line(d, pts, NOODLE if i % 2 else NOODLE_DK, 7)
    # hero strand: from the bundle, through the snack hatch, into the mouth
    hatch = (640, 516)
    for w_, c_ in ((10, NOODLE_DK), (6, NOODLE)):
        line(d, smooth([(tip[0] - 8, tip[1] - 6), (706, 566), (676, 540), hatch,
                        (578, 540), (522, 528), (hx + 44, hy + 104)]), c_, w_)
    # snack hatch ring on the bubble where the strand passes through
    circ(d, hatch[0], hatch[1], 33, outline=ORANGE, width=int(11 * S))
    circ(d, hatch[0], hatch[1], 40, outline=INK, width=int(3 * S))
    circ(d, hatch[0], hatch[1], 26, outline=INK, width=int(3 * S))
    rrect(d, hatch[0] - 52, hatch[1] - 104, hatch[0] + 64, hatch[1] - 52, 12,
          fill=(10, 34, 52, 215), outline=(255, 205, 120), width=int(3 * S))
    text(d, hatch[0] + 6, hatch[1] - 90, "SNACK", 21, (255, 220, 150))
    text(d, hatch[0] + 6, hatch[1] - 66, "HATCH", 21, (255, 220, 150))
    # slurp motion marks by the mouth
    for (mx, my) in ((hx + 96, hy + 74), (hx + 112, hy + 104), (hx + 92, hy + 134)):
        line(d, [(mx, my), (mx + 26, my - 6)], (190, 235, 252, 200), 6)

    # right paw gripping the chopsticks (over the sticks)
    circ(d, 662, 606, 38, fill=ORANGE, outline=INK, width=int(5 * S))
    for dx, dy in ((-26, -18), (-6, -30), (16, -24)):
        circ(d, 662 + dx, 606 + dy, 14, fill=ORANGE, outline=INK, width=int(4 * S))
    ell(d, 656, 614, 17, 13, fill=PINK)

    # foreground crumbs + sparkles
    for (dx, dy, r) in ((250, 920, 8), (880, 920, 9), (140, 820, 7), (940, 420, 8)):
        droplet(d, dx, dy, r, fill=(250, 205, 130))
    star4(d, 300, 150, 12, (255, 225, 150, 230))
    star4(d, 918, 856, 13, (255, 255, 255, 210))

    # soft vignette
    vig = Image.new("RGBA", (W * S, W * S), (0, 0, 0, 0))
    vd = ImageDraw.Draw(vig)
    for i in range(46):
        vd.rectangle([i * S, i * S, (W - i) * S, (W - i) * S],
                     outline=(4, 10, 20, 7), width=S)
    img.paste(Image.alpha_composite(img.convert("RGBA"), vig).convert("RGB"), (0, 0))

    return img.resize((W, W), Image.LANCZOS)


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    draw().save(os.path.join(out_dir, "entry.png"), optimize=True)


if __name__ == "__main__":
    main()
