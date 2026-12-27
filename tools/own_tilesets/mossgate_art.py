"""Pixel art for MOSSGATE: glasshouses, the palm house with its dome, the old gate, vines, pots and the merchant's cart.

Drawn in the FireRed style: 16 px grid, dark outline, light from the top left, three or four tones per material.
A map has 376 tiles for all of this. So big things are mirrored in the middle, patterns repeat after one or two blocks, and
growth is drawn once as a piece of its own that lies on the second layer, wherever the glass below it has no gaps.
Palette 7/8  one drawing, two states: 7 tended (white iron, clear glass), 8 left alone (rust, dull glass)
             1 white  2-4 iron, light to dark  5 outline  6-8 glass, light to deep  9-B plants behind the glass  C/D flowers, in 8 the hole and a leaf  E/F bricks
Palette 9    1-4 leaves, light to dark  5 outline  6-8 bark  9/A moss  C/D/E autumn leaves  D/B/E/F wild vine, light to dark
Palette 11   1 white  2-4 stone  5 outline  6-8 clay  9-B wood  C/D green  E red  F yellow
"""
import math, os, random, sys
from canvas import Canvas

# ---------------------------------------------------------------------------------------------------- glasshouses
def foliage(x, y, period, seed, top, count=12):
    """What grows behind a pane: 0 nothing, 1-3 light to dark. Repeats after `period` pixels, so blocks can be shared."""
    r = random.Random(seed); tone = 0; x %= period
    for i in range(count):
        cx, cy, rad = r.uniform(0, period), top + r.uniform(2, 30), r.uniform(5, 9)
        for shift in (-period, 0, period):
            dx, dy = x - cx - shift, y - cy; d = math.hypot(dx, dy * 1.1)
            if d <= rad: tone = 1 if dx + dy * 1.4 < -rad * .55 else 3 if dx + dy * 1.4 > rad * .75 else 2
    return tone

