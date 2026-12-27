"""Pixel art for the glasshouses of MOSSGATE from the inside: glass walls, brick floor, tables, webs, valves, the big palm.

Same rules as mossgate_art.py: light from the top left, three or four tones per material, patterns repeat after one or two blocks.
Under glass it is still summer. What shows through the panes is the autumn outside.
Palette 7/8  the glass wall, one drawing in two states: 7 tended, 8 left alone (rust, dull glass)
             1 white  2-4 iron, light to dark  5 outline  6-8 sky behind the glass, light to deep  9-B trees behind the glass  C/D bright leaves; in 8 hole  E/F bricks
Palette 9    vines, roots, moss as outside     Palette 11  stone, clay, wood, green, red, yellow as outside
Palette 10   1 web  2 web in shade, pipe  3 red paint  4 pipe  5 outline  6-9 palm leaves, light to dark  A-C palm trunk  D-F brass, light to dark
Palette 12   0 light of the lamp  1 white  2-4 iron  5 outline  6-8 water, light to deep  A black  B/C bulb  D red  E floor that lights up at night
"""
import math, os, random, sys
from canvas import Canvas
import mossgate_art as M

# ---------------------------------------------------------------------------------------------------- glass walls
def wall():
    """Back wall, 32 x 48, repeats after two blocks: beam, two rows of panes, a low brick wall."""
    c = Canvas(32, 48)
    for y in range(4, 37):
        for x in range(32):
            f = M.foliage(x, y, 32, 21, 14, 13)                         # trees outside, denser towards the ground
            v = (6 if y < 14 else 7 if y < 26 else 8) if not f else {1: 9, 2: 10, 3: 11}[f]
            g = (x + y) % 32
            if g in (5, 6, 7, 8): v = {7: 6, 8: 7, 9: 12, 10: 9, 11: 10, 6: 1}.get(v, v)
            if g == 11: v = {7: 6, 8: 7, 10: 9, 11: 10}.get(v, v)
            if y in (4, 5): v = {6: 8, 7: 8, 9: 11, 10: 11}.get(v, v)    # shade of the beam
            c.g[y][x] = v
    for x0 in (0, 16):                                                  # bars: a strong one every block, a thin one in between
        c.rect(x0, 4, x0, 36, 2); c.rect(x0 + 1, 4, x0 + 1, 36, 4); c.rect(x0 + 8, 6, x0 + 8, 36, 3)
        for i, r in enumerate((3, 2, 1)):                               # corners of the arch
            c.rect(x0 + 2, 6 + i, x0 + 1 + r, 6 + i, 3); c.rect(x0 + 16 - r, 6 + i, x0 + 15, 6 + i, 3)
        c.rect(x0 + 2, 5, x0 + 15, 5, 4)
    c.rect(0, 20, 31, 20, 2); c.rect(0, 21, 31, 21, 4)                  # cross beam
    c.rect(0, 0, 31, 0, 5); c.rect(0, 1, 31, 1, 1); c.rect(0, 2, 31, 3, 2); c.rect(0, 4, 31, 4, 5)
    for x0 in (0, 16): c.dots(4, (x0 + 4, 3), (x0 + 12, 3))
    c.rect(0, 35, 31, 35, 1); c.rect(0, 36, 31, 36, 3); c.rect(0, 37, 31, 37, 5)      # sill
    c.rect(0, 38, 31, 46, 14)                                           # bricks
    for y in (40, 43, 46): c.rect(0, y, 31, y, 15)
    for y0, off in ((38, 0), (41, 4), (44, 0)):
        for x in range(off, 32, 8): c.g[y0][x] = c.g[y0 + 1][x] = 15
    c.rect(0, 47, 31, 47, 5)
    return c.rows()
def wall_end():
    """What stands in front of the wall at its left end, 16 x 48: the corner post. Flip it for the right end."""
    c = Canvas(16, 48); c.rect(8, 0, 11, 47, 5); c.rect(9, 1, 9, 46, 1); c.rect(10, 1, 10, 46, 3)
    for y in (4, 20, 36): c.rect(8, y, 11, y, 5); c.rect(9, y + 1, 10, y + 1, 2)
    return c.rows()
