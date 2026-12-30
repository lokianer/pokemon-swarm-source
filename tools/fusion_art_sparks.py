"""Five showers of sparks, drawn in the style of the world tree and the volcano: the Star Sparks (electric and fairy), the Overload
(electric and normal), the Star Dust (fairy and ground), the Fire Roller (fire and normal) and the Cold Shock (ice and normal).

Each has a look of its own: fireworks in pink, yellow and turquoise, copper and blue-white arcs, rose-gold sand, a breaking roll of
flames, a bear of blue ice. All of them are drawn by this file, nothing comes from the games."""
import functools, math, pathlib, random, sys
from PIL import Image, ImageDraw

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

from fusion_art import lerp, noise, outlined, ramp, smooth
from fusion_art_tree import Field, put, spark, tidy
from fusion_art_spirits import soft, veil
from fusion_art_wilds import blank, clamp, ease, frac, lobed, stage
from fusion_art_currents import fork, lined, lit_tone, walked, zap
from fusion_art_embers import curl, cut, lick
from fusion_art_frost import FIRE, ICE, POWDER, STEAM, puffs, shatter
from fusion_art_thickets import blade, glazed, mound, run, smoke

TAU = math.tau
NONE = (0, 0, 0, 0)
WHITE = (255, 255, 255, 255)
FLAT = .72           # the ground is seen from above at an angle: this much as high as wide


def free(p, size, x, y, colour):
    """Colours a pixel only if nothing is there yet."""
    if 0 <= x < size[0] and 0 <= y < size[1] and not p[x, y][3]: p[x, y] = colour


def star_points(cx, cy, long, short, turn, n=5): return [(cx + math.cos(turn + i * math.pi / n) * (short if i % 2 else long), cy + math.sin(turn + i * math.pi / n) * (short if i % 2 else long)) for i in range(2 * n)]


def within(poly, x, y):
    hit = False
    for (ax, ay), (bx, by) in zip(poly, poly[1:] + poly[:1]):
        if (ay > y) != (by > y) and x < ax + (y - ay) / (by - ay) * (bx - ax): hit = not hit
    return hit


def star(p, size, cx, cy, long, short, turn, tones, n=5):
    """A star with points: tones are its line, shade, body, light, core."""
    poly = star_points(cx, cy, long, short, turn, n); edge = star_points(cx, cy, long + 1.5, short + 1.1, turn, n)
    for y in range(int(cy - long - 2), int(cy + long + 3)):
        for x in range(int(cx - long - 2), int(cx + long + 3)):
            dx, dy = x + .5 - cx, y + .5 - cy
            if within(poly, x + .5, y + .5): put(p, size, x, y, tones[4] if math.hypot(dx, dy) < short * .8 else tones[3] if dx + dy < .5 else tones[2], True)
            elif within(edge, x + .5, y + .5): put(p, size, x, y, tones[0], True)


# Star sparks ----------------------------------------------------------------------------------------------------------------------
PINK = ramp("7a1458 c8308c f860b0 ff9cd0 ffd8ee")          # line, shade, body, light, core
SUN = ramp("8a5208 d89410 ffd020 fff078 fffbd2")
AQUA = ramp("0c4c64 1490a0 30d0c8 88f4e4 dcfff8")
HUES = (PINK, SUN, AQUA)
STARRY = (PINK[1], SUN[1], SUN[2], SUN[3], WHITE)


def spark_rocket(frame):
    """A small firework star that flies to the right. Its tail of sparks is wide and broken."""
    w, h = 48, 28; im, p = blank(w, h); size = (w, h); cx, cy = 38.5, 14
    for n in range(60):
        u = frac(noise(n, 1) + frame / 4); x = int(32 - u * 30); y = int(cy + (noise(n, 2) - .5) * (4 + u * 21) + math.sin(u * 9 + n) * 1.2)
        if noise(n, 3) < u * .6 or not (1 <= x < w - 2 and 1 <= y < h - 2): continue
        tones = SUN if (n % 3 == 0) != (u > .55) else PINK
        if n % 8 == 0 and u < .8: spark(p, size, x, y, True, tones[2]); free(p, size, x, y + 2, tones[0]); continue
        put(p, size, x, y, WHITE if u < .25 and n % 2 else tones[3] if u < .55 else tones[2], True); put(p, size, x + 1, y, tones[2] if u < .55 else tones[1], True); free(p, size, x, y + 1, tones[0])
    for i in range(15):          # its hot wake
        half = 2.6 * (1 - i / 15) ** .7; x = 33 - i
        for j in range(-3, 4):
            if abs(j + .5 * math.sin(i * .9 + frame * 1.6)) > half or noise(i, j, frame) < .12 + i * .035: continue
            put(p, size, x, int(cy) + j, WHITE if i < 4 and abs(j) < 2 else SUN[3] if i < 8 else PINK[3] if abs(j) < 1 else PINK[2], True)
        free(p, size, x, int(cy + half) + 1, PINK[1]); free(p, size, x, int(cy - half) - 1, PINK[1])
    star(p, size, cx, cy, 7.4, 3.3, -math.pi / 2 + frame * TAU / 20, STARRY)
    return tidy(im)


FLY = (.26, .52, .76, .92, 1, 1, 1, 1, 1)
TAIL = (0, 0, .12, .32, .5, .58, .64, .7, .76)


