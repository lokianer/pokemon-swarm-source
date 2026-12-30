"""More pictures of fused attacks for fusion_art.py: the dragon's rage, the falcon's sight, the haunting, the landslide and the trance.

All of them are drawn by this file, nothing comes from the games. The figures are asked pixel by pixel which part of them lies
there, so they can open their jaws, swing and be made smaller for the icons. The grounds: furrows torn by claws that glow,
a floor of broken boards over cold light, terraces of a slope that has slipped, marbled waves that flow."""
import functools, math, pathlib, sys
from PIL import Image

sys.dont_write_bytecode = True
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from fusion_art import lerp, noise, outlined, ramp, smooth
from fusion_art_tree import Field, put, tidy
from fusion_art_spirits import soft, veil
from fusion_art_wilds import blank, clamp, cropped, ease, frac, lobed, stage, wrap
from fusion_art_dragons import strand, under
from fusion_art_edges import fbm, glint, over, render

TAU = math.tau
NONE = (0, 0, 0, 0)
WHITE = (255, 255, 255, 255)
FLAT = .72           # the ground is seen from above at an angle: this much as high as wide
# From the line around it to the light.
CRIM = ramp("2a0822 5c0c2c 981828 d0342c f46c40 ffb078")
VIO = ramp("160826 341250 562080 8440b0 b878dc e4c0f8")
BONE = ramp("38202c 846450 bc9c78 e8d4a8 fff6dc")
BLAZE = ramp("a82814 f06c18 ffc030 fff090 ffffff")
MAW = (34, 6, 26, 255)
EARTH = ramp("24140e 46281a 6c4022 946030 b88850 d8b47c")
SOD = ramp("163412 28601c 489030 80c044 b8e468")
FIR = ramp("0a2016 123c28 1c5c34 348844 5cb058")
STONE = ramp("1e1c24 3c3a44 5e5c66 86848c b2b0b4 d8d6d6")
DUST = ramp("7c5c3c b08c5c d8bc8c f0e0bc")
BROWN = ramp("1c1210 3c2418 5c3c24 80583a a47c54 c8a47c")          # the falcon's back
CREAM = ramp("5c4838 a89078 d8c8a8 f4ecd8 ffffff")
YELLOW = ramp("6c4808 c88c10 f8d028 fff488")
BLUE = ramp("141a2a 2a3650 465a80 6a82a8 98b0cc c8d8e8")          # the falcon's back
SLATE = ramp("14161e 2a3040 46506a 6a7896 96a4bc")
SHEET = ramp("2c2658 5c5aa0 8c94cc b8c8ec dceafc ffffff")          # the ghost's cloth: bluish white, violet in its folds
BRASS = ramp("3c2408 7c5410 bc8c20 f0c848 fff4a8")
PLANK = ramp("16101c 34262e 54403c 786050 9c8468 bca888")
COLD = ramp("0c2858 1858a8 3c98e8 90d8fc e8fcff")
RUG = ramp("2c0c28 5c1838 8c2c44 b85050 d8a468")
GOLDEN = ramp("3c1c10 7c4c10 c08818 f0c438 fff088 ffffff")
DIAL = ramp("6c5c78 c8b8b0 f0e8d0 fffcf0")
PINK = ramp("4c1060 8c2c98 d050c0 f888d8 ffc4f0 fff0ff")
DUSK = ramp("2c1454 4c2c8c 7c50bc b084dc")
MARBLE = ramp("341860 5c34a0 9458c8 d078c0 f4a8c8 fce0d0 fffaf0")


def capsule(x, y, line, radii):
    """A limb along a line of points: how far outside it the point lies, how far along it (0 to 1)."""
    best, at = 1e9, 0.0; n = len(line) - 1
    for i in range(n):
        (ax, ay), (bx, by) = line[i], line[i + 1]; ux, uy = bx - ax, by - ay; u = clamp(((x - ax) * ux + (y - ay) * uy) / (ux * ux + uy * uy + 1e-9))
        t = (i + u) / n; q = t * (len(radii) - 1); k = min(int(q), len(radii) - 2); d = math.hypot(x - ax - ux * u, y - ay - uy * u) - lerp(radii[k], radii[k + 1], q - k)
        if d < best: best, at = d, t
    return best, at


def box(line, far): xs = [p[0] for p in line]; ys = [p[1] for p in line]; return min(xs) - far, min(ys) - far, max(xs) + far, max(ys) + far
def inside(b, x, y): return b[0] <= x <= b[2] and b[1] <= y <= b[3]
def turned(x, y, cx, cy, a): c, s = math.cos(a), math.sin(a); return (x - cx) * c + (y - cy) * s, -(x - cx) * s + (y - cy) * c
def lined(im, colour): return outlined(im, colour)