def side():
    """Side wall seen from above, 16 x 16, left side: the floor starts at the right edge of the beam."""
    c = Canvas(16, 16); c.rect(8, 0, 11, 15, 5); c.rect(9, 0, 9, 15, 1); c.rect(10, 0, 10, 15, 3); c.dots(2, (9, 7), (10, 7)); c.dots(5, (9, 8), (10, 8)); return c.rows()
def front(part):
    """Front wall seen from above, 16 x 16. part 0 left corner, 1 piece of wall, 2 left of the opening."""
    c = Canvas(16, 16); a = 8 if part == 0 else 0; b = 15
    c.rect(a, 8, b, 8, 5); c.rect(a, 9, b, 9, 1); c.rect(a, 10, b, 10, 3); c.rect(a, 11, b, 11, 5)
    if part == 0: c.rect(8, 0, 11, 11, 5); c.rect(9, 0, 9, 9, 1); c.rect(10, 0, 10, 9, 3); c.dots(1, (10, 9)); c.dots(3, (9, 10))
    if part == 2: c.rect(12, 6, 15, 11, 5); c.rect(13, 7, 14, 10, 2); c.dots(1, (13, 7))
    return c.rows()
def broken():
    """Hole in the lower panes, 32 x 48, for palette 8: drawn over the wall. 12 is the bright day behind it."""
    c = Canvas(32, 48); c.text(9, 22, "..12......1.. .1CC1....1C1. 1CCCC1..1CCC1 1CCCCC11CCC1. .1CCCCCCCCC1. ..1CCCCCCC1.. .1CCCCCCCCC1. .1CC1CCCCCC1. ..11.1CCC1... ......111...."); return c.rows()

# ---------------------------------------------------------------------------------------------------- floor
def floor(kind=0):
    """16 x 16 stone slabs. 0 clean, 1 worn, 2 cracked."""
    c = Canvas(16, 16); c.rect(0, 0, 15, 15, 2)
    c.rect(0, 7, 15, 7, 3); c.rect(0, 15, 15, 15, 3); c.rect(7, 0, 7, 6, 3); c.rect(15, 8, 15, 14, 3)
    c.rect(0, 0, 6, 0, 1); c.rect(8, 0, 15, 0, 1); c.rect(0, 8, 14, 8, 1)
    c.dots(3, (2, 4), (11, 3), (5, 11), (10, 13))
    if kind == 1: c.dots(3, (3, 2), (4, 2), (12, 5), (13, 5), (3, 12), (8, 10), (9, 10), (12, 12)); c.dots(4, (7, 7), (15, 15), (15, 7))
    if kind == 2: c.dots(4, (1, 1), (2, 2), (2, 3), (3, 4), (4, 4), (5, 5), (5, 6), (10, 9), (10, 10), (11, 11), (11, 12), (12, 13), (13, 13), (7, 7)); c.dots(3, (3, 5), (12, 14))
    return c.rows()
def ragged(n):
    """Where the grass has taken the floor back, 16 x 16: slabs below, grass above."""
    f = floor(1 + n); r = random.Random(5 + n); out = []
    edge = [6 + round(3 * math.sin(x * .9 + n * 2) + r.uniform(-1, 1)) for x in range(16)]
    for y in range(16): out.append(tuple(0 if y < edge[x] else 4 if y == edge[x] else f[y][x] for x in range(16)))
    return out
def kerb(x, y):
    """Edge of a patch of earth in the floor, one of nine parts: a row of small stones with grass inside."""
    c = Canvas(16, 16); f = floor(0)
    def inside(X, Y): return (x != 0 or X >= 8) and (x != 2 or X < 8) and (y != 0 or Y >= 8) and (y != 2 or Y < 8)
    for Y in range(16):
        for X in range(16):
            if inside(X, Y): continue
            c.g[Y][X] = f[Y][X]
            d = min([99] + ([7 - X] if x == 0 and X < 8 and (y != 0 or Y >= 8 - 4) and (y != 2 or Y < 12) else []) + ([X - 8] if x == 2 and X >= 8 and (y != 0 or Y >= 4) and (y != 2 or Y < 12) else []) + ([7 - Y] if y == 0 and Y < 8 and (x != 0 or X >= 4) and (x != 2 or X < 12) else []) + ([Y - 8] if y == 2 and Y >= 8 and (x != 0 or X >= 4) and (x != 2 or X < 12) else []))
            if d < 4: along = X if (y != 1 and not (x != 1 and (X < 4 or X >= 12))) else Y; c.g[Y][X] = 5 if d in (0, 3) or along % 4 == 3 else 1 if d == 2 else 3
    return c.rows()
