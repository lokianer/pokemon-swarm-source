"""More pictures of fused attacks for fusion_art.py: the soul mirror, the mask of frost, the whale of stars and the sea of rocks.

All of them are drawn by this file, nothing comes from the games. The mirror, the mask and the whale are asked pixel by pixel what
lies there, so they can rise, break and be made smaller. The wave is built of slabs that lie along its curl and fall one by one.
The grounds: dark water that mirrors lights, feathers of frost, a galaxy, crests of layered stone that travel."""
import functools, math, pathlib, random, sys
from PIL import Image

sys.dont_write_bytecode = True
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from fusion_art import lerp, noise, outlined, ramp, smooth
from fusion_art_tree import put, tidy
from fusion_art_spirits import soft, veil
from fusion_art_wilds import blank, clamp, frac, stage
from fusion_art_frost import shatter
from fusion_art_edges import fbm, glint, render
from fusion_art_wonder import twinkle
from fusion_art_visions import Prism, faces

TAU = math.tau
NONE = (0, 0, 0, 0)
WHITE = (255, 255, 255, 255)
FLAT = .72           # the ground is seen from above at an angle: this much as high as wide
# From the line around it to the light.
SILVER = ramp("14121e 2c2a40 4c4c68 7c80a0 b4bcd4 f0f4fc")
GLASS = ramp("1c0838 44148c 7c28c0 c048d8 f088e0 ffd0f4")
WATER = ramp("08061c 100e30 181848 242868 3a44a0")
ICE = ramp("16306c 2c64b0 58a4e0 98d4f4 d0f2fc ffffff")
FVIO = ramp("30186c 5c38a8 8c68d8 bca4f0")
SKY = ramp("0a0828 141248 241e6c 40309c 6c48c4")
NEB = ramp("7c2ca8 c44cc8 f088dc ffd0f0")
OCHRE = ramp("2a2018 5a4028 866436 b08e54 d4b878 f4e6b4")
GREY = ramp("242228 46444c 6a6870 908e92 b8b6b2 e2e0d6")
PALE = ((255, 240, 252, 255), (240, 200, 240, 255), (208, 150, 224, 255))


def ease(v): v = clamp(v); return v * v * (3 - 2 * v)


def lit_edges(im, top, low, line):
    """A luminous edge inside the outline: bright where the sky is above it."""
    w, h = im.size; a = im.load(); out = im.copy(); b = out.load()
    for y in range(h):
        for x in range(w):
            if a[x, y][3] != 255: continue
            if y == 0 or not a[x, y - 1][3]: b[x, y] = top
            elif y + 1 >= h or x == 0 or x + 1 >= w or not (a[x, y + 1][3] and a[x - 1, y][3] and a[x + 1, y][3]): b[x, y] = low
    return outlined(out, line)


# Soul mirror ----------------------------------------------------------------------------------------------------------------------
CRACKS = (-2.7, -1.9, -.9, -.1, .8, 1.7, 2.6)


def mirror_tone(frame, face, run, cracked):
    """A standing mirror: its glass, the frame with a crest, two bowed legs."""
    glare = 46 + frame * 9 % 54
    def tone(x, y):
        dx = x - 54; ax = abs(dx); gg = (ax / 22) ** 2.6 + (abs(y - 60) / 40) ** 2.6
        if gg < 1:          # the glass
            v = (y - 20) / 80 + dx / 130 + (fbm(x / 13, y / 17 + frame * .35, 4) - .5) * .55; i = 3 if v < .3 else 2 if v < .62 else 1
            if gg > .8: i -= 1
            band = x + y * .55 - glare
            if face:
                fx, fy = face; u, v2 = x - fx, y - fy; rx = 13.5 * (1 - .4 * clamp(v2 / 30) ** 1.4); e = (u / rx) ** 2 + (v2 / (15 if v2 < 0 else 30)) ** 2
                if e < 1 and v2 < 11 + 19 * soft(x / 3.1, frame * .5, 9):
                    if (abs(u) - 5.2) ** 2 / 8 + (v2 + 1 - abs(u) * .32) ** 2 / 2.6 < 1 or u * u / 3 + (v2 - 8) ** 2 / 2 < 1: return GLASS[1]          # hollow eyes and a mouth
                    if e > .8 and (int(x) + int(y)) % 2: return GLASS[max(0, i)]
                    return PALE[0] if e < .36 and v2 < 4 else PALE[1] if e < .7 and v2 < 13 else PALE[2] if (int(x) + int(y)) % 2 or v2 < 15 else GLASS[max(0, i)]
            if cracked:
                r = math.hypot(x - 49, y - 52)
                for k, ca in enumerate(CRACKS):
                    a = math.atan2(y - 52, x - 49) - ca - .16 * math.sin(r / 5 + k * 2)
                    if math.cos(a) > 0 and abs(math.sin(a)) * r < .75 + r * .006: return WHITE
                if r < 4: return WHITE
                i = min(4, i + 1)
            if abs(band) < 2.6 or abs(band - 9) < 1: return GLASS[min(5, i + 2)]
            return GLASS[max(0, i)]
        gf = (ax / 27.5) ** 2.6 + (abs(y - 60) / 45.5) ** 2.6
        if gf < 1:          # the frame
            if gg < 1.1: return SILVER[1]
            a = math.atan2(y - 60, dx); lit = -dx / 28 - (y - 60) / 45; i = clamp(round(3 + lit * 1.3), 1, 5)
            if run is not None and math.cos(a - run) > .82: return GLASS[5] if gf < .9 else GLASS[4]
            if frac(a * 26 / TAU) < .34 and gf < .92: i = min(5, i + 1)          # beads
            elif gf > .93: i = max(1, i - 1)
            return SILVER[i]
        if abs(dx) + abs(y - 8.5) * .8 < 4.4: s = dx + y - 8.5; return WHITE if s < -2.2 else GLASS[4] if s < .8 else GLASS[2]          # the gem in its crest
        if abs(dx) + abs(y - 8.5) * .8 < 6.3: return SILVER[4 if dx < 0 else 2]
        if 12.5 <= y < 17 and ax < 3.4: return SILVER[3]
        for sx, sy, r0, r1 in ((10.5, 12.2, 2.3, 4.5), (19.5, 18.2, 1.5, 3.5)):          # scrolls
            rr = math.hypot(ax - sx, y - sy)
            if r0 < rr < r1 and not (ax - sx > .8 and y - sy > .6): return SILVER[5 if y < sy - 1.5 else 4 if (dx < 0) == (ax > sx) else 2]
        if 14.6 < y < 17.2 and 3 < ax < 9: return SILVER[3]
        rr = math.hypot(ax - 30.2, y - 60)
        if rr < 3.3: return GLASS[4] if rr < 1.3 else SILVER[4 if dx < 0 else 2]
        if 104 <= y < 111 and ax < 3.6 - (y - 104) * .5: return SILVER[4 if dx < 0 else 3]
        if 102 <= y <= 131:          # the legs
            t = (y - 102) / 29; lx = 8.5 + 18 * t ** 1.7; off = ax - lx
            if abs(off) < 2.5 - .8 * t: return SILVER[4 if (off < 0) == (dx > 0) else 2]
            if math.hypot(ax - 27.4, y - 128.6) < 3: return SILVER[5 if y < 128 else 3]
            if ax < lx and abs(y - (120.5 - 4.5 * math.cos(ax / 15 * 1.5708))) < 1.25: return SILVER[3 if y > 117 else 4]
            if math.hypot(dx, y - 115.5) < 2.6: return GLASS[4] if math.hypot(dx, y - 115.5) < 1.2 else SILVER[4]
        return None
    return tone


