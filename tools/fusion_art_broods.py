"""More pictures of fused attacks for fusion_art.py: the night swarm, the storm butterfly, the death's-head moth and the thorn brood.

All of them are drawn by this file, nothing comes from the games. The swarm is hundreds of beetles on three ribbons that wind round an
empty middle. The butterfly's wings are clouds: a few large round puffs inside a scalloped rim. The moth and the caterpillar are built
from limbs like the creatures of fusion_art_insects.py. The grounds are a forest floor with burrows, a meadow whipped by wind,
withered graveyard grass and a torn-up strip of nest."""
import functools, math, pathlib, random, sys
from PIL import Image, ImageDraw

sys.dont_write_bytecode = True
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from fusion_art import lerp, noise, ramp, smooth
from fusion_art_tree import put, tidy
from fusion_art_spirits import soft, veil
from fusion_art_shade import stage
from fusion_art_insects import BAYER, Shape, around, both, closed, curve, dash, turn, edge_at, either, glaze, glint, inside, less, paint, shift, snapped, solid, speckle

TAU = math.tau
NONE = (0, 0, 0, 0)
WHITE = (255, 255, 255, 255)
FLAT = .72           # the ground is seen from above at an angle: this much as high as wide
# Night swarm
SHELL = ((16, 10, 26, 255), (50, 30, 86, 255))          # a beetle in front, one behind
GLINT = ((180, 112, 255, 255), (238, 58, 88, 255), (232, 212, 255, 255))
HAZE = ((92, 40, 180, 110), (66, 24, 140, 150), (34, 12, 80, 170))
BEETLE = ((160, 92, 250, 255), (14, 8, 24, 255), (46, 26, 84, 255), (120, 84, 206, 255))          # lit edge, shade, shell, sheen
HUM = ((120, 70, 220, 170), (224, 204, 255, 110))
BITE = ((52, 14, 96, 255), (132, 56, 214, 255), (196, 140, 255, 255), (244, 228, 255, 255))
SOIL = ((34, 24, 34, 255), (58, 42, 46, 255), (88, 66, 56, 255), (136, 106, 78, 255), (178, 148, 104, 255))
GLOW = ((84, 36, 150, 255), (150, 80, 240, 255), (212, 164, 255, 255))
MOSS = ((40, 62, 44, 255), (62, 92, 52, 255))
LITTER = ((120, 62, 34, 255), (164, 110, 44, 255), (74, 84, 40, 255))


def thresh(x, y, shift_=0): return (BAYER[(y + shift_) % 4 * 4 + (x + shift_ * 2) % 4] + .5) / 16


@functools.lru_cache(None)
def patch(size, rx, ry, seed, bay=.3, dy=0):
    """For every pixel how far out it lies in a patch that is no circle (1 is its rim)."""
    w, h = size; mx, my = w / 2, h / 2 + dy; q = [9.0] * (w * h)
    for y in range(h):
        for x in range(w):
            ex, ey = (x + .5 - mx) / rx, (y + .5 - my) / ry; r = math.hypot(ex, ey)
            if r < 1.15: q[y * w + x] = r / edge_at(math.atan2(ey, ex), seed, bay)
    return q


# Night swarm ----------------------------------------------------------------------------------------------------------------------
def beetle(p, size, x, y, ux, uy, front=True, kind=0, big=True):
    """A small beetle that looks along (ux, uy): a dark shell, a head, a glint on its back."""
    x, y = int(x), int(y); c = SHELL[0 if front else 1]; sx = 1 if ux >= 0 else -1; sy = 1 if uy >= 0 else -1
    if abs(ux) >= abs(uy): cells = ((0, 0), (-sx, 0), (0, 1), (-sx, 1)) + (((sx, 0),) if big else ()); head = (sx * (2 if big else 1), 1 if uy > .35 else 0)
    else: cells = ((0, 0), (1, 0), (0, -sy), (1, -sy)) + (((0, sy),) if big else ()); head = (0 if ux < .35 else 1, sy * (2 if big else 1))
    for i, j in cells: put(p, size, x + i, y + j, c, True)
    put(p, size, x + head[0], y + head[1], c, True)
    if front and kind < 3: put(p, size, x, y, GLINT[kind], True)


def big_beetle(im, x, y, way, k, beat):
    """A beetle one recognises: a dark shell with a lit violet edge and a seam, wings held open above it, a head with red eyes, legs."""
    size = im.size; s = Shape(size, k, x, y); wings = Shape(size, k, x, y)
    for side, lift in ((1, 0), (-1, 1)): wings.line([(-way * 1, -2.5), (-way * (3 + side * 2), -5.5 - beat - lift), (-way * (5.5 + side * 3), -7 - beat * 2 + lift)], [1.4, 3, 1.2])
    m = wings.mask(100); im.paste(HUM[0], None, around(m)); im.paste(HUM[1], None, m)
    legs = Shape(size, k, x, y)
    for u in (-3, 0, 3): legs.line([(u, 2), (u - way * 1.5, 5.4)], [1.3, 1.1])
    im.paste(SHELL[0], None, legs.mask(80))
    shell = s.oval(-way * .5, 0, 5, 3.6).mask(); paint(im, shell, BEETLE, deep=1)
    head = Shape(size, k, x, y).oval(way * 5, .6, 2.4, 2.2).line([(way * 6.5, -.5), (way * 9, -2.5)], [1.2, 1]).mask(); paint(im, head, BEETLE, light=False)
    im.paste(BEETLE[0], None, both(Shape(size, k, x, y).line([(-way * 5, -.6), (way * 3, -1.4)], [1, 1]).mask(60), inside(shell)))
    p = im.load(); put(p, size, int(x + way * 5.4 * k), int(y), GLINT[1], True); put(p, size, int(x + way * 4.2 * k), int(y + 1.2 * k), GLINT[1], True); put(p, size, int(x - way * 2 * k), int(y - 2.2 * k), GLINT[2], True)


@functools.lru_cache(None)
def night_swarm(frame, size=(76, 96), count=150):
    """A whirling column of beetles, wider at the top: a body of dark violet haze gives it its shape, three wide bands of small
    beetles wind round it, and in front of them fly a dozen large ones with open wings and red eyes."""
    w, h = size; im = Image.new("RGBA", size); p = im.load(); cx = w / 2; foot = h - 4; high = 84
    def wide(s): return 5.5 + 27 * s ** .8
    for y in range(4, h - 2):          # the haze, and the bands that wind round it
        s = (foot - y) / high; r = wide(max(0, s)) + 1.5 * math.sin(y / 5 + frame * TAU / 8)
        for x in range(w):
            u = (x + .5 - cx) / r
            if abs(u) > 1 or s > 1.02: continue
            a = math.asin(u); band = (1.3 * s - a / TAU + frame / 24) * 3 % 1; n = soft(x / 5 + frame * .6, y / 4, 3)
            if band < .4 and abs(u) < .97 - .05 * n: p[x, y] = HAZE[2] if .07 < band < .33 and n < .7 else HAZE[1]
            elif n < .5 and abs(u) < .84: p[x, y] = HAZE[0]
    small = []
    for j in range(3):
        for i in range(count):
            s = (i + noise(i, 1)) / count; t = noise(i, 2); a = math.pi * (noise(i, 5) - .5) * .96; band = (1.3 * s - a / TAU + frame / 24) * 3 % 1
            if not .05 < band < .36 or (i + j) % 3 != frame % 3 and noise(i, j, 9) < .3: continue
            r = wide(s); small.append((cx + math.sin(a) * r, foot - s * high + (t - .5) * 2, i + j))
    for x, y, i in small: beetle(p, size, x, y, -1, -.3, True, i % 5 if i % 2 else 9, i % 3 == 0)
    large = []
    for k in range(20):          # the large ones fly round it once in eight pictures
        s = .08 + .88 * ((k * 13) % 20 + .5) / 20; a = TAU * (k * .618 + frame / 8); z = math.sin(a); r = wide(s) * 1.04
        if z > -.05: large.append((z, cx + math.cos(a) * r, foot - s * high + z * r * .16 - 2, -1 if z > 0 else 1, k))
        else: beetle(p, size, cx + math.cos(a) * r, foot - s * high - 2, 1, 0, False, 9, True)
    for z, x, y, way, k in sorted(large):
        if 7 < x < w - 7 and 9 < y: big_beetle(im, x, y, way if abs(z) > .3 else (1 if math.cos(TAU * (k * .618 + frame / 8)) < 0 else -1) * (1 if z > 0 else -1), .78 + .3 * max(0, z), (frame + k) % 2)
    p = im.load()
    for i in range(12):          # those that crawl out of the ground
        t = (frame + i * 3) % 8; x = cx + (noise(i, 7) - .5) * 30; x += (cx - x) * t / 9; y = h - 2 - (i % 3)
        beetle(p, size, x, y, 1 if x < cx else -1, 0, True, i % 4, i % 2 == 0)
    return snapped(tidy(im, 2))


def swarm_bite(frame, size=(44, 44)):
    """A few beetles fall on one spot, their jaws leave two curved violet cuts back to back, then they are gone."""
    im = Image.new("RGBA", size); mx = my = 22; thick = (0, 2.6, 4.4, 3.4, 2.4, 0)[frame]; gap = (0, 10, 6.5, 7.5, 9, 0)[frame]; long = (0, .55, 1, 1, .8, 0)[frame]
    if thick:
        cuts, cores = Shape(size), Shape(size)
        for way in (1, -1):
            at = lambda t: turn(mx + way * (gap + 9 * (1 - math.cos(t * 1.25))), my + t * 15 * long, .42, mx, my); pts = [at(t) for t in (-1, -.6, -.25, 0, .25, .6, 1)]
            cuts.line(pts, [.5, thick * .8, thick, thick * .8, .5]); cores.line(pts[1:-1], [.4, thick * .45, .4])
            for t in (-.5, 0, .5):          # the marks of teeth
                (x, y), (u, v) = at(t), turn(mx + way * (gap - 2.6 - thick * .3 + 9 * (1 - math.cos(t * 1.25))), my + t * 15 * long + .5, .42, mx, my); cuts.poly([(x - 1.2, y - 1.4), (u, v), (x + 1.2, y + 1.6)])
        cuts, cores = cuts.mask(100), cores.mask(100)
        if frame < 4: im.paste(BITE[0], None, around(cuts)); im.paste(BITE[1], None, cuts); im.paste(BITE[2], None, inside(cuts)); im.paste(BITE[3], None, both(cores, inside(cuts)))
        else: cuts = both(cuts, speckle(size, .6, 4, 3)); im.paste(veil(BITE[0], 170), None, around(cuts)); im.paste(veil(BITE[1], 170), None, cuts)
    p = im.load()
    for j in range(5):          # the beetles
        a = TAU * (j + .3) / 5 + .4; far = (19, 13, 6, 11, 17, 21)[frame] * (.8 + .3 * noise(j, 2)); x, y = mx + math.cos(a) * far, my + math.sin(a) * far; way = -1 if frame < 3 else 1
        if frame == 5 and j % 2: continue
        if 2 < x < 41 and 2 < y < 41: beetle(p, size, x, y, math.cos(a) * way, math.sin(a) * way, True, j % 3, True)
    for j in range(6 if frame in (2, 3, 4) else 0):          # drops of red
        a = TAU * j / 6 + 1; far = (0, 0, 7, 12, 16)[frame] * (.7 + .5 * noise(j, 5)); x, y = int(mx + math.cos(a) * far), int(my + math.sin(a) * far * .9)
        put(p, size, x, y, GLINT[1], True); put(p, size, x, y - 1, BITE[0] if frame < 4 else NONE, True); put(p, size, x + 1, y, BITE[0], True)
    return snapped(tidy(im, 2))


