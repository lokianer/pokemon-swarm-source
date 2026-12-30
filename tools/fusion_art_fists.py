"""More pictures of fused attacks for fusion_art.py: the blazing fist, the titan fist, the torrent fist and the third eye.

All of them are drawn by this file, nothing comes from the games. Hands are built from bones: every finger is a limb of its own that
lies over the palm, so each one keeps its line and its light. Fire, rock and water are what the limbs are filled with. The grounds
are fields worked out once: cracks that run one way with clods between them, brush strokes of bristles that run dry, petals drawn
as lines."""
import functools, math, pathlib, random, sys
from PIL import Image, ImageDraw

sys.dont_write_bytecode = True
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from fusion_art import lerp, noise, outlined, ramp, smooth
from fusion_art_tree import put, tidy
from fusion_art_spirits import soft, veil
from fusion_art_glow import around, clamp, loopy

TAU = math.tau
NONE = (0, 0, 0, 0)
WHITE = (255, 255, 255, 255)
FLAT = .72           # the ground is seen from above at an angle: this much as high as wide
# From the line around it to the light.
FIRE = ramp("5c0a0a a81c0c e8500c ff9a1c ffd84a fffad0")
SOOT = ramp("160c0a 2c1c18 483430 6a5248")
EARTH = ramp("24160e 4a3020 71502f 9a7648 c4a06a e6cf9a")
GRASS = ramp("1c4a1c 34802c 62b83c a4e060")
AMBER = ramp("a04808 f08c18 ffd860 fff8c8")
WATER = ramp("0c2a6e 1a55b0 2f86dc 66b8f4 b4e4ff f4fdff")
LOTUS = ramp("2a0c50 5a22a0 9a50e0 d49cff f6e4ff")
GOLD = ramp("5a3408 b07a14 f0c030 fff2a0")
MIND = ramp("3a1070 7a34c8 c070f0 f0b4ff fff0ff")
SCLERA = ((252, 244, 255, 255), (220, 196, 244, 255), (176, 140, 220, 255))


def ease(v): v = clamp(v); return v * v * (3 - 2 * v)
def frac(v): return v - math.floor(v)
def blank(w, h): im = Image.new("RGBA", (w, h)); return im, im.load()
def cropped(im): return im.crop(im.getbbox())


def stage(frame, grow, beat):
    """How far a ground picture has grown (0 to 1), which picture of its loop it shows, how far it has faded (0, 1, 2)."""
    if frame < grow: return (frame + 1) / grow, None, 0
    return 1.0, (frame - grow if frame < grow + beat else None), max(0, frame - grow - beat + 1)


class Shape:
    """Limbs that lie over each other. Every pixel knows the group on top, how deep it lies in it (below 0), how far along and across."""
    def __init__(self, w, h): self.w, self.h = w, h; n = w * h; self.g = [-1] * n; self.d = [9.0] * n; self.u = [0.0] * n; self.v = [0.0] * n; self.r = [0.0] * n

    def limb(self, a, b, ra, rb, group, t0=0.0, t1=1.0, rough=0):
        """`rough`: a seed, the limb is then of blocks of rock."""
        ax, ay = a; ex, ey = b[0] - ax, b[1] - ay; l2 = ex * ex + ey * ey or 1e-9; long = math.sqrt(l2); far = max(ra, rb) * (1.25 if rough else 1) + 1; w = self.w
        g, d = self.g, self.d
        for py in range(max(0, int(min(ay, b[1]) - far)), min(self.h, int(max(ay, b[1]) + far) + 2)):
            qy = py + .5 - ay
            for px in range(max(0, int(min(ax, b[0]) - far)), min(w, int(max(ax, b[0]) + far) + 2)):
                qx = px + .5 - ax; t = (qx * ex + qy * ey) / l2; t = 0.0 if t < 0 else 1.0 if t > 1 else t
                r = ra + (rb - ra) * t; across = (qx * ey - qy * ex) / long
                if rough: r *= .84 + .3 * noise(int(t * long / 6), group, rough) + (.07 if across < 0 else -.03) * (noise(int(t * long / 4), rough) > .5)
                v = math.hypot(qx - ex * t, qy - ey * t) - r
                if v > 0: continue
                i = py * w + px
                if g[i] == group and d[i] <= v: continue
                g[i] = group; d[i] = v; self.r[i] = r; self.u[i] = t0 + (t1 - t0) * t; self.v[i] = across

    def strand(self, points, radii, group, t0=0.0, t1=1.0, bend=6):
        line = smooth(points, bend) if len(points) > 2 else list(points); n = len(line) - 1
        for i in range(n):
            a, b = i / n, (i + 1) / n; q = a * (len(radii) - 1); k = min(int(q), len(radii) - 2); ra = lerp(radii[k], radii[k + 1], q - k)
            q = b * (len(radii) - 1); k = min(int(q), len(radii) - 2); rb = lerp(radii[k], radii[k + 1], q - k)
            self.limb(line[i], line[i + 1], ra, rb, group, lerp(t0, t1, a), lerp(t0, t1, b))

    def edge(self, i):
        """2: at the rim, 1: a limb on top begins beside it, 0: inside."""
        w = self.w; x = i % w; g = self.g; me = g[i]; fold = 0
        for j, ok in ((i - 1, x > 0), (i + 1, x < w - 1), (i - w, i >= w), (i + w, i + w < len(g))):
            if not ok or g[j] < 0: return 2
            if g[j] > me: fold = 1
        return fold

    def light(self, i):
        """From -1 (turned away) to 1 (turned to the light in the upper left)."""
        w = self.w; g, d = self.g, self.d; me = g[i]; here = d[i]; n = len(g)
        def at(j, ok): return here if not ok or (g[j] != me and g[j] >= 0) else .8 if g[j] < 0 else d[j]
        x = i % w
        return clamp(-((at(i + 1, x < w - 1) - at(i - 1, x > 0)) + (at(i + w, i + w < n) - at(i - w, i >= w))) / 2.4, -1, 1)


def placed(parts, at, angle, k=1.0, flip=1, first=0):
    """The limbs of a hand, turned so that +x points along `angle`. parts: (from, to, radius, radius, group)."""
    c, s = math.cos(angle), math.sin(angle)
    def to(q): return (at[0] + (q[0] * c - q[1] * flip * s) * k, at[1] + (q[0] * s + q[1] * flip * c) * k)
    return [(to(a), to(b), ra * k, rb * k, first + g) for a, b, ra, rb, g in parts]


def fist_parts():
    """A clenched fist seen from its side, knuckles at +x: wrist and back of the hand, four fingers one below the other, the thumb across."""
    parts = [((-17, 0), (-9, 0), 5.6, 6.3, 0), ((-5, -4), (2.5, -4), 6.6, 6.6, 0), ((-5, 4), (2.5, 4), 6.6, 6.4, 0)]
    for i, (front, r) in enumerate(((8.9, 3.0), (9.8, 3.0), (9.2, 2.9), (8.0, 2.6))): y = -7.7 + 5.15 * i; parts.append(((3.2, y), (front, y), r, r - .1, 1 + i))
    return parts + [((-7, 8.4), (0, 9.4), 3.2, 3.2, 5), ((0, 9.4), (6.6, 6.2), 3.2, 2.7, 5)]


