"""Part of attack_art.py: plants. Leaves that tumble, vines that grow and whip, flowers, seeds, fruit, wood."""
import math, random
from PIL import Image
from attack_art import TAU, ball, edged, over, ramp, soft, tidy
from attack_art_electric import around, sparks, twister, widened
from attack_art_fire import blast, hand, sole, sweep
from attack_art_water import jaws, put, splash, tail
from fusion_art import Drawing, smooth

LEAF = "0c3c1c 1c7030 38a438 7cd44c c4f47c f8ffd8"
BRIGHT = "145c20 30a830 6cdc3c b4f860 e8ffa8 ffffff"
PETAL = "701c4c c0407c f078a8 ffa8c8 ffd8e4 ffffff"
WOOD = "341c10 643818 98602c c88c48 ecbc78 fff0c8"
SEED = "2c2010 5c4420 907038 c4a058 ecd494 fffce0"
SUN = "7c4404 d08c08 fcc424 ffe85c fffbb4 ffffff"
APPLE = "4c0814 981420 dc2c2c f86048 ffa488 fff0e0"


def leaf(p, size, x, y, angle, long, wide, c, bend=0.0):
    """One leaf around (x, y): lit half, shaded half, bright rib. `bend` curves it."""
    ca, sa = math.cos(angle), math.sin(angle); r = int(long / 2 + 2); inside = []
    for py in range(int(y) - r, int(y) + r + 1):
        for px in range(int(x) - r, int(x) + r + 1):
            u, v = px + .5 - x, py + .5 - y; a, b = u * ca + v * sa, -u * sa + v * ca; q = a / long + .5
            if not 0 <= q <= 1 or not (0 <= px < size[0] and 0 <= py < size[1]): continue
            b += bend * (a * a / long - long / 8); half = wide / 2 * math.sin(math.pi * q ** .8) ** .8
            if abs(b) <= max(.5, half): inside.append((px, py)); up = b * (1 if ca >= 0 else -1) < 0; p[px, py] = c[4 if abs(b) < .55 and wide > 3 else 5 if up and .3 < q < .5 and abs(b) > half * .4 else 3 if up else 2 if abs(b) < half * .75 else 1]
    return inside


def leaves(size, some, c):
    """Picture of several leaves: (x, y, angle, long, wide[, bend]), each with an edge of its own."""
    im = Image.new("RGBA", size)
    for one in some: single = Image.new("RGBA", size); leaf(single.load(), size, *one[:5], c, *one[5:]); im.alpha_composite(edged_around(single, c[0]))
    return im


def edged_around(im, colour):
    """A dark line outside of the shape, small things would vanish in one inside."""
    w, h = im.size; out = im.copy(); p, q = im.load(), out.load()
    for y in range(h):
        for x in range(w):
            if not p[x, y][3] and any(0 <= x + a < w and 0 <= y + b < h and p[x + a, y + b][3] for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))): q[x, y] = colour
    return out


def tumbling(colours=LEAF, long=14, wide=7.5, frames=8, bend=.12):
    """A leaf that turns in the air and shows its narrow side in between."""
    s = long + 5; c = ramp(colours); return [leaves((s, s), [(s / 2, s / 2, TAU * i / frames - .6, long, wide * (.5 + .5 * abs(math.cos(TAU * i / frames + .4))), bend)], c) for i in range(frames)], 1, 16, True, False


def scattered(colours=LEAF, size=36, speed=18, glow=BRIGHT, seed=3, count=7):
    """Somebody is hit: a flash of blades of light, then leaves fly apart and sink."""
    c, g = ramp(colours), ramp(glow); m = size / 2; rng = random.Random(seed); ways = [(TAU * k / count + rng.uniform(-.2, .2), rng.uniform(.75, 1), rng.uniform(0, TAU)) for k in range(count)]; cells = []
    for i in range(6):
        im = Image.new("RGBA", (size, size)); t = i / 5
        if i < 3:
            for k in range(5): a = .5 + TAU * k / 5; long = m * (.7, 1.0, .9)[i]; far = m * (.3, .48, .62)[i]; single = Image.new("RGBA", im.size); leaf(single.load(), im.size, m + math.cos(a) * far, m + math.sin(a) * far, a, long, (6, 6.5, 3)[i], [g[1], g[2], g[3], g[4], g[5], g[5]]); im.alpha_composite(edged_around(single, g[1]))
            if i < 2: im.alpha_composite(ball(im.size, (3.5, 5)[i], [g[3], g[4], g[5], g[5]], swirl=0))
        if i:
            far = m * .82 * (1 - (1 - t) ** 2.2); big = (0, 7, 8.5, 8, 6.5, 4.5)[i] * size / 36
            im.alpha_composite(leaves(im.size, [(m + math.cos(a) * far * f, m + math.sin(a) * far * f + 5 * t * t, a + turn + t * 4, big, big * .55) for a, f, turn in ways], c))
        cells.append(im)
    return cells, 1, speed, False, False