@functools.lru_cache(None)
def floor_plan(size, seed):
    """Where the forest floor is torn and where the burrows lie: rips that wander from burrow to burrow, each a list of points."""
    w, h = size; rng = random.Random(seed); mx, my = w / 2, h / 2; holes = []
    while len(holes) < 9:
        a = TAU * rng.random(); r = math.sqrt(rng.uniform(.03, .62)); x, y = mx + math.cos(a) * r * 96, my + math.sin(a) * r * 62
        if all(abs(x - u) > 30 or abs(y - v) > 20 for u, v in holes): holes.append((x, y))
    holes.sort(); rips = []
    for i, (x, y) in enumerate(holes):
        near = sorted((o for o in holes if o[0] > x), key=lambda o: math.hypot(o[0] - x, (o[1] - y) * 1.5))[:1 if i % 3 else 2]
        for u, v in near:
            pts = [(x, y)]; n = max(2, int(math.hypot(u - x, v - y) / 13))
            for k in range(1, n): t = k / n; pts.append((lerp(x, u, t) + rng.uniform(-6, 6), lerp(y, v, t) + rng.uniform(-6, 6) + 7 * math.sin(t * math.pi) * (1 if i % 2 else -1)))
            rips.append(pts + [(u, v)])
    for i in (0, 3, 6, 8):          # rips that run out to the rim
        x, y = holes[i]; a = math.atan2(y - my, x - mx) + rng.uniform(-.5, .5); pts = [(x, y)]
        for k in range(1, 4): a += rng.uniform(-.5, .5); pts.append((pts[-1][0] + math.cos(a) * 12, pts[-1][1] + math.sin(a) * 8))
        rips.append(pts)
    return holes, rips


