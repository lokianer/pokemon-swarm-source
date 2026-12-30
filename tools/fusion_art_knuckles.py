"""More pictures of fused attacks for fusion_art.py: the lightning fist, the bramble fist, the rock breaker and the iron fist.

All of them are drawn by this file, nothing comes from the games. Hands are the limbs of fusion_art_fists.py, filled with what each
one is made of: lightning that forks, brambles that are braided, sandstone in layers, riveted steel. The grounds are fields worked
out once: burn marks that branch like lightning, ropes of roots, slabs lifted along faults, iron sand along the lines of a magnet."""
import functools, math, pathlib, random, sys
from PIL import Image

sys.dont_write_bytecode = True
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from fusion_art import lerp, noise, outlined, ramp, smooth
from fusion_art_tree import Field, Wood, colonise, put, relaxed, spark, tidy
from fusion_art_spirits import soft, veil
from fusion_art_glow import around, clamp, loopy
from fusion_art_fists import EARTH, FLAT, Shape, blank, clod, cropped, fist_parts, frac, placed, stage

TAU = math.tau
NONE = (0, 0, 0, 0)
WHITE = (255, 255, 255, 255)
# From the line around it to the light.
BOLT = ramp("7a3200 c87000 f4b000 ffdc30 fff48c ffffff")
CHAR = ramp("1c120e 34221a 54382a 7a5840")
BARK = ramp("24140c 4c2c14 7a4a20 a8743a d0a460 f0d898")
LEAF = ramp("123c16 1f6a22 3c9a2c 78c83c b8ec6c")
THORN = ramp("6a0c1c c0203a ff5a5a ffc0b0")
PETAL = ramp("a03070 f078b0 ffc4e0 fff4fa")
MOSS = ramp("1a3414 2c5420 44782c 66a03a 92c450")
SOIL = ramp("1c120c 36241a 52382a 705040")
SAND = ramp("3a160e 7a2c1a b04a26 d87c3a f0b060 ffe0a0")          # red sandstone to ochre
OCHRE = ramp("4a2a10 8a5a22 c08c3c e4b860 f8e098")
FIST = ramp("4a2a10 8a5a22 c08c3c e4b860 f8e098 fff4c8")
ROPE = ramp("3c2a14 8a6a3a c8a868 f0dca8")
STEEL = ramp("10162c 28344e 4a5c7c 7a90b0 b4c6dc eef6ff")
BRASS = ramp("5a3004 a86c10 e8b02c ffe888")
JET = ramp("0c2a9a 1c6cf0 58c0ff c0f0ff ffffff")
IRON = ramp("0a1024 1a2440 303e60 566a8c 8a9cba c8d6ec")
SLAB = ramp("2e1c18 5a3a30 7e5e4e 9c8068 b8a286 d8c8a8")          # greyer rock of the ground
TURQ = ramp("0a4a50 18b0a8 58f0e0 d0fff8")


def ease(v): v = clamp(v); return v * v * (3 - 2 * v)


def zigzag(a, b, rough, rng, depth=4):
    """A line from a to b that jumps sideways, as lightning does."""
    points = [a, b]
    for _ in range(depth):
        out = [points[0]]
        for p, q in zip(points, points[1:]):
            l = math.dist(p, q) or 1; off = rng.uniform(-1, 1) * rough * l; u = rng.uniform(.35, .65)
            out += [(lerp(p[0], q[0], u) - (q[1] - p[1]) / l * off, lerp(p[1], q[1], u) + (q[0] - p[0]) / l * off), q]
        points = out
    return points


def bolt(f, a, b, thick, rng, rough=.24, forks=2, depth=4, t=0.0):
    """Lightning into a Field: it thins out to its end and throws off forks."""
    points = zigzag(a, b, rough, rng, depth); n = len(points) - 1
    for i in range(n): f.line(points[i], points[i + 1], lerp(thick, thick * .45, i / n), lerp(thick, thick * .45, (i + 1) / n), t, t)
    for _ in range(forks):
        i = rng.randrange(1, max(2, n - 1)); p = points[i]; a2 = math.atan2(b[1] - a[1], b[0] - a[0]) + rng.choice((-1, 1)) * rng.uniform(.4, .9); long = math.dist(a, b) * rng.uniform(.2, .4)
        bolt(f, p, (p[0] + math.cos(a2) * long, p[1] + math.sin(a2) * long), max(.45, thick * .45), rng, rough, 0, max(2, depth - 2), t)
    return points


def lit(im, f, tones=BOLT, top=None):
    """Paints what a Field holds as light: a white core, its colour, a dark line of that colour around it."""
    p = im.load(); w, h = im.size
    for y in range(h if top is None else min(h, top)):
        for x in range(w):
            i = y * w + x; d = f.d[i]
            if d > 1: continue
            if d > 0:
                if not p[x, y][3]: p[x, y] = tones[0] if f.r[i] > .7 else tones[1]
            else: p[x, y] = tones[5] if d <= -.95 else tones[4] if d <= -.3 or f.r[i] < .62 else tones[3]
    return im


# ELECTRIC + FIGHTING: the lightning fist ---------------------------------------------------------------------------------------------
def bolt_tone(sh, i, frame):
    e = sh.edge(i)
    if e: return BOLT[2 - e]
    w = sh.w; x, y = i % w, i // w; q = -sh.d[i] / (sh.r[i] or 1); light = sh.light(i)
    vein = abs(loopy(x / 5 + frame * 1.7, y / 5, 3 + frame % 2, 0, 0) - .5) < .045         # lightning runs through it
    if vein and q > .2: return BOLT[5]
    return BOLT[max(2, min(5, 3 + (q > .34) + (q > .62) + (light > .3) - (light < -.3) - (sh.g[i] > 0 and q < .5)))]


