"""More pictures of fused attacks for fusion_art.py: the volcano. The ground tears open, there is no mountain.

All of them are drawn by this file, nothing comes from the games. The lava is thrown: some hundred drops fly on the paths of thrown stones,
each one adds to the pixels it covers, and how much there is of it in a pixel and how hot it is gives the tone."""
import math, random
from PIL import Image
from fusion_art import ramp, outlined, lerp, noise

LAVA = ramp("5a0c1c 9c1c14 d83c10 f87818 ffb428 ffe45c fffbd8")       # the first one is the line around it
EARTH = ramp("21131c 3e2428 5e3a32 82543e a87a58 cca47c")
WALL = ramp("1c0c16 4a1018 7c1c14")
SHUT = (36, 20, 28, 255)
NONE = (0, 0, 0, 0)
FLAT = .72           # the ground is seen from above at an angle: this much as high as wide


def tidy(im, least=1):
    """Takes away pixels that stand alone."""
    p = im.load(); w, h = im.size
    gone = [(x, y) for y in range(h) for x in range(w) if p[x, y][3] and sum(1 for i in (-1, 0, 1) for j in (-1, 0, 1) if (i or j) and 0 <= x + i < w and 0 <= y + j < h and p[x + i, y + j][3]) < least]
    for at in gone: p[at] = NONE
    return im


# The cracks -----------------------------------------------------------------------------------------------------------------------
def fissures(w, h, arms, long, wide, pit, seed, twigs=2):
    """For every pixel near a crack: how far from its middle line, half its width there, how far along from the pit, which slab."""
    rnd = random.Random(seed); cx, cy = w / 2, h / 2; found = {}
    def stamp(x, y, half, far, key):
        sx, sy = cx + x, cy + y * FLAT; pad = half + 3.6
        for py in range(max(0, int(sy - pad)), min(h, int(sy + pad) + 2)):
            for px in range(max(0, int(sx - pad)), min(w, int(sx + pad) + 2)):
                off = math.hypot(px + .5 - sx, py + .5 - sy); was = found.get((px, py))
                if off < pad and (was is None or off - half < was[0] - was[1]): found[px, py] = (off, half, far, key)
    def run(x, y, heading, length, width, far, depth, key):
        gone = 0; turn = rnd.choice((-1, 1)); side = rnd.choice((-1, 1))
        while gone < length and max(abs(x), abs(y)) < 77:
            step = min(rnd.uniform(4, 9) * (1 if depth == 0 else .7), length - gone + .5); a = heading + turn * rnd.uniform(.3, .75); turn = -turn; nx, ny = x + math.cos(a) * step, y + math.sin(a) * step
            for k in range(int(step / .4) + 1):
                t = k * .4 / step; g = gone + k * .4; half = max(.5, width * max(0, 1 - g / length) ** 1.25 / 2 + .3)
                stamp(lerp(x, nx, t), lerp(y, ny, t), half, far + g, key * 64 + int(g / 7))
            x, y = nx, ny; gone += step; left = length - gone
            if depth < twigs and left > 7 and gone > 5 and rnd.random() < (.42 if depth == 0 else .22):
                side = -side; run(x, y, heading + side * rnd.uniform(.8, 1.25), min(30, left * rnd.uniform(.3, .6)), max(.5, (half - .3) * 2 * .6), far + gone, depth + 1, key * 7 + rnd.randrange(999))
    for i in range(arms):
        a = math.tau * (i + rnd.uniform(-.28, .28)) / arms + .2; run(math.cos(a) * pit * .5, math.sin(a) * pit * .5, a, long * rnd.uniform(.72, 1), wide * rnd.uniform(.75, 1.1), pit * .5, 0, i + 1)
    for py in range(h):               # the ragged pit in the middle
        for px in range(w):
            x, y = px + .5 - cx, (py + .5 - cy) / FLAT; a = math.atan2(y, x); r = pit * (.8 + .22 * math.sin(a * 3 + seed) + .16 * math.sin(a * 7 + 2 * seed) + .1 * math.sin(a * 11)); off = math.hypot(x, y) * FLAT; was = found.get((px, py))
            if off < r + 3.6 and (was is None or off - r < was[0] - was[1]): found[px, py] = (off, r, 0, 0)
    return found


