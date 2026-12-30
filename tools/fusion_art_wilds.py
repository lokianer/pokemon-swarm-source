"""More pictures of fused attacks for fusion_art.py: the mudslide, the mangrove, the toxic swamp and the cliffbreaker.

All of them are drawn by this file, nothing comes from the games. The front of mud and the wave are bodies below a line that rolls,
shaded by how deep a pixel lies below their skin. Roots, splashes and spray are strands that get thin towards their ends. The
grounds are pools with a lobed shore: light that wanders over the bottom, slime that is drawn along bent bands, surf that runs in
torn bands around rocks."""
import functools, math, pathlib, random, sys
from PIL import Image, ImageDraw

sys.dont_write_bytecode = True
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from fusion_art import lerp, noise, outlined, ramp, smooth
from fusion_art_tree import Field, put, tidy
from fusion_art_spirits import soft, stroke, veil
from fusion_art_sea import WAVE_BACK, WAVE_CREST, WAVE_FACE

TAU = math.tau
NONE = (0, 0, 0, 0)
WHITE = (255, 255, 255, 255)
FLAT = .72           # the ground is seen from above at an angle: this much as high as wide
# From the line around it to the light.
MUD = ramp("2a1608 4c2c14 70461e 9a682e c49248 e8c47c fff0c4")
WET = (214, 236, 240, 255)
LOG = ramp("2e1e12 6a4c30 987650 c8a878 ecd8a8")
STONE = ramp("23232c 4c4c5a 7c7c8c b0b0bc e4e4ea")
PUDDLE = ((74, 104, 130, 255), (120, 156, 180, 255), (186, 214, 228, 255))
BARK = ramp("2c1410 5c3020 8e5630 c08a50 ecc890")
LEAF = ramp("0c3626 186038 2e9444 6cc858 c0f07c f4ffc0")
POOL = ramp("0e4a5c 1a7c84 34b0a4 78dcc0 c4fce0")
PAD = ramp("14502c 2c8c3c 5cc050 a8e870")
BLOOM = ((255, 244, 250, 255), (255, 150, 200, 255), (255, 226, 96, 255))
SEA = ramp("0c2456 184a8e 2c7cc4 5cb4e8 a8e2f8")
ROCK = ramp("0c101e 1c2236 323c58 4e5c7c 7a8cac b4c6de")
BOG = ramp("160e1e 2a2420 44481e 687424 9cb430 d0ec5c f4ffb0")
VIOLET = ramp("2c1048 5a2490 8c44c8 c07cf0 ecc8ff")
REED = ramp("20300e 566c1c 94a834 d0d868")
BONE = ramp("3a3028 86786a c0b4a0 ece4d0")


def clamp(v, a=0.0, b=1.0): return a if v < a else b if v > b else v
def ease(v): v = clamp(v); return v * v * (3 - 2 * v)
def frac(v): return v - math.floor(v)
def blank(w, h): im = Image.new("RGBA", (w, h)); return im, im.load()
def bare(im): return im.point([*range(256)] * 3 + [255 if a == 255 else 0 for a in range(256)])
def cropped(im): return im.crop(im.getbbox())


def wrap(x, y, seed, period):
    """Noise without steps that comes round again after `period` in x."""
    i, j = math.floor(x), math.floor(y); u, v = x - i, y - j; u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v); a, b = i % period, (i + 1) % period
    return lerp(lerp(noise(a, j, seed), noise(b, j, seed), u), lerp(noise(a, j + 1, seed), noise(b, j + 1, seed), u), v)


def stage(frame, grow, beat):
    """How far a ground picture has grown (0 to 1), which picture of its loop it shows, how far it has faded (0, 1, 2)."""
    if frame < grow: return (frame + 1) / grow, None, 0
    return 1.0, (frame - grow if frame < grow + beat else None), max(0, frame - grow - beat + 1)


def paint(p, f, tones):
    """Strands with light from the upper left. tones: strand -> (shade, body, light)."""
    w, h = f.w, f.h; d, r = f.d, f.r
    def inside(i): return d[i] <= 0 or (r[i] < .8 and d[i] <= .45)
    for y in range(h):
        for x in range(w):
            i = y * w + x
            if d[i] > 1 or not inside(i) or f.id[i] not in tones: continue
            t = tones[f.id[i]]
            if r[i] < .8: c = t[1]
            elif y == 0 or x == 0 or not inside(i - w) or not inside(i - w - 1): c = t[2]
            elif (y < h - 1 and x < w - 1 and not inside(i + w + 1)) or d[i] > -.5 and x < w - 1 and not inside(i + 1): c = t[0]
            else: c = t[1]
            p[x, y] = c


def pebble(p, size, cx, cy, r, tones, seed):
    """A small stone with its line."""
    for y in range(int(cy - r - 2), int(cy + r + 3)):
        for x in range(int(cx - r - 2), int(cx + r + 3)):
            dx, dy = x + .5 - cx, y + .5 - cy; d = math.hypot(dx, dy) - r * (.78 + .4 * soft(math.atan2(dy, dx) * 1.5 + 9, seed, seed))
            if d < 0: put(p, size, x, y, tones[3] if dx + dy < -r * .45 else tones[1] if dx + dy > r * .4 else tones[2], True)
            elif d < 1: put(p, size, x, y, tones[0], True)


def drop(p, size, x, y, tones, big=True):
    """A drop: its light and the coloured edge below it."""
    x, y = int(x), int(y)
    if not (1 <= x < size[0] - 1 and 1 <= y < size[1] - 1): return
    put(p, size, x, y, tones[2], True); put(p, size, x, y + 1, tones[1], True)
    if big: put(p, size, x - 1, y, tones[1], True); put(p, size, x + 1, y, tones[1], True); put(p, size, x, y - 1, tones[2], True); put(p, size, x, y + 2, tones[0], True)
    else: put(p, size, x, y + 2, tones[0], True)


def fan(f, origin, count, long, a0, a1, seed, start=0.0, sag=0.0, thick=2.0, strand=0, k=1.0):
    """Tongues that are thrown out of one place and get thin. Gives back their tips."""
    tips = []
    for j in range(count):
        a = lerp(a0, a1, (j + .2 + .6 * noise(j, seed)) / count); far = long * (.55 + .45 * math.sin(math.pi * (j + .5) / count)) * (.75 + .5 * noise(j, seed, 2)); bend = (noise(j, seed, 3) - .5) * .5
        pts = []
        for s in range(5):
            u = lerp(start, 1, s / 4); q = far * u; pts.append((origin[0] + math.cos(a + bend * u) * q, origin[1] + math.sin(a + bend * u) * q + sag * u * u))
        if far * (1 - start) < 2: continue
        stroke(f, pts, [thick * k * (1 - start * .5), thick * .8 * k, thick * .55 * k, .45], j % 3, strand, 5); tips.append((pts[-1], a, j))
    return tips


def lobed(a, seed, deep=.36):
    """A shore that is no circle: how far it lies from the middle in this direction, 1 at most."""
    v = .5 * math.sin(2 * a + TAU * noise(seed, 1)) + .3 * math.sin(3 * a + TAU * noise(seed, 2)) + .2 * math.sin(5 * a + TAU * noise(seed, 3)) + .1 * math.sin(9 * a + TAU * noise(seed, 4))
    return 1 - deep * (.5 - .5 * v)


@functools.lru_cache(None)
def shore(w, h, radius, seed, deep=.36):
    """For every pixel of a pool: how far out it lies (1 = on the shore), its place seen from above."""
    mx, my = w / 2, h / 2; out = []
    for y in range(h):
        for x in range(w):
            dx, dy = x + .5 - mx, (y + .5 - my) / FLAT; r = math.hypot(dx, dy); u = r / (radius * lobed(math.atan2(dy, dx), seed, deep))
            out.append((u + (soft(x / 9 + seed, y / 7, seed + 5) - .5) * .16, dx, dy) if u < 1.12 else None)
    return out


def scatter(rng, count, radius, seed, apart, reach=.8, deep=.36, least=0.0):
    """Places in a pool that keep their distance."""
    found = []; tries = 0
    while len(found) < count and tries < 4000:
        tries += 1; a = TAU * rng.random(); far = math.sqrt(rng.uniform(least * least, 1)) * reach * radius * lobed(a, seed, deep); x, y = math.cos(a) * far, math.sin(a) * far
        if all(math.hypot(x - u, y - v) > apart for u, v in found): found.append((x, y))
    return found