def star_firework(frame, k=1.0):
    """A firework blossom: fine curved trails in three colours that open, crackle at their ends and sink."""
    w = h = round(84 * k); im, p = blank(w, h); size = (w, h); cx, cy = w / 2, h / 2 - 3 * k; head, tail = FLY[frame], TAIL[frame]; rnd = random.Random(5); ends = []
    for n in range(24 if k > .8 else 13):
        a = TAU * (n + rnd.uniform(-.32, .32)) / 15 - .2; far = (rnd.uniform(25, 37) if n < 15 else rnd.uniform(12, 20)) * k; bend = rnd.choice((-1, 1)) * rnd.uniform(.25, .65); tones = HUES[n % 3]; drop = rnd.uniform(4, 9) * k + max(0, frame - 4) * 1.7 * k; pts = []
        for i in range(int(tail * 40), int(head * 40) + 1):
            u = i / 40; e = 1 - (1 - u) ** 1.7; b = a + bend * u * u; pts.append((cx + math.cos(b) * far * e, cy + math.sin(b) * far * e * .94 + drop * u * u))
        if len(pts) < 2: continue
        cells = walked(pts); m = len(cells); ends.append((cells[-1], a + bend, tones, n))
        for j, (x, y) in enumerate(cells):
            v = j / max(1, m - 1)
            if frame >= 6 and noise((j + frame) // 6, n) < (.2, .36, .5)[frame - 6]: continue
            put(p, size, x, y, tones[4] if v > .8 else tones[3] if v > .5 else tones[2] if v > .2 else tones[1], True); free(p, size, x, y + 1, tones[0])
    if frame == 0:          # the flash it opens with
        star(p, size, cx, cy, 6 * k, 2.2 * k, .3, STARRY, 6)
    rnd = random.Random(frame * 7 + 1)
    for (x, y), a, tones, n in ends if 3 <= frame <= 6 else ():          # they crackle at their ends
        if (n + frame) % 2 and frame != 4: continue
        lines = []
        for side in (-1, 1):
            b = a + side * rnd.uniform(.3, 1.1); long = rnd.uniform(5, 9) * k * (1 if frame < 6 else .6); lines.append(fork((x, y), (clamp(x + math.cos(b) * long, 2, w - 3), clamp(y + math.sin(b) * long, 2, h - 3)), rnd, 2.2 * k, 2))
        for line in lines:
            for x_, y_ in walked(line): put(p, size, x_, y_, WHITE, True); free(p, size, x_, y_ + 1, tones[2]); free(p, size, x_ + 1, y_, tones[1])
    for (x, y), a, tones, n in ends if 2 <= frame else ():
        if n < 15 and ((n + frame) % 3 == 0 or frame == 4): spark(p, size, x, y, True, tones[3]); free(p, size, x + 1, y + 1, tones[0]); free(p, size, x - 1, y + 1, tones[0])
    return tidy(tidy(im, 3 if frame > 5 else 2))


LAWN = ramp("0a2c34 10484a 1c6c58 3c9c68 8cd880")          # grass at night
POOLS = ((-54, -12, 31, 0), (42, -24, 28, 1), (8, 24, 33, 2), (-36, 32, 23, 1), (66, 18, 25, 0), (-8, -36, 22, 2))          # where a light falls, how far, which colour


@functools.lru_cache(None)
def meadow(size, seed):
    """Night grass in an uneven patch with holes: per pixel how far out it lies and how dense it is, then the tufts."""
    w, h = size; rnd = random.Random(seed); mx, my = w / 2, h / 2; ground = []
    for y in range(h):
        for x in range(w):
            dx, dy = x + .5 - mx, (y + .5 - my) / FLAT; q = math.hypot(dx, dy) / (w * .49 * lobed(math.atan2(dy, dx), seed, .3))
            ground.append((q, soft(x / 13 + seed, y / 8, seed) * .7 + soft(x / 4, y / 3, seed + 1) * .3) if q < 1.1 else None)
    tufts = []
    for gy in range(7, h - 3, 5):
        for gx in range(5 + (gy // 5 % 2) * 4, w - 5, 8):
            x = gx + rnd.uniform(-3, 3); y = gy + rnd.uniform(-2, 2); cell = ground[int(y) * w + int(x)]
            if not cell or cell[0] > .96 or cell[1] < .4 + .22 * cell[0] ** 3: continue
            tufts.append((x, y, rnd.uniform(4.5, 9) * (1.1 - .35 * cell[0]), rnd.uniform(-.5, .5), rnd.randrange(999), cell[0]))
    return ground, sorted(tufts, key=lambda t: t[1])


def spark_meadow(frame, size=(200, 144), seed=3):
    """A meadow in the reflection of fireworks: pools of coloured light wander over dark grass, small arcs jump between the tips."""
    grown, beat, fade = stage(frame, 4, 4); w, h = size; im, p = blank(w, h); ground, tufts = meadow(size, seed); step = beat if beat is not None else frame; lights = []
    for i, (x, y, r, hue) in enumerate(POOLS if not fade else ()):
        a = TAU * step / 4 + i * 1.7; big = r * (1 if (i + step) % 2 == 0 or frame == 3 else .66) * (w / 200) * min(1, grown + .15)
        lights.append((w / 2 + x * w / 200 + math.cos(a) * 7, h / 2 + y * w / 200 + math.sin(a) * 4, big, hue, i))
    def light(x, y):
        best, hue = 0, 0
        for cx, cy, r, c, i in lights:
            if abs(x - cx) > r * 1.2 or abs(y - cy) > r: continue
            v = 1 - math.hypot((x - cx) / r, (y - cy) / (r * FLAT)) + (soft(x / 5, y / 4, i) - .5) * .3
            if v > best: best, hue = v, c
        return best, hue
    for i, cell in enumerate(ground):
        if not cell or cell[0] + (cell[1] - .5) * .4 > grown * 1.04 or cell[1] < .36 + .3 * cell[0] ** 3 + (.08 if fade == 2 else 0): continue
        x, y = i % w, i // w; v, hue = light(x, y); rim = cell[1] < .4 + .3 * cell[0] ** 3
        if v > .12: p[x, y] = veil(HUES[hue][2], 150) if v > .5 and not rim else veil(HUES[hue][1], 170)
        else: p[x, y] = veil(LAWN[0], 110 if fade == 2 else 170) if rim or cell[1] < .5 else LAWN[1] if not fade else veil(LAWN[1], 170)
    tips = []
    for x, y, high, lean, n, q in tufts:
        if q > grown * .98 or (fade == 2 and n % 2): continue
        v, hue = light(x, y); tones = HUES[hue] if v > .12 else LAWN; lean += math.sin(TAU * step / 4 + n) * .22
        for b in (0, 2, 1):
            long = max(2, int(high * (.72, 1, .82)[b] * (.6 if fade else 1))); tilt = lean + (b - 1) * .5
            for j in range(long):
                bx, by = int(x + (b - 1) * 1.6 + tilt * j * j / long * .55), int(y - j)
                put(p, size, bx, by, LAWN[0] if j == 0 else (tones[4] if v > .5 else tones[3]) if j >= long - 2 and b else tones[3] if j >= long - 1 else tones[2], True)
            if b == 1 and not fade: tips.append((bx, by - 1))
    rnd = random.Random(step * 7 + seed)
    for _ in range(0 if fade or frame < 2 else 9 if frame == 3 else 6):          # small arcs between the tips
        a = rnd.choice(tips); near = [t for t in tips if 8 < math.hypot(t[0] - a[0], t[1] - a[1]) < 19]
        if not near: continue
        b = rnd.choice(near); mid = ((a[0] + b[0]) / 2, min(a[1], b[1]) - rnd.uniform(2, 6))
        zap(p, size, [fork(a, mid, rnd, 2.5, 2)[:-1] + fork(mid, b, rnd, 2.5, 2)], WHITE, SUN[2]); spark(p, size, a[0], a[1], True, SUN[3]); spark(p, size, b[0], b[1], False, SUN[3])
    return tidy(im)


# Overload -------------------------------------------------------------------------------------------------------------------------
COPPER = ramp("48180c 943814 d06824 f4a44c ffdca0")          # line, shade, body, light, rim
STEEL = ramp("242238 54546c 8c8ca8 c4c8dc f4f6ff")
TIMBER = ramp("2e1e12 6a4c30 987650 c8a878 ecd8a8")
SOIL = ramp("24160c 44280f 6c4418 946428 bc8c40")
DARK = (30, 18, 30, 255)
VOLT = (WHITE, (160, 228, 255, 255), (36, 72, 200, 255))          # core, light around it, the edge that keeps it readable on snow
SMOKE = ((62, 56, 80, 170), (100, 94, 120, 150), (140, 134, 160, 110))
RING = (46, 27)          # where the middle of the ring is in the picture of the coil


@functools.lru_cache(None)
def coil(lit):
    """An old tesla coil: a wooden box, a few turns of thick copper pipe, a tall winding of fine wire and a ring of metal on top."""
    w, h = 92, 136; im, p = blank(w, h); size = (w, h); cx, base = 46, 132; ty = RING[1]
    for y in range(base - 15, base):          # the box
        half = 21 if y < base - 12 else 21 + (y - base + 12) * .2
        for x in range(int(cx - half), int(cx + half) + 1):
            if y < base - 12: p[x, y] = TIMBER[4] if y == base - 15 else TIMBER[3]
            else: p[x, y] = TIMBER[1] if y == base - 1 or (x - cx) % 11 == 5 or (y == base - 7 and noise(x // 3, 2) < .6) else TIMBER[1] if x > cx + 12 else TIMBER[3] if y == base - 12 else TIMBER[2]
    for n, (yc, half) in enumerate(((base - 18, 19), (base - 23, 17.5), (base - 28, 16))):          # the pipe around its foot
        for x in range(int(cx - half), int(cx + half) + 1):
            dx = x + .5 - cx; s = math.sqrt(max(0, 1 - (dx / half) ** 2)); y = round(yc + 3.2 * s)
            if abs(dx) > 9: put(p, size, x, round(yc - 3.2 * s), COPPER[1], True)
            put(p, size, x, y, COPPER[4] if dx < -half * .35 else COPPER[3] if dx < half * .4 else COPPER[2], True); put(p, size, x, y + 1, COPPER[2] if dx < half * .4 else COPPER[1], True)
    top, foot = ty + 10, base - 30
    for y in range(top - 2, foot + 3):          # the winding
        cap = y < top or y > foot; half = 8.6 if cap else 7
        for x in range(int(cx - half), int(cx + half + .99)):
            dx = x + .5 - cx; s = math.sqrt(max(0, 1 - (dx / half) ** 2))
            if cap: p[x, y] = STEEL[1] if dx > 2 else STEEL[2] if dx > -4 else STEEL[3]; continue
            groove = (y - round(2.2 * s)) % 3 == 0
            p[x, y] = (COPPER[0] if groove else COPPER[1]) if dx > half * .45 else (COPPER[3] if groove else COPPER[4]) if -half * .7 < dx < -half * .35 else COPPER[1] if groove else COPPER[3] if dx < -half * .35 else COPPER[2]
    for y in range(ty + 2, top - 2):          # its neck
        for x in range(cx - 3, cx + 3): p[x, y] = STEEL[1] if x > cx else STEEL[2]
    for y in range(ty - 9, ty + 10):          # the ring
        for x in range(cx - 25, cx + 26):
            dx, dy = x + .5 - cx, y + .5 - ty; e = (dx / 24.5) ** 2 + (dy / 8.2) ** 2
            if e >= 1: continue
            if (dx / 11) ** 2 + ((dy + 2.2) / 2.3) ** 2 < 1: p[x, y] = STEEL[0] if dy < -2 else STEEL[1]; continue          # one looks into it from above
            v = dy / 8.2 + .22 * dx / 24.5
            c = STEEL[3] if v < -.55 else STEEL[4] if v < -.2 and e > .3 else STEEL[2] if v < .32 else STEEL[1] if v < .7 else STEEL[0]
            if lit and (v < -.55 or (e > .82 and dy < 2)): c = VOLT[1] if e > .8 else WHITE
            p[x, y] = WHITE if -16 < dx < -9 and -.42 < v < -.24 else c
    return outlined(im, DARK)


def bolts(p, size, frame, cx, ty, base, k=1.0, count=None):
    """Bolts that leap from the ring to all sides, one of them into the ground."""
    w, h = size; rnd = random.Random(frame * 13 + 5); lines = []
    for n in range(count or (5 if frame == 4 else 3 + frame % 2)):
        a = rnd.uniform(-math.pi - .35, .35) if n else rnd.choice((-math.pi - .1, .1)); start = (cx + math.cos(a) * 23 * k, ty + math.sin(a) * 6.5 * k); long = rnd.uniform(24, 40) * k
        end = (clamp(start[0] + math.cos(a) * long * 1.1, 3, w - 4), clamp(start[1] + math.sin(a) * long - rnd.uniform(0, 8) * k, 3, h - 4))
        if n == 0: end = (clamp(cx + (1 if math.cos(a) > 0 else -1) * rnd.uniform(30, 42) * k, 3, w - 4), base - rnd.uniform(0, 5))
        line = fork(start, end, rnd, long * .26, 4); lines.append(line); m = line[len(line) // 2]; b = math.atan2(end[1] - start[1], end[0] - start[0]) + rnd.choice((-1, 1)) * rnd.uniform(.5, 1.0)
        lines.append(fork(m, (clamp(m[0] + math.cos(b) * long * .42, 3, w - 4), clamp(m[1] + math.sin(b) * long * .42, 3, h - 4)), rnd, long * .1, 2))
        if n == 0: spark(p, size, int(end[0]), int(end[1]) - 1, True, VOLT[1])
    lines = [[(clamp(x, 3, w - 4), clamp(y, 3, h - 4)) for x, y in line] for line in lines]
    zap(p, size, lines, *VOLT, fat=7 if k == 1 else 0)
    for line in lines[::2]: spark(p, size, int(line[0][0]), int(line[0][1]), True, VOLT[1])


def sooty(im, glow=0.0):
    """What it looks like when it has burnt out: dark, with wire that still glows."""
    out = im.copy(); p = out.load()
    for y in range(im.height):
        for x in range(im.width):
            c = p[x, y]
            if not c[3] or c == DARK: continue
            p[x, y] = (255, 150, 40, 255) if noise(x // 2, y, 9) < glow and c in COPPER else (240, 80, 20, 255) if noise(x // 2, y, 9) < glow * 2 and c in COPPER else (int(c[0] * .4 + 16), int(c[1] * .4 + 12), int(c[2] * .4 + 20), 255)
    return out


def tesla_coil(frame):
    """It rises out of the ground, hurls bolts from its ring and burns out."""
    w, h = 92, 136; cx, base = 46, 132; lit = 4 <= frame < 10; body = coil(lit); sink = (72, 44, 18, 0, 0, 0, 0, 0, 0, 0, 2, 26)[frame]
    if frame >= 10: body = sooty(body, (.05, .015)[frame - 10])
    im, p = blank(w, h); size = (w, h); im.paste(body.crop((0, 0, w, h - 1 - sink)), (0, sink)); ty = RING[1] + sink
    heap = (1.5, 1.3, 1.1, .8, .7, .7, .7, .7, .7, .7, .8, 1.2)[frame]
    for side, far, n in ((-1, 20, 1), (1, 19, 2), (-1, 6, 3), (1, 5, 4)): mound(p, size, cx + side * far, base + 2, (9 if n < 3 else 7) * heap, (5.5 if n < 3 else 3.4) * heap, n + frame // 4, SOIL)
    rnd = random.Random(frame + 40)
    for n in range((8, 6, 4, 0, 0, 0, 0, 0, 0, 0, 0, 3)[frame]):          # earth flies as it comes up
        x, y = int(cx + rnd.uniform(-30, 30)), int(base - rnd.uniform(6, 24)); put(p, size, x, y, SOIL[3], True); put(p, size, x + 1, y, SOIL[2], True); put(p, size, x, y + 1, SOIL[0], True); put(p, size, x + 1, y + 1, SOIL[0], True)
    if frame == 3: bolts(p, size, 3, cx, ty, base, count=1)
    if lit:
        bolts(p, size, frame, cx, ty, base)
        for n in range(3):          # sparks creep over the winding
            y = int(lerp(ty + 14, base - 34, rnd.random())); x = cx + rnd.randrange(-6, 4); zap(p, size, [[(x, y), (x + 3, y + 2), (x + 1, y + 4), (x + 4, y + 6)]], WHITE, VOLT[1])
    if frame >= 10:          # smoke
        smoke(p, size, lambda x, y: (1 - math.hypot((x - cx - 4) / 26, (y - ty + 4) / 34)) * (.75 + .3 * (frame - 10)), frame, 5, SMOKE)
        for n in range(4): x, y = int(cx + rnd.uniform(-22, 22)), int(ty + rnd.uniform(-4, 30)); spark(p, size, x, y, n % 2 == 0, (255, 170, 60, 255))
    return tidy(im)


def surge_arc(frame):
    """A bundle of blue-white arcs leaps out of the ground in a high bow and dives back in."""
    w, h = 68, 84; im, p = blank(w, h); size = (w, h); a, b = ((0, .34), (0, .72), (0, 1), (0, 1), (0, 1), (.12, 1), (.42, 1), (.68, 1), (.87, 1))[frame]; rnd = random.Random(frame * 11 + 2); lines = []; feet = ((10, 79), (58, 79))
    def at(u, off=0.0): x = lerp(feet[0][0], feet[1][0], u); y = 79 - 66 * 4 * u * (1 - u); s = math.atan2(-66 * 4 * (1 - 2 * u), 48); return x - math.sin(s) * off, y + math.cos(s) * off
    for n in range(4 if frame in (2, 3) else 3 if frame < 7 else 2):
        wide = (0, 8, -8, 5, -5)[n]; wave = rnd.uniform(0, TAU); pts = []
        for i in range(15):
            u = lerp(a, b, i / 14); pts.append(at(u, ((wide * math.sin(u * 9 + wave) if n else 0) + rnd.uniform(-3.2, 3.2)) * math.sin(math.pi * clamp((u - a) / max(.05, b - a) * .9 + .05)) ** .6 if 0 < i < 14 else 0))
        pts = [(clamp(x, 2, w - 3), clamp(y, 2, h - 3)) for x, y in pts]; lines.append(pts)
        if n < 2 and 1 <= frame <= 6:          # twigs that end in the air
            m = pts[rnd.randrange(4, 11)]; ang = rnd.uniform(0, TAU); lines.append(fork(m, (clamp(m[0] + math.cos(ang) * 9, 2, w - 3), clamp(m[1] + math.sin(ang) * 9, 2, h - 3)), rnd, 3, 2))
    for n, (x, y) in enumerate(feet):          # the ground is scorched where it leaves and enters
        on = (a == 0 and frame < 6) if n == 0 else b == 1
        for j in range(-2, 3):
            for i in range(-6, 7):
                e = math.hypot(i / 6, j / 2.2) + (noise(i // 2, j, n) - .5) * .5
                if e < 1 and (on or frame > 4 or n == 0): put(p, size, x + i, y + j + 1, (24, 20, 40, 255) if e < .55 else (40, 40, 90, 170), True)
        if on:
            for i in range(-7, 8): put(p, size, x + i, y + 1, WHITE if abs(i) < 4 else VOLT[1], True)
            for s in range(4): sx, sy = x + rnd.randrange(-10, 11), y - rnd.randrange(3, 13); put(p, size, sx, sy, WHITE, True); put(p, size, sx, sy + 1, VOLT[1], True); free(p, size, sx, sy + 2, VOLT[2])
    zap(p, size, lines[1:], VOLT[1], (84, 150, 255, 255)); zap(p, size, lines[:1], *VOLT, fat=999 if frame < 6 else 0)
    if frame == 2:
        for n in range(5): x, y = at(.2 + n * .15, rnd.uniform(-12, 12)); spark(p, size, int(clamp(x, 3, w - 4)), int(clamp(y, 3, h - 4)), True, VOLT[1])
    return tidy(im)


CABLE = ((10, 10, 22, 255), (30, 32, 52, 255), (52, 58, 86, 255), (98, 108, 146, 255), (160, 172, 208, 255))          # line, shade, body, light, rim
LIVE = ((24, 60, 190, 255), (70, 150, 248, 255), (150, 220, 255, 255), (226, 248, 255, 255), WHITE)
CHAR = ((24, 18, 22, 255), (46, 32, 28, 255), (44, 28, 24, 170), (82, 58, 40, 150))
CABLES = (((-101, -16), (-76, -30), (-51, -19), (-41, 3), (-58, 14), (-71, 0), (-53, -15), (-25, -11), (0, -2), (26, -14), (54, -31), (80, -27), (99, -38)),
          ((-97, 31), (-70, 22), (-44, 35), (-16, 28), (6, 11), (30, 6), (51, 20), (45, 39), (25, 41), (20, 24), (44, 12), (74, 19), (99, 8)),
          ((-21, -65), (-8, -45), (-23, -29), (-7, -12), (10, 8), (2, 30), (15, 48), (-5, 63)),
          ((96, 44), (78, 52), (62, 46), (58, 58)),
          ((-88, -52), (-70, -46), (-62, -56), (-44, -50)))


@functools.lru_cache(None)
def cable_parts(size, seed):
    """Where the cables lie and how much the grass around them is scorched."""
    w, h = size; mx, my = w / 2, h / 2; lines = [smooth([(mx + x * .92 * w / 208, my + y * .97 * w / 208) for x, y in points], 10) for points in CABLES]; burn = [0.0] * (w * h)
    for n, line in enumerate(lines):
        for i in range(0, len(line), 4):
            x, y = line[i]; r = 7 + 6 * noise(n, i, seed)
            for py in range(max(0, int(y - r * FLAT)), min(h, int(y + r * FLAT) + 1)):
                for px in range(max(0, int(x - r)), min(w, int(x + r) + 1)):
                    v = 1 - math.hypot((px - x) / r, (py - y) / (r * FLAT))
                    if v > burn[py * w + px]: burn[py * w + px] = v
    burn = [v and v + (soft(i % w / 6, i // w / 4.5, seed) - .5) * .9 + (soft(i % w / 2.2, i // w / 2, seed + 1) - .5) * .3 for i, v in enumerate(burn)]
    return lines, burn


def surge_web(frame, size=(208, 150), seed=4):
    """Thick loose cables lie in curves on scorched grass. They glow where the current runs through them."""
    grown, beat, fade = stage(frame, 5, 3); w, h = size; im, p = blank(w, h); lines, burn = cable_parts(size, seed); mx, my = w / 2, h / 2; reach = grown * w * .52
    for i, v in enumerate(burn):
        x, y = i % w, i // w
        if v < .3 or math.hypot(x - mx, (y - my) / FLAT) > reach + 6: continue
        if fade == 2 and v < .5: continue
        p[x, y] = (CHAR[0] if noise(x // 2, y // 2, seed) < .6 else CHAR[1]) if v > .62 and fade < 2 else CHAR[2] if v > .42 else CHAR[3]
        if .3 < v < .4 and noise(x // 2, y // 3, seed, 2) < .3 and not fade: p[x, y] = (150, 128, 58, 255) if y % 3 else (92, 76, 36, 255)          # dry blades at its edge
    f = Field(w, h); ends = []; near = lambda at: math.hypot(at[0] - mx, (at[1] - my) / FLAT) <= reach
    for n, line in enumerate(lines):
        last = None
        for i, at in enumerate(line):
            if last and near(at) and near(last): f.line(last, at, 2.5, 2.5, (i - 1) / (len(line) - 1) * 100, i / (len(line) - 1) * 100, n * .1 + i * .001, n + 1)
            last = at
        ends += [(line[0], line[1], n)] * near(line[0]) + [(line[-1], line[-2], n + 5)] * near(line[-1])
    live = lambda n, t: frame == 4 or (beat is not None and abs((t - beat * 33 - n * 21) % 100 - 50) > 34)
    hot = []
    for i, d in enumerate(f.d):
        if d > 0 or f.id[i] < 1: continue
        x, y = i % w, i // w; tone = lit_tone(f, i); n = f.id[i] - 1; on = live(n, f.t[i]) and not fade
        if on: hot.append((x, y))
        p[x, y] = LIVE[tone] if on else (COPPER[3] if tone > 1 else COPPER[1]) if int(f.t[i]) % 13 == 6 else CABLE[tone] if fade < 2 else veil(CABLE[min(tone, 2)], 170)
    for x, y in hot:          # their light on the ground
        for i, j in ((2, 0), (-2, 0), (0, 2), (0, -2), (1, 1), (-1, 1), (1, -1), (-1, -1), (1, 0), (-1, 0), (0, 1), (0, -1)):
            if 0 <= x + i < w and 0 <= y + j < h and p[x + i, y + j][3] < 255: p[x + i, y + j] = (110, 190, 255, 150)
    rnd = random.Random(frame * 5 + seed)
    for (x, y), (bx, by), n in ends if not fade else ():          # bare wire at their ends, where sparks jump
        a = math.atan2(y - by, x - bx)
        for s in (-.6, 0, .6): ex, ey = x + math.cos(a + s) * 5, y + math.sin(a + s) * 5; [put(p, size, cx_, cy_, COPPER[3] if q else COPPER[4], True) for q, (cx_, cy_) in enumerate(walked([(x, y), (ex, ey)])[2:])]
        if beat is not None and (n + beat) % 2 == 0 or frame == 4:
            end = (clamp(x + math.cos(a + rnd.uniform(-1, 1)) * rnd.uniform(9, 16), 3, w - 4), clamp(y + math.sin(a + rnd.uniform(-1, 1)) * rnd.uniform(6, 11), 3, h - 4))
            zap(p, size, [fork((x + math.cos(a) * 4, y + math.sin(a) * 4), end, rnd, 4, 3)], *VOLT); spark(p, size, int(end[0]), int(end[1]), True, VOLT[1])
    return tidy(im)


# Star dust ------------------------------------------------------------------------------------------------------------------------
ROSE = ramp("6c1c4c b84878 ec7ca0 ffb0c0 ffe4e4")          # line, shade, body, light, core
GOLD = ramp("7a4410 c88420 f4b840 ffe080 fff8d0")
PLUM = (92, 36, 84, 255)
TWINKLE = (PLUM, GOLD[2], GOLD[3], GOLD[4], WHITE)
CREAM = (255, 246, 214, 255)
SAND = (ROSE[1], ROSE[2], ROSE[3], (250, 196, 150, 255), GOLD[3], GOLD[4])          # from the shaded side of a ripple to its crest
STRANDS = {1: (PLUM, ROSE[1], ROSE[2], ROSE[3], CREAM), 2: (PLUM, GOLD[1], GOLD[2], GOLD[3], CREAM), 3: (PLUM, ROSE[2], GOLD[3], GOLD[4], WHITE), 4: (GOLD[3], GOLD[4], CREAM, WHITE, WHITE)}
RISE = (28, 60, 66, 66, 66, 66, 64, 50, 28, 0, 0, 0)          # how high the column stands
SPREAD = (0, .16, .34, .64, .9, 1, 1, 1, 1, 1, 1, 1)          # how far the arcs have come
SHED = (0, 0, 0, 0, 0, 0, .12, .32, .52, .7, .86, 1)          # how much of them has fallen
ARCS = ((-31, 7, .9), (-25, 12, 1), (-18, 6, .86), (-11, 13, 1), (-5, 8, .8), (5, 9, .82), (11, 14, 1), (18, 6, .88), (25, 12, 1), (31, 8, .92))          # where to, how high above the column, how deep
SPOTS = ((-21, -80, 5.4), (19, -84, 4.6), (-13, -50, 4.2), (27, -56, 5.4), (-28, -36, 4.4), (14, -36, 4), (-4, -88, 4.2))          # stars: where, how large
GLINTS = ((-62, -14), (48, -28), (58, 20), (-40, 32), (4, -44), (-84, 12), (84, -4), (12, 46), (-26, -34), (30, 4))
HEAP = (3, 5, 6, 7, 7, 8, 8, 8, 8, 8, 7, 7)


def stardust_geyser(frame):
    """A fountain of sand with a body: three strands wind around each other as a glowing column and open at the top into a wide umbrella of arcs that fall. Stars fly in it, a burst mound stays."""
    w, h = 72, 100; im, p = blank(w, h); size = (w, h); cx, base = 36, 94; high = RISE[frame]; top = base - high; crown = base - 66; turn = frame * .85; f = Field(w, h)
    for i in range(3 if high > 6 else 0):          # the column
        last = None
        for y in range(base, top - 1, -2):
            u = (base - y) / 66; a = (base - y) / (9.5 + 2 * math.sin(i * 2.1 + y / 17)) + i * TAU / 3 + turn; at = (cx + math.sin(a) * (4.6 + 5.4 * u ** 3) * (.6 + .4 * min(1, u * 3)), y); r = (3.6 + .8 * math.sin(y / 6 + i * 2)) * min(1, .45 + (y - top) / 12) * (1.3 - .3 * min(1, u * 4))
            if last: f.line(last[0], at, last[1], r, 0, 0, math.cos(a) + i * .01, i + 1, fine=.7)
            last = (at, r)
    if high > 6: f.line((cx, base), (cx, top + 5), 3, 1.6, 0, 0, 0, 4, fine=.7)          # its bright core shows between the strands
    frosted(p, f, STRANDS)
    for y in range(top, base):          # it is sand: grains are missing, grains shine
        for x in range(cx - 16, cx + 17):
            if p[x, y][3] and p[x, y] != PLUM:
                g = noise(x, y + frame * 3, 4)
                if g < .05 and y < base - 8: p[x, y] = NONE
                elif g > .93: p[x, y] = WHITE
    s0, s1 = SHED[frame], SPREAD[frame]
    for n, (far, rise, drop) in enumerate(ARCS if s1 > s0 else ()):          # the umbrella
        end = None
        for j in range(int(s0 * 90), int(s1 * 90) + 1):
            t = j / 90; x = cx + far * (.26 + .74 * t) + math.sin(t * 5 + n) * 1.2 * t; y = crown - 4 * rise * t * (1 - t) + (base - 5 - crown) * drop * t * t
            if noise(j // 3, n, frame // 2) < .03 + t * .3: continue
            x, y = int(x), int(y); c = CREAM if t < .16 else GOLD[4] if t < .34 else GOLD[3] if t < .56 else ROSE[3] if t < .8 else ROSE[2]
            put(p, size, x, y, c, True); end = (x, y, c)
            if t < .7: put(p, size, x, y + 1, GOLD[3] if t < .34 else GOLD[2] if t < .5 else ROSE[2], True); put(p, size, x + 1, y, c, True); free(p, size, x, y + 2, PLUM); free(p, size, x + 1, y + 1, PLUM)
            else: free(p, size, x, y + 1, PLUM)
        if end and frame < 10:          # a larger grain flies ahead of each arc
            x, y, c = end
            for i, j, c in ((0, 0, CREAM), (1, 0, GOLD[3]), (0, 1, GOLD[2]), (1, 1, ROSE[1])): put(p, size, x + i, y + j + 1, c, True)
            free(p, size, x, y + 3, PLUM); free(p, size, x + 1, y + 3, PLUM)
    for x in range(cx - 22, cx + 23):          # the mound it has burst
        u = (x + .5 - cx) / 23; top_ = round(HEAP[frame] * (1 - u * u) ** .6 * (.45 + .9 * soft(x / 3.4, 7, 2)) * (.6 if abs(u) < .16 and high > 6 else 1)); foot = base + 4 - (noise(x // 3, 9) < .4)
        for j in range(top_ + 1): put(p, size, x, foot - j, PLUM if j == 0 or (j == top_ and abs(u) > .8) else (GOLD[4] if noise(x, 8) < .5 else GOLD[3]) if j == top_ else ROSE[1] if j == 1 else (ROSE[2], GOLD[2], ROSE[3])[int(noise(x, j, 6) * 3)], True)
    rnd = random.Random(frame + 20)
    for n in range((7, 9, 6, 3, 0, 0, 0, 0, 0, 0, 0, 0)[frame]):          # sand is thrown aside
        x, y = int(cx + rnd.choice((-1, 1)) * rnd.uniform(9, 26)), int(base - rnd.uniform(4, 16 + frame * 4))
        for i, j, c in ((0, 0, GOLD[4]), (1, 0, GOLD[3]), (0, 1, ROSE[2]), (1, 1, PLUM)): put(p, size, x + i, y + j, c, True)
    for n, (x, y, long) in enumerate(SPOTS):          # stars fly in it
        if not (2 + n % 3 <= frame <= 10 - n % 2): continue
        big = long * (.72, 1, .86)[(frame + n) % 3]; star(p, size, cx + x * min(1, SPREAD[frame] + .3), base + y + max(0, frame - 6) * 3, big, max(1.3, big * .3), -math.pi / 2, TWINKLE, 4)
    return tidy(im)


DUNES = ((-44, -14, 44, 15, 1), (38, 20, 50, 16, 1.1), (30, -34, 30, 11, .8))          # low dunes: where, how long, how wide, how high
WIND = .3          # where the wind blows to


@functools.lru_cache(None)
def sand_sheet(size, seed):
    """One patch of fine sand: per pixel how far out it lies (its rim is torn and blown out with the wind), where the ripples run, how high the low dunes are, how the sand is coloured."""
    w, h = size; c, s = math.cos(WIND), math.sin(WIND); out = []
    def lift(x, y): return sum(tall * math.exp(-(((x - w / 2 - dx) * c + (y - h / 2 - dy) / FLAT * s) / long) ** 2 - ((-(x - w / 2 - dx) * s + (y - h / 2 - dy) / FLAT * c) / wide) ** 2) for dx, dy, long, wide, tall in DUNES)
    for y in range(h):
        for x in range(w):
            dx, dy = x + .5 - w / 2, (y + .5 - h / 2) / FLAT; q = math.hypot(dx, dy) / (w * .47 * lobed(math.atan2(dy, dx), seed, .3)); a, b = dx * c + dy * s, -dx * s + dy * c
            torn = (soft(a / 26 + seed, b / 5, seed) - .5) * .5 * (.3 + q) + (soft(a / 9, b / 2.6, seed + 1) - .5) * .22
            torn += max(0, 1 - min(x, w - 1 - x, y * 1.3, (h - 1 - y) * 1.3) / 10) * .6          # nothing reaches the edge of the picture
            out.append((q + torn, (b + 22 * math.sin(a / 48 + .6) + 5 * math.sin(a / 19)) / 8, lift(x + 1.5, y + 1.5) - lift(x - 1.5, y - 1.5), soft(x / 30, y / 22, seed + 4)) if q < 1.25 else None)
    return out


def stardust_web(frame, size=(208, 150), seed=6):
    """One patch of fine rose and golden sand with a blown-out rim: long wind ripples that all follow one curve, low dunes, a small galaxy of glittering grains in its middle that turns."""
    grown, beat, fade = stage(frame, 5, 3); w, h = size; im, p = blank(w, h); step = beat if beat is not None else 0; reach = (.36, .6, .8, .94, 1)[frame] if frame < 5 else (1, .97, .9)[fade]; mx, my = w / 2, h / 2
    for i, cell in enumerate(sand_sheet(size, seed)):
        if not cell or cell[0] > reach: continue
        far, wave, slope, hue = cell; x, y = i % w, i // w; r = frac(wave - step / 3); g = noise(x, y, seed); rim = reach - far
        tone = 4 if r < .26 else 1 if r > .84 else 3 if hue > .45 else 2          # a light crest, a thin dark trough, sand between them that is gold here and rose there
        if slope > .04: tone = min(5, tone + (2 if slope > .11 else 1))          # the side of a dune the light falls on
        elif slope < -.04: tone = max(0 if slope < -.1 else 1, tone - (2 if slope < -.1 else 1))
        if g < .06 and tone < 5: tone += 1
        c = PLUM if rim < .025 and (y > my or g < .5) else ROSE[1] if rim < .06 else SAND[tone]
        p[x, y] = c if not fade and (rim > .1 or g > .25) else veil(c, 170) if fade < 2 or g > .35 else NONE
    if fade: return tidy(im)
    turn = step * math.pi / 3 + (frame * .5 if frame < 5 else 0); arms = clamp(grown * 1.6 - .4); dots = []
    for arm in (0, 1):          # the galaxy
        for j in range(int(30 * arms)):
            a = j * .27 + arm * math.pi + turn; far = 5 + j * 1.05 + 1.5 * noise(j, arm, 3); x, y = int(mx + math.cos(a) * far), int(my + math.sin(a) * far * FLAT); lit = noise(j, arm, step) < .6
            if noise(j, arm, 7) < .22 and j > 3: continue
            for i_, j_ in ((-1, 0), (2, 0), (0, -1), (1, -1), (-1, 1), (2, 1), (0, 2), (1, 2)): put(p, size, x + i_, y + j_, PLUM if j_ > 0 else ROSE[1], True)
            dots.append((x, y, lit, j))
    for x, y, lit, j in dots: put(p, size, x, y, WHITE, True); put(p, size, x + 1, y, WHITE if lit else CREAM, True); put(p, size, x, y + 1, CREAM if lit else GOLD[4], True); put(p, size, x + 1, y + 1, GOLD[3], True)
    if arms > .3: star(p, size, mx, my, 6.5 if step != 1 else 5.4, 2, -math.pi / 2, TWINKLE, 4)
    for n, (x, y) in enumerate(GLINTS if frame >= 3 else ()):          # single stars flash up in turn
        if (n + step) % 3 == 0 or frame == 4: star(p, size, mx + x, my + y, 5.4 if n % 2 else 4.4, 1.5, -math.pi / 2, TWINKLE, 4)
        elif (n + step) % 3 == 1: spark(p, size, int(mx + x), int(my + y), True, GOLD[4]); put(p, size, int(mx + x), int(my + y) + 2, ROSE[1], True)
    return tidy(im)


def dust_star(frame):
    """A small star that twinkles."""
    im, p = blank(14, 14); long = (3, 4.3, 5.5, 5.5, 4.3, 3.4)[frame]; star(p, (14, 14), 7, 7, long, max(1.1, long * .3), -math.pi / 2, TWINKLE, 4)
    if frame in (2, 3):
        for i, j in ((-2, -2), (2, -2), (-2, 2), (2, 2)): put(p, (14, 14), 7 + i - (i > 0), 7 + j - (j > 0), GOLD[3] if frame == 2 else ROSE[2], True)
    return im


# Fire roller ----------------------------------------------------------------------------------------------------------------------
FLAME = (FIRE[0], FIRE[2], FIRE[4], FIRE[5])          # for small flames: edge, body, light, core
EMBER = ((70, 10, 12, 170), (120, 20, 12, 170), (48, 8, 14, 255))
SOOT = ((26, 18, 20, 255), (44, 30, 26, 255), (66, 44, 34, 255))
ASH = (150, 140, 136, 255)
TURN = (math.radians(150), math.radians(1000), .115)          # where the roll of flames begins and ends, how fast it winds inwards
BACK = ((160, 14, 7), (181, 21, 9), (203, 15, 8), (229, 19, 9), (252, 11, 7))          # flames on its back: where, how high, how wide
FOOT = ((30, 6, 4), (38, 10, 5), (46, 8, 5), (54, 14, 6.5), (62, 7, 4.5), (70, 11, 5.5), (79, 15, 6.5), (87, 8, 4.5), (94, 11, 5), (101, 5, 3.5))          # flames on the ground: where, how high, how wide


def tongue(v): return max(0.0, .6 * math.sin(v) + .4 * math.sin(2 * v + 1.3)) ** 1.2


def roll(p, size, cx, cy, k, phase, last, tear=.1, core=True, wind=TURN[2], lean=0.0):
    """Flames that wind inwards around a middle, their tongues trail against the turn. `lean`: how far it leans ahead."""
    w, h = size; first = TURN[0]
    for y in range(h):
        for x in range(w):
            dy = y + .5 - cy; dx = x + .5 - cx + dy * lean; r = math.hypot(dx, dy)
            if r > 58 * k: continue
            th = math.atan2(dy, dx) % TAU; best = -9.0; rim = 0.0
            for n in range(4):
                phi = th + TAU * n
                if phi < first - .5 or phi > last: continue
                u = (phi - first) / (last - first); arm = 40 * k * math.exp(-wind * (phi - first)); girth = (7.4 * (1 - max(0, u)) ** .8 + 1.1) * k * clamp((phi - first + .5) * 1.2 + .1)
                if not rim: rim = arm
                o = r - arm
                wide = girth * (1 + (1.9 if u < .5 else .5) * tongue(phi * 5 + o * .26 / k - phase)) if o > 0 else girth * (.78 + .22 * math.sin(phi * 7 + phase))
                v = 1 - abs(o) / wide
                if v > best: best, at, off, thick = v, phi, o, girth
            if best > 0:
                if (best < .55 or tear > .3) and .5 + .5 * math.sin(at * 4 - phase * 2 + off * .3 / k) < tear: continue          # gaps in it
                p[x, y] = cut(best * (.72 + .28 * min(1, thick / (5 * k))), (.1, .3, .5, .7), (FIRE[1], FIRE[2], FIRE[3], FIRE[4], FIRE[5]))
            elif core and rim and r < rim and not p[x, y][3]:          # the dark glowing core between the turns
                g = soft(x / (5 * k) + math.cos(phase) * .6, y / (4 * k) + math.sin(phase) * .6, 3)
                if r < 6 * k: p[x, y] = EMBER[2] if g < .66 else FIRE[1]
                elif g > .44: p[x, y] = EMBER[0] if g < .6 else EMBER[1]


def fire_roller(frame, k=1.0):
    """A breaking roll of fire that rolls to the right: flames curl over and in on themselves around a dark glowing core, tongues stream back from it."""
    w, h = round(116 * k), round(96 * k); im, p = blank(w, h); size = (w, h); cx, cy, base = 71 * k, 56 * k, h - 3; phase = TAU * frame / 6; lean = .2
    for i, (turn, high, wide) in enumerate(BACK):          # the flames that stream back from it
        a = math.radians(turn); far = (40 * math.exp(-TURN[2] * (a - TURN[0])) + 1) * k; y = cy + math.sin(a) * far; x = cx + math.cos(a) * far - (y - cy) * lean
        lick(p, size, round(x), round(y), max(4, round((high + 5 * math.sin(phase + i * 2.1)) * k)), wide * k, -3.4 - .6 * math.sin(phase + i), FLAME)
    for n in range(4 if k > .6 else 0):          # scraps that tear off
        age = (frame + n * 2) % 6; x = (26 - n * 4 - age * 4) * k; y = (40 + n * 9 - age * 3.4 - n % 2 * 16) * k
        if age < 5 and x > 5: lick(p, size, round(x), round(y), max(3, round((9 - age * 1.4) * k)), (4.6 - age * .5) * k, -2.6, FLAME)
    roll(p, size, cx, cy, k, phase, TURN[1], .1, True, TURN[2], lean)
    for i, (x, high, wide) in enumerate(FOOT):          # uneven flames under it, so that it does not stand on a cut
        lick(p, size, round(x * k), base - (i % 3 == 1), max(2, round((high + 4 * noise(i, frame) - 2) * k)), wide * k, -1.2 - noise(i, 3), FLAME)
    rnd = random.Random(frame)
    for n in range(6 if k > .6 else 0): x, y = round(rnd.uniform(6, 40)), round(rnd.uniform(10, 70)); free(p, size, x, y, FIRE[4]); free(p, size, x, y + 1, FIRE[1])
    return tidy(lined(im, FIRE[0]))


def roller_hit(frame):
    """A small whirl of flames that opens, tears and burns out."""
    w = h = 48; im, p = blank(w, h); size = (w, h); k = (.2, .3, .38, .43, .46, .47)[frame]; rnd = random.Random(frame + 3)
    roll(p, size, 24, 24, k, frame * 1.15, math.radians(690), (.1, .12, .2, .34, .52, .72)[frame], False)
    if frame < 2: star(p, size, 24, 24, 7 - frame * 2, 2.2, .4, (FIRE[1], FIRE[3], FIRE[4], FIRE[5], WHITE), 4)
    for n in range((4, 6, 7, 6, 5, 3)[frame]):          # sparks
        a = rnd.uniform(0, TAU); d = 40 * k + rnd.uniform(1, 5); x, y = int(clamp(24 + math.cos(a) * d, 2, w - 3)), int(clamp(24 + math.sin(a) * d, 2, h - 4))
        put(p, size, x, y, FIRE[5] if frame < 4 else FIRE[3], True); put(p, size, x, y + 1, FIRE[2], True)
    return tidy(lined(im, FIRE[0]), 3)


def roller_trail(frame, size=(84, 40), seed=3):
    """A strip of grass that the roll has set on fire: it burns, glows at its rims and cools to ash."""
    w, h = size; im, p = blank(w, h); heat = (1, 1, .9, .7, .5, .3, .12, 0, 0)[frame]; lose = (0, 0, 0, 0, 0, .04, .1, .18, .28)[frame]; tops = []
    for y in range(1, h - 1):
        for x in range(1, w - 1):
            dx, dy = (x + .5 - w / 2) / (w * .42), (y + .5 - h * .6) / (h * .3)
            e = 1 - math.hypot(dx, dy) + (soft(x / 9 + seed, y / 4.5, seed) - .5) * .5 + (soft(x / 3.5, y / 2.5, seed + 1) - .5) * .3 - lose
            if e <= 0: continue
            g = noise(x // 2, y // 2, seed, frame // 2); grit = soft(x / 5, y / 3.5, seed + 4)
            if e < .09: c = (FIRE[5] if g < .4 else FIRE[4]) if heat > .8 else FIRE[3] if heat > .55 else FIRE[2] if heat > .3 else FIRE[1] if heat > .1 else SOOT[0]
            elif e < .16 and heat > .3: c = FIRE[1] if heat < .8 else FIRE[2]
            else: c = FIRE[3] if g < heat * .08 else ASH if frame > 4 and noise(x // 2, y, seed + 9) > .96 else SOOT[0] if grit < .45 else SOOT[1] if grit < .7 else SOOT[2]
            p[x, y] = c if frame < 7 else veil(c, 170)
            if e < .09 and dy < 0 and x % 8 == 3 and not p[x, y - 1][3]: tops.append((x, y))
    for n, (x, y) in enumerate(tops if frame < 4 else ()):
        if (n + frame) % 2 == 0: lick(p, size, x, y, (10, 9, 7, 5)[frame] - n % 3, 4, -1.5, FLAME)
    return tidy(lined(im, FIRE[0]) if heat > .1 else im)


@functools.lru_cache(None)
def burn(size, seed):
    """How late the fire reaches a place (it spreads in uneven bays), where islands stay green, how the coal is grained."""
    w, h = size; out = []
    for y in range(h):
        for x in range(w):
            dx, dy = x + .5 - w / 2, (y + .5 - h / 2) / FLAT; a = math.atan2(dy, dx); q = math.hypot(dx, dy) / (w * .5 * lobed(a, seed, .46))
            edge = max(0, 1 - min(x, w - 1 - x, y * 1.3, (h - 1 - y) * 1.3) / 12) * .6          # nothing reaches the edge of the picture
            out.append((q + edge + (soft(x / 17 + seed, y / 12, seed) - .5) * .5 + (soft(x / 6, y / 4.4, seed + 1) - .5) * .2, soft(x / 14 + 9, y / 9 + 4, seed + 2) - max(0, .3 - q), soft(x / 9, y / 6, seed + 3), a) if q < 1.3 else None)
    return out


def roller_web(frame, size=(200, 144), seed=9):
    """Burnt grass: the fire has eaten its way outwards in uneven bays, their rims still glow, islands of grass are left."""
    grown, beat, fade = stage(frame, 4, 4); w, h = size; im, p = blank(w, h); front = (.3, .55, .8, .93)[frame] if frame < 4 else .93; step = beat if beat is not None else frame; rims = []
    for i, cell in enumerate(burn(size, seed)):
        if not cell: continue
        late, isle, vein, a = cell; e = min(front - late, (.76 - isle) * .8)          # how far behind the fire this place lies
        if e <= 0: continue
        x, y = i % w, i // w; g = noise(x // 2, y, seed); wave = .5 + .5 * math.sin(a * 3 + late * 9 - step * TAU / 4)
        if fade: p[x, y] = (SOOT[0] if e < .05 else SOOT[1] if vein < .5 else SOOT[0]) if fade == 1 else veil(SOOT[1], 170) if g > .3 or e > .1 else NONE; continue
        if e < .045:          # the rim that glows
            hot = frame < 4 or wave > .45; p[x, y] = (FIRE[5] if e > .02 and wave > .8 else FIRE[4]) if hot and e > .012 else FIRE[3] if hot or e > .02 else FIRE[2]
            if hot and (x * 7 + y * 3) % 23 == 0: rims.append((x, y, wave))
        elif e < .075: p[x, y] = FIRE[1] if wave > .3 or frame < 4 else FIRE[0]
        elif abs(vein - .5) < .022 and wave > .5: p[x, y] = FIRE[2] if g < .5 else FIRE[1]          # seams that still glow
        else: p[x, y] = ASH if g > .975 else FIRE[2] if g < .012 * (3 if frame < 4 else 1) else SOOT[0] if vein < .42 else SOOT[1] if vein < .62 or g < .5 else SOOT[2]
    for n, (x, y, wave) in enumerate(rims):          # small flames on it
        if (n + step) % 3 == 0 and 8 < y and 3 < x < w - 4: lick(p, size, x, y, 5 + n % 4 + (3 if frame < 4 else 0), 3.4, .8 if n % 2 else -.8, FLAME)
    return tidy(lined(im, FIRE[0]) if not fade else im)


# Cold shock -----------------------------------------------------------------------------------------------------------------------
FUR = ramp("0c2a6c 2c78d0 7cc0f4 c8ecff ffffff")          # line, shade, body, light, rim
SNOUT = ramp("0c2a6c 5ca0e4 b0dcfa e8f8ff ffffff")
NAVY = (8, 20, 72, 255)
GLARE = (120, 255, 250, 255)
ROAR = (0, 0, 0, .2, .6, 1, 1, .8, 1, .5, 0, 0)
DARKER = {FUR[2]: FUR[1], FUR[3]: FUR[2], FUR[4]: FUR[3]}
LIGHTER = {FUR[1]: FUR[2], FUR[2]: FUR[3], FUR[3]: FUR[4]}


def facet(x, y): return noise((x + int(soft(x / 6, y / 6, 3) * 9) + y // 3) // 7, (y + int(soft(x / 6, y / 6, 4) * 9)) // 8, 7)          # uneven facets of ice: which one a pixel lies in


def frosted(p, f, tones):
    """Colours what the field holds, lit from the upper left: snow lies on the upper flanks, the lower ones are blue. tones[kind]: line, shade, body, light, rim."""
    w, d = f.w, f.d; n = len(d)
    for i, v in enumerate(d):
        if v > 0 or f.id[i] not in tones: continue
        t = tones[f.id[i]]; x, y = i % w, i // w
        if x in (0, w - 1) or i < w or i >= n - w or any(d[j] > 0 or (f.id[j] != f.id[i] and f.z[j] > f.z[i]) for j in (i - 1, i + 1, i - w, i + w)): p[x, y] = t[0]; continue
        r = f.r[i]; lit = -(d[i + 1] - d[i - 1]) - 1.2 * (d[i + w] - d[i - w]); deep = -v / max(r, .6)
        p[x, y] = t[(3 if lit > 0 else 2) if r < 2 else 4 if lit > 1.1 and deep < .5 else 3 if lit > .3 else 1 if lit < -.9 else 2]


def bear(frame):
    """A mighty bear of ice and snow that stands upright and roars, seen from the front. Its fur is made of icicles."""
    w, h = 136, 124; im, p = blank(w, h); size = (w, h); cx, base = 68, 118; roar = ROAR[frame]; lift = roar * 5 + (1.5 if frame % 2 else 0) * (roar > 0); f = Field(w, h); hx, hy = cx + 4, base - 91 - roar * 2
    at = lambda x, y: (cx + x, base + y)
    for side in (-1, 1):          # legs
        run(f, [at(side * 15, -26), at(side * 17, -13), at(side * 19, -6)], [12, 11, 9.5], 1, 1, 6); f.stamp(cx + side * 23, base - 5, 7.5, 0, 1.2, 1)
    run(f, [at(0, -27), at(1, -52), at(2, -75)], [25, 24, 20.5], 2, 2, 8)          # trunk
    for side, x, y in ((-1, -23, -42), (-1, -24, -54), (-1, -21, -30), (1, 24, -42), (1, 25, -55), (1, 22, -30)): blade(f, at(x, y), at(x + side * 8, y + 9), 3.2, 2, 2, .8)
    paws = []
    for side in (-1, 1):          # arms, spread wide
        pts = [at(side * 21 + 2, -72), at(side * 38 + 2, -61 - lift * .4), at(side * 49 + 1, -79 - lift)]; z = 3 + (side > 0) * .1; run(f, pts, [10.5, 9.5, 9.5], z, 3, 8); paw = at(side * 51 + 1, -84 - lift); f.stamp(*paw, 10, 0, z + .5, 3); paws.append((paw, side))
        for j in range(5):          # icicles hang from them
            u = j / 4; x, y = (lerp(pts[0][0], pts[1][0], u * 2), lerp(pts[0][1], pts[1][1], u * 2)) if u < .5 else (lerp(pts[1][0], pts[2][0], u * 2 - 1), lerp(pts[1][1], pts[2][1], u * 2 - 1))
            blade(f, (x - side * 2, y + 7), (x + side * (1 + j % 2), y + 15 + 3 * (j % 2) + (2 if j == 2 else 0)), 3, z, 3, .8)
    for j in range(7):          # a ruff of icicles under its head
        a = math.radians(22 + j * 22.5); blade(f, (hx + math.cos(a) * 12, hy + 4 + math.sin(a) * 11), (hx + math.cos(a) * 19, hy + 5 + math.sin(a) * (22 + 3 * (j % 2))), 3.4, 4.4, 4, .8)
    f.stamp(hx, hy, 16.5, 0, 5, 4); f.stamp(hx - 13, hy - 13, 5.6, 0, 5, 4); f.stamp(hx + 13, hy - 14, 5.6, 0, 5, 4)
    f.stamp(hx + 4, hy + 6, 8.6, 0, 6, 5); f.stamp(hx + 4, hy + 9 + roar * 4, 6.6, 0, 6, 5)
    frosted(p, f, {1: FUR, 2: FUR, 3: FUR, 4: FUR, 5: SNOUT})
    for i, d in enumerate(f.d):          # rows of icicles in its fur
        if d > -1.6 or f.id[i] not in (1, 2, 3): continue
        x, y = i % w, i // w
        v = facet(x, y)
        if v > .7: p[x, y] = LIGHTER.get(p[x, y], p[x, y])
        elif v < .3 or v != facet(x + 1, y + 1): p[x, y] = DARKER.get(p[x, y], p[x, y])
    for (x, y), side in paws:          # claws
        for j in range(4):
            a = -math.pi / 2 - side * .5 + (j - 1.5) * .4; cells = walked([(x + math.cos(a) * 9, y + math.sin(a) * 9), (x + math.cos(a) * 20, y + math.sin(a) * 20 + 1)])
            for n, (qx, qy) in enumerate(cells):
                put(p, size, qx, qy, WHITE if n else FUR[3], True)
                if n < len(cells) - 2: put(p, size, qx + 1, qy, FUR[2], True)
    for side in (-1, 1):
        for j in range(3): x = cx + side * 23 + (j - 1) * 5; put(p, size, x, base + 1, WHITE, True); put(p, size, x, base + 2, WHITE, True); put(p, size, x + 1, base + 1, FUR[0], True); put(p, size, x - 1, base + 1, FUR[0], True); put(p, size, x, base + 3, FUR[0], True)
    for side, ex in ((-1, hx - 6), (1, hx + 6)):          # the face
        ey = int(hy - 4)
        for i in range(-2, 3): put(p, size, int(ex) + i, ey - 1, NAVY, True); put(p, size, int(ex) + i, ey + 1, NAVY, True); put(p, size, int(ex) + i, ey, GLARE if abs(i) < 2 else NAVY, True)
        put(p, size, int(ex) - side, ey, WHITE, True)
        for i in range(7): put(p, size, int(ex) - side * (i - 3), ey - 5 + (i + 1) // 2, NAVY, True); put(p, size, int(ex) - side * (i - 3), ey - 4 + (i + 1) // 2, NAVY, True)
    mx, my = int(hx + 4), int(hy + 2)
    for i in range(-2, 2):
        for j in range(2): put(p, size, mx + i, my + j, NAVY, True)
    put(p, size, mx - 1, my, FUR[2], True)
    if roar < .3:
        for i in range(-4, 4): put(p, size, mx + i, my + 6 + (abs(i) > 2), NAVY, True)
    else:
        deep = 2 + roar * 4.2
        for y in range(int(my + 4), int(my + 6 + deep * 2)):
            for x in range(mx - 7, mx + 7):
                e = math.hypot((x + .5 - mx) / 5.6, (y + .5 - (my + 5 + deep)) / deep)
                if e < 1: put(p, size, x, y, NAVY if e > .6 or y < my + 5 + deep else (84, 40, 130, 255), True)
        for fx in (-4, 3):          # fangs
            for j in range(3): put(p, size, mx + fx, int(my + 5) + j, WHITE, True)
            put(p, size, mx + fx + (1 if fx < 0 else -1), int(my + 5), WHITE, True); put(p, size, mx + fx + (1 if fx < 0 else -1), int(my + 4 + deep * 2), WHITE, True)
    return im


def frost_bear(frame):
    """It rises out of the snow, roars so that its breath steams, and crumbles to snow again."""
    w, h = 136, 124; cx, base = 68, 118; body = lined(bear(frame), FUR[0]); sink = (84, 54, 26, 5, 0, 0, 0, 0, 0, 0, 0, 0)[frame]; im, p = blank(w, h); size = (w, h)
    if frame >= 10: body = shatter(body, cx, base - 50, frame - 9, 5, 7, 3.2, 2.2, (.25, .55)[frame - 10])
    im.paste(body.crop((0, 0, w, h - 2 - sink)), (0, sink)); roar = ROAR[frame]; rnd = random.Random(frame * 3 + 1)
    heap = (1.5, 1.4, 1.2, 1, .8, .8, .8, .8, .8, .8, 1.3, 1.6)[frame]
    puffs(p, size, [(cx + x, base + 9 - r * .3 * heap + y, r * heap) for x, y, r in ((-33, 0, 13), (-9, 3, 10), (12, 4, 9), (34, 0, 14), (-49, 5, 8), (51, 6, 7))], POWDER)
    for n in range((9, 8, 6, 3, 0, 0, 0, 0, 0, 0, 7, 10)[frame]):          # lumps of snow fly
        x, y = int(cx + rnd.uniform(-46, 46)), int(base - rnd.uniform(8, 40 if frame < 10 else 90)); put(p, size, x, y, WHITE, True); put(p, size, x + 1, y, POWDER[1], True); put(p, size, x, y + 1, POWDER[2], True); put(p, size, x + 1, y + 1, POWDER[2], True)
    if roar > .5:          # its breath
        for i in range(3):
            t = ((frame - 4 + i * 2) % 6) / 6; puffs(p, size, [(cx + 22 + t * 26, base - 86 - t * 20, 3.5 + t * 6.5), (cx + 26 + t * 29, base - 82 - t * 15, 2.5 + t * 4.5)], STEAM, i + frame // 2, .3, False)
    return tidy(im)


BLADES = ((-64, 28, 4.6), (-40, 42, 6.2), (-15, 58, 7.4), (9, 49, 6.8), (31, 44, 6), (56, 33, 5), (-82, 17, 3.8), (78, 19, 3.8))          # how far it leans, how long, how wide
SHOOT = (.36, .76, 1, 1, 1, 1, 1, 1, 1, 1)


def ice_blade(p, size, foot, lean, long, wide, part=0, snap=.5, slide=(0, 0)):
    """A blade of ice. part 1: only what stands below its slanted break, part 2: what lay above, moved by `slide`."""
    c, s = math.sin(lean), -math.cos(lean); fx, fy = foot[0] + (slide[0] if part == 2 else 0), foot[1] + (slide[1] if part == 2 else 0)
    for y in range(int(min(fy, fy + s * long) - wide - 1), int(max(fy, fy + s * long) + wide + 2)):
        for x in range(int(min(fx, fx + c * long) - wide - 1), int(max(fx, fx + c * long) + wide + 2)):
            dx, dy = x + .5 - fx, y + .5 - fy; u = (dx * c + dy * s) / long
            if not 0 <= u < 1: continue
            v = (-dx * s + dy * c) / (wide * (1 - u) ** .8 + .35)
            if abs(v) > 1: continue
            above = u > snap + v * .14
            if (part == 1 and above) or (part == 2 and not above): continue
            edge = part and abs(u - snap - v * .14) < .035
            put(p, size, x, y, WHITE if edge or (-.72 < v < -.42 and u < .85) else ICE[1] if u < .1 else ICE[4] if v < -.05 else ICE[3] if v < .2 and u > .5 else ICE[2] if v < .62 else ICE[1], True)


def cold_burst(frame):
    """The shock tears a fan of ice blades and snow out of the ground. They break at slanted cuts and fall."""
    w, h = 72, 72; im, p = blank(w, h); size = (w, h); cx, base = 36, 68; rnd = random.Random(frame + 9); broke = max(0, frame - 5)
    for n in (6, 7, 0, 5, 1, 4, 3, 2):
        lean, long, wide = BLADES[n]; lean = math.radians(lean); foot = (cx + math.sin(lean) * 5 + (n - 3.5) * 1.2, base - abs(math.sin(lean)) * 1.5); long *= SHOOT[frame] * (1.06 if frame == 2 else 1); snap = (.5, .42, .58, .46, .52, .4, .6, .55)[n]
        if frame >= 9 and n % 2: continue
        if not broke or (n % 3 == 0 and broke < 2): ice_blade(p, size, foot, lean, long, wide); continue
        ice_blade(p, size, foot, lean, long, wide, 1, snap)
        side = 1 if lean > 0 else -1; fall = broke - (1 if n % 3 == 0 else 0)
        if fall < 4 and not (fall == 3 and n % 2): ice_blade(p, size, foot, lean + side * fall * .08, long, wide, 2, snap, (side * fall * .7, fall * fall * 2 + fall))
    im = lined(im, ICE[0]); p = im.load()
    reach = (.5, 1, 1.3, 1.5, 1.5, 1.4, 1.3, 1.3, 1.2, 1)[frame]; low = (0, 0, 0, 0, 0, 1, 2, 3, 4, 5)[frame]
    puffs(p, size, [(cx + x * min(1.1, reach), base + 6 + low - r * .4, r * (.75 + .25 * min(1, reach))) for x, r in ((-19, 7.5), (-5, 7), (10, 7.5), (22, 6.5))], POWDER, 2, .26)
    for n in range((6, 12, 14, 10, 6, 3, 5, 6, 4, 2)[frame]):          # snow and splinters fly
        a = rnd.uniform(-math.pi * .95, -math.pi * .05); d = rnd.uniform(10, 26) * reach; x, y = int(clamp(cx + math.cos(a) * d * 1.2, 2, w - 4)), int(clamp(base - 4 + math.sin(a) * d * 1.5 + broke * 4, 2, h - 4))
        put(p, size, x, y, WHITE, True); put(p, size, x + 1, y, ICE[3], True); put(p, size, x, y + 1, ICE[1], True); put(p, size, x + 1, y + 1, ICE[0], True)
    if frame in (2, 3):
        for n in (1, 2, 3, 4): lean, long, wide = BLADES[n]; lean = math.radians(lean); spark(p, size, int(cx + math.sin(lean) * (long + 4)), max(2, int(base - math.cos(lean) * (long + 2))), frame == 2, ICE[4])
    return tidy(im)


SHEET = ((12, 42, 108, 255), (28, 92, 200, 255), (60, 150, 232, 255), (132, 208, 248, 255), (208, 244, 255, 255))          # blue ice: its edge, deep, body, where it mirrors, glare
DRIFT = ((84, 120, 184, 255), (150, 184, 226, 255), (200, 222, 246, 255), WHITE)
CLAWS = ((-26, -7, .6, 30), (24, 9, 3.5, 26))          # where a paw has struck the ice, which way, how long


@functools.lru_cache(None)
def shock_parts(size, seed):
    """Per pixel: how far out it lies, the edge of the ice, how the ice mirrors, where a drift of snow lies, how dense the snow is, its direction."""
    w, h = size; out = []
    for y in range(h):
        for x in range(w):
            dx, dy = x + .5 - w / 2, (y + .5 - h / 2) / FLAT; a = math.atan2(dy, dx); q = math.hypot(dx, dy) / (w * .49 * lobed(a, seed, .3))
            out.append((q, q / .66 + (soft(x / 15, y / 10, seed) - .5) * .5, soft((x + y * 1.3) / 8, (x - y) / 44, seed + 1), q * 4.4 - soft(x / 22, y / 15, seed + 3) * 2.2, soft(x / 18 + 5, y / 12 + 3, seed + 5), soft(a / TAU * 64, q * 2.5, seed + 6) if a > -3.1 else .5) if q < 1.12 else None)
    return out


def cold_shock_web(frame, size=(208, 150), seed=8):
    """Blue ice laid bare by the shock: the snow has been blown outwards in waves, claws have scored the ice."""
    grown, beat, fade = stage(frame, 4, 4); w, h = size; im, p = blank(w, h); step = beat if beat is not None else 0; reach = (.4, .68, .9, 1.04)[frame] if frame < 4 else 1.04; bare = set()
    for i, cell in enumerate(shock_parts(size, seed)):
        if not cell: continue
        q, ice, mirror, wave, dense, ray = cell; x, y = i % w, i // w
        if q > reach: continue
        if ice < min(1, reach * 1.6 - .2):          # the ice
            g = noise(x // 2, y // 2, seed)
            if fade == 2 and (mirror < .5 or g < .3): continue
            c = SHEET[0] if ice > .95 else SHEET[1] if ice > .86 or mirror < .3 else SHEET[4] if mirror > .78 + .06 * math.sin(step * 1.6 + x / 9) else SHEET[3] if mirror > .6 else SHEET[2]
            p[x, y] = c if not fade and (mirror > .36 or ice > .86) else veil(c, 170); bare.add((x, y))
            continue
        if ice < 1.2 and dense > .3 and fade < 2:          # the bank of snow around it
            p[x, y] = DRIFT[3] if ice < 1.1 and dense > .42 else DRIFT[2] if ice < 1.15 else DRIFT[1] if ice < 1.18 else DRIFT[0]; continue
        t = frac(wave - step * .25 - (0 if frame >= 4 else frame * .3))          # drifts of snow that wander outwards
        if t < .56 and dense > .34 + .1 * fade and q < .9 + .1 * dense:
            c = DRIFT[2] if t < .14 else DRIFT[3] if t < .4 else DRIFT[1] if t < .5 else DRIFT[0]
            p[x, y] = c if fade < 2 else veil(c, 170)
        elif ray > .7 and q > .82 and not fade: p[x, y] = DRIFT[3] if ray > .76 else DRIFT[0]          # streaks at its rim
    for cx, cy, turn, long in CLAWS if frame >= 1 and fade < 2 else ():          # four claws side by side
        for n in range(4):
            off = (n - 1.5) * 6; far = long * (.86, 1.1, 1.14, .9)[n]; pts = []
            for s in range(0, int(far) + 1, 2): u = s / far; pts.append((w / 2 + cx + math.cos(turn) * (s - far / 2) - math.sin(turn) * off + math.sin(u * 3) * 3, h / 2 + (cy + math.sin(turn) * (s - far / 2) + math.cos(turn) * off) * FLAT))
            cells = [c for c in walked(pts) if c in bare and (c[0], c[1] + 2) in bare]
            for j, (x, y) in enumerate(cells):
                p[x, y] = NAVY
                if len(cells) * .15 < j < len(cells) * .8: p[x, y + 1] = NAVY
            for j, (x, y) in enumerate(cells):
                if p[x, y - 1] != NAVY and (x, y - 1) in bare: p[x, y - 1] = WHITE if not fade else SHEET[4]
    rnd = random.Random(step + seed)
    for n in range(0 if fade else 6):          # the ice glints
        x, y = int(w / 2 + rnd.uniform(-56, 56)), int(h / 2 + rnd.uniform(-34, 34))
        if p[x, y] in SHEET[1:] and (frame >= 4 or n < 2): spark(p, size, x, y, n % 2 == 0, SHEET[4])
    return tidy(im)


def pictures():
    """name: (cells, directions, pictures per second, loops, varied)"""
    return {
        "spark_rocket": ([spark_rocket(i) for i in range(4)], 1, 14, True, False), "star_firework": ([star_firework(i) for i in range(9)], 1, 14, False, False),
        "spark_meadow": ([spark_meadow(i) for i in range(10)], 1, 10, False, False),
        "tesla_coil": ([tesla_coil(i) for i in range(12)], 1, 13, False, False), "surge_arc": ([surge_arc(i) for i in range(9)], 1, 15, False, False),
        "surge_web": ([surge_web(i) for i in range(10)], 1, 11, False, False),
        "stardust_geyser": ([stardust_geyser(i) for i in range(12)], 1, 13, False, False), "stardust_web": ([stardust_web(i) for i in range(10)], 1, 9, False, False),
        "dust_star": ([dust_star(i) for i in range(6)], 1, 10, True, False),
        "fire_roller": ([fire_roller(i) for i in range(6)], 1, 13, True, False), "roller_hit": ([roller_hit(i) for i in range(6)], 1, 15, False, False),
        "roller_trail": ([roller_trail(i) for i in range(9)], 1, 9, False, False), "roller_web": ([roller_web(i) for i in range(10)], 1, 10, False, False),
        "frost_bear": ([frost_bear(i) for i in range(12)], 1, 9, False, False), "cold_burst": ([cold_burst(i) for i in range(10)], 1, 14, False, False),
        "cold_shock_web": ([cold_shock_web(i) for i in range(10)], 1, 11, False, False),
    }


def icons():
    """One clear motif per pair, 48 px at most."""
    coil_, p = blank(48, 48); cx, base = 24, 46          # the coil once more, small
    for y in range(base - 6, base):
        for x in range(cx - 10, cx + 10): p[x, y] = TIMBER[4] if y == base - 6 else TIMBER[1] if x > cx + 5 or y == base - 1 else TIMBER[2]
    for yc, half in ((base - 8, 9), (base - 11, 8)):
        for x in range(int(cx - half), int(cx + half)): dx = x + .5 - cx; p[x, round(yc + 1.6 * math.sqrt(max(0, 1 - (dx / half) ** 2)))] = COPPER[4] if dx < -2 else COPPER[3] if dx < 4 else COPPER[2]
    for y in range(base - 32, base - 12):
        for x in range(cx - 3, cx + 3): p[x, y] = (COPPER[1] if y % 2 else COPPER[0]) if x > cx else COPPER[4] if x == cx - 2 else COPPER[3] if y % 2 else COPPER[2]
    for y in range(base - 39, base - 31):
        for x in range(cx - 13, cx + 13):
            dx, dy = x + .5 - cx, y + .5 - (base - 35); e = (dx / 12.5) ** 2 + (dy / 4) ** 2
            if e < 1: p[x, y] = STEEL[0] if (dx / 5) ** 2 + ((dy + 1.2) / 1.2) ** 2 < 1 else WHITE if dy < -1.5 and e > .5 else STEEL[3] if dy < 0 else STEEL[2] if dy < 2 else STEEL[1]
    coil_ = outlined(coil_, DARK); bolts(coil_.load(), (48, 48), 5, cx, base - 35, base, .5, 3)
    dust = stardust_web(5, (46, 33), 6).crop((0, 0, 46, 33)); pad, p = blank(46, 46); pad.paste(dust, (0, 13)); dust = pad; p = dust.load(); star(p, (46, 46), 23, 17, 15.5, 4.4, -math.pi / 2, TWINKLE, 4)
    for x, y, long in ((38, 8, 4.4), (8, 9, 3.4), (39, 30, 3)): star(p, (46, 46), x, y, long, 1.2, -math.pi / 2, TWINKLE, 4)
    head = frost_bear(6).crop((46, 2, 94, 50)); p = head.load()
    for x in range(48):
        for y in range(44 + int(4 * noise(x // 2, 5)), 48): p[x, y] = NONE
    burst = star_firework(2, .57); star(burst.load(), burst.size, burst.width / 2, burst.height / 2 - 2, 8.5, 3.6, -math.pi / 2, STARRY)
    return {"ELECTRIC+FAIRY": burst, "ELECTRIC+NORMAL": tidy(coil_), "FAIRY+GROUND": tidy(dust), "FIRE+NORMAL": fire_roller(2, .42), "ICE+NORMAL": tidy(head)}
