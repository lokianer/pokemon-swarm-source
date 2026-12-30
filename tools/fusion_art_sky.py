"""More pictures of fused attacks for fusion_art.py: the railgun, the meteorite, the supernova and the northern lights.

All of them are drawn by this file, nothing comes from the games. Lightning, cracks and frost grow from the middle outwards and get as
thick as what they carry, fire and dust are particles that are thrown and add up in the pixels they cover: how much there is of them
and how hot it is gives the tone. Each of the four has a flat picture that lies on the ground."""
import functools, math, random
from PIL import Image
import type_effects
from fusion_art_tree import Wood, colonise, Field, relaxed

noise = type_effects.noise
TAU = math.tau
NONE = (0, 0, 0, 0)
WHITE = (255, 255, 255, 255)
FLAT = .72           # the ground is seen from above at an angle: this much as high as wide

# From dark to light, the first one is the line around it.
def ramp(text): return [tuple(int(c[i:i + 2], 16) for i in (0, 2, 4)) + (255,) for c in text.split()]
def veil(colour, alpha): return (*colour[:3], alpha)
ARC = ramp("1c1c70 3040c8 3c88f0 70ccff b4f2ff e6ffff ffffff")
HOT = ramp("5a1010 a02410 e04c14 ff8c20 ffc440 fff08c fffce4")
NOVA = ramp("4c0c44 941450 d83040 ff6a28 ffb838 fff49c ffffff")
ICE = ramp("1c3c80 3470c8 5ca8f0 98d8ff c8f0ff eefcff ffffff")
ROCK = ramp("1c1420 40303c 6a5454 947a6c c0a68c e8d8b8")
EARTH = ramp("21131c 3e2428 5e3a32 82543e a87a58 cca47c")
STEEL = ramp("202c50 6878a0 a8b8d4 e4ecf8")
SHUT = (36, 20, 28, 255)


def tidy(im, least=1):
    """Takes away pixels that stand alone."""
    p = im.load(); w, h = im.size
    gone = [(x, y) for y in range(h) for x in range(w) if p[x, y][3] and sum(1 for i in (-1, 0, 1) for j in (-1, 0, 1) if (i or j) and 0 <= x + i < w and 0 <= y + j < h and p[x + i, y + j][3]) < least]
    for at in gone: p[at] = NONE
    return im


def outlined(im, colour):
    w, h = im.size; a = im.load(); out = im.copy(); b = out.load()
    for y in range(h):
        for x in range(w):
            if not a[x, y][3] and any(0 <= x + i < w and 0 <= y + j < h and a[x + i, y + j][3] == 255 for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1))): b[x, y] = colour
    return out


def put(p, size, x, y, colour, force=False):
    if 0 <= x < size[0] and 0 <= y < size[1] and (force or colour[3] >= p[x, y][3]): p[x, y] = colour


def spark(p, size, x, y, big, soft, core=WHITE):
    """A point of light, the larger ones with four rays."""
    for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1)) if big else ((1, 0),): put(p, size, x + i, y + j, soft)
    put(p, size, x, y, core, True)


# Things that grow ---------------------------------------------------------------------------------------------------------------
def bolts(rnd, arms, start, long, wide, jag=.6, fork=.4, twigs=2, step=(4, 9), turn=.2):
    """Jagged lines that run out from the middle and fork: (from, to, how thick at both ends, how far from the middle at both ends)."""
    out = []
    def run(x, y, heading, length, width, far, depth):
        gone = 0; zig = rnd.choice((-1, 1)); side = rnd.choice((-1, 1))
        def thick(g): return max(.45, width * max(0, 1 - g / length) ** 1.2)
        while gone < length:
            go = min(rnd.uniform(*step) * (1, .7, .5)[depth], length - gone + .5); a = heading + zig * rnd.uniform(.4, 1) * jag; zig = -zig
            nx, ny = x + math.cos(a) * go, y + math.sin(a) * go; out.append((x, y, nx, ny, thick(gone), thick(gone + go), far + gone, far + gone + go))
            x, y = nx, ny; gone += go; left = length - gone
            if depth < twigs and left > 6 and gone > length * .18 and rnd.random() < fork * (1, .7, .4)[depth]:
                side = -side; run(x, y, heading + side * rnd.uniform(.6, 1.1), left * rnd.uniform(.4, .8), max(.45, thick(gone) * .6), far + gone, depth + 1)
    for i in range(arms):
        a = TAU * (i + rnd.uniform(-.28, .28)) / arms + turn; near = start * rnd.uniform(.8, 1.3); run(math.cos(a) * near, math.sin(a) * near, a + rnd.uniform(-.3, .3), long * rnd.uniform(.72, 1), wide * rnd.uniform(.75, 1.1), start, 0)
    return out


def limbs(wood, r, least=0):
    return [(wood.x[u], wood.y[u], wood.x[i], wood.y[i], r[u], r[i], wood.t[u], wood.t[i]) for i, u in enumerate(wood.up) if u >= 0 and wood.t[u] >= least]


def laid(size, lines, flat=FLAT):
    """The lines on the ground around the middle of a picture."""
    w, h = size; f = Field(w, h); mx, my = w / 2, h / 2
    for ax, ay, bx, by, ra, rb, ta, tb in lines: f.line((mx + ax, my + ay * flat), (mx + bx, my + by * flat), ra, rb, ta, tb)
    f.far = max(line[7] for line in lines); return f


def cut(f, grown=1e9, least=0):
    """Every pixel of what has grown so far: x, y, how far outside it lies, how thick it is there, how far from the middle. Young ends are thin."""
    w = f.w
    for i, d in enumerate(f.d):
        if d > 1: continue
        t = f.t[i]
        if t > grown or t < least: continue
        rr = f.r[i]; young = .45 + (grown - t) * .13
        if young < rr: d += rr - young; rr = young
        if d <= 1: yield i % w, i // w, d, rr, t


