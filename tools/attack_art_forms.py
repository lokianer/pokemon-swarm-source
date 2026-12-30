"""What several parts of attack_art.py share and no type owns: cut stones and crystals, claws, blows, gleams, hands, hearts, stars, moons."""
import math, random
from PIL import Image
from attack_art import TAU, Fire, Glow, ball, edged, over, ramp, soft, spot, tidy
from attack_art_water import put
from fusion_art import Drawing, smooth


def spun(v, a=0.0, b=0.0, c=0.0):
    """A direction turned around x, y and then z (the axis towards the viewer)."""
    x, y, z = v; y, z = y * math.cos(a) - z * math.sin(a), y * math.sin(a) + z * math.cos(a); x, z = x * math.cos(b) + z * math.sin(b), -x * math.sin(b) + z * math.cos(b); return x * math.cos(c) - y * math.sin(c), x * math.sin(c) + y * math.cos(c), z


def solid(size, planes, colours, r=1.0, at=(0, 0), light=(-.5, -.66, .56), grain=.12, rims=True, seed=1):
    """A body between flat sides, (direction, distance) each: every side has one tone, its edges catch the light."""
    w, h = size; im = Image.new("RGBA", size); p = im.load(); c = ramp(colours) if isinstance(colours, str) else colours; n = len(c)
    for py in range(h):
        for px in range(w):
            x, y = (px + .5 - w / 2 - at[0]) / r, (py + .5 - h / 2 - at[1]) / r; top, low, inside = [], -9e9, True
            for k, ((nx, ny, nz), d) in enumerate(planes):
                left = d - nx * x - ny * y
                if nz > 1e-6: top.append((left / nz, k))
                elif nz < -1e-6: low = max(low, left / nz)
                elif left < 0: inside = False
            if not inside or not top: continue
            top.sort(); z, k = top[0]
            if z < low: continue
            (nx, ny, nz), _ = planes[k]; shade = .36 + .62 * (nx * light[0] + ny * light[1] + nz * light[2]) + grain * (soft(px / 2.1, py / 2.1, seed + k) - .5) * 2
            tone = max(1, min(n - 1, int(shade * n))); p[px, py] = c[min(n - 1, tone + 1) if rims and len(top) > 1 and top[1][0] - z < 1.1 / r and shade > .3 else tone]
    return edged(im, c[0])


def soil(im, foot, half, colours="3c1c0c 5c3014 84501f a87434 c89850", seed=4, high=4.5):
    """Broken earth where something comes out of the ground, in front of it."""
    c = ramp(colours); w, h = im.size; p = im.load()
    for x in range(w):
        q = abs(x + .5 - w / 2) / half
        if q >= 1: continue
        top = high * (1 - q ** 3) * (.35 + .9 * soft(x / 2.6, 3, seed)) + 1; low = 2.2 * (1 - q * q) * soft(x / 3, 9, seed) + .8
        for y in range(math.ceil(foot - top), min(h, math.ceil(foot + low))): d = y - foot + top; put(p, im.size, x, y, c[0] if d < 1 or y + 1 >= foot + low else c[max(1, min(4, int(3.6 - d * .45 + 2.6 * (soft(x / 1.7, y / 1.5, seed + 1) - .5))))])
    return im


def rubble(seed, count=15, long=1.0, flat=.8):
    """Sides of an uneven stone."""
    rng = random.Random(seed); planes = []; near = .78
    while len(planes) < count:
        near += .0004; v = [rng.gauss(0, 1) for _ in range(3)]; q = math.sqrt(sum(a * a for a in v)); v = [a / q for a in v]
        if all(sum(a * b for a, b in zip(v, u)) < near for u, _ in planes): planes.append((v, rng.uniform(flat, 1) * math.sqrt((v[0] * long) ** 2 + v[1] ** 2 + v[2] ** 2)))
    return planes


def stone(r, colours, seed=3, frames=8, count=15, speed=12, long=1.0, flat=.74):
    """A stone that tumbles."""
    s = round(2.5 * r * long + 4); sides = rubble(seed, count, long, flat); return [solid((s, s), [(spun(v, 0, 0, TAU * i / frames), d) for v, d in sides], colours, r, seed=seed) for i in range(frames)], 1, speed, True, False


def crystal(size, long, wide, colours, angle=0.0, roll=.3, sides=6, tip=.62, at=(0, 0), blunt=1.0):
    """A cut crystal that points to `angle`, `tip` is the share of its length where the points begin."""
    planes = []
    for k in range(sides):
        a = TAU * k / sides + roll; side = (0.0, math.cos(a), math.sin(a)); planes.append((spun(side, 0, 0, angle), wide))
        for way in (1, -1): q = math.atan2(wide, long * (1 - tip) * (blunt if way < 0 else 1)); v = (way * math.sin(q), math.cos(q) * side[1], math.cos(q) * side[2]); planes.append((spun(v, 0, 0, angle), long * math.sin(q)))
    return solid(size, planes, colours, at=at, grain=.05)


def star5(r, colours, frames=8, speed=14, points=5, deep=.46):
    """A star with folded points that turns."""
    s = round(2 * r + 4); c = ramp(colours); cells = []
    for i in range(frames):
        im = Image.new("RGBA", (s, s)); p = im.load(); turn = TAU / points * i / frames - math.pi / 2
        for y in range(s):
            for x in range(s):
                u, v = x + .5 - s / 2, y + .5 - s / 2; a = (math.atan2(v, u) - turn) % (TAU / points); half = math.pi / points; b = a if a < half else TAU / points - a; d = math.hypot(u, v)
                ex, ey = r - r * deep * math.cos(half), -r * deep * math.sin(half); q = d * (math.cos(b) * -ey + math.sin(b) * ex) / (r * r * deep * math.sin(half))
                if q > 1: continue
                k = math.floor((math.atan2(v, u) - turn) / (TAU / points)); way = turn + k * TAU / points + (half * .5 if a < half else TAU / points - half * .5); lit = -math.cos(way) * .5 - math.sin(way) * .7
                p[x, y] = c[5 if q < .16 else max(1, min(5, int(3.1 + 2.1 * lit + (.5 if q < .5 else 0))))]
        cells.append(edged(im, c[0]))
    return cells, 1, speed, True, False


