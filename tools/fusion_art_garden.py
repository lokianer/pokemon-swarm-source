"""More pictures of fused attacks for fusion_art.py: the winter rose, the nightshade, the wildfire and the dream bloom.

All of them are drawn by this file, nothing comes from the games. Stems, canes and petals are strands that get thin towards their
ends, a rose is made of crescents that lie around its heart, fire is noise that rises and is cut off at certain values, the grounds
are spiral canes, stains joined by roots, a ragged line of fire and bands of light that follow a bent flow."""
import functools, math, pathlib, random, sys
from PIL import Image

sys.dont_write_bytecode = True
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from fusion_art import lerp, noise, outlined, ramp, smooth
from fusion_art_tree import Field, put, spark, tidy
from fusion_art_spirits import soft, stroke, veil
from fusion_art_glow import around, clamp, torn_ring
from fusion_art_shade import stage

TAU = math.tau
NONE = (0, 0, 0, 0)
WHITE = (255, 255, 255, 255)
FLAT = .72           # the ground is seen from above at an angle: this much as high as wide

ICE = ramp("22428c 5c94e4 a4d2fa e2f5ff ffffff")           # line, shade, body, light, core
BLUSH = ramp("b83c84 ff86c2 ffcfe6")
FROZEN = ramp("0c2a26 155040 228060 62c0a0 c4f2ee")       # the green of a frozen stem
RIME = ((84, 138, 212, 170), (176, 220, 252, 170), (238, 250, 255, 255))
NIGHT = ramp("0a1210 12281e 1c4430 34704a 62a878")        # the leaves of the nightshade
PURPLE = ramp("2e1054 6a30b4 a468e8 dcb4ff")
JUICE = ramp("3c1268 8a34d4 c470fa f2c4ff ffffff")
BERRY = ((8, 5, 14, 255), (40, 24, 80, 255), (128, 88, 212, 255), (74, 50, 128, 255))
STAIN = ((50, 18, 84, 170), (112, 46, 166, 170), (176, 104, 236, 255), (236, 190, 255, 255))
PINE = ramp("0e2a1c 1a4a2c 2a7038 4c9c48 8cc860")
CHAR = ramp("140c0c 2c1a18 4a2c24 6e4634")
HOT = ramp("7a1810 c83018 f06a1c ffa828 ffe070 fffbd8")
ASH = (150, 140, 132, 255)
LOTUS = ramp("3a1466 fff4dc ffd2ea ff94cc ea58b4")        # line, then from the heart of a petal to its tip
LILAC = ramp("2e1260 f4e6ff d8bcff a884f4 7c54d8")
AQUA = ramp("146c7c 46c8c4 98f2e2 e2fff6")
DREAM = ((255, 170, 216, 255), (140, 232, 224, 255), (196, 164, 255, 255))
DUSK = (58, 28, 112, 170)


def blank(w, h): im = Image.new("RGBA", (w, h)); return im, im.load()
def solid(im): return im.point([*range(256)] * 3 + [255 if a else 0 for a in range(256)])
def cropped(im): return im.crop(im.getbbox())
def lit(f, i): return f.d[max(0, i - f.w - 1)] > 0 or f.d[max(0, i - f.w)] > .4
def low(f, i): return f.d[min(f.w * f.h - 1, i + f.w + 1)] > 0


def petal(f, base, tip, wide, z, strand, skew=1.0, bend=0.0, least=.4):
    """A leaf or a petal from its base to its tip. `skew` above 1: widest near the tip. Field.t runs from 0 to 100 along it."""
    (ax, ay), (bx, by) = base, tip; long = math.hypot(bx - ax, by - ay) or 1; nx, ny = -(by - ay) / long, (bx - ax) / long; n = max(2, math.ceil(long / .45))
    for i in range(n + 1):
        u = i / n; s = math.sin(math.pi * u); f.stamp(ax + (bx - ax) * u + nx * bend * s, ay + (by - ay) * u + ny * bend * s, max(least, wide * max(0, math.sin(math.pi * u ** skew)) ** .7), u * 100, z, strand)


def veiled(im, alpha, keep=None):
    """The whole picture lets the ground through."""
    p = im.load()
    for y in range(im.height):
        for x in range(im.width):
            if p[x, y][3] > alpha and p[x, y] != keep: p[x, y] = veil(p[x, y], alpha)
    return im


def glints(p, size, spots, frame, soft_, seed=1, share=.4):
    """Points of light that take turns."""
    for n, (x, y) in enumerate(spots):
        if noise(n, frame, seed) < share and 1 < x < size[0] - 2 and 1 < y < size[1] - 2: spark(p, size, int(x), int(y), noise(n, frame, seed + 1) < .5, soft_)


# Winter rose ----------------------------------------------------------------------------------------------------------------------
STEM, LEAF, THORN, HEART = 1, 2, 3, 4
RINGS = ((3.4, 2, 3.0), (8.2, 3, 3.6), (13.6, 3, 4.2), (19.4, 4, 4.7), (25, 5, 5.0), (30.5, 5, 3.3))          # how far from the heart, how many petals, how thick


@functools.lru_cache(None)
def rose_field(k, high, wide, rings):
    w, h = round(96 * k), round(92 * k); f = Field(w, h); bx, by = w / 2, h - .6; thin = max(k, .62); top = 44 * high
    def at(x, y): return (bx + x * k, by - y * k)
    stroke(f, [at(0, 0), at(-2.6, top * .3), at(2.2, top * .64), at(0, top)], [2.7 * thin, 2.2 * thin, 1.9 * thin, 1.6 * thin], 1, STEM)
    for side, far in ((-1, 12), (1, 13), (-1, 6), (1, 5)): stroke(f, [at(side * 1.5, 1.8), at(side * far * .6, 1.0), at(side * far, .1)], [1.7 * thin, 1.1 * thin, .4], 1, STEM)
    if high > .5:
        for x, y, tx, ty, z in ((-2.6, top * .3, -21, top * .3 + 9, 0), (2.2, top * .64, 20, top * .64 + 5, 0), (-1, top * .12, 13, top * .12 + 9, 0)): petal(f, at(x, y), at(tx, ty), 4.3 * k * min(1, high), z, LEAF, .8, 2.2 * k * (1 if tx < 0 else -1))
        for u, side in ((.17, 1), (.44, 1), (.52, -1), (.8, -1), (.86, 1)):
            x = (-2.6 * math.sin(u * 4.4)) * .8; f.line(at(x + side * 1.6, top * u), at(x + side * 5.6, top * u + 2.4), .95 * thin, .3, 0, 0, 2, THORN, fine=.4)
    cx, cy = at(0, top + 12 * wide)
    if rings:
        for a in (.62, 1.57, 2.52): petal(f, (cx, cy), (cx + math.cos(a) * (33 * wide + 5) * k, cy + math.sin(a) * (29 * wide + 4) * k), 3.3 * k, 3, LEAF, .75)          # the green under the bloom
        f.stamp(cx, cy, 2.5 * thin * wide, 0, 40, HEART)
    for j, (far, n, thick) in enumerate(RINGS[:rings]):
        for q in range(n):
            mid = TAU * q / n + j * 1.13 - 1.25; span = TAU / n * (.34 if j == 5 else .6 if j == 4 else .7); steps = int(far * span * 2 * k / .4) + 4
            for i in range(steps + 1):
                u = i / steps; a = mid + (u * 2 - 1) * span; s = math.sin(math.pi * u); r = (far + (3.2 if j == 5 else 1.7) * s) * wide
                f.stamp(cx + math.cos(a) * r * k, cy + math.sin(a) * r * k * .88, max(.42, thick * k * wide * s ** .55), r, 30 - j * 3 + q % 2, 10 + j * 6 + q)
    return f, (cx, cy)


