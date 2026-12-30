"""More pictures of fused attacks for fusion_art.py: the world tree, a tree of light that grows out of glowing roots.

All of them are drawn by this file, nothing comes from the games. Roots and branches grow towards points scattered in the room
they should fill (space colonisation) and get as thick as the number of tips they carry."""
import functools, math, random
from PIL import Image
from fusion_art import noise

TAU = math.tau
NONE = (0, 0, 0, 0)
WHITE = (255, 255, 240, 255)
# Roots: line, shade, body, light, core.
ROOT = ((50, 50, 30, 255), (96, 112, 36, 255), (150, 180, 48, 255), (212, 228, 96, 255), (248, 252, 190, 255))
# The tree from its foot to its crown: line, body, core. The line lets the ground through.
WOOD = (((50, 50, 30, 255), (150, 180, 48, 255), (236, 244, 140, 255)), ((30, 108, 62, 170), (136, 220, 112, 255), (240, 255, 188, 255)), ((26, 120, 84, 170), (164, 238, 160, 255), (252, 255, 226, 255)))
# Leaves: light, middle, dark. Veils let the ground through, the bright and the golden ones do not.
VEIL = ((226, 255, 216, 170), (140, 238, 168, 170), (40, 164, 112, 110))
BRIGHT = ((255, 255, 232, 255), (184, 250, 164, 255), (56, 180, 116, 170))
GOLD = ((255, 252, 204, 255), (255, 226, 116, 255), (208, 156, 56, 170))
SHAPES = tuple(tuple((x - 1, y - 1, "hmd".index(c)) for y, row in enumerate(text.split("/")) for x, c in enumerate(row) if c != ".") for text in (".h./mhm/.d.", "hm./mmd/.d.", ".mh/dmm/.d.", "mh./dm.", ".h./.m./.d.", "mhm/.d.", ".m./mhd", "h../.m./..d", "..h/.m./d.."))


class Wood:
    """Knots that each know the one they grew out of."""
    def __init__(self): self.x, self.y, self.up, self.t, self.kids, self.group = [], [], [], [], [], []
    def add(self, x, y, up, t=None, group=0):
        self.x.append(x); self.y.append(y); self.up.append(up); self.kids.append([]); self.group.append(group if up < 0 else self.group[up])
        self.t.append(t if t is not None else self.t[up] + math.hypot(x - self.x[up], y - self.y[up]))
        if up >= 0: self.kids[up].append(len(self.x) - 1)
        return len(self.x) - 1
    def tips(self):
        """How many ends each knot carries."""
        n = [0] * len(self.x)
        for i in range(len(n) - 1, -1, -1):
            if not self.kids[i]: n[i] = 1
            if self.up[i] >= 0: n[self.up[i]] += n[i]
        return n


def colonise(wood, goals, step, reach, kill, wind=0.0, wave=8.0, rounds=200):
    """Grows the wood towards the goals. Each goal pulls at the knot nearest to it and is used up when a knot comes close."""
    near = [(1e9, -1)] * len(goals); fresh = list(range(len(wood.x))); alive = set(range(len(goals)))
    for _ in range(rounds):
        for a in list(alive):
            gx, gy = goals[a]; best = near[a]
            for i in fresh:
                d = math.hypot(gx - wood.x[i], gy - wood.y[i])
                if d < best[0]: best = (d, i)
            near[a] = best
            if best[0] < kill: alive.discard(a)
        pulls = {}
        for a in sorted(alive):
            d, i = near[a]
            if d < reach: p = pulls.setdefault(i, [0, 0]); p[0] += (goals[a][0] - wood.x[i]) / d; p[1] += (goals[a][1] - wood.y[i]) / d
        fresh = []
        for i, (px, py) in pulls.items():
            if math.hypot(px, py) < 1e-6: continue
            a = math.atan2(py, px) + wind * math.sin(wood.t[i] / wave + wood.group[i] * 2.4); x, y = wood.x[i] + math.cos(a) * step, wood.y[i] + math.sin(a) * step
            if any(math.hypot(x - wood.x[k], y - wood.y[k]) < step * .7 for k in wood.kids[i]) or len(wood.kids[i]) > 2: continue
            fresh.append(wood.add(x, y, i))
        if not fresh: break


