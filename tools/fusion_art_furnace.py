"""More pictures of fused attacks for fusion_art.py: Soulfire (fire and ghost), the Blast Furnace (fire and steel), the Steam Burst
(fire and water) and the Eye of the Sun (fire and psychic).

All of them are drawn by this file, nothing comes from the games. Flames, steam and molten metal are puffs and drops that add up in
a field, how much there is of them in a pixel and how hot it is gives the tone. The pictures on the ground each have a structure of
their own: a circle of runes, a casting pattern of straight channels, round pools, a sundial."""
import functools, math, pathlib, random, sys
from PIL import Image

sys.dont_write_bytecode = True
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from fusion_art import lerp, noise, outlined, ramp
from fusion_art_tree import put, spark, tidy
from fusion_art_spirits import soft, veil
from fusion_art_glow import around, clamp, crumble, loopy, torn_ring
from fusion_art_earth import puffs

TAU = math.tau
NONE = (0, 0, 0, 0)
WHITE = (255, 255, 255, 255)
FLAT = .72           # the ground is seen from above at an angle: this much as high as wide
# From dark to light, the first one is the line around it.
SOUL = ramp("1a0c4c 4420a4 5648ec 5a98ff a4dcff eefbff")
METAL = ramp("4a1008 a82c08 ec6410 ffa828 ffe070 fffbdc")
STEEL = ramp("12141c 262a38 444c5e 6c7890 a4b2c8 dce6f0")
STEAM = ramp("4e5e7c 8496b0 b4c2d4 dce4ee ffffff")
SHADE = ramp("3c4a68 5e7090 7e90ac")          # the side of the steam that lies in the shade
HOT = ramp("b02c10 f06418 ffa838 ffe088 fffbe0")
WATER = ramp("0c2850 145a98 208cc8 5cc4ea b4eefc")
CRUST = ramp("241016 4c1c18 743020")
STONE = ramp("1e1418 43302e 6a5248 947a66 bca488")
GLOW = ramp("c02414 f85820 ffa438 ffe478")
SUN = ramp("7c1444 d83870 ff7c48 ffc038 ffe888 fffbe0")
PUPIL = (70, 10, 44, 255)


def blank(w, h): im = Image.new("RGBA", (w, h)); return im, im.load()


class Cloud:
    """Puffs or drops that add up: how much there is in a pixel and how hot it is."""
    def __init__(self, w, h): self.w, self.h = w, h; self.m = [0.0] * (w * h); self.q = [0.0] * (w * h)
    def splat(self, x, y, r, much=1.0, heat=1.0, ry=None):
        ry = ry or r; w = self.w
        for py in range(max(0, int(y - ry)), min(self.h, int(y + ry) + 2)):
            for px in range(max(0, int(x - r)), min(w, int(x + r) + 2)):
                k = 1 - ((px + .5 - x) / r) ** 2 - ((py + .5 - y) / ry) ** 2
                if k > 0: i = py * w + px; self.m[i] += k * much; self.q[i] += k * much * heat


def rise(p, size, points, frame, tones, seed, lift=(3, 7)):
    """Points of light that rise where a picture on the ground fades."""
    for j, (x, y) in enumerate(points):
        if noise(j, frame, seed) < (.5, .3)[frame - 8]: spark(p, size, int(x), int(y) - lift[frame - 8] - int(4 * noise(j, 3)), j % 3 == 0, tones)


# Soulfire -------------------------------------------------------------------------------------------------------------------------
def soul_flame(direction, beat, k=1.0, turns=16):
    """A burning soul that flies: a round head with a face that screams, behind it a tail that is torn into tongues."""
    side = round(28 * k); a = TAU * direction / turns; c, s = math.cos(a), math.sin(a); im, p = blank(side, side); m = side / 2
    for y in range(side):
        for x in range(side):
            dx, dy = x + .5 - m, y + .5 - m; u, v = (dx * c + dy * s) / k, (-dx * s + dy * c) / k; back = 6 - u
            d = math.hypot(u - 6, v) - 5.6 - .4 * (loopy(math.atan2(v, u - 6) / TAU * 8, beat, 3, 8) - .5); head = d <= 0
            if 0 < back < 19.5:
                q = back / 19.5; mid = 2.6 * math.sin(back * .46 - beat * TAU / 3 + .6) * q; wide = 5.8 * (1 - q) ** .62
                tear = loopy(back * .3 - beat * 2, v * .5 + 20, 7, 6); d = min(d, abs(v - mid) - wide + max(0, tear - .42) * 8 * q ** .7)
            if d > 0: continue
            core = math.hypot(u - 6.3, v); deep = -d * k
            if head: p[x, y] = SOUL[5] if core < 3.6 else SOUL[4] if core < 4.6 and deep > .8 else SOUL[0] if deep < .8 else SOUL[3]
            else: p[x, y] = SOUL[1] if deep < .8 else SOUL[2] if deep < 1.5 or back > 15 else SOUL[4] if deep > 3 and back < 10 else SOUL[3]
    hx, hy = m + c * 6 * k, m + s * 6 * k          # the face stands upright whichever way it flies
    for i, j, wide, high in ((-2.2, -1.9, 1.0, 1.25), (1.9, -1.9, 1.0, 1.25), (-.1, 2.1, 1.25, 1.6 + .45 * (beat == 1))):
        for y in range(side):
            for x in range(side):
                e = ((x + .5 - hx - i * k) / (wide * k)) ** 2 + ((y + .5 - hy - j * k) / (high * k)) ** 2
                if e < 1: p[x, y] = SOUL[0] if k < 1.3 or e < .5 else SOUL[1]
    return tidy(im, 3)


