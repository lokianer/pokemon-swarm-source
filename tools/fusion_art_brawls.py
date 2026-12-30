"""More pictures of fused attacks for fusion_art.py: the shadow fists, the glitter glove, the knockout and the ambush.

All of them are drawn by this file, nothing comes from the games. Fists, gloves, the bell and the panther are limbs that lie over
each other (Shape of fusion_art_fists.py), each with its own material. The grounds are fields worked out once: a pool of shadow with
tongues of flame, confetti in sweeping bands, a training ground of canvas and rope, tall grass in the moonlight."""
import functools, math, pathlib, random, sys
from PIL import Image

sys.dont_write_bytecode = True
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from fusion_art import lerp, noise, ramp, smooth
from fusion_art_tree import put, spark, tidy
from fusion_art_spirits import soft
from fusion_art_glow import around, clamp
from fusion_art_fists import Shape, blank, cropped, fist_parts, placed, stage

TAU = math.tau
NONE = (0, 0, 0, 0)
WHITE = (255, 255, 255, 255)
FLAT = .72
# From the line around it to the light.
SHADOW = ramp("07040f 150d2e 2a1a56 4c2e98 8e60f2 d6beff")
SCARF = ramp("3c0830 86145c c8308c f478c4 ffd0ee")
ROSE = ramp("7a1048 c42a78 f0589c ff8ebc ffc4dc fff0f6")
CUFF = ramp("8a3a78 d8a8d0 f6e2f2 ffffff")
STAR = ramp("8a4a08 e09a18 ffd43c fff6a8")
MINT = ramp("0c6a62 28b8a0 8cf0d4")
SKY = ramp("2a4aa8 5a96f0 b4dcff")
LEATHER = ramp("3a0808 6e1010 a81c18 d43424 f06a48 ffb898")
WRAP = ramp("4a3420 a08660 d8c8a0 f6eed6 ffffff")
DUST = ramp("5a4630 a48c64 d8c49c f4ead2")
BRASS = ramp("3a2204 7a4c0a b88416 e8bc34 ffe680 fffbe0")
TIMBER = ramp("2c1608 54300e 7e4c18 a66e2a c8944a")
CANVAS = ramp("4a3a2a 8a7658 b8a682 d8ccac f0e8d0 ffffff")
ROPE = ramp("4a0a0a 921a14 d03a24 f4805c")
HEMP = ramp("4a3a1e 947a44 d6c088 f8eccc")
PANTHER = ramp("04050c 0e1022 1a1d3a 2c3662 5068ac 9cb4e8")
EYE = ramp("7a4400 f0b000 ffe640 ffffc0")
NIGHT = ramp("06141c 0e2a30 184a44 2c7460 6cb49c c8f0e4")


def ik(a, b, first, second, bend):
    """The joint between two bones from a to b, `bend` (1 or -1) is the side it gives way to. Returns the joint and where the end comes to lie."""
    dx, dy = b[0] - a[0], b[1] - a[1]; far = math.hypot(dx, dy) or .01; d = min(far, first + second - .05); base = math.atan2(dy, dx)
    turn = base + bend * math.acos(clamp((first * first + d * d - second * second) / (2 * first * d), -1, 1))
    return (a[0] + math.cos(turn) * first, a[1] + math.sin(turn) * first), (a[0] + dx / far * d, a[1] + dy / far * d)


class Body(Shape):
    """A Shape whose limbs are given in the pixels of the full picture and drawn `k` times as large, moved by `move`."""
    def __init__(self, w, h, k=1.0, move=(0, 0)): super().__init__(round(w * k), round(h * k)); self.k = k; self.move = move
    def at(self, q): return ((q[0] + self.move[0]) * self.k, (q[1] + self.move[1]) * self.k)
    def bone(self, a, b, ra, rb, group): self.limb(self.at(a), self.at(b), ra * self.k, rb * self.k, group, 0, math.dist(a, b))
    def curve(self, points, radii, group, bend=6): self.strand([self.at(q) for q in points], [r * self.k for r in radii], group, 0, 1, bend)
    def paint(self, tone, until=None):
        im, p = blank(self.w, self.h); w = self.w
        for i, g in enumerate(self.g):
            if g >= 0 and (until is None or i // w <= until):
                c = tone(self, i)
                if c: p[i % w, i // w] = c
        return im, p


def plain(sh, i, tones):
    """Line, fold, then four tones by how a pixel faces the light from the upper left."""
    e = sh.edge(i)
    if e: return tones[0] if e == 2 else tones[1]
    lit = sh.light(i)
    if lit > .5 and -sh.d[i] < 2.8 and len(tones) > 5: return tones[5]
    return tones[min(len(tones) - 1, 4)] if lit > .3 else tones[3] if lit > -.1 else tones[2] if lit > -.55 else tones[1]


def blot(p, size, cx, cy, rx, ry, seed, tones, torn=.5, force=False):
    """A torn patch: `tones` from its rim to its middle."""
    for y in range(int(cy - ry - 2), int(cy + ry + 3)):
        for x in range(int(cx - rx - 2), int(cx + rx + 3)):
            dx, dy = (x + .5 - cx) / rx, (y + .5 - cy) / ry; d = math.hypot(dx, dy) + torn * (soft(x / 3.1 + seed, y / 2.6, seed) - .5) * 1.6
            if d < 1: put(p, size, x, y, tones[min(len(tones) - 1, int((1 - d) * len(tones) * 1.4))], force)


def star_shape(p, size, cx, cy, r, turn, tones, points=5, deep=.46):
    """A star: `tones` are line, body, light."""
    for y in range(int(cy - r - 2), int(cy + r + 3)):
        for x in range(int(cx - r - 2), int(cx + r + 3)):
            dx, dy = x + .5 - cx, y + .5 - cy; a = (math.atan2(dy, dx) - turn) % (TAU / points) / (TAU / points); edge = r * deep / (deep + (1 - deep) * abs(a * 2 - 1)); d = math.hypot(dx, dy) - edge
            if d < 0: put(p, size, x, y, tones[2] if d < -r * .32 or (dx + dy < -r * .2 and d < -.6) else tones[1], True)
            elif d < 1 and tones[0]: put(p, size, x, y, tones[0], True)


def heart(p, size, cx, cy, r, tones):
    """A heart: `tones` are line, body, light."""
    for y in range(int(cy - r - 2), int(cy + r + 3)):
        for x in range(int(cx - r - 2), int(cx + r + 3)):
            u, v = (x + .5 - cx) / r * 1.2, -(y + .5 - cy) / r * 1.2 + .25; f = (u * u + v * v - 1) ** 3 - u * u * v ** 3
            if f < 0: put(p, size, x, y, tones[2] if u < -.2 and v > .3 and f < -.12 else tones[1], True)
            else:
                u2 = [((x + .5 + i - cx) / r * 1.2, -(y + .5 + j - cy) / r * 1.2 + .25) for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1))]
                if any((a * a + b * b - 1) ** 3 - a * a * b ** 3 < 0 for a, b in u2): put(p, size, x, y, tones[0], True)


def stroke(p, size, points, tones, wide=1.0, bend=8, force=True):
    """A thin line along a soft curve, `tones` from its beginning to its end."""
    line = smooth(points, bend) if len(points) > 2 else [points[0], points[-1]]; n = max(1, len(line) - 1)
    for i in range(n):
        (ax, ay), (bx, by) = line[i], line[i + 1]; steps = max(1, math.ceil(math.dist(line[i], line[i + 1]) * 2)); c = tones[min(len(tones) - 1, int(i / n * len(tones)))]
        for s in range(steps + 1):
            x, y = lerp(ax, bx, s / steps), lerp(ay, by, s / steps)
            put(p, size, int(x), int(y), c, force)
            if wide > 1: put(p, size, int(x), int(y) + 1, c, force)


