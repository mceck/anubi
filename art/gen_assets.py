#!/usr/bin/env python3
"""ANUBI asset generator: draws every texture and sprite as flat pixel art.

usage: python3 gen_assets.py <out_dir>
"""
import math
import random
import sys
from PIL import Image, ImageDraw

OUT = sys.argv[1] if len(sys.argv) > 1 else "assets"

# ---------------------------------------------------------------- helpers

def rgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5)) + (255,)


def mul(c, f):
    return tuple(max(0, min(255, int(v * f))) for v in c[:3]) + (255,)


def mix(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3)) + (255,)


def canvas(w=64, h=64):
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    return im, ImageDraw.Draw(im)


def save(im, name):
    im.save(f"{OUT}/{name}.png")


def tint(im, color, t=0.55):
    """Hit frame: blend every opaque pixel toward `color`."""
    out = im.copy()
    px = out.load()
    for y in range(out.height):
        for x in range(out.width):
            p = px[x, y]
            if p[3]:
                px[x, y] = mix(p, color, t)
    return out


def speckle(d, box, colors, density, rng):
    x0, y0, x1, y1 = box
    for y in range(y0, y1):
        for x in range(x0, x1):
            if rng.random() < density:
                d.point((x, y), fill=rng.choice(colors))


def rect(d, x0, y0, x1, y1, c):
    """Inclusive rectangle, corners in any order."""
    d.rectangle((min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1)), fill=c)


def wrap_rect(d, x0, y0, x1, y1, c, w=64):
    """Rectangle that wraps horizontally so textures tile."""
    for off in (0, -w, w):
        rect(d, x0 + off, y0, x1 + off, y1, c)


# Tiny 3x5 pixel font for murals and signs.
GLYPHS = {
    "A": "010101111101101", "B": "110101110101110", "C": "011100100100011",
    "D": "110101101101110", "E": "111100110100111", "I": "111010010010111",
    "J": "001001001101010", "L": "100100100100111", "N": "110101101101101",
    "O": "010101101101010", "P": "110101110100100", "R": "110101110101101",
    "S": "011100010001110", "T": "111010010010010", "U": "101101101101111",
    "V": "101101101101010", "'": "010010000000000", " ": "000000000000000",
    "!": "010010010000010", "6": "111100111101111", "M": "101111111101101", "G": "011100101101011",
    "H": "101101111101101", "F": "111100110100100", "K": "101110100110101",
}