def palm_parts(spread=1.0):
    """An open hand, fingers towards +x and apart, the thumb to the side (-y)."""
    parts = [((-21, 1), (-11, .5), 5.4, 6.0, 0), ((-4, -3.5), (4, -3.5), 7.0, 7.0, 0), ((-4, 3.5), (4, 3), 7.0, 6.6, 0)]
    for i, (y, turn, long) in enumerate(((-8, -17, 15), (-3, -5.5, 18.5), (2.3, 5, 17), (7.2, 18, 12.5))):
        a = math.radians(turn * spread); mid = (8 + math.cos(a) * long * .5, y + math.sin(a) * long * .5); a2 = a + math.radians(4 if turn < 0 else -4)
        tip = (mid[0] + math.cos(a2) * long * .5, mid[1] + math.sin(a2) * long * .5)
        parts += [((6.5, y), mid, 3.0, 2.8, 1 + i), (mid, tip, 2.8, 2.3, 1 + i)]
    a = math.radians(-58 * spread - 8)
    return parts + [((-6, -6.5), (-6 + math.cos(a) * 6, -6.5 + math.sin(a) * 6), 3.5, 3.1, 5), ((-6 + math.cos(a) * 6, -6.5 + math.sin(a) * 6), (-6 + math.cos(a + .3) * 13, -6.5 + math.sin(a + .3) * 13), 3.1, 2.6, 5)]


# FIGHTING + FIRE: the blazing fist ---------------------------------------------------------------------------------------------------
def flame_fist(direction, frame, size=(76, 56), k=1.0, back=37.0, count=8, ahead=20.0):
    """A fist of fire that flies knuckles first. Flames lick back between its knuckles, its long torn tail streams behind it."""
    w, h = size; im, p = blank(w, h); angle = direction * TAU / count; c, s = math.cos(angle), math.sin(angle); flip = -1 if c < -.01 else 1
    if abs(c) < .01: back = min(back, 27.0); ahead = min(ahead, 14.0)
    cx, cy = w / 2 + c * ahead * k, h / 2 + s * ahead * k; sh = Shape(w, h); seed = 3; beat = frame * TAU / 5
    for a, b, ra, rb, g in placed(fist_parts(), (cx, cy), angle, k, flip): sh.limb(a, b, ra, rb, g)
    for y in range(h):
        for x in range(w):
            i = y * w + x; dx, dy = (x + .5 - w / 2) / k, (y + .5 - h / 2) / k; lx = dx * c + dy * s; ly = (-dx * s + dy * c) * flip; fx = lx - ahead
            if sh.g[i] >= 0:
                e = sh.edge(i); n = -sh.d[i]; lit = sh.light(i); g = sh.g[i]; near = clamp((fx + 13) / 22)
                if e == 2: p[x, y] = FIRE[1] if g == 0 and fx < -8 else FIRE[0]; continue
                if e == 1: p[x, y] = FIRE[1]; continue
                if g == 0: tone = 5 if n > 4.4 and lit > -.4 else 4 if n > 1.9 and lit > -.6 else 3
                else: tone = 5 if n > 2.2 and lit > 0 else 4 if n > 1.2 else 3
                tone -= (near < .36) + (near < .8 and loopy((fx + frame * 6) / 5, ly / 2.6 + 3, seed + 2, 6) > .64)
                for at in (-5.1, 0.0, 5.1):       # flames between the knuckles
                    wide = .35 + (9.5 - fx) * .12; off = abs(ly - at - math.sin(fx / 2.6 + beat + at) * 1.0)
                    if -3 - 5 * noise(int(at), frame, 4) < fx < 9.5 and off < wide: tone = min(tone, 2 if off > wide - .8 else 3)
                p[x, y] = FIRE[max(1, tone)]; continue
            if fx > 6 or lx < -back: continue
            t = clamp((ahead + 6 - lx) / (ahead + 6 + back)); wide = 17 * (1 - t) ** .55 * min(1, .66 + t * 2.4); bend = math.sin(lx / 7 + beat) * 3 * t
            if wide < .5: continue
            v = 1 - abs(ly - bend) / wide - (.05 + 1.0 * t) * loopy((lx + frame * 6) / 5, ly / 3.2 + 7, seed, 6) - .36 * t * (.5 + .5 * math.cos(ly * 1.0 + lx * .33))
            if v <= 0: continue
            p[x, y] = FIRE[0] if v < .1 else FIRE[1] if v < .22 else FIRE[2] if v < .42 else FIRE[3] if v < .62 or t > .62 else FIRE[4] if v < .8 or t > .4 else FIRE[5]
    return tidy(im, 3)


def fist_blast(frame, size=(64, 64), seed=5):
    """Where the fist lands: a few tongues of fire of very different length burst away from a white heart and tear off as flames."""
    w, h = size; im, p = blank(w, h); reach = (11, 20, 27, 30, 31, 32, 32)[frame]; inner = (0, 0, 0, .15, .32, .48, .62)[frame]; thick = (5.5, 7, 7.5, 7.2, 6.6, 5.6, 4.6)[frame]
    heart = (7, 11, 11, 0, 0, 0, 0)[frame]; hot = (5, 5, 5, 4, 4, 3, 3)[frame]; rng = random.Random(seed)
    tongues = [(j * TAU / 8 + rng.uniform(-.3, .3), (.34, 1.0, .5, .82, .4, .95, .6, .74)[j] * rng.uniform(.9, 1.05), rng.uniform(.7, 1.15), rng.uniform(0, 6)) for j in range(8)]
    for y in range(h):
        for x in range(w):
            dx, dy = x + .5 - w / 2, y + .5 - h / 2; a = math.atan2(dy, dx); rr = math.hypot(dx, dy); v = 1 - rr / (heart * (.8 + .4 * around(a, 6, seed))) if heart else -1
            for at, far, fat, phase in tongues:
                long = reach * far
                if rr >= long or rr < long * inner: continue
                off = (a - at + math.sin(rr / 5 + phase) * .16 + math.pi) % TAU - math.pi; u = rr / long
                half = thick * fat * (1 - u) ** .6 * min(1, .5 + u * 2) * min(1, (u - inner) * 5 + .25)
                if half > .4: v = max(v, 1 - abs(off) * rr / half)
            v -= .3 * loopy(a / TAU * 24, rr / 5 - frame * .7, seed + 1, 24)
            if v <= 0: continue
            tone = 0 if v < .1 else 1 if v < .22 else 2 if v < .38 else 3 if v < .55 else 4 if v < .72 or rr > heart + 4 else 5
            p[x, y] = FIRE[min(tone, hot) if tone > 1 else tone]
    return tidy(im, 3)


