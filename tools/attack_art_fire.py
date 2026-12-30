"""Part of attack_art.py: fire. The same motives as in the games: small flames, plumes, burning ground, a meteor, magma, fists and feet that burn."""
import math, random
from PIL import Image
from attack_art import TAU, Fire, Glow, arc, edged, over, ramp, rock, soft
from fusion_art import Drawing, smooth

FIST = "5c1808 a83810 e06a1c f89a34 ffc868 fff0b8"
MAGMA = "2c1614 4c2820 744030 9c5c40 c88058"


def lit(size, tongues, t, colours):
    """Several tongues in one picture: (x, y, high, wide, seed, more...)"""
    f = Fire(*size)
    for x, y, high, wide, seed, *more in tongues: f.burn(x, y, high, wide, t, seed, **(more[0] if more else {}))
    return f.picture(ramp(colours))


def flame(colours="fire", seed=3, size=(32, 44), wide=9.5, frames=6):
    """One flying flame, its hot core is the middle of the cell."""
    w, h = size; low = h / 2 + wide * .75; return [lit(size, [(w / 2, low, low - 3, wide, seed), (w / 2 - wide * .5, low - 1, (low - 3) * .66, wide * .55, seed + 4), (w / 2 + wide * .55, low - 1, (low - 3) * .58, wide * .5, seed + 8)], i / frames, colours) for i in range(frames)], 1, 14, True, False


BED = ((7, 31, 19, 5.6, 2), (13, 33, 30, 6.8, 5), (20, 32.5, 25, 6.4, 9), (27, 32, 29, 6.2, 13), (33, 30.5, 17, 5.2, 17))


def blaze(colours="fire", frames=8, big=1.0):
    """Burning ground with several tongues and a ragged foot."""
    return [lit((round(40 * big), round(38 * big)), [(x * big, y * big, high * big, wide * big, seed) for x, y, high, wide, seed in BED], i / frames, colours) for i in range(frames)], 1, 12, True, False


def plume(colours="fire", seed=5, speed=18, big=.74):
    """A column shoots up, tears and falls apart into embers."""
    rng = random.Random(seed); bits = [(rng.gauss(0, .5), rng.uniform(.5, 1.1), rng.uniform(1.1, 2.0)) for _ in range(20)]; cells = []; w, h = round(38 * big), round(42 * big); low = h - 2
    for i in range(6):
        t = i / 5; high, wide, wild, up = ((15, 8, .7, 0), (38, 8.5, .8, 0), (38, 8, 1.15, 0), (30, 7, 1.45, 5), (20, 5.4, 1.6, 12), (0, 0, 0, 0))[i]; high *= big; wide *= big; up *= big; f = Fire(w, h)
        if high:
            f.burn(w / 2, low - up, high, wide, t, seed, wild=wild)
            for side in (-1, 1): f.burn(w / 2 + side * 3.5 * big, low - up * .6, high * (.62, .56, .5, .4, .3)[i], wide * .6, t, seed + 5 + side, angle=-math.pi / 2 + side * (.75, .5, .45, .4, .3)[i], wild=wild)
        im = f.picture(ramp(colours)[:6]); g = Glow(w, h)
        for side, fast, r in bits if i else (): here = .25 + t * .8; g.add(w / 2 + side * 17 * big * here, low - 1 - 40 * big * fast * here * (1.5 - .7 * here), r * (1.25 - .5 * t), 1)
        cells.append(over(g.picture(ramp(colours)[1:5], 4), im))
    return cells, 1, speed, False, False