class Field:
    """For every pixel the nearest piece of wood: how far outside it lies, how thick the wood is there, how far from the foot."""
    def __init__(self, w, h): self.w, self.h = w, h; n = w * h; self.d = [9.0] * n; self.r = [0.0] * n; self.t = [0.0] * n; self.z = [0.0] * n; self.id = [-1] * n
    def stamp(self, x, y, r, t, z=0.0, strand=0):
        far = r + 1.05; d, w = self.d, self.w
        for py in range(max(0, int(y - far)), min(self.h, int(y + far) + 1)):
            dy = py + .5 - y
            for px in range(max(0, int(x - far)), min(w, int(x + far) + 1)):
                dx = px + .5 - x; v = math.sqrt(dx * dx + dy * dy) - r; i = py * w + px
                if v > 1: continue
                if d[i] > 1 or (v < d[i] if strand == self.id[i] else z > self.z[i]): d[i] = v; self.r[i] = r; self.t[i] = t; self.z[i] = z; self.id[i] = strand
    def line(self, a, b, ra, rb, ta, tb, z=0.0, strand=0, grown=1e9, fine=.5):
        """`grown`: how far from the foot the wood has come, young wood is thin."""
        n = max(1, math.ceil(math.hypot(b[0] - a[0], b[1] - a[1]) / fine))
        for k in range(n + 1):
            u = k / n; t = ta + (tb - ta) * u
            if t <= grown: self.stamp(a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u, min(ra + (rb - ra) * u, .45 + (grown - t) * .13), t, z, strand)


def relaxed(wood, times=2):
    """Takes the corners out of limbs that do not fork."""
    for _ in range(times):
        x, y = wood.x[:], wood.y[:]
        for i in range(len(x)):
            if wood.up[i] >= 0 and len(wood.kids[i]) == 1: k = wood.kids[i][0]; u = wood.up[i]; wood.x[i] = x[i] * .5 + (x[k] + x[u]) * .25; wood.y[i] = y[i] * .5 + (y[k] + y[u]) * .25


def tidy(im, least=2):
    """Takes away pixels that stand alone."""
    p = im.load(); w, h = im.size; lone = []
    for y in range(h):
        for x in range(w):
            if p[x, y][3] and sum(1 for i in (-1, 0, 1) for j in (-1, 0, 1) if 0 <= x + i < w and 0 <= y + j < h and p[x + i, y + j][3]) < least: lone.append((x, y))
    for at in lone: p[at] = NONE
    return im


def put(p, size, x, y, colour, force=False):
    if 0 <= x < size[0] and 0 <= y < size[1] and (force or colour[3] >= p[x, y][3]): p[x, y] = colour


def spark(p, size, x, y, big, soft=VEIL[1]):
    """A point of light, the larger ones with four rays."""
    for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1)) if big else (): put(p, size, x + i, y + j, soft)
    put(p, size, x, y, WHITE, True)


# Roots on the ground --------------------------------------------------------------------------------------------------------------
@functools.lru_cache(None)
def web_wood(radius, flat, count, goals, seed):
    """Main roots that run out from the middle and branch like a river delta, seen from above at an angle."""
    rng = random.Random(seed); wood = Wood(); wood.add(0, 0, -1, 0)
    for i in range(count): a = TAU * (i + .25 + .5 * rng.random()) / count; wood.add(math.cos(a) * radius * .07, math.sin(a) * radius * .07, 0, group=i)
    points = []
    while len(points) < goals:
        a = TAU * rng.random(); far = radius * math.sqrt(rng.uniform(.03, 1)) * (.86 + .14 * math.sin(a * 5 + seed)); x, y = math.cos(a) * far, math.sin(a) * far
        if all(math.hypot(x - u, y - v) > radius * .072 for u, v in points): points.append((x, y))
    colonise(wood, points, max(2.0, radius * .034), radius * .4, max(2.4, radius * .05), .5, radius * .1)
    relaxed(wood, 1); n = wood.tips(); most = max(n[1:]); r = [.42 + 2.9 * ((v - 1) / max(1, most - 1)) ** .6 * min(1, radius / 60) for v in n]
    wood.y = [y * flat for y in wood.y]
    return wood, r


