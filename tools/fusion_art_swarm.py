"""More pictures of fused attacks for fusion_art.py: the bolt beetle, the frost moth, the amber curse and the desert plague.

All of them are drawn by this file, nothing comes from the games. The insects are strands that get thin towards their ends, laid
over each other and lit from the upper left. The grounds each have a build of their own: current that flows round burnt islands
like a river round stones, hoarfrost that grows as the veins of four wings, resin that creeps in fingers, dunes in crescents."""
import functools, math, pathlib, random, sys
from PIL import Image

sys.dont_write_bytecode = True
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from fusion_art import lerp, noise, outlined, ramp, smooth
from fusion_art_tree import Field, Wood, colonise, put, relaxed, tidy
from fusion_art_spirits import glaze, soft, stroke, veil

TAU = math.tau
NONE = (0, 0, 0, 0)
WHITE = (255, 255, 255, 255)
FLAT = .72           # the ground is seen from above at an angle: this much as high as wide
# From the line around it to the light.
SHELL = ramp("080a18 121a3c 1e2e64 34508c 5c84c4 a8d0f8")
VOLT = ramp("4a2800 a86400 f0a800 ffd82c fff27c ffffd8")
CHAR = ramp("140e10 2a1c1c 46302c 6a4a40")
ICE = ramp("142c6c 2858a8 4c8cd8 8cc4f0 c8e8fc f4fcff")
HONEY = ramp("3c1402 7a3006 b8600a e89818 ffc840 ffe88c fffbe0")
SLAB = ramp("14121c 2a2834 44424e 64626c")
DUST = ramp("4a2a10 86541e c0883a e4b860 f8dc94 fff4cc")
HOPPER = ramp("1c2408 4a5c14 86a028 c4d450 f0f49c")
STRAW = ramp("3a2408 7a5418 b08a34 dcc070")


def clamp(v, a=0.0, b=1.0): return a if v < a else b if v > b else v
def ease(v): v = clamp(v); return v * v * (3 - 2 * v)
def frac(v): return v - math.floor(v)
def blank(w, h): im = Image.new("RGBA", (w, h)); return im, im.load()
def bare(im): return im.point([*range(256)] * 3 + [255 if a == 255 else 0 for a in range(256)])
def cropped(im): return im.crop(im.getbbox())
def turned(x, y, a): c, s = math.cos(a), math.sin(a); return x * c - y * s, x * s + y * c


def stage(frame, grow, beat):
    """How far a ground picture has grown (0 to 1), which picture of its loop it shows, how far it has faded (0, 1, 2)."""
    if frame < grow: return (frame + 1) / grow, None, 0
    return 1.0, (frame - grow if frame < grow + beat else None), max(0, frame - grow - beat + 1)


def lobed(a, seed, deep=.36):
    """A shore that is no circle: how far it lies from the middle in this direction, 1 at most."""
    v = .5 * math.sin(2 * a + TAU * noise(seed, 1)) + .3 * math.sin(3 * a + TAU * noise(seed, 2)) + .2 * math.sin(5 * a + TAU * noise(seed, 3)) + .1 * math.sin(9 * a + TAU * noise(seed, 4))
    return 1 - deep * (.5 - .5 * v)


def scatter(rng, count, radius, seed, apart, reach=.8, deep=.36, least=0.0):
    """Places in a pool that keep their distance."""
    found = []; tries = 0
    while len(found) < count and tries < 4000:
        tries += 1; a = TAU * rng.random(); far = math.sqrt(rng.uniform(least * least, 1)) * reach * radius * lobed(a, seed, deep); x, y = math.cos(a) * far, math.sin(a) * far
        if all(math.hypot(x - u, y - v) > apart for u, v in found): found.append((x, y))
    return found


def plot(a, b):
    """The pixels of a straight line."""
    (x0, y0), (x1, y1) = a, b; n = max(1, int(max(abs(x1 - x0), abs(y1 - y0)) + .5))
    return [(int(math.floor(x0 + (x1 - x0) * i / n)), int(math.floor(y0 + (y1 - y0) * i / n))) for i in range(n + 1)]


def arc(p, size, points, glow, core=WHITE):
    """A thin flash through these points: a white thread with a glowing skin."""
    line = [q for a, b in zip(points, points[1:]) for q in plot(a, b)]
    for x, y in line:
        for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1)): put(p, size, x + i, y + j, glow, True)
    for x, y in line: put(p, size, x, y, core, True)


def jagged(rng, a, b, bend, piece=5.0):
    """A torn line from a to b."""
    n = max(2, round(math.hypot(b[0] - a[0], b[1] - a[1]) / piece)); nx, ny = -(b[1] - a[1]) / (n * piece), (b[0] - a[0]) / (n * piece); out = [a]
    for i in range(1, n): k = rng.uniform(-bend, bend); out.append((lerp(a[0], b[0], i / n) + nx * k, lerp(a[1], b[1], i / n) + ny * k))
    return out + [b]


# Bolt beetle ----------------------------------------------------------------------------------------------------------------------
ARMOUR = {0: (veil(ICE[1], 150), veil(ICE[3], 150), veil(ICE[4], 150), veil(VOLT[5], 170), veil(ICE[4], 150)), 1: (SHELL[0], SHELL[0], SHELL[1], SHELL[3], SHELL[1]),
          2: (SHELL[0], SHELL[1], SHELL[2], SHELL[5], SHELL[3]), 3: (SHELL[0], SHELL[1], (40, 34, 110, 255), (150, 150, 240, 255), (66, 60, 150, 255)), 4: (SHELL[0], SHELL[2], SHELL[3], SHELL[5], SHELL[4])}