def soul_blast(frame):
    """The soul bursts into ghostly fire: a flame with hollow eyes and a mouth, which lifts off and tears."""
    w, h = 44, 48; cx, by = 22, 48; im, p = blank(w, h)
    high = (14, 30, 42, 46, 47, 47, 47)[frame]; wide = (9, 14, 17.5, 18, 17, 15.5, 14)[frame]; lift = (0, 0, 0, 0, 7, 15, 22)[frame]; least = (0, 0, 0, .03, .1, .17, .27)[frame]
    fy = by - high * .5 - lift * .45; face = frame in (2, 3, 4, 5); gape = (0, 0, .8, 1, 1.2, 1.3, 0)[frame]
    for y in range(h):
        for x in range(w):
            up = by - (y + .5); s = up / high; dx = x + .5 - cx
            if s > 1: continue
            half = wide * ((s / .3) ** .5 if s < .3 else ((1 - s) / .7) ** .7) + (2.5 * (1 - up / 3) if up < 3 and frame < 4 else 0)
            n = soft(x * .2, y * .11 + frame * 1.9, 5); v = 1 - abs(dx) / max(.1, half) - (.1 + 1.0 * s * s) * (n - .3) * 1.7 - .22 * (soft(x * .45 + 9, y * .3 + frame * 2.7, 6) - .5)
            if up < lift: v -= (lift - up) / 7
            v -= least; hole = 9
            if face:
                for side in (-1, 1): hole = min(hole, ((dx - side * 5.4) / 2.6) ** 2 + ((y + .5 - fy + abs(dx) * .3) / (3.0 * gape)) ** 2)
                hole = min(hole, (dx / 3.1) ** 2 + ((y + .5 - fy - 8.5 * gape) / (4.2 * gape)) ** 2)
            if v <= 0 or hole < 1: continue
            heat = v + .3 * (1 - s) - .08 - (.3 if hole < 1.9 else 0) - .06 * (frame - 3) * (frame > 3)
            p[x, y] = SOUL[0] if v < .1 or hole < 1.4 else SOUL[5] if heat > .92 else SOUL[4] if heat > .72 else SOUL[3] if heat > .5 else SOUL[2] if heat > .28 else SOUL[1]
    tidy(im, 3)
    for i in range((0, 3, 5, 6, 7, 7, 5)[frame]):
        a = -math.pi / 2 + (noise(i, 4) - .5) * 2.4; far = (6 + 5.2 * frame) * (.5 + .6 * noise(i, 5)); x, y = int(cx + math.cos(a) * far * .8), int(by - 5 + math.sin(a) * far)
        if 1 < x < w - 2 and 1 < y < h - 2: spark(p, (w, h), x, y, i % 2 == 0, SOUL[3])
    return im


RUNES = tuple(tuple((x - 2, y - 2) for y, row in enumerate(text.split("/")) for x, c in enumerate(row) if c == "#") for text in (
    "#...#/##.##/#.#.#/#...#/#...#", "..#../.###./#.#.#/..#../..#..", "#..#./#.#../##.../#.#../#..#.", "#..../##.../#.#../##.../#....", "#...#/.#.#./..#../.#.#./#...#", "..#../.#.#./#...#/.#.#./..#..",
    "###../#..../###../#..../#....", "..#../..#../#.#.#/.###./..#..", ".#.#./.#.#./..#../..#../..#..", "#.#../#.#../.#.../.#.#./.#.#."))


def lick(p, size, x, y, high, phase, tones=SOUL):
    """A small flame that stands on the ground."""
    for q in range(int(high) + 1):
        t = q / max(1, high); half = 2.2 * (1 - t) ** .8 * min(1, q / 1.5 + .55); mid = x + math.sin(q * .8 + phase) * t * 1.5
        for px in range(int(math.floor(mid - half + .5)), int(math.floor(mid + half + .5)) + 1):
            off = abs(px - mid); put(p, size, px, int(y) - q, tones[5] if t < .3 and off < .7 else tones[4] if t < .5 and off < 1.2 else tones[3] if t < .72 and off < half - .5 else tones[2] if t < .85 else tones[1], True)


def soul_ring(frame, size=(110, 80), k=1.0):
    """A circle of runes around the user: two rings with the signs between them, a torn ring inside, blue fire on the outer one."""
    w, h = size; mx, my = w / 2, h / 2; im, p = blank(w, h); s = (.36, .6, .82, 1)[frame] * k if frame < 4 else k
    beat = frame - 4 if 4 <= frame < 8 else None; out, inn = 42.5, 29.5
    def lit(a): return beat is not None and math.cos(2 * (a - TAU * beat / 8)) > .55
    for y in range(h):
        for x in range(w):
            dx, dy = x + .5 - mx, (y + .5 - my) / FLAT; r = math.hypot(dx, dy) / s; a = math.atan2(dy, dx); hot = lit(a) or frame < 4
            if abs(r - out) < .85 / s: p[x, y] = WHITE if hot else SOUL[3] if noise(x // 3, y // 2, 2) < .6 else SOUL[4]
            elif abs(r - inn) < .6 / s: p[x, y] = SOUL[4] if hot else SOUL[3] if (int(a * 30 / TAU + 60) % 2 or frame < 4) else SOUL[2]
            elif inn - 7 < r < inn - 1.2 and abs(((a / TAU * 6) % 1) - .5) * TAU / 6 * r < (inn - 1 - r) * .36: p[x, y] = SOUL[4] if hot else SOUL[3]          # teeth that point inwards
    torn_ring(p, size, mx, my, 18.5 * s, 1.05, (SOUL[2], SOUL[3], SOUL[5]), 4, .72, 5, FLAT)
    signs = []
    for j in range(12 if frame >= 2 else 0):
        a = TAU * (j + .5) / 12; x, y = int(mx + math.cos(a) * (out + inn) / 2 * s), int(my + math.sin(a) * (out + inn) / 2 * s * FLAT); signs.append((x, y))
        c = WHITE if lit(a) or frame == 3 else SOUL[4] if (j + frame) % 3 == 0 else SOUL[3]
        for i, q in RUNES[(j * 3 + 1) % 10] if frame >= 3 and k >= 1 else ((0, 0), (1, 0), (0, 1), (-1, 0), (0, -1)): put(p, size, x + i, y + q, c, True)
    outlined_veil(im, SOUL[1] if frame < 9 else veil(SOUL[1], 170))
    flames = sorted(((TAU * (j + .3) / 16) for j in range(16)), key=math.sin)
    for j, a in enumerate(flames if frame >= 1 else ()):
        high = (4.5 + 5.5 * noise(j, frame % 4 if frame >= 4 else frame + 9, 3)) * (.6 if frame < 3 else 1) * min(1, k * 1.3) + (3 if lit(a) else 0)
        x, y = mx + math.cos(a) * out * s, my + math.sin(a) * out * s * FLAT
        if frame < 8 or noise(j, frame, 8) < (.6, .25)[frame - 8]: lick(p, size, x, y - (0, 0, 2, 5)[max(0, frame - 6)], high, j + frame * 1.7)
    if frame >= 8:
        base = im.copy(); crumble(im, frame - 7, SOUL[4]); q = base.load()
        for y in range(h):          # the fire stays a moment longer than the signs
            for x in range(w):
                if q[x, y] in (SOUL[5], SOUL[4]) and noise(x // 2, y // 2, 5) < (.6, .2)[frame - 8]: p[x, y] = q[x, y]
        rise(p, size, signs, frame, SOUL[3], 12)
        return tidy(im) if frame == 8 else im
    return tidy(im)


def outlined_veil(im, colour):
    """A line around everything, in place."""
    q = outlined(im, colour); im.paste(q); return im


# Blast Furnace --------------------------------------------------------------------------------------------------------------------
def steel_tone(cloud, i, w, v):
    """Hardened metal: light from the upper left."""
    lit = cloud.m[i] - cloud.m[max(0, i - w - 1)]
    return STEEL[0] if v < .2 else STEEL[5] if lit > .5 else STEEL[4] if lit > .2 else STEEL[3] if lit > -.05 else STEEL[2] if lit > -.4 else STEEL[1]


@functools.lru_cache(None)
def splash_drops(seed, tongues=9):
    rnd = random.Random(seed); out = []
    for j in range(tongues):
        side = (j - (tongues - 1) / 2) / ((tongues - 1) / 2); out.append((side * 14.5 + rnd.uniform(-1.5, 1.5), rnd.uniform(52, 60) * (1 - .34 * abs(side) ** 1.5) * (1.12 if j % 2 else .86), rnd.uniform(.85, 1.15), rnd.uniform(0, 6)))
    return out


def melt_burst(frame, k=1.0):
    """Molten metal splashes up in arcs like a crown and hardens the way it stands."""
    w, h = round(36 * k), round(44 * k); cx, by = w / 2, h - 3.2 * k; cloud = Cloud(w, h); t = (.22, .48, .76, 1.02, 1.2, 1.26, 1.26, 1.26)[frame]; cold = max(0, frame - 4); fall = 62.0
    cloud.splat(cx, by, (5, 8, 9.5, 10, 10, 9.5, 9, 8)[frame] * k, 2.2, 1.15, (1.6, 2.4, 2.8, 2.9, 2.8, 2.6, 2.4, 2.2)[frame] * k)
    for vx, up, fat, phase in splash_drops(4):
        n = 0
        while n * .035 < t:
            age = t - n * .035; n += 1
            if (n * .035 * 5.5 + phase) % 1 > .8 and age > .5: continue          # gaps: the arcs break into drops at their ends
            x = cx + vx * age * k; y = by - (up * age - fall * age * age / 2) * k; r = fat * (2.25 - .95 * age / 1.3) * k
            cloud.splat(x, y, max(.8, r), 1, 1.2 - .62 * age)
    im, p = blank(w, h); least = (.42, .42, .42, .42, .42, .46, .5, .78)[frame]
    for i, (much, hot) in enumerate(zip(cloud.m, cloud.q)):
        if much < least: continue
        x, y = i % w, i // w; v = hot / much * (.35 + .65 * min(1, much / 2.6)) - (0, .22, .5, .9)[cold]
        if cold >= 2 or (cold == 1 and v < .2): p[x, y] = METAL[2] if cold < 3 and v > .32 else METAL[1] if cold < 3 and v > .18 else steel_tone(cloud, i, w, much - least)
        else: p[x, y] = METAL[5] if v > .9 else METAL[4] if v > .72 else METAL[3] if v > .52 else METAL[2] if v > .3 else METAL[1]
    tidy(im, 3)
    for y in range(1, h - 1):            # no holes of one pixel
        for x in range(1, w - 1):
            if not p[x, y][3]:
                near = [p[x + i, y + j] for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1)) if p[x + i, y + j][3]]
                if len(near) >= 3: p[x, y] = min(near)
    im = outlined(im, METAL[0] if cold < 2 else STEEL[0])
    p = im.load()
    for i in range((3, 6, 7, 7, 5, 3, 2, 0)[frame]):          # sparks fly further than the metal
        a = -math.pi / 2 + (noise(i, 14) - .5) * 2.6; speed = 34 + 30 * noise(i, 15); tt = t + .12 * frame * (frame > 4); x = cx + math.cos(a) * speed * tt * .62 * k; y = by + (math.sin(a) * speed * tt + 26 * tt * tt) * k
        if 1 < x < w - 2 and 1 < y < h - 2 and not p[int(x), int(y)][3]: spark(p, (w, h), int(x), int(y), i % 2 == 0 and frame < 5, METAL[3])
    return im


