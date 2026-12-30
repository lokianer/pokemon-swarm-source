"""Part of attack_art.py: shapes that several types share, each in the colours of its type: crystals, claws, gusts, whirlwinds, hands, stars, sound."""
import math, random
from PIL import Image
from attack_art import TAU, ball, edged, over, ramp, soft, tidy
from attack_art_electric import Wire, widened
from attack_art_grass import edged_around
from attack_art_water import put
from fusion_art import Drawing


def tones(colours): return ramp(colours) if isinstance(colours, str) else colours


def painted(w, h, shade, colours, edge=True, at=(0, 0)):
    """`shade` says for every pixel, seen from the middle, how bright it is from 0 to 1, or None where nothing is."""
    c = tones(colours); n = len(c) - 1; im = Image.new("RGBA", (w, h)); p = im.load()
    for y in range(h):
        for x in range(w):
            v = shade(x + .5 - w / 2 - at[0], y + .5 - h / 2 - at[1])
            if v is not None: p[x, y] = c[max(1, min(n, 1 + int(v * n)))]
    return edged(im, c[0]) if edge else im


def one(im): return [im], 1, 12, False, False
def loop(cells, speed=12): return cells, 1, speed, True, False
def turned(draw, directions=16): return [draw(TAU * k / directions) for k in range(directions)], directions, 12, False, False
def cut(im, room=2): return widened(im.crop(im.getbbox()), room * 2)
def framed(im, w, h, dx=0, dy=0): out = Image.new("RGBA", (w, h)); out.alpha_composite(im, (max(0, (w - im.width) // 2 + dx), max(0, (h - im.height) // 2 + dy))); return out


def heap(size, *some):
    """Several pictures in one: (picture, x, y) from the upper left corner."""
    out = Image.new("RGBA", size)
    for im, x, y in some: out.alpha_composite(im, (x, y))
    return out


def aura(im, colours, frames=4, far=3.6, seed=2):
    """Light that flickers around something solid."""
    base = widened(im.crop(im.getbbox()), 12); w, h = base.size; p = base.load(); c = tones(colours); solid = [(x, y) for y in range(h) for x in range(w) if p[x, y][3]]; near = {}
    for x, y in solid:
        for j in range(-5, 6):
            for i in range(-5, 6):
                a = (x + i, y + j)
                if 0 <= a[0] < w and 0 <= a[1] < h and not p[a][3]: near[a] = min(near.get(a, 99), math.hypot(i, j))
    cells = []
    for f in range(frames):
        glow = Image.new("RGBA", (w, h)); q = glow.load()
        for (x, y), d in near.items(): v = 1 - d / (far * (.55 + .95 * soft(x / 3.2, y / 3.6 + 4 * f / frames, seed, 4) * (1.25 if y < h / 2 else .85))); (q.__setitem__((x, y), c[1 + min(4, int(v * 5.4))]) if v > 0 else None)
        cells.append(over(tidy(glow), base))
    return loop(cells, 13)


# Solid things

def crystal(size, r, colours, planes, tall=1.0, angle=0.0, glint=True):
    """A gem out of flat faces. `planes`: (direction, how much it faces us, how far from the middle)."""
    c = tones(colours); n = len(c); w, h = size; im = Image.new("RGBA", size); p = im.load(); ca, sa = math.cos(angle), math.sin(angle); faces = []
    for a, up, far in planes: flat = math.sqrt(1 - up * up); faces.append((math.cos(a) * flat, math.sin(a) * flat, up, far))
    for y in range(h):
        for x in range(w):
            u, v = x + .5 - w / 2, y + .5 - h / 2; u, v = (u * ca + v * sa) / r, (-u * sa + v * ca) / r / tall
            if any(f[0] * u + f[1] * v > f[3] for f in faces if f[2] < .05): continue
            deep = sorted(((f[3] - f[0] * u - f[1] * v) / f[2], k) for k, f in enumerate(faces) if f[2] >= .05); z, k = deep[0]
            if z < 0: continue
            nx, ny, nz = faces[k][:3]; wx, wy = nx * ca - ny * sa, nx * sa + ny * ca; light = .3 - .52 * wx - .6 * wy + .2 * nz; ridge = len(deep) > 1 and deep[1][0] - z < .1
            p[x, y] = c[max(1, min(n - 1, int(light * (n - 1)) + 1 + (1 if ridge and light > .3 else 0)))]
    edged(im, c[0])
    if glint: [put(p, size, w / 2 - r * .34 + a, h / 2 - r * tall * .4 + b, c[-1]) for a, b in ((0, 0), (1, 0), (0, 1))]
    return im


def chunk(size, r, colours, seed=3, count=8, angle=0.0):
    """A broken piece of ice or stone."""
    rng = random.Random(seed); planes = [(TAU * (k + rng.uniform(-.25, .25)) / 7, 0, rng.uniform(.8, 1)) for k in range(7)] + [(TAU * (k + rng.uniform(-.3, .3)) / count, rng.uniform(.5, .8), rng.uniform(.62, .74)) for k in range(count)] + [(-2.2, .96, .74), (.6, .93, .75)]
    return crystal(size, r, colours, planes, angle=angle)


def prism(size, r, colours, tall=1.45):
    """A six-sided crystal that stands upright."""
    planes = [(0, 0, .8), (math.pi, 0, .8), (0, .45, .6), (math.pi, .45, .6), (math.pi, .995, .5)] + [(a, .25, .86) for a in (-1.05, -2.1, 1.05, 2.1)] + [(-math.pi / 2, .5, .86), (math.pi / 2, .5, .86)]
    return crystal(size, r, colours, planes, tall)


def shard(colours, s=36, long=15.5, wide=5.6, seed=2):
    """A pointed crystal, for every direction."""
    def draw(a):
        ca, sa = math.cos(a), math.sin(a)
        def shade(u, v):
            f, side = u * ca + v * sa, -u * sa + v * ca; q = (f + long) / (2 * long)
            if not 0 < q < 1: return None
            half = wide * (min(1, q / .2) * .55 + .45 if q < .2 else (1 - (q - .2) / .8) ** .9)
            if abs(side) > half: return None
            up = (sa * .5 - ca * .7) * side > 0; t = side / max(.6, half); facet = (q * 3.1 + abs(t) * .55 * (1 if up else -1)) % 1; return (.72 if up else .3) + (.24 if facet < .3 else -.08 if facet > .8 else 0) + (.3 if abs(t) < .16 else 0)
        return painted(s, s, shade, colours)
    return draw


def shatter(colours, size=32, speed=16, seed=5):
    """A block that breaks into pieces."""
    rng = random.Random(seed); m = size / 2; bits = [(TAU * (k + rng.uniform(-.25, .25)) / 9, rng.uniform(.6, 1.05), rng.uniform(2.6, 4.6), k) for k in range(9)]; cells = [chunk((size, size), m * .6, colours, seed), chunk((size, size), m * .84, colours, seed)]
    crack = Wire(size, size)
    for k in range(5): a = k * 1.3 + .4; crack.line([(m, m), (m + math.cos(a) * 4 + 1, m + math.sin(a) * 5), (m + math.cos(a + .3) * m * .75, m + math.sin(a + .3) * m * .75)], 1.1)
    light = tones(colours); cells[1] = over(cells[1], crack.picture([light[-1]] * 6))
    for i in range(1, 5):
        t = i / 4; im = Image.new("RGBA", (size, size))
        for a, fast, r, k in bits:
            far = m * .86 * fast * (.62 + .38 * t); large = r * (1.25 - .7 * t); x, y = math.cos(a) * far, math.sin(a) * far * .9 + 4 * t * t; s = 14
            if large > 1: im.alpha_composite(chunk((s, s), large, colours, seed + k, 5, t * 3 + k), (max(0, min(size - s, round(m + x - s / 2))), max(0, min(size - s, round(m + y - s / 2)))))
        p = im.load(); [put(p, im.size, m + math.cos(a + .4) * m * (.4 + .55 * t), m + math.sin(a + .4) * m * (.4 + .5 * t), light[-1 if k % 2 else -2]) for a, _, _, k in bits]; cells.append(im)
    return cells, 1, speed, False, False


SPIKES = ((-10, .56, 3.6, -.22), (10, .6, 3.6, .24), (-5, .82, 4.2, -.1), (6, .74, 4, .14), (0, 1, 4.6, .02))


def spikes(colours, frames, w=36, h=26, speed=13, some=SPIKES):
    """Pointed pillars break out of the ground; `frames` are their heights. They stand on the middle of the cell's lower half."""
    c = tones(colours); low = h - 3; cells = []; size = (w, h * 2 - 8)
    for high in frames:
        im = Image.new("RGBA", size)
        for x, share, wide, lean in some:
            long = (h - 3) * share * high
            if long < 2.5: continue
            def shade(u, v):
                q = (low + round(2 - abs(x) * .3) - (v + size[1] / 2)) / long
                if not 0 <= q <= 1: return None
                off = u - x - lean * q * long; half = wide * (1 - q) ** .8 * min(1, .55 + high * .5)
                return None if abs(off) > max(.55, half) else (.78 if off < -half * .1 else .3) + (.3 if -half * .5 < off < -half * .1 else 0) - .25 * max(0, .3 - q) + (.18 if q > .8 else 0)
            im.alpha_composite(painted(*size, shade, c))
        p = im.load(); rng = random.Random(3); [put(p, size, w / 2 + rng.uniform(-w / 2, w / 2), low - rng.uniform(0, 4 + 8 * high), c[rng.choice((3, 4, 5))]) for _ in range(7)]; cells.append(im)
    return cells, 1, speed, False, False


def lump(size, r, colours, i=0, frames=8, seed=4, count=13):
    """A ball pressed out of many small ones, which turns."""
    from attack_art import rock
    return rock(size, r, i * TAU / frames, seed, tones(colours), None, count)


def drill(colours, frames=4, s=38, angle=-.72, long=30, wide=10.5, grooves=3.2, speed=16):
    """A cone that turns and points to the upper right."""
    ca, sa = math.cos(angle), math.sin(angle)
    def cell(i):
        def shade(u, v):
            f, side = u * ca + v * sa, -u * sa + v * ca; q = (f + long * .5) / long; t = side / wide
            if q < 0: q0 = (f + long * .5) / 3.6; return None if q0 ** 2 + t * t > 1 else .22 - .1 * t
            half = wide * max(0, 1 - q) ** .82
            if q > 1 or abs(side) > half: return None
            t = side / max(.7, half); turn = (q * grooves + math.asin(max(-1, min(1, t))) / TAU * 1.3 - i / frames) % 1 if grooves else .5; return .62 - .42 * t + (-.5 if turn < .16 else .2 if turn < .36 else 0) + (.2 if -.55 < t < -.25 else 0)
        return painted(s, s, shade, colours)
    return loop([cell(i) for i in range(frames)], speed)


def dart(colours, w=36, h=18, back=.3):
    """A pointed bill that thrusts to the right, notched behind."""
    def shade(u, v):
        q = (u + w / 2 - 1) / (w - 2); half = (h / 2 - 1) * (1 - q) ** .72
        if not 0 <= q <= 1 or abs(v) > half or q < back * (1 - (abs(v) / (h / 2 - 1)) ** 1.4): return None
        t = v / max(.6, half); return .68 - .4 * t + (.3 if -.5 < t < -.12 else 0) - (.24 if 0 < t < .22 and q < .88 else 0)
    return painted(w, h, shade, colours)


def palm(colours, chop=False):
    """An open hand, or one with closed fingers."""
    c = tones(colours); d = Drawing(38, 40)
    fingers = [[(13.5, 22), (11.6, 14), (11, 8.6)], [(17.4, 21), (17.2, 12), (17.2, 5)], [(21.2, 21), (22.6, 12), (23.6, 5.6)], [(24.8, 23), (27.8, 15), (29.6, 10)]] if not chop else [[(14, 23), (13.4, 14), (13.6, 8.4)], [(17.2, 22), (17, 12), (17.2, 5)], [(20.4, 22), (20.6, 12), (20.6, 5.6)], [(23.4, 24), (23.8, 15), (23.6, 9.6)]]
    thumb = [(12, 31), (6.6, 26), (4, 20.6)] if not chop else [(12.6, 30), (9.4, 25), (10, 19.4)]
    d.ribbon(thumb, (6, 5.4, 4.2), c[2]); d.poly([(11, 23), (14, 20), (25, 21), (27, 25), (25.6, 33), (22, 36), (14, 36), (10.6, 31)] if not chop else [(11.6, 23), (25.4, 23), (25.4, 33), (22.6, 36.4), (14.6, 36.4), (11.6, 32)], c[2])
    for f in fingers: d.ribbon(f, (5, 4.8, 4), c[2])
    for f in fingers: d.ribbon([(x - .7, y) for x, y in f], (2.6, 2.4, 1.8), c[3]); d.oval(f[-1][0] - .5, f[-1][1] + .4, .9, 1.1, c[4])
    d.ribbon([(x - .4, y - .6) for x, y in thumb], (3, 2.6, 1.8), c[3]); d.oval(17, 27, 4.6, 4.4, c[3]); d.oval(15.6, 25.4, 2.2, 1.8, c[4]); d.path([(14, 31.4), (18, 29.8), (23.4, 30.4)], .9, c[1]); d.path([(20.6, 25.4), (24.4, 26.6)], .9, c[1])
    if chop: [d.path([(a, 22), (b, 11)], .8, c[1]) for a, b in ((15.6, 15.3), (18.8, 18.9), (22, 22.2))]
    return cut(d.done(c[0]))


def paw(colours, claws=False):
    """The sole of a paw."""
    c = tones(colours); d = Drawing(34, 36); d.poly([(17, 15), (22, 17.4), (26.4, 23), (27, 28), (23.4, 31), (17, 29.6), (10.6, 31), (7, 28), (7.6, 23), (12, 17.4)], c[2]); d.oval(15.4, 22.6, 5.6, 4.2, c[3]); d.oval(13.6, 21, 2.4, 1.7, c[4])
    for x, y, rx, ry in ((6.4, 15.6, 3.1, 4), (12.6, 9.4, 3.1, 4.3), (21.4, 9.4, 3.1, 4.3), (27.6, 15.6, 3.1, 4)):
        d.oval(x, y, rx, ry, c[2]); d.oval(x - .6, y - .8, rx * .62, ry * .62, c[3]); d.oval(x - 1, y - 1.6, 1, 1, c[4])
        if claws: a = math.atan2(y - 24, x - 17); d.poly([(x + math.cos(a) * 7.4, y + math.sin(a) * 7.4), (x + math.cos(a + 1.3) * 2, y + math.sin(a + 1.3) * 2 - 2), (x + math.cos(a - 1.3) * 2, y + math.sin(a - 1.3) * 2 - 2)], c[5])
    return cut(d.done(c[0]))


# Strokes

def tapered(wire, points, wide):
    """A line that is thick in its middle and ends in two points."""
    n = len(points) - 1; [wire.line(points[k:k + 2], max(.7, wide * math.sin(math.pi * (k + .3) / (n + .6)) ** .7), max(.7, wide * math.sin(math.pi * (k + 1.3) / (n + .6)) ** .7)) for k in range(n)]; return wire


def claws(colours, count=4, size=38, speed=20):
    """Claws rake from the upper left to the lower right."""
    cells = []
    for start, end, wide in ((0, .42, 2.4), (.05, .95, 3.1), (.4, 1, 2.2), (.72, 1, 1.4)):
        wire = Wire(size, size)
        for k in range(count): off = (k - (count - 1) / 2) * 7; long = 1 - .11 * abs(k - (count - 1) / 2); tapered(wire, [(size / 2 + off * .86 - 9 + 20 * q + 2 - 6 * math.sin(q * math.pi) * .8, size / 2 - off * .36 - 16 * long + 32 * long * q) for q in (start + (end - start) * j / 9 for j in range(10))], wide)
        cells.append(wire.picture(colours))
    return cells, 1, speed, False, False


def thrust(colours, size=38, speed=18):
    """A blade comes down from the upper right and splits where it hits."""
    cells = []; s = size
    for i in range(5):
        wire = Wire(s, s); hit = (s * .2, s * .8)
        if i < 3: a, b, wide = (((s * .96, s * .04), (s * .68, s * .32), 2.4), ((s * .97, s * .03), (s * .36, s * .64), 3.2), ((s * .92, s * .08), hit, 3.6))[i]; ray(wire, a, b, .8, wide + .8)
        if i >= 2:
            for k, long in enumerate((.42, .66, .8, .66, .42)): q0 = (0, 0, .12, .45, .75)[i]; a = -math.pi / 4 + (k - 2) * .3; r = s * long * .92; (ray(wire, (hit[0] + math.cos(a) * r * q0, hit[1] + math.sin(a) * r * q0), (hit[0] + math.cos(a) * r, hit[1] + math.sin(a) * r), (0, 0, 4.2, 2.8, 1.5)[i], .8) if i < 4 or k % 2 == 0 else None)
        if i in (2, 3): wire.line([hit, (hit[0] + .5, hit[1])], (0, 0, 6, 3.6)[i])
        cells.append(wire.picture(colours))
    return cells, 1, speed, False, False


def ray(wire, a, b, wide, end):
    """A straight stroke whose width goes from one number to the other."""
    wire.line([(a[0] + (b[0] - a[0]) * k / 9, a[1] + (b[1] - a[1]) * k / 9) for k in range(10)], wide, end)


def cross(colours, w=40, h=26):
    """Two strokes that meet in a bright point."""
    wire = Wire(w, h); [tapered(wire, [(w / 2 + s * (w / 2 - 2) * (2 * k / 10 - 1), h / 2 + (h / 2 - 2) * (2 * k / 10 - 1) - 2.4 * math.sin(math.pi * k / 10)) for k in range(11)], 3.1) for s in (-1, 1)]; wire.line([(w / 2 - 1.5, h / 2 - 1.6), (w / 2 + 1.5, h / 2 - 1.6)], 5); return wire.picture(colours)


def bang(colours, size=32, speed=18, seed=4, spikes=9):
    """Something hits hard: a jagged star flashes up, opens and flies apart."""
    rng = random.Random(seed); long = [rng.uniform(.62, 1) if k % 2 else rng.uniform(.85, 1.1) for k in range(spikes)]; m = size / 2; cells = []; c = tones(colours)
    for i in range(5):
        r, hollow = ((.5, 0), (1, 0), (1.02, .34), (1, .66), (.96, .84))[i]
        def shade(u, v):
            a = (math.atan2(v, u) + .2) / TAU * spikes % spikes; k = int(a); near = 1 - abs(a % 1 - .5) * 2; edge = m * .97 * r * min(1, long[k]) * (.46 + .54 * near ** 1.15); d = math.hypot(u, v)
            if d > edge or d < m * hollow * (.6 + .4 * near): return None
            return (1.12 - d / edge * .95) if i < 2 else .95 - (d - m * hollow) / m * 1.2 - .14 * (i - 2)
        im = painted(size, size, shade, c, edge=i < 3); p = im.load()
        if i > 1:
            for k in range(9): a = TAU * (k + .5) / 9; d = m * (.42 + .13 * i) * (.8 + .3 * long[k % spikes]); [put(p, im.size, m + math.cos(a) * d + e, m + math.sin(a) * d, c[4 - e]) for e in (0, 1)]
        cells.append(tidy(im))
    return cells, 1, speed, False, False


def spiked(colours, size=34, speed=13, seed=6, count=13):
    """A thorny ball of force swells and bursts into a ring."""
    rng = random.Random(seed); tips = [rng.uniform(.75, 1) for _ in range(count)]; m = size / 2; cells = []; c = tones(colours)
    for i in range(5):
        r, hollow = ((.5, 0), (1, 0), (1, .5), (1, .72), (1, .86))[i]
        def shade(u, v):
            a = (math.atan2(v, u) / TAU * count) % count; near = max(0, 1 - abs(a % 1 - .5) * 2.7); edge = m * .96 * r * (.74 + .26 * tips[int(a)] * near ** 1.2); d = math.hypot(u, v) / edge
            if d > 1 or d < hollow or i > 1 and soft(u / 3 + 20, v / 3 + 20 + i, seed) < .12 * i: return None
            x, y = u / edge, v / edge; return .12 - .42 * x * .8 - .5 * y + .5 * math.sqrt(max(0, 1 - d * d)) + .25 * (soft(u / 3.4 + 9, v / 3.4 + 9, seed) - .5) + (.12 if near > .6 and d > .74 else 0) - .08 * max(0, i - 1)
        im = painted(size, size, shade, c, edge=i < 2); p = im.load(); [put(p, im.size, m + math.cos(TAU * k / 9) * m * (.5 + .1 * i), m + math.sin(TAU * k / 9) * m * (.5 + .1 * i), c[4]) for k in range(9) if i > 1]; cells.append(tidy(im))
    return cells, 1, speed, False, False


def flare(colours, size=36, speed=18):
    """A star of light flashes up, a crescent runs around it, both go out in small stars."""
    m = size / 2; c = tones(colours); cells = []; seeds = ((-.8, .74), (.35, .86), (1.5, .7), (2.5, .82), (3.7, .8), (4.6, .9))
    for i in range(7):
        r = (.34, .66, 1, .94, .72, .42, 0)[i]; start, end, thick = ((0, 0, 0), (0, 0, 0), (-1.5, .2, 3.4), (-1.6, 1.4, 5.2), (-.6, 2.3, 4.6), (.8, 2.7, 2.6), (0, 0, 0))[i]
        def shade(u, v):
            d = math.hypot(u, v); x, y = abs(u), abs(v); best = -1
            if r: long = m * .97 * r; q = 1 - (x + y) / long - min(x, y) * (3.2 / long); best = q * 1.5 + .3 if q > 0 else -1; diagonal = 1 - d / (long * .45); best = max(best, diagonal + .3 if diagonal > 0 else -1)
            if thick:
                a = math.atan2(v, u); a += TAU if a < start - .3 else 0
                if start <= a <= end: q = (a - start) / (end - start); w = thick * math.sin(math.pi * min(.97, q * .9 + .08)) ** .7; off = abs(d - m * .7 + w * .2) / max(.6, w / 2); best = max(best, 1.05 - off * .7 if off < 1 else -1)
            return best if best >= 0 else None
        im = painted(size, size, shade, c, edge=False); im = edged_around(im, c[1]) if r > .5 or thick else im; p = im.load()
        for k, (a, far) in enumerate(seeds):
            if i < 1 + k // 3 or i == 6 and k % 2: continue
            x, y = m + math.cos(a) * m * far * (.7 + .05 * i), m + math.sin(a) * m * far * (.7 + .05 * i); [put(p, im.size, x + e, y + f, c[3]) for e, f in ((1, 0), (-1, 0), (0, 1), (0, -1)) if i < 6]; put(p, im.size, x, y, c[5])
        cells.append(im)
    return cells, 1, speed, False, False


# Air

def gust(colours, s=38, long=16.5, high=8.6):
    """A hook of wind that rolls forwards, with torn strands behind it, for every direction."""
    def draw(turn):
        ca, sa = math.cos(turn), math.sin(turn); flip = -1 if ca < -.01 else 1
        def shade(u, v):
            f, side = u * ca + v * sa, (-u * sa + v * ca) * flip; best = None
            for grow, thick, a0, a1, tone in ((1, 8.6, -1.35, 2.95, 1.0), (.5, 3.6, -.8, 2.2, .66)):
                a = math.atan2(side / high, f / long); a += TAU if a < -1.9 else 0
                if not a0 < a < a1: continue
                q = (a - a0) / (a1 - a0); w = thick * math.sin(math.pi * min(.98, q * .82 + .1)) ** .8; d = math.hypot(f / long, side / high); off = (grow - d) * (long * abs(math.cos(a)) + high * abs(math.sin(a)))
                if 0 <= off <= w and not (q > .5 and soft(off * 1.1 + 5, a * 2, 3) < (q - .5) * .9): k = off / w; best = max(best or 0, tone * (.98 - abs(k - .3) * 1.15 - .16 * q))
            return best
        return rim(painted(s, s, shade, colours, edge=False), tones(colours)[0])
    return draw


def whirlwind(colours, w=30, h=36, frames=4, speed=14, narrow=.16, bits=5, seed=2):
    """A twisting funnel. Its strands run around it, dust flies along."""
    c = tones(colours); cells = []
    for i in range(frames):
        t = i / frames; low = h - 2
        def shade(u, v):
            tall = h - 5 - (w / 2) * .26; plain = (low - (v + h / 2)) / tall; half = (w / 2 - 1) * (narrow + (1 - narrow) * max(0, min(1, plain)) ** 1.25); x = (u - (w * .05) * math.sin(max(0, min(1, plain)) * 6 + t * TAU) * (1 - max(0, min(1, plain)) ** 3)) / half
            if plain < 0 or abs(x) > 1: return None
            round_front = half * .26 * math.sqrt(1 - x * x) / tall; q = plain + round_front
            if q > 1: return None if plain > 1 + round_front else .72 if plain > 1 + round_front - 1.5 / tall else .02 if (x * 1.2 + t * 2) % 1 < .7 else .25
            strand = (q * (h / 7.5) + x * .3 - t) % 1; n = soft(x * 2 + 9, q * 9, seed)
            if strand < .6 + .18 * n: return .98 - strand * .95 - .3 * abs(x + .25)
            return .02 if n > .42 else None
        im = painted(w, h, shade, c, edge=False); im = edged_out(im, c[0]); p = im.load()
        for k in range(bits): a = TAU * (t + k / bits); q = .25 + .7 * ((k * .37) % 1); half = (w / 2) * (narrow + (1 - narrow) * q); (put(p, im.size, w / 2 + math.cos(a) * (half + 1), low - q * (h - 4) + math.sin(a) * 2, c[5]) if math.sin(a) > -.4 else None)
        cells.append(im)
    return loop(cells, speed)


def edged_out(im, colour):
    """A line only where the shape meets the open on its left, right or lower side; the gaps inside stay clear."""
    p = im.load(); w, h = im.size
    for y in range(h):
        row = [x for x in range(w) if p[x, y][3]]
        if row: p[row[0], y] = p[row[-1], y] = colour
    return im


def rim(im, colour):
    """Dark pixels only below the shape: thin things keep their width."""
    p = im.load(); w, h = im.size
    for x, y in [(x, y) for y in range(h - 1) for x in range(w) if p[x, y][3] and not p[x, y + 1][3]]: p[x, y + 1] = colour
    return im


def spin(colours, frames=4, w=40, h=22):
    """Two strokes that chase each other around the user."""
    cells = []
    for i in range(frames):
        def shade(u, v):
            x, y = u / (w / 2 - 1), v / (h / 2 - 1); d = math.hypot(x, y); b = (math.pi * i / frames - math.atan2(y, x)) % math.pi / math.pi; thick = .74 * (1 - b) ** .7 * (.8 + .2 * y) * min(1, b / .07 + .1) ** .5 + .04
            off = 1 - d
            if not 0 <= off < thick or soft(b * 8 + 3, off * 9, 4) < b * .5 - .1: return None
            return 1.05 - b * .75 - abs(off / thick - .4) * .7
        cells.append(rim(painted(w, h, shade, colours, edge=False), tones(colours)[0]))
    return loop(cells, 15)


def sound(colours, w=32, h=24):
    """Four waves of noise to choose from."""
    cells = []
    for heights, slope in (((.2, -.9, .8, -.6, .9, -.3), .25), ((-.3, .5, -.7, .4, -.5, .3), -.45), ((.1, -.5, 1, -1, .75, -.7, .4), 0), ((0, -.4, .45, -.6, .5, -.35, .2), 0)):
        wire = Wire(w, h); n = len(heights) - 1; at = lambda k, v: (2.5 + (w - 5) * k / n, h / 2 + v * (h / 2 - 2.5) + slope * h * (k / n - .5)); points = [at(k, v) for k, v in enumerate(heights)]; wire.line([(x, max(2, min(h - 2, y))) for x, y in points], 2.3, 1.7); cells.append(wire.picture(colours))
    return cells, 1, 1, False, True


def orbs(some, r=4.3):
    """Small balls of light, one of them is chosen."""
    s = round(2 * r + 2); return [ball((s, s), r, c, swirl=.35) for c in some], 1, 14, False, True


def between(a, b, count):
    """Ramps that lead from one to the other."""
    x, y = tones(a), tones(b); return [[tuple(round(p + (q - p) * k / (count - 1)) for p, q in zip(m, n)) for m, n in zip(x, y)] for k in range(count)]


def dots(colours, sizes=(3, 2.2, 1.5)): s = round(2 * max(sizes) + 2); return [ball((s, s), r, colours, swirl=.3) for r in sizes], 1, 11, False, False


def ringed(colours, s=36, wide=7.5, high=15.5, thick=4.2, tint=None):
    """A ring of light that flies through the air, for every direction."""
    c = tones(colours)
    def draw(turn):
        ca, sa = math.cos(turn), math.sin(turn)
        def shade(u, v):
            f, side = u * ca + v * sa, -u * sa + v * ca; d = math.hypot(f / wide, side / high); off = (1 - d) * (wide * high) / math.hypot(high * f / wide / max(d, .01), wide * side / high / max(d, .01)); front = f / wide / max(d, .01); w = thick * (.8 + .3 * front)
            return None if not 0 <= off < w else 1.05 - abs(off / w - .45) * 1.3 + .12 * front
        return edged_around(painted(s, s, shade, c, edge=False), c[1])
    return draw


def cloud(colours, s=34, h=28, puffs=((-7, 2, 6.4), (7, 3, 6), (-3, -4, 6.6), (5, -4, 5.8), (0, 4, 6.4)), frames=4):
    """A cloud that breathes."""
    c = tones(colours); cells = []
    for i in range(frames):
        im = Image.new("RGBA", (s, h))
        for k, (x, y, r) in enumerate(sorted(puffs, key=lambda q: q[1])): im.alpha_composite(ball((s, h), r * (1 + .08 * math.sin(TAU * i / frames + k * 1.7)), [c[1], c[2], c[3], c[4], c[5]], swirl=.4, seed=k + 2, at=(x + .5 * math.sin(TAU * i / frames + k), y)))
        cells.append(im)
    return loop(cells, 7)


def streak(colours, s=26, head=5.0, long=22, seed=3):
    """A drop that shoots along with a torn tail, for every direction."""
    def draw(turn):
        ca, sa = math.cos(turn), math.sin(turn)
        def shade(u, v):
            f, side = u * ca + v * sa, -u * sa + v * ca; back = (long / 2 - f) / long
            if not 0 <= back <= 1: return None
            round_part = head * 2 / long; half = head * math.sqrt(max(0, 1 - (1 - back / round_part * 2) ** 2)) if back < round_part / 2 else head * (1 - (back - round_part / 2) / (1 - round_part / 2)) ** .55; n = soft(side / 1.7 + 20, back * 3, seed)
            if abs(side) > half or back > .42 and n < (back - .3) * 1.05: return None
            return 1.12 - back * .95 - abs(side) / max(1, head) * .42
        return painted(s, s, shade, colours)
    return draw


def tear(colours, w=14, h=18):
    """A thick drop."""
    def shade(u, v):
        q = (v + h / 2 - 1) / (h - 2); half = (w / 2 - 1) * (math.sin(math.pi * min(1, q / .68) / 2) ** 1.7 if q < .68 else math.sqrt(max(0, 1 - ((q - .68) / .33) ** 2)))
        if not 0 <= q <= 1 or abs(u) > half: return None
        return .5 - .05 * u - .25 * (q - .6) + (.5 if -.62 < u / max(.5, half) < -.2 and .45 < q < .72 else 0) + (.22 if u > half * .3 and q > .8 else 0)
    return painted(w, h, shade, colours)


def ooze(colours, frames=6, w=27, h=36):
    """A bubble swells out of a puddle, pulls loose and rises."""
    c = tones(colours); cells = []; low = h - 6
    for i in range(frames):
        t = i / frames; im = painted(w, h, lambda u, v: None if (u / (w / 2 - 1 - .8 * math.sin(t * TAU))) ** 2 + ((v + h / 2 - low) / 4.4) ** 2 > 1 else .45 - (v + h / 2 - low) * .07 + .5 * (soft(u / 4 + 9, v / 1.6 + 9, 3) - .4), c); p = im.load(); up = low - 1 - t * (h - 15); r = 3 + 2.8 * min(1, t * 1.8) * (1 if t < .85 else .8)
        if .12 < t < .62: [put(p, im.size, w / 2 + e, y, c[2 if e < 0 else 1]) for y in range(round(up + r * .6), low - 1) for e in range(-max(1, round(2.6 - 3 * t)), max(1, round(2.6 - 3 * t)) + 1)]
        if t < .1: up += 2
        im.alpha_composite(ball((w, h), r, c, swirl=.3, at=(0, up - h / 2))); p = im.load(); a = (t + .5) % 1; [put(p, im.size, w / 2 - 8 + d, low - 1 - a * 12, c[4 - d]) for d in (0, 1)] if a < .8 else None
        cells.append(im)
    return loop(cells, 9)