def root_web(frame, size=(172, 124), radius=83, count=10, goals=300, seed=11):
    wood, r = web_wood(radius, .72, count, goals, seed); w, h = size; mx, my = w / 2, h / 2; far = max(wood.t)
    grown = far * (.17, .36, .57, .79, 1)[frame] if frame < 5 else 1e9; pulse = far * (.2, .56, .93)[frame - 5] if 5 <= frame < 8 else None; band = far * .17
    f = Field(w, h)
    for i in range(1, len(wood.x)):
        u = wood.up[i]; f.line((mx + wood.x[u], my + wood.y[u]), (mx + wood.x[i], my + wood.y[i]), r[u], r[i], wood.t[u], wood.t[i], grown=grown)
    knot = min(1, .4 + frame * .3) * radius * .055
    for k in range(9): f.stamp(mx + math.cos(k * .7) * knot * .5, my + math.sin(k * .7) * knot * .36, knot, 0)
    im = Image.new("RGBA", size); p = im.load()
    for y in range(h):
        for x in range(w):
            i = y * w + x; d = f.d[i]
            if d > 1: continue
            rr = f.r[i]; t = f.t[i]; inside = d + rr
            tone = 4 if inside <= rr - 2.2 else 3 if inside <= rr - 1.05 or (rr >= .95 and inside <= .5) else 2 if d <= 0 else 0 if rr >= .8 or f.d[i - w if y else i] <= 0 else -1
            if tone < 0: continue
            if tone == 2 and rr < .8: tone = 2 if noise(x // 2, y // 2, 4) < .6 else 3
            if frame < 5 and t > grown - 7 and tone: tone = 5
            elif frame < 5 and t > grown - 13 and tone: tone = min(4, tone + 1)
            if pulse is not None and pulse - band < t <= pulse and tone: tone = min(5, tone + (2 if t > pulse - band * .45 else 1))
            if frame >= 8:          # breaks up into points of light
                keep = noise(x, y, 31)
                if frame == 8: tone = -1 if not tone or keep > .5 else min(5, tone + 1)
                else: tone = -1 if not tone or keep > .13 or d > -.2 else 4 + (keep < .05)
                if tone < 0: continue
            p[x, y] = WHITE if tone == 5 else ROOT[tone]
    if 5 <= frame < 8:          # sparks where the light runs
        for i in range(1, len(wood.x)):
            if abs(wood.t[i] - pulse + band * .2) < 3 and noise(i, frame, 5) < .28: spark(p, size, int(mx + wood.x[i]), int(my + wood.y[i]) - 2 - int(3 * noise(i, 7)), noise(i, 9) < .5, ROOT[3])
    if frame >= 8:
        for i in range(1, len(wood.x)):
            if noise(i, frame, 12) < (.16, .1)[frame - 8]: spark(p, size, int(mx + wood.x[i]), int(my + wood.y[i]) - (3, 7)[frame - 8] - int(5 * noise(i, 3)), noise(i, 2) < .3, ROOT[3])
        return im
    return tidy(im)


def whip_spots(n=8):
    """Where roots may break out: on the main roots, well apart (offsets from the middle of root_web)."""
    wood, r = web_wood(83, .72, 10, 300, 11); far = max(wood.t); found = []
    for i in sorted(range(1, len(wood.x)), key=lambda i: -r[i]):
        if .45 * far < wood.t[i] < .8 * far and all(math.hypot(wood.x[i] - x, (wood.y[i] - y) * 1.4) > 27 for x, y in found): found.append((wood.x[i], wood.y[i]))
    return [(round(x), round(y)) for x, y in found[:n]]


# The tree of light ----------------------------------------------------------------------------------------------------------------
@functools.lru_cache(None)
def tree_wood(k, seed):
    """The crown: limbs that sweep outwards and droop, the leaves on them and the veils that hang from them."""
    rng = random.Random(seed); w, h = round(152 * k), round(144 * k); bx, by = w / 2, h - .9; long = 62 * k; wood = Wood(); top = by - long
    for j in range(3): x, _, _ = strand_at(k, bx, by, j, 1, 0); wood.add(x, top, -1, long, j)
    for s, side in ((.6, -1), (.72, 1), (.86, -1)): wood.add(strand_at(k, bx, by, 0, s, 0)[0] - (strand_at(k, bx, by, 0, s, 0)[0] - bx) * .5 + side * 1.5 * k, by - long * s, -1, long * s, 3)
    cx, cy = bx, top + 2 * k; points = []; tries = 0
    while len(points) < round(250 * min(1, k * 1.6)) and tries < 9000:
        tries += 1; a = math.radians(rng.uniform(-134, 134)); far = rng.uniform(.14, 1) ** .7
        if abs(a) > 1.25 and far < .7 + .1 * (abs(a) - 1.25): continue          # only the outer limbs droop
        if far < .86 and math.sin(a * 6.3 + 1.2) > .78: continue                 # gaps between the fans
        x, y = cx + math.sin(a) * 58 * k * far, cy - math.cos(a) * (60 if abs(a) < 1.57 else 46) * k * far
        if all(math.hypot(x - u, y - v) > 5 * max(k, .5) for u, v in points): points.append((x, y))
    colonise(wood, points, max(1.8, 2.6 * k), max(10, 30 * k), max(2.4, 4.2 * k), .3, 9 * max(k, .5)); relaxed(wood)
    n = wood.tips(); most = max(n); r = [.42 + 1.15 * ((v - 1) / max(1, most - 1)) ** .7 * max(k, .55) for v in n]
    leaves, threads, motes = [], [], []          # leaf: x, y, shape, kind, t, how far it hangs, number
    for i in range(6, len(wood.x)):
        for c in range(2):
            if n[i] <= 3 and rng.random() < (.7 if not wood.kids[i] else .3) * min(1, k * 1.5): leaves.append((wood.x[i] + rng.uniform(-4, 4) * max(k, .5), wood.y[i] + rng.uniform(-4, 3) * max(k, .5), rng.randrange(9), rng.uniform(.13, 1), wood.t[i], 0, len(leaves)))
        if n[i] <= 2 and rng.random() < (.3 + .25 * (abs(wood.x[i] - bx) > 28 * k) + .3 * (not wood.kids[i])) * min(1, k * 1.4):          # a veil
            drop = rng.uniform(8, 17 + 14 * min(1, abs(wood.x[i] - bx) / (44 * k))) * k; turn = rng.uniform(0, TAU); q = 1.5; lit = rng.random() < .3
            while q < drop:
                x, y = wood.x[i] + 1.6 * math.sin(q / 6 + turn) * min(1, q / 8), wood.y[i] + q; threads.append((x, y, wood.t[i] + q, q)); last = q + 1 >= drop
                if int(q) % 2 == 0 or k < .5 or last: leaves.append((x + (0 if last else 1.7 if int(q) % 4 else -1.7), y, 0 if last else rng.randrange(9), .05 if last else rng.uniform(.13, .34) if lit != (rng.random() < .15) else rng.uniform(.34, 1), wood.t[i] + q, q, len(leaves)))
                q += 1
    for i in range(round(34 * k * k) + 4): a = rng.uniform(-2.2, 2.2); far = rng.uniform(.2, 1.08); motes.append((cx + math.sin(a) * 58 * k * far, cy - math.cos(a) * 56 * k * far, i))
    return wood, r, leaves, threads, motes


def strand_at(k, bx, by, j, s, sway):
    """One of the three strands the trunk is twisted of at the height s (0 foot, 1 where the crown begins): x, how near it is, how thick."""
    wide = max(.9, 2.5 * k) + 6.5 * k * (1 - s) ** 9 - .5 * k * s; turn = TAU * 1.32 * s + j * TAU / 3 + .5
    return bx + 3.2 * k * math.sin(3.1 * s + .2) + wide * math.sin(turn) + sway * s * s * 1.1, math.cos(turn), max(.85, (1.95 - .65 * s) * max(k, .5))


def light_tree(frame, k=1.0, seed=5):
    wood, r, leaves, threads, motes = tree_wood(k, seed); w, h = round(152 * k), round(144 * k); size = (w, h); bx, by = w / 2, h - .9; long = 62 * k; far = max(wood.t)
    grown = (13 * k, 36 * k, long + 2, long + (far - long) * .36, long + (far - long) * .72)[frame] if frame < 5 else 1e9; sway = 1 if frame == 7 else 0
    def bent(x, y, hang=0): u = max(0, (by - y) / h); return x + sway * (1.5 * u * u + .7 * math.sin(y / 11) * u + hang * .09)
    f = Field(w, h); fine = .5 / long
    for j in range(3):          # the trunk
        s = 0
        while s <= 1 and s * long <= grown:
            x, z, thick = strand_at(k, bx, by, j, s, sway); f.stamp(x, by - s * long, min(thick, .5 + (grown - s * long) * .13), s * long, z, j + 1 if k > .6 else 9); s += fine
    for side, out, z in ((-1, 15, -2), (1, 16, -2), (-1, 8, 2), (1, 9, 2)):          # where it flows out into the roots
        for q in range(int(out * k * 2) + 1):
            u = q / (out * k * 2); x = bx + side * (2.5 * k + out * k * u); f.stamp(x, by - 5 * k * (1 - u) ** 2.2 - (.6 if z < 0 else 0), (1.7 - 1.25 * u) * max(k, .5) if grown > 8 * k else .6, 0, z, 5 + side + z if k > .6 else 9)
    for i in range(6, len(wood.x)):
        u = wood.up[i]; f.line((bent(wood.x[u], wood.y[u]), wood.y[u]), (bent(wood.x[i], wood.y[i]), wood.y[i]), r[u], r[i], wood.t[u], wood.t[i], strand=9, grown=grown)
    im = Image.new("RGBA", size); p = im.load(); burst = frame - 7 if frame > 7 else 0
    for y in range(h):
        for x in range(w):
            i = y * w + x; d = f.d[i]
            if d > 1 or burst == 3: continue
            rr = f.r[i]; inside = d + rr; zone = WOOD[0 if y > by - 8 * k + 3 * noise(x, y, 2) and f.id[i] != 9 else 1 if y > by - long * .8 + 4 * noise(x, y, 6) else 2]
            if burst == 1: tone = WHITE if d <= -.5 else zone[2] if d <= 0 and rr >= .7 else None
            elif burst == 2: tone = (214, 255, 214, 150) if d <= -.4 and rr >= 1 and noise(x, y // 2, 9) < .55 else None
            elif d > 0: tone = zone[0] if rr >= .78 else None
            elif frame < 5 and f.t[i] > grown - 6 * max(k, .6): tone = WHITE
            else: tone = zone[2] if inside <= max(.55, rr - .95) and rr >= 1.05 else zone[1] if rr >= .78 or noise(x, y, 8) < .7 else zone[2]
            if tone: p[x, y] = tone
    if burst == 0 and frame >= 5: tidy(im)
    cx, cy = bx, by - long - 14 * k
    for x, y, t, q in threads:
        if burst or t > grown - 4 or (frame == 5 and q > 9): continue
        if int(q) % 2: put(p, size, int(bent(x, y, q)), int(y), VEIL[2])
    for x, y, shape, kind, t, q, number in leaves:
        if t > grown - 9 * k or (frame == 5 and (q > 9 or noise(number, 3) < .3)): continue
        twinkle = noise(number, 6 + (frame == 7))          # other leaves light up in each of the two full pictures
        tones = GOLD if kind < .12 else BRIGHT if kind < .34 or (frame in (6, 7) and twinkle < .1) else VEIL
        x = bent(x, y, q)
        if burst:          # the leaves whirl away
            if noise(number, 40) > (.95, .62, .36)[burst - 1]: continue
            a = math.atan2(y - cy, x - cx) + .42 * burst * (1.2 - .5 * noise(number, 41)); far_ = math.hypot(x - cx, y - cy) * (1 + .1 * burst) + 3 * burst * noise(number, 42)
            x, y = cx + math.cos(a) * far_, cy + math.sin(a) * far_ * .92 - 2 * burst
            if math.hypot((x - bx) / (w / 2 - 3), (y - h / 2) / (h / 2 - 3)) > 1: continue
            shape = (shape + burst) % 9; tones = (GOLD if kind < .2 else BRIGHT) if burst == 1 or noise(number, 43) < .5 else VEIL
        for i, j, tone in SHAPES[shape]: put(p, size, int(x) + i, int(y) + j, tones[tone], tone == 0 and tones is not VEIL)
    for x, y, number in motes:
        if frame < 4: continue
        if burst: a = math.atan2(y - cy, x - cx) - .3 * burst; far_ = math.hypot(x - cx, y - cy) * (1 + .16 * burst); x, y = cx + math.cos(a) * far_, cy + math.sin(a) * far_ - 3 * burst
        if (number + frame) % 2 == 0 or burst: spark(p, size, int(bent(x, y)), int(y), (number + frame) % 4 == 0)
    if frame < 5:          # the light that climbs
        s = min(1, grown / long); x = strand_at(k, bx, by, 0, s, 0)[0] if grown <= long + 2 else None
        if x is not None:
            y = int(by - s * long) - 1; spark(p, size, int(x), y, True, BRIGHT[1])
            for i in range(4): spark(p, size, int(x + (noise(i, frame, 1) - .5) * 14), y - 2 - int(noise(i, frame, 2) * 9), i == 0)
    for i in range(round(26 * k) if burst else 0):          # light rises out of the trunk
        s = noise(i, 50); x = strand_at(k, bx, by, i % 3, s, 0)[0] + (noise(i, burst, 51) - .5) * (6 + 8 * burst); y = by - s * long - burst * (4 + 9 * noise(i, 52))
        if noise(i, 53) < (1, .8, .5)[burst - 1]: spark(p, size, int(x), int(y), noise(i, burst, 54) < .35)
    return im


# A root that lashes ---------------------------------------------------------------------------------------------------------------
WHIP = (
    ([(17, 43.5), (17, 40), (16, 37.5)], 4.4),
    ([(17, 43.5), (17.5, 36), (15, 29), (11, 23), (10, 18)], 5.1),
    ([(17, 43.5), (18, 33), (13, 24), (8, 15), (11, 7), (17, 5), (20, 9)], 5.4),
    ([(17, 43.5), (16, 33), (15, 22), (19, 12), (26, 8), (31, 11), (31, 16)], 5.4),
    ([(17, 43.5), (17, 35), (20, 27), (26, 23), (31, 25), (31, 30), (27, 31)], 5.3),
    ([(17, 43.5), (17, 36), (19, 30), (24, 28), (27, 31), (25, 34)], 4.8),
    ([(17, 43.5), (17, 39), (19, 36), (22, 36.5)], 4.0),
    ([(17, 43.5), (17, 42)], 2.7),
)


def root_whip(frame):
    from fusion_art import smooth
    w, h = 34, 44; points, thick = WHIP[frame]; line = smooth(points, 10) if len(points) > 2 else points + [points[-1]]; n = len(line) - 1; f = Field(w, h); t = 0
    for i, (x, y) in enumerate(line):
        u = i / n; r = thick * .42 * (1 - u) ** .7 + .5; f.stamp(x, y, r, u * 40)
        if 0 < i < n and i % 9 == 4 and r > 1.1 and frame not in (0, 7):          # thorns, by turns on each side
            ax, ay = line[i + 1][0] - line[i - 1][0], line[i + 1][1] - line[i - 1][1]; l = math.hypot(ax, ay) or 1; side = 1 if i // 9 % 2 else -1; nx, ny = -ay / l * side, ax / l * side
            for q in range(8): g = q / 7; f.stamp(x + nx * (r + g * 3.4) + ax / l * g * 1.6, y + ny * (r + g * 3.4) + ay / l * g * 1.6, .85 * (1 - g) + .25, 99, strand=0)
    im = Image.new("RGBA", (w, h)); p = im.load()
    for i in range(-5, 6):          # the ground it breaks
        if frame not in (7,): put(p, (w, h), 17 + i, 43, ROOT[0] if abs(i) > 2 or i % 2 else ROOT[1]); abs(i) < 4 and i % 2 and put(p, (w, h), 17 + i, 42, ROOT[0])
    for y in range(h):
        for x in range(w):
            i = y * w + x; d = f.d[i]
            if d > 1: continue
            rr = f.r[i]; inside = d + rr; lit = f.d[max(0, i - w - 1)] > 0 or f.d[max(0, i - w)] > .4          # its edge glows where the light falls
            tone = 0 if d > 0 else 5 if f.t[i] == 99 and d < -.1 else 4 if lit and rr > 1 else 3 if inside <= rr - 1.3 or lit else 1 if f.d[min(w * h - 1, i + w + 1)] > 0 and rr > 1.6 else 2
            if f.t[i] != 99 and tone == 2 and int(f.t[i] / 2.6) % 3 == 0 and rr > 1.5 and inside > rr - 2.2: tone = 1          # rings of bark
            p[x, y] = WHITE if tone == 5 else ROOT[tone]
    if frame in (3, 4):          # the way its tip came
        before = smooth(WHIP[frame - 1][0], 10); now = line
        for g in range(1, 6):
            u = g / 6; a, b = before[int(len(before) * (.62 + .36 * u)) - 1], now[int(len(now) * (.62 + .36 * u)) - 1]
            for q in (.35, .55, .75): x, y = a[0] + (b[0] - a[0]) * q, a[1] + (b[1] - a[1]) * q; put(p, (w, h), int(x), int(y), ROOT[4] if q > .5 else ROOT[3])
    for i in range(5 if frame in (0, 1, 6, 7) else 0):          # earth and light fly up
        a = -math.pi / 2 + (i - 2) * .5; far = 4 + (frame % 6) * 3 + 4 * noise(i, 3); x, y = int(17 + math.cos(a) * far * 1.3), int(42 + math.sin(a) * far)
        if frame < 2: put(p, (w, h), x, y, ROOT[0]); put(p, (w, h), x, y - 1, ROOT[1 + i % 2])
        else: spark(p, (w, h), x, y + (3 if frame == 6 else -4), i % 2 == 0, ROOT[3])
    return im


# Leaves and lights ----------------------------------------------------------------------------------------------------------------
def leaf_tone(u, v, size=1.0):
    """A leaf whose tip points along u: 0 line, 1 dark, 2 middle, 3 light, None outside."""
    u /= size; v /= size; q = (5 - u) / 7.4
    if not 0 <= q <= 1: return None
    wide = 2.35 * math.sin(math.pi * (1 - q) ** .6) ** .9; off = abs(v)
    return None if off > wide + .85 / size else 0 if off > wide else 3 if off < .5 and -1.5 < u < 3.6 else 1 if v > 0 and off > wide - 1 else 2


LEAF = ((20, 108, 76, 255), (92, 208, 112, 255), (190, 248, 150, 255), (255, 255, 228, 255))


def light_leaf(direction):
    a = TAU * direction / 16; c, s = math.cos(a), math.sin(a); im = Image.new("RGBA", (11, 11)); p = im.load()
    for y in range(11):
        for x in range(11):
            dx, dy = x - 5, y - 5; u, v = dx * c + dy * s, -dx * s + dy * c; tone = leaf_tone(u, v, .92)
            if tone is not None: p[x, y] = LEAF[tone]
            elif -5.7 < u < -1.5 and abs(v) < .55: p[x, y] = WHITE if u > -3.3 else BRIGHT[1] if u > -4.5 else LEAF[1]          # its trail of light
    return im


def leaf_flash(frame):
    side = 26; im = Image.new("RGBA", (side, side)); p = im.load(); m = side / 2; out = (0, 5, 8, 10.5, 12)[frame]; scale = (0, .66, .8, .66, 0)[frame]; star = (5, 9.5, 6, 0, 0)[frame]; ring = 0
    for y in range(side):
        for x in range(side):
            dx, dy = x + .5 - m, y + .5 - m; far = math.hypot(dx, dy); colour = None
            if ring and abs(far - ring) < .6 and noise(int(math.atan2(dy, dx) * 5 + 20), frame) < (.75 if frame == 2 else .4): colour = BRIGHT[1] if frame == 2 else LEAF[1]
            for i in range(5 if scale else 0):
                a = TAU * i / 5 + .3 + frame * .22; c, s = math.cos(a), math.sin(a); u, v = dx * c + dy * s - out + 1, -dx * s + dy * c; tone = leaf_tone(u, v, scale)
                if tone is not None: colour = LEAF[tone]
            if star:          # four rays
                reach = star * (1 - min(abs(dx), abs(dy)) * (.62 if frame < 2 else .9)) - max(abs(dx), abs(dy))
                if reach > 2.2 or far < star * .3: colour = WHITE
                elif reach > .9 or far < star * .42: colour = GOLD[1] if frame < 2 else BRIGHT[1]
                elif reach > -.2 and frame < 2: colour = LEAF[1]
            if colour: p[x, y] = colour
    for i in range((0, 4, 8, 9, 7)[frame]):
        a = TAU * noise(i, 4) + i; far = out * (.55 + .5 * noise(i, 5)) + 1; spark(p, (side, side), int(m + math.cos(a) * far), int(m + math.sin(a) * far), frame < 4 and i % 3 == 0, BRIGHT[1])
    return im


def mote(frame):
    rows = ("..m.. ..l.. mlwlm ..l.. ..m..", "..... ..m.. .mwm. ..m.. .....", "..... .m.m. ..w.. .m.m. .....", "..... ..... ..l.. ..... .....")[frame].split(); tones = {"w": WHITE, "l": BRIGHT[1], "m": LEAF[1]}
    im = Image.new("RGBA", (5, 5)); p = im.load()
    for y, row in enumerate(rows):
        for x, c in enumerate(row):
            if c in tones: p[x, y] = tones[c]
    return im


def pictures():
    """name: (cells, directions, pictures per second, loops, varied)"""
    return {
        "root_web": ([root_web(i) for i in range(10)], 1, 12), "light_tree": ([light_tree(i) for i in range(11)], 1, 12), "root_whip": ([root_whip(i) for i in range(8)], 1, 15),
        "light_leaf": ([light_leaf(i) for i in range(16)], 16, 1), "leaf_flash": ([leaf_flash(i) for i in range(5)], 1, 15), "mote": ([mote(i) for i in range(4)], 1, 8, True),
    }


def icons():
    """For cards and lists, at most 50 pixels wide and high: the tree of light on its roots."""
    tree = light_tree(6, .34, 3); roots = root_web(6, (48, 22), 23, 7, 26, 4); im = Image.new("RGBA", (48, 50)); im.alpha_composite(roots, (0, 28)); im.alpha_composite(tree, ((48 - tree.width) // 2, 40 - tree.height))
    return {"GRASS+GROUND": im.point([*range(256)] * 3 + [255 if a else 0 for a in range(256)])}
