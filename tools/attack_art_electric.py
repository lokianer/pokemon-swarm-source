"""Part of attack_art.py: electricity. Branched bolts with a white core, crackling balls, a web under current.
Bolts never stand in pairs, and nothing has four bent arms: both would look like signs that have no place in a game."""
import math, random
from PIL import Image
from attack_art import TAU, ball, edged, over, ramp, soft, tidy
from attack_art_fire import hand, notes, teeth, wheel
from attack_art_water import blade, put
from fusion_art import Drawing

VOLT = "944804 e09808 ffc420 ffe850 fffab4 ffffff"
FIST = "6c3404 b87008 eca818 ffd444 fff094 ffffe8"
VIOLET = "2c1478 6438d8 a07cff d4c4ff ffffff ffffff"
BLUE = "101c80 2850e0 58a0ff a4d8ff e4f8ff ffffff"


class Wire:
    """Lines under current: a white core in a coloured glow, thin ones only glow."""
    def __init__(self, w, h): self.w, self.h = w, h; self.near = [0.0] * (w * h)
    def line(self, points, wide, end=None):
        """`wide` pixels at its beginning to both sides, `end` at its end."""
        end = wide if end is None else end; n = max(1, len(points) - 1)
        for k in range(n):
            (ax, ay), (bx, by) = points[k], points[k + 1]; r = wide + (end - wide) * (k + .5) / n; dx, dy = bx - ax, by - ay; long = dx * dx + dy * dy or 1
            for y in range(max(0, int(min(ay, by) - r)), min(self.h, int(max(ay, by) + r) + 2)):
                for x in range(max(0, int(min(ax, bx) - r)), min(self.w, int(max(ax, bx) + r) + 2)):
                    u = max(0, min(1, ((x + .5 - ax) * dx + (y + .5 - ay) * dy) / long)); d = math.hypot(x + .5 - ax - dx * u, y + .5 - ay - dy * u); i = y * self.w + x; self.near[i] = max(self.near[i], (r - d) / 3.2)
        return self
    def picture(self, colours):
        c = ramp(colours) if isinstance(colours, str) else colours; im = Image.new("RGBA", (self.w, self.h)); p = im.load()
        for i, v in enumerate(self.near):
            if v > 0: p[i % self.w, i // self.w] = c[0 if v < .14 else 1 if v < .28 else 2 if v < .42 else 3 if v < .58 else 4 if v < .74 else 5]
        return tidy(im)


def zigzag(a, b, rng, rough=.22, steps=5):
    """From a to b in sharp corners, every second one to the other side."""
    (ax, ay), (bx, by) = a, b; dx, dy = bx - ax, by - ay; side = rng.choice((-1, 1)); points = [a]
    for k in range(1, steps): t = (k + rng.uniform(-.25, .25)) / steps; o = side * (-1) ** k * rng.uniform(.4, 1) * rough; points.append((ax + dx * t - dy * o, ay + dy * t + dx * o))
    return points + [b]


def around(im, colours=VOLT, i=0, count=5, inner=.62, outer=.96, seed=1, wide=1.6):
    """Small discharges that run around something, thin and bright, others in every picture."""
    w, h = im.size; wire = Wire(w, h); rng = random.Random(seed * 100 + i); count += count == 4; turn = rng.uniform(0, TAU); c = colours.split(); at = lambda a, r: (w / 2 + math.cos(a) * w / 2 * r, h / 2 + math.sin(a) * h / 2 * r)
    for k in range(count):
        if rng.random() < .15: continue
        a = turn + TAU * (k + rng.uniform(-.3, .3)) / count; way = rng.choice((-1, 1)) * rng.uniform(.7, 1.3); wire.line([at(a + way * q, inner + (outer - inner) * (math.sin(math.pi * min(1, q * .75)) if q else 0) + (rng.uniform(-.1, .1) if q else 0)) for q in (0, .2, .4, .6, .8, 1)], wide, .9)
    return over(wire.picture(" ".join((c[1], c[3], c[4], c[5], c[5], c[5]))), im)


def orb(r, colours=VOLT, frames=6, count=5, glow=5.5, speed=16, swirl=1.1):
    """A ball full of current."""
    s = round(2 * (r + glow)); return [around(ball((s, s), r, colours, i, frames, swirl), colours, i, count, r / (r + glow) * .92) for i in range(frames)], 1, speed, True, False


def shock(colours=VOLT, size=38, speed=20, seed=5):
    """A discharge to all sides: flash, long bolts, torn pieces, sparks."""
    rng = random.Random(seed); m = size / 2; ways = [(TAU * (k + rng.uniform(-.25, .25)) / 9, rng.uniform(.7, 1)) for k in range(9)]; cells = []; c = ramp(colours)
    for i in range(6):
        wire = Wire(size, size)
        for k, (a, long) in enumerate(ways):
            start, end, wide = ((0, .4, 2.6), (0, .95, 3.0), (.22, 1, 2.6), (.5, 1, 2.0), (.74, 1, 1.4), (0, 0, 0))[i]
            if not wide or i == 4 and k % 2: continue
            points = zigzag((m, m), (m + math.cos(a) * m * long, m + math.sin(a) * m * long * .94), random.Random(seed * 50 + k), .2, 6); n = len(points); wire.line(points[int(start * (n - 1)):max(2, int(end * (n - 1)) + 1)], wide, 1.1)
            if i in (1, 2): x, y = points[3]; wire.line(zigzag((x, y), (x + math.cos(a + .8) * m * .34, y + math.sin(a + .8) * m * .34), rng, .3, 3), 1.7, 1)
        im = wire.picture(colours)
        if i < 2: im.alpha_composite(ball((size, size), (4, 6.5)[i], [c[3], c[4], c[5], c[5]], swirl=0))
        p = im.load()
        for k in range(10): a = rng.uniform(0, TAU); d = m * min(.95, .25 + .17 * i + rng.uniform(0, .2)); (put(p, (size, size), m + math.cos(a) * d, m + math.sin(a) * d, c[4]), put(p, (size, size), m + math.cos(a) * d + 1, m + math.sin(a) * d, c[2])) if i > 1 else None
        cells.append(im)
    return cells, 1, speed, False, False


def thunder(seed=7, w=38, h=48, speed=17):
    """A bolt from the sky: thin forerunner, violet and white strike, yellow branches, embers of light."""
    cells = []; rng = random.Random(seed); main = [(w * (x + rng.uniform(-.04, .04)), (h - 5) * (y + rng.uniform(-.03, .03) * (0 < y < 1))) for x, y in ((.66, 0), (.42, .3), (.6, .33), (.36, .62), (.57, .64), (.44, .86), (.5, 1))]
    twigs = [zigzag(main[k], (main[k][0] + s * rng.uniform(7, 13), main[k][1] + rng.uniform(13, 19)), random.Random(k), .16, 4) for k, s in ((1, -1), (2, 1), (4, 1))]
    for i in range(6):
        halo, wire = Wire(w, h), Wire(w, h); wide = (1.5, 3.6, 3.2, 2.4, 1.6, 1.3)[i]
        if i == 1: halo.line(main, 6.4); [halo.line(q, 3.4, 1.6) for q in twigs]
        if i < 4: wire.line(main if i else main[:5], wide, wide)
        else: [wire.line([main[k], ((main[k][0] + main[k + 1][0]) / 2, (main[k][1] + main[k + 1][1]) / 2)], wide) for k in range(i - 4, 6, 2)]
        if 0 < i < 4: [wire.line(q[:len(q) - (i > 2)], wide * .62, 1) for q in twigs]
        if 0 < i < 5:
            for k in range(7): a = -math.pi * (k + .5) / 7; d = (0, 11, 13, 15, 16)[i]; x, y = w / 2, h - 5; wire.line([(x + math.cos(a) * d * (.0 if i < 3 else .6), y + math.sin(a) * d * (.0 if i < 3 else .4)), (x + math.cos(a) * d, y + math.sin(a) * d * .55)], 1.7, 1)
        cells.append(over(halo.picture(VIOLET), wire.picture(VOLT)))
    return cells, 1, speed, False, False


def sparks(colours=VOLT):
    """What stays behind something that flies: stars that go out."""
    c = ramp(colours); cells = []
    for r in (4, 3, 2, 1):
        im = Image.new("RGBA", (9, 9)); p = im.load()
        for y in range(9):
            for x in range(9):
                u, v = abs(x - 4), abs(y - 4)
                if u + v <= r and min(u, v) <= (1 if r > 2 and u + v < r else 0): p[x, y] = c[5 if u + v < r * .4 else 4 if u + v < r * .7 else 2]
        cells.append(im)
    return cells, 1, 12, False, False


def bow(colours=VOLT, frames=4, w=22, h=28):
    """An arc that flies with its bend in front."""
    cells = []
    for i in range(frames):
        rng = random.Random(i + 4); wire = Wire(w, h)
        for d, wide in ((0, 2.9), (-5, 1.6)): wire.line([(w - 4 + d - 11 * ((k - 3.5) / 3.5) ** 2 + rng.uniform(-1.8, 1.8), 2 + (h - 4) * k / 7) for k in range(8)], wide, wide * .8)
        cells.append(wire.picture(colours))
    return cells, 1, 18, True, False


def knot(colours=VOLT, frames=4, s=26):
    """Crackling current: bolts that cross in a bright point, others in every picture."""
    cells = []
    for i in range(frames):
        rng = random.Random(i + 11); wire = Wire(s, s); m = s / 2; turn = rng.uniform(0, TAU)
        for k in range(5): a = turn + TAU * k / 5 + rng.uniform(-.3, .3); wire.line(zigzag((m, m), (m + math.cos(a) * m * .92, m + math.sin(a) * m * .92), rng, .34, 4), 2.6, 1.1)
        wire.line([(m - .5, m), (m + .5, m)], 4.4); cells.append(wire.picture(colours))
    return cells, 1, 16, True, False


def flash():
    """Next to the user: a star of light that turns into a bolt."""
    cells = []; s = 40; m = 20
    for i in range(5):
        wire = Wire(s, s); long, turn, wide = ((7, .3, 2.6), (14, .15, 3.6), (19, 0, 4.2), (17, -.15, 2.6), (15, -.25, 1.5))[i]
        for k in range(10):
            a = turn + TAU * k / 10 - .3; r = long * (1 if k % 2 == 0 else .55); start = 0 if i < 3 else long * (.35 if i == 3 else .7)
            if i == 4 and k % 2: continue
            wire.line(zigzag((m + math.cos(a) * start, m + math.sin(a) * start), (m + math.cos(a) * r, m + math.sin(a) * r), random.Random(k), .1 if i < 3 else .3, 3), wide, 1)
        cells.append(wire.picture(VOLT))
    return cells, 1, 20, False, False


def whirl(colours, frames=4, s=38, arms=8):
    """A burning ball of current with blades that turn around it."""
    c = ramp(colours); cells = []; m = s / 2
    for i in range(frames):
        im = Image.new("RGBA", (s, s)); p = im.load()
        for y in range(s):
            for x in range(s):
                u, v = x + .5 - m, y + .5 - m; d = math.hypot(u, v) / m; k = (math.atan2(v, u) / TAU * arms + d * 2.4 - i / frames) % 1; edge = .58 + .4 * (1 - k) ** 1.4
                if d < edge: p[x, y] = c[5 if d < .22 else 4 if d < .36 else 3 if d < .5 else 2 if d < edge - .16 else 1]
        cells.append(around(edged(im, c[0]), colours, i, 5, .5, .95, 6))
    return cells, 1, 14, True, False


def beak():
    """Bolt Beak: a beak under current that stabs to the right."""
    c = ramp(VOLT); d = Drawing(42, 26); d.poly([(8, 5), (18, 6), (30, 9), (40, 13.6), (30, 14), (8, 14)], c[2]); d.poly([(8, 14), (30, 14), (37, 15), (26, 19), (8, 21)], c[1]); d.poly([(9, 6.4), (18, 7.4), (29, 10), (35, 12.4), (22, 11), (9, 10)], c[4]); d.path([(9, 14), (30, 14), (38, 14.2)], 1, c[0]); d.oval(15, 11.4, 1.6, .8, c[0]); upper = d.done(c[0]); cells = []
    for i in range(4):
        rng = random.Random(i + 3); wire = Wire(42, 26)
        for y in (4, 13, 22): wire.line(zigzag((12, y), (1, y + rng.uniform(-3, 3)), rng, .2, 4), 1.7, 1)
        wire.line(zigzag((20, 5), (36, 5 + rng.uniform(0, 3)), rng, .2, 4), 1.5, 1); wire.line(zigzag((20, 21), (35, 20), rng, .2, 4), 1.5, 1); cells.append(over(wire.picture("e09808 ffe850 fffab4 ffffff ffffff ffffff"), upper))
    return cells, 1, 14, True, False


def web(s=66, frames=4):
    """Electroweb: threads between eight rays, light runs along them."""
    cells = []; c = ramp(VOLT); m = s / 2; rng = random.Random(8); rays = [(TAU * (k + rng.uniform(-.18, .18)) / 9, rng.uniform(.86, 1)) for k in range(9)]
    for i in range(frames):
        im = Image.new("RGBA", (s, s)); p = im.load(); wire = Wire(s, s)
        def thread(a, b, sag, bright, n=22):
            for k in range(n + 1):
                t = k / n; x = a[0] + (b[0] - a[0]) * t; y = a[1] + (b[1] - a[1]) * t; q = 1 - sag * math.sin(math.pi * t); x, y = m + (x - m) * q, m + (y - m) * q; on = (t + bright - i / frames) % 1 < .3; put(p, (s, s), x, y, c[5 if on else 3])
        at = lambda k, r: (m + math.cos(rays[k % 9][0]) * (m - 1) * r * rays[k % 9][1], m + math.sin(rays[k % 9][0]) * (m - 1) * r * rays[k % 9][1] * .86)
        for k in range(9):
            thread((m, m), at(k, 1), 0, k * .37, 40); [thread(at(k, r), at(k + 1, r), .13, k * .21 + r) for r in (.2, .38, .56, .74, .92)]
        edged_im = Image.new("RGBA", (s, s)); q = edged_im.load()
        for y in range(s):
            for x in range(s):
                if not p[x, y][3] and any(0 <= x + a < s and 0 <= y + b < s and p[x + a, y + b][3] for a, b in ((0, -1), (1, 0), (0, 1), (-1, 0))): q[x, y] = c[1][:3] + (150,)
        for k in range(3): n = (i * 2 + k * 3) % 9; r = (.38, .74, .56)[k]; wire.line(zigzag(at(n, r), at(n + 1, r + .18), random.Random(i * 7 + k), .4, 4), 2.3, 1.2)
        cells.append(over(edged_im, im, wire.picture(VOLT)))
    return cells, 1, 10, True, False


def twister(colours=VOLT, frames=4, w=26, h=30):
    """A small tornado with current in it."""
    c = ramp(colours); cells = []
    for i in range(frames):
        im = Image.new("RGBA", (w, h)); p = im.load(); t = i / frames
        for y in range(3, h - 1):
            v = (h - 1 - y) / (h - 4); half = 2 + 9 * v ** 1.3; mid = w / 2 + 1.5 * math.sin(v * 5 + t * TAU)
            for x in range(w):
                u = (x + .5 - mid) / half
                if abs(u) > 1: continue
                n = math.sin((v * 5.2 + u * .35 - t) * TAU + math.asin(u) * .8); (p.__setitem__((x, y), c[5 if n > .75 else 4 if n > .35 else 3 if n > -.1 else 2 if n > -.6 else 1]) if n > -.86 or abs(u) < .5 else None)
        cells.append(around(edged(im, c[0]), VOLT, i, 5, .6, .95, 9))
    return cells, 1, 14, True, False


def charged(im, frames=4, count=7): return [around(widened(im, 8), VOLT, i, count, .72, .97, 4, 2.0) for i in range(frames)], 1, 14, True, False


def widened(im, by): out = Image.new("RGBA", (im.width + by, im.height + by)); out.alpha_composite(im, (by // 2, by // 2)); return out


def punch(): im = hand(FIST); return widened(im.crop(im.getbbox()), 6)


def pictures():
    small, bolt, star, crackle, low, ring = orb(8), thunder(), shock(size=28), knot(s=22), thunder(9, 26, 32, 20), shock(size=22, seed=3)
    return {
        ("electric", "fly"): small, ("electric", "orbit"): small, ("electro_shot", "stream"): small, ("electric", "hit"): star, ("electric", "wave"): ring, ("electric", "jump"): ring, ("electric", "burst"): shock(size=42), ("double_shock", "fan"): star, ("nuzzle", "mark"): star,
        ("electric", "area"): bolt, ("electric", "fall"): bolt, ("rising_voltage", "wave"): low, ("electric", "trail"): sparks(), ("electric", "fan"): bow(), ("electric", "stream"): crackle, ("electric", "lie"): crackle, ("thunder_cage", "lie"): crackle, ("electric", "mark"): flash(),
        ("aura_wheel", "area"): wheel("7a3c04 d48808 fcbc18 ffe448 fff8a8 ffffff"), ("bolt_beak", "fan"): beak(), ("bolt_strike", "fan"): whirl(VOLT), ("fusion_bolt", "fly"): whirl(BLUE), ("electro_drift", "fan"): (blade(VOLT, 1)[0], 1, 12, False, False), ("electroweb", "lie"): web(),
        ("overdrive", "wave"): notes("6c3404 e09810 ffdc40 fffbc8"), ("parabolic_charge", "wave"): orb(4, count=3, glow=3), ("zing_zap", "fan"): orb(4, count=3, glow=3), ("plasma_fists", "mark"): charged(punch()), ("thunder_punch", "mark"): charged(punch()),
        ("volt_switch", "fly"): orb(6.6, count=3, glow=3), ("wildbolt_storm", "fan"): twister(), ("zap_cannon", "fly"): orb(12, count=7, glow=6, swirl=1.6),
    }


def icons():
    bolt = lambda seed, w=34, h=48: thunder(seed, w, h)[0]; two = Image.new("RGBA", (44, 40)); two.alpha_composite(shock(size=28)[0][1], (0, 12)); two.alpha_composite(shock(size=24, seed=9)[0][1], (20, 0)); cage = Image.new("RGBA", (40, 40)); wire = Wire(40, 40); rng = random.Random(4)
    for x in (6, 15, 25, 34): wire.line(zigzag((x, 5 + abs(x - 20) * .25), (x, 35 - abs(x - 20) * .25), rng, .09, 6), 2.3)
    for y in (6, 34): wire.line([(4, y + (2 if y < 20 else -2)), (20, y - (2 if y < 20 else -2)), (36, y + (2 if y < 20 else -2))], 2.6)
    cage = wire.picture(VOLT); bite = widened(teeth("7a3c04 e0a020 fff4b0 ffffff"), 4); bite = around(bite, VOLT, 2, 6, .7, .96, 4, 2.0); fist = charged(punch())[0]; mouse = shock(size=36, seed=12)[0][1]
    clap = Image.new("RGBA", (46, 48)); clap.alpha_composite(shock(size=46, seed=3)[0][2], (0, 2)); clap.alpha_composite(bolt(12, 38, 40)[1], (4, 0)); full = Wire(36, 48); full.line([(24, 1), (9, 25), (20, 24), (10, 46)], 5.6, 2.2); slam = over(shock(VIOLET, 46)[0][1], thunder(3, 46, 46)[0][2])
    return {
        "aura_wheel": wheel(VOLT)[0][1], "bolt_beak": beak()[0][0], "bolt_strike": whirl(VOLT)[0][0], "double_shock": two, "nuzzle": shock(size=32)[0][1], "zing_zap": mouse, "electro_drift": blade(VOLT)[0][12], "electro_shot": orb(10)[0][0], "electroweb": web(48)[0][0], "fusion_bolt": whirl(BLUE)[0][0],
        "overdrive": notes("6c3404 e09810 ffdc40 fffbc8")[0][3], "parabolic_charge": orb(8, count=6)[0][1], "volt_switch": orb(9, count=5)[0][3], "plasma_fists": fist[1], "thunder_punch": fist[0], "rising_voltage": bolt(9)[1], "shock_wave": shock(VIOLET, 42, seed=8)[0][1], "supercell_slam": slam, "thunder": bolt(7)[2],
        "thunder_cage": cage, "thunder_fang": bite, "thunderbolt": full.picture(VOLT), "thunderclap": clap, "wildbolt_storm": twister(w=34, h=40)[0][0], "zap_cannon": orb(13, count=7, swirl=1.6)[0][0],
    }
