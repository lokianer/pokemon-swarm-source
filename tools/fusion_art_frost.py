"""More pictures of fused attacks for fusion_art.py: frostburn, permafrost, the falling glacier and the deathly cold.

All of them are drawn by this file, nothing comes from the games. The flame is two strands wound round each other, the tusks are
strands that get thin towards their tips, the tower of ice is cut into blocks that tip over, the grounds are floes along a curved
line, slabs with ice between them, a crater and a sheet of black ice with faces below it."""
import functools, math, pathlib, random, sys
from PIL import Image, ImageDraw

sys.dont_write_bytecode = True
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from fusion_art import lerp, noise, outlined, ramp, smooth
from fusion_art_tree import Field, put, tidy
from fusion_art_tree import spark as star
from fusion_art_spirits import soft, stroke, veil
from fusion_art_glow import around, clamp, loopy
from fusion_art_shade import stage
from fusion_art_depth import plates

TAU = math.tau
NONE = (0, 0, 0, 0)
WHITE = (255, 255, 255, 255)
FLAT = .72           # the ground is seen from above at an angle: this much as high as wide
# From the line around it to the light.
ICE = ramp("0c2a6c 1c5cc0 3c98e8 84d0f8 d0f4ff ffffff")
COLD = ramp("101c70 1c48c8 3090f0 70d0ff c0f4ff ffffff")
FIRE = ramp("5a0c08 b02410 f05a18 ffa030 ffe070 fffbe0")
SOIL = ramp("24140e 46281a 6a4026 8e5c38 b48458 d8b488")
IVORY = ramp("40282c 9c7c5c dcc49c f8ecd0 fffdf4")
ROCK = ramp("1c1820 3c3440 5c5464 847c8c b0acb8")
SNOW = ramp("6484b8 a8c4e8 e0f0ff ffffff")
SOUL = ramp("140a3c 3a2a9c 6a5ce0 a4a8ff dceaff ffffff")
NIGHT = ramp("06041a 100c30 1c1850 34308a 6460c8")
FERN = ramp("0c3c34 1c7c58 58c088")
BONE = ramp("5c6c94 c8d4e8 f4f8ff")
STEAM = ((255, 255, 255, 255), (214, 232, 248, 170), (128, 160, 206, 170))
POWDER = ((255, 255, 255, 255), (200, 222, 246, 255), (104, 136, 190, 255))
MIST = ((226, 222, 255, 170), (160, 150, 226, 170), (92, 80, 170, 110))
CHAR = ((26, 12, 14, 255), (58, 24, 20, 170))


def blank(w, h): im = Image.new("RGBA", (w, h)); return im, im.load()
def solid(im): return im.point([*range(256)] * 3 + [255 if a else 0 for a in range(256)])
def cropped(im): return im.crop(im.getbbox())
def spark(p, size, x, y, big, soft_):
    """A point of light, never a pixel on its own."""
    if big: star(p, size, x, y, True, soft_)
    else: put(p, size, x, y + 1, soft_, True); put(p, size, x, y, WHITE, True)


def fbm(x, y, seed): return soft(x, y, seed) * .65 + soft(x * 2.1 + 3, y * 2.1 + 5, seed + 7) * .35


def rimmed(im, pick):
    """A line around it whose colour depends on what it lies next to."""
    w, h = im.size; a = im.load(); out = im.copy(); b = out.load()
    for y in range(h):
        for x in range(w):
            if a[x, y][3]: continue
            for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                if 0 <= x + i < w and 0 <= y + j < h and a[x + i, y + j][3] == 255: b[x, y] = pick(a[x + i, y + j]); break
    return out


def puffs(p, size, circles, tones, seed=0, cut=0.0, force=True):
    """Steam, snow powder or mist made of a few large round forms. tones: light, body, edge."""
    w, h = size
    if not circles: return
    x0 = max(0, int(min(c[0] - c[2] for c in circles))); x1 = min(w, int(max(c[0] + c[2] for c in circles)) + 2)
    y0 = max(0, int(min(c[1] - c[2] for c in circles))); y1 = min(h, int(max(c[1] + c[2] for c in circles)) + 2)
    for y in range(y0, y1):
        for x in range(x0, x1):
            best = 0; lit = 0
            for cx, cy, r in circles:
                dx, dy = x + .5 - cx, y + .5 - cy; d = math.hypot(dx, dy)
                if r - d > best: best = r - d; lit = -(dx + dy * 1.3) / r
            if best <= 0 or (cut and soft(x / 3.5, y / 3.5, seed) < cut): continue
            put(p, size, x, y, tones[2] if best < 1.3 else tones[0] if lit > .25 else tones[1], force)


def shatter(im, cx, cy, step, seed, cell=7, out=4.0, fall=0.0, lose=0.0):
    """Breaks a picture into pieces that fly away from a point."""
    w, h = im.size; src = im.load(); made, p = blank(w, h)
    for y in range(h):
        for x in range(w):
            c = src[x, y]
            if not c[3]: continue
            gx = (x + int(soft(x / 5, y / 5, seed) * 6)) // cell; gy = (y + int(soft(x / 5, y / 5, seed + 1) * 6)) // cell
            if noise(gx, gy, seed + 2) < lose: continue
            a = math.atan2((gy + .5) * cell - cy, (gx + .5) * cell - cx); far = out * step * (.5 + noise(gx, gy, seed + 3))
            u, v = x + round(math.cos(a) * far), y + round(math.sin(a) * far + fall * step * step * (.6 + .8 * noise(gx, gy, seed + 4)))
            if 0 <= u < w and 0 <= v < h: p[u, v] = c
    return made


def shard(pen, x, y, a, long, wide, tones=ICE):
    """A splinter of ice that points along a."""
    c, s = math.cos(a), math.sin(a); tip = (x + c * long, y + s * long); back = (x - c * long * .5, y - s * long * .5)
    pen.polygon([tip, (x - s * wide, y + c * wide), back, (x + s * wide, y - c * wide)], fill=tones[0])
    pen.polygon([tip, (x - s * wide * .6, y + c * wide * .6), back], fill=tones[2]); pen.polygon([tip, (x + s * wide * .6, y - c * wide * .6), back], fill=tones[4])


# Frostburn ------------------------------------------------------------------------------------------------------------------------
def frostfire(frame, k=1.0):
    """One flame of two strands wound round each other: fire of ice and fire. The winding climbs, after six pictures it is back."""
    w, h = round(48 * k), round(60 * k); im, p = blank(w, h); bx, by, high = w / 2, h - 1.5, 55 * k; turn = TAU * frame / 6
    for y in range(h):
        s = (by - (y + .5)) / high
        if not 0 <= s <= 1: continue
        env = 14.5 * k * (1 - s) ** .7 * min(1, .5 + s * 3.4); ph = TAU * 1.2 * s - turn; swing = env * .5 * math.sin(ph); front = math.cos(ph) > 0
        lick = 1 + .22 * math.sin(TAU * 2.6 * s - turn * 2); r = max(.9, env * .62 * lick * (1 - .25 * s))
        for x in range(w):
            rag = (loopy(x / (3.2 * k), y / (5 * k) + frame, 3, 0, 6) - .5) * (.55 + .5 * s)
            da = abs(x + .5 - bx - swing) / r + rag; db = abs(x + .5 - bx + swing) / r + rag
            for d, tones in ((da, COLD), (db, FIRE)) if front else ((db, FIRE), (da, COLD)):
                if d < 1: p[x, y] = tones[5] if d < .2 else tones[4] if d < .42 else tones[3] if d < .64 else tones[2] if d < .84 else tones[1]; break
    tidy(im, 3)
    for i in range(3):          # what flies up: glints of ice on one side, embers on the other
        s = ((i * .37 + frame / 6) % 1); x = bx + (-1, 1)[i % 2] * (4 + 5 * noise(i, 4)) * k + 2 * math.sin(s * 9 + i); y = by - high * (.55 + .5 * s)
        if y < 2 or s > .85: continue
        if i % 2 == 0: spark(p, (w, h), int(x), int(y), s < .5, COLD[3])
        else:
            for j in range(2): put(p, (w, h), int(x), int(y) + j, FIRE[4 - j], True)
    return rimmed(im, lambda c: COLD[0] if c[2] > c[0] else FIRE[0])