def shade():
    """Shadow of the back wall on the floor, 16 x 16."""
    c = Canvas(16, 16); c.rect(0, 0, 15, 2, 4); [c.dots(4, (x, 3)) for x in range(0, 16, 2)]; [c.dots(4, (x, 4)) for x in range(1, 16, 4)]; return c.rows()
def mat():
    """Door mat, 16 x 16."""
    c = Canvas(16, 16); c.rect(1, 1, 14, 12, 5); c.rect(2, 2, 13, 11, 13); c.rect(3, 3, 12, 10, 1)
    for y in (4, 6, 8, 10): c.rect(3, y, 12, y, 13)
    c.text(6, 5, ".11. 1111 1111 .11."); return c.rows()

# ---------------------------------------------------------------------------------------------------- furniture
def table(part, top):
    """Planting table, 16 x 16, with what is on it drawn separately. part 0 left, 1 middle, 2 right."""
    c = Canvas(16, 16); c.rect(0, 0, 15, 0, 5); c.rect(0, 1, 15, 5, 9); c.rect(0, 1, 15, 1, 1 if top else 9); c.rect(0, 5, 15, 5, 10); c.rect(0, 6, 15, 6, 5); c.rect(0, 7, 15, 9, 10); c.rect(0, 9, 15, 9, 11); c.rect(0, 10, 15, 10, 5)
    for x in ((1, 2) if part == 0 else (13, 14) if part == 2 else ()): c.rect(x, 11, x, 14, 10 if x in (1, 13) else 11)
    if part == 0: c.rect(0, 0, 0, 15, 5); c.rect(3, 11, 3, 15, 5); c.rect(0, 15, 3, 15, 5)
    if part == 2: c.rect(15, 0, 15, 15, 5); c.rect(12, 11, 12, 15, 5); c.rect(12, 15, 15, 15, 5)
    return c.rows()
def rack():
    """48 x 32: the botanist's rack on a planting table, two rows of ten samples. What glowed is gone, the lids are back on."""
    c = Canvas(48, 32); gone = {1, 4, 5, 8, 12, 13, 16, 19}
    for i in range(3):
        for y, r in enumerate(table(i, 1)):
            for x, v in enumerate(r):
                if v: c.dots(v, (i * 16 + x, 16 + y))
    c.rect(2, 8, 45, 19, 5); c.rect(3, 9, 44, 18, 11); c.rect(3, 9, 44, 9, 9); c.rect(3, 14, 44, 14, 10)
    for n in range(20):
        x, y = 4 + n % 10 * 4, 10 + n // 10 * 5; c.rect(x, y, x + 2, y + 3, 4 if n in gone else 13); c.rect(x, y, x + 2, y, 1)
        if n not in gone: c.dots(12, (x + n % 3, y + 2))
    return c.rows()
def shelf():
    """32 x 32: shelf with rows of jars."""
    c = Canvas(32, 32); c.rect(0, 0, 31, 31, 5); c.rect(1, 1, 30, 2, 9); c.rect(1, 3, 30, 29, 11); c.rect(1, 30, 30, 30, 10)
    for y in (11, 20, 29): c.rect(1, y, 30, y, 9); c.rect(1, y + 1, 30, y + 1, 5) if y < 29 else None
    r = random.Random(4)
    for y in (5, 14, 23):
        for i in range(5):
            x = 3 + i * 5 + (i > 2); col = r.choice((12, 13, 14, 15, 6, 12)); c.rect(x, y, x + 3, y + 5, 5); c.rect(x + 1, y + 1, x + 2, y + 1, 1); c.rect(x + 1, y + 2, x + 2, y + 4, col); c.dots(2, (x + 1, y + 3))
    return c.rows()
