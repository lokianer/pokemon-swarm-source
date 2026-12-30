"""More pictures of fused attacks for fusion_art.py: the storms. A cyclone, lightning from the sky and a winter that does not end.

All of them are drawn by this file, nothing comes from the games. The funnel is made of bands of wind that run around a bent axis,
those behind it are veils. Lightning walks down in jags and forks. The frost grows like a crystal: straight needles with barbs at a sixth of a turn."""
import functools, math, random
from PIL import Image
from fusion_art import ramp, lerp, noise, smooth
from fusion_art_tree import Field, Wood, tidy
from fusion_art_sky import bolts, laid, limbs, cut, veil, put, spark

TAU = math.tau
NONE = (0, 0, 0, 0)
WHITE = (255, 255, 255, 255)
FLAT = .72           # the ground is seen from above at an angle: this much as high as wide
WIND = ramp("264e70 3f86aa 78bcd2 b4e6ea e4fbf6")        # the first one is the line around it
DUST = ramp("5e4a3a 947858 c4a67c e8d6b0")
VOLT = ramp("6e3a14 b46a0c f0a414 ffd428 fff078 fffbd2")
RIME = ramp("1a4e7c 2c8cc0 62c8e8 a8ecf8 dcfbff")
SNOW = ramp("7c98c8 b4cbee e6f1ff")


# Cyclone --------------------------------------------------------------------------------------------------------------------------
@functools.lru_cache(None)
def wind_bands(seed, count=21):
    """Bands of the funnel: height, how many of them share the turn, where, how long, how much it climbs, how thick, kind (0 wind, 1 dust, 2 wisp), how far out."""
    rnd = random.Random(seed); out = []
    for i in range(count):
        u = .04 + .94 * ((i + rnd.uniform(.15, .85)) / count) ** 1.3; fold = 1 if u < .3 else 2 if u < .7 else 3
        out.append((u, fold, rnd.uniform(0, TAU), rnd.uniform(.6, .92) * TAU / fold, rnd.uniform(.05, .13), (2.1 + 2.5 * u) * rnd.uniform(.75, 1.2), 0, 1))
    for i in range(12): u = rnd.uniform(.12, 1); fold = 1 if u < .3 else 2 if u < .7 else 3; out.append((u, fold, rnd.uniform(0, TAU), rnd.uniform(.3, .6) * TAU / fold, rnd.uniform(.03, .1), .8, 2, rnd.uniform(1.1, 1.32)))
    for i in range(5): out.append((rnd.uniform(.0, .1), 1 + i % 2, rnd.uniform(0, TAU), rnd.uniform(.4, .75) * TAU / (1 + i % 2), rnd.uniform(.02, .07), rnd.uniform(1.5, 2.3), 1, rnd.uniform(5, 12)))
    return out