def soul_mirror(frame, k=1.0):
    """0-3 it rises out of the ground, 4-9 a face moves behind the glass, 10-11 the glass cracks and it fades."""
    rise = (.24, .52, .8, 1)[frame] if frame < 4 else 1; lift = round(126 * (1 - rise)); turn = TAU * (frame - 4) / 6
    face = (54 + 6.5 * math.sin(turn), 55 + 3 * math.sin(2 * turn + .6)) if 4 <= frame < 10 else (54, 58) if frame == 3 else None
    tone = mirror_tone(frame, face if k == 1 else None, turn - 1.57 if 4 <= frame < 10 else None, frame >= 10)
    im = render(108, 132, lambda x, y: tone(x, y - lift), k, SILVER[0])
    if k != 1: return im
    if frame == 11:
        im = shatter(render(108, 132, tone), 52, 62, 1.5, 5, 8, 4.5, 2.4, .38); p = im.load()
        for y in range(132):
            for x in range(108):
                if p[x, y][3] and noise(x // 3, y // 3, 7) < .45: p[x, y] = veil(p[x, y], 170)
        im = tidy(im, 3)
    p = im.load(); size = im.size
    for y in range(132):          # light that climbs around the frame, mist at its foot
        for x in range(108):
            if p[x, y][3]: continue
            dx = x - 54; ym = y - lift; gf = (abs(dx) / 27.5) ** 2.6 + (abs(ym - 60) / 45.5) ** 2.6
            if frame >= 3 and 1.05 < gf < 2.3 and ym < 104:
                n = soft(x / 4.5, y / 8 + frame * .8, 3) - (gf - 1) * .2 - (.1 if frame >= 10 else 0)
                if n > .66: p[x, y] = veil(GLASS[4], 170) if n > .74 else veil(GLASS[3], 110)
            if y > 118 and abs(dx) < 40 - (131 - y) * 1.5:
                n = soft(x / 6 + frame * .45, y / 2.6, 5) - abs(dx) / 150
                if n > (.5 if frame < 4 else .58): p[x, y] = veil(GLASS[4], 170) if n > .72 else veil(GLASS[2], 150)
    if frame < 4:          # earth of light where it breaks through
        for i in range(7): glint(p, size, 54 + (i - 3) * 9 + 4 * noise(i, frame), 127 - 9 * noise(i, frame, 2) - frame * 2, i % 3 == 0, (WHITE, GLASS[4]))
    elif frame < 10:
        for i in range(5):
            if (i + frame) % 3 == 0: glint(p, size, 54 + (-36, 35, -31, 33, 0)[i], (40, 30, 84, 70, 1)[i] + 2, i % 2 == 0, (WHITE, GLASS[4]))
    else:
        for i in range(9): a = TAU * noise(i, 3) + i; far = (16, 30)[frame - 10] * (.5 + noise(i, 4)); glint(p, size, 52 + math.cos(a) * far, 60 + math.sin(a) * far * 1.3, i % 2 == 0, (WHITE, GLASS[5]))
    return im


def mirror_soul(frame):
    """A small pale spirit that drifts to the right: a low brow, two calm eyes, a wide veil that flares out behind it and is slit by the wind."""
    turn = TAU * frame / 6
    def tone(x, y):
        u = 35.5 - x
        if u < 0: return None
        v = y - 20 - 2.4 * math.sin(u * .25 - turn) * (u / 30); hh = 8.4 * (1 - (1 - min(1, u / 8.5)) ** 2) ** .5 + 7.2 * ease((u - 5) / 19)
        if abs(v) > hh: return None
        back = 26 + 4.5 * math.sin(v * .7 + turn) + 3 * noise(int((v + 20) / 3), 3)
        if u > back: return None
        fold = abs(math.sin(v * .6 + .8 + .5 * math.sin(turn + u * .12)))
        if u > 11 and fold < .26 * (u - 11) / 14: return None          # slits
        if u > 15 and soft(u / 3.2 - frame * .5, v / 2.6, 6) > .8: return None
        if (u - 5) ** 2 / 3.4 + (v + .4) ** 2 / 9 < 1 or (u - 11) ** 2 / 3.4 + (v + .4) ** 2 / 9 < 1: return GLASS[0] if v > -2 else GLASS[1]
        if u > back - 3 or (u > 19 and abs(v) > hh - 3): return veil(GLASS[4], 170)
        if u > 11: return PALE[2] if fold < .26 * (u - 11) / 14 + .22 or u > 21 else PALE[1]
        return PALE[0] if abs(v + 1) < hh - 2.5 and u > 1.2 else PALE[1]
    im = render(40, 40, tone, 1, GLASS[1]); p = im.load()
    for i in range(2):
        if (i + frame) % 2 == 0: glint(p, im.size, 4 + 3 * noise(i, frame), 8 + i * 24 + 2 * noise(i, frame, 2), False, (WHITE, GLASS[4]))
    return im


def shard(im, x, y, angle, long, wide, tones, line):
    """A slim splinter: light on one side of its ridge."""
    c, s = math.cos(angle), math.sin(angle); p = im.load(); w, h = im.size; r = int(long) + 2; made = []
    for py in range(max(0, int(y) - r), min(h, int(y) + r + 1)):
        for px in range(max(0, int(x) - r), min(w, int(x) + r + 1)):
            dx, dy = px + .5 - x, py + .5 - y; u, v = dx * c + dy * s, -dx * s + dy * c
            if abs(u) / long + abs(v) / wide < 1: p[px, py] = tones[0] if v < -.1 else tones[1]; made.append((px, py))
    for px, py in made:
        for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            if 0 <= px + i < w and 0 <= py + j < h and not p[px + i, py + j][3]: p[px + i, py + j] = line


def mirror_snap(frame, size=(48, 48)):
    """Slim splinters of a mirror that fly apart, and the light they throw."""
    im, p = blank(*size); out = (4, 9, 14, 17.5, 20, 21.5)[frame]; big = (1, 1, 1, .85, .62, .4)[frame]
    for i in range(7):
        a = TAU * (i + .2 + .6 * noise(i, 11)) / 7 + .4; far = out * (.6 + .5 * noise(i, 12)); long = (5 + 4.5 * noise(i, 13)) * big
        if frame >= 4 and i % 3 == 0 or long < 2.2: continue
        shard(im, 24 + math.cos(a) * far, 24 + math.sin(a) * far, a + (noise(i, 14) - .5) * 1.6 + frame * .35 * (1 if i % 2 else -1), long, max(1.3, 2.1 * big), (WHITE, (SILVER[4], GLASS[5], SILVER[5])[i % 3]), GLASS[2] if i % 2 else SILVER[2])
    if frame < 3:
        r = (7, 10, 5)[frame]
        for j in range(1, r):
            for dx, dy in ((j, 0), (-j, 0), (0, j), (0, -j)): put(p, size, 24 + dx, 24 + dy, WHITE if j < r * .55 else GLASS[5] if j < r - 1 else GLASS[3], True)
        put(p, size, 24, 24, WHITE, True)
        for dx, dy in ((1, 1), (-1, 1), (1, -1), (-1, -1)): put(p, size, 24 + dx, 24 + dy, GLASS[5] if frame < 2 else GLASS[3], True)
    for i in range((0, 3, 5, 5, 4, 3)[frame]): a = TAU * noise(i, 15) + i * 2.4; far = out * (.45 + .7 * noise(i, 16)); glint(p, size, 24 + math.cos(a) * far, 24 + math.sin(a) * far, False, (WHITE, GLASS[4]))
    return im


@functools.lru_cache(None)
def pool_parts(size, seed):
    """Where the dark water lies: how far out, where it is torn, how deep it looks."""
    w, h = size; out = []
    for y in range(h):
        for x in range(w):
            dx, dy = x + .5 - w / 2, (y + .5 - h / 2) / FLAT; r = math.hypot(dx, dy) / (w / 2 - 2)
            out.append((r * (.92 + .3 * math.sin(math.atan2(dy, dx) * 3 + 1.2)) + (fbm(x / 24, y / 17, seed) - .5) * .6 + max(0, r - .76) * 2.5 if r < .98 else 9, fbm(x / 8 + 5, y / 5, seed + 1), fbm(x / 46, y / 7, seed + 2)))
    return out


@functools.lru_cache(None)
def pool_things(size, seed):
    rng = random.Random(seed); w, h = size
    lights = [(w / 2 + (i - 3.5) * 21 + rng.uniform(-7, 7), h / 2 + rng.uniform(-34, 4), rng.uniform(22, 40), rng.uniform(1.6, 3.2), i) for i in range(8)]
    stars = [(rng.uniform(16, w - 16), rng.uniform(12, h - 12)) for _ in range(46)]
    bits = [(w / 2 + rng.uniform(-70, 70), h / 2 + rng.uniform(-40, 40), rng.uniform(-.5, .5), rng.uniform(4, 7.5)) for _ in range(9)]
    return lights, stars, bits


def mirror_web(frame, size=(200, 144), seed=23):
    """A floor of still dark water: lights stand in it as broken columns, stars, ripples in pieces, splinters that float."""
    w, h = size; grown, beat, fade = stage(frame, 4, 4); lim = .8 * (.3, .55, .8, 1, 1, 1, 1, 1, .8, .55)[frame]; parts = pool_parts(size, seed); im, p = blank(w, h); b = beat or 0
    for y in range(h):
        for x in range(w):
            e, torn, deep = parts[y * w + x]
            if e > lim: continue
            if e > lim * .55 and torn > .7 - (e / lim - .55) * .3: continue          # holes towards the shore
            rim = lim - e
            if rim < .035: c = WATER[0] if rim < .018 else FVIO[1]
            else:
                c = WATER[1 if deep < .5 else 2 if deep < .64 else 3]; yy = y + 2.2 * math.sin(x / 13 + deep * 7); row = int(yy) // 6
                if int(yy) % 6 == 0:          # pieces of ripples
                    n = soft(x / 9 + b * .9 + row * 3.7, row, 4)
                    if n > .56: c = FVIO[2] if n > .66 else WATER[4]
            if fade: c = veil(c, 170 if fade == 1 else 110)
            elif rim >= .035 and e > lim * .8 and (x + y) % 2: c = veil(c, 170)
            p[x, y] = c
    lights, stars, bits = pool_things(size, seed)
    for x0, y0, long, wide, i in lights:          # lights that stand in the water
        for y in range(int(y0), int(y0 + long)):
            t = (y - y0) / long
            if (y + i) % 3 == 2 or (t > .55 and (y + i) % 3 == 0): continue
            half = wide * (1.15 - .75 * t) * (1.25 if beat is not None and (i + b) % 4 == 0 else 1); xc = x0 + round(1.2 * math.sin(y * 2.4 + i + b * 1.6) * (.3 + t)); tones = ((WHITE, GLASS[5], GLASS[4], GLASS[2]), (WHITE, (200, 248, 255, 255), (96, 232, 252, 255), (44, 120, 204, 255)), (FVIO[3], FVIO[3], FVIO[2], FVIO[1]))[i % 3]
            for x in range(int(xc - half - 1), int(xc + half + 2)):
                if not (0 <= x < w and 0 <= y < h) or p[x, y][3] != 255 or p[x, y] in (WATER[0], FVIO[1]): continue
                d = abs(x + .5 - xc)
                if d < half + 1: p[x, y] = tones[0 if t < .3 else 1] if d < half * .4 else tones[2] if d < half else tones[3]
    for i, (x, y) in enumerate(stars):
        x, y = int(x), int(y)
        if p[x, y][3] != 255 or p[x, y][:3] not in (WATER[1][:3], WATER[2][:3], WATER[3][:3]): continue
        if (i + b) % 4 == 0 and beat is not None: twinkle(p, size, x, y, i % 3 == 0, FVIO[3])
        elif i % 2: p[x, y] = FVIO[3]; put(p, size, x + 1, y, FVIO[2], True)
    for i, (x, y, a, long) in enumerate(bits):          # splinters that float
        y += (i + b) % 4 < 2
        if not (0 <= int(x) < w and 0 <= int(y) < h) or p[int(x), int(y)][3] != 255 or fade == 2: continue
        shard(im, x, y, a, long, 1.7, (WHITE, SILVER[4]), SILVER[0])
        for q in range(-2, 3): put(p, size, int(x) + q, int(y) + 3, GLASS[3] if q % 2 == 0 else GLASS[2], True)
    return tidy(im)


# Mask of frost --------------------------------------------------------------------------------------------------------------------
@functools.lru_cache(None)
def crown():
    out = []
    for i in range(-3, 4):
        n = abs(i); long = (38, 27, 31, 17)[n]; a = math.radians(i * 9.5); bx, by = 46 + i * 5.6, 46 + n * n * .5
        out.append(Prism(bx, by, bx + math.sin(a) * long, by - math.cos(a) * long, (3.9, 3.2, 3.5, 2.8)[n], .45, .6, .15))
    return out


SPIKE = (FVIO[1], ICE[1], ICE[2], ICE[3], ICE[4], WHITE, WHITE)


def face_half(y):
    t = (y - 38) / 64
    if t < 0 or t > 1: return 0
    if t < .42: return (22 - 6.5 * ((.42 - t) / .42) ** 2) * min(1, (t / .05 + .25)) ** .5
    return 22 * (1 - ((t - .42) / .58) ** 2.15) ** .62


def mask_tone(flare, shut=False):
    """A calm face of clear ice under a crown of icicles. flare: how bright its eyes glow, 0 to 3."""
    spikes = crown()
    def tone(x, y):
        dx = x - 46; ax = abs(dx); hw = face_half(y)
        if ax < hw:
            nx = dx / hw; ex = ax - 10.6; ey = y - 64 + ex * .13; lens = abs(ex) / 7.4 + (ey / 3.7) ** 2
            if lens < 1 and ey > -2.5:          # the eyes
                if shut: return ICE[1] if lens < .6 else ICE[0]
                if lens < .22 + flare * .08: return WHITE
                return (255, 150, 244, 255) if lens < .55 + flare * .05 else (96, 232, 252, 255) if lens < .86 else ICE[1]
            if lens < 1.38: return ICE[0] if ey < 0 or lens < 1.2 else ICE[2]
            if flare and lens < 1.42 + flare * .2 and ax > 2.6 and (flare > 1 or (int(x) + int(y)) % 2): return (224, 190, 255, 255) if lens < 1.4 + flare * .1 else FVIO[3]
            band = y - 43.5 - ax * ax * .012
            if 0 < band < 5.2:          # the band of its crown
                if abs(dx) + abs(band - 2.6) * 1.3 < 3.3: return WHITE if dx + band < 1.6 else (255, 150, 244, 255)
                return ICE[0] if band < .9 or band > 4.3 else FVIO[3] if frac(ax / 5.5) < .3 else FVIO[2] if band < 2.6 else FVIO[1]
            if 2.5 < ax < 20.5:          # the brows
                yb = 56.3 - 2.6 * math.cos((ax - 11) / 9.5 * 1.35)
                if abs(y - yb) < .8: return WHITE
                if 0 < y - yb < 2: return ICE[2]
            if 59 < y < 81:          # the nose
                if -1.3 < dx < .5: return WHITE if y > 62 else ICE[4]
                if .5 <= dx < 2.4 + (y - 60) * .09: return ICE[1] if y > 76 else ICE[2]
            if 80.5 < y < 82.6 and ax < 4.6 and ax > 1.2: return ICE[1]
            if abs(y - 89 - .1 * ax) < .75 and ax < 7: return ICE[0]          # the lips
            if 86.2 < y < 89 and ax < 5.6 - (89 - y) * 1.5 and ax > (87.4 - y) * 1.2: return FVIO[2]
            if 89.5 < y < 92.6 and ax < 5.2 - (y - 89.5) * 1.3: return WHITE if dx < -1 and y < 91 else ICE[4]
            if 92.6 <= y < 94 and ax < 3: return ICE[2]
            if (dx + 1) ** 2 / 10 + (y - 97.5) ** 2 / 2.6 < 1: return ICE[4]
            if nx < -.84: return WHITE
            if nx > .86: return FVIO[1]
            if nx > .52 + .1 * math.sin(y / 5): return veil(ICE[1], 170) if int(x + y) % 2 and 68 < y < 92 else FVIO[2] if nx > .7 else ICE[2]
            cut = frac((x * .55 + y) / 19); cut2 = frac((x - y * .45) / 23)
            if cut < .055 or cut2 < .045: return ICE[5]          # where its faces meet
            if (dx + 11.5) ** 2 / 26 + (y - 75.5) ** 2 / 15 < 1 or (y < 55 and -.62 < nx < .12 and y > 41): return ICE[4]
            if 68 < y < 90 and nx > .1 and noise(math.floor((x * .55 + y) / 19), math.floor((x - y * .45) / 23), 5) < .5: return veil(ICE[2], 170)
            return ICE[3]
        for s in spikes:
            hit = s.at(x, y)
            if hit: return faces(hit, SPIKE)
        return None
    return tone


def cut_apart(im, cx, cy, step, lose, seed):
    """Breaks a picture along slanted cuts, the pieces slide apart and fall."""
    w, h = im.size; src = im.load(); made, p = blank(w, h)
    for y in range(h):
        for x in range(w):
            c = src[x, y]
            if not c[3]: continue
            a = math.floor((x * .9 + y * .45) / 19); b = math.floor((-x * .42 + y * .9) / 23)
            if noise(a, b, seed) < lose: continue
            u, v = (a + .5) * 19, (b + .5) * 23; px, py = u * .9 - v * .45, .42 * u + .9 * v; ang = math.atan2(py - cy, px - cx); far = step * (1.6 + 3 * noise(a, b, seed + 1))
            nx, ny = x + round(math.cos(ang) * far), y + round(math.sin(ang) * far * .6 + step * step * (.5 + 1.6 * noise(a, b, seed + 2)))
            if 0 <= nx < w and 0 <= ny < h: p[nx, ny] = c if step < 2 or noise(a, b, seed + 3) < .6 else veil(c, 170)
    return made


def frost_mask(frame, k=1.0):
    """0-3 it freezes together out of needles of ice, 4-7 its eyes flare, 8-9 it shatters along slanted cuts."""
    flare = (0, 0, 0, 0, 1, 2, 3, 2, 0, 0)[frame]; tone = mask_tone(flare, frame >= 8)
    if k != 1: return render(92, 112, tone, k, ICE[0])
    if frame < 3:
        part = (.4, .52, .66)[frame]; full = tone
        def tone(x, y):
            if soft((x * .5 + y * .87) / 1.5, (x * .87 - y * .5) / 13, 7) * .7 + .3 * soft(x / 9, y / 9, 8) + math.hypot(x - 46, y - 62) / 400 > part: return None
            c = full(x, y); return c and (WHITE if frame == 0 and c[3] == 255 and c != ICE[0] and noise(x, y, 2) < .5 else c)
    im = render(92, 112, tone, 1, None, 3)
    if frame >= 8: im = tidy(cut_apart(im, 46, 66, frame - 7, (0, .3)[frame - 8], 5), 3)
    im = outlined(im, ICE[0]); p = im.load(); size = im.size
    if frame < 3:          # needles that fly together
        for i in range((30, 22, 12)[frame]):
            a = TAU * noise(i, 21); far = (30 + 22 * noise(i, 22)) * (1, .8, .62)[frame]; x, y = 46 + math.cos(a) * far, 60 + math.sin(a) * far * 1.15; tilt = 1.05 if i % 2 else 2.1; n = 3 + int(4 * noise(i, 23))
            for j in range(n): put(p, size, int(x + math.cos(tilt) * j), int(y + math.sin(tilt) * j), WHITE if j < n - 2 else ICE[3], True)
            put(p, size, int(x + math.cos(tilt) * n), int(y + math.sin(tilt) * n), FVIO[2])
    if flare:          # light that breaks out of the eyes
        for side in (-1, 1):
            reach = 6 + flare * 5
            for j in range(-reach, reach + 1):
                x, y = int(46 + side * 10.6 + j), 64
                if j * side > 7 and (p[x, y] if 0 <= x < 92 else NONE)[3] in (0, 255): put(p, size, x, y, WHITE if abs(j) < reach - 3 else (255, 150, 244, 255) if abs(j) < reach - 1 else FVIO[2], True)
            if flare == 3:
                for j in (4, 5, 6): put(p, size, int(46 + side * 10.6), 64 - j, (224, 190, 255, 255), True); put(p, size, int(46 + side * 10.6), 64 + j - 1, (224, 190, 255, 255), True)
    for i in range(6 if 3 <= frame < 8 else 9 if frame >= 8 else 0):
        if frame >= 8: a = TAU * noise(i, 31) + i; far = (22, 38)[frame - 8] * (.5 + .6 * noise(i, 32)); glint(p, size, 46 + math.cos(a) * far, 62 + math.sin(a) * far * 1.2, i % 2 == 0, (WHITE, ICE[3]))
        elif (i + frame) % 3 == 0: glint(p, size, (10, 82, 22, 71, 46, 60)[i], (60, 52, 22, 20, 2, 100)[i], i % 2 == 0, (WHITE, ICE[3]))
    return im


BARBS = (((6.0, 3.7), (12.5, 2.3), (1.5, 1.4)), ((0.5, 2.5), (8.0, 3.9), (13.0, 1.6)))          # crystals on each side: where in its 16 pixels, how high
GAPS = (((2.6, 4.6), (9.4, 10.6)), ((4.2, 5.6), (10.6, 12.6)))          # where the violet edge is torn open


def frost_ray(direction, turns=32):
    """One piece of the ray, 16 pixels of it. The next piece joins at each end. Its edge is torn, small crystals stand on it."""
    a = TAU * direction / turns; c, s = math.cos(a), math.sin(a); im, p = blank(24, 24)
    for y in range(24):
        for x in range(24):
            dx, dy = x + .5 - 12, y + .5 - 12; u, v = dx * c + dy * s, -dx * s + dy * c
            if abs(u) > 8.8: continue
            side = v > 0; off = abs(v); um = u % 16; wide = 2.9 + .45 * math.cos(TAU * u / 16 + side * 2) + .4 * math.sin(TAU * u / 8 + side * 4 + 1) + .25 * math.sin(TAU * u * 3 / 16 + side); out = off - wide
            barb = max(high - 1.45 * abs((um - at + 8) % 16 - 8 + out * .7) for at, high in BARBS[side]); torn = any(lo < um < hi for lo, hi in GAPS[side])
            if off < wide: p[x, y] = WHITE if off < 1.15 else ICE[4] if off < 1.9 else (96, 232, 252, 255)
            elif out < barb: p[x, y] = WHITE if out < barb - 1.5 else ICE[3] if out < barb - .7 else FVIO[1]
            elif out < .9 and not torn: p[x, y] = FVIO[2]
            elif out < 1.8 and not torn and .5 + .5 * math.sin(TAU * u * 5 / 16 + side * 2) > .35: p[x, y] = FVIO[0]
    return im


def frost_stare_hit(frame, size=(40, 40)):
    """Crystals of ice that shoot out of the place the ray hits. 0-2 flicker for as long as it lasts, then they fly apart."""
    im, p = blank(*size); live = frame < 3; out = 0 if live else (4, 8, 11)[frame - 3]; big = (.8, 1, .9, .8, .58, .36)[frame]

    def tone(x, y):
        for i in range(7):
            a = TAU * (i + .15 + .7 * noise(i, 41)) / 7 - .5; long = (6 + 10 * noise(i, 42 + (frame if live else 0)) ** .7) * big
            if not live and i % 3 == frame % 3: continue
            bx, by = 20 + math.cos(a) * out * (.7 + .5 * noise(i, 43)), 20 + math.sin(a) * out * (.7 + .5 * noise(i, 43))
            if long < 3: continue
            hit = Prism(bx - math.cos(a) * (1.5 if live else long * .3), by - math.sin(a) * (1.5 if live else long * .3), bx + math.cos(a) * long, by + math.sin(a) * long, 2.3 * big + .4, .3, .45, .1).at(x, y)
            if hit: return faces(hit, SPIKE)
        return None
    im = render(40, 40, tone, 1, ICE[0] if frame < 5 else FVIO[1], 3); p = im.load()
    if frame < 4:
        r = (5, 7, 6, 3)[frame]
        for y in range(40):
            for x in range(40):
                d = abs(x - 19.5) + abs(y - 19.5)
                if d < r * .55: p[x, y] = WHITE
                elif d < r: p[x, y] = (255, 150, 244, 255) if frame % 2 else (96, 232, 252, 255)
                elif d < r + 1.2 and not p[x, y][3]: p[x, y] = FVIO[1]
    for i in range((3, 4, 4, 5, 5, 4)[frame]): a = TAU * noise(i, 44, frame % 3) + i; far = (8 + out) * (.6 + .6 * noise(i, 45)); glint(p, size, 20 + math.cos(a) * far, 20 + math.sin(a) * far, i == 0 and frame < 4, (WHITE, ICE[3]))
    return im


@functools.lru_cache(None)
def fern_parts(size, seed):
    """Feathers of frost: stems that curl, with barbs on both sides that get shorter towards the tip. For each pixel its tone and how far out."""
    rng = random.Random(seed); w, h = size; mx, my = w / 2, h / 2; cells = {}; reach = w / 2 - 5

    def dot(x, y, tone, far, j=0):
        if math.hypot(x, y) > reach: return False
        at = (int(mx + x), int(my + y * FLAT))
        if cells.get(at, (0,))[0] < tone: cells[at] = (tone, far, j)
        return True

    def frond(x, y, a, long, bend, deep, far0):
        for i in range(int(long)):
            u = i / long; a += bend / long * (1 + .7 * math.sin(u * 5 + deep)); x += math.cos(a); y += math.sin(a); far = far0 + i
            if not dot(x, y, 3, far): return
            if not deep: dot(x, y + 1.4, 3, far); dot(x + 1, y, 3, far)
            if i % 4 or i < 4: continue
            reach_ = long * (.36 if not deep else .3) * math.sin(math.pi * min(1, u * 1.1 + .08)) ** .7 * (1 - .45 * u)
            for side in (-1, 1):
                if not deep and i % 16 == 8 and reach_ > 13 and (i // 16 + (side > 0)) % 2: frond(x, y, a + side * 1.0, reach_ * 1.35, -side * .7, 1, far)
                else:
                    b = a + side * .95; bx, by = x, y
                    for j in range(int(reach_ * (.75 + .25 * rng.random()))):
                        b -= side * .022; bx += math.cos(b); by += math.sin(b)
                        if not dot(bx, by, 2 if j > reach_ * .55 else 1, far + j, j + 1): break
    for nx, ny, turn in ((-34, 12, 0.0), (30, -30, 2.2), (14, 46, 4.1)):
        for q in range(3): frond(nx, ny, turn + q * TAU / 3 + rng.uniform(-.4, .4), rng.uniform(52, 74), rng.choice((-1, 1)) * rng.uniform(.7, 1.5), 0, math.hypot(nx, ny) * .6)
    return cells, max(v[1] for v in cells.values())


@functools.lru_cache(None)
def rime_parts(size, seed):
    w, h = size; out = []
    for y in range(h):
        for x in range(w):
            dx, dy = x + .5 - w / 2, (y + .5 - h / 2) / FLAT; r = math.hypot(dx, dy) / (w / 2 - 3)
            out.append((r * (.95 + .25 * math.sin(math.atan2(dy, dx) * 2 + 2.6)) + (fbm(x / 22, y / 16, seed) - .5) * .55 + max(0, r - .78) * 2.5 if r < .98 else 9, fbm(x / 7, y / 5, seed + 3)))
    return out


FROST = ((62, 56, 150, 255), ICE[3], ICE[4], WHITE)


def frost_stare_web(frame, size=(200, 144), seed=31):
    """The ground freezes over: a thin sheet of ice with a violet shore, large feathers of frost on it."""
    w, h = size; grown, beat, fade = stage(frame, 4, 4); im, p = blank(w, h); rime = rime_parts(size, seed); cells, far = fern_parts(size, seed)
    g = (.3, .55, .8, 1)[frame] if frame < 4 else 1; lim = .8 * g; front = far * g * 1.02 if frame < 4 else 1e9
    for y in range(h):
        for x in range(w):
            e, torn = rime[y * w + x]
            if e > lim or (e > lim * .5 and torn > .72 - (e / lim - .5) * .34): continue
            if fade and (torn > (.55, .4)[fade - 1]): continue
            rim = lim - e; c = FVIO[0] if rim < .02 else FVIO[2] if rim < .045 else veil((150, 180, 244, 255), 150) if torn < .3 else veil((92, 120, 216, 255), 150)
            p[x, y] = veil(c, 110) if fade == 2 else c
    wave = far * ((beat + .5) / 4) if beat is not None else None
    for (x, y), (tone, t, j) in cells.items():
        if t > front or not (0 <= x < w and 0 <= y < h): continue
        if fade and j > (5, 1)[fade - 1]: continue
        c = FROST[tone] if fade < 2 else ICE[3]
        if frame < 4 and t > front - 9: c = WHITE
        elif wave is not None and abs(t - wave) < far * .1: c = WHITE if tone > 1 else ICE[5]
        elif tone == 1 and (x + y) % 3 == 0: c = ICE[2]
        if y + 1 < h and (x, y + 1) not in cells: p[x, y + 1] = FROST[0] if not fade else FVIO[1]
        p[x, y] = c
    for i, ((x, y), (tone, t, j)) in enumerate(cells.items()):          # light on the tips
        if tone == 2 and i % 37 == 0 and t < front and not fade and (beat is None or (i // 37 + beat) % 3 == 0): glint(p, size, x, y, i % 74 == 0, (WHITE, ICE[4]))
    return tidy(im)


# Whale of stars -------------------------------------------------------------------------------------------------------------------
def blob(cells, x, y, r):
    for py in range(int(y - r), int(y + r) + 2):
        for px in range(int(x - r), int(x + r) + 2):
            if (px + .5 - x) ** 2 + (py + .5 - y) ** 2 <= r * r: cells.add((px, py))


def limb(cells, points, wide):
    line = smooth(points, 12); n = len(line) - 1
    for i, (x, y) in enumerate(line): t = i / n * (len(wide) - 1); k = min(int(t), len(wide) - 2); blob(cells, x, y, lerp(wide[k], wide[k + 1], t - k) / 2)


def whale_spine(s, turn): return 45 + 1.2 * math.sin(turn) + 10 * math.sin(turn - 1.9 * s) * max(0, (s - .42) / .58) ** 1.5


def star_whale(frame, k=1.0):
    """A great whale that swims through the air to the right. Its body is night sky: stars, a nebula in its belly, a luminous back."""
    turn = TAU * frame / 6; fins = set(); tail = whale_spine(1, turn); slope = (tail - whale_spine(.9, turn)) / 11; ta = math.atan(slope)
    def at(u, v): c, s = math.cos(ta), math.sin(ta); return (31 - u * c - v * s, tail - v * c + u * s)          # u backwards, v up from the root of the fluke
    limb(fins, [at(-3, 0), at(6, 2), at(13, 6), at(19, 9), at(23, 9.5)], (4, 6, 5.5, 3.5, 1))          # the fluke, seen from the side and above: the far blade
    limb(fins, [at(-3, 0), at(5, -4), at(10, -11), at(15, -17), at(18, -22)], (4.5, 7.5, 8, 5, 1.2))          # and the near one
    sway = 3 * math.sin(turn + 1); py = whale_spine(.36, turn)
    limb(fins, [(100, py + 10), (95, py + 19), (86, py + 27 + sway * .5), (74, py + 33 + sway), (62, py + 34 + sway * 1.5)], (10, 10.5, 8.5, 5.5, 1.4))          # the long fin
    def tone(x, y):
        s = (140 - x) / 109; fin = (int(x), int(y)) in fins
        if 0 <= s <= 1.02:
            mid = whale_spine(min(1, s), turn); dy = y - mid; head = min(1, s / .2) ** .62; top = 14.5 * min(1, s / .24) ** .85 * (1 - .85 * clamp((s - .2) / .8) ** 1.1); low = 20 * head * (1 - .88 * clamp((s - .16) / .84) ** 1.05)
            if .6 < s < .72: top += 4.5 * math.sin(math.pi * ((s - .6) / .12) ** 1.6)          # the fin on its back
            body = -top < dy < low
        else: body = False; dy = 0; low = 1
        if not body and not fin: return None
        if body and s < .52:
            mouth = 2.5 + 7.5 * math.sin(math.pi / 2 * min(1, s / .3)) + max(0, s - .3) * 12
            if .012 < s < .31:          # a long mouth and a kind eye
                if abs(dy - mouth) < .7: return SKY[0]
                if abs(dy - mouth + 1.3) < .55 and s > .04: return FVIO[2]
            ex = x - 110.5; r2 = ex * ex + (dy - 3.5) ** 2
            if r2 < 8.5: return WHITE if (ex - .8) ** 2 + (dy - 2.9) ** 2 < .8 else SKY[0] if r2 < 4.2 else (224, 204, 255, 255)
            if .03 < s < .43 and mouth + 2.2 < dy < low - 1.2: return (FVIO[3] if s < .38 else FVIO[2]) if int((low - dy) / 1.6) % 2 == 1 else SKY[2]          # grooves on its throat
        n = fbm((x + frame * 1.2) / 19, y / 10, 5) - .24 * clamp((.34 - s) / .34) + (.1 * clamp(dy / low) if body else 0) - (.06 if dy < 0 else 0)
        m = fbm(x / 15 + 9, y / 9, 8); v = (y - 22) / 56 + (soft(x / 23, y / 14, 2) - .5) * .5; c = SKY[1 if v < .3 else 2 if v < .68 else 3]
        if n > .64: c = NEB[3] if n > .82 else NEB[2] if n > .76 else NEB[1] if n > .7 else NEB[0]
        elif m > .66: c = (96, 232, 252, 255) if m > .76 else (44, 120, 204, 255)
        star = noise(int(x), int(y), 12)
        if star < .028: return WHITE if (int(star * 5000) + frame) % 3 else FVIO[3]
        return c
    im = lit_edges(render(148, 92, tone, k), (190, 250, 255, 255), SKY[4], (22, 14, 76, 255))
    if k != 1: return im
    p = im.load(); size = im.size
    for i in range(9):          # stars inside it and dust that it leaves behind
        if (i + frame) % 3 == 0:
            x, y = (124, 96, 76, 58, 90, 88, 66, 48, 100)[i], (40, 52, 40, 46, 58, 34, 50, 44, 40)[i] + round(1.2 * math.sin(turn))
            if p[x, y][3] == 255 and p[x, y] != (22, 14, 76, 255): twinkle(p, size, x, y, i % 2 == 0, (190, 250, 255, 255))
    for i in range(8):
        t = (i * .37 + frame / 6) % 1; x, y = 30 - t * 26 + 3 * noise(i, 3), tail + (noise(i, 4) - .5) * 30 * (.4 + t) - 2
        if 2 < x < 146 and 2 < y < 90 and not p[int(x), int(y)][3]: glint(p, size, x, y, t < .35, (WHITE, FVIO[2] if i % 2 else (96, 200, 240, 255)))
    return im


def whale_spark(frame, size=(48, 48)):
    """A splash of stardust: a few thin arcs of light that rise out of one place and fall, a star at the head of each."""
    im, p = blank(*size); t = (frame + 1) * 1.0; heads = []
    for i in range(7):
        a = math.radians(-158 + 136 * (i + .6 * noise(i, 51)) / 6.6); v = 4.6 + 2 * noise(i, 52); vx, vy = math.cos(a) * v * .95, math.sin(a) * v * 1.2
        q0 = max(0, t - (3, 3, 3, 2.6, 2, 1.4)[frame]); n = int((t - q0) / .05)
        for j in range(n + 1):
            q = q0 + (t - q0) * j / n; u = j / n; x, y = int(24 + vx * q), int(33 + vy * q + .5 * q * q)
            c = FVIO[1] if u < .3 else NEB[1] if u < .55 else NEB[2] if u < .8 else WHITE
            put(p, size, x, y, c, True)
            put(p, size, x, y + 1, SKY[4])
            if u > .7 and frame < 4: put(p, size, x + (1 if vx < 0 else -1), y, NEB[3], True)
        heads.append((x, y, i))
    if frame < 2:
        for x in range(-6, 7):
            y = 35 - round((36 - x * x) ** .5 * (.5, .7)[frame])
            for j in range(2): put(p, size, 24 + x, y + j, WHITE if j == 0 else (190, 250, 255, 255), True)
    for x, y, i in heads:
        if 3 <= x < 45 and 3 <= y < 45 and (frame < 5 or i % 2): twinkle(p, size, x, y, frame < 4, (190, 250, 255, 255) if i % 3 else NEB[3])
    return im


@functools.lru_cache(None)
def astral_parts(size, seed):
    """A galaxy on the ground: how far out each pixel lies, how bright its arms are there."""
    w, h = size; out = []
    for y in range(h):
        for x in range(w):
            dx, dy = x + .5 - w / 2, (y + .5 - h / 2) / FLAT; r = math.hypot(dx, dy) / (w / 2 - 3); a = math.atan2(dy, dx)
            arm = .5 + .5 * math.sin(2 * a - 5.4 * math.log(r + .07) + 1.1); cloud = fbm(x / 11, y / 8, seed + 1)
            out.append((r - arm * .13 * min(1, r * 2) + (fbm(x / 23, y / 17, seed) - .5) * .5 + max(0, r - .78) * 2.5 if r < .99 else 9, arm * .62 + cloud * .62 - r * .2 + max(0, .16 - r) * 3, cloud, r))
    return out


def astral_web(frame, size=(208, 150), seed=17):
    """The ground turns into night sky: two arms of a nebula wind around a bright heart, stars twinkle, the edge is torn."""
    w, h = size; grown, beat, fade = stage(frame, 4, 4); lim = .8 * (.3, .55, .8, 1)[frame] if frame < 4 else .8; parts = astral_parts(size, seed); im, p = blank(w, h); b = beat or 0
    for y in range(h):
        for x in range(w):
            e, val, cloud, r = parts[y * w + x]
            if e > lim: continue
            rim = lim - e
            if rim < .09 and (cloud > .52 + rim * 3 or (rim < .03 and (x + y) % 2)): continue          # torn
            if beat is not None: val += .07 * math.sin(TAU * b / 4 - r * 7)
            if frame < 4 and rim < .12: val += .25
            c = NEB[3] if val > 1.02 else NEB[2] if val > .93 else NEB[1] if val > .84 else NEB[0] if val > .76 else SKY[4] if val > .68 else SKY[3] if val > .6 else SKY[2] if cloud > .5 else SKY[1]
            if .62 < val < .68 and cloud > .62: c = (44, 120, 204, 255)
            if fade:
                if val < (.6, .78)[fade - 1] and (fade == 2 or cloud > .5): continue
                c = veil(c, 110 if val < .6 or fade == 2 and val < .86 else 170)
            elif rim < .05: c = veil(SKY[3], 170) if val < .76 else c
            p[x, y] = c
    rng = random.Random(seed)
    for i in range(110):          # stars
        x, y = rng.randrange(8, w - 8), rng.randrange(8, h - 8); kind = rng.random()
        if p[x, y][3] != 255 or fade == 2 or p[x, y][:3] in (NEB[2][:3], NEB[3][:3]): continue
        if kind < .3 and (i + b) % 4 == 0: twinkle(p, size, x, y, kind < .12, (190, 250, 255, 255) if i % 2 else NEB[3])
        elif kind < .3 or (i + b) % 4 < 3: p[x, y] = WHITE if kind < .6 else FVIO[3]
    return tidy(im)


# Sea of rocks ---------------------------------------------------------------------------------------------------------------------
BLUE = ramp("1a1e30 343c5a 525e80")          # what lies below a slab


def plate(im, pts, seed, k=1.0, line=OCHRE[0]):
    """One angular slab: pale where an edge looks up, blue-grey below, layers of stone along its length."""
    w, h = im.size; n = len(pts); cx, cy = sum(x for x, _ in pts) / n, sum(y for _, y in pts) / n; edges = []; kk = max(k, .6)
    for i in range(n):
        (x0, y0), (x1, y1) = pts[i], pts[(i + 1) % n]; l = math.hypot(x1 - x0, y1 - y0) or 1; nx, ny = -(y1 - y0) / l, (x1 - x0) / l
        if (cx - x0) * nx + (cy - y0) * ny < 0: nx, ny = -nx, -ny
        edges.append((x0, y0, nx, ny))
    bx, by = (pts[0][0] + pts[1][0]) / 2, (pts[0][1] + pts[1][1]) / 2; al = math.hypot(cx - bx, cy - by) or 1; qx, qy = -(cy - by) / al, (cx - bx) / al
    ox, oy = int(min(x for x, _ in pts)) - 2, int(min(y for _, y in pts)) - 2; layer, p = blank(int(max(x for x, _ in pts)) + 3 - ox, int(max(y for _, y in pts)) + 3 - oy)
    for py in range(oy + 1, oy + layer.height - 1):
        for px in range(ox + 1, ox + layer.width - 1):
            best = 1e9; mine = None
            for e in edges:
                d = (px + .5 - e[0]) * e[2] + (py + .5 - e[1]) * e[3]
                if d < 0: mine = None; break
                if d < best: best = d; mine = e
            if not mine: continue
            if best < 1.8 * kk and mine[3] > .3: c = OCHRE[5] if best < 1.1 * kk or noise(px // 2, py // 2, seed) < .6 else OCHRE[4]
            elif best < 2.7 * kk and mine[3] < -.3: c = BLUE[1] if best < 1.6 * kk else BLUE[2]
            elif best < 1.3 * kk and mine[2] < -.3: c = OCHRE[1]
            else: band = math.floor(((px - cx) * qx + (py - cy) * qy) / (3.3 * kk) + seed * .37); c = (OCHRE[3], OCHRE[4], OCHRE[3], OCHRE[2], OCHRE[4], GREY[3])[(band + seed) % 6]
            p[px - ox, py - oy] = c
    layer = outlined(layer, line); box = (max(0, -ox), max(0, -oy), min(layer.width, w - ox), min(layer.height, h - oy))
    if box[2] > box[0] and box[3] > box[1]: im.alpha_composite(layer.crop(box), (max(0, ox), max(0, oy)))


RISE = ((.42, 0), (.64, 0), (.84, 0), (1, 0), (1, 2))
REACH = (60, 70, 81, 92, 94)
LEAN = (-.7, -.4, .05, .25, .25)          # how its front stands: a slope at first, then it hangs over          # how far its crest has come forward
BED = 15.0


def wave_top(X, frame):
    """The line of its back and crest: a steep back out of a long foot, a broad top, a brow that leans over."""
    return 79 - 60 * clamp(X / 54) ** .72 + (16, 16, 16, 16, 25)[min(frame, 4)] * max(0, (X - 72) / 20) ** 2


def wave_tone(frame, ids=None):
    """A massive breaker seen from the side that happens to be of stone: one wall of layered rock, its beds follow its back and are
    broken into a few large tilted slabs, each with a sunlit top, a brown face and a blue-grey shadow. Below the brow a small dark hollow."""
    high, shift = RISE[min(frame, 4)]; reach = REACH[min(frame, 4)]
    def tone(x, y):
        up = (80 - y) / high; X = x - shift + (1 - high) * .42 * up; Y = 80 - up
        if X < 0 or Y >= 80: return None
        hollow = ((X - 85) / 15) ** 2 + ((Y - 57) / 17) ** 2
        if hollow < 1: return None
        piece = int(X + 6) // 24; jag = (noise(piece, 5) - .5) * 5 * min(1, X / 20); top = wave_top(X, frame) - jag; deep = (Y - top) * .86 + X * .1
        if Y < top or X > reach - (max(0, Y - top - 9) if LEAN[min(frame, 4)] > 0 else Y - top) * LEAN[min(frame, 4)] + jag or X > 73 + max(0, Y - 60) * .55 and hollow > 1 and Y > 57: return None
        if y > 79 - 2.2 * soft(x / 2.3, 1.5, 3): return None
        bed = int(deep / BED); seg = int(X + bed * 13) // 27; lift = (noise(bed, seg, 7) - .5) * 7 if bed else 0; bed = int(max(0, deep + lift) / BED); far = max(0, deep + lift) - bed * BED
        if ids is not None: ids[(int(x), int(y))] = (bed, seg)
        if hollow < 1.55: return BLUE[0] if hollow < 1.25 else BLUE[1]          # the hollow lies in deep shade
        if (X + bed * 13) % 27 < 1.1 and far > 2.4: return OCHRE[1]          # where a slab ends
        if far < (2.6 if bed == 0 else 1.7): return OCHRE[5]
        if far < (4.2 if bed == 0 else 3): return OCHRE[4]
        if far > BED - 1.8: return BLUE[1]
        if far > BED - 3.4: return BLUE[2]
        return OCHRE[2] if 7 < far < 8.2 or far > BED - 5.2 else OCHRE[3]
    return tone


def rock_wave(frame, k=1.0):
    """0-3 the breaker rears up out of a long foot and rolls to the right, 4 its brow comes down, then it falls apart slab by slab."""
    if k != 1: return render(96, 80, wave_tone(frame), k, OCHRE[0])
    ids = {}; im = render(96, 80, wave_tone(frame, ids), 1, None, 1); high, shift = RISE[min(frame, 4)]
    if frame >= 5:
        src = im.load(); im, p = blank(96, 80); mids = {}
        for (x, y), cell in ids.items(): m = mids.setdefault(cell, [0, 0, 0]); m[0] += x; m[1] += y; m[2] += 1
        def begins(cell): return min(9, 5 + cell[0] + (cell[1] < 2))
        for (x, y), cell in sorted(ids.items(), key=lambda v: -begins(v[1])):
            sx, sy = mids[cell][0] / mids[cell][2], mids[cell][1] / mids[cell][2]; t = max(0, frame - begins(cell) + 1)
            if t > 5 or not src[x, y][3]: continue
            nx = x + round(2.2 * t * (1.3 if cell[0] == 0 else .6) + (sy - y) * .08 * t); ny = y + round(min(1.7 * t * t, max(0, 72 - sy)) + max(0, t - 1) * 3.2 + (x - sx) * .06 * t)
            if 0 <= nx < 96 and 0 <= ny < 80: p[nx, ny] = src[x, y]
    im = outlined(tidy(im, 3), OCHRE[0]); p = im.load(); reach = REACH[min(frame, 4)]
    def shown(X, Y): return X + shift - (1 - high) * .42 * (80 - Y), 80 - (80 - Y) * high
    for y in range(80):          # dust that the crest throws up and that lies at its foot, torn into streaks
        for x in range(96):
            if p[x, y][3]: continue
            X = x - shift + (1 - high) * .42 * (80 - y) / high; over = wave_top(clamp(X, 0, reach), frame) * high + 80 * (1 - high) - y
            near = abs(x - 58 - shift - (10 if frame >= 5 else 0)) / (34 + frame * 2)
            n = soft((x - frame * 5) / 8, y / 2.1, 13)
            if frame < 7 and 40 < X < reach + 6 and 0 < over < 9 + frame: n += .12 - over / 40 - (.1 if frame < 2 else 0)
            elif y >= 58 and near <= 1.3: n += -near * .12 - (79 - y) / (40 + frame * 6) - (.12 if frame < 2 else 0) + (.08 if 4 <= frame < 9 else -.04 if frame == 10 else 0)
            else: continue
            if n > .62: p[x, y] = veil(OCHRE[5], 170) if n > .7 else veil(OCHRE[2], 150)
    for i in range(9):          # rubble that rides on the crest and breaks loose
        X = reach - 34 + i * 4.2 + 2 * noise(i, 61); t = max(0, frame - 2.5 - (8 - i) * .25); x, y = shown(X, wave_top(X, frame) - 2.5 - 2 * noise(i, frame, 62))
        if frame < 1 or t > 3.6: continue
        x += t * (2.2 + 1.6 * noise(i, 63)); y += -2 * t + 1.5 * t * t; a = t * 1.4 + i; r = 2.3 + 1.8 * noise(i, 64)
        if 4 < x < 92 and 4 < y < 76: plate(im, [(x + math.cos(a + q) * r * (1, .7, 1.2)[j], y + math.sin(a + q) * r * (1, .7, 1.2)[j]) for j, q in enumerate((0, 2.2, 4.1))], i, 1)
    p = im.load()
    for i in range(9):          # gravel
        x = 6 + i * 10.5 + shift + 4 * noise(i, frame // 2, 8)
        if 2 < x < 93 and noise(i, 9) < .75 and not p[int(x), 78][3]: grit(p, im.size, int(x), 77, i)
    return tidy(im)


def grit(p, size, x, y, n):
    """A small stone: light above, dark below."""
    tones = GREY if n % 3 == 0 else OCHRE
    for i in range(2 + n % 2): put(p, size, x + i, y, tones[4 if i == 0 else 3], True); put(p, size, x + i, y + 1, tones[1 if n % 2 else 0], True)


# Crests on the ground: middle, half its length, how it slants, how far it swings, how thick, where it breaks.
CRESTS = ((-34, -45, 48, .09, 4, 4.5, .7), (40, -31, 54, -.11, 5, 5.5, .32), (-56, -9, 40, .06, 3, 4.5, 2), (10, 9, 84, .07, 6, 6, .58), (-26, 35, 66, -.09, 5, 5.5, .24), (54, 47, 40, .05, 3, 4.5, 2))


def stone_sea_web(frame, size=(208, 150), seed=41):
    """The ground heaves like a sea: ridges of tilted slabs of every length rise and sink by turns, gravel lies between them."""
    w, h = size; grown, beat, fade = stage(frame, 5, 3); im, p = blank(w, h); mx, my = w / 2, h / 2; g = (.3, .5, .68, .86, 1.1)[frame] if frame < 5 else 9; thin = (1, .62, .32)[fade]; rng = random.Random(seed); b = beat or 0
    def reached(x, y): return math.hypot(x, y / FLAT) / 100 < g
    stones = []
    for i, (cx, cy, half, slant, swing, thick, gap) in enumerate(CRESTS):
        for q in range(15):
            x = cx + rng.uniform(-half * 1.15, half * 1.15); y = cy + slant * (x - cx) + (rng.uniform(5, 15) if q % 4 else rng.uniform(-11, -5)); stones.append((x, y, rng.randrange(6)))
    for x, y, n in stones:
        if reached(x, y) and (not fade or n % (fade + 1) == 0): grit(p, size, int(mx + x), int(my + y), n)
    layer, lp = blank(w, h); plates = []
    for i, (cx, cy, half, slant, swing, thick, gap) in enumerate(CRESTS):
        turn = TAU * b / 3 + i * 2.1; bob = round(1.7 * math.sin(turn)) if beat is not None else 0; swell = (1 + .22 * math.sin(turn + 1.2) if beat is not None else 1) * thin
        def top_at(x):
            t = (x - cx + half) / (2 * half); yc = cy + slant * (x - cx) + swing * math.sin((x - cx) / half * 2.6 + i * 1.7) + bob
            th = thick * swell * math.sin(math.pi * clamp(t)) ** .5 * (.55 + .8 * noise(int(x + i * 3) // 7, i, seed)) * min(1, abs(t - gap) * 11)
            return yc - th * .6, th
        for x in range(int(cx - half), int(cx + half) + 1):
            top, th = top_at(x)
            if th < .9 or not reached(x, top): continue
            rows = max(2, round(th)); front = frame < 5 and not reached(x * 1.12, top * 1.12)
            for r in range(rows):
                c = (WHITE if front else OCHRE[5]) if r == 0 else OCHRE[0] if r == rows - 1 else (OCHRE[4], GREY[3], OCHRE[3], OCHRE[2], BLUE[2], BLUE[1])[min(5, int((r - 1) * 6 / max(1, rows - 2)))] if rows > 3 else OCHRE[3]
                put(lp, size, int(mx + x), int(my + top) + r, c, True)
        x = cx - half + 5 + i % 3 * 2; q = 0
        while x < cx + half - 5:          # slabs that stand tilted in it, one behind the other
            top, th = top_at(x); q += 1; step = 7 + 6 * noise(i, q, 74)
            if th >= 2.6 and fade < 2 and reached(x * 1.1, top * 1.1) and noise(i, q, 75) < .8:
                tall = (3 + 4.5 * noise(i, q, 71)) * (1 + .25 * math.sin(turn + q)) * (.6 if fade else 1); lean = 3 + 4 * noise(i, q, 72) + bob; wide = 3 + 2.5 * noise(i, q, 73); bx, by = mx + x, my + top + 2
                plates.append(([(bx - wide, by), (bx + wide, by + 1), (bx + wide + lean + 1, by - tall * .7), (bx + lean - 1, by - tall)], i * 3 + q))
            x += step
    im.alpha_composite(outlined(layer, OCHRE[0]))
    for pts, n in plates: plate(im, pts, n, .5)
    p = im.load()
    for y in range(h - 3, 0, -1):          # their shade
        for x in range(w):
            if p[x, y][3] == 255 and p[x, y] == OCHRE[0] and not p[x, y + 1][3] and not fade: p[x, y + 1] = veil((30, 22, 16, 255), 150); p[x, y + 2] = p[x, y + 2] if p[x, y + 2][3] else veil((30, 22, 16, 255), 110)
    return tidy(im)


def stone_chip(frame):
    """A chip of stone that turns."""
    turn = TAU * frame / 6; far = (6.2, 4.4, 6.6, 3.8, 5.6); squash = .62 + .38 * abs(math.cos(turn * .5 + .4))
    def tone(x, y):
        dx, dy = x - 8, y - 8; c, s = math.cos(-turn), math.sin(-turn); u, v = dx * c - dy * s, (dx * s + dy * c) / squash; a = (math.atan2(v, u) % TAU) / TAU * 5; i = int(a) % 5; t = a - int(a)
        a0, a1 = TAU * i / 5, TAU * (i + 1) / 5; x0, y0, x1, y1 = far[i] * math.cos(a0), far[i] * math.sin(a0), far[(i + 1) % 5] * math.cos(a1), far[(i + 1) % 5] * math.sin(a1)
        cross = (x1 - x0) * (v - y0) - (y1 - y0) * (u - x0)
        if cross < 0: return None
        return OCHRE[5] if dy < -1.5 and dx < 1 and cross > 6 else OCHRE[4] if u < .5 - v * .3 else OCHRE[2] if dy < 2 else OCHRE[1]
    return render(16, 16, tone, 1, OCHRE[0])


def pictures():
    """name: (cells, directions, pictures per second, loops, varied)"""
    return {
        "soul_mirror": ([soul_mirror(i) for i in range(12)], 1, 9, False, False), "mirror_soul": ([mirror_soul(i) for i in range(6)], 1, 11, True, False), "mirror_snap": ([mirror_snap(i) for i in range(6)], 1, 15, False, False), "mirror_web": ([mirror_web(i) for i in range(10)], 1, 9, False, False),
        "frost_mask": ([frost_mask(i) for i in range(10)], 1, 10, False, False), "frost_ray": ([frost_ray(i) for i in range(32)], 32, 1, False, False), "frost_stare_hit": ([frost_stare_hit(i) for i in range(6)], 1, 14, False, False), "frost_stare_web": ([frost_stare_web(i) for i in range(10)], 1, 10, False, False),
        "star_whale": ([star_whale(i) for i in range(6)], 1, 8, True, False), "whale_spark": ([whale_spark(i) for i in range(6)], 1, 14, False, False), "astral_web": ([astral_web(i) for i in range(10)], 1, 9, False, False),
        "rock_wave": ([rock_wave(i) for i in range(11)], 1, 12, False, False), "stone_sea_web": ([stone_sea_web(i) for i in range(10)], 1, 9, False, False), "stone_chip": ([stone_chip(i) for i in range(6)], 1, 11, True, False),
    }


def icons():
    """For cards and lists, at most 48 pixels wide and high."""
    return {"GHOST+PSYCHIC": soul_mirror(6, .36), "ICE+PSYCHIC": frost_mask(6, .42), "FLYING+PSYCHIC": star_whale(1, .32), "GROUND+ROCK": rock_wave(3, .5)}
