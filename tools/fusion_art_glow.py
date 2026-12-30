"""More pictures of fused attacks for fusion_art.py: the all-seeing eye, the star shower, the thousand fists and the raw power.

All of them are drawn by this file, nothing comes from the games. Lids, lashes, tails and manes are strands that get thin towards
their ends, the rings of the mind are the lines of equal height of a bent field, flames and shock waves are noise that is cut off at
certain values. What turns with its direction is drawn as a turned shape, not as turned pixels."""
import functools, math, pathlib, random, sys
from PIL import Image

sys.dont_write_bytecode = True
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from fusion_art import lerp, noise, ramp
from fusion_art_tree import Field, put, spark, tidy
from fusion_art_spirits import glaze, soft, stroke, veil

TAU = math.tau
NONE = (0, 0, 0, 0)
WHITE = (255, 255, 255, 255)
FLAT = .72           # the ground is seen from above at an angle: this much as high as wide
# From the line around it to the core.
PSY = ramp("3c0c50 8a1c8c d840b0 ff78c8 ffb8e4 fff0fa")
FAE = ramp("8c3070 e060a8 ff9cd0 ffd0ea fff4ee")
STAR = ramp("b06a1c ffc040 ffe888 fffbdc")
CHI = ramp("5c1010 b02818 f05820 ff9838 ffd470 fff6cc")
PALE = ramp("785828 c09850 e8cc8c fff0c4 fffdf0")


def clamp(v, a=0.0, b=1.0): return a if v < a else b if v > b else v
def turned(x, y, a, ox=0.0, oy=0.0): c, s = math.cos(a), math.sin(a); return ox + (x - ox) * c - (y - oy) * s, oy + (x - ox) * s + (y - oy) * c


def loopy(x, y, seed, px=0, py=0):
    """Noise without steps that repeats after px and py."""
    i, j = math.floor(x), math.floor(y); u, v = x - i, y - j; u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v)
    def n(a, b): return noise(a % px if px else a, b % py if py else b, seed)
    return lerp(lerp(n(i, j), n(i + 1, j), u), lerp(n(i, j + 1), n(i + 1, j + 1), u), v)


def around(a, lobes, seed): return loopy(a / TAU * lobes, 0, seed, lobes)


def crumble(im, step, light, hot=WHITE, seed=31):
    """What is left of a picture when it breaks up into points of light. step 1 or 2."""
    p = im.load(); w, h = im.size
    for y in range(h):
        for x in range(w):
            if not p[x, y][3]: continue
            keep = noise(x, y, seed)
            if step == 1: p[x, y] = NONE if keep > .5 else hot if keep < .08 else p[x, y]
            else: p[x, y] = NONE if keep > .12 else hot if keep < .04 else light
    return im


def star_ray(dx, dy, long, sharp=3.2):
    """A star with four rays: how deep a point lies inside it, below 0 outside."""
    a, b = abs(dx), abs(dy); return long - max(a, b) - min(a, b) * sharp


def torn_ring(p, size, cx, cy, radius, thick, tones, seed, hold=.6, lobes=9, flat=1.0, force=True):
    """A ring that is torn into arcs with thin ends. tones: edge, body, core."""
    w, h = size
    for y in range(max(0, int(cy - radius * flat - thick - 2)), min(h, int(cy + radius * flat + thick + 3))):
        for x in range(max(0, int(cx - radius - thick - 2)), min(w, int(cx + radius + thick + 3))):
            dx, dy = x + .5 - cx, (y + .5 - cy) / flat; r = math.hypot(dx, dy); th = thick * clamp((hold - around(math.atan2(dy, dx), lobes, seed)) * 5)
            d = abs(r - radius)
            if th > .3 and d < th: put(p, size, x, y, tones[2] if d < th * .3 and th > 1.2 else tones[1] if d < th - .8 or th < 1 else tones[0], force)


# All-Seeing -----------------------------------------------------------------------------------------------------------------------
LID, LASH = 1, 2