@functools.lru_cache(None)
def plates(size, radius, seed, count=30):
    """Plates of cast steel that have cracked apart. For every pixel: how far it is from the nearest gap between two plates, which two, how far from the middle."""
    rnd = random.Random(seed); w, h = size; mx, my = w / 2, h / 2; points = []; tries = 0
    while len(points) < count and tries < 6000:
        tries += 1; a = rnd.uniform(0, TAU); far = radius * 1.12 * math.sqrt(rnd.uniform(.02, 1)); x, y = math.cos(a) * far, math.sin(a) * far
        if all(math.hypot(x - u, y - v) > radius * .27 for u, v in points): points.append((x, y))
    out = []
    for y in range(h):
        for x in range(w):
            gx, gy = x + .5 - mx, (y + .5 - my) / FLAT; r = math.hypot(gx, gy)
            if r > radius + 3: out.append(None); continue
            wx = gx + 15 * (soft(gx / 19 + 50, gy / 19 + 50, seed) - .5) + 5 * (soft(gx / 6 + 9, gy / 6, seed + 2) - .5); wy = gy + 15 * (soft(gx / 19 + 90, gy / 19 + 20, seed + 1) - .5) + 5 * (soft(gx / 6, gy / 6 + 9, seed + 3) - .5)
            a = b = (1e9, -1)
            for i, (u, v) in enumerate(points):
                d = math.hypot(wx - u, wy - v)
                if d < a[0]: a, b = (d, i), a
                elif d < b[0]: b = (d, i)
            out.append(((b[0] - a[0]) / 2, min(a[1], b[1]), max(a[1], b[1]), r))
    return out