def crack(found, w, h, frame, reach=(17, 38, 62, 999, 999, 999, 999, 999, 999), slabs=True):
    """0 to 3 the cracks race outwards, 4 to 6 they glow, 7 cools, 8 is shut."""
    front = reach[frame]; im = Image.new("RGBA", (w, h)); p = im.load()
    def deep(x, y):
        """Below 0 is inside the crack."""
        c = found.get((x, y))
        if c is None: return 9, None
        off, half, far, key = c; half *= min(1, max(0, (front - far) / 14 + .2)) if far else min(1, .55 + frame * .25)
        return (off - half if far < front else 9), c
    for (x, y), c in found.items():
        d, _ = deep(x, y); off, half, far, key = c
        if frame == 8:
            if far < front and off < max(.5, half * .34): p[x, y] = SHUT
            continue
        if d < 0:
            now = -d / max(half, .6); up1 = deep(x, y - 1)[0] >= 0; up2 = deep(x, y - 2)[0] >= 0
            if half > 1.3 and up1: p[x, y] = WALL[0]; continue                # the inner wall of the far side
            if half > 2.4 and up2: p[x, y] = WALL[1 if frame < 7 else 0]; continue
            if half > 3.3 and deep(x, y - 3)[0] >= 0: p[x, y] = WALL[2 if frame < 7 else 1]; continue
            fresh = max(0, 1 - (front - far) / 16) if frame < 4 else 0
            heat = -.06 + .5 * now + .5 * max(0, 1 - far / 70) ** 1.5 + .1 * min(1, half / 2) + .16 * math.sin(far * .21 - frame * 2.1) + .12 * (noise(x // 2, y // 2, frame) - .5) + fresh * .8
            if half < 1: heat += .2 - .2 * far / 85
            if frame == 7: heat = heat * .5 - .28 if -d > half * .3 else -1
            p[x, y] = LAVA[max(1, min(6, int(1 + heat * 5.2)))] if frame < 7 else (LAVA[2] if heat > .34 else LAVA[1] if heat > .12 else LAVA[0])
        elif slabs and far < front - 5 and half > 1.25 and noise(key, 5) < .78:       # slabs of earth that the lava has lifted
            rim = min(2.7, half * .8 + .4) * (.7 + .5 * noise(key, 9))
            if d >= rim: continue
            below = deep(x, y - 1)[0] < d          # the crack is above this pixel: the near lip
            if below: p[x, y] = EARTH[4 if d < 1 and frame < 7 else 3] if d < rim - 1 else EARTH[1]
            else: p[x, y] = EARTH[2] if d < rim - 1 else EARTH[3 if noise(key, 2) < .5 else 2]
    if slabs and frame < 8:              # a dark line where a slab ends towards the map
        q = im.copy().load()
        for y in range(1, h - 1):
            for x in range(1, w - 1):
                if q[x, y] in EARTH[2:] and any(not q[x + i, y + j][3] for i, j in ((0, 1), (1, 0))): p[x, y] = EARTH[1]
    return tidy(im)


# Thrown lava ------------------------------------------------------------------------------------------------------------------------
def thrown(rnd, begin, end, rate, power, fall, wide, deep, fat, mouth, tongues, reach, core=.36):
    """Drops of a jet that runs from `begin` to `end`: (when, x, depth, how far across in a frame, into the depth, upwards, size, heat).
    The core goes straight up. Around it are tongues: each one keeps its direction, so its drops lie along one arc from the pit to where they land."""
    out = []
    def swell(t): return min(1, .35 + (t - begin) * .9) * (1 if t < end - 1.5 else .62 + .38 * (end - t) / 1.5)
    t = begin
    while t < end:
        last = .5 + .5 * min(1, (end - t) / 1.5); spurt = rnd.random() < .07
        out.append((t, rnd.gauss(0, mouth * .3), rnd.uniform(-1, 1) * mouth * .3, rnd.gauss(0, wide * (.2 if spurt else .05)), rnd.uniform(-.4, .4) * deep, power * (rnd.uniform(1.02, 1.12) if spurt else rnd.uniform(.9, 1)) * swell(t), fat * rnd.uniform(.85, 1.15) * last, 1.02 + .16 * math.sin(t * 5.3))); t += 1 / (rate * core)
        if rnd.random() < .3: out.append((t, rnd.gauss(0, mouth * .5), rnd.uniform(-1, 1) * mouth * .5, rnd.choice((-1, 1)) * rnd.uniform(.3, 1) * wide * .8, rnd.uniform(-1, 1) * deep, power * rnd.uniform(.1, .3), fat * rnd.uniform(.6, .9), 1))       # it spills over the edge
    for j in range(tongues):
        side = 1 if j % 2 else -1; rank = (j // 2 + rnd.uniform(.5, 1)) / math.ceil(tongues / 2); up = power * rnd.uniform(.6, 1); across = side * min(wide * (.25 + .75 * rank), reach * fall / (2.3 * up)); vz = rnd.uniform(-1, 1) * deep; phase = rnd.uniform(0, 6)
        t = begin + .3 + .1 * j + rnd.uniform(0, .2); beat = rnd.uniform(.2, .3)
        while t < end:
            t += 1 / (rate * (.94 - core) / tongues) * rnd.uniform(.6, 1.4)
            if (t / beat + phase) % 1 > .72: continue          # gaps: they close where the lava is slow at the top and open again as it falls, so it breaks into drops
            out.append((t, rnd.uniform(-1, 1) * mouth * .25, 0, across * (1 + .2 * math.sin(t * 1.9 + phase)) * rnd.uniform(.97, 1.03), vz, up * swell(t) * (1 + .05 * math.sin(t * 2.7 + phase)) * rnd.uniform(.99, 1.01), fat * rnd.uniform(.62, .86), 1.02))
    return out


def splat(field, w, h, x, y, rx, ry, much, heat):
    for py in range(max(0, int(y - ry)), min(h, int(y + ry) + 2)):
        for px in range(max(0, int(x - rx)), min(w, int(x + rx) + 2)):
            k = 1 - ((px + .5 - x) / rx) ** 2 - ((py + .5 - y) / ry) ** 2
            if k > 0: c = field[py * w + px]; c[0] += k * much; c[1] += k * much * heat


def liquid(w, h, gx, gy, drops, t, fall, cool, pool=None, least=.42, streak=.03, edge=LAVA[0], thin=1.0, dense=5.4):
    """The picture of all drops at the time t. gx, gy is the middle of the pit."""
    field = [[0, 0] for _ in range(w * h)]
    for x, y, rx, ry, much, heat in pool or (): splat(field, w, h, gx + x, gy + y, rx, ry, much, heat)
    for when, x0, z0, vx, vz, up, size, heat in drops:
        age = t - when
        if age < 0: continue
        down = 2 * up / fall
        if age > down:              # it lies on the ground for a moment
            lies = (age - down) / .9
            if lies < 1: splat(field, w, h, gx + x0 + vx * down, gy + (z0 + vz * down) * FLAT, size * 1.25 * (1 - .5 * lies), max(.8, size * .7 * (1 - .5 * lies)), 1.2, heat - cool * age - .1)
            continue
        r = size * (1 - .3 * min(1, age / (down * .8))) * thin; part = age
        for k in range(3):
            a = age - k * streak
            if a < 0: break
            splat(field, w, h, gx + x0 + vx * part, gy + (z0 + vz * a) * FLAT - up * a + fall * a * a / 2, max(.75, r * (1 - .18 * k)), max(.75, r * (1 - .18 * k)), 1 - .25 * k, heat - cool * a)
    im = Image.new("RGBA", (w, h)); p = im.load()
    for i, (much, hot) in enumerate(field):
        if much < least: continue
        v = hot / much * (.3 + .7 * min(1, much / dense)); p[i % w, i // w] = LAVA[6 if v > .92 else 5 if v > .74 else 4 if v > .56 else 3 if v > .36 else 2 if v > .18 or not edge else 1]
    tidy(im, 2)
    for y in range(1, h - 1):            # no holes of one pixel
        for x in range(1, w - 1):
            if not p[x, y][3]:
                near = [p[x + i, y + j] for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1)) if p[x + i, y + j][3]]
                if len(near) >= 3: p[x, y] = min(near)
    return outlined(im, edge) if edge else im


JET = dict(size=(84, 128), ground=7, power=128, fall=87, rate=330, tongues=7, wide=19, deep=2.6, fat=3.3, mouth=9, begin=.2, end=8.1, cool=.11, pace=.92, seed=11, pool=(12, 4.6))
SPOUT = dict(size=(36, 72), ground=5, power=87, fall=73, rate=130, tongues=5, wide=11, deep=1.5, fat=2.4, dense=3.6, pace=.95, core=.2, mouth=4.5, begin=.2, end=5.3, cool=.14, seed=5, pool=(6, 2.6))
made = {}


def jet(o, frame, last):
    """A jet of lava out of a pit: it swells, shoots up, breaks at the top and falls back to both sides, then it gets thin from below."""
    key = id(o)
    if key not in made: made[key] = thrown(random.Random(o["seed"]), o["begin"], o["end"], o["rate"], o["power"], o["fall"], o["wide"], o["deep"], o["fat"], o["mouth"], o["tongues"], o["size"][0] / 2 - 3, o.get("core", .36))
    w, h = o["size"]; t = (.42, 1.05)[frame] if frame < 2 else frame * o.get("pace", 1.06); left = max(0, min(1, (last - frame) / 3.5)); swell = (.62, .9)[frame] if frame < 2 else 1
    pool = [(0, 0, o["pool"][0] * swell * (.35 + .65 * left), o["pool"][1] * swell * (.4 + .6 * left), 2.6 if left > .3 else 1.2, 1.1 if frame < last - 3 else .25 + .5 * left)] if left > 0 else None
    return liquid(w, h, w / 2, h - o["ground"], made[key], t, o["fall"], o["cool"], pool, thin=1 - .25 * max(0, min(1, (t - o["end"] - 1) / 4)), dense=o.get("dense", 5.4))


def eruption(frame): return jet(JET, frame, 10)
def geyser(frame): return jet(SPOUT, frame, 7)


# Small things -----------------------------------------------------------------------------------------------------------------------
def lava_drop(angle):
    """A drop with a short tail, its bright head flies ahead."""
    im = Image.new("RGBA", (14, 14)); p = im.load(); c, s = math.cos(angle), math.sin(angle)
    for y in range(14):
        for x in range(14):
            u, v = x + .5 - 7, y + .5 - 7; along, aside = u * c + v * s, abs(-u * s + v * c); head = math.hypot(along - 2.2, aside)
            body = aside - 2.9 * ((along + 5.8) / 8) ** 1.6 if -5.8 < along < 2.2 else 9
            if min(head - 2.9, body) > 0: continue
            p[x, y] = LAVA[6] if math.hypot(along - 2.9, aside) < 1.15 else LAVA[5] if head < 2.1 else LAVA[4] if along > -.6 else LAVA[3] if along > -3 else LAVA[2]
    return outlined(im, LAVA[0])


def lava_splash(frame):
    """A drop bursts on the ground: a small crown, then embers."""
    rnd = random.Random(8); drops = []; t = (.25, .8, 1.5, 2.3, 3.1)[frame]; grown = (.45, .8, 1, 1.1, 1.1)[frame]
    for i in range(7):
        a = math.tau * (i + rnd.uniform(-.25, .25)) / 7; far = rnd.uniform(1.7, 2.6); up = rnd.uniform(4.2, 6.6)
        for k in range(3): drops.append((k * .09, math.cos(a) * 2.5, math.sin(a) * 2.5, math.cos(a) * far, math.sin(a) * far, up * (1 - .04 * k), 1.9 - .25 * k, 1.2))
    ring = [(math.cos(a) * 7.2 * grown, math.sin(a) * 3.1 * grown, 2 - .35 * frame, 1.5 - .25 * frame, 1.3, 1.1 - .26 * frame) for a in (math.tau * i / 22 for i in range(22))] if frame < 4 else []
    if frame == 0: ring.append((0, 0, 4.4, 2.2, 3, 1.25))
    return tidy(liquid(26, 18, 13, 12.5, drops, t, 3.9, .24, ring, least=.4, streak=.1, edge=LAVA[0] if frame < 3 else LAVA[1], dense=2.4))


def ember(frame):
    """A spark that goes out."""
    im = Image.new("RGBA", (5, 5)); p = im.load()
    for x, y, tone in (((2, 2, 6), (1, 2, 5), (3, 2, 5), (2, 1, 5), (2, 3, 4), (2, 0, 3), (2, 4, 2), (0, 2, 3), (4, 2, 3)), ((2, 2, 5), (1, 2, 4), (3, 2, 3), (2, 1, 4), (2, 3, 3)), ((2, 2, 3), (2, 1, 2)), ((2, 2, 1),))[frame]: p[x, y] = LAVA[tone]
    return im


def pictures():
    """name: (cells, directions, pictures per second, loops, varied)"""
    web = fissures(164, 118, 8, 90, 6, 9, 1)
    return {
        "lava_crack": ([crack(web, 164, 118, i) for i in range(9)], 1, 11), "eruption": ([eruption(i) for i in range(11)], 1, 14), "geyser": ([geyser(i) for i in range(8)], 1, 15),
        "lava_drop": ([lava_drop(math.tau * i / 16) for i in range(16)], 16, 1), "lava_splash": ([lava_splash(i) for i in range(5)], 1, 14), "ember": ([ember(i) for i in range(4)], 1, 6),
    }


def icons():
    """For cards and lists, at most 50 pixels wide and high."""
    im = Image.new("RGBA", (48, 50)); small = dict(size=(48, 50), ground=12, power=44, fall=28, rate=90, tongues=4, wide=4, deep=.8, fat=2.2, mouth=3, begin=.2, end=9, cool=.16, seed=2, pool=(4, 1.8), dense=3.6)
    im.alpha_composite(crack(fissures(48, 28, 6, 25, 5.6, 4.5, 3, 1), 48, 28, 5), (0, 22)); im.alpha_composite(jet(small, 5, 12))
    return {"FIRE+ROCK": im}