def vine(size, points, wide, colours=LEAF, sprouts=5, grown=1.0, thorns=0, seed=1, tip=.5, fresh=LEAF, steps=14):
    """A vine along points, thick at its foot, with leaves to both sides; `grown` says how much of it is there."""
    c, f = ramp(colours), ramp(fresh); way = smooth(points, steps); way = way[:max(2, int(len(way) * grown))]; n = len(way); im = Image.new("RGBA", size); p = im.load(); half = lambda q: (wide + (tip - wide) * q) / 2 * min(1, grown + .35)
    for y in range(size[1]):
        for x in range(size[0]):
            d, k = min(((x + .5 - a) ** 2 + (y + .5 - b) ** 2, k) for k, (a, b) in enumerate(way)); r = max(.6, half(k / (n - 1))); d = math.sqrt(d)
            if d <= r: a, b = way[k]; light = -(x + .5 - a) * .6 - (y + .5 - b) * .7; p[x, y] = c[max(1, min(5, int(2.6 + 2.2 * light / max(1, r) + 1.3 * (soft(k / 2.4, light + 9, seed) - .5))))]
    im = edged_around(im, c[0]); p = im.load(); green = []
    for k in range(sprouts):
        at = int((k + .8) / (sprouts + .4) * n / max(.01, grown) * 1.0)
        if at >= n - 1: continue
        (ax, ay), (bx, by) = way[at], way[min(n - 1, at + 2)]; a = math.atan2(by - ay, bx - ax) + (.95 if k % 2 else -.95); long = (7 + wide * .7) * min(1, .35 + (n - at) / n * 1.1); green.append((ax + math.cos(a) * long * .55, ay + math.sin(a) * long * .55, a, long, long * .55))
    for k in range(thorns):
        at = int((k + .5) / thorns * n)
        if at >= n - 1: continue
        (ax, ay), (bx, by) = way[at], way[at + 1]; a = math.atan2(by - ay, bx - ax) + (math.pi / 2 if k % 2 else -math.pi / 2); r = half(at / (n - 1)); [put(p, size, ax + math.cos(a) * (r + e), ay + math.sin(a) * (r + e), c[5 if e > 1 else 4]) for e in (0, 1, 2)]
    return over(im, leaves(size, green, f))


def plant(frames=7):
    """A shoot breaks out of the ground, winds up and opens its leaves."""
    cells = []; way = [(17, 41), (14, 34), (20, 26), (14, 17), (18, 8), (22, 4)]
    for i in range(frames):
        im = vine((36, 44), way, 5.4, sprouts=6, grown=(.18, .38, .6, .82, 1, 1, 1)[i], seed=3); c = ramp(WOOD); p = im.load(); rng = random.Random(4)
        for k in range(12): t = min(1, i / 4); a = rng.uniform(0, math.pi); d = 3 + 9 * t * rng.uniform(.4, 1); y = 41 - math.sin(a) * 11 * math.sin(math.pi * min(1, t * .9 + .1)) * rng.uniform(.3, 1); [put(p, (36, 44), 17 + math.cos(a) * d + e, y, c[2 + e]) for e in (0, 1)]
        cells.append(im)
    return cells, 1, 14, False, False


def sprout(frames=4):
    """Lies on the ground: a small plant that sways."""
    cells = []
    for i in range(frames): s = math.sin(TAU * i / frames); cells.append(over(vine((26, 26), [(13, 23), (13 + s * .6, 17), (13 + s * 1.6, 12)], 3, sprouts=0, tip=2), leaves((26, 26), [(7 + s, 11 + s * .6, .55 + .1 * s, 12, 6.5), (19 + s, 11 - s * .6, math.pi - .55 + .1 * s, 12, 6.5), (13 + s * 2, 7, -math.pi / 2 + .12 * s, 9, 5)], ramp(LEAF))))
    return cells, 1, 6, True, False


