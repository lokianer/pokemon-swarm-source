"""More pictures of fused attacks for fusion_art.py: the storm tide, the iceberg, the typhoon and the sea serpent.

All of them are drawn by this file, nothing comes from the games. Water is a field that is cut into tones: the breaker by how deep a
point lies behind its front, the spout by the turn of a screw, the typhoon and the whirlpool by spirals that noise tears open. The
floes are the cells around scattered points, the iceberg is built of blocks with faces, the serpent of strands and fins."""
import functools, math, pathlib, random, sys
from PIL import Image, ImageDraw

sys.dont_write_bytecode = True
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from fusion_art import Drawing, lerp, noise, outlined, ramp, smooth
from fusion_art_tree import put, spark, tidy
from fusion_art_spirits import Part, over, soft, veil
from fusion_art_glow import clamp, loopy, torn_ring

TAU = math.tau
NONE = (0, 0, 0, 0)
WHITE = (255, 255, 255, 255)
FLAT = .72           # the ground is seen from above at an angle: this much as high as wide
# From the line around it to the core.
DEEP = ramp("0a1040 182878 2448b0 3c7cdc 84c0f8 d4f2ff")
VOLT = ramp("c88a10 ffdc48 fffbd0")
BERG = ramp("0a3442 136068 1f9088 48c2b0 98ead4 e6fff6")          # floes and mist
BLOCK = ramp("08284a 0e5478 1486a4 34b4c4 7cdcd8 e2fff8")          # the iceberg: deeper and bluer
SPOUT = ramp("143060 2460a0 3c94d0 78c8ec c0ecfa")
CLOUD = ramp("2c3c5c 566e90 8ea6c0 c8d8e6 f4f9fc")
POOL = ramp("1c1058 2c3c98 1c8cb0 48d0c8 b4f8e8")
TURQ = ramp("0c2c44 146a84 1ea6a6 54dcc6 a8f6e0 e8fff6")
VIO = ramp("241050 4c2494 8048d0 b884f4 e4c8ff")
BELLY = ramp("0c2c44 6cbcc0 b4ecdc f0fff0")
EYE = (255, 244, 140, 255)


def frac(v): return v - math.floor(v)


def jagged(a, b, rnd, sway, depth=3):
    """A line from a to b that jumps to the side like lightning."""
    if depth == 0: return [a, b]
    l = math.hypot(b[0] - a[0], b[1] - a[1]) or 1; off = rnd.uniform(-1, 1) * sway * l; m = ((a[0] + b[0]) / 2 - (b[1] - a[1]) / l * off, (a[1] + b[1]) / 2 + (b[0] - a[0]) / l * off)
    return jagged(a, m, rnd, sway, depth - 1)[:-1] + jagged(m, b, rnd, sway, depth - 1)


def trace(p, size, points, core, glow=None, wide=False):
    """A thin line of light, with a glowing edge if it gets one."""
    cells = []
    for (ax, ay), (bx, by) in zip(points, points[1:]):
        n = max(1, int(max(abs(bx - ax), abs(by - ay)) * 1.5))
        for i in range(n + 1): c = (int(ax + (bx - ax) * i / n), int(ay + (by - ay) * i / n)); c in cells or cells.append(c)
    for x, y in cells if glow else ():
        for i, j in ((1, 0), (0, 1), (-1, 0), (0, -1))[:4 if wide else 2]: put(p, size, x + i, y + j, glow)          # only below it, so that it stays thin
    for x, y in cells: put(p, size, x, y, core, True)


def drop(p, size, x, y, tones, big=True):
    """A drop of water: body, light."""
    x, y = int(x), int(y); put(p, size, x, y, tones[1], True); put(p, size, x, y + 1, tones[0], True)
    if big: put(p, size, x + 1, y, tones[0], True); put(p, size, x + 1, y + 1, tones[0], True)


# Storm Tide -----------------------------------------------------------------------------------------------------------------------
def star(p, size, cx, cy, long, sharp=2.2):
    """A flash with four rays: white, a yellow edge."""
    for y in range(max(0, int(cy - long)), min(size[1], int(cy + long) + 1)):
        for x in range(max(0, int(cx - long)), min(size[0], int(cx + long) + 1)):
            dx, dy = abs(x + .5 - cx), abs(y + .5 - cy); v = long - max(dx, dy) - min(dx, dy) * sharp
            if v > 1.6: p[x, y] = WHITE
            elif v > .3: p[x, y] = VOLT[1]
            elif v > -.7 and not p[x, y][3]: p[x, y] = VOLT[0]


# The great wave from the side, breaking to the right, in a cell of 72: its back from the foot to the peak, its crest upright and
# curled over (the last point is its tip), its hollow face from the tip down to the foot, and the way of the bolt through it.
WAVE_BACK = ((1, 71), (9, 67.5), (19, 58), (28, 43), (36, 27), (44, 15), (52, 9))
WAVE_CREST = (((57, 5), (61, 3.5), (64, 4), (65.5, 6.5)), ((59.5, 8.5), (65.5, 12.5), (68.5, 19), (68, 26)))
WAVE_FACE = (((62.5, 9.5), (58, 14.5), (54, 22), (50.5, 31), (48.5, 42), (48.5, 52), (51.5, 61), (59, 67.5), (71, 71)), ((64, 21.5), (58.5, 17.5), (53, 20), (49, 28), (46.5, 39), (47, 51), (50.5, 60.5), (58.5, 67.5), (71, 71)))
WAVE_BOLT = (((31, 68), (37, 54), (41, 40), (46, 26), (54, 14), (60, 7)), ((31, 68), (37, 54), (41, 40), (46, 26), (55, 15.5), (64, 16)))
#             how high, how far curled, how wide, how much of it is foam
WAVE_POSE = ((.2, 0, 1, 0), (.48, 0, 1, 0), (.78, .15, 1, 0), (1, .45, 1, 0), (1.03, .8, 1, 0), (1, 1, 1, 0), (.92, 1.3, 1, 0), (.72, 1.6, 1.02, .3), (.42, .5, 1.08, 1), (.23, .2, 1.14, 1), (.1, 0, 1.18, 1))