def valve(turned, colour=14):
    """Brass wheel on a water pipe, 16 x 32: spokes upright or turned. The wheel fills the upper block. colour: ring of paint that shows which vines it waters."""
    c = Canvas(16, 32); c.rect(5, 15, 10, 28, 5); c.rect(6, 15, 7, 27, 2); c.rect(8, 15, 9, 27, 4); c.rect(3, 26, 12, 29, 5); c.rect(4, 27, 11, 27, 2); c.rect(4, 28, 11, 28, 4)
    c.rect(5, 20, 10, 23, 5); c.rect(6, 21, 9, 22, colour); cx, cy = 7.5, 7.5
    for y in range(16):
        for x in range(16):
            dx, dy = x - cx, y - cy; d = math.hypot(dx, dy); a = math.degrees(math.atan2(dy, dx)) - (45 if turned else 0); s = min(abs((a + 45) % 90 - 45), 45); spoke = d * math.sin(math.radians(s)) < .9
            if d <= 7.4: c.g[y][x] = 5 if d > 6.5 or 3.9 < d <= 4.4 and not spoke else (13 if dx + dy < -4 else 14 if dx + dy < 4 else 15) if d > 4.4 else (13 if dx + dy < 0 else 15) if spoke or d < 1.8 else 5
            if 1.8 <= d <= 3.9 and not spoke: c.g[y][x] = 0
    return c.rows()
def lamp():
    """Lamp hanging from the roof, 16 x 16, over the head of the player."""
    c = Canvas(16, 16); c.rect(7, 0, 7, 4, 5); c.rect(8, 0, 8, 4, 4); c.text(3, 4, "....55.... ..552255.. .52222335. 5222233345 5555555555 .5CBBBBC5. .5CBBBBC5. ..5CCCC5.. ...5555..."); return c.rows()
def glow(x, y):
    """Light of a lamp on the floor, 3 x 2 blocks, in dots that thin out. Joints and scratches stay as they are, so nothing shows by day."""
    from make_hollowbrook_tileset import BAYER
    out, slab = [], floor(0)
    for j in range(16):
        row = []
        for i in range(16):
            X = x * 16 + i; X = 47 - X if X > 23 else X; d = math.hypot((X + .5 - 24) / 24, (y * 16 + j + .5 - 13) / 17); row.append(14 if slab[j][i] == 2 and (1 - d) * 1.5 > (BAYER[j & 3][X & 3] + .5) / 16 else 0)
        out.append(tuple(row))
    return out
def basin(part, row):
    """Stone basin with water, 16 x 16 parts: part 0 left, 1 middle, 2 right; row 0 back, 1 middle, 2 front."""
    c = Canvas(16, 16); c.rect(0, 0, 15, 15, 7)
    for i in range(3): x = (i * 11 + row * 5) % 13; y = (i * 5 + 3) % 14; c.rect(x, y, x + 2, y, 6)
    if row == 0: c.rect(0, 0, 15, 0, 5); c.rect(0, 1, 15, 2, 1); c.rect(0, 3, 15, 4, 2); c.rect(0, 5, 15, 5, 5); c.rect(0, 6, 15, 7, 8)
    if row == 2: c.rect(0, 6, 15, 6, 5); c.rect(0, 7, 15, 8, 1); c.rect(0, 9, 15, 9, 2); c.rect(0, 10, 15, 14, 3); c.rect(0, 15, 15, 15, 5); c.dots(4, (4, 11), (4, 12), (12, 13), (12, 12), (8, 14))
    y0, y1 = (0 if row == 0 else -1), (15 if row == 2 else 16)
    if part != 1:
        X = (lambda x: x) if part == 0 else (lambda x: 15 - x); a = 0 if row != 0 else 0; bot = 15
        for y in range(a, bot + 1):
            c.g[y][X(0)] = 5
            if not (row == 2 and y > 9): c.g[y][X(1)] = 1 if part == 0 else 2; c.g[y][X(2)] = 2; c.g[y][X(3)] = 5 if not (row == 0 and y < 5) and not (row == 2 and y > 6) else c.g[y][X(3)]
        if row == 0: c.g[0][X(0)] = 0; c.g[1][X(0)] = 5
    return c.rows()