def shattered(im, cx, cy, far, gone, seed, below):
    """Breaks what lies above `below` into slanted shards that fly apart."""
    out, o = blank(*im.size); p = im.load(); w, h = im.size
    for y in range(h):
        for x in range(w):
            c = p[x, y]
            if not c[3]: continue
            if y >= below: o[x, y] = c; continue
            u, v = math.floor((x + y * .5) / 11), math.floor((y - x * .35) / 9)
            if noise(u, v, seed) < gone: continue
            mx = (11 * (u + .5) - 4.5 * (v + .5)) / 1.175; my = 9 * (v + .5) + .35 * mx; l = math.hypot(mx - cx, my - cy) or 1; push = far * (.45 + .8 * noise(u, v, seed + 1))
            nx, ny = int(x + (mx - cx) / l * push), int(y + (my - cy) / l * push + far * .28)
            if 0 <= nx < w and 0 <= ny < below: o[nx, ny] = c
    return out


def winter_rose(frame, k=1.0):
    """A huge rose of ice: 0 to 4 it grows and opens, 5 to 9 it glitters, 10 and 11 it shatters."""
    high, wide, rings = ((.3, 0, 0), (.72, .5, 1), (1, .52, 2), (1, .72, 4), (1, .88, 6))[frame] if frame < 5 else (1, 1, 6)
    f, (cx, cy) = rose_field(k, high, wide, rings); w, h = f.w, f.h; size = (w, h); im, p = blank(w, h); thin = max(k, .62); sweep = cx + (-40 + (frame - 5) * 20) * k if 5 <= frame <= 9 else None
    for y in range(h):
        for x in range(w):
            i = y * w + x; d = f.d[i]
            if d > 1: continue
            kind = f.id[i]; deep = -d; up = lit(f, i)
            if kind >= 10:
                if d > 0: c = ICE[0]
                else:
                    outer = math.hypot((x + .5 - cx) / k, (y + .5 - cy) / k / .88) > f.t[i]
                    shade = (x - cx) + (y - cy) > 0
                    if outer and deep < 1.25 * thin: c = BLUSH[2] if up else BLUSH[0] if shade and low(f, i) else BLUSH[1]
                    elif outer: c = ICE[4] if not shade and deep < 3.3 * thin else ICE[3] if not shade or deep < 2.3 * thin else ICE[2]
                    else: c = ICE[1] if deep < 1.5 * thin else ICE[2]
                    if sweep is not None and abs(x - y * .5 - sweep + cy * .5) < 3.5 * thin: c = WHITE if c in (ICE[3], ICE[4], ICE[2]) else BLUSH[2] if c in BLUSH else ICE[3]
            elif kind == HEART: c = BLUSH[0] if d > -.9 else BLUSH[1]
            elif kind == THORN: c = FROZEN[0] if d > 0 else FROZEN[4]
            else:
                c = FROZEN[0] if d > 0 else FROZEN[4] if up and f.r[i] > .8 else FROZEN[3] if kind == LEAF and 44 < f.t[i] < 100 and abs(deep - f.r[i]) < .55 else FROZEN[1] if low(f, i) else FROZEN[2]
                if d <= 0 and c == FROZEN[2] and noise(x, y, 3) < .16: c = FROZEN[3]          # frost
                if frame < 5 and kind == STEM and f.t[i] > 86 and d <= 0 and high < 1: c = ICE[3]
            p[x, y] = c
    tidy(im)
    for n in range(9 if 5 <= frame <= 9 else 0):          # it glitters: stars that take turns
        if (n + frame) % 3: continue
        a = noise(n, 8) * TAU; far = 22 * math.sqrt(noise(n, 9)) * k; x, y = int(cx + math.cos(a) * far), int(cy + math.sin(a) * far * .88)
        for j in range(1, 4 if k > .8 else 2):
            for dx, dy in ((j, 0), (-j, 0), (0, j), (0, -j)): put(p, size, x + dx, y + dy, WHITE if j == 1 and k > .8 else BLUSH[1], True)
        put(p, size, x, y, WHITE, True)
    if 5 <= frame <= 9: glints(p, size, [(cx + math.cos(noise(n, 1) * TAU) * (27 + 13 * noise(n, 2)) * k, cy + math.sin(noise(n, 1) * TAU) * (24 + 10 * noise(n, 2)) * k) for n in range(16)] + [(cx + (noise(n, 3) - .5) * 40 * k, cy + (30 + 22 * noise(n, 4)) * k) for n in range(4)], frame, ICE[2], 5, .36)
    if frame >= 10:
        n = frame - 10; im = shattered(im, cx, cy, (2.6, 11)[n] * k, (0, .38)[n], 7, int(cy + 30 * k)); p = im.load()
        if n: veiled(im, 170, WHITE)
        glints(p, size, [(cx + (noise(q, 6) - .5) * 84 * k, cy + (noise(q, 7) - .55) * 64 * k) for q in range(16)], frame, BLUSH[1], 9, .6)
    return im


CANE = [(0, 0), (-3.5, 12), (3, 24), (-1.5, 36), (4, 47.5)]


@functools.lru_cache(None)
def cane_picture(scale, seed=0):
    w, h = 40, 52; f = Field(w, h); bx, by = 20, 51.4; line = smooth([(bx + x * scale ** .6, by - y * scale) for x, y in CANE], 12); n = len(line) - 1
    for i, (x, y) in enumerate(line):
        u = i / n; r = (3.5 * (1 - u) ** .62 + .45) * min(1, .55 + scale * .5); f.stamp(x, y, r, u * 100, 1, STEM)
        if 0 < i < n and i % 8 == 4 and r > 1.0 and scale > .3:          # thorns, by turns on each side
            ax, ay = line[i + 1][0] - line[i - 1][0], line[i + 1][1] - line[i - 1][1]; l = math.hypot(ax, ay) or 1; side = 1 if i // 8 % 2 else -1; nx, ny = -ay / l * side, ax / l * side; long = 5.2 * min(1, scale + .2)
            f.line((x + nx * r * .6, y + ny * r * .6), (x + nx * (r + long) + ax / l * 2.2, y + ny * (r + long) + ay / l * 2.2), 1.15, .28, 0, 0, 2, THORN, fine=.35)
    for side, far, up in ((-1, 9, 5), (1, 8, 6), (-1, 5, 8.5), (1, 12, 2.5), (-1, 13, 2)): f.line((bx + side * 2, by - 1), (bx + side * far, by - up * min(1, scale + .3)), 1.3, .3, 0, 0, 0, HEART, fine=.4)          # ice that breaks out of the ground
    im, p = blank(w, h)
    for y in range(h):
        for x in range(w):
            i = y * w + x; d = f.d[i]
            if d > 1: continue
            kind = f.id[i]; up = lit(f, i)
            if kind == STEM:
                c = FROZEN[0] if d > 0 else FROZEN[4] if up else ICE[3] if noise(x, y, 5) < .2 and f.r[i] > 1.2 else FROZEN[1] if low(f, i) or (int(f.t[i] / 6.5) % 2 == 0 and d > -1.4 and f.r[i] > 1.8) else FROZEN[3] if d < -1.9 else FROZEN[2]
            else: c = ICE[0] if d > 0 else WHITE if up else ICE[3] if d < -.5 else ICE[2]
            p[x, y] = c
    return tidy(im)