@functools.lru_cache(None)
def scorch_parts(size, seed):
    """Burnt ground: how deep in the soot a pixel lies, the dents of four knuckles and of the thumb, and the cracks that run from them."""
    w, h = size; rx = w / 2 - 3; soot = [0.0] * (w * h); dent = [0] * (w * h); sh = Shape(w, h); rng = random.Random(seed)
    dents = [(-16.5 + 11 * j, -5 + abs(j - 1.4) * 1.7, 5.0, 4.6) for j in range(4)] + [(-9, 8.5, 7.0, 3.6)]
    for y in range(h):
        for x in range(w):
            dx, dy = x + .5 - w / 2, (y + .5 - h / 2) / FLAT; a = math.atan2(dy, dx); m = math.hypot(dx, dy) / (rx * (.6 + .4 * around(a, 7, seed)))
            soot[y * w + x] = 1 - m - .5 * soft(x / 6, y / 5, seed + 1) * m
            for ex, ey, ea, eb in dents:
                q = math.hypot((x + .5 - w / 2 - ex) / ea, (y + .5 - h / 2 - ey) / eb)
                if q < 1: dent[y * w + x] = 3 if q > .7 and y + .5 - h / 2 > ey + eb * .15 else 1 if y + .5 - h / 2 < ey - eb * .05 else 2
    for j in range(9):
        a = j * TAU / 9 + rng.uniform(-.25, .25); at = (w / 2 + math.cos(a) * 24, h / 2 + math.sin(a) * 13 - 1); points = [at]; far = rng.uniform(.3, .5) * rx
        for step in range(1, 6):
            a += rng.uniform(-.5, .5); at = (at[0] + math.cos(a) * far / 5, at[1] + math.sin(a) * far / 5 * FLAT); points.append(at)
        sh.strand(points, (1.3, 1.0, .7, .4), 6 + j, 0, 1, 1)
        if j % 3 == 0: b = a + 1.0; sh.strand([points[2], (points[2][0] + math.cos(b) * 9, points[2][1] + math.sin(b) * 9 * FLAT)], (.8, .4), 6 + j, .4, .8)
    return soot, dent, sh