def text(d, x, y, s, c, scale=1, advance=None):
    for ch in s:
        g = GLYPHS[ch]
        for i, bit in enumerate(g):
            if bit == "1":
                px, py = x + (i % 3) * scale, y + (i // 3) * scale
                rect(d, px, py, px + scale - 1, py + scale - 1, c)
        x += advance or 4 * scale


# ---------------------------------------------------------------- palette

BLACK = rgb("#141216")
INK = rgb("#26222a")
WHITE = rgb("#f2efe6")
SKIN = rgb("#e2b48c")
SKIN_D = rgb("#b98762")
RED = rgb("#c8242a")
RED_D = rgb("#86141c")
GOLD = rgb("#f0be2c")
GOLD_D = rgb("#b07e14")
GREEN = rgb("#2e7d3a")
GREEN_D = rgb("#1c5228")
WOOD = rgb("#7a4a26")
WOOD_D = rgb("#4f2d16")
WOOD_L = rgb("#9c6434")
STEEL = rgb("#b8c0c8")
STEEL_D = rgb("#6c7480")
STEEL_L = rgb("#e2e6ea")
HORN = rgb("#dcc49a")
HORN_D = rgb("#94703e")
EYE = rgb("#ff3a1a")
HALO = rgb("#ffe46a")
HIT = rgb("#ff2020")
CROSS = rgb("#2a1e26")
CROSS_L = rgb("#54394c")
BLOOD = rgb("#b0101a")
LEATHER = rgb("#6a4224")
LEATHER_D = rgb("#43280f")

# ---------------------------------------------------------------- textures


def stone_blocks(rows, base, mortar, seed, var=0.12, spots=None):
    """Irregular block masonry that tiles in both directions."""
    rng = random.Random(seed)
    im, d = canvas()
    rect(d, 0, 0, 63, 63, mortar)
    y = 0
    for h, widths in rows:
        x = rng.randrange(64)
        for w in widths:
            c = mul(base, 1 + rng.uniform(-var, var))
            wrap_rect(d, x + 1, y + 1, x + w - 1, y + h - 1, c)
            wrap_rect(d, x + 1, y + 1, x + w - 1, y + 1, mul(c, 1.15))
            wrap_rect(d, x + 1, y + h - 1, x + w - 1, y + h - 1, mul(c, 0.78))
            x += w
        y += h
    speckle(d, (0, 0, 64, 64), spots or [mul(base, 0.7), mul(base, 1.25)], 0.08, rng)
    return im


def tex_pietra():
    rows = [(14, [20, 26, 18]), (18, [24, 16, 24]), (14, [16, 30, 18]), (18, [22, 20, 22])]
    return stone_blocks(rows, rgb("#9a9488"), rgb("#4e4a44"), 1)


def tex_nuraghe():
    rows = [(22, [30, 34]), (20, [22, 24, 18]), (22, [34, 30])]
    im = stone_blocks(rows, rgb("#6e665a"), rgb("#2c2824"), 2, var=0.18)
    rng = random.Random(22)
    d = ImageDraw.Draw(im)
    speckle(d, (0, 0, 64, 64), [rgb("#8a8a52"), rgb("#6e7a3e")], 0.03, rng)  # lichen
    return im


def tex_chiesa():
    # Sardinian romanesque: alternating dark basalt and white limestone courses.
    im, d = canvas()
    rng = random.Random(3)
    rect(d, 0, 0, 63, 63, rgb("#3a3634"))
    y = 0
    for i, h in enumerate([16, 16, 16, 16]):
        base = rgb("#2e2c30") if i % 2 else rgb("#d8d0bc")
        x = 0 if i % 2 else 16
        for w in [32, 32]:
            c = mul(base, 1 + rng.uniform(-0.06, 0.06))
            wrap_rect(d, x + 1, y + 1, x + w - 1, y + h - 1, c)
            wrap_rect(d, x + 1, y + h - 1, x + w - 1, y + h - 1, mul(c, 0.8))
            x += w
        y += h
    speckle(d, (0, 0, 64, 64), [rgb("#8c8478"), rgb("#4a464a")], 0.06, rng)
    return im


def tex_vetrata():
    im = tex_chiesa()
    d = ImageDraw.Draw(im)
    arch, ad = canvas()  # round-arched window shape
    ad.ellipse((18, 4, 45, 31), fill=WHITE)
    rect(ad, 18, 18, 45, 58, WHITE)
    glass, gd = canvas()
    rect(gd, 0, 0, 63, 63, BLACK)
    colors = [RED, rgb("#2a5cc8"), GOLD, rgb("#2e9a4a"), rgb("#8a3ac8")]
    rng = random.Random(4)
    for y in range(6, 58, 6):
        for x in range(21, 43, 6):
            rect(gd, x, y, x + 4, y + 4, rng.choice(colors))
    rect(gd, 31, 6, 32, 57, BLACK)  # leading cross
    rect(gd, 20, 24, 43, 25, BLACK)
    d.ellipse((16, 2, 47, 33), fill=rgb("#d8d0bc"))  # limestone frame
    rect(d, 16, 18, 47, 60, rgb("#d8d0bc"))
    im.paste(glass, (0, 0), arch)
    return im


def plaster(base, seed):
    rng = random.Random(seed)
    im, d = canvas()
    rect(d, 0, 0, 63, 63, base)
    speckle(d, (0, 0, 64, 64), [mul(base, 0.92), mul(base, 1.05), mul(base, 0.85)], 0.25, rng)
    # flaking patches showing stone
    for _ in range(3):
        x, y = rng.randrange(64), rng.randrange(64)
        wrap_rect(d, x, y, x + rng.randrange(4, 9), y + rng.randrange(2, 5), rgb("#8c8478"))
    return im


def tex_casa():
    im = plaster(rgb("#e8dcc0"), 5)
    d = ImageDraw.Draw(im)
    rect(d, 16, 14, 47, 47, rgb("#5a4632"))  # frame
    rect(d, 18, 16, 31, 45, rgb("#2e6a3a"))  # green shutters
    rect(d, 33, 16, 45, 45, rgb("#2e6a3a"))
    for y in range(18, 45, 3):
        rect(d, 19, y, 30, y, rgb("#1e4a28"))
        rect(d, 34, y, 44, y, rgb("#1e4a28"))
    rect(d, 14, 48, 49, 50, rgb("#bcb09a"))  # sill
    return im


def tex_casa_luci():
    im = plaster(rgb("#d8c8a0"), 6)
    d = ImageDraw.Draw(im)
    colors = [rgb("#ff3030"), rgb("#30ff60"), rgb("#ffe040"), rgb("#40a0ff")]
    for k, x in enumerate(range(0, 64, 2)):
        y = 12 + int(5 * math.sin(x / 64 * 2 * math.pi))
        d.point((x, y), fill=INK)
        if x % 8 == 0:
            c = colors[(x // 8) % 4]
            rect(d, x - 1, y + 1, x + 1, y + 3, c)
    # Nativity star painted below
    for i in range(5):
        a = -math.pi / 2 + i * 2 * math.pi / 5
        d.line((32, 40, 32 + 12 * math.cos(a), 40 + 12 * math.sin(a)), fill=GOLD, width=2)
    d.ellipse((28, 36, 36, 44), fill=GOLD)
    return im


def tex_porta():
    im, d = canvas()
    rng = random.Random(7)
    rect(d, 0, 0, 63, 63, WOOD_D)
    for x in range(0, 64, 8):
        c = mul(WOOD, 1 + rng.uniform(-0.1, 0.1))
        rect(d, x + 1, 0, x + 7, 63, c)
        for _ in range(4):
            yy = rng.randrange(64)
            rect(d, x + 2, yy, x + 2, yy + rng.randrange(3, 9), mul(c, 0.8))
    for y in (8, 55):
        rect(d, 0, y, 63, y + 3, rgb("#3a3a40"))
        for x in range(4, 64, 8):
            rect(d, x, y + 1, x + 1, y + 2, STEEL)
    rect(d, 46, 30, 49, 35, rgb("#3a3a40"))  # handle
    return im


def mural(bg, seed, draw):
    im = plaster(rgb("#e4dac4"), seed)
    d = ImageDraw.Draw(im)
    rect(d, 4, 6, 59, 57, bg)
    draw(d)
    return im


def tex_murale1():
    # Folk mural: shepherd petting his sheep under a red sun.
    def draw(d):
        d.ellipse((42, 9, 54, 21), fill=RED)
        rect(d, 4, 48, 59, 57, rgb("#5a8a3a"))
        # shepherd
        rect(d, 12, 26, 23, 50, INK)  # cloak
        rect(d, 13, 50, 15, 54, INK)
        rect(d, 20, 50, 22, 54, INK)
        d.ellipse((13, 16, 22, 26), fill=SKIN)
        rect(d, 12, 14, 23, 18, INK)  # beret
        rect(d, 15, 21, 16, 22, BLACK)
        rect(d, 20, 21, 21, 22, BLACK)
        rect(d, 16, 24, 19, 24, rgb("#8a5a3a"))  # moustache
        rect(d, 23, 30, 31, 33, INK)  # arm reaching out
        rect(d, 31, 31, 34, 34, SKIN)  # hand on the sheep's head
        # sheep, front and centre
        d.ellipse((28, 34, 52, 50), fill=rgb("#c8c2b0"))
        d.ellipse((28, 33, 52, 48), fill=WHITE)
        for x in (31, 36, 44, 49):
            rect(d, x, 48, x + 1, 54, INK)
        d.ellipse((27, 33, 36, 42), fill=INK)  # head under the hand
        rect(d, 29, 37, 30, 37, WHITE)  # closed happy eye
        rect(d, 26, 35, 28, 37, INK)  # ear
    return mural(rgb("#7ab0d8"), 8, draw)


def tex_murale2():
    def draw(d):
        text(d, 9, 8, "VIVA", RED, 3)
        text(d, 12, 29, "IL", INK, 2)
        # Anubis head in profile: tall ears, long snout, gold collar
        d.polygon([(37, 32), (38, 22), (41, 32)], fill=INK)
        d.polygon([(42, 32), (45, 22), (46, 32)], fill=INK)
        rect(d, 36, 31, 46, 42, INK)
        d.polygon([(36, 34), (29, 37), (29, 41), (36, 42)], fill=INK)
        rect(d, 28, 37, 29, 38, BLACK)
        rect(d, 39, 34, 41, 35, EYE)
        rect(d, 36, 42, 46, 43, GOLD_D)
        text(d, 7, 46, "DIO", RED, 2, advance=7)
        text(d, 31, 46, "CANE", RED, 2, advance=7)
    return mural(rgb("#f0be2c"), 9, draw)


def tex_legno():
    im, d = canvas()
    rng = random.Random(10)
    rect(d, 0, 0, 63, 63, rgb("#2a1a0e"))
    for x in range(0, 64, 11):
        c = mul(rgb("#8a6038"), 1 + rng.uniform(-0.12, 0.12))
        rect(d, x + 1, 0, x + 9, 63, c)
        for _ in range(5):
            yy = rng.randrange(64)
            rect(d, x + rng.randrange(2, 8), yy, x + rng.randrange(2, 8), yy + rng.randrange(4, 12), mul(c, 0.78))
        d.ellipse((x + 3, 30, x + 6, 33), fill=mul(c, 0.6))  # knot
    rect(d, 0, 20, 63, 24, rgb("#6a4626"))  # cross beam
    rect(d, 0, 24, 63, 24, rgb("#3a2414"))
    return im


def flr_terra():
    im, d = canvas()
    rng = random.Random(11)
    rect(d, 0, 0, 63, 63, rgb("#6a5640"))
    speckle(d, (0, 0, 64, 64), [rgb("#5a4834"), rgb("#7a6650"), rgb("#4e3e2c")], 0.35, rng)
    for _ in range(9):  # grass tufts
        x, y = rng.randrange(64), rng.randrange(64)
        for k in range(4):
            d.point(((x + k) % 64, (y - (k % 2)) % 64), fill=rgb("#4e6a2a"))
    for _ in range(6):  # pebbles
        x, y = rng.randrange(62), rng.randrange(62)
        rect(d, x, y, x + 1, y + 1, rgb("#9a9488"))
    return im


def flr_paglia():
    im, d = canvas()
    rng = random.Random(12)
    rect(d, 0, 0, 63, 63, rgb("#b08a3a"))
    for _ in range(160):
        x, y = rng.randrange(64), rng.randrange(64)
        dx, dy = rng.choice([(1, 0), (1, 1), (0, 1), (1, -1)])
        c = rng.choice([rgb("#d8b04a"), rgb("#8a6a26"), rgb("#e8c860")])
        for k in range(rng.randrange(3, 7)):
            d.point(((x + dx * k) % 64, (y + dy * k) % 64), fill=c)
    return im


def cel_cielo():
    im, d = canvas()
    rng = random.Random(13)
    rect(d, 0, 0, 63, 63, rgb("#0c1024"))
    speckle(d, (0, 0, 64, 64), [rgb("#121834")], 0.3, rng)
    for _ in range(7):
        x, y = rng.randrange(64), rng.randrange(64)
        d.point((x, y), fill=rgb("#c8d0ff"))
    d.point((40, 20), fill=WHITE)
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        d.point((40 + dx, 20 + dy), fill=rgb("#8890c0"))
    return im


def cel_travi():
    im, d = canvas()
    rect(d, 0, 0, 63, 63, rgb("#1a120a"))
    for y in (4, 36):
        rect(d, 0, y, 63, y + 22, rgb("#5a3a1e"))
        rect(d, 0, y, 63, y + 2, rgb("#7a5230"))
        rect(d, 0, y + 20, 63, y + 22, rgb("#3a2410"))
    rng = random.Random(14)
    speckle(d, (0, 0, 64, 64), [rgb("#2a1a0c")], 0.1, rng)
    return im


def splash():
    """Title screen backdrop at screen size: starry sky, a dark stone wall, dirt ground."""
    im = Image.new("RGBA", (240, 136))
    sky, ground = cel_cielo(), flr_terra()
    wall = Image.blend(tex_pietra(), Image.new("RGBA", (64, 64), rgb("#15110b")), 0.65)
    for x in range(0, 240, 64):
        for y in range(0, 88, 64):
            im.paste(sky, (x, y))
        im.paste(wall, (x, 88))
        im.paste(ground, (x, 112))
    return im

# ---------------------------------------------------------------- enemies


def pecora(frame):
    """Demon sheep, front view. frame: 0/1 walk, 'atk' attack."""
    im, d = canvas()
    bob = 1 if frame == 1 else 0
    atk = frame == "atk"
    wool, wool_d = WHITE, rgb("#c8c2b0")
    # legs
    legs = [(20, 26), (38, 44)] if frame != 1 else [(18, 24), (40, 46)]
    for x0, x1 in legs:
        rect(d, x0, 50, x1 - 2, 63, INK)
        rect(d, x0, 60, x1 - 2, 63, BLACK)
    # body: cloud of wool puffs
    y0 = 26 + bob
    for cx, cy, r in [(32, y0 + 12, 16), (18, y0 + 10, 9), (46, y0 + 10, 9),
                      (24, y0 + 3, 9), (40, y0 + 3, 9), (20, y0 + 18, 8), (44, y0 + 18, 8)]:
        d.ellipse((cx - r, cy - r + 2, cx + r, cy + r + 2), fill=wool_d)
        d.ellipse((cx - r, cy - r, cx + r, cy + r - 2), fill=wool)
    # head (black face, lowered when attacking)
    hy = (26 if atk else 20) + bob
    d.ellipse((23, hy, 41, hy + 20), fill=INK)
    rect(d, 26, hy + 14, 38, hy + 22, INK)
    # curled horns
    for sx in (-1, 1):
        cx = 32 + sx * 13
        d.ellipse((cx - 6, hy - 2, cx + 6, hy + 10), fill=rgb("#c8a46a"))
        d.ellipse((cx - 3, hy + 1, cx + 3, hy + 7), fill=rgb("#8a6a3a"))
    # glowing eyes
    rect(d, 26, hy + 7, 29, hy + 9, EYE)
    rect(d, 35, hy + 7, 38, hy + 9, EYE)
    d.point((27, hy + 8), fill=HALO)
    d.point((36, hy + 8), fill=HALO)
    if atk:  # open mouth with fangs
        rect(d, 27, hy + 15, 37, hy + 21, RED_D)
        for x in (28, 31, 34):
            rect(d, x, hy + 15, x + 1, hy + 17, WHITE)
    else:
        rect(d, 29, hy + 17, 35, hy + 17, BLACK)
    return im


def babbo(frame):
    """Zombie Santa, front view. frame: 0/1 walk, 'atk' attack."""
    im, d = canvas()
    bob = 1 if frame == 1 else 0
    atk = frame == "atk"
    zs, zs_d = rgb("#8ab060"), rgb("#5e8240")
    # legs and boots
    lx = [(22, 29), (35, 42)] if frame != 1 else [(20, 27), (37, 44)]
    for x0, x1 in lx:
        rect(d, x0, 46, x1, 58, RED_D)
        rect(d, x0 - 1, 57, x1 + 1, 63, BLACK)
    # belly
    d.ellipse((14, 24 + bob, 50, 54 + bob), fill=RED)
    d.ellipse((14, 26 + bob, 50, 54 + bob), fill=RED)
    rect(d, 30, 26 + bob, 33, 50 + bob, WHITE)  # fur strip
    rect(d, 15, 40 + bob, 49, 44 + bob, BLACK)  # belt
    rect(d, 28, 39 + bob, 35, 45 + bob, GOLD)
    rect(d, 30, 41 + bob, 33, 43 + bob, BLACK)
    rect(d, 24, 30 + bob, 27, 33 + bob, RED_D)  # blood stain
    # arms: reaching forward when attacking
    if atk:
        rect(d, 8, 26 + bob, 16, 32 + bob, RED)
        rect(d, 48, 26 + bob, 56, 32 + bob, RED)
        rect(d, 4, 24 + bob, 9, 31 + bob, zs)
        rect(d, 55, 24 + bob, 60, 31 + bob, zs)
    else:
        rect(d, 9, 28 + bob, 15, 44 + bob, RED)
        rect(d, 49, 28 + bob, 55, 44 + bob, RED)
        rect(d, 9, 44 + bob, 15, 48 + bob, zs)
        rect(d, 49, 44 + bob, 55, 48 + bob, zs)
    # head
    hy = 6 + bob
    d.ellipse((21, hy + 4, 43, hy + 24), fill=zs)
    rect(d, 21, hy + 16, 43, hy + 18, zs_d)
    # beard
    d.polygon([(19, hy + 16), (45, hy + 16), (40, hy + 30), (32, hy + 34), (24, hy + 30)], fill=WHITE)
    rect(d, 25, hy + 20, 39, hy + 22, rgb("#d8d4cc"))
    # mouth
    if atk:
        rect(d, 27, hy + 17, 37, hy + 23, BLACK)
        rect(d, 28, hy + 17, 36, hy + 18, rgb("#e8e0a0"))
    else:
        rect(d, 28, hy + 18, 36, hy + 19, BLACK)
    # eyes: one hanging
    rect(d, 25, hy + 10, 28, hy + 13, rgb("#f8f4d8"))
    rect(d, 26, hy + 11, 27, hy + 12, EYE)
    rect(d, 35, hy + 12, 38, hy + 14, BLACK)
    rect(d, 37, hy + 15, 37, hy + 17, RED_D)
    # hat
    d.polygon([(20, hy + 7), (44, hy + 7), (38, hy - 4), (50, hy + 2)], fill=RED)
    rect(d, 19, hy + 5, 45, hy + 9, WHITE)
    d.ellipse((48, hy, 54, hy + 6), fill=WHITE)
    return im


def parroco(frame):
    """Possessed priest. frame: 0/1 idle, 'atk' throwing hosts."""
    im, d = canvas()
    bob = 1 if frame == 1 else 0
    atk = frame == "atk"
    cas, cas_l = rgb("#1e1c24"), rgb("#3a3646")
    # cassock (wide bell shape)
    d.polygon([(22, 18 + bob), (42, 18 + bob), (52, 63), (12, 63)], fill=cas)
    rect(d, 31, 22 + bob, 32, 60, cas_l)
    for y in range(26, 60, 5):
        rect(d, 30, y + bob, 33, y + 1 + bob, BLACK)  # buttons
    # purple stole
    rect(d, 24, 20 + bob, 27, 52, rgb("#7a2a9a"))
    rect(d, 36, 20 + bob, 39, 52, rgb("#7a2a9a"))
    rect(d, 24, 48, 27, 51, GOLD)
    rect(d, 36, 48, 39, 51, GOLD)
    # arms
    if atk:
        for sx in (-1, 1):
            hx = 32 + sx * 22
            d.line((32 + sx * 12, 24 + bob, hx, 10 + bob), fill=cas, width=8)
            rect(d, hx - 3, 4 + bob, hx + 3, 9 + bob, SKIN)
            d.ellipse((hx - 6, bob - 2, hx + 6, 6 + bob), fill=WHITE)  # hosts in hand
    else:
        rect(d, 16, 20 + bob, 22, 42 + bob, cas)
        rect(d, 42, 20 + bob, 48, 42 + bob, cas)
        rect(d, 16, 42 + bob, 22, 46 + bob, SKIN)
        rect(d, 42, 42 + bob, 48, 46 + bob, SKIN)
        # upside-down cross held in the right hand
        rect(d, 44, 32 + bob, 46, 56 + bob, GOLD)
        rect(d, 40, 49 + bob, 50, 51 + bob, GOLD)
    # head
    hy = 2 + bob
    d.ellipse((24, hy, 40, hy + 18), fill=SKIN)
    rect(d, 24, hy + 1, 40, hy + 4, rgb("#5a5a5a"))  # thin grey hair
    rect(d, 29, hy + 16, 35, hy + 19, WHITE)  # collar
    rect(d, 27, hy + 7, 30, hy + 9, EYE)
    rect(d, 34, hy + 7, 37, hy + 9, EYE)
    rect(d, 31, hy + 10, 33, hy + 11, SKIN_D)
    if atk:
        rect(d, 28, hy + 12, 36, hy + 15, BLACK)
        rect(d, 30, hy + 15, 34, hy + 17, RED)  # tongue
    else:
        rect(d, 29, hy + 13, 35, hy + 13, BLACK)
    # little horns poking through
    d.polygon([(25, hy + 3), (23, hy - 3), (28, hy + 2)], fill=RED_D)
    d.polygon([(39, hy + 3), (41, hy - 3), (36, hy + 2)], fill=RED_D)
    return im


def demonio(d, cx, top, s):
    """The demon possessing the priest: horned shadow with burning eyes, `s` times 16px wide."""
    shade, rim = rgb("#3a0a14"), RED_D
    w, h = 8 * s, 14 * s
    d.polygon([(cx - w, top + h), (cx - w // 2, top + 4 * s), (cx + w // 2, top + 4 * s), (cx + w, top + h),
               (cx, top + h - 3 * s)], fill=rim)  # wisp tail
    d.ellipse((cx - 4 * s, top + 2 * s, cx + 4 * s, top + 9 * s), fill=shade)
    d.polygon([(cx - 4 * s, top + 4 * s), (cx - 6 * s, top - s), (cx - 2 * s, top + 3 * s)], fill=shade)
    d.polygon([(cx + 4 * s, top + 4 * s), (cx + 6 * s, top - s), (cx + 2 * s, top + 3 * s)], fill=shade)
    rect(d, cx - 3 * s, top + 5 * s, cx - s, top + 5 * s + 1, EYE)
    rect(d, cx + s, top + 5 * s, cx + 3 * s, top + 5 * s + 1, EYE)
    rect(d, cx - s, top + 7 * s, cx + s, top + 8 * s, BLACK)  # scream


def parroco_morte(frame):
    """Exorcism: flash, convulsions, the demon tears out and fades, the priest falls dead."""
    im, d = canvas()
    rng = random.Random(150 + frame)
    smoke = [rgb("#2a1a2e"), rgb("#4a2a5a")]
    if frame <= 2:
        body = tint(parroco("atk"), WHITE, 0.6 if frame == 0 else 0.15 * frame)
        im.alpha_composite(body)
        if frame:
            for i in range(3 + frame * 2):  # black smoke out of his head
                r = rng.randrange(3, 7)
                x, y = 32 + rng.randrange(-8, 9), 6 - i * 3 + rng.randrange(0, 4)
                d.ellipse((x - r, y - r, x + r, y + r), fill=rng.choice(smoke))
        if frame == 2:
            demonio(d, 32, 0, 2)
    elif frame == 3:  # on his knees, the demon screaming above
        im.alpha_composite(tint(parroco(0), WHITE, 0.35).resize((64, 40), Image.NEAREST), (0, 24))
        demonio(d, 32, 0, 2)
        debris(d, rng, (8, 0, 56, 30), smoke + [RED_D], 12)
    elif frame == 4:  # the demon burns away in sulphur, the priest tips over
        im.alpha_composite(parroco(0).rotate(-35, Image.NEAREST, center=(32, 63)))
        debris(d, rng, (6, 0, 58, 28), smoke + [RED_D, HALO, GOLD], 26)
    else:  # dead on the floor, a last wisp leaving
        body = parroco(0)
        bd = ImageDraw.Draw(body)
        for x in (27, 34):  # x eyes
            rect(bd, x, 9, x + 3, 11, SKIN)
            bd.line((x, 9, x + 3, 11), fill=BLACK)
            bd.line((x, 11, x + 3, 9), fill=BLACK)
        body = body.rotate(90, Image.NEAREST, expand=True)
        body = body.crop(body.getbbox())
        im.alpha_composite(body, ((64 - body.width) // 2, 64 - body.height))
        for i in range(3):
            d.ellipse((20 - i, 30 - i * 8, 26 + i, 36 - i * 8), fill=smoke[1])
    return im


def anubi(frame):
    """Anubis with Santa hat, red cape and halo. frame: 0/1 idle, 'atk'."""
    im, d = canvas()
    bob = 1 if frame == 1 else 0
    atk = frame == "atk"
    fur, fur_l = rgb("#1c1a22"), rgb("#3e3a4a")
    # halo behind the head
    d.ellipse((18, bob, 46, 8 + bob), outline=HALO, width=2)
    # red cape behind
    d.polygon([(16, 30 + bob), (48, 30 + bob), (58, 63), (6, 63)], fill=RED_D)
    rect(d, 6, 60, 58, 63, WHITE)
    # legs, gold anklets
    rect(d, 24, 54, 29, 63, fur)
    rect(d, 35, 54, 40, 63, fur)
    rect(d, 23, 59, 30, 61, GOLD)
    rect(d, 34, 59, 41, 61, GOLD)
    # pleated white skirt
    d.polygon([(21, 46 + bob), (43, 46 + bob), (46, 56), (18, 56)], fill=WHITE)
    for x in range(20, 46, 4):
        rect(d, x, 48 + bob, x + 1, 55, GOLD)
    rect(d, 21, 44 + bob, 43, 47 + bob, GOLD)
    # torso and gold collar
    rect(d, 23, 30 + bob, 41, 44 + bob, fur)
    d.ellipse((19, 25 + bob, 45, 37 + bob), fill=GOLD)
    d.ellipse((24, 25 + bob, 40, 32 + bob), fill=fur)
    for x in range(21, 44, 4):
        rect(d, x, 33 + bob, x + 1, 35 + bob, rgb("#2a6ac8"))
    # arms
    if atk:
        for sx in (-1, 1):
            hx = 32 + sx * 22
            d.line((32 + sx * 10, 32 + bob, hx, 14 + bob), fill=fur, width=7)
            rect(d, hx - 4, 14 + bob, hx + 4, 17 + bob, GOLD)
            d.ellipse((hx - 5, 4 + bob, hx + 5, 14 + bob), fill=HALO)  # holy fire
            d.ellipse((hx - 2, 7 + bob, hx + 2, 11 + bob), fill=WHITE)
    else:
        rect(d, 17, 31 + bob, 22, 46 + bob, fur)
        rect(d, 42, 31 + bob, 47, 46 + bob, fur)
        rect(d, 17, 41 + bob, 22, 43 + bob, GOLD)
        rect(d, 42, 41 + bob, 47, 43 + bob, GOLD)
        rect(d, 51, 8 + bob, 53, 63, GOLD_D)  # was-sceptre
        rect(d, 48, 6 + bob, 56, 9 + bob, GOLD)
        rect(d, 47, 44 + bob, 52, 47 + bob, fur)
    # jackal head: tall ears, narrow muzzle
    hy = bob
    d.polygon([(21, hy + 20), (24, hy), (32, hy + 14)], fill=fur_l)  # rim light
    d.polygon([(43, hy + 20), (40, hy), (32, hy + 14)], fill=fur_l)
    d.ellipse((22, hy + 9, 42, hy + 27), fill=fur_l)
    d.polygon([(22, hy + 20), (24, hy + 1), (31, hy + 14)], fill=fur)
    d.polygon([(42, hy + 20), (40, hy + 1), (33, hy + 14)], fill=fur)
    d.polygon([(24, hy + 14), (25, hy + 5), (28, hy + 13)], fill=rgb("#6a2a2a"))
    d.ellipse((23, hy + 10, 41, hy + 26), fill=fur)
    d.polygon([(27, hy + 20), (37, hy + 20), (34, hy + 32), (30, hy + 32)], fill=fur)
    rect(d, 32, hy + 17, 32, hy + 29, fur_l)
    rect(d, 30, hy + 30, 34, hy + 32, BLACK)  # nose
    eye = EYE if atk else GOLD
    rect(d, 26, hy + 16, 29, hy + 17, eye)
    rect(d, 35, hy + 16, 38, hy + 17, eye)
    rect(d, 24, hy + 18, 27, hy + 18, BLACK)  # kohl
    rect(d, 37, hy + 18, 40, hy + 18, BLACK)
    if atk:
        rect(d, 29, hy + 33, 35, hy + 36, RED_D)
        rect(d, 29, hy + 33, 29, hy + 34, WHITE)
        rect(d, 35, hy + 33, 35, hy + 34, WHITE)
    # santa hat flopping over the right ear
    d.polygon([(33, hy + 12), (44, hy + 12), (46, hy + 3), (54, hy + 9)], fill=RED)
    d.polygon([(34, hy + 12), (43, hy + 12), (41, hy + 1), (47, hy + 3)], fill=RED)
    rect(d, 32, hy + 11, 44, hy + 14, WHITE)
    d.ellipse((51, hy + 7, 56, hy + 12), fill=WHITE)
    return im

ASH, ASH_D, SMOKE = rgb("#6a6670"), rgb("#3a3640"), rgb("#9a96a0")


def crack_lines(rng, n):
    """Jagged polylines across Anubis' body, where the holy light breaks through."""
    lines = []
    for _ in range(n):
        x, y = rng.randrange(22, 43), rng.randrange(10, 56)
        pts = [(x, y)]
        for _ in range(rng.randrange(3, 6)):
            x, y = x + rng.randrange(-5, 6), y + rng.randrange(-6, 7)
            pts.append((x, y))
        lines.append(pts)
    return lines


def beams(d, cx, cy, n, length, phase):
    for i in range(n):
        a = phase + i * 2 * math.pi / n
        d.line((cx, cy, cx + length * math.cos(a), cy + length * math.sin(a)), fill=HALO, width=3 if i % 2 else 1)


def ashes(d):
    """What is left of Anubis: an ash mound, his gold collar and the santa hat."""
    d.chord((8, 42, 56, 78), 180, 360, fill=ASH_D)
    d.chord((12, 44, 52, 76), 180, 360, fill=ASH)
    speckle(d, (14, 48, 50, 60), [ASH_D, SMOKE], 0.15, random.Random(90))
    d.ellipse((16, 54, 48, 62), outline=GOLD, width=2)  # collar
    for x in range(19, 46, 5):
        rect(d, x, 58, x + 1, 59, rgb("#2a6ac8"))
    d.polygon([(38, 54), (50, 54), (56, 46), (54, 56)], fill=RED)  # hat
    rect(d, 37, 53, 50, 55, WHITE)
    d.ellipse((54, 43, 58, 47), fill=WHITE)


def anubi_morte(frame):
    """Anubis dies: flash, holy light cracking him open, collapse, burst, smoke, ashes."""
    rng = random.Random(70)
    cracks = crack_lines(rng, 4 + frame * 2)
    im, d = canvas()
    if frame in (2, 3):
        beams(d, 32, 30 if frame == 2 else 44, 12, 40, frame * 0.4)
    if frame <= 3:
        body = tint(anubi(0), WHITE, 0.7) if frame == 0 else tint(anubi(0), HALO, 0.1 * frame)
        bd = ImageDraw.Draw(body)
        for pts in cracks if frame else []:
            if frame >= 2:
                bd.line(pts, fill=HALO, width=3)
            bd.line(pts, fill=WHITE if frame >= 2 else HALO, width=1)
        if frame:
            rect(bd, 26, 16, 29, 17, WHITE)  # eyes burn out
            rect(bd, 35, 16, 38, 17, WHITE)
        if frame == 3:  # collapsing under its own weight
            body = body.resize((64, 42), Image.NEAREST)
            im.alpha_composite(body, (0, 22))
            debris(d, random.Random(71), (8, 10, 56, 30), [rgb("#1c1a22"), GOLD, HALO], 14)
        else:
            im.alpha_composite(body)
    elif frame == 4:  # burst of holy light
        for c, r in [(GOLD, 30), (HALO, 24), (WHITE, 15)]:
            pts = [(32 + r * rng.uniform(0.75, 1.1) * math.cos(a), 40 + r * rng.uniform(0.75, 1.1) * math.sin(a))
                   for a in (i * 2 * math.pi / 16 for i in range(16))]
            d.polygon(pts, fill=c)
        debris(d, rng, (2, 2, 62, 50), [rgb("#1c1a22"), rgb("#3e3a4a"), GOLD, RED_D], 26)
    else:  # smoke clears over the ashes
        ashes(d)
        puffs = 9 if frame == 5 else 4
        for i in range(puffs):
            r = rng.randrange(5, 10) - (frame - 5) * 2
            x, y = 32 + rng.randrange(-14, 15), 48 - i * 5 - (frame - 5) * 8
            d.ellipse((x - r, y - r, x + r, y + r), fill=rng.choice([SMOKE, ASH]))
        for _ in range(10 if frame == 5 else 5):  # embers
            x, y = rng.randrange(10, 54), rng.randrange(6, 52)
            rect(d, x, y, x, y, rng.choice([GOLD, RED, HALO]))
    return im


def portale(frame):
    """Glowing door rising from Anubis' ashes: walk in to end the game."""
    im, d = canvas()
    rng = random.Random(80 + frame)
    glow = [GOLD_D, GOLD, HALO, WHITE]
    for i, inset in enumerate(range(0, 16, 4)):
        c = glow[(i + 3 - frame) % 4] if i else GOLD_D
        d.ellipse((14 + inset, 4 + inset, 50 - inset, 40 - inset), fill=c)
        rect(d, 14 + inset, 22, 50 - inset, 60, c)
    for _ in range(12):  # sparkles
        x, y = rng.randrange(4, 60), rng.randrange(2, 56)
        rect(d, x, y, x, y + 1, WHITE)
        rect(d, x - 1, y, x + 1, y, HALO)
    d.polygon([(x, y - 2) for x, y in STAR], fill=HALO if frame % 2 else WHITE)
    ashes(d)
    return im

# ---------------------------------------------------------------- projectiles, fx


def ostia():
    im, d = canvas()
    d.ellipse((24, 24, 40, 40), fill=rgb("#c8c0a0"))
    d.ellipse((24, 23, 40, 39), fill=rgb("#f8f4e0"))
    rect(d, 31, 26, 32, 36, rgb("#c8a85a"))
    rect(d, 27, 29, 36, 30, rgb("#c8a85a"))
    return im


def stella():
    im, d = canvas()
    for i in range(10):  # tail
        r = 5 - i // 3
        x = 34 + i * 2
        d.ellipse((x - r, 30 - r + i, x + r, 30 + r + i), fill=mix(HALO, RED, i / 10))
    pts = []
    for i in range(10):
        a = -math.pi / 2 + i * math.pi / 5
        r = 10 if i % 2 == 0 else 4
        pts.append((30 + r * math.cos(a), 30 + r * math.sin(a)))
    d.polygon(pts, fill=HALO)
    d.ellipse((27, 27, 33, 33), fill=WHITE)
    return im


def esplosione(frame):
    im, d = canvas()
    rng = random.Random(20 + frame)
    r = 20 if frame == 0 else 28
    for c, f in [(RED_D, 1.0), (RED, 0.85), (rgb("#ff8a1a"), 0.65), (HALO, 0.42), (WHITE, 0.2)]:
        rr = r * f
        pts = []
        for i in range(14):
            a = i * 2 * math.pi / 14
            k = rr * rng.uniform(0.75, 1.1)
            pts.append((32 + k * math.cos(a), 34 + k * math.sin(a)))
        d.polygon(pts, fill=c)
    for _ in range(14):  # tinsel and paper shreds from the gift
        x, y = rng.randrange(4, 60), rng.randrange(4, 60)
        rect(d, x, y, x + 1, y + 1, rng.choice([GOLD, GREEN, RED, WHITE]))
    return im

# ---------------------------------------------------------------- pickups and props


def pacco():
    im, d = canvas()
    rect(d, 14, 30, 50, 63, rgb("#2a8a4a"))
    rect(d, 14, 30, 50, 32, rgb("#3aa85a"))
    rect(d, 46, 32, 50, 63, rgb("#1e6a36"))
    rect(d, 29, 30, 34, 63, RED)
    rect(d, 14, 44, 50, 48, RED)
    d.ellipse((18, 18, 32, 32), fill=RED)
    d.ellipse((31, 18, 45, 32), fill=RED)
    d.ellipse((22, 22, 28, 28), fill=RED_D)
    d.ellipse((35, 22, 41, 28), fill=RED_D)
    rect(d, 28, 24, 35, 31, RED_D)
    # warning label + fuse
    rect(d, 17, 50, 26, 58, WHITE)
    text(d, 18, 52, "T", RED)
    text(d, 22, 52, "N", RED)
    rect(d, 33, 12, 33, 20, INK)
    rect(d, 32, 9, 34, 11, rgb("#ff8a1a"))
    return im


def chiave():
    im, d = canvas()
    d.ellipse((14, 20, 34, 40), fill=GOLD)
    d.ellipse((19, 25, 29, 35), fill=(0, 0, 0, 0))
    rect(d, 22, 29, 26, 31, GOLD_D)  # cross in the bow
    rect(d, 23, 27, 25, 33, GOLD_D)
    rect(d, 34, 28, 54, 32, GOLD)
    rect(d, 46, 32, 49, 39, GOLD)
    rect(d, 51, 32, 54, 37, GOLD)
    rect(d, 34, 32, 54, 32, GOLD_D)
    return im


def seadas():
    im, d = canvas()
    d.ellipse((12, 40, 52, 58), fill=rgb("#e8e4dc"))  # plate
    d.ellipse((14, 42, 50, 56), fill=rgb("#c8c4bc"))
    d.ellipse((16, 36, 48, 52), fill=rgb("#b0701e"))  # fried pastry
    d.ellipse((17, 35, 47, 50), fill=rgb("#d89a3a"))
    for x in range(18, 47, 3):  # crimped edge
        d.point((x, 36 + abs(x - 32) // 6), fill=rgb("#f0c060"))
    d.ellipse((22, 38, 42, 46), fill=rgb("#e8b030"))  # honey
    rect(d, 25, 40, 30, 41, rgb("#fff0a0"))
    rect(d, 36, 46, 37, 50, rgb("#e8b030"))  # drip
    return im


def uscita():
    """Wooden sign pointing to Anubis' stable."""
    im, d = canvas()
    rect(d, 30, 26, 33, 63, WOOD_D)
    d.polygon([(6, 8), (52, 8), (60, 17), (52, 26), (6, 26)], fill=WOOD_L)
    rect(d, 6, 24, 52, 26, WOOD)
    text(d, 9, 11, "STALLA", WHITE)
    text(d, 9, 18, "D'ANUBI", RED)
    return im


STAR = [(32, 0), (34, 4), (38, 4), (35, 7), (36, 11), (32, 8), (28, 11), (29, 7), (26, 4), (30, 4)]
BULBS = [rgb("#ff3030"), rgb("#ffe040"), rgb("#40a0ff"), rgb("#ff60ff")]


def albero(frame):
    im, d = canvas()
    rect(d, 29, 54, 34, 63, WOOD_D)
    for i, (y, w) in enumerate([(8, 6), (18, 11), (30, 16), (42, 21)]):
        d.polygon([(32, y - 8), (32 - w, y + 12), (32 + w, y + 12)], fill=GREEN_D)
        d.polygon([(32, y - 8), (32 - w + 3, y + 10), (32 + w - 3, y + 10)], fill=GREEN)
    rect(d, 22, 63 - 3, 41, 63, RED_D)
    rng = random.Random(30)
    bulbs = [(rng.randrange(20, 44), rng.randrange(14, 52)) for _ in range(14)]
    for i, (x, y) in enumerate(bulbs):
        if abs(x - 32) > (y - 2) * 0.42:
            continue
        on = (i + frame) % 3 != 0
        c = BULBS[(i + frame) % 4] if on else rgb("#3a3a3a")
        rect(d, x, y, x + 1, y + 1, c)
    d.polygon(STAR, fill=HALO if frame % 2 == 0 else GOLD)
    return im


LOGS = [(14, 56), (30, 58), (22, 54)]


def fuoco(frame):
    im, d = canvas()
    for x0, y0 in LOGS:
        rect(d, x0, y0, x0 + 20, y0 + 4, WOOD_D)
    rng = random.Random(40 + frame)
    for c, s in [(RED, 1.0), (rgb("#ff8a1a"), 0.7), (HALO, 0.4)]:
        pts = [(14 + 22 * (1 - s) / 2 + 2, 58)]
        for i in range(7):
            x = 16 + i * 5 * s + (1 - s) * 16
            h = rng.randrange(18, 30) * s
            pts.append((x, 58 - h - (8 if i in (2, 3) else 0)))
            pts.append((x + 2.5 * s, 50 - h * 0.4))
        pts.append((50 - 22 * (1 - s) / 2, 58))
        d.polygon(pts, fill=c)
    for _ in range(3):
        x, y = rng.randrange(20, 44), rng.randrange(10, 30)
        d.point((x, y), fill=HALO)
    return im


def sughera():
    """Cork oak, trunk stripped red at the bottom."""
    im, d = canvas()
    rect(d, 26, 30, 37, 63, rgb("#5a4a3a"))
    rect(d, 26, 46, 37, 63, rgb("#a8401e"))  # stripped cork
    for y in range(32, 46, 3):
        rect(d, 27, y, 36, y, rgb("#3e3228"))
    d.line((30, 34, 14, 22), fill=rgb("#5a4a3a"), width=4)
    d.line((34, 34, 50, 20), fill=rgb("#5a4a3a"), width=4)
    for cx, cy, r in [(32, 14, 16), (14, 20, 11), (50, 18, 11), (22, 8, 10), (42, 8, 10)]:
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=rgb("#2e4a26"))
        d.ellipse((cx - r + 2, cy - r, cx + r - 3, cy + r - 4), fill=rgb("#3e6232"))
    return im


def fico():
    """Prickly pear."""
    im, d = canvas()
    pads = [(32, 50, 10, 13), (20, 34, 8, 10), (44, 32, 8, 11), (32, 22, 7, 9), (14, 20, 6, 8), (50, 16, 6, 8)]
    for cx, cy, rx, ry in pads:
        d.ellipse((cx - rx, cy - ry, cx + rx, cy + ry), fill=rgb("#3a7a3a"))
        d.ellipse((cx - rx + 2, cy - ry + 1, cx + rx - 3, cy + ry - 3), fill=rgb("#4e9a46"))
    rng = random.Random(50)
    speckle(d, (8, 6, 58, 62), [rgb("#d8e0a0")], 0.04, rng)
    for x, y in [(30, 13), (34, 14), (47, 21), (12, 12), (51, 8)]:
        d.ellipse((x - 2, y - 2, x + 2, y + 2), fill=rgb("#e85a2a"))  # fruits
    rect(d, 30, 60, 34, 63, rgb("#5a4a3a"))
    return im


def pecora_morta():
    im, d = canvas()
    d.ellipse((10, 46, 54, 62), fill=rgb("#c8c2b0"))
    d.ellipse((10, 44, 54, 60), fill=WHITE)
    for x in (18, 26, 38, 46):  # legs up
        rect(d, x, 34, x + 2, 48, INK)
    d.ellipse((46, 50, 60, 60), fill=INK)  # head
    rect(d, 52, 53, 54, 53, WHITE)  # x eyes
    rect(d, 53, 52, 53, 54, WHITE)
    d.ellipse((16, 58, 40, 63), fill=RED_D)  # blood pool
    rect(d, 26, 50, 30, 52, RED)
    return im


def statuina():
    """Nativity shepherd figurine, slightly cracked."""
    im, d = canvas()
    rect(d, 20, 58, 44, 63, rgb("#6a5a44"))  # base
    d.polygon([(25, 22), (39, 22), (44, 58), (20, 58)], fill=rgb("#8a5a9a"))
    rect(d, 25, 30, 39, 34, rgb("#e8c860"))
    d.ellipse((26, 8, 38, 22), fill=SKIN)
    rect(d, 25, 6, 39, 10, rgb("#c84a2a"))  # cap
    rect(d, 28, 14, 29, 15, BLACK)
    rect(d, 35, 14, 36, 15, BLACK)
    rect(d, 40, 24, 42, 58, WOOD)  # crook
    d.arc((38, 16, 46, 26), 180, 360, fill=WOOD, width=2)
    d.ellipse((12, 34, 26, 44), fill=WHITE)  # lamb under the arm
    rect(d, 10, 35, 14, 39, INK)
    d.line((30, 22, 34, 34), fill=rgb("#5a3a5a"))  # crack
    return im


def damigiana():
    im, d = canvas()
    d.ellipse((14, 26, 50, 62), fill=rgb("#2a5a2a"))
    d.ellipse((16, 26, 46, 56), fill=rgb("#3a7a3a"))
    rect(d, 28, 14, 36, 28, rgb("#3a7a3a"))
    rect(d, 27, 11, 37, 14, rgb("#a87a4a"))  # cork
    d.ellipse((20, 32, 26, 44), fill=rgb("#7ab07a"))  # reflection
    # wicker
    for y in range(44, 62, 3):
        rect(d, 16, y, 48, y, rgb("#a8844a"))
    rect(d, 24, 36, 40, 44, rgb("#f0e8d0"))
    text(d, 25, 38, "VIN", RED)
    return im


def damigiana_rotta(frame):
    """0: glass bursting in a spray of wine, 1: jagged stump in a puddle."""
    im, d = canvas()
    rng = random.Random(40 + frame)
    wine, wine_d = rgb("#9a1a3a"), rgb("#5a0a20")
    glass = [rgb("#3a7a3a"), rgb("#7ab07a"), rgb("#c8e8c8")]
    d.ellipse((4, 55, 60, 63) if frame else (16, 57, 48, 63), fill=wine_d)  # puddle
    im.alpha_composite(broken(damigiana(), 50 if frame else 44))
    if frame:
        rect(d, 50, 58, 54, 60, rgb("#a87a4a"))  # cork on the floor
        debris(d, rng, (4, 54, 58, 61), glass, 8)
    else:
        for _ in range(14):  # wine spray
            a, k = rng.uniform(-2.9, -0.25), rng.uniform(6, 28)
            x, y, r = 32 + k * math.cos(a), 42 + k * math.sin(a), rng.randrange(1, 4)
            d.ellipse((x - r, y - r, x + r, y + r), fill=rng.choice([wine, wine_d]))
        rect(d, 36, 8, 40, 11, rgb("#a87a4a"))  # cork flying off
        debris(d, rng, (6, 8, 56, 42), glass, 12)
    return im


def mangiatoia():
    """Nativity manger, Anubis' throne."""
    im, d = canvas()
    d.polygon([(6, 34), (58, 34), (50, 54), (14, 54)], fill=WOOD)
    rect(d, 6, 34, 58, 37, WOOD_L)
    for x in (12, 50):
        rect(d, x, 50, x + 3, 63, WOOD_D)
    d.polygon([(14, 63), (19, 52), (24, 63)], fill=WOOD_D)
    d.polygon([(40, 63), (45, 52), (50, 63)], fill=WOOD_D)
    rng = random.Random(60)
    for _ in range(40):  # straw spilling over
        x = rng.randrange(8, 56)
        y = rng.randrange(28, 36)
        d.line((x, y, x + rng.randrange(-3, 4), y + rng.randrange(1, 5)), fill=rng.choice([rgb("#e8c860"), rgb("#c8a040")]))
    d.ellipse((24, 22, 40, 32), fill=rgb("#c8c0b0"))  # empty swaddling
    return im

def broken(im, rim):
    """Clears everything above a jagged break `rim` pixels from the top."""
    px = im.load()
    for x in range(im.width):
        for y in range(rim + abs(x % 6 - 3)):
            px[x, y] = (0, 0, 0, 0)
    return im


def debris(d, rng, box, colors, n):
    """Scatters `n` small shards inside `box`."""
    x0, y0, x1, y1 = box
    for _ in range(n):
        x, y = rng.randrange(x0, x1), rng.randrange(y0, y1)
        d.polygon([(x, y), (x + rng.randrange(2, 5), y + 1), (x + 1, y + rng.randrange(2, 5))],
                  fill=rng.choice(colors))


def albero_rotto(frame):
    """0: tree blown apart, baubles and star flying, 1: trunk stump among needles."""
    im, d = canvas()
    rng = random.Random(50 + frame)
    im.alpha_composite(broken(albero(0), 48 if frame else 40))
    if frame:
        debris(d, rng, (4, 56, 58, 62), [GREEN, GREEN_D], 14)
        debris(d, rng, (8, 57, 56, 62), BULBS, 5)
        d.polygon([(x + 14, y + 52) for x, y in STAR], fill=GOLD)
    else:
        debris(d, rng, (4, 6, 60, 46), [GREEN, GREEN_D], 22)
        debris(d, rng, (6, 8, 58, 44), BULBS, 8)
        d.polygon([(x - 16, y + 2) for x, y in STAR], fill=HALO)
    return im


def mangiatoia_rotta(frame):
    """0: Anubis' manger smashed in splinters and straw, 1: heap of planks."""
    im, d = canvas()
    rng = random.Random(60 + frame)
    wood = [WOOD, WOOD_D, WOOD_L]
    straw = [rgb("#e8c860"), rgb("#c8a040")]
    im.alpha_composite(broken(mangiatoia(), 50 if frame else 44))
    if frame:
        for _ in range(5):  # planks
            x, y = rng.randrange(6, 42), rng.randrange(55, 61)
            rect(d, x, y, x + rng.randrange(10, 18), y + 1, rng.choice(wood))
        debris(d, rng, (6, 54, 58, 62), straw, 16)
    else:
        debris(d, rng, (4, 6, 60, 46), wood, 16)
        debris(d, rng, (4, 6, 60, 46), straw, 16)
        d.ellipse((40, 6, 52, 13), fill=rgb("#c8c0b0"))  # swaddling flung away
    return im

def sughera_rotta(frame):
    """0: crown blown off in a cloud of leaves, 1: stripped stump among leaves."""
    im, d = canvas()
    rng = random.Random(100 + frame)
    leaves = [rgb("#2e4a26"), rgb("#3e6232")]
    im.alpha_composite(broken(sughera(), 50 if frame else 40))
    if frame:
        debris(d, rng, (4, 57, 60, 62), leaves, 16)
    else:
        debris(d, rng, (2, 2, 62, 36), leaves + [rgb("#5a4a3a")], 30)
    return im


def fico_rotto(frame):
    """0: pads and fruits flying off, 1: bottom pad stump among pads and squashed fruits."""
    im, d = canvas()
    rng = random.Random(110 + frame)
    im.alpha_composite(broken(fico(), 52 if frame else 44))
    for _ in range(3 if frame else 6):  # pads
        x, y = rng.randrange(8, 56), rng.randrange(54, 60) if frame else rng.randrange(6, 40)
        rx, ry = rng.randrange(3, 6), rng.randrange(2, 4) if frame else rng.randrange(4, 7)
        d.ellipse((x - rx, y - ry, x + rx, y + ry), fill=rgb("#3a7a3a"))
        d.ellipse((x - rx + 1, y - ry, x + rx - 2, y + ry - 2), fill=rgb("#4e9a46"))
    debris(d, rng, (6, 54, 58, 62) if frame else (4, 4, 60, 44), [rgb("#e85a2a"), rgb("#b8381a")], 8)
    return im


def pecora_morta_rotta(frame):
    """0: the carcass bursts into wool and blood, 1: a pool with tufts and the head."""
    im, d = canvas()
    rng = random.Random(120 + frame)
    d.ellipse((4, 54, 60, 63) if frame else (14, 56, 50, 63), fill=RED_D)
    if not frame:
        im.alpha_composite(broken(pecora_morta(), 52))
        debris(d, rng, (6, 16, 58, 52), [BLOOD, RED, RED_D], 18)
        debris(d, rng, (8, 26, 56, 50), [INK], 4)  # legs
    for _ in range(6 if frame else 10):  # wool tufts
        x, y = rng.randrange(6, 56), rng.randrange(52, 60) if frame else rng.randrange(14, 48)
        d.ellipse((x, y, x + rng.randrange(3, 7), y + rng.randrange(3, 5)), fill=WHITE)
    if frame:
        d.ellipse((40, 52, 52, 61), fill=INK)  # head
        rect(d, 44, 55, 46, 55, WHITE)
        rect(d, 45, 54, 45, 56, WHITE)
        rect(d, 14, 58, 24, 59, WHITE)  # bone
    return im


def statuina_rotta(frame):
    """0: the figurine shatters and its head flies off, 1: base, head and lamb on the floor."""
    im, d = canvas()
    rng = random.Random(130 + frame)
    shards = [rgb("#8a5a9a"), rgb("#e8c860"), SKIN, WHITE]
    im.alpha_composite(broken(statuina(), 52 if frame else 32))
    hx, hy = (6, 52) if frame else (8, 4)
    d.ellipse((hx, hy, hx + 12, hy + 12), fill=SKIN)
    rect(d, hx - 1, hy - 1, hx + 13, hy + 2, rgb("#c84a2a"))  # cap
    rect(d, hx + 3, hy + 6, hx + 4, hy + 7, BLACK)
    if frame:
        d.ellipse((44, 54, 58, 62), fill=WHITE)  # lamb
        rect(d, 54, 55, 58, 58, INK)
    debris(d, rng, (4, 56, 60, 62) if frame else (4, 2, 60, 40), shards, 10 if frame else 18)
    return im


def fuoco_spento(frame):
    """0: shot fire scattering embers and smoke, 1: charred logs still glowing."""
    im, d = canvas()
    rng = random.Random(140 + frame)
    for x0, y0 in LOGS:
        rect(d, x0, y0, x0 + 20, y0 + 4, rgb("#2a1a10") if frame else WOOD_D)
    for i in range(3 if frame else 7):  # smoke
        r = rng.randrange(3, 6) if frame else rng.randrange(5, 10)
        x, y = 32 + rng.randrange(-10, 11), 48 - i * 6
        d.ellipse((x - r, y - r, x + r, y + r), fill=rng.choice([SMOKE, ASH]))
    debris(d, rng, (14, 52, 50, 60) if frame else (4, 4, 60, 54), [RED, rgb("#ff8a1a"), HALO], 6 if frame else 24)
    return im


# ---------------------------------------------------------------- weapon pickups (side view)


def branch(d, p0, p1, w):
    """A shaded wooden limb from p0 to p1."""
    d.line(p0 + p1, fill=WOOD_D, width=w)
    d.line(p0 + p1, fill=WOOD, width=w - 2)
    d.line((p0[0] - 1, p0[1], p1[0] - 1, p1[1]), fill=WOOD_L, width=1)


def rosary(d, p0, p1):
    """A rosary stretched like a rubber band: beads every 3px."""
    n = max(1, int(math.dist(p0, p1) / 3))
    for i in range(n + 1):
        x = round(p0[0] + (p1[0] - p0[0]) * i / n)
        y = round(p0[1] + (p1[1] - p0[1]) * i / n)
        rect(d, x - 1, y - 1, x, y, rgb("#c8c0d0"))
        d.point((x - 1, y - 1), fill=WHITE)


MADONNA = ["0YYY0", "0BSB0", "0BSB0", "BBWBB", "BBWBB", "BWWWB", "BWWWB", "0WWW0", "0GGG0"]


def madonnina(d, cx, cy, s):
    """Tiny Lourdes souvenir Madonna, centred on (cx, cy), pixel size s."""
    colors = {"Y": GOLD, "B": rgb("#2a5cc8"), "S": SKIN, "W": WHITE, "G": rgb("#a8b0c0")}
    x0, y0 = cx - 5 * s // 2, cy - 9 * s // 2
    for j, row in enumerate(MADONNA):
        for i, ch in enumerate(row):
            if ch != "0":
                rect(d, x0 + i * s, y0 + j * s, x0 + i * s + s - 1, y0 + j * s + s - 1, colors[ch])


def pouch(d, cx, cy, r, s=0):
    """Leather pouch, loaded with a Madonnina of pixel size s (0 = empty)."""
    d.ellipse((cx - r, cy - r * 0.7, cx + r, cy + r * 0.7), fill=LEATHER_D)
    d.ellipse((cx - r + 1, cy - r * 0.7, cx + r - 1, cy + r * 0.5), fill=LEATHER)
    if s:
        madonnina(d, cx, cy - 2 * s, s)


def slingshot(d, cx, top, fork_y, bottom, spread, w):
    """Y-shaped fork with leather-wrapped handle; returns the two tip points."""
    tips = ((cx - spread, top), (cx + spread, top))
    for tx, ty in tips:
        branch(d, (cx, fork_y), (tx, ty), w)
        rect(d, tx - w // 2, ty + 2, tx + w // 2, ty + 3, LEATHER_D)  # band ties
    branch(d, (cx, fork_y), (cx, bottom), w + 1)
    for y in range(fork_y + 4, bottom - 2, 3):
        rect(d, cx - w // 2, y, cx + w // 2, y + 1, LEATHER_D)
    d.ellipse((cx - 1, fork_y - 2, cx + 2, fork_y + 1), fill=WOOD_D)  # knot
    return tips


def pk_fionda():
    im, d = canvas()
    tips = slingshot(d, 32, 10, 34, 60, 15, 5)
    for t in tips:
        rosary(d, t, (32, 40))
    pouch(d, 32, 44, 7, 1)
    rect(d, 31, 50, 31, 56, GOLD)  # dangling rosary cross
    rect(d, 29, 52, 33, 52, GOLD)
    return im


def pk_doppietta():
    im, d = canvas()
    rect(d, 4, 26, 44, 29, STEEL_D)
    rect(d, 4, 30, 44, 33, STEEL_D)
    rect(d, 4, 26, 44, 26, STEEL)
    rect(d, 18, 33, 40, 37, WOOD)  # forend
    rect(d, 40, 26, 50, 36, rgb("#3a3a40"))  # action
    d.polygon([(48, 30), (62, 34), (62, 46), (52, 44), (46, 36)], fill=WOOD)
    d.polygon([(48, 30), (62, 34), (62, 36), (48, 32)], fill=WOOD_L)
    rect(d, 44, 37, 46, 40, BLACK)  # triggers
    return im


def inverted_crucifix(d, cx, top, bottom, bar_y, arm, w, glow):
    """Black upside-down crucifix: dog-headed Christ, 666, blood. Returns nothing."""
    h = w // 2
    # red-hot outline, then the black cross
    rect(d, cx - h - 1, top - 1, cx + h + 1, bottom + 1, glow)
    rect(d, cx - arm - 1, bar_y - h - 1, cx + arm + 1, bar_y + h + 1, glow)
    rect(d, cx - h, top, cx + h, bottom, CROSS)
    rect(d, cx - arm, bar_y - h, cx + arm, bar_y + h, CROSS)
    rect(d, cx - h, top, cx - h, bottom, CROSS_L)
    rect(d, cx - arm, bar_y - h, cx + arm, bar_y - h, CROSS_L)
    # 666 engraved on the long end
    for i in range(3):
        text(d, cx - 1, top + 4 + i * 6, "6", glow)
    # body hanging head down: feet up, arms on the bar
    body_top = top + 24
    rect(d, cx - 2, body_top, cx + 2, bar_y - 1, SKIN)
    rect(d, cx - 2, body_top + 6, cx + 2, body_top + 9, WHITE)  # loincloth
    rect(d, cx - arm + 3, bar_y, cx + arm - 3, bar_y + 1, SKIN)
    # jackal head below the bar, ears pointing down, red halo
    hy = bar_y + h + 2
    d.ellipse((cx - 6, hy - 1, cx + 6, hy + 9), outline=RED, width=1)
    rect(d, cx - 3, hy, cx + 3, hy + 5, INK)
    d.polygon([(cx - 3, hy + 5), (cx - 1, hy + 5), (cx - 3, hy + 9)], fill=INK)
    d.polygon([(cx + 3, hy + 5), (cx + 1, hy + 5), (cx + 3, hy + 9)], fill=INK)
    rect(d, cx - 1, hy - 2, cx + 1, hy, INK)  # snout
    d.point((cx - 2, hy + 3), fill=GOLD)
    d.point((cx + 2, hy + 3), fill=GOLD)
    # blood from feet, hands and side, dripping down
    for x, y, n in [(cx, body_top, 0), (cx - arm + 3, bar_y, 5), (cx + arm - 3, bar_y, 7), (cx + 2, body_top + 12, 3)]:
        rect(d, x - 1, y, x, y + 1, BLOOD)
        rect(d, x, y + 2, x, y + 2 + n, BLOOD)


def pk_croce():
    """Upside-down crucifix with a laser emitter on the long end."""
    im, d = canvas()
    inverted_crucifix(d, 32, 10, 58, 44, 13, 5, RED)
    rect(d, 30, 4, 34, 9, rgb("#ff6a2a"))  # emitter
    rect(d, 31, 0, 33, 3, HALO)
    return im


# ---------------------------------------------------------------- first-person weapons (64x128)


def fp_hand(d, x, y, w=20, h=18):
    """A fist seen from behind, gripping something, with the forearm below."""
    rect(d, x + 3, y + h - 2, x + w - 3, 127, rgb("#4a3a2a"))  # sleeve (shepherd jacket)
    rect(d, x + 3, y + h - 2, x + w - 3, y + h + 2, rgb("#3a2c1e"))
    rect(d, x, y, x + w, y + h, SKIN)
    rect(d, x, y + h - 3, x + w, y + h, SKIN_D)
    for k in range(4):
        kx = x + 2 + k * (w - 3) // 4
        rect(d, kx, y + 2, kx + 2, y + 3, SKIN_D)


# Stab: (fist x, fist y, tilt in degrees, blade foreshortening) for idle, wind-up, thrust, recoil.
PATTADA_POSES = [(42, 86, -8, 1.0), (46, 96, -3, 0.95), (36, 70, -5, 0.8), (40, 80, -7, 0.95)]


def fp_pattada(frame):
    """Sardinian pattada held in the fist: ram-horn handle, brass ferrule and a
    myrtle-leaf blade, posed by PATTADA_POSES[frame]. Axis u runs from the fist
    to the tip, v across the blade with the edge on the negative side."""
    im, d = canvas(64, 128)
    x, y, deg, s = PATTADA_POSES[frame]
    sn, cs = math.sin(math.radians(deg)), math.cos(math.radians(deg))

    def at(u, v):
        return (x + u * s * sn + v * cs, y - u * s * cs + v * sn)

    def poly(pts, fill, outline=None):
        d.polygon([at(u, v) for u, v in pts], fill=fill, outline=outline)

    base, length = 17, 46
    ts = [i / 16 for i in range(17)]
    edge = [(base + t * length, -(2.5 * (1 - t) + 4.5 * math.sin(math.pi * t ** 0.8))) for t in ts]
    spine = [(base + t * length, 2.5 * (1 - t) + 2 * math.sin(math.pi * t ** 0.6)) for t in ts]
    bevel = [(u, v * 0.45) for u, v in edge]

    poly([(-20, -4), (0, -4.5), (14, -3.5), (14, 3.5), (0, 4.5), (-20, 4)], HORN, HORN_D)  # ram horn
    poly([(-20, 0.5), (14, 1), (14, 2.5), (-20, 3)], HORN_D)  # dark vein along the horn
    poly([(14, -4.5), (17, -4), (17, 4), (14, 4.5)], GOLD, GOLD_D)  # brass ferrule
    poly(spine + edge[::-1], STEEL, STEEL_D)
    poly(bevel + edge[::-1], STEEL_L)

    if frame == 2:  # speed lines trailing the thrust
        for v in (-10, 8):
            d.line([at(22, v), at(40, v)], fill=STEEL_L)
    if frame == 3:  # it went in
        poly(edge[9:] + bevel[:8:-1], BLOOD)
    fp_hand(d, x - 11, y, 22, 22)
    return im


def fp_fionda(frame):
    """Rosary slingshot shooting Lourdes Madonnas."""
    im, d = canvas(64, 128)
    tips = slingshot(d, 32, 40, 78, 112, 20, 7)
    if frame == 0:  # pulled back, the Madonna right in front of the camera
        for t in tips:
            rosary(d, t, (32, 118))
        fp_hand(d, 22, 96, 20, 18)
        pouch(d, 32, 122, 14, 2)
    else:  # released: the Madonna flies off
        for t in tips:
            rosary(d, t, (32, 34))
        pouch(d, 32, 34, 5)
        madonnina(d, 32, 12, 1)
        for x in (28, 32, 36):
            rect(d, x, 19, x, 24, rgb("#c0bcb4"))  # speed lines
        fp_hand(d, 22, 96, 20, 18)
    return im


def fp_doppietta(frame):
    im, d = canvas(64, 128)
    if frame == 2:  # smoke after the shot
        for cx, cy, r in [(30, 28, 9), (38, 20, 7), (26, 14, 6), (34, 8, 5)]:
            d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(200, 200, 200, 255))
    # side-by-side barrels going up the screen
    rect(d, 24, 36, 31, 96, STEEL_D)
    rect(d, 33, 36, 40, 96, STEEL_D)
    rect(d, 25, 36, 26, 96, STEEL)
    rect(d, 34, 36, 35, 96, STEEL)
    rect(d, 24, 34, 31, 37, BLACK)
    rect(d, 33, 34, 40, 37, BLACK)
    rect(d, 31, 40, 33, 96, rgb("#3a3a40"))  # rib
    rect(d, 31, 36, 33, 37, GOLD)  # bead sight
    rect(d, 20, 72, 44, 96, WOOD)  # forend
    rect(d, 20, 72, 22, 96, WOOD_L)
    rect(d, 22, 96, 42, 104, rgb("#3a3a40"))  # action
    d.polygon([(18, 104), (46, 104), (50, 127), (14, 127)], fill=WOOD_D)
    if frame == 1:  # muzzle flash
        d.polygon([(32, 2), (40, 18), (52, 12), (44, 30), (32, 36), (20, 30), (12, 12), (24, 18)], fill=rgb("#ff8a1a"))
        d.polygon([(32, 12), (37, 22), (32, 32), (27, 22)], fill=HALO)
    fp_hand(d, 8, 76, 16, 16)
    fp_hand(d, 40, 100, 18, 16)
    return im


def fp_croce(frame):
    """Upside-down crucifix held by the short end, hellfire from the feet."""
    im, d = canvas(64, 128)
    if frame:
        d.ellipse((14, 22, 50, 58), fill=rgb("#ff6a2a"))
        rect(d, 26, 0, 38, 40, RED)  # beam
        rect(d, 29, 0, 35, 40, rgb("#ffb040"))
        rect(d, 31, 0, 33, 40, HALO)
    inverted_crucifix(d, 32, 40, 112, 84, 20, 9, HALO if frame else RED)
    rect(d, 29, 34, 35, 39, rgb("#ff6a2a"))  # emitter
    fp_hand(d, 22, 106, 20, 18)
    return im

# ---------------------------------------------------------------- build


ASSETS = {
    # walls
    "wal_pietra": tex_pietra, "wal_nuraghe": tex_nuraghe, "wal_chiesa": tex_chiesa,
    "wal_vetrata": tex_vetrata, "wal_casa": tex_casa, "wal_casa_luci": tex_casa_luci,
    "wal_porta": tex_porta, "wal_murale1": tex_murale1, "wal_murale2": tex_murale2,
    "wal_legno": tex_legno,
    # floors and ceilings
    "flr_terra": flr_terra, "flr_paglia": flr_paglia, "cel_cielo": cel_cielo, "cel_travi": cel_travi,
    "splash": splash,
    # enemies
    "pec_0": lambda: pecora(0), "pec_1": lambda: pecora(1), "pec_atk": lambda: pecora("atk"),
    "pec_hit": lambda: tint(pecora(0), HIT),
    "bab_0": lambda: babbo(0), "bab_1": lambda: babbo(1), "bab_atk": lambda: babbo("atk"),
    "bab_hit": lambda: tint(babbo(0), HIT),
    "par_0": lambda: parroco(0), "par_1": lambda: parroco(1), "par_atk": lambda: parroco("atk"),
    "par_hit": lambda: tint(parroco(0), HIT),
    **{f"par_die_{i}": (lambda i=i: parroco_morte(i)) for i in range(6)},
    "anu_0": lambda: anubi(0), "anu_1": lambda: anubi(1), "anu_atk": lambda: anubi("atk"),
    "anu_hit": lambda: tint(anubi(0), HIT),
    **{f"anu_die_{i}": (lambda i=i: anubi_morte(i)) for i in range(7)},
    **{f"por_{i}": (lambda i=i: portale(i)) for i in range(3)},
    # projectiles and fx
    "prj_ostia": ostia, "prj_stella": stella,
    "exp_0": lambda: esplosione(0), "exp_1": lambda: esplosione(1),
    # pickups and props
    "pacco": pacco, "chiave": chiave, "seadas": seadas, "uscita": uscita,
    "pk_fionda": pk_fionda, "pk_doppietta": pk_doppietta, "pk_croce": pk_croce,
    # decorations
    "alb_0": lambda: albero(0), "alb_1": lambda: albero(1), "alb_2": lambda: albero(2),
    "fuo_0": lambda: fuoco(0), "fuo_1": lambda: fuoco(1), "fuo_2": lambda: fuoco(2),
    "sughera": sughera, "fico": fico, "pecora_morta": pecora_morta,
    "statuina": statuina, "damigiana": damigiana, "mangiatoia": mangiatoia,
    "dam_rot_0": lambda: damigiana_rotta(0), "dam_rot_1": lambda: damigiana_rotta(1),
    "alb_rot_0": lambda: albero_rotto(0), "alb_rot_1": lambda: albero_rotto(1),
    "man_rot_0": lambda: mangiatoia_rotta(0), "man_rot_1": lambda: mangiatoia_rotta(1),
    **{f"{k}_rot_{i}": (lambda f=f, i=i: f(i)) for k, f in [("sug", sughera_rotta), ("fic", fico_rotto),
       ("pem", pecora_morta_rotta), ("sta", statuina_rotta), ("fuo", fuoco_spento)] for i in range(2)},
    # first-person weapons
    "wep_pattada0": lambda: fp_pattada(0), "wep_pattada1": lambda: fp_pattada(1),
    "wep_pattada2": lambda: fp_pattada(2), "wep_pattada3": lambda: fp_pattada(3),
    "wep_fionda0": lambda: fp_fionda(0), "wep_fionda1": lambda: fp_fionda(1),
    "wep_doppietta0": lambda: fp_doppietta(0), "wep_doppietta1": lambda: fp_doppietta(1),
    "wep_doppietta2": lambda: fp_doppietta(2),
    "wep_croce0": lambda: fp_croce(0), "wep_croce1": lambda: fp_croce(1),
}

if __name__ == "__main__":
    for name, fn in ASSETS.items():
        save(fn(), name)
    print(f"{len(ASSETS)} assets written to {OUT}")
