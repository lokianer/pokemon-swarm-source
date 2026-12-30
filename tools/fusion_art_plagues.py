"""Four plagues, drawn in the style of the world tree and the volcano: the Black Lightning (dark and electric), the Black Plague
(dark and poison), the Acid Bolt (electric and poison) and the Poison Blade (poison and steel).

Each has a colour of its own: black with a white-violet rim, black fur in green fumes, glassy violet with yellow-green acid, dark
steel with a groove that runs from green to violet. All of them are drawn by this file, nothing comes from the games."""
import functools, math, pathlib, random, sys
from PIL import Image

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

from fusion_art import lerp, noise, outlined, ramp
from fusion_art_tree import Field, Wood, colonise, relaxed, put, spark, tidy
from fusion_art_spirits import soft, veil
from fusion_art_wilds import clamp, lobed, shore, stage
from fusion_art_currents import lit_tone
from fusion_art_thickets import blade, blank, glazed, run

TAU = math.tau
NONE = (0, 0, 0, 0)
WHITE = (255, 255, 255, 255)
FLAT = .72           # the ground is seen from above at an angle: this much as high as wide


def depths(mask, w, h, most=6):
    """How deep every pixel lies in a shape: 1 on its edge and more further in, -1 just outside and less further out."""
    n = w * h; out = [0] * n; ring = []
    def around(i):
        x = i % w
        if x: yield i - 1
        if x < w - 1: yield i + 1
        if i >= w: yield i - w
        if i < n - w: yield i + w
    for i in range(n):
        if any(mask[j] != mask[i] for j in around(i)): out[i] = 1 if mask[i] else -1; ring.append(i)
    for step in range(2, most + 1):
        fresh = []
        for i in ring:
            for j in around(i):
                if not out[j]: out[j] = step if mask[j] else -step; fresh.append(j)
        ring = fresh
    return [v or (most + 1 if mask[i] else -most - 1) for i, v in enumerate(out)]


def jagged(rng, a, b, step=7.0, sway=3.0):
    """A line with corners from a to b, as lightning runs."""
    (ax, ay), (bx, by) = a, b; long = math.hypot(bx - ax, by - ay) or 1; n = max(1, round(long / step)); nx, ny = -(by - ay) / long, (bx - ax) / long; out = [a]
    for i in range(1, n): u = (i + rng.uniform(-.3, .3)) / n; o = rng.uniform(-sway, sway); out.append((ax + (bx - ax) * u + nx * o, ay + (by - ay) * u + ny * o))
    return out + [b]


def arc(p, size, points, core, edge):
    """A thin bolt: one pixel of light with a coloured line around it."""
    cells = []
    for (ax, ay), (bx, by) in zip(points, points[1:]):
        n = max(1, round(max(abs(bx - ax), abs(by - ay))))
        cells += [(round(ax + (bx - ax) * i / n), round(ay + (by - ay) * i / n)) for i in range(n + 1)]
    for x, y in cells:
        for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1)): put(p, size, x + i, y + j, edge)
    for x, y in cells: put(p, size, x, y, core, True)


def solid(im): return im.point([*range(256)] * 3 + [255 if a else 0 for a in range(256)])
def frac(v): return v - math.floor(v)


# Black lightning ------------------------------------------------------------------------------------------------------------------
SPACE = ramp("06040e 0e0824 1c1044 30207a 5438b8")          # what lies behind the sky
RIM = ramp("1c0c50 5c2cd0 a070ff d8c4ff")          # the line around it, glow, burning edge, nearly white
INK = (10, 6, 22, 255)
EDGE = (104, 48, 224, 255)
RIFT = ((6, 60), (24, 49), (38, 56), (58, 39), (74, 47), (96, 30), (112, 36), (138, 21))          # the tear runs across the sky in corners


def rift_middle(x):
    for (ax, ay), (bx, by) in zip(RIFT, RIFT[1:]):
        if x <= bx: return lerp(ay, by, (x - ax) / (bx - ax))
    return RIFT[-1][1]