def third_eye(frame, k=1.0):
    """A huge eye of light. Its white is left open, the ground shows through it."""
    w, h = round(84 * k), round(64 * k); size = (w, h); cx, cy = w / 2, h * .55; wide = (.1, .42, .78, 1, 1, 1, 1, 1, .6, .16)[frame]; gaze = (0, 0, 0, 0, -3.4, 0, 3.4, 0, 0, 0)[frame] * k
    hw = 30 * k; top, low = 17 * k * wide, 10.5 * k * wide; thin = max(k, .62)
    def up(x): u = clamp((x - cx) / hw, -1, 1); return cy - top * (1 - u * u) ** .75
    def lo(x): u = clamp((x - cx) / hw, -1, 1); return cy + low * (1 - u * u) ** .9
    f = Field(w, h); n = int(hw * 4)
    for i in range(n + 1):
        u = -1 + 2 * i / n; x = cx + u * hw; r = (.4 + 1.5 * (1 - u * u) ** .6) * thin; f.stamp(x, up(x), r, 50, 2, LID); f.stamp(x, lo(x), .35 + (r - .35) * .55, 50, 1, LID)
    for side in (-1, 1): stroke(f, [(cx + side * hw, cy), (cx + side * (hw + 3.5 * k), cy + .6 * k), (cx + side * (hw + 7 * k), cy - 1.2 * k * wide)], [.6 * thin, .5 * thin, .3], 2, LID)
    count = 9 if k > .7 else 7
    for j in range(count):          # lashes of light, the ones in the middle are the longest
        u = -.9 + 1.8 * j / (count - 1); x = cx + u * hw; y = up(x); a = -math.pi / 2 + u * 1.05; long = (7.5 + 5.5 * (1 - abs(u)) + 1.6 * math.sin(frame * 1.9 + j * 2.4) * (3 < frame < 8)) * k * (.25 + .75 * wide)
        stroke(f, [(x, y), (x + math.cos(a) * long * .5 + u * 1.5 * k, y + math.sin(a) * long * .5), (x + math.cos(a + u * .5) * long, y + math.sin(a + u * .5) * long)], [1.05 * thin, .75 * thin, .3], 3, LASH)
    for j in range(5 if wide > .5 else 0):
        u = -.7 + 1.4 * j / 4; x = cx + u * hw; y = lo(x); a = math.pi / 2 - u * .9; long = (3.5 + 2 * (1 - abs(u))) * k
        stroke(f, [(x, y), (x + math.cos(a) * long, y + math.sin(a) * long)], [.7 * thin, .3], 3, LASH)
    im = Image.new("RGBA", size); p = im.load(); radius = 11.5 * k; fibres = 30 if k > .7 else 16
    for y in range(h):          # the iris: fibres of light around a dark pupil
        for x in range(w):
            if not up(x + .5) + .4 < y + .5 < lo(x + .5) - .2 or abs(x + .5 - cx) > hw: continue
            dx, dy = x + .5 - cx - gaze, y + .5 - cy + .5 * k; r = math.hypot(dx, dy)
            if r > radius + 1: continue
            a = math.atan2(dy, dx); b = int((a / TAU + .5) * fibres); v = noise(b, 3 + (frame % 2 if 3 < frame < 8 else 0)); reach = radius * (.62 + .38 * noise(b, 7))
            if r < 3.3 * k: c = PSY[0]
            elif r < 4.7 * k: c = WHITE
            elif r > radius: c = veil(PSY[1], 170)
            elif r > radius - 1.3 * thin: c = PSY[2]
            elif r > reach: c = PSY[1] if v < .5 else None
            else: c = PSY[5] if v < .2 else PSY[4] if v < .45 else PSY[3] if v < .78 else None
            if c: p[x, y] = c
    if wide > .5:
        for i, j in ((-2, -2), (-1, -2), (-2, -1)) if k > .7 else ((-1, -1),): put(p, size, int(cx + gaze) + i, int(cy - .5 * k) + j, WHITE, True)
    glaze(p, f, {LID: (PSY[0], PSY[1], PSY[2], PSY[4], PSY[5]), LASH: (veil(PSY[1], 170), PSY[2], PSY[3], PSY[4], PSY[5])}, (LASH,))
    if wide < .2: torn_ring(p, size, cx, cy, 3 * k, 2.4 * k, (PSY[3], PSY[5], WHITE), 4, 2)
    for i in range(round(9 * k) if 3 < frame < 8 else round(5 * k) if frame in (3, 8) else 0):          # it shimmers
        a = TAU * noise(i, frame, 21); far = .75 + .5 * noise(i, frame, 22); x, y = int(cx + math.cos(a) * hw * far), int(cy - 3 * k + math.sin(a) * 22 * k * far)
        if 1 < x < w - 2 and 1 < y < h - 2 and not p[x, y][3]: spark(p, size, x, y, i % 3 == 0, PSY[3])
    return tidy(im)


SIGNS = tuple(tuple((x - 2, y - 2) for y, row in enumerate(text.split("/")) for x, c in enumerate(row) if c == "#") for text in (
    "..#../.#.#./#.#.#/.#.#./..#..", "#...#/.#.#./..#../..#../..#..", ".###./#...#/#.#.#/#...#/.###.", "..#../..#../#####/..#../.#.#.", "..#../.#.#./.#.#./#...#/#####",
    ".###./#..../#.##./#..#./.##..", "#.#.#/#.#.#/.###./..#../..#..", "###../..#../.###./..#../..###", ".#.#./#####/.#.#./#####/.#.#.", "#####/.#.#./..#../.#.#./#####"))


@functools.lru_cache(None)
def mind_field(w, h, radius, seed):
    """Rings around the middle that are pushed and pulled by a handful of poles, like lines of equal height."""
    rng = random.Random(seed); mx, my = w / 2, h / 2; poles = []
    for i in range(7): a = TAU * (i + rng.random() * .6) / 7; far = radius * rng.uniform(.42, .86); poles.append((math.cos(a) * far, math.sin(a) * far, rng.choice((-1, 1)) * radius * rng.uniform(.1, .17), radius * rng.uniform(.13, .2)))
    def high(x, y):
        dx, dy = x - mx, (y - my) / FLAT; v = math.hypot(dx, dy) + radius * .09 * (soft(dx / radius * 3.3 + 9, dy / radius * 3.3 + 9, seed) - .5)
        for px, py, amp, s in poles: v += amp * math.exp(-((dx - px) ** 2 + (dy - py) ** 2) / (s * s))
        return v
    phi = [high(x + .5, y + .5) for y in range(h + 1) for x in range(w + 1)]; space = radius / 9.6; signs = []
    for level, count in ((4.5, 7), (7.5, 11)):          # signs stand between two rings
        for j in range(count):
            a = TAU * (j + .5 * rng.random() + level) / count; r = 2.0
            while r < radius * 1.3 and high(mx + math.cos(a) * r, my + math.sin(a) * r * FLAT) < level * space: r += .5
            x, y = mx + math.cos(a) * r, my + math.sin(a) * r * FLAT
            if 4 < x < w - 4 and 4 < y < h - 4 and r < radius * 1.2: signs.append((int(x), int(y), rng.randrange(len(SIGNS)), level * space))
    lines = []          # lines of force: they cross the rings at right angles
    for j in range(18):
        a = TAU * (j + .5) / 18; x, y = mx + math.cos(a) * space * 1.6, my + math.sin(a) * space * 1.6 * FLAT; n = 0
        while 2 < x < w - 2 and 2 < y < h - 2 and n < 400:
            i = int(y) * (w + 1) + int(x); v = phi[i]; gx, gy = phi[i + 1] - v, phi[i + w + 1] - v; g = math.hypot(gx, gy) or 1
            if v > radius * .97: break
            if n % 7 < 4 and j % 2 or n % 9 < 2: lines.append((int(x), int(y), v, j))
            x += gx / g * .7; y += gy / g * .7; n += 1
    return phi, space, signs, lines


