"""More pictures of fused attacks for fusion_art.py: the sledgehammer, the anvil, the drillhead and the ghost blade.

All of them are drawn by this file, nothing comes from the games. Hammer, anvil, drill and sword are shapes whose distance to their
edge is known for every pixel, so that edge, bevel and wear follow the form; what turns with its direction is drawn as a turned shape,
not as turned pixels. Earth that is thrown up stands as high as a map of heights says, and is seen from the front."""
import functools, math, pathlib, random, sys
from PIL import Image

sys.dont_write_bytecode = True
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from fusion_art import noise, ramp
from fusion_art_tree import put, spark, tidy
from fusion_art_spirits import soft, veil
from fusion_art_glow import around, clamp, loopy, torn_ring
from fusion_art_blades import paint, stage, lit, inside, puff, glint, lens, outlined_dark, stone, slab, cropped, solid

TAU = math.tau
NONE = (0, 0, 0, 0)
WHITE = (255, 255, 255, 255)
FLAT = .72           # the ground is seen from above at an angle: this much as high as wide
# From the line around it to the core.
WOODEN = ramp("24140c 4e2c14 7c4a20 a8743a d4a660")
HEAD = ramp("161a26 343c4e 586478 8494a8 b8c6d6 f4f8ff")
GOLD = ramp("6e4410 c08420 f4c448 ffec9c ffffff")
SOIL = ramp("1c1014 40241a 643c24 8e5e3a b88a58 dcbc8a")
DEEP = (22, 14, 16, 255)
IRON = ramp("12121a 282c38 444c5c 6a768a 9aa8bc d4deea")
HOT = ramp("8c2c08 d85c10 ffa020 ffe070 fffce0")
BIT = ramp("10202c 24465a 4a7c94 80b4c8 bce6ee ffffff")
OLD = ramp("10181c 2c3c40 506864 80a094 b8d4c0 ecfff0")
GHOST = ramp("24164c 5a3aa8 8c7ce0 9ce8c0 d8ffe0 ffffff")          # the dark around it, two of violet, pale green, light, core
RUST = (122, 70, 44, 255)
DUST = (226, 208, 170)