def lilies(n):
    """Water lily pads on the basin, 16 x 16."""
    c = Canvas(16, 16); c.text(2, 3, ".5555... 5CCCD5.. 5CCD5... 5CDDD5.. .5555...") if n == 0 else c.text(6, 6, "..5555.. .5CCCC5. 5CCCD5.. 5CCDDD5. .5DDD5.. ..555...")
    if n: c.text(8, 3, ".EE. E11E EE1E .EE.")
    return c.rows()

# ---------------------------------------------------------------------------------------------------- growth
def web():
    """A quarter of an orb web, 16 x 16, its middle in the lower right corner. Four of them make a whole web, one alone hangs in a corner."""
    c = Canvas(16, 16); ends = [(0, 15), (0, 11), (4, 4), (11, 0), (15, 0)]                                     # first and last: only the threads end here, the spoke would lie on the seam
    def line(a, b, v, sag=0):
        n = max(abs(a[0] - b[0]), abs(a[1] - b[1]), 1)
        for i in range(n + 1):
            s = i / n; k = sag * 4 * s * (1 - s); x, y = a[0] + (b[0] - a[0]) * s, a[1] + (b[1] - a[1]) * s; x, y = round(x + (15 - x) * k), round(y + (15 - y) * k); c.g[y][x] = v
    for r, v in ((.3, 1), (.55, 1), (.78, 1), (1, 2)):
        for a, b in zip(ends, ends[1:]): pa, pb = [(15 + (e[0] - 15) * r, 15 + (e[1] - 15) * r) for e in (a, b)]; line((round(pa[0]), round(pa[1])), (round(pb[0]), round(pb[1])), v, .09)
    for e in ends[1:4]: line((15, 15), e, 1)
    return c.rows()
def curtain(seed=0, flower=None):
    """Vines hanging from the roof, 16 x 32, repeats sideways: the obstacle in the gym. flower: colours (petal, middle) that show the valve they belong to."""
    c = Canvas(16, 32); r = random.Random(seed)
    for n, x0 in enumerate((2, 7, 12)):
        x = x0; end = (29, 31, 28)[n]
        for y in range(0, end):
            if y % 3 == 0: x = min(max(x + r.choice((-1, 0, 1)), x0 - 1), x0 + 1)
            c.g[y][x % 16] = 7; c.g[y][(x + 1) % 16] = 8
            if y % 4 == n:
                for dx, dy, v in ((-2, 0, 2), (-1, 0, 2), (-2, 1, 3), (-1, 1, 3), (-3, 1, 5), (-1, 2, 5), (-2, 2, 4)): c.g[min(y + dy, 31)][(x + dx) % 16] = v
            if y % 4 == (n + 2) % 4:
                for dx, dy, v in ((2, 0, 1), (3, 0, 2), (2, 1, 2), (3, 1, 3), (4, 1, 5), (2, 2, 4), (3, 2, 5)): c.g[min(y + dy, 31)][(x + dx) % 16] = v
    if flower:
        for x, y in ((1, 17), (9, 20), (4, 25), (12, 14)):
            for j, r in enumerate((".55.", "5AA5", "5AB5", ".55.")):
                for i, v in enumerate(r):
                    if v != ".": c.g[y + j][(x + i) % 16] = {"A": flower[0], "B": flower[1]}.get(v, 5)
    return c.rows()
def curled():
    """The same vines pulled up out of the way: only the top, 16 x 16, hangs over the player."""
    c = Canvas(16, 16)
    for n, x in enumerate((2, 7, 12)):
        h = (5, 7, 4)[n]; c.rect(x, 0, x, h, 7); c.rect(x + 1, 0, x + 1, h, 8); c.text(x - 1, h, "3223 2553 2523 3335 .44.")
    return c.rows()