def flower(r=9, colours=PETAL, turn=0.0, petals=5, heart=SUN):
    """Seen from above, petals with a bright rim."""
    s = round(2 * r + 4); c, h = ramp(colours), ramp(heart); im = Image.new("RGBA", (s, s)); p = im.load()
    for y in range(s):
        for x in range(s):
            u, v = (x + .5 - s / 2) / r, (y + .5 - s / 2) / r; d = math.hypot(u, v); k = ((math.atan2(v, u) - turn) / TAU * petals) % 1; w = abs(k - .5) * 2; edge = .62 + .38 * (1 - w ** 2.4) - (.1 if w < .12 else 0)
            if d > edge: continue
            p[x, y] = h[5 if d < .12 else 3 if d < .22 else 1] if d < .3 else c[1] if w > .9 or d < .38 else c[4 if d > edge - .2 and v < .3 else 3 if w < .5 else 2]
    return edged(im, c[0])


def flowers(r=8, frames=4): return [flower(r, turn=TAU / 5 * i / frames) for i in range(frames)], 1, 10, True, False


def lights(colours=BRIGHT, count=4, r=4.6):
    """Balls of light in different sizes to choose from."""
    s = round(2 * r + 2); return [ball((s, s), r * (1 - .1 * k), colours, k, count, .7) for k in range(count)], 1, 14, False, True


def whip():
    """Vine Whip: rises from the ground, swings over and strikes."""
    ways = [[(4, 38), (16, 32), (18, 20), (8, 14)], [(4, 39), (20, 32), (26, 14), (12, 5)], [(4, 40), (12, 18), (26, 8), (38, 16)], [(4, 40), (14, 22), (30, 20), (41, 32)], [(4, 40), (16, 32), (30, 32), (42, 37)]]
    return [vine((46, 46), way, 5, sprouts=6, seed=i) for i, way in enumerate(ways)], 1, 20, False, False


def seed(r=6, colours=SEED, squash=1.0):
    """A nut with a cap and a groove."""
    s = round(2 * r + 4); im = ball((s, s), r, colours, swirl=.35, squash=squash); p = im.load(); c = ramp(colours)
    for y in range(s):
        for x in range(s):
            u, v = (x + .5 - s / 2) / r, (y + .5 - s / 2) / r
            if p[x, y][3] and abs(u - .28 * (1 - v * v)) * r < .6 and u * u + v * v < .8: p[x, y] = c[1]
            elif p[x, y][3] and v < -.55 and u * u + v * v < .85: p[x, y] = c[1 if u > .1 else 2]
    return im


def apple(r=9):
    s = round(2 * r + 6); im = Image.new("RGBA", (s, s + 3)); im.alpha_composite(ball((s, s), r, APPLE, swirl=.3, squash=.94), (0, 3)); p = im.load(); c, w = ramp(APPLE), ramp(WOOD); m = s / 2
    [put(p, im.size, m + k, 3 + m - r * .94 + d, c[1 if d else 0]) for k in range(-3, 3) for d in range(3) if abs(k + .5) + d < 3]; [put(p, im.size, m + e * .4, 3 + m - r * .8 - e, w[2]) for e in range(5)]
    return over(im, leaves(im.size, [(m + 5, 3.6, -.35, 8, 4.4)], ramp(LEAF)))


def branch(colours=WOOD, size=(40, 34)):
    """A broken branch with two twigs and a leaf."""
    im = vine(size, [(4, 29), (14, 22), (25, 15), (36, 6)], 6, colours, 0, tip=2, seed=4); im = over(vine(size, [(16, 21), (20, 27), (29, 27)], 3.6, colours, 0, tip=1.4), vine(size, [(22, 17), (21, 10), (15, 5)], 3.6, colours, 0, tip=1.4), im); return over(im, leaves(size, [(32, 27, .2, 8, 4.4), (12, 5, 3.5, 7, 4)], ramp(LEAF)))