def raised(p, size, high, tones, seed=0):
    """Earth that is thrown up, seen from the front: `high` says for every pixel of the ground how high it stands there."""
    w, h = size
    for y in range(h):
        for x in range(w):
            n = high[y * w + x]
            for l in range(n + 1 if n > 0 else 0):
                if y - l < 0: break
                p[x, y - l] = (tones[5 if noise(x // 2, y // 2, seed) < .3 else 4] if y == 0 or high[(y - 1) * w + x] <= 0 else tones[3]) if l == n else tones[1] if l == 0 and n > 1 else tones[3] if l == n - 1 or noise(x // 2, (y - l) // 2, seed + 1) < .3 else tones[2]


def streak(p, size, x, y, vx, vy, tones=(WHITE, GOLD[3], GOLD[2], HOT[1])):
    """A spark that flies: its head is white, its tail cools."""
    far = math.hypot(vx, vy) or 1
    for n in range(len(tones) - 1, -1, -1): put(p, size, int(x - vx / far * n), int(y - vy / far * n), tones[n] if n < 3 else veil(tones[n], 170), True)


def clod(p, size, x, y, big=True):
    x, y = int(x), int(y); put(p, size, x, y, SOIL[4], True); put(p, size, x, y + 1, SOIL[1], True)
    if big: put(p, size, x + 1, y, SOIL[3], True); put(p, size, x + 1, y + 1, SOIL[0], True); put(p, size, x - 1, y + 1, SOIL[0], True)


# Sledgehammer ---------------------------------------------------------------------------------------------------------------------
HAMMER = ((16.5, -9.5), (14, -11.5), (14, -15.5), (34, -15.5), (34, -11.5), (31.5, -9.5), (31.5, 9.5), (34, 11.5), (34, 15.5), (14, 15.5), (14, 11.5), (16.5, 9.5))
BANDS = ((-37.5, -34.5), (-15, -12), (8.5, 14.5))


def sledge_tone(u, v, k, c, s):
    """The hammer that lies along u, its shaft from -41 to 37, its head across it. k: how many pixels one unit is."""
    one = 1 / k; d = inside(u, v, HAMMER)
    if d > -one:
        if d < 0: return HEAD[0]
        side = 1 if v > 0 else -1; face = abs(v) > 11.5
        if abs(v) > 14.2: return GOLD[3] if noise(int(u * 1.3 + 40), side, 3) < .28 else HEAD[5]          # the faces are struck bright
        if 9.3 < abs(v) < 10.3: return HEAD[1]
        if d < 1.15:
            nu, nv = (0, side) if face or abs(v) > 8.4 - (8 - abs(u - 24)) else (1 if u > 24 else -1, 0)
            return HEAD[5] if lit(nu, nv, c, s) else HEAD[1]
        if abs(v) < 3.4:          # the cheek that holds the shaft
            if abs(v) > 2.6: return HEAD[1]
            return HEAD[5] if abs(abs(u - 24) - 5) < .8 and abs(v) < .9 else HEAD[2]
        if noise(int((u + v) * .8 + 60), int((u - v) / 6 + 20), 7) < .07: return HEAD[5]          # scratches
        wear = soft(u / 2.4 + 9, v / 2.4 + 9, 5) + (.16 if lit(0, side, c, s) else -.1) + (.12 if face else 0)
        return HEAD[4] if wear > .68 else HEAD[2] if wear < .34 else HEAD[3]
    d = 1.5 - abs(v) if 31 <= u < 33.8 else -9          # the end of the shaft and its wedge
    if d > -one: return WOODEN[0] if d < 0 else HEAD[4] if abs(v) < .5 else WOODEN[4]
    d = 2.05 - abs(v) if -39 < u < 15 else 3.1 - math.hypot(u + 39, v)
    if d > -one:
        if d < 0: return WOODEN[0]
        up = lit(0, 1 if v > 0 else -1, c, s)
        if any(a < u < b for a, b in BANDS): return HEAD[0] if any(abs(u - e) < .45 for a, b in BANDS for e in (a, b)) else HEAD[5] if d < 1 and up else HEAD[2] if d < 1 else HEAD[3]
        if u < -37.5: return WOODEN[3] if up else WOODEN[1]
        if noise(int(u * .55 + 60), int(v + 4), 5) < .16: return WOODEN[1]
        return WOODEN[4] if d < 1.05 and up else WOODEN[1] if d < 1.05 else WOODEN[3] if abs(v) < .6 else WOODEN[2]


def sledge(direction, k=1.0, side=88, of=32):
    a = TAU * direction / of; c, s = math.cos(a), math.sin(a); m = side / 2
    def tone(x, y): dx, dy = x - m, y - m; return sledge_tone((dx * c + dy * s) / k, (-dx * s + dy * c) / k, k, c, s)
    return paint((side, side), tone)


TRAIL = 64           # how far from the user the middle of the trail lies
PRONGS = ((.76, .24, .74), (.4, .24, .58), (.14, .14, .36))          # the ends the air is drawn out into: where across the crescent, half as wide, how far back (radians)

def sledge_trail(direction, side=60, of=32):
    """The air the head pushes aside: one smooth crescent around the user, white inside, that runs out into three clean tapering ends."""
    a = TAU * direction / of; c, s = math.cos(a), math.sin(a); m = side / 2
    def tone(x, y):
        dx, dy = x - m, y - m; u, v = dx * c + dy * s + TRAIL, -dx * s + dy * c; far = math.hypot(u, v); at = math.atan2(v, u); out = (far - 44) / 40; deep = -9
        for mid, half, long in PRONGS:
            head = .3 - .12 * (mid - .5) ** 2 * 4; back = (head - at) / long          # 0 at the head, 1 where this end runs out
            if back > 1 or back < -.2: continue
            wide = half * (1 - back) ** 1.25 if back > 0 else half * math.sqrt(1 - (back / .2) ** 2)
            deep = max(deep, (wide - abs(out - mid + .1 * max(0, back) ** 2)) * 40)
        if deep <= 0: return None
        return GOLD[1] if deep < 1.2 else GOLD[2] if deep < 3 else GOLD[3] if deep < 5.6 else WHITE
    return outlined_dark(tidy(paint((side, side), tone), 3), GOLD[0])


def jagged(a, b, rng, rough=.22, least=4.5):
    """A broken line from a to b."""
    far = math.hypot(b[0] - a[0], b[1] - a[1])
    if far < least: return [a, b]
    off = rng.uniform(-rough, rough) * far; m = ((a[0] + b[0]) / 2 - (b[1] - a[1]) / far * off, (a[1] + b[1]) / 2 + (b[0] - a[0]) / far * off)
    return jagged(a, m, rng, rough, least)[:-1] + jagged(m, b, rng, rough, least)


PACE = 60.0          # a crack runs this many pixels in the time of one picture

@functools.lru_cache(None)
def broken(radius, seed):
    """The ground the hammer breaks, seen from straight above: where the six blows fall, the cracks that run from each of them to the next
    one, to the middle and outwards (points with their width and with the time they open at), and the slabs pushed up along them."""
    rng = random.Random(seed); hits = [polar_(-TAU / 4 + TAU * (i + rng.uniform(-.1, .1)) / 6, radius * (.5 if i % 2 else .6)) for i in range(6)]; cracks, slabs = [], []
    def crack(i, a, b, thick, thin, rough=.22):
        line = jagged(a, b, rng, rough); t = i * PACE; out = [(a[0], a[1], thick, t)]; whole = sum(math.hypot(q[0] - p[0], q[1] - p[1]) for p, q in zip(line, line[1:])); done = 0
        for n, (p, q) in enumerate(zip(line, line[1:])):
            done += math.hypot(q[0] - p[0], q[1] - p[1]); out.append((q[0], q[1], thick + (thin - thick) * (done / whole) ** .7, t + min(done, PACE - 1)))
            if 1 < n and rng.random() < .5 and thick > 1.2 and all(math.hypot(p[0] - o[0][0], p[1] - o[0][1]) > 17 for o in slabs): slabs.append((p, q, rng.choice((-1, 1)), rng.uniform(.5, 1) * (thick + thin) * 1.9 + 2.5, t + done, len(slabs)))
        cracks.append(out); return line
    for i, at in enumerate(hits):
        ring = crack(i, at, hits[(i + 1) % 6], 3.0, 1.7, .26); crack(i, at, (at[0] * .1, at[1] * .1), 2.4, .8)
        for n in range(3):          # outwards, and each of these forks
            a = math.atan2(at[1], at[0]) + (n - 1) * .75 + rng.uniform(-.2, .2); end = polar_(a, rng.uniform(21, 31), at); line = crack(i, at, end, 2.1, .5, .3)
            mid = line[len(line) // 2]; crack(i, mid, polar_(a + rng.choice((-1, 1)) * rng.uniform(.6, 1), rng.uniform(9, 15), mid), 1.0, .4, .3)
        mid = ring[len(ring) // 2]; a = math.atan2(mid[1], mid[0]); crack(i, mid, polar_(a + rng.uniform(-.4, .4), rng.uniform(12, 20), mid), 1.2, .4, .3)
    return hits, cracks, slabs


def polar_(a, far, at=(0, 0)): return (at[0] + math.cos(a) * far, at[1] + math.sin(a) * far)


def sledge_web(frame, size=(176, 126), radius=84, seed=5):
    """One broken ground around the user. Frames 0-5 the six blows fall clockwise, each tears glowing cracks to the next one, to the middle and
    outwards and pushes up slabs along them; 6 the whole ring glows; 7 it cools; 8 it sinks. Plays once."""
    from fusion_art_tree import Field
    w, h = size; mx, my = w / 2, h / 2; hits, cracks, slabs = broken(radius, seed); grown = (frame + 1) * PACE if frame < 6 else 1e9; thin = (1, 1, 1, 1, 1, 1, 1.12, .85, .55)[frame]; f = Field(w, h)
    for line in cracks:
        for (ax, ay, ar, at), (bx, by, br, bt) in zip(line, line[1:]): f.line((mx + ax, my + ay * FLAT), (mx + bx, my + by * FLAT), ar * thin, br * thin, at, bt, grown=grown)
    for i, (x, y) in enumerate(hits):          # the pit of each blow
        if frame >= i:
            for k in range(7): f.stamp(mx + x + math.cos(k * .9) * 3.2 * (k > 0), my + (y + math.sin(k * .9) * 3.2 * (k > 0)) * FLAT, (3.4 + 1.2 * noise(i, k, 2)) * thin, i * PACE)
    im = Image.new("RGBA", size); p = im.load()
    for y in range(h):
        for x in range(w):
            i = y * w + x; d = f.d[i]
            if d > 1: continue
            rr = f.r[i]; t = f.t[i]; deep = -d; age = frame - t / PACE
            if d > 0:
                if rr >= .8 and frame < 8: p[x, y] = SOIL[0] if frame < 7 or noise(x // 2, y // 2, 4) < .7 else SOIL[1]
                continue
            if frame == 8: c = None if soft(x / 7, y / 5, 9) < .42 else DEEP if deep > .6 else SOIL[0]
            elif frame == 7: c = HOT[1] if deep > 1.5 else HOT[0] if deep > .5 and noise(x // 2, y // 2, 6) < .7 else DEEP if deep > .5 else SOIL[1]
            elif frame == 6: c = WHITE if deep > 1.9 else HOT[4] if deep > 1.1 else HOT[3] if deep > .4 or rr < .8 else HOT[2]
            elif t > grown - 9: c = WHITE
            elif age < 1.3: c = HOT[4] if deep > 1.5 else HOT[3] if deep > .6 or rr < .8 else HOT[2]
            elif age < 2.6: c = HOT[3] if deep > 1.6 else HOT[2] if deep > .6 or rr < .8 else HOT[1]
            else: c = HOT[2] if deep > 1.7 else HOT[1] if deep > .6 or rr < .8 else HOT[0]
            if c: p[x, y] = c
    for a, b, way, big, t, n in sorted(slabs, key=lambda s_: s_[0][1]):          # slabs tilt up along the cracks, the near ones in front
        up = clamp((grown - t) / PACE + .25) * (1, 1, 1, 1, 1, 1, 1, .7, .35)[frame] if t < grown else 0
        if up < .5: continue
        far = math.hypot(b[0] - a[0], b[1] - a[1]) or 1; nx, ny = -(b[1] - a[1]) / far * way, (b[0] - a[0]) / far * way; x, y = mx + a[0] + nx * (3.5 + big * .2), my + (a[1] + ny * (3.5 + big * .2)) * FLAT + 2
        if 8 < x < w - 8 and 12 < y < h - 2: slab(p, size, x, y, big * (.9 + .5 * noise(n, 2)), big * up * (.55 + .5 * noise(n, 3)), nx * 2.6, n + 3)
    for i, (x, y) in enumerate(hits):
        age = frame - i; cx, cy = mx + x, my + y * FLAT
        if age == 0:
            glint(p, size, cx, cy, 13, (GOLD[1], GOLD[3], WHITE), 2.4)
            for n in range(7): a = -math.pi * (n + .5) / 7; clod(p, size, cx + math.cos(a) * 14, cy + math.sin(a) * 11 - 3, n % 2 == 0)
        elif age in (1, 2) or frame == 7: puff(p, size, cx + x * .1, cy - 6 - (age if frame < 7 else 2) * 3, 4.5 + min(age, 3), veil(DUST, 170 if age == 1 else 110), i * 5 + age, age != 1)
    for n, line in enumerate(cracks if 5 <= frame <= 7 else ()):          # embers rise out of the glow
        x, y, r, t = line[len(line) // 3]; x, y = int(mx + x), int(my + y * FLAT) - 3 - (n + frame * 2) % 5 * 2
        if (n + frame) % 2 == 0 and t < grown: put(p, size, x, y, HOT[4] if frame == 6 else HOT[3], True); put(p, size, x, y + 1, HOT[2], True); put(p, size, x, y + 2, veil(HOT[1], 170))
    return tidy(im, 2)


def sledge_hit(frame):
    """The blow: a star of white gold, a torn ring of pressed air and clods of earth."""
    side = 44; size = (side, side); m = side / 2; im = Image.new("RGBA", size); p = im.load()
    ring = (5, 10.5, 14.5, 17.5, 19.5)[frame]; thick = (2.4, 3.0, 2.3, 1.6, 1.1)[frame]
    torn_ring(p, size, m, m + 1, ring, thick, (veil(GOLD[0], 170), GOLD[2] if frame < 3 else GOLD[1], WHITE if frame < 2 else GOLD[3]), 4 + frame // 2, .7 - frame * .06, 7, .8)
    for i in range((0, 6, 7, 7, 5)[frame]):
        a = -math.pi * (i + .5 + .3 * noise(i, 2)) / 7; fast = 3.6 + 2 * noise(i, 3); x, y = m + math.cos(a) * fast * frame * 1.15, m + 2 + math.sin(a) * fast * frame + frame * frame * .5
        if 3 < x < side - 3 and 3 < y < side - 3: stone(p, size, x, y, 2.4 - frame * .25 + noise(i, 4), i) if i % 2 else clod(p, size, x, y)
    if frame < 3: glint(p, size, m, m, (9, 15, 8)[frame], (GOLD[1], GOLD[3], WHITE), 2.3)
    return tidy(im)


# Anvil ----------------------------------------------------------------------------------------------------------------------------
ANVIL = ((3, 16.5), (12, 13.6), (21, 12), (56, 12), (56.5, 19), (46, 21.5), (39.5, 27), (38.5, 35), (46, 41), (50, 44.5), (50, 51.6), (10, 51.6), (10, 44.5), (14, 41), (22.5, 35), (21.5, 27), (17, 22.5), (9, 20))
DENTS = ((30, 19, 2.2), (47, 17, 1.7), (28, 31, 1.9), (17, 47, 1.8), (41, 47, 2.1), (13, 17, 1.4))


def anvil_tone(x, y, one=1.0, hot=True):
    """A battered anvil seen from the side in a cell of 60 x 52: horn to the left, heel to the right."""
    d = inside(x, y, ANVIL)
    if d < -one: return None
    if d < 0: return IRON[0]
    if hot and y > 50.4: return HOT[3] if noise(int(x / 2), 3) < .5 else HOT[2]          # the air glows under it
    if hot and y > 49.4 and noise(int(x / 2), 4) < .5: return HOT[1]
    for cx, cy, big in DENTS:
        q = math.hypot(x - cx, y - cy) / big
        if q < 1: return IRON[1] if y < cy + big * .3 else IRON[4]
    up = inside(x - .9, y - 1.3, ANVIL) < 0; down = inside(x + .9, y + 1.3, ANVIL) < 0
    if x > 21 and y < 15.6:          # the face is worn bright
        if y > 14.8: return IRON[1]
        return IRON[3] if noise(int(x / 1.5), 6) < .16 else IRON[5] if y < 13.3 else IRON[4]
    if up: return IRON[5] if y < 36 or x < 24 else IRON[4]
    if down: return IRON[1]
    if noise(int((x + y) * .9), int((x - y) / 5 + 30), 7) < .06: return IRON[5]          # scratches
    wear = soft(x / 2.6, y / 2.6, 3)
    if x <= 21 and y < 24: top = 16.5 - (x - 3) * .25; return IRON[4] if y - top < 2.6 else IRON[3] if y - top < 4.6 else IRON[2]
    if y < 22: return IRON[2] if x > 53.5 or y > 19.5 else IRON[4] if wear > .7 else IRON[3]
    if y < 36: q = (x - 30.5) / 9; return IRON[4] if q < -.55 else IRON[3] if q < .1 else IRON[2] if q < .6 else IRON[1]
    if y < 44.5: return IRON[3] if x < 26 else IRON[2] if wear > .4 else IRON[1]
    return (IRON[3] if x < 24 else IRON[2]) if wear > .36 else IRON[1] if x > 24 else IRON[2]


def anvil(k=1.0, hot=True):
    return paint((round(60 * k), round(52 * k)), lambda x, y: anvil_tone(x / k, y / k, 1 / k, hot))


ROCKS = ((-.1, 0, 0), (-.11, 0, 1), (.08, 0, -1), (-.05, 1, 0), (.03, 2, 1), (0, 5, 0), (0, 9, -1), (0, 14, 0), (0, 19, 1), (0, 24, 0), (0, 28, 0))          # how it leans, how deep it has sunk, how it shakes

def anvil_slam(frame):
    """The anvil has hit: the ground splinters, sparks fly up in a crown, it rocks and sinks."""
    size = (72, 64); w, h = size; lean, sunk, shake = ROCKS[frame]; fx, fy = w / 2 + shake, 59.5 + sunk; c, s = math.cos(-lean), math.sin(-lean); im = Image.new("RGBA", size); p = im.load()
    def ground(x): return 57.6 + 2.2 * soft(x / 3.5, 0, 6) + min(0, 3 - abs(x - w / 2) * .25) * (sunk > 0) * .5
    def tone(x, y):
        if y > ground(x): return None
        dx, dy = x - fx, y - fy; return anvil_tone(30 + dx * c - dy * s, 51.6 + dx * s + dy * c, 1, False)
    paint(size, tone, im)
    if frame < 3:          # it still glows where it struck
        for x in range(w):
            y = int(ground(x))
            if p[x, y][3] and p[x, y] != IRON[0]: p[x, y] = WHITE if frame == 0 else HOT[3 - frame]; p[x, y - 1] = HOT[3 - frame] if frame < 2 and p[x, y - 1] != IRON[0] else p[x, y - 1]
    for x in range(8, w - 8):          # the broken ground
        y = int(ground(x)) + 1; far = abs(x - w / 2); reach = (22, 27, 29, 29, 29, 29, 29, 29, 27, 24, 20)[frame]
        if far < reach and noise(x // 2, 2) < .82:
            put(p, size, x, y, SOIL[0] if far > 18 or noise(x, 3) < .5 else SOIL[1], True); put(p, size, x, y + 1, SOIL[1] if noise(x // 3, 4) < .5 else SOIL[0], True)
            if noise(x // 2, 5) < .5 and far < reach - 4: put(p, size, x, y + 2, SOIL[0], True); put(p, size, x, y + 3, SOIL[0] if noise(x // 2, 9) < .4 and far < 14 else NONE)
    for i, (x, wide, high, tilt) in enumerate(((9, 8, 9, -3), (18, 6, 6, -2), (55, 7, 7, 2.5), (63, 8, 10, 3.5), (27, 4, 4, -1), (46, 4, 4, 1))):          # slabs stand up beside it
        up = (.5, .85, 1, 1, 1, 1, 1, 1, .8, .55, .3)[frame]
        if i < 4 or 4 <= frame < 9: slab(p, size, x, 62.6 - (i > 3) * 2, wide, high * up, tilt, i + 3)
    for i in range(24 if frame < 6 else 0):          # the crown of sparks
        a = -math.pi * (i + .5 + .5 * (noise(i, 2) - .5)) / 24; fast = (5 if i % 2 else 8.5) + 4 * noise(i, 3); t = frame + .4; vx, vy = math.cos(a) * fast * 1.15, math.sin(a) * fast + 1.7 * t
        x, y = w / 2 + math.cos(a) * (10 + fast * 1.15 * t * (1 - t * .06)), 56 + math.sin(a) * fast * t * (1 - t * .05) + .85 * t * t
        if 2 < x < w - 3 and 2 < y < 60 and (frame < 4 or i % 2): streak(p, size, x, y, vx, vy) if frame < 4 else streak(p, size, x, y, vx, vy, (GOLD[3], HOT[2], HOT[1]))
    if frame == 0: glint(p, size, 14, 57, 9, (HOT[1], HOT[3], WHITE), 2.6); glint(p, size, w - 14, 57, 9, (HOT[1], HOT[3], WHITE), 2.6)
    for i in range(4 if frame >= 4 else 0):          # dust where it sinks
        t = frame - 4; x = w / 2 + (-1, 1)[i % 2] * (17 + i * 3 + t * 1.6); puff(p, size, x, 55 - t * 1.2 - i, 3 + t * .5 + (i % 2), veil(DUST, 170 if t < 4 else 110), i * 4 + t // 2, t > 3)
    return tidy(im, 2)


@functools.lru_cache(None)
def crater(seed):
    """Around the crater: cracks, slabs (angle, size, lean) and splinters."""
    rng = random.Random(seed); cracks = []
    for j in range(11):
        b = TAU * (j + rng.uniform(-.3, .3)) / 11; r = 20.0; line = []
        for _ in range(rng.randrange(9, 22)): b += rng.uniform(-.4, .4); r += 1; line.append((math.cos(b) * r, math.sin(b) * r * FLAT))
        cracks.append(line)
    slabs = [(TAU * (j + rng.uniform(-.3, .3)) / 9, rng.uniform(4, 12), rng.uniform(3, 11), rng.uniform(-1.5, 1.5)) for j in range(9) if j not in (3, 7)]
    bits = [(TAU * rng.random(), rng.uniform(.5, 1.42), rng.random()) for _ in range(16)]
    return cracks, slabs, bits


def anvil_web(frame, size=(90, 64), seed=8):
    """The crater: 0-2 it bursts open, 3-5 its cracks and the splinters of iron glow, 6-8 it cools and falls in. Plays once."""
    w, h = size; mx, my = w / 2, h / 2; cracks, slabs, bits = crater(seed); grown = (.5, .82, 1, 1, 1, 1, 1, .8, .55)[frame]; heat = (4, 4, 3, 3, 2, 1, 0, 0, 0)[frame]; gone = max(0, frame - 6)
    def tone(x, y):
        dx, dy = x - mx, (y - my) / FLAT; a = math.atan2(dy, dx); edge = 25 * (.72 + .5 * around(a, 9, seed)) * grown; deep = 1 - math.hypot(dx, dy) / edge
        if deep < 0: return None
        if frame == 0: return WHITE if deep > .4 else HOT[3]
        if deep < .13: return SOIL[0] if dy > 0 else SOIL[3]
        if deep < .45 and dy < 0: return SOIL[2] if soft(x / 2.5, y / 2, 4) > .45 else SOIL[1]
        vein = abs(soft(x / 4.5, y / 3.4, seed) - .5)
        if vein < .05: return HOT[heat] if heat else SOIL[1] if gone < 2 else None
        return DEEP if deep > .4 and gone == 0 else veil(DEEP, 170) if gone < 2 or vein > .2 else None
    im = paint(size, tone); p = im.load()
    for n, line in enumerate(cracks):
        for q, (x, y) in enumerate(line[:int(len(line) * (.4, .8, 1, 1, 1, 1, 1, .7, .4)[frame])]): put(p, size, int(mx + x), int(my + y), HOT[max(0, heat - 1 - q // 5)] if heat > 1 and q < 4 + heat * 2 else SOIL[0] if q < len(line) - 3 else SOIL[1])
    for n, (a, far, kind) in enumerate(bits):          # splinters of iron that glow and cool
        t = min(frame + 1, 3) / 3; x, y = int(mx + math.cos(a) * far * 25 * t), int(my + math.sin(a) * far * 25 * t * FLAT)
        if gone and n % (gone + 1): continue
        hot = heat - (n % 2)
        put(p, size, x, y, WHITE if hot > 2 else HOT[max(hot, 0) + 1] if hot > 0 else IRON[4], True); put(p, size, x + (1 if kind < .5 else -1), y - 1, HOT[min(4, hot)] if hot > 0 else IRON[5], True); put(p, size, x, y + 1, HOT[0] if hot > 0 else IRON[1], True)
        if kind < .6: put(p, size, x + (1 if kind < .5 else -1), y, HOT[1] if hot > 0 else IRON[2], True)
    for a, wide, high, tilt in sorted(slabs, key=lambda b: math.sin(b[0])):          # slabs around its rim, the near ones in front
        edge = 25 * (.72 + .5 * around(a, 9, seed)) * min(1, grown + .1) + 2.5; up = (.4, .8, 1, 1, 1, 1, .9, .6, .3)[frame]
        slab(p, size, mx + math.cos(a) * edge, my + math.sin(a) * edge * FLAT + 1.5, wide * (.8 + .2 * up), high * up * (.75 + .25 * math.sin(a)), tilt + math.cos(a) * 2.5, int(a * 9))
    if frame < 2: glint(p, size, mx, my, (14, 9)[frame], (HOT[1], HOT[3], WHITE), 2.4)
    for i in range(3 if 1 <= frame < 4 or gone else 0): puff(p, size, mx + (i - 1) * 21, my - 6 - frame - (i % 2) * 5, 4 + frame * .3, veil(DUST, 170 if frame < 3 else 110), i * 3 + frame, frame > 2)
    return tidy(im, 2)


# Drillhead ------------------------------------------------------------------------------------------------------------------------
def drill(frame, k=1.0):
    """A drill bit that comes out of the ground tilted to the right. Its grooves climb one turn in six pictures."""
    size = (round(60 * k), round(56 * k)); w, h = size; one = 1 / k; fx, fy = 26, 54; ux, uy = .545, -.838; long = 51
    def ground(x): return 50.5 + 1.8 * soft(x / 3, 0, 9)
    def tone(px, py):
        x, y = px / k, py / k; rx, ry = x - fx, y - fy; t = rx * ux + ry * uy; v = -rx * uy + ry * ux
        if not -8 < t < long + one or y > ground(x): return None
        r = 11.8 * max(0, 1 - max(0, t) / long) ** .7 + .3; d = r - abs(v)
        if d < -one: return None
        if d < 0: return BIT[0]
        q = v / r; band = (math.asin(clamp(q, -1, 1)) / math.pi * 1.1 + t / 10.5 - frame / 6) % 1
        if band < .2: return BIT[0] if band < .07 and r > 2.5 else BIT[1]          # the groove
        if band < .34: return WHITE if q < .35 else BIT[4]          # its edge cuts
        if t > long - 5: return WHITE
        return BIT[5] if -.62 < q < -.4 and band > .6 else BIT[4] if q < -.3 else BIT[3] if q < .3 else BIT[2] if q < .7 else BIT[1]
    im = paint(size, tone); p = im.load()
    for px in range(w):          # the earth it throws up around its foot
        x = (px + .5) / k; high = (8.5 * math.exp(-((x - 24) / 7.5) ** 2) + 4.5 * math.exp(-((x - 40) / 4.5) ** 2) + .8) * (.5 + .9 * soft(x / 2.3 + (frame % 3) * 7, 0, 4)) * k
        if not 9 < x < 49 or high < 1: continue
        low = h - 1 - (noise(px // 2, 6) < .4); top = round(low - high)
        for py in range(top - 1, low + 1):
            if py == top - 1: put(p, size, px, py, SOIL[0], True)
            else: put(p, size, px, py, SOIL[5] if py == top and noise(px, frame % 3, 2) < .5 else SOIL[4] if py <= top + 1 else SOIL[1] if py >= low - 1 else SOIL[3] if noise(px // 2, py // 2, 8 + frame % 3) < .45 else SOIL[2], True)
    for i in range(9):          # clods fly up and fall
        age = (frame + i * 5) % 6; way = -1 if i % 3 else 1; vx = way * (1.6 + (i % 4) * .55) + .6; x, y = 25 + vx * (age + .5) * 1.5, 46 - (5.2 + (i % 3) * 1.4) * age + .95 * age * age
        if 2 < x < 58 and 1 < y < 50: clod(p, size, x * k, y * k, i % 2 == 0 and k >= 1)
    for i in range(7):          # sparks where the steel bites
        age = (frame + i) % 3; a = -1.57 + (i - 3) * .42 + .2; fast = 6 + (i % 3) * 2.2; x, y = 30 + math.cos(a) * fast * (age + .6), 47 + math.sin(a) * fast * (age + .6) + age * age * .8
        if 2 < x < 58 and 2 < y < 52: streak(p, size, x * k, y * k, math.cos(a), math.sin(a) + age * .3, (WHITE, GOLD[3], GOLD[2], HOT[1])[:4 if k >= 1 else 2])
    if frame % 2 == 0 and k >= 1: spark(p, size, int((fx + ux * long) * k), int((fy + uy * long) * k), True, BIT[4])
    return tidy(im, 2)


def drill_trail(frame):
    """The furrow it leaves: 0 torn open and hot, 1-4 it lies there, 5-7 it falls in. Plays once."""
    size = (52, 36); w, h = size; im = Image.new("RGBA", size); p = im.load(); high = [0] * (w * h)
    grown = (.6, 1, 1, 1, 1, .8, .55, .3)[frame]; up = (.6, 1.15, 1, 1, .9, .7, .45, .25)[frame]
    for y in range(h):
        for x in range(w):
            q = (x + .5 - 26) / (24 * (.7 + .3 * grown))
            if abs(q) >= 1: continue
            mid = 19.5 + 2.6 * math.sin(x / 7.5 + 1) + .8 * math.sin(x / 3.1); wide = 2.7 * (1 - q * q) ** .6 * (.7 + .6 * soft(x / 4, 0, 3)) * grown; dy = y + .5 - mid; deep = 1 - abs(dy) / wide if wide > .5 else -1
            if deep > 0:
                p[x, y] = (WHITE if deep > .5 else GOLD[3]) if frame == 0 and abs(q) < .8 else SOIL[0] if deep < .25 and dy > 0 else SOIL[2] if deep < .4 and dy < 0 else HOT[2 - frame] if frame < 3 and noise(x // 2, y, 5) < .16 else DEEP if noise(x // 2, y // 2, 4) < .7 else SOIL[1]
                continue
            side = dy > 0; tall = (.5 + 2.1 * noise(x // 2, side, 9)) * up * (1 - q * q) ** .5; lip = (1.7 if side else 1.4) * (1 - q * q) * clamp((soft(x / 3.3 + side * 20, 0, 7) - .36) * 5); off = abs(dy) - wide - (tall + 1.2 if side else .8)
            if lip > .6 and 0 <= off < lip: high[y * w + x] = round(tall)
    raised(p, size, high, SOIL, 3)
    im = outlined_dark(im, SOIL[0], set(SOIL[1:])); p = im.load()
    for i in range(7 if frame < 2 else 0):
        x = 6 + i * 6.5; y = 19.5 + 2.2 * math.sin(x / 7.5 + 1) - 7 - 4 * noise(i, 2) - frame * 3
        if i % 2: streak(p, size, x, y, (i % 3 - 1) * .6, -1)
        else: clod(p, size, x, y + 3, True)
    return tidy(im, 3)


def drill_hit(frame):
    """It bites: a whirl of white-gold sparks that opens like a bore hole, clods fly off along its arms."""
    side = 36; size = (side, side); m = side / 2; reach = (7.5, 12.5, 15.5, 17, 17.5)[frame]; hollow = (0, 0, 4.5, 8.5, 12)[frame]
    def tone(x, y):
        dx, dy = x - m, y - m; r = math.hypot(dx, dy)
        if r > reach or r < hollow: return None
        arm = (math.atan2(dy, dx) / TAU * 3 - r / 13 - frame * .22) % 1; wide = .46 * (1 - r / reach) ** .6 * (1 - frame * .1); d = wide - abs(arm - .5)
        if r < 2.6 - frame and frame < 2: return WHITE
        if d < -.06: return None
        if d < 0: return veil(GOLD[0], 170)
        return (WHITE if d > .16 else GOLD[3] if d > .08 else GOLD[2]) if frame < 3 else GOLD[2] if d > .1 else GOLD[1]
    im = paint(size, tone); p = im.load()
    for i in range((0, 5, 6, 6, 5)[frame]):
        a = TAU * i / 6 + frame * .5 + .4; far = 4 + frame * 3.1 + 2 * noise(i, 2); x, y = m + math.cos(a) * far, m + math.sin(a) * far
        if 3 < x < side - 3 and 3 < y < side - 3: clod(p, size, x, y, i % 2 == 0) if i % 3 else streak(p, size, x, y, -math.sin(a), math.cos(a))
    if frame < 2: glint(p, size, m, m, (7, 10)[frame], (GOLD[1], GOLD[3], WHITE), 2.6)
    return tidy(im, 2)


# Ghost Blade ----------------------------------------------------------------------------------------------------------------------
def blade_wide(y): return 4.7 - (y - 25.5) * .02 if y < 68 else 3.85 * (80 - y) / 12


def sword_depth(x, y):
    """How deep inside the sword that hangs with its tip down in a cell of 40 x 84, below 0 outside."""
    dx = abs(x - 20); blade = min(blade_wide(y) - dx, y - 25) if 25 <= y <= 80 else -9 - max(0, y - 80)
    guard = min(11.5 - dx, 1.9 - abs(y - 23.2 - (dx / 11.5) ** 2 * 3.2)); grip = min(1.7 - dx, y - 9, 23 - y)
    return max(blade, guard, grip, 3.1 - math.hypot(x - 20, y - 7.2))


def ghost_sword(frame, k=1.0):
    """An old broadsword that hangs upright, wrapped in ghost fire that climbs. A face of mist looks out around its hilt."""
    size = (round(40 * k), round(84 * k)); one = 1 / k; turn = frame * TAU / 6; bob = (0, 0, -1, -1, 0, 1)[frame] * .5
    def tone(px, py):
        x, y = px / k, py / k; d = sword_depth(x, y); dx = x - 20
        wind = y / 6.5 - turn; coil = abs(dx - (blade_wide(min(y, 68)) + 2.6) * math.sin(wind)) if 27 < y < 77 else 9          # fire that winds around the blade
        if coil < 1.7 and math.cos(wind) > -.15 and noise(int(y / 3), frame, 9) > .2: return WHITE if coil < .6 and math.cos(wind) > .3 else GHOST[4] if coil < 1.1 else GHOST[3]
        if d > -one:
            if d < 0: return OLD[0]
            if y >= 25:          # the blade: notched, rusty, a groove down its middle
                if noise(int(y / 2.5), dx > 0, 3) < .13 and d < 1.2: return GHOST[1]
                if noise(int(x / 1.6), int(y / 2), 5) < .09: return RUST
                if abs(dx) < .85 and y < 63: return OLD[1]
                return OLD[5] if d < 1.05 and dx < 0 else OLD[4] if dx < 0 else OLD[2] if d < 1.05 else OLD[3]
            if abs(y - 23.2 - (abs(dx) / 11.5) ** 2 * 3.2) < 2 and (abs(dx) > 1.7 or y > 21.4): return OLD[5] if d < .9 and y < 23.6 + (abs(dx) / 11.5) ** 2 * 3.2 else GOLD[1] if abs(dx) < 2.2 else OLD[3] if abs(dx) < 9 else OLD[4]
            if y > 9.5: return (WOODEN[2] if dx < 0 else WOODEN[1]) if int(y + dx * .8) % 3 else WOODEN[0]          # the grip is wound
            return OLD[5] if dx < -.6 and y < 7 else OLD[3] if dx < .8 else OLD[2]
        fx, fy = x - 20, y - 13.5 - bob; q = math.hypot(fx / 9.6, fy / 9.2) / (.84 + .32 * around(math.atan2(fy, fx), 7, 3))          # the face
        if q < 1 and k >= .8:
            for way in (-1, 1):
                if math.hypot((fx - way * 4.9) / 2.5, (fy + .8 - way * fx * .12) / (3.1 if frame != 4 else 1.6)) < 1: return WHITE if frame in (1, 2) and abs(fx - way * 4.4) < .5 and abs(fy + .3) < .5 else GHOST[0]
            if 2.3 < abs(fx) < 6.2 and abs(fy - 5.4 - .9 * math.sin(fx * 2.1)) < (1.25 if frame % 3 else .8): return GHOST[0]
            return veil(GHOST[2], 170) if q > .86 else GHOST[4] if q < .62 and fy < 1 and fx < 3 else GHOST[3]
        side = .5 if dx > 0 else 0; lick = 1.3 + 4.2 * (1 - (y / 11 + frame / 6 + side) % 1) + 2.4 * (1 - (y / 5.5 + frame / 3 + side * .6 + .3) % 1) if y > 21 else -9          # tongues that climb along both edges
        top = 4.3 if abs(dx) < 3 else 21.3 + (abs(dx) / 11.5) ** 2 * 3.2 if abs(dx) < 12 else 99; crown = 2 + (10 if abs(dx) > 3 else 6) * loopy(x / 2.4, frame, 8, 0, 6) ** 1.5 - (top - y) if y < top else -9          # and flicker above the guard
        e = max(lick + d - (y - 70) * .12 * (y > 70), crown)
        if e > 0: return veil(GHOST[1], 170) if e < .8 else GHOST[2] if e < 1.7 else GHOST[3] if e < 2.9 else GHOST[4]
        if q < 1.12 and k >= .8: return veil(GHOST[1], 170)
        if coil < 1.7: return GHOST[2] if coil < 1.1 else veil(GHOST[1], 170)
    im = paint(size, tone); p = im.load()
    for i in range(5 if k >= 1 else 0):          # sparks of it rise
        age = (frame + i * 2) % 6; x, y = 20 + (-1, 1)[i % 2] * (9 + i * 1.3) + math.sin(age + i) * 1.5, 70 - i * 13 - age * 4
        if 2 < y < 82 and age < 5: put(p, size, int(x), int(y), GHOST[4] if age < 3 else GHOST[3], True); put(p, size, int(x), int(y) + 1, GHOST[2], True); put(p, size, int(x), int(y) + 2, veil(GHOST[1], 170))
    return tidy(im, 2)


def ghost_slash(frame):
    """The cut of the ghost blade: a pale stroke with violet flames that tear off it."""
    side = 40; m = side / 2; c, s = math.cos(-.78), math.sin(-.78); long = (9, 17.5, 18.5, 18.5, 17.5)[frame]; wide = (2.2, 3.5, 2.7, 1.9, 1.2)[frame]
    def tone(x, y):
        dx, dy = x - m, y - m; u, v = dx * c + dy * s, -dx * s + dy * c; d = lens(u, v, long, wide)
        if d > -1 and noise(int(u * .45 + 30), frame, 7) >= (0, 0, .08, .3, .55)[frame]:
            if d < 0: return GHOST[0] if frame < 3 else veil(GHOST[1], 170)
            if frame >= 3: return GHOST[2] if d < .7 or frame == 4 else GHOST[3]
            return GHOST[2] if d < .7 else GHOST[3] if d < 1.4 else GHOST[4] if d < 2.1 else WHITE
        tongue = (5.5 + frame * 1.6) * soft(u / 2.6 + 20, frame * .7, 4) * (1 - (u / long) ** 2) - (v - wide * .4) if abs(u) < long and v > 0 and frame > 0 else -1          # flames on the side it came from
        if tongue > 0 and not (frame > 2 and soft(x / 2.2, y / 2.2, 5 + frame) < (.42 if frame == 3 else .55)): return veil(GHOST[1], 170) if tongue < .9 else GHOST[2] if tongue < 2.2 or frame == 4 else GHOST[3]
    im = paint((side, side), tone); p = im.load()
    if frame < 3: glint(p, (side, side), m + 1, m - 1, (6, 9, 5)[frame], (GHOST[2], GHOST[4], WHITE))
    return tidy(im, 3)


def ghost_wisp(frame):
    """A small flame with two eyes."""
    size = (14, 16); turn = frame * TAU / 4
    def tone(x, y):
        up = 10.5 - y; lean = 1.5 * math.sin(up / 2.6 - turn) * clamp(up / 5) if up > 0 else 0; dx = x - 7 - lean
        d = 3.7 - math.hypot(dx, up) if up <= 0 else 3.7 * (1 - up / 9.5) ** 1.15 - abs(dx) if up < 9.5 else -9
        if d < -1: return None
        if d < 0: return veil(GHOST[1], 170)
        if up < 1.6 and abs(abs(dx) - 1.6) < .75 and abs(up + .2) < 1.1: return GHOST[0]
        return GHOST[2] if d < 1 else GHOST[3] if d < 2.1 or up > 2.5 else GHOST[4]
    return paint(size, tone)


@functools.lru_cache(None)
def relics(radius, seed):
    """What sticks out of the grave earth: where, how tall, how it leans, a whole sword with its hilt up or a broken blade."""
    rng = random.Random(seed); out = []; tries = 0
    while len(out) < 15 and tries < 4000:
        tries += 1; a = TAU * rng.random(); far = rng.uniform(.3, .93); x, y = math.cos(a) * far * radius, math.sin(a) * far * radius * FLAT
        if all(math.hypot(x - o[0], (y - o[1]) * 1.5) > 30 for o in out): whole = len(out) % 5 < 3; out.append((x, y, far, rng.uniform(20, 26) if whole else rng.uniform(11, 16), rng.uniform(-6, 6), whole, len(out)))
    return sorted(out, key=lambda o: o[1])


def relic(p, size, x, y, tall, lean, whole, up, hot, misty):
    """A sword that stands in the ground with its hilt up, or what is left of one. `up`: how far it has come out."""
    shown = tall * up; hilt = tall - 9
    for py in range(int(y - shown - 2), int(y) + 1):
        for px in range(int(x - 9), int(x + 10)):
            high = y - py - .5 + tall - shown; sx = px + .5 - x - lean * (y - py) / tall; c = None          # `high` counts from its buried end
            if whole:
                wide = 1.6 if high < hilt else 5.4 if high < hilt + 2 else 1.0 if high < tall - 2.6 else 1.7
                d = min(wide - abs(sx), tall - high)
                if d > -1: c = OLD[0] if d < 0 else (OLD[5] if high > hilt + 1 else OLD[3]) if hilt <= high < hilt + 2 else (RUST if int(high) % 2 else WOODEN[1]) if hilt + 2 <= high < tall - 2.6 else OLD[4] if high >= tall - 2.6 else (WHITE if hot else OLD[5]) if sx < -.5 else OLD[1] if abs(sx) < .5 else OLD[3]
            else:
                d = min(2.4 - abs(sx), tall - high - (sx + 2.4) * 1.5 - 1.6 * (int(sx + 9) % 2))
                if d > -1: c = OLD[0] if d < 0 else RUST if noise(px, py // 2, 6) < .12 else (WHITE if hot else OLD[5]) if sx < -1 else OLD[1] if abs(sx) < .6 else OLD[4] if sx < 0 else OLD[2]
            if c and not ((px, py) in misty and y - py < 4): put(p, size, px, py, c, True)


def grave_web(frame, size=(200, 144), radius=96, seed=17):
    """Grave earth with swords and broken blades sunk in it, mist flows over it in long torn streaks.
    Frames 0-3 it spreads and the blades rise, 4-7 the mist breathes and the blades glint in turn (loop), 8-9 all of it sinks."""
    w, h = size; mx, my = w / 2, h / 2; grown, beat, gone = stage(frame, 4, 4); reach = (.36, .62, .86, 1.1)[frame] if frame < 4 else 1.1; im = Image.new("RGBA", size); p = im.load(); misty = set()
    things = relics(radius, seed)
    for x, y, far, tall, lean, whole, n in things:          # the earth they stand in: a low heap, open towards the back
        if far > reach - .08: continue
        long = (11 if whole else 8) * (1, .8, .5)[gone]
        for py in range(int(my + y - 3), int(my + y + 5)):
            for px in range(int(mx + x - long - 1), int(mx + x + long + 2)):
                dx, dy = (px + .5 - mx - x) / long, (py + .5 - my - y - 1) / 3.4; q = math.hypot(dx, dy) / (.75 + .4 * soft(px / 2.5, py / 2, n))
                if q < 1.15: p[px, py] = veil(DEEP, 170) if q > .8 else SOIL[2] if dy < -.3 and noise(px // 2, n, 3) < .4 else SOIL[0] if noise(px // 2, py, 4) < .5 else SOIL[1]
    for y in range(h):
        for x in range(w):
            dx, dy = x + .5 - mx, (y + .5 - my) / FLAT; rn = math.hypot(dx, dy) / radius
            if rn > reach: continue
            flow = soft(x / 25 + 3, y / 6.2 + 1.4 * math.sin(x / 31), seed) * .68 + soft(x / 8, y / 3.3, seed + 1) * .32
            hold = .5 + (.035 * math.sin(TAU * beat / 4 - x / 30 + y / 22) if beat >= 0 else 0) + gone * .085 + clamp(.2 - rn) * .6 + clamp((rn - min(reach, 1) + .3) * 2.2) ** 2 * .5
            e = flow - hold
            if e <= 0: continue
            if e > .085: misty.add((x, y))
            c = veil(GHOST[1], 170) if e < .028 else veil(GHOST[2], 150) if e < .075 else veil(GHOST[3], 150) if e < .15 else veil(GHOST[4], 170)
            if p[x, y][3] == 0 or e > .075: p[x, y] = c
    for x, y, far, tall, lean, whole, n in things:
        up = clamp((reach - far) / .28) * (1, .6, .28)[gone]
        if up > .3: relic(p, size, mx + x, my + y + 1, tall, lean, whole, up, beat >= 0 and (n - beat) % 4 == 0, misty)
        if beat >= 0 and (n - beat) % 4 == 0 and up > .9: spark(p, size, int(mx + x + lean), int(my + y - tall), True, GHOST[3])
    for i in range(12 if frame >= 2 and gone < 2 else 0):          # small lights drift up out of the mist
        a = TAU * noise(i, 4) + i; far = radius * (.25 + .6 * noise(i, 5)); x, y = int(mx + math.cos(a) * far), int(my + math.sin(a) * far * FLAT) - 3 - (frame + i) % 4 * 3
        if (i + frame) % 3 != 2: put(p, size, x, y, GHOST[4], True); put(p, size, x, y + 1, GHOST[3], True); put(p, size, x, y + 2, veil(GHOST[1], 170))
    return tidy(tidy(im, 3), 3)


def pictures():
    """name: (cells, directions, pictures per second, loops, varied)"""
    return {
        "sledge": ([sledge(d) for d in range(32)], 32, 1), "sledge_trail": ([sledge_trail(d) for d in range(32)], 32, 1), "sledge_web": ([sledge_web(i) for i in range(9)], 1, 9), "sledge_hit": ([sledge_hit(i) for i in range(5)], 1, 15),
        "anvil": ([anvil()], 1, 1), "anvil_slam": ([anvil_slam(i) for i in range(11)], 1, 13), "anvil_web": ([anvil_web(i) for i in range(9)], 1, 11),
        "drill": ([drill(i) for i in range(6)], 1, 16, True), "drill_trail": ([drill_trail(i) for i in range(8)], 1, 8), "drill_hit": ([drill_hit(i) for i in range(5)], 1, 15),
        "ghost_sword": ([ghost_sword(i) for i in range(6)], 1, 10, True), "ghost_slash": ([ghost_slash(i) for i in range(5)], 1, 16), "ghost_wisp": ([ghost_wisp(i) for i in range(4)], 1, 9, True), "sword_web": ([grave_web(i) for i in range(10)], 1, 11),
    }


def icons():
    """For cards and lists, at most 48 pixels wide and high."""
    return {"NORMAL+STEEL": cropped(solid(sledge(27, .58, 50))), "ROCK+STEEL": cropped(anvil(.8)), "GROUND+STEEL": cropped(solid(drill(0, .8))), "GHOST+STEEL": cropped(solid(ghost_sword(0, .57)))}
