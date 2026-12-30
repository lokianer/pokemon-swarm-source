"""More pictures of fused attacks for fusion_art.py: the worldquake, the mountainfall and the jungle rage.

All of them are drawn by this file, nothing comes from the games. The ground breaks into plates along the borders between scattered
points, the rock is cut into facets the same way and lit anew in every turn, the creepers grow like the roots of the world tree and
carry leaves and blossoms, dust is a field of puffs that is cut off at certain values."""
import functools, math, pathlib, random, sys
from PIL import Image

sys.dont_write_bytecode = True
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from fusion_art import lerp, noise, outlined, ramp, smooth
from fusion_art_tree import Field, Wood, colonise, put, relaxed, spark, tidy

TAU = math.tau
NONE = (0, 0, 0, 0)
WHITE = (255, 255, 240, 255)
FLAT = .72           # the ground is seen from above at an angle: this much as high as wide
SOIL = ramp("1c1014 40241a 643c24 8e5e3a b88a58 dcbc8a")          # the first one is the line around it
DEEP = ramp("120a10 2c1610")
AMBER = ramp("843808 c46c10 f0a828 ffd868 fff6c8")
STONE = ramp("241c26 4a424c 6e666c 968c88 beb2a0 e6dec4")
EMBER = ramp("8c2c08 d85c10 ffa020 ffe070 fffce0")
DUST = ((126, 98, 70, 170), (178, 148, 108, 255), (214, 190, 148, 255), (242, 228, 196, 255))
VINE = ramp("0e3420 1c6430 34943c 78c850 c4ec84")
LEAVES = (ramp("0c3a24 147040 20a04c 58d064 b4f088"), ramp("103018 1c5c28 308838 5cb444 a4dc6c"), ramp("24440c 4c8010 80b820 b8dc40 ecf890"))
PINK = ramp("a01c58 e84890 ff8cc0 ffd0e8 fff0a0")          # line, body, light, tip, heart
RED = ramp("780c24 d01c38 f85058 ffa0a0 ffe070")
LIP = ramp("7c0c30 c81c48 f4507c ffa0b8")
TOOTH = (255, 250, 222, 255)


def soft(x, y, seed=0):
    """Noise without steps, between 0 and 1."""
    i, j = math.floor(x), math.floor(y); u, v = x - i, y - j; u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v)
    return lerp(lerp(noise(i, j, seed), noise(i + 1, j, seed), u), lerp(noise(i, j + 1, seed), noise(i + 1, j + 1, seed), u), v)


def chip(p, size, x, y, tones, big=False):
    """A crumb: light above, dark below."""
    put(p, size, x, y, tones[4], True); put(p, size, x, y + 1, tones[1], True)
    if big: put(p, size, x + 1, y, tones[3], True); put(p, size, x + 1, y + 1, tones[0], True)