@functools.lru_cache(None)
def cicada_web(frame, size=(208, 150), seed=8):
    """A dark forest floor: torn earth, burrows that glow violet from below, beetles that crawl along the rips. 0-3 it tears open
    from the middle, 4-7 the burrows glow in turn and the beetles walk (loop), 8-9 it closes."""
    w, h = size; mx, my = w / 2, h / 2; im = Image.new("RGBA", size); p = im.load(); grown, beat, fade = stage(frame, 4, 4); g = min(1, grown); b = beat or 0
    q = patch(size, 100, 70, seed, .3); holes, rips = floor_plan(size, seed)
    kept = Shape(size)          # the floor stays whole round rips and burrows
    for pts in rips: kept.line(pts, [9, 9])
    for x, y in holes: kept.oval(x, y, 13, 9)
    kept = kept.mask().load()
    for y in range(h):
        for x in range(w):
            d = g - q[y * w + x]
            if d <= 0: continue
            n = soft(x / 13, y / 8, seed); fine = soft(x / 3.2, y / 2.4, seed + 1); gap = soft(x / 24, y / 15, seed + 2)
            if not kept[x, y] and (gap > .66 or d < .2 and fine + d * 3 < .62): continue
            if fade and (fine > (.6, .42)[fade - 1] or thresh(x, y) < .25 * fade): continue
            c = MOSS[0 if fine < .5 else 1] if n > .64 else SOIL[1] if n > .36 else SOIL[0] if fine < .62 else SOIL[2]
            p[x, y] = veil(c, 170) if fade == 2 else c
    edge = less(solid(im), inside(solid(im))); im.paste(SOIL[0] if fade < 2 else veil(SOIL[0], 170), None, edge); p = im.load()
    floor = solid(im)
    def near(x, y, slack=.1): return 0 <= int(x) < w and 0 <= int(y) < h and q[int(y) * w + int(x)] < g - slack
    for j in range(60):          # what lies on it
        x, y = int(mx + (noise(j, seed, 1) - .5) * 180), int(my + (noise(j, seed, 2) - .5) * 124)
        if not near(x, y, .06) or fade == 2: continue
        c = LITTER[j % 3]; put(p, size, x, y, c, True); put(p, size, x + 1, y, c, True); put(p, size, x + (1 if j % 2 else 0), y - 1, c, True); put(p, size, x + 2, y + (j % 2), SOIL[0], True)
    torn, lit = Shape(size), Shape(size)
    for j, pts in enumerate(rips):
        pts = [q_ for q_ in pts if near(*q_, .04)]
        if len(pts) < 2: continue
        torn.line(pts, [1, 3.2, 2, 3.4, 1.6, 2.8, .8])
        if beat is not None and (j + b) % 4 < 2 or frame == 3: lit.line(pts, [.6, 1.2, .8, 1.3, .6])
    torn = both(torn.mask(110), floor); rim = both(less(either(shift(torn, 0, -1), shift(torn, -1, -1)), torn), floor); low = both(less(shift(torn, 1, 1), torn), floor)
    crumbs = speckle(size, .5, seed + 5, 2.2)
    im.paste(SOIL[3] if fade < 2 else veil(SOIL[3], 170), None, rim); im.paste(SOIL[4] if fade < 2 else veil(SOIL[3], 170), None, both(rim, crumbs)); im.paste(SOIL[0], None, low)
    im.paste((14, 8, 22, 255) if not fade else veil(SOIL[0], 170), None, torn)
    if not fade: im.paste(GLOW[0], None, both(lit.mask(90), torn)); im.paste(GLOW[1], None, both(lit.mask(90), inside(torn)))
    for j, (x, y) in enumerate(sorted(holes, key=lambda o: o[1])):          # burrows: one looks at their far wall, which the light from below catches
        if not near(x, y, .12): continue
        rx, ry = 5 + (j * 5 % 4), 3.6 + (j * 5 % 4) * .5; lvl = (0, 1, 2, 1)[(b + j) % 4] if beat is not None else (0, 0, 0, 1)[frame] if not fade else 0
        if fade: rx, ry = rx * (.8, .55)[fade - 1], ry * (.8, .55)[fade - 1]
        hole = Shape(size).oval(x, y, rx, ry).oval(x + rx * .55 * (1 if j % 2 else -1), y + ry * .3, rx * .62, ry * .7).oval(x - rx * .5 * (1 if j % 2 else -1), y - ry * .25, rx * .5, ry * .6).mask()
        if lvl == 2: glaze(im, both(less(shift(shift(hole, 0, -4), 0, -3), hole), speckle(size, .7, j, 2.4)), veil(GLOW[1], 110)); glaze(im, less(shift(hole, 0, -3), hole), veil(GLOW[1], 150))
        mound = Shape(size)
        for k in range(6): a = math.pi * (k + .5) / 6; mound.oval(x + math.cos(a) * (rx + 2.6), y + 1 + math.sin(a) * (ry + 2.4), 2 + noise(j, k) * 1.8)
        paint(im, less(mound.mask(), hole), (SOIL[0], SOIL[2], SOIL[3], SOIL[4]))
        im.paste((12, 6, 20, 255), None, hole); wall = less(hole, shift(hole, 0, 2 + lvl))
        im.paste(GLOW[0], None, less(hole, shift(hole, 0, 4 + lvl))); im.paste(GLOW[1], None, wall)
        if lvl: im.paste(GLOW[2], None, less(wall, shift(hole, 0, lvl)) if lvl == 2 else both(wall, Shape(size).oval(x, y - ry, rx * .6, ry).mask()))
    p = im.load()
    for j, pts in enumerate(rips):          # beetles walk beside the rips
        line = curve(pts, 1); n = len(line)
        for k in range(0, n - 4, 13):
            i = k + (b * 13 // 4 if j % 2 else 12 - b * 13 // 4) + j % 5
            if not 2 <= i < n - 2: continue
            (x0, y0), (x1, y1) = line[i - 2], line[i + 2]; far = math.hypot(x1 - x0, y1 - y0) or 1; ux, uy = (x1 - x0) / far * (1 if j % 2 else -1), (y1 - y0) / far * (1 if j % 2 else -1); x, y = line[i][0] - uy * 3.4, line[i][1] + ux * 2.6 - 1
            if not near(x, y, .08) or fade and (j + k) % (4 - fade) == 0: continue
            [put(p, size, int(x) + i_, int(y) + j_, SOIL[3], True) for i_ in (-2, -1, 0, 1, 2) for j_ in (-1, 0, 1, 2) if abs(i_) + abs(j_ - .5) < 3.6]
            beetle(p, size, x, y, ux, uy, True, (j + k) % 3, True)
    return snapped(tidy(im, 3))


# Storm butterfly ------------------------------------------------------------------------------------------------------------------
NAVY = (8, 18, 58, 255)
SKY = (ramp("0a164a 0a164a 10205c 10205c"), ramp("0a164a 0e1c58 183478 2c589c"), ramp("0a164a 163070 2454a4 4c8ccc"), ramp("0a164a 204c98 3080c4 70c4e0"), ramp("0a164a 2c78b8 5cbcdc c4f4f4"))          # the bands of a wing from its rim to its root: line, shade, body, light
BOLT = ((130, 244, 236, 255), (255, 255, 255, 255))
CLOUDS = (ramp("0c1c4c 142a6c 1c3c8c 3058a8"), ramp("0c1c4c 1c3c8c 2c64b4 58a0d8"), ramp("0c1c4c 186c9c 2cb4c8 8ceae4"), ramp("0c1c4c 58b4d0 c4f0f4 ffffff"))          # the puffs of a wing from its root to its rim
RIM = ((244, 254, 255, 255), (112, 226, 232, 255))
PUFF = ramp("2c6c94 a4cce0 e4f2f8 ffffff")
WIND = ((236, 254, 255, 255), (140, 232, 236, 255), (60, 170, 196, 170), (20, 110, 140, 255))
FOREWING = ((2, -6), (13, -23), (30, -39), (48, -47), (58, -45), (60, -37), (55, -25), (50, -13), (40, -3), (22, 3), (3, 1))
HINDWING = ((3, 0), (22, 5), (39, 4), (46, 11), (46, 22), (40, 31), (33, 37), (29, 46), (24, 41), (18, 32), (10, 24), (3, 13))
LEAFLET = ramp("164c28 3c9440 8cd050 d8f890")


def cloud_wing(im, new, to, points, root, scallops, cut=None, seed=0):
    """A wing that is a storm sky: layered bands of cloud that follow its outline, dark navy towards the rim, veins like
    lightning, a torn white hem."""
    def at(q, f): return to((root[0] + (q[0] - root[0]) * f + (1 - f) * 3 * math.sin(f * 9 + seed), root[1] + (q[1] - root[1]) * f))
    def shape(f):
        s = new().poly(closed([at(q, f) for q in points]))
        for a, b, r in scallops:
            for k in range(a, b):
                for t in (0, .5): x, y = at((lerp(points[k][0], points[k + 1][0], t), lerp(points[k][1], points[k + 1][1], t)), f); s.oval(x, y, r * (.5 + .5 * f))
        return s.mask()
    m = shape(1); m = both(m, cut) if cut else m; m1 = inside(m); m2 = inside(m1)
    if not cut: im.paste(NAVY, None, around(m))
    im.paste(SKY[0][2], None, m)
    for f, tones in zip((.86, .7, .53, .35), SKY[1:]): paint(im, both(shape(f), m2), tones, line=False, deep=1)
    veins, cores = new(), new()
    for i in range(2, len(points) - 2):          # veins like lightning
        (x0, y0), (x1, y1) = root, points[i]; far = math.hypot(x1 - x0, y1 - y0); nx, ny = -(y1 - y0) / far, (x1 - x0) / far; n = max(3, int(far / 8))
        pts = [to((lerp(x0, x1, t / n * .92) + nx * (2.2 if t % 2 else -2.2) * (0 < t < n), lerp(y0, y1, t / n * .92) + ny * (2.2 if t % 2 else -2.2) * (0 < t < n))) for t in range(n + 1)]
        for a, b in zip(pts, pts[1:]): veins.line([a, b], [1, 1])
        cores.line([pts[0], pts[1]], [1, 1])
    im.paste(BOLT[0], None, both(veins.mask(50), m2)); im.paste(BOLT[1], None, both(cores.mask(50), m2))
    hem = less(m, m1); im.paste(SKY[0][0], None, less(m1, m2)); im.paste(RIM[1], None, hem); im.paste(RIM[0], None, both(hem, speckle(im.size, .7, seed + 3, 2.4)))
    return m


@functools.lru_cache(None)
def storm_butterfly(frame, size=(144, 108), k=1.0):
    """One large butterfly seen from the front, turned a little to the left: its wings are storm clouds in navy and turquoise with
    white rims, its two long tails turn into wind. 0-3 it unfolds out of a cloud, 4-9 it beats its wings (loop), 10-11 the wind
    takes it."""
    w, h = size; mx, my = w * .52, h * .5; im = Image.new("RGBA", size)
    s = (.24, .5, .8, 1, 1, .9, .7, .56, .72, .92, 1, 1)[frame]; bob = (0, 0, 0, 0, 0, -1, -2, -2, -1, 0, 0, 0)[frame] * k; gone = max(0, frame - 9); ph = TAU * (frame - 4) / 6
    def new(): return Shape(size, k, mx, my + bob)
    cut = speckle(size, (.56, .4)[gone - 1], 31, 1, -gone * 9, 0).resize(size) if gone else None
    if gone: cut = Image.new("L", size); cut.putdata([255 if soft((i % w - gone * 10) / 13, (i // w) / 2.6, 31) < (.56, .42)[gone - 1] else 0 for i in range(w * h)])
    for side, wide in ((1, .8), (-1, 1.0)):          # the far wings are narrower
        g = (.3, .52, .8, 1)[frame] if frame < 4 else 1
        def fore(q): x, y = q; return (side * x * (s if frame >= 4 else g) * wide + gone * 5, (y - (1 - s) * x * .45) if frame >= 4 else y * g)
        def hind(q): x, y = q; return (side * x * ((.3 + .7 * s) if frame >= 4 else g) * wide + gone * 5, (y + (1 - s) * x * .1) if frame >= 4 else y * g)
        tip = hind(HINDWING[7]); sway = 2.5 * math.sin(ph + side)
        if frame >= 1 and gone < 2: paint(im, new().line([hind(HINDWING[6]), tip, (tip[0] + side * 1.5, tip[1] + 5)], [6, 3.4, 1.6]).mask(), SKY[3])
        if frame >= 2 and k > .6:          # the tail runs out into a long curl of wind
            x0, y0 = tip[0] + side * 1.5, tip[1] + 3; far = (.5, .8, 1, 1, 1, 1, 1, 1, 1, 1.1)[min(frame, 11) - 2]
            path = [(x0, y0), (x0 + side * 7 * far, y0 + 2.5), (x0 + side * (17 + sway) * far, y0 - 1), (x0 + side * (24 + sway) * far, y0 - 8 * far), (x0 + side * (21 + sway) * far, y0 - 14 * far), (x0 + side * (15 + sway) * far, y0 - 12 * far), (x0 + side * (16 + sway) * far, y0 - 8 * far)]
            m = new().line(path, [2.4, 2.2, 2, 1.6, 1.2, 1]).mask(90); m = both(m, cut) if cut else m; core = both(new().line(path[:5], [1, 1]).mask(60), m)
            im.paste(veil(WIND[3], 170), None, around(m)); im.paste(WIND[1], None, m); im.paste(WIND[0], None, core)
            m = both(new().line([(q[0] - side * 3, q[1] + 3.5) for q in path[1:4]], [1, 1.2, .8]).mask(80), speckle(size, .7, 5 + frame, 3)); im.paste(WIND[2], None, m)
        if frame: cloud_wing(im, new, hind, HINDWING, (5, 6), ((2, 6, 3.4),), cut, 1); cloud_wing(im, new, fore, FOREWING, (4, -4), ((3, 8, 4.2),), cut, 2)
    if gone < 2 and frame:          # body, collar and feelers
        feel = new()
        for side in (1, -1): feel.line([(side * 1.5, -13), (side * 6, -24), (side * 13, -29), (side * 17, -26)], [1.3, 1.2, 1.2, 1.2]).oval(side * 17, -25.5, 1.5)
        m = feel.mask(80); m = both(m, cut) if cut else m; im.paste(NAVY, None, around(m)); im.paste(CLOUDS[2][2], None, m)
        body = new().line([(0, -8), (0, 2), (.6, 12), (1.2, 24)], [6.4, 6.8, 4.6, 1.6]).oval(0, -11.5, 3.9, 3.6).mask(); body = both(body, cut) if cut else body
        paint(im, body, SKY[2], deep=2)
        bands = new()
        for v in (4, 8, 12, 16, 20): bands.line([(-4, v), (4, v)], [1, 1])
        im.paste(CLOUDS[2][2], None, both(bands.mask(70), inside(body)))
        collar = new()
        for u, v, r in ((-3.4, -5.5, 2.8), (3.4, -5.5, 2.8), (0, -4.4, 3), (-5.4, -2.6, 2.2), (5.4, -2.6, 2.2)): collar.oval(u, v, r)
        collar = collar.mask(); collar = both(collar, cut) if cut else collar; paint(im, collar, PUFF)
        p = im.load()
        if k > .6 and not gone:
            for side in (-1, 1): put(p, size, int(mx + side * 2 - .5), int(my + bob - 12), RIM[0], True)
    if frame < 4:          # the cloud it comes out of
        n = (9, 7, 5, 3)[frame]; r0 = (14, 11, 8, 5)[frame]; far = (17, 27, 38, 48)[frame]
        if frame == 0: paint(im, new().oval(0, 0, 20, 15).mask(), (PUFF[0], PUFF[1], PUFF[1], PUFF[2]))
        for j in sorted(range(n), key=lambda j: math.sin(TAU * j / n + .4 + frame * .5)): a = TAU * j / n + .4 + frame * .5; paint(im, new().oval(math.cos(a) * far * (.7 + .5 * noise(j, 3)), 2 + math.sin(a) * far * .62, r0 * (.8 + .4 * noise(j, 4))).mask(), PUFF, deep=3)
        if frame < 2: paint(im, new().oval(-3, -4, (13, 8)[frame]).mask(), PUFF, deep=3)
    if gone:
        a = im.getchannel("A").point(lambda v: 0 if not v else (170, 110)[gone - 1]); im.putalpha(a)
    return snapped(tidy(im, 3))


def arc_at(cx, cy, r, a): return cx + math.cos(a) * r, cy + math.sin(a) * r


GUSTS = ((8, 52, 9.5, 0), (24, 38, 7.5, 1), (40, 27, 6, 0), (16, 20, 4.5, 2))          # where a streak leaves the ground, how high it rolls, how broad it is, how late it comes


def wing_gust(frame, size=(80, 60)):
    """One rolling gust seen from the side that blows to the right: broad streaks like strokes of a brush leave the ground, curl
    over at the upper right and fray. They are translucent inside, with a white core and a dark turquoise edge, and carry torn
    grass and leaves along."""
    w, h = size; im = Image.new("RGBA", size); go = (0, 1, 3, 8, 13, 18, 22, 25)[frame]; faint = max(0, frame - 3)
    for j, (x0, high, broad, late) in sorted(enumerate(GUSTS), key=lambda g: -g[1][1]):
        t = min(1, max(0, (frame + 1 - late * .6) / 3)); broad *= (1, 1, 1, .92, .78, .62, .46, .3)[frame]
        if t <= 0: continue
        x0 += go * (.6 + j * .16); reach = high * .78
        path = [(x0, h - 1), (x0 + reach * .1, h - 1 - high * .42), (x0 + reach * .32, h - 1 - high * .8), (x0 + reach * .66, h - 1 - high), (x0 + reach * 1.0, h - 1 - high * .93), (x0 + reach * 1.22, h - 1 - high * .76), (x0 + reach * 1.2, h - 1 - high * .6), (x0 + reach * 1.06, h - 1 - high * .62)]
        line = curve(path, .5); line = line[:max(4, int(len(line) * t))]; n = len(line); pts = [line[int(i * (n - 1) / 9)] for i in range(10)]
        tube = Shape(size).line(pts[:8], [broad * .35, broad * .8, broad, broad * .9, broad * .4]).mask(100); hairs = Shape(size)
        for i, off in enumerate((-.9, -.4, .1, .55, .95)):          # the hairs of the brush: each ends somewhere else
            end = (1, .66, .9, .56, .78)[(i + j) % 5]; m_ = max(4, int(n * end)); own = []
            for q in range(0, m_, 5):
                (xa, ya), (xb, yb) = line[max(0, q - 3)], line[min(n - 1, q + 3)]; far = math.hypot(xb - xa, yb - ya) or 1; u = q / n; wide_ = broad * .5 * off * min(1, .3 + u * 2.4) * (1 + .5 * max(0, u - .7))
                own.append((line[q][0] - (yb - ya) / far * wide_, line[q][1] + (xb - xa) / far * wide_))
            if len(own) > 2: hairs.line(own, [1, broad * .26 + .6, broad * .2 + .6, .7])
        hairs = hairs.mask(100); core = Shape(size).line(pts[:8], [.6, broad * .16, broad * .2, .6]).mask(110); whole = either(both(tube, speckle(size, .6, 3 + j + frame, 3.4)), hairs)
        layer = Image.new("RGBA", size); edge = less(less(around(whole), shift(whole, -1, -1)), shift(whole, 0, -1))          # a dark edge only where it leads
        layer.paste(veil(WIND[1], 110), None, whole); layer.paste(veil(WIND[1], 170) if faint < 3 else veil(WIND[1], 110), None, hairs); layer.paste(veil(WIND[0], 170 if faint < 2 else 110), None, inside(hairs))
        layer.paste(WIND[3] if faint < 2 else veil(WIND[3], 170), None, less(around(hairs), whole) if faint > 3 else less(around(whole), edge))
        if faint < 3: layer.paste(WIND[0], None, both(core, whole))
        im.alpha_composite(layer)
    p = im.load()
    for j in range(8):          # leaves and blades of grass it carries along
        t = frame + j * .7; a = 2.2 - t * .42 - j * .3; r = 14 + j * 3.4; x, y = 20 + go + j * 4 + math.cos(a) * r * .6 + t * 2.4, h - 8 - abs(math.sin(a)) * r - t * 1.2
        if not (3 < x < w - 4 and 3 < y < h - 2) or frame == 0 and j > 2 or frame == 7 and j % 2: continue
        ux, uy = math.cos(t * 1.3 + j) * 2.8, math.sin(t * 1.3 + j) * 1.8
        if j % 3 == 2: dash(im, (x - ux * 1.3, y - uy * 1.3), (x + ux * 1.3, y + uy * 1.3), LEAFLET[1]); continue
        m = Shape(size).line([(x - ux, y - uy), (x + ux, y + uy)], [1, 2.8, 1]).mask(80); im.paste(LEAFLET[0], None, around(m)); im.paste(LEAFLET[2 if j % 2 else 3], None, m)
    for j in range(8 if frame < 4 else 0):          # the grass it tears at
        x = 5 + j * 6.5 + noise(j, 8) * 3; dash(im, (x, h - 1), (x + 3 + frame, h - 4 - j % 3), LEAFLET[0]); dash(im, (x + 1, h - 1), (x + 4 + frame, h - 4 - j % 3), LEAFLET[2])
    return snapped(tidy(im, 2))


@functools.lru_cache(None)
def wind_field(size, seed):
    """For every pixel of the whipped meadow: how far out it lies, how far along the wind, on which band, whether it is a puddle."""
    w, h = size; q = patch(size, 100, 70, seed, .26); out = [None] * (w * h)
    for y in range(h):
        for x in range(w):
            if q[y * w + x] > 1.02: continue
            u = x + 20 * math.sin(y / 34 + 1); v = y - 16 * math.sin(x / 54 + .6) - 6 * math.sin(x / 21 + 2) + x * .16
            wet = soft(u / 30, v / 11, seed + 2) - .1 * abs(math.sin(v * TAU / 36))
            out[y * w + x] = (q[y * w + x], u, v, wet)
    return out


SHADE = ((22, 40, 98, 110), (16, 30, 84, 150), (12, 22, 66, 170))
POOL = ((96, 206, 226, 170), (60, 160, 206, 170), (16, 92, 132, 255), (236, 254, 255, 255))
BLADE = ((20, 84, 60, 255), (52, 144, 76, 255), (130, 212, 104, 255), (214, 250, 170, 255))


@functools.lru_cache(None)
def storm_wing_web(frame, size=(208, 150), seed=12):
    """A meadow under the shade of a storm cloud: grass laid flat by the wind in long sweeping bands, shallow puddles between
    them with rings of drops, white gusts that run along the bands. 0-3 the shade spreads, 4-7 the gusts run (loop), 8-9 it clears."""
    w, h = size; im = Image.new("RGBA", size); p = im.load(); grown, beat, fade = stage(frame, 4, 4); g = min(1, grown); b = beat or 0; f = wind_field(size, seed); wet = Image.new("L", size); pw = wet.load()
    for y in range(h):
        for x in range(w):
            c = f[y * w + x]
            if not c or c[0] >= g: continue
            q, u, v, pool = c; d = g - q; th = thresh(x, y)
            torn = soft(x / 8, y / 4.6, seed + 8) * .7 + soft(x / 3, y / 2.2, seed + 9) * .3
            if d < .22 and torn + d * 2.6 < .66 or fade and soft(x / 10, y / 5, 40 + fade) + .2 * torn > (.62, .44)[fade - 1]: continue
            if pool > .66 and d > .1 and not fade: pw[x, y] = 255; p[x, y] = POOL[0 if pool < .72 else 1]; continue
            p[x, y] = SHADE[0 if d < .1 + .16 * torn else 1 if d < .4 + .2 * torn or soft(u / 40, v / 9, seed + 5) > .5 else 2]
    im.paste(POOL[2], None, less(wet, inside(wet))); p = im.load(); pen = ImageDraw.Draw(im); rng = random.Random(seed)
    for j in range(520):          # grass, laid flat along the wind
        x, y = rng.randrange(6, w - 12), rng.randrange(6, h - 4); c = f[y * w + x]; tall = rng.uniform(3.5, 6.5); kind = rng.random()
        if not c or c[0] > g - .1 or pw[x, y] or fade == 2 and j % 2: continue
        q, u, v, pool = c; band = math.sin(v * TAU / 18)
        if band < -.1: continue
        gust = beat is not None and (u - v * .6 - b * 30) % 120 < 34; lean = (5.5 if gust else 3.2) + band * 1.5; slope = -.16 + .3 * math.cos(x / 54 + .6) * .3 + .12 * math.cos(x / 21 + 2)
        x2, y2 = x + lean, y - tall * (.34 if gust else .7) + lean * slope
        pen.line([x, y, round(x2), round(y2)], fill=BLADE[1 if kind < .6 else 2]); pen.point([x, y], fill=BLADE[0]); pen.point([round(x2), round(y2)], fill=BLADE[3] if gust or kind > .8 else BLADE[2])
        if kind < .5: pen.line([x + 1, y, round(x2), round(y2) + 1], fill=BLADE[0])
    p = im.load()
    for y in range(h):          # gusts: white streaks along the bands, light on the puddles
        for x in range(w):
            c = f[y * w + x]
            if not c or c[0] > g - .06 or fade == 2: continue
            q, u, v, pool = c; row = v / 9; n = math.floor(row); off = row - n
            if pw[x, y]:
                if off < .22 and soft((u + b * 9) / 7, n, seed + 7) > .56: p[x, y] = POOL[3]
                continue
            if beat is None and frame != 3: continue
            run = (u - v * .6 - b * 30 + noise(n, seed) * 50) % 120
            if off < .16 and run < 30 and noise(n, 3) < .62 and soft(u / 5, n, seed + 9) > .3: p[x, y] = WIND[0] if 6 < run < 26 else WIND[1]
    for j in range(16):          # rings of drops
        x, y = int(w / 2 + (noise(j, seed, 3) - .5) * 170), int(h / 2 + (noise(j, seed, 4) - .5) * 110); t = (b + j) % 4
        if not (8 < x < w - 8 and 6 < y < h - 6) or not pw[x, y] or beat is None and frame != 3: continue
        r = 1.5 + t * 1.5; n = int(r * 7)
        for k in range(n):
            a = TAU * k / n; u, v = int(x + math.cos(a) * r), int(y + math.sin(a) * r * .6)
            if pw[min(w - 1, max(0, u)), min(h - 1, max(0, v))] and (t < 3 or k % 2): p[u, v] = POOL[3]
        if t == 0: put(p, size, x, y - 2, POOL[3], True); put(p, size, x, y - 3, POOL[3], True); put(p, size, x, y, POOL[3], True)
    return snapped(tidy(im, 2))


# Death's-head moth ----------------------------------------------------------------------------------------------------------------
UMBER = ramp("140c0c 2c1c1a 4c342c 7c5c44 b08c60")
BONE = ramp("3c2c20 a48c64 dcc898 f4ecd0 ffffff")
OCHRE = ramp("3c2414 a06c24 dca43c f8d878 fff4c0")
GHOST = ((40, 120, 96, 255), (120, 232, 170, 255), (200, 255, 220, 255), (150, 255, 196, 110), (170, 255, 206, 170))          # edge, light, core, haze, veil
ASH = ((70, 66, 64, 255), (130, 126, 120, 255), (190, 186, 176, 255))
HAWK_FORE = ((5, -8), (18, -15), (36, -23), (52, -30), (61, -31), (63, -27), (58, -19), (50, -10), (38, -2), (22, 4), (7, 4))
HAWK_HIND = ((5, 1), (20, 5), (34, 7), (42, 13), (41, 21), (33, 27), (22, 27), (12, 21), (5, 12))


@functools.lru_cache(None)
def skull_moth(frame, size=(132, 112)):
    """A large hawk moth seen from above and behind: long dark fore wings with bone-coloured bands, ochre hind wings, a banded
    hind body, and on its furry back the drawing of a skull whose eyes flicker green. Ghost light runs along the edges of its
    wings. 0-3 the wings open, 4-9 they beat slowly (loop), 10-11 it falls to ash."""
    w, h = size; mx, my = w / 2, 47; im = Image.new("RGBA", size); fold = (1.0, .66, .32, 0)[frame] if frame < 4 else 0; s = (1, 1, 1, 1, 1, .94, .82, .74, .84, .95, 1, 1)[frame]; ash = max(0, frame - 9)
    lift = (0, 0, 0, 0, 0, -1, -3, -4, -2, -1, 0, 0)[frame]; flick = (0, 0, 0, 1, 2, 1, 0, 2, 1, 2, 0, 0)[frame]
    def new(): return Shape(size, 1, mx, my + ash * 5)
    cut = None
    if ash: cut = Image.new("L", size); cut.putdata([255 if soft((i % w) / 3.4, (i // w - ash * 6) / 5.5, 17) < (.56, .4)[ash - 1] else 0 for i in range(w * h)])
    def lay(shape, tones, cutoff=127, **more):
        m = shape.mask(cutoff); m = both(m, cut) if cut else m; paint(im, m, tones if not ash else (ASH[0], ASH[0], ASH[1], ASH[2]), line=not ash, **more); return m
    for side in (1, -1):
        def fore(q): x, y = turn(q[0], q[1], fold * 1.05, 5, -6); return (side * x * (s if not fold else 1 - fold * .15), y + (1 - s) * x * .3 + lift * x / 60)
        def hind(q): x, y = turn(q[0] * (1 - fold * .5), q[1], fold * .5, 5, 2); return (side * x * (.4 + .6 * s), y + (1 - s) * x * .1)
        m = lay(new().poly(closed([hind(q) for q in HAWK_HIND])), OCHRE, deep=2)
        if not ash:          # two dark bands on the hind wing, a dark rim
            core = inside(m); bands = new()
            for far in (.56, .82): bands.line([hind((lerp(5, q[0], far), lerp(4, q[1], far))) for q in HAWK_HIND[2:7]], [2.2, 2.2])
            im.paste(UMBER[1], None, both(bands.mask(90), core)); im.paste(UMBER[2], None, less(m, core))
        m = lay(new().poly(closed([fore(q) for q in HAWK_FORE])), UMBER, deep=2)
        if not ash:
            core = inside(m); marks = new()          # bone-coloured bands that waver, a pale spot
            for far, wide in ((.46, 2.6), (.7, 2), (.88, 1.4)):
                marks.line([fore((lerp(6, HAWK_FORE[i][0], far) + 2.5 * math.sin(i * 2.1 + far * 9), lerp(-2, HAWK_FORE[i][1], far))) for i in (3, 4, 5, 6, 7, 8, 9)], [wide, wide])
            band = both(marks.mask(100), core); im.paste(BONE[1], None, band); im.paste(BONE[2], None, both(band, speckle(size, .5, 3, 2.2)))
            x, y = fore((30, -13)); spot = both(new().oval(x, y, 2.6, 2.2).mask(), core); im.paste(BONE[3], None, spot); im.paste(UMBER[0], None, both(new().oval(x, y, 1, 1).mask(80), core))
            veins = new()
            for q in HAWK_FORE[2:9]: veins.line([fore((6, -3)), fore(q)], [1, 1])
            im.paste(UMBER[1], None, both(both(veins.mask(60), core), less(core, band)))
            rim = both(less(m, core), Image.new("L", size, 0) if fold > .5 else Shape(size).poly([(0, 0), (w, 0), (w, h), (0, h)]).mask())          # ghost light along the edge
            far = Shape(size).oval(mx, my, 17, 60).mask(); rim = less(rim, far); im.paste(GHOST[1], None, rim); im.paste(GHOST[2], None, both(rim, speckle(size, (.3, .5, .7)[flick], 5 + frame, 2.5))); ring = less(less(around(m), m), far)
            if frame >= 3: im.paste(GHOST[1] if flick == 2 else GHOST[0], None, ring); glaze(im, less(less(around(either(m, ring)), m), either(far, ring)), GHOST[4] if flick == 2 else GHOST[3])
    feel = new()
    for side in (1, -1): feel.line([(side * 2, -16), (side * 8, -25), (side * 17, -30)], [1.8, 2.8, 1.2])
    lay(feel, (UMBER[0], UMBER[2], UMBER[3], UMBER[4]), 90)
    belly = lay(new().line([(0, 8), (0, 20), (0, 33), (0, 46)], [15, 15.5, 10.5, 2]), OCHRE, deep=2)          # the hind body with its bands
    if not ash:
        bands = new()
        for v in (14, 20, 26, 32, 38): bands.line([(-9, v - 1.5), (0, v), (9, v - 1.5)], [2.2, 2.2])
        bands.line([(0, 8), (0, 44)], [3, 2.4]); im.paste(UMBER[1], None, both(bands.mask(90), inside(belly)))
    fur = new().oval(0, 0, 12, 11).oval(0, -13, 5.5, 4.5)
    for i in range(14): a = TAU * i / 14; fur.oval(math.cos(a) * 11, math.sin(a) * 10, 2.6)
    back = lay(fur, UMBER, deep=2)
    if not ash:          # the skull
        skull = new().oval(0, -2.5, 8, 6.6).poly([(-5, 0), (5, 0), (4.4, 7.4), (-4.4, 7.4)]); m = both(skull.mask(), inside(back)); paint(im, m, BONE, deep=1)
        dark = new().oval(-3.5, -2, 2.5, 2.7).oval(3.5, -2, 2.5, 2.7).poly([(0, 1), (1.6, 3.8), (-1.6, 3.8)]).mask(100); im.paste(UMBER[0], None, both(dark, m))
        teeth = new().line([(-4, 5.6), (4, 5.6)], [1, 1])
        for u in (-2.5, 0, 2.5): teeth.line([(u, 4.6), (u, 7.6)], [1, 1])
        im.paste(BONE[0], None, both(teeth.mask(70), m)); p = im.load()
        for u in (-3.5, 3.5):          # its eyes flicker
            x, y = int(mx + u), int(my - 2.2)
            if flick: put(p, size, x, y, GHOST[2] if flick == 2 else GHOST[1], True); put(p, size, x, y + 1, GHOST[1] if flick == 2 else GHOST[0], True)
            if flick == 2: put(p, size, x - (1 if u < 0 else -1), y, GHOST[1], True)
        for u in (-2, 2): put(p, size, int(mx + u), int(my - 15), GHOST[1] if flick else UMBER[4], True)
    p = im.load()
    for j in range(16 if frame >= 3 else 0):          # ghost light drifts off the wings, ash falls
        t = (frame + j * 3) % 6; u = (noise(j, 21) - .5) * 116; v = -22 + abs(u) * -.1 + noise(j, 22) * 30 + (t * 3.4 if not ash else 14 + ash * 9 + t * 2)
        if abs(u) < 14: continue
        x, y = int(mx + u * s), int(my + v)
        if not 2 < y < h - 2: continue
        if ash and j % 2: put(p, size, x, y, ASH[2], True); put(p, size, x + 1, y, ASH[1], True); put(p, size, x, y + 1, ASH[0], True)
        else: glint(p, size, x, y, t in (1, 2), (GHOST[0], GHOST[1], GHOST[2]))
    if ash: im.putalpha(im.getchannel("A").point(lambda v: 0 if not v else 255 if ash == 1 else 170))
    return snapped(tidy(im, 3))


MOTH = ((34, 78, 70, 255), (112, 176, 150, 255), (206, 238, 214, 255), (246, 255, 240, 255))          # a green-grey edge, shade, body, light
MOTH_FORE = ((0, 0), (5, -5), (6, -11), (2, -15), (-4, -14), (-8, -9), (-6, -2))
MOTH_HIND = ((0, 0), (-1, -5), (-5, -9), (-10, -8), (-11, -4), (-7, -1))


def death_moth(frame, size=(44, 36)):
    """A small pale ghost moth seen from above and a little from behind as it flies to the right: a small dark-rimmed body, four
    separate wings that beat wide, half and shut, the larger front pair with a dark eye spot, a short torn trail."""
    w, h = size; im = Image.new("RGBA", size); p = im.load(); s = (1, .82, .5, .24, .5, .82)[frame]; my = 18; back = (0, 0, 1.5, 3, 1.5, 0)[frame]
    for j in range(2):          # its trail
        for x in range(3, 16):
            y = int(my + (j * 2 - 1) * 2 + 1.4 * math.sin(x / 2.8 - frame * TAU / 6 + j * 2))
            if noise(x + frame * 3, j, 3) < .16 + (15 - x) * .03: continue
            put(p, size, x, y, GHOST[4] if x > 8 else GHOST[3]); x > 11 and put(p, size, x, y, GHOST[1], True)
    for side in (1, -1):
        def to(q, ox, lean): return (ox + q[0] - back * (q[1] / -15) * lean, my + side * (q[1] * s - 1.2))
        hind = Shape(size).poly(closed([to(q, 22, 1) for q in MOTH_HIND], 4)).mask(); paint(im, hind, (MOTH[0], MOTH[1], MOTH[1], MOTH[2]), deep=1)
        fore = Shape(size).poly(closed([to(q, 27, 1.6) for q in MOTH_FORE], 4)).mask(); paint(im, fore, MOTH, deep=1)
        im.paste(GHOST[1], None, both(Shape(size).line([to((0, 0), 27, 1.6), to((-2, -12), 27, 1.6)], [1, 1]).mask(60), inside(fore)))
        if s > .3: x, y = to((-1, -9.5), 27, 1.6); spot = Shape(size).oval(x, y, 1.9, 1.9 * max(.6, s)).mask(80); im.paste(MOTH[0], None, both(spot, inside(fore))); put(im.load(), size, int(x), int(y), GHOST[2], True)
    paint(im, Shape(size).line([(17, my), (23, my), (29, my)], [1.4, 4.4, 4.6]).oval(31.5, my, 2.5).mask(), (MOTH[0], MOTH[1], MOTH[3], WHITE)); p = im.load()
    for x in (21, 24): put(p, size, x, my - 1, MOTH[1], True); put(p, size, x, my, MOTH[1], True)
    for side in (1, -1): dash(im, (33, my + side), (38, my + side * 4), MOTH[0]); put(im.load(), size, 32, my + side, MOTH[0], True)
    return snapped(tidy(im, 2))


def moth_wisp(frame, size=(44, 44)):
    """The outline of a moth made of ghost light opens, hollow inside, and falls into ash and sparks."""
    im = Image.new("RGBA", size); mx = my = 22; k = (.3, .62, .92, 1.08, 0, 0)[frame]
    if k:
        outer, inner = Shape(size, k, mx, my), Shape(size, k * (.62 if frame > 0 else 0), mx, my)
        for s in (outer, inner):
            for side in (1, -1):
                s.line([(side * 2, -2), (side * 10, -11), (side * 19, -15)], [3, 9, 3]); s.line([(side * 2, 2), (side * 9, 9), (side * 13, 17)], [3, 7.4, 2])
        m = less(outer.mask(), inner.mask())
        if frame == 3: m = both(m, speckle(size, .6, 7, 3))
        if frame < 3: im.paste(GHOST[0], None, around(m)); im.paste(GHOST[1], None, m); im.paste(GHOST[2], None, inside(m) if frame else m)
        else: im.paste(veil(GHOST[0], 170), None, around(m)); im.paste(GHOST[4], None, m)
        if frame < 3: body = Shape(size, k, mx, my).line([(0, -8), (0, 0), (0, 10)], [2.4, 3.4, 1.2]).mask(); im.paste(GHOST[0], None, around(body)); im.paste(WHITE, None, body)
    p = im.load()
    for j in range(9 if frame >= 2 else 0):
        a = TAU * j / 9 + .3; far = (0, 0, 15, 18, 19, 20)[frame] * (.7 + .4 * noise(j, 9)); x, y = mx + math.cos(a) * far, my + math.sin(a) * far * .9 + (frame - 2) * 1.5
        if frame == 5 and j % 2: continue
        if j % 3 == 0: put(p, size, int(x), int(y), ASH[2], True); put(p, size, int(x) + 1, int(y), ASH[1], True); put(p, size, int(x), int(y) + 1, ASH[0], True)
        else: glint(p, size, x, y, frame < 5 and j % 2 == 0, (GHOST[0], GHOST[1], GHOST[2]))
    return snapped(tidy(im, 2))


STRAW = ((84, 70, 44, 255), (150, 130, 80, 255), (208, 190, 128, 255), (236, 224, 170, 255))
DEAD = ((104, 98, 66, 110), (92, 84, 58, 150), (72, 64, 50, 170))
WAX = ramp("6c4c34 c4a880 ecdcb4 fff8e4")
CANDLES = ((-52, -14, 7), (38, -26, 5), (60, 18, 8), (-18, 30, 6), (4, -4, 4))


@functools.lru_cache(None)
def graves(size, seed):
    """Where the tufts of withered grass lie and which way each is combed, and where the petals lie."""
    w, h = size; q = patch(size, 96, 66, seed, .3); rng = random.Random(seed); tufts, petals = [], []
    for _ in range(4000):
        x, y = rng.randrange(8, w - 8), rng.randrange(8, h - 6); far = q[y * w + x]
        if far > .9: continue
        if len(tufts) < 64 and all(abs(x - u) > 11 or abs(y - v) > 7 for u, v, *_ in tufts): tufts.append((x, y, TAU * soft(x / 50, y / 36, seed + 1) * 1.6, far, rng.random()))
        elif len(petals) < 34 and all(abs(x - u) > 9 or abs(y - v) > 7 for u, v, *_ in petals): petals.append((x, y, far, rng.randrange(4)))
    return q, tufts, petals


@functools.lru_cache(None)
def grave_moth_web(frame, size=(200, 144), seed=23):
    """Old withered graveyard grass, combed flat in tufts, strewn with bone-white petals. A pale green mist with holes drifts over
    it and a few melted candles burn. 0-3 it spreads, 4-7 the mist drifts and the flames flicker (loop), 8-9 the candles go out."""
    w, h = size; mx, my = w / 2, h / 2; im = Image.new("RGBA", size); p = im.load(); grown, beat, fade = stage(frame, 4, 4); g = min(1, grown); b = beat or 0; q, tufts, petals = graves(size, seed)
    for y in range(h):
        for x in range(w):
            d = g - q[y * w + x]
            if d <= 0: continue
            th = thresh(x, y); n = soft(x / 17, y / 11, seed + 2)
            if d < .2 and d / .2 < th or n > .62 or fade and th < (.4, .72)[fade - 1]: continue
            p[x, y] = DEAD[0 if d < .22 else 1 if n > .4 else 2]
    blades = Shape(size); lights = Shape(size)
    for j, (x, y, a, far, kind) in enumerate(tufts):          # tufts: a few bent blades that lie the same way
        if far > g - .06 or fade == 2 and j % 2: continue
        for i in range(5):
            long = 8 + (i * 5 + j) % 6; b_ = a + (i - 2) * .2; tip = (x + math.cos(b_) * long, y + math.sin(b_) * long * FLAT - 1.5); mid = (x + math.cos(b_ - .2) * long * .55, y + math.sin(b_ - .2) * long * .55 * FLAT - 1.4)
            (lights if (i + j) % 3 == 0 else blades).line([(x + (i - 2) * .8, y), mid, tip], [1, 1])
    m = blades.mask(70); im.paste(STRAW[0], None, shift(m, 0, 1)); im.paste(STRAW[1], None, m); m = lights.mask(70); im.paste(STRAW[0], None, shift(m, 0, 1)); im.paste(STRAW[2], None, m); p = im.load()
    for j, (x, y, far, kind) in enumerate(petals):          # petals, white as bone
        if far > g - .05 or fade == 2 and j % 3: continue
        x += (0, 1, 1, 0)[(b + j) % 4] if j % 3 == 0 else 0
        for i, k, c in ((0, 0, BONE[4]), (1, 0, BONE[3]), (0, 1, BONE[3]), (-1, 0, BONE[3]) if kind % 2 else (1, 1, BONE[3]), (2, 1, BONE[1]) if kind < 2 else (1, -1, BONE[4]), (0, 2, BONE[0]), (1, 2, BONE[0]), (-1, 1, BONE[0])): put(p, size, x + i, y + k, c, True)
    mist = Image.new("RGBA", size); pm = mist.load()          # the mist
    for y in range(h):
        for x in range(w):
            far = q[y * w + x]
            if far > g * 1.04 or fade == 2 and thresh(x, y) < .5: continue
            n = soft((x - b * 5) / 26, y / 9 + b * .12, seed + 4) * .7 + soft((x + b * 3) / 9, y / 5, seed + 5) * .3 - max(0, far - .7) * .7
            if n > .6: pm[x, y] = GHOST[4] if n > .68 and not fade else GHOST[3]
    im.alpha_composite(mist); p = im.load()
    for j, (cx, cy, tall) in enumerate(sorted(CANDLES, key=lambda c: c[1])):          # candles that have run down
        x, y = mx + cx, my + cy
        if q[int(y) * w + int(x)] > g - .1: continue
        lit = not fade and frame >= 2; t = (b + j) % 4
        if lit:
            glow = Image.new("L", size); glow.putdata([255 if ((i % w - x) / 15) ** 2 + ((i // w - y) / 8.5) ** 2 < (1, .8, 1, .9)[t] * (.5 + .5 * thresh(i % w, i // w)) else 0 for i in range(w * h)]); glaze(im, glow, (255, 214, 130, 110))
        tall += 3; wax = Shape(size).oval(x, y, 4, 1.8).oval(x - 3, y + .8, 2, 1.2).line([(x, y), (x, y - tall)], [3.2, 3]).line([(x - 1.4, y - tall + 2), (x - 1.8, y - tall * .5)], [1.2, 1.6])
        paint(im, wax.mask(), WAX); p = im.load(); top = int(y - tall) - 1; xi = int(x)
        put(p, size, xi, top, (60, 40, 30, 255), True)
        if lit:
            lean = (0, 1, 0, -1)[t]
            for i, k, c in ((0, -1, (255, 250, 210, 255)), (0, -2, (255, 226, 110, 255)), (lean, -3, (255, 170, 60, 255)), (-1, -1, (255, 170, 60, 255)), (1, -1, (255, 170, 60, 255)), (lean, -4, (224, 96, 40, 255)) if t % 2 == 0 else (0, -2, (255, 250, 210, 255)), (-1, -2, (224, 96, 40, 255)), (1, -2, (224, 96, 40, 255))): put(p, size, xi + i, top + k, c, True)
        elif fade:
            for k in range(2, 5 + fade * 3, 2): put(p, size, xi + (k // 2) % 2, top - k, (200, 200, 190, 150))
    return snapped(tidy(im, 2))


# Thorn brood ----------------------------------------------------------------------------------------------------------------------
GRUB = ramp("103818 2c7c34 5cb444 a4dc64 e4fc9c")
PLATE = ramp("0c3c20 1c7c3c 34b450 84e470 d4fca0")
UNDER = ramp("103818 8cac4c c8dc74 ecf4a4 ffffd0")
THORN = ramp("5c0c18 b01c2c ec4c44 ff9c84 ffe4d4")
FACE = ramp("3c2408 b47c1c ecbc3c fce484 fffcd0")
CLOD = ramp("2c1810 5c3820 8c5c34 bc8c54 e0bc84")
WORM = (          # its spine from the ground to the head, how far its jaws are open
    ([(46, 86), (46, 79)], .5), ([(46, 86), (45, 70), (47, 57)], .5), ([(46, 86), (42, 66), (41, 46), (46, 28), (54, 22)], .7),
    ([(46, 86), (40, 66), (38, 46), (44, 28), (54, 20), (63, 21)], 1), ([(46, 86), (41, 62), (46, 38), (60, 28), (74, 36), (79, 52)], .9),
    ([(46, 86), (42, 62), (48, 40), (62, 32), (75, 42), (78, 58)], 0), ([(46, 86), (42, 64), (46, 44), (58, 36), (69, 42)], .3),
    ([(46, 86), (43, 66), (46, 50), (55, 44)], .4), ([(46, 86), (45, 72), (48, 62)], .3), ([(46, 86), (46, 78)], .2), None, None)


@functools.lru_cache(None)
def thorn_worm(frame, size=(92, 84)):
    """A giant caterpillar seen from the side, plated with green leaves, a red thorn on every ring: it bursts out of the ground
    (0-2), rears up (3), bites down to the right with its jaws (4, 5) and digs itself in again (6-11). Earth flies."""
    w, h = size; im = Image.new("RGBA", size); bx = 46; p = im.load()
    for j in range(9):          # earth flies
        t = frame if frame < 4 else frame - 6
        if not 0 <= t < 5 or frame > 10 and j % 2: continue
        a = -math.pi / 2 + (j - 4) * .3; far = 6 + t * (7 + 3 * noise(j, 2)); x, y = bx + math.cos(a) * far * 1.5, h - 4 + math.sin(a) * far * (1.4 - t * .1) + t * t * 1.5
        if y > h - 3 or not 3 < x < w - 3: continue
        m = Shape(size).oval(x, y, 1.6 + noise(j, 3) * 1.4, 1.3 + noise(j, 4)).mask(90); paint(im, m, (CLOD[0], CLOD[1], CLOD[2], CLOD[4]))
    if WORM[frame]:
        points, gape = WORM[frame]; line = curve(points, .5); n = len(line); step = 15          # a ring every seven and a half pixels, counted from the head
        def at(i): i = max(2, min(n - 3, i)); (x0, y0), (x1, y1) = line[i - 2], line[i + 2]; far = math.hypot(x1 - x0, y1 - y0) or 1; return line[i], ((x1 - x0) / far, (y1 - y0) / far)
        rings = [(n - 1 - 12 - k * step, k) for k in range(1, 20) if n - 1 - 12 - k * step > -8]
        for i, k in reversed(rings):
            (x, y), (tx, ty) = at(i); nx, ny = ty, -tx; r = max(5, 7 - k * .14)
            if k <= 3: paint(im, Shape(size).line([(x - nx * (r - 1), y - ny * (r - 1)), (x - nx * (r + 4.5) + tx * 3, y - ny * (r + 4.5) + ty * 3)], [3, 1.2]).mask(90), THORN[:2] + THORN[2:4])          # legs
            else: paint(im, Shape(size).oval(x - nx * (r + .8), y - ny * (r + .8), 2.7).mask(), UNDER)
            paint(im, Shape(size).poly([(x + nx * (r - 1.5) - tx * 2.4, y + ny * (r - 1.5) - ty * 2.4), (x + nx * (r + 5.5) - tx * 2.2, y + ny * (r + 5.5) - ty * 2.2), (x + nx * (r - 1.5) + tx * 2.2, y + ny * (r - 1.5) + ty * 2.2)]).mask(), (THORN[0], THORN[1], THORN[2], THORN[3]))
            ring = Shape(size).oval(x, y, r).mask(); paint(im, ring, GRUB, deep=2)
            im.paste(UNDER[2], None, both(Shape(size).oval(x - nx * r * .62, y - ny * r * .62, r * .7).mask(), inside(ring))); im.paste(UNDER[1], None, both(Shape(size).oval(x - nx * r * .95, y - ny * r * .95, r * .55).mask(), inside(ring)))
            leaf = Shape(size).line([(x + tx * 5.5 + nx * (r - 4), y + ty * 5.5 + ny * (r - 4)), (x + nx * (r - 1.2), y + ny * (r - 1.2)), (x - tx * 6.5 + nx * (r + .5), y - ty * 6.5 + ny * (r + .5))], [1.4, 6.4, 5.4, 1]).mask()
            paint(im, leaf, PLATE); im.paste(PLATE[4], None, both(Shape(size).line([(x + tx * 3 + nx * (r - 2.4), y + ty * 3 + ny * (r - 2.4)), (x - tx * 4 + nx * (r - .2), y - ty * 4 + ny * (r - .2))], [1, 1]).mask(60), inside(leaf)))
        (x, y), (tx, ty) = at(n - 1 - 8); nx, ny = ty, -tx          # the head
        for way in (1, -1):          # jaws
            a = way * (.25 + .75 * gape); base = (x + tx * 6 + nx * way * 3, y + ty * 6 + ny * way * 3); c, s_ = math.cos(a), math.sin(a)
            def out(u, v): u, v = u * c - v * way * s_ * way, u * s_ + v * c; return (base[0] + tx * u + nx * v, base[1] + ty * u + ny * v)
            paint(im, Shape(size).line([out(-1, 0), out(4.5, way * 1.4), out(9, -way * 1.6)], [3.6, 3, .9]).mask(), (THORN[0], THORN[1], THORN[2], THORN[4]))
        for u in (-2.5, 2.5):          # two thorns as a crown
            paint(im, Shape(size).poly([(x + nx * 5 + tx * (u - 2), y + ny * 5 + ty * (u - 2)), (x + nx * 12.5 + tx * (u - 2.5), y + ny * 12.5 + ty * (u - 2.5)), (x + nx * 5 + tx * (u + 2), y + ny * 5 + ty * (u + 2))]).mask(), (THORN[0], THORN[1], THORN[2], THORN[3]))
        head = Shape(size).oval(x, y, 8, 7.6).oval(x + tx * 3, y + ty * 3, 6.4).mask(); paint(im, head, FACE, deep=2)
        im.paste(FACE[1], None, both(Shape(size).oval(x - nx * 5 + tx * 2, y - ny * 5 + ty * 2, 4.4).mask(), inside(head)))
        ex, ey = x + tx * 4 + nx * 2.4, y + ty * 4 + ny * 2.4; eye = Shape(size).oval(ex, ey, 2.4, 2.6).mask(); im.paste((36, 12, 8, 255), None, eye); im.paste((20, 8, 8, 255), None, inside(eye)); p = im.load()
        put(p, size, int(ex - .8), int(ey - 1.2), WHITE, True); put(p, size, int(ex + .4), int(ey - 1.2), WHITE, True)
        dash(im, (x + tx * 7 - nx * 1.5, y + ty * 7 - ny * 1.5), (x + tx * 3 - nx * 3.4, y + ty * 3 - ny * 3.4), FACE[0]); im.paste(FACE[3], None, both(Shape(size).oval(x - tx * 3 + nx * 3, y - ty * 3 + ny * 3, 2.6, 2.2).mask(), inside(head)))
        if frame in (3, 4):          # it is angry: a brow
            dash(im, (ex - tx * 3 + nx * 3.6, ey - ty * 3 + ny * 3.6), (ex + tx * 3.4 + nx * 1.8, ey + ty * 3.4 + ny * 1.8), FACE[0]); dash(im, (ex - tx * 3 + nx * 4.4, ey - ty * 3 + ny * 4.4), (ex + tx * 3.4 + nx * 2.6, ey + ty * 3.4 + ny * 2.6), FACE[0])
        if frame == 4:          # the bite
            p = im.load(); hx, hy = x + tx * 15, y + ty * 15
            for j in range(6): a = TAU * j / 6 + .5; glint(p, size, hx + math.cos(a) * 6, min(h - 3, hy + math.sin(a) * 5), j % 2 == 0, (THORN[1], THORN[3], WHITE))
    mound = Shape(size); big = (.5, .8, 1, 1, 1, 1, 1, 1, .95, .85, .7, .5)[frame]          # the earth it broke
    for j in range(11): u = (j - 5) * 3.4 + noise(j, 6) * 2; mound.oval(bx + u * big, h - 1.5 - (2.6 - abs(j - 5) * .45) * big, (2.4 + noise(j, 7) * 1.6) * (.6 + .4 * big))
    paint(im, mound.mask(), (CLOD[0], CLOD[1], CLOD[2], CLOD[4])); im.paste(CLOD[3], None, both(mound.mask(), speckle(size, .3, 3, 1.6)))
    return snapped(tidy(im, 2))


POD = ramp("0c4428 1c7c3c 48b44c 98e068 dcfc9c")
SEED = ((255, 196, 60, 255), (255, 240, 140, 255), (255, 255, 228, 255), (255, 226, 120, 110))
ROOTLET = ((112, 84, 52, 255), (196, 168, 116, 255), (240, 224, 176, 255))
PODS = ((-66, .3, 1), (-44, -.5, -1), (-22, .5, 1), (2, -.3, -1), (24, .55, 1), (46, -.45, -1), (68, .2, 1))
BITTEN = ((-78, -1.5, .4), (-52, 1.5, 2.6), (-30, -1.45, 1.2), (-6, 1.5, 3.4), (16, -1.5, .2), (38, 1.45, 2.2), (60, -1.4, 1.0), (80, 1.2, 2.9), (-14, -1.6, 4.4), (50, 1.7, 5.2))


def strip_at(x): return -x * .2 + 13 * math.sin(x / 31 + .4), (15 + 7 * soft(x / 17, 0, 9)) * max(0, 1 - (abs(x) / 96) ** 3)          # the middle of the nest at x and half its width


@functools.lru_cache(None)
def brood_web(frame, size=(208, 150), seed=6):
    """A torn-up strip of nest that winds across the ground: dark earth with crumbling banks, pale roots that run along it,
    green seed pods split open over glowing seeds, gnawed leaves at its sides. 0-4 it tears open from the middle, 5-7 the seeds
    glow in turn (loop), 8-9 it closes."""
    w, h = size; mx, my = w / 2, h / 2; im = Image.new("RGBA", size); p = im.load(); grown, beat, fade = stage(frame, 5, 3); g = min(1, grown); b = beat or 0; reach = 96 * g
    for x in range(w):
        dx = x + .5 - mx
        if abs(dx) > reach: continue
        cy, half = strip_at(dx); half *= min(1, (reach - abs(dx)) / 22 + .15) * (1, .8, .5)[fade]
        for y in range(h):
            d = half - abs(y + .5 - my - cy) + 3.4 * (soft(x / 4.5, y / 3.4, seed) - .5)
            if d <= 0: continue
            n = soft(x / 6, y / 3.6, seed + 1)
            c = CLOD[0] if d < 1 else (CLOD[3] if n > .55 else CLOD[2]) if d < 3.6 else CLOD[1] if d < 6 and n > .4 or n > .7 else (40, 22, 18, 255)
            if d < 3.6 and y + .5 - my - cy > 0: c = CLOD[1] if c != CLOD[0] else c          # the near bank lies in shade
            p[x, y] = c
    def open_at(dx): return abs(dx) < reach - 10
    for j, (dx, side, turn_) in enumerate(BITTEN):          # gnawed leaves
        if not open_at(dx) or fade == 2 and j % 2: continue
        cy, half = strip_at(dx); x, y = mx + dx, my + cy + side * (half + 7); a = turn_; ux, uy = math.cos(a) * 8.5, math.sin(a) * 6.2; nx, ny = -math.sin(a) * 4.6, math.cos(a) * 3.4
        def lp(u, v): return (x + ux * u + nx * v, y + uy * u + ny * v)
        leaf = Shape(size).poly(closed([lp(-1, 0), lp(-.6, .8), (lp(0, 1.05)), lp(.6, .7), lp(1.05, 0), lp(.6, -.7), lp(0, -1.05), lp(-.6, -.8)], 5)).mask()
        bites = Shape(size).oval(*lp(.25, 1.0), 2.7).oval(*lp(.62, .62), 2).oval(*lp(-.3, -1.05), 2.4)
        if j % 2: bites.oval(*lp(.95, -.2), 2.6)
        leaf = less(leaf, bites.mask()); paint(im, leaf, PLATE if j % 3 else GRUB, deep=1); veins = Shape(size).line([lp(-1.5, 0), lp(.8, 0)], [1.2, 1])
        for u in (-.4, .1): veins.line([lp(u, 0), lp(u + .35, .7)], [1, 1]).line([lp(u, 0), lp(u + .35, -.7)], [1, 1])
        im.paste(PLATE[0], None, less(Shape(size).line([lp(-1.5, 0), lp(-.9, 0)], [1.2, 1.2]).mask(60), leaf)); im.paste(PLATE[4], None, both(veins.mask(60), inside(leaf)))
    roots = Shape(size); thin = Shape(size)
    for j, (off, wave, lag) in enumerate(((-.5, 5, 0), (.1, 7, 2), (.55, 4, 4), (-.15, 9, 1))):          # roots run along it
        pts = []
        for dx in range(-88, 89, 8):
            if not open_at(dx - 4 * (1 if dx > 0 else -1)): continue
            cy, half = strip_at(dx); y = my + cy + half * (off + .3 * math.sin(dx / wave + lag)); pts.append((mx + dx, y))
            if (dx // 8 + j) % 3 == 0 and half > 8: thin.line([(mx + dx, y), (mx + dx + 5, y + (5 if (dx // 8) % 2 else -5)), (mx + dx + 11, y + (6 if (dx // 8) % 2 else -7))], [1, 1])
        if len(pts) > 2: roots.line(pts, [.8, 2.2, 1.6, 2.4, 1.6, .8])
    earth = solid(im); m = both(thin.mask(70), earth); im.paste(ROOTLET[0], None, shift(m, 0, 1)); im.paste(ROOTLET[1], None, m)
    m = roots.mask(100); im.paste(ROOTLET[0], None, either(shift(m, 0, 1), shift(m, 1, 0))); im.paste(ROOTLET[1], None, m); im.paste(ROOTLET[2], None, less(m, shift(m, 0, 1)))
    for j, (dx, off, way) in enumerate(PODS):          # seed pods, split open
        if not open_at(dx): continue
        cy, half = strip_at(dx); x, y = mx + dx, my + cy + half * off; lvl = (0, 1, 2)[(b + j) % 3] if beat is not None else 0; big = (1, .85, .6)[fade] * min(1, .4 + (reach - abs(dx)) / 40); a = way * .5; ux, uy = math.cos(a) * 8 * big, math.sin(a) * 5.5 * big; nx, ny = -math.sin(a) * 3.6 * big, math.cos(a) * 3 * big
        if lvl == 2 and not fade: glaze(im, both(Shape(size).oval(x, y, 12, 7.5).mask(), speckle(size, .7, j, 2)), SEED[3])
        ux, uy, nx, ny = ux * 1.25, uy * 1.25, nx * 1.1, ny * 1.1
        def pp(u, v): return (x + ux * u + nx * v, y + uy * u + ny * v)
        shell = Shape(size).line([pp(-1.1, -.5), pp(-.6, .5), pp(0, .8), pp(.6, .5), pp(1.15, -.6)], [1, 5 * big, 6.4 * big, 5 * big, .8]).mask(); paint(im, shell, POD, deep=1)          # a pod like a boat, peas in a row
        lip = Shape(size).line([pp(-.8, -.1), pp(0, .25), pp(.8, -.15)], [1, 3 * big, 1]).mask(); im.paste(POD[0], None, both(lip, inside(shell))); p = im.load()
        for t in (-.52, -.18, .18, .52) if not fade else (-.2, .3):          # seeds
            sx, sy = (int(v) for v in pp(t, .1 - abs(t) * .35)); c = SEED[lvl]
            for i, k_, tone in ((0, 0, SEED[min(2, lvl + 1)]), (1, 0, c), (0, 1, c), (1, 1, SEED[max(0, lvl - 1)]), (-1, 0, POD[0]), (2, 1, POD[0]), (0, 2, POD[0]), (1, 2, POD[0])): put(p, size, sx + i, sy + k_, tone, True)
            if lvl == 2: put(p, size, sx, sy - 1, SEED[1], True); put(p, size, sx + 1, sy - 1, SEED[1], True)
    p = im.load()
    for j in range(16 if frame < 5 else 0):          # earth is thrown up where it tears
        way = 1 if j % 2 else -1; dx = way * (reach - 4 - noise(j, 3) * 10); cy, half = strip_at(dx); x, y = int(mx + dx), int(my + cy + (noise(j, 4) - .5) * 26 - 4)
        if 3 < x < w - 3 and 3 < y < h - 3: put(p, size, x, y, CLOD[3], True); put(p, size, x + 1, y, CLOD[2], True); put(p, size, x, y + 1, CLOD[0], True); put(p, size, x + 1, y + 1, CLOD[0], True)
    if fade: im.putalpha(im.getchannel("A").point(lambda v: 0 if not v else (255, 170)[fade - 1])); im = Image.composite(im, Image.new("RGBA", size), speckle(size, (.7, .5)[fade - 1], 40, 3))
    return snapped(tidy(im, 3))


def thorn_seed(frame, size=(16, 16)):
    """A thorny seed that turns."""
    im = Image.new("RGBA", size); a0 = TAU * frame / 36; thorns = Shape(size)
    for k in range(6): a = a0 + TAU * k / 6; c, s = math.cos(a), math.sin(a); thorns.poly([(8 + c * 2.5 - s * 1.5, 8 + s * 2.5 + c * 1.5), (8 + c * 7.6, 8 + s * 7.6), (8 + c * 2.5 + s * 1.5, 8 + s * 2.5 - c * 1.5)])
    m = thorns.mask(90); im.paste(THORN[0], None, around(m)); im.paste(THORN[2], None, m); im.paste(THORN[3], None, less(m, either(shift(m, 1, 0), shift(m, 0, 1))))
    body = Shape(size).oval(8, 8, 3.9, 3.7).mask(); paint(im, body, (GRUB[0], GRUB[1], GRUB[3], GRUB[4]))
    im.paste(GRUB[1], None, both(Shape(size).line([(8 - math.cos(a0 * 3) * 4, 8 - math.sin(a0 * 3) * 4), (8 + math.cos(a0 * 3) * 4, 8 + math.sin(a0 * 3) * 4)], [1, 1]).mask(60), inside(body)))
    return im


# Icons ----------------------------------------------------------------------------------------------------------------------------
def pictures():
    """name: (cells, directions, pictures per second, loops, varied)"""
    return {
        "night_swarm": ([night_swarm(i) for i in range(8)], 1, 13, True, False), "swarm_bite": ([swarm_bite(i) for i in range(6)], 1, 15, False, False), "cicada_web": ([cicada_web(i) for i in range(10)], 1, 9, False, False),
        "storm_butterfly": ([storm_butterfly(i) for i in range(12)], 1, 9, False, False), "wing_gust": ([wing_gust(i) for i in range(8)], 1, 14, False, False), "storm_wing_web": ([storm_wing_web(i) for i in range(10)], 1, 10, False, False),
        "skull_moth": ([skull_moth(i) for i in range(12)], 1, 9, False, False), "death_moth": ([death_moth(i) for i in range(6)], 1, 12, True, False), "moth_wisp": ([moth_wisp(i) for i in range(6)], 1, 15, False, False),
        "grave_moth_web": ([grave_moth_web(i) for i in range(10)], 1, 9, False, False),
        "thorn_worm": ([thorn_worm(i) for i in range(12)], 1, 12, False, False), "brood_web": ([brood_web(i) for i in range(10)], 1, 9, False, False), "thorn_seed": ([thorn_seed(i) for i in range(6)], 1, 10, True, False),
    }


def icons():
    """For cards and lists, at most 48 pixels wide and high: a knot of the swarm, the butterfly, the skull on the moth's back, the head of the caterpillar."""
    swarm = Image.new("RGBA", (48, 48)); edge = (150, 84, 240, 255); tones = (edge, (20, 12, 34, 255), (48, 28, 84, 255), (128, 84, 208, 255))          # one beetle of the swarm, large, with a violet edge
    legs = Shape((48, 48))
    for side in (1, -1):
        for a, b, c in (((6, 16), (15, 10), (17, 5)), ((8, 24), (18, 24), (21, 29)), ((7, 31), (15, 37), (16, 43))): legs.line([(24 + side * a[0], a[1]), (24 + side * b[0], b[1]), (24 + side * c[0], c[1])], [2.2, 1.8, 1.2])
        legs.line([(24 + side * 2, 8), (24 + side * 5, 3), (24 + side * 2.5, 1.5)], [2.4, 1.8, 1])
    paint(swarm, legs.mask(90), tones, light=False); paint(swarm, Shape((48, 48)).oval(24, 10, 6, 4.4).mask(), tones); paint(swarm, Shape((48, 48)).oval(24, 16, 9, 5).mask(), tones, deep=2)
    shell = Shape((48, 48)).oval(24, 29, 11, 13.5).mask(); paint(swarm, shell, tones, deep=2); swarm.paste(edge, None, both(Shape((48, 48)).line([(24, 17), (24, 43)], [1, 1]).mask(60), shell))
    p = swarm.load()
    for x, y, c in ((18, 22, 2), (19, 23, 0), (29, 34, 1), (30, 35, 1), (21, 12, 1), (27, 12, 1), (17, 26, 0)): put(p, (48, 48), x, y, GLINT[c], True)
    for x, y, u in ((5, 6, 1), (42, 9, -1), (4, 40, 1), (43, 41, -1), (40, 24, 1)): put(p, (48, 48), x - 1, y - 1, edge, True); put(p, (48, 48), x + 2 * u, y - 1, edge, True); beetle(p, (48, 48), x, y, u, 0, True, x % 3, True)
    fly = storm_butterfly(4, (50, 44), .36)
    return {"BUG+DARK": swarm, "BUG+FLYING": fly.crop(fly.getbbox()), "BUG+GHOST": skull_moth(4).crop((42, 14, 90, 62)), "BUG+GRASS": thorn_worm(3).crop((30, 0, 78, 48))}