def melted(im, step, ground, seed, tones, steps=4):
    """What is left when a figure sinks into its own shadow: it sags into a pool, its outline runs into strips."""
    w, h = im.size; a = im.load(); out, p = blank(w, h); squash = (.62, .36, .18, .07)[step - 1]
    for x in range(w):
        sag = squash * (.75 + .5 * soft(x / 4, step, seed))
        if soft(x / 2.5, 0, seed + 2) < step * .11: continue
        for y in range(h):
            c = a[x, y]
            if not c[3]: continue
            ny = round(ground - (ground - y) * sag)
            if 0 <= ny < h: p[x, ny] = c if step < 2 and sum(c[:3]) > 330 else tones[1 if (x + step) % 3 else 2] if sum(c[:3]) > 100 else tones[0]
    return out


# DARK + FIGHTING: the shadow boxer -------------------------------------------------------------------------------------------------
def shadow_tone(sh, i):
    """Living shadow cut in facets: indigo within, glowing violet cracks where one finger lies on the next, a sharp light rim."""
    e = sh.edge(i); lit = sh.light(i)
    if e == 2: return SHADOW[5] if lit > .3 else SHADOW[4] if lit > -.35 else SHADOW[3]
    if e: return SHADOW[5] if lit > .2 else SHADOW[4]
    deep = -sh.d[i]
    if lit > .4 and deep < 3: return SHADOW[3]
    return SHADOW[2] if lit > -.1 else SHADOW[1] if lit > -.6 or deep > 3 else SHADOW[0]