def palm():
    """64 x 80: the big palm of the gym, mirrored in the middle. Crown in the first three rows of blocks, trunk below."""
    c = Canvas(64, 80); cx = 31.5
    for y in range(30, 77):                                             # trunk
        w = 4 + (y > 66) + (y > 70) + (y > 73)
        for x in range(32 - w, 32 + w): c.g[y][x] = 5 if x in (32 - w, 31 + w) else 10 if x < 30 else 12 if x > 33 else 11
        if y % 4 == 0: c.rect(33 - w, y, 30 + w, y, 12)
        if y % 4 == 1: c.dots(10, (33 - w, y), (34 - w, y))
        if y % 4 == 1: c.dots(5, (31 - w, y), (32 + w, y))
    c.rect(23, 76, 40, 77, 5)
    for a, length, sag in ((-176, 27, 9), (160, 28, 14), (-150, 27, 4), (140, 24, 19), (-120, 22, 3), (112, 20, 17), (-90, 18, 2)):       # back to front; the right half is the left one mirrored
        pts = []
        for i in range(length + 1): q = i / length; pts.append((cx + math.cos(math.radians(a)) * i, 24 + math.sin(math.radians(a)) * i * .75 + sag * q * q))
        for i, (x, y) in enumerate(pts):
            if i < 2: continue
            q = i / length; w = 5.2 * max(0, math.sin(math.pi * min(1, .18 + q * .82))) ** .8; dx, dy = pts[min(i + 1, length)][0] - pts[i - 1][0], pts[min(i + 1, length)][1] - pts[i - 1][1]; n = math.hypot(dx, dy) or 1; nx, ny = -dy / n, dx / n
            for s in range(-12, 13):
                d = s / 2; X, Y = round(x + nx * d), round(y + ny * d)
                if abs(d) > w or not (0 <= X < 32 and 0 <= Y < 80): continue
                up = d * (1 if ny < 0 else -1)                          # side of the leaf that faces the light
                c.g[Y][X] = 5 if abs(d) > w - 1 else 6 if abs(d) < .6 else (9 if up < 0 else 8) if (i + round(abs(d))) % 3 == 0 else 7 if up > 0 else 8
    for y in range(48):
        for x in range(32): c.g[y][63 - x] = c.g[y][x] if y < 34 or not 27 <= x else c.g[y][63 - x]
    for x, y in ((25, 28), (31, 31), (34, 27)): c.text(x, y, ".555. 5BB55 5BAB5 5BCB5 .555.")
    return c.rows()
def rootmass():
    """48 x 48: roots that have come through the wall and lie over each other. Under them it is dark."""
    c = Canvas(48, 48); r = random.Random(8)
    for y in range(18, 46):
        for x in range(5, 43):
            if math.hypot((x - 24) / 19, (y - 33) / 13) < 1: c.g[y][x] = 5                                          # the hollow
    for pts, w in (([(20, 0), (17, 14), (6, 26), (1, 38)], 4.2), ([(28, 0), (33, 12), (42, 24), (47, 37)], 4.2), ([(8, 0), (10, 14), (5, 28), (8, 46)], 4.4), ([(41, 0), (38, 16), (43, 30), (39, 46)], 4.4),
                   ([(24, 0), (25, 10), (18, 22), (15, 36), (18, 47)], 3.8), ([(27, 0), (24, 12), (31, 22), (33, 34), (30, 47)], 3.8), ([(13, 4), (22, 15), (36, 21), (47, 22)], 3), ([(36, 3), (24, 17), (11, 22), (0, 23)], 3)): M.root(c, pts, w)
    for x, y, w in ((3, 1, 9), (20, 2, 9), (34, 1, 10), (4, 22, 6), (38, 20, 7), (16, 18, 6)):                      # moss on top of them
        for i in range(w):
            for j in range(3):
                if c.g[y + j][x + i] in (6, 7, 8) and r.random() < (.95, .8, .4)[j]: c.g[y + j][x + i] = 9 if j == 0 else 10
    for x, y, k in ((10, 9, 0), (31, 7, 1), (22, 24, 2), (6, 34, 0), (39, 33, 1), (26, 14, 4)): M.leaf(c, x, y, k)
    return c.rows()
def ivy():
    """32 x 48: what hangs down the back wall where nobody cuts it, repeats sideways."""
    c = Canvas(32, 48); [M.tendril(c, x, 3, n, x, 0) for x, n in ((3, 26), (9, 15), (15, 33), (21, 12), (27, 22))]
    for x in range(32): c.g[3][x] = 4 if x % 5 else 3; c.g[2][x] = 3 if x % 7 else 2
    for x in range(1, 30, 6): M.leaf(c, x, 2, x)
    return c.rows()