def cyclone(frame, k=1.0, seed=7, bold=1.0):
    """A leaning funnel. Each band comes back to where it was after the eight pictures."""
    w, h = round(72 * k), round(104 * k); base = h - 2.4 * k; high = h - 9 * k; turn = TAU * frame / 8; size = (w, h)
    def axis(u): return w / 2 + 7 * k * u ** 1.5 + 2.7 * k * math.sin(u * 4.6 - turn) * min(1, u * 2.4)
    def wide(u): return (2.6 + 21 * u ** 1.3) * k * (1 + .07 * math.sin(u * 11 + turn))
    back, front = Field(w, h), Field(w, h); kinds = {}
    for idx, (u, fold, phase, long, rise, thick, kind, out) in enumerate(wind_bands(seed)):
        kinds[idx + 1] = kind
        for j in range(fold):
            a0 = phase + (turn + TAU * j) / fold; n = int(long * (out * k if kind == 1 else wide(u) * out) / .45) + 2
            for s in range(n + 1):
                tt = s / n; a = a0 + long * tt; uu = min(1, max(0, u + rise * (tt - .5))); r = out * k if kind == 1 else wide(uu) * out
                rad = thick * bold * max(k, .55) * .5 * math.sin(math.pi * tt ** 1.35) ** .6 * (.45 + .85 * noise(idx, int(tt * 7), 3)) * (.62 + .38 * abs(math.sin(a)))
                if rad < .3: continue          # torn
                near = math.sin(a); (front if near > -.2 else back).stamp(axis(uu) + r * math.cos(a), base - uu * high + r * .3 * near, max(.42, rad), .5 + .5 * math.cos(a - 2.5), near, idx + 1)
    im = Image.new("RGBA", size); p = im.load()
    for y in range(int(base - high), int(base)):          # mist in its middle, drawn upwards in streaks
        u = (base - y) / high; mid = axis(u); half = wide(u) * .62
        for x in range(max(0, int(mid - half)), min(w, int(mid + half) + 1)):
            if math.sin(y * .85 + (x - mid) * .5 - turn * 2 + 2.5 * math.sin(u * 9)) > .35 and abs(x + .5 - mid) < half * (.55 + .45 * noise(y // 3, 4)): p[x, y] = veil(WIND[1], 110)
    for i, d in enumerate(back.d):          # what runs behind the funnel is a veil
        if d > 0: continue
        x, y = i % w, i // w; kind = kinds[back.id[i]]
        p[x, y] = veil(DUST[0], 150) if kind == 1 else veil(WIND[1], 150) if back.r[i] > .9 and d < -.5 else veil(WIND[0], 110)
    for i, d in enumerate(front.d):
        if d > 1: continue
        x, y = i % w, i // w; rr = front.r[i]; lit = front.t[i]; kind = kinds[front.id[i]]
        if d > 0:
            if rr >= .75 and kind != 2: put(p, size, x, y, veil(DUST[0] if kind else WIND[0], 170))
        elif kind == 1: p[x, y] = DUST[min(3, 1 + int(lit * 2.2 + (-d / max(rr, .6)) * .9))]
        elif rr < .62: p[x, y] = veil(WIND[3], 170)
        else: v = .08 + .5 * lit + .38 * min(1, -d / max(rr, .6)) + .12 * (rr > 1.7); p[x, y] = (*WIND, WHITE)[max(1, min(5, 1 + int(v * 4.7)))]
    for i in range(round(7 * k)):          # what it has torn loose
        u = .1 + .8 * noise(i, 21); a = TAU * (noise(i, 22) + frame / 8 * (1 + i % 2)); r = wide(u) * (1.12 + .3 * noise(i, 23)); x, y = int(axis(u) + r * math.cos(a)), int(base - u * high + r * .3 * math.sin(a))
        if math.sin(a) > -.3: put(p, size, x, y, DUST[0], True); put(p, size, x + 1, y, DUST[2 if i % 2 else 1], True)
    return tidy(im)


@functools.lru_cache(None)
def streaks(seed):
    """Streaks on the ground: how many share the turn, how far out, where, how long, how thick, dust or wind."""
    rnd = random.Random(seed); out = []
    for fold, near, far, count in ((2, .13, .3, 3), (3, .26, .52, 4), (4, .46, .76, 4), (5, .68, .92, 4), (6, .86, 1, 2)):
        for i in range(count): out.append((fold, lerp(near, far, (i + rnd.random()) / count), rnd.uniform(0, TAU), rnd.uniform(.5, .88) * TAU / fold, rnd.uniform(1.2, 2.3), (i + fold) % 2 == 0))
    return out


def gale_web(frame, size=(120, 86), seed=5, bold=1.0):
    """Dust and wind are drawn into a spiral. The inner streaks run faster, all of them are back in place after eight pictures."""
    w, h = size; reach = w / 2 - 2; k = min(1, w / 120 + .25) * bold; f = Field(w, h); kinds = {}
    for idx, (fold, share, phase, long, thick, dust) in enumerate(streaks(seed)):
        kinds[idx + 1] = dust
        for j in range(fold):
            a0 = phase + TAU * (j + frame / 8) / fold; n = int(long * share * reach / .45) + 2
            for s in range(n + 1):
                tt = s / n; a = a0 + long * tt; r = share * reach * (1 - .24 * tt); rad = thick * k * .5 * math.sin(math.pi * tt ** 1.5) ** .6 * (.45 + .85 * noise(idx, int(tt * 8), 5))
                if rad >= .3: f.stamp(w / 2 + math.cos(a) * r, h / 2 + math.sin(a) * r * FLAT, max(.42, rad), tt, idx, idx + 1)
    im = Image.new("RGBA", size); p = im.load()
    for i, d in enumerate(f.d):
        if d > 1: continue
        x, y = i % w, i // w; rr = f.r[i]; tt = f.t[i]; dust = kinds[f.id[i]]
        if d > 0:
            if rr >= .8: p[x, y] = veil(DUST[0] if dust else WIND[0], 170)
        elif dust: p[x, y] = NONE if noise(x // 2, y, 6) < .22 and rr < 1 else DUST[3 if tt > .7 and d < -.4 else 2 if tt > .4 else 1]
        elif rr < .62: p[x, y] = veil(WIND[3], 170)
        else: p[x, y] = WHITE if tt > .72 and d < -.3 else WIND[4] if tt > .5 else WIND[3] if tt > .25 else WIND[2]
    return tidy(im)


CURL = ((1, 10), (7, 11.2), (13, 10.6), (18, 8.6), (20.4, 5.6), (18.6, 2.8), (15.4, 2.8), (13.8, 5.2), (15, 7.4), (17.2, 7))


def gust(frame):
    """A curl of wind: it sweeps in, rolls up and tears."""
    w, h = 24, 14; line = smooth(CURL, 12); n = len(line) - 1; a, b = ((0, .42), (0, .78), (.1, 1), (.42, 1), (.7, 1))[frame]; f = Field(w, h)
    for i, (x, y) in enumerate(line):
        u = i / n
        if a <= u <= b:
            v = (u - a) / (b - a); f.stamp(x, y, .45 + (1, 1.2, 1.1, .7, .2)[frame] * math.sin(math.pi * v ** 1.3) ** .7, u)
            if .15 < v < .7 and u < .5 and frame < 4: f.stamp(x + 1, y + 2.4 - 4.6 * (i % 2 == 0 and frame == 9), .42, 9)
    im = Image.new("RGBA", (w, h)); p = im.load()
    for i, d in enumerate(f.d):
        if d > 1: continue
        x, y = i % w, i // w; rr = f.r[i]
        if d > 0:
            if rr >= .85: p[x, y] = veil(WIND[0], 170)
        elif frame == 4: p[x, y] = veil(WIND[3], 170) if noise(x // 2, y, 3) < .6 else NONE
        elif f.t[i] == 9 or rr < .62: p[x, y] = veil(WIND[3], 170)
        else: p[x, y] = WHITE if d < -.55 or f.t[i] > b - .08 else WIND[4] if rr > 1 else WIND[3]
    return im


# Thousand volts -------------------------------------------------------------------------------------------------------------------
@functools.lru_cache(None)
def channel(size, seed):
    """The way lightning takes from the sky to the foot of the picture, in jags."""
    w, h = size; k = h / 128; rnd = random.Random(seed); x, y = w / 2 + rnd.uniform(-.24, .24) * w, 0.0; end = h - 4.5 * max(k, .6); points = [(x, y)]; zig = rnd.choice((-1, 1))
    while y < end - 1:
        ny = min(end, y + rnd.uniform(4, 12) * max(k, .45)); nx = x + zig * rnd.uniform(2.5, 10) * max(k, .5); zig = -zig if rnd.random() < .82 else zig
        nx = min(w - 5, max(5, lerp(nx, w / 2, (ny / end) ** 2.4))); points.append((nx, ny)); x, y = nx, ny
    points[-1] = (w / 2, end); return tuple(points)


@functools.lru_cache(None)
def forks(size, seed, way):
    """Branches that leave the main stroke and end in the air."""
    w, h = size; k = h / 128; rnd = random.Random(seed * 31 + way); lines = []
    def run(x, y, heading, length, width, t, depth):
        gone = 0; zig = rnd.choice((-1, 1))
        def thick(g): return max(.45, width * max(0, 1 - g / length) ** 1.1)
        while gone < length:
            go = min(rnd.uniform(3, 7) * max(k, .5), length - gone + .5); a = heading + zig * rnd.uniform(.3, .85); zig = -zig; nx, ny = x + math.cos(a) * go, y + math.sin(a) * go
            if not 1.5 < nx < w - 1.5 or ny > h - 16 * k: break
            lines.append((x, y, nx, ny, thick(gone), thick(gone + go), t + gone, t + gone + go)); x, y = nx, ny; gone += go
            if depth < 1 and length - gone > 6 and rnd.random() < .36: run(x, y, heading - zig * rnd.uniform(.5, .9), (length - gone) * rnd.uniform(.5, .9), max(.45, thick(gone) * .7), t + gone, depth + 1)
    points = channel(size, seed)
    for x, y in points[1:-2]:
        if rnd.random() > .85 or y > h * .8: continue
        side = (1 if x < w / 2 else -1) * (1 if rnd.random() < .72 else -1); run(x, y, math.pi / 2 - side * rnd.uniform(.45, 1.05), rnd.uniform(14, 38) * k * (1.1 - .6 * y / h), 1.15 * max(k, .7), y, 0)
    return tuple(lines)


@functools.lru_cache(None)
def stroke(size, seed, main, way, twig):
    """The stroke as a field: the main one `main` times as thick, the branches of `way` `twig` times."""
    w, h = size; k = max(h / 128, .55); f = Field(w, h); points = channel(size, seed)
    for a, b in zip(points, points[1:]) if main else (): f.line(a, b, 1.75 * k * main, 1.6 * k * main, a[1], b[1], fine=.4)
    for ax, ay, bx, by, ra, rb, ta, tb in forks(size, seed, way) if twig else (): f.line((ax, ay), (bx, by), max(.42, ra * twig), max(.42, rb * twig), ta, tb, fine=.4)
    f.far = h; return f


def zap(p, f, frame, power, grown=1e9, least=0, shreds=1.0):
    """Lightning: 2 a fresh stroke, white inside yellow inside a thin brown line, 1 what is left of it."""
    size = (f.w, f.h)
    for x, y, d, rr, t in cut(f, grown, least):
        if shreds < 1 and noise(int(t / 7), int(rr * 9), frame, 3) > shreds: continue
        if power == 2:
            if d > 0:
                if rr >= .9: put(p, size, x, y, VOLT[1])
                elif rr >= .55: put(p, size, x, y, veil(VOLT[1], 170))
            elif t > grown - 8: p[x, y] = WHITE
            else: p[x, y] = WHITE if d <= -1.05 else VOLT[5] if d <= -.5 and rr >= .8 else VOLT[4] if rr >= .7 else VOLT[3]
        elif d <= (-.3 if rr > .9 else 0): p[x, y] = VOLT[4 if power == 1 and rr >= .8 else 3 if power == 1 and noise(x // 2, y // 2, frame) < .7 else 2]
        elif d <= .6 and rr > .9 and power == 1: put(p, size, x, y, veil(VOLT[1], 170))


def hit(p, size, frame, k=1.0):
    """Where the stroke meets the ground: a ragged crown of light, then sparks."""
    w, h = size; cx, cy = w / 2, h - 3.2 * k; rnd = random.Random(40 + frame)
    if frame < 3:
        lines = [l for l in bolts(rnd, 9, 2.5 * k, (11, 15, 12)[frame] * k, 1.25 * max(k, .7), .7, .4, 1, (2.5, 5)) if l[3] * .62 < 2.2 * k]; f = Field(w, h)
        for ax, ay, bx, by, ra, rb, ta, tb in lines: f.line((cx + ax, cy + min(2.6 * k, ay * .62)), (cx + bx, cy + min(2.6 * k, by * .62)), ra, rb, ta, tb, fine=.4)
        zap(p, f, frame, 2)
    big = (5.2, 6.4, 4.6, 2.6, 0)[frame] * k
    for y in range(max(0, int(cy - big - 2)), h):
        for x in range(max(0, int(cx - big * 1.5 - 2)), min(w, int(cx + big * 1.5 + 3))):
            dx, dy = (x + .5 - cx) / 1.35, y + .5 - cy; a = math.atan2(dy, dx); edge = big * (.78 + .2 * math.sin(a * 5 + frame * 2.3) + .14 * math.sin(a * 9 - frame)); far = math.hypot(dx, dy)
            if far < edge and big: p[x, y] = WHITE if far < edge - 1.6 and frame < 3 else VOLT[5] if far < edge - 1 and frame < 3 else VOLT[4 if frame < 3 else 3] if far < edge - .5 else VOLT[2 if frame < 3 else 1]
            elif far < edge + 1 and big and not p[x, y][3]: p[x, y] = VOLT[1] if frame < 3 else veil(VOLT[0], 170)
    for i in range((5, 8, 9, 8, 6)[frame]):          # sparks jump away
        a = -math.pi * rnd.uniform(.06, .94); far = rnd.uniform(5, 9 + 4.5 * frame) * k; x, y = int(cx + math.cos(a) * far * 1.5), int(cy + math.sin(a) * far)
        if frame < 3: spark(p, size, x, y, rnd.random() < .4, VOLT[3])
        else: put(p, size, x, y, VOLT[3], True); put(p, size, x, y + 1, VOLT[1 if frame == 4 else 2])
    for x in range(int(cx - 4.5 * k), int(cx + 4.5 * k) + 1):          # the foot stands on the ground
        if not p[x, h - 1][3] and noise(x, frame, 8) < .75: p[x, h - 1] = VOLT[1 if frame > 2 or abs(x - cx) > 2.5 * k else 3]


def sky_bolt(frame, size=(48, 128), seed=11):
    """0 the leader feels its way down, 1 and 2 the stroke, 3 it strikes again along other branches, 4 and 5 shreds."""
    im = Image.new("RGBA", size); p = im.load(); h = size[1]; k = h / 128
    if frame == 0: zap(p, stroke(size, seed, .5, 0, .7), frame, 2, h * .64)
    elif frame == 1: zap(p, stroke(size, seed, 1.18, 0, 1.0), frame, 2)
    elif frame == 2: zap(p, stroke(size, seed, 0, 0, .8), frame, 1, shreds=.8); zap(p, stroke(size, seed, .95, 0, 0), frame, 2)
    elif frame == 3: zap(p, stroke(size, seed, 0, 0, .6), frame, 1, shreds=.4); zap(p, stroke(size, seed, 1.08, 1, .95), frame, 2)
    elif frame == 4: zap(p, stroke(size, seed, .62, 1, .6), frame, 1, shreds=.62)
    else: zap(p, stroke(size, seed, .5, 1, 0), frame, 0, shreds=.34)
    if frame: hit(p, size, frame - 1, max(k, .6))
    return tidy(im)


@functools.lru_cache(None)
def crawl(size, seed, long, arms, start=4.0):
    return laid(size, bolts(random.Random(seed), arms, start, long, 1.3 * min(1, size[0] / 80 + .2), .85, .62, 2, (2.5, 6)), FLAT)


def volt_web(frame, size=(92, 66), long=47.0):
    """The stroke runs on over the ground: it forks outwards, a second one answers, the ends flare once more and sparks are left."""
    a, b = crawl(size, 6, long, 7), crawl(size, 9, long * .9, 6, 6.0); im = Image.new("RGBA", size); p = im.load(); w, h = size
    if frame < 3: zap(p, a, frame, 2, a.far * (.42, .76, 1.05)[frame])
    elif frame == 3: zap(p, a, frame, 1, shreds=.5); zap(p, b, frame, 2, b.far * .7)
    elif frame == 4: zap(p, b, frame, 2)
    elif frame == 5: zap(p, b, frame, 1, shreds=.7); zap(p, a, frame, 2, least=a.far * .62)
    elif frame == 6: zap(p, b, frame, 1, least=b.far * .35, shreds=.5)
    else: zap(p, a, frame, 0, least=a.far * .5, shreds=.3)
    big = (6.5, 5.5, 4, 2.6, 0, 0, 0, 0)[frame] * w / 92
    for y in range(h if big else 0):          # the hit glows in the middle
        for x in range(w):
            dx, dy = x + .5 - w / 2, (y + .5 - h / 2) / FLAT; ang = math.atan2(dy, dx); edge = big * (.72 + .26 * math.sin(ang * 5 + frame * 2) + .16 * math.sin(ang * 8 - frame)); far = math.hypot(dx, dy)
            if far < edge: p[x, y] = WHITE if far < edge - 1.8 else VOLT[5] if far < edge - 1 else VOLT[3]
            elif far < edge + 1 and not p[x, y][3]: p[x, y] = VOLT[1]
    rnd = random.Random(frame * 7 + 2)
    for i in range(round((3, 6, 9, 9, 8, 9, 8, 6)[frame] * min(1, w / 92))):          # sparks jump up where it runs
        x, y, d, rr, t = rnd.choice(list(cut(b if frame in (3, 4, 6) else a, a.far * (.42, .76, 1.05)[frame] if frame < 3 else 1e9, a.far * (0, 0, .3, .2, .3, .5, .4, .5)[frame])))
        spark(p, size, x, y - rnd.randrange(1, 5 + frame // 2), rnd.random() < .45, VOLT[3])
    return tidy(im)


def charge(frame):
    """A ball of charge: arcs leap out of it, those of the picture before are still fading."""
    size = (40, 40); im = Image.new("RGBA", size); p = im.load()
    def arcs(i): return laid(size, bolts(random.Random(i * 5 + 2), 5, 3.6, 13.5, 1.0, .9, .55, 1, (2.5, 5), i * 1.37), 1)
    zap(p, arcs((frame - 1) % 6), frame, 1, shreds=.55); zap(p, arcs(frame), frame, 2)
    for y in range(12, 28):
        for x in range(12, 28):
            dx, dy = x + .5 - 20, y + .5 - 20; a = math.atan2(dy, dx); edge = 4.5 + 1.0 * math.sin(a * 3 + frame * 2.1) + .7 * math.sin(a * 5 - frame * 1.7); far = math.hypot(dx, dy)
            if far < edge: p[x, y] = WHITE if far < edge - 2 else VOLT[5] if far < edge - 1.1 else VOLT[3]
            elif far < edge + 1 and not p[x, y][3]: p[x, y] = VOLT[1]
    rnd = random.Random(frame + 60)
    for i in range(5): a = rnd.uniform(0, TAU); far = rnd.uniform(9, 17); spark(p, size, int(20 + math.cos(a) * far), int(20 + math.sin(a) * far), i < 2, VOLT[3])
    return tidy(im)


# Eternal winter -------------------------------------------------------------------------------------------------------------------
@functools.lru_cache(None)
def cluster(seed):
    """Crystals that stand in one foot, from the outer ones behind to the small one in front: where, how much it leans, how long, half as wide."""
    rnd = random.Random(seed); out = []
    for i, lean in enumerate((-.72, .64, -.36, .31, -.04, .17)):
        long = 42 * math.cos(lean) ** 3 * rnd.uniform(.92, 1) * (.5 if i == 5 else 1); out.append((lean * 3.2 + (2.2 if i == 5 else 0), lean + rnd.uniform(-.04, .04), long, 2.0 + long * .062))
    return out


def crystals(frame, k=1.0, seed=4):
    """The cluster without what flies around it."""
    w, h = round(32 * k), round(48 * k); size = (w, h); im = Image.new("RGBA", size); p = im.load(); grow = (.3, .7, 1.07, 1, 1, 1, 1, 1)[frame]; fat = (.62, .85, 1, 1, 1, 1, 1, 1)[frame]
    band = {4: 10, 5: 30}.get(frame)
    for off, lean, long, half in cluster(seed):
        long *= grow * k; half *= fat * max(k, .7) * (1 if k == 1 else .85); bx, by = w / 2 + off * k, h - .5; ux, uy = math.sin(lean), -math.cos(lean)
        for y in range(h):
            for x in range(w):
                dx, dy = x + .5 - bx, y + .5 - by; s = dx * ux + dy * uy; c = dx * -uy + dy * ux
                if s < -.5 or s > long + 1: continue
                wide = half * min(1, (long - s) / (half * 2.7)) * min(1, .5 + max(0, s) / 6)
                if abs(c) > wide:
                    if abs(c) <= wide + 1 and s <= long and wide > 0: p[x, y] = RIME[0]
                    elif s > long and abs(c) < .7: p[x, y] = RIME[0]
                    continue
                q = c / max(wide, .01); tip = s > long - (7 if frame < 3 else 2.5)
                if tip or (band is not None and abs(x * .7 + y - band - 8) < 2.2): p[x, y] = WHITE
                elif q < -.38: p[x, y] = RIME[4] if q > -.62 and wide > 2 else RIME[3]
                elif q < .3: p[x, y] = WHITE if q < -.12 and s > long * .3 and wide > 1.6 else veil(RIME[4], 170) if int(s / 5) % 3 else veil(RIME[3], 170)
                else: p[x, y] = RIME[1] if q > .72 and wide > 2 else RIME[2]
    for i in range(-9, 10):          # ice and snow at its foot
        x = int(w / 2 + i * k)
        if noise(i, 5) < .8 - abs(i) * .05: put(p, size, x, h - 1, RIME[0] if abs(i) > 6 else SNOW[1 + (i % 3 == 0)], True)
        if abs(i) < 7 and noise(i, 6) < .5 and frame: put(p, size, x, h - 2, SNOW[2] if i % 2 else WHITE, True)
    return im


def ice_spike(frame, k=1.0):
    """0 to 3 it shoots up, 4 and 5 light runs over it, 6 it cracks, 7 the shards fall."""
    im = crystals(frame, k); size = im.size; w, h = size
    if frame >= 6:
        rnd = random.Random(12); cells = [(rnd.uniform(3, w - 3), rnd.uniform(4, h - 6)) for _ in range(22)]; src = im.load(); im = Image.new("RGBA", size); p = im.load(); far = (2.6, 6.0)[frame - 6]
        for y in range(h):
            for x in range(w):
                if not src[x, y][3]: continue
                c = min(range(22), key=lambda i: (cells[i][0] - x) ** 2 + (cells[i][1] - y) ** 2); cx, cy = cells[c]; l = math.hypot(cx - w / 2, cy - h * .6) or 1
                nx, ny = x + round((cx - w / 2) / l * far * (.6 + .8 * noise(c, 2))), y + round((cy - h * .6) / l * far * .6 + (0, 4 + 5 * noise(c, 3))[frame - 6] * (1 - cy / h))
                if frame == 7 and (noise(c, 4) < .12 or (x - cx) ** 2 + (y - cy) ** 2 > 24 + 50 * noise(c, 5)): continue
                colour = src[x, y]
                if frame == 7 and noise(c, 7) < .3 and colour[3] == 255 and colour != RIME[0]: colour = veil(colour, 170)
                put(p, size, nx, ny, colour, True)
        tidy(im)
    else: p = im.load()
    rnd = random.Random(frame + 3)
    for i in range((2, 3, 4, 2, 5, 6, 7, 9)[frame]):          # splinters and glitter
        if frame < 3: x, y = w / 2 + rnd.uniform(-12, 12) * k, h - 3 - rnd.uniform(0, 8 + 5 * frame) * k
        else: off, lean, long, half = rnd.choice(cluster(4)); s = long * k * rnd.uniform(.35, 1.02); x, y = w / 2 + off * k + math.sin(lean) * s + rnd.uniform(-3, 3) * (1 + (frame > 5) * 2), h - .5 - math.cos(lean) * s + rnd.uniform(-2, 2) + (frame - 5) * 3 * (frame > 5)
        spark(p, size, int(x), int(y), rnd.random() < (.2 if frame < 3 else .55), RIME[2])
    return im


def needle(wood, rnd, at, heading, length, depth, step, bend=0.0):
    """Frost that grows like a crystal: a needle with barbs at a sixth of a turn on both sides, and each barb is a needle again."""
    gone = 0; k = 0
    while gone < length:
        heading += bend * step / length + rnd.uniform(-.045, .045); at = wood.add(wood.x[at] + math.cos(heading) * step, wood.y[at] + math.sin(heading) * step, at); gone += step; k += 1
        if depth < 2 and k % 2 == 0 and gone < length * .93:
            for way in (1, -1):
                barb = min(length - gone, gone * .8 + 4) * rnd.uniform(.5, .9) * (.6 if depth else 1)
                if barb > 3.4 and (depth == 0 or rnd.random() < .62): needle(wood, rnd, at, heading + way * TAU / 6, barb, depth + 1, step, -way * rnd.uniform(0, .3))


@functools.lru_cache(None)
def rime(size, radius, seed):
    """The frost, the snow drifts (where, how far out, how long, how thick) and the powder between them."""
    rnd = random.Random(seed); wood = Wood(); wood.add(0, 0, -1, 0); step = max(1.7, radius * .03)
    for i in range(12):          # six long needles and six short ones between them
        a = TAU * i / 12 + .26 + rnd.uniform(-.07, .07); at = wood.add(math.cos(a) * radius * .08, math.sin(a) * radius * .08, 0)
        needle(wood, rnd, at, a, radius * (1 if i % 2 == 0 else .58) * rnd.uniform(.88, 1), 0, step, rnd.choice((-1, 1)) * rnd.uniform(.12, .42))
    n = wood.tips(); most = max(n[1:]); r = [.42 + 1.2 * ((v - 1) / max(1, most - 1)) ** .5 * min(1, radius / 50) for v in n]
    drifts = []; scale = min(1, radius / 60)
    while len(drifts) < round(15 * scale):
        a = rnd.uniform(0, TAU); far = radius * math.sqrt(rnd.uniform(.1, .92))
        if abs(math.sin(a)) > .38 and all(abs(far - f) > radius * .09 or abs((a - b + math.pi) % TAU - math.pi) > 1.1 for b, f, *_ in drifts): drifts.append((a, far, rnd.uniform(14, 30) * scale, rnd.uniform(2.6, 4.4) * max(scale, .6)))
    powder = tuple((rnd.uniform(0, TAU), radius * math.sqrt(rnd.uniform(.03, 1))) for _ in range(round(90 * scale * scale)))
    return laid(size, limbs(wood, r, radius * .12)), wood, tuple(drifts), powder


def winter_web(frame, size=(200, 144), radius=97, seed=6):
    """0 to 4 frost grows over the ground and snow drifts up, 5 to 7 light runs through it, 8 and 9 it melts."""
    f, wood, drifts, powder = rime(size, radius, seed); im = Image.new("RGBA", size); p = im.load(); w, h = size; front = f.far * (.2, .4, .6, .8, 1.02)[frame] if frame < 5 else 1e9
    pulse = f.far * (.36, .68, 1.02)[frame - 5] if 5 <= frame < 8 else None; band = f.far * .2
    if frame < 8:
        for x, y, d, rr, t in cut(f, front):
            lit = t > front - 8 or (pulse is not None and pulse - band < t <= pulse)
            if d > 0:
                if rr >= .95: p[x, y] = veil(RIME[1], 170)
                elif rr >= .6 and f.d[y * w + x - w if y else 0] <= 0: p[x, y] = veil(RIME[1], 110)
            elif lit: p[x, y] = WHITE
            else: p[x, y] = WHITE if d <= -.75 and rr >= 1.2 else RIME[4] if rr >= .95 else RIME[3] if rr >= .6 else RIME[2] if noise(x // 2, y // 2, 4) < .7 else RIME[3]
    else:
        for x, y, d, rr, t in cut(f):
            if d <= 0 and noise(x // 2, y // 2, 31) < (.6, .22)[frame - 8] + .2 * (rr > 1): p[x, y] = veil(RIME[3] if rr > .9 and frame == 8 else RIME[2], 170 if frame == 8 else 150)
    tidy(im)
    for n, (a, far) in enumerate(powder):          # powder snow
        if far > front - 4 or (frame >= 8 and noise(n, frame) < (.5, .75)[frame - 8]): continue
        x, y = int(w / 2 + math.cos(a) * far), int(h / 2 + math.sin(a) * far * FLAT); lit = pulse is not None and pulse - band < far <= pulse
        put(p, size, x, y, WHITE if frame < 8 else veil(SNOW[2], 170)); put(p, size, x + 1, y, SNOW[2] if lit else SNOW[1] if frame < 8 else veil(SNOW[1], 170)); lit and n % 3 == 0 and put(p, size, x, y - 1, WHITE)
    s = Field(w, h)
    for n, (a0, far, long, thick) in enumerate(drifts):          # snow drifts lie around the middle like ripples
        big = min(1, max(0, (front - far) / (f.far * .2))) * (1, .7, .42)[max(0, frame - 7)]
        if big < .25: continue
        steps = int(long * big / .45) + 2
        for q in range(steps + 1):
            tt = q / steps; a = a0 + (tt - .5) * long * big / far; rad = thick * .5 * big * math.sin(math.pi * tt) ** .6 * (.55 + .7 * noise(n, int(tt * 6), 2))
            s.stamp(w / 2 + math.cos(a) * far, h / 2 + math.sin(a) * far * FLAT, max(.45, rad), far, 0, n + 1)
    def out(x, y): return not (0 <= x < w and 0 <= y < h) or s.d[y * w + x] > 0
    for i, d in enumerate(s.d):          # a white back, a blue shade towards the viewer
        if d > 1: continue
        x, y = i % w, i // w; lit = pulse is not None and pulse - band < s.t[i] <= pulse
        if d > 0:
            if frame < 8 and s.r[i] > 1 and not out(x, y - 1): p[x, y] = veil(SNOW[0], 170)
            continue
        tone = WHITE if lit or out(x, y - 1) or (out(x - 1, y) and not out(x, y + 1)) else SNOW[1] if out(x, y + 1) or out(x + 1, y) else SNOW[2] if s.r[i] > 1.5 and out(x, y + 2) else WHITE if noise(x // 2, y, 9) < .5 else SNOW[2]
        p[x, y] = tone if frame < 8 else veil(tone, 170 if frame == 8 else 150)
    for i in range(1, len(wood.x)):          # it glitters
        if wood.t[i] > front or noise(i, frame, 12) > (.01, .013, .016, .02, .024, .085, .085, .085, .05, .03)[frame]: continue
        spark(p, size, int(w / 2 + wood.x[i]), int(h / 2 + wood.y[i] * FLAT) - (int(3 * noise(i, 7)) if frame >= 5 else 0), noise(i, 9, frame) < .45, RIME[2])
    return im


def snow_gust(frame):
    """Snow that whirls up and is blown apart."""
    size = (26, 18); im = Image.new("RGBA", size); p = im.load(); rnd = random.Random(9); turn = frame * .8; out = (.42, .68, .86, 1, 1.12)[frame]
    for j in range(2):          # the wind that carries it
        a0 = j * math.pi + turn + .4
        for s in range(0 if frame == 4 else 26):
            a = a0 - s * .055; r = (5.5 + 3.5 * j) * out * (1 + s * .012); x, y = int(13 + math.cos(a) * r * 1.25), int(9 + math.sin(a) * r * .68)
            if noise(s // 3, j, frame) < .8: put(p, size, x, y, veil(RIME[3] if s < 12 else RIME[2], 170))
    for i in range(13):
        a = rnd.uniform(0, TAU) + turn * rnd.uniform(.7, 1.2); r = rnd.uniform(2, 9.5) * out; big = rnd.random() < .4; x, y = int(13 + math.cos(a) * r * 1.25), int(9 + math.sin(a) * r * .68) - (1 if frame in (1, 2) and i % 2 else 0)
        if (frame == 0 and i % 2) or (frame == 4 and i % 3 == 0): continue
        if frame == 4: big = False
        for u, v in ((1, 0), (-1, 0), (0, 1), (0, -1)) if big else ((0, 1),): put(p, size, x + u, y + v, RIME[2] if big else SNOW[1], True)
        put(p, size, x, y, WHITE, True)
    return im


def pictures():
    """name: (cells, directions, pictures per second, loops, varied)"""
    return {
        "cyclone": ([cyclone(i) for i in range(8)], 1, 14, True), "gale_web": ([gale_web(i) for i in range(8)], 1, 12, True), "gust": ([gust(i) for i in range(5)], 1, 12),
        "sky_bolt": ([sky_bolt(i) for i in range(6)], 1, 18), "volt_web": ([volt_web(i) for i in range(8)], 1, 14), "charge": ([charge(i) for i in range(6)], 1, 14, True),
        "ice_spike": ([ice_spike(i) for i in range(8)], 1, 14), "winter_web": ([winter_web(i) for i in range(10)], 1, 11), "snow_gust": ([snow_gust(i) for i in range(5)], 1, 11),
    }


def icons():
    """For cards and lists, at most 50 pixels wide and high: each storm on its ground."""
    solid = [*range(256)] * 3 + [255 if a else 0 for a in range(256)]
    wind = Image.new("RGBA", (48, 50)); wind.alpha_composite(gale_web(2, (48, 28), 2, 1.7), (0, 22)); funnel = cyclone(1, .46, 7, 1.6); wind.alpha_composite(funnel, ((48 - funnel.width) // 2 - 2, 40 - funnel.height))
    wind = wind.point([*range(256)] * 3 + [a if a >= 170 else 0 for a in range(256)])          # without the veils behind the funnel
    volt = Image.new("RGBA", (48, 50)); volt.alpha_composite(volt_web(4, (48, 30), 21.0), (0, 20)); volt.alpha_composite(sky_bolt(1, (30, 38), 5), (9, 0))
    ice = Image.new("RGBA", (48, 50)); ice.alpha_composite(winter_web(6, (48, 34), 23, 2), (0, 16)); spike = ice_spike(5, .8); ice.alpha_composite(spike, ((48 - spike.width) // 2, 38 - spike.height))
    return {"FLYING+FLYING": wind.point(solid), "ELECTRIC+ELECTRIC": volt.point(solid), "ICE+ICE": ice.point(solid)}