def mind_web(frame, size=(176, 126), radius=85, seed=8):
    w, h = size; phi, space, signs, lines = mind_field(w, h, radius, seed); mx, my = w / 2, h / 2; im = Image.new("RGBA", size); p = im.load()
    grown = radius * (.3, .56, .82, 1.06)[frame] if frame < 4 else 1e9; pulse = radius * (.12, .38, .64, .9)[frame - 4] if 4 <= frame < 8 else None; band = space * 1.7
    for y in range(h):
        for x in range(w):
            i = y * (w + 1) + x; v = phi[i]
            if v > min(grown, radius * 1.02): continue
            g = math.hypot(phi[i + 1] - v, phi[i + w + 1] - v) or 1; n = round(v / space)
            if n < 1: continue
            d = abs(v - n * space) / g; a = math.atan2(y + .5 - my, x + .5 - mx)
            hold = clamp(((.7 if n % 3 == 0 else .8) - around(a + n * 1.3, 5 + n * 2, seed + n)) * 5); r = (1.75 if n % 3 == 0 else .62) * hold * min(1, .5 + (grown - v) * .08)
            if r < .3 or d > r + (.9 if r > 1.2 else 0): continue
            tone = 0 if d > r else 4 if d < r - 1.15 else 3 if d < r - .5 or r < .7 and noise(x // 2, y // 2, 4) < .45 else 2
            if frame < 4 and v > grown - space * .9 and tone: tone = 5
            if pulse is not None and pulse - band < v <= pulse and tone: tone = min(5, tone + (2 if v > pulse - band * .5 else 1))
            p[x, y] = veil(PSY[0], 170) if tone == 0 else WHITE if tone == 5 else PSY[tone]
    for x, y, v, j in lines:
        if v < grown and not p[x, y][3]: p[x, y] = WHITE if frame < 4 and v > grown - space * .9 or pulse is not None and pulse - band * .5 < v <= pulse else PSY[2] if j % 2 else veil(PSY[3], 170)
    for j, (x, y, kind, at) in enumerate(signs):
        if at > grown - 2: continue
        lit = pulse is not None and pulse - band < at <= pulse + 2; c = WHITE if lit or frame < 4 and at > grown - space * 2 else PSY[4] if (j + frame) % 3 == 0 else PSY[3]
        for i, k in SIGNS[kind]: put(p, size, x + i, y + k, c, True)
        if lit: spark(p, size, x, y - 5, j % 2 == 0, PSY[3])
    if frame >= 8:
        crumble(im, frame - 7, PSY[4])
        for j, (x, y, kind, at) in enumerate(signs):
            if noise(j, frame, 12) < (.5, .3)[frame - 8]: spark(p, size, x, y - (3, 7)[frame - 8] - int(4 * noise(j, 3)), j % 3 == 0, PSY[3])
        return im
    return tidy(im)


def mind_burst(frame):
    """A wink: a star of four rays, and a ring that is torn as it widens."""
    side = 36; size = (side, side); im = Image.new("RGBA", size); p = im.load(); m = side / 2; long = (7, 12, 9, 5.5, 0, 0)[frame]; ring = (0, 6, 10, 13, 15.5, 16.5)[frame]
    if ring: torn_ring(p, size, m, m, ring, (0, 2.6, 2.4, 2, 1.5, 1)[frame], (veil(PSY[1], 170), PSY[2 if frame < 4 else 1], PSY[4]), 3 + frame // 2, (0, .9, .76, .7, .64, .56)[frame], 7)
    if frame >= 3: torn_ring(p, size, m, m, ring * .55, 1, (PSY[1], PSY[3], PSY[3]), 9, (.6, .5, .36)[frame - 3], 6)
    for y in range(side):
        for x in range(side):
            dx, dy = x + .5 - m, y + .5 - m; v = star_ray(dx, dy, long) if long else -9; far = math.hypot(dx, dy)
            if v > long * .5 or far < long * .2: p[x, y] = WHITE
            elif v > long * .3 or far < long * .3: p[x, y] = PSY[4]
            elif v > 0: p[x, y] = PSY[3]
            elif v > -.7 and long: p[x, y] = PSY[1]
    for i in range((0, 5, 8, 9, 8, 5)[frame]):
        a = TAU * noise(i, 4) + i; far = ring * (.7 + .45 * noise(i, 5)) + 1; spark(p, size, int(m + math.cos(a) * far), int(m + math.sin(a) * far), frame < 4 and i % 3 == 0, PSY[3])
    return im


# Star shower ----------------------------------------------------------------------------------------------------------------------
def star_shape(p, size, cx, cy, long, small=.45):
    """A star of gold with four long rays and four short ones, its edge is pink."""
    for y in range(max(0, int(cy - long - 2)), min(size[1], int(cy + long + 3))):
        for x in range(max(0, int(cx - long - 2)), min(size[0], int(cx + long + 3))):
            dx, dy = x + .5 - cx, y + .5 - cy; c, s = .7071, .7071; v = max(star_ray(dx, dy, long), star_ray(dx * c + dy * s, dy * c - dx * s, long * small, 2.6)); far = math.hypot(dx, dy)
            v = max(v, long * .3 - far)
            if v > long * .5: p[x, y] = WHITE
            elif v > long * .34: p[x, y] = STAR[3]
            elif v > long * .17: p[x, y] = STAR[2]
            elif v > 0: p[x, y] = STAR[1]
            elif v > -1: put(p, size, x, y, FAE[1], True)


def fall_star(frame, k=1.0):
    """It falls down and to the left, the star is at the lower left, its tail of light streams up and to the right."""
    w, h = round(40 * k), round(64 * k); size = (w, h); sx, sy = 11.5 * k, 51.5 * k; ux, uy = .43, -.903; nx, ny = .903, .43; long = 50 * k; f = Field(w, h); turn = TAU * frame / 4; thin = max(k, .6)
    for j, (off, reach, fat) in enumerate(((0, 1, 2.3), (-1, .74, 1.5), (1, .8, 1.5), (-2, .5, 1.1), (2, .56, 1.1))):
        points = []
        for q in range(6):
            s = q / 5; wave = math.sin(s * 6.5 + j * 1.9 - turn) * 1.6 * k * s; side = off * (1.3 + 3.6 * s ** .7) * k + wave
            points.append((sx + ux * long * reach * s + nx * side, sy + uy * long * reach * s + ny * side))
        stroke(f, points, [fat * thin, fat * .8 * thin, fat * .5 * thin, .32], 5 - abs(off), 10 + j)
    im = Image.new("RGBA", size); p = im.load(); core = (veil(FAE[0], 170), FAE[2], FAE[3], FAE[4], WHITE); edge = (veil(FAE[0], 110), FAE[1], FAE[2], FAE[3], FAE[4])
    glaze(p, f, {10: core, 11: edge, 12: edge, 13: edge, 14: edge})
    for y in range(h):          # the tail thins out into the air
        for x in range(w):
            if not p[x, y][3]: continue
            s = ((x - sx) * ux + (y - sy) * uy) / long
            if s > .3 and loopy((x * nx + y * ny) / 1.6, s * 8 - frame, 5, 0, 4) > 1.08 - s * .62: p[x, y] = NONE
    for i in range(round(15 * k)):          # sparks that are left behind
        s = (noise(i, 1) + frame / 4) % 1; side = (noise(i, 2) - .5) * (5 + 15 * s) * k; x, y = int(sx + ux * long * s * .96 + nx * side), int(sy + uy * long * s * .96 + ny * side)
        if 1 <= x < w - 1 and 1 <= y < h - 1: spark(p, size, x, y, i % 3 == 0 and s < .8, STAR[2] if i % 2 else FAE[2])
    tidy(im); star_shape(p, size, sx, sy, (9.5, 10.5, 9.5, 8.5)[frame] * k)
    return im


def star_web(frame, size=(72, 52), seed=5):
    """Where a star hits: rays over the ground, and small blossoms of light where they end."""
    w, h = size; mx, my = w / 2, h / 2; rng = random.Random(seed); im = Image.new("RGBA", size); p = im.load(); f = Field(w, h); grown = (.2, .5, .8, 1, 1, 1, 1, 1)[frame]; ends = []
    for j in range(13):
        a = TAU * (j + .7 * rng.random()) / 13; long = rng.uniform(17, 33); bend = rng.uniform(-.25, .25); fat = rng.uniform(.8, 1.5); points = []
        for q in range(5): s = q / 4; b = a + bend * s; r = 3 + long * s * grown; points.append((mx + math.cos(b) * r, my + math.sin(b) * r * FLAT))
        ends.append((points[-1], j, long))
        if frame < 6: stroke(f, points, [fat, fat * .8, .5, .3], strand=1)
    glaze(p, f, {1: (veil(FAE[0], 170), FAE[1], FAE[2], FAE[3], FAE[4])}, (1,) if frame < 4 else ())
    if frame >= 4:          # the rays break up
        for y in range(h):
            for x in range(w):
                if p[x, y][3] and noise(x // 2, y, 6) < (.4, .72)[frame - 4]: p[x, y] = NONE
        tidy(im)
    if frame < 4: star_shape(p, size, mx, my, (8, 9.5, 7, 4)[frame])
    for (x, y), j, long in ends:          # blossoms: five petals around a golden middle
        stage = frame - 3 - (j % 2)
        if stage < 0 or stage > 3: continue
        x, y = int(x), int(y)
        if stage == 3: spark(p, size, x, y - 2, False, FAE[2]); continue
        for q in range(5):
            b = TAU * q / 5 - math.pi / 2 + j
            if stage: put(p, size, x + round(math.cos(b) * 2.7), y + round(math.sin(b) * 2.7), FAE[1] if stage == 1 else FAE[2], True)
            put(p, size, x + round(math.cos(b) * 1.5), y + round(math.sin(b) * 1.5), FAE[4] if stage == 1 else FAE[3], True)
        put(p, size, x, y, STAR[1] if stage else WHITE, True)
    for i in range((3, 6, 9, 10, 10, 9, 8, 5)[frame]):
        a = TAU * noise(i, 4) + i; far = (8 + 24 * noise(i, 5)) * (.4 + .6 * grown); x, y = int(mx + math.cos(a) * far), int(my + math.sin(a) * far * FLAT) - max(0, frame - 4) * 2
        if (i + frame) % 2 and 1 <= x < w - 1 and 1 <= y < h - 1: spark(p, size, x, y, i % 4 == 0, STAR[2])
    return im


def twinkle(frame):
    side = 14; im = Image.new("RGBA", (side, side)); p = im.load(); long = (2.5, 5, 6.8, 4.5, 2.2)[frame]
    for y in range(side):
        for x in range(side):
            dx, dy = x - 7, y - 7; v = star_ray(dx, dy, long, 3.6); c, s = .7071, .7071; v = max(v, star_ray(dx * c + dy * s, dy * c - dx * s, long * .45, 2.4) if frame in (1, 2) else -9)
            if v > long * .5: p[x, y] = WHITE
            elif v > long * .25: p[x, y] = STAR[2]
            elif v > 0: p[x, y] = STAR[1] if frame < 3 else FAE[2]
            elif v > -.8 and frame in (1, 2) and max(abs(dx), abs(dy)) < 3: p[x, y] = FAE[1]
    return im


# Thousand fists -------------------------------------------------------------------------------------------------------------------
KNUCKLE = (72, 10, 22, 255)


def fist_tone(u, v, frame):
    """A fist seen from above that flies along u, in the fire of its fighting spirit."""
    bump = .55 * math.cos(v * TAU / 3.1) if u > 8 else 0; s = abs((u - 6.6) / (5.3 + bump)) ** 3 + abs(v / 6.2) ** 3
    if s < 1:
        if s > .68: return KNUCKLE
        if u > 4.6 and min(abs(v - c) for c in (-3.1, 0, 3.1)) < .55: return CHI[1]          # between the fingers
        if 3.6 < u < 4.6: return CHI[1]          # where they fold
        if u < 3.6: return CHI[3] if v > 1.5 else CHI[4]
        return CHI[5] if u > 7.4 and v < 3.4 else CHI[4]
    lick = soft((3 - u) * .34 + frame * 2.3, (v > 0) * 5 + frame, 9)
    if u > 2.5:          # the fire around it
        e = 1 - ((u - 6.4) / (8.3 + .8 * lick)) ** 2 - (v / (8.6 + 1.2 * lick)) ** 2
        return None if e < 0 else veil(CHI[0], 170) if e < .1 else CHI[1] if e < .2 else CHI[2] if e < .34 or u > 9 else CHI[3]
    g = (2.5 - u) / 17.5          # and behind it: a short tail of tongues
    if g >= 1: return None
    wide = 8.9 * (1 - g ** .75) * (.72 + .56 * lick) + (1.2 * math.sin(u * 1.1 + frame * 3) if g > .2 else 0); off = abs(v + 1.3 * math.sin(u * .5 + frame * 3.1) * g)
    if off > wide: return None
    heat = (1 - off / max(wide, .1)) * (1 - g * .75) + .25 * (1 - g) ** 3
    if g > .3 and soft(u * .55 + frame * 3, v * .7, 5) > 1.02 - g * .55: return None
    return veil(CHI[0], 170) if wide - off < .9 else CHI[4] if heat > .7 else CHI[3] if heat > .46 else CHI[2] if heat > .24 else CHI[1]


def aura_fist(direction, frame, side=34):
    a = TAU * direction / 16; c, s = math.cos(a), math.sin(a); im = Image.new("RGBA", (side, side)); p = im.load(); m = side / 2
    for y in range(side):
        for x in range(side):
            dx, dy = x + .5 - m, y + .5 - m; found = {}
            for i in (-.3, 0, .3):          # each pixel gets the colour that covers most of it
                for j in (-.3, 0, .3):
                    tone = fist_tone((dx + i) * c + (dy + j) * s - 1.5, -(dx + i) * s + (dy + j) * c, frame); found[tone] = found.get(tone, 0) + 1
            tone = max(found, key=found.get)
            if tone: p[x, y] = tone
    return tidy(im)


def fist_hit(frame):
    """A blow lands: a jagged star that opens in its middle."""
    side = 44; size = (side, side); im = Image.new("RGBA", size); p = im.load(); m = side / 2; radius = (9, 17, 21, 22, 22)[frame]; hole = (0, 0, 6, 11, 16)[frame]; rays = 11
    for y in range(side):
        for x in range(side):
            dx, dy = x + .5 - m, y + .5 - m; r = math.hypot(dx, dy); t = (math.atan2(dy, dx) / TAU + .5) * rays + .37; b = int(t) % rays; q = 1 - abs(2 * (t - int(t)) - 1)
            out = radius * (.34 + .66 * (.45 + .55 * noise(b, 3)) * q ** .8); inn = hole * (.75 + .5 * noise(b, 8)) + (1 - q) * hole * .5
            if not inn <= r < out: continue
            d = min(out - r, (r - inn) if hole else 9)
            if frame >= 3 and noise(x // 2, y // 2, 2) > (.8, .5)[frame - 3]: continue
            p[x, y] = CHI[0] if d < .9 else CHI[2] if d < 1.8 or frame == 4 else CHI[3] if d < 3 or frame == 3 else CHI[4] if r > radius * .3 or frame else CHI[5]
            if not frame and r < 5 or frame == 1 and r < 7: p[x, y] = WHITE
    if frame in (1, 2): torn_ring(p, size, m, m, (0, 11, 16)[frame], 1.6, (CHI[2], CHI[4], WHITE), 5, .62, 8, force=frame == 2)
    for i in range((0, 4, 7, 8, 7)[frame]):
        a = TAU * noise(i, 4) + i; far = radius * (.6 + .4 * noise(i, 5)); spark(p, size, int(m + math.cos(a) * far), int(m + math.sin(a) * far), i % 3 == 0 and frame < 4, CHI[3])
    return tidy(im) if frame < 3 else im


def chi_web(frame, size=(130, 94), radius=63, seed=6):
    """Fighting spirit that burns over the ground around the user: tongues that run outwards, the middle stays open."""
    w, h = size; mx, my = w / 2, h / 2; im = Image.new("RGBA", size); p = im.load(); lobes = 34
    reach = (.34, .6, .84, 1)[frame] if frame < 4 else 1; phase = frame % 4; dim = (0, .16, .3)[max(0, frame - 7)]
    for y in range(h):
        for x in range(w):
            dx, dy = x + .5 - mx, (y + .5 - my) / FLAT; r = math.hypot(dx, dy) / radius
            if r > reach * 1.02 or r < .1: continue
            a = math.atan2(dy, dx) + r * .9; t = a / TAU * lobes
            tongue = loopy(t, r * 3.6 - phase, seed, lobes, 4); fine = loopy(t * 2, r * 11 - phase * 2, seed + 1, lobes * 2, 8); ring = math.sin(r * 15 - phase * TAU / 4)
            v = (.2 + .95 * tongue + .3 * (fine - .5) + .1 * ring) * (1 - (r / reach) ** 2.2 * .78) - clamp((.26 - r) * 4) - dim
            if frame < 4 and r > reach - .13: v += .22
            if v < .52: continue
            p[x, y] = CHI[5] if v > .98 else CHI[4] if v > .86 else CHI[3] if v > .74 else CHI[2] if v > .64 else CHI[1] if v > .56 else veil(CHI[0], 170)
    tidy(im, 3)
    for i in range(22 if frame < 8 else 30):          # sparks fly up
        a = TAU * noise(i, 4); far = radius * reach * (.3 + .68 * noise(i, 5, frame % 4 // 2)); x, y = int(mx + math.cos(a) * far), int(my + math.sin(a) * far * FLAT) - 2 - (frame + i) % 4 * 2 - max(0, frame - 7) * 4
        if (i + frame) % 3 == 0 or frame >= 8: spark(p, size, x, y, i % 4 == 0, CHI[3])
    if frame >= 8: crumble(im, frame - 7, CHI[4], CHI[5])
    return im


# Raw power ------------------------------------------------------------------------------------------------------------------------
HEAD, JAW, TOOTH, EAR, TONGUE, MANE = 1, 2, 3, 4, 5, 10
HIDE = (PALE[0], PALE[1], PALE[2], PALE[3], PALE[4])
HAIR = (veil(PALE[0], 170), PALE[1], PALE[2], PALE[3], PALE[4])
EYE = (255, 150, 40, 255)


def beast(frame, k=1.0):
    """The head of a spirit beast that roars to the right: jaws wide open, fangs, a mane of light that streams behind it."""
    w, h = round(96 * k), round(80 * k); size = (w, h); gape = (.15, .4, .7, 1, .86, 1, .9, .7)[frame]; shake = (0, 0, 0, 0, 1, -1, 0, 0)[frame]; turn = frame * 2.1
    hx, hy = 43, 41          # where the jaws hinge
    def top(x, y): x, y = turned(x, y, -.2 * gape, hx, hy); return (x * k, (y + shake * .6) * k)
    def low(x, y): x, y = turned(x, y, .56 * gape, hx, hy); return (x * k, (y + shake * .6) * k)
    def fat(*radii): return [max(.3, r * k) for r in radii]
    f = Field(w, h)
    for j in range(15):          # the mane
        if k < .7 and j % 2: continue
        a = math.radians(-118 + j * 17); x, y = 40 + math.cos(a) * 9, 33 + math.sin(a) * 13; long = 24 + 10 * noise(j, 3) + 5 * math.sin(j * 1.3); lift = math.sin(a) * (10 + 6 * noise(j, 5)); wave = 2.8 * math.sin(turn + j * 1.7)
        if abs(a) > 1.25: long *= .8
        points = [(x, y), (x - long * .36, y + lift * .3 + wave * .4), (x - long * .7, y + lift * .75 - wave), (x - long, y + lift * 1.15 + wave * 1.4)]
        stroke(f, [(max(2.5, px) * k, min(77, max(2.5, py + shake * .6)) * k) for px, py in points], fat(3.3, 2.7, 1.6, .3), j % 3 * .1, MANE + j)
    stroke(f, [top(45, 20), top(41, 11), top(39.5, 4.5)], fat(3, 1.9, .35), 1, EAR); stroke(f, [top(53, 17), top(51.5, 9), top(52, 3.5)], fat(2.8, 1.7, .35), 3.5, EAR)
    stroke(f, [low(45, 47), low(54, 47.5), low(62, 45.5)], fat(1.6, 1.5, .8), 1.5, TONGUE)
    stroke(f, [low(40, 42), low(48, 47), low(58, 47.5), low(67, 44.5), low(74, 41)], fat(5.4, 4.4, 3.4, 2.8, 2), 2, JAW)
    stroke(f, [low(46, 50), low(42, 56), low(36, 59)], fat(2.2, 1.5, .35), 1.8, JAW); stroke(f, [low(54, 51), low(52, 56), low(48, 60)], fat(1.8, 1.2, .35), 1.8, JAW)          # its beard
    stroke(f, [top(36, 40), top(40, 29), top(50, 22.5), top(62, 22.5), top(72, 25.5), top(79.5, 29)], fat(6, 9.2, 8.2, 6, 4.6, 2.8), 3, HEAD)
    for j, (x, y, a) in enumerate(((37, 43, 2.5), (35, 38, 2.9), (38, 48, 2.1))): stroke(f, [top(x, y), top(x + math.cos(a) * 5, y + math.sin(a) * 5), top(x + math.cos(a + .3) * 10, y + math.sin(a + .3) * 10)], fat(2.4, 1.6, .35), 3.2 + j * .1, EAR)          # the ruff on its cheek
    for x, y, long, big in ((75.5, 31, 8.5, 1.6), (69.5, 30, 5, 1.15), (64, 29.5, 3.8, .95), (59, 29.5, 3, .8)): stroke(f, [top(x, y), top(x - .8, y + long)], fat(big, .3), 4, TOOTH)
    for x, y, long, big in ((71.5, 40, 7.5, 1.5), (66, 42.5, 4.4, 1.05), (61, 44, 3.4, .9)): stroke(f, [low(x, y), low(x + .6, y - long)], fat(big, .3), 4, TOOTH)
    im = Image.new("RGBA", size); p = im.load(); tones = {HEAD: HIDE, JAW: HIDE, EAR: HIDE, TONGUE: (PALE[0], PALE[1], PALE[1], PALE[2], PALE[2]), TOOTH: (PALE[0], PALE[3], WHITE, WHITE, WHITE)}; tones.update({MANE + j: HAIR for j in range(15)})
    glaze(p, f, tones, tuple(MANE + j for j in range(15)))
    for y in range(h):          # fur: short strokes of shade that follow the head backwards
        for x in range(w):
            if f.id[y * w + x] in (HEAD, JAW) and p[x, y] == PALE[4] and f.d[y * w + x] < -1.6 * k and noise((x + y // 2) // 4, y, 17) < .2 and x < 66 * k: p[x, y] = PALE[3] if noise(x, y, 18) < .6 else PALE[2]
    for i in range(8 if k > .7 else 0):          # an angry brow, and an eye that burns
        x, y = top(54 + i * 1.25, 19.2 + i * .62); x, y = int(x), int(y); put(p, size, x, y, PALE[0], True)
        if 0 < i < 7: put(p, size, x, y + 1, WHITE if i == 4 else EYE, True)
        if 1 < i < 7: put(p, size, x, y + 2, EYE if i < 6 else PALE[0], True)
        if 1 < i < 6: put(p, size, x, y + 3, PALE[0], True)
    if k <= .7: x, y = top(58, 22); put(p, size, int(x), int(y), PALE[0], True); put(p, size, int(x) + 1, int(y), PALE[0], True); put(p, size, int(x), int(y) + 1, EYE, True); put(p, size, int(x) + 1, int(y) + 1, EYE, True)
    for x, y in ((78.5, 29.5), (79.5, 30.5), (80.3, 31.3)) if k > .7 else ((79.5, 30.5),): x, y = top(x, y); put(p, size, int(x), int(y), PALE[0], True)
    for x, y in ((66, 24), (68, 25.2), (70, 26.6)) if k > .7 else (): x, y = top(x, y); put(p, size, int(x), int(y) + 1, PALE[1], True)          # folds on its snout
    if 3 <= frame <= 5:          # the roar
        cx, cy = 58 * k, (43 + shake) * k
        for q, r in enumerate((27 + (frame - 3) * 3.4, 34.5 + (frame - 3) * 1.2)):
            for y in range(h):
                for x in range(int(70 * k), w):
                    dx, dy = x + .5 - cx, y + .5 - cy; a = math.atan2(dy, dx); d = abs(math.hypot(dx, dy) - r * k); th = (1.5 - .5 * q) * clamp((.72 - abs(a) * .95) * 3) * clamp((.72 - around(a * 3 + frame, 12, 4 + q)) * 5)
                    if th > .35 and d < th and not p[x, y][3]: p[x, y] = PALE[4] if d < th * .4 else PALE[1]
    if frame < 2:          # it gathers out of points of light
        for y in range(h):
            for x in range(w):
                if not p[x, y][3]: continue
                v = soft(x / 5, y / 5, 13) + .5 * noise(x, y, 14); p[x, y] = NONE if v > (.62, .98)[frame] else PALE[4] if p[x, y] != PALE[0] and p[x, y][3] == 255 and frame == 0 else p[x, y]
        tidy(im)
        for i in range(14): spark(p, size, int((14 + 66 * noise(i, 1)) * k), int((8 + 60 * noise(i, 2)) * k), i % 3 == 0, PALE[2])
    if frame >= 6:          # it is torn apart in strips
        torn = Image.new("RGBA", size); t = torn.load(); far = (4, 13)[frame - 6]
        for y in range(h):
            row = y // 3; move = int((noise(row, 21) - .35) * far * 2 * k); gone = noise(row, 22) < (.1, .45)[frame - 6]
            for x in range(w):
                c = p[x, y]
                if not c[3] or gone or noise(x // 2, y, 23) < (.08, .45)[frame - 6]: continue
                nx = x - move - int((x / w) * far * .6)
                if 0 <= nx < w: t[nx, y] = PALE[4] if frame == 7 and c[3] == 255 and c != PALE[0] and noise(x, y, 24) < .5 else c
        im = tidy(torn); p = im.load()
        for i in range(16): spark(p, size, int((6 + 80 * noise(i, 31)) * k), int((8 + 62 * noise(i, 32)) * k), i % 3 == 0, PALE[2])
    return im


@functools.lru_cache(None)
def furrows(w, h, radius, seed):
    """What the wave tears open: scratches that run outwards and fork."""
    rng = random.Random(seed); f = Field(w, h); mx, my = w / 2, h / 2; tufts = []
    for j in range(46):
        a = TAU * (j + rng.random()) / 46; r = radius * rng.uniform(.1, .62); long = radius * rng.uniform(.14, .36); fat = rng.uniform(.35, 1.0); last = None; steps = int(long / 3)
        for q in range(steps + 1):
            s = q / max(1, steps); b = a + .035 * math.sin(q * .8 + j); rr = min(radius * .98, r + long * s); at = (mx + math.cos(b) * rr, my + math.sin(b) * rr * FLAT); big = .4 + fat * math.sin(math.pi * min(1, s * 1.15 + .08)) ** .8
            if last: f.line(last[0], at, last[1], big, last[2], rr, strand=1)
            last = (at, big, rr)
            if q == steps // 2 and rng.random() < .5:          # a fork
                c = b + rng.choice((-.5, .5)); fork = long * rng.uniform(.25, .45); f.line(at, (at[0] + math.cos(c) * fork, at[1] + math.sin(c) * fork * FLAT), big * .7, .3, rr, rr + fork, strand=1)
        tufts.append((a, r + long, j))
    return f, tufts


def force_web(frame, size=(190, 136), radius=92, seed=9):
    """A shock wave that runs outwards and tears open the grass and the ground."""
    w, h = size; mx, my = w / 2, h / 2; f, tufts = furrows(w, h, radius, seed); front = radius * (.1, .23, .37, .51, .64, .76, .87, .95, 1)[frame]; im = Image.new("RGBA", size); p = im.load()
    old = (0, 0, 0, 0, 0, .1, .3, .55, .8)[frame]; thick = (5, 5.4, 5.2, 4.8, 4.2, 3.6, 3, 2.3, 1.5)[frame]; hold = (.95, .86, .78, .72, .66, .6, .54, .46, .36)[frame]
    for y in range(h):
        for x in range(w):
            i = y * w + x; dx, dy = x + .5 - mx, (y + .5 - my) / FLAT; r = math.hypot(dx, dy); a = math.atan2(dy, dx); c = None
            d = f.d[i]; t = f.t[i]
            if d <= 1 and t < front and noise(x // 3, y // 2, 5) >= old * (1.25 - .5 * t / radius):          # the scratches: fresh ones glow, old ones are bare earth
                age = (front - t) / radius; rr = f.r[i]
                c = (PALE[0] if rr > .75 else None) if d > 0 else WHITE if age < .07 else PALE[4] if age < .16 and d < -.3 else PALE[3] if age < .3 else PALE[2] if d < -.6 or age < .45 else PALE[1]
            th = thick * clamp((hold - around(a, 30, seed + frame // 2)) * 4) * (.75 + .5 * around(a, 9, 2)); d = r - front          # the wave itself
            if th > .4 and -th * 1.5 < d < th * .6: c = PALE[0] if d > th * .6 - .9 else WHITE if d > -th * .35 else PALE[3] if d > -th * .9 else veil(PALE[2], 170)
            th = thick * .45 * clamp((hold - .12 - around(a + 1, 22, seed + 5)) * 4); d = abs(r - front * .7)          # and what follows it
            if frame > 1 and th > .4 and d < th and not c: c = veil(PALE[3], 170) if d < th - .7 else veil(PALE[1], 150)
            if c: p[x, y] = c
    tidy(im)
    for a, r, j in tufts:          # earth and blades of grass fly up where it passes
        d = front - r
        if 0 <= d < radius * .2 and frame < 8:
            up = int(d * .45) + 2; x, y = int(mx + math.cos(a) * r), int(my + math.sin(a) * r * FLAT) - up
            put(p, size, x, y, PALE[4], True); put(p, size, x, y + 1, PALE[2], True); put(p, size, x + (1 if j % 2 else -1), y + 1, PALE[1], True); put(p, size, x, y + 2, PALE[0])
    for i in range(26):
        a = TAU * noise(i, 4, frame // 2); far = front + 2 + 5 * noise(i, 5); x, y = int(mx + math.cos(a) * far), int(my + math.sin(a) * far * FLAT)
        if (i + frame) % 2 and 1 <= x < w - 1 and 1 <= y < h - 1 and frame < 8: spark(p, size, x, y - 1, i % 5 == 0, PALE[2])
    return im


def force_ring(frame):
    """An arc of pressure that is torn as it widens."""
    side = 40; size = (side, side); im = Image.new("RGBA", size); p = im.load(); m = side / 2; radius = (4.5, 8, 11.5, 14, 16, 17)[frame]
    torn_ring(p, size, m, m, radius, (3.4, 3.2, 2.9, 2.6, 2.2, 1.7)[frame], (PALE[0], PALE[3] if frame < 4 else PALE[2], WHITE), 7 + frame // 3, (1.2, .9, .8, .74, .68, .6)[frame], 7)
    if frame: torn_ring(p, size, m, m, radius * .62, (0, 1.4, 1.3, 1.1, .9, .7)[frame], (veil(PALE[1], 170), veil(PALE[3], 170), PALE[4]), 12, (0, .6, .55, .5, .42, .34)[frame], 6, force=False)
    for i in range((0, 5, 8, 9, 8, 6)[frame]):          # short streaks ahead of it
        a = TAU * (i + noise(i, 4)) / 9; far = radius + 1.5 + 2 * noise(i, 5)
        for q in range(3 if i % 2 else 2): put(p, size, int(m + math.cos(a) * (far + q)), int(m + math.sin(a) * (far + q)), PALE[3] if q == 0 else PALE[1], True)
    return tidy(im)


def pictures():
    """name: (cells, directions, pictures per second, loops, varied)"""
    return {
        "third_eye": ([third_eye(i) for i in range(10)], 1, 12), "mind_web": ([mind_web(i) for i in range(10)], 1, 12), "mind_burst": ([mind_burst(i) for i in range(6)], 1, 14),
        "fall_star": ([fall_star(i) for i in range(4)], 1, 14, True), "star_web": ([star_web(i) for i in range(8)], 1, 12), "twinkle": ([twinkle(i) for i in range(5)], 1, 11),
        "aura_fist": ([aura_fist(d, g) for d in range(16) for g in (0, 1)], 16, 12, True), "fist_hit": ([fist_hit(i) for i in range(5)], 1, 18), "chi_web": ([chi_web(i) for i in range(10)], 1, 12),
        "beast": ([beast(i) for i in range(8)], 1, 12), "force_web": ([force_web(i) for i in range(9)], 1, 13), "force_ring": ([force_ring(i) for i in range(6)], 1, 15),
    }


def cropped(im): return im.crop(im.getbbox())


def icons():
    """For cards and lists, at most 50 pixels wide and high."""
    return {"PSYCHIC+PSYCHIC": cropped(third_eye(5, .55)), "FAIRY+FAIRY": cropped(fall_star(1, .7)), "FIGHTING+FIGHTING": cropped(aura_fist(14, 0)), "NORMAL+NORMAL": cropped(beast(2, .56))}