def steps(n):
    """Flat stones lying in the grass, 16 x 16: what is left of the path."""
    c = Canvas(16, 16)
    for x, y, w, h in (((1, 1, 8, 5), (8, 8, 7, 6), (2, 10, 4, 4)), ((6, 1, 8, 6), (1, 7, 7, 6), (10, 11, 5, 3)), ((2, 2, 11, 5), (5, 10, 9, 5)))[n]:
        c.rect(x, y, x + w, y + h, 3); c.rect(x, y, x + w - 1, y + h - 1, 2); c.rect(x + 1, y, x + w - 1, y, 1); c.rect(x + 1, y + h, x + w, y + h, 4)
        for a, b in ((x, y), (x + w, y), (x, y + h), (x + w, y + h)): c.g[min(b, 15)][min(a, 15)] = 0
    return c.rows()
VINES, PROPS = M.VINES, M.PROPS
def through(outside, pal, k):
    """A colour outside seen through the glass."""
    return tuple(round(a * (1 - k) + b * k) for a, b in zip(outside, pal))
SKY = [(222, 240, 240), (189, 222, 226), (156, 197, 213)]; AUTUMN = [(242, 172, 98), (222, 123, 65), (172, 82, 65)]
TENDED = M.TENDED[:6] + SKY + [through(c, (206, 226, 230), .30) for c in AUTUMN] + [(250, 214, 156), (250, 220, 120)] + M.TENDED[14:]; TENDED[0] = (0, 0, 0)
WILD = M.WILD[:6] + [through(c, (131, 160, 139), .45) for c in SKY] + [through(c, (115, 139, 115), .42) for c in AUTUMN] + [(238, 242, 222), (222, 139, 49)] + M.WILD[14:]
GROWN = [(0, 0, 0), (246, 250, 250), (189, 205, 213), (213, 74, 66), (123, 131, 139), (24, 49, 41), (180, 222, 106), (115, 180, 74), (65, 131, 65), (41, 90, 57), (205, 164, 115), (156, 115, 82), (106, 74, 57), (250, 222, 123), (213, 164, 65), (148, 98, 49)]
WATER = [(255, 222, 139), (248, 252, 248), (206, 226, 214), (140, 172, 160), (82, 115, 111), (41, 57, 74), (189, 230, 238), (98, 180, 213), (65, 131, 180), (148, 156, 164), (0, 0, 0), (255, 250, 214), (255, 230, 156), (197, 82, 74), (205, 205, 197), (0, 0, 0)]

if __name__ == "__main__":
    tile = lambda g, n: [r * n for r in g]
    row = lambda *g: [tuple(sum((tuple(p[y]) for p in g), ())) for y in range(len(g[0]))]
    items = [(tile(wall(), 2), TENDED), [(tile(wall(), 2), WILD), (row(broken(), M.flip(broken())), WILD)], (wall_end(), TENDED), (side(), TENDED), (front(0), TENDED), (front(1), TENDED), (front(2), TENDED), (floor(0), PROPS), (floor(1), PROPS), (floor(2), PROPS), [(floor(0), PROPS), (shade(), PROPS)], (mat(), WATER), (shelf(), PROPS), (row(table(0, 1), table(1, 1), table(2, 1)), PROPS), (valve(0), GROWN), (valve(1), GROWN), (valve(0, 7), GROWN), (lamp(), WATER)]
    print(M.preview(items, sys.argv[1] + "_1.png", 4, (148, 196, 131)))
    basins = [tuple(sum((basin(p, r)[y] for p in (0, 1, 1, 2)), ())) for r in range(3) for y in range(16)]
    whole = [a + b for a, b in zip(web(), M.flip(web()))]; whole += whole[::-1]
    items = [(whole, GROWN), (web(), GROWN), (curtain(), VINES), (curtain(0, (11, 12)), VINES), (row(curtain(0, (12, 1)), curtain(0, (12, 1))), VINES), (curled(), VINES), (palm(), GROWN), [(tile(wall(), 2), WILD), (tile(ivy(), 2), VINES)], (rootmass(), VINES), [(steps(0), PROPS)], [(steps(1), PROPS)], [(steps(2), PROPS)], (basins, WATER), (lilies(0), PROPS), (lilies(1), PROPS)]
    print(M.preview(items, sys.argv[1] + "_2.png", 4, (148, 196, 131)))