def drums(k=1.0):
    """Drum Beating: roots break out of the ground in arches. `k`: how large."""
    cells = []
    for i in range(6):
        grown = (.25, .6, 1, 1, .8, .4)[i]; size = (round(44 * k), round(36 * k)); im = Image.new("RGBA", size)
        for j, (a, b, h, wide) in enumerate(((12, 41, 26, 4.6), (3, 27, 21, 5.4), (17, 33, 13, 4))[k < 1:]): im = over(im, vine(size, [(x * k, y * k) for x, y in ((a, 34), (a + (b - a) * .16, 34 - h * .75), (a + (b - a) * .5, 34 - h), (a + (b - a) * .84, 34 - h * .7), (b, 34))], wide * (k + 1) / 2, WOOD, 2 if i in (2, 3) and k == 1 else 0, grown, tip=2.6, seed=j))
        cells.append(im)
    return cells, 1, 13, False, False


def frenzy(k=1.0, sprouts=5, speed=13):
    """Thick thorny vines shoot out of the ground, twist around each other and wither. `k`: how large, many of them stand together."""
    ways = [[(8, 44), (6, 32), (20, 24), (18, 10), (30, 5)], [(38, 44), (40, 30), (26, 24), (32, 12), (22, 4)], [(23, 45), (18, 36), (28, 30), (22, 20), (12, 16)]]; cells = []; s = round(48 * k)
    for i in range(6):
        im = Image.new("RGBA", (s, s))
        for j, way in enumerate(ways if k == 1 else ways[:2]): im = over(im, vine((s, s), [(x * k, y * k) for x, y in way], (7 - j * .6 - (i > 4) * 2) * (k + 1) / 2, LEAF if i < 5 else "2c2c14 4c4c20 70702c 98984c c0c078 e0e0a8", sprouts if i in (2, 3, 4) else 0, (.25, .6, .9, 1, 1, .7)[i], 9 if i > 1 else 0, j, 1.6))
        cells.append(im)
    return cells, 1, speed, False, False


def gliding(frames=4):
    """Grassy Glide: a tuft of long blades that bends in the wind."""
    cells = []
    for i in range(frames):
        t = TAU * i / frames; size = (34, 34); some = []
        for k in range(7): lean = (k - 3) * .19 + .22 + .1 * math.sin(t + k * .8); long = 25 - abs(k - 3) * 3; a = -math.pi / 2 + lean; some.append((14 + k * .9 + math.cos(a) * long / 2, 31 + math.sin(a) * long / 2, a, long, 5.4, .3 + .15 * math.sin(t + k)))
        cells.append(leaves(size, [some[k] for k in (0, 6, 1, 5, 2, 4, 3)], ramp(LEAF)))
    return cells, 1, 12, True, False


def horns():
    """Horn Leech: antlers with green light at their ends."""
    im = Image.new("RGBA", (44, 40)); gold = "2c3410 586020 8c9834 bcc858 e4ec94 fcffdc"
    for s in (-1, 1): x = lambda v: 22 + s * v; im = over(im, vine((44, 40), [(x(9), 24), (x(18), 21), (x(20), 14)], 3.6, gold, 0, tip=1.4), vine((44, 40), [(x(9), 16), (x(3), 10), (x(4), 4)], 3.4, gold, 0, tip=1.4), vine((44, 40), [(x(3), 37), (x(8), 29), (x(10), 17), (x(14), 4)], 5.4, gold, 0, tip=1.6, seed=2))
    p = im.load(); g = ramp(BRIGHT)
    for s in (-1, 1):
        for v, y in ((14, 4), (4, 4), (20, 14)): [put(p, im.size, 22 + s * v + a, y + b, g[5 if not a and not b else 3]) for a, b in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1))]
    return im


def swung(draw, size=60):
    """Something with a handle that has just come down: its head in the middle, the handle to the upper right."""
    d = Drawing(size, size); return draw(d)


def hammer(d):
    c = ramp(WOOD); d.path([(27, 33), (54, 6)], 5, c[2]); d.path([(26.4, 31.6), (52.6, 5.4)], 1.8, c[4]); d.path([(50, 10), (54, 6)], 5.4, c[1])
    d.poly([(12, 27), (21, 18), (40, 37), (31, 46)], c[2]); d.poly([(12, 27), (21, 18), (26, 23), (17, 32)], c[3]); d.poly([(14, 26.6), (20.6, 20), (24, 23.2), (17.4, 30)], c[4]); d.poly([(31, 46), (40, 37), (37, 34), (28, 43)], c[1]); d.path([(20.5, 34.5), (29.5, 25.5)], 1.8, c[1]); d.path([(25, 39.5), (34, 30.5)], 1.8, c[1]); [d.path([(15.5 + k * 3, 31 + k * 3 - 1), (18.5 + k * 3, 28 + k * 3 - 1)], .9, c[1]) for k in range(1, 5)]
    return d.done(c[0])