def broken(im, keep, seed, cell=3, to=None):
    """Lets a picture fall apart: whole little blocks of it go, the rest may take another colour."""
    p = im.load()
    for y in range(im.height):
        for x in range(im.width):
            if not p[x, y][3]: continue
            if soft(x / cell, y / cell, seed) * .7 + noise(x // 2, y // 2, seed) * .3 > keep: p[x, y] = NONE
            elif to: p[x, y] = to(p[x, y], x, y)
    return tidy(im, 3)


# The dragon's rage ----------------------------------------------------------------------------------------------------------------
HORN = smooth([(11, -17), (21, -28), (31, -35), (38, -44), (36, -51)], 8)
SPUR = (smooth([(17, -2), (27, -6), (36, -3), (42, 4)], 6), smooth([(15, 6), (23, 8), (31, 15)], 6))
HORN_BOX = box(HORN, 7); SPUR_BOX = tuple(box(s, 5) for s in SPUR)
TEETH = ((2.4, 2.6, 1.3), (5.4, 3.4, 1.4), (9.0, 7.0, 1.7))          # upper teeth: where, how long, half as wide
LOWER = ((3.6, 3.2, 1.4), (7.4, 5.2, 1.6))


def rage_mane(sx, Y, clock, wild):
    """Flames of dark violet around the head. Returns a tone of VIO or None."""
    dx, dy = sx, (Y + 6) * 1.12; r = math.hypot(dx, dy)
    if r > 56 or r < 12: return None
    a = math.atan2(dy, dx); down = abs((a - TAU / 4 + math.pi) % TAU - math.pi)          # how far from straight down
    if down < .62: return None
    a += (r - 22) * .011 * math.sin(a * 3 + clock)          # the tongues bend
    n = 19; q = a * n / TAU; k = math.floor(q); s = q - k; k %= n
    long = (.45 + .75 * noise(k, 3)) * (1 + wild * .32 * math.sin(clock * 2 + k * 2.4)) * clamp((down - .62) / .5) * (1.25 if abs(math.cos(a)) > .75 else 1)
    edge = 23 + 24 * long * (1 - abs(2 * s - 1)) ** .85
    if r > edge: return None
    if r > edge - 1.3: return 0
    core = abs(2 * s - 1)
    return 3 if core < .3 and r > 25 and r < edge - 4 and noise(k, int(r) // 3, 5) < .6 else 1 if core > .72 or r > edge - 3 else 2


def rage_face(X, sx, Y, gape, blaze, frame):
    """The head from the front, X is the distance from its middle. Returns a colour or None."""
    lip = 12.0; low = lip + gape          # where the upper jaw ends and the lower one begins
    if Y < -24 or Y > low + 11.5: return None
    if Y < -6: W = 19.5 * math.sqrt(max(0, 1 - ((Y + 6) / 18.0) ** 2))
    elif Y < 6: W = lerp(19.5, 16.5, (Y + 6) / 12) + 2.8 * (1 - abs(frac((Y + 6) / 6) * 2 - 1))          # plates stand off its cheeks
    elif Y < lip: W = lerp(16.5, 13.5, (Y - 6) / (lip - 6))
    elif Y < low: W = lerp(13.5, 11.5, (Y - lip) / max(1, gape))
    elif Y < low + 8: W = 11.5 * math.sqrt(max(0, 1 - ((Y - low) / 8.2) ** 2)) + .3
    else: W = 0          # a tuft below the chin
    if Y >= low + 6.5 and X < (low + 11.5 - Y) * .7: return VIO[2 if X < 1 else 1]
    if X > W: return None
    lit = sx < 0          # the light comes from the upper left
    if lip <= Y < low:          # the open mouth
        if X > W - 3.2: return CRIM[1 if X > W - 1.2 else 2]
        for tx, long, half in TEETH:
            if abs(X - tx) < half * (1 - (Y - lip) / long): return BONE[4 if lit and X < tx else 3 if Y - lip < long * .6 else 2]
        for tx, long, half in LOWER:
            if abs(X - tx) < half * (1 - (low - Y) / long): return BONE[3 if lit else 2]
        glow = math.hypot(X / 1.25, Y - (lip + gape * .56)) / max(1.0, gape * .36)
        if gape > 6 and glow < 1: return BLAZE[4 if glow < .32 else 3 if glow < .55 else 2 if glow < .78 else 1]
        if gape > 6 and glow < 1.35: return BLAZE[0]
        return MAW
    if Y >= low: return CRIM[4 if Y < low + 1.4 and X < W - 2 else 1 if X > W - 2 or Y > low + 5.5 else 3 if lit and X < 7 and Y < low + 4 else 2]
    brow = -14.5 + (X - 4) * -.36 if X >= 3 else -13.2          # the brows fall towards the middle: it is angry
    if 3.5 < X < 18.5:
        over_ = Y - brow
        if -2.6 < over_ <= 0: return CRIM[0 if over_ > -1.1 else 4 if lit else 3]
        eye = (4.6 if blaze else 3.6) * (1 - ((X - 10.6) / 6.2) ** 2)
        if 0 < over_ < eye:
            if abs(X - 10.6) < .9 and not (blaze and frame % 2): return MAW
            return BLAZE[4 if blaze and abs(X - 10.6) < 2.6 and over_ < eye - 1 else 3 if abs(X - 10.6) < 3.6 else 2 if over_ < eye - .9 else 1]
        if eye > 0 and over_ < eye + 1.1: return CRIM[0]
    if abs(X - 3.4) < 1.3 and abs(Y - 8.2) < 1.1: return MAW          # nostrils
    if Y > lip - 1.3: return CRIM[1]          # the lip
    if X < 5.6 and Y > -11: return CRIM[5 if X < 1.6 and lit and Y < 6 else 4 if X < 4.2 else 3]          # the ridge of the snout comes towards us
    if X > W - 1.6: return CRIM[1]
    scale = (int(X * .32 + Y * .26) + int(Y * .3 - X * .2)) % 3 == 0
    if Y < -14: return CRIM[4 if lit and X < 12 and not scale else 3]
    if X > W - 5 or Y > 3: return CRIM[1 if scale else 2]
    return CRIM[2 if scale else 3]


def rage_head(gape=18.0, blaze=True, clock=0.0, wild=1.0, frame=0, k=1.0, dark=0.0, at=(64, 58)):
    """dark: how much of it is still smoke (0 to 1)."""
    w, h = 128, 104; cx, cy = at
    S = 1.1
    def mane(x, y):
        t = rage_mane((x - cx) / S, (y - cy) / S, clock, wild)
        return None if t is None else VIO[t]
    def horns(x, y):
        X, Y = abs(x - cx) / S, (y - cy) / S
        if inside(HORN_BOX, X, Y):
            d, t = capsule(X, Y, HORN, (5.6, 4.6, 3.2, 1.9, .5))
            if d < 0: return BONE[1 if frac(t * 8.5) < .22 else 4 if (x < cx) == (d > -2.2) and d < -.8 and t > .1 else 2 if d > -1.6 else 3]
        for line, b, radii in zip(SPUR, SPUR_BOX, ((3.4, 2.6, 1.5, .4), (2.6, 1.8, .4))):
            if inside(b, X, Y):
                d, t = capsule(X, Y, line, radii)
                if d < 0: return BONE[1 if d > -.9 and Y > line[len(line) // 2][1] else 3 if t > .25 else 2]
        if blaze:          # fire from the corners of its eyes
            d, t = capsule(X, Y, [(17, -20), (23, -25 - wild), (27 + wild * 1.5, -33 - 3 * math.sin(clock + 1))], (2.0, 1.3, .3))
            if d < 0: return BLAZE[2 if d < -.9 else 1]
        return None
    def face(x, y): return rage_face(abs(x - cx) / S, x - cx, (y - cy) / S, gape, blaze, frame)
    im = lined(render(w, h, mane, k, least=3), VIO[0])
    over(im, lined(render(w, h, horns, k), BONE[0])); over(im, lined(render(w, h, face, k), CRIM[0]))
    if dark:
        p = im.load()
        for y in range(im.height):
            for x in range(im.width):
                c = p[x, y]
                if c[3] and c not in BLAZE[1:] and soft(x / 6, y / 5, 3) * .6 + (y / im.height) * .5 < dark: p[x, y] = VIO[0 if sum(c[:3]) < 200 else 1 if sum(c[:3]) < 420 else 2]
    return im


def smoke(size, top, clock, seed, thin=0.0):
    """Curls of violet smoke that rise from the lower edge up to `top`, with holes."""
    w, h = size; im, p = blank(w, h)
    for y in range(max(0, int(top) - 12), h):
        for x in range(w):
            side = abs(x - w / 2) / (w * .46); high = (y - top) / max(1, h - top)
            if side > 1: continue
            v = fbm(x / 13 + math.sin(clock + y / 17) * .7, y / 9 + clock * 1.3, seed) + high * .34 - side ** 2 * .42 - thin
            if v < .52: continue
            p[x, y] = VIO[0] if v < .56 else veil(VIO[1], 170) if v < .68 else veil(VIO[2], 170) if v < .8 or (x + y) % 2 else veil(VIO[3], 170)
    return tidy(im, 4)


@functools.lru_cache(None)
def rage_dragon(frame):
    """A dragon's head rises out of smoke, roars and blows away again."""
    size = (128, 104)
    if frame < 4:
        head = rage_head((2, 3, 4, 8)[frame], frame > 0, frame * .9, .4 + frame * .2, frame, dark=(1.1, .72, .38, 0)[frame], at=(64, 58 + (12, 7, 3, 0)[frame]))
        if frame == 0: head = broken(head, .62, 5, 5)
        return over(head, smoke(size, (40, 56, 74, 90)[frame], frame * .8, 4, frame * .05))
    if frame < 8:
        j = frame - 4; ph = TAU * j / 4
        return rage_head((13, 16, 14, 16)[j], True, ph, 1.0, j, at=(64 + (0, 1, 0, -1)[j], 58 - (0, 1, 0, 1)[j]))
    j = frame - 8
    head = rage_head((10, 5)[j], j == 0, 2.0 + j, .6, 0, dark=(.62, 1.2)[j], at=(64, 58 - 2 * j))
    head = broken(head, (.6, .34)[j], 9 + j, (5, 8)[j])
    return over(head, smoke(size, (70, 84)[j], 4 + j, 6, .06 + j * .08))


def rage_ray(direction, turns=32):
    """One piece of the beam, 16 pixels of it. The next piece joins at each end."""
    a = TAU * direction / turns; c, s = math.cos(a), math.sin(a); im, p = blank(26, 26)
    for y in range(26):
        for x in range(26):
            dx, dy = x + .5 - 13, y + .5 - 13; u, v = dx * c + dy * s, -dx * s + dy * c
            if abs(u) > 8.9: continue
            off = abs(v); side = 0 if v > 0 else 5.3
            wide = 4.3 + .55 * math.cos(TAU * (u + side) / 16)
            saw = frac((u + side + off * 1.1) / 8); torn = 3.4 * (1 - saw) ** 1.6 + 1.2 * (frac((u + side * 2 + off * .8 + 3) / 16 * 3) < .4)          # flames that are swept back
            if off < wide: p[x, y] = BLAZE[4] if off < 1.4 else BLAZE[3] if off < 2.3 else BLAZE[1] if off < 3.0 else CRIM[3] if off < 3.7 else CRIM[2]
            elif off < wide + torn: p[x, y] = CRIM[1] if off < wide + torn * .45 else VIO[1] if off < wide + torn - .9 else VIO[0]
    return im


def rage_hit(frame):
    """Where the beam strikes: uneven tongues of fire that flicker (0 to 2), then they fly apart."""
    side = 44; im, p = blank(side, side); m = side / 2
    grow = (.62, .8, .7, .95, 1.1, 1.2)[frame]; hollow = (0, 0, 0, .42, .68, .9)[frame]
    for y in range(side):
        for x in range(side):
            dx, dy = x + .5 - m, y + .5 - m; r = math.hypot(dx, dy) / 20
            if r > 1.1: continue
            a = math.atan2(dy, dx) + r * .7 + frame * 1.9; q = a * 7 / TAU; k = math.floor(q); s = q - k; k %= 7
            long = (.36 + .64 * noise(k, frame % 3 if frame < 3 else 7, 2)) * grow; edge = .26 * grow + long * (1 - abs(2 * s - 1)) ** 1.5
            if r > edge or r < hollow * (.7 + .5 * noise(k, 4)): continue
            deep = edge - r
            if frame >= 4 and noise(x // 3, y // 3, frame) < .3 * (frame - 3): continue
            p[x, y] = VIO[0] if deep < .06 else VIO[1] if deep < .11 and frame < 3 else CRIM[2] if deep < .17 or frame == 5 else CRIM[3] if deep < .26 or frame == 4 else BLAZE[1] if r > .3 * grow else BLAZE[2] if r > .2 * grow else BLAZE[3] if r > .1 else BLAZE[4]
    return tidy(im, 3)


CLAWS = (((-84, -40), (-10, -28), (78, 44), 4, 19.0, 3.9), ((-86, 10), (-62, 58), (0, 72), 3, 15.0, 3.3), ((4, -80), (60, -66), (86, -6), 3, 14.0, 3.1))          # from, over, to, how many, how far apart, how wide


@functools.lru_cache(None)
def rage_fields(size):
    """The furrows and the earth thrown up beside them, seen from above at an angle."""
    w, h = size; mx, my = w / 2, h / 2; f, g = Field(w, h), Field(w, h); n = 0
    for s, (a, b, c, count, apart, wide) in enumerate(CLAWS):
        nx, ny = -(c[1] - a[1]), c[0] - a[0]; far = math.hypot(nx, ny); nx, ny = nx / far, ny / far
        for j in range(count):
            off = (j - (count - 1) / 2) * apart; cut = .12 * noise(j, s, 1); bend = (noise(j, s, 2) - .5) * 9
            line = [(lerp(a[0], b[0], cut * 2) + nx * off, lerp(a[1], b[1], cut * 2) + ny * off), (b[0] + nx * (off * .82 + bend), b[1] + ny * (off * .82 + bend)), (lerp(c[0], b[0], .3 * noise(j, s, 3)) + nx * off * 1.12, lerp(c[1], b[1], .3 * noise(j, s, 3)) + ny * off * 1.12)]
            line = [(mx + x, my + y * FLAT) for x, y in line]; k = wide * (.78 + .3 * noise(j, s, 4)); n += 1
            strand(f, line, (.3, k * .55, k, k * .8, k * .45, .3), n, n); strand(g, line, (2.4, k * .55 + 4.5, k + 5.5, k * .8 + 5, k * .45 + 4, 2.2), n, n)
            for e in range(2):          # cracks that run off
                u = .25 + .5 * noise(j, s, e, 5); at = smooth(line, 8)[int(u * 16)]; way = math.atan2(ny, nx) + (noise(j, s, e, 6) - .5) * 1.6 + (math.pi if (e + j) % 2 else 0); long = 5 + 5 * noise(j, s, e, 7)
                strand(f, [at, (at[0] + math.cos(way) * long * .5, at[1] + math.sin(way) * long * .36 + 1), (at[0] + math.cos(way + .5) * long, at[1] + math.sin(way + .5) * long * FLAT)], (1.1, .7, .3), 0, 40 + n)
    return f, g


@functools.lru_cache(None)
def rage_web(frame, size=(208, 150)):
    """Earth that claws have torn open in long bent furrows. They glow from below, the glow runs along them."""
    w, h = size; mx, my = w / 2, h / 2; f, g = rage_fields(size); grown, beat, fade = stage(frame, 4, 4); im, p = blank(w, h); reach = grown * 1.08
    for y in range(h):
        for x in range(w):
            i = y * w + x
            if g.d[i] > 1 and f.d[i] > 1: continue
            q = math.hypot((x - mx) / 100, (y - my) / 72) + (soft(x / 9, y / 7, 3) - .5) * .3
            if q > reach or f.d[i] <= 1 and q > reach - .22 and -f.d[i] < (q - reach + .22) * 14: continue          # where they still grow they are thin
            fresh = frame < 4 and q > reach - .2
            if f.d[i] <= 1:
                d, r, t = f.d[i], f.r[i], f.t[i]; deep = -d
                if d > 0 or r < 1: c = EARTH[0]
                elif deep < 1.0: c = CRIM[0] if y > 0 and f.d[i - w] > f.d[i] else EARTH[1]          # the far wall lies in shadow
                else:
                    run = frac(t / 100 * 1.5 - (beat or 0) / 4 + f.id[i] * .37) if beat is not None else .5
                    heat = deep / max(1.5, r) + (.34 if run < .22 else .16 if run < .4 else 0) + (.3 if fresh else 0) - fade * .42 + (noise(x // 2, y, frame) - .5) * .12
                    c = CRIM[1] if heat < .42 else CRIM[2] if heat < .6 else CRIM[3] if heat < .8 else BLAZE[1] if heat < .98 else BLAZE[2] if heat < 1.16 else BLAZE[3]
                p[x, y] = c; continue
            out = g.d[i] + g.r[i] - (g.r[i] - 5)          # roughly how far from the furrow
            crumb = soft(x / 2.3, y / 1.9, 8); below = y + 1 < h and g.d[i + w] < g.d[i]
            if out < 3.6 and crumb > .34 and g.d[i] <= 0: p[x, y] = EARTH[5 if crumb > .8 and below else 4 if crumb > .66 and below else 3 if crumb > .56 else 2 if crumb > .42 else 1]
            elif g.d[i] < -.4 - 2.2 * soft(x / 4, y / 3, 6) and fade < 2: p[x, y] = veil(CRIM[0], 150) if out < 5 or fbm(x / 7, y / 5, 2) < .5 else veil(EARTH[1], 110)
    if beat is not None or frame == 3:
        for j in range(7):          # sparks that rise
            x, y = int(mx + (noise(j, frame, 1) - .5) * 150), int(my + (noise(j, frame, 2) - .5) * 90)
            if f.d[y * w + x] <= 0 and f.r[y * w + x] > 2: glint(p, size, x, y - 2 - j % 3, False, (BLAZE[3], BLAZE[1]))
    return tidy(im, 3)


# The falcon's sight --------------------------------------------------------------------------------------------------------------
def barred(X, Y, wide=3.4): return frac((Y + abs(X) * .35) / wide) < .3 and noise(int(X) // 3, int(Y / wide), 3) < .8          # the dark bars on its breast


def falcon_dive(x, y, frame=0, cx=38.0, cy=54.0):
    """A peregrine that falls head first, seen from behind and a little from its side: its slate back, its wings laid back to points,
    its head in profile, its feet stretched forward. Returns a colour or None."""
    X, Y = x - cx, y - cy; A = -X if X < 0 else X / .76; lit = X < -1          # its far side is narrower
    bx = X - 7.2 - (Y - 26.5) * .5          # the hooked beak points down and to the right
    if 26.5 < Y < 35 and abs(bx) < (35 - Y) * .32 + .4: return BLUE[0] if Y > 31.2 else YELLOW[3 if bx < 0 else 2]
    foot = math.hypot((X - 14.6) / 1.9, (Y - 8.5) / 3.3)          # a foot, stretched forward
    if foot < 1: return YELLOW[3 if X < 14.4 and foot < .6 else 2 if foot < .8 else 1]
    for j in range(3):
        d = Y - 11.2; tx = 12.8 + j * 1.9 + d * (j - 1) * .22
        if 0 <= d < 5.2 and abs(X - tx) < 1.0 - d * .13: return BLUE[0] if d > 2.2 else YELLOW[2]
    hd = math.hypot(X - 2, Y - 22)
    if hd < 8.6:          # the head: a dark cap, one eye, a pale cheek with a black stripe
        eye = math.hypot(X - 5.4, Y - 24.2)
        if eye < 1.7: return WHITE if X < 5.2 and Y < 24 and eye > .6 else BLUE[0]
        if eye < 2.8: return YELLOW[2 if eye < 2.3 else 1]
        if X > 5.6 and Y > 26.8: return YELLOW[2]          # the skin above the beak
        if 5.2 < X < 7.9 and 17 < Y < 21.6: return BLUE[0]          # the stripe
        if X > 2.6 and Y < 22.4 - (X - 2.6) * .1: return CREAM[4 if X < 8 else 3]
        return BLUE[3 if lit and hd < 5 and Y > 22 else 2 if X < 2 else 1]
    if 8 < X < 13.6 and -2 < Y < 9 and math.hypot((X - 10.6) / 3.0, (Y - 3.5) / 5.6) < 1: return BROWN[2] if barred(X, Y, 2.8) else CREAM[3 if X < 11 else 2]          # a feathered thigh
    if -32 < Y <= -14:          # the tail
        half = min(3.9, (Y + 32) * .9 + 1.2)
        if abs(X) < half: return BLUE[0] if Y < -29 else BLUE[1] if abs(X) < .6 or abs(X) > half - .9 else BLUE[3 if lit else 2]
    if -41 < Y < 17:          # the wings lie on its back, their tips stand apart beside the tail
        t = (17 - Y) / 58; flap = .5 * math.sin(Y * .5 + frame * 3.1) * t * (1 - t) * 4
        outer = (9 + 9.5 * math.sin(clamp(t / .2) * math.pi / 2) if t < .2 else lerp(18.5, 9.6, ((t - .2) / .8) ** 1.1)) + flap
        inner = .45 if t < .42 else lerp(.45, 8.2, ((t - .42) / .58) ** .8)
        if inner < A < outer:
            deep = min(outer - A, (A - inner) * 1.4, (Y + 41) * .5); row = frac((Y - A * .9) / 7.5)          # the edges of its feathers
            if deep < 1 or row < .12: return BLUE[1 if t < .6 else 0]
            if t > .62: return BLUE[1 if row > .5 or not lit else 2]          # dark tips
            return BLUE[4 if row < .24 and t > .1 and lit else 5 if lit and t < .2 and deep > 2.5 and deep < 5 else 3 if lit or row < .24 else 2]
        if X > 0 and outer <= A < outer + 3.4 * math.sin(clamp((t - .02) / .5) * math.pi) and t < .52: return BROWN[2] if barred(X, Y, 2.8) else CREAM[3]          # a strip of its barred belly
    return None


def streaks(p, size, frame, places, tones):
    """Thin lines of wind, drawn downwards."""
    for j, (x, y, long) in enumerate(places):
        y += (frame * 7 + j * 5) % 11 - 5; long += (j + frame) % 3 * 3
        for k in range(long):
            c = tones[0] if k < 2 or k > long - 3 else tones[1] if (k + j + frame) % 9 else None
            if c: put(p, size, x, y + k, c, True); put(p, size, x + 1, y + k, tones[0] if k < long * .5 else c, True) if j % 2 == 0 and 2 < k < long - 4 else None


def falcon_stoop(frame):
    im = lined(render(76, 92, lambda x, y: falcon_dive(x, y, frame)), BLUE[0]); out, q = blank(76, 92); size = (76, 92)
    streaks(q, size, frame, ((14, 30, 16), (63, 26, 17), (8, 50, 12), (68, 52, 11)), (veil(BLUE[3], 170), veil(WHITE, 170)))
    for side, tx in ((-1, 28.5), (1, 45.5)):          # the air peels off its wing tips in two bright streaks
        for k in range(15 - (frame + (side > 0)) % 2 * 3):
            x = int(tx + side * (k * k * .045 + .8 * math.sin(k * .7 + frame * 2))); y = 12 - k
            if y < 0: break
            put(q, size, x, y, WHITE, True); put(q, size, x + side, y, WHITE if k < 9 else veil(WHITE, 170), True); put(q, size, x - side, y, veil(BLUE[3], 170)); put(q, size, x + side * 2, y, veil(BLUE[3], 170))
    return over(out, im)


def wing_tone(u, v, long, lit, upper):
    """A spread wing: u runs along it, v from its front edge backwards. upper: seen from above, blue-grey; else barred cream."""
    if u < -2 or u > long: return None
    t = max(0.0, u / long); chord = (14.5 * (1 - t ** 2.4) ** .6 + 1.5) * (.6 + .4 * clamp(t * 5)); lead = -2.6 * math.sin(clamp(t * 1.1) * math.pi) - 1
    slot = frac(u / (3.6 if t > .62 else 4.6))          # its feathers, the outer ones stand apart
    back = chord + (1.8 * (1 - abs(2 * slot - 1)) if t <= .62 else 3.5 * t)
    if v < lead or v > back: return None
    if t > .62 and v > chord * .5 and slot < .3: return None
    if v > back - 1.6 or t > .86: return BLUE[0 if t > .86 and slot > .3 else 1]          # dark tips
    if v < lead + 2.4: return BLUE[4 if lit else 3]
    if upper: return BLUE[1] if slot < .14 and v > chord * .3 else BLUE[4 if lit and v < chord * .4 else 3 if v < chord * .5 or frac(v / 3.3) > .4 else 2]
    if v > chord * .46: return BLUE[1] if slot < .14 else BLUE[2] if frac(v / 3.3) < .34 else CREAM[2 if lit else 1]
    return BROWN[2] if frac(v / 2.6 + u / 9) < .3 and frac(u / 3.1) < .7 else CREAM[3 if lit else 2]


def falcon_open(x, y, cx, cy, lift, long=34.0):
    """The falcon with its wings spread, its head turned into profile. lift: how far the wings point upwards."""
    X, Y = x - cx, y - cy; A = abs(X); lit = X < 0
    if 4.2 < X < 9.2 and -15.2 < Y < -9.6:          # the hooked beak
        f = (X - 4.2) / 5; top = -14.6 + f * 2.2; low = -11.4 + f * 1.2 + (2.0 if f > .62 else 0)
        if top < Y < low: return BLUE[0] if f > .5 else YELLOW[3 if Y < -13 else 2]
    hd = math.hypot(X, Y + 13)
    if hd < 5.5:
        eye = math.hypot(X - 2.3, Y + 13.9)
        if eye < 1.15: return BLUE[0]
        if eye < 2.0: return YELLOW[2]
        if 1.2 < X < 3.3 and -12 < Y < -8.6: return BLUE[0]          # the stripe on its cheek
        if X > -.5 and Y > -12.4: return CREAM[4 if X < 3.6 else 3]
        return BLUE[2 if lit and Y < -14 else 1]
    fy = Y - 12          # feet that reach down
    if 0 < fy < 8 and abs(A - 3.6 - fy * .12) < 1.5: return YELLOW[2 if lit else 1]
    if 8 <= fy < 11.5 and abs(A - 4.6) < 2.9 and int((A - 1.2) / 1.25) % 2 == 0: return BLUE[0] if fy > 9.6 else YELLOW[2]
    body = (X / 7.2) ** 2 + ((Y + 1) / 11.5) ** 2
    if body < 1: return CREAM[1] if body > .78 else BROWN[2] if barred(X, Y, 3.0) and Y > -7 else CREAM[4 if lit and body < .3 else 3 if lit or body < .45 else 2]
    if 8 < Y < 22 and A < 3.5 + (Y - 8) * .42:          # the tail, fanned
        return BLUE[1] if Y > 20.4 or A > 2.4 + (Y - 8) * .42 else CREAM[3] if Y > 18.6 else BLUE[1] if frac(Y / 4.4) < .32 else BLUE[4 if int(A / 2.2) % 2 else 3]
    c, s = math.cos(-lift), math.sin(-lift); dx, dy = A - 5.5, Y + 5.5
    return wing_tone(dx * c + dy * s, -dx * s + dy * c, long, lit, lift < 0)


def dust(p, size, cx, base, half, high, clock, seed, tones=DUST, thin=0.0):
    """Dust that is thrown up along the ground: torn clouds with holes, never a slab."""
    w, h = size
    for y in range(max(0, int(base - high)), min(h, int(base) + 1)):
        for x in range(max(0, int(cx - half)), min(w, int(cx + half) + 1)):
            u = (x - cx) / half; up = (base - y) / high
            if abs(u) > 1: continue
            v = fbm(x / 6.5 + clock * .7 * (1 if u > 0 else -1), y / 4.5 + clock * .5, seed) - up * .4 * (1 + u * u) - u * u * .2 - thin
            if base - y < 1.5 + 2 * noise(x // 2, seed): v += .12
            if v < .3: continue
            c = tones[0] if v < .345 else tones[1] if v < .43 else tones[2] if v < .55 or noise(x // 2, y // 2, 7) < .5 else tones[3]
            p[x, y] = veil(c, 170) if v < .43 and c != tones[0] and up > .45 else c


def feather(p, size, x, y, lean, tones=(BLUE[0], BLUE[3], BLUE[5])):
    """A small feather, five pixels long."""
    for k in range(8):
        fx = int(x + k * lean); fy = int(y + k); half = 1 if 0 < k < 6 else 0
        for i in range(-half - 1, half + 2): put(p, size, fx + i, fy, tones[0] if abs(i) > half or k == 7 else tones[2] if i == 0 and k < 6 else tones[1], True)


def stoop_burst(frame):
    """It strikes with its wings wide open, dust and feathers fly, it rises and is gone."""
    w, h = 84, 72; size = (w, h); cx = 42
    at = (40, 47, 46, 40, 24, 4)[frame] if frame < 6 else None; lift = (.95, .34, -.12, .5, -.3, .7)[frame] if frame < 6 else 0
    im, p = blank(w, h)
    if at is not None:
        bird = lined(render(w, h, lambda x, y: falcon_open(x, y, cx, at, lift, (30, 35, 35, 34, 33, 30)[frame])), BLUE[0]); im = bird; p = im.load()
    front, q = blank(w, h)
    if frame > 0: dust(q, size, cx, h - 1, (14, 24, 33, 38, 40, 41, 41, 40, 38)[frame - 1], (10, 17, 23, 27, 29, 28, 26, 22, 17)[frame - 1], frame * .8, 3, thin=(0, 0, 0, .02, .05, .09, .14, .2, .27)[frame - 1])
    tidy(front, 4); over(im, lined(front, DUST[0]) if frame < 7 else front); p = im.load()
    for j in range(5):          # feathers that sail down
        if frame < 2 or (j > 2 and frame > 8): continue
        t = frame - 2; a = -2.7 + j * .56 + noise(j, 4) * .3; far = 9 + t * (3.2 + 1.5 * noise(j, 5)); x = cx + math.cos(a) * far * 1.5; y = 44 + math.sin(a) * far * .9 + t * t * .55 - 6
        if 4 < x < w - 9 and 2 < y < h - 12: feather(p, size, x, y, (-.6, .5, -.3, .7)[(j + frame) % 4])
    return im


def bird_shadow(X, Y, k):
    """The outline of a bird with spread wings on the ground, 1 = its edge."""
    X, Y = X / k, Y / k / FLAT; A = abs(X)
    body = (X / 4.2) ** 2 + ((Y - 1) / 12.5) ** 2
    mid = -3 - (A / 27) ** 1.6 * 9; thick = 5.4 * (1 - A / 28) ** .55 + .8 if A < 28 else 0
    wing = abs(Y - mid) / thick if thick else 9
    tail = max(A / (2.0 + (-9 - Y) * .42), 0) if -19 < Y < -9 else 9
    return min(body, wing, tail)


def aim_mark(frame):
    """The falcon's shadow on the ground grows and gets sharp. Where it struck the turf is torn."""
    w, h = 72, 44; mx, my = w / 2, h / 2; im, p = blank(w, h)
    if frame < 5:
        k = (.5, .64, .78, .9, 1.0)[frame]; loose = (.5, .38, .24, .1, 0)[frame]; dark = (110, 110, 150, 150, 170)[frame]
        for y in range(h):
            for x in range(w):
                v = bird_shadow(x + .5 - mx, y + .5 - my - 2, k) + (soft(x / 3.1, y / 2.4, 4 + frame) - .5) * loose * 2.6
                if v < 1: p[x, y] = (14, 26, 36, dark) if v < .8 - loose * .6 or frame == 4 else (14, 26, 36, 110)
        return tidy(im, 4)
    j = frame - 5
    for y in range(h):
        for x in range(w):
            X, Y = x + .5 - mx, (y + .5 - my) / FLAT; best = 9; row = 0
            for g in range(3):          # three gashes of its talons
                gx = X - (g - 1) * 3.5; gy = Y - (g - 1) * 9.5 + .012 * gx * gx - 2; half = 23 - abs(g - 1) * 4 - 2 * g
                if abs(gx) < half:
                    d = abs(gy) / (2.9 * (1 - (gx / half) ** 2) ** .6 + .3)
                    if d < best: best, row = d, g
            crumb = soft(x / 2.1, y / 1.7, 6 + j)
            if best < 1 and j < 3: p[x, y] = EARTH[0] if best > .72 else EARTH[1] if best > .4 or j == 2 else EARTH[2]
            elif best < 1: p[x, y] = veil(EARTH[1], 150) if crumb > .4 else NONE
            elif best < 2.3 and crumb > (.5, .58, .68, .8)[j]: p[x, y] = SOD[3 if crumb > .86 else 2 if crumb > .7 else 1] if noise(x // 3, y // 2, 2) < .6 else EARTH[3 if crumb > .75 else 2]
            elif best < 3.6 - j * .5 and j < 2 and soft(x / 4.4, y / 3, 2) > .56: p[x, y] = (14, 26, 36, 110)
    return tidy(im, 3)


# The haunting -------------------------------------------------------------------------------------------------------------------
HOLLOW = (20, 14, 46, 255)


def ghost_cloth(x, y, ph, gx=29.0, bob=0.0, k_arm=True):
    """An old patterned cloth with something under it: round on top, falling in folds, torn at its hem. Returns a colour or None."""
    y -= bob; X = x - gx + math.sin(ph + y * .08) * 1.3 * clamp((y - 24) / 50); A = abs(X)
    if y < 7.5: return None
    half = math.sqrt(max(0, 225 - (y - 23) ** 2)) if y < 23 else 15 + (y - 23) * .13 + 1.5 * math.sin(y * .23 + ph) * (y - 23) / 50
    hem = 74.5 + 2.6 * math.sin(X * .62 + ph) + 1.6 * math.sin(X * 1.37 + 1 + ph * 2) - bob
    rip = frac((X + 43 + 2 * math.sin(ph)) / 8.7)
    if rip < .2: hem -= 7.5 * (1 - abs(rip / .2 * 2 - 1))          # its hem is torn
    arm = None
    if k_arm and 8 < X < 27:          # the arm that holds the light, the cloth hangs from it
        top = 40.5 - (X - 8) * .2 - 3.4 * math.sqrt(max(0, 1 - ((X - 17) / 10.5) ** 2)); low = 44 + 11 * (1 - (X - 8) / 19) ** 1.3 + 1.4 * math.sin(X * 1.1 + ph)
        if top < y < low and X > half - 1: arm = SHEET[5 if y < top + 1.6 else 4 if y < top + 5 else 2 if y > low - 1.5 or frac((X + y * .4) / 4.2) < .25 else 3]
    if arm: return arm
    if A > half or y > hem: return None
    if math.hypot((A - 5.6) / 3.0, (y - 22.5 + (A - 5.6) * .25 * (1 if X > 0 else 1)) / 4.3) < 1: return HOLLOW if y < 24.6 else VIO[1]          # hollow eyes
    if math.hypot(X / 2.3, (y - 31.5) / 2.9) < 1: return HOLLOW
    fold = math.sin(X * .52 + .9 * math.sin(y * .07 + ph)) * clamp((y - 27) / 26); edge = half - A
    tone = 5 if fold > .62 or (y < 23 and X < -2 and edge > 2.5 and math.hypot(X + 5, y - 16) < 6.5) else 2 if fold < -.78 else 3 if fold < -.3 else 4
    if edge < 2.2 and X > 0: tone = min(tone, 2)
    elif edge < 4.2 and X > 0: tone = min(tone, 3)
    if hem - y < 1.5: tone = min(tone, 3)
    if y > 37:          # what was printed on it has faded
        u, v = (X + y * .55) / 9.5, (y - X * .55) / 9.5
        if abs(frac(u) - .5) + abs(frac(v) - .5) < .17: return SHEET[1 if tone > 2 else 0]
        band = hem - y - 2.2 * math.sin(X * .62 + ph + .4)
        if 5.2 < band < 6.6 or (7.4 < band < 10.4 and frac(X / 4.6) < .46 and abs(band - 8.9) < 1.5 - abs(frac(X / 4.6) / .46 - .5) * 2.6): return SHEET[1]
    return SHEET[tone]


def candle(x, y, cx, cy, flick):
    """A brass candlestick with a burning candle. (cx, cy): the middle of its dish."""
    X, Y = x - cx, y - cy; A = abs(X)
    lean = (0, .5, 1, .3, -.6, -.3)[flick]; high = (8.5, 9.5, 8, 9, 10, 8.5)[flick]; f = (-12.5 - Y) / high
    if 0 <= f <= 1:
        wide = 2.7 * math.sin(f ** .62 * math.pi) ** .8 + .25; off = abs(X - lean * f * 2.2)
        if off < wide: return BLAZE[4] if off < wide * .34 and f < .5 else BLAZE[3] if off < wide * .62 and f < .72 else BLAZE[2] if off < wide - .8 else BLAZE[1]
    if -12.6 <= Y < -1 and A < 1.6: return CREAM[4 if X < 0 else 3] if Y > -11.2 or A < .5 else None
    if -11 < Y < -7 and 1.5 <= X < 2.5 and Y < -8 + noise(flick // 9, 2): return CREAM[3]          # wax runs down
    if Y >= -1 and math.hypot(X / 6.2, (Y - .2) / 1.9) < 1: return BRASS[4 if X < -1.5 and Y < .4 else 3 if Y < .9 else 2]
    if 1.5 < Y < 9 and A < (2.4 if 3.4 < Y < 5.6 else 1.2): return BRASS[3 if X < 0 else 2]
    if 8.4 <= Y < 10.5 and A < 3.6: return BRASS[2 if X < 0 else 1]
    return None


def poltergeist(frame, k=1.0):
    ph = TAU * frame / 6; bob = round(1.2 * math.sin(ph)); w, h = 68, 80; hx, hy = 53.5, 33 + bob
    im = lined(render(w, h, lambda x, y: ghost_cloth(x, y, ph, bob=bob), k), SHEET[0])
    light = render(w, h, lambda x, y: (255, 208, 110, 110) if math.hypot(x - hx, y - hy + 17) < 8.3 + (frame % 2) * .8 and (int(x) + int(y)) % 2 == 0 else None, k, least=0)
    stick = lined(render(w, h, lambda x, y: candle(x, y, hx, hy, frame), k), BRASS[0])
    hand = lined(render(w, h, lambda x, y: SHEET[5 if y < hy + 4 else 3] if math.hypot((x - hx) / 4.3, (y - hy - 5.6) / 3.1) < 1 else None, k), SHEET[0])          # its hand under the cloth
    out = under(im, light); over(out, stick); over(out, hand)
    return out


def spook_hit(frame):
    """A cold breath: wisps of cloth wind around two hollow eyes and tear apart."""
    side = 48; m = side / 2; im, p = blank(side, side); far = (5, 9, 12, 15, 18, 20)[frame]; thick = (2.6, 2.6, 2.3, 1.9, 1.4, 1.0)[frame]
    for y in range(side):
        for x in range(side):
            dx, dy = x + .5 - m, y + .5 - m; r = math.hypot(dx, dy); a = math.atan2(dy, dx) - frame * .5
            if frame in (1, 2):
                eye = math.hypot((abs(dx) - 4.2) / 2.5, (dy + 1.5 + abs(dx) * .12) / 3.6)
                if eye < 1 and frame < 3: p[x, y] = HOLLOW; continue
                if eye < 1.5: p[x, y] = SHEET[4 if frame < 3 else 2]; continue
                if frame < 3 and math.hypot(dx / 1.9, (dy - 7.5) / 2.3) < 1: p[x, y] = HOLLOW; continue
            for j in range(3):          # three arcs that open like a spiral
                t = ((a - j * TAU / 3 - .4 * j) % TAU) / (TAU * (.27 if frame else .2))
                if t > 1: continue
                R = far * (.72 + .5 * t) + j * 1.2; wide = thick * math.sin(t * math.pi) ** .7 * (1.25 - .2 * j)
                if frame >= 4 and noise(int(t * 6), j, frame) < .28 * (frame - 3): continue
                d = abs(r - R)
                if d < wide: p[x, y] = SHEET[1] if d > wide - .95 else COLD[3] if d > wide * .45 else SHEET[5]
            if frame == 0 and (abs(dx) + abs(dy) * 2.4 < 8 or abs(dy) + abs(dx) * 2.4 < 8): p[x, y] = SHEET[5] if abs(dx) + abs(dy) < 4 else COLD[3]
    return lined(tidy(im, 3), SHEET[0]) if frame < 1 else tidy(im, 3)


GROUPS = ((-56, -34, .26), (44, -50, -.52), (66, 30, .13), (-8, 56, -.22), (-74, 40, .9), (2, -2, -.07))          # groups of boards: where, how they lie
BOARD = 10.5


def rug_at(X, Y):
    """The torn carpet seen from above: None, or which part of it lies there."""
    u, v = turned(X, Y, -20, 10, .3); a, b = 44, 26
    u += (soft(X / 14, Y / 11, 4) - .5) * 7; v += (soft(X / 12 + 4, Y / 13, 5) - .5) * 6
    if abs(v) > b or abs(u) > a + 3.5: return None
    if fbm(X / 21 + 2, Y / 17, 9) > .64 or u * .8 + v > 44: return None          # torn
    if abs(u) > a: return 4 if frac(v / 2.6) < .5 else None          # its fringe
    edge = min(a - abs(u), b - abs(v))
    if edge < 1.2: return 0
    if edge < 3.4: return 4
    if edge < 5: return 1
    lat = abs(frac(u / 15) - .5) + abs(frac(v / 13) - .5)
    return 4 if lat < .1 else 3 if lat < .22 else 1 if abs(lat - .4) < .035 else 2


@functools.lru_cache(None)
def spook_floor(size):
    """Per pixel: (kind, how far out, tone, key of its board). kind: 0 nothing, 1 board, 2 gap, 3 hole, 4 carpet."""
    w, h = size; mx, my = w / 2, h / 2; out = []; turn = [(math.cos(a), math.sin(a)) for _, _, a in GROUPS]
    for y in range(h):
        for x in range(w):
            X, Y = x + .5 - mx, (y + .5 - my) / FLAT; q = math.hypot(X, Y) / 101
            if q > 1.12: out.append((0, q, 0, 0)); continue
            wx, wy = X + (soft(x / 13, y / 9, 11) - .5) * 30, Y + (soft(x / 11 + 7, y / 10, 12) - .5) * 30; near = sorted((math.hypot(wx - gx, wy - gy), g) for g, (gx, gy, _) in enumerate(GROUPS))[:2]; g = near[0][1]; gx, gy, _ = GROUPS[g]; c, s = turn[g]
            u, v = (X - gx) * c + (Y - gy) * s, -(X - gx) * s + (Y - gy) * c
            bi = math.floor(v / BOARD); long = 44 + 22 * noise(g, bi, 1); shift = noise(g, bi, 2) * long; ui = math.floor((u + shift) / long); fv = v - bi * BOARD; fu = u + shift - ui * long
            uc, vc = (ui + .5) * long - shift, (bi + .5) * BOARD; bx, by = gx + uc * c - vc * s, gy + uc * s + vc * c
            qb = math.hypot(bx, by) / 101 + (noise(g, bi, ui, 3) - .5) * .2; key = (g * 31 + bi * 7 + ui * 13) % 997
            there = qb < .9 and noise(g, bi, ui, 7) > .17; rug = rug_at(X, Y) if q < .9 else None
            if rug is not None and (there or q < .7): out.append((4, q, rug, key)); continue
            if not there: out.append((3 if q < .74 and qb < .86 else 0, q, 0, key)); continue
            jag = 1.1 + (3.2 * noise(g, bi, ui, int(fv / 2), 4) if noise(g, bi, ui, 9) < .45 else 0)
            if (near[1][0] - near[0][0]) / 2 < 1.1: out.append((5, max(q, qb), 0, key)); continue
            if fv < 1.15 or fu < jag or long - fu < .4: out.append((2, max(q, qb), 0, key)); continue
            tone = 3 + (noise(g, bi, ui, 5) > .78) - (noise(g, bi, ui, 5) < .3)
            if fv < 2.7: tone += 1
            elif fv > BOARD - 2.1: tone -= 1
            elif noise(int(fu / 7), int(fv / 1.6), g, bi) < .2: tone -= 1          # the grain
            if abs(fu - jag - 2.5) < .8 and abs(fv - 5.5) < 2.6 and int(fv) % 3 == 0: tone = 0          # nails
            out.append((1, qb, clamp(tone, 1, 5), key))
    return out


@functools.lru_cache(None)
def spook_web(frame, size=(208, 150)):
    """An old floor: boards that lie at all angles and are broken, a torn carpet. Cold light comes up through the gaps, a shadow wanders."""
    w, h = size; mx, my = w / 2, h / 2; floor = spook_floor(size); grown, beat, fade = stage(frame, 4, 4); im, p = blank(w, h); reach = grown * 1.02 if frame < 4 else 9
    sa = TAU * (beat or 0) / 4 + .6; shx, shy = mx + math.cos(sa) * 46, my + math.sin(sa) * 30
    for y in range(h):
        for x in range(w):
            kind, q, tone, key = floor[y * w + x]
            if not kind or q > reach: continue
            if fade and noise(key, 5) < (.3, .62)[fade - 1]: continue
            shade = beat is not None and math.hypot((x - shx) / 40, (y - shy) / 24) + (soft(x / 8, y / 6, 2) - .5) * .5 < 1
            if kind == 1:
                if beat is not None and key % 4 == beat and noise(key, 2) < .3: tone = min(5, tone + 1)          # a board lifts and creaks
                p[x, y] = PLANK[max(1, tone - shade - (fade > 0))]
            elif kind == 4: p[x, y] = RUG[max(0, tone - shade - (fade > 0))]
            elif kind == 5: p[x, y] = PLANK[0]
            else:
                wave = frac(q * 1.6 - (beat or 0) / 4) if beat is not None else .6
                glow = (2 if wave < .3 else 1 if wave < .55 else 0) + (kind == 2 and frame == 3) - fade * 2 - (frame < 3)
                if kind == 3: v = soft(x / 5, y / 3.5, 6); glow += (v > .62) - (v < .36) - 1
                p[x, y] = PLANK[0] if glow < 0 else COLD[min(4, glow)]
    return tidy(im, 3)


# The landslide ------------------------------------------------------------------------------------------------------------------
def fir_tone(u, v, long, seed):
    """A fir tree that lies along u, its roots at 0. Returns a colour or None."""
    if u < -7 or u > long + 1: return None
    if u < 2:          # the root ball and its roots
        r = math.hypot(u + 1.5, v)
        if r < 4.2: return EARTH[1 if r > 3 or noise(int(u), int(v), seed) < .3 else 2]
        a = math.atan2(v, u + 1.5)
        if r < 8.5 and abs(u + 1.5) > 1 and u < -1 and frac(a * 2.2 + seed * .3) < .24: return EARTH[3 if r < 6.5 else 2]
        return None
    start = long * .2
    if u > start:
        high = 5.6; k = math.floor((u - start) / high); f = (u - start) / high - k; base = (long * .31) * max(0.0, 1 - (start + k * high) / long) ** .75 + 2.2
        half = base * (1 - f * .78) + .9 * noise(int(u * 1.3), seed, 1 if v > 0 else 2) - .4
        if abs(v) < half:
            if abs(v) > half - 1.1 or f < .12: return FIR[1]
            return FIR[4 if v < -half * .25 and f > .5 and noise(int(u), int(v), seed) < .35 else 3 if v < 0 and f > .3 else 2 if v < half * .45 else 1]
    if abs(v) < 1.7 - u / long * .9: return EARTH[3 if v < -.3 else 2]          # its trunk
    return None


FIRS = ((48, 3, -.98, 40, 1), (74, 2, -.42, 34, 2), (26, 2, -1.85, 22, 3))          # where on the slide, how deep in it, which way, how long
STONES = ((106, 52, 7.5, 0.0), (78, 72, 6.0, 2.1), (48, 72, 5.0, 4.0), (114, 78, 4.2, 1.0))
LEAN = .3


def slide_top(x, frame):
    """How high the earth stands there."""
    u = (x - 8) / 110
    if u < 0 or u > 1: return 0
    env = lerp(.1, 1, (u / .74) ** 1.25) if u < .74 else math.sqrt(max(0, 1 - ((u - .74) / .26) ** 2.2))
    return 58 * env * (.84 + .3 * wrap(x / 12 + frame, 3, 5, 6)) + 2


def landslide(frame):
    """Earth that rolls to the right and takes along what stood on it: fir trees, boulders, sods. Its front breaks, dust trails behind."""
    w, h = 124, 92; size = (w, h); ph = TAU * frame / 6; base = h - 1
    def trees(x, y):
        for bx, deep, way, long, seed in FIRS:
            high = slide_top(bx, frame); by = base - high + deep; a = way + .09 * math.sin(ph + seed * 2)
            u, v = turned(x, y, bx + high * LEAN, by, a)
            c = fir_tone(u, v, long, seed)
            if c: return c
        return None
    def earth(x, y):
        low = base - y; x -= low * LEAN; top = base - slide_top(x, frame)          # it leans forward, its front hangs over
        if y < top: return None
        deep = y - top; front = clamp((x - 80) / 22)
        hole = wrap(x / 9 + frame, y / 7, 8, 6) + wrap(x / 4 + frame * 2, y / 3.4, 9, 12) * .3
        if hole < .4 + front * .2 and (deep < 15 or low < 9 or front > .2) and deep > 1.5: return None          # it is loose: holes
        if low < 1 + 5.5 * soft(x / 3.3 + frame * 2, 1, 3) ** 1.5: return None          # a ragged foot
        clod = wrap(x / 5.5 + frame, y / 4.2, 4, 12) * .7 + noise(int(x) // 2, int(y) // 2, 6) * .3
        if deep < 3.6 and wrap(x / 15 + frame, 1, 7, 6) > .42 and x < 100: return SOD[4 if deep < 1.2 and clod > .5 else 3 if deep < 2 else 2 if deep < 2.9 else 1]          # sods ride on it
        if deep < 1.6: return EARTH[5]          # a lit crest, a dark underside
        rel = deep / (deep + low + 1); tone = 4 if deep < 4.5 or rel < .2 else 3 if rel < .5 else 2 if rel < .78 and low > 6 else 1
        if hole < .47 + front * .2 and tone > 1: tone -= 1          # the rims of its holes
        elif clod > .86 and tone < 4: tone += 1
        elif clod < .16 and tone > 1: tone -= 1
        return EARTH[tone]
    def stones(x, y):
        for j, (sx, sy, r, turn) in enumerate(STONES):
            a0 = ph + turn; cx, cy = sx + math.cos(a0) * 3.5, sy + math.sin(a0) * 3.0; dx, dy = x - cx, y - cy; d = math.hypot(dx, dy)
            if d > r + 2: continue
            a = math.atan2(dy, dx) - a0; edge = r * (.78 + .22 * math.cos(a * 3 + j) + .1 * math.cos(a * 5 + j * 2))
            if d < edge:
                light = (-dx - dy * 1.3) / r
                return STONE[1 if d > edge - 1.1 and light < 0 else 5 if light > .9 else 4 if light > .35 else 3 if light > -.3 else 2] if abs(math.cos(a * 2 + j) * d - r * .3) > .6 or d > edge - 2 else STONE[1]
        return None
    im = lined(render(w, h, trees), FIR[0]); over(im, lined(render(w, h, earth, least=4), EARTH[0])); over(im, lined(render(w, h, stones), STONE[0])); p = im.load()
    for j in range(6):          # clods that break off its front
        t = frac(frame / 6 + j * .37); x = 108 + t * (8 + 4 * noise(j, 1)) + j % 3 * 2; y = 40 + j * 5 + t * t * (26 + j * 4)
        if x > w - 4 or y > h - 4: continue
        for i in range(-2, 3):
            for k in range(-2, 2):
                if abs(i) + abs(k) * 1.2 < 2.6 + (j % 2) * .5: put(p, size, int(x) + i, int(y) + k, EARTH[0] if abs(i) + abs(k) * 1.2 > 1.6 + (j % 2) * .5 else EARTH[4 if k < 0 else 2], True)
    back, q = blank(w, h); dust(q, size, 24, base, 26, 40, ph, 5 + frame % 2, thin=-.03); tidy(back, 4)
    return under(im, back)


def slide_hit(frame):
    """Earth and stones are thrown up and fall."""
    w, h = 48, 44; im, p = blank(w, h); cx, cy = 24, 36; grow = (.5, .8, 1, 1.08, 1.12, 1.15)[frame]; hollow = (0, 0, .3, .52, .7, .84)[frame]
    for y in range(h):
        for x in range(w):
            dx, dy = x + .5 - cx, (y + .5 - cy) * 1.15; r = math.hypot(dx, dy) / 30; a = math.atan2(dy, dx)
            if a > .25 or a < -math.pi - .25 or r > 1.2: continue
            q = (a + math.pi + .3) * 1.7; k = math.floor(q); s = q - k; long = (.4 + .6 * noise(k, 3)) * grow; edge = long * (1 - abs(2 * s - 1) ** 1.6) + .08
            if r > edge or r < hollow * (.7 + .5 * noise(k, 5)): continue
            if frame > 2 and noise(x // 3, y // 3, frame) < .22 * (frame - 2): continue
            v = noise(x // 2, y // 2, 2)
            p[x, y] = EARTH[0] if edge - r < .05 else SOD[2] if noise(k, 9) < .3 and r > long * .6 else EARTH[4 if v > .75 else 3 if v > .4 else 2]
    for j in range(4):          # stones
        t = frame / 5; a = -2.5 + j * .62; far = 8 + 22 * t; x, y = int(cx + math.cos(a) * far), int(cy + math.sin(a) * far * .9 + t * t * 14 - 3)
        if frame and 3 < x < w - 4 and 3 < y < h - 4:
            for i, k, c in ((0, 0, STONE[4]), (1, 0, STONE[3]), (0, 1, STONE[2]), (1, 1, STONE[1]), (-1, 0, STONE[0]), (-1, 1, STONE[0]), (2, 0, STONE[0]), (2, 1, STONE[0]), (0, -1, STONE[0]), (1, -1, STONE[0]), (0, 2, STONE[0]), (1, 2, STONE[0])): put(p, (w, h), x + i, y + k, c, True)
    return tidy(im, 3)


def slide_trail(frame, size=(84, 44)):
    """A strip of churned earth that the slide leaves behind."""
    w, h = size; mx, my = w / 2, h / 2; im, p = blank(w, h); shown = (.42, .78, 1, 1, 1, 1, 1, 1, 1)[frame]; gone = (0, 0, 0, 0, 0, 0, .3, .52, .74)[frame]
    for y in range(h):
        for x in range(w):
            X, Y = (x + .5 - mx) / 40, (y + .5 - my) / FLAT / 24
            if abs(X) >= 1 or (X + 1) / 2 > shown + (noise(y // 2, 4) - .5) * .12: continue
            half = (1 - abs(X) ** 3.2) ** .5 * (.74 + .3 * soft(x / 9, 2, 3)); d = abs(Y + (soft(x / 13, 1, 2) - .5) * .3) / half
            if d > 1 + .22 * (soft(x / 2.6, y / 2.2, 6) - .3): continue
            if gone and soft(x / 5, y / 3.6, 8) * .7 + noise(x // 2, y // 2, 3) * .3 < gone: continue
            ridge = frac((y + 5 * soft(x / 11, y / 9, 7)) / 4.6); clod = soft(x / 2.7, y / 2.1, 5)
            if d > .86: c = SOD[2 if clod > .6 else 1] if clod > .42 and d > .93 else EARTH[1]
            else: c = EARTH[1] if ridge < .22 else EARTH[4 if clod > .76 and frame < 6 else 3 if ridge < .5 or clod > .62 else 2]
            p[x, y] = c if frame < 7 else EARTH[max(1, EARTH.index(c) - 1)] if c in EARTH else SOD[1]
    return tidy(im, 3)


STEPS = ((-12, -48, 60), (26, -25, 76), (-24, -1, 84), (18, 24, 70), (-8, 46, 48))          # the terraces: the middle of each rim, how far it reaches to both sides


@functools.lru_cache(None)
def slide_web(frame, size=(208, 150)):
    """A slope that has slipped: terraces of bare earth below torn rims of grass, roots hang out of them. One after the other slips on."""
    w, h = size; mx, my = w / 2, h / 2; grown, beat, fade = stage(frame, 4, 4); im, p = blank(w, h); reach = grown * 1.05 if frame < 4 else 9
    for y in range(h):
        for x in range(w):
            X, Y = x + .5 - mx, y + .5 - my; a = math.atan2(Y / FLAT, X); q = math.hypot(X / 101, Y / 72) / lobed(a, 4, .2)
            if q > 1.1 or q > reach + (soft(x / 7, y / 5, 9) - .5) * .2: continue
            rough = fbm(x / 11, y / 8, 3); c = None
            if q < .7 + .34 * rough and not (fbm(x / 19 + 5, y / 13, 8) > .66 and q > .3) and not (fade and soft(x / 6, y / 4, 12) < fade * .3):
                furrow = frac((y + 6 * soft(x / 14, y / 10, 2)) / 5.4); clod = soft(x / 2.8, y / 2.2, 6)
                c = EARTH[1 if furrow < .2 else 4 if clod > .8 else 3 if clod > .6 else 2]
                if q > .62 + .34 * rough: c = EARTH[1]
            for k, (cx, y0, span) in enumerate(STEPS):
                s = (X - cx) / span
                if abs(s) >= 1: continue
                slip = 1.6 if beat is not None and k % 4 == beat else 0
                dy = Y - (y0 + 19 * s * s + (k % 2 - .5) * 11 * s + 3.4 * (soft(x / 10, k, 5) - .5) + slip); high = (10.5 + (k % 2) * 2) * (1 - s * s) ** .7 + slip
                if dy < -5.5 or dy > high + 3.5: continue
                tuft = 2.2 + 2.6 * noise(x // 2, k, 1)
                if -tuft < dy < 0:
                    if fade < 2: c = SOD[1 if dy > -1 else 4 if dy < -tuft + 1 and noise(x // 2, k, 2) < .5 else 3 if dy < -tuft + 2.2 else 2]
                elif 0 <= dy < high:
                    root = noise(x, k, 3) < .085 and dy < high * (.45 + .5 * noise(x, k, 4)) and dy > 1
                    streak = soft(x / 2.6, dy / 3.5, 6 + k)
                    c = EARTH[0] if dy > high - 1.2 else DUST[2 if dy < 4 else 1] if root else EARTH[1] if dy < 1.6 else EARTH[5 if slip and dy < 3.4 else 4 if streak > .74 else 2 if streak < .42 else 3]
                    if fade == 2 and streak < .5: c = EARTH[1]
                elif high <= dy < high + 3.5 and soft(x / 2.4, y / 2, 7 + k) > .5 + dy / 30 and abs(s) < .92: c = EARTH[4 if slip else 3]          # what has crumbled off
            if c: p[x, y] = c
    return tidy(im, 3)


# The trance ---------------------------------------------------------------------------------------------------------------------
def watch_tone(u, v, lit, spin):
    """A golden pocket watch, its middle at 0, its crown towards -v. lit: where the light comes from, as a point on its rim."""
    r = math.hypot(u, v)
    if r > 17:
        if -21.5 < v < -16 and abs(u) < 2.7: return GOLDEN[4 if u < -.8 else 3 if u < 1.2 else 2]          # the crown
        bow = math.hypot(u, v + 25)
        if 2.3 < bow < 4.4: return GOLDEN[4 if u < 0 and v < -25 else 3 if bow > 3 else 2]
        return None
    side = (u * lit[0] + v * lit[1]) / max(1, r)
    if r > 13.6: return GOLDEN[1] if r > 16.1 and side < .3 or r < 14.3 else GOLDEN[5] if side > .8 and r < 16 else GOLDEN[4] if side > .2 else GOLDEN[3] if side > -.5 else GOLDEN[2]
    a = math.atan2(v, u); hour = round(a / (TAU / 12)); da = abs(a - hour * TAU / 12) * r; quarter = hour % 3 == 0
    for turn, long, wide in ((spin, 10.5, 1.1), (spin / 12 + 2.2, 7, 1.4)):          # its hands
        hu, hv = u * math.cos(turn) + v * math.sin(turn), -u * math.sin(turn) + v * math.cos(turn)
        if -2 < hu < long and abs(hv) < wide * (1 - max(0, hu - long * .5) / long * 1.4) + (.9 if long * .5 < hu < long * .7 else 0): return VIO[0]
    if r < 1.8: return GOLDEN[2]
    if (9.3 if quarter else 10.6) < r < 12.8 and da < (1.25 if quarter else .7): return VIO[1]
    if abs(r - 7.3) < .6 and frac(a * 10 / TAU) < .62: return PINK[2]
    if r < 3.3 + 1.7 * math.cos(a * 6 + spin): return PINK[3] if r > 2.6 else GOLDEN[3]
    return DIAL[0] if r > 12.9 else DIAL[3] if side > .35 and r > 8.5 else DIAL[1] if side < -.55 and r > 6 else DIAL[2]


def pendulum_at(swing, long, big, spin, glow=0.0, way=0.0, size=(112, 136), pivot=(56, 5)):
    """The watch on its chain. swing: how far it has swung to the side; way: how fast and where to, for the light it draws behind it."""
    w, h = size; px, py = pivot; c, s = math.cos(swing), math.sin(swing)          # along the chain: (-s, c)
    def tone(x, y):
        dx, dy = x - px, y - py; along = -dx * s + dy * c; off = dx * c + dy * s
        u, v = off / big, (along - long) / big
        if v > -30:
            t = watch_tone(u, v, (-.7 * c - .7 * s, .7 * s * 0 - .7 * c), spin)
            if t: return t
        if 0 <= along < long - 27 * big:          # the chain
            f = frac(along / 4.6); i = int(along / 4.6)
            if i % 2 == 0:
                e = ((f - .5) * 4.6 / 2.7) ** 2 + (off / 1.9) ** 2
                if .22 < e < 1: return GOLDEN[4 if off < 0 else 3]
            elif abs(off) < .8: return GOLDEN[2]
        return None
    im = lined(render(w, h, tone), GOLDEN[0])
    if abs(way) > .05:          # the light it has drawn through the air
        back, p = blank(w, h); span = .3 + abs(way) * .6; sign = 1 if way > 0 else -1
        for y in range(h):
            for x in range(w):
                dx, dy = x + .5 - px, y + .5 - py; rad = math.hypot(dx, dy); ang = math.atan2(dx, dy)          # 0 = straight down, positive to the right
                t = (swing * -1 - ang * -1) * sign if False else (ang - (-swing)) * -sign          # how far behind the watch
                if t < 0 or t > span: continue
                t /= span; d = abs(rad - long); wide = 17 * big * (1 - t) ** .6
                if d > wide: continue
                lane = frac((rad - long) / 6.2 + .5); tear = soft(ang * 22, rad / 5, 5)
                if lane < .16 + t * .3 or tear < t * .55: continue          # ribbons with gaps between them
                p[x, y] = PINK[4] if t < .4 and d < wide * .6 else PINK[3] if t < .62 else veil(PINK[2], 170) if t < .82 else veil(DUSK[2], 170)
        im = under(im, lined(tidy(back, 4), veil(DUSK[1], 170)))
    p = im.load()
    for j in range(int(glow)):
        a = j * 2.4 + glow; x, y = int(px - s * long + math.cos(a) * 24 * big), int(py + c * long + math.sin(a) * 22 * big)
        if 3 < x < w - 3 and 3 < y < h - 3: glint(p, size, x, y, j % 2 == 0, (WHITE, PINK[3]))
    return im


@functools.lru_cache(None)
def pendulum(frame):
    if frame < 4: return pendulum_at(0, (48, 76, 98, 104)[frame], (.6, .9, 1.25, 1.25)[frame], .6, (3, 4, 5, 7)[frame])
    if frame < 10:
        ph = TAU * (frame - 4) / 6
        return pendulum_at(-.38 * math.sin(ph), 104, 1.25, .6 + (frame - 4) * TAU / 6, 0, math.cos(ph))
    j = frame - 10
    return broken(pendulum_at(0, 104 - 4 * j, 1.25 - .1 * j, .6, 4 + j), (.56, .32)[j], 7 + j, 5, lambda c, x, y: c if c[3] < 255 or noise(x // 2, y // 2, 4) < .5 - .2 * j else PINK[3 if sum(c[:3]) > 420 else 1])


def trance_wave(frame):
    """Veils rise out of the ground and wind around what stands there, then they lift off."""
    w, h = 68, 72; im, p = blank(w, h); cx = w / 2; base = h - 1
    top = (56, 38, 20, 6, 5, 5, 5, 5, 4, 3, 2)[frame]; low = (base,) * 8 + (58, 40, 22); low = low[frame]; fade = max(0, frame - 7)
    for z_front in (False, True):
        for y in range(top, int(low) + 1):
            up = (base - y) / 66; R = 21 - 7 * up
            for j in range(3):
                turn = y * .125 + j * TAU / 3 + frame * .82 + .5 * math.sin(y * .05 + j)
                z = math.cos(turn)
                if (z > 0) != z_front: continue
                if noise((y + frame * 4 + j * 5) // 13, j, 3) < .1 + fade * .12: continue          # gaps
                mid = cx + R * math.sin(turn); end = min(1, (y - top + 1) / 9, (low - y + 1.5) / (3 if low == base else 9))
                half = (2.7 if z_front else 2.0) * math.sqrt(1 + (R * .125 * z) ** 2) * end * (1 - fade * .16) * (.75 + .35 * math.sin(y * .21 + j * 2))
                for x in range(max(0, int(mid - half - 1)), min(w, int(mid + half + 2))):
                    d = abs(x + .5 - mid)
                    if d > half + .3: continue
                    if z_front: p[x, y] = PINK[1] if d > half - 1 and half > 1.6 else PINK[5] if d < half * .3 and z > .5 else PINK[4] if z > .3 and d < half * .62 else PINK[3] if d < half * .7 else PINK[2]
                    elif not p[x, y][3]: p[x, y] = veil(DUSK[0], 170) if d > half - .9 else veil(DUSK[2], 170) if z > -.6 else veil(DUSK[1], 170)
    if 2 <= frame <= 8:
        for j in range(4):
            y = int(top + 6 + noise(j, frame, 1) * (low - top - 12)); x = int(cx + (noise(j, frame, 2) - .5) * 44)
            if not p[x, y][3]: glint(p, (w, h), x, y, j == 0, (WHITE, PINK[4]))
    return tidy(im, 3)


def hand_tone(u, v, long):
    """An ornate hand of a clock that lies along u."""
    r = math.hypot(u, v)
    if r < 3.6: return GOLDEN[3 if v < 0 else 2] if r > 1.6 else None
    if u < 0: return GOLDEN[2] if u > -7 and abs(v) < 1.6 - (-u) * .2 else None
    if u > long: return None
    a, b = long * .56, long * .8
    if a < u < b and abs(v) < 3.3 * (1 - abs(u - (a + b) / 2) / ((b - a) / 2)): return GOLDEN[4 if v < -.4 else 3 if abs(v) < 1 and abs(u - (a + b) / 2) < 1.5 else 2] if abs(v) > .8 or abs(u - (a + b) / 2) > 2 else None
    return GOLDEN[4 if v < 0 else 2] if abs(v) < 1.3 * (1 - (u - b) / (long - b) * .8 if u > b else 1) else None


HANDS = ((-50, -26, .5, 40), (46, -40, 2.5, 32), (50, 34, -.6, 36), (-26, 40, 3.5, 30))          # where, which way, how long


@functools.lru_cache(None)
def trance_ground(size):
    """Per pixel of the marbled ground: None, or (how far out, where in its bands, how near its rim)."""
    w, h = size; mx, my = w / 2, h / 2; out = []
    for y in range(h):
        for x in range(w):
            X, Y = x + .5 - mx, (y + .5 - my) / FLAT; q = math.hypot(X, Y) / 102 / lobed(math.atan2(Y, X), 9, .22)
            if q > 1.05: out.append(None); continue
            hole = fbm(X / 27 + 3, Y / 23, 7); rim = .58 + .62 * hole - q
            if rim < 0 or (hole < .33 and q > .25): out.append(None); continue
            wx = X + 60 * (fbm(X / 44, Y / 36, 1) - .5); wy = Y + 60 * (fbm(X / 40 + 9, Y / 42, 2) - .5)
            out.append((q, wx * .026 + wy * .04 + 1.5 * fbm(wx / 34, wy / 30, 3), min(rim, (hole - .33) * 1.4 if q > .25 else 9)))
    return out


BANDS = ((.1, 0), (.26, 2), (.4, 3), (.5, 4), (.66, 5), (.73, 6), (.82, 4), (.92, 2), (1.01, 1))


@functools.lru_cache(None)
def trance_web(frame, size=(208, 150)):
    """The ground runs into marbled waves that flow, a few hands of clocks float on it."""
    w, h = size; mx, my = w / 2, h / 2; ground = trance_ground(size); grown, beat, fade = stage(frame, 4, 4); im, p = blank(w, h); reach = grown * 1.02 if frame < 4 else 9
    for y in range(h):
        for x in range(w):
            g = ground[y * w + x]
            if not g or g[0] > reach + (soft(x / 8, y / 6, 4) - .5) * .3: continue
            q, band, rim = g
            if fade and rim < fade * .09: continue
            f = frac(band - (beat or 0) / 4 - grown * .5 + (.25 if fade else 0))
            tone = next(t for edge, t in BANDS if f < edge)
            if frame < 4 and q > reach - .12: tone = min(6, tone + 2)
            c = MARBLE[max(0, tone - fade)]
            p[x, y] = MARBLE[0] if rim < .035 else veil(c, 170) if rim < .075 and tone < 3 else c
    tidy(im, 3)
    if frame >= 2 and fade < 2:
        top, shade = blank(w, h)[0], blank(w, h)[0]; tp, sp = top.load(), shade.load()
        for j, (hx, hy, way, long) in enumerate(HANDS[:4 if frame >= 3 else 2]):
            a = way + (.3 * math.sin(TAU * (beat or 0) / 4 + j * 1.7) if beat is not None else 0); cx, cy = mx + hx, my + hy * FLAT; lift = 3 + (((beat or 0) + j) % 4 in (1, 2))
            for y in range(max(0, int(cy - long - 4)), min(h, int(cy + long + 8))):
                for x in range(max(0, int(cx - long - 4)), min(w, int(cx + long + 4))):
                    u, v = turned(x + .5, cy + (y + .5 - cy) / FLAT, cx, cy, a); c = hand_tone(u / 1.45, v / 1.45, long / 1.45)
                    if not c: continue
                    if y - lift >= 0: tp[x, y - lift] = c if not fade else GOLDEN[max(1, GOLDEN.index(c) - 1)]
                    if p[x, y][3]: sp[x, y] = veil(MARBLE[0], 255)
        over(im, shade); over(im, lined(top, GOLDEN[0]))
    return im


def slide_icon():
    """A mound of earth that carries a fir and a boulder."""
    w, h = 46, 42
    def fir(x, y): u, v = turned(x, y, 16, 22, -1.12); return fir_tone(u, v, 23, 1)
    def earth(x, y):
        x -= (h - 1 - y) * .25; u = (x - 21) / 20
        if abs(u) >= 1: return None
        top = h - 1 - 21 * math.sqrt(1 - u * u) * (.78 + .3 * soft(x / 7, 1, 3)) * (.55 + .45 * clamp((u + 1) * 1.2)); deep = y - top
        if deep < 0 or h - 1 - y < 2.5 * noise(int(x) // 2, 3): return None
        if deep < 3 and u < .35: return SOD[3 if deep < 1.2 else 2 if deep < 2.2 else 1]
        clod = soft(x / 3.2, y / 2.6, 4)
        return EARTH[4 if deep < 1.5 or clod > .78 else 3 if clod > .5 else 2 if clod > .28 else 1]
    def stone(x, y):
        dx, dy = x - 33, y - 27; d = math.hypot(dx, dy); a = math.atan2(dy, dx); edge = 6.4 * (.82 + .18 * math.cos(a * 3 + 1))
        if d > edge: return None
        light = (-dx - dy * 1.3) / 6.4
        return STONE[5 if light > .8 else 4 if light > .3 else 3 if light > -.3 else 2]
    im = lined(render(w, h, fir), FIR[0]); over(im, lined(render(w, h, earth), EARTH[0])); over(im, lined(render(w, h, stone), STONE[0]))
    return cropped(im)


def pictures():
    made = {"rage_dragon": ([rage_dragon(i) for i in range(10)], 1, 10), "rage_ray": ([rage_ray(i) for i in range(32)], 32, 1), "rage_hit": ([rage_hit(i) for i in range(6)], 1, 14), "rage_web": ([rage_web(i) for i in range(10)], 1, 10),
            "falcon_stoop": ([falcon_stoop(i) for i in range(2)], 1, 12, True), "stoop_burst": ([stoop_burst(i) for i in range(10)], 1, 15), "aim_mark": ([aim_mark(i) for i in range(9)], 1, 11),
            "poltergeist": ([poltergeist(i) for i in range(6)], 1, 10, True), "spook_hit": ([spook_hit(i) for i in range(6)], 1, 14), "spook_web": ([spook_web(i) for i in range(10)], 1, 9),
            "landslide": ([landslide(i) for i in range(6)], 1, 12, True), "slide_hit": ([slide_hit(i) for i in range(6)], 1, 15), "slide_trail": ([slide_trail(i) for i in range(9)], 1, 8), "slide_web": ([slide_web(i) for i in range(10)], 1, 9),
            "pendulum": ([pendulum(i) for i in range(12)], 1, 8), "trance_wave": ([trance_wave(i) for i in range(11)], 1, 12), "trance_web": ([trance_web(i) for i in range(10)], 1, 8)}
    for name in ("rage_dragon", "rage_web", "aim_mark", "slide_hit", "slide_web", "pendulum"): made[name] = ([tidy(im.copy()) for im in made[name][0]], *made[name][1:])          # nothing stands alone
    return made


def icons():
    falcon = cropped(lined(render(76, 92, lambda x, y: falcon_dive(x, y), .8), BLUE[0])); falcon = falcon.crop((0, falcon.height - 42, falcon.width, falcon.height))          # its head and its folded wings
    return {"DRAGON+NORMAL": cropped(rage_head(16, True, 1.0, 1.0, 0, k=.4)), "FLYING+NORMAL": cropped(falcon), "GHOST+NORMAL": cropped(poltergeist(1, .6)), "GROUND+NORMAL": slide_icon(),
            "NORMAL+PSYCHIC": cropped(pendulum_at(0, 26, .8, .6, size=(48, 48), pivot=(24, 2)))}