def frostfire_hit(frame):
    """Steam and shards where ice and fire meet."""
    side = 38; im, p = blank(side, side); pen = ImageDraw.Draw(im); m = side / 2; far = (4, 9, 13, 15.5, 17)[frame]
    for i in range(7):
        a = TAU * i / 7 + .4; long = (5, 6, 5, 4, 3)[frame] * (.7 + .6 * noise(i, 2)); x, y = m + math.cos(a) * far * (.75 + .3 * noise(i, 3)), m + math.sin(a) * far * (.75 + .3 * noise(i, 3))
        if i % 2 == 0: shard(pen, x, y, a, long, long * .36)
        elif frame < 4: pen.line([x - math.cos(a) * long, y - math.sin(a) * long, x, y], fill=FIRE[2], width=2); pen.line([x - math.cos(a) * long * .4, y - math.sin(a) * long * .4, x, y], fill=FIRE[4], width=1)
    circles = [(m + math.cos(a) * far * q, m + math.sin(a) * far * q * .9 - frame, r) for a, q, r in ((TAU * (i + .5) / 6 + frame * .2, (.25, .5, .55, .62, .7)[frame], (4.5, 6, 6.5, 5.5, 4)[frame] * (.75 + .5 * noise(i, 6))) for i in range(6))]
    puffs(p, (side, side), circles, STEAM, 5 + frame, (0, 0, .3, .42, .52)[frame])
    if frame < 2:
        for y in range(side):
            for x in range(side):
                dx, dy = abs(x + .5 - m), abs(y + .5 - m); reach = (9, 6)[frame] - max(dx, dy) - min(dx, dy) * 2.6
                if reach > 0: p[x, y] = WHITE if reach > 1.6 else COLD[4]
    return im


SPLIT_ICE, SPLIT_VEIN, SPLIT_CHAR, SPLIT_STEAM = 1, 2, 3, 4


@functools.lru_cache(None)
def split_parts(size, radius, seed):
    """Ground on both sides of a curved line: floes of ice in bands along it on one side, veins of embers on the other."""
    w, h = size; mx, my = w / 2, h / 2; n = w * h; kind, val, far, tint, line = [0] * n, [0.0] * n, [0.0] * n, [0] * n, [0.0] * n
    for y in range(h):
        for x in range(w):
            gx, gy = x + .5 - mx, (y + .5 - my) / FLAT; r = math.hypot(gx, gy); a = math.atan2(gy, gx); i = y * w + x
            edge = radius * (.74 + .26 * around(a, 7, seed)) - 5 * soft(x / 4, y / 4, seed + 9)
            if r > edge: continue
            q = gx - radius * .46 * math.sin(math.pi * gy / radius) - (soft(gy / 15, 2, seed) - .5) * 9; far[i] = r; line[i] = q
            gap = 4.5 + 3 * soft(gy / 9, 7, seed)
            if abs(q) < gap: kind[i] = SPLIT_STEAM; continue
            side = q < 0; d = abs(q) - gap; bw, cw = (17, 25) if side else (15, 21)
            b = (d + (soft(gx / 21, gy / 21, seed + 1) - .5) * 15) / bw + .25; band = math.floor(b); fb = b - band
            al = (gy + band * 13 + (soft(gx / 25, gy / 25, seed + 2) - .5) * 20) / (cw + 5 * (band % 2)); cell = math.floor(al); fa = al - cell
            if noise(band, cell, seed + side) < clamp((r / edge - .5) * 1.3): continue
            cd = min(min(fb, 1 - fb) * bw, min(fa, 1 - fa) * cw, (edge - r) * .7, d * .9 + .8)
            if cd < 1.3: continue
            kind[i] = SPLIT_ICE if side else SPLIT_CHAR; val[i] = cd; tint[i] = int(noise(band, cell, seed + 3) * 3)
    return kind, val, far, tint, line


def frostfire_web(frame, size=(200, 144), radius=98, seed=5):
    """0 to 3 it spreads from the middle, 4 to 7 a glow runs outwards and the steam drifts, 8 and 9 it goes."""
    grown, beat, fade = stage(frame, 4, 4); w, h = size; kind, val, far, tint, line = split_parts(size, radius, seed); im, p = blank(w, h)
    front = radius * 1.06 * grown if grown <= 1 else 1e9; pulse = radius * (.2, .45, .7, .96)[beat] if beat is not None else None; band = radius * .22
    for y in range(h):
        for x in range(w):
            i = y * w + x; k = kind[i]
            if not k or k == SPLIT_STEAM: continue
            r = far[i] + 7 * soft(x / 5, y / 5, seed + 11)
            if r > front: continue
            hot = (grown <= 1 and r > front - 10) or (pulse is not None and pulse - band < far[i] <= pulse); v = val[i]
            if v < 1.3 + fade * 1.5: continue
            up = val[max(0, i - w - 1)] < v - .5 and v < 4.2 + fade * 1.5; down = val[min(w * h - 1, i + w + 1)] < v - .5 and v < 3.6 + fade * 1.5; rim = v < 2.3 + fade * 1.5
            if k == SPLIT_ICE:
                c = ICE[1] if rim else ICE[5] if up else ICE[2] if down else (ICE[3], ICE[4], ICE[4])[tint[i]]
                if not rim and not up and abs(fbm(x / 7, y / 5, seed + 13) - .5) < .022: c = ICE[5] if hot else ICE[2]          # hairline cracks
                if hot and not rim and not down: c = ICE[5] if c == ICE[4] or up else ICE[4]
                if fade: c = veil(ICE[3] if c in (ICE[4], ICE[5]) else ICE[1], 170)
            else:          # coals: black inside, glowing at their edges
                glow = v < 3.5 + fade * 1.5 + (1.2 if hot else 0)
                c = FIRE[0] if rim else (FIRE[4] if up or hot else FIRE[3]) if glow and not down else FIRE[2] if glow else FIRE[1] if tint[i] == 0 or abs(fbm(x / 5, y / 4, seed + 14) - .5) < .03 else CHAR[0]
                if hot and c == FIRE[4] and up: c = FIRE[5]
                if fade: c = CHAR[0] if rim or not glow else FIRE[1] if fade == 1 else FIRE[0]
            p[x, y] = c
    tidy(im, 3)
    for j in range(46):          # embers that glow in turn
        a = TAU * noise(j, 1) ; r = radius * (.15 + .75 * noise(j, 2)); x, y = int(w / 2 + math.cos(a) * r), int(h / 2 + math.sin(a) * r * FLAT)
        if not (0 <= x < w - 1 and 0 < y < h) or r > front - 6 or fade == 2: continue
        i = y * w + x
        if kind[i] == SPLIT_ICE and (j + frame) % 4 == 0 and not fade: spark(p, size, x, y, j % 2 == 0, ICE[3])
    drift = beat if beat is not None else frame
    for y in range(3, h):          # steam along the line, it rises a little
        for x in range(w):
            i = y * w + x; q = line[i]
            if kind[i] == 0 and far[i] == 0 or abs(q) > 17 or far[i] + 4 > front: continue
            v = loopy(x / 6 + drift * .5, y / 6 + drift, seed + 20, 0, 4) - abs(q) / 17 * .4 - (.0, .1, .2)[fade] - .25 * clamp(far[i] / radius - .7, 0, 1)
            if v > .3: put(p, size, x, y - 3, STEAM[0] if v > .52 else STEAM[1] if v > .37 else STEAM[2], v > .37)
    return im