def bolt_fist(frame, k=1.0, size=(72, 112)):
    """A fist of lightning that falls knuckles first. Its forearm is a sheaf of bolts that frays towards the sky."""
    w, h = round(size[0] * k), round(size[1] * k); im, p = blank(w, h); rng = random.Random(40 + frame); at = (w / 2 + (frame % 2 - .5) * k, 83 * k)
    f = Field(w, h); top = 4 * k
    for y in range(int(top), int(at[1] - 14 * k)):          # the light the forearm is wrapped in
        u = (at[1] - 14 * k - y) / (at[1] - 14 * k - top); half = (11.5 - 4 * u) * k * (1 - u ** 3)
        for x in range(w):
            v = 1 - abs(x + .5 - w / 2 - math.sin(y / (9 * k) + frame * 1.6) * 2 * k * u) / max(.1, half) - (.25 + .75 * u) * loopy(x / (3 * k), y / (6 * k) + frame * 2.5, 5, 0, 8)
            if v > 0: p[x, y] = veil(BOLT[3 if v > .3 else 2], 150 if v > .3 else 110)
    for j, (x0, x1, thick) in enumerate(((-9, -12, 2.2), (0, 2, 2.8), (9, 11, 2.2), (-5, 7, 1.3), (5, -7, 1.3))):       # the forearm
        end = (w / 2 + (x1 + rng.uniform(-3, 3)) * k, top + rng.uniform(0, 10) * k + (20 * k if j > 2 else 0))
        bolt(f, (at[0] + x0 * k, at[1] - 17 * k), end, thick * max(k, .6), rng, .3, 2 if k > .7 else 1, 3)
    for j in range(4 if k > .7 else 0):          # arcs that the knuckles leave behind
        side = j % 2 * 2 - 1; start = (at[0] + side * 21 * k, at[1] + (-10 + 12 * (j // 2)) * k); a = -TAU / 4 + side * rng.uniform(.25, .7); far = rng.uniform(10, 17) * k
        bolt(f, start, (clamp(start[0] + math.cos(a) * far, 2, w - 2), start[1] + math.sin(a) * far), .75, rng, .34, 1, 3)
    lit(im, f)
    sh = Shape(w, h)
    for a, b, ra, rb, g in placed(fist_parts()[1:], at, TAU / 4, 1.72 * k, 1): sh.limb(a, b, ra, rb, g)
    for y in range(h):
        for x in range(w):
            i = y * w + x
            if sh.g[i] >= 0: p[x, y] = bolt_tone(sh, i, frame)
    return tidy(im, 3)


def bolt_slam(frame, size=(104, 96)):
    """Where it lands: the fist stands in the ground, a crown of lightning bursts out of it to all sides, then it breaks up into arcs."""
    w, h = size; im, p = blank(w, h); ground = h - 2; rng = random.Random(70 + frame); mx = w / 2; f = Field(w, h)
    sunk = (4, 7, 8, 8)[min(frame, 3)]; at = (mx, ground - 19 + sunk); rest = (1, 1, 1, 1, .8, .55, .3, 0, 0, 0, 0, 0)[frame]
    if frame < 7:          # the crown
        reach = (20, 34, 44, 48, 46, 40, 30)[frame]; n = (7, 9, 9, 8, 6, 5, 3)[frame]
        for j in range(n):
            a = -TAU / 2 + (j + .5 + rng.uniform(-.3, .3)) * TAU / 2 / n; long = reach * rng.uniform(.6, 1.05) * (1 if j % 2 else .72)
            start = (mx + math.cos(a) * 15, ground - 16 + math.sin(a) * 15) if frame < 4 else (mx + math.cos(a) * (reach - long * .5) * 1.1, ground - 6 + math.sin(a) * (reach - long * .5) * .9)
            end = (clamp(mx + math.cos(a) * reach * 1.12, 3, w - 3), max(3, ground - 6 + math.sin(a) * reach * .92))
            bolt(f, start, end, (1.5, 2.2, 2.2, 1.9, 1.5, 1.2, 1.0)[frame] * (1 if j % 2 else .7), rng, .22, 2 if frame < 5 else 1, 4)
    if frame >= 3:         # arcs that leap from the ground and back
        n = (3, 4, 5, 5, 5, 4, 3, 2, 1)[frame - 3]; out = (16, 22, 28, 33, 37, 40, 42, 44, 45)[frame - 3]
        for j in range(n):
            side = 1 if j % 2 else -1; x0 = mx + side * (out * rng.uniform(.25, .95)); span = rng.uniform(9, 17) * (1 if frame < 9 else .7); high = rng.uniform(5, 15) * (1 if frame < 9 else .7)
            x0 = clamp(x0, span + 4, w - span - 4); top = (x0 + side * span * rng.uniform(.1, .7), ground - 1 - high * rng.uniform(.5, 1)); thick = rng.uniform(.8, 1.4)
            bolt(f, (x0 - side * span, ground - 1), top, thick, rng, .3, 1, 3); bolt(f, top, (x0 + side * span * rng.uniform(.9, 1.6), ground - 1 - rng.uniform(0, 5) * (j % 3 == 0)), thick, rng, .34, 1, 3)
    if 6 <= frame <= 9: bolt(f, (mx + rng.uniform(-3, 3), ground - 2), (mx + rng.uniform(-8, 8), ground - (40, 34, 26, 16)[frame - 6]), (1.5, 1.3, 1.0, .8)[frame - 6], rng, .3, 2, 3)        # what is left of it
    lit(im, f, top=ground + 1)
    if rest:
        sh = Shape(w, h)
        for a, b, ra, rb, g in placed(fist_parts()[1:], at, TAU / 4, 1.5, 1): sh.limb(a, b, ra, rb, g)
        for y in range(ground + 1):
            for x in range(w):
                i = y * w + x
                if sh.g[i] < 0: continue
                if rest < 1 and (soft(x / 3.5, y / 2.2 + frame, 9) > rest or frac((y + x * .4) / 7 + frame * .3) > rest + .15): continue       # it tears into streaks of light
                p[x, y] = bolt_tone(sh, i, frame) if rest == 1 else BOLT[5] if sh.d[i] < -2.5 else BOLT[4] if sh.d[i] < -1 else BOLT[2]
        if frame == 0:
            for y in range(ground + 1):
                for x in range(w):
                    if sh.g[y * w + x] >= 0 and sh.edge(y * w + x) == 0 and -sh.d[y * w + x] > 1.2: p[x, y] = WHITE
    if frame < 6:          # earth thrown up, the ragged foot
        for j in range(5):
            a = -TAU / 4 + (j - 2) * .5 + rng.uniform(-.1, .1); far = (9, 19, 27, 33, 37, 39)[frame] + rng.uniform(0, 9)
            clod(p, size, mx + math.cos(a) * far * 1.25, ground - 4 + math.sin(a) * far * (.9 if frame < 3 else .55), rng.uniform(1.3, 2.4) * (1 if frame < 4 else .75), j)
    for j in range(7 if frame < 8 else 0):
        r = 1.8 + 2.6 * noise(j, 33); clod(p, size, mx + (j - 3) * 7.4 + noise(j, 31) * 5, ground - r * .7, r * (1 if frame < 6 else .7), j + 40)
    return tidy(im, 3)


@functools.lru_cache(None)
def crater_parts(size, seed):
    """A shallow bowl: how deep inside its rim a pixel lies (above 0), and the forked cracks that run from its middle up over the rim
    (a Field, t: how far from the middle, 0 to 1)."""
    w, h = size; rng = random.Random(seed); bowl = [0.0] * (w * h); mx, my = w / 2, h / 2
    def edge(a): return .74 + .36 * around(a, 6, seed) + .08 * around(a, 17, seed + 3)
    for y in range(h):
        for x in range(w):
            dx, dy = x + .5 - mx, y + .5 - my; a = math.atan2(dy / .62, dx)
            bowl[y * w + x] = 1 - math.hypot(dx / 31, dy / 19.5) / edge(a) - .1 * (soft(x / 3, y / 2.5, seed + 1) - .5)
    f = Field(w, h)
    def crack(at, a, long, thick, t, depth):
        steps = max(2, int(long / 4.5)); t1 = t + long / 50
        for i in range(steps):
            a2 = a + rng.uniform(-.55, .55); to = (clamp(at[0] + math.cos(a2) * long / steps, 2, w - 2), clamp(at[1] + math.sin(a2) * long / steps * .62, 2, h - 2))
            u0, u1 = i / steps, (i + 1) / steps; f.line(at, to, lerp(thick, thick * .5, u0), lerp(thick, thick * .5, u1), lerp(t, t1, u0), lerp(t, t1, u1)); at = to
            if depth and i in (steps // 3, 2 * steps // 3): crack(at, a + rng.choice((-1, 1)) * rng.uniform(.5, 1.0), long * rng.uniform(.3, .5), thick * .6, lerp(t, t1, u1), depth - 1)
    for j in range(6):
        a = TAU * (j + rng.uniform(.15, .85)) / 6; crack((mx + rng.uniform(-3, 3), my + 1 + rng.uniform(-2, 2)), a, rng.uniform(34, 48) * (.75 + .25 * abs(math.cos(a))), 1.7, 0, 2)
    return bowl, f


def fist_crater(frame, size=(104, 60), seed=6):
    """What the fist leaves: a broken bowl of earth with a raised rim and a flat, uneven floor. From its middle a forked glow runs up
    over the rim, yellow, then orange, and cools down to brown."""
    w, h = size; im, p = blank(w, h); bowl, f = crater_parts(size, seed); heat = (1.3, 1.12, .96, .8, .64, .48, .33, .18, .06)[frame]; gone = (0, 0, 0, 0, 0, 0, .05, .16, .34)[frame]
    reach = (.5, .85)[frame] if frame < 2 else 9
    for y in range(h):
        for x in range(w):
            i = y * w + x; b = bowl[i] - gone; d = f.d[i]; rough = soft(x / 2.6, y / 2.2, seed + 4); tone = None
            if d <= 0 and f.t[i] < reach and (b > 0 or f.t[i] < 1.1 - gone * 3):          # the cracks
                level = heat - f.t[i] * .62 + (.14 if d < -.55 else 0)
                tone = BOLT[5] if level > .9 else BOLT[4] if level > .7 else BOLT[3] if level > .52 else BOLT[2] if level > .36 else BOLT[1] if level > .2 else EARTH[0] if f.r[i] > 1.0 and b > 0 else EARTH[1]
            elif d <= 1 and f.t[i] < reach and f.r[i] > .9 and heat - f.t[i] * .62 > .36: tone = BOLT[0]
            elif b <= 0: continue
            elif b < .25:          # the rim, thrown up in clods: lit on top, in shade where it falls to the floor
                if around(math.atan2(y - h / 2, x - w / 2), 11, seed + 2) < .26 and b < .2: continue          # it has gaps
                side = (y + .5 - h / 2) / 19.5 / (math.hypot((x + .5 - w / 2) / 31, (y + .5 - h / 2) / 19.5) + 1e-6)
                if side < -.3: tone = EARTH[5] if b < .09 else EARTH[4] if b < .14 and rough > .4 else EARTH[1] if b > .2 else EARTH[3]
                elif side > .3: tone = EARTH[1] if b < .05 else EARTH[5] if b > .2 else EARTH[4] if b > .15 or rough > .7 else EARTH[2] if rough < .3 else EARTH[3]
                else: tone = EARTH[4 if x < w / 2 else 2] if rough > .5 else EARTH[3]
            else:          # the floor: flat, uneven, darker towards the far wall
                tone = EARTH[1] if rough < .36 or (b < .34 and y < h / 2) else EARTH[3] if rough > .7 else EARTH[2]
                if heat > .75 and rough > .56 and bowl[i] > .6: tone = BOLT[0]
            p[x, y] = veil(tone, 170) if frame == 8 else tone
    if frame < 3:          # light flies up out of it
        for j in range(5): spark(p, size, int(w / 2 - 20 + j * 10 + 4 * noise(j, frame)), int(h / 2 - 6 - frame * 5 - 6 * noise(j, frame, 2)), j % 2 == 0, veil(BOLT[3], 170))
    return tidy(im, 3)

# FIGHTING + GRASS: the bramble fist --------------------------------------------------------------------------------------------------
DRY = ramp("2a1c14 4a3626 6a5238 8a7250 a89470 c4b490")
SERE = ramp("3a2a12 6a5020 9a7a30 c0a048 dcc470")


def wood_tone(sh, i, tones, twist=4.0):
    """Bark of a bramble: its line, a fold where another strand crosses, rings that wind around it, light from the upper left."""
    e = sh.edge(i)
    if e: return tones[2 - e]
    light = sh.light(i); q = -sh.d[i] / (sh.r[i] or 1)
    if frac((sh.u[i] + sh.v[i] * .7) / twist) < .22 and q < .75: return tones[2 if light > -.2 else 1]
    return tones[max(2, min(len(tones) - 1, 3 + (light > .2) + (light > .62 and q < .7) - (light < -.3)))]


def fist_tone(sh, i, tones, first=4):
    """A fist of bramble wood: bright bark on the backs of its four finger rolls and dark gaps between them, knuckles as lit knobs,
    the thumb laid across, the back of the hand wound like the forearm."""
    if sh.edge(i): return tones[0]
    g = sh.g[i] - first; light = sh.light(i); q = -sh.d[i] / (sh.r[i] or 1); u = sh.u[i]
    if 1 <= g <= 4: return tones[5] if (u > .56 and q > .3) or light > .5 else tones[4] if light > -.3 else tones[3]
    if g == 5: return tones[5] if light > .45 else tones[4] if light > -.2 else tones[3]
    if frac((u + sh.v[i] * .7) / 3.4) < .24 and q < .8: return tones[1]
    return tones[max(2, min(4, 3 + (light > .3) - (light < -.35)))]


def braid(sh, line, strands, amp, radius, first=0, wave=15.0, t0=0.0):
    """Strands wound around a line, which is a list of points about one pixel apart. The one that is in front lies on top.
    amp and radius: functions of how far along (0 to 1). Gives back where each strand runs."""
    n = len(line) - 1; ways = [[] for _ in range(strands)]
    for i, (x, y) in enumerate(line):
        a, b = line[max(0, i - 1)], line[min(n, i + 1)]; l = math.dist(a, b) or 1; nx, ny = -(b[1] - a[1]) / l, (b[0] - a[0]) / l; u = i / n
        for j in range(strands): turn = (i + t0) / wave * TAU + j * TAU / strands; off = amp(u) * math.sin(turn); ways[j].append((x + nx * off, y + ny * off, math.cos(turn)))
    for i in range(0, n, 2):
        k = min(n, i + 2)
        for j in sorted(range(strands), key=lambda j: ways[j][i][2]): sh.limb(ways[j][i][:2], ways[j][k][:2], radius(i / n), radius(k / n), first + j, i, k)
    return ways


def leaf(p, size, x, y, angle, long, tones=LEAF):
    """A pointed leaf with its vein, its stalk at x, y."""
    c, s = math.cos(angle), math.sin(angle)
    for py in range(int(y - long - 1), int(y + long + 2)):
        for px in range(int(x - long - 1), int(x + long + 2)):
            dx, dy = px + .5 - x, py + .5 - y; u = (dx * c + dy * s) / long; v = -dx * s + dy * c
            if not -.05 <= u <= 1: continue
            half = long * .36 * math.sin(math.pi * clamp(u) ** .75) ** .8 + .35
            if abs(v) < half - .9 or (abs(v) < half and long < 4.5): put(p, size, px, py, tones[4] if abs(v) < .5 and u < .8 else tones[3] if v < 0 else tones[2], True)
            elif abs(v) < half: put(p, size, px, py, tones[0] if long >= 6 else tones[1], True)


def thorn(p, size, x, y, angle, long, tones=THORN):
    c, s = math.cos(angle), math.sin(angle)
    for py in range(int(y - long - 1), int(y + long + 2)):
        for px in range(int(x - long - 1), int(x + long + 2)):
            dx, dy = px + .5 - x, py + .5 - y; u = (dx * c + dy * s) / long; v = -dx * s + dy * c
            if not -.15 <= u <= 1: continue
            half = 1.9 * (1 - u) ** .8 + .3
            if abs(v) < half: put(p, size, px, py, tones[0] if abs(v) > half - .8 and u < .75 else tones[3] if v < -.2 and u < .5 else tones[2] if u > .5 else tones[1], True)


def blossom(p, size, x, y, r, turn=0.0, tones=PETAL):
    """Five petals around a yellow heart."""
    for py in range(int(y - r - 2), int(y + r + 3)):
        for px in range(int(x - r - 2), int(x + r + 3)):
            dx, dy = px + .5 - x, py + .5 - y; far = math.hypot(dx, dy); a = math.atan2(dy, dx) + turn; edge = r * (.62 + .38 * abs(math.cos(a * 2.5)))
            if far < r * .3: put(p, size, px, py, BOLT[3] if far < r * .16 or dy < 0 else BOLT[2], True)
            elif far < edge - .9: put(p, size, px, py, tones[3] if far > edge - 2.1 and dy < 0 else tones[2] if dx + dy < 0 else tones[1], True)
            elif far < edge: put(p, size, px, py, tones[0], True)


ROOT_POSE = (       # the line of the forearm from its foot to the wrist, how far the fist is turned, how much of it has sunk
    ([(40, 92), (40, 80), (39, 70)], -1.5, 34), ([(40, 92), (39, 76), (38, 60), (37, 48)], -1.57, 14), ([(40, 92), (39, 74), (37, 56), (37, 36)], -1.6, 0),
    ([(40, 92), (37, 74), (30, 56), (25, 38)], -1.95, 0), ([(40, 92), (37, 70), (39, 50), (50, 37), (60, 36)], .55, 0), ([(40, 92), (38, 70), (41, 51), (52, 40), (61, 41)], .75, 0),
    ([(40, 92), (38, 70), (40, 51), (51, 39), (60, 39)], .65, 0), ([(40, 92), (38, 71), (40, 53), (50, 42), (59, 43)], .72, 0), ([(40, 92), (38, 72), (40, 56), (49, 46), (57, 49)], .85, 0),
    ([(40, 92), (38, 74), (40, 60), (48, 52), (55, 57)], 1.0, 0), ([(40, 92), (38, 78), (40, 66), (47, 60), (52, 66)], 1.15, 8), ([(40, 92), (39, 82), (41, 74), (46, 70), (49, 75)], 1.25, 22))


def root_fist(frame, k=1.0, size=(84, 92)):
    """A forearm and its fist, braided of brambles, break out of the ground, strike over to the right, come loose and wither."""
    w, h = round(size[0] * k), round(size[1] * k); im, p = blank(w, h); sz = (w, h); ground = h - 2; points, turn, sunk = ROOT_POSE[frame]; loose = clamp((frame - 6) / 5); rng = random.Random(21)
    bark = BARK if frame < 9 else DRY; green = LEAF if frame < 8 else SERE; red = THORN if frame < 10 else DRY[1:5]
    line = smooth([(x * k, (y + sunk) * k) for x, y in points], 30); cut = [line[0]]
    for q in line:
        if math.dist(q, cut[-1]) >= 1: cut.append(q)
    sh = Shape(w, h); n = len(cut) - 1; thick = (1 - loose * .45) * k
    ways = braid(sh, cut, 3, lambda u: (3.1 + 4.6 * loose * math.sin(math.pi * u) + 3.0 * (1 - u) ** 6 - .5 * u) * k, lambda u: (2.6 - .3 * u) * thick, 0, 14 * k, frame * 2)
    end = cut[-1]; size_ = (1.46 - .4 * loose) * k; hand = (min(w - 15.5 * size_, end[0] + math.cos(turn) * 9 * size_), end[1] + math.sin(turn) * 9 * size_)
    for a, b, ra, rb, g in placed(fist_parts()[1:], hand, turn, size_, 1 if abs(turn) < 1.57 else -1, 4): sh.limb(a, b, ra, rb, g, 0, 1 if g else math.dist(a, b) / k)
    for y in range(min(h, ground + 1)):
        for x in range(w):
            i = y * w + x
            if sh.g[i] >= 0: p[x, y] = wood_tone(sh, i, bark[:5], 4.0) if sh.g[i] < 4 else fist_tone(sh, i, bark)
    c, s = math.cos(turn), math.sin(turn); flip = 1 if abs(turn) < 1.57 else -1
    def at(q): return (hand[0] + (q[0] * c - q[1] * flip * s) * size_, hand[1] + (q[0] * s + q[1] * flip * c) * size_)
    if frame >= 1 and k > .6:
        for (lx, ly), a in (((-3, -11.5), -1.75), ((-9, -10), -2.2), ((-11.5, 8.5), 2.3), ((-5, 12.2), 1.75)):          # thorns only at its sides and at the wrist
            x, y = at((lx, ly)); thorn(p, sz, x, y, turn + a * flip, 4.6 * size_, red)
        for (lx, ly), a, long in (((-11, -6), -2.5, 9), ((-12, 5), 2.6, 8.5), ((-12.5, -1), 3.2, 7)):          # fresh leaves at the wrist
            if frame < 10: x, y = at((lx, ly)); leaf(p, sz, x, y, turn + a * flip, long * k, green)
        for j in range(len(ways)):          # thorns and leaves along the strands
            for i in range(8 + j * 3, n - 6, 10):
                x, y, z = ways[j][i]; a, b = cut[max(0, i - 2)], cut[min(n, i + 2)]; out = math.atan2(b[1] - a[1], b[0] - a[0]) + (1.2 if (i + j) % 2 else -1.2)
                if z < -.2 or y > ground - 4: continue
                if (i + j) % 4 == 0: thorn(p, sz, x + math.cos(out) * 2 * k, y + math.sin(out) * 2 * k, out, 4.2 * k, red)
                elif noise(i, j, 7) > loose * 1.3 - .2: leaf(p, sz, x + math.cos(out) * 2 * k, y + math.sin(out) * 2 * k + loose * 5 * k, out - .5 + loose * 1.4, (8.5 - 2.5 * loose) * k, green)
    if 1 <= frame < 10:          # two blossoms: on the wrist and on the forearm
        x, y = at((-10, 9)); blossom(p, sz, x, y, (4.4 if frame < 8 else 3.2) * max(k, .7), .4, PETAL if frame < 9 else DRY[2:])
        if k > .6: q = ways[1][int(n * .42)]; blossom(p, sz, q[0] - 3 * k, q[1], 3.8 if frame < 8 else 2.8, 1.1, PETAL if frame < 8 else DRY[2:])
    if loose > .3 and k > .6:          # leaves fall
        for j in range(7): leaf(p, sz, (22 + 7.5 * j + 4 * noise(j, 3)) * k, min(ground - 2, (40 + 13 * noise(j, 5) + (frame - 7) * (7 + 4 * noise(j, 9)))) * k, 1.2 + j * 1.9 + frame, 5.5 * k, SERE)
    if frame < 3 or frame == 4:         # earth thrown up, by the break and by the blow
        for j in range(8):
            a = -TAU / 4 + (j - 3.5) * .34 + rng.uniform(-.1, .1); far = ((10, 24, 36)[frame] if frame < 3 else 13 + j % 3 * 4) + rng.uniform(0, 12)
            clod(p, sz, ((40 if frame < 3 else 66) + math.cos(a) * far * 1.2) * k, ground - 3 * k + math.sin(a) * far * (1 if frame < 3 else .45) * k, rng.uniform(1.5, 3.0) * max(k, .6), j, j % 3 == 0)
    foot = Shape(w, h); rng = random.Random(9)       # the ragged foot: roots that reach out over the ground
    for j in range(6 if k > .6 else 3):
        side = 1 if j % 2 else -1; far = rng.uniform(8, 21) * k; x = 40 * k + side * 3 * k
        foot.strand([(x, ground - rng.uniform(3, 9) * k), (x + side * far * .5, ground - rng.uniform(2, 5) * k), (x + side * far, ground + 1)], (2.2 * thick, 1.6 * thick, .6), j, 0, 12, 4)
    for y in range(ground + 1):
        for x in range(w):
            i = y * w + x
            if foot.g[i] >= 0 and not p[x, y][3]: p[x, y] = wood_tone(foot, i, bark)
    for j in range(5 if frame < 11 else 3): r = (1.8 + 2.4 * noise(j, 33)) * max(k, .55); clod(p, sz, (40 + (j - 2) * 8.5 + noise(j, 31) * 4) * k, ground - r * .7, r, j + 40, j % 2 == 0)
    return tidy(im, 3)


@functools.lru_cache(None)
def rope_parts(size, seed):
    """Roots that run side by side like ropes over a forest floor. For every pixel: how far out it lies, the tone of a root or None,
    how far along its root, how near the torn earth beside it, how mossy. And where shoots stand."""
    w, h = size; rng = random.Random(seed); mx, my = w / 2, h / 2; sh = Shape(w, h); soil = Field(w, h); shoots = []; rows = (-37, -13, 9, 33)
    for j, row in enumerate(rows):
        half = 96 * math.sqrt(max(.05, 1 - (row / 56) ** 2)) * (.98, .7, 1, .8)[j]; shift = (-4, 22, -2, -16)[j]; line = []; x = -half
        while x <= half:
            y = row + 30 * (soft((x + 200) / 50, j * 3.7, seed) - .5) - .12 * x + 3 * math.sin(x / 17 + j); line.append((mx + x + shift, my + y)); x += 1
        n = len(line) - 1; fat = (1.05, .9, 1.2, .95)[j]; up = lambda u, j=j: clamp((soft(u * 6 + j * 5, 2, seed + 3) - .2) * 7, .0, 1)       # they dive under the earth and come up again
        ways = braid(sh, line, 2, lambda u: (2.6 * fat) * min(1, 6 * u, 6 * (1 - u)), lambda u: (2.5 * fat) * min(1, .22 + 5 * u, .22 + 5 * (1 - u)) * up(u), j * 2, 15 + j % 3 * 2, j * 5)
        for i, (x, y) in enumerate(line):
            u = i / n; soil.stamp(x, y, (3.6 + 4.4 * soft(i / 9, j, seed + 2)) * min(1, .3 + 4 * u, .3 + 4 * (1 - u)) * fat, u)
            if i % 19 == 9 + j * 3 % 11 and .06 < u < .94: shoots.append((x + rng.uniform(-2, 2), y + rng.choice((-1, 1)) * rng.uniform(7, 11), len(shoots)))
        for end, side in ((line[0], -1), (line[-1], 1)):          # each rope frays into fine roots
            for q in range(3):
                a = (0 if side > 0 else math.pi) + (q - 1) * .55 + rng.uniform(-.2, .2); long = rng.uniform(7, 15)
                up(.5) and sh.strand([end, (end[0] + math.cos(a) * long * .5, end[1] + math.sin(a) * long * .4 + rng.uniform(-1, 1)), (end[0] + math.cos(a) * long, end[1] + math.sin(a) * long * .5)], (1.1, .8, .4), j * 2, (0 if side < 0 else n), (0 if side < 0 else n), 4)
    out = [None] * (w * h)
    for y in range(h):
        for x in range(w):
            i = y * w + x; dx, dy = x + .5 - mx, (y + .5 - my) / FLAT; a = math.atan2(dy, dx)
            m = math.hypot(dx, dy) / (101 * (.8 + .2 * around(a, 6, seed))) + .16 * (soft(x / 8, y / 6, seed + 12) - .5)
            tone = wood_tone(sh, i, BARK[:5]) if sh.g[i] >= 0 else None; lush = .62 * soft(x / 13, y / 8, seed + 4) + .38 * soft(x / 4, y / 3, seed + 5)
            out[i] = (m, tone, sh.u[i] + sh.g[i] * 37 if tone else 0, soil.d[i] if soil.d[i] <= 1 else 9, lush)
    return out, shoots


def root_fist_web(frame, size=(208, 150), seed=5):
    """Mossy forest floor that roots have torn open: they run side by side like braided ropes, dark earth lies bare beside them,
    light wanders along them and fresh shoots unfold."""
    w, h = size; im, p = blank(w, h); grown, beat, faded = stage(frame, 5, 3); parts, shoots = rope_parts(size, seed); limit = min(1, grown * 1.04) * (1, .8, .55)[faded]
    def far(x, y): return parts[min(h - 1, max(0, int(y))) * w + min(w - 1, max(0, int(x)))][0]
    for i, (m, tone, along, soil, lush) in enumerate(parts):
        x, y = i % w, i // w
        if m + faded * .2 * (soft(x / 9, y / 6, seed + 60) - .3) > limit: continue
        young = grown < 1 and m > limit - .16
        if tone:
            if tone not in (BARK[0], BARK[1]) and (young or (beat is not None and frac(along / 58 - beat / 3) < .16)): tone = BARK[5] if tone != BARK[2] else BARK[4]
            p[x, y] = tone if faded < 2 else DRY[BARK.index(tone)]
        elif soil <= 0 and m < limit - .03:
            rough = soft(x / 2.6, y / 2, seed + 7); p[x, y] = SOIL[0] if soil > -1.1 or .43 < rough < .5 else SOIL[3] if rough > .78 else SOIL[2] if rough > .5 else SOIL[1]
        elif soil <= 1 and m < limit - .03: p[x, y] = MOSS[0]
        elif lush > .4 and m < limit - .02 - .3 * (.62 - lush):          # cushions of moss, the ground shows between them
            edge = lush < .43; lit = soft(x / 3 + 40, y / 2.4, seed + 9)
            p[x, y] = MOSS[0] if edge else MOSS[4] if lit > .7 and lush > .56 else MOSS[3] if lit > .52 else MOSS[2] if lit > .3 else MOSS[1]
            if faded == 2: p[x, y] = veil(p[x, y], 170)
    im = tidy(tidy(im, 4), 4); p = im.load()
    for x, y, j in shoots:
        if far(x, y) > limit - .1 or faded == 2: continue
        big = 0 if beat is None else (1, 2, 1)[(beat + j) % 3] if (j + beat) % 2 == 0 else 1; long = (3.4, 4.6, 6.2)[big] if not faded else 3.4
        for a in (-2.2, -.95): leaf(p, size, x, y, a + (j % 3 - 1) * .2, long, LEAF if not faded else SERE)
        put(p, size, int(x), int(y), LEAF[0], True); put(p, size, int(x), int(y) + 1, LEAF[0], True)
        if big == 2: spark(p, size, int(x), int(y - long - 1), False, veil(LEAF[4], 170))
    return im


# FIGHTING + ROCK: the rock breaker ---------------------------------------------------------------------------------------------------
def strata(x, y, seed=0):
    """Sandstone in layers that dip a little: which band a place lies in (0 to 1, red to ochre) and whether a seam runs there."""
    v = y + .16 * x + 5 * soft(x / 23, y / 31, seed + 1); band = int(v // 5); return noise(band, seed + 2), frac(v / 5) < .2 and noise(band, int(x // 9), seed + 3) < .7


def block(sh, at, hw, hh, angle, group, seed, corner=.34):
    """A block of stone into a Shape: a slab with its corners knocked off unevenly and chips out of its edges."""
    c, s = math.cos(angle), math.sin(angle); far = math.hypot(hw, hh) + 1; w = sh.w
    for py in range(max(0, int(at[1] - far)), min(sh.h, int(at[1] + far) + 1)):
        for px in range(max(0, int(at[0] - far)), min(w, int(at[0] + far) + 1)):
            dx, dy = px + .5 - at[0], py + .5 - at[1]; u, v = dx * c + dy * s, -dx * s + dy * c; a, b = hw - abs(u), hh - abs(v)
            if a <= 0 or b <= 0 or a + b < corner * min(hw, hh) * (.5 + 1.2 * noise(u > 0, v > 0, seed)): continue
            deep = min(a, b)
            if deep < 2.3 and noise(int((u + 60) // 6), int((v + 60) // 5), seed + 1) < .14: continue
            i = py * w + px; sh.g[i] = group; sh.d[i] = -deep; sh.r[i] = min(hw, hh); sh.u[i] = u; sh.v[i] = v


def block_tone(sh, i, k=1.0):
    """Layered sandstone, the layers lie as the block does: dark gaps at the joints, bevelled edges, seams between the layers."""
    w = sh.w; x = i % w; g = sh.g[i]
    for j, ok in ((i - 1, x > 0), (i + 1, x < w - 1), (i - w, i >= w), (i + w, i + w < len(sh.g))):
        if not ok or sh.g[j] < 0: return SAND[0]
        if sh.g[j] != g: return SAND[0] if sh.g[j] > g else SAND[1]
    u, v = sh.u[i] / k, sh.v[i] / k; q = (v + .16 * u) / 4.4 + g * 7.3; band = math.floor(q); kind = noise(band, g, 3); light = sh.light(i) if -sh.d[i] < 3 * k else 0
    if frac(q) < .2 and kind < .6 and k > .6 and noise(band, int(u // 8), 5) < .7: return SAND[1]
    return (FIST if kind > .84 or (g >= 20 and kind > .6) else SAND)[max(1, min(5, 2 + (kind > .3) + (kind > .6) + (light > .3) - (light < -.3) - (light < -.75) + (g >= 20)))]


BREAKER = (     # where the clasped fists are, how far the chest leans forward (it gets shorter), how much has sunk
    ((62, 78), 0, 62), ((62, 76), 0, 40), ((62, 72), 0, 20), ((62, 68), 0, 0),
    ((62, 66), 0, 0), ((62, 22), -2, 0), ((62, 15), -3, 0), ((62, 62), 2, 0), ((62, 90), 6, 0), ((62, 82), 3, 0),
    ((62, 84), 4, 0), ((62, 90), 6, 0))


def double_fist(frame, k=1.0, size=(124, 120)):
    """The upper body of a fighter built of blocks of layered sandstone, seen from the front: it rises out of the ground, lifts both
    fists, clasped, over its head and hammers them down in front of it. Its eyes are two slits of light. At the end it crumbles."""
    w, h = round(size[0] * k), round(size[1] * k); im, p = blank(w, h); sz = (w, h); ground = h - 2; (fx, fy), lean, sunk = BREAKER[frame]; broken = max(0, frame - 9)
    def at(x, y): return (x * k, (y + sunk) * k)
    sh = Shape(w, h); chest = 62 + lean; mx = 62; hot = frame in (6, 7, 8)
    block(sh, at(mx, 110), 21 * k, 7 * k, -.02, 0, 2, .6); block(sh, at(mx, 98), 17 * k, 13 * k, .03, 0, 3); block(sh, at(mx + 1, chest + 12), 22 * k, 13 * k, -.05, 1, 4); block(sh, at(mx - 1, chest - 3), 25 * k, 8.5 * k, .04, 2, 5)       # belly, chest, the yoke of its shoulders
    block(sh, at(mx, chest - 20), 11.5 * k, 10 * k, .07, 4, 6, .46)          # its head: a boulder with its corners off
    up = fy < chest - 16; hands = at(fx, fy)
    for side in (-1, 1):
        shoulder = (mx + side * 33, chest - 6 - (5 if up else 0)); bend = (mx + side * (45 if up else 46), lerp(shoulder[1], fy, .5) + (4 if up else 9)); wrist = (fx + side * 13, fy - (0 if up else 2)); g = 8 if side < 0 else 12
        block(sh, at(*shoulder), 11.5 * k, 10.5 * k, side * .22, g, 7 + side, .5)
        for a, b, n in ((shoulder, bend, 1), (bend, wrist, 2)):
            block(sh, at((a[0] + b[0]) / 2, (a[1] + b[1]) / 2), (math.dist(a, b) / 2 + 3.5) * k, (7.6 if n == 1 else 8.2) * k, math.atan2(b[1] - a[1], b[0] - a[0]), g + n, 9 + side + n)
    block(sh, (hands[0] - 8 * k, hands[1]), 9 * k, 10.5 * k, -.1, 20, 21); block(sh, (hands[0] + 8 * k, hands[1]), 9 * k, 10.5 * k, .1, 21, 22); block(sh, (hands[0], hands[1] - 11 * k), 6.5 * k, 3.6 * k, 0, 22, 23, .5)          # two fists clasped, the thumbs on top
    for y in range(min(h, ground + 1)):
        for x in range(w):
            i = y * w + x; g = sh.g[i]
            if g < 0: continue
            tone = block_tone(sh, i, k)
            if tone not in (SAND[0], SAND[1]):
                if g in (20, 21) and k > .6 and frac((sh.v[i] / k + 10.5) / 5.25 + (.5 if g == 21 else 0)) < .2 and abs(sh.u[i]) < 7 * k: tone = SAND[0]          # the fingers of one lie between those of the other
                elif y >= 2 and sh.g[i - w * (2 if k > .6 else 1)] < 0: tone = FIST[5]          # a pale lit edge wherever the stone faces the sky
            p[x, y] = tone
    rng = random.Random(5)          # cracks, which glow when it hammers
    for a, b in (((mx - 12, chest + 2), (mx + 3, chest + 22)), ((mx + 14, chest + 6), (mx + 5, 96)), ((mx - 4, 90), (mx - 9, 106)), ((mx - 38, chest - 12), (mx - 28, chest)), ((mx + 30, chest - 13), (mx + 37, chest - 1))):
        points = zigzag(at(*a), at(*b), .22, rng, 2 if k > .6 else 1)
        for q in range(len(points) - 1):
            n = max(1, int(math.dist(points[q], points[q + 1]) * 1.5))
            for j in range(n + 1):
                x, y = int(lerp(points[q][0], points[q + 1][0], j / n)), int(lerp(points[q][1], points[q + 1][1], j / n))
                if k > .6 and 0 <= x < w and 0 <= y <= ground and sh.g[y * w + x] in (0, 1, 2, 8, 12) and p[x, y][3]: p[x, y] = (TURQ[3] if (q + j) % 3 else TURQ[2]) if hot else SAND[0]
    hx, hy = at(mx, chest - 20); hidden = abs(hands[1] - hy) < 15 * k        # two narrow slits of turquoise light
    if not hidden and hy < ground - 6:
        wide = max(2, round(5 * k))
        for side in (-1, 1):
            for j in range(wide):
                x, y = int(hx - .5 + side * (2.2 * k + j + .5)), int(hy - (1 if j >= wide - 2 and k > .6 else 0))
                put(p, sz, x, y, TURQ[3] if hot or 0 < j < wide - 1 else TURQ[2], True)
                if k > .6: put(p, sz, x, y - 1, SAND[0], True); put(p, sz, x, y + 1, TURQ[1] if hot else SAND[0], True)
    by = at(0, 100)[1]            # the rope around its waist
    for y in range(int(by - 3.4 * k), int(by + 3.4 * k) + 1):
        for x in range(w):
            i = y * w + x
            if not 0 <= y <= ground or sh.g[i] != 0: continue
            v = (y + .5 - by) / (3.4 * k) + .16 * math.sin((x - mx * k) / (30 * k) * 3); twist = frac((x + (y - by) * .8) / (4.5 * k))
            if abs(v) < 1: p[x, y] = ROPE[0] if abs(v) > .72 or twist < .22 else ROPE[3] if v < -.1 and twist > .6 else ROPE[2] if v < .3 else ROPE[1]
    if not sunk or sunk < 30:
        kx, ky = at(mx + 6, 100)
        for j in range(round(9 * k)): put(p, sz, int(kx + j * .25), int(ky + 2 * k + j), ROPE[2] if j % 3 else ROPE[0], True); put(p, sz, int(kx + j * .25) + 1, int(ky + 2 * k + j), ROPE[0] if j % 4 == 3 else ROPE[1], True); put(p, sz, int(kx - 2 - j * .4), int(ky + 2 * k + j * .8), ROPE[1], True)
    if broken: im = rubble(im, broken, ground, k); p = im.load()
    rng = random.Random(15 + frame // 2)
    if frame < 4 or frame == 8:          # earth and stones thrown up: as it rises, and by the blow
        for j in range(10):
            a = -TAU / 4 + (j - 4.5) * .3 + rng.uniform(-.1, .1); far = ((14, 26, 36, 42)[frame] if frame < 4 else 20 + j % 3 * 6) + rng.uniform(0, 14)
            pebble(p, sz, (mx + math.cos(a) * far * 1.5) * k, ground - 3 * k + math.sin(a) * far * (.9 if frame < 4 else .55) * k, rng.uniform(1.6, 3.6) * max(k, .6), j)
    if frame == 8:           # the blow
        for side in (-1, 1):
            for j in range(4): x = hands[0] + side * (15 + j * 7) * k; spark(p, sz, int(x), int(hands[1] + (8 - j * 4) * k), j % 2 == 0, veil(TURQ[2], 170))
    for j in range(6 if frame < 11 else 4):          # the ragged foot
        r = (2.0 + 2.6 * noise(j, 33)) * max(k, .55); pebble(p, sz, (mx + (j - 2.5) * 8 + noise(j, 31) * 4) * k, ground - r * .72, r, j + 40)
    return tidy(im, 3)


def pebble(p, size, cx, cy, r, seed, tones=SAND):
    """A lump of sandstone with its line."""
    for y in range(int(cy - r - 2), int(cy + r + 3)):
        for x in range(int(cx - r - 2), int(cx + r + 3)):
            dx, dy = x + .5 - cx, y + .5 - cy; d = math.hypot(dx, dy * 1.2) - r * (.75 + .45 * soft(math.atan2(dy, dx) * 1.4 + 9, seed, seed))
            if d < 0: put(p, size, x, y, tones[5 if seed % 2 else 4] if dx + dy < -r * .4 else tones[2] if dx + dy > r * .45 else tones[4 if seed % 2 else 3], True)
            elif d < 1: put(p, size, x, y, tones[0], True)


def rubble(im, step, ground, k=1.0, seed=6):
    """It falls apart into blocks along its layers, they drop and lie in a heap."""
    w, h = im.size; out, q = blank(w, h); p = im.load()
    for y in range(h - 1, -1, -1):
        for x in range(w):
            c = p[x, y]
            if not c[3]: continue
            gx, gy = int((x + y // 3) // (11 * k)), int((y + x * .16) // (9 * k)); n = noise(gx, gy, seed)
            if n < step * .2 - .1: continue
            ty = y + round((step * step * (3 + 7 * n) + step * 3) * k); tx = x + round((n - .5) * step * 9 * k + (x - w / 2) * .06 * step)
            if ty > ground: ty = ground - int((ty - ground) * .25) % max(1, int(12 * k))
            if 0 <= tx < w and 0 <= ty <= ground and not q[tx, ty][3]: q[tx, ty] = c
    return outlined(tidy(tidy(out, 3), 3), SAND[0])


def boulder(x, y, seed=3):
    """How deep a place lies in the boulder (above 0 inside), which stands on 0, 0 and is about 42 wide and 50 high."""
    dx, dy = x, y + 25; a = math.atan2(dy, dx)
    return 1 - math.hypot(dx / 21, dy / 25.5) / (.8 + .26 * around(a, 6, seed) + .06 * math.cos(a * 4 + 1)) if y <= 0 else -1


def split_rock(frame, size=(68, 76)):
    """A boulder of layered sandstone shoots out of the ground, a cut of light runs through it, both halves tip apart and break."""
    w, h = size; im, p = blank(w, h); ground = h - 2; mx = w / 2; sunk = (44, 18, 0)[frame] if frame < 3 else 0
    tip = (0, 0, 0, 0, .08, .22, .42, .66, .86, 1.0, 1.08, 1.1)[frame]; apart = (0, 0, 0, 1, 2, 3, 5, 7, 8, 9, 10, 10)[frame]; broken = max(0, frame - 7)
    def cut(sy): return 2.6 * math.sin(sy / 5.5) + 2.2 * math.sin(sy / 2.3 + 1) + sy * .05
    for y in range(ground + 1):
        for x in range(w):
            for side in (-1, 1):
                px, py = mx + side * (9 + apart * .5), ground          # each half turns about its outer foot
                c, s = math.cos(-side * tip), math.sin(-side * tip); dx, dy = x + .5 - px - side * apart * .5, y + .5 - py
                sx, sy = px + dx * c - dy * s - mx, dx * s + dy * c - sunk
                v = boulder(sx, sy)
                if v <= 0 or (sx - cut(sy)) * side < 0: continue
                near = abs(sx - cut(sy)); kind, seam = strata(sx + 40, sy + 90, 5); rim = boulder(sx + 1.4, sy) <= 0 or boulder(sx - 1.4, sy) <= 0 or boulder(sx, sy - 1.4) <= 0 or boulder(sx, sy + 1.4) <= 0
                light = boulder(sx - 2, sy - 2) - boulder(sx + 2, sy + 2)
                if rim: tone = SAND[0]
                elif frame >= 3 and near < 1.2: tone = WHITE if frame == 3 else SAND[5] if side < 0 else SAND[1]
                elif frame == 3 and near < 3: tone = BOLT[4]
                elif frame == 4 and near < 2.4: tone = BOLT[3]
                elif seam and kind < .55: tone = SAND[1]
                else: tone = (FIST if kind > .62 else SAND)[max(1, min(5, 3 + (kind > .3) + (light < -.1) - (light > .08) - (light > .2) + (v < .16 and light < 0)))]
                p[x, y] = tone
    if broken: im = rubble(im, broken * .75, ground, .7, 9); p = im.load()
    rng = random.Random(31 + frame)
    if frame == 3:          # the cut of light reaches beyond the stone
        f = Field(w, h); bolt(f, (mx + cut(-52) - 1, ground - 56), (mx + cut(-66) + 3, 2), 1.3, rng, .12, 0, 3); lit(im, f)
        for j in range(6): spark(p, size, int(mx + (j - 2.5) * 8 + rng.uniform(-2, 2)), int(ground - 14 - 9 * j - rng.uniform(0, 5)), j % 2 == 0, veil(BOLT[4], 170))
    if frame < 3 or 6 <= frame <= 8:          # stones thrown up
        for j in range(7):
            a = -TAU / 4 + (j - 3) * .42 + rng.uniform(-.1, .1); far = ((12, 24, 32)[frame] if frame < 3 else 20 + (frame - 6) * 5) + rng.uniform(0, 8)
            pebble(p, size, mx + math.cos(a) * far * 1.1, ground - 3 + math.sin(a) * far * (.9 if frame < 3 else .4), rng.uniform(1.4, 2.8), j)
    for j in range(6 if frame < 10 else 4): r = 1.8 + 2.4 * noise(j, 35); pebble(p, size, mx + (j - 2.5) * 8.2 + noise(j, 31) * 4, ground - r * .7, r, j + 40)
    return tidy(im, 3)


@functools.lru_cache(None)
def fault_parts(size, seed):
    """Rock ground that has burst along faults: on one side of each the slab is lifted, so its layers show. For every pixel: how far
    out it lies, what it is (0 slab, 1 the face of a fault with its layer, 2 the gap below it, 3 the lit edge above it), which fault,
    and how near the joint between two slabs."""
    w, h = size; rng = random.Random(seed); mx, my = w / 2, h / 2; kind = [0] * (w * h); what = [0] * (w * h); lines = []
    def fault(a, b, high, depth=0):
        points = zigzag(a, b, .13, rng, 4); n = len(points) - 1; lines.append((points, high, len(lines)))
        if depth < 2:
            for _ in range(2 - depth):
                i = rng.randrange(n // 4, 3 * n // 4); turn = math.atan2(b[1] - a[1], b[0] - a[0]) + rng.choice((-1, 1)) * rng.uniform(.45, .85); long = math.dist(a, b) * rng.uniform(.32, .5)
                fault(points[i], (points[i][0] + math.cos(turn) * long, points[i][1] + math.sin(turn) * long * FLAT), high * .72, depth + 1)
    fault((mx - 94, my + 12), (mx + 92, my - 20), 13); fault((mx - 62, my - 34), (mx + 34, my - 48), 8, 1); fault((mx - 34, my + 46), (mx + 76, my + 32), 9, 1)
    for points, high, j in lines:
        n = len(points) - 1
        for i in range(n):
            a, b = points[i], points[i + 1]; steps = max(1, int(math.dist(a, b) * 2))
            for q in range(steps + 1):
                u = (i + q / steps) / n; x, y = lerp(a[0], b[0], q / steps), lerp(a[1], b[1], q / steps); tall = high * math.sin(math.pi * u) ** .6 * (.7 + .5 * soft(u * 6, j, seed)); X = int(x); deep = 1.5 + tall * .45
                if not 0 <= X < w: continue
                for dy in range(-2, int(tall + deep) + 1):
                    Y = int(y) + dy
                    if not 0 <= Y < h: continue
                    k = 3 if dy < 0 else 1 if dy < tall else 2; at = Y * w + X
                    if k == 1 or kind[at] in (0, 3) or (k == 2 and kind[at] != 1): kind[at] = k; what[at] = (int((dy + noise(X // 7, j) * 2.4) // 2.4) % 5 if k == 1 else 0) + 8 * j
    out = [None] * (w * h)
    for y in range(h):
        for x in range(w):
            dx, dy = x + .5 - mx, (y + .5 - my) / FLAT; a = math.atan2(dy, dx)
            m = math.hypot(dx, dy) / (101 * (.78 + .22 * around(a, 6, seed))) + .2 * (soft(x / 9, y / 6, seed + 12) - .5)
            gx, gy = int(x // 34), int(y // 22); near = sorted(math.hypot(x - (cx + noise(cx, cy, seed)) * 34, (y - (cy + noise(cy, cx, seed + 1)) * 22) * 1.4) for cx in (gx - 1, gx, gx + 1) for cy in (gy - 1, gy, gy + 1))
            out[y * w + x] = (m, kind[y * w + x], what[y * w + x], near[1] - near[0])
    return out, lines


def breaker_web(frame, size=(208, 150), seed=8):
    """Desert rock that has burst along long forked faults. The slabs have lifted there, so the layers of the stone show at their
    edges, and they have come apart towards the rim. Light wanders along the edges, dust drifts out of the gaps."""
    w, h = size; im, p = blank(w, h); grown, beat, faded = stage(frame, 5, 3); parts, lines = fault_parts(size, seed); limit = min(1, grown * 1.04) * (1, .78, .5)[faded]
    for i, (m, kind, what, joint) in enumerate(parts):
        x, y = i % w, i // w
        if m + faded * .22 * (soft(x / 8, y / 5, seed + 60) - .3) > limit: continue
        young = grown < 1 and m > limit - .14; j = what // 8
        if kind == 1: tone = (SAND[2], SLAB[4], SLAB[2], SAND[1], SLAB[3])[what % 5] if not young else SLAB[5]
        elif kind == 2: tone = SLAB[0] if m < limit - .1 and noise(x // 3, y // 2, 5) > .2 else None
        elif joint < 12 * max(0, m - .5): tone = None            # the slabs stand apart, more so towards the rim
        elif kind == 3: tone = WHITE if young or (beat is not None and frac(x / 70 + j * .37 - beat / 3) < .2) else SLAB[5]
        else:
            bed = soft((x + y * .5) / 26, (y - x * .1) / 5, seed + 3); grain = soft(x / 3.2, y / 2.4, seed + 4)
            if .45 < bed < .5 and grain > .3: tone = SLAB[1]            # the lines of its bedding
            elif grain > .8: tone = SLAB[2]
            else: tone = SLAB[4] if bed > .7 else SLAB[3] if bed > .3 or grain > .6 else SLAB[2]
        if tone: p[x, y] = tone if faded < 2 else veil(tone, 170)
    im = outlined(tidy(tidy(im, 4), 4), SLAB[0] if faded < 2 else veil(SLAB[1], 170)); p = im.load()
    if beat is not None or (grown < 1 and frame > 1) or faded == 1:          # dust: thin torn streaks that drift up out of the gaps
        step = frame
        for points, high, j in lines:
            if high < 6: continue
            for q in range(3):
                x0, y0 = points[int(len(points) * (.2 + .27 * q + .1 * noise(j, q, step)))]; lift = 4 + ((step + q + j) % 3) * 4
                if parts[min(h - 1, max(0, int(y0))) * w + min(w - 1, max(0, int(x0)))][0] > limit - .1: continue
                for yy in range(int(y0 - lift - 9), int(y0 - lift + 1)):
                    for xx in range(int(x0 - 13), int(x0 + 14)):
                        v = 1 - math.hypot((xx - x0 - (y0 - yy) * .5) / 12, (yy - y0 + lift + 4) / 4.5) - .7 * loopy(xx / 3.5 + step, yy / 1.8, j + q, 0, 0)
                        if v > .05 and 0 <= xx < w and 0 <= yy < h: put(p, size, xx, yy, veil(FIST[5] if v > .2 else FIST[4], 170 if v > .2 else 110))
    return im


# FIGHTING + STEEL: the iron fist -----------------------------------------------------------------------------------------------------
def steel_tone(sh, i, brass=False):
    e = sh.edge(i)
    tones = BRASS + BRASS[-1:] * 2 if brass else STEEL
    if e: return STEEL[0] if e == 2 else tones[1]
    light = sh.light(i); q = -sh.d[i] / (sh.r[i] or 1)
    if brass: return BRASS[max(1, min(3, 2 + (light > .25) - (light < -.3)))]
    return STEEL[max(1, min(5, 3 + (light > .3) + (light > .68 and q < .6) - (light < -.1) - (light < -.55)))]


def iron_fist(frame, k=1.0, size=(72, 48)):
    """A riveted gauntlet of steel that flies to the right, fist closed, brass over its knuckles, a blue jet out of its cuff."""
    w, h = round(size[0] * k), round(size[1] * k); im, p = blank(w, h); sz = (w, h); at = ((51 + (frame % 2) * .6) * k, h / 2 + (.5 if frame in (1, 2) else 0) * k); s = 1.12 * k
    for y in range(h):          # the jet
        for x in range(int(at[0] - 20 * s)):
            lx = (at[0] - 22 * s - x) / k; ly = (y + .5 - at[1]) / k; long = 25 + 3 * math.sin(frame * 2.1); t = lx / long
            if t > 1 or lx < -3: continue
            half = (7.4 * (1 - t) ** .8 + .4) * (1 + .12 * math.sin(lx * .9 + frame * 2.4)); v = 1 - abs(ly + math.sin(lx / 3.2 + frame * 1.9) * 1.1 * t) / half - .6 * t * loopy(lx / 4 + frame * 1.5, ly / 2 + 5, 7, 0, 0)
            if v > 0: p[x, y] = JET[0] if v < .16 else JET[1] if v < .36 else JET[2] if v < .58 or t > .6 else JET[3] if v < .8 or t > .32 else JET[4]
    sh = Shape(w, h)
    def to(x, y): return (at[0] + x * s, at[1] + y * s)
    sh.limb(to(-21, 0), to(-12.5, 0), 7.8 * s, 8.6 * s, 0)           # the cuff, wide, with a rim
    sh.limb(to(-21.5, -4), to(-21.5, 4), 5.6 * s, 5.6 * s, 6); sh.limb(to(-11.5, 0), to(-8.5, 0), 7.0 * s, 6.6 * s, 7)
    for a, b, ra, rb, g in placed(fist_parts()[1:], at, 0, s, 1, 8): sh.limb(a, b, ra, rb, g)
    sh.limb(to(10.2, -8.2), to(10.2, 7.2), 2.7 * s, 2.5 * s, 20)          # brass over the knuckles
    for y in range(h):
        for x in range(w):
            i = y * w + x; g = sh.g[i]
            if g < 0: continue
            tone = steel_tone(sh, i, g == 20); lx, ly = (x + .5 - at[0]) / s, (y + .5 - at[1]) / s
            if tone not in (STEEL[0], STEEL[1]) and g != 20:
                if (g == 8 and (abs(lx + 1.5 + ly * .12) < .55 or abs(lx - 3.2) < .5)) or (9 <= g <= 12 and abs(lx - 5.2) < .5) or (g == 0 and abs(lx + 16.5) < .45 and abs(ly) > 7.4): tone = STEEL[1]         # plates
                elif g in (0, 8) and ly > 2.5 and tone != STEEL[5]: tone = STEEL[max(1, STEEL.index(tone) - 1)]
            if g == 20 and tone == BRASS[3] and k > .6 and frac((ly + 8.2) / 5.15) > .5: tone = BRASS[2]
            p[x, y] = tone
    for j in range(4 if k > .6 else 0):          # rivets on the cuff and on the back of the hand
        for x, y in (to(-16.5, -6.3 + 4.2 * j), to(-2.5 + (j % 2) * 1.5, -8.6 + 3.4 * j) if j < 3 else to(-16.5, 6.3)):
            put(p, sz, int(x), int(y), STEEL[5], True); put(p, sz, int(x) + 1, int(y), STEEL[4], True); put(p, sz, int(x), int(y) + 1, STEEL[1], True); put(p, sz, int(x) + 1, int(y) + 1, STEEL[0], True)
    for j in range(3 if k > .6 else 0):          # wind tears past it
        y = int(at[1] + (j - 1) * 15 * k + (frame * 3 + j * 5) % 4 - 2); x0 = int(at[0] - (4 + (frame * 9 + j * 13) % 22) * k)
        for q in range(9 + j * 2): put(p, sz, x0 - q, y, veil(STEEL[5] if q < 5 else STEEL[4], 170 if q < 6 else 110))
    return tidy(im, 3)


def fist_chain(direction, count=16):
    """One link of its chain, lying along the way it points."""
    side = 14; im, p = blank(side, side); a = direction * TAU / count; c, s = math.cos(a), math.sin(a)
    for y in range(side):
        for x in range(side):
            dx, dy = x + .5 - side / 2, y + .5 - side / 2; u, v = dx * c + dy * s, -dx * s + dy * c; d = math.hypot(max(0, abs(u) - 2.5), v)
            if not 1.5 < d <= 4.1: continue
            p[x, y] = STEEL[0] if d > 3.25 or d < 2.0 else STEEL[5] if dx + dy < -2.4 else STEEL[2] if dx + dy > 2.6 else STEEL[4] if dx + dy < 0 else STEEL[3]
    return im


def iron_hit(frame, size=(52, 52), seed=4):
    """Where the gauntlet strikes: a few splinters of metal light of very different length, rivets fly, its middle stays open."""
    w, h = size; im, p = blank(w, h); rng = random.Random(seed); out = (9, 15, 19, 22, 24, 25)[frame]; hole = (0, .16, .28, .4, .54, .68)[frame]; fat = (3.0, 3.8, 3.5, 3.0, 2.4, 1.7)[frame]
    shards = [(j * TAU / 7 + rng.uniform(-.2, .2), (1.0, .5, .82, .4, .94, .56, .7)[j], rng.uniform(.7, 1.2)) for j in range(7)]
    for y in range(h):
        for x in range(w):
            dx, dy = x + .5 - w / 2, y + .5 - h / 2; far = math.hypot(dx, dy); best = -1
            for a, long, wide in shards if frame else ():
                u = (dx * math.cos(a) + dy * math.sin(a)) / (out * long); v = -dx * math.sin(a) + dy * math.cos(a)
                if not hole < u < 1: continue
                t = (u - hole) / (1 - hole); half = fat * wide * math.sin(math.pi * t ** .6) ** .8
                if half > .3: best = max(best, 1 - abs(v) / half)
            if frame < 2: best = max(best, 1 - (abs(dx) * abs(dy)) ** .5 / (2.6, 1.3)[frame] - far / (12, 6)[frame])
            if frame >= 2 and abs(far - out * .62) < 1.1 and around(math.atan2(dy, dx), 9, seed + frame) > .56: best = max(best, .5)          # pieces of a ring
            if best > 0: p[x, y] = STEEL[1] if best < .22 else JET[1] if best < .4 else STEEL[4] if best < .62 else WHITE
    for j in range(4 if frame else 0):          # rivets
        a = j * TAU / 5 + .5 + rng.uniform(-.3, .3); far = out * rng.uniform(.75, 1.0) + 1; x, y = int(w / 2 + math.cos(a) * far), int(h / 2 + math.sin(a) * far - (2 - abs(frame - 2.5)) * 1.5)
        if frame < 5 or j % 2:
            for i, jj, tone in ((0, 0, STEEL[5]), (1, 0, STEEL[4]), (0, 1, STEEL[4]), (1, 1, STEEL[2]), (2, 0, STEEL[1]), (2, 1, STEEL[0]), (0, 2, STEEL[1]), (1, 2, STEEL[0]), (-1, 0, BRASS[2]), (-1, 1, BRASS[1]), (0, -1, BRASS[2]), (1, -1, BRASS[1])): put(p, size, x + i, y + jj, tone, True)
    return tidy(im, 3)


@functools.lru_cache(None)
def dune_parts(size, seed):
    """One patch of iron sand in long soft dunes that all follow the same S. For every pixel: how far out it lies, which dune, where
    across it (0 at its crest, then down its lit side into the trough), how high the dune is there, how far along."""
    w, h = size; mx, my = w / 2, h / 2; out = [None] * (w * h)
    for y in range(h):
        for x in range(w):
            dx, dy = x + .5 - mx, (y + .5 - my) / FLAT; a = math.atan2(dy, dx)
            m = math.hypot(dx, dy) / (101 * (.78 + .22 * around(a, 5, seed))) + .2 * (soft(x / 9, y / 6, seed + 12) - .5)
            q = (dy - 30 * math.sin(dx / 46 + .5) - .16 * dx) / 21 + .7 * soft(x / 44, y / 30, seed + 1); line = math.floor(q)
            high = soft(dx / 34 + line * 3.1, line * 1.7, seed + 2)
            out[y * w + x] = (m, line, frac(q), high, dx / 200 + .5)
    scraps = [(mx - 62, my - 22, 7, 1), (mx + 50, my + 34, 8, 2), (mx + 34, my - 38, 6, 3), (mx - 30, my + 42, 6.5, 4), (mx + 4, my + 4, 6, 5)]
    return out, scraps


def iron_web(frame, size=(208, 150), seed=3):
    """Dark iron sand in soft long dunes that flow along one S: blue-black troughs, steel grey slopes, pale crests. Sparks, orange
    with a blue tail, run along the crests. A few dented scraps of plate and rivets lie half buried in it."""
    w, h = size; im, p = blank(w, h); grown, beat, faded = stage(frame, 4, 4); parts, scraps = dune_parts(size, seed); limit = min(1, grown * 1.04) * (1, .8, .55)[faded]
    for i, (m, line, across, high, along) in enumerate(parts):
        x, y = i % w, i // w
        if m + faded * .2 * (soft(x / 8, y / 5, seed + 60) - .3) > limit: continue
        young = grown < 1 and m > limit - .12; dune = high > .3; full = clamp((high - .3) * 6); grain = noise(x, y // 2, seed + 7)          # a dune runs out to a point at both ends
        if m > limit - .035: tone = IRON[0]
        elif m > limit - .075: tone = IRON[2] if not young else IRON[5]          # a pale steel edge around the patch
        elif not dune: tone = IRON[2] if grain > .86 else IRON[1]
        elif across < .1 * full: tone = IRON[5] if high > .44 else IRON[4]          # the crest
        elif across < .3 * full: tone = IRON[4] if across < .19 * full and grain > .25 else IRON[3]
        elif across < .58 * full: tone = IRON[3] if grain > .8 else IRON[2]
        elif across > 1 - .15 * full: tone = IRON[0]          # the shade before the next crest
        else: tone = IRON[1] if grain < .85 else IRON[2]
        if beat is not None and dune and across < .15 * full and high > .4:          # a spark runs along the crest
            run = frac(along * 2.3 + line * .37 - beat / 4)
            if run < .2: tone = BOLT[5] if run > .17 else BOLT[3] if run > .14 else BOLT[2] if run > .1 else JET[2] if run > .05 else JET[1]
        if young and tone in (IRON[3], IRON[4]): tone = IRON[5]
        p[x, y] = tone if faded < 2 else veil(tone, 170)
    im = tidy(tidy(im, 4), 4); p = im.load()
    def far(x, y): return parts[min(h - 1, max(0, int(y))) * w + min(w - 1, max(0, int(x)))][0]
    for sx, sy, r, n in scraps:          # dented scraps of plate, their lower half under the sand
        if far(sx, sy) > limit - .14 or faded == 2: continue
        for y in range(int(sy - r), int(sy + r * .2) + 1):
            for x in range(int(sx - r * 1.5), int(sx + r * 1.5) + 1):
                dx, dy = x + .5 - sx, y + .5 - sy; u, v = dx * .92 + dy * .4 * (n % 2 * 2 - 1), dy; d = max(abs(u) / (r * 1.15), abs(v) / (r * .62)) + .3 * (soft(x / 3, y / 3, n) - .5)
                if dy > r * .12 + 1.6 * math.sin(x / 2.2 + n): continue          # the sand has drifted over it
                if d < .8: put(p, size, x, y, STEEL[1] if math.hypot(u + 1, v + 1) < r * .28 else STEEL[5] if d > .62 and v < -r * .2 else STEEL[4] if u + v * 2 < 0 else STEEL[3], True)
                elif d < 1: put(p, size, x, y, STEEL[0], True)
        put(p, size, int(sx - r * .8), int(sy - r * .3), BRASS[3], True); put(p, size, int(sx - r * .8), int(sy - r * .3) + 1, STEEL[0], True)
    for j in range(9):          # rivets
        x, y = int(w * (.16 + .68 * noise(j, 21))), int(h * (.2 + .6 * noise(j, 22)))
        if far(x, y) < limit - .14 and faded < 2 and p[x, y][3] and p[x, y] not in STEEL: put(p, size, x, y, STEEL[5], True); put(p, size, x + 1, y, STEEL[4], True); put(p, size, x, y + 1, IRON[0], True); put(p, size, x + 1, y + 1, IRON[0], True)
    if beat is not None:
        for j in range(5):
            x, y = int(w * (.16 + .68 * noise(j, frame, 11))), int(h * (.18 + .64 * noise(j, frame, 12)))
            if p[x, y][3] == 255 and parts[y * w + x][2] < .2: spark(p, size, x, y - 1, j % 2 == 0, BOLT[2] if j % 2 else JET[2])
    return im


def pictures():
    """name: (cells, directions, pictures per second, loops, varied)"""
    return {
        "bolt_fist": ([bolt_fist(i) for i in range(4)], 1, 14, True), "bolt_slam": ([bolt_slam(i) for i in range(12)], 1, 14), "fist_crater": ([fist_crater(i) for i in range(9)], 1, 10),
        "root_fist": ([root_fist(i) for i in range(12)], 1, 12), "root_fist_web": ([root_fist_web(i) for i in range(10)], 1, 9),
        "double_fist": ([double_fist(i) for i in range(12)], 1, 10), "split_rock": ([split_rock(i) for i in range(12)], 1, 13), "breaker_web": ([breaker_web(i) for i in range(10)], 1, 10),
        "iron_fist": ([iron_fist(i) for i in range(4)], 1, 12, True), "fist_chain": ([fist_chain(i) for i in range(16)], 16, 1), "iron_hit": ([iron_hit(i) for i in range(6)], 1, 16),
        "iron_web": ([iron_web(i) for i in range(10)], 1, 10),
    }


def icons():
    """For cards and lists, at most 48 pixels wide and high."""
    return {"ELECTRIC+FIGHTING": cropped(bolt_fist(1, .42)), "FIGHTING+GRASS": cropped(root_fist(5, .56)),
            "FIGHTING+ROCK": cropped(double_fist(5, .38)), "FIGHTING+STEEL": cropped(iron_fist(0, .64))}