def fist_scorch(frame, size=(90, 64), seed=4):
    """Where the fist came down: soot, the dents of its knuckles, cracks that glow and go out."""
    w, h = size; im, p = blank(w, h); soot, dent, sh = scorch_parts(size, seed); heat = (1.0, .9, .72, .55, .4, .27, .15, .06, 0.0)[frame]; gone = (0, 0, 0, 0, 0, 0, .12, .3, .5)[frame]
    for y in range(h):
        for x in range(w):
            i = y * w + x; v = soot[i] - gone
            glow = heat - sh.u[i] * .55 + (.2 if sh.d[i] < -.7 else 0) if sh.g[i] >= 0 else 0
            if dent[i] and v > -.1: p[x, y] = (SOOT[0], SOOT[0] if heat < .5 else SOOT[1], FIRE[4] if heat > .7 else FIRE[3] if heat > .45 else FIRE[2] if heat > .22 else SOOT[3])[dent[i] - 1]
            elif sh.g[i] >= 0 and sh.u[i] < (.45 + frame * .3 if frame < 2 else 1.0) and (v > .16 or glow > .24):
                p[x, y] = FIRE[5] if glow > .78 else FIRE[4] if glow > .58 else FIRE[3] if glow > .4 else FIRE[2] if glow > .24 else FIRE[1] if glow > .1 else SOOT[0]
            elif v > .34: p[x, y] = SOOT[2] if noise(x // 2, y // 2, seed) > .3 else SOOT[1]
            elif v > .2: p[x, y] = SOOT[0] if v < .27 else SOOT[1]
            elif v > .1 and frame < 7: p[x, y] = veil(SOOT[1], 170)
    return tidy(im, 3)


# FIGHTING + GROUND: the titan fist ---------------------------------------------------------------------------------------------------
TITAN = (((36, 116), (17, 74), (46, 31)), ((36, 116), (16, 73), (41, 26)), ((36, 116), (15, 72), (35, 23)), ((36, 116), (25, 82), (66, 96)))
def titan_pose(frame):
    """Shoulder, elbow and fist, how deep it is still in the ground, how far it has crumbled."""
    if frame < 3: return TITAN[0], (64, 36, 13)[frame], 0
    if frame < 6: return TITAN[frame - 3], 0, 0
    return TITAN[3], 0, max(0, frame - 7)


def rock_tone(sh, i, hot):
    e = sh.edge(i)
    if e: return EARTH[0]
    lit = sh.light(i); u, v, g = sh.u[i], sh.v[i] + 40, sh.g[i]; a, b = int(u / 7), int(v / 6); part = noise(a, b, g)
    if (frac(u / 7) < .16 and noise(a, b, g, 9) < .55) or (frac(v / 6) < .18 and noise(a, b, g, 10) < .42): return AMBER[1 + (part > .5)] if hot and g < 3 and part > .45 else EARTH[1]
    if -sh.d[i] < 1.8 and lit > .25: return EARTH[5]
    return EARTH[max(1, min(4, 3 + (1 if lit > .3 else -1 if lit < -.25 else 0) + (1 if part > .78 else -1 if part < .22 else 0) - (lit < -.7)))]


def clod(p, size, cx, cy, r, seed, green=False):
    """A lump of earth with its line, some carry grass."""
    for y in range(int(cy - r - 2), int(cy + r + 3)):
        for x in range(int(cx - r - 2), int(cx + r + 3)):
            dx, dy = x + .5 - cx, y + .5 - cy; d = math.hypot(dx, dy * 1.2) - r * (.75 + .45 * soft(math.atan2(dy, dx) * 1.4 + 9, seed, seed))
            if d < 0: put(p, size, x, y, (GRASS[2] if green and dy < -r * .2 else EARTH[4]) if dx + dy < -r * .4 else EARTH[2] if dx + dy > r * .45 else (GRASS[1] if green and dy < -r * .2 else EARTH[3]), True)
            elif d < 1: put(p, size, x, y, EARTH[0], True)


def titan_fist(frame, k=1.0, size=(88, 112)):
    """A forearm of rock breaks out of the ground, its elbow bent, clenches its fist and hammers it down to the right."""
    w, h = round(size[0] * k), round(size[1] * k); (s, e, f), sunk, broken = titan_pose(frame); ground = h - 2
    def at(q): return (q[0] * k, (q[1] + sunk) * k)
    s, e, f = at(s), at(e), at(f); a = math.atan2(f[1] - e[1], f[0] - e[0]); wrist = (f[0] - math.cos(a) * 13 * k, f[1] - math.sin(a) * 13 * k); sh = Shape(w, h)
    sh.limb(s, e, 11.5 * k, 9.5 * k, 0, 0, math.dist(s, e) / k, rough=3)
    sh.limb(e, e, 10.5 * k, 10.5 * k, 1, 2, 2, rough=5)
    sh.limb(e, wrist, 8.4 * k, 9.6 * k, 2, 0, math.dist(e, wrist) / k, rough=7)
    for pa, pb, ra, rb, g in placed(fist_parts()[1:], f, a, 1.42 * k, 1, 3): sh.limb(pa, pb, ra, rb, g, 0, math.dist(pa, pb) / k + 3)
    im, p = blank(w, h); hot = 3 <= frame <= 6
    for y in range(min(h, ground + 1)):
        for x in range(w):
            i = y * w + x
            if sh.g[i] >= 0: p[x, y] = rock_tone(sh, i, hot)
    for x in range(1, w - 1):          # grass and moss where it faces the sky
        tops = [next((y for y in range(ground) if sh.g[y * w + q] >= 0), None) for q in (x - 1, x, x + 1)]
        if None in tops or abs(tops[0] - tops[2]) > 3 or noise(x // 3, 21) < .25 or tops[1] < 3: continue
        y = tops[1]; p[x, y] = GRASS[0]; p[x, y + 1] = GRASS[1]; p[x, y - 1] = GRASS[2]
        if noise(x, 22) < .5 and k > .7: p[x, y - 2] = GRASS[3]
        if noise(x // 2, 23) < .4: p[x, y + 2] = GRASS[1]
    if broken: im = crumbled(im, broken, ground)
    p = im.load(); size = (w, h); rng = random.Random(11 + frame // 3)
    if frame < 3:                       # earth thrown up
        for j in range(8 + frame * 2):
            a2 = -TAU / 4 + (j - 4.5) * .3 + rng.uniform(-.1, .1); far = (10 + frame * 13 + rng.uniform(0, 14)) * k
            clod(p, size, s[0] - 6 * k + math.cos(a2) * far * 1.1, ground - 3 * k + math.sin(a2) * far, rng.uniform(1.6, 3.4) * max(k, .6), j, j % 3 == 0)
    if frame in (6, 7):                 # the blow
        for j in range(9):
            a2 = -TAU / 2 + (j + .5) * TAU / 18; far = ((23, 33)[frame - 6] + rng.uniform(0, 9)) * k
            clod(p, size, f[0] + 4 * k + math.cos(a2) * far * 1.15, ground - 4 * k + math.sin(a2) * far * .9, rng.uniform(1.5, 3.2) * max(k, .6), j + 20, j % 4 == 0)
    for j in range(6 if frame < 10 else 4):            # the ragged foot
        r = (2.4 + 3.4 * noise(j, 33)) * max(k, .55); clod(p, size, s[0] + (j - 2.5) * 7.6 * k + noise(j, 31) * 5 * k, ground - r * .75, r, j + 40, j % 2 == 0)
    return tidy(im, 3)


def crumbled(im, step, ground, seed=6):
    """The arm falls apart into blocks that sink into the earth."""
    w, h = im.size; out, q = blank(w, h); p = im.load()
    for y in range(h):
        for x in range(w):
            c = p[x, y]
            if not c[3]: continue
            gx, gy = (x + y // 3) // 8, (y - x // 4) // 7; n = noise(gx, gy, seed)
            if n < step * .17 - .05: continue
            ty = y + round(step * step * (.5 + 1.6 * n) + step * 2); tx = x + round((n - .5) * step * 3)
            if ty <= ground and 0 <= tx < w: q[tx, ty] = c if step < 3 or c not in (EARTH[5], EARTH[4]) else EARTH[3]
    return out


@functools.lru_cache(None)
def titan_parts(size, radius, seed):
    """Torn-up earth with one deep crack through it and thick clods that have tilted against each other.
    For every pixel: how far out it lies, what it is (0 earth, 1 crack, 2 its lip, 7 clod), and what that needs."""
    w, h = size; out = [None] * (w * h); c, s = math.cos(-.34), math.sin(-.34); rng = random.Random(seed); clods = []
    def crack(u): return (soft(u / 24 + 9, 1, seed) - .5) * 30
    def gap(u): return 4.6 + 6.4 * soft(u / 31, 3, seed + 1)
    while len(clods) < 8:
        a, far, r = rng.uniform(0, TAU), rng.uniform(.2, .74) * radius, rng.uniform(13, 20); gx, gy = math.cos(a) * far, math.sin(a) * far; u, v = gx * c + gy * s, -gx * s + gy * c
        if abs(v - crack(u)) < gap(u) + r * .62 or any(math.hypot(gx - q[0], gy - q[1]) < (r + q[2]) * .8 for q in clods): continue
        clods.append((gx, gy, r, rng.uniform(7, 10.5), rng.choice((-1, 1)) * rng.uniform(2.5, 5), len(clods), far / radius))
    clods.sort(key=lambda q: q[1])
    for y in range(h):
        for x in range(w):
            dx, dy = x + .5 - w / 2, (y + .5 - h / 2) / FLAT; m = math.hypot(dx, dy) / (radius * (.76 + .24 * around(math.atan2(dy, dx), 6, seed))) + .2 * (soft(x / 7, y / 6, seed + 12) - .5) + .12 * (noise(x // 3, y // 2, seed + 13) - .5)
            if m > 1: continue
            u, v = dx * c + dy * s, -dx * s + dy * c; thin = clamp((1 - m) * 2.4); d = v - crack(u); wide = gap(u) * min(1, thin * 1.5)
            grain = soft(x / 4, y / 3, seed + 14); found = (m, 0, EARTH[0] if m > .93 else EARTH[2] if grain > .62 else EARTH[3] if noise(x // 2, y // 2, seed + 15) > .95 else EARTH[1], 0, 0, 0)
            if abs(d) < wide: found = (m, 1, abs(d) / wide, wide, d < 0, frac(u / 50))
            elif 0 < d - wide < 1.6 and thin > .2: found = (m, 2, 0, 0, 0, 0)
            for gx, gy, r, lift, slope, n, far in clods:
                if abs(dx - gx) > r * 1.4 or abs(dy - gy) > r * 1.4 + 12: continue
                def deep(py):
                    qx, qy = dx - gx, py - gy; return math.hypot(qx, qy) / (r * (.72 + .5 * around(math.atan2(qy, qx), 5, seed + 20 + n))) + .3 * (soft(x / 2.5, (py * FLAT) / 2.5, seed + 30 + n) - .5)
                high = (lift + slope * (dx - gx) / r) / FLAT; top = deep(dy + high)
                if top < 1:
                    green = n % 3 == 0; rim = deep(dy + high - 1.6 / FLAT) >= 1; rough = soft(x / 3, y / 2.5, seed + 40 + n); lit = slope * (dx - gx) / r
                    if green and rough > .36 and top < .86: tone = GRASS[3] if rim or rough > .7 else GRASS[2] if rough > .52 else GRASS[1]
                    else: tone = EARTH[5] if rim else EARTH[4] if lit > .9 or (rough > .62 and lit > -1) else EARTH[2] if rough < .3 or lit < -1.4 else EARTH[3]
                    found = (m, 7, tone, far, 0, 0)
                elif deep(dy) < 1:
                    hang = deep(dy + high * .5) < 1; root = noise(x, n, seed + 50) < .13 and hang
                    found = (m, 7, EARTH[4] if root else EARTH[1] if hang and noise(x // 2, y // 2, seed + 51) > .35 else EARTH[0], far, 0, 0)
            out[y * w + x] = found
    return out


def titan_web(frame, size=(208, 150), radius=101, seed=9):
    """A field of torn-up earth: one deep crack that glows runs through it, thick clods have tilted against each other. It breaks up from its rim."""
    w, h = size; im, p = blank(w, h); grown, beat, faded = stage(frame, 5, 3); parts = titan_parts(size, radius, seed); limit = min(1, grown * 1.03) * (1, .74, .46)[faded]
    for i, part in enumerate(parts):
        if not part: continue
        m, kind, a, b, c, d = part; x, y = i % w, i // w
        if kind == 7:
            if b < limit - .08: p[x, y] = a; continue
            m, kind, a = m, 0, EARTH[1]
        if m + (faded * .16 * (noise(x // 4, y // 3, seed + 60) - .3)) > limit: continue
        young = grown < 1 and m > limit - .2; rim = m > limit - .07
        if kind == 1:
            glow = young or (beat is not None and frac(d - beat / 3) < .34)
            if b > 1.5 and a < .46: tone = (AMBER[3] if young else AMBER[2] if a < .22 else AMBER[1]) if glow and not faded else AMBER[0] if b > 2.3 and a < .22 else EARTH[0]
            else: tone = EARTH[1] if c and a > .5 else EARTH[0]
            p[x, y] = tone
        elif kind == 2: p[x, y] = EARTH[5] if not young else AMBER[3]
        else: p[x, y] = EARTH[0] if rim else a
    return tidy(tidy(im, 4), 4)


# FIGHTING + WATER: the torrent fist --------------------------------------------------------------------------------------------------
PALM = (((30, 80), -93, .74), ((30, 58), -97, .88), ((29, 37), -104, 1.0), ((27, 34), -120, 1.0), ((39, 33), -52, 1.0), ((45, 57), 14, 1.0))
def water_tone(sh, i, k=1.0):
    e = sh.edge(i)
    if e == 2: return WATER[0]
    if e == 1: return WATER[1]
    lit = sh.light(i); g = sh.g[i]; u, v = sh.u[i], sh.v[i]
    if g and u > .86: return WATER[5]
    if g and u > .7: return WATER[4]
    if math.sin(u * (9 if g else .55) + v * .8 / k) > .9 and lit > -.3: return WATER[5] if lit > .2 else WATER[4]
    return WATER[4] if lit > .34 else WATER[1] if lit < -.36 else WATER[3] if lit > .05 and -sh.d[i] > 2.4 * k else WATER[2]


def drop(p, size, x, y, big=1):
    x, y = int(x), int(y)
    put(p, size, x, y, WATER[5], True); put(p, size, x, y + 1, WATER[3], True); put(p, size, x - 1, y, WATER[0], True); put(p, size, x + 1, y, WATER[0], True); put(p, size, x, y - 1, WATER[4] if big else WATER[0], True); put(p, size, x, y + 2, WATER[0], True)
    if big: put(p, size, x - 1, y + 1, WATER[1], True); put(p, size, x + 1, y + 1, WATER[1], True); put(p, size, x, y - 2, WATER[0], True); put(p, size, x - 1, y - 1, WATER[0], True); put(p, size, x + 1, y - 1, WATER[0], True); put(p, size, x - 2, y + 1, WATER[0], True); put(p, size, x + 2, y + 1, WATER[0], True); put(p, size, x - 1, y + 2, WATER[0], True); put(p, size, x + 1, y + 2, WATER[0], True); put(p, size, x, y + 3, WATER[0], True); put(p, size, x, y + 2, WATER[2], True)


def swell(p, size, cx, half, high, seed, ground):
    """Water that wells up at the foot: a low ragged crest with foam."""
    for x in range(max(0, int(cx - half)), min(size[0], int(cx + half) + 1)):
        e = abs(x + .5 - cx) / half; top = ground - high * max(0, 1 - e * e) ** .8 * (.55 + .7 * soft(x / 5 + seed, seed * 1.7, seed)); foot = ground - (round(noise(x // 2, seed) * 2) if e > .5 or noise(x // 3, seed + 1) < .3 else 0)
        for y in range(int(top), foot + 1):
            n = y - top; put(p, size, x, y, WATER[0] if n < 1 or y == foot or e > .93 else WATER[5] if n < 2.2 else WATER[4] if n < 3.2 and noise(x // 2, seed + 2) > .4 else WATER[2] if (x + y) % 5 else WATER[3], True)


def flood_hand(pose, k, size, foot):
    at, turn, big = PALM[pose]; a = math.radians(turn); at = (at[0] * k, at[1] * k); w, h = size; sh = Shape(w, h)
    wrist = (at[0] - math.cos(a) * 12 * big * k, at[1] - math.sin(a) * 12 * big * k); lean = (lerp(foot[0], wrist[0], .35) - 5 * k * (pose > 3), lerp(foot[1], wrist[1], .55) - 6 * k * (pose == 5))
    sh.strand([foot, lean, wrist, at], (7.5 * k, 6 * k, 5.6 * k * big, 6 * k * big), 0, 0, 60, 8)
    for pa, pb, ra, rb, g in placed(palm_parts(1.0 if pose > 1 else .6)[1:], at, a, big * k, 1):
        sh.limb(pa, pb, ra, rb, g, *((0, 14) if g == 0 else (0, .5) if math.dist(pa, at) < math.dist(pb, at) and math.dist(pa, at) < 11 * big * k else (.5, 1)))
    return sh


def flood_palm(frame, k=1.0, size=(76, 72)):
    """An open hand of water wells up, swings back, surges to the right and slaps down, then it is spray."""
    w, h = round(size[0] * k), round(size[1] * k); size = (w, h); ground = h - 2; foot = (27 * k, h + 2 * k); im, p = blank(w, h); rng = random.Random(5)
    if frame < 6:
        sh = flood_hand(frame, k, size, foot)
        if frame == 5: swell(p, size, 57 * k, 18 * k, 12 * k, 9, ground)
        for y in range(ground + 1):
            for x in range(w):
                i = y * w + x
                if sh.g[i] >= 0: p[x, y] = water_tone(sh, i, k)
        if frame == 4:                # the swing leaves arcs of spray behind
            for j in range(3):
                for step in range(9 + j * 3):
                    a = math.radians(-128 + step * 6 - j * 4); far = (32 + j * 7) * k
                    if noise(step, j, 4) > .3: put(p, size, int(28 * k + math.cos(a) * far), int(60 * k + math.sin(a) * far), WATER[4] if step % 3 else WATER[5]); put(p, size, int(28 * k + math.cos(a) * far), int(60 * k + math.sin(a) * far) + 1, WATER[1])
        swell(p, size, foot[0] + 1, (13, 15, 15, 14, 14, 17)[frame] * k, (6, 8, 7, 6, 6, 5)[frame] * k, frame // 2, ground)
        if frame == 5:
            for j in range(7): a = -2.5 + j * .36; drop(p, size, 58 * k + math.cos(a) * (15 + j % 3 * 5) * k, ground - 6 * k + math.sin(a) * (13 + j % 2 * 6) * k, j % 2 and k > .7)
        return tidy(im, 3)
    step = frame - 5; sh = Shape(w, h); cx = 47 * k; tips = []      # a crown of spray where it struck
    for j in range(9):
        a = -TAU / 4 + (j - 4) * .3 + rng.uniform(-.08, .08); long = (30, 36, 28, 15)[step - 1] * k * rng.uniform(.55, 1.0) * (1 - abs(j - 4) * .06)
        base = (cx + (j - 4) * 4.4 * k, ground + 1); tip = (base[0] + math.cos(a) * long * 1.25, base[1] + math.sin(a) * long); mid = (lerp(base[0], tip[0], .5) - (j - 4) * 1.1 * k, lerp(base[1], tip[1], .55))
        thick = (3.6, 3.1, 2.3, 1.6)[step - 1] * k; sh.strand([base, mid, tip], (thick, thick * .8, .5), 1 + j, 0, 1); tips.append((tip, a))
    for y in range(ground + 1):
        for x in range(w):
            i = y * w + x
            if sh.g[i] >= 0: p[x, y] = water_tone(sh, i, k)
    for j, (tip, a) in enumerate(tips):
        far = (5 + step * 3.2 + j % 3 * 3) * k; y = tip[1] + math.sin(a) * far + step * step * .8 * k
        if step < 4 and y < ground - 3: drop(p, size, tip[0] + math.cos(a) * far * 1.3, y, (j + step) % 2 == 0 and k > .7)
    swell(p, size, 46 * k, (24, 28, 30, 27)[step - 1] * k, (9, 7, 4.5, 2.6)[step - 1] * k, 12 + step, ground)
    return tidy(im, 3)


@functools.lru_cache(None)
def brush_parts(size, radius, seed):
    """Brush strokes that sweep out of the pool in the middle, all in one curve. For every pixel the stroke, how far along it, how far across, which bristle."""
    w, h = size; out = [None] * (w * h); rng = random.Random(seed); strokes = []
    for i in range(6): start = rng.uniform(10, 18); strokes.append((i * TAU / 6 + rng.uniform(-.2, .2), start, min(radius * (1, .7, .9, .66, 1, .8)[i], radius - 2 - start), rng.uniform(.8, 1.05), rng.uniform(11, 15)))
    for i, (a0, start, long, curl, most) in enumerate(strokes):
        n = int(long * 3.2)
        for j in range(n + 1):
            t = j / n; a = a0 + curl * t ** .85; far = start + long * t ** .92; x, y = math.cos(a) * far, math.sin(a) * far
            a2 = a0 + curl * (t + .01) ** .85; f2 = start + long * (t + .01) ** .92; tx, ty = math.cos(a2) * f2 - x, math.sin(a2) * f2 - y; tl = math.hypot(tx, ty) or 1; nx, ny = -ty / tl, tx / tl
            wide = most * min(1, .55 + t * 3) * (1 - .5 * t ** 1.5); m = int(wide * 2.4) + 1
            for q in range(-m, m + 1):
                across = q / m; px, py = int(w / 2 + x + nx * across * wide), int(h / 2 + (y + ny * across * wide) * FLAT)
                if 0 <= px < w and 0 <= py < h and (out[py * w + px] is None or out[py * w + px][0] == i and abs(out[py * w + px][2]) > abs(across)): out[py * w + px] = (i, t, across, min(11, int((across * .5 + .5) * 12)))
    return out


def flood_web(frame, size=(200, 144), radius=97, seed=8):
    """One sheet of water: a dark shallow pool with a torn rim, out of which broad strokes of a brush sweep in one curve and end in foam."""
    w, h = size; im, p = blank(w, h); grown, beat, faded = stage(frame, 4, 4); parts = brush_parts(size, radius, seed); pool = 38 * min(1, .45 + grown * .6) * (1, .85, .62)[faded]
    for at, part in enumerate(parts):
        x, y = at % w, at // w; dx, dy = x + .5 - w / 2, (y + .5 - h / 2) / FLAT; a = math.atan2(dy, dx)
        deep = math.hypot(dx, dy) / (pool * (.68 + .42 * around(a, 6, seed + 9))) + .22 * (soft(x / 5, y / 4, seed + 10) - .5)
        if part:
            i, t, across, b = part; end = (.72 + .28 * noise(i, b, seed)) * min(1, grown * 1.04) * (1, .74, .46)[faded]; rim = 1 - .26 * soft(t * 13 + i * 5, i, seed + 1) * min(1, t * 4)
            dry = soft(t * 10 + i * 3.3, b * 1.9 + i, seed + 2); hole = (t - .5) * 1.25
            if t <= end and abs(across) <= rim and dry >= hole:
                wave = beat is not None and frac(t * 1.8 - beat / 4 + noise(i, seed + 3)) < .2; foam = end - .07 - .05 * noise(i, b, seed + 4)
                if t > foam: tone = WATER[5] if dry > .42 else WATER[4]
                elif t > foam - .07 or (abs(across) > rim - .2 and deep > .8) or dry < hole + .07: tone = WATER[0]
                elif noise(i, b, seed + 5) > .66 or wave: tone = WATER[4 if wave and dry > .4 else 3]
                else: tone = WATER[2] if dry > .45 and t > .2 else WATER[1]
                p[x, y] = tone; continue
        if deep < 1: p[x, y] = WATER[0] if deep > .86 else WATER[2] if soft(x / 9 + (beat or 0) * .6, y / 2.6, seed + 11) > .7 and deep < .8 else WATER[1]
    return tidy(im, 3)


# FIGHTING + PSYCHIC: the third eye ---------------------------------------------------------------------------------------------------
EYE = ((.1, 0, 0, .25), (.42, 0, 0, .5), (.78, 0, 1, .8), (1, 0, 0, 1), (1, 3, 0, 1.1), (1, 5, -1, .95), (1, 2, 1, 1.15), (1, -3, 1, 1), (1, -5, -1, 1.12), (1, -2, 0, .95), (.55, 0, 1, .6), (.16, 0, 0, .3))
def third_eye(frame, k=1.0, size=(116, 84)):
    """A large eye with lids of gold opens, looks around and closes. Thoughts leave it as rays."""
    w, h = round(size[0] * k), round(size[1] * k); wide, lx, ly, power = EYE[frame]; half = 33.0; up, down = 17.5 * wide, 13.0 * wide; mx, my = w / 2, h / 2 + 2 * k
    rays, q = blank(w, h); sh = Shape(w, h); beat = frame % 6
    for j in range(13):               # the rays of thought: wavy strands from the lids outwards
        above = j < 8; t = (j + .5) / 8 if above else (j - 8 + .5) / 5; a = (-TAU / 2 + t * TAU / 2) if above else (TAU / 2 - t * TAU / 2); a = lerp(a, -TAU / 4 if above else TAU / 4, .12)
        x0, y0 = math.cos(a) * (half + 3), math.sin(a) * ((up if above else down) + 4.5); long = (13 + 12 * noise(j, 3) + (5 if (j + beat) % 3 == 0 else 0)) * power * (1 if above else .8) * (1.25 if abs(math.cos(a)) > .8 else 1)
        if long < 4: continue
        nx, ny = -math.sin(a), math.cos(a); wob = .8 * math.sin(j * 2.4 + beat * TAU / 6); points = [(mx + (x0 + math.cos(a) * long * s + nx * wob * math.sin(s * 5)) * k, my + (y0 + math.sin(a) * long * s * .92 + ny * wob * math.sin(s * 5)) * k) for s in (0, .33, .66, 1)]
        sh.strand(points, (1.9 * k, 1.3 * k, .8 * k, .4), 1 + j % 2, 0, 1)
    for side in (-1, 1):              # the lids run out in curls
        points = [(mx + side * (half - 3 + s * 3.2 + math.cos(s * 1.35 + .4) * (1.5 + s * 1.15)) * k, my + (-1 - math.sin(s * 1.35 + .4) * (1.5 + s * 1.15) * 1.2 + s * .5) * wide * k) for s in range(0, 7)]
        sh.strand(points, (2.0 * k, 1.6 * k, 1.1 * k, .6), 3, 0, 1)
        points = [(mx + side * (half - 2 + s * 2.2) * k, my + (2 + s * s * .45) * wide * k) for s in range(0, 5)]
        sh.strand(points, (1.6 * k, 1.1 * k, .5), 3, 0, 1)
    for i in range(w * h):
        if sh.g[i] < 0: continue
        g = sh.g[i]; u = sh.u[i]
        q[i % w, i // w] = (GOLD[3] if sh.d[i] < -.9 * k else GOLD[2]) if g == 3 or u > .8 else (LOTUS[4] if sh.d[i] < -.8 and u < .5 else LOTUS[3] if u < .55 else LOTUS[2])
    for x0, y0, a, b in ((0, -up - 9, 2.6, 4.2), (-11, -up - 5, 2.0, 3.2), (11, -up - 5, 2.0, 3.2), (0, down + 6.5, 2.2, 3.4)) if wide > .7 and k > .7 else ():      # jewels on the lids
        for y in range(int(my + (y0 - b) * k) - 1, int(my + (y0 + b) * k) + 2):
            for x in range(int(mx + (x0 - a) * k) - 1, int(mx + (x0 + a) * k) + 2):
                v = abs((x + .5 - mx) / k - x0) / a + abs((y + .5 - my) / k - y0) / b
                if v < 1: put(q, (w, h), x, y, GOLD[3] if v < .45 else GOLD[2] if (x + .5 - mx) / k - x0 < .3 else LOTUS[2], True)
    im = outlined(rays, LOTUS[0]); p = im.load(); ix, iy = lx * 1.6, ly * 1.5; pupil = 4.3 + (.7 if beat in (1, 4) else 0)
    for y in range(h):
        for x in range(w):
            dx, dy = (x + .5 - mx) / k, (y + .5 - my) / k; e = dx / half
            if abs(e) >= 1.04: continue
            arch = max(0, 1 - e * e) ** .72; top, low = -up * arch, down * arch
            if top <= dy <= low and abs(e) < 1:
                rr = math.hypot(dx - ix, dy - iy); a = math.atan2(dy - iy, dx - ix)
                if rr < pupil: tone = WHITE if -3.6 < dx - ix < -1.2 and -3.6 < dy - iy < -1.4 and k > .7 else LOTUS[0]
                elif rr < pupil + 1.6: tone = GOLD[3] if dy < iy else GOLD[2]
                elif rr < 10.2: tone = (LOTUS[3], LOTUS[2], LOTUS[2], LOTUS[1])[int(around(a, 18, 7) * 3.99)] if rr < 8.6 or around(a, 18, 8) > .4 else GOLD[2]
                elif rr < 11.8: tone = LOTUS[1] if rr < 11.2 else LOTUS[0]
                else: tone = SCLERA[2] if dy - top < 1.7 else SCLERA[1] if dy - top < 4.2 or low - dy < 1.6 or abs(e) > .82 else SCLERA[0]
                if dy - top < 1.2 and rr < 11.8 and tone != LOTUS[0]: tone = LOTUS[1]
                p[x, y] = tone
            elif top - 4.2 <= dy < top: n = top - dy; p[x, y] = LOTUS[0] if n > 3.3 else GOLD[1] if n > 2.5 else GOLD[3] if n > 1.4 else GOLD[2] if n > .5 else GOLD[0]
            elif low < dy <= low + 2.9: n = dy - low; p[x, y] = LOTUS[0] if n > 2.1 else GOLD[1] if n > 1.2 else GOLD[2]
    return tidy(im, 3)


def mind_palm(frame, size=(52, 60)):
    """The print of a hand of light strikes from above, rings run away from it over the ground."""
    w, h = size; im, p = blank(w, h); drop_ = (-9, -6, -2, 0, 0, 0, 0, 0, 0)[frame]; big = (.72, .78, .82, .84, .84, .84, .82, .8, .8)[frame]; sh = Shape(w, h)
    for step in range(frame - 3 if frame > 3 else 0, 0, -1):      # the rings: torn arcs, the youngest inside
        ring = 4 + (frame - 3 - (step - 1) * 2.1) * 4.6
        if ring < 5 or ring > 25.5: continue
        for y in range(36, h):
            for x in range(w):
                dx, dy = x + .5 - w / 2, (y + .5 - 49) / .4; rr = math.hypot(dx, dy)
                if abs(rr - ring) < 1.7 and around(math.atan2(dy, dx) + step, 5, 3 + step) > .26 + frame * .02: p[x, y] = (MIND[3] if dy < 0 else MIND[4]) if abs(rr - ring) < .9 else MIND[1]
    if frame < 8:
        for pa, pb, ra, rb, g in placed(palm_parts(.8)[1:], (w / 2 + 1, 33 + drop_), -TAU / 4, big, 1): sh.limb(pa, pb, ra, rb, g)
        seen = (255, 255, 255, 255, 255, 255, 170, 110)[frame]
        for i in range(w * h):
            if sh.g[i] < 0: continue
            x, y = i % w, i // w; e = sh.edge(i); n = -sh.d[i]
            if e == 1 or (frame >= 6 and e == 0 and (n > 1.6 or frame == 7)): continue
            p[x, y] = veil(MIND[0] if frame < 6 else MIND[1], 255 if frame < 7 else 170) if e == 2 else veil(WHITE if frame in (3, 4) and n > 1.5 else MIND[4] if frame in (3, 4) or (n > 1.6 and frame in (2, 5)) else MIND[3] if n > 1.4 or frame in (2, 5) else MIND[2], seen)
        for j in range(5 if frame < 3 else 0):                     # it comes down fast
            x = int(w / 2 + (-9.5, -4, 1.5, 7, -13)[j] * big / .84 + 1); top = next((y for y in range(h) if sh.g[y * w + x] >= 0), None)
            if top is None: continue
            for y in range(max(0, top - 4 - (9, 7, 5)[frame] - j % 2 * 3), top - 2): p[x, y] = veil(MIND[3] if y > top - 7 else MIND[2], 170 if y > top - 7 else 110)
    if frame == 3:
        for j in range(8): a = j * TAU / 8 + .3; put(p, size, int(w / 2 + math.cos(a) * 21), int(49 + math.sin(a) * 8), WHITE, True); put(p, size, int(w / 2 + math.cos(a) * 19), int(49 + math.sin(a) * 7), MIND[3], True)
    return tidy(im, 2)


def petal(sh, fills, mid, a, r0, long, wide, curl, group, t0, t1):
    """The outline of a petal as two lines that meet at its tip, bent to one side."""
    def at(far, off): b = a + curl * (far / 100) ** 1.3; x, y = math.cos(b) * far - math.sin(b) * off, math.sin(b) * far + math.cos(b) * off; return (mid[0] + x, mid[1] + y * FLAT)
    sides = []
    for side in (-1, 1):
        points = [at(r0 + long * s, side * wide * .5 * math.sin(min(1, s * 1.08) * math.pi) ** .8 * (1 - .25 * s)) for s in (0, .18, .4, .62, .82, 1)]; sides.append(points)
        sh.strand(points, (.75, 1.5, 1.3, .95, .6), group, t0, t1)
    if fills is not None: fills.append((smooth(sides[0], 6) + smooth(sides[1], 6)[::-1], t1))
    return at(r0 + long, 0)


@functools.lru_cache(None)
def lotus_parts(size, radius, seed):
    """Petals in three rows that all lean one way, veins and curls of gold between them."""
    w, h = size; mid = (w / 2, h / 2); sh = Shape(w, h); rng = random.Random(seed); fills = []; k = radius / 100
    for j in range(5):
        a = j * TAU / 5 + rng.uniform(-.08, .08) - .6; tip = petal(sh, fills, mid, a, 5 * k, 36 * k * rng.uniform(.9, 1.1), 25 * k, .9, 0, .04, .4)
    for j in range(5):
        a = (j + .5) * TAU / 5 + rng.uniform(-.08, .08) - .6; long = 47 * k * rng.uniform(.88, 1.1); petal(sh, fills, mid, a, 15 * k, long + 6 * k, 33 * k, 1.0, 0, .2, .7)
        def at(far, off=0.0): b = a + 1.0 * (far / 100) ** 1.3; return (mid[0] + math.cos(b) * far - math.sin(b) * off, mid[1] + (math.sin(b) * far + math.cos(b) * off) * FLAT)
        sh.strand([at(18 * k + long * s) for s in (0, .3, .6, .9)], (.5, 1.0, .8, .45), 1, .22, .62)
    for j in range(10):
        a = (j + .25) * TAU / 10 + rng.uniform(-.07, .07) - .6; long = (50 if j % 2 else 38) * k * rng.uniform(.92, 1.06); r0 = (40 if j % 2 else 46) * k
        petal(sh, fills if j % 2 else None, mid, a, r0, long, (24 if j % 2 else 16) * k, 1.1, 0, .52, .96)
        def at(far, off=0.0): b = a + 1.1 * (far / 100) ** 1.3; return (mid[0] + math.cos(b) * far - math.sin(b) * off, mid[1] + (math.sin(b) * far + math.cos(b) * off) * FLAT)
        if j % 2: sh.strand([at(r0 + 3 + long * s) for s in (0, .35, .7)], (.5, .9, .45), 1, .55, .85)
        else:
            far = r0 + long; sh.strand([at(far + s * 2.4, -(1 - math.cos(s * 1.15)) * (5.2 - s * .5) * k) if s < 4 else at(far + 6 - (s - 4) * 3.5, -8.5 * k + (s - 4) * 2.8) for s in range(0, 6)], (.95, .95, .8, .5), 1, .9, 1.0)
    return sh, fills


def eye_web(frame, size=(200, 144), radius=96, seed=6):
    """A lotus of lines opens on the ground: petals of violet light that lean one way, veins and curls of gold, light that runs outwards."""
    w, h = size; grown, beat, faded = stage(frame, 4, 4); sh, fills = lotus_parts(size, radius, seed); back = Image.new("RGBA", size); pen = ImageDraw.Draw(back)
    for n, (points, t1) in enumerate(fills if not faded else ()):
        if t1 <= grown + .12: pen.polygon([(round(x), round(y)) for x, y in points], fill=((196, 120, 255, 170) if beat is not None and (n + beat) % 4 == 0 else (150, 62, 232, 170) if t1 < .9 else (110, 44, 190, 170)))
    im, p = blank(w, h)
    for i in range(w * h):
        g = sh.g[i]
        if g < 0 or sh.u[i] > grown * 1.02: continue
        if faded and (sh.d[i] > -.3 * faded or sh.u[i] > (1, .8, .56)[faded]): continue
        u = sh.u[i]; young = grown < 1 and u > grown - .12; wave = beat is not None and frac(u * 1.6 - beat / 4) < .17; deep = sh.d[i] < -.75
        if g: tone = WHITE if young else GOLD[3] if wave or deep else GOLD[2]
        else: tone = GOLD[3] if young else LOTUS[4] if wave and deep else LOTUS[3] if wave or deep else LOTUS[2]
        p[i % w, i // w] = tone
    im = outlined(tidy(im, 3), LOTUS[0] if faded < 2 else veil(LOTUS[1], 170)); back.alpha_composite(im)
    return back


def pictures():
    """name: (cells, directions, pictures per second, loops, varied)"""
    return {
        "flame_fist": ([flame_fist(d, i) for d in range(8) for i in range(5)], 8, 14, True), "fist_blast": ([fist_blast(i) for i in range(7)], 1, 15), "fist_scorch": ([fist_scorch(i) for i in range(9)], 1, 11),
        "titan_fist": ([titan_fist(i) for i in range(12)], 1, 12), "titan_web": ([titan_web(i) for i in range(10)], 1, 10),
        "flood_palm": ([flood_palm(i) for i in range(10)], 1, 13), "flood_web": ([flood_web(i) for i in range(10)], 1, 11),
        "inner_eye": ([third_eye(i) for i in range(12)], 1, 9), "mind_palm": ([mind_palm(i) for i in range(9)], 1, 14), "eye_web": ([eye_web(i) for i in range(10)], 1, 10),
    }


def icons():
    """For cards and lists, at most 48 pixels wide and high."""
    return {"FIGHTING+FIRE": cropped(flame_fist(0, 1, (48, 40), .95, 22.0, 8, 10.5)), "FIGHTING+GROUND": cropped(titan_fist(4, .42)),
            "FIGHTING+WATER": cropped(flood_palm(3, .62)), "FIGHTING+PSYCHIC": cropped(third_eye(6, .41))}