def glint(p, size, x, y, r, c):
    """A star of light with four thin points."""
    for k in range(-r, r + 1): t = abs(k) / (r + .5); col = c[5 if t < .45 else 4 if t < .75 else 3]; put(p, size, x + k, y, col); put(p, size, x, y + k, col)
    if r > 2: [put(p, size, x + a, y + b, c[5 if r > 4 else 4]) for a in (-1, 1) for b in (-1, 1)]
    if r > 5: [put(p, size, x + a, y + b, c[3]) for a, b in ((2, 1), (2, -1), (-2, 1), (-2, -1), (1, 2), (-1, 2), (1, -2), (-1, -2))]


def gleam(colours, size=36, speed=18):
    """Something flashes: a long star of light, a crescent of brightness around it, small stars that stay."""
    c = ramp(colours); cells = []; m = size // 2; rng = random.Random(5); small = [(TAU * k / 7 + rng.uniform(-.3, .3), rng.uniform(.6, .95)) for k in range(7)]
    for i in range(7):
        im = Image.new("RGBA", (size, size)); p = im.load(); r = (0, 5, 9, 12, 13, 14, 15)[i] * size / 36; thick = (0, 0, 4, 5.5, 4, 2.2, 0)[i] * size / 36; start = -2.2 + .75 * i
        for y in range(size):
            for x in range(size):
                u, v = x + .5 - m, y + .5 - m; d = math.hypot(u, v); q = ((math.atan2(v, u) - start + 1.6) % TAU) / 3.6
                if thick and q < 1: f = thick * math.sin(math.pi * q) ** .8; e = (r - d) / max(.4, f); (p.__setitem__((x, y), c[5 if e < .35 and i < 5 else 4 if e < .6 else 3 if e < .85 else 2]) if 0 <= e <= 1 else None)
        im = edged_out(im, c[1]); p = im.load(); long = (4, 9, 15, 17, 12, 6, 0)[i] * size // 36
        if long:
            for k in range(-long, long + 1): t = abs(k) / (long + .5); fat = (1.7 if i in (2, 3) else 1.1) * (1 - t); [put(p, im.size, m + (k if hv else o), m + (o if hv else k), c[5 if abs(o) < fat * .6 and t < .8 else 3 if t < .8 else 2]) for hv in (0, 1) for o in range(-2, 3) if abs(o) <= fat]
            if 1 < i < 5: im.alpha_composite(ball(im.size, (3, 4, 2.6)[i - 2] * size / 36, [c[3], c[4], c[5], c[5]], swirl=0))
        for k, (a, d) in enumerate(small):
            if i > 1 + k % 3: glint(im.load(), im.size, round(m + math.cos(a) * m * d * (.6 + .06 * i)), round(m + math.sin(a) * m * d * (.6 + .06 * i)), (2 if k % 2 else 3) - (i > 4) - (i > 5 and k % 2), c)
        cells.append(im)
    return cells, 1, speed, False, False


def edged_out(im, colour):
    """A line around the shape."""
    w, h = im.size; out = im.copy(); p, q = im.load(), out.load()
    for y in range(h):
        for x in range(w):
            if not p[x, y][3] and any(0 <= x + a < w and 0 <= y + b < h and p[x + a, y + b][3] for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))): q[x, y] = colour
    return out