def blast(colours="fire", seed=2, speed=14, size=44, smoke_of="smoke"):
    """A burst: a jagged flash, curling fire that opens in the middle, then smoke and embers."""
    rng = random.Random(seed); m = size / 2; bits = [(rng.uniform(0, TAU), rng.uniform(.65, 1.05), rng.uniform(1.1, 2.0)) for _ in range(22)]; cells = []; c = ramp(colours); grey = ramp(smoke_of)
    for i in range(7):
        t = i / 6; far = m * (.42, .82, .9, .94, .96, .98, 1)[i]; f = Fire(size, size); smoke = Image.new("RGBA", (size, size)); s = smoke.load()
        for k in range(size * size):
            x, y = k % size + .5 - m, (k // size + .5 - m) / .88; d = math.hypot(x, y) / far; a = math.atan2(y, x)
            if d > 1.15: continue
            ray = max(0, math.sin(a * 4.5 + seed + math.sin(a * 2) * .8)) ** 1.5; n = .6 * soft(x / 4.2 + 30, y / 4.2 + 30 - i * .7, seed + 3) + .4 * soft(x / 2.1 + 60, y / 2.1 + 60 - i, seed + 4)
            heat = 1.25 - d * (1.75 - .8 * ray) - .25 * (1 - n) * d if i < 2 else 1.0 - d ** 2.2 * .9 - (1.35 + .5 * t) * (1 - n) * (.62 + .5 * t) - max(0, t - .2) * 1.5 * (1 - d) + (.42, .42, .42, .34, .12, -.2, -.9)[i]
            if heat > -.5: f.heat[k] = heat - (0 if i < 3 else .1 * i - .2)
            if 2 < i < 6 and n * 1.15 - d * .22 > .42 + .075 * (i - 3) and d > .3: s[k % size, k // size] = grey[2 if y < -3 and n > .6 else 1 if n > .5 else 0]
        g = Glow(size, size)
        for a, fast, r in bits if i else (): here = m * .97 * fast * (1 - (1 - t) ** 2.2); g.add(m + math.cos(a) * here, m + math.sin(a) * here * .88 + 5 * t * t, r * (1.2 - .5 * t), 1)
        cells.append(over(smoke, f.picture(c), g.picture(c[1:5], 4)))
    return cells, 1, speed, False, False


def embers(colours="fire"):
    """What stays behind something that flies, from a small flame to a spark that goes out."""
    cells = []
    for i in range(5): g = Glow(9, 10); g.add(4.5, 6, 3.5 - .5 * i, 1.7, 1.1); g.add(5, 3.8, 2.2 - .3 * i, .8); cells.append(g.picture(ramp(colours)[(0 if i < 3 else 1):], 6 - i, grain=0))
    return cells, 1, 14, False, False


def sweep(colours="fire", seed=4, size=46, speed=18, turn=0.0, tongues=True):
    """A burning stroke that runs around half a circle: bright and sharp inside, tongues that blow off outside."""
    m = size / 2; cells = []; c = ramp(colours)
    for i in range(5):
        start, end = ((-2.7, -1.5), (-2.7, .1), (-1.9, 1.2), (-.6, 1.75), (.5, 1.95))[i]; young = (1, 1.1, 1, .7, .42)[i]; f = Fire(size, size)
        for k in range(size * size):
            x, y = k % size + .5 - m, (k // size + .5 - m) / .94; a = (math.atan2(y, x) - turn - start + .6) % TAU - .6 + start; at = (a - start) / (end - start)
            if not 0 <= at <= 1: continue
            thick = m * .62 * young * math.sin(math.pi * min(1, .06 + at * .9) ** 1.5) ** .8; out = math.hypot(x, y) - m * .53
            n = soft(a * 4.2 + 20 - i * .5, out / 7 + 20, seed) * .6 + soft(a * 9 + 50 - i, out / 3.5 + 20, seed + 2) * .4
            v = out / max(.5, thick)
            if v < -.5: continue
            f.heat[k] = (1 + v * 1.9 if v < 0 else 1.05 - v * (.95 + (1.3 * (1 - n) if tongues else .1))) - (0, 0, .06, .3, .52)[i]
        cells.append(f.picture(c))
    return cells, 1, speed, False, False


def meteor(frames=4, colours="fire", stone_colours="3c100c 7c2410 b84416 e87c28 ffc058"):
    """Comes down from the upper right: glowing rock, around it fire that streams away behind it."""
    cells = []; back = -math.atan2(50, 38)
    for i in range(frames):
        f = Fire(60, 68); t = i / frames
        for x, y, long, wide, seed in ((17, 51, 68, 15, 3), (11, 46, 46, 8, 8), (24, 55, 46, 8, 12)): f.burn(x, y, long, wide, t, seed, angle=back, round_at=.2)
        stone = Image.new("RGBA", (60, 68)); stone.paste(rock((26, 26), 10.6, i * TAU / frames / 4, 3, ramp(stone_colours), ramp(colours)[2:]), (4, 37)); cells.append(over(f.picture(ramp(colours)), stone))
    return cells, 1, 12, True, False


def boulder(r=12.5, seed=6, size=36, frames=8, fire=True):
    """Turning magma rock in flames."""
    cells = []; m = size / 2
    for i in range(frames):
        stone = rock((size, size), r, i * TAU / frames, seed, ramp(MAGMA), ramp("fire")[1:5])
        if fire: stone = over(lit((size, size), [(m, m + r * .9, m + r * .75, r * 1.2, seed), (m - r * .6, m + r * .4, r * 1.7, r * .6, seed + 3), (m + r * .65, m + r * .4, r * 1.5, r * .55, seed + 6)], i / frames, "fire"), stone)
        cells.append(stone)
    return cells, 1, 12, True, False


def bolt(colours="fire", size=(24, 30), frames=6):
    """A heavy drop of fire: round core, short flickering coat."""
    w, h = size; return [lit(size, [(w / 2, h * .74, h * .7, w * .42, 9, {"wild": .72, "round_at": .36})], i / frames, colours) for i in range(frames)], 1, 12, True, False


def star(frames=6, size=54):
    """Fire Blast: the sign of five burning strokes."""
    m = size / 2; cells = []; tips = ((-math.pi / 2, 25), (-math.pi + .14, 24), (-.14, 24), (2.2, 24), (math.pi - 2.2, 24))
    for i in range(frames):
        f = Fire(size, size)
        for k, (a, long) in enumerate(tips): f.burn(m + math.cos(a) * 1.5, m + 3 + math.sin(a) * 1.5, long, 5.6, i / frames, 3 + k * 5, angle=a, wild=.75, round_at=.3, grain=.8)
        cells.append(f.picture(ramp("fire")))
    return cells, 1, 12, True, False


def lash():
    """A whip of fire that swings from the ground up and cracks."""
    lines = [[(5, 52), (18, 56), (32, 50), (46, 40)], [(7, 54), (22, 52), (38, 40), (42, 20)], [(9, 54), (26, 46), (32, 28), (22, 10)], [(11, 52), (24, 40), (22, 20), (6, 10)]]; cells = []
    for i, points in enumerate(lines):
        way = smooth(points, 14); f = Fire(62, 62)
        for k in range(3, len(way) - 1, 3): x, y = way[k]; q = k / len(way); a = math.atan2(way[k + 1][1] - way[k - 1][1], way[k + 1][0] - way[k - 1][0]); f.burn(x, y, 9 + 11 * q, 3.2 + 1.9 * q, k * .13 % 1, 3 + k % 4, angle=a + .5 + .35 * q, wild=.9, round_at=.3, grain=.8, hot=.8)
        g = Glow(62, 62); g.line(way, lambda q: 2.2 + 1.5 * q, .7); g.add(*way[-1], 5.6, 1.6); cells.append(over(f.picture(ramp("fire")), g.picture(ramp("fire")[2:], 4)))
    return cells, 1, 14, False, False


def wheel(colours="fire", frames=6):
    """A burning ring that turns around the user, two heads with long tails."""
    cells = []
    for i in range(frames):
        f = Fire(44, 38); a = math.pi * i / frames
        for k in range(44 * 38):
            x, y = k % 44 + .5 - 22, (k // 44 + .5 - 19) / .82; b = (a - math.atan2(y, x)) % math.pi / math.pi; out = math.hypot(x, y) - 14.5; thick = 6.2 * (1 - b) ** .7 + .8; n = soft(b * 9 + 3, out / 3 + 20, 4)
            front = min(b, 1 - b) * math.pi * 14.5; round_head = 1.05 - (math.hypot(out, front) / 6.4) ** 2
            f.heat[k] = max(round_head, 1.05 - abs(out / thick) ** 1.4 - b * .75 - (1 - n) * .7 * min(1, b * 3))
        cells.append(f.picture(ramp(colours)))
    return cells, 1, 16, True, False


def heat():
    """A wave of hot air: a crescent with haze behind it."""
    cells = []
    for i in range(4):
        g = Glow(40, 24)
        for k, (r, thick, hot) in enumerate(((1, 4.4, .62), (.72, 2.7, .3), (.46, 2.0, .22))): g.line(arc(20, 4 - k * 1.5, 18 * r, .12 + .05 * k, math.pi - .12 - .05 * k, .82), lambda t: max(1, thick * max(0, math.sin(math.pi * t)) ** .7 * (1 + .18 * math.sin(t * 15 + i * TAU / 4))), hot)
        cells.append(g.picture(ramp("9c3408 e06814 ffa030 ffcc60 ffeeb0 fffcec")))
    return cells, 1, 12, True, False


def hand(colours=FIST):
    """A clenched fist, seen from its fingers."""
    c = ramp(colours); d = Drawing(38, 40)
    d.poly([(8, 23), (11, 19), (27, 18), (31, 22), (31, 31), (27, 35), (13, 35), (8, 31)], c[1])
    for k in range(4):
        x = 7.6 + k * 5.7; top = (20.4, 18.6, 18.4, 19.8)[k]; d.ribbon([(x + 2.7, top + 2), (x + 2.9, top + 6), (x + 2.9, top + 10.4)], (5.2, 5.5, 4.8), c[2]); d.ribbon([(x + 2.4, top + 1.8), (x + 2.4, top + 5)], (4, 3.2), c[3]); d.oval(x + 2.1, top + 1.4, 1.5, 1.1, c[4]); d.path([(x + 5.6, top + 2.6), (x + 5.7, top + 11)], .8, c[1])
    d.ribbon([(9.6, 31.6), (16, 31), (22.6, 29.4)], (6, 5.6, 4.8), c[1]); d.ribbon([(9.8, 31.4), (16, 30.6), (22.2, 29.2)], (4.4, 4.2, 3.4), c[3]); d.ribbon([(11, 30.4), (16, 29.8), (20.8, 28.8)], (1.6, 1.6, 1.2), c[5])
    return d.done(c[0])


def fist(colours=FIST, frames=4, fire="fire"):
    """A clenched fist in flames."""
    cells = []
    for i in range(frames): cells.append(over(lit((38, 40), [(19, 35, 36, 14, 4), (8, 33, 25, 7, 9), (31, 32, 27, 7, 13)], i / frames, fire), hand(colours)))
    return cells, 1, 14, True, False


def sole(colours=FIST):
    """The sole of a foot."""
    c = ramp(colours); d = Drawing(38, 46)
    d.ribbon([(19.6, 40), (21, 33), (19.4, 26), (17.4, 21.6)], (8.4, 7.6, 10.4, 15), c[2]); d.ribbon([(19.2, 39.6), (20.4, 33), (18.8, 26), (17, 21.8)], (5.8, 4.8, 7, 11), c[3]); d.oval(18.8, 39.4, 2.2, 2.2, c[4]); d.oval(15.6, 21.6, 3.8, 2.5, c[4])
    for x, y, r in ((10.4, 12.4, 3.3), (16.2, 9.9, 2.3), (20.9, 10.2, 2.1), (24.7, 12.2, 1.9), (27.6, 15.4, 1.7)): d.oval(x, y, r, r * 1.2, c[3]); d.oval(x - .4, y - .7, r * .55, r * .6, c[4])
    return d.done(c[0])


def foot(colours=FIST, frames=4, fire="fire"):
    """The sole of a foot in flames."""
    cells = []
    for i in range(frames): cells.append(over(lit((38, 46), [(19, 42, 40, 14, 4), (9, 36, 28, 7, 9), (30, 36, 30, 7, 13)], i / frames, fire), sole(colours)))
    return cells, 1, 14, True, False


def confetti():
    """Mind Blown: a colourful bang."""
    cells, *rest = blast(seed=7, size=34); rng = random.Random(3); bits = [(rng.uniform(0, TAU), rng.uniform(.5, 1.05), rng.choice(("ff5ca8", "58d8f0", "ffe050", "ffffff"))) for _ in range(20)]
    for i, im in enumerate(cells):
        p = im.load(); t = i / 6
        for a, fast, colour in bits:
            here = 15 * fast * (1 - (1 - t) ** 2); x, y = int(17 + math.cos(a) * here), int(17 + math.sin(a) * here * .86 + 4 * t * t)
            if i and 0 <= x < 33 and 0 <= y < 34: p[x, y] = p[x + 1, y] = ramp(colour)[0]
    return (cells, *rest)


def notes(colours="7a1408 e4560c ffb030 fff0a0"):
    """Four notes to choose from."""
    c = ramp(colours); cells = []
    for heads, flag in (((6,), False), ((6,), True), ((4, 12), False), ((4, 12), True)):
        d = Drawing(18, 20)
        for x in heads: d.oval(x, 14.6, 2.9, 2.3, c[1]); d.oval(x - .3, 14.2, 1.7, 1.2, c[2]); d.path([(x + 2.2, 14), (x + 2.2, 5)], 1.4, c[2])
        if len(heads) > 1: d.path([(6.2, 5), (14.2, 4)], 2.4, c[3])
        if len(heads) > 1 and flag: d.path([(6.2, 8.4), (14.2, 7.4)], 1.5, c[2])
        if len(heads) == 1 and flag: d.ribbon([(8.2, 4.8), (11, 7), (11.2, 10)], (2.4, 1.6, .8), c[3])
        cells.append(d.done(c[0]))
    return cells, 1, 1, False, True


def clam(colours, light):
    """A closed shell, `light` shines through its gap."""
    c = ramp(colours); d = Drawing(38, 34)
    d.poly([(13, 10), (15, 6), (23, 6), (25, 10), (34, 14), (36, 21), (30, 28), (22, 31), (16, 31), (8, 28), (2, 21), (4, 14)], c[2])
    for k in range(-3, 4): d.ribbon([(19 + k * 1.3, 9), (19 + k * 4.0, 18), (19 + k * 2.7, 29 - abs(k) * .6)], (1.4, 3.4, 1.4), c[3] if k % 2 else c[4])
    d.path([(4, 20), (12, 22), (19, 21), (26, 22), (34, 20)], 1.6, c[0]); d.path([(7, 20.6), (19, 21.2), (31, 20.6)], .9, light); d.path([(15, 8), (23, 8)], 1.6, c[5])
    return d.done(c[0])


def shell():
    """Shell Trap: a shell with fire inside."""
    im = Image.new("RGBA", (38, 44)); im.paste(clam("4c1408 9c3c14 d87428 f8a850 ffd890 fff6d8", ramp("fire")[4]), (0, 10)); return over(lit((38, 44), [(19, 26, 26, 13, 4), (10, 26, 18, 6, 9), (28, 26, 20, 6, 13)], .2, "fire"), im)


def bomb():
    """Mind Blown: the spotted head as a bomb."""
    im = Image.new("RGBA", (36, 36)); p = im.load(); white = ramp("4a3a5c 9c8cb4 cfc4e0 f2ecfa ffffff"); rng = random.Random(5); spots = [(x + (y // 7 % 2) * 3.5, y) for y in range(6, 36, 7) for x in range(3, 36, 7)]
    for y in range(36):
        for x in range(36):
            u, v = (x + .5 - 16) / 13.4, (y + .5 - 20) / 13.4; q = u * u + v * v
            if q > 1: continue
            shade = (-u * .5 - v * .6 + math.sqrt(1 - q) * .62); k = min(range(len(spots)), key=lambda s: math.hypot(16 + 13.4 * math.asin(u) / 1.3 - spots[s][0], 20 + 13.4 * math.asin(v) / 1.3 - spots[s][1])); near = math.hypot(16 + 13.4 * math.asin(u) / 1.3 - spots[k][0], 20 + 13.4 * math.asin(v) / 1.3 - spots[k][1]) < 2
            p[x, y] = ramp("c02c88 f868b8")[shade > .4] if near and k % 2 else ramp("2088b0 5cd4f0")[shade > .4] if near else white[max(1, min(4, int(shade * 5.2)))]
    edged(im, white[0]); g = Glow(36, 36); g.add(27, 8, 7.4, 1.9)
    for k in range(7): a = TAU * k / 7 + .3; g.line([(27 + math.cos(a) * r, 8 + math.sin(a) * r) for r in (3, 5, 7)], 1.9, .55)
    return over(im, g.picture(ramp("fire")))


def teeth(colours="5c2410 d89058 fff0d0 ffffff"):
    """Two long fangs and the teeth between them."""
    c = ramp(colours); d = Drawing(40, 44)
    for x, long, wide in ((8, 17, 6.4), (14.4, 7.5, 5), (20, 6, 4.6), (25.6, 7.5, 5), (32, 17, 6.4)): bend = (20 - x) * .12; d.poly([(x - wide / 2, 24), (x + wide / 2, 24), (x + bend + wide * .16, 24 + long * .6), (x + bend * 1.6, 24 + long)], c[2]); d.poly([(x + wide * .1, 24), (x + wide / 2, 24), (x + bend + wide * .16, 24 + long * .6), (x + bend * 1.6, 24 + long)], c[1]); d.path([(x - wide * .2, 25), (x - wide * .1 + bend * .5, 24 + long * .5)], 1, c[3])
    return d.done(c[0])


def fangs():
    """Fire Fang: burning teeth."""
    return over(teeth(), lit((40, 44), [(8, 27, 25, 7, 4), (15, 27, 19, 5.5, 9), (21, 27, 24, 6, 13), (27, 27, 18, 5.5, 5), (33, 27, 24, 7, 11)], .3, "fire"))


def pictures():
    small = flame(); fire, up, bang, tall = blaze(), plume(), blast(size=36), plume(big=.9)
    return {
        ("fire", "fly"): small, ("fire", "stream"): small, ("fire", "lie"): small, ("fire", "jump"): small, ("fire", "orbit"): small, ("fire_pledge", "fall"): small,
        ("fire", "hit"): up, ("fire", "wave"): up, ("fire_pledge", "burst"): tall, ("lava_plume", "wave"): tall,
        ("fire", "area"): fire, ("burn_up", "wave"): blaze(big=.72), ("flare_blitz", "fan"): fire, ("inferno", "lie"): fire, ("raging_fury", "orbit"): fire,
        ("fire", "trail"): embers(), ("fire", "fan"): flame(seed=11, size=(22, 32), wide=6.4), ("fire", "fall"): meteor(), ("fire", "burst"): bang, ("blast_burn", "wave"): blast(seed=6, size=32), ("flame_burst", "hit"): bang,
        ("fire", "mark"): sweep(), ("armor_cannon", "fly"): bolt("crimson"), ("bitter_blade", "mark"): sweep("violet", 6, turn=-.5, tongues=False), ("blaze_kick", "mark"): foot(),
        ("blue_flare", "wave"): blaze("blue", big=.72), ("blue_flare", "hit"): plume("blue", speed=16), ("burning_jealousy", "fan"): flame("envy"), ("eruption", "fall"): boulder(),
        ("fire_blast", "fly"): star(), ("fire_lash", "mark"): lash(), ("fire_punch", "mark"): fist(), ("flame_burst", "fly"): bolt(), ("searing_shot", "wave"): bolt(), ("flame_wheel", "area"): wheel(),
        ("heat_wave", "fan"): heat(), ("magma_storm", "lie"): boulder(7.6, 9, 24), ("mind_blown", "wave"): confetti(), ("mystical_fire", "stream"): flame("pink"), ("overheat", "stream"): flame("crimson"),
        ("pyro_ball", "fly"): boulder(11, 14, 32), ("sacred_fire", "fly"): flame("gold"), ("sacred_fire", "hit"): plume("gold", speed=16), ("shell_trap", "wave"): blast(seed=9, speed=12, size=34), ("temper_flare", "mark"): sweep("gold", 5),
        ("torch_song", "wave"): notes(), ("v_create", "fan"): blaze("gold"),
    }


def icons():
    big = lambda colours, seed=3: flame(colours, seed, (38, 50), 11.5)[0][2]
    ground, lone = blaze()[0][3], big("fire")
    return {
        "armor_cannon": bolt("crimson", (30, 38))[0][1], "flame_burst": bolt("fire", (30, 38))[0][1], "fusion_flare": bolt("gold", (30, 38))[0][3], "searing_shot": bolt("fire", (30, 38))[0][4],
        "bitter_blade": sweep("violet", 6, turn=-.5, tongues=False)[0][1], "blast_burn": blast()[0][1], "heat_crash": blast()[0][2], "blaze_kick": foot()[0][1], "blue_flare": blaze("blue")[0][3],
        "burn_up": ground, "flare_blitz": ground, "inferno": ground, "raging_fury": ground, "burning_jealousy": big("envy"), "eruption": boulder(14, 6, 36)[0][1], "fire_blast": star(size=48)[0][2], "fire_fang": fangs(),
        "fire_lash": lash()[0][1].crop((8, 6, 58, 56)), "fire_pledge": lone, "fire_punch": fist()[0][1], "flame_wheel": wheel()[0][1], "heat_wave": heat()[0][0], "lava_plume": plume(big=1)[0][1], "magma_storm": boulder(12.5, 9, 32)[0][2],
        "mind_blown": bomb(), "mystical_fire": big("pink"), "overheat": big("crimson"), "pyro_ball": boulder(13, 14, 36)[0][3], "sacred_fire": big("gold"), "shell_trap": shell(), "temper_flare": sweep("gold", 5)[0][1],
        "torch_song": notes()[0][3], "v_create": blaze("gold")[0][3],
    }