# Permafrost -----------------------------------------------------------------------------------------------------------------------
def mound(p, size, cx, base, wide, high, seed, top=ICE[4]):
    """A heap of frozen earth with a ragged foot."""
    for x in range(int(cx - wide), int(cx + wide) + 1):
        u = (x + .5 - cx) / wide
        if abs(u) >= 1: continue
        hx = round(high * (1 - u * u) ** .55 * (.55 + .7 * soft(x / 2.6, seed, seed)))
        if hx < 1: continue
        for j in range(hx + 1):
            y = base - j
            if j == 0 and noise(x // 2, seed, 3) < .4: continue
            c = SOIL[0] if j == hx else top if j == hx - 1 and hx > 2 and noise(x // 2, 5, seed) < .7 else SOIL[4] if j >= hx - 2 and hx > 3 else SOIL[1] if j <= 1 or noise(x // 2, j // 2, seed) < .3 else SOIL[2] if u > .1 else SOIL[3]
            put(p, size, x, y, c, True)
        put(p, size, x, base - hx, SOIL[0], True)


def clod(p, size, x, y, icy=False):
    x, y = int(x), int(y)
    for i, j, c in ((0, 0, 3), (1, 0, 2), (0, 1, 2), (1, 1, 1), (-1, 0, 0), (2, 0, 0), (-1, 1, 0), (2, 1, 0), (0, -1, 0), (1, -1, 0), (0, 2, 0), (1, 2, 0)): put(p, size, x + i, y + j, (ICE if icy else SOIL)[c + (1 if icy and c else 0)], True)


def tusks(frame, k=1.0):
    """A pair of tusks breaks out of the ground, stands and crumbles."""
    w, h = round(52 * k), round(68 * k); size = (w, h); rise = (46, 27, 10, -2, 0, 0, 0, 0, 0, 0, 0)[frame]; base = h - 1
    def at(x, y): return (x * k, (y + rise) * k)
    f = Field(w, h)
    stroke(f, [at(18, 72), at(9.5, 54), at(6.5, 35), at(11.5, 18), at(22, 8.5)], [5 * k, 4.7 * k, 3.9 * k, 2.6 * k, .55 * k], 1, 1)
    stroke(f, [at(35, 72), at(45, 54), at(47, 32), at(41, 15.5), at(30.5, 4.5)], [5.4 * k, 5 * k, 4.2 * k, 2.8 * k, .55 * k], 2, 2)
    im, p = blank(w, h); glint = 22 + 26 * (frame - 5) if 5 <= frame < 8 else None
    for y in range(base - 1):
        for x in range(w):
            i = y * w + x; d = f.d[i]
            if d > 1: continue
            if d > 0: p[x, y] = IVORY[0]; continue
            rr = f.r[i]; t = f.t[i]; inside = d + rr; lit = f.d[max(0, i - w - 1)] > 0 or f.d[max(0, i - w)] > .4; dark = f.d[min(w * h - 1, i + w + 1)] > 0 and rr > 1.4
            c = IVORY[4] if lit and rr > 1.2 else IVORY[1] if dark else IVORY[3] if inside <= rr - 1.5 * k else IVORY[2]
            if not lit and int(t / 6.5) % 2 == 0 and rr > 1.6 and inside > rr - 2.6 * k and c != IVORY[4]: c = IVORY[1] if c == IVORY[2] else IVORY[2]          # rings of growth
            if t > 70 - 10 * noise(x // 2, y // 2, 3): c = ICE[5] if lit or t > 95 else ICE[2] if dark else ICE[4] if inside <= rr - 1 else ICE[3]          # the tips are frozen
            elif lit and t > 34 and noise(x // 2, y, 8) < .6: c = ICE[4]          # rime on the side of the light
            if glint is not None and abs(t - glint) < 3.2 and lit: c = WHITE
            if frame == 3 and (lit or inside <= rr - 1.5): c = WHITE
            if frame == 8 and abs(fbm(x / 6, y / 7, 9) - .5) < .028: c = IVORY[0]
            p[x, y] = c
    cx = w / 2
    if frame >= 9: im = shatter(im, cx, h * .45, frame - 8, 6, round(8 * max(k, .6)), 2.4, 5.0, (.25, .62)[frame - 9]); p = im.load()
    if frame >= 9: im = tidy(im, 3); p = im.load()
    for x in range(w):
        for y in range(base - 1, h): p[x, y] = NONE
    mound(p, size, cx - 8 * k, base, 12 * k, (3, 6, 10, 13, 11, 11, 11, 11, 10, 8, 6)[frame] * k, 3); mound(p, size, cx + 9 * k, base, 13 * k, (3, 7, 11, 14, 12, 12, 12, 12, 11, 9, 6)[frame] * k, 8)
    mound(p, size, cx, base, 7 * k, (4, 6, 6, 6, 5, 5, 5, 5, 5, 6, 6)[frame] * k, 5, SOIL[4])
    for j in range((7, 8, 8, 9, 6, 0, 0, 0, 0, 4, 3)[frame]):          # earth and ice fly
        a = -math.pi / 2 + (j - 3.5) * .36 + .5 * (noise(j, 5) - .5); t = (.25, .5, .75, 1, 1.3, 0, 0, 0, 0, .5, .8)[frame] * (.35 + .9 * noise(j, 6)); far = 30 * k * t
        clod(p, size, cx + math.cos(a) * far * 1.25, base - 6 * k + math.sin(a) * far + 15 * k * t * t, j % 3 == 0)
    if frame in (3, 4):
        for j in range(5): spark(p, size, int(cx + (j - 2) * 9 * k), int(base - 14 * k - 9 * k * noise(j, frame)), j % 2 == 0, ICE[3])
    return im


@functools.lru_cache(None)
def slab_parts(size, seed):
    w, h = size; mids, which, gap = plates(w, h, 19, 27, (86, 86), seed, FLAT, 7.0); rng = random.Random(seed)
    tilt = [(rng.uniform(0, TAU), rng.uniform(.5, 1), math.hypot(x, y)) for x, y in mids]
    clear = []
    for j in sorted(range(len(mids)), key=lambda j: abs(tilt[j][2] - 44)):
        if len(clear) < 3 and all(math.hypot(mids[j][0] - mids[c][0], mids[j][1] - mids[c][1]) > 58 for c in clear): clear.append(j)          # windows of clear ice with something frozen in
    return mids, which, gap, tilt, clear


def frond(pen, x, y, a, long):
    """A fern frozen into the ice."""
    c, s = math.cos(a), math.sin(a); line = [(x + c * long * u - s * 2 * math.sin(u * 2.5), y + (s * long * u + c * 2 * math.sin(u * 2.5)) * FLAT) for u in (0, .25, .5, .75, 1)]
    for n, (px, py) in enumerate(line[:-1]):
        leaf = long * .34 * (1 - n * .2)
        for sd in (-1, 1): pen.line([px, py, px + c * leaf * .5 - s * sd * leaf, py + (s * leaf * .5 + c * sd * leaf) * FLAT], fill=FERN[1], width=1)
    pen.line(line, fill=FERN[2], width=1)


def bone(pen, x, y, a, long):
    c, s = math.cos(a) * long / 2, math.sin(a) * long / 2 * FLAT
    for line, wide in ((BONE[0], 4), (BONE[1], 2)):
        pen.line([x - c, y - s, x + c, y + s], fill=line, width=wide)
        for sd in (-1, 1):
            for off in (-1.5, 1.5): r = wide * .45 + .6; ex, ey = x + sd * c - s * off * .6, y + sd * s + c * off * .4; pen.ellipse([ex - r, ey - r, ex + r, ey + r], fill=line)
    pen.line([x - c * .7, y - s * .7 - .5, x + c * .7, y + s * .7 - .5], fill=BONE[2], width=1)


def permafrost_web(frame, size=(208, 150), seed=12):
    """Frozen earth in big tilted slabs, blue ice between them. 0 to 4 the slabs break up from the middle, 5 to 7 the ice glows, 8 and 9 it sinks."""
    grown, beat, fade = stage(frame, 5, 3); w, h = size; mids, which, gap, tilt, clear = slab_parts(size, seed); im, p = blank(w, h); mx, my = w / 2, h / 2
    front = 104 * grown if grown <= 1 else 1e9; pulse = (26, 56, 88)[beat] if beat is not None else None; n = w * h
    kind = [0] * n          # 1 slab, 2 ice between, 3 clear ice
    for y in range(h):
        for x in range(w):
            i = y * w + x; j = which[i]; sx, sy = mids[j]; gx, gy = x + .5 - mx, (y + .5 - my) / FLAT; own = math.hypot(gx - sx, gy - sy); r = tilt[j][2]
            if r > front or (fade == 2 and r > 74): continue
            reach = 21 + 9 * soft(x / 9, y / 9, seed + 2) - (6 if r > 70 else 0) - fade * 2
            between_ = gap[i] < 2.1 + 1.2 * soft(x / 8, y / 8, seed + 3) + fade * 1.6 or own > reach
            if own > reach + 2.5 or (between_ and (fade == 2 or math.hypot(gx, gy) > 58 + 16 * soft(x / 12, y / 12, seed + 4))): continue          # the outer slabs lie apart
            kind[i] = 2 if between_ else 3 if j in clear else 1
    for y in range(h):
        for x in range(w):
            i = y * w + x; k = kind[i]
            if not k: continue
            j = which[i]; sx, sy = mids[j]; gx, gy = x + .5 - mx, (y + .5 - my) / FLAT; a, steep, r = tilt[j]; fresh = grown <= 1 and r > front - 24
            above = kind[i - w] if y else 0; below = kind[i + w] if y < h - 1 else 0; below2 = kind[i + 2 * w] if y < h - 2 else 0; left = kind[i - 1] if x else 0; right = kind[i + 1] if x < w - 1 else 0
            if k == 2:
                hot = pulse is not None and abs(math.hypot(gx, gy) - pulse) < 15; edge = not (above and below and left and right)
                c = ICE[0] if edge else ICE[5] if hot and gap[i] < 1.2 else ICE[4] if hot or (fresh and gap[i] < 1.4) else ICE[3] if gap[i] < 1.1 else ICE[2] if above == 2 else ICE[1]
                if fade and not edge: c = veil(ICE[2], 170)
            elif k == 3:
                c = ICE[0] if not (above and left and right and below) else ICE[5] if above != 3 else ICE[1] if below != 3 else ICE[4] if soft(x / 7, y / 2.6, seed + j) > .72 else ICE[3] if soft(x / 6, y / 4, seed + j + 1) > .5 else ICE[2]
                if fade == 2 and c != ICE[0]: c = veil(c, 170)
            else:
                high = ((gx - sx) * math.cos(a) + (gy - sy) * math.sin(a)) / 22 * steep + (soft(x / 5, y / 5, seed + 5) - .5) * .5
                c = SOIL[0] if below != 1 else SOIL[1] if below2 != 1 else ICE[1] if not (above and left and right) else ICE[4] if above != 1 else ICE[5] if left != 1 and high > 0 else SOIL[5] if high > .5 else SOIL[4] if high > .1 else SOIL[3] if high > -.35 else SOIL[2]
                if c in (SOIL[3], SOIL[4], SOIL[5]) and soft(x / 3.2, y / 2.4, seed + 6) > .7 + .15 * (high < 0): c = ICE[4] if high > .1 else ICE[3]          # rime
                elif c in (SOIL[2], SOIL[3], SOIL[4]) and noise(x // 2, y // 2, j) < .12: c = SOIL[1]
                if fresh and c not in (SOIL[0], SOIL[1], ICE[1]): c = WHITE if c in (ICE[4], ICE[5], SOIL[5]) else ICE[4] if c == SOIL[4] else c
                if fade: c = SOIL[0] if c in (SOIL[0], SOIL[1], ICE[1]) else SOIL[1] if c in (SOIL[2], SOIL[3]) or fade == 2 else SOIL[2]
            p[x, y] = c
    pen = ImageDraw.Draw(im)
    for m, j in enumerate(clear):
        if tilt[j][2] > front - 10 or fade == 2 or kind[int(my + mids[j][1] * FLAT) * w + int(mx + mids[j][0])] != 3: continue
        x, y = mx + mids[j][0], my + mids[j][1] * FLAT
        if m % 2: frond(pen, x - 6, y + 1, -.5 + m, 13)
        else: bone(pen, x, y, .4 + m * 1.1, 12)
    if not fade:
        for j in range(30):
            a = TAU * noise(j, 31); r = 12 + 76 * noise(j, 32); x, y = int(mx + math.cos(a) * r), int(my + math.sin(a) * r * FLAT)
            if r < front - 8 and kind[y * w + x] == 2 and (pulse is not None and abs(r - pulse) < 15 or (j + frame) % 5 == 0): spark(p, size, x, y - 1, pulse is not None and j % 2 == 0, ICE[3])
    return im


# Glacier fall ---------------------------------------------------------------------------------------------------------------------
def along(points, y):
    """x of a line through points (y, x) at the height y."""
    for (y0, x0), (y1, x1) in zip(points, points[1:]):
        if y <= y1: return lerp(x0, x1, clamp((y - y0) / (y1 - y0)))
    return points[-1][1]


PEAKS = ((23.5, 17, 2.1), (33, 4.5, 2.9), (42.5, 21, 1.9))          # x, y, how steep
LEFT = ((12, 22), (30, 19.5), (31, 15.5), (52, 17), (53, 12.5), (81, 15))
RIGHT = ((18, 43), (25, 47.5), (39, 51), (44, 44.5), (60, 46.5), (61, 49.5), (81, 47))          # it hangs over on this side
STONES = ((22.5, 44, 5), (40, 31, 5.6), (33, 64, 6.2), (44, 71, 3.6))
DEEP = (6, 16, 56, 255)


def serac_tone(X, Y, lean=0.0, seed=3):
    """A jagged tower of glacier ice in a room of 64 x 84: three peaks, one side hangs over, crevasses, rocks frozen into it."""
    X -= (Y - 46) * lean
    if not 4 <= Y < 81: return None
    top = min(py + abs(X - px) * steep for px, py, steep in PEAKS) + 1.5 * noise(int(X / 3), seed + 6)
    xl = along(LEFT, Y) + round((noise(int(Y / 7), seed) - .5) * 3); xr = along(RIGHT, Y) + round((noise(int((Y + 4) / 8), seed + 1) - .5) * 3)
    if Y < top or not xl <= X < xr or Y > 80.5 - 9 * abs(((X * .17 + .5) % 2) - 1) - 3 * noise(int(X / 3), seed + 5): return None
    ledge = Y < top + 3.4 or (X < 20.5 and 30.5 <= Y < 33) or (X < 17.5 and 52.5 <= Y < 55) or (X > 47 and 60.5 <= Y < 63)
    if ledge and noise(int(X / 3), int(Y / 20), seed + 7) < .62: return SNOW[3] if Y < top + 1.2 or noise(int(X), seed) < .7 else SNOW[2]          # a thin broken ribbon of snow
    for sx, sy, r in STONES:
        u, v = X - sx, Y - sy; d = (abs(u) + abs(v) * 1.25 + .5 * abs(u - v)) / r
        if d < 1: return ROCK[0] if d > .78 else ROCK[4] if u + v < -r * .25 else ROCK[1] if u + v > r * .3 else ROCK[2 + (noise(int(X), int(Y / 2), seed) < .4)]
    for cx, y0, y1, wide in ((27, 27, 66, 1.7), (40.5, 43, 76, 1.5), (34.5, 10, 30, 1.1)):          # crevasses, deep blue inside
        if y0 < Y < y1:
            d = abs(X - cx - 2.2 * math.sin(Y / 7 + cx)) / (wide * math.sin(math.pi * (Y - y0) / (y1 - y0)) ** .5 + .01)
            if d < 1: return DEEP if d < .55 else ICE[0]
            if d < 1.7 and X > cx: return ICE[5]
    xm = 32 + round((noise(int((Y + 3) / 11), seed + 2) - .5) * 5) + (Y - 40) * .05
    if abs(X - xm) < .7: return ICE[5]
    tone = (5 if X < xl + 2 or (Y < top + 5 and X < 30) else 4) if X < xm else (1 if X > xr - 2.5 or (39 < Y < 46 and X > 43) else 3 if soft(X / 5, Y / 8, seed + 3) > .6 else 2)
    if (Y + (X - 32) * .34 + 3 * soft(X / 6, Y / 6, seed + 4)) % 11 < 1.7: tone = max(1, tone - (2 if tone > 3 else 1))          # the layers of the glacier
    return ICE[tone]


@functools.lru_cache(None)
def serac(k=1.0, falls=True):
    w, h = round(64 * k), round(84 * k); im, p = blank(w, h)
    for y in range(h):
        for x in range(w):
            c = serac_tone((x + .5) / k, (y + .5) / k + (0 if falls else 0), .09 if falls else 0)
            if c: p[x, y] = c
    im = outlined(tidy(im, 3), ICE[0]); p = im.load()
    if falls and k == 1:          # the air it falls through, and what breaks off
        pen = ImageDraw.Draw(im)
        for x, y, long in ((10, 4, 13), (17, 1, 9), (52, 4, 12), (59, 22, 9), (5, 36, 8)): pen.line([x, y, x - .09 * long, y + long], fill=veil(ICE[3], 170), width=1); pen.line([x, y + long * .5, x, y + long], fill=ICE[4], width=1)
        shard(pen, 57, 46, -1.2, 4, 1.6); shard(pen, 8, 58, -1.9, 3.5, 1.5); shard(pen, 50, 5, -1.4, 3, 1.4)
    return im


@functools.lru_cache(None)
def serac_blocks():
    """The tower cut into blocks: picture, middle in the room of the tower, how high it sits, side it tips to."""
    tower = serac(1, False); src = tower.load(); w, h = tower.size; cuts = (4, 26, 42, 56, 69, 82); found = {}
    for y in range(h):
        for x in range(w):
            if not src[x, y][3]: continue
            level = next(n for n in range(5) if y + (x - 32) * (.45, -.5, .4, -.35, 0)[n] < cuts[n + 1] or n == 4)
            side = 0 if level < 2 else (-1 if x < 32 + (y - 60) * (.3 if level % 2 else -.3) else 1)
            found.setdefault((4 - level, side), []).append((x, y))
    blocks = []
    for (level, side), spots in sorted(found.items()):
        x0, x1 = min(x for x, _ in spots), max(x for x, _ in spots); y0, y1 = min(y for _, y in spots), max(y for _, y in spots); im, p = blank(x1 - x0 + 3, y1 - y0 + 3)
        for x, y in spots: p[x - x0 + 1, y - y0 + 1] = src[x, y]
        blocks.append((outlined(im, ICE[0]), (x0 + x1) / 2, (y0 + y1) / 2, level, side or (-1 if level == 3 else 1), y1 - y0))
    return blocks


def serac_slam(frame):
    """The tower after it has hit: it bursts from below, its blocks tip to both sides, powder of snow rolls out."""
    w, h = 84, 92; im, p = blank(w, h); ox, oy = 42 - 32, h - 83; ground = h - 2
    back = [(42 + (j - 2.5) * (5 + frame * 2.3) * (1 if frame < 9 else 1.05), ground - 5 - (3, 6, 8, 9, 9, 8, 7, 6, 5, 4, 3, 2)[frame] * (.6 + .5 * noise(j, 3)), (5, 8, 10, 12, 13, 13, 12.5, 12, 11, 10, 8, 6)[frame] * (.7 + .45 * noise(j, 4))) for j in range(6)]
    puffs(p, (w, h), back, POWDER, 3, (0, 0, 0, 0, 0, .2, .28, .36, .42, .48, .55, .62)[frame])
    release = {0: 0, 1: .8, 2: 1.6, 3: 2.4, 4: 3}; moved = []
    for piece, cx, cy, level, side, tall in serac_blocks():
        t = frame - release[level]; g = clamp(t / 5.4); e = 1 - (1 - g) ** 2; late = max(0, frame - 6)
        if level > 2: drop = sum((13, 13, 14)[l] * .62 * clamp((frame - release[l]) / 2.6) for l in range(3))
        elif level: drop = sum((13, 13, 14)[l] * .62 * clamp((frame - release[l]) / 2.6) for l in range(level))
        else: drop = 0
        x = cx + ox + side * (9 + level * 6) * e + (noise(level, side + 2, 9) - .5) * 3 * e + side * late * (1 + .5 * level); rest = ground - 6 - (level % 2) * 3 + late * (1.3 + .5 * noise(level, side + 2, 4))          # they slide on and sink
        y = min(rest, cy + oy + drop) if t <= 0 else lerp(min(rest, cy + oy + drop), rest, e) - math.sin(math.pi * g) * (2 + level * 2.5)
        angle = -side * (72 + 30 * noise(level, side + 2, 5)) * e; moved.append((y, piece.rotate(angle, Image.NEAREST, expand=True) if abs(angle) > 2 else piece, x, level))
    if frame == 10: moved = [(y, tidy(shatter(pc, pc.width / 2, pc.height / 2, 1, 5, 6, 0, 1.5, .4), 3), x, l) for y, pc, x, l in moved]
    if frame == 11: moved = [(y, tidy(shatter(pc, pc.width / 2, pc.height / 2, 1, 5, 6, 0, 3, .78), 3), x, l) for y, pc, x, l in moved]
    for y, piece, x, level in sorted(moved, key=lambda m: -m[3]): im.alpha_composite(piece, (max(0, min(w - piece.width, round(x - piece.width / 2))), min(h - 1, max(0, round(y - piece.height / 2)))))
    im = im.crop((0, 0, w, h)); p = im.load()
    if frame < 10:          # powder in front of the feet
        fore = [(42 + (j - 1.5) * (7 + frame * 3.2) + 4 * noise(j, 6), ground - 2 - (1, 2, 3, 3, 3, 3, 2, 2, 1, 1)[frame], (4, 6, 7, 8, 8.5, 8, 7.5, 7, 6, 4.5)[frame] * (.7 + .5 * noise(j, 8))) for j in range(4)]
        puffs(p, (w, h), fore, POWDER, 8, (0, 0, .15, .25, .3, .36, .42, .46, .5, .56)[frame])
    pen = ImageDraw.Draw(im)
    for j in range((8, 9, 8, 6, 4, 0, 0, 0, 0, 0, 0, 0)[frame]):          # splinters fly from where it hit
        a = -math.pi / 2 + (j - 3.5) * .4; far = (8, 17, 25, 31, 36)[frame] * (.7 + .5 * noise(j, 11)); shard(pen, 42 + math.cos(a) * far * 1.3, ground - 5 + math.sin(a) * far + frame * frame * .9, a, 4.5 - frame * .5, 1.7)
    if frame == 0:
        for x in range(w):
            for y in range(ground - 12, ground + 1):
                dx, dy = abs(x + .5 - 42), abs(y + .5 - ground + 3); reach = 22 - dx - dy * 4.5
                if reach > 0: p[x, y] = WHITE if reach > 5 else ICE[4]
    for x in range(w):          # a ragged foot
        if noise(x // 2, 77) < .45: p[x, h - 1] = NONE
    return im


def serac_web(frame, size=(110, 78), seed=7):
    """One crater in the ice with long uneven cracks running out of it and rubble at its rim. 0 to 2 it is struck, 3 to 5 it lies there, 6 to 8 it goes."""
    w, h = size; im, p = blank(w, h); mx, my = w / 2, h / 2; g = (.55, .82, 1)[frame] if frame < 3 else 1; fade = max(0, frame - 5)
    cracks = [(TAU * (j + .8 * noise(j, seed)) / 7, 8 + 26 * noise(j, seed + 4) ** 1.5 + (10 if j % 3 == 0 else 0)) for j in range(7)]
    for y in range(h):
        for x in range(w):
            gx, gy = (x + .5 - mx) / g, (y + .5 - my) / FLAT / g; r = math.hypot(gx, gy); a = math.atan2(gy, gx); rim = 21 * (.72 + .56 * around(a, 5, seed)) + 2.5 * soft(x / 4, y / 4, seed); c = None; q = r / rim
            off = 9; reach = 0
            for j, (ca, long) in enumerate(cracks):
                da = (a - ca - .22 * math.sin(r / 6 + j * 2) - .3 * (soft(r / 7, j, seed) - .5) + math.pi) % TAU - math.pi
                if abs(da) < .6 and r < rim + long - fade * 6 and abs(da) * r < off: off = abs(da) * r; reach = (rim + long - r) / (rim + long)
            wide = .35 + 2.4 * reach if q >= 1 else 1.3
            if q < 1 - fade * .28:          # the hollow: its far wall in the shade, its near wall in the light
                wall = gy / rim
                c = (WHITE if frame < 2 else ICE[4]) if off < .8 and r > 2 and not fade else DEEP if q < .42 + .2 * soft(x / 5, y / 5, seed + 2) else ICE[0] if wall < -.2 or q < .7 else ICE[2] if wall > .45 and q > .84 else ICE[1]
                if q > .93 - fade * .28: c = ICE[0] if wall < .3 else ICE[3]
                if fade: c = veil(c, 170)
            elif off < wide: c = (ICE[4] if frame < 2 else ICE[3]) if off < wide - 1 and frame < 5 else ICE[1]
            else:          # blocks thrown up at its rim, not a closed ring
                turn = a / TAU * 11 + 40 + 2.2 * soft(r / 5, 1, seed); seg = int(turn); out = rim + 3 + 6 * noise(seg, seed)
                if noise(seg, seed + 2) < .62 - fade * .25 and r < out and abs((turn % 1) - .5) < .2 + .22 * noise(seg, seed + 3):
                    light = -(math.cos(a) + math.sin(a) * 1.2); deep = min(r - rim, out - r, (.2 + .22 * noise(seg, seed + 3) - abs((turn % 1) - .5)) * r * TAU / 11)
                    c = ICE[0] if deep < 1 else ICE[5] if light > .5 or frame < 2 else ICE[4] if light > -.4 else ICE[3] if light > -1.1 else ICE[2]
            if c: p[x, y] = c
    tidy(im, 3); pen = ImageDraw.Draw(im)
    for j in range(15):          # rubble
        a = TAU * (j + noise(j, 5)) / 15; r = (27 + 17 * noise(j, 6)) * (.5, .82, 1)[min(frame, 2)]; x, y = mx + math.cos(a) * r, my + math.sin(a) * r * FLAT - (7, 4, 0)[min(frame, 2)] * noise(j, 9); s = 2 + 2.6 * noise(j, 7); tones = ROCK if j % 3 == 0 else ICE
        if fade and noise(j, 8) < fade * .34: continue
        if not (s + 2 < x < w - s - 2 and s + 3 < y < h - s - 2): continue
        turn = TAU * noise(j, 10); pts = [(x + math.cos(turn + TAU * n / 5) * (s + 1.2) * (.75 + .5 * noise(j, n, 11)), y + math.sin(turn + TAU * n / 5) * (s + 1.2) * .8 * (.75 + .5 * noise(j, n, 11))) for n in range(5)]
        pen.polygon([(u, v + 1.5) for u, v in pts], fill=tones[0]); pen.polygon(pts, fill=tones[0])
        pen.polygon([(lerp(u, x, .28), lerp(v, y, .28) + .6) for u, v in pts], fill=tones[2 if tones is ICE else 1])
        pen.polygon([(lerp(u, x, .3) - .6, lerp(v, y, .3) - .8) for u, v in pts[2:5]] + [(x, y)], fill=tones[4 if tones is ICE else 3])
    return im


# Deathly cold ---------------------------------------------------------------------------------------------------------------------
def frost_soul(direction, frame, w=40, h=44):
    """A frozen soul that flies in one of eight directions. Its mask always looks at us."""
    a = TAU * direction / 8; c, s = math.cos(a), math.sin(a); im, p = blank(w, h); mx, my = w / 2, h / 2; hx, hy = mx + c * 9.5, my + s * 9.5
    for y in range(h):
        for x in range(w):
            dx, dy = x + .5 - mx, y + .5 - my; u, v = dx * c + dy * s, -dx * s + dy * c; t = (8 - u) / 26
            if not 0 <= t <= 1: continue
            off = v - math.sin(t * 5.6 - frame * TAU / 4) * 3.6 * t; half = 6.4 * (1 - t) ** .75 + .4; d = abs(off) / half
            if d >= 1 or abs(math.sin(off * .95 + t * 2.5 + 1)) < (t - .26) * 1.5: continue          # slits that get wider towards its end
            if noise(int((u + 30) / 2), int((off + 20) / 2), 3) < (t - .45) * .6: continue
            tone = 4 if d < .3 and t < .5 else 3 if d < .5 else 2 if d < .8 else 1
            p[x, y] = SOUL[max(1, tone - (1 if t > .62 else 0))]
    tidy(im, 3)
    for y in range(h):
        for x in range(w):
            dx, dy = x + .5 - hx, y + .5 - hy; d = math.hypot(dx * 1.06, dy * .9)
            if d < 6.6: p[x, y] = SOUL[3] if d > 5.6 else SOUL[4] if d > 4.4 or dx + dy > 3.4 else SOUL[5]
    ex, ey = hx + c * 1.2, hy + s * 1.2 - .5
    for sd in (-1, 1):          # dark eyes, an open mouth
        for j in range(3):
            for i in range(2): put(p, (w, h), int(ex + sd * 2.6 - .5) + i, int(ey - 1.5) + j, SOUL[1] if j == 2 and i == (sd > 0) else SOUL[0], True)
    for i in range(2):
        for j in range(2 + frame % 2): put(p, (w, h), int(ex - 1) + i, int(ey + 2.6) + j, SOUL[0], True)
    im = outlined(im, SOUL[0]); p = im.load()
    for j in range(2):
        t = ((j * .5 + frame / 4) % 1); u = -6 - 13 * t; v = (6 + 3 * j) * (-1, 1)[j] * (1 - t * .5)
        spark(p, (w, h), int(mx + u * c - v * s), int(my + u * s + v * c), t < .5, SOUL[3])
    return im


HAND = ((SOUL[0], SOUL[1], SOUL[2], SOUL[4], SOUL[3]), (SOUL[0], SOUL[2], SOUL[3], SOUL[5], SOUL[4]))


def crystal(pen, cx, cy, wide, high, hot):
    """A crystal with six faces seen from the side."""
    top, low = (cx, cy - high / 2), (cx + 1, cy + high / 2); a, b, c_, d = (cx - wide / 2, cy - high * .18), (cx - wide * .12, cy - high * .26), (cx + wide / 2, cy - high * .2), (cx + wide * .1, cy + high * .08)
    la, lc = (cx - wide * .4, cy + high * .16), (cx + wide * .42, cy + high * .14)
    pen.polygon([top, c_, lc, low, la, a], fill=SOUL[0])
    for pts, tone in (([top, a, b], 4), ([top, b, c_], 3), ([a, la, d, b], 5 if hot else 4), ([b, d, lc, c_], 2 if not hot else 4), ([la, low, d], 2 if not hot else 3), ([d, low, lc], 1 if not hot else 2)):
        m = (sum(q[0] for q in pts) / len(pts), sum(q[1] for q in pts) / len(pts)); pen.polygon([(lerp(x, m[0], .1), lerp(y, m[1], .1)) for x, y in pts], fill=SOUL[tone])
    pen.line([b, d], fill=WHITE, width=1); pen.line([top, b], fill=WHITE, width=1)


def soul_freeze(frame):
    """A hand of ice and mist rises, closes to a crystal and bursts."""
    w, h = 52, 60; size = (w, h); im, p = blank(w, h); cx, base = 26, h - 1
    if frame < 5:
        rise = (25, 7, 0, 0, 0)[frame]; curl = (0, .05, 0, .55, 1)[frame]; f = Field(w, h); palm = (cx, 38 + rise - 3 * curl)
        stroke(f, [(cx, base + 3), (cx + 1, 50 + rise * .5), palm], [3.4, 3.2, 6.6], 1, 1)
        for j, (deg, long) in enumerate(((-72, 12.5), (-27, 19.5), (-9, 19), (9, 19), (27, 19.5))):          # the thumb at its side, four fingers that bend together
            a = math.radians(deg - 90); x, y = palm[0] + math.cos(a) * 5, palm[1] + math.sin(a) * 5; line = [(x, y)]
            for part, (share, hook) in enumerate(((.36, 0), (.34 - .12 * curl, .25 * curl), (.3 - .08 * curl, curl))):          # their tips hook down towards us, all at the same height
                b = a + (math.radians(deg * .35 + 90) - a) * hook * .82 + math.radians(deg * .12) * part * (1 - curl)
                x, y = x + math.cos(b) * long * share, y + math.sin(b) * long * share; line.append((x, y))
            stroke(f, line, [2.7, 2.3, 1.8, .5], 2 + j * .1 + (deg == -66) * 2, 2 + j)
        for y in range(h):
            for x in range(w):
                i = y * w + x; d = f.d[i]
                if d > 1: continue
                line, shade, body, light, core = HAND[f.id[i] > 1]; rr = f.r[i]; inside = d + rr; lit = f.d[max(0, i - w - 1)] > 0 or f.d[max(0, i - w)] > .4; dark = f.d[min(w * h - 1, i + w + 1)] > 0 and rr > 1.3
                c = line if d > 0 else core if inside <= rr - 1.6 and not dark else light if lit else shade if dark else body
                if d <= 0 and f.id[i] > 1 and f.t[i] > 80: c = WHITE
                if d <= 0 and f.id[i] == 1 and (y > 49 + rise * .5 + 3 * soft(x / 2, y / 3, 4)) : c = None if noise(x // 2, y // 2, frame) < .35 else veil(SOUL[2], 170)          # the wrist is mist
                if frame == 4 and d <= 0 and f.id[i] > 1 and (lit or inside <= rr - 1.2): c = WHITE
                if c: p[x, y] = c
        tidy(im, 3)
    else:
        made, q = blank(w, h); pen = ImageDraw.Draw(made); crystal(pen, cx, 30, 23, 42, frame == 5)
        if frame >= 7: made = shatter(made, cx, 32, frame - 6, 4, 6, 5.0, .8, (.12, .5)[frame - 7])
        if frame == 8: made = tidy(made, 4)
        im.alpha_composite(made); p = im.load()
        if frame in (5, 7):
            for y in range(h):
                for x in range(w):
                    dx, dy = abs(x + .5 - cx), abs(y + .5 - 32); reach = (0, 0, 0, 0, 0, 23, 0, 13)[frame] - max(dx, dy) - min(dx, dy) * 3.4
                    if reach > 0 and (frame == 7 or not p[x, y][3]): p[x, y] = WHITE if reach > 2 else SOUL[4]
        for j in range((0, 0, 0, 0, 0, 4, 3, 7, 6)[frame]):
            a = TAU * j / 7 + .3; far = (0, 0, 0, 0, 0, 15, 17, 16, 22)[frame] * (.7 + .5 * noise(j, 2)); spark(p, size, int(cx + math.cos(a) * far), int(32 + math.sin(a) * far * 1.2), (j + frame) % 2 == 0, SOUL[3])
    mist = [(cx + (j - 2) * (4.5 + (2, 3, 3.5, 3.5, 3, 3, 3.5, 4.5, 5.5)[frame]) * .8 + 2 * noise(j, frame), base - 3 - 2 * noise(j, 5) - (0, 0, 0, 0, 0, 2, 2, 1, 0)[frame] * (j == 2) * 3, (3.5, 4.5, 5, 5, 5, 6, 5.5, 5, 4)[frame] * (.7 + .5 * noise(j, 7))) for j in range(5)]
    puffs(p, size, mist, MIST, 11 + frame, (.2, .25, .3, .3, .3, .25, .3, .4, .5)[frame], False)
    for x in range(w):
        if noise(x // 2, 78) < .45: p[x, h - 1] = NONE
    return im


@functools.lru_cache(None)
def cold_parts(size, radius, seed):
    """A frozen pool, roughly round, with thin branching tongues of frost on all sides. For every pixel whether it is ice, how far from the middle,
    how near the next crack that runs out from the middle, and where the faces lie below the ice."""
    w, h = size; mx, my = w / 2, h / 2; rng = random.Random(seed); pool = radius * .5; discs = []; count = 10
    for j in range(count):
        a = TAU * (j + rng.uniform(-.28, .28)) / count; long = rng.uniform(.2, .47) * radius; far = pool - 6; r = rng.uniform(4.2, 5.6); bend = rng.uniform(-.05, .05); fork = rng.uniform(.3, .6); end = pool + long
        while far < end:
            discs.append((math.cos(a) * far, math.sin(a) * far, r)); far += 1.2; a += bend * .2; r = max(1.3, r - 4.2 / (long + 6) * 1.2)
            if fork and far > pool + long * fork:          # a branch
                b, fr, ff = a + rng.choice((-1, 1)) * rng.uniform(.4, .7), r * .8, far; fork = 0
                for q in range(int(rng.uniform(8, 17))): ff += 1.1; b -= .012; discs.append((math.cos(b) * ff, math.sin(b) * ff, max(1.2, fr * (1 - q / 17))))
    cracks = [(TAU * (j + .7 * rng.random()) / 6, rng.uniform(.55, .95) * pool) for j in range(6)]
    ice = [0] * (w * h); far_ = [0.0] * (w * h); line = [9.0] * (w * h)
    for y in range(h):
        for x in range(w):
            gx, gy = x + .5 - mx, (y + .5 - my) / FLAT; r = math.hypot(gx, gy); a = math.atan2(gy, gx); i = y * w + x; far_[i] = r
            if r < pool * (.9 + .2 * around(a, 9, seed)) or (r < radius and any((gx - bx) ** 2 + (gy - by) ** 2 < br * br for bx, by, br in discs)): ice[i] = 1
            for j, (ca, long) in enumerate(cracks):
                da = (a - ca - .25 * math.sin(r / 7 + j * 2) + math.pi) % TAU - math.pi
                if abs(da) < .7 and 3 < r < long: line[i] = min(line[i], abs(da) * r / (.5 + 1.2 * (1 - r / long)))
    faces = []; tries = 0
    while len(faces) < 7 and tries < 4000:
        tries += 1; a = TAU * rng.random(); r = pool * rng.uniform(.25, .72); x, y = int(mx + math.cos(a) * r), int(my + math.sin(a) * r * FLAT)
        if all(math.hypot(x - u, (y - v) * 1.4) > 22 for u, v in faces): faces.append((x, y))
    return ice, far_, line, faces


def cold_face(p, size, x, y, strong, gape):
    """A face below the ice: pale when it is near, dim when it comes or goes."""
    for j in range(-9, 10):
        for i in range(-8, 9):
            u, v = i + .5, j + .5; d = math.hypot(u / 6.6, (v + (1.5 if v > 0 else 0) * abs(u) / 6) / 8)          # narrower at its chin
            if d >= 1: continue
            hole = math.hypot((abs(u) - 2.8) / 1.9, (v + 1.6 - abs(u) * .25) / 2.4) < 1 or math.hypot(u / (1.7 if gape else 2.3), (v - 4.3) / (2.5 if gape else 1.1)) < 1
            tones = SOUL if strong else (NIGHT[0], NIGHT[1], NIGHT[2], NIGHT[3], NIGHT[4], NIGHT[4])
            put(p, size, x + i, y + j, NIGHT[0] if hole else tones[2] if d > .86 else tones[3] if d > .66 or u + v > 4 else tones[5] if u + v < -3 and strong else tones[4], True)


def cold_web(frame, size=(200, 144), radius=98, seed=14):
    """Black ice, mist creeping over it, faces below it. 0 to 3 it spreads, 4 to 7 faces come and go in turn, 8 and 9 it goes."""
    grown, beat, fade = stage(frame, 4, 4); w, h = size; depth, far, line, faces = cold_parts(size, radius, seed); im, p = blank(w, h); mx, my = w / 2, h / 2
    front = radius * (.3, .5, .75, 1.1)[frame] if grown <= 1 else radius * (1.1, .78, .5)[fade]; n = w * h
    inside = [1 if depth[i] and far[i] + 7 * soft((i % w) / 15, (i // w) / 15, seed + 3) < front else 0 for i in range(n)]; deep = inside[:]
    for ring in (1, 2, 3):          # how far from its edge
        edge = [i for i in range(n) if deep[i] and inside[i] and not (w <= i < n - w and 0 < i % w < w - 1 and all(deep[k] >= ring and inside[k] for k in (i - 1, i + 1, i - w, i + w)))]
        for i in range(n):
            if inside[i]: deep[i] = max(deep[i], ring + 1) if deep[i] >= ring else deep[i]
        for i in edge: deep[i] = ring
    for y in range(h):
        for x in range(w):
            i = y * w + x
            if not inside[i]: continue
            q = far[i] / (radius * .5)
            if deep[i] == 1: c = SOUL[1]
            elif deep[i] in (2, 3): c = SOUL[4] if deep[i] == 2 or (x + y) % 2 else SOUL[3]          # a pale rim of frost
            elif line[i] < 1: c = SOUL[4] if line[i] < .45 else SOUL[3]          # cracks from the middle
            else:
                sheen = soft(x / 11, y / 3.2, seed + 4); tone = fbm(x / 9, y / 6, seed + 5) + .34 * clamp(1 - q * 1.5)          # lighter ice in the middle
                c = SOUL[3] if tone > .78 else NIGHT[4] if sheen > .86 or tone > .68 else NIGHT[3] if sheen > .78 or tone > .58 else NIGHT[2] if tone > .47 else NIGHT[1]
            p[x, y] = veil(NIGHT[1] if deep[i] > 2 else SOUL[1], 170) if fade == 2 else c
    tidy(im, 3)
    for k, (x, y) in enumerate(faces):
        if beat is None or not inside[y * w + x]: continue
        when = (beat - k) % 4
        if when in (0, 1, 3): cold_face(p, size, x, y, when == 0, (k + beat) % 2 == 0)
    drift = beat if beat is not None else frame
    for j in range(13 if fade < 2 else 6):          # mist in long torn wisps
        a = TAU * noise(j, 21); r = radius * (.1 + .62 * noise(j, 22)); long = 34 + 44 * noise(j, 23); x0 = mx + math.cos(a) * r - long / 2 + 5 * math.sin(TAU * (drift + j) / 4); y0 = my + math.sin(a) * r * FLAT
        if math.hypot(x0 + long / 2 - mx, (y0 - my) / FLAT) > front * .92: continue
        for q in range(int(long)):
            u = q / long; x = int(x0 + q); y = y0 + (4 * math.sin(u * 5 + j + TAU * drift / 4) + 3 * math.sin(u * 11 + j * 2)) * FLAT; thick = 4.4 * math.sin(math.pi * u) ** .6 * (.55 + .7 * soft(q / 6 + j * 9, drift * .5, seed + 8))
            if soft(q / 5 + j * 7, 3, seed + 9) < .3 or thick < 1: continue          # torn
            for v in range(round(thick)): put(p, size, x, int(y) - v, MIST[2] if v == 0 and thick >= 2 else MIST[0] if thick >= 2.6 and 0 < v < round(thick) - 1 else MIST[1], True)
    return im


# ----------------------------------------------------------------------------------------------------------------------------------
def pictures():
    """name: (cells, directions, pictures per second, loops, varied)"""
    return {
        "frostfire": ([frostfire(i) for i in range(6)], 1, 13, True), "frostfire_web": ([frostfire_web(i) for i in range(10)], 1, 11), "frostfire_hit": ([frostfire_hit(i) for i in range(5)], 1, 15),
        "mammoth_tusk": ([tusks(i) for i in range(11)], 1, 12), "permafrost_web": ([permafrost_web(i) for i in range(10)], 1, 10),
        "serac": ([serac()], 1, 1), "serac_slam": ([serac_slam(i) for i in range(12)], 1, 13), "serac_web": ([serac_web(i) for i in range(9)], 1, 11),
        "frost_soul": ([frost_soul(d, i) for d in range(8) for i in range(4)], 8, 11, True), "soul_freeze": ([soul_freeze(i) for i in range(9)], 1, 13), "cold_web": ([cold_web(i) for i in range(10)], 1, 10),
    }


def icons():
    """For cards and lists, at most 48 pixels wide and high."""
    return {"FIRE+ICE": solid(cropped(frostfire(1, .8))), "GROUND+ICE": solid(cropped(tusks(5, .7))), "ICE+ROCK": solid(cropped(serac(.56, False))), "GHOST+ICE": solid(cropped(frost_soul(7, 0)))}