def ice_thorn(frame):
    """A frosted briar stabs out of the ground and breaks."""
    w, h = 40, 52; size = (w, h)
    if frame < 5:
        im = cane_picture((.2, .56, .9, 1, 1)[frame]).copy(); p = im.load()
        if frame == 2: spark(p, size, 23, 6, True, ICE[2])
        if frame == 3: spark(p, size, 24, 3, True, ICE[2]); glints(p, size, [(8 + 25 * noise(n, 1), 6 + 36 * noise(n, 2)) for n in range(7)], frame, ICE[2], 2, .7)
        if frame == 4: glints(p, size, [(8 + 25 * noise(n, 3), 6 + 36 * noise(n, 4)) for n in range(7)], frame, BLUSH[1], 2, .5)
        return im
    whole = cane_picture(1); im, p = blank(w, h); n = frame - 5; cuts = (0, 13, 24, 35, 52)
    for part, (sx, sy) in enumerate((((1, 4, 7, 0), (0, 6, 20, 0)), ((-1, -3, -6, 0), (0, 4, 14, 0)), ((1, 2, 4, 5), (0, 2, 8, 12)), ((0, 0, 0, 0), (0, 0, 0, 0)))):
        if n == 3 and part < 2: continue
        a = whole.load(); dx, dy = sx[n], sy[n]
        for y in range(cuts[part], cuts[part + 1]):
            for x in range(w):
                yy = y + (x // 2 + part) % 3 - 1
                if not 0 <= yy < h or not a[x, yy][3] or (part < 3 and yy > 47): continue
                if 0 <= x + dx < w and 0 <= yy + dy < h: p[x + dx, yy + dy] = a[x, yy] if n < 2 or (part == 3 and n < 3) else veil(a[x, yy], 170)
    if n == 0:          # the cracks
        for y0 in cuts[1:4]:
            for x in range(w):
                y = y0 + (x // 2) % 3 - 1
                if p[x, y][3]: p[x, y] = WHITE if x % 4 else ICE[0]
    glints(p, size, [(6 + 28 * noise(q, 5), 8 + 40 * noise(q, 6)) for q in range(9)], frame, ICE[2], 4, (.4, .6, .7, .5)[n])
    return im


VINE = 1


@functools.lru_cache(None)
def rose_parts(size, radius, seed):
    """Canes that wind out of the middle in a spiral, their side shoots curl back, each ends in a flower of frost. And where rime lies."""
    w, h = size; mx, my = w / 2, h / 2; f = Field(w, h); rng = random.Random(seed); flowers = [(mx, my, 0, 10.5)]
    def at(a, r): return (mx + math.cos(a) * r, my + math.sin(a) * r * FLAT)
    def cane(a, r, turn, stop, rad, j, shoots):
        last = at(a, r); i = 0; q = 1.0; first = r
        while r < stop:
            i += 1; r += 1.5; a += turn * 2.5 / (r + 9) + .08 * math.sin(i / 4 + j); now = at(a, r); nq = clamp((stop - r) / (stop - first) * 1.5 + .28)
            f.line(last, now, rad * q, rad * nq, r - 1.5, r, j % 3, VINE, fine=.5); q = nq
            if i % 5 == 2: f.line(now, at(a + turn * 1.3 / r, r + (3.6 if i % 10 == 2 else -3.6)), .75, .25, r, r, j % 3, VINE, fine=.4)          # a thorn
            if shoots and i % 12 == 7 and r < stop - 14: cane(a, r, -turn, min(radius - 5, r + rng.uniform(11, 19)), rad * .72, j + 1, False)
            last = now
        flowers.append((now[0], now[1], r, 6.6 if shoots else 5.4))
    for j in range(3): cane(TAU * j / 3 + .5, 5, 1, radius * rng.uniform(.84, .95), 2.3, j, True)
    for j in range(3): cane(TAU * (j + .5) / 3 + 1.3, radius * .34, 1, radius * rng.uniform(.7, .9), 1.8, j + 3, True)
    rime = []
    for y in range(h):
        for x in range(w):
            r = math.hypot(x + .5 - mx, (y + .5 - my) / FLAT) / radius
            rime.append(soft(x / 15, y / 9, seed) * .62 + soft(x / 5, y / 3.4, seed + 1) * .38 - r ** 3 * .3 + (.1 if f.d[y * w + x] < 1 else 0) if r < 1.02 else 0)
    return f, sorted(flowers, key=lambda v: v[1]), rime


def frost_flower(p, size, fx, fy, s, bright, turn=0.0):
    """A small rose of ice seen from above: six petals around a rose heart."""
    for y in range(max(0, int(fy - s * FLAT - 2)), min(size[1], int(fy + s * FLAT + 3))):
        for x in range(max(0, int(fx - s - 2)), min(size[0], int(fx + s + 3))):
            dx, dy = x + .5 - fx, (y + .5 - fy) / FLAT; r = math.hypot(dx, dy); lobe = abs(math.cos(3 * math.atan2(dy, dx) + turn)); edge = s * (.42 + .58 * lobe ** .8)
            if r < edge - 1.3: p[x, y] = BLUSH[1] if r < 1.3 else BLUSH[0] if r < 2.3 and s > 6 else WHITE if bright or lobe > .9 else ICE[3] if lobe > .5 else ICE[2]
            elif r < edge: p[x, y] = BLUSH[2] if bright else ICE[2] if lobe > .5 else BLUSH[1]
            elif r < edge + 1: p[x, y] = ICE[0]


def rose_web(frame, size=(176, 126), radius=86, seed=6):
    """Frozen thorny canes with flowers of frost. 0 to 3 they wind outwards, 4 to 7 light runs along them, 8 and 9 they go."""
    grown, beat, fade = stage(frame, 4, 4); w, h = size; f, flowers, rime = rose_parts(size, radius, seed); im, p = blank(w, h)
    front = radius * 1.04 * grown if grown <= 1 else 1e9; pulse = radius * (.2, .45, .72, .98)[beat] if beat is not None else None; band = radius * .2; mx, my = w / 2, h / 2
    for y in range(h):
        for x in range(w):
            i = y * w + x; v = rime[i] - fade * .07
            if v > .44 and math.hypot(x + .5 - mx, (y + .5 - my) / FLAT) < front - 3: p[x, y] = RIME[2] if v > .61 and not fade else RIME[1] if v > .5 else RIME[0]
    for y in range(h):
        for x in range(w):
            i = y * w + x; d = f.d[i]
            if d > 1 or f.t[i] > front or (fade and f.r[i] < (.75, 1.1)[fade - 1]): continue
            if d > 0:
                if f.r[i] >= .7 and not fade: p[x, y] = FROZEN[0]
                continue
            up = lit(f, i); c = FROZEN[4] if up and f.r[i] > .9 else ICE[2] if f.r[i] < .7 else FROZEN[3] if d < -1.1 else FROZEN[2]
            if grown <= 1 and f.t[i] > front - 9: c = WHITE
            elif pulse is not None and pulse - band < f.t[i] <= pulse: c = WHITE if up or d < -1.1 else ICE[3]
            elif fade: c = veil(ICE[2] if up else ICE[1], 170)
            p[x, y] = c
    tidy(im)
    for n, (x, y, r, s) in enumerate(flowers):
        if r > front - 3: continue
        hot = pulse is not None and pulse - band < r <= pulse + 3 or (grown <= 1 and r > front - 16)
        if fade == 2 and n % 2: continue
        frost_flower(p, size, x, y, s * (1.12 if hot else 1) * (1, .8, .6)[fade], hot, n * .7)
        if hot or (n + frame) % 4 == 0: spark(p, size, int(x), int(y - s * .5 - 3), hot, ICE[2])
    return im


# Nightshade -----------------------------------------------------------------------------------------------------------------------
BELL, FRUIT, SAP = 5, 6, 7
BERRIES = ((-9, 14.5), (8, 19), (-4.5, 30.5), (12.5, 27.5))
BELLS = ((-14, 28.5), (13.5, 35), (2.5, 40.5))
WILT = (NIGHT[0], NIGHT[0], NIGHT[1], NIGHT[2], NIGHT[2])


def nightshade(frame, k=1.0):
    """A dark plant shoots up, its bells open, its black berries swell and burst (6 to 8), then it wilts."""
    w, h = round(48 * k), round(52 * k); size = (w, h); f = Field(w, h); s = (.28, .58, .86, 1)[frame] if frame < 4 else 1; droop = (0, .3, .62, 1)[max(0, frame - 8)]; bx, by = w / 2, h - .6 + (0, 0, 2, 8)[max(0, frame - 8)] * k
    def at(x, y, tip=0.0): return (bx + x * s * k * (1 + .12 * droop * tip), by - y * s * k * (1 - .34 * droop * tip) - 0 * tip)
    thin = max(k, .7)
    stroke(f, [at(0, 0), at(-1.4, 10, .2), at(1.2, 20, .5), at(0, 28, .8), at(-2, 36, 1), at(1.5, 44, 1.3)], [2.3 * thin, 1.9 * thin, 1.6 * thin, 1.3 * thin, 1.0 * thin, .5], 2, STEM)
    stroke(f, [at(-.6, 13, .3), at(-8, 21, .8), at(-14, 30, 1.3)], [1.4 * thin, 1.1 * thin, .5], 1, STEM); stroke(f, [at(.6, 17, .4), at(8, 26, .9), at(13.5, 36.5, 1.4)], [1.4 * thin, 1.1 * thin, .5], 1, STEM)
    for side, far in ((-1, 9), (1, 10), (-1, 4.5), (1, 5)): stroke(f, [at(side * 1.2, 1.6), at(side * far * .6, .9), at(side * far, .1)], [1.4 * thin, .9 * thin, .35], 1, STEM)
    if frame >= 1:
        for n, (x, y, tx, ty, tip) in enumerate(((-1.4, 9, -13, 12, .4), (1, 12, 13, 13.5, .5), (-8, 21, -19, 21, 1.1), (8, 26, 19.5, 25, 1.2), (0, 28, -10, 37, 1.1), (0, 30, 9, 41, 1.3), (-2, 37, -8.5, 46, 1.5), (-13, 29, -20, 36, 1.6), (13, 35, 20, 42.5, 1.7))):
            petal(f, at(x, y, tip * .8), at(tx, ty, tip), 3.5 * k * min(1, s + .1), n % 3 * .2, 20 + n, .72, (1.6 if tx < 0 else -1.6) * k)
    swell = {3: 1.8, 4: 2.7, 5: 3.5, 6: 4.3}; bursts = []
    for n, (x, y) in enumerate(BERRIES):
        at_ = at(x, y, .8); first = 6 + n % 2; r = swell.get(frame, 0) if frame < first else 0
        if r: f.stamp(at_[0], at_[1] + r * .3 * k, r * thin, 0, 9, FRUIT + 10 * n)
        if first <= frame < first + 3: bursts.append((at_, frame - first, n))
    for at_, step, n in bursts:          # the juice
        for q in range(8):
            a = TAU * (q + noise(q, n, 1)) / 8; far = (4.5, 9, 12.5)[step] + 3 * noise(q, n, 2); x, y = at_[0] + math.cos(a) * far * k, at_[1] + math.sin(a) * far * .9 * k + (0, 2, 6)[step] * k
            if step == 0: f.line(at_, (x, y), 1.5 * thin, .4, 0, 0, 12, SAP, fine=.4)
            elif noise(q, n, 3) < (.9, .6)[step - 1]: f.line((x, y - (2.6, 1.6)[step - 1] * k), (x, y), .45, (1.25, .9)[step - 1] * thin, 0, 0, 12, SAP, fine=.4)
        if step == 0: f.stamp(at_[0], at_[1], 3.2 * thin, 0, 13, SAP)
    if frame >= 2:
        for n, (x, y) in enumerate(BELLS):
            x, y = at(x, y, 1.2); big = (.6 if frame == 2 else 1) * thin
            f.stamp(x, y + 2.6 * big, 2.3 * big, 0, 8, BELL)
            for side in (-1, 0, 1): f.stamp(x + side * 2.2 * big, y + 5 * big, 1.05 * big, 1, 8, BELL)
    im, p = blank(w, h); leafy = WILT if droop > .5 else NIGHT
    for y in range(h):
        for x in range(w):
            i = y * w + x; d = f.d[i]
            if d > 1: continue
            kind = f.id[i]; up = lit(f, i); rr = f.r[i]
            if kind == STEM: c = leafy[0] if d > 0 else leafy[3] if up and rr > .8 else leafy[1] if low(f, i) and rr > 1.2 else leafy[2]
            elif kind == BELL: c = PURPLE[0] if d > 0 else PURPLE[3] if up else PURPLE[1] if low(f, i) or f.t[i] else PURPLE[2]
            elif kind == SAP: c = JUICE[0] if d > 0 else JUICE[4] if d < -1.9 else JUICE[3] if up or d < -1.2 else JUICE[2]
            elif kind >= 20: c = leafy[0] if d > 0 else leafy[4] if abs(-d - rr) < .5 and 8 < f.t[i] < 92 and not droop else leafy[3] if up else leafy[1] if low(f, i) else PURPLE[1] if f.t[i] > 82 and not droop else leafy[2]
            else: c = BERRY[0] if d > 0 else BERRY[2] if low(f, i) and rr > 2 else BERRY[3] if up else BERRY[1]
            p[x, y] = c
    for n, (x, y) in enumerate(BERRIES):          # they shine
        at_ = at(x, y, .8); r = swell.get(frame, 0) if frame < 6 + n % 2 else 0
        if r >= 2: hx, hy = int(at_[0] - r * .42 * thin), int(at_[1] + r * .3 * k - r * .42 * thin); put(p, size, hx, hy, WHITE, True); r > 3 and put(p, size, hx + 1, hy, WHITE, True); r > 3.5 and put(p, size, hx, hy + 1, JUICE[3], True)
    if 2 < frame < 9:
        for x, y in BELLS: x, y = at(x, y, 1.2); put(p, size, int(x), int(y + 5.4 * thin), (255, 220, 96, 255), True)
    if frame >= 6:          # what drips to the ground
        wide = (5, 9, 13, 15, 15, 13)[frame - 6] * k
        for x in range(int(bx - wide), int(bx + wide) + 1):
            v = noise(x, 5)
            if v < .78: put(p, size, x, h - 1, STAIN[1 if v < .5 else 0], False); v < .3 and abs(x - bx) < wide * .7 and put(p, size, x, h - 2, STAIN[2], False)
    tidy(im)
    if frame >= 10: veiled(im, (170, 110)[frame - 10])
    return im


@functools.lru_cache(None)
def shade_parts(size, radius, seed):
    """Stains that are joined by creeping roots, with leaves around them."""
    w, h = size; mx, my = w / 2, h / 2; rng = random.Random(seed); spots = [(0, 0, 23)]; roots = Field(w, h); leaves = Field(w, h)
    for j in range(4): a = TAU * (j + rng.uniform(-.2, .2)) / 4 + .6; r = radius * rng.uniform(.4, .52); spots.append((math.cos(a) * r, math.sin(a) * r, rng.uniform(14, 19)))
    for j in range(7): a = TAU * (j + rng.uniform(-.25, .25)) / 7; r = radius * rng.uniform(.74, .88); spots.append((math.cos(a) * r, math.sin(a) * r, rng.uniform(10, 14)))
    def at(x, y): return (mx + x, my + y * FLAT)
    pairs = set()
    for i, (x, y, _) in enumerate(spots):
        for j in sorted((j for j in range(len(spots)) if j != i), key=lambda j: math.hypot(spots[j][0] - x, spots[j][1] - y))[:2]: pairs.add((min(i, j), max(i, j)))
    n = 0
    for i, j in sorted(pairs):
        (ax, ay, _), (bx, by, _) = spots[i], spots[j]; l = math.hypot(bx - ax, by - ay); nx, ny = -(by - ay) / l, (bx - ax) / l; bow = rng.uniform(.18, .34) * l * rng.choice((-1, 1))
        line = smooth([(ax, ay), ((ax + bx) / 2 + nx * bow, (ay + by) / 2 + ny * bow), (bx, by)], 14); last = None
        for q, (x, y) in enumerate(line):
            u = q / (len(line) - 1); x += 1.6 * math.sin(u * 17 + i); r = 1.45 - 1.6 * u * (1 - u) * 2; t = math.hypot(x, y)
            if last: roots.line(at(*last[0]), at(x, y), last[1], r, last[2], t, n % 3, 1, fine=.5)
            if q % 7 == 3: side = 1 if q % 14 == 3 else -1; roots.line(at(x, y), at(x + nx * side * 6 + 2, y + ny * side * 6), .7, .3, t, t, n % 3, 1, fine=.4)          # a rootlet
            if q % 9 == 5 and rng.random() < .5:
                a = math.atan2(ny, nx) + (0 if q % 18 == 5 else math.pi) + rng.uniform(-.5, .5); long = rng.uniform(8, 12); n += 1
                petal(leaves, at(x, y), at(x + math.cos(a) * long, y + math.sin(a) * long), 3.0, rng.random(), 20 + n, .72, rng.choice((-1.4, 1.4)));
            last = ((x, y), r, t)
    for x, y, r in spots:
        for q in range(4 if r > 12 else 3):
            a = rng.uniform(0, TAU); n += 1; long = rng.uniform(9, 13); base = (x + math.cos(a) * r * .7, y + math.sin(a) * r * .7); a += rng.uniform(-.9, .9)
            petal(leaves, at(*base), at(base[0] + math.cos(a) * long, base[1] + math.sin(a) * long), 3.4, rng.random(), 20 + n, .72, rng.choice((-1.6, 1.6)))
    stain = []; far = []
    for y in range(h):
        for x in range(w):
            ux, uy = x + .5 - mx, (y + .5 - my) / FLAT; best = max(1 - math.hypot(ux - a, uy - b) / r for a, b, r in spots)
            stain.append(best + (soft(x / 7, y / 5, seed) - .5) * .85 + (soft(x / 2.6, y / 2, seed + 2) - .5) * .25); far.append(math.hypot(ux, uy))
    return roots, leaves, stain, far, spots


def shade_web(frame, size=(176, 126), radius=85, seed=9):
    """Violet stains, creeping roots and dark leaves. 0 to 4 it spreads, 5 to 7 the stains bubble, 8 and 9 it seeps away."""
    grown, beat, fade = stage(frame, 5, 3); w, h = size; mx, my = w / 2, h / 2; roots, leaves, stain, far, spots = shade_parts(size, radius, seed); im, p = blank(w, h)
    front = radius * 1.06 * grown if grown <= 1 else 1e9
    for y in range(h):
        for x in range(w):
            i = y * w + x; v = stain[i] - fade * .16
            if v > .05 and far[i] < front: p[x, y] = STAIN[2] if v > .52 and soft(x / 3 + frame * .6, y / 2.2, 3) > .66 and not fade else STAIN[1] if v > .2 else STAIN[0]
    for f, leaf in ((roots, False), (leaves, True)):
        for y in range(h):
            for x in range(w):
                i = y * w + x; d = f.d[i]
                if d > 1 or far[i] > front - (4 if leaf else 0) or (fade == 2 and (leaf or f.r[i] < 1)): continue
                up = lit(f, i); rr = f.r[i]
                if leaf: c = NIGHT[0] if d > 0 else NIGHT[4] if abs(-d - rr) < .5 and 10 < f.t[i] < 90 else NIGHT[3] if up else NIGHT[1] if low(f, i) else PURPLE[1] if f.t[i] > 80 else NIGHT[2]
                else: c = (NIGHT[0] if rr > .7 else None) if d > 0 else PURPLE[2] if up and rr > .8 else PURPLE[1] if rr > .7 else PURPLE[0]
                if c and grown <= 1 and far[i] > front - 10 and d <= 0 and not leaf: c = JUICE[3]
                if c and fade: c = veil(c, 170)
                if c: p[x, y] = c
    tidy(im)
    for n, (x, y, r) in enumerate(spots):          # bubbles
        if math.hypot(x, y) > front - 6 or fade == 2: continue
        for q in range(3 if r > 12 else 2):
            if beat is None and (n + q + frame) % 3: continue
            if beat is not None and (n + q) % 3 != beat and q: continue
            ax, ay = int(mx + x + (noise(n, q, frame // 2, 1) - .5) * r * 1.1), int(my + (y + (noise(n, q, frame // 2, 2) - .5) * r * 1.1) * FLAT); big = beat is not None and (n + q) % 3 == beat
            for dx, dy, c in ((0, 0, WHITE), (1, 0, JUICE[3]), (-1, 0, JUICE[2]), (0, 1, JUICE[1]), (0, -1, JUICE[3])) + (((1, -1, JUICE[3]), (-1, -1, JUICE[2]), (2, 0, JUICE[1]), (-2, 0, JUICE[1]), (0, -2, JUICE[2]), (1, 1, JUICE[1]), (-1, 1, JUICE[1])) if big else ()): put(p, size, ax + dx, ay + dy, c, True)
    return im


def spore(frame):
    """A puff of spores that drifts."""
    f = Field(14, 14); a = frame * TAU / 4 * .5
    f.stamp(7 + .6 * math.cos(a * 2), 7 + .6 * math.sin(a * 2), 2.5 + .3 * (frame % 2), 0, 1, 1)
    for q in range(3): b = a + TAU * q / 3; f.stamp(7 + math.cos(b) * 4.3, 7 + math.sin(b) * 3.9, .95 + .25 * ((q + frame) % 2), 0, 0, 2 + q)
    im, p = blank(14, 14)
    for y in range(14):
        for x in range(14):
            i = y * 14 + x; d = f.d[i]
            if d <= 1: p[x, y] = JUICE[0] if d > 0 else (220, 255, 150, 255) if d < -1.6 else JUICE[3] if lit(f, i) or d < -1 else JUICE[2] if f.id[i] == 1 else JUICE[1]
    return im


# Wildfire -------------------------------------------------------------------------------------------------------------------------
TIERS = ((8, 30, 19.5), (21, 42, 16.5), (33, 53, 13), (44.5, 63, 9.5), (55, 72, 6.2))          # a bough from where to where, how wide


def pine_at(x, y, less=1.0):
    """What of a pine lies at this point (x from the trunk, y from the foot): tone or None."""
    found = None
    for n, (y0, y1, wide) in enumerate(TIERS):
        wide *= less; ax = abs(x); bottom = y0 + 2.6 * abs(((x + n * 1.7) / 3.4) % 2 - 1) - 4.5 * (ax / wide) ** 2
        if y < bottom or y > y1: continue
        half = wide * (1 - (y - y0) / (y1 - y0)) ** .82 + .6
        if ax > half: continue
        edge = half - ax
        found = 1 if y - bottom < 2.2 else 4 if x < 0 and edge < 2.6 and noise(int(x), int(y) // 2, 4) < .7 else 2 if x > wide * .3 or noise(int(x) // 2, int(y), 6) < .3 else 3
        if n < 4 and y > TIERS[n + 1][0] - 2.5 and ax < TIERS[n + 1][2] * less * .8: found = 1
    if found is None and y < 16 and abs(x) < 2.6 + (1.8 * (1 - y / 5) if y < 5 else 0) + (.8 if int(x * 2 + y * 3) % 5 == 0 and y < 2 else 0): found = 5 if x < -.6 else 6
    return found


def envelope(y, top):
    """How wide the fire around the pine is at this height."""
    if y > top: return max(0, 7 - (y - top) * .55)
    return max([wide * (1 - (y - y0) / (y1 - y0)) ** .82 for y0, y1, wide in TIERS if y0 - 5 <= y <= y1] + [5.0])


def heap(p, size, bx, by, s, wide, high, glow):
    """What is left: charred wood that still glows."""
    for y in range(int(by - high * s - 1), int(by) + 1):
        for x in range(int(bx - wide * s), int(bx + wide * s) + 1):
            ux, uy = (x + .5 - bx) / s, (by - y) / s; top = high * (1 - (abs(ux) / wide) ** 1.7) * (.72 + .5 * soft(ux / 3 + 4, 2, 5))
            if uy > top or abs(ux) > wide: continue
            crack = soft(ux / 2.2, uy / 1.6, 8)
            c = HOT[4] if .47 < crack < .5 and glow > 1 else HOT[2] if .44 < crack < .54 and glow else CHAR[3] if uy > top - 1.1 and ux < 0 else CHAR[1] if crack > .7 else CHAR[2]
            if uy > top - .9 and ux >= 0: c = CHAR[0]
            put(p, size, x, y, c, True)


def burning_tree(frame, k=1.0):
    """A pine shoots up (0 to 2), catches fire from below (3, 4), burns high (5 to 7), collapses (8, 9) and leaves embers (10, 11)."""
    w, h = round(52 * k), round(76 * k); size = (w, h); bx, by = w / 2, h - .5; s = k * ((.36, .7, 1)[frame] if frame < 3 else 1); im, p = blank(w, h)
    top = (0, 0, 0, 13, 36, 62, 78, 82, 62, 34, 10, 0)[frame]; char = (0, 0, 0, 6, 24, 50, 74, 80, 99, 99, 99, 99)[frame]; less = (1,) * 8 + (.55, 0, 0, 0); stump = (99,) * 9 + (25, 0, 0)
    if frame < 10:
        for y in range(h):
            for x in range(w):
                ux, uy = (x + .5 - bx) / s, (by - y - .5) / s
                if frame == 9: ux -= uy * .16
                if uy > stump[frame] + 2 * noise(x, 3): continue
                tone = pine_at(ux, uy, less[frame]) if less[frame] else pine_at(ux, uy, .01) if uy < 16 else (5 if abs(ux) < 2.2 - uy * .03 and uy < 60 else None)
                if frame == 8 and tone is None and abs(ux) < 1.8 - uy * .012 and uy < 66: tone = 5
                if tone is None: continue
                if uy < char + 4 * noise(x // 2, 9): c = HOT[3] if noise(x, y, frame, 2) < .1 else HOT[1] if noise(x, y, 8) < .16 else CHAR[2] if tone in (3, 4, 5) else CHAR[1]
                else: c = (CHAR[2], CHAR[3])[tone - 5] if tone >= 5 else PINE[tone]
                p[x, y] = c
        im = outlined(im, CHAR[0] if char > 40 else PINE[0]); p = im.load()
    if frame >= 9: heap(p, size, bx, by, k, (15, 17, 15)[frame - 9], (7, 9, 7)[frame - 9], (2, 2, 1)[frame - 9])
    if top:
        fire, q = blank(w, h)
        for y in range(h):
            for x in range(w):
                ux, uy = (x + .5 - bx) / s, (by - y - .5) / s; wide = envelope(uy, top); out = max(0, abs(ux) - wide) / 3.4 + max(0, uy - top) / 13
                if uy > top + 14 or out > 1: continue
                v = soft(ux / 4.2 + 9 + (ux * .12) * (uy / 30), (uy - frame * 7.3) / 8.5, 2) * .7 + soft(ux / 2 + 3, (uy - frame * 9) / 4, 5) * .3 - out * .62 - (.2 if p[x, y][3] and abs(ux) < wide - 3 else 0) + (.07 if uy < 3 and frame < 10 else 0)
                if frame >= 10: v -= .1 + abs(ux) / 40
                if v > .4: q[x, y] = HOT[5] if v > .67 else HOT[4] if v > .58 else HOT[3] if v > .5 else HOT[2] if v > .44 else HOT[1]
        tidy(fire, 3); im.alpha_composite(outlined(fire, HOT[0])); p = im.load()
        glints(p, size, [(bx + (noise(n, 1) - .5) * 40 * k, by - (top * (.5 + .7 * noise(n, 2)) + 8) * k) for n in range(12)], frame, HOT[3], 6, .45)
    if frame == 11: glints(p, size, [(bx + (noise(n, 1) - .5) * 30 * k, by - (6 + 20 * noise(n, 2)) * k) for n in range(7)], frame, HOT[3], 6, .7)
    return im


def fire_edge(a, radius, seed): return radius * min(1, .46 + .62 * around(a, 6, seed) + .16 * around(a, 17, seed + 1))


@functools.lru_cache(None)
def fire_parts(size, radius, seed):
    """How far the fire has come in each direction, and how burnt the ground is."""
    w, h = size; mx, my = w / 2, h / 2; edge = []; burnt = []
    for y in range(h):
        for x in range(w):
            dx, dy = x + .5 - mx, (y + .5 - my) / FLAT; a = math.atan2(dy, dx)
            edge.append((math.hypot(dx, dy), fire_edge(a, radius, seed)))
            burnt.append(soft(x / 10, y / 6.5, seed) * .6 + soft(x / 3.6, y / 2.6, seed + 3) * .4)
    return edge, burnt


def tongue(q, size, x, y, high, wide, lean, turn):
    """A flame that stands on the ground."""
    for j in range(int(high) + 1):
        u = j / max(1, high); half = wide * (1 - u) ** .75 + .35; cx = x + lean * u * u * high * .35 + math.sin(u * 4.5 + turn) * u * 1.4
        for px in range(int(cx - half), int(cx + half) + 1):
            e = abs(px + .5 - cx) / half
            put(q, size, px, int(y - j), HOT[5] if u < .3 and e < .4 else HOT[4] if u < .55 and e < .62 else HOT[3] if u < .78 and e < .85 else HOT[2] if u < .92 else HOT[1], True)


def wildfire_web(frame, size=(176, 126), radius=86, seed=4):
    """Burnt grass and a ragged line of fire that creeps outwards (0 to 4), flickers (5 to 7) and goes out (8, 9)."""
    grown, beat, fade = stage(frame, 5, 3); w, h = size; mx, my = w / 2, h / 2; edge, burnt = fire_parts(size, radius, seed); im, p = blank(w, h); g = min(1, grown) if grown <= 1 else 1; g = g ** .8
    for y in range(h):
        for x in range(w):
            i = y * w + x; r, far = edge[i]; far *= g; v = burnt[i]
            if r > far: continue
            rim = far - r
            if rim < 7 and not fade: c = (HOT[3] if v > .56 else HOT[2] if v > .42 else HOT[1]) if rim < 3.2 + 3 * noise(x // 2, y // 2, frame, 1) else CHAR[1] if v > .4 else None
            elif v > .62: c = (ASH if noise(x // 2, y, 7) < .12 else HOT[2] if not fade and noise(x // 2, y // 2, frame // 2, 5) < .05 else CHAR[1]) if fade < 2 else veil(CHAR[1], 170)
            elif v > .43: c = veil(CHAR[0], 170 if fade < 2 else 110) if (x + y * 2) % 7 or v > .5 else CHAR[2]
            else: c = None
            if c: p[x, y] = c
    tidy(im, 3)
    if fade == 2: return im
    fire, q = blank(w, h); flames = []
    for n in range(84):
        a = TAU * (n + noise(n, 3)) / 84; far = fire_edge(a, radius, seed) * g - 1.5
        if noise(n // 3, seed, 9) < .3 or (fade and noise(n, 11) < .55): continue
        flames.append((my + math.sin(a) * far * FLAT, mx + math.cos(a) * far, n))
    for n in range(11 if frame >= 2 and not fade else 0):          # what still burns inside
        a = TAU * noise(n, seed, 21); far = fire_edge(a, radius, seed) * g * (.2 + .5 * noise(n, seed, 22))
        for c in range(3): flames.append((my + math.sin(a) * far * FLAT + (c % 2), mx + math.cos(a) * far + (c - 1) * 3, 100 + n * 3 + c))
    for y, x, n in sorted(flames):
        high = (5 + 8 * noise(n, frame, 4)) * (.5 if fade else 1) * (.75 if y < my else 1); tongue(q, size, x, y, high, 1.5 + 1.5 * noise(n, frame, 5), (noise(n, 6) - .5) * 1.5 + .5, n + frame * 2)
    im.alpha_composite(outlined(fire, HOT[0])); p = im.load()
    glints(p, size, [(x + (noise(n, 1) - .5) * 8, y - 12 - 8 * noise(n, 2)) for y, x, n in flames[::3]], frame, HOT[3], 3, .4)
    return im


def spark_fly(frame):
    """A spark that flies up and glows."""
    im, p = blank(14, 14); a = frame * TAU / 4; x, y = 7 + round(1.5 * math.sin(a)), 6 - (frame % 2)
    for j in range(1, 6): put(p, (14, 14), x - round(math.sin(a - j * .5) * j * .5), y + j + 1, HOT[3] if j < 2 else HOT[2] if j < 4 else HOT[1])
    for dx, dy, c in ((0, 0, HOT[5]), (1, 0, HOT[4]), (-1, 0, HOT[4]), (0, 1, HOT[4]), (0, -1, HOT[4]), (1, 1, HOT[2]), (-1, 1, HOT[2]), (1, -1, HOT[2]), (-1, -1, HOT[2]), (2, 0, HOT[1]), (-2, 0, HOT[1]), (0, -2, HOT[1])): put(p, (14, 14), x + dx, y + dy, c, True)
    if frame % 2: put(p, (14, 14), x, y - 2, HOT[4], True); put(p, (14, 14), x, y - 3, HOT[2], True); put(p, (14, 14), x + 2, y, HOT[3], True); put(p, (14, 14), x - 2, y, HOT[3], True)
    return outlined(im, HOT[0])


# Dream bloom ----------------------------------------------------------------------------------------------------------------------
def dream_paint(p, f, rows, wave=None, glow=False):
    """Petals: pale at the heart, deep at the tip, a rib of light, turquoise where the light falls. `wave`: where a wave of light runs."""
    w, h = f.w, f.h
    for y in range(h):
        for x in range(w):
            i = y * w + x; d = f.d[i]
            if d > 1 or f.id[i] not in rows: continue
            tones = rows[f.id[i]]; t = f.t[i]
            if d > 0: p[x, y] = tones[0]; continue
            if tones is AQUA: p[x, y] = AQUA[3] if lit(f, i) else AQUA[1] if low(f, i) else AQUA[2]; continue
            rib = abs(-d - f.r[i]) < .55 and 12 < t < 86
            c = tones[1] if t < 22 + 6 * noise(x, y, 1) else tones[2] if t < 48 + 6 * noise(x, y, 2) else tones[3] if t < 76 + 5 * noise(x, y, 3) else tones[4]
            if lit(f, i) and f.r[i] > 1: c = AQUA[3] if t < 50 else AQUA[2]
            elif rib: c = tones[1] if t > 30 else WHITE
            if wave is not None and abs(t - wave[f.id[i] % 3]) < 7: c = WHITE if abs(t - wave[f.id[i] % 3]) < 3 else AQUA[3] if c != AQUA[2] else AQUA[2]
            if glow: c = WHITE if c in (tones[1], tones[2], AQUA[3]) else tones[2] if c == tones[3] else tones[3]
            p[x, y] = c


def dream_lotus(frame, k=1.0):
    """A glowing lotus: 0 to 3 it opens, 4 to 9 it breathes and waves of light run through its petals, 10 and 11 it closes."""
    w, h = round(100 * k), round(84 * k); size = (w, h); f = Field(w, h); bx, by = w / 2, h - .6; thin = max(k, .6)
    o = (.14, .44, .76, 1)[frame] if frame < 4 else (.62, .26)[frame - 10] if frame >= 10 else 1 + .06 * math.sin(TAU * (frame - 4) / 6)
    def at(x, y): return (bx + x * k, by - y * k)
    stroke(f, [at(0, 0), at(.8, 7), at(0, 15)], [3.2 * thin, 2.6 * thin, 3.8 * thin], 1, 1)
    for side, far in ((-1, 15), (1, 16), (-1, 8), (1, 7)): stroke(f, [at(side * 2, 2), at(side * far * .6, 1.1), at(side * far, .1)], [1.9 * thin, 1.2 * thin, .4], 1, 1)
    rows = {1: AQUA}; n = 0
    for row, (tones, long, wide, z, angles) in enumerate(((LILAC, 54, 9, 2, (-66, -40, -14, 14, 40, 66)), (LOTUS, 46, 9.4, 4, (-52, -26, 0, 26, 52)), (LILAC, 40, 7.6, 3, (-104, 104)), (LOTUS, 36, 9, 6, (-84, -44, 0, 44, 84)))):
        for q, deg in enumerate(angles):
            a = math.radians(deg) * (.1 + .9 * min(o, 1.1)) * (1 if o >= 1 else 1); reach = long * (.5 + .5 * min(1, o)) * (1.14 if abs(deg) > 80 else 1); n += 1; sid = 10 + n * 3 + row % 3
            while sid % 3 != row % 3: sid += 1
            base = at(math.sin(a) * 3, 15 + row * .6); tip = at(math.sin(a) * reach, 15 + math.cos(a) * reach + (5 if abs(deg) > 80 else 0) * (1 - abs(math.sin(a))))
            petal(f, base, tip, wide * k * (.7 + .3 * min(1, o)), z + (.5 if q % 2 else 0) + (abs(deg) < 1) * .7, sid, 1.25, (2.6 if deg > 0 else -2.6) * k * min(1, o) * (abs(deg) > 1)); rows[sid] = tones
    im, p = blank(w, h); beat = frame - 4 if 4 <= frame <= 9 else None
    dream_paint(p, f, rows, None if beat is None else [(beat * 100 / 6 + shift) % 100 for shift in (8, 8, 8)])
    if o > .7:          # the light in its heart
        cx, cy = at(0, 15 + 30 * min(o, 1))
        for q in range(7 if beat is not None else 3): a = -math.pi / 2 + (q - 3) * .34 if beat is not None else -math.pi / 2 + (q - 1) * .5; far = (10 + 9 * noise(q, frame, 3)) * k; spark(p, size, int(cx + math.cos(a) * far * 1.6), int(cy + math.sin(a) * far), (q + frame) % 2 == 0, AQUA[2])
    foot = h - 3.2 * k
    if frame >= 1: torn_ring(p, size, bx, foot, (24 if frame < 10 else 20) * k * min(1, .5 + o * .5), 1.5 * thin, (veil(AQUA[0], 170), AQUA[1], AQUA[3]), 3 + (frame % 2), .62, 7, .16, False)
    if beat is not None: torn_ring(p, size, bx, foot, (30 + beat * 3.2) * k, 1.2 * thin, (veil(LOTUS[0], 170), DREAM[(beat) % 3], WHITE), 5 + beat, .5, 9, .16, False)
    tidy(im)
    if frame == 11: veiled(im, 170, WHITE)
    return im


def dream_flower(frame):
    """A small one: it opens (0 to 3), lets out a ring of light (4 to 6) and goes (7, 8)."""
    w, h = 38, 44; size = (w, h); f = Field(w, h); bx, by = w / 2, h - .6; o = (.1, .3, .7, 1, 1.05, 1, 1, .9, .7)[frame]; high = (9, 17, 21, 22, 22, 22, 22, 22, 22)[frame]
    def at(x, y): return (bx + x, by - y)
    stroke(f, [at(0, 0), at(-2, high * .35), at(1.4, high * .7), at(0, high)], [1.7, 1.3, 1.1, 1.3], 1, 1)
    for side, far in ((-1, 7), (1, 6)): stroke(f, [at(side, 1.4), at(side * far * .6, .9), at(side * far, .1)], [1.2, .8, .35], 1, 1)
    if frame: petal(f, at(-2, high * .35), at(-10, high * .35 + 5), 2.2, 0, 2, .8, 1.2); petal(f, at(1.4, high * .62), at(9, high * .62 + 5), 2.1, 0, 3, .8, -1.2)
    rows = {1: AQUA, 2: AQUA, 3: AQUA}; n = 0
    for row, (tones, long, wide, z, angles) in enumerate(((LILAC, 15, 3.5, 2, (-72, -36, 0, 36, 72)), (LOTUS, 11, 3.6, 4, (-98, -50, 0, 50, 98)))):
        for q, deg in enumerate(angles):
            a = math.radians(deg) * (.12 + .88 * min(o, 1.05)); reach = long * (.45 + .55 * min(1, o)); n += 1; sid = 10 + n * 3 + row
            petal(f, at(math.sin(a) * 1.2, high), at(math.sin(a) * reach, high + math.cos(a) * reach + (2 if abs(deg) > 90 else 0)), wide * (.65 + .35 * min(1, o)), z + (q % 2) * .5 + (deg == 0) * .7, sid, 1.25, (1.1 if deg > 0 else -1.1) * (deg != 0)); rows[sid] = tones
    im, p = blank(w, h); dream_paint(p, f, rows, None, frame == 4); tidy(im); cx, cy = at(0, high + 6)
    if 4 <= frame <= 7:
        n = frame - 4; torn_ring(p, size, cx, cy, (7, 12, 16.5, 18)[n], (2.6, 2.4, 2.0, 1.4)[n], (veil(LOTUS[0], 170), DREAM[1] if n % 2 else DREAM[0], WHITE), 4 + n, (1, .9, .75, .5)[n], 8, .62, False)
    if frame >= 7:
        veiled(im, (170, 110)[frame - 7], WHITE)
        glints(p, size, [(cx + (noise(q, 1) - .5) * 30, cy + (noise(q, 2) - .5) * 24) for q in range(10)], frame, DREAM[0], 2, .6)
    elif frame >= 3: glints(p, size, [(cx + (noise(q, 1) - .5) * 30, cy + (noise(q, 2) - .6) * 22) for q in range(8)], frame, AQUA[2], 2, .35)
    return im


@functools.lru_cache(None)
def dream_parts(size, radius, seed):
    """Bands of light that follow a bent flow: for each point which band, where across it, how thick the band is there, how far along."""
    w, h = size; mx, my = w / 2, h / 2; out = []
    for y in range(h):
        for x in range(w):
            ux, uy = x + .5 - mx, (y + .5 - my) / FLAT; r = math.hypot(ux, uy) / radius
            if r > 1.03: out.append(None); continue
            wx = ux + 34 * (soft(x / 44, y / 34, seed) - .5); wy = uy + 34 * (soft(x / 44 + 9, y / 34 + 4, seed + 1) - .5)
            phase = (wy + .3 * wx) / 18 + 1.9 * math.sin(wx / 27 + wy / 60 + 1) + 40; band = math.floor(phase); u = phase - band
            thick = clamp(soft(wx / 30 + band * 5.3, band * 3.7, seed + 2) * 2.3 - .34 - r ** 3 * .8) * .45 * (noise(band, seed, 7) < .88)
            out.append((band, abs(u - .5), thick, wx, r * radius))
    stars = [(mx + math.cos(a) * r, my + math.sin(a) * r * FLAT, r) for a, r in ((noise(n, seed, 1) * TAU, radius * (.12 + .84 * math.sqrt(noise(n, seed, 2)))) for n in range(34))]
    return out, stars


def dream_web(frame, size=(200, 144), radius=99, seed=3):
    """Curved bands of light that flow like a dream, with small stars. 0 to 3 they spread, 4 to 7 light runs along them, 8 and 9 they thin out."""
    grown, beat, fade = stage(frame, 4, 4); w, h = size; parts, stars = dream_parts(size, radius, seed); im, p = blank(w, h); front = radius * 1.05 * grown if grown <= 1 else 1e9
    for y in range(h):
        for x in range(w):
            part = parts[y * w + x]
            if not part: continue
            band, off, thick, wx, r = part
            if r > front: continue
            thick *= (1, .62, .34)[fade]
            if grown <= 1: thick *= clamp((front - r) / 18)
            if thick < .07 or off > thick: continue
            run = math.sin(wx / 15 - (beat or 0) * TAU / 4 + band * 2.1) if beat is not None else -1
            c = WHITE if off < thick * .3 and (run > .35 or (grown <= 1 and r > front - 22)) else (255, 240, 250, 255) if off < thick * .22 else DREAM[band % 3]
            if run > .75: c = WHITE
            if fade == 2: c = veil(c, 170)
            p[x, y] = c
    im = outlined(tidy(im, 3), DUSK); p = im.load()
    for n, (x, y, r) in enumerate(stars):
        if r > front - 5 or (fade and n % (fade + 1)) or p[int(x), int(y)][3] == 255: continue
        big = (n + frame) % 3 == 0
        if big:
            for dx, dy in ((2, 0), (-2, 0), (0, 2), (0, -2)): put(p, size, int(x) + dx, int(y) + dy, DREAM[2], True)
        elif (n + frame) % 3 == 1 and n % 2: continue
        spark(p, size, int(x), int(y), True, (255, 226, 130, 255) if n % 3 else DREAM[0])
        for dx, dy in ((1, 1), (-1, 1), (1, -1), (-1, -1)): put(p, size, int(x) + dx, int(y) + dy, DUSK)
    return im


def pictures():
    """name: (cells, directions, pictures per second, loops, varied)"""
    return {
        "winter_rose": ([winter_rose(i) for i in range(12)], 1, 10), "ice_thorn": ([ice_thorn(i) for i in range(9)], 1, 13), "rose_web": ([rose_web(i) for i in range(10)], 1, 11),
        "nightshade": ([nightshade(i) for i in range(12)], 1, 12), "shade_web": ([shade_web(i) for i in range(10)], 1, 11), "spore": ([spore(i) for i in range(4)], 1, 8, True),
        "burning_tree": ([burning_tree(i) for i in range(12)], 1, 12), "wildfire_web": ([wildfire_web(i) for i in range(10)], 1, 11), "spark_fly": ([spark_fly(i) for i in range(4)], 1, 10, True),
        "dream_lotus": ([dream_lotus(i) for i in range(12)], 1, 10), "dream_flower": ([dream_flower(i) for i in range(9)], 1, 12), "dream_web": ([dream_web(i) for i in range(10)], 1, 10),
    }


def icons():
    """For cards and lists, at most 48 pixels wide and high: the rose of ice, the plant with its berries, the burning pine, the lotus."""
    return {"GRASS+ICE": cropped(solid(winter_rose(7, .62)).crop((6, 0, 54, 47))), "GRASS+POISON": cropped(solid(nightshade(5, .9))), "FIRE+GRASS": cropped(solid(burning_tree(6, .6))), "GRASS+PSYCHIC": cropped(solid(dream_lotus(5, .48)))}