def bolt_beetle(direction, frame, size=(52, 46), k=1.0):
    """A stag beetle seen from above that flies where it looks: wing cases held open, the wings below them a blur, its seams and
    the rings of its abdomen glow, and current jumps between its mandibles."""
    w, h = size; a = TAU * direction / 8; mx, my = w / 2, h / 2; rng = random.Random(direction * 9 + frame)
    def at(u, v): x, y = turned((u - 2.5) * k, v * k, a); return mx + x, my + y
    f = Field(w, h); glow = Field(w, h); flap = (-.3, .1, .42, .08)[frame]; lift = (.04, -.04, .04, -.04)[frame]
    for s in (-1, 1):
        for turn, long in ((1.75 + flap, 17), (2.25 + flap * .6, 12)):          # the wings: a blur
            stroke(f, [at(-1, s * 3), at(-1 + math.cos(turn) * long * .55, s * (3 + math.sin(turn) * long * .55)), at(-1 + math.cos(turn) * long, s * (3 + math.sin(turn) * long))], [1.2 * k, 4.2 * k, 1.0], 0, 0, 6)
        for u, reach, back in ((6, 6.5, 2.5), (1.5, 8, -1), (-3, 8, -5)):          # legs, drawn in
            stroke(f, [at(u, s * 4), at(u + back * .3, s * reach), at(u + back, s * (reach + 2.2))], [.7, .6, .4], 1, 1, 4)
    stroke(f, [at(3, 0), at(-4, 0), at(-10, 0), at(-15.5, 0)], [4.4 * k, 5.8 * k, 4.8 * k, 1.2], 2, 2, 6)          # the abdomen
    for s in (-1, 1):          # the wing cases
        turn = 2.12 + lift; stroke(f, [at(2.5, s * 3.6), at(2.5 + math.cos(turn) * 7, s * (3.6 + math.sin(turn) * 7)), at(2.5 + math.cos(turn + .16) * 15.5, s * (3.6 + math.sin(turn + .16) * 15.5))], [2.2 * k, 4.6 * k, 1.3], 3, 3, 6)
        stroke(glow, [at(2.5 + math.cos(turn) * 2, s * (3.6 + math.sin(turn) * 2)), at(2.5 + math.cos(turn + .2) * 13, s * (3.6 + math.sin(turn + .2) * 13))], [.5, .5], 0, 0)
    stroke(f, [at(5, -3.4), at(5.6, 0), at(5, 3.4)], [3.5 * k, 4.3 * k, 3.5 * k], 4, 2, 4)          # the shield
    stroke(f, [at(10, -1.6), at(10, 1.6)], [2.7 * k, 2.7 * k], 5, 2)
    tips = []
    for s in (-1, 1):          # the mandibles
        stroke(f, [at(11, s * 2.4), at(14.5, s * 6.4), at(18.8, s * 7), at(22.2, s * 4.4)], [1.9 * k, 1.6 * k, 1.2 * k, .5], 6, 4, 8); stroke(f, [at(16.2, s * 5.6), at(16.8, s * 2.8)], [1.0, .4], 6, 4)
        tips.append(at(21.4, s * 4.4)); stroke(glow, [at(10.6, s * 3.2), at(11, s * 3.3)], [.6, .6], 1, 0)
    for j, (u, half) in enumerate(((-2.5, 4.2), (-6, 4.4), (-9.5, 3.5), (-12.6, 2.2))): stroke(glow, [at(u, -half), at(u - .8, 0), at(u, half)], [.45, .5, .45], 0, 0, 4)
    stroke(glow, [at(7.6, -3.2), at(8.2, 0), at(7.6, 3.2)], [.4, .45, .4], 0, 0, 4)
    im, p = blank(w, h); glaze(p, f, ARMOUR); hot = frame % 2
    glaze(p, glow, {0: (None, VOLT[2], VOLT[4] if hot else VOLT[3], VOLT[5] if hot else VOLT[4], WHITE)})
    middle = at(19.4 + rng.uniform(-1.4, 1.6), rng.uniform(-1.6, 1.6)); arc(p, size, [tips[0], *jagged(rng, tips[0], middle, 1.4, 2.5)[1:-1], middle, *jagged(rng, middle, tips[1], 1.4, 2.5)[1:-1], tips[1]], VOLT[3] if hot else VOLT[2])
    return im


FORK = {0: (SHELL[1], VOLT[2], VOLT[3], VOLT[3], VOLT[4]), 1: (VOLT[4], VOLT[5], WHITE, WHITE, WHITE)}


def forked(f, rng, pts, r, least=.35):
    """A flash: a yellow skin with a dark line, a white thread in it."""
    n = len(pts) - 1; radii = [lerp(r, least, i / n) for i in range(n + 1)]
    stroke(f, pts, [v + .75 for v in radii], 0, 0, 2); stroke(f, pts, radii, 1, 1, 2)