def storm_rift(frame):
    """The sky tears open along a crooked seam. Behind it lies black-violet space, the edges burn white."""
    w, h = 144, 88; im, p = blank(w, h); size = (w, h); live = 4 <= frame < 10; ph = TAU * (frame - 4) / 6 if live else 0
    wide = (.1, .4, .76, 1.1, 1, 1.05, 1, .95, 1, 1.04, .5, .14)[frame]; long = (.36, .64, .9, 1, 1, 1, 1, 1, 1, 1, .84, .56)[frame]
    mask = [False] * (w * h); top, low = {}, {}
    for x in range(4, 141):
        u = (x - 6) / 132
        if abs(u - .5) > long / 2: continue
        e = 1 - abs(u - .5) / (long / 2); prof = min(1, e * 3) ** .8 * (.62 + .38 * math.sin(u * 10.5 + .8)) * wide; k = x / 8.5; i = int(k); t = k - i
        up = 15 * prof * (.62 + .6 * lerp(noise(i, 1), noise(i + 1, 1), t)) + .8 * noise(x // 2, 5) + (.7 * math.sin(ph + i * 1.9) if live else 0)
        down = 13 * prof * (.62 + .6 * lerp(noise(i, 2), noise(i + 1, 2), t)) + .8 * noise(x // 2, 6) + (.7 * math.sin(2 * ph + i * 2.3) if live else 0)
        cy = rift_middle(x); top[x] = max(1, round(cy - up)); low[x] = min(h - 2, round(cy + down))
        for y in range(top[x], low[x] + 1): mask[y * w + x] = True
    dep = depths(mask, w, h, 6)
    for i, e in enumerate(dep):
        x, y = i % w, i // w
        if e >= 1:
            if e <= 3: c = (WHITE, RIM[3], RIM[2])[e - 1]
            elif e == 4 and noise(x, y, 3) < .55: c = SPACE[4]
            else:
                n = soft(x / 16 + 1, y / 10, 3) * .6 + soft(x / 6, y / 4, 4) * .4; c = SPACE[0 if n < .42 else 1 if n < .55 else 2 if n < .67 else 3]
                if e >= 5 and noise(x, y, 11) < .024 and (x + y + frame) % 3: c = WHITE if noise(x, y, 12) < .5 else RIM[3]
            p[x, y] = c
        elif e == -1: p[x, y] = RIM[0]
        elif e >= -3 and soft(x / 6, y / 4.5, 7 + frame % 3) > .5 and p[x, y][3] < 255: p[x, y] = veil(RIM[1], 170 if e == -2 else 110)
    rng = random.Random(frame * 7 + 1)
    for j in range(2 if live or frame in (3, 10) else 0):          # small discharges leap from the edges
        x = rng.choice([x for x in top if 14 < x < 130]); side = -1 if (j + frame) % 2 else 1; y = top[x] - 1 if side < 0 else low[x] + 1
        end = (clamp(x + rng.uniform(-9, 9), 3, w - 4), clamp(y + side * rng.uniform(7, 14), 3, h - 4)); arc(p, size, jagged(rng, (x, y), end, 4, 2), WHITE, EDGE); spark(p, size, round(end[0]), round(end[1]), True, RIM[2])
    return tidy(im)


@functools.lru_cache(None)
def bolt_lines(seed, w, foot):
    """The bolt and its forks: (corners, how thick)."""
    rng = random.Random(seed); main = jagged(rng, (w * .62, -3), (w / 2, foot), foot / 8, w * .2); lines = [(main, 1.0)]
    for i in (2, 3, 5):
        x, y = main[i]; side = 1 if x < w / 2 else -1; end = (clamp(x + side * rng.uniform(.24, .36) * w, 4, w - 5), min(foot - 9, y + rng.uniform(.17, .27) * foot))
        lines.append((jagged(rng, (x, y), end, foot / 13, w * .07), .6))
    return lines


def bolt(size, lines, wide, reach=1e9):
    """Black inside, a white rim, a violet line."""
    w, h = size; f = Field(w, h); im, p = blank(w, h)
    for pts, share in lines:
        n = len(pts) - 1
        for k, (a, b) in enumerate(zip(pts, pts[1:])):
            if a[1] > reach: break
            thin = (lambda q: 1 - .3 * q / n) if share == 1 else (lambda q: 1 - .75 * q / n)
            f.line(a, b, max(.5, wide * share * thin(k)), max(.5, wide * share * thin(k + 1)), a[1], b[1], fine=.4)
    for i, d in enumerate(f.d):
        if d > 1: continue
        rr = f.r[i]; p[i % w, i // w] = EDGE if d > 0 else INK if rr >= 1.6 and d <= -1.25 else WHITE if d <= -.35 or rr < 1.3 else RIM[3]
    for i, d in enumerate(f.d):          # a thin glow beside the thick parts
        x, y = i % w, i // w
        if d <= 1 and f.r[i] >= 2.4:
            for dx in (-2, 2):
                if 0 <= x + dx < w and not p[x + dx, y][3] and noise(x + dx, y // 2, 8) < .6: p[x + dx, y] = veil(RIM[1], 150)
    return im, p


def black_bolt(frame):
    """A bolt that is black inside strikes, bursts at its foot and falls apart into dark flakes."""
    w, h = 48, 120; size = (w, h); foot = h - 8; lines = bolt_lines(3, w, foot)
    im, p = bolt(size, lines, (2.7, 3.4, 4.6, 4.0, 3.3, 2.9, 2.7, 2.5, 2.3)[frame], foot * .55 if frame == 0 else 1e9)
    if frame == 0: x, y = next(a for a in lines[0][0] if a[1] > foot * .55); spark(p, size, round(x), round(y), True, RIM[2])
    cx = w / 2
    if 2 <= frame <= 4:          # it bursts where it strikes: a crown of arcs
        rng = random.Random(8); grow = (1, 1.4, 1.7)[frame - 2]; g = Field(w, h)
        for j in range(11):
            a = math.pi * (1 + (j + rng.uniform(.2, .8)) / 11) if j < 9 else (.25, math.pi - .25)[j - 9]; far = rng.uniform(11, 21) * grow * (1 if j < 9 else .7); near = (0, .42, .7)[frame - 2] * far
            pts = jagged(rng, (cx + math.cos(a) * near * 1.05, foot + math.sin(a) * near * .7), (cx + math.cos(a) * far * 1.05, foot + math.sin(a) * far * .7), 5, 2.2); n = len(pts) - 1
            if frame == 4 and j % 2: continue
            for k, (u, v) in enumerate(zip(pts, pts[1:])): g.line(u, v, 1.5 - 1.0 * k / n, 1.5 - 1.0 * (k + 1) / n, 0, 0, fine=.4)
            if frame > 2: spark(p, size, round(pts[-1][0]), min(h - 3, round(pts[-1][1])), j % 3 == 0, RIM[2])
        for i, d in enumerate(g.d):
            if d <= 1: p[i % w, i // w] = EDGE if d > 0 else WHITE if frame < 4 else RIM[3]
        for y in range(foot - 6, h):
            for x in range(int(cx) - 16, int(cx) + 17):
                e = math.hypot((x + .5 - cx) / 12, (y + .5 - foot) / 4.2) / (1, 1.15, 1.3)[frame - 2] + (noise(x // 2, y, 4) - .5) * .16
                if frame == 2 and e < 1.2: p[x, y] = WHITE if e < .9 else RIM[2] if e < 1.06 else EDGE
        for x in range(int(cx) - 21, int(cx) + 22) if frame == 3 else ():          # then a torn splash of light with uneven spikes along the ground
            e = min(1, abs(x + .5 - cx) / 21); tall = round((1 + 9 * noise(x // 2, 11) ** 2.2) * (1 - e) ** .6); low = round(1 + 2.4 * noise(x // 3, 13) * (1 - e))
            if noise(x // 3, 12) < .3 or not (0 < x < w - 1): continue
            for y in range(foot + 1 - tall, min(h - 1, foot + 1 + low) + 1): p[x, y] = WHITE
        for y in range(foot - 12, h) if frame == 3 else ():
            for x in range(1, w - 1):
                if not p[x, y][3] and any(p[x + i, y + j] == WHITE for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1)) if 0 <= y + j < h): p[x, y] = EDGE
    if frame >= 5:          # dark flakes that sink
        gone = (.2, .44, .66, .84)[frame - 5]; fall = (0, 3, 7, 12)[frame - 5]; out, q = blank(w, h)
        for y in range(h):
            for x in range(w):
                sy = y - fall - round(3 * noise(x // 4, 6) * (frame - 5))
                if sy < 0 or not p[x, sy][3] or p[x, sy][3] < 255 or (soft(x / 3.2, sy / 6.5, 3) - .22) / .56 < gone: continue
                c = p[x, sy]; q[x, y] = c if frame == 5 else INK if c in (INK, WHITE, RIM[3]) else EDGE if frame == 6 else RIM[0]
        return tidy(out, 3)
    return tidy(im)


GLASS = ((112, 52, 216, 255), (54, 44, 100, 255), (150, 130, 232, 255), (176, 112, 255, 255))          # rim, gloss, bright gloss, lit
CHAR = (22, 16, 22)
ASH = (136, 124, 140, 255)


@functools.lru_cache(None)
def glass_field(size, seed):
    """Veins of glass that leave a crooked seam to both sides, and the burnt earth around them."""
    w, h = size; mx, my = w / 2, h / 2; rng = random.Random(seed); wood = Wood(); wood.add(0, 0, -1, 0)
    for side in (-1, 1):          # the seam the bolt has drawn
        last, x, y, a = 0, 0.0, 0.0, (.5 if side > 0 else math.pi + .7)
        for i in range(9): x += math.cos(a) * 8; y += math.sin(a) * 8; a += rng.uniform(-.75, .75) - .1 * side + (.5 if i == 3 else 0); last = wood.add(x, y, last)
    goals, tries = [], 0
    while len(goals) < 120 and tries < 6000:
        tries += 1; a = TAU * rng.random(); far = 97 * math.sqrt(rng.uniform(.02, 1)) * lobed(a, seed, .45); x, y = math.cos(a) * far, math.sin(a) * far
        if all(math.hypot(x - u, y - v) > 11 for u, v in goals) and noise(round(x / 26), round(y / 26), seed) < .78: goals.append((x, y))
    colonise(wood, goals, 3.4, 46, 5, .8, 6); relaxed(wood, 1); n = wood.tips(); most = max(n[1:]); r = [.5 + 3.1 * ((v - 1) / max(1, most - 1)) ** .5 for v in n]
    f = Field(w, h)
    for i in range(1, len(wood.x)):
        u = wood.up[i]; f.line((mx + wood.x[u], my + wood.y[u] * FLAT), (mx + wood.x[i], my + wood.y[i] * FLAT), r[u], r[i], wood.t[u], wood.t[i])
    land = []
    for y in range(h):
        for x in range(w): land.append((math.hypot((x + .5 - mx) / 100, (y + .5 - my) / 71) + (soft(x / 19, y / 13, seed) - .5) * .5, soft(x / 14, y / 9, seed + 1) * .65 + soft(x / 5, y / 3.4, seed + 2) * .35))
    knots = [(round(mx + wood.x[i]), round(my + wood.y[i] * FLAT), wood.t[i]) for i in range(1, len(wood.x))]
    return f, max(wood.t), land, knots


def rift_ground(frame, size=(208, 150), seed=6):
    """Burnt earth. Veins of black glass branch through it, violet light flickers in them."""
    grown, beat, fade = stage(frame, 4, 4); w, h = size; im, p = blank(w, h); f, far, land, knots = glass_field(size, seed)
    reach = far * grown * 1.02 if grown < 1 else 1e9; pulse = far * (beat + .6) / 4 if beat is not None else -99; band = far * .17
    for i, d in enumerate(f.d):
        x, y = i % w, i // w; torn, fine = land[i]; t = f.t[i]
        if d <= 1 and t <= reach:
            rr = f.r[i]; lit = fade == 0 and (pulse - band < t <= pulse or (beat is not None and noise(int(t / 12), beat, round(rr * 3)) < .16)); front = grown < 1 and t > reach - 9
            if d > 0:
                if rr >= .9 and fade < 2: p[x, y] = GLASS[3] if lit or front else GLASS[0]
                elif fade < 2: p[x, y] = veil(CHAR, 170)
                continue
            if fade == 2 and noise(x // 2, y // 2, 9) < .45: continue
            tone = lit_tone(f, i); p[x, y] = WHITE if (lit or front) and (tone >= 2 or rr < 1.3) else GLASS[3] if lit else GLASS[2] if tone == 4 else GLASS[1] if tone == 3 and rr >= 1.5 else INK
        elif torn < grown * .93 and fade < 2:
            near = d < 4.5 and t <= reach
            if near or fine < .47: p[x, y] = ASH if fine > .43 and fine < .445 else veil(CHAR, 170 if fade == 0 and (near or fine < .4) else 110)
            elif fine < .6 and torn < grown * .8: p[x, y] = veil(CHAR, 110)
    for j, (x, y, t) in enumerate(knots):          # sparks where the light runs
        if abs(t - pulse + band * .3) < 4 and noise(j, frame, 5) < .3: spark(p, size, x, y - 2 - int(3 * noise(j, 7)), noise(j, 9) < .45, GLASS[3])
        if fade and noise(j, frame, 12) < .06: spark(p, size, x, y - 3 * fade - int(4 * noise(j, 3)), False, GLASS[3])
    return tidy(im)


# Black plague ---------------------------------------------------------------------------------------------------------------------
FUR = ramp("06050c 4a4678 34305a 24213c 15131e")          # line, back, body, flank, belly: the light comes from above
FAR_FUR = ramp("06050c 2e2a4a 201d32 161420 0e0c14")
SKIN = ramp("1c0c18 c09098 a06c80 7c4c64 4c2c44")          # ears, tails and paws
REEK = ((16, 40, 14, 170), (58, 132, 24, 170), (136, 212, 44, 255))
GREEN = (150, 255, 60, 255)
RIMLIT = (96, 168, 56, 255)
BODY, HEAD, EAR, TAIL, LEG, BEHIND = 1, 2, 3, 4, 5, 6


def rat(f, nx, fy, s, ph, z, jitter=0, own=0):
    """A rat running to the right: its nose at nx, its feet on fy. `ph` is where it is in its leap. Gives back its eye and its nose."""
    g = math.sin(TAU * ph); bob = (1.1 * math.cos(TAU * ph) + 1.1) * s
    hx, hy = nx - 30 * s + g * s, fy - 8.6 * s - bob; mx, my = nx - 23 * s, fy - 10.8 * s + g * 1.5 * s - bob; cx, cy = nx - 16 * s - g * .8 * s, fy - 8.2 * s - bob
    ex, ey = nx - 9.5 * s, fy - 8.6 * s - bob - g * .7 * s; tip = (nx - 1.2 * s, fy - 6.4 * s - bob - g * .7 * s)
    f.stamp(nx - 10.2 * s, ey - 4.6 * s, 2.1 * s, 0, z + .4, own + BEHIND)          # the far ear
    for dph, kind, zz in ((.14, own + BEHIND, z), (0, own + BODY, z + 1)):
        gg = math.sin(TAU * (ph + dph)); up = max(0, gg) * 1.6 * s
        foot = (nx - (15 - 7.5 * gg) * s, fy - .9 * s - up); knee = (nx - (16.5 - 3 * gg) * s, fy - 3.4 * s - up * .5)          # a fore leg
        f.line((cx, cy + 2 * s), knee, 2.2 * s, 1.2 * s, 0, 0, zz, kind); f.line(knee, foot, 1.2 * s, .95 * s, 0, 0, zz, kind); f.line(foot, (foot[0] + 2.2 * s, foot[1] + .2), .95 * s, .7 * s, 0, 0, zz, kind)
        foot = (nx - (30 + 8.5 * gg) * s, fy - .9 * s - up); knee = (nx - (27 + 4 * gg) * s, fy - 4.2 * s - up * .4)          # a hind leg
        f.line((hx, hy + 2 * s), knee, 3.3 * s, 1.6 * s, 0, 0, zz, kind); f.line(knee, foot, 1.5 * s, 1.0 * s, 0, 0, zz, kind); f.line(foot, (foot[0] + 3 * s, foot[1] + .2), 1.0 * s, .7 * s, 0, 0, zz, kind)
    tail = [(hx - 4.5 * s, hy + 1.5 * s), (nx - 43 * s, fy - 4.5 * s + 2.2 * s * math.sin(TAU * ph + 1)), (nx - 51 * s, fy - 8 * s + 2.6 * s * math.sin(TAU * ph + 2.2)), (nx - 57 * s, fy - 14 * s + 3 * s * math.sin(TAU * ph + 3.4))]
    run(f, tail, [1.5 * s, 1.15 * s, .85 * s, .5], z + .2, TAIL, 8)
    f.line((hx, hy), (mx, my), 6.1 * s, 5.7 * s, 0, 0, z + 1, own + BODY); f.line((mx, my), (cx, cy), 5.7 * s, 4.8 * s, 0, 0, z + 1, own + BODY)
    for q in range(6):          # ragged fur along its back
        u = q / 5; x = lerp(hx - 4 * s, cx + 1 * s, u); y = lerp(hy, cy, u) - (5.4 - 1.6 * abs(u - .45)) * s - (1.2 * s if .2 < u < .8 else 0)
        blade(f, (x + 1.5 * s, y + 1.6 * s), (x - (2.6 + ((q + jitter) % 2)) * s, y - (2.2 + ((q + jitter) % 3) * .6) * s), 1.25 * s, z + 1, own + BODY)
    f.line((cx, cy), (ex, ey), 4.7 * s, 3.9 * s, 0, 0, z + 1, own + BODY); f.line((ex, ey), tip, 3.9 * s, 1.0 * s, 0, 0, z + 1, own + BODY)
    f.stamp(nx - 12.4 * s, ey - 4.2 * s, 2.3 * s, 0, z + 2.5, own + EAR)
    return (round(nx - 6.5 * s), round(ey - 1.2 * s)), (round(tip[0] + .6 * s), round(tip[1] - .2))


def rats(size, pack, frame, fumes=True):
    """A pack of rats, the far ones first: (nose, feet, size, how far ahead in its leap)."""
    w, h = size; im, p = blank(w, h); f = Field(w, h); faces = []
    for j, (nx, fy, s, ahead) in enumerate(pack): faces.append(rat(f, nx, fy, s, frame / 6 + ahead, j * 4, frame + j, j * 10))
    glazed(p, f, {j * 10 + k: t for j in range(len(pack)) for k, t in ((BODY, FUR), (EAR, SKIN), (TAIL, SKIN), (BEHIND, FAR_FUR))})
    for y in range(2, h - 1):          # the fumes light a thin green rim on their backs
        for x in range(1, w - 1):
            if p[x, y] == FUR[1] and p[x, y - 1] == FUR[0] and p[x, y - 2] != FUR[1] and noise(x // 3, y // 2, frame) < .8: p[x, y] = RIMLIT
    for (ex, ey), (tx, ty) in faces:
        put(p, size, ex, ey, (236, 255, 190, 255), True); put(p, size, ex - 1, ey, GREEN, True); put(p, size, ex, ey - 1, GREEN, True); put(p, size, ex - 1, ey - 1, GREEN, True); put(p, size, tx, ty, SKIN[3], True)
    for j, (nx, fy, s, ahead) in enumerate(pack if fumes else ()):          # fumes tear off their backs
        x1 = round(nx - 12 * s)
        for x in range(max(1, round(nx - 50 * s)), x1):
            back = (x1 - x) / (38 * s); yc = fy - 17 * s - back * 6 * s + 2 * math.sin(x / 5 + frame + j)
            for y in range(max(1, round(yc - 6)), min(h - 1, round(yc + 6))):
                if p[x, y][3]: continue
                v = soft((x + frame * 6) / 10, y / 2.1 + j * 9, 3) * .7 + soft((x + frame * 6) / 4, y / 1.6, 4) * .3 - .47 - back * .16 - abs(y - yc) / 6 * .2
                if v > 0: p[x, y] = REEK[2 if v > .1 else 1 if v > .04 else 0]
    return tidy(im)


PACK = ((72, 31, .9, .0), (91, 43, 1.0, .37), (76, 55, 1.0, .7))


def plague_rat(frame):
    """Three black rats run close together, green fumes tear off their backs."""
    return rats((92, 56), PACK, frame)


BITES = (((6, 14), (17, 15), (20, 35)), ((17, 8), (29, 10), (31, 33)), ((30, 9), (39, 13), (39, 30)))          # three gnawed cuts: from, over, to


def rat_bite(frame):
    """Three short curved bite cuts in a sick green, a puff of green-black fumes above them."""
    w, h = 44, 44; im, p = blank(w, h); size = (w, h); f = Field(w, h)
    for y in range(3, 30) if frame >= 2 else ():          # the puff, torn and full of holes
        for x in range(4, w - 4):
            lift = (frame - 2) * 2.2; e = math.hypot((x - 22) / (11 + frame * 1.6), (y - 15 + lift) / (7 + frame))
            v = soft(x / 5.5, (y + lift) / 4 , 3 + frame // 2) * .65 + soft(x / 2.6, (y + lift) / 2.2, 5) * .35 - .36 - e * .3 - (frame - 2) * .035
            if v > 0: p[x, y] = (REEK[2] if frame < 4 else REEK[1]) if v > .13 and frame < 5 else REEK[1] if v > .06 else REEK[0]
    for j, (a, c, b) in enumerate(BITES):
        part = clamp((frame + 1 - j * .5) / 1.5) if frame < 2 else 1; thick = (1.6, 2.0, 1.8, 1.3, .9, 0)[frame]
        for n in range(int(40 * part) + 1 if thick else 0): u = n / 40; f.stamp(*bow(a, c, b, u), max(.45, thick * math.sin(math.pi * min(1, u * 1.15 + .05)) ** .8), u * 100, j, j)
    for i, d in enumerate(f.d):
        if d > 1: continue
        x, y = i % w, i // w; rr = f.r[i]
        if frame == 4 and noise(x // 2, y // 2, 7) < .4: continue
        p[x, y] = INK if d > 0 else (236, 255, 190, 255) if d < -1.2 and frame < 3 else GREEN if d < -.5 or rr < 1.2 else RIMLIT
    for j in range((0, 2, 5, 5, 4, 0)[frame]):          # drops of spit
        a, c, b = BITES[j % 3]; x, y = bow(a, c, b, .5 + .2 * (j % 2)); x, y = round(x + (j - 2) * 1.5), round(y + 5 + (frame - 1) ** 2 * 1.3 + j)
        if y < h - 3: put(p, size, x, y, GREEN, True); put(p, size, x, y + 1, INK, True)
    return im


PAW = ("....o.", ".##..o", "###...", ".##..o", "....o.")          # a pad and four toes, running to the right
STEPS = ((5, 21), (14, 9), (24, 22), (33, 10), (43, 23), (52, 11))


def rat_track(frame):
    """Flat on the ground: small paw prints, one after the other, green fumes rise from them."""
    w, h = 64, 36; im, p = blank(w, h); size = (w, h); shown = (2, 4, 6, 6, 6, 6, 6, 6)[frame]; old = max(0, frame - 5)
    for j, (x, y) in enumerate(STEPS[:shown]):
        age = frame - j // 2
        for q, row in enumerate(PAW):
            for i, c in enumerate(row):
                if c == ".": continue
                fresh = c == "o" and age <= 2
                put(p, size, x + i, y + q, GREEN if fresh else INK if not old else veil(CHAR, 170 if old == 1 else 110), True)
                if not old and age <= 3 and c == "#" and q == 0: put(p, size, x + i, y + q - 1, REEK[1])
        for q in range(2, 12) if 2 <= age <= 5 else ():          # a curl of fume above each
            lift = (age - 2) * 3; xx = x + 2 + round(2.2 * math.sin(q / 2.2 + j * 2 + frame * .8)); yy = y - q - lift + 1
            if q > 9 - (age - 1) * 3 and q < 12 - max(0, age - 4) * 5 and yy > 0:
                put(p, size, xx, yy, REEK[2] if q < 6 and age < 4 else REEK[1]); put(p, size, xx + 1, yy, REEK[1] if age < 5 else REEK[0]); put(p, size, xx - 1, yy, REEK[0])
    return im


MIRE = ((6, 12, 12, 255), (14, 30, 30, 255), (22, 46, 42, 255), (34, 150, 88, 255), (116, 236, 132, 255), (224, 255, 204, 255))          # rim, deep, water, three steps of green shine
WET = (24, 20, 28)
STRAW = ((112, 76, 22, 255), (190, 150, 56, 255), (240, 210, 104, 255))
OLD_BONE = ((52, 38, 42, 255), (150, 132, 112, 255), (226, 216, 184, 255), (250, 246, 226, 255))
PUDDLES = ((-48, -14, 29), (36, -26, 23), (20, 26, 33), (-34, 36, 17), (76, 12, 15), (-82, 12, 13), (-4, -46, 11))
BONES = ((-10, 0, .3, 16, 0), (62, -16, -.5, 13, 1), (-66, 36, .8, 12, 0), (50, 54, .1, 14, 1), (-20, -36, -.2, 11, 0))          # where, how it lies, how long, gnawed off at one end
BALES = ((-20, 14, 9), (52, 30, 8), (-70, -18, 7), (12, -30, 7), (80, -12, 5), (-52, 52, 5))          # where straw lies, how many stalks


@functools.lru_cache(None)
def alley(size, seed):
    """Puddles on wet ground: how deep in a puddle each pixel lies, how far out, how torn, how fine."""
    w, h = size; mx, my = w / 2, h / 2; mask, land = [], []
    for y in range(h):
        for x in range(w):
            dx, dy = x + .5 - mx, (y + .5 - my) / FLAT; v = max(1 - math.hypot(dx - a, dy - b) / r for a, b, r in PUDDLES) + (soft(x / 11, y / 8, seed) - .5) * .7
            ell = math.hypot(dx / 100, dy / 98); mask.append(v > .34); land.append((ell, ell + (soft(x / 21, y / 15, seed + 1) - .5) * .45, soft(x / 13, y / 8, seed + 2) * .65 + soft(x / 5, y / 3, seed + 3) * .35))
    return depths(mask, w, h, 4), land


@functools.lru_cache(None)
def litter(size, seed, reach):
    """Straw and gnawed bones, as far out as the ground has grown."""
    w, h = size; mx, my = w / 2, h / 2; im, p = blank(w, h); rng = random.Random(seed)
    for bx, by, count in BALES:
        lie = rng.uniform(-.9, .9)
        for j in range(count):
            a = lie + rng.uniform(-.3, .3); long = rng.uniform(9, 16); x, y = bx + rng.uniform(-8, 8), by + rng.uniform(-7, 7)
            if math.hypot(x / 100, y / 98) > reach * .9: continue
            for q in range(round(long)):
                u = q - long / 2; xx, yy = round(mx + x + math.cos(a) * u), round(my + (y + math.sin(a) * u) * FLAT); put(p, size, xx, yy, STRAW[2] if j % 2 else STRAW[1], True)
                if 0 <= yy + 1 < h and 0 <= xx < w and not p[xx, yy + 1][3]: p[xx, yy + 1] = STRAW[0]
    bones, q = blank(w, h)
    for bx, by, a, long, gnawed in BONES:
        if math.hypot(bx / 100, by / 98) > reach * .9: continue
        c, s = math.cos(a), math.sin(a) * FLAT
        for k in range(round(long) + 1):
            u = k - long / 2; x, y = round(mx + bx + c * u), round(my + by * FLAT + s * u); put(q, size, x, y, OLD_BONE[3] if k % 5 else OLD_BONE[2], True); put(q, size, x, y + 1, OLD_BONE[1], True)
        for end in (-1, 1):
            x, y = mx + bx + c * end * long / 2, my + by * FLAT + s * end * long / 2
            if gnawed and end > 0: put(q, size, round(x + c), round(y + s) + 1, OLD_BONE[1], True); continue          # splintered where they gnawed
            for side in (-1, 1): xx, yy = round(x + c * end - s * side * 1.6), round(y + s * end + c * side * 1.3 * FLAT + .5); put(q, size, xx, yy, OLD_BONE[3], True); put(q, size, xx + 1, yy, OLD_BONE[2], True); put(q, size, xx, yy + 1, OLD_BONE[1], True)
    im.alpha_composite(outlined(bones, OLD_BONE[0]))
    return im


def black_death_web(frame, size=(208, 150), seed=4):
    """The wet ground of a dark alley: filthy puddles with a green shine, straw, gnawed bones."""
    grown, beat, fade = stage(frame, 4, 4); w, h = size; im, p = blank(w, h); dep, land = alley(size, seed); ph = (beat or 0) * 2.6
    for i, e in enumerate(dep):
        x, y = i % w, i // w; ell, torn, fine = land[i]
        if torn > grown * .97: continue
        if e >= 1 and fade < 2:
            if fade: p[x, y] = veil(MIRE[1], 170) if e > 1 else MIRE[0]; continue
            shine = soft((x + y * .7 + ph) / 10, (y - x * .16) / 3, seed + 5) * .75 + soft((x - ph) / 4, y / 2.2, seed + 6) * .25
            p[x, y] = MIRE[0] if e == 1 else MIRE[5] if shine > .8 else MIRE[4] if shine > .72 else MIRE[3] if shine > .64 else MIRE[2] if e == 2 or shine > .5 else MIRE[1]
        elif e == -1 and fade < 2: p[x, y] = veil(WET, 170)
        elif torn < grown * .78 and fine < .74: p[x, y] = (72, 84, 100, 255) if fade == 0 and fine > .715 and noise(x // 2, y, 8) < .5 else veil(WET, 170 if fade == 0 else 110)
        elif torn < grown * .93 and fine < .6 and fade < 2: p[x, y] = veil(WET, 110)
    if fade < 2: im.alpha_composite(litter(size, seed, round(min(1, grown), 2)))
    rng = random.Random(seed)
    for j in range(12 if fade == 0 else 0):          # bubbles rise in the puddles and burst
        a, b, r = PUDDLES[j % 5]; x, y = round(w / 2 + a + rng.uniform(-.5, .5) * r), round(h / 2 + (b + rng.uniform(-.45, .45) * r) * FLAT); turn = ((beat or 0) + j) % 4
        if not (2 < x < w - 2 and 2 < y < h - 2) or dep[y * w + x] < 2 or land[y * w + x][1] > grown * .9 or turn == 3: continue
        if turn == 2: spark(p, size, x, y - 1, True, MIRE[4])
        else: put(p, size, x, y, MIRE[5 if turn else 4], True); put(p, size, x, y + 1, MIRE[3], True)
    return tidy(im)


# Acid bolt ------------------------------------------------------------------------------------------------------------------------
BELL = ((66, 30, 156, 255), (108, 60, 208, 170), (150, 106, 244, 170), (196, 164, 255, 170), (234, 222, 255, 255))          # line, shade, glass, rib, shine
ARMS = ramp("3c1a8c f4ecff d0b8ff a078f4 6c3cd0")
THREAD = ((88, 48, 190, 255), (136, 92, 236, 255), (204, 176, 255, 255))
ACID = ramp("3c5808 ffffd8 ecfc70 bce020 7ca410")          # line, core, light, body, shade: the light comes from above
ORGAN = ((112, 150, 16, 255), (228, 255, 92, 255), (255, 255, 214, 255))
ZAP = (255, 250, 150, 255)


def volt_jelly(frame, k=1.0):
    """A large glassy jellyfish floats in the air and pumps slowly. Sparks run down its threads, in the end it bursts into drops."""
    w, h = round(120 * k), round(128 * k); im, p = blank(w, h); size = (w, h); live = 4 <= frame < 10; beat = frame - 4 if live else 0; ph = TAU * beat / 6
    sc = (.36, .6, .84, 1)[frame] if frame < 4 else 1; pump = math.sin(ph) if live else 0; burst = frame - 9 if frame >= 10 else 0
    cx = w / 2; by = (40 - 2.5 * pump + (1 - sc) * 24) * k; rx = 33 * k * sc * (1 - .1 * pump); ry = 27 * k * sc * (1 + .12 * pump); hem = by + 7 * k * sc
    for j in range(9 if k > .6 else 5):          # long thin threads
        u = (j + .5) / (9 if k > .6 else 5) * 2 - 1; x0 = cx + u * rx * .9; long = (56 + 21 * noise(j, 1)) * k * sc * sc; amp = (2.5 + 3 * noise(j, 2)) * k
        def at(q): return x0 + amp * math.sin(q / (8 * k) + j * 1.3 - ph - pump * .4) * min(1, q / (12 * k)) + u * q * .13, hem + q
        for q in range(int(long)):
            x, y = at(q)
            if burst and noise(j, q // 5, 7) > (.5, .2)[burst - 1]: continue
            put(p, size, round(x), round(y + burst * burst * 3), THREAD[2] if q // 3 % 4 == 0 else THREAD[1] if q < long * .8 else THREAD[0], True)
        if (live or frame == 3) and k > .6:          # a spark runs down each
            q = (beat * long / 6 + j * 23) % long; x, y = at(q); spark(p, size, round(x), round(y), (j + beat) % 2 == 0, ZAP)
            x, y = at(max(0, q - 3)); put(p, size, round(x), round(y), ZAP, True)
    if not burst:
        f = Field(w, h)
        for j in range(4):          # frilled arms in the middle
            long = (30, 43, 38, 27)[j] * k * sc * sc; x0 = cx + (j - 1.5) * 5.5 * k * sc
            pts = [(x0 + (3.6 * k * math.sin(i * 1.5 + j * 2 - ph) * i / 4), hem - 2 * k + long * i / 4) for i in range(5)]
            run(f, pts, [2.5 * k, 2.3 * k, 1.7 * k, 1.1 * k, .5], j * .1, 1, 8)
        glazed(p, f, {1: ARMS})
        mask = [False] * (w * h); place = {}
        for y in range(max(0, int(by - ry) - 1), min(h, int(hem + 6 * k * sc) + 2)):
            for x in range(max(0, int(cx - rx) - 2), min(w, int(cx + rx) + 3)):
                dx, dy = (x + .5 - cx) / rx, y + .5 - by
                if dy <= 0: inside = dx * dx + (dy / ry) ** 2 <= 1
                else: inside = abs(dx) <= 1 + .035 * dy / k and dy <= (7 + 3.4 * abs(math.sin(math.pi * 3 * (dx + 1)))) * k * sc * (1 - .3 * dx * dx)
                if inside: mask[y * w + x] = True; place[y * w + x] = (dx, dy / ry if dy <= 0 else dy / (10 * k * sc))
        dep = depths(mask, w, h, 3)
        for i, (dx, ny) in place.items():
            x, y = i % w, i // w; e = dep[i]; m = dx / math.sqrt(max(.06, 1 - min(1, ny * ny))) if ny <= 0 else dx
            if e == 1: c = BELL[0]
            elif ((dx + .44) / .25) ** 2 + ((ny + .56) / .2) ** 2 < 1: c = WHITE if ((dx + .5) / .1) ** 2 + ((ny + .62) / .09) ** 2 < 1 else BELL[4]
            elif ny > .12: c = BELL[1] if abs(m * 3.5 - round(m * 3.5)) > .14 else BELL[2]
            elif abs(m * 3.5 - round(m * 3.5)) < .1 and abs(m) < .96: c = BELL[3]
            else: c = BELL[1] if e == 2 or dx * .7 + ny * .5 > .34 else BELL[2]
            p[x, y] = c
        for sx, sy in ((-1, -1), (1, -1), (-1, 1), (1, 1)):          # four glowing organs, each a loop
            ox, oy = cx + sx * 8.5 * k * sc, by - (10 - sy * 5.5) * k * sc; big = 4.7 * k * sc; hot = live and beat in (1, 2)
            for y in range(int(oy - big) - 1, int(oy + big) + 2):
                for x in range(int(ox - big) - 1, int(ox + big) + 2):
                    d = math.hypot(x + .5 - ox, (y + .5 - oy) * 1.25); gapped = (x + .5 - ox) * -sx + (y + .5 - oy) * -sy > big * .55
                    if d <= big * .86: put(p, size, x, y, ORGAN[2] if d < big * (.62 if hot else .36) else ORGAN[1] if d < big * .66 else ORGAN[0], True)
    else:          # it bursts into drops
        rng = random.Random(9)
        for j in range(34):
            a = TAU * (j + rng.random()) / 34; out = (5, 13)[burst - 1] * rng.uniform(.5, 1.3); x = cx + math.cos(a) * (rx * rng.uniform(.5, 1) + out); y = by + math.sin(a) * (ry if math.sin(a) < 0 else ry * .4) * rng.uniform(.6, 1) + math.sin(a) * out * .6 + (0, 7)[burst - 1] * rng.uniform(.5, 1.6)
            if burst == 2 and j % 3 == 0: continue
            x, y = round(x), round(y); tone = ORGAN if j % 4 == 0 else (BELL[0], veil(BELL[2], 255), BELL[4])
            if not (2 < x < w - 3 and 2 < y < h - 3): continue
            big = 2 + (j % 3 == 0) + (burst == 1 and j % 2)
            for dy in range(-1, big + 1):
                for dx in range(-1, big + 1):
                    edge = dx in (-1, big) or dy in (-1, big)
                    if edge and (dx in (-1, big)) and (dy in (-1, big)): continue
                    put(p, size, x + dx, y + dy, tone[0] if edge else tone[2] if dx + dy < 1 else tone[1], True)
        for j in range(3 if burst == 1 else 0): a = TAU * rng.random(); arc(p, size, jagged(rng, (cx + math.cos(a) * 8, by + math.sin(a) * 6), (cx + math.cos(a) * 34, by + math.sin(a) * 25), 6, 3.5), ZAP, EDGE)
    return im if burst else tidy(im)


JETS = ((-6.2, 28), (-2.4, 38.5), (1.7, 33), (5.4, 25))          # four jets: how fast sideways, how fast up


@functools.lru_cache(None)
def spray(count=560, seed=4):
    """Drops of a fountain: when each leaves the ground, how fast sideways, how fast up."""
    rng = random.Random(seed); return [(rng.uniform(0, 3.3), JETS[n % 4][0] + rng.gauss(0, .2), JETS[n % 4][1] * rng.uniform(.93, 1.03)) for n in range(count)]


def acid_shock(frame):
    """A fountain of acid splits into four jets of different height, small arcs leap between them, then they rain down in drops."""
    w, h = 60, 72; im, p = blank(w, h); size = (w, h); cx, base = 30, 68; now = frame + .8; thick = [0.0] * (w * h); loose = []; landed = {}
    for n, (start, vx, vy) in enumerate(spray()):
        t = now - start
        if t <= 0: continue
        x = cx + vx * t + .8 * math.sin(n); y = base - vy * t + 6.35 * t * t
        if y >= base:
            if y < base + 60: landed[round(x / 4)] = min(landed.get(round(x / 4), 9), int((t - vy / 6.35) * 1.4))
            continue
        if not (2 <= x < w - 2 and 2 <= y): continue
        if n % 7 < 4 and t > vy / 9.5: loose.append((x, y, n))
        for j in range(max(0, int(y) - 3), min(h, int(y) + 4)):
            for i in range(max(0, int(x) - 3), min(w, int(x) + 4)):
                d = math.hypot(i + .5 - x, (j + .5 - y) * .8)
                if d < 2.5: thick[j * w + i] += 1 - d / 2.5
    for x, y, n in loose:          # drops that fall alone
        for j in range(int(y) - 2, int(y) + 3):
            for i in range(int(x) - 1, int(x) + 2):
                if 0 <= i < w and 0 <= j < h and math.hypot(i + .5 - x, (j + .5 - y) * .62) < 1.5: thick[j * w + i] = max(thick[j * w + i], 2.1)
    least = 1.25; gaps = min(.5, (frame - 4) * .16)          # as they fall, the jets tear into drops
    dep = depths([v > least and (frame < 5 or i // w > base - 3 or soft(i % w / 6, (i // w - frame * 7) / 3.6, 6) > .28 + gaps * .55) for i, v in enumerate(thick)], w, h, 3)
    for i, e in enumerate(dep):
        if e < 1: continue
        if e == 1 and not any(0 <= j < w * h and dep[j] > 1 for j in (i - 1, i + 1, i - w, i + w, i - w - 1, i - w + 1, i + w - 1, i + w + 1)): continue          # no empty husks
        v = thick[i]; x, y = i % w, i // w; c = ACID[0] if e == 1 else ACID[1] if v > 4.4 and e > 2 else ACID[2] if v > 3 or (e == 2 and dep[i - w] == 1) else ACID[3] if dep[i + w] > 1 else ACID[4]
        p[x, y] = c if frame < 8 or e == 1 else veil(c, 170)
    for cell, since in landed.items():          # where drops come down, it splashes
        x = clamp(cell * 4, 5, w - 6)
        if since > 2 or abs(x - cx) < 5 and frame < 4: continue
        for i, up in (((-2, 1), (0, 3), (2, 2)), ((-3, 2), (-1, 4), (2, 5), (4, 3)), ((-4, 1), (4, 2)))[since]:
            put(p, size, x + i, base - up, ACID[1], True); put(p, size, x + i, base - up + 1, ACID[3], True); put(p, size, x + i, base - up + 2, ACID[0], True)
        for i in range(-3, 4): put(p, size, x + i, base + 1 + (i % 2), ACID[0] if abs(i) > 1 else ACID[3] if since else ACID[2], True)
    if frame < 6:          # where it breaks out of the ground
        for i in range(-10, 11):
            tall = round((3.5 - abs(i) * .3) * (.5 + noise(i, 3)) + (1.5 if abs(i) < 3 else 0))
            for q in range(tall + 1): put(p, size, cx + i, base + 2 - q, ACID[0] if q == tall or q == 0 and i % 3 == 0 else ACID[2] if q == tall - 1 else ACID[3], True)
    rng = random.Random(frame + 3); tips = []
    for k in range(4):          # the head of each jet
        ends = [(base - vy * (now - st) + 6.35 * (now - st) ** 2, cx + vx * (now - st)) for n, (st, vx, vy) in enumerate(spray()) if n % 4 == k and 0 < now - st and st < .5]
        if ends: y, x = min(ends); tips.append((clamp(x, 4, w - 5), clamp(y + 3, 4, base - 4)))
    for j in range(len(tips) - 1 if 1 <= frame <= 4 else 0):          # violet arcs leap from jet to jet
        if (j + frame) % 3 == 0: continue
        a, b = tips[j], tips[j + 1]; arc(p, size, jagged(rng, a, b, 4.5, 2.6), (240, 220, 255, 255), EDGE); spark(p, size, round(b[0]), round(b[1]), True, RIM[2])
    return tidy(im)


def jelly_web(frame, size=(208, 150), seed=9):
    """A puddle of acid has eaten itself into the ground. Its edge fizzes, arcs dance on it."""
    grown, beat, fade = stage(frame, 4, 4); w, h = size; im, p = blank(w, h); land = shore(w, h, 97, seed, .62); mask = [False] * (w * h); b = beat or 0
    for i, at in enumerate(land):
        if not at: continue
        x, y = i % w, i // w; u = at[0] + (soft(x / 13, y / 9, seed) - .5) * .3
        mask[i] = u < grown * .96 and not (u > .16 and soft(x / 12 + 4, y / 8, seed + 7) > .66 - .14 * u)          # islands stay dry
    dep = depths(mask, w, h, 9)
    for i, e in enumerate(dep):
        x, y = i % w, i // w
        if e >= 1:
            fizz = noise(x // 3, (y + (x // 3) % 2) // 3, 20 + b)
            if fade == 2: c = veil(ACID[4], 110) if e > 1 and noise(x // 2, y // 2, 5) < .7 else None
            elif e == 1: c = ACID[0]
            elif e <= 2: c = (WHITE if fizz < .34 else ACID[1] if fizz < .6 else ACID[2]) if fade == 0 else ACID[2]          # the edge fizzes
            elif e <= 4 and fizz < .3 and fade == 0: c = ACID[1]
            else:
                flow = soft((x + b * 3) / 23, y / 4.6, seed + 2) * .7 + soft(x / 6, (y + b) / 3, seed + 3) * .3; pit = soft(x / 8 + 3, y / 5.5, seed + 9)
                c = ACID[2] if flow > .7 and fade == 0 else veil((52, 78, 8), 170) if pit > .62 and e > 5 else veil(ACID[3], 170) if e <= 5 or flow > .54 else veil(ACID[4], 170)
            if c: p[x, y] = c
        elif e == -1 and fade < 2: p[x, y] = (62, 46, 14, 255)          # the eaten rim
        elif e >= -3 and fade < 2 and soft(x / 5, y / 3.5, seed + 4) > .46: p[x, y] = veil((92, 70, 18), 170 if e == -2 else 110)
    rng = random.Random(seed + b * 5); inside = [i for i, e in enumerate(dep) if e >= 4]
    drawn = 0
    for j in range(14 if fade == 0 and beat is not None and inside else 0):          # arcs dance on it
        if drawn == 3: break
        i = rng.choice(inside); x, y = i % w, i // w; a = rng.uniform(0, TAU); far = rng.uniform(18, 34); end = (clamp(x + math.cos(a) * far, 4, w - 5), clamp(y + math.sin(a) * far * FLAT, 4, h - 5))
        if dep[round(end[1]) * w + round(end[0])] < 1: continue
        arc(p, size, jagged(rng, (x, y), end, 4.5, 2.4), (244, 226, 255, 255), EDGE); spark(p, size, round(end[0]), round(end[1]), j % 2 == 0, RIM[2]); drawn += 1
    for j in range(16 if fade < 2 and inside else 0):          # bubbles
        i = inside[int(noise(j, seed, 3) * len(inside))]; x, y = i % w, i // w; turn = (b + j) % 4
        if turn == 3 or grown < 1 and j % 2: continue
        if turn == 2: spark(p, size, x, y - 2, False, ACID[2])
        else: put(p, size, x, y, WHITE, True); put(p, size, x + 1, y, ACID[1], True); put(p, size, x, y + 1, ACID[0], True); put(p, size, x + 1, y + 1, ACID[0], True)
    return tidy(im)


# Poison blade ---------------------------------------------------------------------------------------------------------------------
STEEL = ramp("10101c 2a2e46 4a5472 7c8aa8 c8d4e8")          # line, shade, body, light, edge
VENOM = ((156, 255, 72, 255), (84, 236, 120, 255), (96, 170, 255, 255), (190, 104, 255, 255))          # along the groove, from the hilt to the tip
GRIP = ((44, 20, 70, 255), (86, 46, 132, 255), (132, 84, 184, 255))
SOIL = ramp("24160c 44280f 6c4418 946428 bc8c40")
SWEEP = ((30, 84, 24, 110), (60, 150, 30, 170), (130, 232, 60, 255), (220, 255, 150, 255))
POMMEL, HILT, GUARD, EDGED = 1, 2, 3, 4


def dagger_line(foot, angle, out, k=1.0):
    """The middle of the dagger from the ground on: x, y, where it points, how far from its pommel."""
    total = 84 * k; s = total * (1 - out); bend = .5 / total; x, y = foot; line = []
    while s <= total: a = angle + bend * (s - total * (1 - out)); line.append((x, y, a, s)); x += math.cos(a) * .5; y += math.sin(a) * .5; s += .5
    return line


def dagger(p, size, line, k=1.0, flash=False, alpha=255):
    """A curved dagger of dark steel, venom glows in its groove."""
    w, h = size; f = Field(w, h); total = 84 * k; root = 16.5 * k
    for n, (x, y, a, s) in enumerate(line):
        if s < 3.6 * k: f.stamp(x, y, 3.4 * k, n, 0, POMMEL)
        elif s < 13.5 * k: f.stamp(x, y, 2.7 * k, n, 0, HILT)
        elif s < root:
            if 14.6 * k <= s < 15.1 * k: c, d = math.cos(a), math.sin(a); f.line((x + d * 11 * k, y - c * 11 * k), (x - d * 11 * k, y + c * 11 * k), 2.2 * k, 2.2 * k, n, n, 2, GUARD, fine=.4)
            f.stamp(x, y, 3.2 * k, n, 2, GUARD)
        else: u = (s - root) / (total - root); f.stamp(x, y, max(.5, 8.3 * k * (1 - u) ** .5 * (.76 + .24 * math.sin(math.pi * min(1, u * 1.7)))), n, 1, EDGED)
    for i, d in enumerate(f.d):
        if d > 1: continue
        x, y = i % w, i // w
        if d > 0: c = STEEL[0]
        else:
            lx, ly, a, s = line[int(f.t[i])]; rr = f.r[i]; q = ((x + .5 - lx) * -math.sin(a) + (y + .5 - ly) * math.cos(a)) / max(.6, rr); kind = f.id[i]; u = (s - root) / (total - root)
            if kind == HILT: c = GRIP[2] if q < -.4 and int(s / (1.7 * k)) % 2 else GRIP[int(s / (1.7 * k)) % 2]
            elif kind == POMMEL: c = STEEL[4] if q < -.3 and d < -.8 else STEEL[2] if q < .3 else STEEL[1]
            elif kind == GUARD: c = VENOM[0] if rr > 2.6 * k and d < -1.6 * k else STEEL[4] if f.d[i - w] > -.9 else STEEL[2] if d < -.9 else STEEL[3]
            elif abs(q) < .2 and .04 < u < .8 and rr > 2.6 * k: c = WHITE if flash and abs(q) < .1 else VENOM[clamp(int(u / .8 * 4 + (noise(x, y, 5) - .5) * .7), 0, 3)]
            elif q < -.62: c = WHITE if flash and k > .8 else STEEL[4]          # the cutting edge
            elif q < -.3: c = STEEL[3] if rr > 2 * k else STEEL[4]
            elif abs(q) < .32 and rr > 3 * k and u < .8: c = STEEL[0]
            else: c = STEEL[0] if q > .8 and rr > 3 * k else STEEL[1] if q > .36 else STEEL[2]          # its dark back
        p[x, y] = c if alpha == 255 or c == STEEL[0] else veil(c, alpha)


def mound(p, size, cx, half, high, seed):
    """Earth thrown up around a foot, ragged below."""
    w, h = size
    for x in range(max(1, int(cx - half)), min(w - 1, int(cx + half) + 1)):
        e = abs(x + .5 - cx) / half; top = h - 2 - high * max(0, 1 - e * e) ** .8 * (.4 + .85 * soft(x / 3.1 + seed, seed, seed)); foot = h - 1 - (1 if noise(x // 2, seed) < .45 or e > .7 else 0)
        for y in range(round(top), foot + 1):
            if 0 <= y < h: p[x, y] = SOIL[0] if y == foot or (y == round(top) and e > .8) else SOIL[4] if y == round(top) else SOIL[3] if y == round(top) + 1 and noise(x, seed, 3) < .6 else SOIL[1] if noise(x // 2, y, seed) < .3 else SOIL[2]


TILT = (-128, -117, -102, -80, -75, -73, -73, -73, -74, -75, -76)          # where the dagger points at the ground
OUT = (.42, .76, 1, 1, 1, 1, .86, .68, .48, .3, .14)          # how much of it is out of the ground


def venom_blade(frame):
    """A large curved dagger sweeps up out of the ground in an arc to the right and sinks back. A torn green arc follows it, venom drips."""
    w, h = 72, 100; im, p = blank(w, h); size = (w, h); foot = (21, 95); line = dagger_line(foot, math.radians(TILT[frame]), OUT[frame])
    if 2 <= frame <= 5:          # the arc it has swept
        a0 = TILT[max(0, frame - 3)] - 4; a1 = TILT[frame] + 20 - (0 if frame < 4 else 4)
        for y in range(2, h - 8):
            for x in range(2, w - 1):
                dx, dy = x + .5 - foot[0], y + .5 - foot[1]; far = math.hypot(dx, dy); a = math.degrees(math.atan2(dy, dx))
                if not (a0 < a < a1 and 36 < far < 88): continue
                u = (a - a0) / (a1 - a0)
                for j, ring in enumerate((43, 52, 60, 67, 73, 78.5, 83)):          # thin torn streaks, each at its own distance
                    off = abs(far - ring - 1.5 * math.sin(a / 9 + j)); torn = soft(a / 6 + j * 7, j, 9 + frame // 4)
                    if off < (.7 + 1.5 * u * u) and torn > .3 + .26 * (1 - u) + (.14 * (frame - 3) if frame > 3 else 0): p[x, y] = (SWEEP[3] if off < .5 and u > .6 else SWEEP[2]) if u > .42 else SWEEP[1] if u > .2 else SWEEP[0]
        tidy(im, 3)
    dagger(p, size, line, 1.0, frame == 3, 255 if frame < 10 else 170)
    start = dagger_line(foot, math.radians(TILT[3]), 1)
    for j in range(7 if frame >= 3 else 0):          # venom drips
        x, y, _, _ = start[int(len(start) * (.28 + .1 * j))]; age = frame - 3 - j % 3
        if age < 0: continue
        y += 3 + age * age * (1.0 + .3 * noise(j, 2)) + age * 2; x += 1.5
        if y > 94: (age < 9) and y < 94 + 16 and [put(p, size, round(x) + i, 95 + (i % 2), VENOM[0] if i == 0 else SWEEP[2], True) for i in (-2, -1, 0, 1, 2)]; continue
        for i, c in enumerate(((220, 255, 150, 255), VENOM[0], (52, 120, 24, 255))): put(p, size, round(x), round(y) + i - 2, c, True)
    if frame == 3:
        for j, n in enumerate((.5, .7, .9)): x, y, _, _ = line[int(len(line) * n) - 1]; spark(p, size, round(x + 4), round(y - 3 + j), j != 1, VENOM[0])
    rng = random.Random(frame)
    for j in range((7, 6, 4, 2, 0, 0, 0, 0, 2, 3, 3)[frame]):          # earth flies
        a = -math.pi / 2 + rng.uniform(-1.1, 1.1); far = rng.uniform(6, 13) * (1 + frame * .35 if frame < 4 else .8); x, y = round(foot[0] + math.cos(a) * far), round(96 + math.sin(a) * far)
        put(p, size, x, y, SOIL[3], True); put(p, size, x + 1, y, SOIL[2], True); put(p, size, x, y + 1, SOIL[0], True); put(p, size, x + 1, y + 1, SOIL[0], True)
    mound(p, size, foot[0], 12, (4.5, 6, 6.5, 6.5, 6, 6, 6, 5.5, 5.5, 5, 4)[frame], 3)
    return im


CUT = (((5, 9), (27, 17), (43, 37), 2.3), ((42, 5), (26, 22), (7, 38), 2.0))          # from, over, to, how thick
SLASH = ((52, 16, 104, 255), (110, 224, 52, 255), (190, 255, 110, 255), (244, 255, 224, 255), (186, 100, 255, 255))          # line, body, light, core, its violet ends


def bow(a, c, b, u): return (lerp(lerp(a[0], c[0], u), lerp(c[0], b[0], u), u), lerp(lerp(a[1], c[1], u), lerp(c[1], b[1], u), u))


def venom_cut(frame):
    """Two slim cuts that cross, venom drips from them."""
    w, h = 48, 44; im, p = blank(w, h); size = (w, h); f = Field(w, h)
    for j, (a, c, b, thick) in enumerate(CUT):
        part = (.55, 1, 1, 1, 1, 1)[frame] if j == 0 else (0, .6, 1, 1, 1, 1)[frame]; thick *= (1, 1.1, 1, .62, .5, .4)[frame]
        for n in range(int(60 * part) + 1): u = n / 60; f.stamp(*bow(a, c, b, u), max(.45, thick * math.sin(math.pi * u) ** .7), u * 100, j, j)
    for i, d in enumerate(f.d):
        if d > 1: continue
        x, y = i % w, i // w; u = f.t[i] / 100; rr = f.r[i]
        if frame >= 4 and noise(x // 2, y // 2, frame) < (.45, .72)[frame - 4]: continue
        if d > 0: c = SLASH[0] if frame < 4 else None
        else: c = SLASH[4] if abs(u - .5) > .36 else SLASH[3] if d < -1 and frame < 3 else SLASH[2] if d < -.45 or rr < 1.2 else SLASH[1]
        if c: p[x, y] = c if frame < 5 else veil(c, 170)
    if frame == 2: spark(p, size, 25, 20, True, SLASH[2])
    for j in range(7 if frame >= 2 else 0):          # drops
        a, c, b, _ = CUT[j % 2]; x, y = bow(a, c, b, .16 + .11 * j); age = frame - 2; y += 2 + age * age * (.9 + .3 * noise(j, 1)) + age; x = round(x); y = round(y)
        if y < h - 3 and (frame < 5 or j % 2): put(p, size, x, y - 1, SLASH[2], True); put(p, size, x, y, SLASH[1], True); put(p, size, x, y + 1, SLASH[0], True)
    return tidy(im) if frame < 4 else im


SCARS = (((-94, -6), (-58, -40), (-8, -44), 4.2, .5), ((-66, 34), (-22, -18), (46, -24), 5.6, 0), ((-22, 54), (24, 6), (86, 2), 5.0, .3), ((20, -52), (60, -50), (94, -24), 3.4, .7),
         ((-90, 38), (-64, 56), (-30, 56), 3.0, .8), ((34, 50), (62, 38), (92, 34), 2.8, .85), ((-34, -30), (-6, -62), (28, -58), 2.6, .6), ((-6, 30), (10, 12), (40, 10), 2.2, .2))          # from, over, to, how wide, when it is struck
SEEP = (36, 14, 60)
GASH = ((14, 8, 24, 255), (46, 22, 78, 255))


@functools.lru_cache(None)
def scar_field(size):
    w, h = size; mx, my = w / 2, h / 2; f = Field(w, h)
    for j, (a, c, b, wide, _) in enumerate(SCARS):
        for n in range(241): u = n / 240; x, y = bow(a, c, b, u); f.stamp(mx + x, my + y * FLAT * 1.25, max(.45, wide * .8 * math.sin(math.pi * u) ** .65 * (.75 + .5 * noise(n // 9, j))), u * 100, j, j)
    near = depths([d <= 0 for d in f.d], w, h, 6)
    return f, near


def venom_blade_web(frame, size=(208, 150)):
    """The ground is slashed by long curved cuts, venom glows in them, green in the middle and violet at the ends."""
    grown, beat, fade = stage(frame, 4, 4); w, h = size; im, p = blank(w, h); f, near = scar_field(size)
    def part(j): return clamp((grown * 1.8 - SCARS[j][4]) / .8) if grown < 1 else 1
    def shown(j, u): return abs(u - .5) < part(j) / 2
    for i, d in enumerate(f.d):
        x, y = i % w, i // w
        if d > 1:          # venom seeps into the ground beside them
            e = near[i]
            if -6 <= e < 0 and fade < 2 and grown > .5 and soft(x / 7, y / 4, 3) > .34 + .05 * -e + (.12 if grown < 1 else 0): p[x, y] = veil(SEEP, 170 if e >= -3 and fade == 0 else 110)
            continue
        j = f.id[i]; u = f.t[i] / 100; rr = f.r[i]
        if not shown(j, u): continue
        if fade == 2 and noise(x // 2, y // 2, 4) < .4: continue
        if d > 0: p[x, y] = SLASH[0] if fade < 2 else veil(SEEP, 170); continue
        end = abs(u - .5) * 2 + (noise(x // 2, y // 2, 6) - .5) * .22; lit = beat is not None and abs(frac(u * 1.3 + j * .37 - beat / 4) - .5) < .09; front = grown < 1 and abs(u - .5) > part(j) / 2 - .05
        deep = d + rr          # how far from the middle of the cut
        if deep > max(.75, rr * .42): c = GASH[1] if f.d[i - w] > 0 or deep > rr - .8 else GASH[0]          # its dark walls
        elif lit or front: c = WHITE
        elif end > .7: c = SLASH[4] if deep < .6 or fade else (124, 56, 200, 255)
        elif end > .48: c = VENOM[2] if deep < .6 else VENOM[3]
        else: c = SLASH[3] if deep < .55 and rr > 2.2 and fade == 0 else SLASH[2] if deep < .9 else SLASH[1]
        p[x, y] = c if fade == 0 else veil(c, 170) if c != WHITE else SLASH[1]
    rng = random.Random(5)
    for j in range(22 if fade < 2 else 0):          # drops that sprayed
        k = j % len(SCARS); a, c, b, wide, _ = SCARS[k]; u = rng.uniform(.15, .85); x, y = bow(a, c, b, u); side = rng.choice((-1, 1)); x, y = round(w / 2 + x + rng.uniform(-3, 3)), round(h / 2 + y * FLAT * 1.25 + side * (wide + rng.uniform(3, 8)))
        if not shown(k, u) or not (2 < x < w - 3 and 2 < y < h - 3) or f.d[y * w + x] <= 1: continue
        if fade == 0 and (j + (beat or 0)) % 4 == 0: spark(p, size, x, y - 1, False, SLASH[2])
        else: put(p, size, x, y, SLASH[2] if fade == 0 else SLASH[1], True); put(p, size, x + 1, y, SLASH[1], True); put(p, size, x, y + 1, SLASH[0], True); put(p, size, x + 1, y + 1, SLASH[0], True)
    return tidy(im)


def pictures():
    """name: (cells, directions, pictures per second, loops, varied)"""
    return {
        "storm_rift": ([storm_rift(i) for i in range(12)], 1, 10), "black_bolt": ([black_bolt(i) for i in range(9)], 1, 16), "rift_ground": ([rift_ground(i) for i in range(10)], 1, 10),
        "plague_rat": ([plague_rat(i) for i in range(6)], 1, 13, True), "rat_bite": ([rat_bite(i) for i in range(6)], 1, 15), "rat_track": ([rat_track(i) for i in range(8)], 1, 8),
        "black_death_web": ([black_death_web(i) for i in range(10)], 1, 9),
        "volt_jelly": ([volt_jelly(i) for i in range(12)], 1, 9), "acid_shock": ([acid_shock(i) for i in range(10)], 1, 14), "jelly_web": ([jelly_web(i) for i in range(10)], 1, 10),
        "venom_blade": ([venom_blade(i) for i in range(11)], 1, 15), "venom_cut": ([venom_cut(i) for i in range(6)], 1, 16), "venom_blade_web": ([venom_blade_web(i) for i in range(10)], 1, 10),
    }


def icons():
    """For cards and lists, at most 48 pixels wide and high: a black bolt, a rat, the jellyfish, the dagger."""
    size = (30, 48); zap, p = bolt(size, bolt_lines(5, 30, 42), 2.5); rng = random.Random(2)
    for j in range(7): a = math.pi + math.pi * (j + .5) / 7; arc(p, size, jagged(rng, (15, 42), (15 + math.cos(a) * 12, 42 + math.sin(a) * 5), 4, 1.4), WHITE, EDGE)
    one = rats((48, 26), ((46, 25, .78, .25),), 1); one = one.crop(one.getbbox())
    jelly = volt_jelly(6, .38); jelly = jelly.crop(jelly.getbbox())
    knife, q = blank(56, 56); dagger(q, (56, 56), dagger_line((8, 52), math.radians(-66), 1, .64), .64)
    return {"DARK+ELECTRIC": solid(tidy(zap)), "DARK+POISON": solid(one), "ELECTRIC+POISON": solid(jelly), "POISON+STEEL": solid(knife.crop(knife.getbbox()))}