# The ground breaks into plates ----------------------------------------------------------------------------------------------------
@functools.lru_cache(None)
def plates(w, h, radius, count, seed, jag=3.2):
    """For every pixel: how far from the nearest border between two plates, the two plates, how far from the middle, where on the ground."""
    rnd = random.Random(seed); pts = []; tries = 0
    while len(pts) < count and tries < 6000:
        tries += 1; a = TAU * rnd.random(); far = radius * 1.14 * math.sqrt(rnd.random()); x, y = math.cos(a) * far, math.sin(a) * far
        if all(math.hypot(x - u, y - v) > radius * (.12 + .17 * far / radius) for u, v in pts): pts.append((x, y))
    tilt = [rnd.uniform(0, TAU) for _ in pts]; lift = [rnd.random() for _ in pts]; cells = []
    for py in range(h):
        for px in range(w):
            gx, gy = px + .5 - w / 2, (py + .5 - h / 2) / FLAT; far = math.hypot(gx, gy)
            gx += jag * (soft(px / 7, py / 7, seed) - .5) * 2; gy += jag * (soft(px / 7, py / 7, seed + 1) - .5) * 2
            a, b, i, j = 1e9, 1e9, 0, 0
            for k, (u, v) in enumerate(pts):
                d = (gx - u) ** 2 + (gy - v) ** 2
                if d < a: b, j, a, i = a, i, d, k
                elif d < b: b, j = d, k
            e = (b - a) / (2 * math.hypot(pts[i][0] - pts[j][0], pts[i][1] - pts[j][1])) * .86 + .5 * (noise(px // 2, py // 2, seed) - .5)
            cells.append((e, i, j, far, math.atan2(gy, gx), math.cos(math.atan2(gy - pts[i][1], gx - pts[i][0]) - tilt[i]) > .1 and lift[i] > .22))
    return cells


def quake_web(frame, size=(208, 150), radius=104, count=40, seed=4, wide=8.4):
    """0 to 3 the ground breaks from the middle outwards, 4 to 6 light runs through the cracks, 7 they close, 8 leaves scars."""
    w, h = size; cells = plates(w, h, radius, count, seed); front = (.3, .56, .82, 1.04)[frame] * radius if frame < 4 else 1e9
    pulse = (.22, .56, .92)[frame - 4] * radius if 4 <= frame < 7 else None; band = radius * .2; dd = [9.0] * (w * h); hh = [0.0] * (w * h)
    for n, (e, i, j, far, ang, up) in enumerate(cells):
        if far > front: continue
        lo, hi = min(i, j), max(i, j); reach = radius * (.95 + .08 * math.sin(3 * ang + seed) + .05 * math.sin(7 * ang)) * (.78 + .22 * noise(lo, hi, seed)); u = far / reach
        if u >= 1: continue
        half = wide / 2 * (.5 + .8 * noise(lo, hi, seed + 1)) * (1 - u) ** .6
        if half < .2: continue
        half = max(half, .55) * min(1, (front - far) / 18 + .3)
        if frame == 7: half *= .6
        if frame == 8: half = half * .3 if half > 1.1 and noise(n % w // 3, n // w // 2, 5) < .75 else 0
        dd[n] = e - half; hh[n] = half
    im = Image.new("RGBA", size); p = im.load()
    for n, (e, i, j, far, ang, up) in enumerate(cells):
        d = dd[n]; half = hh[n]
        if d > 8: continue
        x, y = n % w, n // w
        if frame == 8:
            if d < 0: p[x, y] = SOIL[0] if half > .8 else SOIL[1]
            continue
        if d < 0:
            high = y > 0 and cells[n - w][5]; wall = (SOIL[3], SOIL[2], SOIL[1]) if high and frame < 7 else (SOIL[1], DEEP[1], DEEP[0])
            if half > 1.2 and (y < 1 or dd[n - w] >= 0): p[x, y] = wall[0]; continue           # the wall of the far side
            if half > 2.2 and (y < 2 or dd[n - 2 * w] >= 0): p[x, y] = wall[1]; continue
            if half > 3.3 and (y < 3 or dd[n - 3 * w] >= 0): p[x, y] = wall[2]; continue
            now = -d / max(half, .6); heat = now * .6 + .24 * max(0, 1 - far / radius) - .3 + .16 * (noise(x // 2, y // 2, frame) - .5)
            if frame < 4: heat += .42 * max(0, 1 - (front - far) / 22)
            if pulse is not None and pulse - band < far <= pulse: heat += .46 if far > pulse - band * .5 else .26
            if half < 1: heat += .18
            if frame == 7: heat = heat * .6 - .2
            p[x, y] = DEEP[0] if heat < .3 else AMBER[0] if heat < .44 else AMBER[1] if heat < .58 else AMBER[2] if heat < .76 else AMBER[3] if heat < .96 else AMBER[4]
        elif half > .9:
            rim = 3.2 * (.55 + .65 * noise(i, 7))
            if up and d < rim: p[x, y] = SOIL[(5 if d < 1 else 4 if d < rim - 1 else 3) - (2 if frame == 7 else 0)]          # the edge of a plate that is pushed up
            elif d < 1 and half > 1.25 and noise(x // 2, y, 3) < .7: p[x, y] = SOIL[1]
    for k in range(18 if frame < 4 else 0):          # crumbs fly where it breaks
        a = TAU * noise(k, frame, 1); far = front * (.72 + .26 * noise(k, frame, 2)); chip(p, size, int(w / 2 + math.cos(a) * far), int(h / 2 + math.sin(a) * far * FLAT) - 3 - int(5 * noise(k, 3)), SOIL, k % 3 == 0)
    if pulse is not None:
        for k in range(14):
            a = TAU * noise(k, frame, 4); far = pulse - band * .3 * noise(k, 5); x, y = int(w / 2 + math.cos(a) * far), int(h / 2 + math.sin(a) * far * FLAT)
            if 0 <= x < w and 0 <= y < h and dd[y * w + x] < 0: spark(p, size, x, y - 2 - int(3 * noise(k, 6)), k % 2 == 0, AMBER[2])
    return tidy(im)


SLABS = ((12, 4.6, -.3, 27, .08, 1.9, 3), (27, 4.2, .38, 22, .16, -1.6, 5), (20, 5.6, .1, 39, 0, 1.2, 9))          # foot, half as wide, how it leans, long, how late, how its top slants, seed


def slab(frame):
    """Plates of earth that are pushed up tilted and sink back."""
    w, h = 40, 44; size = (w, h); rise = (.3, .68, .96, 1, 1, .8, .48, .2)[frame]; im = Image.new("RGBA", size); p = im.load(); by = h - 2.5
    for bx, half, lean, long, late, slant, seed in SLABS:
        up = long * max(.08, min(1, rise * (1 + late) - late * 1.4 if frame < 4 else rise - late * .5)); c, s = math.cos(lean), math.sin(lean); sunk = long - up; one = Image.new("RGBA", size); q = one.load()
        for y in range(h):
            for x in range(w):
                dx, dy = x + .5 - bx, by - (y + .5); v = dx * s + dy * c; u = dx * c - dy * s
                if v < -1 + abs(u) * .3: continue
                top = up - slant * u * .5 - 1.6 * noise(int(u * .8 + 20), seed) - 1.4; rock = v + sunk; side = half * (1 - .2 * rock / long) + .9 * (noise(int(rock / 3.5), seed, 1) - .5)
                if v > top or abs(u) > side: continue
                layer = int(rock / 3.2 + .8 * noise(int(u / 3 + 9), seed, 2)); tone = (2, 3, 3, 2, 4, 3, 2, 2, 3, 4)[layer % 10]
                if u < -side * .45: tone += 1
                elif u > side * .4: tone -= 1
                if v > top - 2.3: tone = 5 if u < side * .3 else 4          # its top catches the light
                if noise(int(u / 2.2 + 9), int(rock / 2.4), seed) < .1: tone -= 1
                q[x, y] = SOIL[max(1, min(5, tone))]
                if v < 2.5 + 1.5 * noise(x, seed) and frame < 6: q[x, y] = AMBER[1 if v < 1.2 else 0]          # the light of the crack below
        im.alpha_composite(outlined(one, SOIL[0]))
    wide = 14 * min(1, rise + .25)
    for x in range(w):          # the ground it breaks: a ragged foot
        ragged = noise(x, 4); under = p[x, h - 4][3]
        if ragged < .42: p[x, h - 1] = NONE
        if ragged < .14: p[x, h - 2] = NONE
        if under and frame < 6 and ragged > .3 and p[x, h - 2][3]: p[x, h - 2] = AMBER[2 if ragged > .65 else 1]
        if not under and abs(x + .5 - 20) < wide + 3 and ragged > .62: chip(p, size, x, h - 2 - (ragged > .85), SOIL)
    for k in range(7 if frame < 3 or frame > 5 else 0):
        a = -math.pi / 2 + (k - 3) * .42; far = (5 + frame * 5 if frame < 3 else 4 + (frame - 5) * 3) + 4 * noise(k, 2); chip(p, size, int(20 + math.cos(a) * far * 1.5), int(h - 4 + math.sin(a) * far * (.9 if frame < 3 else .4)), SOIL, k % 2 == 0)
    return im


def puffs(size, middle, blobs, t, seed, tones=DUST, grain=2):
    """Dust: puffs that drift apart, grow and get thin. blobs: (direction, how far, how big)."""
    w, h = size; im = Image.new("RGBA", size); p = im.load(); least = .34 + .5 * t * t; field = [0.0] * (w * h)
    for a, far, big in blobs:
        x, y = middle[0] + math.cos(a) * far * (.25 + .75 * t ** .6), middle[1] + math.sin(a) * far * (.25 + .75 * t ** .6) - 2.5 * t; r = big * (.6 + .6 * t ** .5)
        for py in range(max(0, int(y - r)), min(h, int(y + r) + 2)):
            for px in range(max(0, int(x - r)), min(w, int(x + r) + 2)):
                k = 1 - ((px + .5 - x) ** 2 + (py + .5 - y) ** 2) / (r * r)
                if k > 0: field[py * w + px] += k
    for y in range(h):
        for x in range(w):
            v = field[y * w + x] + (.42 + .5 * t) * (soft(x / grain, y / grain, seed + int(t * 9)) - .5) - least
            if v <= 0: continue
            light = v + .12 * (field[y * w + x] - field[min(h - 1, y + 1) * w + min(w - 1, x + 1)])
            p[x, y] = tones[0] if v < .12 else tones[3] if light > .62 else tones[2] if light > .3 else tones[1]
    return tidy(im, 3)


def dust_puff(frame):
    rnd = random.Random(3); blobs = [(-math.pi * (i + .5 + rnd.uniform(-.3, .3)) / 7, rnd.uniform(7, 12.5) * (1.1 if i in (0, 6) else .8), rnd.uniform(2.6, 4.4)) for i in range(7)]
    return puffs((30, 22), (15, 17), blobs + [(0, 0, 4.5)], frame / 5, 2)


# A rock that rolls ----------------------------------------------------------------------------------------------------------------
@functools.lru_cache(None)
def rock_form(radius, seed, corners=11, faces=11):
    rnd = random.Random(seed); edge = [(TAU * (i + rnd.uniform(-.3, .3)) / corners, radius * rnd.uniform(.8, 1.08)) for i in range(corners)]
    spots = [(0, 0, rnd.uniform(-.2, .2), rnd.uniform(-.2, .2))]
    for i in range(faces - 1): a = TAU * (i + rnd.uniform(-.3, .3)) / (faces - 1); far = radius * rnd.uniform(.4, .78); x, y = math.cos(a) * far, math.sin(a) * far; spots.append((x, y, x / radius * 1.1 + rnd.uniform(-.3, .3), y / radius * 1.1 + rnd.uniform(-.3, .3)))
    return [(math.cos(a) * r, math.sin(a) * r) for a, r in edge], spots


def rock(p, size, mx, my, radius, turn, seed, glow=.72):
    """A rough rock cut into facets. The light comes from the upper left, whatever way the rock is turned. Its edges and some of its seams glow."""
    edge, spots = rock_form(radius, seed); c, s = math.cos(turn), math.sin(turn); n = len(edge)
    for y in range(max(0, int(my - radius - 3)), min(size[1], int(my + radius + 4))):
        for x in range(max(0, int(mx - radius - 3)), min(size[0], int(mx + radius + 4))):
            dx, dy = x + .5 - mx, y + .5 - my; u, v = dx * c + dy * s, -dx * s + dy * c; inside = False; near = 1e9
            for k in range(n):
                (ax, ay), (bx, by) = edge[k], edge[(k + 1) % n]
                if (ay > v) != (by > v) and u < ax + (v - ay) * (bx - ax) / (by - ay): inside = not inside
                lx, ly = bx - ax, by - ay; q = max(0, min(1, ((u - ax) * lx + (v - ay) * ly) / (lx * lx + ly * ly))); near = min(near, math.hypot(u - ax - lx * q, v - ay - ly * q))
            if not inside:
                if near < 1: p[x, y] = EMBER[0]
                continue
            a, b, i, j = 1e9, 1e9, 0, 0
            for k, (fx, fy, _, _) in enumerate(spots):
                d = (u - fx) ** 2 + (v - fy) ** 2
                if d < a: b, j, a, i = a, i, d, k
                elif d < b: b, j = d, k
            seam = (b - a) / (2 * math.hypot(spots[i][0] - spots[j][0], spots[i][1] - spots[j][1])); nx, ny = spots[i][2] * c - spots[i][3] * s, spots[i][2] * s + spots[i][3] * c
            shade = -(nx * .62 + ny * .78); tone = max(1, min(5, int(3.1 + shade * 2.6))); lit = -(dx * .62 + dy * .78) > radius * .12; hot = noise(int(math.atan2(v, u) * 5 + 40), seed) < glow
            if near < 1.25 and hot: colour = EMBER[3] if lit else EMBER[1]
            elif near < 2.4 and hot and lit: colour = EMBER[2] if radius > 8 else STONE[tone]
            elif seam < .55: colour = (EMBER[2] if seam < .3 or lit else EMBER[1]) if noise(min(i, j), max(i, j), seed) < .4 else STONE[max(1, tone - 1)]
            else: colour = STONE[tone if noise(int(u / 2 + 30), int(v / 2 + 30), seed) > .12 else max(1, tone - 1)]
            p[x, y] = colour


def boulder(frame):
    """Rolls to the right: one turn in eight pictures. Crumbs and sparks fly where it touches the ground."""
    size = (40, 40); im = Image.new("RGBA", size); p = im.load(); hop = (0, 1, 2, 1, 0, 1, 2, 1)[frame]
    rock(p, size, 21, 19.5 - hop, 13.6, TAU * frame / 8, 6)
    for k in range(5):
        age = (frame + k * 3) % 4; x = 13 - age * 3 - 2 * k % 5; y = 35 - (2, 5, 6, 4)[age] - k % 2 * 2
        if (k + frame) % 2 == 0: chip(p, size, x, y, STONE, k % 2 == 0)
        else: put(p, size, x, y, EMBER[2], True); put(p, size, x - 1, y, EMBER[1], True)
    for k in range(4 if hop == 0 else 2): x = 17 + k * 3 + int(2 * noise(k, frame)); put(p, size, x, 36, EMBER[3 if k % 2 else 2], True); put(p, size, x, 37, EMBER[0], True); put(p, size, x + 1, 37, STONE[1], True)
    return tidy(im)


@functools.lru_cache(None)
def trail_lines(seed):
    rnd = random.Random(seed); lines = []
    for side in (-1, 1):
        x, y = -22.0, side * rnd.uniform(5, 8); line = [(x, y)]
        while x < 21: x += rnd.uniform(3, 6); y = side * rnd.uniform(4.5, 9.5); line.append((x, y))
        lines.append((line, 1.5))
        for a, b in zip(line[1:-1:2], line[2::2]):
            if rnd.random() < .75: lines.append(([a, (a[0] + rnd.uniform(-3, 3), a[1] - side * rnd.uniform(4, 8))], .7))          # into the track
            if rnd.random() < .5: lines.append(([b, (b[0] + rnd.uniform(-4, 4), b[1] + side * rnd.uniform(3, 6))], .6))
    stones = [(rnd.uniform(-21, 21), rnd.uniform(-10, 10), rnd.random(), i) for i in range(22)]
    return lines, stones


def rock_trail(frame):
    """The ground a rock broke on its way: two torn edges, cracks across and gravel. It glows at first, then it wears away."""
    w, h = 48, 35; size = (w, h); lines, stones = trail_lines(5); f = Field(w, h); mx, my = w / 2, h / 2; shown = (.7, 1, 1, 1, .8, .55, .3)[frame]; n = 0
    for line, thick in lines:
        t = 0
        for a, b in zip(line, line[1:]):
            n += 1
            if noise(n, 8) > shown: continue
            f.line((mx + a[0], my + a[1] * FLAT), (mx + b[0], my + b[1] * FLAT), thick * (1 if frame < 4 else .7), thick * .45, t, t + 9); t += 9
    im = Image.new("RGBA", size); p = im.load()
    for y in range(h):
        for x in range(w):
            i = y * w + x; d = f.d[i]
            if d > 0: continue
            deep = d + f.r[i] < f.r[i] - .55
            p[x, y] = (AMBER[(3, 2, 1, 0)[frame]] if deep and frame < 4 and noise(x // 2, y, frame) < (.9, .8, .6, .35)[frame] else SOIL[0]) if frame < 5 else SOIL[1] if noise(x, y, 2) < .7 else NONE
    for x, y, kind, i in stones:
        if kind > shown + (.1 if frame else -.2): continue
        px, py = int(mx + x), int(my + y * FLAT) - (2 if frame == 0 and i % 2 else 0)
        if kind < .3: chip(p, size, px, py, STONE if i % 3 else SOIL, True); put(p, size, px, py - 1, STONE[5] if i % 3 else SOIL[5], True)
        else: chip(p, size, px, py, STONE if i % 2 else SOIL)
        if frame < 2 and i % 4 == 0: put(p, size, px - 1, py + 1, EMBER[2], True)
    return tidy(im)


def rubble(frame):
    """Splinters of rock fly from a hit."""
    w, h = 36, 30; size = (w, h); rnd = random.Random(12); t = (.1, .3, .5, .7, .88, 1.04)[frame]; im = Image.new("RGBA", size); p = im.load(); mx, my = 18, 18
    for i in range(11):
        a = TAU * (i + rnd.uniform(-.3, .3)) / 11; speed = rnd.uniform(11, 19); up = rnd.uniform(6, 15); big = rnd.uniform(2.8, 5.2) * (1 - .55 * t); spin = rnd.uniform(-5, 5); kind = rnd.random()
        x, y = mx + math.cos(a) * speed * t, my + math.sin(a) * speed * .5 * t - up * t + 15 * t * t; turn = a + spin * t; c, s = math.cos(turn), math.sin(turn)
        if frame == 5 and kind < .4: continue
        one = Image.new("RGBA", size); q = one.load()
        for py in range(max(0, int(y - big - 1)), min(h, int(y + big + 2))):
            for px in range(max(0, int(x - big - 1)), min(w, int(x + big + 2))):
                dx, dy = px + .5 - x, py + .5 - y; u, v = dx * c + dy * s, -dx * s + dy * c
                if -big <= u <= big and abs(v) <= big * .62 * (1 - (u + big) / (2 * big)) + .35: q[px, py] = STONE[5 if dy < -big * .3 else 4 if dy < 0 or v < 0 else 2]
        im.alpha_composite(outlined(one, EMBER[0] if kind < .35 and frame < 3 else STONE[0]))
        if frame in (1, 2, 3) and i % 2: put(p, size, int(x - math.cos(a) * (big + 2)), int(y - math.sin(a) * (big + 1) + 1), EMBER[2], True); put(p, size, int(x - math.cos(a) * (big + 3)), int(y - math.sin(a) * (big + 2) + 1), EMBER[1], True)
    if frame < 2:          # the flash of the hit
        reach = (8.5, 5)[frame]
        for y in range(h):
            for x in range(w):
                dx, dy = abs(x + .5 - mx), abs(y + .5 - my) / .8; v = reach * (1 - min(dx, dy) * .75) - max(dx, dy); far = math.hypot(dx, dy)
                if v > 2 or far < reach * .3: p[x, y] = EMBER[4]
                elif v > .8 or far < reach * .45: p[x, y] = EMBER[3]
                elif v > -.2 and frame == 0: p[x, y] = EMBER[1]
    if frame >= 2:
        blobs = [(TAU * i / 5 + .4, 9, 2.6) for i in range(5)]; dust = puffs(size, (mx, my + 2), blobs, (frame - 1) / 4.4, 6); dust.alpha_composite(im); im = dust
    return tidy(im)


# The jungle -----------------------------------------------------------------------------------------------------------------------
def leaf(p, size, x, y, turn, long, tones, flat=1.0, lift=0, veins=True):
    """A broad leaf that grows from x, y along `turn`: line, shade, body, light, rib. `lift` makes it lighter."""
    c, s = math.cos(turn), math.sin(turn); broad = long * .37
    for py in range(max(0, int(y - long)), min(size[1], int(y + long) + 1)):
        for px in range(max(0, int(x - long)), min(size[0], int(x + long) + 1)):
            dx, dy = px + .5 - x, (py + .5 - y) / flat; u, v = dx * c + dy * s, -dx * s + dy * c; q = u / long
            if not 0 <= q <= 1: continue
            half = broad * min(1, q * 4.5) ** .6 * (1 - q) ** .5 * (1 + .1 * math.sin(q * 15)); off = abs(v)
            if off > half + .1: continue
            if off > half - .85 or q > .95: tone = 0
            elif off < .55 and q < .82: tone = 4 if long >= 6 else 3
            else:
                tone = 3 if v < 0 else 2
                if veins and long >= 7 and int(u * .9 + off * .9) % 3 == 0 and off > 1: tone -= 1
                if v > half * .5: tone = min(tone, 1 if long >= 6 else 2)
            if tone and lift: tone = min(4, tone + lift)
            p[px, py] = tones[tone]


def blossom_at(p, size, x, y, r, turn, tones, flat=1.0, petals=5):
    """Petals around a yellow heart: line, body, light, tip, heart."""
    for py in range(max(0, int(y - r * 2.2)), min(size[1], int(y + r * 2.2) + 2)):
        for px in range(max(0, int(x - r * 2.2)), min(size[0], int(x + r * 2.2) + 2)):
            dx, dy = px + .5 - x, (py + .5 - y) / flat; far = math.hypot(dx, dy); best = None
            for k in range(petals):
                a = turn + TAU * k / petals; c, s = math.cos(a), math.sin(a); u, v = dx * c + dy * s - r * 1.02, -dx * s + dy * c; e = (u / r) ** 2 + (v / (r * .68)) ** 2
                if e < 1 and (best is None or e < best[0]): best = (e, u, k)
            if far < r * .42: p[px, py] = tones[4]
            elif best: e, u, k = best; p[px, py] = tones[0] if e > .74 and r > 1.7 and (dy > 0 or r > 2.6) else tones[3] if u > r * .3 and e < .6 and r > 2 else tones[2] if (dy < 0 or k % 2) else tones[1]


@functools.lru_cache(None)
def jungle_wood(radius, count, goals, seed, lush=1.0):
    """Creepers that wind outwards from the middle, the leaves on them and the blossoms."""
    rng = random.Random(seed); wood = Wood(); wood.add(0, 0, -1, 0)
    for i in range(count): a = TAU * (i + .2 + .6 * rng.random()) / count; wood.add(math.cos(a) * radius * .06, math.sin(a) * radius * .06, 0, group=i)
    points = []; tries = 0
    while len(points) < goals and tries < 9000:
        tries += 1; a = TAU * rng.random(); far = radius * math.sqrt(rng.uniform(.08, 1)) * (.9 + .1 * math.sin(a * 3 + seed)); x, y = math.cos(a) * far, math.sin(a) * far
        if all(math.hypot(x - u, y - v) > radius * .11 for u, v in points): points.append((x, y))
    colonise(wood, points, max(2.0, radius * .036), radius * .42, max(2.4, radius * .055), 1.0, radius * .085)
    relaxed(wood, 2); n = wood.tips(); most = max(n[1:]); r = [.45 + 1.25 * ((v - 1) / max(1, most - 1)) ** .55 * min(1, radius / 60) for v in n]
    leaves, flowers, curls = [], [], []; far = max(wood.t)
    for i in range(count + 1, len(wood.x)):
        u = wood.up[i]; along = math.atan2(wood.y[i] - wood.y[u], wood.x[i] - wood.x[u]); out = wood.t[i] / far
        if rng.random() < (.5 if n[i] <= 5 else .3) * lush * (.45 if out < .28 else 1):
            side = 1 if i % 2 else -1; long = rng.uniform(8.5, 15) * (1 - .25 * out) * min(1, radius / 50 + .25)
            leaves.append((wood.x[i], wood.y[i], along + side * rng.uniform(.7, 1.5), long, rng.choice((0, 0, 1, 1, 2)), wood.t[i], i))
            if rng.random() < .3 * lush: leaves.append((wood.x[i], wood.y[i], along - side * rng.uniform(.8, 1.4), long * rng.uniform(.5, .8), rng.choice((0, 1, 2)), wood.t[i], i + 5000))
        if not wood.kids[i]:
            leaves.append((wood.x[i], wood.y[i], along + rng.uniform(-.4, .4), rng.uniform(5, 8) * min(1, radius / 50 + .25), rng.choice((0, 2)), wood.t[i], i + 9000))
            if rng.random() < .55 * lush: flowers.append((wood.x[i] + rng.uniform(-3, 3), wood.y[i] + rng.uniform(-3, 3), rng.uniform(2.5, 3.3) if rng.random() < .45 else rng.uniform(1.5, 2), rng.random() < .5, wood.t[i], rng.uniform(0, TAU), i))
        elif rng.random() < .04 * lush: flowers.append((wood.x[i] + rng.uniform(-5, 5), wood.y[i] + rng.uniform(-5, 5), rng.uniform(1.4, 2.4), rng.random() < .35, wood.t[i], rng.uniform(0, TAU), i))
    return wood, r, leaves, flowers


def jungle_web(frame, size=(190, 136), radius=88, count=7, goals=125, seed=26, lush=1.0):
    """0 to 4 the creepers spread and put out leaves, 5 to 7 the blossoms open in a wave, 8 and 9 it withers into petals."""
    wood, r, leaves, flowers = jungle_wood(radius, count, goals, seed, lush); w, h = size; mx, my = w / 2, h / 2; far = max(wood.t)
    grown = far * (.2, .4, .6, .82, 1.04)[frame] if frame < 5 else 1e9; pulse = far * (.25, .6, .96)[frame - 5] if 5 <= frame < 8 else None; band = far * .3; f = Field(w, h)
    for i in range(1, len(wood.x)):
        u = wood.up[i]; f.line((mx + wood.x[u], my + wood.y[u] * FLAT), (mx + wood.x[i], my + wood.y[i] * FLAT), r[u], r[i], wood.t[u], wood.t[i], grown=grown)
    im = Image.new("RGBA", size); p = im.load()
    for y in range(h):
        for x in range(w):
            i = y * w + x; d = f.d[i]
            if d > 1: continue
            rr = f.r[i]; inside = d + rr
            if d > 0:
                if rr < .9 or frame >= 8: continue
                tone = 0
            else: tone = 3 if inside <= rr - 1.1 else 1 if rr < .8 and noise(x // 2, y // 2, 4) < .45 else 2
            if frame < 5 and f.t[i] > grown - 6 and d <= 0: tone = 4
            if frame == 8 and noise(x // 2, y // 2, 31) > .55: continue
            if frame == 9: continue
            p[x, y] = VINE[tone]
    for x, y, turn, long, kind, t, i in sorted(leaves, key=lambda l: l[1]):
        if t > grown - 5: continue
        young = min(1, .45 + (grown - t) / (far * .3)); lift = 1 if pulse is not None and pulse - band < t <= pulse and i % 2 == 0 else 0
        if frame == 8 and noise(i, 40) < .45: continue
        if frame == 9:
            if noise(i, 40) < .86: continue
            long *= .6
        leaf(p, size, mx + x, my + y * FLAT, turn, long * young * (.8 if frame == 8 else 1), LEAVES[kind], FLAT, lift)
    for x, y, big, red, t, turn, i in flowers:
        if t > grown - far * .16: continue
        px, py = mx + x, my + y * FLAT; tones = RED if red else PINK; open_ = pulse is not None and pulse - band < t <= pulse
        if frame >= 8:          # petals drift up
            for k in range(3 if big > 2.4 else 2):
                if noise(i, k, frame) < (.75, .5)[frame - 8]:
                    qx, qy = int(px + (noise(i, k, 2) - .5) * 14), int(py - (4, 9)[frame - 8] - noise(i, k, 3) * 7); put(p, size, qx, qy, tones[2], True); put(p, size, qx + 1, qy, tones[1], True)
                    if k == 0: put(p, size, qx, qy - 1, tones[3], True)
            continue
        size_ = big * min(1, radius / 60 + .1) * (.7 if frame < 5 and t > grown - far * .34 else 1) * (1.22 if open_ else 1)
        blossom_at(p, size, px, py, size_, turn + frame * .2, tones, FLAT + .08)
        if open_ and big > 2.2 and i % 2: spark(p, size, int(px), int(py) - 1, True, tones[3])
    if pulse is not None:          # pollen where the wave runs
        for i in range(1, len(wood.x)):
            if abs(wood.t[i] - pulse + band * .3) < 4 and noise(i, frame, 5) < .2: spark(p, size, int(mx + wood.x[i]), int(my + wood.y[i] * FLAT) - 3 - int(4 * noise(i, 7)), False, PINK[3])
    return tidy(im)


# hinge of the head, where it looks (0 right, then clockwise), how wide its jaws are open, how big it is
SNAP = (((20, 50), -1.5, 0, .5), ((19, 42), -1.4, 0, .74), ((16, 31), -1.1, .1, .95), ((12, 21), -.72, 1.25, 1), ((14, 20), .2, 1.45, 1), ((17.5, 21), .62, 0, 1.04), ((16, 20.5), .42, .3, 1), ((18, 40), -1.2, 0, .78), ((20, 50), -1.5, 0, .5))


def snapper(frame, pose=None, foot=None):
    """A plant that eats meat: 0 to 3 it shoots out of the ground and opens its jaws, 4 it lunges, 5 it bites, 6 it holds, 7 and 8 it sinks."""
    w, h = 40, 56; size = (w, h); (hx, hy), look, gape, big = pose or SNAP[frame]; bx, by = foot or (20, h - 1.5); im = Image.new("RGBA", size); p = im.load()
    grown = (by - hy) / 34
    for turn, long, kind in ((-2.72, 13, 0), (-.5, 12, 1), (-2.1, 8.5, 2), (-1.02, 7.5, 0)):          # leaves at its foot
        leaf(p, size, bx, by - 1, turn, long * min(1, .35 + grown * .8), LEAVES[kind], 1.0)
    f = Field(w, h); bow = (hx - bx) * .5 + 5 * grown * (1 if frame != 5 else .5); line = smooth([(bx, by), (bx + bow * .9, lerp(by, hy, .38)), (bx + bow * .3 + (hx - bx) * .6, lerp(by, hy, .78)), (hx, hy)], 10); n = len(line) - 1
    for i in range(n): f.line(line[i], line[i + 1], 2.5 - .7 * i / n, 2.5 - .7 * (i + 1) / n, i * 3, i * 3 + 3, fine=.4)
    for y in range(h):
        for x in range(w):
            i = y * w + x; d = f.d[i]
            if d > 1: continue
            lit = f.d[max(0, i - 1)] > 0 or f.d[max(0, i - w - 1)] > 0; dark = f.d[min(w * h - 1, i + 1)] > 0
            p[x, y] = VINE[0] if d > 0 else VINE[4] if lit and int(f.t[i] / 5) % 2 else VINE[3] if lit else VINE[1] if dark else VINE[2]
    for i in range(4, n - 3, 7):          # thorns
        side = 1 if i // 7 % 2 else -1; ax, ay = line[i + 1][0] - line[i - 1][0], line[i + 1][1] - line[i - 1][1]; l = math.hypot(ax, ay) or 1
        for q in (2.4, 3.4): put(p, size, int(line[i][0] - ay / l * side * q), int(line[i][1] + ax / l * side * q - (q - 2.4)), VINE[4] if q > 3 else VINE[0], True)
    head = Image.new("RGBA", size); q = head.load(); long = 17.5 * big; fat = 6.6 * big; teeth = 1.2 + 2 * min(1, gape * 2)
    for y in range(h):
        for x in range(w):
            dx, dy = x + .5 - hx, y + .5 - hy; far = math.hypot(dx, dy)
            if far > long * 1.2: continue
            colour = None; a0 = dx * math.cos(look) + dy * math.sin(look); b0 = -dx * math.sin(look) + dy * math.cos(look); between = abs(math.atan2(b0, a0))
            if gape > .2 and between < gape / 2 and far < long * .66: colour = LIP[0] if far < long * .3 else LIP[1] if far < long * .5 or int(between * 9) % 2 else LIP[2]          # its throat
            for k in (-1, 1):
                turn = look + k * gape / 2; a = dx * math.cos(turn) + dy * math.sin(turn); b = (-dx * math.sin(turn) + dy * math.cos(turn)) * k; s = a / long
                if not -.15 <= s <= 1.06: continue
                half = fat * max(0, 1 - ((s - .42) / .64) ** 2) ** .5
                if 0 <= b <= half:
                    part = b / max(half, .1)
                    if b < 1.5 and s > .1: colour = LIP[3] if k < 0 and s > .3 and b < .8 else LIP[2] if k < 0 else LIP[1]
                    elif noise(int(a / 2.6 + 20), int(b / 2.2), k + 3) < .2 and part < .85 and big > .7: colour = LEAVES[2][4] if k < 0 else LEAVES[2][3]          # spots
                    else: colour = LEAVES[0][(4 if part > .72 else 3 if part > .4 else 2) if k < 0 else (2 if part < .45 else 1)]
                elif b < 0 and .2 < s < 1 and big > .7:
                    tip = teeth * (1 - abs((a / (3.3 * big) + (.5 if k > 0 else 0)) % 1 - .5) * 2)
                    if -b < tip: colour = TOOTH
            if colour: q[x, y] = colour
    im.alpha_composite(outlined(head, LEAVES[0][0]))
    for i in range(-6, 7):          # the ground it breaks
        if abs(i) > 6 * min(1, .5 + grown): continue
        put(p, size, int(bx) + i, int(by) + 1, SOIL[0] if abs(i) > 2 or i % 2 else SOIL[2], True)
        if i % 2 and abs(i) < 5: put(p, size, int(bx) + i, int(by), SOIL[1] if noise(i, 2) < .5 else VINE[0], True)
    if frame == 5 and not pose:          # the snap
        tx, ty = hx + math.cos(look) * long, hy + math.sin(look) * long
        for k in range(6): a = look + (k - 2.5) * .5; far = 4 + 2.5 * (k % 2); spark(p, size, int(tx + math.cos(a) * far), int(ty + math.sin(a) * far), k % 2 == 0, PINK[2])
        for k in (-1, 1):
            for g in range(5): a = look + k * (1.25 + g * .12); put(p, size, int(hx + math.cos(a) * (long * .78 + g * .3)), int(hy + math.sin(a) * (long * .78 + g * .3)), WHITE if g < 3 else PINK[3], True)
    if frame in (0, 1, 7, 8) and not pose:
        for k in range(5): a = -math.pi / 2 + (k - 2) * .55; far = 5 + (frame % 7) * 4 + 3 * noise(k, 3); chip(p, size, int(bx + math.cos(a) * far * 1.3), int(h - 4 + math.sin(a) * far * .8), SOIL, k % 2 == 0)
    return tidy(im)


def blossom(frame):
    """A blossom that drifts and turns."""
    im = Image.new("RGBA", (14, 14)); blossom_at(im.load(), (14, 14), 7, 7, 3.05, TAU * frame / 20 + .3, PINK, (.94, .82, .94, .82)[frame]); return im


def pictures():
    """name: (cells, directions, pictures per second, loops, varied)"""
    return {
        "quake_web": ([quake_web(i) for i in range(9)], 1, 12), "slab": ([slab(i) for i in range(8)], 1, 14), "dust_puff": ([dust_puff(i) for i in range(6)], 1, 12),
        "boulder": ([boulder(i) for i in range(8)], 1, 14, True), "rubble": ([rubble(i) for i in range(6)], 1, 13),
        "jungle_web": ([jungle_web(i) for i in range(10)], 1, 11), "snapper": ([snapper(i) for i in range(9)], 1, 13), "blossom": ([blossom(i) for i in range(4)], 1, 9, True),
    }


def icons():
    """For cards and lists, at most 50 pixels wide and high."""
    quake = Image.new("RGBA", (48, 50)); quake.alpha_composite(quake_web(5, (48, 30), 23, 14, 5, 4.6), (0, 20)); quake.alpha_composite(slab(5), (4, -6))
    fall = Image.new("RGBA", (48, 46)); fall.alpha_composite(rock_trail(1), (0, 11)); fall.alpha_composite(boulder(0), (5, 0))
    rage = Image.new("RGBA", (48, 50)); rage.alpha_composite(jungle_web(6, (48, 32), 22, 5, 14, 9, 1.2), (0, 18)); rage.alpha_composite(snapper(4, ((17, 23), .1, 1.4, .92), (22, 47)), (2, -3))
    blossom_at(rage.load(), rage.size, 8, 41, 2.7, .4, PINK); blossom_at(rage.load(), rage.size, 41, 43, 2.3, 1, RED)
    return {"GROUND+GROUND": quake, "ROCK+ROCK": fall, "GRASS+GRASS": rage}