# Mudslide -------------------------------------------------------------------------------------------------------------------------
SLIME = (BOG[2], BOG[3], BOG[5])
CLOT = (MUD[0], MUD[1], MUD[3], MUD[5])
GLOB = (VIOLET[0], BOG[2], BOG[3], BOG[5])
SILT = ((96, 78, 62, 255), (150, 128, 104, 255), (196, 180, 156, 255))


def crown(f, cx, by, wide, high, count, seed, thick, strand=0):
    """A ring wall that is thrown up, seen from the side: heavy lobes that lean outwards. Gives back their tops."""
    tops = []
    for j in range(count):
        q = (j + .5) / count * 2 - 1; q = math.copysign(abs(q) ** .8, q); tall = high * (.62 + .38 * noise(j, seed)) * (1 - .3 * q * q)
        foot = (cx + q * wide * .55, by - thick * .6); top = (cx + q * wide, by - thick * .6 - tall); mid = (lerp(foot[0], top[0], .35), lerp(foot[1], top[1], .6))
        stroke(f, [foot, mid, top], [thick * 1.15, thick, thick * (.8 + .3 * noise(j, seed, 2))], 1 - abs(q), strand, 5); tops.append((top, q, j))
    return tops


def mud_wave(frame, k=1.0):
    """A breaking wave of mud that rolls to the right, seen from the side: the back rises in one long slope, the thick crest
    rolls over in a spiral with a dark inside, wet streaks run from the tail up into the curl, a low roll of churned mud with
    stones and twigs lies along its foot. Six pictures that come round."""
    w, h = round(90 * k), round(54 * k); size = (w, h); ph = frame / 6; by = h - 1; M = MUD; thin = max(k, .7); bob = math.sin(TAU * ph); curl = 1.36 + .13 * bob; tall = 1 + .03 * math.cos(TAU * ph)
    def pose(q): return (q[0] * 1.22 * k + k, by - 2 * k - (71 - q[1]) * .7 * tall * k)
    def bent(pair): return [pose((lerp(a[0], b[0], curl), lerp(a[1], b[1], curl))) for a, b in zip(*pair)]
    outer = smooth([pose(q) for q in WAVE_BACK] + bent(WAVE_CREST), 8); inner = smooth(bent(WAVE_FACE), 8); tip = outer[-1]
    mask = Image.new("L", size); ImageDraw.Draw(mask).polygon(outer + inner, fill=255); m = mask.load(); im, p = blank(w, h)
    def near(line, x, y):
        best = (1e9, 0)
        for i in range(0, len(line), 2):
            d = (line[i][0] - x) ** 2 + (line[i][1] - y) ** 2
            if d < best[0]: best = (d, i)
        return math.sqrt(best[0]), best[1]
    for y in range(h):
        for x in range(w):
            if not m[x, y]: continue
            db, ib = near(outer, x + .5, y + .5); di, ii = near(inner, x + .5, y + .5); up = ib / len(outer); db /= thin; di /= thin
            if up > .66 and soft(x / (2.6 * thin) + frame * 2, y / (2.6 * thin), 7) < (up - .66) * 1.1 and db < 3.5: continue          # the crest is torn
            lane = db / 4.3; gate = wrap(ib / 9 - ph * 6, int(lane), 3, 6)
            if di < 2.2 and up > .5: c = M[0]          # the inside of the curl is dark
            elif di < 6 and db > 3: c = M[1] if di < 4.2 or gate < .5 else M[2]
            elif db < 1.25: c = WET if wrap(ib / 4 - ph * 15, 0, 9, 15) > .6 else M[6]
            elif db < 2.7: c = M[5]
            elif frac(lane) < .34 and gate > .2 and lane < 5.6 and up > .04: c = M[5] if frac(lane) < .17 and gate > .5 else M[4]          # wet streaks run up into the curl
            else: c = M[2] if db > 13 or gate < .3 else M[3]
            p[x, y] = c
    for i in range(5):          # it drips from its crest
        at = inner[int(len(inner) * (.01, .05, .1, .16, .23)[i])]; long = (7, 9, 6, 5, 3)[i] * k * (.7 + .5 * noise(i, frame, 7)); x = int(at[0])
        for q in range(int(long)):
            if 0 <= x < w and 0 <= int(at[1]) + q < h - 6 * k: p[x, int(at[1]) + q] = M[4] if q > long - 2 else M[2]; p[min(w - 1, x + 1), int(at[1]) + q] = M[1] if q < long * .6 else p[min(w - 1, x + 1), int(at[1]) + q]
    twigs = Field(w, h)          # twigs half buried in the roll at its foot
    for j, (tx, lean, far) in enumerate(((24, -.5, 6), (61, -2.3, 7), (79, -.9, 5))): stroke(twigs, [(tx * k, by - 2 * k), (tx * k + math.cos(lean + .2 * bob) * far * k, by - 2 * k + math.sin(lean + .2 * bob) * far * k)], [1.2 * thin, .5], j, 0)
    paint(p, twigs, {0: (LOG[1], LOG[2], LOG[4])})
    for j, (sx, big) in enumerate(((11, 1.5), (39, 1.9), (70, 1.6), (85, 1.2))): pebble(p, size, sx * k, by - (3.2 + .8 * math.sin(TAU * ph + j * 2)) * k, big * thin, STONE, j)
    for x in range(w):          # the roll of churned mud along its foot
        u = (x + .5) / k; e = min(1, u / 5, (90 - u) / 4)
        high = (2.2 + 4.2 * wrap(u / 4.5 - ph * 6, 2, 8, 6) + 1.2 * math.sin(u / 2.3 + frame)) * e * min(1, k * 1.2) * (1.25 if u > 52 else 1)
        for q in range(int(high + .5)):
            if q == 0 and noise(x // 2, 7) < .35: continue
            if q > 2 and p[x, by - q][3] and p[x, by - q] not in M: continue          # stones and twigs look out of it
            top = q >= int(high + .5) - 1; p[x, by - q] = (WET if noise(x // 2, frame, 5) < .3 else M[6]) if top and high > 3.5 else M[5] if top else M[1] if q == 0 else M[2] if q == 1 or wrap(u / 2.5 - ph * 6, q / 2, 9, 6) < .45 else M[3]
    rnd = random.Random(5)
    for j in range(3):          # lumps fly off its crest
        t = (ph + rnd.random()) % 1; x0, rise, far, big = rnd.uniform(56, 66), rnd.uniform(5, 11), rnd.uniform(6, 16), rnd.uniform(1.3, 2.5)
        if t < .8: pebble(p, size, (x0 + far * t) * 1.0 * k, (4 + rise - rise * 4 * t * (1 - t) * 1.0 + 6 * t * t) * k + 2, big * (1 - .5 * t) * thin, CLOT, j * 3)
    im = outlined(tidy(im, 3), M[0]); p = im.load(); rnd = random.Random(frame * 7 + 3)
    for j in range(round(4 * k)):
        x, y = rnd.uniform(74, 87) * k, by - rnd.uniform(8, 20) * k
        if not p[int(x), int(y)][3] and not p[int(x), int(y) + 2][3] and not p[int(x) - 1, int(y)][3]: drop(p, size, x, y, (M[0], M[3], M[6] if j % 2 else WET), False)
    return im


def mud_trail(frame, size=(76, 30), seed=5):
    """Wet mud that is left behind along the way of the wave: a long flat smear with streaks, torn at both ends, with two
    puddles. 0-1 it comes, 2-5 it lies and glints, 6-7 it dries from its ends."""
    w, h = size; im, p = blank(w, h); M = MUD; grow = (.6, .88, 1, 1, 1, 1, .94, .8)[frame]; dry = max(0, frame - 5)
    for y in range(h):
        for x in range(w):
            dx, dy = x + .5 - w / 2, y + .5 - h / 2 - 2.5 * math.sin(x / 15 + seed); e = abs(dx) / (36 * grow)
            if e >= 1: continue
            half = 8.5 * (1 - e ** 5) * (.55 + .75 * soft(x / 6.5 + seed, 1 if dy > 0 else 4, seed)); d = half - abs(dy)
            if d < 0: continue
            lane = soft(x / 17 + 3, y / 1.7, seed + 2); torn = soft(x / 9, y / 2.1, seed + 3)
            if e > .55 and torn < (e - .55) * 1.5 + dry * .12: continue          # its ends are torn into strands
            if dry and torn < (.2, .36)[dry - 1]: continue
            c = veil(M[0], 170) if d < 1.1 else M[1] if d < 2.2 or lane < .26 else M[4] if lane > .7 and d > 3 else M[3] if lane > .5 else M[2]
            if frame < 2 and c == M[2]: c = M[3]
            for px, py, rx, ry, ps in ((-11, 1, 9, 3.2, 3), (12, -1, 7, 2.6, 8)):          # puddles
                ex, ey = (dx - px) / rx, (dy - py) / ry; q = math.hypot(ex, ey) / (lobed(math.atan2(ey, ex), ps, .45) * (1 - dry * .3) * min(1, .4 + frame * .3))
                if q < 1.3 and d > 2.5: c = M[5] if q > 1 and ey < 0 else M[1] if q > 1 else SILT[0] if q > .6 or ex + ey > .2 else SILT[1]
            if dry == 2 and c[3] == 255: c = veil(c, 170)
            p[x, y] = c
    tidy(im, 3)
    for j, (px, py) in enumerate(((-11, 1), (12, -1))):          # a small light on each
        x, y = int(w / 2 + px - 2) + (frame + j) % 3 - 1, int(h / 2 + py + 2.5 * math.sin((w / 2 + px) / 15 + seed) - 1)
        if frame < 6 and p[x, y] in SILT and p[x + 1, y] in SILT: p[x, y] = WHITE if (frame + j) % 2 == 0 else SILT[2]; p[x + 1, y] = SILT[2]
    return im


SPLASH = ((-47, 20, 2.7, .25), (-97, 12, 2.3, -.3), (-139, 15.5, 2.1, -.2), (-17, 9, 1.9, .3), (-171, 7, 1.8, -.1))          # where to, how far, how thick, how bent


def mud_hit(frame):
    """A burst of mud seen from the side: a flat puddle and five thick splashes of different length, each gets thin and ends in
    a drop, then the drops fall."""
    w = h = 40; size = (w, h); im, p = blank(w, h); f = Field(w, h); ox, oy = 16.5, 33
    out = (.38, .76, 1, 1.12, 1.2)[frame]; start = (0, 0, .12, .52, 1)[frame]; sag = (0, 0, 1, 4, 9)[frame]; wide = (6, 9, 11, 12.5, 13.5)[frame]
    for j in range(13): q = (j - 6) / 6; f.stamp(ox + 2 + q * wide, oy + 1.2 - .5 * noise(j, 3), (2.3 - 1.3 * abs(q)) * (.8 + .4 * noise(j, 5)) + (1.2 if frame < 3 else 0), 0, 0, 1)
    tips = []
    for j, (deg, far, thick, bend) in enumerate(SPLASH):
        a = math.radians(deg); far *= out; pts = []
        for s in range(5): u = lerp(start, 1, s / 4); pts.append((ox + math.cos(a + bend * u) * far * u, oy - 1 + math.sin(a + bend * u) * far * u + sag * u * u))
        if start < 1: stroke(f, pts, [thick * 1.75 * (1 - start * .6), thick * 1.3, thick * .8, .7], 2 + j, 0, 5)
        tips.append((pts[-1], a + bend))
    paint(p, f, {0: (MUD[1], MUD[3], MUD[5]), 1: (MUD[1], MUD[2], MUD[4])})
    for j, ((x, y), a) in enumerate(tips):          # each ends in a drop
        gap = (1.5, 2.5, 3.5, 5, 6)[frame]; big = (1.3, 1.7, 1.9, 1.8, 1.5)[frame] * (1.15 if j == 0 else .8 if j > 2 else 1)
        if frame == 4 and j == 4: continue
        pebble(p, size, x + math.cos(a) * gap, y + math.sin(a) * gap + (0, 0, 0, 1, 3)[frame], big, CLOT, j)
    im = outlined(tidy(im, 2), MUD[0]); p = im.load()
    if frame in (1, 2): put(p, size, int(tips[0][0][0]) - 3, int(tips[0][0][1]) + 1, WET, True); put(p, size, int(ox) - 2, int(oy) - 4, WET, True)
    return im


# Mangrove -------------------------------------------------------------------------------------------------------------------------
STILTS = ((5, 0), (12, 2), (19, 1), (26, 3), (37, 3), (44, 1), (51, 2), (59, 0))
LIMBS = ((-168, 21), (-146, 24), (-122, 22), (-100, 19), (-78, 20), (-56, 23), (-32, 24), (-11, 21))
WATER = (SEA[2], SEA[4], WHITE)


def mangrove(frame, k=1.0):
    """A mangrove on high stilt roots. 0-2 it shoots out of the water, 3-4 it stands with a splash, 5-8 its crown spreads,
    9-11 it sinks again."""
    w, h = round(64 * k), round(76 * k); size = (w, h); im, p = blank(w, h); f = Field(w, h)
    dy = (58, 34, 14, 3, 0, 0, 0, 0, 0, 12, 32, 55)[frame]; s = (.3, .36, .45, .58, .72, .86, .96, 1, 1, .94, .8, .64)[frame]; sway = (0, 0, 0, 0, 0, .6, -.5, .4, -.3, 0, 0, 0)[frame]
    def at(x, y): return (x * k, (y + dy) * k)
    thin = max(k, .7)
    for j, (fx, z) in enumerate(STILTS):          # stilts
        side = 1 if fx > 32 else -1; top = (32 + side * (1 + z * .6), 40 + z * 3.2); far = abs(fx - 32)
        el = .5 + .3 * noise(j, 21); drop_ = (noise(j, 22) - .3) * 9
        stroke(f, [at(*top), at(lerp(32, fx, el), top[1] + 4 + drop_ - far * .1), at(fx - side * (1 + 3 * noise(j, 23)), 62 + drop_ * .5), at(fx, 77)], [2.4 * thin, 1.9 * thin, 1.4 * thin, 1.0 * thin], z, 1 if z < 2 else 0, 8)
        if j % 3 != 0: e = lerp(32, fx, el); stroke(f, [at(e, top[1] + 5 + drop_ - far * .1), at(e - side * 4, 64), at(e - side * (7 - j % 2 * 4), 77)], [1.2 * thin, .8 * thin, .7 * thin], z - .5, 1, 6)
    stroke(f, [at(32, 52), at(31, 44), at(33.5, 36), at(32 + sway, 27)], [3.4 * k, 3.6 * k, 3 * k, 2.6 * k], 4, 0, 8)
    cx, cy = 32 + sway, 28; tips = []
    for j, (deg, far) in enumerate(LIMBS):
        a = math.radians(deg); far *= s; e = (cx + math.cos(a) * far * 1.02 + sway * 1.5, cy + math.sin(a) * far * .84 - 1); m = (cx + math.cos(a) * far * .5, cy + math.sin(a) * far * .52 - 2.5 * s)
        stroke(f, [at(cx, cy + 1), at(*m), at(*e)], [2.1 * thin, 1.4 * thin, .7], 3, 0, 6); tips.append((e, 6.6 + (j % 3) * .9)); tips.append((m, 5.0))
        if j in (0, 2, 5, 7) and s > .7:          # roots that hang from its limbs
            q = lerp(m[0], e[0], .5), lerp(m[1], e[1], .5); stroke(f, [at(*q), at(q[0] + .8, q[1] + 9), at(q[0] - .5, q[1] + (15, 20, 18, 14)[j % 4] * s)], [.6, .5, .45], 0, 2, 5)
    tips.append(((cx, cy - 8 * s), 7.5))
    paint(p, f, {0: (BARK[1], BARK[2], BARK[4]), 1: (BARK[1], BARK[1], BARK[2]), 2: (BARK[2], BARK[3], BARK[3])})
    im = outlined(im, BARK[0]); p = im.load(); L = LEAF
    crown, q = blank(w, h)
    for y in range(h):          # the crown: tufts of leaves around the ends of its limbs
        for x in range(w):
            best = -9; bx = by = 0
            for (tx, ty), rad in tips:
                tx, ty = at(tx, ty); rad *= s * k; v = 1 - math.hypot((x + .5 - tx) * .82, y + .5 - ty) / rad
                if v > best: best = v; bx, by = (x + .5 - tx) / rad, (y + .5 - ty) / rad
            if best < -.4: continue
            n = soft(x / (2.6 * thin) + 3, y / (2.2 * thin), 5); v = best + (n - .5) * 1.05
            if v < .24: continue
            side = bx + by * 1.5 + (soft(x / 1.6, y / 1.6, 9) - .5) * 1.1
            q[x, y] = L[5] if side < -1.0 and n > .55 else L[4] if side < -.55 else L[3] if side < 0.05 else L[2] if side < .7 else L[1]
    crown = outlined(tidy(crown, 3), L[0]); im.alpha_composite(crown); p = im.load()
    tree = im; im, p = blank(w, h); t = tree.load()
    rnd = random.Random(frame + 40); by = h - 1; W = WATER; g = Field(w, h)          # the water it stands in
    burst = (.5, .85, 1, .9, .55, .2, 0, 0, 0, .45, .7, .5)[frame]
    if burst: tips2 = fan(g, (32 * k, by - 1), 9, 30 * burst * k, math.radians(-160), math.radians(-20), frame // 2 + 2, (0, 0, .1, .35, .6, .8, 0, 0, 0, 0, .1, .3)[frame], (0, 0, 2, 6, 10, 12, 0, 0, 0, 0, 2, 5)[frame] * k, 1.9, 0, max(k, .7))
    paint(p, g, {0: (SEA[3], SEA[4], WHITE)})
    for x in range(w):
        e = 1 - abs(x + .5 - w / 2) / ((20 + 8 * min(1, burst + .5)) * k)
        if e <= 0: continue
        high = (1 + 2.2 * soft(x / 3 + frame * 1.7, 2, 8) + 2.5 * burst) * min(1, e * 3) * min(1, k * 1.3)
        for j in range(int(high + .5)):
            if t[x, by - j][3] and j > 1 and noise(x, j, 3) < .6: continue
            p[x, by - j] = SEA[3] if j == 0 and x % 3 else WHITE if soft(x / 2, j + frame, 10) > .45 else SEA[4]
    tree.alpha_composite(outlined(im, SEA[1])); im = tree; p = im.load()
    if burst:
        for (x, y), a, j in tips2: drop(p, size, x + math.cos(a) * 3 * k, y + math.sin(a) * 3 * k, (SEA[1], SEA[4], WHITE), j % 2 == 0 and k > .8)
    return im


@functools.lru_cache(None)
def mangrove_parts(size, radius, seed):
    """What does not move: the pool, the two fields its light is made of, the roots that wind through it, the pads on it."""
    w, h = size; mx, my = w / 2, h / 2; rng = random.Random(seed); base = shore(w, h, radius, seed, .4); out = []
    for i, cell in enumerate(base):
        if not cell: out.append(None); continue
        x, y = i % w, i // w
        out.append((cell[0], .6 * soft(x / 10, y / 7.5, seed + 1) + .4 * soft(x / 4.5 + 9, y / 3.5, seed + 2) - .5, .6 * soft(x / 10 + 40, y / 7.5 + 40, seed + 3) + .4 * soft(x / 4.5, y / 3.5 + 9, seed + 4) - .5, soft(x / 14 + 5, y / 10 + 5, seed + 6)))
    f = Field(w, h)
    for j in range(7):          # roots come in from the shore and wind
        a = TAU * (j + .2 + .6 * rng.random()) / 7; far = radius * lobed(a, seed, .4) * 1.0; x, y = math.cos(a) * far, math.sin(a) * far; head = a + math.pi + rng.uniform(-.8, .8); turn = rng.uniform(0, TAU); pts = [(x, y)]; n = rng.randrange(15, 24)
        for s in range(n):
            head += .3 * math.sin(s * .55 + turn) + rng.uniform(-.12, .12); x += math.cos(head) * 4.2; y += math.sin(head) * 4.2; pts.append((x, y))
            if s in (5, 10, 15):
                bh = head + rng.choice((-1, 1)) * rng.uniform(.7, 1.1); bx, by = x, y; side = [(bx, by)]
                for _ in range(rng.randrange(4, 8)): bh += rng.uniform(-.3, .3); bx += math.cos(bh) * 4; by += math.sin(bh) * 4; side.append((bx, by))
                stroke(f, [(mx + u, my + v * FLAT) for u, v in side], [1.3 * (1 - s / n) + .6, .9, .45], j, 0, 5)
        stroke(f, [(mx + u, my + v * FLAT) for u, v in pts], [2.7, 2.2, 1.6, 1.1, .5], j + .5, 0, 5)
    pads = [(x, y, rng.uniform(4.6, 7.4), rng.uniform(0, TAU), i % 3 == 0) for i, (x, y) in enumerate(scatter(rng, 17, radius, seed, 21, .84, .4, .1))]
    return out, f, pads


def lily(p, size, cx, cy, r, notch, flower, scale=1.0):
    r *= scale
    for y in range(int(cy - r), int(cy + r) + 2):
        for x in range(int(cx - r) - 1, int(cx + r) + 2):
            dx, dy = x + .5 - cx, (y + .5 - cy) / FLAT; d = math.hypot(dx, dy)
            if d > r + .9: continue
            a = math.atan2(dy, dx); gap = abs((a - notch + math.pi) % TAU - math.pi)
            if gap < .34 and d > r * .15: continue
            c = PAD[0] if d > r or gap < .5 and d > r * .2 else PAD[3] if dx + dy * 1.3 < -r * .35 else PAD[1] if dx + dy * 1.3 > r * .55 else PAD[2]
            put(p, size, x, y, c, True)
    if flower and scale >= 1:
        x, y = int(cx + 1), int(cy - 1)
        for i, j in ((-1, -1), (1, -1), (-1, 1), (1, 1), (0, -2), (-2, 0), (2, 0)): put(p, size, x + i, y + j, BLOOM[1], True)
        for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1)): put(p, size, x + i, y + j, BLOOM[0], True)
        put(p, size, x, y, BLOOM[2], True)


def mangrove_web(frame, size=(208, 150), radius=101, seed=7):
    """Clear green-blue water in a pool with a lobed shore: light wanders over its bottom in a net, roots wind through it, lily
    pads lie on it. 0-3 it spreads from the middle, 4-7 the light wanders (loop), 8-9 it seeps away."""
    grown, beat, fade = stage(frame, 4, 4); w, h = size; mx, my = w / 2, h / 2; parts, f, pads = mangrove_parts(size, radius, seed); im, p = blank(w, h)
    ph = TAU * (beat if beat is not None else frame) / 4; ca, sa = math.cos(ph), math.sin(ph); reach = grown ** .8 if grown < 1 else 9
    for i, cell in enumerate(parts):
        if not cell: continue
        u, a, b, bank = cell
        if u > min(1, reach) or (bank > .64 + (1 - u) * .5 - fade * .1): continue          # sandbanks let the ground through
        x, y = i % w, i // w; net = abs(a * ca + b * sa); edge = min(1 - u, (.64 + (1 - u) * .5 - fade * .1 - bank) * 1.2)
        if f.d[i] <= 0 and fade < 2:
            lit = f.d[i - w - 1] > 0 or f.d[i - w] > 0; c = BARK[3] if lit and f.r[i] > .9 else BARK[1] if f.d[i + w + 1] > 0 and f.r[i] > 1.2 else BARK[2]
            if fade: c = BARK[1]
        elif f.d[i] <= 1 and f.r[i] > .8 and fade < 2: c = BARK[0]
        elif edge < .035: c = POOL[0] if fade < 2 else veil(POOL[0], 170)
        elif fade == 2: c = veil(POOL[1], 110) if soft(x / 5, y / 4, 3) > .42 else None
        elif edge < .1: c = veil(POOL[3], 150) if fade == 0 else veil(POOL[2], 110)
        elif net < .022 and edge > .13 and fade == 0: c = POOL[4]
        elif net < .05 and fade == 0: c = POOL[3] if edge > .13 else veil(POOL[3], 170)
        else: c = veil(POOL[1] if net > .2 else POOL[2], 170 if fade == 0 else 110)
        if grown < 1 and u > reach - .09 and c and c[3] != 255: c = POOL[4] if bank > .4 else POOL[3]
        if c: p[x, y] = c
    for j, (x, y, r, notch, flower) in enumerate(pads):
        u = parts[int(my + y * FLAT) * w + int(mx + x)]
        if not u or u[0] > min(1, reach) - .05 or not p[int(mx + x), int(my + y * FLAT)][3] or (fade == 2 and j % 2): continue
        lily(p, size, mx + x, my + y * FLAT, r, notch, flower, .6 if grown < 1 and u[0] > reach - .3 else .75 if fade == 2 else 1)
    rnd = random.Random(seed + (beat or 0) * 3 + frame * 0)
    for j in range(16 if fade == 0 else 0):          # glints
        a = TAU * rnd.random(); far = rnd.uniform(.1, .85) * radius * min(1, reach); x, y = int(mx + math.cos(a) * far), int(my + math.sin(a) * far * FLAT)
        if 2 < x < w - 2 and 2 < y < h - 2 and p[x, y][3] in (150, 170) and p[x + 1, y][3] != 255 and p[x - 1, y][3] != 255: p[x, y] = WHITE; p[x - 1, y] = p[x + 1, y] = POOL[4]
    return im if fade == 2 else tidy(im, 3)


def water_drop_leaf(frame):
    """A small leaf that turns as it falls, with a drop of water on it."""
    im, p = blank(14, 14); a = math.radians((20, 65, 110, 155)[frame]); ca, sa = math.cos(a), math.sin(a); thin = (1, .7, .45, .7)[frame]
    for y in range(14):
        for x in range(14):
            dx, dy = x + .5 - 7, y + .5 - 7; u = dx * ca + dy * sa; v = (-dx * sa + dy * ca) / thin; e = abs(v) - 2.9 * (1 - (u / 5.4) ** 2)
            if abs(u) < 5.4 and e < 0: p[x, y] = LEAF[1] if e > -.9 and v > 0 else LEAF[4] if abs(v) < .55 else LEAF[3] if v < 0 else LEAF[2]
    im = outlined(im, LEAF[0]); p = im.load(); x, y = 7 + round(ca * 1.5), 6 + round(sa * 1.5); p[x, y] = WHITE; p[x, y + 1] = SEA[4]; p[x + 1, y] = SEA[4]; p[x + 1, y + 1] = SEA[2]
    return im


# Toxic swamp ----------------------------------------------------------------------------------------------------------------------
def swamp_geyser(frame, k=1.0):
    """A bubble of mud swells (0-3) and bursts into a column of violet-green gas and slime (4-7), which falls back (8-10)."""
    w, h = round(48 * k), round(76 * k); size = (w, h); im, p = blank(w, h); cx = 24; B, V = BOG, VIOLET
    dome = (4, 7.5, 11, 14.5, 9, 5, 0, 0, 0, 0, 0)[frame]; wide = (6, 9, 12, 14, 15, 15, 14, 13, 12, 11, 9)[frame]
    H = (0, 0, 0, 0, 40, 62, 73, 74, 74, 72, 66)[frame]; low = (0, 0, 0, 0, 0, 0, 0, 6, 26, 44, 56)[frame]; thin = (0, 0, 0, 0, 0, 0, 0, .06, .2, .36, .5)[frame]
    for y in range(h):
        for x in range(w):
            u = (x + .5) / k - cx; hh = (h - y - .5) / k; c = None
            if H and low <= hh < H:          # the column: narrow at its foot, a torn head
                q = hh / H; sway = 2.2 * math.sin(hh / 9 + frame * .9) * q; half = 4.2 + 13 * q ** 1.5 + 2.6 * math.sin(q * 10 + frame * 1.3)
                if q > .86: half *= clamp((1 - q) / .14) ** .5 + .15
                n = .7 * soft(x / (6 * k) + 7, (y / k + frame * 7) / 6.5, 4) + .3 * soft(x / (2.6 * k), (y / k + frame * 7) / 3, 5)
                e = abs(u - sway) / half + (n - .5) * 1.0 + thin * 1.6 + max(0, (low + 8 - hh) / 8) * .6
                if e < 1 and not (q > .3 and n > .7 - thin * .5):
                    c = B[6] if e < .12 and frame < 8 else B[5] if e < .34 else B[4] if e < .56 else V[2] if e < .76 else veil(V[1], 170) if frame < 9 else veil(V[1], 110)
                    if e >= .34 and e < .76 and n < .3: c = V[3]
            if hh < dome + 3 and not c:          # the bubble
                e = math.hypot(u / (dome * 1.08 + .01), (hh - 1) / (dome + .01)) if dome else 9
                if e < 1 and hh >= 1:
                    crack = frame == 3 and abs(soft(x / 3.2, y / 3.2, 6) - .5) < .045 or frame == 4 and soft(x / 2.5, y / 2.5, 6) > .5
                    c = B[5] if crack and frame == 3 else None if crack else V[3] if e > .55 and e < .8 and u < -dome * .2 and hh > dome * .45 else B[1] if e > .82 or u > dome * .45 else B[3] if u < -dome * .3 and hh > dome * .25 else B[2]
                    if frame == 3 and not crack and soft(x / 3.2, y / 3.2, 6) > .5 and e < .8: c = B[3]
            if not c and hh < 4.6:          # the mud it breaks out of
                e = abs(u) / wide + hh / 4.6 * .55 + (soft(x / 2.6 + 3, frame // 2, 8) - .5) * .5
                if e < 1 and not (hh < 1.2 and noise(x // 2, 3) < .4): c = B[4] if e < .45 and hh > 2 and frame >= 3 else B[3] if hh > 3 or e < .3 else B[2] if e < .8 else B[1]
            if c: p[x, y] = c
    f = Field(w, h); thin_ = max(k, .7); ends = []
    if 4 <= frame <= 9:          # what is left of the bubble: slack flaps of slime that hang outwards round a dark hole
        n = frame - 4; o = (.2, .5, .75, .9, 1, 1)[n]; high = (9.5, 9, 8.5, 7.5, 5.5, 3.5)[n]
        for y in range(h):
            for x in range(w):
                u = (x + .5) / k - cx; hh = (h - y - .5) / k
                if math.hypot(u / (4 + 3.5 * o), (hh - 3.2) / 2.3) < 1 and not (H and p[x, y][3] and abs(u) < 2.5): p[x, y] = V[0] if hh < 3.4 or abs(u) > 4 else V[1]
        for j, (side, big, z) in enumerate(((-1, .55, 0), (1, .5, 0), (-1, 1, 2), (1, 1.08, 2))):
            lift = high * (.7 if z == 0 else 1) * (.9 + .2 * noise(j, 4)); bx = side * (4.5 + 2 * o) * big + (side * 3 if z == 0 else 0)
            peak = (bx + side * (1.5 + 4.5 * o) * big, lift); end = (bx + side * (3.5 + 10.5 * o) * big, lift * (1 - .78 * o) + 1.8)
            pts = [((cx + q[0]) * k, h - q[1] * k) for q in ((bx, 1.5), (lerp(bx, peak[0], .6), lift * .7), peak, end)]
            stroke(f, pts, [3.3 * thin_ * (.6 + .4 * big), 4.0 * thin_ * (.6 + .4 * big), 3.3 * thin_ * (.6 + .4 * big), 1.7 * thin_], z + j * .1, z // 2, 7); ends.append((pts[-1], side, j, z))
        paint(p, f, {0: (B[1], B[2], B[3]), 1: (B[2], B[3], B[5])})
    im = outlined(tidy(im, 3), V[0]); p = im.load(); rnd = random.Random(frame * 5 + 2)
    for (x, y), side, j, z in ends:          # long drips
        long = round((2 + (frame - 4) * 1.3 + 3 * noise(j, 8)) * thin_ * (1 if z else .6)); x, y = int(x + side), int(y) + 1
        for q in range(long):
            if 0 <= x < w and y + q < h - 1 and not p[x, y + q][3]: p[x, y + q] = B[5] if q >= long - 2 else B[3]
    for j in range(round((0, 0, 1, 2, 5, 6, 6, 6, 5, 4, 3)[frame] * k)):          # bubbles of gas
        x, y = (cx + rnd.uniform(-15, 15)) * k, h - rnd.uniform(8, max(12, H)) * k
        if 2 < x < w - 3 and 2 < y < h - 3 and not p[int(x), int(y)][3] and not p[int(x) + 1, int(y)][3] and not p[int(x) - 1, int(y)][3] and not p[int(x), int(y) + 2][3]: drop(p, size, x, y, (V[0], V[2], V[4] if j % 2 else B[6]), False)
    return im


@functools.lru_cache(None)
def swamp_parts(size, radius, seed):
    """What does not move: the swamp, three long bands of slime that flow through it, a dead branch or two, reeds on its shore."""
    w, h = size; mx, my = w / 2, h / 2; rng = random.Random(seed); base = shore(w, h, radius, seed, .46); out = []
    lanes = [(-34, 15, 41, .9, .16), (2, 19, 33, 3.6, -.12), (33, 12, 47, 5.3, .1)]          # where it lies, how far it swings, how long its bends are, where it starts, how it leans
    for i, cell in enumerate(base):
        if not cell: out.append(None); continue
        u, dx, dy = cell; x, y = i % w, i // w; best = (9, 0)
        for j, (y0, swing, long, turn, lean) in enumerate(lanes):
            mid = y0 + dx * lean + swing * math.sin(dx / long + turn) + swing * .35 * math.sin(dx / (long * .43) + turn * 2)
            wide = (3.2 + 4.2 * soft(dx / 23 + j * 9, j, seed + 7)) * clamp(1.25 - abs(dx) / (radius * .78)) ** .6; d = abs(dy - mid) / (wide + .01)
            if d < best[0]: best = (d, j)
        out.append((u, best[0], best[1], soft(x / 15 + 9, y / 11, seed + 2), soft(x / 5, y / 3.8, seed + 3), dx))
    sticks = Field(w, h)
    for j, (x, y) in enumerate(((-38, -6), (34, 26))):          # dead branches
        a = (.5, 2.5)[j]; pts = [(x, y)]; long = (30, 24)[j]
        for s in range(1, 5): a += rng.uniform(-.22, .22); pts.append((pts[-1][0] + math.cos(a) * long / 4, pts[-1][1] + math.sin(a) * long / 4))
        stroke(sticks, [(mx + u, my + v * FLAT) for u, v in pts], [1.9, 1.5, 1.0, .5], j, 0, 5)
        for s in (1, 3):
            b = a + rng.choice((-1, 1)) * rng.uniform(.6, 1.0); q = pts[s]; far = rng.uniform(7, 11)
            stroke(sticks, [(mx + q[0], my + q[1] * FLAT), (mx + q[0] + math.cos(b) * far, my + (q[1] + math.sin(b) * far) * FLAT)], [1.0, .45], j, 0)
    reeds = [(x, y, rng.randrange(3, 6), rng.random()) for x, y in scatter(rng, 11, radius, seed + 2, 30, .9, .46, .62)]
    bubbles = scatter(rng, 5, radius, seed + 3, 34, .66, .46, .1)
    return out, sticks, sorted(reeds, key=lambda r: r[1]), bubbles


def reed(p, size, x, y, blades, seed, high=1.0, sway=0.0):
    """A tuft of reeds that stands in the swamp."""
    for b in range(blades):
        lean = (b - (blades - 1) / 2) * .22 + (noise(b, seed * 97) - .5) * .2 + sway * .12; long = round((7 + 6 * noise(b, seed * 31, 2)) * high); head = b % 2 == 0 and high >= 1
        for s in range(long + 1):
            px, py = int(x + (b - blades / 2) * 1.2 + lean * s + lean * s * s * .04), int(y - s)
            c = BOG[0] if s == 0 else BARK[2] if head and long - 4 < s < long else REED[3] if s > long * .6 and not head else REED[2] if s > long * .25 else REED[1]
            put(p, size, px, py, c, True)
            if head and long - 4 < s < long: put(p, size, px + 1, py, BARK[1], True)
            if s < long * .5 and 0 < px < size[0] and 0 <= py < size[1] and not p[px - 1, py][3]: p[px - 1, py] = REED[0]


def swamp_web(frame, size=(200, 144), radius=92, seed=12):
    """One swamp with a torn shore: broad dark water, three long bands of slime that flow through it in violet and green, a dead
    branch or two, reeds on its shore, a few bubbles. 0-4 it wells up from the middle, 5-7 the slime flows and the bubbles
    burst (loop), 8-9 it seeps away."""
    grown, beat, fade = stage(frame, 5, 3); w, h = size; mx, my = w / 2, h / 2; parts, sticks, reeds, bubbles = swamp_parts(size, radius, seed); im, p = blank(w, h)
    ph = (beat if beat is not None else frame) / 3; reach = grown ** .85 if grown < 1 else 9; B, V = BOG, VIOLET
    for i, cell in enumerate(parts):
        if not cell: continue
        u, band, lane, hole, fine, dx = cell
        if u > min(1, reach): continue
        gap = .74 + (1 - u) * .7 - fade * .12 - hole          # a few islands of ground stay dry
        if gap < 0: continue
        x, y = i % w, i // w; edge = min(1 - u, gap * 1.1); c = None
        if sticks.d[i] <= 0 and fade < 2: c = BONE[3] if sticks.d[i - w] > 0 or sticks.d[i - w - 1] > 0 else BONE[1] if sticks.d[i + w + 1] > 0 and sticks.r[i] > 1.1 else BONE[2]
        elif sticks.d[i] <= 1 and sticks.r[i] > .8 and fade < 2: c = BONE[0]
        elif edge < .04: c = V[0] if fade < 2 else veil(V[0], 170)
        elif fade == 2: c = veil(B[1], 110) if fine > .4 else None
        elif edge < .09: c = veil(V[1], 170)
        elif band < 1 and edge > .12:          # slime
            tones = V if lane == 1 else B; light = wrap(dx / 11 - ph * 3 * (1, -1, 1)[lane], lane, 5, 3)
            if fade: c = veil(tones[2], 170) if band < .6 else None
            elif band > .8: c = veil(tones[1], 170)
            elif band > .5 or fine < .3: c = tones[2] if lane == 1 else tones[3]
            else: c = (tones[4] if lane == 1 else tones[5]) if light > .56 and band < .3 else tones[3] if lane == 1 else tones[4]
        if c is None and fade < 2: c = veil(B[0], 170) if hole < .52 or fade else veil(B[1], 170)
        if grown < 1 and u > reach - .08 and c and c[3] != 255: c = B[4] if fine > .5 else V[2]
        if c: p[x, y] = c
    tidy(im, 3)
    for j, (x, y) in enumerate(bubbles):          # bubbles swell and burst
        px, py = int(mx + x), int(my + y * FLAT); u = parts[py * w + px]
        if not u or u[0] > min(1, reach) - .06 or fade == 2 or p[px, py][3] == 0: continue
        age = (j + (beat if beat is not None else frame)) % 3
        if age == 0: put(p, size, px, py, B[5], True); put(p, size, px + 1, py, B[4], True); put(p, size, px, py + 1, V[0], True); put(p, size, px + 1, py + 1, V[0], True)
        elif age == 1:
            for a, b, c in ((-1, 0, B[4]), (2, 0, B[3]), (0, -1, B[6]), (1, -1, B[5]), (0, 1, B[3]), (1, 1, B[2]), (0, 0, B[5]), (1, 0, B[4]), (-1, 1, V[0]), (2, 1, V[0]), (0, 2, V[0]), (1, 2, V[0])): put(p, size, px + a, py + b, c, True)
            put(p, size, px, py - 1, WHITE, True)
        else:
            for a, b in ((-3, 0), (3, 0), (-2, -1), (2, -1), (-2, 1), (2, 1), (0, -2), (0, 2), (-1, -2), (1, 2)): put(p, size, px + a, py + b, V[3] if a < 0 or b < 0 else V[2], True)
            put(p, size, px, py - 4, B[6], True); put(p, size, px + 1, py - 5, V[4], True); put(p, size, px, py - 3, B[4], True)
    for j, (x, y, blades, s) in enumerate(reeds):
        px, py = int(mx + x), int(my + y * FLAT); u = parts[py * w + px]
        if not u or u[0] > min(1, reach) - .03 or (fade == 2 and j % 2): continue
        reed(p, size, px, py, blades, s, .55 if grown < 1 and u[0] > reach - .28 else .7 if fade == 2 else 1, (0, 1, 0)[beat] if beat is not None else 0)
    return im


def swamp_gas(frame):
    """A puff of gas that drifts over the swamp."""
    im, p = blank(18, 18); ph = TAU * frame / 4; ca, sa = math.cos(ph), math.sin(ph)
    for y in range(18):
        for x in range(18):
            dx, dy = x + .5 - 9, y + .5 - 9.5; n = .5 + (soft(x / 3.2, y / 3.2, 3) - .5) * ca + (soft(x / 3.2 + 9, y / 3.2 + 9, 4) - .5) * sa; e = math.hypot(dx, dy * 1.15) / 7.8 + (n - .5) * 1.1
            if e < 1 and n < .78: p[x, y] = BOG[5] if e < .3 else BOG[4] if e < .52 else veil(VIOLET[2], 170) if e < .78 else veil(VIOLET[1], 170)
    return outlined(tidy(im, 3), veil(VIOLET[0], 170))


# Cliffbreaker ---------------------------------------------------------------------------------------------------------------------
SHARDS = ((40, 8.5, 35, 45), (61, 8.5, 67, 51), (50, 12, 53, 67), (43.5, 6, 40, 25), (57.5, 6.5, 61, 31))          # foot, half as wide, tip, as high: from the back to the front


def crag(p, w, h, k, sunk, wet=0):
    """A jagged rock of shards that lean apart, light from the upper left."""
    R = ROCK
    for y in range(h):
        for x in range(w):
            u = (x + .5) / k; hh = (h - y - .5) / k + sunk
            if hh < sunk + 1.2 and noise(x // 2, 5) < .35: continue
            for j in (4, 3, 2, 1, 0):
                bx, bw, tx, high = SHARDS[j]; q = hh / high
                if q >= 1: continue
                step = int(hh / 5 + j * .4); c = lerp(bx, tx, q ** 1.15) + (noise(step, j, 6) - .5) * 1.6; wide = bw * (1 - q) ** .7 * (.84 + .3 * noise(step, j, 3)) + .5; e = (u - c) / wide
                if abs(e) >= 1: continue
                ridge = -.25 + .3 * noise(j, 1) + (noise(step, j, 9) - .5) * .25
                if e < ridge: t = 5 if e < -1 + 1.5 / wide or q > .86 else 3 if noise(step, j, 8) < .4 else 4
                else: t = 1 if e > 1 - 1.4 / wide and wide > 2.5 else 3 if e < ridge + 1.3 / wide and wide > 3 else 2
                if frac(hh / 5 + j * .4) < .2 and noise(step, j, 11) < .6 and t > 1: t -= 1          # layers
                if wet and hh - sunk < wet and t < 5: t = max(1, t - 1)
                p[x, y] = R[t]; break


def cliff_crash(frame, k=1.0):
    """A jagged rock breaks out of the ground (0-3), a wave crashes against it from the left and throws spray high (4-8), both
    sink (9-11)."""
    w, h = round(80 * k), round(88 * k); size = (w, h); im, p = blank(w, h); S = SEA; thin = max(k, .7)
    sunk = (48, 27, 10, 0, 0, 0, 0, 0, 0, 13, 34, 58)[frame]
    crag(p, w, h, k, sunk, (0, 0, 0, 0, 0, 20, 34, 40, 40, 40, 40, 40)[frame]); im = outlined(im, ROCK[0]); p = im.load(); rnd = random.Random(frame * 3 + 1)
    if frame < 4:          # what it throws up as it breaks out
        for j in range(1, 9, 2 if frame > 1 else 1):
            a = math.radians(-160 + j * 17.5); far = (8, 17, 24, 29)[frame] * (.6 + .6 * noise(j, 2)); x, y = (50 + math.cos(a) * far * 1.25) * k, h - (2 + -math.sin(a) * far * (1.3, 1.25, .95, .5)[frame]) * k - 2
            if 3 < x < w - 4 and 3 < y < h - 3: pebble(p, size, x, y, (2.3 if j % 3 == 0 else 1.5) * thin, (ROCK[0], ROCK[2], ROCK[3], ROCK[5]), j)
        for x in range(w):          # the ground breaks open
            e = 1 - abs(x / k - 50) / (16 + frame * 5)
            if e > 0 and noise(x // 2, 9) < .75:
                for j in range(int((1.5 + 3 * noise(x // 2, 4)) * min(1, e * 2.5) * min(1, k * 1.3) + .5)): p[x, h - 1 - j] = ROCK[1] if j == 0 else ROCK[3] if noise(x, j) < .5 else ROCK[2]
    crest = (0, 0, 0, 0, 24, 35, 37, 38, 40, 40, 40, 40)[frame]; Hw = (0, 0, 0, 0, 40, 50, 34, 18, 9, 5, 3, 2)[frame]; tail = min(34, crest - 1.5)
    surf = (0, 0, 0, 0, 0, 3, 5.5, 6.5, 5.5, 4.5, 3.2, 2)[frame]
    for y in range(h if Hw else 0):          # the wave
        for x in range(w):
            u = (x + .5) / k; hh = (h - y - .5) / k
            top = Hw * ease((min(u, crest) - (crest - tail)) / tail) ** 1.25 + 1.5 * math.sin(u / 4 + frame * 2) * (frame > 5)
            front = crest + (12 if frame < 5 else 6) * math.sin(math.pi * clamp(hh / (Hw + .01))) ** .7 + (0 if frame < 7 else 30 * (1 - hh / (Hw + .01)))
            c = None
            if hh < top and u < front and u > crest - tail:
                depth = min(top - hh, front - u); foam = 1.2 + 2.6 * soft(u / 4 + frame * 1.3, hh / 4, 3) + (frame - 4) * .9
                n = soft(u / 6 - frame, (hh + u * .5) / 2.2, 5)
                if depth < foam: c = WHITE if soft(x / 2.2 + frame, y / 2.2, 6) > .34 else S[4]
                elif depth < foam + 1.4: c = S[3]
                else: c = S[1] if depth > 11 and n < .6 else S[3] if n > .68 else S[2]
                if frame >= 7 and soft(x / 3 + frame * 2, y / 1.7, 9) < (.3, .44, .5, .55, .6)[frame - 7]: c = None
            if not c and surf and hh < surf * (.5 + .9 * soft(u / 4 + frame * 1.7, 2, 8)) * min(1, (u - 3) / 6, (79 - u) / 6) and u > 3:
                c = S[3] if hh < 1 and x % 3 else WHITE if soft(x / 2, y / 1.5 + frame, 10) > .4 else S[4]
                if hh < 1.2 and noise(x // 2, 12) < .3: c = None
            if c: p[x, y] = c
    f = Field(w, h); o = (41 * k, h - 33 * k); tips = []
    if 5 <= frame <= 9:          # spray is thrown high where it hits
        n = frame - 5; tips = fan(f, o, 10, (26, 54, 62, 64, 64)[n] * k, math.radians(-158), math.radians(-24), 3, (0, .04, .3, .6, .84)[n], (0, 0, 5, 13, 24)[n] * k, 2.9 - n * .3, 0, thin)
        for j in range((0, 9, 14, 9, 0)[n]):          # and a cloud of foam
            a = TAU * noise(j, 4); q = (6 + n * 3.5) * noise(j, 5) ** .5 * k; f.stamp(o[0] + math.cos(a) * q * 1.3, o[1] + math.sin(a) * q - n * 2 * k, (2.4 - n * .3) * thin * (.6 + .6 * noise(j, 6)), 0, 5, 7)
    if 5 <= frame <= 8:          # the body of the spray: torn towards its edge
        n = frame - 5; far = (24, 46, 52, 54)[n] * k; lift = (0, 0, 3, 9)[n] * k
        for y in range(h):
            for x in range(w):
                dx, dy = x + .5 - o[0], y + .5 - o[1] - lift; r = math.hypot(dx, dy); a = math.atan2(dy, dx)
                if r > far or not -2.9 < a < -.25: continue
                q = r / (far * (.5 + .5 * math.sin((a + 2.9) / 2.65 * math.pi) ** .6)); tear = .62 * soft(a * 5 + 3, r / (9 * k) - frame * .8, 7) + .38 * soft(x / (2.4 * thin), y / (2.4 * thin), 8)
                if q < 1 and q > (0, 0, .28, .5)[n] and tear > .3 + q * .42 + n * .05: f.stamp(x + .5, y + .5, .7, 0, 6, 7)
    paint(p, f, {0: (S[3], S[4], WHITE), 7: (S[4], WHITE, WHITE)})
    im = outlined(tidy(im, 3), S[1]); p = im.load()
    for (x, y), a, j in tips:
        for d in range(1 + (frame > 5) + (frame > 7)):
            q = 3 + d * 5 * k; xx, yy = x + math.cos(a) * q + rnd.uniform(-2, 2), y + math.sin(a) * q * .8 + d * 2 + (frame - 5)
            if 2 < xx < w - 3 and 2 < yy < h - 4 and not p[int(xx), int(yy)][3] and not p[int(xx), int(yy) + 2][3]: drop(p, size, xx, yy, (S[1], S[3], WHITE), (j + d) % 2 == 0 and k > .8)
    return im


@functools.lru_cache(None)
def cliff_parts(size, radius, seed):
    """What does not move: the bay, and for every pixel the nearest rock, how far from its edge it lies, where on it, and how the
    lines of surf run there: they come in from the upper left and bend round the rocks."""
    w, h = size; rng = random.Random(seed); base = shore(w, h, radius, seed, .4)
    rocks = [(x, y, rng.uniform(6, 10) * (1.9 if i < 2 else 1.25 if i < 4 else .8), i, rng.uniform(0, math.pi), rng.uniform(1.25, 1.9)) for i, (x, y) in enumerate(scatter(rng, 8, radius, seed, 40, .78, .4, .1))]; out = []
    for i, cell in enumerate(base):
        if not cell: out.append(None); continue
        u, dx, dy = cell; best = (1e9, 0, 0, 0, 0); push = 0
        for rx, ry, rad, j, turn, long in rocks:
            ex, ey = dx - rx, dy - ry; ca, sa = math.cos(turn), math.sin(turn); ex, ey = (ex * ca + ey * sa) / long, -ex * sa + ey * ca; a = math.atan2(ey, ex)
            edge = rad * (.6 + .5 * soft(a * 1.4 + j * 7, j, seed) + .3 * soft(a * 4.5 + j, j + 50, seed)); far = math.hypot(ex, ey); d = far - edge; push += 9 * math.exp(-max(0, d) / 9)
            if d < best[0]: best = (d, j, a + turn, far / edge, math.atan2(dy - ry, dx - rx))
        x, y = i % w, i // w
        lines = (dx * .78 + dy * .62 + push) / 15 + (soft(x / 21 + 4, y / 15, seed + 4) - .5) * 1.5
        out.append((u, best[0], best[1], best[2], best[3], soft(x / 5.5, y / 4.5, seed + 2), soft(x / 13 + 4, y / 10, seed + 3), lines, math.cos(best[4] + 2.47)))
    return out, rocks


def cliff_web(frame, size=(208, 150), radius=102, seed=21):
    """Surf between dark wet rocks: it comes in from the upper left in torn bands of foam that bend round the rocks, breaks white
    on the side it hits and leaves the lee dark. 0-3 it floods in from the middle and the rocks come up, 4-7 the bands run on
    (loop), 8-9 it drains and the rocks sink."""
    grown, beat, fade = stage(frame, 4, 4); w, h = size; parts, rocks = cliff_parts(size, radius, seed); im, p = blank(w, h); S, R = SEA, ROCK
    ph = (beat if beat is not None else frame) / 4; reach = grown ** .8 if grown < 1 else 9; rock_u = {}
    for rx, ry, rad, j, _, _ in rocks: rock_u[j] = math.hypot(rx, ry) / (radius * lobed(math.atan2(ry, rx), seed, .4))
    for i, cell in enumerate(parts):
        if not cell: continue
        u, d, j, a, q, fine, hole, lines, hit = cell; x, y = i % w, i // w; c = None
        up = rock_u[j] < min(1, reach) - .06; low = (0, 2.5, 5.5)[fade] + (2.5 if grown < 1 and rock_u[j] > reach - .3 else 0)
        if up and d < -low:          # the rock: faces round a ragged top
            face = int((a + math.pi) / TAU * 6 + j * 1.7) % 6; mid = ((face + .5 - j * 1.7) / 6) * TAU - math.pi; lit = math.cos(mid + 2.2)
            if d > -low - 1.3: c = R[0]
            elif q < .5 + .14 * math.sin(a * 3 + j) + (fine - .5) * .3: c = R[5] if fine > .7 else R[4] if fine > .34 else R[3]
            else: c = R[4] if lit > .45 else R[1] if lit < -.5 else R[2] if lit < 0 else R[3]
            if fade and c != R[0]: c = R[1] if c in (R[1], R[2]) else R[2]
        elif u <= min(1, reach) and hole < .7 + (1 - u) * .6 - fade * .13:
            edge_u = min(1 - u, (.7 + (1 - u) * .6 - fade * .13 - hole) * 1.1); dd = d + low if up else 99
            band = frac(lines - ph); breaks = (1.2 + 5.5 * max(0, hit) ** .7 + 2.5 * fine) * (1 if not fade else .5)
            if up and dd < breaks and (hit > -.25 or fine > .62) and fade < 2: c = WHITE if fine > .3 or dd < 1.5 else S[4]          # it breaks on the side it hits
            elif up and dd < 2.2 and fade < 2: c = S[0]          # the lee is dark and wet
            elif edge_u < .04: c = S[1] if fade < 2 else veil(S[1], 170)
            elif fade == 2: c = veil(S[2], 110) if fine > .45 else None
            elif band < .3 and fine > .36 + (.1 if fade else 0) and hole > .2:          # bands of foam, torn
                c = (WHITE if band < .13 and fine > .46 else S[4]) if not fade else veil(S[4], 170)
            elif band < .42 and fine > .5 and not fade: c = veil(S[3], 170)
            elif edge_u < .1: c = veil(S[3], 150)
            else: c = veil(S[1], 170) if hole < .36 or band > .8 else veil(S[2], 170 if not fade else 110)
            if grown < 1 and u > reach - .09 and c and c[3] != 255: c = WHITE if fine > .45 else S[4]
        if c: p[x, y] = c
    return im if fade == 2 else tidy(im, 3)


def spray_drop(frame):
    """A drop of spray with two small ones that turn round it."""
    im, p = blank(14, 14); a = TAU * frame / 4
    for y in range(14):
        for x in range(14):
            dx, dy = x + .5 - 7, y + .5 - 7
            if math.hypot(dx, dy) < 3.1: p[x, y] = WHITE if dx + dy < .5 else SEA[4] if dx + dy < 3 else SEA[3]
    for j in range(2):
        b = a + math.pi * j + .5; x, y = int(7 + math.cos(b) * 5.2), int(7 + math.sin(b) * 4.6); p[x, y] = WHITE; p[x + (1 if x < 12 else -1), y] = SEA[4]
    return outlined(im, SEA[2])


def pictures():
    """name: (cells, directions, pictures per second, loops, varied)"""
    return {
        "mud_wave": ([mud_wave(i) for i in range(6)], 1, 13, True), "mud_trail": ([mud_trail(i) for i in range(8)], 1, 8), "mud_hit": ([mud_hit(i) for i in range(5)], 1, 15),
        "mangrove": ([mangrove(i) for i in range(12)], 1, 11), "mangrove_web": ([mangrove_web(i) for i in range(10)], 1, 10), "water_drop_leaf": ([water_drop_leaf(i) for i in range(4)], 1, 9, True),
        "swamp_geyser": ([swamp_geyser(i) for i in range(11)], 1, 13), "swamp_web": ([swamp_web(i) for i in range(10)], 1, 9), "swamp_gas": ([swamp_gas(i) for i in range(4)], 1, 8, True),
        "cliff_crash": ([cliff_crash(i) for i in range(12)], 1, 12), "cliff_web": ([cliff_web(i) for i in range(10)], 1, 11), "spray_drop": ([spray_drop(i) for i in range(4)], 1, 10, True),
    }


def icons():
    """For cards and lists, at most 48 pixels wide and high: the front of mud, the mangrove, the geyser, the rock in the spray."""
    return {"GROUND+WATER": cropped(bare(mud_wave(1, .53))), "GRASS+WATER": cropped(bare(mangrove(7, .62))), "GROUND+POISON": cropped(outlined(bare(swamp_geyser(6, .6)), VIOLET[1])), "ROCK+WATER": cropped(bare(cliff_crash(6, .54)))}