def cudgel(d):
    c = ramp("0c2424 1c4c44 307c5c 58ac74 98dc98 e4ffcc"); w = ramp(WOOD); d.path([(34, 26), (54, 6)], 4.4, w[2]); d.path([(33.4, 25), (53, 5.4)], 1.4, w[4]); d.oval(54, 6, 3, 3, w[1]); d.poly([(12, 38), (16, 27), (34, 17), (42, 26), (32, 44), (21, 47)], c[2]); d.poly([(14, 37), (18, 28.4), (33, 19.6), (36, 22), (22, 32), (17, 41)], c[3]); d.path([(18.6, 33), (24, 27), (31, 22.4)], 2, c[4])
    im = d.done(c[0]); p = im.load()
    for x, y, a in ((14, 30, -2.6), (22, 23, -2.1), (30, 17, -1.9), (11, 40, 2.9), (20, 48, 1.9), (30, 46, 1.1), (37, 36, .5), (42, 29, .2), (24, 34, 2), (30, 28, 1), (26, 41, 1.5)): [put(p, im.size, x + math.cos(a) * e, y + math.sin(a) * e, c[5 if e > 1 else 4]) for e in range(4)]
    return over(im, vine(im.size, [(44, 18), (38, 22), (36, 14), (30, 12)], 2.4, sprouts=3, tip=1))