def storm_wave(frame, k=1.0):
    """A great wave seen from the side that breaks to the right. 0-2 it swells out of the ground, 3-5 it towers and its crest curls
    over with claws of foam while a bolt runs up through it, 6-7 the crest comes down with a flash, 8-10 it collapses into foam
    that runs out flat. Its foot is broad and runs out in foam on both sides."""
    side = round(72 * k); size = (side, side); by = side - 1; cx = side / 2; D = DEEP; tall, curl, wide, foamy = WAVE_POSE[frame]
    def pose(q): return (cx + (q[0] - 36) * wide * k, by - (71 - q[1]) * tall * k)
    def bent(pair): return [pose((lerp(a[0], b[0], curl), lerp(a[1], b[1], curl))) for a, b in zip(*pair)]
    outer = smooth([pose(q) for q in WAVE_BACK] + bent(WAVE_CREST), 8); inner = smooth(bent(WAVE_FACE), 8); tip = outer[-1]
    mask = Image.new("L", size); ImageDraw.Draw(mask).polygon(outer + inner, fill=255); m = mask.load(); im = Image.new("RGBA", size); p = im.load()
    def near(line, x, y):
        best = (1e9, 0)
        for i in range(0, len(line), 2):
            d = (line[i][0] - x) ** 2 + (line[i][1] - y) ** 2
            if d < best[0]: best = (d, i)
        return math.sqrt(best[0]), best[1]
    flash = frame == 6
    for y in range(side):
        for x in range(side):
            if not m[x, y]: continue
            db, ib = near(outer, x + .5, y + .5); di, ii = near(inner, x + .5, y + .5); up = ib / len(outer)
            foam = (.6 + 2.4 * soft(ib / 5 + frame * .8, 3, 3) + 2 * max(0, up - .62) * 3) * k * min(1, up * 2.2)          # foam lies on its back, thick on the crest
            lump = soft(x / 2.3 + frame, y / 2.3, 6)
            if foamy and soft(x / 3 + frame * 2, y / 1.6, 9) < (0, .3, .46)[min(2, max(0, frame - 8))] * foamy: continue          # it tears as it collapses
            if db < foam or foamy and lump > 1 - foamy * .62: colour = (VOLT[2] if lump > .5 else WHITE) if flash and up > .66 else WHITE if lump > .36 else D[5]
            elif db < foam + 1.3 * k: colour = D[4]
            else:
                band = frac(di / (3.6 * k)); light = band < .3 and noise((ii + frame * 4) // 7, int(di / (3.6 * k)), 4) < .62          # streaks follow the hollow
                base = 1 if di < 6.5 * k else 2 if db > 5 * k else 3
                colour = D[min(4, base + 2)] if light and di > 2.2 * k else D[base]
                if not light and db > 3 * k and frac(db / (4.4 * k)) < .22 and noise((ib + frame * 3) // 6, int(db / 4.4), 5) < .5: colour = D[min(4, base + 1)]          # and its back
                if foamy and lump > .52 - foamy * .2: colour = D[4]
            p[x, y] = colour
    # claws of foam hang from the crest
    grip = min(1, max(0, curl - .25) * 1.5) if frame < 8 else 0
    for i in range(7 if grip else 0):
        at = inner[int(len(inner) * (0, .04, .085, .135, .185, .24, .29)[i])] if i else tip; long = (10.5, 9, 8.5, 7, 6, 4.5, 3)[i] * k * grip * (.8 + .4 * noise(i, frame, 7))
        ways = [at, (at[0] + .8 * k, at[1] + long * .5), (at[0] - 1.6 * k * grip, at[1] + long)]; line = smooth(ways, 6)
        for n, (x, y) in enumerate(line):
            r = lerp(1.7, .5, n / (len(line) - 1)) * min(1, k * 1.3)
            for py in range(int(y - r), int(y + r) + 1):
                for px in range(int(x - r), int(x + r) + 1):
                    if 0 <= px < side and 0 <= py < side and math.hypot(px + .5 - x, py + .5 - y) <= r + .2: p[px, py] = (VOLT[2] if flash else WHITE) if px + .5 >= x - .3 else D[5]
    reach = (17, 25, 31, 34, 35, 35, 35, 36, 36, 36, 35)[frame] * k * wide          # foam at its foot, on both sides
    for x in range(side):
        e = 1 - abs(x + .5 - cx) / reach
        if e <= 0: continue
        high = (1.2 + 2.6 * soft(x / 3.5 + frame * 1.3, 2, 8) + (2.5 if foamy else 0)) * min(1, e * 3) * min(1, k * 1.2) * min(1, .5 + frame * .25)
        for q in range(int(high + .5)): p[x, by - q] = D[4] if q == 0 and x % 3 else WHITE if soft(x / 2, q + frame, 10) > .4 else D[5]
    tidy(im, 3); rnd = random.Random(frame * 17 + 2)
    if 3 <= frame <= 5:          # the bolt runs up through it into the crest
        way = bent(WAVE_BOLT)[:(4, 6, 6)[frame - 3]]; line = []
        for a, b in zip(way, way[1:]): line += jagged(a, b, rnd, .2, 2)[:-1]
        line.append(way[-1]); trace(p, size, line, WHITE, VOLT[1], True)
        for i in range(3):
            q = line[2 + i * (len(line) - 4) // 3]; e = (q[0] + rnd.uniform(5, 9) * k * (1 if i % 2 else -1), q[1] - rnd.uniform(1, 7) * k)
            if 0 <= int(e[0]) < side and 0 <= int(e[1]) < side and m[int(e[0]), int(e[1])]: trace(p, size, jagged(q, e, rnd, .34, 1), VOLT[2], VOLT[1])
        spark(p, size, int(way[-1][0]), int(way[-1][1]), True, VOLT[1])
    im = outlined(im, D[0]); p = im.load()
    if 3 <= frame <= 7:          # spray off the crest
        for i in range(round(7 * k)):
            a = rnd.uniform(-2.6, -.4); far = rnd.uniform(4, 10) * k; x, y = tip[0] - 5 * k + math.cos(a) * far, tip[1] - 6 * k * min(1, curl) + math.sin(a) * far * .7
            if 1 < x < side - 3 and 1 < y < side - 3 and not p[int(x), int(y)][3]: drop(p, size, x, y, (D[4], WHITE), i % 3 == 0 and k > .8)
    if frame == 6: star(p, size, tip[0] - 1, tip[1], 8.5 * k)
    if frame in (7, 8):          # where the crest comes down: a flash, foam and sparks
        hx, hy = cx + 26 * k, by - (13, 7)[frame - 7] * k
        for i in range(round(11 * k)):
            a = rnd.uniform(-2.7, -.3); far = rnd.uniform(5, 13) * k * (1, 1.3)[frame - 7]; x, y = hx + math.cos(a) * far, hy + math.sin(a) * far
            if 1 < x < side - 3 and 1 < y < side - 3: (spark(p, size, int(x), int(y), i % 2 == 0, VOLT[1]) if i % 3 == 0 else drop(p, size, x, y, (D[4], WHITE), i % 2 == 0))
        if frame == 7:
            star(p, size, hx, hy, 9.5 * k)
            for i in range(3): a = -1.6 + (i - 1) * .9; trace(p, size, jagged((hx, hy), (hx + math.cos(a) * 12 * k, hy + math.sin(a) * 10 * k), rnd, .3, 2), WHITE, VOLT[1])
    return im


@functools.lru_cache(None)
def churn(w, h, radius, seed):
    """What does not move in the churned water: for every pixel how far from the middle, where on the spiral, how much water lies
    there, how dark it is and where the foam breaks."""
    mx, my = w / 2, h / 2; out = []
    for y in range(h):
        for x in range(w):
            dx, dy = x + .5 - mx, (y + .5 - my) / FLAT; r = math.hypot(dx, dy)
            if r > radius * 1.04: out.append(None); continue
            a = math.atan2(dy, dx); lr = math.log(r + 4); u = r / radius
            much = .6 * soft(dx / 17 + 50, dy / 17 + 50, seed) + .4 * soft(dx / 7 + 9, dy / 7 + 9, seed + 1) + .3 - .58 * u ** 2.2
            turn = 7 * (a + 1.7 * lr) / TAU + 1.0 * (soft(dx / 24 + 5, dy / 24 + 5, seed + 2) - .5)
            out.append((r, turn, much, loopy(turn * 2, lr * 6, seed + 4, 14), soft(dx / 5.5, dy / 5.5, seed + 3), u))
    return out


def tide_web(frame, size=(176, 126), radius=85, seed=3):
    """The ground under the great waves: churned dark water, torn open, streaks of foam bend inwards like a maelstrom that does
    not close, currents fork across it. 0-3 it spreads from the middle, 4-7 the foam is drawn inwards (loop), 8-9 it runs dry."""
    w, h = size; field = churn(w, h, radius, seed); D = DEEP; im = Image.new("RGBA", size); p = im.load(); mx, my = w / 2, h / 2
    reach = (.3, .56, .82, 1.1)[frame] if frame < 4 else 9; phase = (frame - 4) / 4 if 4 <= frame < 8 else 0; dry = (0, .1, .22)[max(0, frame - 7)]
    for i, cell in enumerate(field):
        if not cell: continue
        r, turn, much, dark, torn, u = cell
        if u > reach: continue
        x, y = i % w, i // w; much -= dry; front = frame < 4 and u > reach - .1
        sp = frac(turn + phase); broad = .15 + .1 * u; colour = None
        if much > .49: colour = veil(D[0], 170) if dark < .36 else veil(D[1], 110 if dry else 170) if dark < .7 else veil(D[2], 110 if dry else 150)
        if much > .38 and u > .07 and torn > .3 and sp < broad * (1 - dry * 3): colour = WHITE if sp < broad * .42 and much > .4 else D[5] if sp < broad * .75 else veil(D[4], 170)
        if front and colour: colour = WHITE if torn > .45 else D[5]
        if colour: p[x, y] = colour
    tidy(im, 3); im = outlined(im, veil(D[0], 110 if dry else 170)); p = im.load(); rnd = random.Random(frame * 13 + 5)
    def wet(q): return 0 <= int(q[0]) < w and 0 <= int(q[1]) < h and p[int(q[0]), int(q[1])][3] > 0
    def branch(a, heading, long, depth):          # the current forks as it runs
        b = (a[0] + math.cos(heading) * long, a[1] + math.sin(heading) * long * FLAT)
        if math.hypot(b[0] - mx, (b[1] - my) / FLAT) > radius * min(1, reach) * .95: return
        trace(p, size, jagged(a, b, rnd, .3, 2), WHITE if depth == 0 else VOLT[2], VOLT[1] if depth < 2 else None, depth == 0)
        if depth < 3:
            for turn in (rnd.uniform(.5, 1), -rnd.uniform(.5, 1))[:2 if rnd.random() < .7 else 1]: branch(b, heading + turn, long * rnd.uniform(.62, .82), depth + 1)
        elif wet(b): spark(p, size, int(b[0]), int(b[1]), rnd.random() < .5, VOLT[1])
    for i in range((1, 2, 3, 3, 3, 3, 3, 3, 1, 0)[frame]):
        a = TAU * (i + rnd.random()) / 3; far = radius * rnd.uniform(.12, .3) * min(1, reach); branch((mx + math.cos(a) * far, my + math.sin(a) * far * FLAT), a + rnd.uniform(.5, 1.1), 19 * min(1, reach + .3), 0)
    for i in range(6 if frame > 1 else 2):
        a = TAU * rnd.random(); far = radius * rnd.uniform(.2, .9) * min(1, reach); q = (mx + math.cos(a) * far, my + math.sin(a) * far * FLAT)
        if wet(q): spark(p, size, int(q[0]), int(q[1]), False, VOLT[1])
    return im


def tide_hit(frame):
    """A crown of water splashes up around a flash."""
    side = 36; size = (side, side); m = side / 2; im = Image.new("RGBA", size); p = im.load(); D = DEEP; rnd = random.Random(frame + 9)
    high = (3, 10, 15, 11, 4)[frame]; rx = (5, 8, 11, 13, 15)[frame]; ry = rx * .36; y0 = m + 7; n = 160
    torn_ring(p, size, m, y0, rx + 1, 1.5, (D[2], D[4], WHITE), 3 + frame, .8 if frame < 4 else .62, 9, .36)
    for i in sorted(range(n), key=lambda i: math.sin(TAU * i / n)):
        a = TAU * i / n; near = math.sin(a) > 0; peak = abs(math.cos(a * 4.5 + .7)) ** 4; tall = high * (.3 + .7 * peak) * (.75 + .4 * noise(int((a * 4.5 + .7) / math.pi + .5), 2))
        if not near and peak < .3: continue
        for z in range(int(tall) + 1):
            f = z / max(1, tall); x = m + math.cos(a) * (rx + z * .32 * (1 + f)); tone = 2 if f < .3 else 3 if f < .6 else 4 if f < .85 or peak < .5 else 5
            if not near: tone = max(2, tone - 1)
            put(p, size, int(x), int(y0 + math.sin(a) * ry - z), WHITE if tone == 5 else D[tone + (tone < 4 and math.cos(a) < 0)], True)
    for i in range((0, 6, 9, 9, 6)[frame]):          # the drops at its points
        a = (i + .3) * TAU / 9; lift = (0, 12, 19, 20, 9)[frame] * (.7 + .5 * noise(i, 3)); x, y = m + math.cos(a) * (rx + lift * .45), y0 + math.sin(a) * ry - lift
        if 1 < x < side - 3 and 1 < y < side - 3: drop(p, size, x, y, (D[3], D[5]), i % 2 == 0 and frame < 4)
    im = outlined(im, D[0]); p = im.load(); core = (7.5, 6, 3.5, 0, 0)[frame]; fy = y0 - (2, 5, 8, 0, 0)[frame]
    for y in range(side if core else 0):          # the flash
        for x in range(side):
            dx, dy = abs(x + .5 - m), abs(y + .5 - fy); v = core - max(dx, dy) - min(dx, dy) * 2.2
            if v > 1.6: p[x, y] = WHITE
            elif v > .3: p[x, y] = VOLT[1]
            elif v > -.7 and not p[x, y][3]: p[x, y] = VOLT[0]
    for i in range((3, 4, 4, 3, 2)[frame]):          # the current jumps out of it
        a = -math.pi / 2 + (i - (1, 1.5, 1.5, 1, .5)[frame]) * 1.1 + rnd.uniform(-.3, .3); r0, r1 = ((3, 8), (4, 11), (5, 14), (9, 15), (12, 16))[frame]
        a0 = (m + math.cos(a) * r0, fy + math.sin(a) * r0 * .8); b0 = (m + math.cos(a) * r1, max(2, y0 - 6 + math.sin(a) * r1 * .8))
        trace(p, size, jagged(a0, b0, rnd, .34, 2), WHITE if frame < 3 else VOLT[2], VOLT[1] if frame < 4 else VOLT[0])
        if frame: spark(p, size, int(b0[0]), int(b0[1]), i % 2 == 0 and frame < 4, VOLT[1])
    return im


# Iceberg --------------------------------------------------------------------------------------------------------------------------
# Blocks from the back to the front: left, right, where its front edge stands, and how high its left, front, right and back corners are,
# where its back corner stands. Their tops are flat and tilted, that is what makes them massive.
BLOCKS = ((5, 25, 16, 27, 21, 23, 13, 34), (13, 45, 31, 52, 40, 34, 26, 61), (34, 52, 45, 20, 15, 24, 43, 30), (7, 25, 17, 12, 8, 9, 14, 16), (27, 44, 37, 8, 6, 10, 35, 13))
FACES = {1: BLOCK[1], 2: BLOCK[2], 3: BLOCK[3], 4: BLOCK[4], 5: BLOCK[5]}


def iceberg(frame, k=1.0):
    """Massive blocks of ice with a lit and a dark side. 0-3 it breaks out of the water, 4-7 it glitters, 8-9 it bursts."""
    w, h = round(56 * k), round(64 * k); size = (w, h); by = h - 1; B = BLOCK; rise = (.2, .5, .8, 1)[frame] if frame < 4 else 1; burst = max(0, frame - 7)
    d = Drawing(w, h); tones = [(n, 0, 0, n) for n in range(6)]
    for n, (xl, xr, xm, hl, hf, hr, xb, hb) in enumerate(BLOCKS):
        mid = ((xl + xr) / 2, hf * .5); out = (mid[0] - 28, 14 - mid[1]); scale = (1, .9, .5)[burst]; push = (0, .22, .62)[burst]
        def at(x, up, mid=mid, out=out, scale=scale, push=push, n=n):
            x = mid[0] + (x - mid[0]) * scale + out[0] * push; up = mid[1] + (up - mid[1]) * scale - out[1] * push * .5 + (0, 2, 6)[burst] + (0, 0, 5 * (n % 2))[burst]
            return (w / 2 + (x - 28) * k, by + (1 - rise) * 62 * k - up * k)
        tl, tf, tr, tb = (xl + 1.5, hl), (xm, hf), (xr - 1.5, hr), (xb, hb); cut = .5 + .1 * (n % 2)
        ml = (lerp(tl[0], xl, cut), hl * (1 - cut)); mm = (xm + 1, hf * (.9 - cut)); mr = (lerp(tr[0], xr, cut), hr * (1.1 - cut))
        for points, tone in (((tl, tf, mm, ml), 4), ((ml, mm, (xm, 0), (xl, 0)), 3), ((tf, tr, mr, mm), 2), ((mm, mr, (xr, 0), (xm, 0)), 1), ((tl, tb, tr, tf), 5),
                             ((tl, (lerp(tl[0], tb[0], .5), lerp(tl[1], tb[1], .5) - 1), (lerp(tf[0], tr[0], .5), lerp(tf[1], tr[1], .5)), tf), 4 if n != 1 else 5)):
            d.poly([at(*q) for q in points], tones[tone])
        d.path([at(*tl), at(*tf), at(*tr)], .9 * min(1, k * 1.3), tones[5])          # its edges catch the light
        d.path([at(*tf), at(*mm)], .9 * min(1, k * 1.3), tones[5 if burst else 4])
    raw = d.done(); r = raw.load(); im = Image.new("RGBA", size); p = im.load(); sweep = (frame - 4) * 26 * k - 4 if 4 <= frame < 8 else None
    for y in range(h):
        for x in range(w):
            tone = r[x, y][0] if r[x, y][3] else 0
            if not tone or (not burst and y > by - (noise(x, 3) < .45)): continue
            if tone == 3 and noise(x // 3, (y + x) // 2, 5) < .16: tone = 4          # veins in the ice
            elif tone == 1 and noise((x + y) // 2, y // 3, 6) < .2: tone = 2
            elif tone == 5 and noise(x // 3, (y * 2 + x) // 3, 7) < .14: tone = 4          # snow lies on its top
            elif tone == 2 and noise((x - y) // 3, y // 2, 8) < .12: tone = 3
            if sweep is not None and abs(x + y * .6 - sweep) < 2.6 * k: tone = min(5, tone + 1)
            if frame < 4 and noise(x, frame, 7) < .12 * (4 - frame) and noise(x, y // 4, frame) < .7: tone = min(5, tone + 2)          # water runs off it
            below = by - y - (4.5 + 2.5 * soft(x / 5, 2, 9)) * k          # under the water line it is deep blue
            snow = not burst and any(y - q >= 0 and r[x, y - q][3] and r[x, y - q][0] == 5 for q in (1, 2, 3)[:1 + int(2.4 * noise(x // 2, 13))])
            if tone == 5 and noise(x // 3, y // 2, 14) < .8: p[x, y] = WHITE          # snow lies on its top and hangs over its edges
            elif snow and tone != 5: p[x, y] = WHITE if tone > 2 else FACES[5]
            elif below < 0 and not burst and rise > .5: p[x, y] = (WHITE if noise(x // 2, 15) < .6 else SPOUT[4]) if below > -1 else DEEP[3 if tone > 3 else 2 if tone > 1 else 1]
            else: p[x, y] = FACES[tone]
    im = outlined(im, B[0]); p = im.load(); cx = w / 2; rnd = random.Random(frame + 11)
    if frame < 8:          # foam where it stands in the water
        rx = 22 * k * min(1, rise + .25) * (1 if frame < 4 else .94)
        for i in range(round(34 * k)):
            a = TAU * (i + rnd.random() * .5) / round(34 * k); x, y = cx + math.cos(a) * rx, by - 2.2 * k + math.sin(a) * 2.4 * k
            if math.sin(a) < -.35: continue
            put(p, size, int(x), int(y), WHITE if i % 3 else SPOUT[4], True); put(p, size, int(x) + 1, int(y), SPOUT[4] if i % 2 else WHITE, True); put(p, size, int(x), int(y) + 1, SPOUT[2], True)
    if frame < 5:          # the water it throws up
        rnd = random.Random(17)
        for i in range(round(20 * k)):
            x0 = cx + rnd.uniform(-20, 20) * k; vx = (x0 - cx) * .09 + rnd.uniform(-.6, .6); vy = rnd.uniform(9, 17) * k; t = frame + 1 + rnd.random() * .6; up = vy * t - 1.75 * k * t * t; x = x0 + vx * t
            if up < 1: continue
            for j in range(3 if frame < 2 else 2): put(p, size, int(x - vx * j * .3), int(by - up + j * (1 if vy - 3.5 * t > 0 else -1)), (WHITE, SPOUT[4], SPOUT[2])[j], True)
        for i in range(round(9 * k) if frame < 3 else 0):          # sheets of water at its sides
            x = cx + (i - 4) * 5.2 * k + rnd.uniform(-1, 1); high = rnd.uniform(5, 13) * k * (1.2 - .3 * frame)
            for j in range(int(high)): put(p, size, int(x + j * .12 * (i - 4)), by - 1 - j, veil(SPOUT[3], 170) if j < high * .6 else WHITE)
    if 4 <= frame < 8:
        for i in range(round(6 * k) + 1):
            x, y = int(rnd.uniform(.14, .86) * w), int(rnd.uniform(.08, .8) * h)
            if p[x, y][3] == 255 and p[x, y] != B[0]: spark(p, size, x, y, i % 2 == 0, B[5])
    if burst:
        for i in range(round(16 * k)):
            a = rnd.uniform(-math.pi, 0); far = rnd.uniform(8, 27) * k * (.7 + .3 * burst); x, y = int(cx + math.cos(a) * far), int(by - 20 * k + math.sin(a) * far * .9)
            if i % 2 or not (2 < x < w - 4 and 2 < y < h - 4) or any(p[x + q, y + r_][3] for q in (-1, 0, 1, 2) for r_ in (-1, 0, 1, 2)): spark(p, size, x, y, i % 3 == 0, B[4])
            else:          # chips of ice
                for q, r_, tone in ((0, 0, 5), (1, 0, 4), (0, 1, 3), (1, 1, 2), (2, 1, 0), (1, 2, 0), (-1, 0, 0), (0, -1, 0), (1, -1, 0), (2, 0, 0), (-1, 1, 0), (0, 2, 0)): put(p, size, x + q, y + r_, B[tone], tone > 0)
    return im


FLOE = ramp("0c2c5c 2c5c98 5a94cc a0ccee d8eefc ffffff")          # the floes: white and blue


@functools.lru_cache(None)
def floes(w, h, radius, seed):
    """Ice broken into uneven pieces: a few big floes and many slivers, every pixel belongs to the point nearest to it. Many points
    carry no ice, there the water is open. For each floe its place, whether it is big, and its pixels with how far they lie from
    its edge, and the pixels of the water."""
    rnd = random.Random(seed); mx, my = w / 2, h / 2; turn = rnd.random() * TAU
    sites = [(math.cos(turn + TAU * i / 4 + rnd.uniform(-.3, .3)) * radius * f, math.sin(turn + TAU * i / 4 + rnd.uniform(-.3, .3)) * radius * f, True) for i, f in enumerate((.44, .56, .4, .62))]; tries = 0
    while tries < 7000:
        tries += 1; a = TAU * rnd.random(); far = radius * math.sqrt(rnd.random()); x, y = math.cos(a) * far, math.sin(a) * far; least = rnd.choice((8, 10, 13, 17))
        if all(math.hypot(x - u, y - v) > (least + 30 if big else least) for u, v, big in sites): sites.append((x, y, False))
    ice = [big or (noise(i, seed, 4) < .8 - .25 * math.hypot(x, y) / radius and math.hypot(x, y) < radius * (.9 + .1 * noise(i, seed, 6))) for i, (x, y, big) in enumerate(sites)]
    cells = [[] for _ in sites]; water = []; mask = {}
    for py in range(h):
        for px in range(w):
            x, y = px + .5 - mx, (py + .5 - my) / FLAT; best = (1e9, -1); second = (1e9, -1)
            for i, (u, v, big) in enumerate(sites):
                dd = (x - u) ** 2 + (y - v) ** 2
                if dd < best[0]: second = best; best = (dd, i)
                elif dd < second[0]: second = (dd, i)
            i = best[1]; u, v, big = sites[i]; o = sites[second[1]]; far = math.hypot(u, v) / radius
            edge = (second[0] - best[0]) / (2 * math.hypot(o[0] - u, o[1] - v))          # how far from the border to the next piece
            cap = (34 if big else 8 + 6 * noise(i, seed, 7)) + 5 * soft(px / 5, py / 5, seed) - math.sqrt(best[0])
            gap = 1.4 + 3.4 * far * far + 1.5 * noise(i, seed, 5); chip = soft(px / 2.6 + 7, py / 2.6, seed + 1)
            inside = min(edge - gap, cap) - (2.4 * (chip - .6) if chip > .6 else 0)
            if big and abs(soft(px / 13 + i * 5, py / 9, seed + 3) - .5) < .022 + .02 * (inside < 5): inside = -9          # big ones are cracked through
            if ice[i] and inside > 0: cells[i].append((px, py, inside)); mask[px, py] = i
            elif math.hypot(x, y) < radius * (.84 + .14 * soft(px / 9, py / 9, seed + 2)): water.append((px, py, inside))
    return sites, cells, water, mask


def floe_web(frame, size=(176, 126), radius=86, seed=14):
    """Drifting floes on dark water. 0-3 the ice breaks from the middle outwards, 4-7 the floes drift and glint, 8-9 they melt."""
    w, h = size; sites, cells, water, mask = floes(w, h, radius, seed); B = FLOE; im = Image.new("RGBA", size); p = im.load()
    reach = (.3, .56, .82, 1.1)[frame] if frame < 4 else 9; before = (0, .3, .56, .82)[frame] if frame < 4 else 9; melt = (0, 2, 3.8)[max(0, frame - 7)]; beat = frame - 4 if 4 <= frame < 8 else None
    mx, my = w / 2, h / 2
    for px, py, inside in water:
        if math.hypot(px + .5 - mx, (py + .5 - my) / FLAT) > radius * reach or melt > 3: continue
        glint = noise(px // 3, py, 14 + (frame if beat is not None else 0)); swell = soft(px / 11 + 4, py / 3 + (beat or 0) * .5, 16)
        p[px, py] = veil(B[2], 170) if glint < .04 and not melt else veil(B[1] if swell > .66 else DEEP[1] if swell > .4 else B[0], 110 if melt else 170)
    for i in sorted(range(len(sites)), key=lambda i: sites[i][1]):
        u, v, big = sites[i]; far = math.hypot(u, v) / radius
        if far > reach or not cells[i]: continue
        swing = (.5 if big else 1 + 1.4 * far); turn = TAU * (beat / 4 + noise(i, 2)) if beat is not None else 0
        ox, oy = (round(swing * math.cos(turn) + u / radius * 1.5 * (not big)), round(swing * .7 * math.sin(turn))) if beat is not None else (0, 0)
        fresh = far > before; shine = beat is not None and (i + beat) % 4 == 0; own = {(x, y) for x, y, e in cells[i] if e > melt}
        for x, y, e in cells[i]:
            if e <= melt: continue
            e -= melt; lit = (x - 1, y) not in own or (x, y - 1) not in own; low = (x + 1, y) not in own or (x, y + 1) not in own
            if fresh: colour = WHITE if lit or e < 2 or noise(x // 2, y // 2, 21 + i) < .5 else B[4]
            elif lit: colour = WHITE
            elif low: colour = B[3]
            elif e < 2.2: colour = B[4]
            elif soft(x / 5 + i * 3, y / 3.5, 22) > (.44 if shine else .56): colour = WHITE if soft(x / 2.5, y / 2, 24) > .35 else B[4]          # snow lies on it
            else: colour = veil(B[4], 170) if soft(x / 7, y / 3 + i, 23) < .62 else veil(B[3], 170)
            if melt and colour[3] == 255 and not lit and not low: colour = veil(colour, 170)
            if 0 <= x + ox < w and 0 <= y + oy < h: p[x + ox, y + oy] = colour
        for x, y in own:          # its side: ice below the water line
            for j, colour in ((1, B[2]), (2, B[1])) if not melt else ((1, veil(B[1], 170)),):
                if (x, y + j) not in own and (x, y + 1) not in own and 0 <= x + ox < w and 0 <= y + j + oy < h and mask.get((x, y + j), i) == i: p[x + ox, y + j + oy] = colour
        if shine and len(own) > 40:
            x, y, _ = cells[i][int(noise(i, beat, 5) * len(cells[i]))]; spark(p, size, x + ox, y + oy, True, B[4])
    return im if frame >= 8 else tidy(im, 3)


def ice_mist(frame):
    """Cold mist that creeps over the ground and thins out."""
    w, h = 30, 18; size = (w, h); im = Image.new("RGBA", size); p = im.load(); grow = (.5, .78, 1, 1.12, 1.2)[frame]; least = (.36, .3, .34, .46, .6)[frame]
    for y in range(h):
        for x in range(w):
            dx, dy = (x + .5 - w / 2) / (13.5 * grow), (y + .5 - h * .56) / (7.5 * grow); r = dx * dx + dy * dy
            if r > 1: continue
            v = (1 - r) * (.45 + .9 * (soft(x / 4.5 + frame * .6, y / 3 - frame * .3, 4) * .7 + soft(x / 2 + 9, y / 1.6 + frame * .5, 5) * .3))
            if v > least + .26: p[x, y] = veil(BERG[5], 255 if frame < 2 and v > least + .36 else 170)
            elif v > least + .1: p[x, y] = veil(BERG[4], 170 if frame < 4 else 110)
            elif v > least: p[x, y] = veil(BERG[3], 110)
    tidy(im, 3); im = outlined(im, veil(BERG[1], 110)); p = im.load(); rnd = random.Random(frame + 2)
    for i in range((2, 3, 3, 2, 2)[frame]): spark(p, size, int(w / 2 + rnd.uniform(-10, 10) * grow), int(h * .5 + rnd.uniform(-5, 3)), i == 0 and frame < 4, BERG[4])
    return im


# Typhoon --------------------------------------------------------------------------------------------------------------------------
def waterspout(frame, k=1.0):
    """A column of water that twists: bands wind around it like a screw, between them one sees through it. Eight pictures loop."""
    w, h = round(44 * k), round(72 * k); size = (w, h); by = h - 2; top = 5 * k; high = by - top; S = SPOUT; im = Image.new("RGBA", size); p = im.load(); turn = frame / 8
    def middle(t): return w / 2 + (1 + 3.2 * t) * k * math.sin(TAU * (t * 1.25 - turn))
    def wide(t): return (2.6 + 3.4 * t + 10.5 * t ** 2.3) * k
    for y in range(int(top), by + 1):
        t = (by - y) / high; r = wide(t); mx = middle(t)
        for x in range(w):
            s = (x + .5 - mx) / r
            if abs(s) > 1: continue
            a = math.asin(s); g = frac(t * 6.5 - a / math.pi * 1.15 - turn + .3 * (soft(a * 2 + 9, t * 11, 3) - .5)); open_ = .8 - .34 * clamp((t - .45) / .55) - .1 * soft(x / 3, y / 5, 6)
            torn = t > .86 and soft(x / 2.2, y / 3 + turn * 0, 8) > .5 + (1 - t) * 3
            if g > open_ or torn:
                if t < .2 or (abs(s) > .82 and t < .7): p[x, y] = S[1]
                continue
            colour = WHITE if g < .13 else S[4] if g < .3 else S[3] if g < .52 else S[2]
            if abs(s) > .8 and colour != WHITE: colour = S[2] if colour == S[3] else S[3] if colour == S[4] else S[1]          # it is round
            p[x, y] = colour
    tidy(im, 3)
    for ring, (t, rx, ry, count) in enumerate(((0, 9.5, 3, 9), (.05, 5.5, 1.8, 5), (.93, 19, 4.2, 8), (.72, 14.5, 3.4, 5))):          # spray that circles it
        for i in range(count):
            a = TAU * (i + turn) / count * (1 if ring % 2 == 0 else -1) + ring; x = middle(t) + math.cos(a) * rx * k; hop = abs(math.sin(a * 1.5 + ring)) * (3 if t < .5 else 2) * k
            y = by - t * high + math.sin(a) * ry * k - hop - (1 if t < .5 else 0)
            if 1 < x < w - 3 and 1 < y < h - 2: drop(p, size, x, y, (S[3], WHITE), k > .7 and (i + ring) % 2 == 0)
    for i in range(round(11 * k)):          # foam at its foot
        a = TAU * i / round(11 * k) + turn * TAU / round(11 * k) * 0; x = middle(0) + math.cos(a + i) * 5.5 * k * noise(i, 4); y = by - noise(i, frame // 2, 9) * 2.4
        put(p, size, int(x), int(y), WHITE, True); put(p, size, int(x) + 1, int(y), S[4], True)
    return outlined(im, S[0])


@functools.lru_cache(None)
def storm_field(w, h, radius, seed):
    """What does not turn: for every pixel how far from the eye, its angle along the spiral and how much cloud lies there."""
    mx, my = w / 2, h / 2; k = radius / 100; out = []
    for y in range(h):
        for x in range(w):
            dx, dy = x + .5 - mx, (y + .5 - my) / FLAT; r = math.hypot(dx, dy) / k; a = math.atan2(dy, dx)
            if r < 1: out.append(None); continue
            lr = math.log(r / 10); arm = math.sin(2 * (a - 1.75 * lr) + 1.2); still = soft(dx / k / 26 + 40, dy / k / 26 + 40, seed)
            base = .5 + .3 * arm + .55 * (still - .5) + .55 * math.exp(-((r - 19) / 6.5) ** 2) - 1.05 * clamp((r - 60) / 44) - 1.5 * clamp((14 + 3 * still - r) / 5)
            out.append((r, (a - 1.75 * lr) / TAU, lr, base, a))
    return out


def typhoon_web(frame, size=(208, 150), radius=113, seed=5):
    """A spiral of clouds and rain around a calm open eye. The clouds run along its arms, eight pictures loop."""
    w, h = size; field = storm_field(w, h, radius, seed); C = CLOUD; shift = frame / 8; k = radius / 100
    dens = [-1.0] * (w * h); rain = [0.0] * (w * h)
    for i, cell in enumerate(field):
        if not cell: continue
        r, q, lr, base, a = cell
        if base < -.2: continue
        tex = loopy(q * 48 + 6 * shift, lr * 8, seed + 1, 6) * .65 + loopy(q * 96 + 12 * shift, lr * 17, seed + 2, 12) * .35
        dens[i] = base + .62 * (tex - .5); rain[i] = tex
    im = Image.new("RGBA", size); p = im.load()
    for y in range(1, h - 1):
        for x in range(1, w - 1):
            i = y * w + x; v = dens[i]
            if v < 0: continue
            r, q, lr, base, a = field[i]
            if v > .56:
                tone = 4 if v > .98 else 3 if v > .8 else 2 if v > .66 else 1
                if dens[i - w - 1] < v - .045: tone = min(4, tone + 1)          # light from the upper left
                elif dens[i + w + 1] < v - .045: tone = max(1, tone - 1)
                if dens[i + w] <= .56 or dens[i + 1] <= .56: tone = 1
                p[x, y] = C[tone]
            elif v > .2 and r < 90:          # rain between the arms
                line = frac(lr * 9.5 + a / TAU * 3 - shift)
                if line < .4 and rain[i] > .36: p[x, y] = veil(SPOUT[4], 170) if line < .1 and v > .36 else veil(SPOUT[2], 170) if v > .36 else veil(SPOUT[1], 150)
            if p[x, y][3] == 0 and v > .5: p[x, y] = veil(C[0], 170)          # their shadow
    for i in range(round(16 * k) if k > .5 else 0):          # gulls of light: glints on the eye wall
        a = TAU * (i / 16 + shift / 16) + i; r = (15 + 5 * noise(i, 3)) * k; x, y = int(w / 2 + math.cos(a) * r), int(h / 2 + math.sin(a) * r * FLAT)
        if p[x, y][3] == 255 and (i + frame) % 3 == 0: spark(p, size, x, y, False, C[4])
    return tidy(im, 3)


def spray(frame):
    """Drops that fly up and fall."""
    w, h = 20, 16; size = (w, h); im = Image.new("RGBA", size); p = im.load(); rnd = random.Random(6); t = frame + .6
    for i in range(10):
        a = -math.pi / 2 + rnd.uniform(-1.05, 1.05); v = rnd.uniform(2.6, 4.4); x = w / 2 + math.cos(a) * v * t * .8; y = h - 4 + math.sin(a) * v * t + .42 * t * t
        if frame == 4 and i % 2: continue
        if 1 <= x < w - 2 and 1 <= y < h - 2: drop(p, size, x, y, (SPOUT[3], WHITE) if i % 3 else (SPOUT[4], WHITE), frame < 3 and i % 2 == 0)
    if frame < 2:
        for i in range(-3 + frame, 4 - frame): put(p, size, w // 2 + i, h - 3, WHITE if i % 2 else SPOUT[4], True); put(p, size, w // 2 + i, h - 2, SPOUT[3], True)
    return outlined(im, SPOUT[0])


# Sea Serpent ----------------------------------------------------------------------------------------------------------------------
def skin(p, spine):
    """Its skin along x: a violet back, turquoise scales, a pale belly. spine: (x, half its width). What repeats does so every
    5.5 pixels, so that pieces which lie 11 pixels apart join."""
    edges = (-1, -.6, -.2, .24, .62, 1)
    def half(x): return next((lerp(h0, h1, (x - x0) / (x1 - x0)) for (x0, h0), (x1, h1) in zip(spine, spine[1:]) if min(x0, x1) <= x <= max(x0, x1)), 0)
    for i, (a, b) in enumerate(zip(edges, edges[1:])):
        light = p.lit(0, (a + b) / 2); tone = max(1, min(3, round(2.1 + 1.5 * light)))
        colour = VIO[max(1, min(3, round(1.9 + 1.4 * light)))] if i == 0 else BELLY[max(1, min(3, round(1.9 + 1.5 * light)))] if i > 3 else TURQ[tone]
        p.poly([(x, h * a) for x, h in spine] + [(x, h * b) for x, h in reversed(spine)], colour)
        for n in range(-7, 8):
            x = n * 5.5 + (2.75 if i % 2 else 0); hh = half(x)
            if hh < 3.2: continue
            if i == 4: p.path([(x, hh * .46), (x, hh)], 1, BELLY[1])
            elif i in (1, 2, 3): p.ribbon([(x + .7, hh * a + .3), (x + 2.1, hh * (a + b) / 2), (x + .7, hh * b - .3)], [1, 1.3, 1], TURQ[min(5, tone + 1)])
            elif i == 0 and n % 2 == 0: p.ribbon([(x - 1.6, hh * (a + b) / 2 + .2), (x + 1.6, hh * (a + b) / 2 + .2)], [1.1, 1.1], VIO[4])
    return p


def fan(p, root, tips, scale=1.0):
    """A fin: skin between rays that end in points of light."""
    tips = [(root[0] + (x - root[0]) * scale, root[1] + (y - root[1]) * scale) for x, y in tips]; edge = [root]
    for i, t in enumerate(tips):
        edge.append(t)
        if i + 1 < len(tips): m = ((t[0] + tips[i + 1][0]) / 2, (t[1] + tips[i + 1][1]) / 2); edge.append((lerp(m[0], root[0], .2), lerp(m[1], root[1], .2)))
    p.poly(edge, VIO[2]); p.poly([(lerp(root[0], x, .56), lerp(root[1], y, .56)) for x, y in edge], VIO[1])
    for a, b in zip(edge[1:], edge[2:]): p.path([a, b], .8, VIO[3])
    for t in tips: p.ribbon([root, ((root[0] + t[0]) / 2, (root[1] + t[1]) / 2), t], [1.5, 1.1, .7], TURQ[3]); p.dot(*t, .7, TURQ[5])
    return p


def serpent_body(direction, dirs=16):
    """One piece of it with the sail on its back. Its ends are open: the next piece lies eleven pixels behind it."""
    a = TAU * direction / dirs; back = fan(Part(26, a), (2.5, -4.6), [(5.2, -8.2), (.5, -11.6), (-4.4, -10.8), (-8.2, -6.4)]).done(VIO[0])
    return over(back, skin(Part(26, a), [(-15, 6), (15, 6)]).done(TURQ[0], lambda x, y: x * x + y * y < 10 ** 2))


def serpent_tail(direction, dirs=16):
    """It narrows into a fluke."""
    a = TAU * direction / dirs; back = fan(fan(Part(30, a), (-4.5, 0), [(-10.5, -9.2), (-14.2, -5.4), (-12.2, 0), (-14.2, 5.4), (-10.5, 9.2)]), (7, -4.2), [(8.6, -7.8), (4.2, -10), (.5, -8), (-1.5, -3.6)]).done(VIO[0])
    return over(back, skin(Part(30, a), [(14, 6), (6, 5.6), (-1, 3.6), (-6.5, 1.7)]).done(TURQ[0], lambda x, y: x < 2 or x * x + y * y < 10 ** 2))


def serpent(direction, frame, dirs=16):
    """Its head from the side with a crest of fins, light in its eye. Its neck is open where the first piece of the body joins."""
    a = TAU * direction / dirs; T, V = TURQ, VIO; sway = frame * 1.5; turn = .1 + .26 * frame
    neck = skin(Part(44, a), [(-24, 6), (0, 6)]).done(T[0], lambda x, y: x > -13)
    def jaw(x, y): x -= 4; y -= 3; return (4 + x * math.cos(turn) - y * math.sin(turn), 3 + x * math.sin(turn) + y * math.cos(turn))
    crest = fan(Part(44, a), (1, -5.5), [(5, -14.5 + sway * .3), (-1.5, -18 + sway * .5), (-8, -17 + sway), (-13.5, -13 + sway), (-15.5, -7.5 + sway * .6)]).done(V[0])
    p = Part(44, a)
    low = [jaw(2, 4.4), jaw(10, 4.9), jaw(18, 4.2)]
    p.poly([(4, 1), (19, 1.4), jaw(18, 3.6), jaw(5, 3.6)], (70, 16, 96, 255)).ribbon([jaw(6, 3.2), jaw(12, 2.6), jaw(16.5, 2.9)], [1.4, 2, 1], V[3])
    p.ribbon(low, [6.4, 5.4, 3.8], T[0]).ribbon(low, [4.4, 3.4, 1.8], BELLY[2]).ribbon([jaw(3, 3.6), jaw(10, 3.9), jaw(17.4, 3.4)], [1.3, 1.3, .9], BELLY[3])
    barb = [jaw(15, 6), jaw(13, 9.5), jaw(8.5, 11.5), jaw(4, 11 + sway)]
    p.ribbon(barb, [3, 2.8, 2.4, 1.8], T[0]).ribbon(barb, [1.3, 1.2, 1, .5], V[3])
    # the skull and the snout
    p.dot(3, -1.5, 7.9, T[0]).ribbon([(3, -1.5), (11, -1.1), (20, .1)], [15, 10.4, 6.4], T[0])
    p.dot(3, -1.5, 6.9, T[1]).ribbon([(3, -1.5), (11, -1.1), (20, .1)], [13, 8.4, 4.4], T[1])
    p.dot(2.8, -2, 6.3, T[2]).ribbon([(3, -2), (11, -1.7), (19.6, -.5)], [11.6, 7, 3.4], T[2])
    p.dot(2.4, -2.9, 5.2, T[3]).ribbon([(3, -3), (11, -2.6), (19, -1.5)], [8.4, 4.6, 2], T[3])
    for x, y in ((0.5, .8), (-2.2, -2.2), (3.8, 1.4), (14.4, -.2)): p.ribbon([(x - .6, y - 1.1), (x + .5, y), (x - .6, y + 1.1)], [.8, 1, .8], T[4] if x < 10 else T[2])
    plate = [(-3, -7.4), (4, -8), (11, -5.6), (17, -3.4), (20.6, -1.6)]
    p.ribbon(plate, [4.2, 4, 3, 2.2, 1.6], V[0]).ribbon(plate, [2.4, 2.2, 1.5, 1, .7], V[2]).ribbon([(-2, -7.9), (4, -8.5), (9.5, -6.9)], [.9, .9, .6], V[4])
    p.dot(20.6, -.6, .7, T[0])
    for x in (18.2, 14.4, 10.6): p.poly([(x - 1.4, 1.5), (x + 1.4, 1.5), (x - .3, 4.9 if x > 17 else 4)], WHITE)
    p.poly([jaw(15.6, 2.8), jaw(17.6, 2.8), jaw(16.9, -.2)], WHITE)
    p.ribbon([(5, 2.6), (12, 2.4), (17, 2.5)], [1.1, 1.1, 1.1], T[0])
    # the fin on its cheek, its eye
    fan(p, (-1.5, 1.5), [(-8.5, -2.5 + sway * .4), (-12, 2.5 + sway * .6), (-10, 7.5 + sway * .4), (-5, 9.6)], .92)
    p.ribbon([(10.4, -3.1), (6.5, -4.7), (3 - frame, -5.1)], [1.6, 1, .5], EYE)          # the light it trails
    p.oval(10.8, -2.5, 3.1, 2.5, T[0]).oval(10.8, -2.5, 2.3, 1.7, EYE).dot(11.2, -2.6, 1.15, WHITE)
    return over(crest, neck, p.done(T[0]))


def whirl_web(frame):
    """A whirlpool on the ground: 0-2 it opens, 3-5 it turns, 6-8 it closes."""
    w, h = 88, 64; size = (w, h); mx, my = w / 2, h / 2; open_ = (.34, .68, 1, 1, 1, 1, .8, .54, .3)[frame]; radius = 41 * open_; spin = frame * .21; W = POOL
    im = Image.new("RGBA", size); p = im.load(); last = frame == 8
    for y in range(h):
        for x in range(w):
            dx, dy = x + .5 - mx, (y + .5 - my) / FLAT; r = math.hypot(dx, dy); a = math.atan2(dy, dx); u = r / radius
            if u > 1 + .1 * (soft(a * 3 + 20, frame, 4) - .5): continue
            if r < 5.2 * open_: p[x, y] = W[0] if r > 2.2 * open_ or last else (8, 4, 40, 255); continue
            g = frac(3 * a / TAU + 1.5 * math.log(r + 1.5) - spin + .16 * (soft(x / 5, y / 5, 7) - .5)); thin = clamp((u - .62) / .38)
            if g > .86 - .62 * thin:
                if u < .5: p[x, y] = veil(W[0], 170)
                continue
            deep = 1 if u < .3 else 0
            tone = 4 if g < .13 else 3 if g < .34 else 2 if g < .6 else 1
            if .43 < g < .5 and soft(x / 3, y / 3, 9 + frame) > .42: tone = 3          # threads of foam
            if tone == 3 and soft(x / 2.5 + 5, y / 2.5, 11) > .74: tone = 2
            if tone == 4 and (u > .8 or last): tone = 3
            tone = max(0 if g > .6 else 1, tone - deep)
            p[x, y] = (WHITE if u > .16 else W[4]) if tone == 4 else veil(W[1], 170) if tone == 1 and u > .5 else W[tone]
    tidy(im, 3); rnd = random.Random(frame + 4)
    for i in range((3, 6, 8, 7, 7, 7, 5, 3, 0)[frame]):          # foam that it throws out
        a = TAU * (i / 8 + frame * .09) + i; r = radius * rnd.uniform(.7, 1.02); x, y = mx + math.cos(a) * r, my + math.sin(a) * r * FLAT
        if 2 < x < w - 3 and 2 < y < h - 3: drop(p, size, x, y - 1, (W[3], WHITE), i % 2 == 0)
    return outlined(im, veil(W[0], 170 if not last else 110))


def water_crown(frame):
    """Where it breaks through the water: a crown of water rises and falls."""
    w, h = 48, 40; size = (w, h); cx, by = w / 2, h - 2; W = POOL; high = (7, 19, 27, 25, 13, 4)[frame]; rx = (8, 13, 17, 20, 22, 23)[frame]; ry = rx * .3; y0 = by - ry
    im = Image.new("RGBA", size); p = im.load(); n = 220
    torn_ring(p, size, cx, y0, rx + 1.5, 1.6 if frame < 5 else 2, (W[1], W[3], WHITE), 3 + frame, .72 if frame < 5 else .8, 9, .3)
    if frame == 5: torn_ring(p, size, cx, y0, rx * .55, 1.3, (W[1], W[2], W[4]), 5, .7, 7, .3)
    for i in sorted(range(n), key=lambda i: math.sin(TAU * i / n)):
        a = TAU * i / n; near = math.sin(a) > 0; peak = abs(math.cos(a * 5 + .4)) ** 5; which = int((a * 5 + .4) / math.pi + .5); tall = high * (.3 + .7 * peak) * (.78 + .34 * noise(which, 2))
        if not high or (not near and peak < .22): continue
        bx, yy = cx + math.cos(a) * rx, y0 + math.sin(a) * ry
        for z in range(int(tall) + 1):
            f = z / max(1, tall); x = bx + math.cos(a) * z * .3 * (1 + f); tone = 2 if f < .3 else 3 if f < .62 else 4 if f < .86 or peak < .5 else 5
            if not near: tone = max(2, tone - 1)
            elif math.cos(a) > .2 and tone < 5: tone -= 1          # the light comes from the left
            put(p, size, int(x), int(yy - z), WHITE if tone == 5 else W[tone], True)
    rnd = random.Random(3)
    for i in range(10 if frame else 0):          # the drops at its points
        a = (i + .42) * math.pi / 5 - .08; lift = (0, 21, 33, 37, 31, 14)[frame] * (.8 + .34 * noise(i, 2)) + rnd.uniform(0, 3); out = rx + lift * .42
        x, y = cx + math.cos(a) * out, y0 + math.sin(a) * ry - lift
        if frame == 5: y = y0 + math.sin(a) * ry * 1.6 - rnd.uniform(0, 3)
        if 1 < x < w - 3 and 1 < y < h - 2 and (frame > 1 or i % 2): drop(p, size, x, y, (W[3], WHITE), i % 2 == 0 and frame < 5)
    return outlined(im, W[0])


def pictures():
    """name: (cells, directions, pictures per second, loops, varied)"""
    return {
        "storm_wave": ([storm_wave(i) for i in range(11)], 1, 13), "tide_web": ([tide_web(i) for i in range(10)], 1, 12), "tide_hit": ([tide_hit(i) for i in range(5)], 1, 15),
        "iceberg": ([iceberg(i) for i in range(10)], 1, 13), "floe_web": ([floe_web(i) for i in range(10)], 1, 11), "ice_mist": ([ice_mist(i) for i in range(5)], 1, 9),
        "waterspout": ([waterspout(i) for i in range(8)], 1, 14, True), "typhoon_web": ([typhoon_web(i) for i in range(8)], 1, 12, True), "spray": ([spray(i) for i in range(5)], 1, 13),
        "serpent": ([serpent(d, i) for d in range(16) for i in range(2)], 16, 8, True), "serpent_body": ([serpent_body(d) for d in range(16)], 16, 1), "serpent_tail": ([serpent_tail(d) for d in range(16)], 16, 1),
        "whirl_web": ([whirl_web(i) for i in range(9)], 1, 12), "water_crown": ([water_crown(i) for i in range(6)], 1, 14),
    }


def cropped(im): return im.crop(im.getbbox())


def icons():
    """For cards and lists, at most 48 pixels wide and high."""
    solid = [*range(256)] * 3 + [255 if a else 0 for a in range(256)]
    return {"ELECTRIC+WATER": cropped(storm_wave(4, .6)).point(solid), "ICE+WATER": cropped(iceberg(5, .72)).point(solid), "FLYING+WATER": cropped(typhoon_web(0, (48, 36), 34, 5)).point(solid), "DRAGON+WATER": cropped(serpent(0, 0))}