class Cut:
    """Strokes with a sharp tip and a hot middle, wide where they are fresh."""
    def __init__(self, w, h): self.w, self.h = w, h; self.near = [0.0] * (w * h)
    def line(self, way, wide, hot=1.0, start=0.0, end=1.0, peak=.6):
        """`way` is a list of points, only the share from start to end is there, thickest at `peak`."""
        n = len(way) - 1
        for k in range(n + 1):
            t = k / n
            if not start <= t <= end: continue
            q = (t - start) / max(.01, end - start); r = wide * (min(q / peak, (1 - q) / (1 - peak)) ** .75 if 0 < q < 1 else 0) + .45; x, y = way[k]
            for py in range(max(0, int(y - r)), min(self.h, int(y + r) + 2)):
                for px in range(max(0, int(x - r)), min(self.w, int(x + r) + 2)):
                    d = math.hypot(px + .5 - x, py + .5 - y) / r
                    if d < 1: i = py * self.w + px; self.near[i] = max(self.near[i], hot * (1 - d) * (.55 + .45 * min(1, r / 2.4)) + .1)
        return self
    def picture(self, colours):
        c = ramp(colours) if isinstance(colours, str) else colours; im = Image.new("RGBA", (self.w, self.h)); p = im.load()
        for i, v in enumerate(self.near):
            if v > 0: p[i % self.w, i // self.w] = c[1 if v < .22 else 2 if v < .36 else 3 if v < .52 else 4 if v < .7 else 5]
        return edged_out(tidy(im), c[0])


def curve(a, b, bulge, steps=40):
    """From a to b, bent to one side by `bulge` pixels."""
    (ax, ay), (bx, by) = a, b; dx, dy = bx - ax, by - ay; q = math.hypot(dx, dy) or 1; return [(ax + dx * t - dy / q * bulge * 4 * t * (1 - t), ay + dy * t + dx / q * bulge * 4 * t * (1 - t)) for t in (k / steps for k in range(steps + 1))]


def claws(colours, speed=20, s=38, count=4):
    """Claws tear down from the upper left to the lower right."""
    cells = []; ways = [curve((3 + k * 6.6, 6 - k * 1.2 + (k == 0) * 4), (15 + k * 6.4 - (k == 0) * 2, s - 4 - k * 2.4), -3.4) for k in range(count)]
    for i in range(5):
        cut = Cut(s, s); start, end, wide = ((0, .45, 2.6), (0, .85, 3.1), (.12, 1, 2.9), (.42, 1, 2.0), (.72, 1, 1.2))[i]; [cut.line(w, wide * (1 if 0 < k < count - 1 else .85), (1.2, 1.25, 1.05, .8, .55)[i], start, end, .72) for k, w in enumerate(ways)]; cells.append(cut.picture(colours))
    return cells, 1, speed, False, False


def cleave(colours, speed=18, s=42, seed=2):
    """A blade comes down from the upper right and splits the ground: one long stroke, then rays that spring from the point it hits."""
    c = ramp(colours); cells = []; rng = random.Random(seed); foot = (s * .28, s * .76); rays = [(-.8 + (k - 3) * .3 + rng.uniform(-.06, .06), rng.uniform(.55, .95)) for k in range(7)]
    for i in range(5):
        cut = Cut(s, s); start, end, wide = ((0, .5, 2.6), (.05, 1, 4), (.3, 1, 3), (.66, 1, 2), (0, 0, 0))[i]
        if wide: cut.line(curve((s - 3, 3), foot, 3.5), wide, 1.25 - .12 * i, start, end, .8)
        if i:
            for k, (a, long) in enumerate(rays): far = s * .62 * long; grow = (0, .5, 1, 1, 1)[i]; near = (0, .05, .12, .4, .66)[i]; x, y = foot; cut.line([(x + math.cos(a) * far * t, y + math.sin(a) * far * t) for t in (near + (grow - near) * j / 24 for j in range(25))], (0, 2.0, 2.3, 1.7, 1.1)[i], 1.15 - .13 * i, peak=.3)
        cells.append(cut.picture(colours))
    return cells, 1, speed, False, False


def blow(colours, speed=18, s=36, seed=4):
    """Something hits: a short swing, a star of uneven rays, splinters."""
    c = ramp(colours); cells = []; rng = random.Random(seed); m = s / 2; rays = [(TAU * (k + rng.uniform(-.2, .2)) / 9, (1 if k % 2 else .66) * rng.uniform(.8, 1.05)) for k in range(9)]
    for i in range(5):
        cut = Cut(s, s)
        if i == 0: cut.line(curve((3, s - 7), (m + 2, m + 1), -7), 3, 1.2, peak=.75)
        else:
            for a, long in rays: near = (0, 0, .3, .68)[i - 1]; far = m * .98 * long * (.8, 1, 1, 1)[i - 1]; cut.line([(m + math.cos(a) * far * t, m + math.sin(a) * far * t * .94) for t in (near + (1 - near) * j / 20 for j in range(21))], (4.6, 3.6, 2.3, 1.3)[i - 1], 1.3 - .16 * i, peak=.12 if i < 3 else .4)
        im = cut.picture(colours)
        if i in (1, 2): im.alpha_composite(ball(im.size, (5.4, 4)[i - 1] * s / 36, [c[4], c[5], c[5], c[5]], swirl=0))
        cells.append(im)
    return cells, 1, speed, False, False


def swipes(colours, speed=18, s=40, count=5):
    """Many thin strokes along one bow, as from feathers or fast claws."""
    cells = []; m = s / 2; ways = [[(m - 3 + math.cos(a) * (m - 1 - k * 2.9), m + 2 + math.sin(a) * (m - 3 - k * 2.9)) for a in (-2.7 + 3.5 * j / 50 for j in range(51))] for k in range(count)]
    for i in range(5):
        cut = Cut(s, s); start, end, wide = ((0, .5, 2.0), (.08, .85, 2.6), (.3, 1, 2.4), (.58, 1, 1.7), (.8, 1, 1.1))[i]; [cut.line(w, wide * (1 - .1 * k), 1.25 - .14 * i, start + .05 * k, max(start + .1, end - .07 * k), .75) for k, w in enumerate(ways)]; cells.append(cut.picture(colours))
    return cells, 1, speed, False, False


def slit(colours, speed=22, s=40):
    """One clean cut from the upper left: a point, a white line, a dark gap that closes."""
    c = ramp(colours); cells = []; way = curve((4, 5), (s - 4, s - 5), 2.4)
    for i in range(5): cut = Cut(s, s); start, end, wide, hot = ((0, .3, 2.6, 1.3), (0, .75, 3.6, 1.3), (0, 1, 4.6, 1.2), (.1, 1, 3.2, .8), (.4, 1, 1.6, .5))[i]; cut.line(way, wide, hot, start, end, .55); cells.append(cut.picture(colours))
    return cells, 1, speed, False, False


def palm(colours, lean=0.0, size=(40, 42)):
    """An open hand with spread fingers."""
    c = ramp(colours); d = Drawing(*size); x0, y0 = 19, 29; joints = ((-.62, 15.5, 4.2), (-.24, 19.5, 4.6), (.12, 20.5, 4.7), (.46, 18.5, 4.4)); turn = lambda a, far, x=x0, y=y0: (x + math.sin(a + lean) * far, y - math.cos(a + lean) * far)
    d.ribbon([turn(1.75, 4), turn(1.42, 10), turn(1.12, 15.4)], (7, 5.8, 4.4), c[2]); d.ribbon([turn(1.7, 4), turn(1.38, 9.6), turn(1.1, 14.6)], (4.6, 3.6, 2.4), c[3])
    for a, far, wide in joints: d.ribbon([turn(a * .8, 5), turn(a * .95, far * .62), turn(a, far)], (wide, wide, wide * .86), c[2]); d.ribbon([turn(a * .8 - .04, 5), turn(a * .95 - .03, far * .6), turn(a - .02, far - .4)], (wide * .64, wide * .6, wide * .44), c[3]); d.oval(*turn(a - .02, far - .2), 1.1, 1.1, c[4]); d.path([turn(a * .97 - .05, far * .58), turn(a * .97 + .06, far * .58)], .8, c[2])
    d.oval(x0 + .4, y0 + .4, 8.8, 8.2, c[2]); d.oval(x0 - .3, y0 - .7, 7.2, 6.4, c[3]); d.oval(x0 - 1.8, y0 - 2.6, 3.8, 2.6, c[4]); d.path([turn(1.2, 6), turn(2.4, 2.4), turn(3.1, 6)], .9, c[1]); d.path([turn(-1.1, 6), turn(-.2, 1.4), turn(.9, 4)], .8, c[2])
    return d.done(c[0])


def chop(colours):
    """The edge of a hand, fingers together."""
    c = ramp(colours); d = Drawing(26, 42); d.ribbon([(13, 36), (12.5, 27), (13, 18)], (9, 12.6, 12.8), c[2]); d.ribbon([(8, 28), (4.8, 21.5), (4.4, 17)], (6, 4.6, 3.2), c[2]); d.ribbon([(8.2, 27.4), (5, 21.4), (4.5, 17.8)], (3.4, 2.6, 1.6), c[3])
    for k, (x, top) in enumerate(((9.4, 6.6), (13, 4.2), (16.6, 5.4), (19.2, 9.4))): d.ribbon([(x, 24), (x + .2, 15), (x, top)], (4.3, 4.3, 3.4), c[2]); d.ribbon([(x - .5, 23), (x - .4, 15), (x - .4, top)], (2.9, 2.9, 2), c[3]); d.path([(x - .8, top + .6), (x - .8, top + 6)], 1.1, c[5 if k < 2 else 4]); (d.path([(x + 1.9, top + 4), (x + 1.9, 23)], 1, c[0]) if k < 3 else None); d.path([(x - 1.2, top + 8.6), (x + 1, top + 8.6)], .8, c[2])
    d.oval(11.8, 27.4, 4.8, 4.2, c[3]); d.oval(10.6, 26, 2.8, 2, c[4]); d.path([(8.4, 24.6), (11, 30), (10.4, 34)], .9, c[1]); d.poly([(17, 24), (19.6, 24), (17.6, 34), (15.4, 36)], c[1]); return d.done(c[0])


def heart(r, colours, lean=0.0):
    """A plump heart with a light on its left half."""
    s = round(2 * r + 5); c = ramp(colours); im = Image.new("RGBA", (s, s)); p = im.load()
    for y in range(s):
        for x in range(s):
            u, v = (x + .5 - s / 2) / r, (y + .5 - s / 2) / r + .06; u, v = u * math.cos(lean) + v * math.sin(lean), -u * math.sin(lean) + v * math.cos(lean); q = abs(u); a = u * u + (1.18 * v - .78 * math.sqrt(q) * .92 + .12) ** 2 if v < 9 else 9
            a = (u * 1.0) ** 2 + (-(v * 1.12) - math.sqrt(q) * .68 + .12) ** 2
            if a > .86: continue
            light = -.42 * u - .62 * v + .3 * (1 - a) - (.3 if u > -.04 and u < .16 and v < -.2 else 0); p[x, y] = c[5] if (u + .42) ** 2 + ((v + .42) * 1.2) ** 2 < .026 else c[max(1, min(4, int(2.5 + 2.7 * light + (.8 if a > .62 and v > .1 and u > 0 else 0))))]
    for y in range(s - 1, 1, -1):
        if sum(p[x, y - 1][3] > 0 for x in range(s)) >= 3: break
        for x in range(s): p[x, y] = (0, 0, 0, 0)
    return edged(im, c[0])


def swelling(colours, speed=16, r=11.5):
    """A heart that jumps up out of a point and bursts softly."""
    cells = []; s = round(2 * r + 9); c = ramp(colours)
    for i in range(6):
        im = Image.new("RGBA", (s, s)); big = (.3, .62, .9, 1.0, .94, .0)[i] * r
        if big: h = heart(big, colours); im.alpha_composite(h, ((s - h.width) // 2, (s - h.height) // 2))
        p = im.load()
        if i > 2: [glint(p, im.size, round(s / 2 + math.cos(a) * (r + (i - 3) * 1.4)), round(s / 2 + math.sin(a) * (r + (i - 3) * 1.2)), 1 if i > 3 else 2, c) for a in (TAU * k / 7 + .3 for k in range(7))]
        cells.append(im)
    return cells, 1, speed, False, False


def moon(r, colours, seed=5, haze=False):
    """A full moon with seas and craters."""
    s = round(2 * r + 4); c = ramp(colours); im = Image.new("RGBA", (s, s)); p = im.load(); rng = random.Random(seed); holes = [(rng.uniform(-.7, .7), rng.uniform(-.7, .7), rng.uniform(.1, .22)) for _ in range(7)]
    for y in range(s):
        for x in range(s):
            u, v = (x + .5 - s / 2) / r, (y + .5 - s / 2) / r; q = u * u + v * v
            if q > 1: continue
            z = math.sqrt(1 - q); shade = .34 + .5 * (-.5 * u - .55 * v + .65 * z) - .34 * max(0, soft(u * 2.2 + 20, v * 2.2 + 20, seed) - .48) * 2.4
            for a, b, big in holes:
                d = math.hypot(u - a, v - b) / big
                if d < 1.15: shade += (.16 if d > .8 and (u - a) + (v - b) > 0 else -.12 if d < .9 else 0)
            p[x, y] = c[max(1, min(5, int(shade * 6)))]
    return edged(im, c[0])


def puff(colours="8c8474 b8b0a0 d8d2c4 f0ece2 fffffa ffffff", seed=3, speed=12, r=6):
    """Small clouds of dust that swell and thin out."""
    c = ramp(colours); s = round(2 * r + 5); rng = random.Random(seed); cells = []; some = [(TAU * k / 5 + rng.uniform(-.3, .3), rng.uniform(.45, .62)) for k in range(5)]
    for i in range(4):
        im = Image.new("RGBA", (s, s)); grow = (.5, .8, 1, .95)[i]
        for a, far in some: x, y = math.cos(a) * r * far * grow, math.sin(a) * r * far * grow * .8; b = (.42, .5, .5, .3)[i] * r; im.alpha_composite(ball((s, s), b, [c[1], c[2], c[3], c[4], c[5]], swirl=.2, at=(x, y)))
        cells.append(im)
    return cells, 1, speed, False, False


def beads(colours, r=4.4, count=4):
    """Balls of light in different sizes to choose from, each with a glowing rim."""
    s = 2 * round(r) + 5; sizes = [round(r) + .3 - q for q in (0, 1, 0, 2)]; return [ball((s, s), sizes[k % 4], colours, k, count, .6) for k in range(count)], 1, 14, False, True


def ring16(colours, long=17, wide=7.5, s=38, directions=16):
    """A standing ring of light that flies, thick in front."""
    c = ramp(colours); cells = []
    for k in range(directions):
        a = TAU * k / directions; ca, sa = math.cos(a), math.sin(a); im = Image.new("RGBA", (s, s)); p = im.load()
        for y in range(s):
            for x in range(s):
                u, v = x + .5 - s / 2, y + .5 - s / 2; f, side = (u * ca + v * sa) / wide, (-u * sa + v * ca) / long; q = math.hypot(f, side); thick = .3 + .14 * f / max(.01, q)
                if 1 - thick < q < 1: e = (1 - q) / thick; p[x, y] = c[2 if e < .2 else 5 if e < .5 and f > -.2 else 4 if e < .66 else 3]
        cells.append(edged_out(im, c[0]) if long < s / 2 - 1 else edged(im, c[0]))
    return cells, directions, 12, False, False


def crescent(colours, size=40, directions=16, r=18.0, cut=.6, way=None):
    """A sickle of force for every direction: hard light at its front edge, darker towards the hollow side."""
    c = ramp(colours); cells = []; m = size / 2
    for k in range(directions):
        a = TAU * k / directions if way is None else way; ca, sa = math.cos(a), math.sin(a); im = Image.new("RGBA", (size, size)); p = im.load()
        for y in range(size):
            for x in range(size):
                u, v = x + .5 - m, y + .5 - m; f, side = u * ca + v * sa + r * .52, -u * sa + v * ca; out, inner = math.hypot(f, side), math.hypot(f + r * .55, side)
                if out > r or inner < r * (cut + .55): continue
                q = (r - out) / max(.5, r - out + (inner - r * (cut + .55))); n = soft(side / 2.4 + 20, f / 5 + 20, 4) - .5; p[x, y] = c[max(1, min(5, int(5.7 - 5.4 * q + 1.2 * n * (q > .3))))]
        cells.append(edged_out(im, c[0]))
    return cells, directions, 12, False, False


def horn(colours, long=36, wide=19, size=(42, 42), angle=-2.36, grooves=5):
    """A pointed horn with grooves, its tip looks to `angle`."""
    c = ramp(colours); im = Image.new("RGBA", size); p = im.load(); w, h = size; ca, sa = math.cos(angle), math.sin(angle)
    for y in range(h):
        for x in range(w):
            u, v = x + .5 - w / 2, y + .5 - h / 2; f = (u * ca + v * sa + long / 2) / long; side = -u * sa + v * ca
            if not 0 <= f <= 1: continue
            half = wide / 2 * (1 - f) ** .8 * (.82 + .18 * min(1, f * 9)) + .3; q = side / half
            if abs(q) > 1: continue
            light = -(q * -sa * .5 + q * ca * .7); groove = ((f * grooves + .22 * (1 - q * q)) % 1) < .2 and f < .86; p[x, y] = c[max(1, min(5, int(3.1 + 2.0 * light + .8 * f - (1.2 if groove else 0) + .7 * (math.sqrt(1 - q * q) - .6))))]
    return edged(im, c[0])


def sack(colours="4c3c34 887468 b8a498 dccfc4 f4ece2 ffffff", cord="7c3020", size=(34, 36)):
    """A tied bag."""
    c = ramp(colours); d = Drawing(*size); d.poly([(14, 12), (20, 12), (27, 18), (30.4, 26), (27, 32), (17, 33.6), (7, 32), (3.6, 26), (7, 18)], c[2]); d.poly([(14, 13), (18, 13), (20, 20), (18, 28), (9, 30), (5.4, 26), (8, 19)], c[3]); d.oval(11.4, 22.4, 3.6, 4.6, c[4]); d.poly([(24, 18), (28.6, 26), (25.6, 31), (19, 32), (24, 26)], c[1]); d.path([(17, 13), (19.6, 18), (18.6, 22)], .9, c[1]); d.path([(14.6, 13), (12.4, 17)], .9, c[2])
    d.poly([(13.6, 11), (10, 3.6), (14.4, 5.6), (17.4, 2.4), (19.6, 5.8), (24.2, 3.8), (20.6, 11)], c[3]); d.poly([(17.6, 11), (18, 5.4), (19.6, 5.8), (24.2, 3.8), (20.6, 11)], c[2]); d.path([(13.6, 11.8), (17, 12.6), (20.6, 11.8)], 2.2, ramp(cord)[0]); return d.done(c[0])


def bone(colours, angle=-.45, s=38, long=12.5):
    """A bone with two knobs at each end."""
    c = ramp(colours); d = Drawing(s, s); m = s / 2; ca, sa = math.cos(angle), math.sin(angle); at = lambda f, o: (m + ca * f - sa * o, m + sa * f + ca * o); lx, ly = -.5, -.7
    for grow, tone, sh in ((0, 2, 0), (-1.0, 3, .5), (-2.1, 4, .9)):
        d.path([(at(-long, 0)[0] + lx * sh, at(-long, 0)[1] + ly * sh), (at(long, 0)[0] + lx * sh, at(long, 0)[1] + ly * sh)], max(.9, 5 + grow * 1.5), c[tone])
        for f in (-long, long):
            for o in (-2.7, 2.7): x, y = at(f + math.copysign(1.2, f), o); d.oval(x + lx * sh, y + ly * sh, 3.5 + grow, 3.5 + grow, c[tone])
    return d.done(c[0])


def anchor(colours):
    """An anchor with a ring and two flukes."""
    c = ramp(colours); d = Drawing(42, 44); d.oval(21, 6.4, 4.4, 4.4, c[2]); d.oval(20.6, 6, 3.6, 3.6, c[4]); d.oval(21, 6.6, 2, 2, (0, 0, 0, 0)); bow = [(5.6, 24), (8, 32), (14, 37.4), (21, 39), (28, 37.4), (34, 32), (36.4, 24)]
    d.ribbon(bow, (3, 4.6, 5.6, 6.2, 5.6, 4.6, 3), c[2]); d.ribbon([(x, y - .8) for x, y in bow], (1.4, 2.4, 2.8, 3, 2.4, 1.8, 1), c[3]); d.path([(21, 11), (21, 37)], 5, c[2]); d.path([(20, 11), (20, 36)], 1.8, c[4]); d.path([(10, 15), (32, 15)], 4.4, c[2]); d.path([(10, 14.2), (31, 14.2)], 1.6, c[4])
    for s in (-1, 1): x = lambda v: 21 + s * v; d.poly([(x(15.6), 17.6), (x(20.4), 27), (x(15.4), 25), (x(10), 28)], c[3 if s < 0 else 2]); d.path([(x(15.6), 19), (x(13), 25.6)], 1, c[4])
    return d.done(c[0])


def hammer(colours, wood, size=60):
    """A heavy hammer that has just come down: its head in the middle, the handle to the upper right."""
    c, w = ramp(colours), ramp(wood); d = Drawing(size, size); d.path([(29, 31), (55, 5)], 5, w[2]); d.path([(28.4, 30), (54, 4.4)], 1.7, w[4]); d.path([(50, 10), (55, 5)], 5.6, w[1]); d.poly([(9, 27.6), (21, 15.6), (43, 37.6), (31, 49.6)], c[2]); d.poly([(9, 27.6), (21, 15.6), (26, 20.6), (14, 32.6)], c[3]); d.poly([(11.4, 27.2), (20.8, 17.8), (23.8, 20.8), (14.4, 30.2)], c[5])
    d.poly([(38, 32.6), (43, 37.6), (31, 49.6), (26, 44.6)], c[1]); d.path([(20, 33.8), (31.6, 22.2)], 1.6, c[4]); d.path([(26, 39.8), (37.6, 28.2)], 1.6, c[3]); d.path([(17.6, 31.4), (29.2, 19.8)], 1, c[1]); d.path([(28.4, 42), (40, 30.4)], 1, c[1]); d.path([(24, 27), (30.6, 33.6)], 1.8, c[4]); return d.done(c[0])


def fanged(colours, gaps=(9, 3, 0), speed=9, glow=None):
    """Two rows of teeth that snap together."""
    c = ramp(colours); cells = []
    for gap in gaps:
        im = Image.new("RGBA", (42, 46))
        for up in (True, False):
            d = Drawing(42, 46); s = -1 if up else 1; root = 23 + s * (gap + 7)
            for x, long, wide in ((6, 13, 7), (13, 8.4, 6), (21, 7.4, 6), (29, 8.4, 6), (36, 13, 7)):
                x += 0 if up else (3 if x < 21 else -3 if x > 21 else 0) * .6; long *= 1 if up else .84; tip = root - s * long; bend = (21 - x) * .1; d.poly([(x - wide / 2, root), (x + wide / 2, root), (x + bend + wide * .14, (root + tip) / 2), (x + bend * 1.6, tip)], c[3]); d.poly([(x + wide * .12, root), (x + wide / 2, root), (x + bend + wide * .14, (root + tip) / 2), (x + bend * 1.6, tip)], c[2]); d.path([(x - wide * .2, root - s), (x + bend * .6 - wide * .08, (root + tip) / 2)], 1.1, c[5])
            d.ribbon([(2.6, root + s * 1.4), (21, root + s * 3), (39.4, root + s * 1.4)], (2.6, 4.4, 2.6), c[1]); im.alpha_composite(d.done(c[0]))
        cells.append(im)
    return cells, 1, speed, False, False


def hole(colours, frames=4, s=38, arms=9, speed=14):
    """A ball of darkness that draws everything in: black in the middle, a glowing edge that is torn into blades."""
    c = ramp(colours); cells = []; m = s / 2
    for i in range(frames):
        im = Image.new("RGBA", (s, s)); p = im.load()
        for y in range(s):
            for x in range(s):
                u, v = x + .5 - m, y + .5 - m; d = math.hypot(u, v) / m; a = math.atan2(v, u); k = (a / TAU * arms - d * 2.2 - i / frames) % 1; edge = .64 + .34 * k ** 1.7
                if d > edge: continue
                n = soft(math.cos(a - d * 2.4) * d * 5 + 20, math.sin(a - d * 2.4) * d * 5 + 20, 5) * .5 + .5 * ((a / TAU * 3 - d * 1.6 - i / frames * 3) % 1); g = d * 1.15 - .22 + .34 * (n - .5)
                p[x, y] = c[1 if d > edge - .05 else 0 if g < .22 else 1 if g < .4 else 2 if g < .54 else 3 if g < .68 else 4 if g < .84 else 5]
        im = edged_out(im, c[0]); p = im.load(); [put(p, im.size, m - m * .24 + a, m - m * .28 + b, c[3]) for a in range(3) for b in range(2 - a // 2)]; cells.append(im)
    return cells, 1, speed, True, False


def eye(colours, white="241c30 5c5470 a8a0b8 e8e4f0 ffffff ffffff", size=(46, 30), slit=True, look=(0, 0)):
    """An open eye between dark lids."""
    c, l = ramp(colours), ramp(white); w, h = size; im = Image.new("RGBA", size); p = im.load(); m = (w / 2 + look[0], h / 2 + look[1])
    for y in range(h):
        for x in range(w):
            u, v = (x + .5 - w / 2) / (w / 2 - 1), (y + .5 - h / 2) / (h / 2 - 1); lid = max(0, 1 - abs(u) ** 1.7) ** 1.05; q = abs(v) / max(.01, lid)
            if abs(u) >= 1 or q > 1: continue
            d = math.hypot(x + .5 - m[0], y + .5 - m[1]) / (h * .33); p[x, y] = l[0] if q > .84 else l[1] if q > .7 or abs(u) > .86 else (c[0] if (abs(x + .5 - m[0]) < 1.6 if slit else d < .42) and d < .86 else c[0] if d > .9 else c[2 if d > .68 else 3 if d > .4 or v > 0 else 4]) if d < 1 else l[2 if v < -.3 else 3]
    put(p, size, m[0] - h * .13, m[1] - h * .15, c[5]); put(p, size, m[0] - h * .13 + 1, m[1] - h * .15, c[5]); put(p, size, m[0] - h * .13, m[1] - h * .15 + 1, c[5]); return im


def bell(colours="5c2c04 b06810 eca820 ffd850 fff2a0 ffffff"):
    """A bell that swings a little to one side."""
    c = ramp(colours); d = Drawing(30, 34); d.oval(15, 4.4, 2.6, 2.6, c[2]); d.oval(15, 4.4, 1.1, 1.1, c[0]); d.oval(15, 28.6, 3, 2.6, c[1]); d.poly([(11.6, 7), (18.4, 7), (22, 13), (23, 20), (27, 26), (3, 26), (7, 20), (8, 13)], c[2]); d.poly([(12, 8), (15, 8), (14.4, 14), (13.4, 25), (5.4, 25), (8.6, 20), (9.6, 13)], c[3]); d.path([(12.6, 9.6), (10.8, 15), (9.8, 20)], 1.7, c[5]); d.poly([(18, 8), (21.4, 14), (22.4, 20), (26, 25), (20, 25), (19.4, 16)], c[1]); d.path([(3.6, 25.6), (26.4, 25.6)], 2.2, c[4]); d.path([(4, 27), (26, 27)], 1, c[1]); return d.done(c[0])


def tongue(speed=16):
    """Licks from below upwards, wet and pink."""
    c = ramp("6c0c24 b41c38 ec4058 ff7c88 ffb8bc ffffff"); ways = [[(5, 30), (8, 26), (12, 24)], [(4, 30), (12, 27), (20, 27), (29, 23)], [(4, 30), (14, 27), (22, 20), (28, 8)], [(5, 31), (15, 26), (19, 16), (14, 3)], [(6, 31), (14, 25), (14, 15), (5, 7)]]; cells = []
    for way in ways:
        d = Drawing(34, 36); d.ribbon(way, (5, 9, 12.4, 12.6, 8, 1.6), c[2]); d.ribbon([(x - .8, y - 1) for x, y in way], (3, 6, 8.6, 8.6, 5, 1), c[3]); line = smooth(way, 12); line = line[2:round(len(line) * .74)]; d.path(line, 1.3, c[1]); d.path([(x + 1.1, y + .6) for x, y in line], .8, c[4]); x, y = line[-1]; d.oval(x - 2.6, y - 1.6, 1.5, 1.1, c[5]); im = d.done(c[0]); p = im.load(); [put(p, im.size, x + a, y + b, ramp("8cc8f0")[0]) for a, b in ((6, -4), (6, -3), (-6, 2))]; cells.append(im)
    return cells, 1, speed, False, False


def arrow(angle, shaft="3c2c3c 7c6c80 b4a4b8 e8dcec", feather="6c2408 c05818 f49038 ffc880", tip="5c4404 b88c10 f4d040 fff8b0", s=40):
    """An arrow that flies to `angle`."""
    a, f, t = ramp(shaft), ramp(feather), ramp(tip); d = Drawing(s, s); ca, sa = math.cos(angle), math.sin(angle); at = lambda u, v: (s / 2 + u * ca - v * sa, s / 2 + u * sa + v * ca)
    d.path([at(-14, 0), at(11, 0)], 2.4, a[1]); d.path([at(-14, -.4), at(11, -.4)], 1, a[2])
    for side in (-1, 1): d.poly([at(-8, side * .8), at(-11, side * 4.6), at(-18, side * 5), at(-15, side * .8)], f[2 if side * ca < 0 else 1]); d.path([at(-11, side * 2), at(-13.4, side * 4.2)], .8, f[3]); d.path([at(-13.6, side * 1.6), at(-16, side * 4)], .8, f[3])
    d.poly([at(18, 0), at(9, -4.8), at(11.4, 0), at(9, 4.8)], t[2]); d.poly([at(18, 0), at(9, -4.8 if ca >= 0 else 4.8), at(11.4, 0)], t[3]); return d.done(a[0])


def coil(colours, size=(38, 38)):
    """A tail of ringed segments that rolls up, thick at its root, with a pointed end."""
    c = ramp(colours); way = smooth([(8, 6), (8.6, 15), (12, 25), (20, 31), (29, 27), (31.4, 17), (27, 9)], 30); d = Drawing(*size); n = len(way)
    for k in range(0, 9):
        q = k / 9; x, y = way[int(q * (n - 1))]; nx, ny = way[min(n - 1, int((q + .11) * (n - 1)))]; r = 6.8 * (1 - q) + 1.7; d.path([(x, y), ((x + nx) / 2, (y + ny) / 2)], 2 * r, c[0]); d.path([(x, y), ((x + nx) / 2, (y + ny) / 2)], 2 * r - 1.7, c[2]); d.oval(x - r * .22, y - r * .26, r * .66, r * .62, c[3]); d.oval(x - r * .36, y - r * .42, r * .36, r * .3, c[4]); (d.oval(x - r * .42, y - r * .5, .9, .8, c[5]) if r > 3 else None)
    x, y = way[-1]; d.poly([(x + 2.6, y + 2.4), (x - 1.8, y + 2.8), (x - 3.6, y - 5.4)], c[3]); return d.done(c[0])


def scale(colours, turn=0.0, size=(22, 26)):
    """One pointed scale that turns around its long axis."""
    c = ramp(colours); d = Drawing(*size); q = abs(math.cos(turn)) * .75 + .25; x = lambda v: size[0] / 2 + v * q; y = lambda v: v; d.poly([(x(0), 1.6), (x(6), 6), (x(8), 13), (x(4.4), 20), (x(0), 24.4), (x(-4.4), 20), (x(-8), 13), (x(-6), 6)], c[2]); d.poly([(x(0), 1.6), (x(-6), 6), (x(-8), 13), (x(-4.4), 20), (x(0), 24.4)], c[3]); d.poly([(x(0), 5), (x(-3.6), 8), (x(-5), 13), (x(-2), 13.6), (x(0), 10)], c[4])
    d.poly([(x(0), 10), (x(5.4), 13.6), (x(3), 19), (x(0), 22.6)], c[1]); d.path([(x(0), 4), (x(0), 21)], 1, c[4]); d.path([(x(-4), 8.4), (x(-5.2), 12)], 1.1, c[5]); return d.done(c[0])


def shockring(colours, size=34, speed=20, seed=3, count=9):
    """A spark that opens into a ring with darts of light around it, which fly on alone."""
    c = ramp(colours); cells = []; m = size / 2; rng = random.Random(seed); darts = [(TAU * k / count + rng.uniform(-.1, .1), rng.uniform(.85, 1.05)) for k in range(count)]
    for i in range(6):
        cut = Cut(size, size); r = (0, 4, 7.6, 10.5, 12.5, 0)[i] * size / 34; thick = (0, 4.5, 4.2, 3, 1.6, 0)[i] * size / 34
        for a, far in darts: near, end, wide = ((0, .3, 1.2), (.05, .66, 1.3), (.3, .86, 1.4), (.5, .96, 1.3), (.68, 1, 1.0), (.84, 1, .7))[i]; cut.line([(m + math.cos(a) * m * .96 * far * t, m + math.sin(a) * m * .96 * far * t) for t in (near + (end - near) * j / 14 for j in range(15))], wide, 1.1 - .1 * i, peak=.7)
        im = cut.picture(colours); p = im.load()
        for y in range(size if thick else 0):
            for x in range(size):
                d = math.hypot(x + .5 - m, y + .5 - m); q = (r - d) / thick
                if 0 <= q <= 1 and (i < 4 or soft(x / 2.5, y / 2.5, 7) > .35): p[x, y] = c[1 if q < .16 or q > .9 else 3 if q < .34 else 5 if q < .66 else 4 if q < .8 else 2]
        cells.append(im)
    return cells, 1, speed, False, False


def noise_line(colours, size=(38, 28), speed=1):
    """Jagged waves of a growl to choose from."""
    cells = []; w, h = size; rng = random.Random(4)
    for high, lean, steps in ((.42, -.55, 9), (.26, .6, 8), (.48, 0, 10), (.24, 0, 11)):
        cut = Cut(w, h); way = []
        for k in range(steps + 1): t = k / steps; y = h / 2 + (t - .5) * h * lean + (-1) ** k * h * high * math.sin(math.pi * t) * rng.uniform(.55, 1); way.append((2 + (w - 4) * t, max(2.4, min(h - 2.4, y))))
        for (a, b), (e, f) in zip(way, way[1:]): cut.line([(a + (e - a) * j / 14, b + (f - b) * j / 14) for j in range(15)], 1.5, 1.35, peak=.5)
        cells.append(cut.picture(colours))
    return cells, 1, speed, False, True


def swung(colours, speed=18, s=42, turn=0.0):
    """One broad bow of force that sweeps around, solid at its head, torn at its end."""
    cells = []; m = s / 2; c = ramp(colours)
    for i in range(5):
        im = Image.new("RGBA", (s, s)); p = im.load(); head = (-1.4, -.2, 1.0, 1.7, 2.1)[i] + turn; long = (1.5, 2.6, 3.0, 2.4, 1.3)[i]; fat = (6, 8.4, 8, 5.4, 2.6)[i] * s / 42
        for y in range(s):
            for x in range(s):
                u, v = x + .5 - m, y + .5 - m; d = math.hypot(u, v); q = (head - math.atan2(v, u) + .25) % TAU
                if q > long + .25: continue
                b = max(0, q - .25) / long; front = math.sqrt(max(0, 1 - ((.25 - q) / .25) ** 2)) if q < .25 else 1; thick = fat * front * (1 - b) ** .75; e = (m - 1.4 - d) / max(.3, thick)
                if 0 <= e <= 1 and soft(b * 7 + 4, d / 2.2, 5) > b * .62 - .12: p[x, y] = c[max(1, min(5, int(5.9 - 3.2 * abs(e - .32) * 1.4 - 3.4 * b - .35 * i)))]
        cells.append(edged_out(im, c[0]))
    return cells, 1, speed, False, False