def storm(frames=4, size=54, count=12):
    """Leaf Storm: leaves that circle in two rings."""
    c = ramp(LEAF); cells = []; rng = random.Random(9); some = [(k, rng.uniform(-.2, .2), rng.uniform(-2, 2), rng.uniform(0, TAU)) for k in range(count)]; m = size / 2
    for i in range(frames):
        turn = TAU / (count / 2) * i / frames; now = []
        for k, a, r, spin in some: outer = k % 2; a = TAU * (k // 2) / (count / 2) + a * outer + turn + outer * .4; d = (m - 7 if outer else m * .42) + r * .5; now.append((m + math.cos(a) * d, m + math.sin(a) * d * .86, a + math.pi / 2 + .5, 11.5 if outer else 9.5, 6, .1))
        cells.append(leaves((size, size), now, c))
    return cells, 1, 14, True, False


def sickle(frames=8, s=36, long=30, wide=8.5):
    """Razor Leaf: a long bent leaf with a sharp edge that spins."""
    c = ramp(LEAF); return [leaves((s, s), [(s / 2, s / 2, TAU * i / frames, long, wide, .5)], c) for i in range(frames)], 1, 18, True, False


def needles():
    c = ramp(LEAF); cells = []
    for i in range(4): far = (5, 9, 12, 14)[i]; long = (9, 11, 9, 5)[i]; cells.append(leaves((36, 32), [(18 + math.cos(a) * far, 16 + math.sin(a) * far * .9, a, long, 3) for a in (.2, 1.4, 2.5, 3.8, 5.1)], c))
    return cells, 1, 16, False, False


def spiked(): im = hand("0c3c1c 1c7030 38a438 6cc848 b4ec70 f0ffc8"); im = widened(im.crop(im.getbbox()), 12); w, h = im.size; return over(leaves((w, h), [(w / 2 + math.cos(a) * w * .38, h / 2 + math.sin(a) * h * .38, a, 13, 4.4) for a in (-2.9, -2.4, -1.9, -1.4, -.9, -.4, .1, .9, 2.3, 3.0)], ramp("0c3c1c 6c8c30 b4c850 e4f088 fcffc8 ffffff")), im)


def trap(k=1.0):
    cells, *rest = jaws("0c3c1c 38a438 7cd44c c4f47c f890a8 fff4d0", (11, 9, 5, 0, 0, 5), 7, True); return ([shrunk(im, k) for im in cells], *rest) if k < 1 else (cells, *rest)


def shrunk(im, k): return im.resize((round(im.width * k), round(im.height * k)), Image.NEAREST)


def pictures():
    air, hit, grown, drop_of = tumbling(), scattered(size=28), plant(), lights()
    rose = tumbling(PETAL, 11, 7, bend=.25); one = lambda im: ([im], 1, 12, False, False)
    return {
        ("grass", "fly"): air, ("grass", "fan"): air, ("leafage", "fly"): air, ("trailblaze", "fan"): air, ("grass", "hit"): hit, ("grass", "area"): grown, ("grass", "wave"): grown, ("grass_pledge", "burst"): grown, ("grass", "trail"): sparks(BRIGHT),
        ("grass", "orbit"): flowers(), ("grass", "fall"): drop_of, ("grass", "stream"): drop_of, ("giga_drain", "stream"): drop_of, ("grass", "burst"): blast(LEAF, 4, size=38, smoke_of="0c2c18 144824 1c5c30"), ("seed_flare", "wave"): blast(BRIGHT, 6, size=34, smoke_of="1c5c24 309838 58c848"),
        ("grass", "lie"): sprout(), ("grass", "mark"): whip(), ("grass", "jump"): one(seed(5.5)), ("bullet_seed", "fan"): one(seed(5.5)), ("needle_arm", "mark"): one(spiked()), ("needle_arm", "hit"): needles(), ("absorb", "fly"): one(ball((12, 12), 5, BRIGHT)), ("mega_drain", "fly"): ([ball((18, 18), 7.6, BRIGHT, i, 6) for i in range(6)], 1, 12, True, False),
        ("apple_acid", "fly"): one(apple()), ("grav_apple", "fall"): one(apple()), ("apple_acid", "hit"): splash("4c4808 8c8c14 c4c82c e8ec5c fcffa8 ffffe8", big=.62), ("branch_poke", "mark"): one(branch()),
        ("chloroblast", "stream"): energy(), ("energy_ball", "fly"): energy(), ("drum_beating", "wave"): drums(.64), ("flower_trick", "fly"): flowers(9), ("flower_trick", "trail"): tumbling(PETAL, 6, 4, 4), ("petal_dance", "trail"): tumbling(PETAL, 6, 4, 4),
        ("frenzy_plant", "wave"): frenzy(.6, 2, 16), ("grass_knot", "mark"): frenzy(), ("grassy_glide", "fan"): gliding(), ("horn_leech", "mark"): one(horns()), ("ivy_cudgel", "fall"): one(swung(cudgel)), ("leaf_blade", "mark"): sweep(BRIGHT, 6, tongues=False), ("solar_blade", "mark"): sweep(SUN, 7),
        ("leaf_storm", "orbit"): storm(), ("leaf_tornado", "fan"): leafy(), ("magical_leaf", "fly"): tumbling("7c1468 c838a8 f468d4 ffa0e8 ffd4f6 ffffff"), ("magical_leaf", "trail"): sparks("9c2c90 e858c8 ff90e0 ffc4f0 ffe8fc ffffff"), ("matcha_gotcha", "fan"): one(ball((16, 16), 7, "14381c 2c6c30 509848 80c068 b8e498 f0ffdc")), ("matcha_gotcha", "hit"): splash("14381c 2c6c30 509848 80c068 b8e498 f0ffdc", big=.62),
        ("petal_blizzard", "wave"): rose, ("petal_dance", "orbit"): rose, ("petal_blizzard", "hit"): scattered(PETAL, 28, glow="c0407c f078a8 ffa8c8 ffd8e4 fff0f4 ffffff"), ("trop_kick", "hit"): scattered(PETAL, 28, glow="c0407c f078a8 ffa8c8 ffd8e4 fff0f4 ffffff"), ("power_whip", "mark"): tail(LEAF), ("razor_leaf", "fan"): sickle(s=24, long=19, wide=6), ("seed_bomb", "fall"): one(seed(8.4)), ("snap_trap", "lie"): trap(.6),
        ("solar_beam", "stream"): lights(SUN, r=5.4), ("syrup_bomb", "fly"): ([ball((22, 22), 9, APPLE, i, 6, 1.4) for i in range(6)], 1, 12, True, False), ("syrup_bomb", "hit"): splash(APPLE, big=.7), ("trop_kick", "mark"): one(tropic()), ("wood_hammer", "fall"): one(swung(hammer)),
    }


def energy(r=11.5, frames=6): s = round(2 * r + 10); return [around(ball((s, s), r, BRIGHT, i, frames, 1.5), BRIGHT, i, 3, .74, .95, 5) for i in range(frames)], 1, 12, True, False


def leafy(frames=4):
    c = ramp(LEAF); cells = []
    for i in range(frames):
        im = twister(BRIGHT, w=32, h=34)[0][i]; t = TAU * i / frames; cells.append(over(im, leaves(im.size, [(16 + math.cos(t / 4 + k * TAU / 4 + .5) * (12 - k), 6 + k * 7, t + k, 8, 4.6) for k in range(4)], c)))
    return cells, 1, 14, True, False


def tropic(): im = sole("6c2404 b84c0c f08020 ffac48 ffd888 fff4d0"); im = widened(im.crop(im.getbbox()), 12); w, h = im.size; back = Image.new("RGBA", (w, h)); [back.alpha_composite(flower(7, col), at) for col, at in ((PETAL, (0, h - 20)), (SUN, (w - 18, h - 26)), (PETAL, (w - 18, 2)))]; return over(back, leaves((w, h), [(5, 14, -2.2, 14, 6), (w - 6, h - 5, .6, 13, 6)], ramp(LEAF)), im)


def icons():
    three = lambda c, wide=9: leaves((38, 38), [(12, 12, -.9, 20, wide), (27, 18, -.5, 20, wide), (14, 28, -.7, 18, wide - 1)], ramp(c)); seeds = Image.new("RGBA", (34, 32)); [seeds.alpha_composite(seed(r), at) for r, at in ((6.5, (0, 12)), (5.5, (16, 0)), (6, (17, 16)))]
    ray = Image.new("RGBA", (46, 46)); ray.alpha_composite(leaves((46, 46), [(23 + math.cos(a) * 14, 23 + math.sin(a) * 14, a, 17, 6) for a in (TAU * k / 9 + .2 for k in range(9))], ramp(SUN))); ray.alpha_composite(ball((46, 46), 11, SUN, swirl=.7)); vines = whip()[0][1]; cup = ball((34, 34), 13, "14381c 2c6c30 509848 80c068 b8e498 f0ffdc")
    knot = Image.new("RGBA", (44, 34)); knot = over(vine((44, 34), [(3, 31), (12, 10), (28, 8), (30, 24), (16, 26)], 5, sprouts=4, tip=2.4), vine((44, 34), [(41, 31), (34, 12), (20, 4), (10, 18), (24, 28)], 4.4, sprouts=3, tip=2)); drained = lambda r, n: around(ball((36, 36), r, BRIGHT, swirl=1.3), BRIGHT, 2, n, .74, .96, 5)
    return {
        "needle_arm": spiked(), "absorb": ball((26, 26), 9, BRIGHT), "mega_drain": drained(11, 3), "giga_drain": drained(13.5, 5), "chloroblast": blast(BRIGHT, 6, size=42)[0][1], "energy_ball": energy()[0][0], "apple_acid": over(splash("4c4808 8c8c14 c4c82c e8ec5c fcffa8 ffffe8")[0][2].crop((0, 0, 44, 38)), padded(apple(), 44, 38)), "grav_apple": apple(13), "branch_poke": branch(),
        "bullet_seed": seeds, "drum_beating": drums()[0][3], "flower_trick": flower(14), "frenzy_plant": frenzy()[0][3], "grass_knot": knot, "grassy_glide": gliding()[0][0], "horn_leech": horns(), "ivy_cudgel": swung(cudgel).crop((8, 2, 58, 50)), "leaf_blade": sweep(BRIGHT, 6, tongues=False)[0][1], "solar_blade": sweep(SUN, 7)[0][1], "leaf_storm": storm(size=48)[0][0],
        "leaf_tornado": leafy()[0][0], "leafage": three(LEAF), "trailblaze": three(BRIGHT, 7), "magical_leaf": three("7c1468 c838a8 f468d4 ffa0e8 ffd4f6 ffffff"), "matcha_gotcha": cup, "petal_blizzard": three(PETAL, 11), "petal_dance": over(three(PETAL, 11), padded(flower(8), 38, 38)), "power_whip": tail(LEAF)[0][2].crop((14, 4, 62, 54)), "razor_leaf": sickle(s=40)[0][7], "seed_bomb": seed(14), "seed_flare": blast(BRIGHT, 6, size=42)[0][2],
        "snap_trap": trap()[0][1], "solar_beam": ray, "syrup_bomb": ball((32, 32), 13, APPLE, swirl=1.4), "trop_kick": tropic(), "wood_hammer": swung(hammer).crop((10, 2, 58, 50)),
    }


def padded(im, w, h): out = Image.new("RGBA", (w, h)); out.alpha_composite(im, ((w - im.width) // 2, (h - im.height) // 2)); return out