def flame_tone(s, i):
    """Dark flame: half clear and torn, opaque only where it is thick and near the fist."""
    e = s.edge(i); g = s.g[i]
    if e == 2: return SHADOW[4] if s.light(i) > -.2 else SHADOW[3]
    if not g and s.u[i] > .5 and -s.d[i] > 1.6: return SHADOW[1] if -s.d[i] < 3.4 else SHADOW[0]
    return (SHADOW[3] if noise(i % s.w // 2, i // s.w // 2, 6) < .4 or (g and s.u[i] > .6) else SHADOW[2])[:3] + (170,)


STRIKE = ((.28, 0), (1, -.1), (.6, -.05), (0, .28), (-.1, 1), (-.05, .6))      # how far the lower and the upper fist have shot out
def shadow_boxer(frame, k=1.0):
    """Two big fists of living shadow without a body, each on a long tail of dark flame that comes out of the ground: they strike in turn."""
    w, h = round(92 * k), round(96 * k); size = (w, h); ph = TAU * frame / 6; fire = Body(92, 96, k); sh = Body(92, 96, k); hot = []
    for n, (rest, out, root, lift) in enumerate((((40, 31), (71, 33), (10, 98), -1), ((47, 62), (73, 60), (22, 98), 1))):
        reach = STRIKE[frame][1 - n]; at = (lerp(rest[0], out[0], reach), lerp(rest[1], out[1], reach) + 1.5 * math.sin(ph + n * 2)); turn = (-.34 if n == 0 else .2) * (1 - max(0, reach)) - .28 * min(0, reach) * lift
        wrist = (at[0] - math.cos(turn) * 19, at[1] - math.sin(turn) * 19); coil = max(0, -reach) * 10 + (1 - abs(reach)) * 3
        sway = 5 * math.sin(ph + n * 2.4)
        line = [root, (root[0] + 5 + sway - coil * .4, lerp(root[1], wrist[1], .3) + 4), (lerp(root[0], wrist[0], .4) - coil - sway * .8, lerp(root[1], wrist[1], .68) + (8 if n else 5)), (wrist[0] - 9, wrist[1] + 4 - lift * 1.5), (wrist[0] + 3, wrist[1])]
        fire.curve(line, [1.4, 3.0, 4.8, 6.4, 6.4], 0, 8)
        soft_line = smooth(line, 5)
        for q in range(5, len(soft_line) - 2, 4):          # tongues that tear off the tail
            x, y = soft_line[q]; dx, dy = soft_line[q + 1][0] - x, soft_line[q + 1][1] - y; far = math.hypot(dx, dy) or 1; side = 1 if (q // 3 + n) % 2 else -1; beat = (frame + q) % 6 / 6
            long = (9 + 8 * noise(q, n, 3)) * (.5 + .7 * beat) * (.5 + q / len(soft_line)); nx, ny = -dy / far * side, dx / far * side; bx, by = -dx / far, -dy / far
            tip = [(x + nx * 2, y + ny * 2), (x + nx * (4 + long * .4) + bx * long * .5, y + ny * (4 + long * .4) + by * long * .5 - long * .25), (x + nx * (3 + long * .5) + bx * long * 1.1, y + ny * (3 + long * .5) + by * long * 1.1 - long * .7)]
            fire.curve(tip, [4.4, 3.0, .7], 1 + q, 5)
        for a, b, ra, rb, g in placed(fist_parts(), at, turn, 1.22, 1, n * 6): sh.bone(a, b, ra, rb, g)
        if frame % 3 == 1 and reach == 1: hot.append((at[0] + math.cos(turn) * 12, at[1] + math.sin(turn) * 12))
    im, p = fire.paint(flame_tone, h - 1); body, _ = sh.paint(shadow_tone); im.alpha_composite(body); p = im.load()
    for hx, hy in hot:                 # violet light bursts from the knuckles
        star_shape(p, size, (hx + 3) * k, hy * k, 9 * k, .2, (SHADOW[3], SHADOW[4], SHADOW[5]), 4, .34)
        for j in range(7):
            a = -1.25 + j * .42 + .12 * (noise(j, frame, 4) - .5); near = 8 + 2 * noise(j, 5); far = near + 5 + 6 * noise(j, frame, 6)
            for q in range(int(near * k), int(far * k)): put(p, size, int(hx * k + math.cos(a) * q), int(hy * k + math.sin(a) * q), SHADOW[5] if q < far * k - 3 else SHADOW[4], True)
    ground = h - 1
    for x in range(round(2 * k), round(40 * k)):           # the shadow they rise from, torn
        v = soft(x / (5 * k) + frame * 1.3, 2, 7)
        if v > .4: put(p, size, x, ground, SHADOW[1], True); put(p, size, x, ground - 1, SHADOW[0] if v < .52 else SHADOW[2], True)
        if v > .62: put(p, size, x, ground - 2, SHADOW[4], True)
    return tidy(im)


def shadow_fist_icon():
    """One fist of shadow from the front: four fingers side by side, the thumb across them, its tail of flame below."""
    fire = Body(44, 48); sh = Body(44, 48)
    fire.curve([(22, 30), (17, 38), (24, 44), (20, 48)], [8, 6, 3.6, 1.2], 0, 8)
    for q, (x, y, long) in enumerate(((7, 40, 8), (33, 36, 9), (27, 45, 6))): fire.curve([(x, y - long), (x + (2 if q else -2), y - long * .4), (x, y)], [2.8, 2.0, .6], 1 + q, 4)
    sh.bone((11, 25), (33, 25), 8.4, 8.4, 0)
    for q, (x, top) in enumerate(((8.5, 11), (17, 8.5), (25.5, 8.5), (34, 11.5))): sh.bone((x, top), (x, 20), 4.5, 4.7, 1 + q)
    sh.bone((9, 27.5), (23, 30), 4.6, 4.2, 5); sh.bone((23, 30), (29, 27), 4.2, 3.6, 5)
    im, _ = fire.paint(flame_tone); body, _ = sh.paint(shadow_tone); im.alpha_composite(body)
    return cropped(tidy(im))


def splinters(size, frame, seed, count, far, tones, wide=3.4, start=(.1, .3, .48, .62, .74, .84), long=(.55, .7, .66, .56, .44, .3)):
    """Thin wedges that fly apart from an empty middle, none like its neighbour. `tones`: line, body, rim, hot."""
    w, h = size; im, p = blank(w, h); cx, cy = w / 2, h / 2
    for j in range(count):
        a = TAU * (j + .15 + .7 * noise(j, seed)) / count; big = .55 + .45 * noise(j, seed, 2); c, s = math.cos(a), math.sin(a)
        r0 = far * start[frame] * (.8 + .3 * noise(j, seed, 3)); ln = far * long[frame] * big; half = wide * big * (1 - frame * .1); bend = (noise(j, seed, 4) - .5) * .5
        for y in range(h):
            for x in range(w):
                dx, dy = x + .5 - cx, y + .5 - cy; u = (dx * c + dy * s - r0) / max(ln, .1)
                if not 0 <= u <= 1: continue
                v = -dx * s + dy * c - bend * ln * u * (1 - u) * 2; edge = half * (1 - abs(u * 2 - .7) ** 1.6 / 1.5) * (1 if u > .35 else u / .35 * .8 + .2)
                if abs(v) > edge: continue
                p[x, y] = tones[3] if frame < 2 and u < .5 and abs(v) < edge - 1 else tones[0] if edge - abs(v) < .9 and v > 0 else tones[2] if edge - abs(v) < 1.1 or (frame < 3 and u < .3) else tones[1]
    return im, p


def shadow_punch_hit(frame, size=(52, 52), seed=4):
    """Black splinters with a violet rim that fly apart around an empty middle."""
    im, p = splinters(size, frame, seed, 7, 25, (SHADOW[0], SHADOW[1], SHADOW[4], SHADOW[5]), 5.2); cx, cy = size[0] // 2, size[1] // 2
    if frame < 2: star_shape(p, size, cx, cy, (9, 6)[frame], 0, (SHADOW[3], SHADOW[4], SHADOW[5]), 4, .34)          # the flash
    return tidy(im, 3)


def shadow_step(frame, size=(60, 30)):
    """Two footprints of shadow, one after the other, that smoke and wear away."""
    w, h = size; im, p = blank(w, h); gone = max(0, frame - 4) / 4
    for j, (cx, cy) in enumerate(((20, 10), (39, 20))):
        if frame < j: continue
        for y in range(h):
            for x in range(w):
                rough = soft(x / 2.3 + j * 9, y / 2.0, 3) - .5; hole = noise(x // 2, y, 5 + j)
                sole = math.hypot((x + .5 - cx - 3) / (9.6 - 2.2 * clamp((cx - x) / 8)), (y + .5 - cy) / 4.3) + rough * .4 + gone * .7; heel = math.hypot((x + .5 - cx + 11) / 4.6, (y + .5 - cy - .5) / 3.5) + rough * .4 + gone * .7
                d = min(sole, heel)
                if d < 1: p[x, y] = SHADOW[0] if d > .8 else SHADOW[4] if d > .62 and frame - j < 2 else SHADOW[3] if d > .6 and y + .5 < cy else SHADOW[1] if hole > .25 else SHADOW[2]
        age = frame - j - 1
        if 0 <= age < 6:               # smoke
            for q in range(3):
                x0 = cx - 7 + q * 7 + 2 * noise(q, j, 9); top = 3 + age * 2.2 + 3 * noise(q, j, 8)
                for s in range(int(top)):
                    if s < age * 1.4 - 2: continue
                    x = x0 + 2.2 * math.sin(s / 2.2 + q + j * 2 + age * .7); c = SHADOW[3][:3] + (170 if s < top * .5 else 110,)
                    put(p, size, int(x), int(cy - 3 - s), c); put(p, size, int(x) + 1, int(cy - 3 - s), c)
    return tidy(im)


def shadow_ring_web(frame, size=(208, 150)):
    """A pool of shadow with torn lobes; long tongues like flames reach out of it to one side, violet light runs along them."""
    w, h = size; mx, my = w / 2, h / 2; grown, beat, fade = stage(frame, 4, 4); step = beat if beat is not None else 0; sh = Shape(w, h); px, py = -34, 2
    thin = 1 - fade * .3; big = (.45 + .55 * grown) * (1 - fade * .16)
    for n in range(6):
        a = -.95 + n * .38 + .16 * (noise(n, 3) - .5); long = (74 + 40 * noise(n, 4)) * (1 - abs(n - 2.5) * .08) * grown * (1 - fade * .2); wave = 11 + 8 * noise(n, 5); turn = (noise(n, 6) - .5) * .5
        line = []
        for q in range(8):
            t = q / 7; far = 12 * big + long * t; b = a * (1 - t * .5) + turn * t; off = wave * math.sin(t * 6.4 + n * 2.1 - step * .8) * t ** .7
            line.append((mx + px + math.cos(b) * far - math.sin(b) * off, my + (py + math.sin(b) * far * 1.15 + math.cos(b) * off) * FLAT))
        sh.strand(line, [r * thin for r in (11, 10, 8.6, 7.6, 6, 4.4, 2.6, .6)], n, 0, 1, 6)
    im, p = blank(w, h)
    for y in range(h):
        for x in range(w):
            i = y * w + x; dx, dy = x + .5 - mx - px, (y + .5 - my) / FLAT - py; a = math.atan2(dy, dx); r = math.hypot(dx, dy * 1.12)
            pool = r / ((24 + 34 * around(a, 5, 8) + 9 * around(a, 13, 9)) * big) + (soft(x / 3.2, y / 2.6, 4) - .5) * .24
            g = sh.g[i]
            if pool >= 1 and g < 0: continue
            deep = max((1 - pool) * 16, -sh.d[i] if g >= 0 else 0); out = [0 <= x + q < w and 0 <= y + r < h and sh.g[i + q + r * w] < 0 for q, r in ((0, -1), (0, 1), (-1, 0), (1, 0))]
            rim = pool > .93 and (g < 0 or -sh.d[i] < 1) if pool < 1 else sh.edge(i) == 2
            flow = soft(x / 9 - step * 1.6, y / 3.6 + (g + 1) * 3, 12); hole = soft(x / 6.5, y / 4.5, 13)
            if rim: c = SHADOW[4] if (y + .5 - my) / FLAT - py < 4 * math.sin(x / 9) else SHADOW[0]
            elif deep < 2.2: c = SHADOW[2]
            elif beat is not None and flow > .7 and deep > 2.6: c = SHADOW[5] if flow > .8 else SHADOW[4]
            elif hole > .66: c = SHADOW[2][:3] + (170,)
            else: c = SHADOW[1] if hole > .3 else SHADOW[0]
            p[x, y] = c
    if beat is not None:               # embers rise from the tongues
        for j in range(12):
            x = mx - 10 + 100 * noise(j, 3); y = my + (noise(j, 4) - .5) * 80
            if (j + beat) % 4 < 2 and sh.g[int(y) * w + int(x)] >= 0: spark(p, size, int(x), int(y) - 4 - 2 * ((j + beat) % 4), j % 3 == 0, SHADOW[4])
    return tidy(im)


# FAIRY + FIGHTING: the glitter glove -----------------------------------------------------------------------------------------------
def glitter_glove(frame, k=1.0):
    """A pink boxing glove with a white cuff and a golden star flies to the right, ribbons and glitter behind it."""
    bob = (0, -1, 0, 1)[frame % 4]; sh = Body(60, 48, k, (0, bob)); ph = TAU * frame / 4
    for j, (y, long, tones) in enumerate(((19, 22, 0), (27, 19, 1))):          # two ribbons, each a wave that runs along it
        line = [(24 - long * q / 4, y + (1.6 + q * .6) * math.sin(q * 1.15 - ph + j * 2.4) * min(1, q / 1.5)) for q in range(5)]
        sh.curve(line, [1.9, 2.0, 1.8, 1.5, .8], j, 6)
    sh.bone((21, 23), (25, 23), 9.2, 9.6, 2)                                   # the cuff
    sh.bone((33, 22.5), (43, 22), 12.2, 12.6, 3)
    sh.bone((28, 30), (38, 33.5), 4.6, 4.0, 4)          # the thumb
    def tone(s, i):
        g = s.g[i]
        if g < 2:
            if s.edge(i) == 2: return (ROSE, STAR)[g][0]
            return (ROSE[4], ROSE[2], STAR[3], STAR[1])[g * 2 + (math.sin(s.u[i] * 13 - ph) > 0)]
        if g == 2:
            x = i % s.w / s.k
            return CUFF[0] if s.edge(i) == 2 else CUFF[1] if s.edge(i) or x > 28.6 or s.light(i) < -.4 else CUFF[3] if s.light(i) > .2 else CUFF[2]
        return plain(s, i, ROSE) if g == 3 else ROSE[0] if s.edge(i) else ROSE[2] if s.light(i) > .2 else ROSE[1]
    im, p = sh.paint(tone); size = im.size
    for x in range(round(13 * k), round(21 * k)):          # the cuff is cut off straight
        for y in range(size[1]):
            if p[x, y][3] and sh.g[y * sh.w + x] == 2: p[x, y] = NONE if x < round(15 * k) else CUFF[0] if x == round(15 * k) else p[x, y]
    star_shape(p, size, 40 * k, (19.5 + bob) * k, 6.4 * k, -TAU / 4, (STAR[0], STAR[2], STAR[3]))
    for j in range(7 if k > .7 else 3):                   # glitter
        x = (22 - (frame * 5 + j * 7.3) % 22) * k; y = (8 + 31 * noise(j, 5) + 2 * math.sin(j + ph)) * k
        if (j + frame) % 3 == 0: star_shape(p, size, x, y, 2.6, 0, (ROSE[1], STAR[3], WHITE), 4, .3)
        else: spark(p, size, int(x), int(y), j % 2 == 0, ROSE[3] if j % 2 else STAR[2])
    return tidy(im)


def glitter_pow(frame, size=(60, 56), seed=3):
    """Stars and hearts fly apart from a flash, thin rays between them."""
    w, h = size; im, p = blank(w, h); cx, cy = w / 2, h / 2; out = (.2, .46, .66, .8, .9, .96, 1)[frame]; small = (1, 1, 1, .9, .75, .6, .42)[frame]
    for j in range(9):                 # rays, each of its own length
        a = TAU * (j + .5 * noise(j, seed)) / 9 + .3; far = 27 * out * (.6 + .4 * noise(j, seed, 1)); near = far * (.25 + .5 * frame / 6) + 2
        if frame > 4 and j % 2: continue
        for q in range(int(near), int(far)):
            if frame > 2 and q % 5 == 4: continue
            put(p, size, int(cx + math.cos(a) * q), int(cy + math.sin(a) * q * .92), (STAR[3] if q < far * .6 else ROSE[3] if j % 2 else STAR[2]), True)
    for j in range(8):                 # what flies
        a = TAU * (j + .2 + .6 * noise(j, seed, 2)) / 8; far = (10 + 14 * noise(j, seed, 3) + 4) * out; x, y = cx + math.cos(a) * far, cy + math.sin(a) * far * .92 + frame * frame * .12
        r = (4.6 if j % 4 == 0 else 3.4) * small
        if r < 1.7: spark(p, size, int(x), int(y), True, ROSE[3] if j % 2 else STAR[2])
        elif j % 2: heart(p, size, x, y, r * 1.05, (ROSE[0], ROSE[2], ROSE[4]))
        else: star_shape(p, size, x, y, r * 1.2, a + frame * .5, ((STAR[0], STAR[2], STAR[3]), (MINT[0], MINT[1], MINT[2]))[j % 4 == 2])
    if frame < 3:                      # the flash
        r = (8, 6, 3.4)[frame]; star_shape(p, size, cx, cy, r * 1.7, TAU / 8, (ROSE[2], ROSE[4], WHITE), 4, .3); star_shape(p, size, cx, cy, r, 0, (None, WHITE, WHITE), 4, .42)
    return tidy(im)


@functools.lru_cache(None)
def glitter_parts(seed=5):
    """Bands that sweep over the ground like thrown streamers: where each runs, and the scraps of paper strewn along them."""
    rng = random.Random(seed); bands, scraps = [], []
    for j, (turn, off, bow) in enumerate(((-.5, -34, 30), (.35, -6, -34), (-.2, 26, 24), (1.25, 8, 26))):
        c, s = math.cos(turn), math.sin(turn); line = []
        for q in range(-10, 11):
            u = q / 10; x = u * 96; y = off + bow * (1 - u * u) - bow * .5 + 7 * math.sin(u * 5 + j * 2); line.append((x * c - y * s, (x * s + y * c) * FLAT))
        line = [(x, y) for x, y in smooth(line, 14) if math.hypot(x / 99, y / 70) < 1]; bands.append(line)
        for n in range(90):
            x, y = line[rng.randrange(len(line))]; far = rng.gauss(0, 8.5); a = rng.uniform(0, TAU)
            scraps.append((x + math.cos(a) * far, y + math.sin(a) * far * FLAT, rng.randrange(5), rng.randrange(4), rng.random(), j))
    return bands, scraps


PAPER = (ROSE[2:5], STAR[1:4], MINT, SKY, (ROSE[1], ROSE[3], WHITE))
def glitter_web(frame, size=(200, 144)):
    """Confetti, streamers and glitter strewn in sweeping bands, spots of light wander over them."""
    def edge(x, y, tones): return 0 <= x < size[0] and 0 <= y < size[1] and p[x, y] not in tones[1:]
    w, h = size; mx, my = w / 2, h / 2; grown, beat, fade = stage(frame, 4, 4); bands, scraps = glitter_parts(); im, p = blank(w, h); reach = grown * 1.04 * (1 - fade * .2)
    def near(x, y): return math.hypot(x / 98, y / 70) < reach
    for n in range(44):                # a few grains of glitter between the bands
        a = noise(n, 31) * TAU; far = math.sqrt(noise(n, 32)) * .96; x, y = int(mx + math.cos(a) * far * 96), int(my + math.sin(a) * far * 68)
        if far > reach or n < fade * 14: continue
        lit = beat is not None and (n + beat) % 4 == 0; tones = (ROSE[1], ROSE[3], ROSE[5]) if n % 3 else (STAR[0], STAR[2], STAR[3])
        for i, k, c in ((0, 0, WHITE if lit else tones[2]), (1, 0, tones[1]), (0, 1, tones[1]), (1, 1, tones[0])) + (((-1, 0, tones[1]), (0, -1, tones[2])) if lit else ()): put(p, size, x + i, y + k, c, True)
    for j, line in enumerate(bands):   # the streamers: twisted paper, light and dark in turn, with a darker edge
        tones = (ROSE, STAR, ROSE, MINT)[j]; cut = len(line) * fade * .12
        for i, (x, y) in enumerate(line):
            if not near(x, y) or i < cut or i > len(line) - cut: continue
            twist = math.sin(i * .11 + j * 2); half = .7 + 1.5 * abs(twist); c = tones[-3] if twist < -.25 else tones[-2] if twist < .55 else tones[-1]
            for q in range(-3, 4):
                for r in range(-3, 4):
                    d = math.hypot(q, r * 1.3)
                    if d <= half: put(p, size, int(mx + x) + q, int(my + y) + r, c, True)
                    elif d <= half + 1 and edge(int(mx + x) + q, int(my + y) + r, tones): p[int(mx + x) + q, int(my + y) + r] = tones[1] if len(tones) > 3 else tones[0]
    for x, y, kind, turn, v, j in scraps:      # scraps of paper, each with a darker edge below
        if not near(x, y) or v < fade * .22: continue
        tones = PAPER[kind]; x, y = int(mx + x), int(my + y)
        for i, k in (((0, 0), (1, 0), (2, 0)), ((0, 0), (1, 0), (0, 1), (1, 1)), ((0, 0), (1, 1), (2, 1), (1, 0)), ((0, 0), (0, 1), (1, 1)))[turn]: put(p, size, x + i, y + k, tones[2 if (i + k) == 0 else 1], True); put(p, size, x + i, y + k + 1, tones[0] if kind != 4 else ROSE[1])
    if not fade:
        for n, (x, y, kind, turn, v, j) in enumerate(scraps):      # glitter that lights up in turn
            if n % 5 == 0 and near(x, y) and (beat is None or (n // 5 + beat) % 4 < 2): spark(p, size, int(mx + x + 3), int(my + y - 3), beat is not None and (n // 5 + beat) % 4 == 0, STAR[2] if n % 2 else ROSE[3])
    return tidy(im)


# FIGHTING + NORMAL: the knockout ---------------------------------------------------------------------------------------------------
def puff(p, size, cx, cy, rx, ry, seed, tones=DUST):
    """Dust: a torn streak with holes, its rim lets the ground through."""
    for y in range(int(cy - ry - 1), int(cy + ry + 2)):
        for x in range(int(cx - rx - 1), int(cx + rx + 2)):
            d = math.hypot((x + .5 - cx) / rx, (y + .5 - cy) / ry) + (soft(x / 3.3 + seed, y / 2.1, seed) - .5) * 1.5
            if d < 1 and soft(x / 2.2, y / 1.7 + seed, seed + 1) > .3: put(p, size, x, y, tones[1][:3] + (170,) if d > .62 else tones[2] if d > .25 or y + .5 > cy else tones[3])


RISE = (74, 40, 14, 0, 4, 2, 3, 2, 12, 34, 60, 84)
def uppercut(frame, k=1.0):
    """A worn red leather glove on a bandaged arm shoots out of the ground, strikes upwards and sinks again."""
    sunk = RISE[frame]; sh = Body(76, 108, k, (0, sunk)); lean = (0, 0, 1, 2, 1, 1, 1, 1, 0, 0, 0, 0)[frame]
    sh.curve([(33, 124), (33, 96), (35 + lean, 72), (37 + lean, 54)], [8.2, 8.0, 7.8, 8.2], 0)          # the arm in its bandage
    sh.bone((37 + lean, 53), (38 + lean, 46), 10.2, 10.6, 1)                                           # the cuff
    sh.bone((39 + lean, 33), (41 + lean, 20), 13.6, 14.4, 2); sh.bone((44 + lean, 30), (45 + lean, 18), 11, 12, 2)
    sh.bone((26.5 + lean, 38), (24.5 + lean, 27), 5.4, 5.0, 3)                                         # the thumb
    def tone(s, i):
        g = s.g[i]; x, y = i % s.w / s.k, i // s.w / s.k - sunk; e = s.edge(i)
        if g == 0:
            if e == 2: return WRAP[0]
            band = (y + x * .55) / 5.2; lit = s.light(i)
            if band % 1 < .2: return WRAP[1]
            return WRAP[3] if lit > .1 else WRAP[2] if lit > -.5 or noise(int(band), 3) < .4 else WRAP[1]
        if g == 1:
            if e: return LEATHER[0]
            return WRAP[2] if 33 + lean < x < 43 + lean and int(y) % 3 == 0 else LEATHER[1] if s.light(i) < -.2 else LEATHER[2]
        c = plain(s, i, LEATHER)
        if not e and noise(int(x * k) // 2, int(y * k) // 2, 8) < .1: c = LEATHER[max(1, LEATHER.index(c) - 1)]          # scuffed
        if g == 2 and not e and abs(math.hypot(x - 32 - lean, y - 30) - 9.5) < .7 and int(y) % 3 and y > 24 and x < 36 + lean: c = WRAP[2]      # the seam
        return c
    ground = round(107 * k) - 1; im, p = sh.paint(tone, ground); size = im.size
    if frame in (1, 2, 3):             # it tears the air along
        for j in range(8):
            x = (14 + j * 7 + 3 * noise(j, 4)) * k; top = (sunk + 26 + 30 * noise(j, frame, 5) + abs(j - 3.5) * 5) * k; long = (12 + 16 * noise(j, frame, 6)) * k
            if 22 * k < x < 56 * k: continue
            for q in range(int(long)): put(p, size, int(x), int(top + q), WRAP[3][:3] + (170 if q > long * .4 else 110,))
    if frame in (3, 4):                # the blow
        cx, cy = (44 + lean) * k, (sunk + 6) * k
        for j in range(7):
            a = -TAU / 2 + (j + .5) * TAU / 14 + .2 * (noise(j, 9) - .5); near, far = ((15, 22), (20, 25))[frame - 3]; far += 4 * noise(j, 10)
            for q in range(near, int(far)): put(p, size, int(cx + math.cos(a) * q * k * 1.1), int(cy + 8 * k + math.sin(a) * q * k), WHITE if q < far - 3 else STAR[2], True)
    rng = random.Random(5)
    for j in range(7):                 # earth and dust where it breaks through
        x = (38 + (j - 3) * 6.4 + rng.uniform(-2, 2)) * k; burst = max(0, 1 - abs(frame - 2) / 3) + max(0, 1 - abs(frame - 9) / 3) * .7
        puff(p, size, x + (j - 3) * burst * 3.4 * k, ground - (2.4 + burst * (3 + 8 * rng.random())) * k, (5 + 3 * rng.random() + burst * 3) * k, (2.6 + burst * 2.4) * max(k, .6), j + frame // 2)
    for j in range(9):
        x = int((24 + j * 3.6 + 2 * noise(j, 13)) * k); tall = int((1.5 + 3 * noise(j, 14)) * max(k, .6))
        for q in range(tall): put(p, size, x, ground - q, DUST[0] if q == tall - 1 else DUST[1], True); put(p, size, x + 1, ground - q, DUST[0], True)
    return tidy(im)


def ring_bell(frame, k=1.0):
    """An old brass boxing bell on its wooden bracket: it drops in, is struck and rings, and leaves."""
    drop = (-40, -17, 3, -1)[frame] if frame < 4 else (0, -24)[frame - 10] if frame >= 10 else 0; beat = frame - 4 if 4 <= frame < 10 else None
    shake = (1, -1, 0)[beat % 3] if beat is not None else 0; sh = Body(92, 96, k, (0, drop)); cx, cy = 45 + shake, 44
    sh.bone((22, 78), (70, 78), 5.2, 5.2, 0); sh.bone((46, 78), (46, 60), 6.5, 6.5, 0)          # the bracket: a beam and a short post
    sh.bone((24, 86), (24, 82), 4, 4, 0); sh.bone((68, 86), (68, 82), 4, 4, 0)
    sh.bone((cx, cy), (cx, cy), 25, 25, 1)                                                     # the bell
    struck = beat is not None and beat % 3 == 0; back = 0 if struck else (8, 14)[beat % 3 - 1] if beat is not None else 10
    head = (cx + 27 + back * .8, cy + 14 + back * .5)
    sh.bone((74, 79), (head[0] + 1, head[1] + 3), 1.7, 1.7, 2); sh.bone(head, head, 4.4, 4.4, 3)          # the hammer
    def tone(s, i):
        g = s.g[i]; x, y = i % s.w / s.k, i // s.w / s.k - drop; e = s.edge(i)
        if g == 0:
            if e: return TIMBER[0]
            grain = soft(x / 9, y * 1.2, 4) if y > 72 else soft(x * 1.2, y / 9, 4)
            return TIMBER[1] if grain < .3 else TIMBER[3] if s.light(i) > .2 else TIMBER[2]
        if g == 1:
            if e: return BRASS[0]
            r = math.hypot(x - cx, y - cy); h = math.hypot(x - cx + 8, y - cy + 9)
            if r > 22.6: return BRASS[1] if x + y > cx + cy else BRASS[3]
            if r > 21: return BRASS[0] if x + y > cx + cy + 6 else BRASS[1]
            if r < 3.4: return BRASS[0] if r > 2.4 else BRASS[4]
            if h < 3.6: return BRASS[5]
            band = abs(r - 13) < .8
            c = 4 if h < 9 else 3 if h < 16 else 2 if h < 24 else 1
            if x - cx + y - cy > 18 and r > 12: c = min(c + 1, 3) if r > 18 else c          # light thrown back from below
            return BRASS[max(1, c - 1)] if band else BRASS[c]
        return (BRASS if g == 3 else TIMBER)[0 if e else 3 if s.light(i) > 0 else 2]
    im, p = sh.paint(tone); size = im.size
    if beat is not None:               # it rings: arcs of light on both sides, further out with every picture
        far = (29, 34, 39)[beat % 3]
        for a0, a1 in ((-2.5, -1.75), (2.2, 2.9), (-.9, -.3), (.45, .95)):
            for q in range(int((a1 - a0) * far * 2)):
                a = a0 + q / (far * 2)
                if noise(int(a * 7), beat, 3) < .22: continue
                x, y = (cx + math.cos(a) * far * 1.05) * k, (cy + math.sin(a) * far) * k
                put(p, size, int(x), int(y), BRASS[4] if beat % 3 else WHITE, True); put(p, size, int(x + math.cos(a) * 1.2), int(y + math.sin(a) * 1.2), BRASS[2] if beat % 3 < 2 else BRASS[1])
        if struck: star_shape(p, size, (cx + 23) * k, (cy + 12) * k, 6.5 * max(k, .6), .4, (BRASS[3], WHITE, WHITE), 4, .3)
    if frame >= 10 or frame < 2:       # streaks of its way
        for j in range(6):
            x = int((24 + j * 9 + 3 * noise(j, 5)) * k); top = (drop + (78 if frame >= 10 else 4) + 10 * noise(j, 6)) * k
            for q in range(int((10 + 12 * noise(j, 7)) * k)): put(p, size, x, int(top + q if frame >= 10 else top - q), BRASS[4][:3] + (170 if q < 8 else 110,))
    return tidy(im)


@functools.lru_cache(None)
def ring_parts(seed=7):
    """Three ropes that lie in loose curves, and where the scraps of canvas lie."""
    ropes = []
    for j, (turn, off, bow, wave) in enumerate(((-.28, -30, 22, 9), (.2, 4, -30, 12), (-.12, 34, 16, 8))):
        c, s = math.cos(turn), math.sin(turn); line = []
        for q in range(-9, 10):
            u = q / 9; x = u * 92; y = off + bow * (u * u - .4) + wave * math.sin(u * 4.4 + j * 2.2); line.append((x * c - y * s, (x * s + y * c) * FLAT))
        ropes.append([(x, y) for x, y in smooth(line, 16) if math.hypot(x / 100, y / 71) < 1])
    scraps = [(-48, -18, 40, 21, 1), (30, -30, 36, 17, 2), (40, 16, 44, 20, 3), (-34, 30, 38, 17, 4), (-2, 0, 30, 14, 5)]
    return ropes, scraps


def ring_web(frame, size=(208, 150)):
    """A training ground worn down: scraps of canvas with dents, loose ropes, chalk dust, splashes of light."""
    def edge(x, y, tones): return 0 <= x < size[0] and 0 <= y < size[1] and p[x, y] not in tones[1:]
    w, h = size; mx, my = w / 2, h / 2; grown, beat, fade = stage(frame, 5, 3); ropes, scraps = ring_parts(); im, p = blank(w, h); reach = grown * 1.04 * (1 - fade * .16)
    for y in range(h):
        for x in range(w):
            dx, dy = x + .5 - mx, y + .5 - my; e = math.hypot(dx / 101, dy / 72)
            if e > reach: continue
            best = 9; which = 0
            for sx, sy, rx, ry, n in scraps:
                d = max(abs(dx - sx + (dy - sy) * (n % 3 - 1) * .5) / rx, abs(dy - sy) / ry) * .95 + (soft(x / 14 + n * 7, y / 9, n) - .5) * .5 + (soft(x / 2.2, y / 1.8, n + 9) - .5) * .2 + fade * .16
                if d < best: best = d; which = n
            if best < 1:
                dent = soft(x / 13 + which * 3, y / 8, 21); crease = abs(soft(x / 15, y / 4, 22 + which) - .5) < .025
                hot = beat is not None and soft(x / 19 - beat * 1.1, y / 13 + beat * .5, 23) > .7
                if best > .9: c = CANVAS[0]
                elif best > .8 and dx + dy > 0: c = CANVAS[1]
                elif crease: c = CANVAS[1]
                elif hot: c = CANVAS[5]
                elif which % 2 and abs(dy - sy + (dx - sx) * .22 - 3) < 2.2: c = SKY[0] if dent < .4 else SKY[1]          # a painted stripe
                else: c = CANVAS[2] if dent < .3 else CANVAS[3] if dent < .52 else CANVAS[4]
                p[x, y] = c
            else:                      # chalk dust between them
                v = soft(x / 13, y / 8, 31) * .6 + soft(x / 4, y / 3, 32) * .4 - e * e * .2 - fade * .1
                if v > .56 and (x + y) % 2 == 0: p[x, y] = WRAP[4] if v > .6 else CANVAS[1]
    for j, line in enumerate(ropes):   # the ropes, twisted of strands
        tones = (ROPE, HEMP, ROPE)[j]; cut = len(line) * fade * .1
        for i, (x, y) in enumerate(line):
            if math.hypot(x / 101, y / 72) > reach or i < cut or i > len(line) - cut: continue
            for q in range(-2, 3):
                for r in range(-2, 3):
                    d = math.hypot(q, r * 1.25)
                    if d <= 1.7: put(p, size, int(mx + x) + q, int(my + y) + r, tones[1] if (i // 4) % 4 == 0 else tones[3] if r < 0 else tones[2], True)
                    elif d <= 2.6 and edge(int(mx + x) + q, int(my + y) + r, tones): p[int(mx + x) + q, int(my + y) + r] = tones[0]
    if beat is not None:
        for j in range(12):
            a = noise(j, 3) * TAU; far = .2 + .7 * noise(j, 4)
            if (j + beat) % 3 == 0: spark(p, size, int(mx + math.cos(a) * far * 96), int(my + math.sin(a) * far * 66), j % 2 == 0, CANVAS[4])
    return tidy(im)


# DARK + NORMAL: the ambush ---------------------------------------------------------------------------------------------------------
DARK = ((0, 0, 0, 255), (44, 30, 84, 255), (10, 8, 22, 255), (24, 18, 50, 255))
# Chest, hip, head, front paws (near, far), hind paws (near, far), the tail.
LEAP = (((38, 52), (20, 58), (48, 46), ((55, 61), (49, 66)), ((24, 73), (15, 73)), ((-7, -1), (-13, 4), (-17, 10), (-14, 15))),
        ((52, 38), (31, 48), (63, 32), ((77, 41), (72, 48)), ((21, 67), (13, 61)), ((-7, -3), (-15, -7), (-23, -7), (-30, -11))),
        ((64, 34), (40, 37), (76, 31), ((97, 40), (92, 48)), ((18, 47), (14, 40)), ((-7, -3), (-16, -8), (-26, -9), (-34, -14))),
        ((70, 49), (49, 39), (82, 51), ((93, 71), (86, 72)), ((34, 54), (27, 45)), ((-7, -3), (-15, -9), (-24, -9), (-31, -15))),
        ((72, 57), (52, 58), (84, 53), ((90, 72), (80, 72)), ((57, 72), (47, 72)), ((-7, -2), (-15, -8), (-20, -18), (-14, -26))))


def panther(pose, k=1.0):
    chest, hip, head, fore, hind, tail = LEAP[pose]; sh = Body(108, 76, k); air = pose in (1, 2, 3)
    sh.curve([(hip[0] + x, hip[1] + y) for x, y in tail], [3.2, 2.7, 2.2, 1.7], 0, 10)
    def leg(top, paw, a, b, radii, bend, group):
        joint, end = ik(top, paw, a, b, bend); sh.bone(top, joint, radii[0], radii[1], group); sh.bone(joint, end, radii[1], radii[2], group)
        sh.bone(end, (end[0] + 2.8, end[1] + (.6 if air else 0)), 3.7, 3.4, group); return end
    back = (hip[0] - 1, hip[1] + 2); front = (chest[0] + 3, chest[1] + 3)
    leg(back, hind[1], 13, 15, (6.2, 4.2, 2.8), 1, 1); leg(front, fore[1], 13, 14, (5.0, 3.6, 2.7), -1, 2)
    mid = ((chest[0] + hip[0]) / 2, (chest[1] + hip[1]) / 2 - 1.5)
    sh.curve([hip, mid, chest], [8.8, 8.2, 10.2], 3); sh.curve([chest, ((chest[0] + head[0]) / 2, (chest[1] + head[1]) / 2 - 1), head], [9.0, 7.6, 6.8], 3)
    leg(back, hind[0], 13, 15, (7.4, 4.6, 3.0), 1, 4); paw = leg(front, fore[0], 13, 14, (5.6, 3.9, 2.9), -1, 5)
    bite = pose in (2, 3); nose = (head[0] + 3.6, head[1] + (1.6 if bite else 2.6))
    if bite: sh.bone((head[0] + 1, head[1] + 4.5), (head[0] + 5.5, head[1] + 8), 2.8, 2.0, 6)
    sh.bone(head, head, 7.4, 7.4, 7); sh.bone(head, nose, 6.0, 5.0, 7)
    for x, y, tx, ty in ((-4.8, -5.2, -6.2, -7.8), (.6, -6.6, .8, -8.8)): sh.bone((head[0] + x, head[1] + y), (head[0] + tx, head[1] + ty), 2.9, 2.2, 8)
    def tone(s, i):
        e = s.edge(i); lit = s.light(i); g = s.g[i]
        if e == 2: return PANTHER[4] if lit > .35 else PANTHER[0]
        if e: return PANTHER[3] if lit > 0 else PANTHER[2]
        if g in (1, 2): return PANTHER[1]
        deep = -s.d[i]
        return PANTHER[4] if lit > .45 and deep < 2.2 else PANTHER[3] if lit > .2 and deep < 4.5 else PANTHER[2] if lit > -.3 else PANTHER[1]
    im, p = sh.paint(tone); size = im.size
    ex, ey = sh.at((head[0] + 2.6, head[1] - 1.8)); ex, ey = int(ex), int(ey)
    for i, j, c in ((0, 0, EYE[2]), (1, 0, EYE[3]), (-1, 0, EYE[1]), (0, 1, EYE[1]), (1, -1, EYE[2])) if k > .7 else ((0, 0, EYE[2]), (1, 0, EYE[3])): put(p, size, ex + i, ey + j, c, True)
    nx, ny = sh.at(nose)
    if bite:                           # the open jaws
        for q in range(3): put(p, size, int(nx - 1 - q * 1.6 * k), int(ny + 3 * k), WHITE if q != 1 else (200, 40, 60, 255), True); put(p, size, int(nx - 1 - q * 1.6 * k), int(ny + 4 * k), (200, 40, 60, 255) if q else WHITE, True)
    if pose in (1, 2, 3):              # claws
        for at in fore:
            _, end = ik(front, at, 13, 14, -1); x, y = sh.at((end[0] + 4.5, end[1]))
            for q in range(3):
                for r in range(round(3.4 * k)): put(p, size, int(x + r), int(y - 2 * k + q * 2 * k + r * .5), WHITE if r else EYE[3], True)
    return im, p, sh


def pounce(frame, k=1.0):
    """A black panther leaps out of the dark, claws ahead, lands and melts into its own shadow."""
    w, h = round(108 * k), round(76 * k); size = (w, h); ground = h - 1; im, p = blank(w, h)
    for j in range((7, 6, 3, 2, 0, 0, 0, 0, 0, 0)[frame] if k == 1 else 0):          # the dark it comes from
        puff(p, size, 13 + 6 * math.cos(j * 2.3) + j - frame * 2, 58 + 10 * math.sin(j * 1.9 + frame), 15 - frame * 3 + 3 * noise(j, 3), 12 - frame * 2 + 3 * noise(j, 4), j + frame, DARK)
    if frame == 0:
        for x in (20, 27):             # the eyes come first
            for i, j, c in ((0, 0, EYE[2]), (1, 0, EYE[3]), (-1, 0, EYE[1]), (0, 1, EYE[1]), (1, -1, EYE[2])): put(p, size, x + i, 52 + j, c, True)
        return tidy(im)
    cat, cp, sh = panther(min(frame, 5) - 1, k)
    if frame >= 6: cat = melted(cat, frame - 5, ground, 5, (PANTHER[0], DARK[2], DARK[1]))
    im.alpha_composite(cat); p = im.load()
    if frame == 1:
        for j in range(4): puff(p, size, 12 + j * 5, 60 + 6 * math.sin(j * 2.2), 11, 9, j + 9, DARK)
    if frame in (2, 3) and k == 1:     # the air it tears along
        for j in range(6):
            y = (30, 28)[frame - 2] + j * 5 + 3 * noise(j, 5); x0 = (8, 4)[frame - 2] + 12 * noise(j, frame, 6); long = 10 + 14 * noise(j, 7)
            for q in range(int(long)): put(p, size, int(x0 + q), int(y + q * .12), DARK[1][:3] + (170 if q > long * .5 else 110,))
    if frame >= 4 and k == 1:          # the shadow it lands in and becomes
        wide = (20, 30, 36, 40, 34, 24)[frame - 4]
        for x in range(int(74 - wide), int(74 + wide)):
            v = soft(x / 6, frame * .7, 8) - abs(x - 74) / wide * .4
            if v > .2: put(p, size, x, ground, DARK[2]); put(p, size, x, ground - 1, DARK[3] if v > .34 else DARK[2])
            if v > .46 and frame > 5: put(p, size, x, ground - 2, DARK[1]); put(p, size, x, ground - 3, DARK[1][:3] + (170,))
    if frame in (6, 7, 8) and k == 1:
        for x in (88, 94)[:2 if frame < 8 else 1]: put(p, size, x, 60 + (frame - 5) * 3, EYE[2], True); put(p, size, x + 1, 60 + (frame - 5) * 3, EYE[3], True)
    return tidy(im)


def claw_hit(frame, size=(48, 48)):
    """Three slim cuts from the upper right to the lower left, white and yellow with a black edge."""
    w, h = size; im, p = blank(w, h); a, b = ((0, .5), (0, .82), (0, 1), (.18, 1), (.46, 1), (.74, 1))[frame]; thin = (1, 1, 1, .85, .65, .45)[frame]
    for j in range(3):
        ox, oy = (j - 1) * 7.5, (j - 1) * 5.5; long = (.82, 1, .9)[j]
        for q in range(140):
            u = q / 139
            if not a <= u <= b: continue
            t = .5 + (u - .5) * long; x = 42 - 36 * t + ox + 6 * math.sin(t * math.pi); y = 3 + 42 * t + oy - 2 * math.sin(t * math.pi); half = 2.0 * thin * math.sin(math.pi * clamp((u - a) / max(b - a, .01))) ** .8 * (.5 + .5 * math.sin(math.pi * u))
            for i in range(-3, 4):
                for k in range(-3, 4):
                    d = math.hypot(i, k)
                    if d <= half: put(p, size, int(x) + i, int(y) + k, WHITE if d < half - .7 or frame < 1 else EYE[2] if frame < 4 else EYE[1], True)
                    elif d <= half + 1.2 and half > .5 and 0 <= int(x) + i < w and 0 <= int(y) + k < h and not p[int(x) + i, int(y) + k][3]: p[int(x) + i, int(y) + k] = PANTHER[0]
    return tidy(im, 3)


@functools.lru_cache(None)
def ambush_parts(seed=3):
    """Where the tufts stand, and where eyes look out between them."""
    rng = random.Random(seed); eyes = ((-52, -14), (38, -30), (4, 6), (58, 18), (-30, 32)); tufts = []
    for _ in range(4000):
        a = rng.uniform(0, TAU); far = math.sqrt(rng.random()); x, y = math.cos(a) * far * 96, math.sin(a) * far * 66
        if any(abs(x - ex) < 11 and -4 < y - ey < 16 for ex, ey in eyes): continue
        if soft(x / 26 + 5, y / 17, seed) < .3: continue          # clearings
        if all(math.hypot(x - u, (y - v) * 1.6) > 14 for u, v, *_ in tufts): tufts.append((x, y, rng.random(), rng.randrange(1000)))
    return sorted(tufts, key=lambda t: t[1]), eyes


def ambush_web(frame, size=(208, 150)):
    """Tall dark grass in the moonlight, its tufts lean this way and that, and pairs of yellow eyes open and close in it."""
    w, h = size; mx, my = w / 2, h / 2; grown, beat, fade = stage(frame, 4, 4); tufts, eyes = ambush_parts(); im, p = blank(w, h); step = beat if beat is not None else 0
    reach = grown * 1.05 * (1 - fade * .2)
    for y in range(h):                 # the dark under it
        for x in range(w):
            e = math.hypot((x + .5 - mx) / 100, (y + .5 - my) / 70)
            if e > reach: continue
            v = soft(x / 19, y / 12, 3) * .65 + soft(x / 6, y / 4, 4) * .35 - e * e * .32 - fade * .06
            if v > .36: p[x, y] = NIGHT[0][:3] + (170,) if v > .44 else NIGHT[1][:3] + (110,)
    def pair(ex, ey, wide):
        x, y = int(mx + ex), int(my + ey)
        for i in range(-9, 10):
            for j in range(-4, 5):
                if math.hypot(i / 9.5, j / 4.5) + .3 * noise(x + i, y + j, 2) < 1: put(p, size, x + i, y + j, PANTHER[0] if abs(j) < 3 else NIGHT[0], True)
        if not wide: return
        for side in (-6, 2):
            for i in range(5):
                if wide == 2:
                    for j in (-1, 0, 1): put(p, size, x + side + i, y + j, PANTHER[0] if i == 2 and j < 1 else EYE[3] if j == -1 and i in (1, 3) else EYE[1] if j == 1 or i in (0, 4) else EYE[2], True)
                    if i in (0, 4): put(p, size, x + side + i, y - 1 if (i == 0) == (side < 0) else y + 1, PANTHER[0], True)
                else: put(p, size, x + side + i, y, EYE[1] if i in (0, 4) else EYE[2], True)
    for n, (ex, ey) in enumerate(eyes):
        if math.hypot(ex / 100, ey / 70) < reach - .1 and not fade: pair(ex, ey, (0, 1, 2, 1)[(step + n) % 4] if beat is not None else 1 if frame == 3 and n % 2 else 0)
    for x, y, v, seed in tufts:
        e = math.hypot(x / 100, y / 70); tall = clamp((reach - e) * 3.2) * (1 - fade * .22)
        if tall < .2: continue
        lean = (soft(x / 44 + 3, y / 30, 11) - .5) * 2.3 + .22 * math.sin(step * TAU / 4 + x / 30 + y / 17)
        for b in range(7):
            a = -TAU / 4 + lean * .5 + (b - 3) * .24 + (noise(seed, b) - .5) * .2; long = (13 + 12 * noise(seed, b, 2)) * tall * (1 - abs(b - 3) * .09); bx = mx + x + (b - 3) * 2.2; by = my + y; bow = lean * .05 + (b - 3) * .012
            moon = noise(seed, b, 3) < .45
            for q in range(int(long)):
                t = q / max(long, 1); px = bx + math.cos(a) * q + bow * q * q * .5; py = by + math.sin(a) * q * FLAT * 1.25; c = NIGHT[1] if t < .3 else NIGHT[2] if t < .62 else NIGHT[3] if t < .86 or not moon else NIGHT[5 if t > .93 else 4]
                put(p, size, int(px), int(py), c, True)
                if t < .6: put(p, size, int(px) + 1, int(py), NIGHT[1] if t < .3 else NIGHT[2], True); put(p, size, int(px) - 1, int(py), NIGHT[0], True)
                elif not p[min(w - 1, max(0, int(px) - 1)), min(h - 1, max(0, int(py)))][3]: put(p, size, int(px) - 1, int(py), NIGHT[0])
    if beat is not None:
        for j in range(10):
            a = noise(j, 3) * TAU; far = .2 + .7 * noise(j, 4)
            if (j + beat) % 4 == 0: spark(p, size, int(mx + math.cos(a) * far * 94), int(my + math.sin(a) * far * 62) - 9, False, NIGHT[4])
    return tidy(im)


def pictures():
    """name: (cells, directions, pictures per second, loops, varied)"""
    return {
        "shadow_boxer": ([shadow_boxer(i) for i in range(6)], 1, 13, True), "shadow_punch_hit": ([shadow_punch_hit(i) for i in range(6)], 1, 16),
        "shadow_step": ([shadow_step(i) for i in range(8)], 1, 8), "shadow_ring_web": ([shadow_ring_web(i) for i in range(10)], 1, 9),
        "glitter_glove": ([glitter_glove(i) for i in range(4)], 1, 12, True), "glitter_pow": ([glitter_pow(i) for i in range(7)], 1, 16),
        "glitter_web": ([glitter_web(i) for i in range(10)], 1, 10),
        "uppercut": ([uppercut(i) for i in range(12)], 1, 13), "ring_bell": ([ring_bell(i) for i in range(12)], 1, 12),
        "ring_web": ([ring_web(i) for i in range(10)], 1, 9),
        "pounce": ([pounce(i) for i in range(10)], 1, 15), "claw_hit": ([claw_hit(i) for i in range(6)], 1, 16),
        "ambush_web": ([ambush_web(i) for i in range(10)], 1, 8),
    }


def icons():
    """For cards and lists, at most 48 pixels wide and high."""
    return {"DARK+FIGHTING": shadow_fist_icon(), "FAIRY+FIGHTING": cropped(glitter_glove(1, .8)),
            "FIGHTING+NORMAL": cropped(ring_bell(4, .5)), "DARK+NORMAL": cropped(pounce(5, .62))}