def glasshouse(w, door=None):
    """w blocks wide, 5 high: ridge, two rows of roof, two rows of wall. The top row is what one walks behind."""
    W, H = w * 16, 80; c = Canvas(W, H)
    def inset(y):                                                       # the roof is a barrel: its ends curve in towards the ridge
        t = min(max((y - 8) / 26, 0), 1); return round(9 * (1 - math.sqrt(1 - (1 - t) ** 2)))
    for y in range(8, 50):                                              # roof
        a = inset(y)
        for x in range(a, W - a):
            X = x - 8                                                    # bars start half a block in, so the ends look the same on both sides
            f = foliage(x, y, 32, 5, 24)
            v = (6 if y < 14 else 7 if y < 30 else 8) if not f else {1: 9, 2: 10, 3: 11}[f]
            if y < 24 and f: v = 7
            glint = (x + y) % 32
            if glint in (3, 4, 5, 6) and y > 12: v = {7: 6, 8: 7, 9: 6, 10: 9, 11: 10, 6: 1}.get(v, v)
            if glint in (9,) and y > 12: v = {7: 6, 8: 7, 9: 6, 10: 9, 11: 10}.get(v, v)
            if x % 8 == 0: v = 2 if y < 30 else 3
            if x % 8 == 1: v = {6: 7, 7: 8, 9: 10, 10: 11}.get(v, v)
            if y in (22, 36): v = 3
            if y in (23, 37): v = {6: 7, 7: 8, 9: 10, 10: 11}.get(v, v)
            c.g[y][x] = v
        c.g[y][a] = c.g[y][W - 1 - a] = 5
        if a + 1 < W: c.g[y][a + 1] = 2; c.g[y][W - 2 - a] = 4
    ends(c, 8, 80)
    a = inset(8); c.rect(a, 5, W - 1 - a, 5, 5); c.rect(a, 6, W - 1 - a, 6, 1); c.rect(a, 7, W - 1 - a, 7, 3); c.rect(a, 8, W - 1 - a, 8, 4); c.dots(5, (a - 1, 6), (a - 1, 7), (W - a, 6), (W - a, 7))
    for x in range(8, W - 7, 8):                                        # cresting on the ridge
        c.text(x - 2, 1, "..5.. .525. 52.25 .525.") if (x // 8) % 2 else c.text(x - 1, 3, ".5. 525")
    c.rect(0, 48, W - 1, 48, 1); c.rect(0, 49, W - 1, 50, 2); c.rect(0, 51, W - 1, 51, 4); c.rect(0, 52, W - 1, 52, 5); c.rect(0, 47, W - 1, 47, 5)          # gutter
    for y in range(48, 52): c.g[y][0] = c.g[y][W - 1] = 5
    for y in range(53, 72):                                             # wall
        for x in range(W):
            f = foliage(x, y, 16, 4, 50, 6); v = {0: 7, 1: 9, 2: 10, 3: 11}[f]
            if y < 56: v = {7: 8, 9: 10, 10: 11}.get(v, v)
            glint = (x + y) % 16
            if glint in (2, 3, 4) and y > 55: v = {7: 6, 8: 7, 9: 6, 10: 9, 11: 10}.get(v, v)
            m = x % 16
            if m in (0, 15): v = 2 if m == 0 else 4
            if m == 8: v = 3
            if y == 63: v = 3
            c.g[y][x] = v
    c.rect(0, 72, W - 1, 72, 5); c.rect(0, 73, W - 1, 73, 1); c.rect(0, 74, W - 1, 78, 14); c.rect(0, 76, W - 1, 76, 15); c.rect(0, 79, W - 1, 79, 5)
    for x in range(W):
        if x % 8 == 3: c.g[74][x] = c.g[75][x] = 15
        if x % 8 == 7: c.g[77][x] = c.g[78][x] = 15
    for y in range(53, 80): c.g[y][0] = c.g[y][W - 1] = 5
    for y in range(53, 72): c.g[y][1] = 2
    ends(c, 48, 80)
    if door is not None: c = put(c, glass_door(), door * 16, 48)
    return c.rows()

def ends(c, y0, y1):
    """The last 8 pixels on the right become the mirrored first ones."""
    for y in range(y0, y1):
        for x in range(8): c.g[y][c.w - 1 - x] = c.g[y][x]
def mirrored(c):
    """The right half becomes the mirrored left half."""
    for r in c.g: r[c.w // 2 :] = r[: c.w // 2][::-1]
    return c
def flip(g): return [tuple(r[::-1]) for r in g]
def put(c, g, x0, y0):
    for y, r in enumerate(g):
        for x, v in enumerate(r):
            if v and 0 <= y0 + y < c.h and 0 <= x0 + x < c.w: c.g[y0 + y][x0 + x] = v
    return c

def glass_door(moment=0, half=False):
    """16 x 32, the lower half is the door block. moment 1 and 2: opening; half: only just moving."""
    c = Canvas(16, 32); c.rect(0, 0, 15, 31, 5); c.rect(1, 1, 14, 1, 1); c.rect(1, 2, 14, 3, 2); c.rect(1, 4, 14, 4, 4)
    c.text(5, 0, "..55.. .5115. 511D25 .5225. ..55..")                         # a small lamp over the door
    c.rect(1, 5, 1, 31, 2); c.rect(14, 5, 14, 31, 4); c.rect(2, 5, 13, 31, 5)
    for x0, x1 in ((2, 7), (8, 13)):
        c.rect(x0, 6, x1, 30, 3); c.rect(x0, 6, x0, 30, 2); c.rect(x1, 6, x1, 30, 4)
        for y0, y1 in ((8, 15), (18, 24)):
            c.rect(x0 + 1, y0, x1 - 1, y1, 7)
            for y in range(y0, y1 + 1):
                for x in range(x0 + 1, x1):
                    if (x + y) % 7 in (0, 1): c.g[y][x] = 6
        c.rect(x0 + 1, 27, x1 - 1, 29, 2)
    c.rect(7, 6, 7, 30, 4); c.rect(8, 6, 8, 30, 2); c.dots(13, (6, 20), (6, 21), (9, 20), (9, 21)); c.rect(2, 31, 13, 31, 4)
    if moment:                                                           # both leaves slide into the wall
        w = 1 if half else (0, 3, 6)[moment]; g = [list(r) for r in c.g]
        for y in range(6, 31):
            for x in range(2, 8): c.g[y][x] = g[y][x + w] if x + w < 8 else 11 if y > 14 else 10
            for x in range(8, 14): c.g[y][x] = g[y][x - w] if x - w > 7 else 11 if y > 14 else 10
    return c.rows()

def palmhouse(door=4):
    """9 blocks wide, 8 high: two wings, a dome on a drum in the middle, the way in below it."""
    W, H, cx = 144, 128, 72; c = put(Canvas(W, H), glasshouse(9), 0, 48); R, base, high = 39.5, 68, 52
    def palm(x, y, x0, y0, L):
        """Fronds of one palm: 0 nothing, 1-3 light to dark."""
        best = 0
        for k, a in enumerate((168, 140, 112, 84, 58, 30, 8)):
            a = math.radians(a)
            for i in range(0, 25):
                s = i / 24; px, py = x0 + L * math.cos(a) * s, y0 - L * .75 * math.sin(a) * s + L * .55 * s * s; w = 3.6 * math.sin(math.pi * min(1, s * .85 + .12))
                d = abs(x - px); e = y - py
                if d < 1.2 and -1 <= e <= w: best = max(best, 1 if e < .7 else 2 if e < w * .6 else 3)
        return best
    def behind(x, y):
        f = palm(x, y, 56, 46, 26) or palm(x, y, 72, 34, 22)
        if not f and (abs(x - 56 - (y - 46) * .06) < 1.6 and y > 46 or abs(x - 71.5) < 1.6 and y > 34): f = 3
        return f or (foliage(x, y, 400, 3, 70, 60) if y > 72 else 0)
    # drum
    for y in range(66, 96):
        for x in range(cx - 40, cx + 40):
            u = (x - cx + .5) / 40; f = behind(x, y); v = {0: 6 if u < -.55 else 7 if u < .35 else 8, 1: 9, 2: 10, 3: 11}[f]
            if (x + y) % 32 in (3, 4, 5): v = {7: 6, 8: 7, 9: 6, 10: 9, 11: 10, 6: 1}.get(v, v)
            c.g[y][x] = v
    for k in range(-4, 5):
        x = round(cx - .5 + 39.5 * math.sin(math.radians(k * 21)))
        for y in range(66, 96): c.g[y][min(x, 111)] = 2 if k < 2 else 3
    c.rect(32, 66, 111, 66, 5); c.rect(32, 67, 111, 67, 1); c.rect(32, 68, 111, 69, 2); c.rect(32, 70, 111, 70, 4)
    for y in range(66, 96): c.g[y][32] = c.g[y][111] = 5
    # dome
    def half(y): t = (base - y) / high; return R * math.sqrt(max(0, 1 - max(t, 0) ** 2.25)) if t <= 1 else 0
    for y in range(base - high, 67):
        hw = half(y); t = (base - y) / high
        if hw < 1: continue
        for x in range(round(cx - .5 - hw), round(cx - .5 + hw) + 1):
            u = (x - cx + .5) / hw; u = max(-1, min(1, u)); a = math.degrees(math.asin(u)); f = behind(x, y); shade = -u * .7 + t * .75 - .25
            v = 6 if shade > .42 else 7 if shade > -.12 else 8
            if f and t < .8: v = {1: 9, 2: 10, 3: 11}[f]
            if -44 < a < -21 and .22 < t < .86: v = {6: 1, 7: 6, 8: 7, 9: 6, 10: 9, 11: 10}.get(v, v)                    # one gore catches the sky
            elif (x + y) % 32 in (3, 4, 5) and t < .7: v = {7: 6, 8: 7, 9: 6, 10: 9, 11: 10}.get(v, v)
            for k in range(-3, 4):
                if abs(x - (cx - .5 + hw * math.sin(math.radians(k * 26)))) < .55: v = 2 if k < 2 else 3
            for tr in (.28, .56, .8):
                if abs(y - (base - high * tr + 4.2 * math.cos(math.radians(a)) * (1 - tr) - 2)) < .5: v = 3
            c.g[y][x] = v
        l, q = round(cx - .5 - hw), round(cx - .5 + hw); c.g[y][l] = c.g[y][q] = 5
    prev = None
    for y in range(base - high, 67):                                    # closed outline, also where the curve is flat
        hw = half(y); l, q = round(cx - .5 - hw), round(cx - .5 + hw)
        if prev:
            for x in range(l, prev[0]): c.g[y][x] = 5
            for x in range(prev[1] + 1, q + 1): c.g[y][x] = 5
        else: c.rect(l, y, q, y, 5)
        prev = (l, q)
    # lantern on top
    c.text(cx - 9, 0, """........11........ ........55........ .......5115....... .......5D25....... ........55........ ......551255...... ....5512222455.... ...511222222445... ...555555555555...
        ....56756785...... ....56756785......""".replace("....56756785......", "....5162727845...."))
    c.rect(cx - 5, 9, cx + 4, 15, 5)
    for x, v in zip(range(cx - 4, cx + 4), (6, 7, 2, 7, 7, 3, 8, 8)): c.rect(x, 9, x, 14, v)
    c.rect(cx - 7, 15, cx + 6, 15, 5); c.rect(cx - 6, 16, cx + 5, 16, 1); c.rect(cx - 7, 17, cx + 6, 17, 2)
    # way in: a gable with the emblem, carried by two posts
    for i in range(15):
        l = 70 - i * 2 + 2; c.rect(l - 2, 82 + i, 145 - l, 82 + i, 5); c.rect(l, 82 + i, 143 - l, 82 + i, 2 if i > 2 else 1)
        if i > 1: c.rect(l, 82 + i, l + 1, 82 + i, 1); c.rect(142 - l, 82 + i, 143 - l, 82 + i, 3)
    c.rect(42, 97, 101, 97, 1); c.rect(42, 98, 101, 99, 2); c.rect(42, 100, 101, 100, 4); c.rect(41, 96, 102, 96, 5); c.rect(41, 101, 102, 101, 5); c.rect(41, 97, 41, 100, 5); c.rect(102, 97, 102, 100, 5)
    c.text(67, 86, "...5555... .5CCCC15.. 5CCC1CCC5. 5CC5555CC5 555511555. 5115115115 .51111115. ..555555..".replace("555511555.", "5555115555"))
    for x0 in (48, 88):
        c.rect(x0, 102, x0 + 7, 127, 5); c.rect(x0 + 1, 102, x0 + 6, 126, 2); c.rect(x0 + 1, 102, x0 + 2, 126, 1); c.rect(x0 + 6, 102, x0 + 6, 126, 4); c.rect(x0 + 1, 123, x0 + 6, 126, 3); c.rect(x0 + 1, 123, x0 + 5, 123, 1)
    return put(mirrored(c), glass_door(), door * 16, 96).rows()

# ---------------------------------------------------------------------------------------------------- the old gate
def gate():
    """6 blocks wide, 5 high. Two stone piers with an arch; the two middle columns are the road."""
    c = Canvas(96, 80)
    for n, y in enumerate(range(24, 72, 8)):                                                                                                                       # pier, 16 x 16 pattern
        c.rect(0, y, 31, y + 7, 3); c.rect(0, y, 31, y, 2); c.rect(0, y + 7, 31, y + 7, 4)
        for x in range(4 if n % 2 else 12, 32, 16): c.rect(x, y, x, y + 7, 4); c.rect(x + 1, y, x + 1, y + 6, 2)
    c.rect(0, 24, 0, 79, 5); c.rect(1, 24, 1, 71, 2); c.rect(31, 24, 31, 79, 5); c.rect(29, 24, 30, 71, 4)
    c.rect(0, 70, 31, 70, 5); c.rect(1, 71, 30, 72, 1); c.rect(1, 73, 30, 77, 3); c.rect(1, 77, 30, 78, 4); c.rect(0, 79, 31, 79, 5)                                  # foot
    c.rect(0, 14, 47, 27, 5)                                                                                                                                       # beam
    for x in range(1, 48, 16): c.rect(x, 15, x + 14, 26, 3); c.rect(x, 15, x + 14, 16, 2); c.rect(x, 25, x + 14, 26, 4); c.rect(x + 14, 16, x + 14, 26, 4); c.rect(x, 16, x, 25, 2)
    c.rect(0, 9, 47, 14, 5); c.rect(1, 10, 47, 11, 1); c.rect(1, 12, 47, 13, 2)                                                                                     # cover stones
    c.rect(8, 0, 23, 9, 5); c.rect(9, 1, 22, 8, 3); c.rect(9, 1, 22, 2, 1); c.rect(9, 3, 10, 8, 2); c.rect(21, 3, 22, 8, 4)                                         # cap
    for y in range(27, 44):                                                                                                                                       # round arch under the beam
        d = 16 * math.sqrt(max(0, 1 - ((43 - y) / 16) ** 2))
        for x in range(32, 48):
            if abs(x - 47.5) > d: c.g[y][x] = 5 if abs(x - 47.5) < d + 1.6 else 3 if (x + y) % 9 else 4
    c.rect(41, 13, 47, 30, 5); c.rect(42, 14, 47, 28, 2); c.rect(42, 14, 47, 14, 1); mirrored(c)
    c.text(43, 17, "....CC.. ..CCDC.. .CDDCD.. .CDCDD.. ..DDD... ...5.... ...5...."); return c.rows()                                                              # keystone with a leaf
def pad(n):
    """Moss that has settled on a ledge, 32 x 16, with a shoot hanging down."""
    c = Canvas(32, 16); q = random.Random(n + 3); d = 0
    for x in range(1, 31):
        d = max(0, min(5, d + q.choice((-1, 0, 0, 1, 1)))) if 3 < x < 28 else min(x - 1, 30 - x)
        for i in range(d + 2): c.g[i][x] = 9 if i == 0 or (i == 1 and q.random() < .6) else 10 if i <= d else 5 if d > 1 else 10
    tendril(c, 8 + n * 12, 3, 10, n + 1); return c.rows()
def gate_moss():
    """Second layer of the gate."""
    c = Canvas(96, 80); put(c, pad(0), 0, 24); put(c, pad(1), 56, 8); put(c, pad(1), 0, 72); put(c, flip(pad(0)), 64, 24); put(c, vine(24), 72, 32); put(c, vine(16), 16, 32); return c.rows()
def wall():
    """One block of the wall that runs from the gate into the wood, repeats sideways."""
    c = Canvas(16, 16); c.rect(0, 1, 15, 1, 5); c.rect(0, 2, 15, 3, 1); c.rect(0, 4, 15, 5, 2); c.rect(0, 6, 15, 6, 5); c.rect(0, 7, 15, 14, 3); c.rect(0, 7, 15, 7, 2); c.rect(0, 10, 15, 10, 4); c.rect(0, 11, 15, 11, 2); c.rect(0, 14, 15, 14, 4); c.rect(0, 15, 15, 15, 5)
    c.rect(4, 7, 4, 10, 4); c.rect(12, 11, 12, 14, 4); c.rect(7, 2, 7, 5, 4); return c.rows()

# ---------------------------------------------------------------------------------------------------- vines and roots
LEAVES = ("12. 233 .34", ".21 332 43.", "12 34", "21 43", ".2. 233 .4.")
def leaf(c, x, y, k, autumn=0):
    for j, r in enumerate(LEAVES[k % len(LEAVES)].split()):
        for i, v in enumerate(r):
            if v != "." and 0 <= y + j < c.h and 0 <= x + i < c.w: c.g[y + j][x + i] = {0: int(v), 1: {1: 12, 2: 12, 3: 13, 4: 14}[int(v)]}[autumn]
def tendril(c, x, y, n, seed, autumn=0):
    """A hanging shoot with leaves on both sides."""
    r = random.Random(seed)
    for i in range(n):
        if 0 <= y + i < c.h and 0 <= x < c.w: c.g[y + i][x] = 4
        if i % 4 == 1: leaf(c, x + (1 if (i // 4) % 2 else -3), y + i, r.randrange(5), autumn if r.random() < .8 else 0)
        if r.random() < .3: x += r.choice((-1, 1))
    leaf(c, x - 1, y + n - 1, r.randrange(5), autumn)

def vine(n):
    """8 pixels wide, n high: a shoot that hangs from the gutter."""
    c = Canvas(8, n); tendril(c, 3, 0, n - 3, 4); return c.rows()
CLUMPS = ((32, 9, 12, 8), (20, 13, 10, 7), (11, 20, 9, 7), (26, 19, 12, 8), (5, 28, 6, 6), (17, 27, 12, 8), (32, 27, 11, 8), (10, 35, 9, 7), (24, 36, 12, 8), (32, 41, 9, 5), (17, 41, 7, 5))
def crown(autumn):
    """64 x 48: top of a broad tree, mirrored in the middle. autumn: how far down the colour has got (0 none, 1 all)."""
    c = Canvas(64, 48)
    for n, (x0, y0, a, b) in enumerate(CLUMPS):
        for y in range(48):
            for x in range(32):
                dx, dy = (x + .5 - x0) / a, (y + .5 - y0) / b; w = math.atan2(dy, dx); d = math.hypot(dx, dy) * (1 + .07 * math.cos(w * 7 + n))                 # an edge like leaves
                if d > 1: continue
                l = dx * .4 + dy + ((x * 7 + y * 13) % 5 - 2) * .06; v = 1 if l < -.66 else 2 if l < -.2 else 3 if l < .42 and d < .9 else 4
                if d > .86 and dy > .1: v = 5                                                                                                                 # shade that parts the clumps
                if v < 4 and (x * 5 + y * 3) % 17 == 0: v += 1
                if y / 48 + ((x * 11 + y * 5) % 9 - 4) * .03 < autumn: v = {1: 12, 2: 12, 3: 13, 4: 14, 5: 15}[v]
                c.g[y][x] = v
    mirrored(c); seen = [row[:] for row in c.g]
    for y in range(c.h):
        for x in range(c.w):
            if not seen[y][x] and any(0 <= x + a < c.w and 0 <= y + b < c.h and seen[y + b][x + a] for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))): c.g[y][x] = 5
    return c.rows()
VINE_TONES = ((2, 3, 4, 5), (2, 3, 4, 4), (1, 3, 3, 4), (12, 13, 3, 4), (12, 13, 11, 14), (13, 11, 14, 15), (11, 11, 14, 15))      # from green at the root to red at the tip
def ivy(c, path, seed, red=1.0, size=5.5):
    """Wild vine along a path from the ground upwards, its leaves laid like shingles. red: how much of it has turned."""
    r = random.Random(seed); area = {}; total = sum(math.dist(p, q) for p, q in zip(path, path[1:])); run = 0
    for p, q in zip(path, path[1:]):
        n = max(1, round(math.dist(p, q)))
        for i in range(n):
            s = i / n; k = (run + math.dist(p, q) * s) / total; w = size * (1.2 - .6 * k) * (1 + .3 * math.sin((run + i) * .38 + seed)); x0, y0 = p[0] + (q[0] - p[0]) * s, p[1] + (q[1] - p[1]) * s
            for y in range(int(y0 - w), int(y0 + w) + 1):
                for x in range(int(x0 - w), int(x0 + w) + 1):
                    if math.hypot(x - x0, y - y0) <= w: area[x, y] = max(area.get((x, y), 0), k)
        run += math.dist(p, q)
    done = {}
    shapes = (("..12.", ".1223", "12233", ".2334", "..34."), (".12..", "1223.", "12233", "2334.", ".34.."), (".12.", "1223", "2233", "2334", ".34."), (".121.", "12223", "22333", ".234.", "..4.."))
    for row, y in enumerate(range(min(y for _, y in area) // 4 * 4, max(y for _, y in area) + 1, 4)):                                                        # every row covers the feet of the one above
        for x in range(min(x for x, _ in area) // 5 * 5 + (row % 2) * 3 - 5, max(x for x, _ in area) + 1, 5):
            x1, y1 = x + r.randrange(-1, 2), y + r.randrange(-1, 2)
            if (x1 + 2, y1 + 2) not in area: continue
            k = area[x1 + 2, y1 + 2] * red * 1.1 + r.uniform(-.12, .12); tone = VINE_TONES[max(0, min(len(VINE_TONES) - 1, int(k * len(VINE_TONES))))]
            for j, line in enumerate(r.choice(shapes)):
                for i, v in enumerate(line):
                    if v != ".": done[x1 + i, y1 + j] = tone[int(v) - 1]
    for x, y in done:
        for a, b in ((1, 0), (0, 1), (-1, 0), (0, -1)):
            if (x + a, y + b) not in done and 0 <= x + a < c.w and 0 <= y + b < c.h: c.g[y + b][x + a] = 5
    for (x, y), v in done.items():
        if 0 <= x < c.w and 0 <= y < c.h: c.g[y][x] = v
def root(c, points, width):
    """A root as a thick line through the points, thinner towards its end."""
    segs = []; total = sum(math.dist(a, b) for a, b in zip(points, points[1:])); run = 0
    for a, b in zip(points, points[1:]):
        n = max(1, int(math.dist(a, b) * 2))
        for i in range(n): s = i / n; segs.append((a[0] + (b[0] - a[0]) * s, a[1] + (b[1] - a[1]) * s, max(.8, width * (1 - .75 * (run + math.dist(a, b) * s) / total))))
        run += math.dist(a, b)
    for grow, pick in ((1.1, lambda d: 5), (0, lambda d: 6 if d < -.25 else 7 if d < .45 else 8)):
        for x0, y0, w in segs:
            for y in range(int(y0 - w - 2), int(y0 + w + 3)):
                for x in range(int(x0 - w - 2), int(x0 + w + 3)):
                    if 0 <= x < c.w and 0 <= y < c.h and math.hypot(x + .5 - x0, y + .5 - y0) <= w + grow: c.g[y][x] = pick((y + .5 - y0 + (x + .5 - x0) * .4) / max(w, 1)) if grow or (x * 3 + y * 5) % 19 else 8

def hole(c, cx, cy, rx, ry, seed):
    """Broken panes: the dark inside with splinters of glass around the edge."""
    r = random.Random(seed); edge = [r.uniform(.72, 1.12) for _ in range(12)]
    for y in range(int(cy - ry - 2), int(cy + ry + 3)):
        for x in range(int(cx - rx - 2), int(cx + rx + 3)):
            if not (0 <= x < c.w and 0 <= y < c.h) or c.g[y][x] in (0, 5): continue
            a = (math.atan2(y - cy, x - cx) / math.tau * 12) % 12; q = edge[int(a)] * (1 - a % 1) + edge[(int(a) + 1) % 12] * (a % 1); d = math.hypot((x - cx) / rx, (y - cy) / ry)
            if d < q * .9: c.g[y][x] = 12 if (y - cy) < ry * .35 or (x + y) % 5 else 11
            elif d < q: c.g[y][x] = 1
    return c

def trunk():
    """16 x 48: a trunk in front of the wall, with its foot."""
    c = Canvas(16, 48)
    for y in range(48):
        w = 4 + (y > 36) + (y > 42) + (y > 45); m = 8 + (0, 0, 1, 1, 1, 0)[y // 8]
        for x in range(16):
            d = x - m + .5
            if abs(d) < w: c.g[y][x] = 5 if abs(d) > w - 1 else 6 if d < -w * .45 and (y * 7 + x) % 11 > 2 else 7 if d < w * .25 else 8
            if abs(d) < w - 1.5 and (x * 3 + y // 5 * 7) % 8 == 1: c.g[y][x] = 8
    return c.rows()
def ivy_high():
    """32 x 64: wild vine that has reached the roof. Green at the ground, red at the tip."""
    c = Canvas(32, 64); ivy(c, [(9, 62), (11, 44), (9, 30), (17, 16), (25, 10)], 2, 1, 8.5); ivy(c, [(22, 62), (23, 52), (20, 42)], 5, .5, 6); ivy(c, [(12, 34), (20, 29), (27, 30)], 3, 1, 4.5); return c.rows()
def ivy_low():
    """32 x 32: young vine at the foot of a wall."""
    c = Canvas(32, 32); ivy(c, [(9, 30), (10, 18), (7, 8)], 7, .55, 7); ivy(c, [(22, 30), (20, 22)], 9, .3, 5.5); return c.rows()
def claw():
    """80 x 32: roots that have come out of a doorway, mirrored in the middle."""
    c = Canvas(80, 32); c.rect(28, 5, 39, 30, 5)
    for pts, w in (([(39, 9), (18, 17), (2, 31)], 3.6), ([(40, 11), (28, 18), (15, 31)], 4.4), ([(40, 12), (34, 21), (27, 31)], 4.6), ([(41, 14), (39, 31)], 3.4)): root(c, pts, w)
    for y in range(5, 17):
        for x in range(34, 40): c.g[y][x] = 5 if x == 34 else 6 if x == 35 and y % 5 else 8 if (x * 3 + y // 4 * 5) % 7 == 1 else 7
    c.rect(28, 0, 39, 4, 0); mirrored(c); return c.rows()
def wild(kind):
    """Three glasshouses that nobody tends. Returns (house, growth): two drawings of the same size for two layers.
    6 x 7 blocks, the house stands in the lower five rows and leaves the first column free; growth may reach over it."""
    h = put(Canvas(96, 112), glasshouse(5, None if kind == 2 else 2), 16, 32); g = Canvas(96, 112)
    if kind == 0: hole(h, 34, 66, 13, 9, 4); put(g, trunk(), 24, 64); put(g, crown(.6), 0, 16); put(g, flip(ivy_low()), 64, 80); put(g, vine(24), 72, 48)              # a tree has gone through the roof and leans over the side
    if kind == 1: hole(h, 40, 60, 7, 6, 3); put(g, flip(ivy_high()), 64, 48); put(g, ivy_low(), 16, 80); put(g, vine(16), 48, 48)                                       # red vine up to the ridge
    if kind == 2: hole(h, 72, 60, 7, 6, 3); put(g, claw(), 16, 80); put(g, vine(24), 24, 48); put(g, vine(16), 32, 48); put(g, vine(24), 56, 48)                         # roots have taken the door
    return h.rows(), g.rows()
def palm_growth():
    """Second layer for the palm house (9 x 8): it is used every day, but nobody cuts anything back."""
    g = Canvas(144, 128); put(g, ivy_high(), 0, 64); put(g, flip(ivy_low()), 112, 96); put(g, vine(24), 120, 72); put(g, vine(16), 40, 72); put(g, vine(16), 104, 72); return g.rows()

def moss():
    """Moss and grass between the cobbles, 16 x 16."""
    c = Canvas(16, 16); r = random.Random(20)
    for x, y, w in ((2, 3, 5), (9, 9, 5), (3, 12, 3)):
        for i in range(w): c.g[y][x + i] = 9; c.g[y + 1][x + i] = 10 if r.random() < .8 else 9; c.g[y + (i % 2) * 2][x + i] = 2 if i % 3 else 3
        c.g[y + 2][x + w // 2] = 10
    return c.rows()
def roots():
    """32 x 16: a flat root across the ground."""
    c = Canvas(32, 16); root(c, [(0, 6), (10, 9), (22, 6), (31, 9)], 2.6); root(c, [(14, 8), (20, 12), (25, 13)], 1.6); leaf(c, 6, 1, 0); return c.rows()

# ---------------------------------------------------------------------------------------------------- small things
def pot(plant):
    c = Canvas(16, 16)
    if plant < 3: c.text(3, 8, "5555555555 5677777785 5555555555 .56777785. .56777785. ..567785.. ..555555..")
    if plant == 0: c.text(3, 0, "...55..... ..5CC5.55. .5CCD55CC5 5CCDD5CCD5 5CD5CCCDD5 .5DDCCDDD5 ..5DDDDD5. ...55555..")                          # bush
    if plant == 1: c.text(3, 0, "..55..55.. .5EE55EE5. 5EFE55EFE5 .5EE5C5E5. ..5C5CC5.. ..5CDCD5.. ..5DDDD5.. ...5555...")                          # flowers
    if plant == 2: c.text(2, 0, "5....55...5. 55..5CC5.55. 5C55CCD55C5. .5CC5CD5CCD5 ..5CCDDCDD5. ...5DDDDD5.. ....5DD5.... ....5DD5....")          # fern
    if plant == 3:                                                                                                                                  # a stack of empty pots
        for i, y in enumerate((2, 5, 8)): c.text(3, y, "5555555555 5677777785 5555555555")
        c.text(3, 11, ".56777785. .56777785. ..567785.. ..555555..")
    return c.rows()
def can():
    c = Canvas(16, 16); c.text(1, 3, ".....5555..... ....5....5.... 55.5555555555. 5355222222345. .53522222234.5 ..5322222234.5 ...52222223455 ...5222222345. ...5222222345. ...5333333445. ...5555555555."); return c.rows()
def barrow():
    """32 x 16: wheelbarrow with a load of earth."""
    c = Canvas(32, 16); c.text(2, 1, "......5555555555........... ....55BABABBAA5555......... ..55ABBABAABBABAB555....... .5999999999999999999555.... .5AAAAAAAAAAAAAAAAAB599555. ..5AAAAAAAAAAAAAAAB5.555995 ...5AAAAAAAAAAAAAB5.....555 ....5BBBBBBBBBBBB5......... ..55.55555555555555........ .5445.......55..55......... 54334 5.......55..55.........".replace("54334 5", "543345").replace("543345.......55..55.........", "543345......55...55........")); c.text(2, 12, "543345......55...55........ .5445.......55...55........ ..55......................."); return c.rows()
def bed(kind, part):
    """Raised bed, 16 x 16, part 0 left, 1 middle, 2 right end. kind 0 seedlings, 1 flowers, 2 cabbages, 3 gone wild."""
    c = Canvas(16, 16); c.rect(0, 2, 15, 10, 11); c.rect(0, 1, 15, 1, 5); c.rect(0, 11, 15, 11, 5); c.rect(0, 12, 15, 12, 9); c.rect(0, 13, 15, 14, 10); c.rect(0, 15, 15, 15, 5); c.dots(10, (1, 9), (6, 9), (9, 9), (14, 9))
    for x in (0, 8): c.text(x, 2, {0: "...55... .C55C... .5CC5... ..DD....", 1: "..EE.... .EFFE.E. ..EE.EFE .CD...E. ..DCCD..", 2: "..CCC... .CCDCC.. .CDCDC.. .DCDDD.. ..DDD...", 3: ".C...C.. CDC.CDC. .CDCDCD. C.DCDD.C .DCDDCD."}[kind])
    if kind in (1, 3): c.dots(12, (3, 8), (11, 8)); c.dots(13, (4, 8), (12, 8), (4, 9), (12, 9))
    if part == 0: c.rect(0, 1, 0, 15, 5); c.rect(1, 2, 1, 14, 9)
    if part == 2: c.rect(15, 1, 15, 15, 5); c.rect(14, 2, 14, 14, 10)
    return c.rows()
def fountain():
    """32 x 32: the old fountain. No water, but a good place to grow; mirrored in the middle."""
    c = Canvas(32, 32)
    def oval(cx, cy, rx, ry, pick):
        for y in range(32):
            for x in range(32):
                d = math.hypot((x + .5 - cx) / rx, (y + .5 - cy) / ry)
                if d <= 1: c.g[y][x] = pick(x, y, d)
    oval(16, 23, 15.6, 8.6, lambda x, y, d: 5); oval(16, 22, 14.6, 7.8, lambda x, y, d: 4 if y > 26 else 3); oval(16, 20, 14.6, 7.4, lambda x, y, d: 1 if y < 22 else 2)   # basin
    oval(16, 20.5, 12, 5.6, lambda x, y, d: 5 if d > .86 else 11 if (x * 3 + y * 5) % 7 else 10)                                                                    # earth in it
    c.text(5, 14, "..C....C.. .CDC.CCD.. CDCCDDCDC. .DCDDCD.D. ..D.DD....".replace(" ", " ")); c.text(8, 20, ".CC..C. CDDCCDC .D.DD.D")
    c.rect(13, 7, 18, 21, 5); c.rect(14, 7, 15, 20, 2); c.rect(16, 7, 17, 20, 3); c.rect(14, 12, 17, 12, 4)                                                         # shaft
    oval(16, 6.5, 8, 4, lambda x, y, d: 5); oval(16, 6, 7, 3, lambda x, y, d: 2 if y < 6 else 3); oval(16, 5, 5.4, 1.9, lambda x, y, d: 13 if (x + y) % 3 else 12)      # upper bowl, full of moss
    c.text(9, 8, ".C DC .C .D CD .C"); c.dots(12, (14, 9), (14, 10)); c.dots(13, (15, 10), (14, 11)); mirrored(c); return c.rows()
def plate():
    """Iron plate on a post: the number of a glasshouse."""
    c = Canvas(16, 16); c.text(2, 2, "555555555555 512222222235 525555555235 522222222235 525555525235 522222222235 533333333345 555555555555 .....523.... .....523.... .....523.... ....55555... ...5555555.."); return c.rows()
def cart():
    """48 x 48: the merchant's cart with a striped awning, boxes of berries and seedlings on the counter."""
    c = Canvas(48, 48); c.rect(3, 12, 4, 34, 5); c.rect(43, 12, 44, 34, 5)
    for x in range(48):                                                                                                                           # awning
        s = (x // 6) % 2; c.rect(x, 3, x, 12, 14 if s else 1); c.g[4][x] = 14 if s else 1; c.rect(x, 11, x, 12, 7 if s else 2)
        c.rect(x, 13, x, 14 if x % 6 in (0, 5) else 15, 14 if s else 1); c.g[15 if x % 6 in (0, 5) else 16][x] = 5
    c.rect(0, 2, 47, 2, 5); c.rect(0, 2, 0, 15, 5); c.rect(47, 2, 47, 15, 5); c.rect(5, 17, 42, 21, 11); c.rect(5, 17, 42, 18, 5)
    c.rect(1, 25, 46, 38, 5); c.rect(2, 26, 45, 27, 9); c.rect(2, 28, 45, 37, 10); c.rect(2, 32, 45, 32, 11); c.rect(2, 37, 45, 37, 11); [c.rect(x, 28, x, 37, 11) for x in (13, 24, 35)]
    for x, col in ((3, 14), (13, 15), (33, 14)):                                                                                                  # boxes
        c.rect(x, 19, x + 9, 26, 5); c.rect(x + 1, 24, x + 8, 25, 9)
        for i in range(8): c.g[20 + (i % 2)][x + 1 + i] = col; c.g[22][x + 1 + i] = col if i % 2 else 13; c.g[23][x + 1 + i] = 13 if i % 3 else col
        for i in range(0, 8, 2): c.g[21][x + 1 + i] = 1 if i in (2, 6) else col
    c.rect(23, 22, 32, 26, 5); c.rect(24, 23, 31, 25, 11); [c.text(23 + i * 3, 17, ".C. CDC .D. .D. .D.") for i in range(3)]
    for x in (9, 38): c.text(x - 5, 35, "...55555... ..5BBBBB5.. .5B.5B5.B5. 5B..5A5..B5 5B555A555B5 5BAAA9AAAB5 5B555A555B5 5B..5A5..B5 .5B.5B5.B5. ..5BBBBB5.. ...55555...")
    return c.rows()

TENDED = [(255, 206, 98), (248, 252, 248), (206, 226, 214), (140, 172, 160), (82, 115, 111), (41, 57, 74), (206, 240, 240), (156, 214, 222), (108, 178, 189), (148, 210, 140), (90, 164, 108), (57, 115, 90), (238, 131, 139), (250, 220, 120), (214, 189, 160), (160, 126, 108)]
WILD = [(0, 0, 0), (232, 222, 198), (198, 164, 131), (156, 106, 78), (104, 70, 62), (41, 49, 57), (184, 208, 180), (139, 172, 148), (98, 131, 115), (131, 172, 82), (82, 131, 65), (41, 82, 57), (24, 41, 41), (222, 139, 49), (172, 168, 139), (115, 111, 94)]
VINES = [(0, 0, 0), (205, 226, 131), (148, 196, 82), (94, 156, 65), (57, 106, 57), (24, 49, 41), (205, 164, 115), (160, 115, 78), (104, 70, 57), (172, 189, 90), (115, 139, 65), (205, 74, 57), (242, 166, 90), (222, 115, 49), (156, 57, 49), (98, 33, 45)]
PROPS = [(0, 0, 0), (248, 246, 238), (205, 205, 197), (160, 160, 160), (111, 111, 123), (57, 57, 74), (230, 156, 106), (197, 106, 74), (139, 65, 57), (213, 172, 115), (164, 119, 74), (106, 74, 57), (139, 196, 90), (65, 123, 65), (213, 74, 82), (246, 205, 90)]

def preview(items, out, scale=4, ground=(123, 178, 116)):
    """items: (rows, palette) or a list of layers [(rows, palette), ...]"""
    from PIL import Image
    ims = []
    for it in items:
        layers = it if isinstance(it, list) else [it]; g0 = layers[0][0]; im = Image.new("RGB", (len(g0[0]), len(g0)), ground); px = im.load()
        for g, pal in layers:
            for y, r in enumerate(g):
                for x, v in enumerate(r):
                    if v: px[x, y] = pal[v]
        ims.append(im)
    W = sum(i.width + 12 for i in ims) + 12; H = max(i.height for i in ims) + 24; o = Image.new("RGB", (W, H), ground); x = 12
    for i in ims: o.paste(i, (x, H - 12 - i.height)); x += i.width + 12
    o.resize((o.width * scale, o.height * scale), Image.NEAREST).save(out); return o.size

if __name__ == "__main__":
    which = sys.argv[2] if len(sys.argv) > 2 else "all"
    if which in ("all", "houses"): print(preview([[(wild(k)[0], WILD), (wild(k)[1], VINES)] for k in range(3)] + [[(palmhouse(), WILD), (palm_growth(), VINES)]], sys.argv[1] + "_a.png", 3))
    line = lambda k: [tuple(sum((bed(k, i)[y] for i in (0, 1, 2)), ())) for y in range(16)]
    if which in ("all", "small"): print(preview([[(gate(), PROPS), (gate_moss(), VINES)]] + [(pot(i), PROPS) for i in range(4)] + [(fountain(), PROPS), (can(), PROPS), (barrow(), PROPS), (plate(), PROPS), (cart(), PROPS), (wall(), PROPS), (roots(), VINES)] + [(moss(), VINES)] + [(line(k), PROPS) for k in range(4)], sys.argv[1] + "_b.png", 3))