def beetle_shock(frame, size=(56, 56), seed=5):
    """A discharge: torn forks jump out of a white knot, branch, flicker and break into pieces."""
    w, h = size; mx, my = w / 2, h / 2; f = Field(w, h); far = (.4, .78, 1, 1, 1, 1, 1)[frame]; r = (.9, 1.1, 1.1, .9, .7, .55, .4)[frame]; first = (0, 0, 0, 0, .25, .5, .72)[frame]; knot = (3.4, 4.2, 3.2, 0, 0, 0, 0)[frame]
    for j in range(6):
        rng = random.Random(seed * 31 + j + (100 if frame in (3, 5) else 0)); a = TAU * (j + .15 + .7 * noise(j, seed)) / 6; long = (15 + 11 * noise(j, seed, 2)) * far; at = (mx, my); pts = [at]; kinks = max(3, int(long / 4.5))
        for i in range(kinks): b = a + rng.uniform(-.75, .75); at = (at[0] + math.cos(b) * long / kinks, at[1] + math.sin(b) * long / kinks * .92); pts.append(at)
        start = int(first * kinks + noise(j, frame, 3) * 1.2)
        if len(pts) - start >= 2: forked(f, rng, pts[start:], r * (1.2 if j % 2 else .9))
        for at_knot in ((kinks // 2, kinks - 1) if j % 2 else (kinks // 3 + 1,)):          # the forks
            if at_knot < start or frame == 0 or (frame > 4 and noise(j, frame, at_knot) < .4): continue
            b = a + (1 if rng.random() < .5 else -1) * rng.uniform(.6, 1.1); at = pts[at_knot]; side = [at]
            for i in range(3): b += rng.uniform(-.6, .6); at = (at[0] + math.cos(b) * (3.2 + far * 1.4), at[1] + math.sin(b) * (3.2 + far * 1.4)); side.append(at)
            forked(f, rng, side, r * .6)
    if knot:
        for i in range(7): b = TAU * i / 7 + frame; f.stamp(mx + math.cos(b) * knot * .5, my + math.sin(b) * knot * .5, knot * (.5 + .35 * noise(i, frame)), 0, 0, 0)
        f.stamp(mx, my, knot * .8, 0, 1, 1)
    im, p = blank(w, h); glaze(p, f, FORK)
    return tidy(im, 3)


@functools.lru_cache(None)
def beetle_parts(size, radius, seed):
    """The ground with current: burnt islands, and threads of current that are carried by a flow which runs one way, winds and
    parts round the islands like water round stones. Threads that meet run on as one. Gives back, for every pixel, how far out it
    lies and its island, and the field of the threads."""
    w, h = size; mx, my = w / 2, h / 2; rng = random.Random(seed); turn = -.5
    isles = [(x, y, radius * rng.uniform(.09, .15), rng.randrange(99)) for x, y in scatter(rng, 6, radius, seed, radius * .44, .74, .4, .2)]
    def isle_at(dx, dy):
        best = (9, 0, 0, 0)
        for x, y, r, j in isles:
            ex, ey = dx - x, dy - y; far = math.hypot(ex * .78, ey) or 1e-6; d = far / (r * (.62 + .76 * soft(math.atan2(ey, ex) * 1.9 + 9, j, j)))
            if d < best[0]: best = (d, j, ex / far, ey / far)
        return best
    def shore(dx, dy): return math.hypot(dx, dy) / (radius * lobed(math.atan2(dy, dx), seed, .4))
    def flow(dx, dy):
        a = turn + (soft(dx / 34 + 50, dy / 34 + 50, seed) - .5) * 3.0; vx, vy = math.cos(a), math.sin(a); d, _, nx, ny = isle_at(dx, dy)
        if d < 2.3: k = ease((2.3 - d) / 1.2); dot = vx * nx + vy * ny; vx -= k * dot * nx; vy -= k * dot * ny; n = math.hypot(vx, vy) or 1; vx /= n; vy /= n
        return vx, vy
    taken = {}; lines = []
    for sx, sy in scatter(rng, 80, radius, seed + 1, radius * .1, .92, .4):
        if isle_at(sx, sy)[0] < 1.2 or any((int(sx / 4) + i, int(sy / 4) + j) in taken for i in (-1, 0, 1) for j in (-1, 0, 1)): continue
        halves = []
        for way in (1, -1):
            x, y = sx, sy; pts = []
            for step in range(int(radius * rng.uniform(.3, .62) / 2)):
                vx, vy = flow(x, y); x += vx * 2 * way; y += vy * 2 * way
                if shore(x, y) > .97 or isle_at(x, y)[0] < 1.08: break
                pts.append((x, y))
                if taken.get((int(x / 4), int(y / 4)), len(lines)) != len(lines): break          # it runs into another one
            halves.append(pts)
        pts = halves[1][::-1] + [(sx, sy)] + halves[0]
        if len(pts) < 7: continue
        for x, y in pts: taken.setdefault((int(x / 4), int(y / 4)), len(lines))
        lines.append(pts)
    f = Field(w, h)
    for j, pts in enumerate(lines):
        thick = min(2.1, .8 + len(pts) * .035); stroke(f, [(mx + x, my + y * FLAT) for x, y in pts[::2] + pts[-1:]], [.35, thick * .7, thick, thick * .75, .35], j % 5, j, 6)
    out = []
    for py in range(h):
        for px in range(w):
            dx, dy = px + .5 - mx, (py + .5 - my) / FLAT; u = shore(dx, dy) + (soft(px / 9 + seed, py / 7, seed + 5) - .5) * .1
            if u > 1.06: out.append(None); continue
            d, j, nx, ny = isle_at(dx, dy); fine = soft(px / 2.6, py / 2.6, seed + 2)
            out.append((u, (d + (fine - .5) * .26, j, nx * math.cos(turn) + ny * math.sin(turn), soft(px / 5 + j, py / 5, seed + 3)) if d < 1.1 else None, fine))
    return out, f


def beetle_web(frame, size=(176, 126), radius=86, seed=14):
    """Ground veined by current: yellow threads that flow one way and part round dark burnt islands. 0-3 it spreads from the
    middle, 4-7 packets of light run along the threads (loop), 8-9 it goes out and the islands cool."""
    grown, beat, fade = stage(frame, 4, 4); w, h = size; parts, f = beetle_parts(size, radius, seed); im, p = blank(w, h); V = VOLT
    ph = (beat if beat is not None else frame) / 4; reach = grown ** .8 if grown < 1 else 9
    for i, cell in enumerate(parts):
        if not cell: continue
        u, isle, fine = cell
        if u > min(1, reach): continue
        c = None; front = grown < 1 and u > reach - .1; d = f.d[i]
        if d <= 1 and (fade < 2 or f.r[i] > 1.2):
            rr = f.r[i] * (1, .7, .5)[fade]; inside = d + f.r[i]; run = frac(f.t[i] / 55 + f.id[i] * .37 - ph) if not fade else 1
            if inside > rr + 1: c = None
            elif inside > rr: c = V[0] if not fade else veil(V[0], 170)
            elif fade == 2: c = veil(V[1], 170)
            elif fade: c = V[2] if inside < rr - .8 else V[1]
            elif front or (run < .22 and inside < rr - .5): c = WHITE
            elif run < .3: c = V[5] if inside < rr - .5 else V[4]
            else: c = V[4] if inside < rr - 1.1 else V[3] if f.d[max(0, i - w)] <= 0 or rr < 1.2 else V[2]
        if not c and isle and isle[0] < 1:
            d, j, hit, crack = isle; lick = soft(i % w / 4 + j, ph * 4 + j, j)
            if fade == 2: c = veil(CHAR[1], 170) if d < .8 else None
            elif d > .86: c = (V[3] if lick > .5 else V[2]) if hit < -.15 and not fade else CHAR[0]          # it glows where the current hits it
            elif abs(crack - .5) < .035 and d < .8: c = (V[3] if lick > .6 else V[2] if d < .5 else V[1]) if not fade else V[0]
            else: c = CHAR[3] if fine > .8 and d < .6 else CHAR[2] if fine > .56 else CHAR[1] if fine > .28 else CHAR[0]
            if front and c: c = V[5]
        if c: p[i % w, i // w] = c
    return tidy(im, 3)


# Frost moth ----------------------------------------------------------------------------------------------------------------------
FUR = {0: (ICE[1], ICE[3], ICE[4], WHITE, ICE[5]), 1: (ICE[0], ICE[0], ICE[1], ICE[2], ICE[1]), 2: (ICE[1], ICE[4], ICE[5], WHITE, WHITE), 3: (ICE[1], ICE[2], ICE[3], ICE[5], ICE[4])}
# Where it starts, where it points, how long, how wide before and behind its axis, how round, where its eye lies and how large.
FORE = (3, -4, -.64, 60, 9, 21, .78, .8, .64, .22, 6.6)
HIND = (3, 3, .93, 35, 14, 11, .9, .6, .56, -.05, 5.2)
TAIL = ((22, 30), (26, 36), (27.5, 42), (26, 47))


def wing(px, py, spec, k, grown, tilt, seed):
    """One pixel of a wing of frosted glass: veins, panes that let the ground through, an eye, a scalloped dark edge."""
    rx, ry, turn, long, lead, trail, bulge, power, eye_t, eye_q, eye_r = spec; long *= grown; c, s = math.cos(turn + tilt), math.sin(turn + tilt)
    dx, dy = px - rx, py - ry; a = dx * c + dy * s; t = a / long
    if not 0 < t < 1: return None
    b = -dx * s + dy * c; side = (lead if b < 0 else trail) * grown; full = side * math.sin(math.pi * t ** bulge) ** power
    if abs(b) > full: return None
    q = b / side; e = min(full - abs(b), a * .8, (1 - t) * long * .7) * k
    if e < 1.15: return ICE[1]
    if e < 2.3 + 1.3 * math.sin(a * 1.1 + (2 if b < 0 else 0)): return ICE[2] if e < 2.2 else ICE[3]          # scallops
    ex, ey = a - eye_t * long, b - eye_q * side; de = math.hypot(ex, ey) / (eye_r * grown)
    if de < 1.18:
        if de > 1: return ICE[1]
        if de > .8: return ICE[5]
        if ex < -.2 * eye_r and ey < 0 and de < .5 and de > .2: return WHITE
        return ICE[0] if de < .45 else ICE[1] if de < .62 or ex + ey > 0 else ICE[2]
    vein = q * 2.6 + .5 + .22 * math.sin(t * 5); near = abs(frac(vein) - .5) * side / 2.6 * k
    if near < .62 and t > .1: return WHITE
    fine = soft(px / 2.3 + seed, py / 2.3, seed); pane = noise(math.floor(vein), math.floor(t * 6 + .3 * math.floor(vein)), seed)
    if abs(t - .86 - .03 * math.sin(q * 9)) < .035: return ICE[3]          # a band near the tip
    if t < .3: return ICE[5] if fine > .5 else ICE[4]
    if pane > .74 and t > .42 and fine < .8: return None
    if fine > .68: return ICE[5]
    return ICE[4] if t < .46 or pane < .22 else veil(ICE[4], 170) if pane < .5 else veil(ICE[3], 150)


def frost_moth(frame, size=(128, 100), k=1.0, seed=3):
    """A huge pale moth seen from the front. 0-3 it opens its wings out of ice crystals, 4-9 it beats them slowly and frost
    trickles from them (loop), 10-11 it breaks into snow."""
    w, h = size; mx, my = w / 2, h * .5; im, p = blank(w, h)
    grown = (.34, .6, .84, 1)[frame] if frame < 4 else 1; s = (.5, .7, .88, 1, 1, .93, .8, .68, .8, .93, 1, 1)[frame]; tilt = (1 - s) * -.5; bob = (0, 0, 0, 0, 0, -1, -2, -2, -1, 0, 0, 0)[frame]
    snow = max(0, frame - 9); drop = snow * 4
    for y in range(h):
        for x in range(w):
            px, py = abs(x + .5 - mx) / (k * s), (y + .5 - my - bob - drop) / k
            if snow and soft(x / 4.5 + 7, (y - drop) / 4.5, seed + snow) < (.5, .7)[snow - 1]: continue
            c = wing(px, py, FORE, k, grown, tilt, seed) or wing(px, py, HIND, k, grown, -tilt * .6, seed + 1)
            if not c and grown > .8:          # the tails of the lower wings
                for (x0, y0), (x1, y1), r0, r1 in zip(TAIL, TAIL[1:], (2.7, 2.1, 1.5), (2.1, 1.5, .7)):
                    ex, ey = x1 - x0, y1 - y0; u = clamp(((px - x0) * ex + (py - y0) * ey) / (ex * ex + ey * ey)); d = (math.hypot(px - x0 - ex * u, py - y0 - ey * u) - lerp(r0, r1, u)) * k
                    if d < 1: c = ICE[1] if d > 0 else ICE[5] if d < -1 else ICE[4]; break
            if c:
                if snow: c = ICE[2] if c == ICE[1] else ICE[5] if c[3] == 255 and c != ICE[0] else veil(ICE[4], 170)
                p[x, y] = c
    f = Field(w, h)
    def at(u, v): return mx + u * k, my + bob + v * k
    if snow < 2:
        for sx in (-1, 1) if not snow else ():          # feelers like feathers
            stem = smooth([(sx * 1.5, -11), (sx * 5, -19), (sx * 11, -26), (sx * 18, -29)], 4); n = len(stem) - 1
            if not snow: stroke(f, [at(*q) for q in stem[::4] + stem[-1:]], [.7, .6, .4], 3, 2, 4)
            for i in range(2, n, 2):
                (x0, y0), (x1, y1) = stem[i - 1], stem[i + 1]; far = math.hypot(x1 - x0, y1 - y0) or 1; nx, ny = -(y1 - y0) / far, (x1 - x0) / far; long = (4.2 * math.sin(math.pi * i / n) ** .6 + .8) * (1 if not snow else .6)
                for way in (-1, 1): stroke(f, [at(*stem[i]), at(stem[i][0] + nx * long * way + sx * .8, stem[i][1] + ny * long * way)], [.45, .35], 2, 2)
        if not snow:
            stroke(f, [at(0, 3), at(0, 10), at(0, 17), at(0, 23)], [3.7 * k, 3.3 * k, 2.3 * k, .7], 4, 0, 4)          # the body, in fur
            for v in (8, 12, 16): stroke(f, [at(-2.6 + (v - 8) * .18, v), at(2.6 - (v - 8) * .18, v)], [.4, .4], 5, 3)
            for i in range(9): a = TAU * i / 9; f.stamp(*at(math.cos(a) * 3.4, -3 + math.sin(a) * 3), (2.6 + noise(i, seed)) * k, 0, 6, 0)
            f.stamp(*at(0, -3), 4.6 * k, 0, 6, 0); f.stamp(*at(0, -9.6), 3.1 * k, 0, 7, 0)
            for sx in (-1, 1): f.stamp(*at(sx * 2.3, -10.2), 1.25 * k, 0, 8, 1)
    if frame < 3:          # the crystals it comes out of
        rng = random.Random(seed)
        for j in range((9, 7, 4)[frame]):
            a = TAU * (j + rng.random() * .6) / 9; near = (5, 14, 26)[frame] + rng.uniform(0, 5); long = rng.uniform(9, 16) * (1, .8, .55)[frame]; x0, y0 = math.cos(a) * near, math.sin(a) * near * .8 + 4
            stroke(f, [at(x0, y0), at(x0 + math.cos(a) * long * .45, y0 + math.sin(a) * long * .45), at(x0 + math.cos(a) * long, y0 + math.sin(a) * long)], [.5, 2.3 * k, .4], 9 + j, 3 if j % 2 else 2, 2)
    glaze(p, f, FUR)
    if 4 <= frame < 10:          # frost trickles
        for j in range(12):
            x = int(mx + (noise(j, seed, 1) - .5) * 96 * k); t = (frame - 4 + j * 5) % 6; y = int(my + 4 + noise(j, seed, 2) * 16 + t * 5.5 + abs(x - mx) * .12)
            if abs(x - mx) < 7 or y > h - 3: continue
            put(p, size, x, y, WHITE, True); put(p, size, x + 1, y, ICE[4], True); put(p, size, x, y + 1, ICE[3], True)
            put(p, size, x - 1, y, ICE[4], True); put(p, size, x, y - 1, WHITE, True); put(p, size, x, y + 2, ICE[2], True)
    return outlined(tidy(im, 4), ICE[2] if snow == 1 else veil(ICE[2], 170)) if snow else tidy(im, 3)


def looped(x, y, seed, period):
    """Noise without steps that comes round again after `period` in y."""
    i, j = math.floor(x), math.floor(y); u, v = x - i, y - j; u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v); a, b = j % period, (j + 1) % period
    return lerp(lerp(noise(i, a, seed), noise(i + 1, a, seed), u), lerp(noise(i, b, seed), noise(i + 1, b, seed), u), v)


def moth_gust(frame, size=(60, 46), seed=8):
    """A curved veil of ice powder that flies to the right: four sickle streaks behind each other, each shorter and thinner than
    the one before it, torn, with thin ends. Only the first one has a dark blue edge. Crystals flash between them."""
    w, h = size; im, p = blank(w, h); cx, cy = -10.0, h / 2
    for y in range(h):
        for x in range(w):
            dx, dy = x + .5 - cx, y + .5 - cy; r = math.hypot(dx, dy); a = math.atan2(dy, dx)
            for k, (span, thick, back) in enumerate(((.335, 7.0, 0), (.3, 5.2, 13), (.23, 4.2, 25), (.15, 3.2, 35))):
                q = (a - (.03, -.05, .06, -.02)[k]) / span
                if abs(q) >= 1: continue
                outer = 68.5 - back - 9 * q * q * span / .335 + (0, 1, 0, -1, 0, 1)[(frame + k * 2) % 6] * (k > 0); wide = thick * (1 - q * q) ** .8; g = outer - r
                if not 0 <= g < wide: continue
                tear = looped(r / 3.5 + k * 9, q * 5 + k * 3 + frame * (.5 + k * .5), seed + k, (6, 6, 9, 12)[k])
                if tear < (.2, .24, .3, .34)[k] + .2 * g / thick and (k or g > 2.2): continue
                c = (ICE[1] if g < 1.1 else WHITE if g < 3.6 else ICE[5] if g < 5 else ICE[4]) if k == 0 else (ICE[5] if g < 1.6 else ICE[4] if g < 3 or k == 1 else veil(ICE[3], 170)) if k < 3 else (ICE[4] if g < 1.4 else veil(ICE[3], 170))
                p[x, y] = c; break
    im = tidy(im, 4)
    for j in range(7):          # crystals that flash
        if (j + frame) % 3 == 0: continue
        x, y = int(8 + noise(j, seed) * 40), int(7 + noise(j, seed, 1) * 32)
        if not any(p[x + i, y + k][3] for i in (-2, 0, 2) for k in (-2, 0, 2)):
            for i, k in ((1, 0), (-1, 0), (0, 1), (0, -1)): put(p, size, x + i, y + k, ICE[3] if (j + frame) % 3 == 1 else ICE[4], True)
            put(p, size, x, y, WHITE, True)
    return im


GROUND_FORE = (5, -5, -.5, 90, 24, 40, .78, .8, .6, .2, 8)
GROUND_HIND = (5, 6, 1.0, 66, 30, 26, .9, .6, .55, 0, 6.5)


@functools.lru_cache(None)
def moth_parts(size, seed):
    """For every pixel of the hoarfrost wings on the ground: how far along its wing it lies, how far from the rim, how near a
    vein, whether it lies in the eye. The rim is fringed like a feather."""
    w, h = size; mx, my = w / 2, h / 2 - 1; cells = []
    for py in range(h):
        for px in range(w):
            x, y = abs(px + .5 - mx), (py + .5 - my) / FLAT; found = None
            for n, (rx, ry, turn, long, lead, trail, bulge, power, eye_t, eye_q, eye_r) in enumerate((GROUND_FORE, GROUND_HIND)):
                c, s = math.cos(turn), math.sin(turn); dx, dy = x - rx, y - ry; a = dx * c + dy * s; t = a / long
                if not 0 < t < 1: continue
                b = -dx * s + dy * c; side = lead if b < 0 else trail; full = side * math.sin(math.pi * t ** bulge) ** power * (1 - .2 * frac(t * 15 + .4 * abs(b) / side) * min(1, t * 3))
                if abs(b) > full: continue
                q = b / side; vein = q * 3.1 + .5 + .25 * math.sin(t * 5); barb = abs(frac(t * 15 + .4 * abs(b) / side * 3) - .5) * long / 15
                found = (t, full - abs(b), min(abs(frac(vein) - .5) * side / 3.1, 9 if abs(frac(vein) - .5) < .12 or t < .2 else barb + .9), math.hypot(a - eye_t * long, b - eye_q * side) / eye_r, soft(px / 3 + n * 9, py / 3, seed), noise(math.floor(vein), n, seed), math.hypot(x, y) / 100 + (soft(px / 6, py / 6, seed + 3) - .5) * .12); break
            cells.append(found)
    return cells


def moth_web(frame, size=(200, 144), seed=6):
    """Hoarfrost in the shape of a moth's four wings: pale frost that lets the ground through, fine white veins and barbs, a
    fringed dark blue rim, an eye on each. 0-3 it spreads from the middle, 4-7 a glint runs out over it (loop), 8-9 it thaws."""
    grown, beat, fade = stage(frame, 4, 4); w, h = size; im, p = blank(w, h); reach = (.3, .56, .8, 1)[frame] if frame < 4 else 1; glint = (beat + .5) / 4 if beat is not None else -9
    for i, cell in enumerate(moth_parts(size, seed)):
        if not cell: continue
        _, e, vein, eye, fine, pane, t = cell
        if t > reach: continue
        e = min(e, (reach - t) * 90 if reach < 1 else 99); lit = abs(t - glint) < .09
        if fade == 2: c = veil(ICE[4], 110) if vein < .7 or fine > .6 else None
        elif e < 1.2: c = ICE[1] if not fade else veil(ICE[1], 170)
        elif eye < 1.15 and t < reach - .1: c = ICE[1] if eye > 1 else ICE[5] if eye > .78 else WHITE if eye < .4 and fine > .5 else ICE[0] if eye < .45 else ICE[2] if fade else ICE[1]
        elif e < 2.4: c = veil(ICE[2], 170)
        elif vein < .62: c = WHITE if lit or not fade else ICE[4]
        elif lit and fine > .4: c = ICE[5]
        elif reach < 1 and t > reach - .08: c = ICE[5]
        else: c = (veil(ICE[5], 170) if fine > .62 else veil(ICE[4], 170) if pane < .5 else veil(ICE[3], 150)) if not fade else veil(ICE[4], 110) if fine > .35 else None
        if c: p[i % w, i // w] = c
    return im if fade == 2 else tidy(im, 3)


# Amber curse ----------------------------------------------------------------------------------------------------------------------
GEMS = (((-11, -3), (-15, -22), (-9, -45), (1, -57), (10, -47), (14, -24), (11, -3)), ((-20, -1), (-23, -13), (-18, -23), (-12, -13), (-11, -1)), ((10, -1), (13, -16), (19, -25), (23, -12), (20, -1)))
BUG = {0: (HONEY[0], (50, 16, 4, 255), (50, 16, 4, 255), HONEY[1], (50, 16, 4, 255)), 1: (HONEY[2], HONEY[2], HONEY[3], HONEY[3], HONEY[3])}


@functools.lru_cache(None)
def faces(k):
    """The faces of the crystals: a point on each, the way it looks, how much light falls on it."""
    out = []
    for pts in GEMS:
        cx, cy = sum(x for x, _ in pts) / len(pts), sum(y for _, y in pts) / len(pts); some = []
        for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]):
            far = math.hypot(x1 - x0, y1 - y0); nx, ny = (y1 - y0) / far, -(x1 - x0) / far
            if nx * ((x0 + x1) / 2 - cx) + ny * ((y0 + y1) / 2 - cy) < 0: nx, ny = -nx, -ny
            some.append((x0 * k, y0 * k, nx, ny, -(nx * .6 + ny * .8)))
        out.append(some)
    return out


def gem(x, y, k=1.0):
    """A pixel of the crystals: how deep it lies in the one it belongs to, the light on the face nearest to it, which crystal."""
    best = None
    for j, some in enumerate(faces(k)):
        deep, lit = 99, 0
        for x0, y0, nx, ny, light in some:
            d = -((x - x0) * nx + (y - y0) * ny)
            if d < deep: deep, lit = d, light
        if deep > -1 and (best is None or deep > best[0]): best = (deep, lit, j)
    return best


@functools.lru_cache(None)
def bug_inside(w, h, k):
    """The insect in the amber: dark, with its legs spread and its wings laid back."""
    f = Field(w, h); mx, my = w / 2, h - 1 - 28 * k
    def at(u, v): return mx + u * k + .5, my + v * k
    for s in (-1, 1):
        stroke(f, [at(s * 1.5, -2), at(s * 6, 3), at(s * 7, 10)], [1.0, 2.2 * k, .5], 0, 1, 4)          # wings
        for v, reach, end in ((-4, 5.5, -8.5), (-1.5, 6.5, -1), (1, 6, 6)): stroke(f, [at(s * 1.5, v), at(s * reach * .7, v + (end - v) * .3), at(s * reach, end)], [.6, .5, .4], 1, 0, 3)
        stroke(f, [at(s * .8, -8), at(s * 3.4, -11.5)], [.4, .35], 1, 0)
    stroke(f, [at(0, -1), at(0, 4), at(0, 9.5)], [2.0 * k, 2.6 * k, .7], 2, 0, 4); f.stamp(*at(0, -3.4), 2.3 * k, 0, 3, 0); f.stamp(*at(0, -7), 1.7 * k, 0, 4, 0)
    return f


def amber_block(frame, size=(60, 72), k=1.0, seed=4):
    """Resin wells up out of the ground (0-3), hardens into honey-gold crystals with an insect caught inside that glow (4-8),
    cracks (9) and bursts into splinters (10-11)."""
    w, h = size; mx, by = w / 2, h - 1; im, p = blank(w, h); H = HONEY; rng = random.Random(seed)
    burst = max(0, frame - 9); glint = (frame - 3) * 15 - 40
    seeds = [(rng.uniform(-13, 13) * k, rng.uniform(-52, -6) * k) for _ in range(9)] + [(-18 * k, -12 * k), (17 * k, -13 * k)]
    def crystal(x, y):
        g = gem(x, y, k)
        if not g or g[0] < 0: return None
        deep, lit, j = g; bevel = (5.5 if j == 0 else 3.2) * k
        if deep < 1.1: return H[0]
        if deep < bevel: return H[5] if lit > .45 else H[4] if lit > 0 else H[2] if lit < -.45 else H[3]
        if deep < bevel + 1: return H[6] if lit > 0 else H[3]
        band = (x - y * .6) - glint * k
        if 0 < band < 5 * k or 8 * k < band < 10 * k: return WHITE
        return H[5] if soft(x / 5 + 3, y / 7, seed) > .45 or frame == 3 else H[4]
    bug = bug_inside(w, h, k)
    for py in range(h):
        for px in range(w):
            x, y = px + .5 - mx, py + .5 - by; c = None
            mound = (.3, .62, 1, .8, .34)[frame] if frame < 5 else 0
            if mound:          # a mound of resin wells up in lumps and runs off the crystal
                wide = (13 + 9 * mound) * k; lump = soft(px / 6.5 + 5, frame * .9, seed) * 13 + soft(px / 2.8, frame * .6, seed + 3) * 4; top = -(4 + (27 if frame < 3 else 22) * mound * (lump / 17 + .25)) * k * max(0, 1 - (abs(x) / wide) ** 2.6) ** .5
                if abs(x) < wide and y > top and y < -3 * soft(px / 3.5, 7, seed) * k:
                    e = min(y - top, (wide - abs(x)) * 1.2); gloss = soft((px - py * .5) / 4 + frame * 2.5, py / 5, seed + 1)
                    c = H[0] if e < 1.1 else H[5] if e < 2.4 and x < wide * .4 else WHITE if gloss > .76 and x < 6 else H[5] if gloss > .58 else H[2] if x > wide * .5 or gloss < .2 else H[4] if x < -wide * .2 else H[3]
            if c: pass
            elif frame < 3: pass
            elif not burst:
                c = crystal(x, y) if y < -2.5 else None
                if c and frame == 9:          # cracks
                    near = sorted(math.hypot(x - sx, y - sy) for sx, sy in seeds)[:2]
                    if near[1] - near[0] < 1.1: c = H[0]
                    elif near[1] - near[0] < 2.2: c = WHITE
                elif c and frame == 3 and gem(x, y, k)[0] < 2.4: c = WHITE
            else:
                for j, (sx, sy) in enumerate(seeds):          # splinters fly apart and fall
                    ox, oy = sx * (.3, .62)[burst - 1] + (noise(j, seed) - .5) * 5, (sy + 30 * k) * (.26, .45)[burst - 1] + (0, 9)[burst - 1] * k; qx, qy = x - ox, y - oy
                    if math.hypot(qx - sx, qy - sy) > (9, 5.2)[burst - 1] * k or min(range(len(seeds)), key=lambda i: math.hypot(qx - seeds[i][0], qy - seeds[i][1])) != j: continue
                    c = crystal(qx, qy)
                    if c: c = H[0] if any(not crystal(qx + i, qy + n) or math.hypot(qx + i - sx, qy + n - sy) > (9, 5.2)[burst - 1] * k for i, n in ((1, 0), (-1, 0), (0, 1), (0, -1))) else c; break
            if not c and frame < 10:          # the pool it stands in, ragged
                far = math.hypot(x / ((20 + 4 * soft(px / 5, 1, seed)) * k * (min(1, .5 + frame * .25) if frame < 4 else 1)), (y + 1.5) / (4.4 * k))
                if far < 1 and y < -3 * soft(px / 3.5, 7, seed) * k: c = H[0] if far > .8 or y > -1.2 else H[5] if y < -3.5 * k and x < 0 else H[3] if y < -2.2 else H[2]
            if c: p[px, py] = c
    if 3 <= frame <= 9:
        veiled, q = blank(w, h); glaze(q, bug, BUG)
        for py in range(h):
            for px in range(w):
                g = gem(px + .5 - mx, py + .5 - by, k)
                if q[px, py][3] and g and g[2] == 0 and g[0] > 4.5 * k and p[px, py] != WHITE and p[px, py] != H[0]: p[px, py] = q[px, py]
    return tidy(im, 3)


def amber_drop(frame):
    """A drop of resin that wobbles."""
    im, p = blank(14, 14); wide = (3.6, 4.0, 3.6, 3.3)[frame]; high = (4.6, 4.2, 4.6, 5.0)[frame]
    for y in range(14):
        for x in range(14):
            dx, dy = x + .5 - 7, y + .5 - 8.2; d = math.hypot(dx / wide, dy / high) if dy > 0 else math.hypot(dx / (wide * max(.12, 1 + dy / 6.2)), dy / 6.4)
            if d < 1: p[x, y] = WHITE if -2.6 < dx < -.6 and 0 < dy < 2.4 else HONEY[5] if dx + dy < -.4 else HONEY[3] if dx + dy > 3 else HONEY[4]
    return outlined(im, HONEY[1])


@functools.lru_cache(None)
def amber_parts(size, radius, seed):
    """For every pixel of the resin on the ground: how far out it lies in the fingers of the flow, how thick it is there and to
    the upper left of it, the stone below, what is caught in it."""
    w, h = size; mx, my = w / 2, h / 2; rng = random.Random(seed)
    tongues = [(TAU * (j + rng.uniform(-.2, .2)) / 9 + .3, rng.uniform(.84, 1), rng.uniform(.2, .27)) for j in range(9)]
    def out(px, py):
        dx, dy = px + .5 - mx, (py + .5 - my) / FLAT; a = math.atan2(dy, dx) + (soft(px / 30, py / 30, seed + 8) - .5) * .5; r = math.hypot(dx, dy) / radius
        far = .5 + .5 * max(long * math.exp(-(math.remainder(a - at, TAU) / wide) ** 2) for at, long, wide in tongues)
        return r / far + (soft(px / 11 + seed, py / 9, seed + 5) - .5) * .08, r
    things = []
    for j, (x, y) in enumerate(scatter(rng, 34, radius, seed + 2, radius * .17, .8, .3)): things.append((mx + x, my + y * FLAT, j % 3 != 2, rng.uniform(0, TAU), j))
    cells = []
    for py in range(h):
        for px in range(w):
            u, t = out(px, py); stone = soft(px / 24 + 9, py / 17, seed + 7)
            if u > 1.3: cells.append(None); continue
            caught = None
            for x, y, leaf, turn, j in things:
                ex, ey = turned(px + .5 - x, (py + .5 - y) / FLAT, -turn)
                if leaf:
                    d = abs(ey) / 3.0 + (abs(ex) / 6.2) ** 1.6
                    if d < 1: caught = 3 if abs(ey) < .6 and abs(ex) < 5 else 1 if ey < 0 else 2
                elif min(math.hypot(ex - q, ey) for q in (-2.6, 0, 2.2)) < 1.45 or (abs(ey) < 3.4 and abs(ey) > 1 and min(abs(ex - q - abs(ey) * .35) for q in (-1.6, .2, 1.8)) < .55): caught = 0
            cells.append((u, t, u - out(px - 2, py - 2)[0], stone, soft(px / 3 + 4, py / 3, seed + 1), caught, soft(px / 13, py / 10, seed + 9)))
    return cells


LEAF_IN = ((44, 14, 4, 255), (112, 92, 14, 255), (72, 56, 8, 255), (170, 140, 40, 255))


def amber_web(frame, size=(200, 144), radius=98, seed=31):
    """One flow of glossy resin that creeps in fingers over dark stone, with leaves and small insects caught in it. 0-4 it creeps
    out, 5-7 the gloss wanders over it (loop), 8-9 it dulls and seeps away."""
    grown, beat, fade = stage(frame, 5, 3); w, h = size; im, p = blank(w, h); H = HONEY; reach = grown if grown < 1 else 9; ph = (beat or 0) / 3
    for i, cell in enumerate(amber_parts(size, radius, seed)):
        if not cell: continue
        u, t, slope, stone, fine, caught, hole = cell; x, y = i % w, i // w; c = None
        if t > reach: continue
        u += max(0, .1 - (reach - t)) * 6
        if u < 1 and not (hole > .8 and u > .3) and fade < 2:
            e = min(1 - u, (.8 - hole) * 1.6 if u > .3 else 9)
            if e < .045: c = H[0]
            elif e < .1: c = H[1] if slope < 0 else H[2]
            elif caught is not None and e > .2: c = LEAF_IN[caught]
            elif not fade and slope > .02 and e < .36: c = WHITE if e < .22 and fine > .3 else H[6] if e < .3 or fine > .4 else H[5]          # gloss on the side of the light
            elif not fade and frac((x + y * 1.3) / 96 - ph) < .1 and fine > .36: c = H[6] if fine > .5 else H[5]
            elif slope < -.03 and e < .3: c = H[2]
            else: c = (H[5] if e > .62 and fine > .45 else H[4] if e > .36 and fine > .22 else H[3] if fine > .16 or e > .3 else H[2])
            if fade and c not in LEAF_IN: c = H[max(0, H.index(c) - 1)] if c in H else c
            if grown < 1 and e < .1: c = H[5] if e > .045 else H[1]
        elif u < .78 and hole > .8 and fade < 2: c = SLAB[0] if hole < .815 else SLAB[3] if fine > .78 else SLAB[2] if fine > .45 else SLAB[1]          # the stone shows through
        elif fade == 2 and u < .7 and hole < .5: c = veil(H[2], 170) if fine > .35 else None
        if c: p[x, y] = c
    return tidy(im, 3)


# Desert plague --------------------------------------------------------------------------------------------------------------------
LOCUST = {0: (veil(DUST[1], 170), veil(DUST[5], 170), veil(DUST[5], 170), veil(WHITE, 170), veil(DUST[5], 170)), 1: (HOPPER[0], HOPPER[1], HOPPER[2], HOPPER[4], HOPPER[3]),
          2: ((70, 30, 6, 255), (150, 76, 16, 255), (216, 132, 36, 255), (250, 200, 96, 255), (236, 160, 56, 255)), 3: (HOPPER[0], HOPPER[0], HOPPER[1], HOPPER[2], HOPPER[1])}


def locust(f, x, y, tilt, k, frame, z=0, side=1):
    """A locust seen from the side that flies to the right (`side` -1: to the left): long body, the knee of its jumping leg
    above its back, wings a blur."""
    def at(u, v): q = turned(u * k, v * k, tilt); return x + q[0] * side, y + q[1]
    up = (-1, 1)[frame % 2]
    stroke(f, [at(1, -2), at(-4, -5.5 - up * 2.5), at(-10, -6 - up * 4.5)], [.8 * k, 2.3 * k, .6], z, 0, 5)
    stroke(f, [at(1, -2), at(-5, -3 + up * 1.5), at(-11, -1 + up * 3)], [.8 * k, 1.8 * k, .5], z, 0, 5)
    for u, v in ((3.5, 3.6), (1.2, 4.2)): stroke(f, [at(u, .5), at(u + 1.2, v * .6), at(u + .2, v)], [.5, .45, .4], z + 1, 3, 3)
    stroke(f, [at(-9.5, 1.6), at(-3, .6), at(2, 0), at(5.5, -1)], [.7, 2.0 * k, 2.3 * k, 1.7 * k], z + 2, 1, 5)
    stroke(f, [at(-.5, .6), at(-5, -4)], [1.1 * k, .5], z + 3, 2); stroke(f, [at(-5, -4), at(-8.2, 3)], [.45, .4], z + 3, 2)
    f.stamp(*at(6.8, -1.6), 2.2 * k, 0, z + 4, 1); f.stamp(*at(7.6, -2.3), .6 * k, 0, z + 5, 3)
    for v in (-6.5, -5): stroke(f, [at(7, -3), at(10, v - 1), at(12.5, v)], [.4, .35, .3], z + 1, 3, 3)


# Where each locust flies, how it is tilted, how large it is, whether the sand in front hides half of it.
SWARM = ((84, 12, -.35, 1.3, 0), (56, 8, -.5, 1.2, 0), (24, 14, -.3, 1.25, 0), (85, 40, .1, 1.3, 1), (50, 34, -.1, 1.4, 1), (16, 48, -.15, 1.2, 1), (70, 62, .05, 1.2, 0))


# Streaks of blown sand: where they begin, how long, how thick, how far they rise towards their end.
GUSTS = ((6, 69, 78, 2.4, 5), (22, 64, 66, 2.0, 7), (2, 58, 60, 2.2, 9), (30, 51, 58, 1.7, 10), (8, 43, 52, 1.6, 11), (36, 33, 48, 1.3, 11), (14, 24, 44, 1.2, 10))


def locust_cloud(frame, size=(96, 72), seed=9):
    """A swarm of big locusts that flies to the right in blown sand: long thin torn streaks that lean forward and let the ground
    through, more of them near the ground, pieces of them run on along their line, a few grains."""
    w, h = size; im, p = blank(w, h); D = DUST; f = Field(w, h)
    for j, (x0, y0, long, thick, rise) in enumerate(GUSTS):
        run = 26 + 5 * (j % 3); last = None
        for k in range(int(long / .8) + 1):
            s = k * .8; u = s / long; q = frac(s / run - frame / 6 + noise(j, seed)); r = thick * math.sin(math.pi * u) ** .6 * math.sin(math.pi * min(1, q / .68)) ** .7 if q < .68 else 0
            at = (x0 + s, y0 - rise * u * u + 1.5 * math.sin(s / 9 + j * 2))
            if r > .3 and last: f.line(last[0], at, last[1], r, 0, 0, j, j, fine=.6)
            last = (at, r) if r > .3 else None
    for i in range(w * h):
        if f.d[i] > 0: continue
        j = f.id[i]; under = i + w >= w * h or f.d[i + w] > 0; over = f.d[max(0, i - w)] > 0
        c = D[1] if under and f.r[i] > .9 else D[5] if over and j % 2 == 0 else D[4] if over or j % 3 == 0 else D[3]
        p[i % w, i // w] = c if j < 2 else veil(c, 170) if j < 5 else veil(c, 150)
    for j in range(7):          # grains
        x = int((noise(j, seed, 5) * 96 + frame * 16) % 92) + 1; y = int(70 - noise(j, seed, 6) ** 1.6 * 52)
        if not p[x, y][3]: p[x, y] = D[4]; p[x + 1, y] = D[5]; p[x, min(h - 1, y + 1)] = D[1]; p[x + 1, min(h - 1, y + 1)] = D[1]
    f = Field(w, h)
    for j, (x, y, tilt, k, _) in enumerate(SWARM): locust(f, x + (0, 1, 2, 1, 0, -1)[(frame + j) % 6], y + (0, -1, 0, 1, 0, 1)[(frame + j * 2) % 6], tilt, k, frame + j, j * 8)
    glaze(p, f, LOCUST)
    return tidy(im, 3)


def locust_hit(frame, size=(40, 40), seed=2):
    """A torn puff of dust that bursts open and thins out, two locusts jump off it to both sides."""
    w, h = size; im, p = blank(w, h); D = DUST; big = (10, 14, 17, 19, 20)[frame]; holes = (.95, .8, .64, .52, .42)[frame]
    for y in range(h):
        for x in range(w):
            dx, dy = x + .5 - 20, y + .5 - 23; a = math.atan2(dy, dx); d = math.hypot(dx, dy * 1.25) / (big * (.55 + .7 * soft(a * 1.6 + 7, frame * .4, seed)))
            if d >= 1: continue
            tear = soft(x / 4.5 + 3, y / 4.5 - frame * .7, seed + 1); e = min(1 - d, (holes - tear) * 1.5) * big
            if tear > holes or (frame > 2 and d < .3): continue
            c = D[1] if e < 1.1 else WHITE if frame == 0 and d < .4 else D[5] if dx + dy < -big * .3 or frame == 0 else D[2] if dx + dy > big * .5 else D[4] if tear < .3 else D[3]
            p[x, y] = c if frame < 4 or c == D[1] else veil(c, 170)
    f = Field(w, h)
    for side in (1, -1): locust(f, 20 + side * (6 + frame * 2.4), 17 - frame * 4.4 + frame * frame * .7 - (2 if side < 0 else 0), -.5 + frame * .12, .68, frame + (side < 0), 0 if side > 0 else 9, side)
    glaze(p, f, LOCUST)
    return tidy(im, 3)


@functools.lru_cache(None)
def plague_parts(size, radius, seed):
    """For every pixel of the eaten land: how far out it lies in a plain of sand with a rim that the wind has torn, how far it
    lies before or behind the crest of the nearest of four long low dunes, how high that dune is there. And the bare stalks."""
    w, h = size; mx, my = w / 2, h / 2; rng = random.Random(seed)
    ridges = [(-62 + j * 42 + rng.uniform(-6, 6), rng.uniform(12, 18), rng.uniform(22, 32), rng.uniform(0, TAU), (-30, 26, -14, 30)[j] + rng.uniform(-8, 8), rng.uniform(38, 56), (.3, -.2, .25, -.3)[j]) for j in range(4)]
    stalks = [(x, y, rng.uniform(10, 17), rng.uniform(-.35, .35), j) for j, (x, y) in enumerate(scatter(rng, 22, radius, seed + 3, radius * .19, .82, .4))]
    cells = []
    for py in range(h):
        for px in range(w):
            dx, dy = px + .5 - mx, (py + .5 - my) / FLAT; u = math.hypot(dx, dy) / (radius * lobed(math.atan2(dy, dx), seed, .34)) + (soft(px / 26 + seed, py / 3.2, seed + 5) - .5) * .34
            if u > 1.04: cells.append(None); continue
            best = (99, 0)
            for x0, sway, wave, phase, middle, half, slant in ridges:
                tall = max(0, 1 - ((dy - middle) / half) ** 2) ** .7; s = dx - x0 - sway * math.sin(dy / wave + phase) - (dy - middle) * slant
                if tall > .05 and abs(s) < abs(best[0]) and -26 * tall < s < 13 * tall: best = (s, tall)
            cells.append((u, best[0], best[1], soft(px / 2.8, py / 2.8, seed + 2), dy / 7 + soft(dx / 46, dy / 30, seed + 4) * 3.4, dx))
    return cells, stalks


WEED = {0: (STRAW[0], STRAW[1], STRAW[2], STRAW[3], STRAW[2])}


def plague_web(frame, size=(208, 150), radius=102, seed=17):
    """Eaten land: sickle dunes with a bright crest and a dark steep side, bare bitten stalks between them, and bands of sand
    that drift with the wind. 0-3 it spreads, 4-7 the sand drifts on (loop), 8-9 the dunes sink."""
    grown, beat, fade = stage(frame, 4, 4); w, h = size; cells, stalks = plague_parts(size, radius, seed); im, p = blank(w, h); D = DUST
    ph = (beat if beat is not None else frame) / 4; reach = grown ** .8 if grown < 1 else 9
    def here(x, y): return math.hypot(x, y) / (radius * lobed(math.atan2(y, x), seed, .34)) < min(1, reach) - .1
    for i, cell in enumerate(cells):
        if not cell: continue
        u, s, tall, fine, line, dx = cell; u /= min(1, reach); c = None
        if u > 1: continue
        n = math.floor(line); v = line - n; run = math.sin(TAU * (dx / 54 - ph) + n * 2.4); drift = v < .3 and run > .2 and fine > .2
        if fade == 2: c = veil(D[3], 110) if u < .8 and (drift or fine > .62) else None
        elif u > .94: c = veil(D[1], 170) if fine > .3 else None          # the rim
        elif tall and 0 <= s < 12 * tall and not fade: c = D[1] if s < 6 * tall + (fine - .5) * 3 else D[2]          # the steep side lies in the shadow
        elif tall and 0 <= s < 7 * tall: c = D[2]
        elif tall and -2.2 < s < 0: c = D[5] if not fade else D[4]          # the crest
        elif tall and s > -22 * tall: c = D[4] if s > -9 * tall + (fine - .5) * 6 or (drift and not fade) else D[3] if frac(s / 5.5 + fine * .3) > .22 else D[2]
        elif drift and not fade: c = D[5] if v < .2 and run > .5 else D[4]
        else: c = veil(D[3], 170) if fine > .3 else veil(D[2], 150) if fine > .12 else None
        if c and u > .8 and c[3] == 255 and fade < 2 and fine > .8 - (u - .8) * 2: c = None
        if fade == 1 and c == D[3] and fine < .3: c = None
        if c: p[i % w, i // w] = c
    if fade < 2:
        f = Field(w, h)
        for x, y, high, lean, j in stalks:
            if not here(x, y): continue
            high *= (1, .7)[fade] * min(1, grown + .3); bx, by = w / 2 + x, h / 2 + y * FLAT; top = (bx + lean * high, by - high)
            stroke(f, [(bx, by), (bx + lean * high * .3, by - high * .5), top], [1.3, 1.0, .6], j, 0, 4)
            for t, way in ((.45, 1), (.7, -1)) if j % 3 else ((.6, 1),):          # stubs of what was eaten
                q = (lerp(bx, top[0], t), lerp(by, top[1], t)); stroke(f, [q, (q[0] + way * 4.2, q[1] - 3)], [.7, .45], j, 0)
        glaze(p, f, WEED)
    return tidy(im, 3)


def pictures():
    """name: (cells, directions, pictures per second, loops, varied)"""
    return {
        "bolt_beetle": ([bolt_beetle(d, i) for d in range(8) for i in range(4)], 8, 14, True), "beetle_shock": ([beetle_shock(i) for i in range(7)], 1, 16), "beetle_web": ([beetle_web(i) for i in range(10)], 1, 12),
        "frost_moth": ([frost_moth(i) for i in range(12)], 1, 9), "moth_gust": ([moth_gust(i) for i in range(6)], 1, 12, True), "moth_web": ([moth_web(i) for i in range(10)], 1, 10),
        "amber_block": ([amber_block(i) for i in range(12)], 1, 12), "amber_web": ([amber_web(i) for i in range(10)], 1, 9), "amber_drop": ([amber_drop(i) for i in range(4)], 1, 9, True),
        "locust_cloud": ([locust_cloud(i) for i in range(6)], 1, 14, True), "locust_hit": ([locust_hit(i) for i in range(5)], 1, 15), "plague_web": ([plague_web(i) for i in range(10)], 1, 10),
    }


def icons():
    """For cards and lists, at most 48 pixels wide and high: the beetle, the moth, the amber with its insect, a locust in dust."""
    im, p = blank(48, 36); f = Field(48, 36)
    for y in range(36):
        for x in range(48):
            d = min(math.hypot(x - cx, y - cy) / r for cx, cy, r in ((13, 25, 10), (30, 26, 9)))
            if d < 1: p[x, y] = DUST[1] if d > .86 else DUST[5] if (x + y) % 23 < 9 and d < .6 else DUST[4] if x + y < 44 else DUST[3]
    locust(f, 23, 19, -.2, 2.3, 0); glaze(p, f, LOCUST)
    return {"BUG+ELECTRIC": cropped(bare(bolt_beetle(6, 1))), "BUG+ICE": cropped(frost_moth(5, (60, 48), .42)), "BUG+ROCK": cropped(amber_block(6, (48, 48), .8)), "BUG+GROUND": cropped(im)}