def melt_web(frame, size=(176, 126), radius=84.0, seed=4):
    """Molten metal wells up in the middle and runs in rivers between cracked plates of steel, slag floats on it, at the ends it drips.
    0 to 4 it flows outwards, 5 to 7 a surge of white runs along it, 8 and 9 its crust closes and only cracks glow."""
    field = plates(size, radius, seed); w, h = size; im, p = blank(w, h); deep = [-99.0] * (w * h); crack = [False] * (w * h)
    reach = radius * (.2, .42, .64, .86, 1.1)[frame] if frame < 5 else 1e9; pulse = radius * (.22, .58, .94)[frame - 5] if 5 <= frame < 8 else None; band = radius * .26; cold = frame - 7 if frame > 7 else 0
    for i, c in enumerate(field):
        if c is None or c[3] > reach: continue
        d, a, b, r = c; x, y = i % w, i // w; kind = noise(a, b, seed)
        half = 0 if kind < .2 else (1.5 + 3.3 * ((kind - .2) / .8) ** 1.3) * (.65 + .7 * soft(x / 11, y / 9, seed + 3))          # rivers of different width, they bulge
        if r > radius * .6: half *= clamp((radius - r) / (radius * .34) + .12) * (1.25 if soft(x / 4.5, y / 3.6, seed + 5) > .36 else 0)          # at their ends they thin and break into drops
        if frame < 5: half *= clamp((reach - r) / 16 + .35)
        if r < 12: d = 0; half = max(half, 13 - r + 2.5 * (soft(x / 4, y / 3, seed + 8) - .5))
        deep[i] = half - d; crack[i] = not half and r < radius * .86
    for i, c in enumerate(field):
        if c is None or deep[i] < -8: continue
        d, a, b, r = c; x, y = i % w, i // w; dp = deep[i]
        fresh = frame < 5 and r > reach - 9; surge = pulse is not None and pulse - band < r <= pulse
        if crack[i]:          # a plate has cracked, the metal has not come through
            if d < .7 and soft(x / 5, y / 4, seed + 11) > .3: p[x, y] = METAL[4] if fresh else GLOW[2] if surge and r > pulse - band * .5 else METAL[2] if (surge or noise(x // 2, y // 2, frame % 4, 2) < .4) and cold < 2 else METAL[1] if cold < 2 or noise(x // 2, y // 2, 5) < .5 else STEEL[0]
            elif d < 1.6 and soft(x / 5, y / 4, seed + 11) > .36 and cold < 2: p[x, y] = STEEL[1] if deep[max(0, i - w)] > -90 and field[i - w] and field[i - w][0] > d else STEEL[2]
            continue
        if dp > 0:
            slag = soft(x / 3.3 + 40, y / 2.5 + (frame % 4) * .25, seed + 7) + .1 * soft(x / 1.5, y / 1.5, 3); least = (.7, .5, .28)[cold]; tone = 5 if dp > 3.2 else 4 if dp > 1.8 else 3 if dp > .75 else 2
            if slag > least and (dp > .6 or cold) and r > 6: p[x, y] = METAL[0] if slag > least + .07 else CRUST[1] if cold else METAL[1]; continue          # slag and crust float on it
            if fresh: tone = 5
            elif surge: tone = min(5, tone + (2 if r > pulse - band * .5 else 1))
            elif cold: tone = max(1, tone - 1 - cold) if slag > least - .13 or cold == 1 else 3
            p[x, y] = METAL[tone]; continue
        rim = 2.4 + 4.4 * soft(x / 7 + 20, y / 5, seed + 9) ** 1.3
        if dp > -rim and r < radius * .97 and (dp > -1.2 or soft(x / 3, y / 2.4, seed + 13) > .22):          # the edges of the plates, dark where one looks at the far wall
            near = deep[max(0, i - w)] > dp; grain = noise(x // 2, y // 2, seed)
            p[x, y] = STEEL[0] if dp < -rim + 1 else (STEEL[4] if dp > -1 else STEEL[3] if grain < .6 else STEEL[2]) if near else STEEL[1] if dp > -1.1 or grain < .5 else STEEL[2]
    if cold == 2:
        for y in range(h):
            for x in range(w):
                if p[x, y] in STEEL and noise(x // 2, y // 2, 31) > .55: p[x, y] = NONE
    rnd = random.Random(seed + frame % 4)
    for _ in range(14 if frame < 8 else 6):          # sparks where the metal seethes
        x, y = rnd.randrange(8, w - 8), rnd.randrange(8, h - 8); c = field[y * w + x]
        if c and deep[y * w + x] > 1.5 and (pulse is None or pulse - band < c[3] <= pulse) and (frame >= 5 or c[3] > reach - 22): spark(p, size, x, y - 3 - rnd.randrange(4) - 3 * cold, rnd.random() < .5 and not cold, METAL[3])
    return tidy(im, 3)


def spark_shower(frame):
    """A burst of sparks: a dozen streaks with white heads and red tails shoot up in a fan, bend and fall."""
    w, h = 26, 22; im, p = blank(w, h); t = (.1, .26, .44, .64, .86)[frame]; ox, oy = 13, 16.5; rnd = random.Random(9)
    for i in range(13):
        a = -math.pi / 2 + (i - 6) * .25 + rnd.uniform(-.08, .08); speed = rnd.uniform(17, 29); born = rnd.uniform(0, .05); long = (2, 4, 5, 5, 4)[frame]
        if frame == 4 and i % 4 == 0: continue
        for k in range(long, -1, -1):
            tt = t - born - k * .026
            if tt < 0: continue
            x, y = int(ox + math.cos(a) * speed * tt * 1.05), int(oy + math.sin(a) * speed * tt + 30 * tt * tt)
            put(p, (w, h), x, y, METAL[max(1, (5, 4, 3, 2, 1, 1)[k] - (1 if frame == 4 else 0))], True)
    if frame < 2:
        for y in range(h):
            for x in range(w):
                d = math.hypot(x + .5 - ox, (y + .5 - oy) * 1.4)
                if d < (4.2, 2.6)[frame]: p[x, y] = METAL[5] if d < (2.4, 1.4)[frame] else METAL[4] if d < (3.3, 2)[frame] else METAL[2]
    return im


# Steam Burst ----------------------------------------------------------------------------------------------------------------------
@functools.lru_cache(None)
def steam_puffs(seed, count=166):
    """born, side, speed, size, turn, which of the four curls it ends in"""
    rnd = random.Random(seed); return [(.7 + n * .03, rnd.uniform(-1, 1), rnd.uniform(.84, 1.1), rnd.uniform(.8, 1.2), rnd.uniform(0, TAU), n % 4) for n in range(count)]


DRIFT = ((-1.0, -.25), (1.0, -.1), (-.35, -1.0), (.5, .75))          # the ways the four curls drift apart


def steam_jet(frame, k=1.0):
    """A geyser: 0 and 1 a flash and boiling water splashes at the ground, 2 to 5 a thick column shoots up, white-hot below, and rolls into
    a mushroom of steam, 6 to 8 its foot goes out and the cloud tears into curls."""
    w, h = round(48 * k), round(80 * k); cx, by = w / 2, h - 1; cloud = Cloud(w, h); water = Cloud(w, h); t = frame + .6; curls = {}; late = max(0, t - 6.2)
    force = (.5, .8, 1, 1, 1, .9, .55, 0, 0)[frame]
    if force: cloud.splat(cx, by - 2.6 * k, (9, 11, 12, 12, 12, 11, 7, 0, 0)[frame] * k, 2.4, 1.3, (2.6, 3.2, 3.4, 3.4, 3.3, 3, 2.2, 0, 0)[frame] * k)
    for born, side, speed, big, turn, group in steam_puffs(4):
        a = t - born
        if a <= 0: continue
        up = 61 * speed * (1 - math.exp(-a / 1.5)); bloom = max(0, up - 40) * .5 + max(0, up - 25) * .1; dx, dy = DRIFT[group]
        x = cx + k * (side * (6.6 + bloom + .4 * a) + 1.6 * math.sin(a * 1.3 + turn) * min(1, a / 2) + dx * late * 5.5); y = by - 3 * k - up * k + dy * late * 4 * k - late * 1.5 * k; r = k * big * min(8.2, 4.4 + 1.2 * a ** .85) * (1 - .1 * late)
        cloud.splat(x, y, r, .4 * clamp(1.25 - a / 6.6), clamp(1.5 - a * 1.9))
        if a > 2.5 and frame >= 7: c = curls.setdefault(group, [0, 0, 0]); c[0] += x; c[1] += y; c[2] += 1
    rnd = random.Random(7)
    for j in range(12):          # boiling water splashes outwards, each tongue breaks into drops
        side = -1 if j % 2 else 1; vx = side * rnd.uniform(7, 21); up = rnd.uniform(15, 30); phase = rnd.uniform(0, 1); begin = rnd.uniform(.1, 3.2); n = 0
        while n < 16:
            age = (t - begin - n * .05) * .62; n += 1
            if age <= 0 or age > 1.7 or (n * .3 + phase) % 1 > .7: continue
            x, y = cx + (side * 5 + vx * age) * k, by - 3 * k - (up * age - 19 * age * age) * k
            if y < by: water.splat(x, y, max(.9, (2.1 - .7 * age) * k), 1, 1)
    im, p = blank(w, h); least = .36 + .05 * frame; m = cloud.m
    for i, much in enumerate(m):
        x, y = i % w, i // w; v = -1
        if much > .05:
            v = much + (.55 + .12 * frame) * (soft(x / 2.8 / k ** .5, (y + t * 6) / 2.8 / k ** .5, 9) - .5) - least
            v -= (.3 + late * .3) * max(0, soft(x / 4 / k ** .5 + 3, y / 4 / k ** .5 - t * .6, 21) - .42) * 4 * clamp((by - y) / (26 * k) - .6)          # holes, more of them at the end
        if v <= 0:
            if water.m[i] > .5: p[x, y] = WATER[4] if water.m[i] > 1.5 else WATER[3] if water.m[i] > .95 else WATER[2] if water.m[i] > .68 else WATER[1]
            continue
        warm = cloud.q[i] / much + .22 * (soft(x / 2.4, y / 2.4 + t * 3, 17) - .5); off = abs(x + .5 - cx) / k
        if warm > .16: p[x, y] = HOT[0] if v < .13 else HOT[4] if warm > .55 and off < 4.6 + 2 * (warm - .55) * 4 and v > .5 else HOT[3] if warm > .42 and off < 7.6 and v > .3 else HOT[2] if warm > .38 else HOT[1] if warm > .26 else (255, 206, 170, 255)
        else:
            lit = v * .25 + .55 * (much - m[max(0, i - w - 1)]) + .55 * (soft(x / 3.5 + 7, y / 3.5 + t * 1.4, 3) - .5); dark = m[min(len(m) - 1, i + 1)] + m[min(len(m) - 1, i + w)] - 2 * much          # the right and lower side lies in the shade
            c = STEAM[0] if v < .13 else SHADE[1] if dark < -.5 else SHADE[2] if dark < -.24 else STEAM[4] if lit > .5 else STEAM[3] if lit > .22 else STEAM[2] if lit > 0 else STEAM[1]
            p[x, y] = veil(c, 170) if frame == 8 and c not in (STEAM[0], SHADE[1]) and v < .5 else c
    for group, (sx, sy, n) in curls.items():          # each curl: a spiral of shade
        x, y = sx / n, sy / n; r = (5.5 + .5 * late) * k; way = 1 if DRIFT[group][0] > 0 else -1
        for q in range(int(r * 7)):
            u = q / (r * 7); a = group * 1.7 + way * u * TAU * .85; px, py = int(x + math.cos(a) * r * (1 - .5 * u)), int(y + math.sin(a) * r * (1 - .5 * u))
            if 0 <= px < w and 0 <= py < h and p[px, py] in STEAM[2:]: p[px, py] = SHADE[2] if u < .7 else STEAM[1]
    for i in range((3, 6, 6, 5, 5, 4, 2, 0, 0)[frame]):          # drops fly
        a = -math.pi / 2 + (noise(i, 14) - .5) * 2.7; speed = 15 + 13 * noise(i, 15); tt = .25 + .2 * ((frame + i) % 4); x, y = int(cx + math.cos(a) * speed * tt * k), int(by - 4 * k + (math.sin(a) * speed * tt + 16 * tt * tt) * k)
        if 1 < x < w - 2 and 1 < y < h - 2 and not p[x, y][3]: p[x, y] = WATER[4]; p[x, y + 1] = WATER[2]
    return tidy(im, 3)


@functools.lru_cache(None)
def springs(seed, size, radius):
    """Pools that have broken through the ground, a few big ones and some small, with torn outlines, some run into each other; and the cracks around them.
    For every pixel the pool it belongs to, how far outside its edge it lies and how wide the stone rim is there (0 where it is broken away)."""
    rnd = random.Random(seed); w, h = size; mx, my = w / 2, h / 2; pools = []
    turn = rnd.uniform(0, TAU); pools.append((rnd.uniform(-5, 5), rnd.uniform(-5, 5), radius * .21))
    for j in range(3):          # three more big ones around it, one of them runs into the one in the middle
        a = turn + TAU * (j + rnd.uniform(-.12, .12)) / 3; far = radius * (.38 if j == 0 else rnd.uniform(.62, .72)); pools.append((math.cos(a) * far, math.sin(a) * far, radius * rnd.uniform(.17, .21)))
    for j in range(6):          # the small ones fill the gaps
        for _ in range(200):
            a = turn + TAU * (j + .5 + rnd.uniform(-.3, .3)) / 6; far = radius * rnd.uniform(.6, .9); r = radius * rnd.uniform(.065, .1); x, y = math.cos(a) * far, math.sin(a) * far
            if far + r < radius * .98 and all(math.hypot(x - u, y - v) > (r + q) * 1.25 for u, v, q in pools): pools.append((x, y, r)); break
    near = [None] * (w * h)
    for y in range(h):
        for x in range(w):
            gx, gy = x + .5 - mx, (y + .5 - my) / FLAT; best = None
            for i, (u, v, r) in enumerate(pools):
                d = math.hypot(gx - u, gy - v) - r
                if d < 12 and (best is None or d < best[1]): best = (i, d)
            if not best: continue
            d = best[1] + 7 * (soft(gx / 9 + 40, gy / 9 + 40, seed) - .5) + 3 * (soft(gx / 3.4, gy / 3.4, seed + 1) - .5)
            rim = 0 if soft(gx / 5.5 + 9, gy / 5.5, seed + 4) < .27 else 1.6 + 6.5 * soft(gx / 11 + 30, gy / 11, seed + 2) ** 1.4
            if d < rim + 1: near[y * w + x] = (best[0], d, rim)
    cracks = []          # x, y, pool it comes from, pool it runs to, how far along
    def run(x, y, tx, ty, a, b, wild=.5):
        long = math.hypot(tx - x, ty - y); n = max(2, int(long / 4)); last = (x, y); nx, ny = -(ty - y) / long, (tx - x) / long
        for j in range(1, n + 1):
            u = j / n; off = (rnd.uniform(-1, 1) * 3.2 * wild if j < n else 0); at = (lerp(x, tx, u) + nx * off, lerp(y, ty, u) + ny * off); steps = int(max(abs(at[0] - last[0]), abs(at[1] - last[1]) * FLAT) * 1.5) + 1
            for q in range(steps): cracks.append((lerp(last[0], at[0], q / steps), lerp(last[1], at[1], q / steps), a, b, (j - 1 + q / steps) / n))
            last = at
            if b < 0 and j == n // 2 and long > 12: run(at[0], at[1], at[0] + (tx - x) * .4 - ny * long * .35, at[1] + (ty - y) * .4 + nx * long * .35, a, -1, .3)          # it forks
    for i, (x, y, r) in enumerate(pools):
        if i:
            j = min(range(i), key=lambda j: math.hypot(x - pools[j][0], y - pools[j][1]) - pools[j][2]); u, v, q = pools[j]; long = math.hypot(x - u, y - v)
            if long > r + q + 4: run(u + (x - u) / long * (q - 2), v + (y - v) / long * (q - 2), x - (x - u) / long * (r - 2), y - (y - v) / long * (r - 2), j, i)
        for n in range(3 + (r > radius * .12) * 2):
            a = TAU * (n + rnd.random()) / (3 + (r > radius * .12) * 2); long = r * rnd.uniform(.5, 1.0) + 5
            run(x + math.cos(a) * (r - 2), y + math.sin(a) * (r - 2), x + math.cos(a + .3) * (r + long), y + math.sin(a + .3) * (r + long), i, -1, .4)
    return pools, near, cracks


def boil_web(frame, size=(200, 144), radius=93.0, seed=12):
    """The ground boils: pools in burst rims of stone, it glows from below at their edges and in the cracks, foam drifts, bubbles rise and burst."""
    pools, near, cracks = springs(seed, size, radius); w, h = size; mx, my = w / 2, h / 2; im, p = blank(w, h)
    reach = radius * (.3, .56, .82, 1.1)[frame] if frame < 4 else 1e9; beat = (frame - 4) % 4 if frame >= 4 else 0; gone = frame - 7 if frame > 7 else 0
    def grown(i): return clamp((reach - math.hypot(pools[i][0], pools[i][1])) / (radius * .2) + .3)
    for x, y, a, b, u in cracks:          # cracks: a dark gap, in it the glow from below
        g = grown(a)
        if g <= 0 or (b >= 0 and u > g * 1.4) or (b < 0 and u > g): continue
        px, py = int(mx + x), int(my + y * FLAT); edge = min(u, 1 - u) if b >= 0 else u
        if not (1 <= px < w - 1 and 1 <= py < h - 1): continue
        if gone:
            if noise(px // 2, py // 2, 3) < (.75, .3)[gone - 1]: p[px, py] = GLOW[0] if gone == 1 and edge < .35 else CRUST[1]
            continue
        hot = edge < .5 + .12 * (beat % 2) or b >= 0
        p[px, py] = GLOW[3] if frame < 4 and g < .9 else GLOW[2] if edge < .2 or (hot and noise(px // 3, py // 2, beat) < .3) else GLOW[1] if hot else GLOW[0] if edge < .8 else CRUST[1]
        if hot and not p[px, py - 1][3]: p[px, py - 1] = CRUST[0]
        if edge < .3 and not p[px + 1, py][3]: p[px + 1, py] = GLOW[0]
    for y in range(h):
        for x in range(w):
            c = near[y * w + x]
            if c is None: continue
            i, d, rim = c; g = grown(i); r = pools[i][2]
            if g <= 0: continue
            d += r * (1 - g) * .8; deep = -d
            if d > 0:          # the rim of broken stone, lit from above, it glows where it hangs over the water
                if d > rim or gone == 2 and noise(x // 2, y // 2, 6) > .45: continue
                up = near[(y - 1) * w + x] if y else None; top = up is None or up[1] + r * (1 - g) * .8 > rim or up[1] > d + .3
                p[x, y] = (GLOW[1] if not gone else CRUST[2]) if d < .9 and rim > 2.2 and not top else STONE[0] if d > rim - 1 or d < .8 else STONE[4] if top and rim > 2 else STONE[3] if noise(x // 2, y // 2, 4) < .55 else STONE[2] if noise(x // 3, y // 2, 8) < .8 else STONE[1]
                continue
            if gone == 2:
                if deep < 1.4 and noise(x // 2, y // 2, 9) < .45: p[x, y] = CRUST[1]
                continue
            if deep < 1.6: p[x, y] = (CRUST[2] if deep > .7 else CRUST[1]) if gone else GLOW[3 if (beat + i) % 4 == 0 and deep > .6 else 2 if deep > .8 or (beat + i) % 4 == 0 else 1] if frame >= 4 or g >= 1 else GLOW[3]; continue
            foam = soft(x / 3.1 + beat * .7, y / 2.3 + i, seed + 20) + .25 * clamp(1 - (deep - 1.6) / 5)
            if foam > .78 and not gone: p[x, y] = WHITE if foam > .88 else WATER[4]; continue          # foam, most of it at the edges
            ring = ((deep - 1.6) * .19 - beat / 4 + i * .37 + .5 * soft(x / 6, y / 5, seed + 22)) % 1; mid = deep > max(6, r * .62)
            tone = 3 if ring < .24 else 1 if deep < 3.4 else 2
            if mid: tone = 4 if noise(x // 2, y, beat, i) < .3 else 3 if noise(x // 3, y // 2, beat + 1, i) < .6 else 2          # it seethes in the middle
            if deep < 3 and tone < 3 and noise(x // 2, y // 2, 5) < .4: p[x, y] = (232, 120, 60, 255) if not gone else veil(WATER[1], 170); continue          # the glow shines through the shallow water
            if frame < 4 and g < 1: tone = min(4, tone + 1)
            p[x, y] = (veil(WATER[tone], 170) if tone < 3 else NONE) if gone else WATER[tone]
    if gone < 2:
        for i, (u, v, r) in enumerate(pools):
            if grown(i) < 1: continue
            for b in range(int(r / 1.9)):
                if noise(i, b, beat, 5) > (.6 if not gone else .2): continue
                a = TAU * noise(i, b, 6); far = r * .7 * math.sqrt(noise(i, b, 7)); x, y = int(mx + u + math.cos(a) * far), int(my + (v + math.sin(a) * far) * FLAT); big = r > 9 and noise(i, b, 8) < .45
                if not (2 < x < w - 3 and 2 < y < h - 3) or p[x, y] not in WATER: continue
                if noise(i, b, beat, 9) < .3: shape = ((-2, -2, 5), (2, -2, 5), (-2, 2, 4), (2, 2, 4), (0, -3, 5), (-3, 0, 4), (3, 0, 4), (0, 0, 4))          # it bursts
                else: shape = ((-1, -2, 4), (0, -2, 4), (1, -2, 4), (-2, -1, 4), (2, -1, 3), (-2, 0, 4), (2, 0, 3), (-2, 1, 3), (2, 1, 3), (-1, 2, 3), (0, 2, 3), (1, 2, 3), (-1, -1, 5), (0, 0, 2), (1, 0, 2), (0, 1, 2), (-1, 0, 2), (0, -1, 2), (1, 1, 2), (1, -1, 2), (-1, 1, 2)) if big else ((0, -1, 4), (-1, 0, 4), (1, 0, 3), (0, 1, 3), (0, 0, 5))
                for q, n, c in shape: put(p, size, x + q, y + n, WHITE if c == 5 else WATER[c], True)
    for i, (u, v, r) in enumerate(pools):          # wisps of steam
        for b in range(1 + (r > 12) * 2 if frame >= 4 else 0):
            if noise(i, b, beat, 11) > (.55, .7, .9)[gone]: continue
            x, y = int(mx + u + (noise(i, b, 12) - .5) * r * 1.5), int(my + (v - r * .5) * FLAT - 2 - 2 * beat - 4 * gone - 5 * noise(i, b, 13))
            for q, n in ((0, 0), (1, 0), (0, -1), (1, -1), (-1, 0), (0, -2)): put(p, size, x + q, y + n, veil(WHITE, 170) if n > -2 and q >= 0 else veil(STEAM[2], 170))
    return tidy(im)


def steam_puff(frame):
    rnd = random.Random(6); blobs = [(-math.pi * (i + .5 + rnd.uniform(-.3, .3)) / 7, rnd.uniform(8, 14) * (1.1 if i in (0, 6) else .85), rnd.uniform(2.8, 4.8)) for i in range(7)]
    return puffs((34, 26), (17, 20), blobs + [(0, 0, 5)], (.04, .22, .42, .6, .78, .93)[frame], 5, (veil(STEAM[0], 170), STEAM[2], STEAM[3], STEAM[4]))


# Eye of the Sun -------------------------------------------------------------------------------------------------------------------
def flame_ray(r, da, base, long, wide, swirl=3.0):
    """A tongue of fire that stands on a circle: how deep a point lies inside it (below 0 outside) and how far along."""
    q = (r - base) / long
    if not 0 <= q <= 1: return -1, q
    return wide * (1 - q) ** .75 - abs(r * da - swirl * q ** 1.6), q


def sun_eye(frame, k=1.0):
    """A sun with an eye in it: 0 to 3 it rises and opens, 4 to 7 it burns and looks around, 8 and 9 it closes."""
    side = round(76 * k); m = side / 2; im, p = blank(side, side); s = (.4, .66, .88, 1, 1, 1, 1, 1, .86, .52)[frame] * k; gap = (0, .3, .75, 1, 1, 1, 1, 1, .5, .1)[frame]
    rot = (frame - 4) * TAU / 24; look = (0, 0, 0, 0, -3.2, 0, 3.2, 0, 0, 0)[frame]; flick = [noise(i, frame, 3) for i in range(12)]
    for y in range(side):
        for x in range(side):
            dx, dy = (x + .5 - m) / s, (y + .5 - m) / s; r = math.hypot(dx, dy); c = None
            if r > 38: continue
            if r > 17.3:
                a = math.atan2(dy, dx) - rot; i = round(a / (TAU / 12)); da = a - i * TAU / 12; big = i % 2 == 0; long = (15.5 if big else 8.5) + 2.4 * flick[i % 12] * (frame >= 3)
                deep, q = flame_ray(r, da, 18.6, long, 3.5 if big else 2.5); deep *= s
                if abs(r - 18.5) < .8 / s: c = SUN[3] if frame >= 2 else SUN[5]
                elif deep > 0: c = SUN[1] if deep < .95 else SUN[5] if q < .22 and deep > 1.7 else SUN[4] if q < .5 and deep > 1.4 else SUN[3] if q < .72 else SUN[2]
            elif r <= 15:
                X, Y = dx, dy; E = gap * 7.2 * (1 - (X / 13.2) ** 2) if abs(X) < 13.2 else -1; e = (abs(Y) - E) * s if E >= 0 else 9
                if gap < .2 and abs(X) < 12.5 and abs(Y) * s < .8: c = SUN[0]
                elif e < -.9:
                    iris = math.hypot(X - look, Y)
                    c = WHITE if math.hypot(X - look + 1.7, Y + 1.7) * s < .85 and gap > .6 else PUPIL if iris < 2.3 else SUN[0] if iris > 5.2 and iris < 5.2 + .9 / s else SUN[1] if iris > 4.1 and iris <= 5.2 else SUN[2] if iris <= 4.1 else SUN[5]
                elif e < (.5 if Y > 0 else 1.1): c = SUN[0]
                else: c = SUN[1] if (15 - r) * s < 1.1 else SUN[5] if frame == 0 else SUN[2] if e < 2.4 or (15 - r) * s < 2.2 else SUN[4] if noise(x // 2, y // 2, 4) < .3 or r < 9 else SUN[3]
            if c: p[x, y] = c
    for i in range((2, 4, 5, 6, 6, 6, 6, 6, 5, 3)[frame]):
        a = TAU * noise(i, frame, 6); far = (24 + 12 * noise(i, frame, 7)) * s; x, y = int(m + math.cos(a) * far), int(m + math.sin(a) * far)
        if not p[x, y][3] and 2 < x < side - 3 and 2 < y < side - 3: spark(p, (side, side), x, y, i % 3 == 0, SUN[3])
    return tidy(im)


def sun_ray(direction, turns=32):
    """One piece of a ray of light, 16 pixels of it. The next piece joins at each end."""
    a = TAU * direction / turns; c, s = math.cos(a), math.sin(a); im, p = blank(24, 24)
    for y in range(24):
        for x in range(24):
            dx, dy = x + .5 - 12, y + .5 - 12; u, v = dx * c + dy * s, -dx * s + dy * c
            if abs(u) > 8.8: continue
            off = abs(v); wide = 4.1 + .45 * math.cos(TAU * u / 16); lick = loopy((u + 8) / 4, 3 if v > 0 else 9, 5, 4)
            if off < wide: p[x, y] = SUN[5] if off < 1.5 else SUN[4] if off < 2.4 else SUN[3] if off < 3.2 else SUN[1]
            elif off < wide + 1.9 * (lick - .42) * 2: p[x, y] = SUN[1] if off < wide + .9 else SUN[0]
    return im


def sun_web(frame, size=(176, 126), radius=84.0):
    """A sundial of light on the ground: the ring of the hours with its notches, tongues of fire around it, a pointer that throws its light."""
    w, h = size; mx, my = w / 2, h / 2; im, p = blank(w, h); k = radius / 84
    reach = (.3, .55, .8, 1.06)[frame] * 84 if frame < 4 else 1e9; beat = frame - 4 if 4 <= frame < 8 else None; hand = -TAU * .29
    for y in range(h):
        for x in range(w):
            dx, dy = (x + .5 - mx) / k, (y + .5 - my) / FLAT / k; r = math.hypot(dx, dy)
            if r > min(reach, 85) or r < 5: continue
            a = math.atan2(dy, dx); hour = round(a / (TAU / 12)); da = a - hour * TAU / 12; lit = beat is not None and hour % 4 == beat; quarter = hour % 3 == 0; c = None
            minute = round(a / (TAU / 60)); dm = abs(a - minute * TAU / 60) * r
            if abs(r - 66) < 1.5: c = 4 if abs(r - 66) < .7 else 3          # the ring of the hours
            elif 56 - (2.5 if quarter else 0) < r < 66 and abs(da) * r < (1.5 if quarter else 1.0): c = 4          # notches of the hours
            elif 61.5 < r < 66 and dm < .55: c = 2          # and of the minutes
            elif abs(r - 44) < .7 and (int(a * 48 / TAU + 96) % 4 or quarter): c = 3
            elif 47 < r < 54 and abs(da) * r + abs(r - 50.5) * (1 if quarter else 1.6) < (3.3 if quarter else 2.2): c = 5 if lit else 4 if quarter else 3          # signs of the hours
            elif abs(r - 23) < .8 and around(a, 9, 3) < .7: c = 3
            elif r > 67.5:          # tongues of fire
                long = (16 if quarter else 10.5 if hour % 3 == 1 else 7.5) + (2.5 * noise(hour % 12, frame, 5) if frame >= 3 else 0) + (3 if lit else 0)
                deep, q = flame_ray(r, da, 68.2, min(long, 16.8), 4.4 if quarter else 3.3, 4.2)
                if deep > 0: c = 1 if deep < 1 else 5 if q < .2 and deep > 1.9 or lit and q < .45 else 4 if q < .45 else 3 if q < .7 else 2
            ha = (a - hand + math.pi) % TAU - math.pi          # the pointer and the light it throws
            if 7 < r < 60 and abs(ha) * r < 2.6 * (1 - (r - 7) / 53) ** .8 + .45: c = 5 if abs(ha) * r < 1 and r < 44 else 4
            elif c is None and 24.5 < r < 43 and 0 < ha < .5 and (x + y) % 2 == 0 and int(r / 3) % 2: c = 6
            elif c is None and r < 12 and abs(r - 9) < 1.1: c = 4
            if c is None: continue
            if frame < 4 and r > reach - 6: c = 5
            p[x, y] = veil(SUN[4], 150) if c == 6 else SUN[min(5, c + (1 if lit and c in (3, 4) and r > 55 else 0))]
    outlined_veil(im, SUN[1] if frame < 9 else veil(SUN[1], 170))
    marks = [(mx + math.cos(TAU * i / 12) * 50.5 * k, my + math.sin(TAU * i / 12) * 50.5 * k * FLAT) for i in range(12)]
    if beat is not None:
        for i, (x, y) in enumerate(marks):
            if i % 4 == beat: spark(p, size, int(x), int(y) - 4, True, SUN[3])
    if frame >= 8: crumble(im, frame - 7, SUN[4]); rise(p, size, marks, frame, SUN[3], 12); return im
    return tidy(im)


def sun_hit(frame):
    """A small sun flares up where the light strikes: its rays turn and fly apart."""
    side = 34; m = side / 2; im, p = blank(side, side); disc = (3.2, 5.4, 0, 0, 0, 0)[frame]; ring = (0, 0, 8.2, 11.2, 0, 0)[frame]; base = (3.6, 6.2, 9.6, 12.6, 13.6, 0)[frame]; long = (4, 9.5, 6.6, 3.8, 2.6, 0)[frame]; rot = frame * .2
    for y in range(side):
        for x in range(side):
            dx, dy = x + .5 - m, y + .5 - m; r = math.hypot(dx, dy); a = math.atan2(dy, dx) - rot; i = round(a / (TAU / 8)); da = a - i * TAU / 8; c = None
            if r < disc: c = SUN[5] if r < disc - 1.6 else SUN[4] if r < disc - .8 else SUN[1]
            elif ring and abs(r - ring) < (1.5, .8)[frame - 2] and around(a, 8, frame) < (.8, .55)[frame - 2]: c = SUN[4] if abs(r - ring) < .6 else SUN[2 if frame == 2 else 1]
            elif long:
                deep, q = flame_ray(r, da, base, long * (1 if i % 2 == 0 else .62), (2.6, 3, 2.5, 1.9, 1.3, 0)[frame] * (1 if i % 2 == 0 else .75), 1.6)
                if deep > 0: c = SUN[1] if deep < .8 and frame < 4 else SUN[5] if q < .3 and frame < 2 else SUN[4] if q < .55 and frame < 3 else SUN[3] if frame < 4 else SUN[2]
            if c: p[x, y] = c
    for i in range((0, 0, 4, 6, 7, 6)[frame]):
        a = TAU * (i + .5) / 7 + rot; far = (0, 0, 13, 14.5, 15, 15.5)[frame] * (.6 + .4 * noise(i, 3)); x, y = int(m + math.cos(a) * far), int(m + math.sin(a) * far)
        if not p[x, y][3]: spark(p, (side, side), x, y, frame < 5 and i % 2 == 0, SUN[3] if frame < 5 else SUN[2])
    return tidy(im) if frame < 4 else im


def pictures():
    """name: (cells, directions, pictures per second, loops, varied)"""
    return {
        "soul_flame": ([soul_flame(d, b) for d in range(16) for b in range(3)], 16, 12, True), "soul_blast": ([soul_blast(i) for i in range(7)], 1, 14), "soul_ring": ([soul_ring(i) for i in range(10)], 1, 12),
        "melt_burst": ([melt_burst(i) for i in range(8)], 1, 14), "melt_web": ([melt_web(i) for i in range(10)], 1, 11), "spark_shower": ([spark_shower(i) for i in range(5)], 1, 14),
        "steam_jet": ([steam_jet(i) for i in range(9)], 1, 14), "boil_web": ([boil_web(i) for i in range(10)], 1, 12), "steam_puff": ([steam_puff(i) for i in range(6)], 1, 9),
        "sun_eye": ([sun_eye(i) for i in range(10)], 1, 12), "sun_ray": ([sun_ray(i) for i in range(32)], 32, 1), "sun_web": ([sun_web(i) for i in range(10)], 1, 12), "sun_hit": ([sun_hit(i) for i in range(6)], 1, 14),
    }


def cropped(im): return im.crop(im.getbbox())


def icons():
    """For cards and lists, at most 48 pixels wide and high."""
    return {"FIRE+GHOST": cropped(soul_flame(7, 0, 1.6, 8)), "FIRE+STEEL": cropped(melt_burst(3)), "FIRE+WATER": cropped(steam_jet(4, .6)), "FIRE+PSYCHIC": cropped(sun_eye(5, .62))}