def glowing(p, f, frame, colours, grown=1e9, pulse=None, band=1, cold=0.0, line=.9, soft=.62, flicker=.16):
    """Paints what glows: hot in its middle and near the middle of the picture, white where it has just grown and where the pulse runs."""
    w = f.w; far = f.far
    for x, y, d, rr, t in cut(f, grown):
        if d > 0:
            if rr >= line: p[x, y] = colours[0]
            elif rr >= soft and f.d[y * w + x - w if y else 0] <= 0: p[x, y] = veil(colours[1], 170)
            continue
        now = min(1, -d / max(rr, .6)); heat = .12 + .42 * now + .2 * min(1, rr / 2) + .34 * max(0, 1 - t / far) ** 1.3 + flicker * math.sin(t * .23 - frame * 2.1) + .12 * (noise(x // 2, y // 2, frame) - .5) - cold
        if grown < 1e8: heat += .9 * max(0, 1 - (grown - t) / 14)
        if pulse is not None and pulse - band < t <= pulse: heat += .28 + .4 * (t - pulse + band) / band
        p[x, y] = colours[max(1, min(6, int(1 + heat * 5.4)))]


# Things that are thrown ---------------------------------------------------------------------------------------------------------
def splat(field, w, h, x, y, r, much, heat):
    for py in range(max(0, int(y - r)), min(h, int(y + r) + 2)):
        for px in range(max(0, int(x - r)), min(w, int(x + r) + 2)):
            k = 1 - ((px + .5 - x) / r) ** 2 - ((py + .5 - y) / r) ** 2
            if k > 0: c = field[py * w + px]; c[0] += k * much; c[1] += k * much * heat


def toned(field, w, h, colours, least=.42, dense=3.0, line=True, cuts=(.18, .36, .56, .74, .92)):
    """The picture of all that was thrown: how hot a pixel is, and how much there is in it, gives its tone."""
    im = Image.new("RGBA", (w, h)); p = im.load()
    for i, (much, hot) in enumerate(field):
        if much < least: continue
        v = hot / much * (.3 + .7 * min(1, much / dense)); p[i % w, i // w] = colours[1 + sum(v > c for c in cuts)]
    tidy(im, 2)
    for y in range(1, h - 1):            # no holes of one pixel
        for x in range(1, w - 1):
            if not p[x, y][3]:
                near = [p[x + i, y + j] for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1)) if p[x + i, y + j][3]]
                if len(near) >= 3: p[x, y] = min(near)
    return outlined(im, colours[0]) if line else im


def stone(size, cx, cy, radius, seed, light=(-.6, -.8), veins=0.0):
    """A broken rock: flat faces that meet in edges, and what is still hot glows in the cracks between them."""
    rnd = random.Random(seed); im = Image.new("RGBA", size); p = im.load(); lx, ly = light
    faces = [(rnd.uniform(-1, 1) * radius, rnd.uniform(-1, 1) * radius, rnd.uniform(-.24, .24)) for _ in range(max(5, int(radius * radius / 9)))]
    for y in range(max(0, int(cy - radius * 1.3)), min(size[1], int(cy + radius * 1.3) + 2)):
        for x in range(max(0, int(cx - radius * 1.3)), min(size[0], int(cx + radius * 1.3) + 2)):
            dx, dy = x + .5 - cx, y + .5 - cy; a = math.atan2(dy, dx); far = math.hypot(dx, dy); edge = radius * (1 + .09 * math.sin(a * 5 + seed) + .07 * math.sin(a * 8 + 2 * seed) + .04 * math.sin(a * 13 + 3 * seed))
            if far > edge: continue
            near = sorted((math.hypot(dx - u, dy - v), k) for u, v, k in faces)[:2]; seam = near[1][0] - near[0][0]
            lit = .5 + .5 * (dx * lx + dy * ly) / radius + near[0][1]; tone = max(1, min(5, 1 + int(lit * 4.7)))
            if far > edge - 1.1 and radius > 4: tone = max(1, tone - 1)
            if seam < .8 and radius > 3.4: p[x, y] = HOT[max(1, min(6, int(veins * (5.5 - 3 * far / radius) + 2 * noise(x, y, seed))))] if veins and noise(int(near[0][1] * 99), int(near[1][1] * 99)) < veins + .3 else ROCK[max(1, tone - 2)]
            else: p[x, y] = ROCK[tone]
    return outlined(im, ROCK[0])


# Railgun ------------------------------------------------------------------------------------------------------------------------
@functools.lru_cache(None)
def arcs(size, seed, long, arms=7, start=9.0, wide=1.15, flat=FLAT):
    return laid(size, bolts(random.Random(seed), arms, start, long, wide, .75, .5, 2, (3, 7)), flat)


def strike(p, f, frame, strength, grown=1e9, least=0, shreds=1.0):
    """Lightning: 2 a fresh stroke, white with a blue line around it, 1 what is left of it, thin."""
    size = (f.w, f.h)
    for x, y, d, rr, t in cut(f, grown, least):
        if shreds < 1 and noise(int(t / 8), int(rr * 9), frame, 3) > shreds: continue
        if strength == 2:
            if d > 0:
                if rr >= .95: put(p, size, x, y, ARC[2])
                elif rr >= .6: put(p, size, x, y, veil(ARC[2], 170))
            else: p[x, y] = WHITE if rr >= .8 and (d <= -.4 or t > grown - 9) else ARC[5] if rr >= .6 else ARC[4] if t < f.far * .7 else ARC[3]
        elif d <= (-.35 if rr > .9 else 0): p[x, y] = ARC[4] if rr >= .8 else ARC[3] if noise(x // 2, y // 2, frame) < .7 else ARC[2]


def arc_web(frame, size=(120, 86), long=57):
    """Electricity that jumps over the ground: one stroke races outwards, a second one answers, shreds and sparks are left."""
    a, b = arcs(size, 3, long), arcs(size, 8, long * .92, 6, 11.0, 1.0); im = Image.new("RGBA", size); p = im.load()
    if frame < 3: strike(p, a, frame, 2, a.far * (.45, .8, 1.05)[frame])
    elif frame == 3: strike(p, b, frame, 1, b.far * .6); strike(p, a, frame, 2)
    elif frame == 4: strike(p, a, frame, 1); strike(p, b, frame, 2)
    elif frame == 5: strike(p, a, frame, 1, least=a.far * .3, shreds=.5); strike(p, b, frame, 1)
    elif frame == 6: strike(p, b, frame, 1, least=b.far * .45, shreds=.55)
    else: strike(p, a, frame, 1, least=a.far * .6, shreds=.3)
    rnd = random.Random(frame * 7 + 1)
    for i in range((3, 6, 9, 9, 8, 8, 7, 6)[frame]):          # sparks jump up where it runs
        x, y, d, rr, t = rnd.choice(list(cut(a if frame % 2 == 0 else b, a.far * (.45, .8, 1.05)[frame] if frame < 3 else 1e9, a.far * (0, 0, .3, .2, .3, .4, .5, .6)[frame])))
        spark(p, size, x, y - rnd.randrange(1, 5 + frame // 2), rnd.random() < .45, ARC[3])
    return tidy(im)


def coil(angle, age):
    """A ring of magnets that the shot flies through. Its near half is thicker, lightning jumps off it, it grows and gets thin, at last it breaks into arcs."""
    side = 42; f = Field(side, side); c, s = math.cos(angle), math.sin(angle); a, b, thick = ((11.5, 5, 2.1), (14.5, 6, 1.5), (17, 7, .8))[age]; n = 120
    def at(turn, more=0): return (21 + (b + more * .4) * math.cos(turn) * c - (a + more) * math.sin(turn) * s, 21 + (b + more * .4) * math.cos(turn) * s + (a + more) * math.sin(turn) * c)
    for k in range(n):
        turn = TAU * k / n; near = .5 - .5 * math.cos(turn)
        if (k + 8) % 20 >= 13 if age == 2 else k % 15 >= 13: continue          # between the magnets
        x, y = at(turn); f.stamp(x, y, thick * (.62 + .38 * near), k)
    for i, (turn, long) in enumerate(((math.pi / 2, 6.2), (-math.pi / 2, 6.2), (math.pi, 4.4), (.2, 4.4))[:(2, 4, 3)[age]]):          # lightning jumps off it
        long *= (1, .78, .7)[age]; way = [at(turn + age * .5, .6), at(turn + age * .5 + .22 * (-1) ** i, long * .45), at(turn + age * .5 - .12 * (-1) ** i, long * .8), at(turn + age * .5 + .1 * (-1) ** i, long)]
        for (x0, y0), (x1, y1) in zip(way, way[1:]): f.line((x0, y0), (x1, y1), .45, .4, 999, 999, fine=.3)
    im = Image.new("RGBA", (side, side)); p = im.load()
    for x, y, d, rr, t in cut(f):
        magnet = int(t / 15) % 2
        if t == 999: p[x, y] = (NONE if d > 0 else ARC[5] if age < 2 else ARC[3])
        elif d > 0: p[x, y] = ARC[0] if age < 2 else veil(ARC[1], 170)
        elif age == 2: p[x, y] = ARC[4] if d <= -.3 else ARC[2]
        elif d <= -rr * .5: p[x, y] = WHITE if age == 0 else ARC[5]
        else: p[x, y] = (STEEL[2] if age == 0 else STEEL[1]) if magnet else ARC[3 - age]
    for i, (turn, more) in enumerate(((math.pi / 2, 7.2), (-math.pi / 2, 7.2), (math.pi, 5.4), (.2, 5.4))[:(2, 4, 3)[age]]):
        x, y = at(turn + age * .5 + .1 * (-1) ** i, more * (1, .78, .7)[age] + 1); spark(p, (side, side), int(x), int(y), age == 0, ARC[3] if age < 2 else ARC[2], WHITE if age < 2 else ARC[5])
    return im


def rail(angle, age):
    """A piece of the shot, sixteen pixels long in the direction it mainly runs, so that pieces join. Its core swells once in every piece and two threads of lightning wind around it."""
    c, s = math.cos(angle), math.sin(angle); level = abs(c) >= abs(s); slope = s / c if level else c / s; reach = max(abs(c), abs(s))
    core = (1.7, 1.0, .55)[age]; halo = (3.2, 2.1, 1.2)[age]; wind = (8.6, 6.2, 3.6)[age]
    def colour(x, y):
        along, aside = (math.floor(x), math.floor(y)) if level else (math.floor(y), math.floor(x))
        if not -8 <= along < 8: return None
        off = (aside - (along + .5) * slope + .5) * reach; turn = TAU * (along + .5) / 16; swell = .55 * math.cos(turn) * (2 - age) / 2; far = abs(off); rough = noise(along % 16, off > 0, age) - .5
        if far < core * .5 + swell * .4: return WHITE
        if far < core + swell: return ARC[5]
        if age == 2 and far < halo + rough * .8: return ARC[3]
        if age < 2 and far < core + .9 + swell: return ARC[4]
        if age < 2 and far < halo - .8 + swell + rough: return ARC[3]
        if age < 2 and far < halo + swell + rough * 1.6: return ARC[2]
        if age < 2 and far < halo + .9 + swell + rough * 1.6: return veil(ARC[1], 170)
        for side in (1,):          # a thread of lightning that winds around the beam
            bend = side * wind * math.sin(turn + age); steep = abs(wind * math.cos(turn + age)) * TAU / 16
            if abs(off - bend) < max(.7, steep * .55) and noise(along % 16, age, 7) > (.0, .12, .4)[age]: return (ARC[5] if abs(bend) > halo + 2.6 else ARC[4]) if age == 0 else ARC[3]
        return None
    return type_effects.grid(38, colour)


def flash(frame):
    """Where the shot leaves and where it ends: lightning bursts out of a white core, then only its ends and sparks are left."""
    f = arcs((52, 52), 6, 24, 10, 3.0, 1.7, 1); im = Image.new("RGBA", (52, 52)); p = im.load(); core = (4.2, 6.2, 3.4, 0)[frame]
    if frame == 0: strike(p, f, frame, 2, 13)
    elif frame == 1: strike(p, f, frame, 2)
    elif frame == 2: strike(p, f, frame, 1, least=7); strike(p, f, frame, 2, least=13)
    else: strike(p, f, frame, 1, least=14, shreds=.6)
    for y in range(52):
        for x in range(52):
            dx, dy = x + .5 - 26, y + .5 - 26; a = math.atan2(dy, dx); far = math.hypot(dx, dy) - core * (1 + .22 * math.sin(a * 4 + .8) + .12 * math.sin(a * 9 + frame))
            if core and far < 2.2: p[x, y] = WHITE if far < 0 else ARC[5] if far < 1.1 else ARC[3] if frame < 2 else ARC[2]
    rnd = random.Random(frame + 3); ends = list(cut(f, 1e9, (6, 15, 18, 18)[frame]))
    for i in range((0, 5, 8, 9)[frame]): x, y, d, rr, t = rnd.choice(ends); spark(p, (52, 52), x + rnd.randrange(-2, 3), y + rnd.randrange(-2, 3), i % 3 == 0, ARC[3])
    return tidy(im)


# Meteorite ----------------------------------------------------------------------------------------------------------------------
def meteor(frame):
    """Falls to the lower left. The air burns white in front of it, the fire streams around it and is blown to the upper right in tongues that tear."""
    w = h = 84; cx, cy, radius = 28, 56, 16.5; rnd = random.Random(4); field = [[0, 0] for _ in range(w * h)]; back = .7071
    for j in range(13):
        lane = (j - 6) / 6 * .97 + rnd.uniform(-.04, .04); long = (63 - 30 * abs(lane) ** 1.4) * rnd.uniform(.82, 1.06); sway = rnd.uniform(0, TAU); beat = rnd.uniform(0, 1)
        for q in range(54):
            phase = rnd.random(); age = (phase + frame / 3) % 1; aside = lane + rnd.gauss(0, .045)
            if (phase * 2.6 + beat) % 1 > .76 and age > .2: continue          # gaps that are blown along
            front = -math.sqrt(max(0, 1 - aside * aside)) * radius * 1.12; along = front + (long - front) * age ** .9
            off = aside * radius * (1.14 - .7 * age ** .8) + (2 + 3.6 * age) * math.sin(age * 6.5 + sway + frame * 0) * age
            splat(field, w, h, cx + back * (along + off), cy + back * (off - along), max(.8, (4.7 - 1.9 * abs(lane)) * (1 - .78 * age)), 1, 1.14 - .98 * age - .1 * abs(lane))
    im = toned(field, w, h, HOT, .5, 3.4)
    rock = stone((w, h), cx, cy, radius, 2, (-.75, .66), .35); q = rock.load(); p = im.load()
    for y in range(h):
        for x in range(w):
            if not q[x, y][3]: continue
            dx, dy = x + .5 - cx, y + .5 - cy; ahead = (-dx + dy) * back / radius          # 1 at the very front
            if q[x, y] == ROCK[0]: p[x, y] = HOT[6] if ahead > .72 else HOT[5] if ahead > .45 else HOT[4] if ahead > .1 else HOT[2] if ahead > -.4 else HOT[1]
            else: p[x, y] = q[x, y]
    for i in range(7):          # sparks that stay behind
        far = 44 + (i * 9 + frame * 7) % 21; off = (noise(i, 8) - .5) * 30; spark(p, (w, h), int(cx + back * (far + off)), int(cy + back * (off - far)), i % 3 == 0, HOT[3], HOT[5])
    return im


def crater():
    """Where it struck: earth thrown up in a broken wall around a pit. Its floor is burst into slabs, between them it glows, in the middle it is white."""
    w, h = 92, 58; cx, cy = 46, 27.5; im = Image.new("RGBA", (w, h)); p = im.load(); rnd = random.Random(6); low = .56
    slabs = [(rnd.uniform(-30, 30), rnd.uniform(-30, 30), rnd.random()) for _ in range(44)]
    for y in range(h):
        for x in range(w):
            dx, dy = x + .5 - cx, (y + .5 - cy) / low; a = math.atan2(dy, dx); far = math.hypot(dx, dy); crest = 34.5 * (1 + .05 * math.sin(a * 3 + 1) + .04 * math.sin(a * 7 + 2) + .03 * math.sin(a * 12))
            lump = noise(int(a * 6 + 40), 3); out = crest + 2.2 + 4.2 * lump * (1.25 if dy > 0 else .8)
            dz = (y + .5 - cy - 3.4) / low; deep = math.hypot(dx, dz); b = math.atan2(dz, dx); pit = 28 * (1 + .06 * math.sin(b * 4 + 2) + .05 * math.sin(b * 9) + .03 * math.sin(b * 15 + 1))
            if deep < pit:          # the floor
                near = sorted((math.hypot(dx - u, dz - v), k) for u, v, k in slabs)[:2]; heat = max(0, 1 - deep / pit) ** 1.15 + .14 * (noise(x // 2, y, 4) - .5)
                if near[1][0] - near[0][0] < 1.5 or heat > .7: p[x, y] = HOT[max(1, min(6, int(1.2 + heat * 6.6)))]
                elif deep > pit - 2.2 and dz < 0: p[x, y] = ROCK[0]
                else: p[x, y] = ROCK[1 + (near[0][1] > .5)] if heat < .45 else HOT[0] if near[0][1] > .4 else ROCK[1]
            elif far < crest: p[x, y] = ROCK[2] if far > crest - 2.2 else EARTH[1] if far > crest - 5 else EARTH[0]          # the inside of the far wall
            elif far < out and not (lump < .2 and far > crest + 1.2):
                p[x, y] = EARTH[5 if dy < 0 else 4] if far < crest + 1.5 else EARTH[3 if noise(x // 2, y // 2, 1) < .7 else 4] if far < out - 1.6 else EARTH[2]
    for i in range(9):          # stones on the wall
        a = TAU * (i + .6 * noise(i, 9)) / 9 + .3; r = 2.2 + 1.8 * noise(i, 5); im.alpha_composite(stone((w, h), cx + math.cos(a) * 37.5, cy + math.sin(a) * 37.5 * low, r, i, veins=.3))
    return outlined(im, EARTH[0])


@functools.lru_cache(None)
def shatter(size, long, seed, arms=10, start=15.0, wide=2.0):
    """Ground that a blow has broken: cracks run away from it, and rings of cracks join them."""
    rnd = random.Random(seed); lines = bolts(rnd, arms, start, long, wide, .55, .5, 2, (4, 9))
    for share in (.6, .9):
        a = rnd.uniform(0, TAU); end = a + TAU
        while a < end:
            span = rnd.uniform(.25, .6); n = max(2, int(span * share * long / 4)); points = [((a + span * k / n), share * long * (1 + rnd.uniform(-.09, .09))) for k in range(n + 1)]
            for (a0, r0), (a1, r1) in zip(points, points[1:]): lines.append((math.cos(a0) * r0, math.sin(a0) * r0, math.cos(a1) * r1, math.sin(a1) * r1, .5 + .45 * (share < .5), .5 + .45 * (share < .5), r0 + 4, r1 + 4))
            a += span + rnd.uniform(.4, 1.1)
    return laid(size, lines)


def impact_web(frame, size=(156, 112), long=66, seed=7):
    """0 to 3 the ground breaks outwards, 4 to 6 a glow runs through the cracks, 7 cools, 8 is dark."""
    f = shatter(size, long, seed, 9, 20.0 * long / 74, max(1.1, 1.7 * long / 74)); im = Image.new("RGBA", size); p = im.load()
    if frame < 4: glowing(p, f, frame, HOT, f.far * (.34, .58, .82, 1.06)[frame], line=1.0)
    elif frame < 7: glowing(p, f, frame, HOT, pulse=f.far * (.38, .7, 1.02)[frame - 4], band=f.far * .26, cold=.06, line=1.0)
    else:
        for x, y, d, rr, t in cut(f):
            if d > (-.25 if frame == 8 else 0): continue
            p[x, y] = SHUT if frame == 8 else HOT[2] if d < -rr * .5 and t < f.far * .5 else HOT[1] if d < -rr * .3 or t < f.far * .6 else HOT[0]
    return tidy(im)


def chunk(kind):
    """A stone that flies away, lit from the upper left, still hot in its cracks."""
    return stone((18, 18), 9, 9, (6.6, 5.4, 4.2, 3.2)[kind], kind + 11, veins=.45)




# Supernova ----------------------------------------------------------------------------------------------------------------------
def star(step):
    """A sun that falls into itself: large and red first, tiny and white at the end. Its flames are pulled around it, what it draws in winds towards it."""
    side = 48; r = (15, 14, 12, 9.5, 7, 4.5)[step]; hot = min(2, step // 2); twist = .7 + .3 * step; im = Image.new("RGBA", (side, side)); p = im.load()
    def edge(a, far):
        b = a - twist * (far - r) / r - step * .9; tongue = max(0, .5 * math.sin(b * 5 + 1.3) + .32 * math.sin(b * 8 + step) + .26 * math.sin(b * 13 + 2.2 * step))
        return r * (1 + (.46 - .03 * step) * tongue)
    for y in range(side):
        for x in range(side):
            dx, dy = x + .5 - 24, y + .5 - 24; far = math.hypot(dx, dy); a = math.atan2(dy, dx); inside = (edge(a, far) - far) / r
            if inside < 0:
                if inside > -1.05 / r: p[x, y] = NOVA[0]
                continue
            if far > r - .5: tone = 1 + hot + (inside > .09) + (inside > .2)          # a flame
            else:
                v = 1 - far / r + .1 * (noise(x // 2, y // 2, step) - .5); tone = 2 + hot + (v > .14) + (v > .4) + (v > .68) + (v > .88)
                if noise((x + y) // 3, (x - y + 60) // 3, step + 5) < .16 and .1 < v < .62: tone -= 1          # darker places on it
            p[x, y] = NOVA[max(1, min(6, tone))]
    for j in range(6 if 0 < step < 5 else 0):          # what it draws in
        for q in range(15):
            u = q / 14; a = TAU * j / 6 + step * 1.3 + u * 1.25; far = r * 1.5 + 1.5 + (1 - u) ** 1.3 * (5.5 + 3 * noise(j, step)); x, y = int(24 + math.cos(a) * far), int(24 + math.sin(a) * far)
            if 0 <= x < side and 0 <= y < side and not p[x, y][3] and not 4 < q < 7: p[x, y] = NOVA[5] if u > .75 else NOVA[4] if u > .4 else NOVA[3]
    return tidy(im)


def glare(frame):
    """The moment it bursts: long thin rays of unequal length, white at the core and red at their tips."""
    side = 120; m = side / 2; size = (26, 56, 51, 36)[frame]; thin = (4.2, 3.6, 2.2, 1.2)[frame]; core = (9, 12, 6.5, 0)[frame]; rnd = random.Random(9); rays = []
    for i in range(34):
        a = TAU * (i + rnd.uniform(-.38, .38)) / 34; long = size * (rnd.uniform(.3, .62) if i % 3 else rnd.uniform(.7, 1)); rays.append((math.cos(a), math.sin(a), long, max(.8, thin * (rnd.uniform(.35, .6) if i % 3 else rnd.uniform(.7, 1))), long * ((0, 0, .22, .5)[frame] + .2 * rnd.random() * (frame > 1))))
    im = Image.new("RGBA", (side, side)); p = im.load()
    for y in range(side):
        for x in range(side):
            dx, dy = x + .5 - m, y + .5 - m; far = math.hypot(dx, dy); best = 0
            if far > size + 1: continue
            for c, s, long, wide, begin in rays:
                along = dx * c + dy * s
                if along <= begin or along >= long: continue
                across = abs(dy * c - dx * s); half = wide * (1 - along / long) ** .7 * min(1, (along - begin) / 5 + .3) + .35
                if across >= half: continue
                u = along / long; tone = 6 if u < .3 and across < half * .45 else 5 if u < .42 else 4 if u < .62 else 3 if u < .82 else 2
                if across > half - .9 and half > 1.7: tone -= 1
                best = max(best, tone)
            if core:
                ball = far - core * (1 + .16 * math.sin(math.atan2(dy, dx) * 6 + frame) + .1 * math.sin(math.atan2(dy, dx) * 11))
                if ball < 3.4: best = max(best, 6 if ball < 0 else 5 if ball < 1.6 else 4)
            if best: p[x, y] = NOVA[best]
    return tidy(im)




@functools.lru_cache(None)
def plasma(size, radius, count, goals, seed, swirl=1.1):
    """Threads that branch like a river delta and are wound around the middle, which stays empty."""
    rng = random.Random(seed); wood = Wood(); wood.add(0, 0, -1, 0)
    for i in range(count): a = TAU * (i + .25 + .5 * rng.random()) / count; wood.add(math.cos(a) * radius * .08, math.sin(a) * radius * .08, 0, group=i)
    points = []; tries = 0
    while len(points) < goals and tries < 20000:
        tries += 1; a = TAU * rng.random(); far = radius * math.sqrt(rng.uniform(.04, 1)) * (.88 + .12 * math.sin(a * 4 + seed)); x, y = math.cos(a) * far, math.sin(a) * far
        if all(math.hypot(x - u, y - v) > radius * .078 for u, v in points): points.append((x, y))
    colonise(wood, points, max(2.0, radius * .034), radius * .4, max(2.4, radius * .05), .8, radius * .075)
    relaxed(wood, 1); n = wood.tips(); most = max(n[1:]); r = [.42 + 1.75 * ((v - 1) / max(1, most - 1)) ** .62 * min(1, radius / 60) for v in n]
    for i in range(len(wood.x)):
        far = math.hypot(wood.x[i], wood.y[i]); a = math.atan2(wood.y[i], wood.x[i]) + swirl * (far / radius) ** .8; wood.x[i], wood.y[i] = math.cos(a) * far, math.sin(a) * far
    return laid(size, limbs(wood, r, radius * .17)), wood


def nova_web(frame, size=(190, 136), radius=99, count=9, goals=270, seed=4):
    """0 to 3 threads of plasma burn outwards over the ground, 4 to 6 a wave of heat runs through them, 7 and 8 they burn out into embers."""
    f, wood = plasma(size, radius, count, goals, seed); im = Image.new("RGBA", size); p = im.load(); w, h = size
    if frame < 4: glowing(p, f, frame, NOVA, f.far * (.3, .54, .79, 1.05)[frame], line=1.05, soft=.7, flicker=.2)
    elif frame < 7: glowing(p, f, frame, NOVA, pulse=f.far * (.36, .68, 1.0)[frame - 4], band=f.far * .24, line=1.05, soft=.7, flicker=.2)
    else:
        for x, y, d, rr, t in cut(f):
            keep = noise(x // 2, y // 2, 31)
            if d <= (0 if frame == 7 else -.25) and keep < (.52, .2)[frame - 7] + .2 * (rr > 1.2): p[x, y] = NOVA[(3 if keep < .2 else 2) if frame == 7 else (2 if keep < .08 else 1)]
    if frame < 7:          # small flames stand on the thick threads
        for x in range(w):
            for y in range(4, h):
                tone = NOVA.index(p[x, y]) if p[x, y] in NOVA else 0
                if tone >= 3 and p[x, y - 1] == NOVA[0] and noise(x // 2, y // 3, frame, 7) < .42:
                    for k in range(1 + int(noise(x, frame, 8) * 2.6 + (noise(x // 2, y // 3, frame, 9) < .3))): p[x, y - 1 - k] = NOVA[max(2, min(5, tone) - k)]
    for i in range(1, len(wood.x)):          # embers rise
        if wood.t[i] < radius * .2 or noise(i, frame, 12) > (.02, .03, .04, .05, .05, .05, .05, .09, .07)[frame]: continue
        if frame < 4 and wood.t[i] > f.far * (.3, .54, .79, 1.05)[frame]: continue
        spark(p, size, int(w / 2 + wood.x[i]), int(h / 2 + wood.y[i] * FLAT) - 2 - int((4 + 3 * max(0, frame - 6)) * noise(i, 7)), noise(i, 9) < .35, NOVA[3], NOVA[5])
    return tidy(im)


# Northern lights ------------------------------------------------------------------------------------------------------------------
LIGHTS = 96          # twelve strips of eight pixels: after that the curtain repeats
GLOW = ((226, 255, 214), (88, 248, 128), (40, 228, 188), (56, 150, 255), (150, 88, 255), (255, 96, 208))


def curtain(x, y, high=72):
    """The colour of the curtain at one place. Rays stand side by side, each as high as it is strong. Its hem is a bright line with drops of light under it."""
    x = int(x) % LIGHTS; turn = TAU * x / LIGHTS
    strong = .5 + .24 * math.sin(turn * 2 + 1) + .15 * math.sin(turn * 5 + 2.3) + .2 * (noise(x // 2, 1) - .5) + .12 * (noise(x, 2) - .5)
    strong = min(1, max(0, strong)); hem = high - 6 - 2.5 * math.sin(turn) - 1.5 * math.sin(turn * 3 + 1); long = (high - 14) * (.44 + .56 * strong)
    bright = noise(x, 5) > .62 or strong > .8
    if y > hem: return (*GLOW[1], 150) if bright and noise(x // 2, 7) < .4 and y - hem < 1 + 3 * noise(x // 2, 8) and (x // 2 + int(y)) % 2 else None          # a ragged foot
    u = (hem - y) / long + .1 * (noise(x, 3) - .5)
    if u > 1: return None
    if hem - y < 2: return (*((255, 255, 240) if bright else GLOW[0]), 200)
    if hem - y < 3 and bright: return (*GLOW[0], 200)
    k, alpha = next(((k, a) for limit, k, a in ((.2, 1, 150), (.42, 2, 150), (.62, 3, 100), (.82, 4, 100), (2, 5, 60)) if u < limit))
    if u > .9 and (x + int(y)) % 2: return None
    r, g, b = GLOW[k]
    if bright: r, g, b = (round(v + (255 - v) * .22) for v in (r, g, b))
    return (r, g, b, alpha if not bright or k == 5 else min(200, alpha + 50))


def aurora(frame):
    im = Image.new("RGBA", (8, 72)); p = im.load()
    for y in range(72):
        for x in range(8): p[x, y] = curtain(frame * 8 + x + .5, y + .5) or NONE
    return im


def frond(wood, rnd, at, heading, length, depth, bend, step=2.2):
    """A fern of frost: a curved stem with barbs on both sides, short at its foot, longest in its middle, and each barb is a small fern again."""
    gone = 0; k = 0; side = rnd.choice((-1, 1))
    while gone < length:
        heading += bend * step / length + rnd.uniform(-.06, .06); at = wood.add(wood.x[at] + math.cos(heading) * step, wood.y[at] + math.sin(heading) * step, at); gone += step; k += 1
        if depth < 2 and k % 2 == 0 and gone < length * .94:
            for way in (1, -1) if depth == 0 else (side,):
                barb = min((length - gone) * .72, gone * (.85 if depth == 0 else .6) + 3) * rnd.uniform(.7, 1.1) * (.62 if depth else 1)
                if barb > 3: frond(wood, rnd, at, heading + way * rnd.uniform(.8, 1.05), barb, depth + 1, -way * rnd.uniform(.3, .7), step)
            side = -side


@functools.lru_cache(None)
def ferns(size, radius, count, seed, flat=FLAT):
    rnd = random.Random(seed); wood = Wood(); wood.add(0, 0, -1, 0)
    for i in range(count):
        a = TAU * (i + rnd.uniform(-.2, .2)) / count + .4; at = wood.add(math.cos(a) * radius * .09, math.sin(a) * radius * .09, 0); frond(wood, rnd, at, a, radius * rnd.uniform(.72, 1) * (.9 + .1 * math.cos(a * 2)), 0, rnd.choice((-1, 1)) * rnd.uniform(.5, 1.1), max(1.7, radius * .03))
    n = wood.tips(); most = max(n[1:]); r = [.42 + 1.25 * ((v - 1) / max(1, most - 1)) ** .55 * min(1, radius / 50) for v in n]
    return laid(size, limbs(wood, r, radius * .05), flat), wood


def frosted(p, f, frame, grown=1e9, pulse=None, band=1):
    for x, y, d, rr, t in cut(f, grown):
        lit = t > grown - 8 or (pulse is not None and pulse - band < t <= pulse)
        if d > 0:
            if rr >= .95: p[x, y] = veil(ICE[1], 170)
            elif rr >= .6 and f.d[y * f.w + x - f.w if y else 0] <= 0: p[x, y] = veil(ICE[2], 110)
        elif lit: p[x, y] = WHITE
        else: p[x, y] = WHITE if d <= -.75 else ICE[5] if rr >= .95 else ICE[4] if rr >= .6 else ICE[3] if noise(x // 2, y // 2, 4) < .75 else ICE[4]


def frost_web(frame, size=(150, 108), radius=82, count=7, seed=3):
    """0 to 4 ferns of frost grow over the ground, 5 to 7 they glitter, 8 and 9 they melt."""
    f, wood = ferns(size, radius, count, seed); im = Image.new("RGBA", size); p = im.load(); w, h = size; front = f.far * (.2, .4, .6, .8, 1.02)[frame] if frame < 5 else 1e9
    if frame < 5: frosted(p, f, frame, front)
    elif frame < 8: frosted(p, f, frame, pulse=f.far * (.38, .7, 1.02)[frame - 5], band=f.far * .2)
    else:
        for x, y, d, rr, t in cut(f):
            keep = noise(x // 2, y // 2, 31)
            if d <= 0 and keep < (.6, .22)[frame - 8] + .2 * (rr > 1): p[x, y] = veil(ICE[4] if rr > .9 and frame == 8 else ICE[3], 170 if frame == 8 else 150)
    for i in range(1, len(wood.x)):          # it glitters
        if wood.t[i] > front or noise(i, frame, 12) > (.012, .016, .02, .025, .03, .11, .11, .11, .06, .035)[frame]: continue
        spark(p, size, int(w / 2 + wood.x[i]), int(h / 2 + wood.y[i] * FLAT) - (int(3 * noise(i, 7)) if frame >= 5 else 0), noise(i, 9, frame) < .45, ICE[3])
    return tidy(im)


def crystal(side, long, turn, barbs, arms=6):
    """A star of ice: arms with a pair of barbs each. For every pixel how far outside it lies and how far from the middle."""
    f = Field(side, side); m = side / 2
    for i in range(arms):
        a = turn + TAU * i / arms; f.line((m, m), (m + math.cos(a) * long, m + math.sin(a) * long), .5, .45, 0, long, fine=.3)
        for share, size in barbs:
            x, y = m + math.cos(a) * long * share, m + math.sin(a) * long * share
            for way in (1, -1): f.line((x, y), (x + math.cos(a + way * TAU / 6) * size, y + math.sin(a + way * TAU / 6) * size), .45, .4, long * share, long * share + size + 2, fine=.3)
    return f


def frost(frame):
    """A crystal that flashes up: it shoots out, stands for a moment, and only a glitter at its points is left."""
    side = 19; long = (3.4, 6.6, 8.6, 8.6, 8.6)[frame]; f = crystal(side, long, -math.pi / 2, ((.5, 2.6), (.78, 1.6)) if frame in (2, 3) else ((.55, 1.8),) if frame == 1 else ()); im = Image.new("RGBA", (side, side)); p = im.load()
    for x, y, d, rr, t in cut(f):
        if frame == 4: continue
        if d > 0: p[x, y] = veil(ICE[1], 170) if frame < 3 else NONE
        elif frame == 3: p[x, y] = ICE[4] if t > 2.5 else NONE
        else: p[x, y] = WHITE if t < long * (.5 if frame else 1) else ICE[5] if t < long * .8 else ICE[3]
    for i in range(6 if frame >= 3 else 0):
        a = -math.pi / 2 + TAU * i / 6; x, y = int(9.5 + math.cos(a) * 7.6), int(9.5 + math.sin(a) * 7.6)
        if frame == 3 or i % 2 == 0: spark(p, (side, side), x, y, i % 2 == 0, ICE[3])
    return im


def ice_star(frame):
    """A snow star with six arms, a quarter of the way to the next arm further in every picture."""
    f = crystal(13, 5.3, TAU * frame / 24 - math.pi / 2, ()); im = Image.new("RGBA", (13, 13)); p = im.load()
    for x, y, d, rr, t in cut(f): p[x, y] = ICE[2] if d > 0 else WHITE if t < 3 else ICE[5]
    return im


def pictures():
    """name: (cells, directions, pictures per second, loops, varied)"""
    around = [TAU * i / 16 for i in range(16)]; half = [math.pi * i / 32 for i in range(32)]
    return {
        "arc_web": ([arc_web(i) for i in range(8)], 1, 15), "coil": ([coil(a, age) for a in around for age in range(3)], 16, 9), "rail": ([rail(a, age) for a in half for age in range(3)], 1, 1, False, True), "flash": ([flash(i) for i in range(4)], 1, 16),
        "impact_web": ([impact_web(i) for i in range(9)], 1, 12), "meteor": ([meteor(i) for i in range(3)], 1, 14, True), "crater": ([crater()], 1, 1), "chunk": ([chunk(i) for i in range(4)], 1, 1, False, True),
        
        "nova_web": ([nova_web(i) for i in range(9)], 1, 12), "star": ([star(i) for i in range(6)], 1, 1, False, True), "glare": ([glare(i) for i in range(4)], 1, 14),
        "frost_web": ([frost_web(i) for i in range(10)], 1, 11), "aurora": ([aurora(i) for i in range(12)], 1, 8, True), "frost": ([frost(i) for i in range(5)], 1, 12), "ice_star": ([ice_star(i) for i in range(4)], 1, 8, True),
    }


def icons():
    """For cards and lists, at most 50 pixels wide and high."""
    shot = Image.new("RGBA", (50, 40)); a = -math.pi / 8; c, s = math.cos(a), math.sin(a)
    def ring(age, far, near):
        """One half of a ring, so that the shot can run through it."""
        im = coil(a, age); p = im.load()
        for y in range(42):
            for x in range(42):
                if ((x - 20.5) * c + (y - 20.5) * s < 0) != near: p[x, y] = NONE
        shot.alpha_composite(im, (round(25 + c * far) - 21, round(20 + s * far) - 21))
    ring(0, -9, False); ring(1, 9, False)
    for n in (-1, 0, 1): shot.alpha_composite(rail(a + math.pi, 1), (round(25 + 16 * n) - 19, round(20 + 16 * n * s / c) - 19))
    ring(0, -9, True); ring(1, 9, True)
    rock = Image.new("RGBA", (48, 44)); rock.alpha_composite(impact_web(5, (48, 30), 17, 2), (0, 14)); rock.alpha_composite(type_effects.halved(meteor(0)), (4, 0))
    sun = Image.new("RGBA", (48, 50)); sun.alpha_composite(nova_web(5, (48, 34), 23, 6, 30, 2), (0, 16)); sun.alpha_composite(star(2), (0, -3))
    sky = Image.new("RGBA", (46, 46)); p = sky.load()
    for y in range(34):
        for x in range(46): p[x, y] = curtain(x + 20.5, y + 30.5 + round(2 * math.sin(x / 7)), 72) or NONE
    ice = frost_web(6, (46, 26), 21, 6, 5); sky.alpha_composite(ice, (0, 20)); sky.alpha_composite(ice_star(0), (5, 6)); sky.alpha_composite(ice_star(2), (28, 2))
    solid = [*range(256)] * 3 + [255 if a else 0 for a in range(256)]
    return {"ELECTRIC+STEEL": shot.crop((3, 0, 47, 40)), "FLYING+ROCK": rock.point(solid), "FIRE+FIRE": sun.point(solid), "ELECTRIC+ICE": sky}
