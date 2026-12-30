"""Four currents, drawn in the style of the world tree and the volcano: the Phantom Bolt (electric and ghost), the Shock Vine
(electric and grass), the Thunderquake (electric and ground) and the Synapse Storm (electric and psychic).

Each has a lightning of its own: blue-green in black iron, yellow on dark green, yellow-white out of brown earth, pink-violet with a pale
yellow. All of them are drawn by this file, nothing comes from the games."""
import functools, math, pathlib, random, sys
from PIL import Image

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

from fusion_art import lerp, noise, ramp, smooth
from fusion_art_tree import Field, put, tidy
from fusion_art_spirits import soft, veil
from fusion_art_glow import clamp
from fusion_art_fists import stage
from fusion_art_dragons import blank, strand

TAU = math.tau
NONE = (0, 0, 0, 0)
WHITE = (255, 255, 255, 255)
FLAT = .72           # the ground is seen from above at an angle: this much as high as wide


def fork(a, b, rnd, sway, depth=3):
    """A line that is broken in its middle again and again, to all sides."""
    if not depth: return [a, b]
    m = ((a[0] + b[0]) / 2 + rnd.uniform(-sway, sway), (a[1] + b[1]) / 2 + rnd.uniform(-sway, sway))
    return fork(a, m, rnd, sway * .55, depth - 1)[:-1] + fork(m, b, rnd, sway * .55, depth - 1)


def walked(points):
    """The pixels a line passes."""
    cells = []
    for (ax, ay), (bx, by) in zip(points, points[1:]):
        n = max(1, int(max(abs(bx - ax), abs(by - ay)) * 1.5))
        for i in range(n + 1): c = (math.floor(ax + (bx - ax) * i / n), math.floor(ay + (by - ay) * i / n)); c in cells or cells.append(c)
    return cells


def zap(p, size, lines, core, glow, edge=None, fat=0):
    """Lightning: a white line, light around it and a dark coloured edge that keeps it readable on snow. `fat`: how many of its first pixels are two wide."""
    hot = set()
    for line in lines:
        cells = walked(line); hot.update(cells)
        for x, y in cells[:fat]: hot.add((x + 1, y))
    around = {(x + i, y + j) for x, y in hot for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1))} - hot
    for x, y in ({(x + i, y + j) for x, y in around for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1))} - hot - around) if edge else ():
        if 0 <= x < size[0] and 0 <= y < size[1] and p[x, y][3] < 255: p[x, y] = edge
    for x, y in around: put(p, size, x, y, glow, True)
    for x, y in hot: put(p, size, x, y, core, True)


def lined(im, line, of=None):
    """A line around what is solid (or around the colours `of`), not around veils."""
    w, h = im.size; a = im.load(); out = im.copy(); b = out.load()
    for y in range(h):
        for x in range(w):
            if a[x, y][3] == 255: continue
            for i, j in ((0, -1), (-1, 0), (1, 0), (0, 1)):
                if 0 <= x + i < w and 0 <= y + j < h and a[x + i, y + j][3] == 255 and (of is None or a[x + i, y + j] in of): b[x, y] = line; break
    return out


# Phantom bolt ---------------------------------------------------------------------------------------------------------------------
IRON = ramp("0a0c16 1a1e30 2c344c 485470 7888a4")          # line, shade, body, light, rim
RUST = (58, 40, 44, 255)
GHOST = ramp("0a3a40 12807c 2cd0a8 8cf8d0 e8fff4")          # edge, body, light, bright, core
PANE = ramp("081820 0c2c34 10484c")
SWING = (.05, .1, .14, .1, 0, -.13, -.17, -.09, .04, .15, .12, .06)
LIT = (0, .3, .7, 1, 1, .7, .95, .5, 1, .8, .4, .15)


def lamp_part(x, y):
    """What of the lantern lies here, in its own measure (0 0 is the top of its ring): 0 nothing, 1 iron, 2 glass, 3 chain. And how it is lit."""
    if y < 0:          # the chain: rings seen from the front and from the side in turn, its end is torn open
        if y < -25: return 0, 0
        q = (-y) % 8; e = math.hypot(x / 2.5, (q - 3) / 3.3)
        if y < -19 and x > .3 and q > 3: return 0, 0
        return (3, x < 0) if (.5 < e < 1.08 and q < 6.4) or (abs(x) < .85 and (q > 5.2 or q < .9)) else (0, 0)
    x = x - 1.1 * math.sin(y / 8.5) - (y - 26) * .07          # crooked
    if y < 16.5:          # the hood sits askew
        dx, dy = x, y - 16.5; x, y = dx * .985 - dy * .17, 16.5 + dx * .17 + dy * .985
    if y < 6.4:
        e = math.hypot(x, y - 3.2); return (1, x < 0 and e > 2.4) if 1.5 < e < 3.5 else (0, 0)
    if y < 15: half = 2.6 + 13 * ((y - 6.4) / 8.6) ** 1.7; return (1, x < -half * .25 or abs(y - 6.9) < .6) if abs(x) < half else (0, 0)
    if y < 17: return (1, y < 16 and x < 6) if abs(x) < 17.2 - (y - 15) * 1.2 else (1, 1) if abs(x) < 18.6 and y < 15.9 + (abs(x) - 17) else (0, 0)
    if y < 41:
        half = 13 - (y - 17) * .11
        if abs(x) >= half: return 0, 0
        if abs(x) > half - 2.3 or y < 19 or y > 39: return 1, x < -half + 1.2 or (y < 18 and x < 4)
        return 2, 0
    if y < 45: return (1, y < 42.2 and x < 5) if abs(x) < 14.2 - (y - 41) * .6 else (0, 0)
    if y < 48.5: return (1, x < -1) if abs(x) < 8 - (y - 45) * 1.7 else (0, 0)
    return (1, 0) if y < 52.5 and abs(x) < 1.3 - (y - 48.5) * .22 else (0, 0)


def lamp_face(x, y):
    """How deep inside the face of lightning behind the glass (above 0), in the measure of the lantern."""
    x = x - 1.1 * math.sin(y / 8.5) - (y - 26) * .07; best = -9
    for side in (-1, 1):
        dx, dy = x - side * 4.7, y - 25.2; a = dx * .88 + dy * side * .47; b = -dx * side * .47 + dy * .88
        best = max(best, 1 - math.hypot(a / 3.3, b / 2.1))
    zig = abs((x + 20) % 4.4 - 2.2) * 1.5 - 1.6
    if abs(x) < 7.4: best = max(best, (1 - abs(y - (33.6 - .06 * x * x + zig)) / 1.7) * min(1, (7.4 - abs(x)) / 2))
    return best


def phantom_lamp(frame, k=1.0):
    """An old crooked lantern of black iron that floats on a torn chain. A face of blue-green lightning looks out of it."""
    w, h = round(72 * k), round(104 * k); im, p = blank(w, h); size = (w, h); swing = SWING[frame]; lit = LIT[frame]; c, s = math.cos(swing), math.sin(swing); px, py = w / 2, 3 * k
    bob = 1.5 * math.sin(TAU * (frame - 4) / 6)
    def inner(x, y): dx, dy = (x + .5 - px) / k, (y + .5 - py) / k - bob; return dx * c + dy * s, -dx * s + dy * c - 27
    def outer(x, y): y += 27; return px + (x * c - y * s) * k, py + (x * s + y * c + bob) * k
    ghostly = 110 if frame in (0, 11) else 170 if frame in (1, 10) else 255
    grid = [[lamp_part(*inner(x, y)) for x in range(w)] for y in range(h)]
    for y in range(h):
        for x in range(w):
            kind, light = grid[y][x]; lx, ly = inner(x, y)
            if not kind:          # its light around it, torn
                e = math.hypot(lx / 17, (ly - 29) / 21); a = math.atan2(ly - 29, lx); far = (.16 + .5 * soft(a * 2.4 + 9, frame * .83, 4)) * lit
                if 1 <= e < 1 + far and lit > .2 and soft(x / 3.1, y / 3.1 + frame, 8) > .42: p[x, y] = veil(GHOST[1], 150) if e < 1 + far * .45 else veil(GHOST[0], 110)
                continue
            edge = x == 0 or y == 0 or x == w - 1 or y == h - 1 or not (grid[y - 1][x][0] and grid[y + 1][x][0] and grid[y][x - 1][0] and grid[y][x + 1][0])
            if kind == 2:
                f = lamp_face(lx, ly) if lit > .12 else -9; glow = lit * (1 - math.hypot(lx / 14, (ly - 29) / 13)) + .2 * (soft(lx / 2.6, ly / 2.6 - frame * .7, 2) - .5)
                tone = GHOST[4] if f > .42 else GHOST[3] if f > .05 else GHOST[2] if f > -.5 and lit > .6 else GHOST[1] if glow > .42 else GHOST[0] if glow > .12 else PANE[1] if soft(lx / 3, ly / 5, 6) > .4 else PANE[0]
                if lit < .25 and abs(lx + ly * .4 - 6) < 1: tone = PANE[2]          # a streak on the dark glass
            else:
                near = any(0 <= y + j < h and 0 <= x + i < w and grid[y + j][x + i][0] == 2 for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1)))
                tone = (GHOST[1] if lit > .6 else IRON[3]) if near and lit > .3 else IRON[0] if edge else IRON[4] if light and kind == 1 and noise(x, y, 3) < .16 else IRON[3] if light else RUST if soft(lx / 2.2, ly / 2.2, 9) > .74 else IRON[2] if soft(lx / 4, ly / 3, 5) > .34 else IRON[1]
            p[x, y] = tone if ghostly == 255 else veil(GHOST[0] if kind != 2 else tone, ghostly) if ghostly == 170 or soft(x / 2.2, y / 3.3, frame) > .36 else NONE
    f = Field(w, h)          # mist trails from its foot
    for j, (lean, long) in enumerate(((-7, 15), (2, 21), (8, 12))):
        sway = math.sin(TAU * frame / 6 + j * 2.1) * 3 - s * 40; pts = [outer(j - 1, 51), outer(lean * .5 + j - 1, 51 + long * .4), outer(lean + sway * .5, 51 + long * .72), outer(lean * .6 + sway, 51 + long)]
        strand(f, [(x, min(h - 2, y)) for x, y in pts], (1.5 * k, 1.9 * k, 1.2 * k, .45), 0, j + 1)
    for i, d in enumerate(f.d):
        x, y = i % w, i // w
        if d <= 0 and not p[x, y][3] and (ghostly == 255 or noise(x // 2, y // 2, frame) < .6): p[x, y] = veil(GHOST[2], 170) if d < -.9 and lit > .5 else veil(GHOST[1], 150) if d < -.4 else veil(GHOST[0], 110)
    if lit >= .7 and ghostly == 255:          # the lightning crackles out of the glass
        rnd = random.Random(frame * 7 + 1); lines = []
        for j in range(2 if frame in (3, 4, 6, 8) else 1):
            side = rnd.choice((-1, 1)); a = outer(side * 5, rnd.uniform(22, 34)); b = outer(side * rnd.uniform(17, 24), rnd.uniform(8, 44)); lines.append(fork(a, b, rnd, 3.2 * k, 3))
            if rnd.random() < .7: lines.append(fork(lines[-1][4], outer(side * rnd.uniform(15, 22), rnd.uniform(20, 50)), rnd, 2 * k, 2))
        zap(p, size, lines, GHOST[4], GHOST[2], GHOST[0])
    return tidy(im)


TONGUES = ((-4.6, 16.5, 3.6, 0.0), (.4, 22.5, 4.2, 2.1), (4.8, 14, 3.4, 4.0))          # where a tongue of the flame leaves the head, how long, how broad, how far ahead it waves


def wisp_bolt(direction, frame):
    """A will-o'-the-wisp: a teardrop of electric fire with broad tongues that stream back, a hollow heart with two eyes, sparks that jump off its sides."""
    w = h = 40; im, p = blank(w, h); a = TAU * direction / 8; c, s = math.cos(a), math.sin(a); rnd = random.Random(frame * 13 + 5); ph = TAU * frame / 4
    def outer(u, v): return 20 + u * c - v * s, 20 + u * s + v * c
    def level(x, y):
        dx, dy = x + .5 - 20, y + .5 - 20; u = dx * c + dy * s - 5.5; v = -dx * s + dy * c; best = 1 - math.hypot(u / (6.6 if u > 0 else 7.6), v / 6.5); back = -u
        for off, long, broad, ahead in TONGUES if back > 0 else ():
            long = long * (1 + .13 * math.sin(ph + ahead)); q = back / long
            if q < 1: mid = off * (1 + .2 * q) + 2.8 * q * math.sin(back / 3.1 - ph + ahead); best = max(best, 1 - abs(v - mid) / (broad * (1 - q) ** .75 + .35))
        return best, u, v
    grid = [[level(x, y) for x in range(w)] for y in range(h)]
    for y in range(1, h - 1):
        for x in range(1, w - 1):
            v, u, t = grid[y][x]
            if v <= 0: continue
            edge = min(grid[y - 1][x][0], grid[y + 1][x][0], grid[y][x - 1][0], grid[y][x + 1][0]) <= 0; heart = 1 - math.hypot((u - .2) / 4.3, t / 4.1); eye = math.hypot(u - 1.6, abs(t) - 2.1) < 1.05
            p[x, y] = GHOST[0] if edge or eye else GHOST[2] if heart > .2 else GHOST[4] if heart > -.2 and u > -4 else GHOST[3] if v > .36 else GHOST[2] if v > .16 or u > -6 else GHOST[1]
    lines = []
    for j in range(2):          # sparks jump off its sides
        side = 1 if (j + frame) % 2 else -1; u0 = rnd.uniform(-9, 4); start = outer(u0, side * 9.6); lines.append(fork(start, outer(u0 - rnd.uniform(3, 6), side * rnd.uniform(12.5, 14)), rnd, 1.8, 2))
    zap(p, (w, h), lines, GHOST[4], GHOST[0])
    return tidy(im)


def wisp_burst(frame):
    """Thin forked sparks, and a ghost flame that fades."""
    w = h = 46; im, p = blank(w, h); size = (w, h); rnd = random.Random(23); lines = []; reach = (.3, .62, .9, 1, 1, 1, 1)[frame]; gone = (0, 0, 0, .25, .5, .7, .84)[frame]
    flame = (0, 1, 2, 3, 4, 5, 6)[frame]
    def level(x, y):
        dx, dy = x + .5 - 23, y + .5 - 24 + flame * 1.3; up = max(0, -dy); r = (4.5, 6.4, 7, 6.6, 6, 5.4, 4.6)[frame]
        return 1 - math.hypot(dx / max(.4, r * max(0, 1 - up / (r * 2.1)) ** .8), dy / (r * (2.1 if dy < 0 else .9))) + (soft(dx / 2.3, dy / 2.6 + frame * 1.1, 6) - .5) * (.3 + up * .07) - gone * .35
    grid = [[level(x, y) for x in range(w)] for y in range(h)]
    for y in range(1, h - 1):
        for x in range(1, w - 1):
            v = grid[y][x]
            if v <= 0: continue
            edge = min(grid[y - 1][x], grid[y + 1][x], grid[y][x - 1], grid[y][x + 1]) <= 0; dx, dy = x + .5 - 23, y + .5 - 23.5 + flame * 1.3
            eye = frame < 6 and min(math.hypot((dx - 2.4) / 1.25, dy / 1.7), math.hypot((dx + 2.4) / 1.25, dy / 1.7)) < 1
            if frame < 2: p[x, y] = GHOST[0] if edge else GHOST[4] if v > .5 else GHOST[3] if v > .28 else GHOST[2]
            elif frame < 4: p[x, y] = GHOST[0] if edge or eye else GHOST[3] if v > .56 else GHOST[2] if v > .3 else GHOST[1]
            else: p[x, y] = NONE if eye else veil(GHOST[0], 170 if frame < 6 else 110) if edge else veil(GHOST[2] if v > .34 else GHOST[1], 170 if frame == 4 else 110)
    for j, (a, far) in enumerate(((-.5, 21), (.62, 15), (1.9, 20), (2.75, 12.5), (3.7, 19), (4.6, 14))):          # six sparks of uneven length, each forks once
        end = (23 + math.cos(a) * far, 23 + math.sin(a) * far * .92); line = fork((23 + math.cos(a) * 8, 23 + math.sin(a) * 8), end, rnd, 3.0, 3)
        twig = fork(line[4], (line[4][0] + math.cos(a + (.8 if j % 2 else -.8)) * far * .42, line[4][1] + math.sin(a + (.8 if j % 2 else -.8)) * far * .42), rnd, 1.5, 2)
        for part, long in ((line, 8), (twig, 4)):
            first, last = round(long * gone * 1.15), round(long * reach) + 1
            if frame >= 5 and (j + frame) % 2: continue
            if last - first >= 2 and (part is line or reach > .7): lines.append(part[first:last + 1])
    zap(p, size, lines, GHOST[4] if frame < 5 else GHOST[3], GHOST[0] if frame < 4 else GHOST[1])
    return tidy(im)


MOOR = ramp("04080e 08121c 0e2030 163444")          # the edge, deep water, water, where it shines
REED = ramp("0a1410 1c3024 34503c")
FOG = ((176, 216, 208, 110), (200, 232, 224, 150), (86, 140, 140, 110))


POOLS = ((0, 2, 80, 43), (-76, 52, 14, 6), (58, -58, 18, 6), (84, 44, 10, 5))          # the large water and small ones beside it: where, how wide, how high


@functools.lru_cache(None)
def moor_ground(size, seed):
    """Shallow water as a wide flat lens with quiet bays, small pools beside it: how deep, per pixel, and how far from the middle."""
    w, h = size; out = []
    for y in range(h):
        for x in range(w):
            dx, dy = x + .5 - w / 2, y + .5 - h / 2; e = math.hypot(dx / (w / 2 - 3), dy / (h / 2 - 5)); best = -9
            for n, (px, py, rx, ry) in enumerate(POOLS):
                q = math.hypot((dx - px) / rx, (dy - py) / ry); bay = (soft(x / 27 + 3, y / 15, seed) - .5) * .5 + (soft(x / 9, y / 6, seed + 1) - .5) * .16
                best = max(best, (1 - q) * (.5 if n == 0 else .25) + bay * (.36 if n == 0 else .12))
            out.append((best, e))
    return out


def moor_web(frame, size=(200, 144), seed=12):
    """A moor at night: shallow black water, mist in low bands, and a faint light that creeps along below."""
    grown, beat, fade = stage(frame, 4, 4); w, h = size; im, p = blank(w, h); deep = moor_ground(size, seed); ph = TAU * (beat if beat is not None else frame * .6) / 4
    reach = (.34, .58, .82, 1)[frame] if frame < 4 else 1; less = fade * .035
    def level(i): v, e = deep[i]; return v - less - max(0, e - reach * 1.02) * 2.5 if e < reach * 1.25 else -1
    def light(x, y): return soft((x + 15 * math.cos(ph)) / 27, (y + 8 * math.sin(ph)) / 15, seed + 5) * .7 + soft((x - 9 * math.sin(ph)) / 11, (y + 5 * math.cos(ph)) / 7, seed + 6) * .3
    for y in range(1, h - 1):
        for x in range(1, w - 1):
            i = y * w + x; v = level(i)
            if v <= 0: continue
            edge = min(level(i - 1), level(i + 1), level(i - w), level(i + w)) <= 0; g = light(x, y) + min(.1, v * .5) - .08 * fade
            vein = abs(g - .58); c = MOOR[0] if edge else GHOST[2] if vein < .007 and v > .05 and soft(x / 14, y / 9, seed + 7) > .5 else GHOST[1] if vein < .016 and v > .03 else GHOST[0] if vein < .034 or g > .8 else MOOR[3] if v < .045 and level(i - w) < v else MOOR[2] if soft(x / 9 + ph * .2, y / 2.2, seed + 3) > .62 else MOOR[1]
            p[x, y] = c if fade < 2 else veil(c, 170)
    for j in range(44):          # reeds on its islands and its banks
        a = TAU * noise(j, 1, seed); far = .2 + .7 * noise(j, 2, seed) ** .7; x, y = round(w / 2 + math.cos(a) * far * 92), round(h / 2 + math.sin(a) * far * 62)
        if far > reach or fade == 2 or not (3 < x < w - 4 and 9 < y < h - 2) or level(y * w + x) > .0 or level(y * w + x) < -.2: continue
        for q in range(3 + j % 2):
            lean = (q - 1.3) * .5 + .25 * math.sin(ph + j); tall = 4 + round(noise(j, q, 5) * 5)
            for t in range(tall): put(p, size, round(x + q * 1.4 - 2 + lean * t * .45), y - t, REED[2] if t == tall - 1 and q % 2 else REED[1] if t > 1 else REED[0], True)
    for y in range(1, h - 1):          # mist in bands, they run out beyond the water
        for x in range(1, w - 1):
            e = math.hypot((x + .5 - w / 2) / (w / 2 - 1), (y + .5 - h / 2) / (h / 2 - 16))
            if e > reach: continue
            m = soft((x + 9 * math.sin(ph + y / 23)) / 38, (y + 2.6 * math.sin(x / 13 + y / 31)) / 3.6, seed + 8) * .74 + soft(x / 10 + 5, y / 2.7, seed + 9) * .26 - .585 - max(0, e - .8) * .55 - fade * .05 - (1 - reach) * .1
            if m > 0 and (p[x, y][3] or m > .03): p[x, y] = FOG[1] if m > .085 else FOG[0] if p[x, y][3] or m > .05 else FOG[2]
    return tidy(im)


# Shock vine -----------------------------------------------------------------------------------------------------------------------
VINE = ramp("0c2414 1c4c28 2c7c38 58b048 b4e860")          # line, shade, body, light, rim
CHAR = ramp("0c0808 1c1414 30221c 483428 6c5038")
VOLT = ramp("6c4c04 d09c08 ffdc28 fff690 ffffe8")          # edge, body, light, bright, core
SOIL = ramp("24160c 44280f 6c4418 946428 bc8c40")
CINDER = (255, 140, 40, 255)
RISE = (.24, .52, .82, 1, 1, 1, 1, 1, .84, .6, .36, .2)


def lit_tone(f, i):
    """How a strand is lit from the upper left: 0 its line, 1 shade, 2 body, 3 light, 4 the rim that shines."""
    w, d = f.w, f.d; n = len(d)
    if i % w in (0, w - 1) or i < w or i >= n - w: return 0
    for j in (i - 1, i + 1, i - w, i + w):
        if d[j] > 0 or (f.id[j] != f.id[i] and f.z[j] > f.z[i]): return 0
    r = f.r[i]; deep = -d[i] / max(r, .6)
    if r < 1.5: return 3 if d[i - w] > -.9 and d[i - 1] > -.9 else 2
    side = (d[i + 1] - d[i - 1]) + (d[i + w] - d[i - w])          # above 0: the upper left flank
    return 4 if side > .9 and deep < .55 else 3 if side > .15 else 1 if side < -.9 else 2


def heap(p, size, cx, half, high, seed, tones=SOIL):
    """Earth thrown up around a foot. Ragged below, thin at its ends."""
    w, h = size
    for x in range(max(1, int(cx - half)), min(w - 1, int(cx + half) + 1)):
        e = abs(x + .5 - cx) / half; top = h - 2 - high * max(0, 1 - e * e) ** .8 * (.35 + .9 * soft(x / 3.3 + seed, seed, seed)); foot = h - 1 - (1 if noise(x // 2, seed) < .45 or e > .7 else 0)
        for y in range(round(top), foot + 1):
            if 0 <= y < h: p[x, y] = tones[0] if y == round(top) and e > .82 else tones[4] if y == round(top) else tones[0] if y == foot else tones[3] if y == round(top) + 1 and noise(x, seed, 3) < .6 else tones[1] if noise(x // 2, y, seed) < .3 else tones[2]


def shock_vine(frame, k=1.0):
    """Three thick vines burst out of the ground and wind around each other. Lightning jumps between their thorns, then they char and fall."""
    w, h = round(60 * k), round(84 * k); im, p = blank(w, h); size = (w, h); cx, base = w / 2, h - 3 * k; rise = RISE[frame]; high = 71 * k * (rise if frame < 8 else 1); sag = (0, .3, .62, .86, 1)[max(0, frame - 7)]
    f = Field(w, h); tips = []; dead = frame >= 7; grown = rise if frame < 8 else 1
    for i in range(3):
        turn = TAU * i / 3 + .5; splay = (-15, 4, 14)[i] * k; top = (1, .84, .93)[i] * grown; last = None; n = 90
        for q in range(n + 1):
            u = q / n * top; a = TAU * 1.55 * u + turn + .25 * math.sin(frame * .9 + i) * u; wide = (2.5 + 7.5 * math.sin(math.pi * min(1, u * 1.15)) ** .8) * k
            x = cx + (i - 1) * 6 * k * (1 - u) ** 2 + wide * math.sin(a) + splay * u ** 2.6 * (1 + sag * 1.4); y = base - u * high * (1 - sag * (.25 + .6 * u)) + sag * 9 * k * u * math.sin(u * 5 + i)
            r = max(.5, min((4.4 * (1 - u / top * .82) ** .9) * k, (top - u) * 60 * k * .16 + .5)) * (1 - sag * .3)
            broken = dead and frame >= 9 and noise(i, int(u * 9), 4) < (frame - 8) * .2
            if last and not broken: f.line(last[0], (x, y), last[1], r, 0, u * 100, math.cos(a) + i * .01, i + 1, fine=.45)
            if q % 9 == 5 and u > .08 and r > 1.1 * k and not broken:          # a thorn, they stand to both sides in turn
                side = 1 if (q // 9 + i) % 2 else -1; tip = (x + side * (r + 3.6 * k), y - 2.2 * k + sag * 3); f.line((x + side * r * .5, y), tip, 1.25 * k, .35, u * 100, u * 100, math.cos(a) + i * .01, i + 1); tips.append((tip, i, u))
            if q in (38, 63, 82) and not broken and k > .7 and frame > 1:          # a leaf
                side = -1 if (q + i) % 2 else 1; lx, ly = x + side * (r + 1), y - 1; long = (8.5 - u * 3) * (1 - sag * .4)
                for t in range(9): tt = t / 8; f.stamp(lx + side * long * tt, ly - long * .55 * tt + 4 * tt * tt * (1 + sag * 2), max(.4, 2.3 * math.sin(math.pi * tt ** .8) ** .8), u * 100, 2 + i * .01, i + 1)
            last = ((x, y), r)
    hit = frame == 4; live = frame in (3, 4, 5, 6); tones = CHAR if dead else VINE
    for i, d in enumerate(f.d):
        if d > 0: continue
        x, y = i % w, i // w; t = lit_tone(f, i); c = tones[t]
        if hit and t == 4: c = VOLT[4]
        elif hit and t == 3: c = VOLT[2]
        elif live and t == 4 and noise(x // 3, y // 3, frame) < .5: c = VOLT[3]
        elif dead and t and noise(x // 2, y // 2, 7) < (.2 if frame == 7 else .1 if frame < 10 else .03): c = CINDER if t > 1 else VOLT[1]
        p[x, y] = c if frame < 11 else veil(c, 170)
    if frame < 11: heap(p, size, cx, 15 * k * min(1, .5 + rise), 4.6 * k * min(1, .4 + rise), 3)
    if live and tips:          # the current jumps from thorn to thorn
        rnd = random.Random(frame * 5 + 2); lines = []; count = 7 if hit else 3 if frame in (5, 6) else 2
        for _ in range(count):
            a, ia, ua = rnd.choice(tips); near = [t for t in tips if t[1] != ia and 5 * k < math.hypot(t[0][0] - a[0], t[0][1] - a[1]) < 26 * k]
            if near: b = rnd.choice(near)[0]; lines.append(fork(a, b, rnd, 3.2 * k, 3))
        if hit:
            for side in (-1, 1): a = rnd.choice([t for t in tips if t[2] > .5])[0]; lines.append(fork(a, (clamp(a[0] + side * 15 * k, 2, w - 3), max(2, a[1] - 13 * k)), rnd, 3 * k, 3))
        zap(p, size, lines, VOLT[4], VOLT[2], VOLT[0])
    if frame in (7, 8, 9):          # smoke where it burnt
        for y in range(1, h - 6):
            for x in range(1, w - 1):
                m = soft(x / 4.2 + 3 * math.sin(y / 9 + frame), (y + frame * 6) / 6.5, 9) - .64 - abs(x - cx) / (30 * k) * .3 - max(0, (base - high * .2 - y)) / h * .0
                if m > 0 and not p[x, y][3] and y < base - 8 * k: p[x, y] = (60, 48, 44, 150) if m > .07 else (40, 30, 30, 110)
    return tidy(im)


@functools.lru_cache(None)
def thicket(seed, radius=97):
    """Vines that creep away from the middle and wander: they bend, turn back at the rim, cross each other and send out shoots that curl up.
    Per vine its points (x, y, how thick, how far from the middle along it) and how high it lies."""
    rnd = random.Random(seed); out = []; todo = []
    for i in range(7): a = TAU * (i + rnd.uniform(.1, .8)) / 7; todo.append((math.cos(a) * 5, math.sin(a) * 5, a + rnd.uniform(-.9, .9), rnd.randint(50, 80) if i % 2 else rnd.randint(30, 50), 4.6 if i % 2 else 3.4, 5.0, 0))
    while todo:
        x, y, heading, steps, thick, t, depth = todo.pop(0); curl = rnd.choice((-1, 1)) * rnd.uniform(.03, .1); points = []; tighter = depth and rnd.random() < .7
        for n in range(steps):
            left = 1 - n / steps; points.append((x, y * FLAT, .5 + thick * left ** .75, t))
            curl = clamp(curl + rnd.uniform(-.04, .04), -.17, .17)
            if tighter: curl += (.012 if curl > 0 else -.012) * (1 + n * .1)          # a shoot rolls up
            far = math.hypot(x, y) / radius
            if far > .84 and not tighter: inward = math.atan2(-y, -x); turn = (inward - heading + math.pi) % TAU - math.pi; heading += (.3 if turn > 0 else -.3) * min(1, (far - .84) / .12)
            heading += clamp(curl, -.5, .5); x += math.cos(heading) * 3; y += math.sin(heading) * 3; t += 3
            if math.hypot(x, y) > radius * 1.0: break
            if depth < 2 and n > 5 and rnd.random() < (.085 if depth == 0 else .05) and left > .2:
                todo.append((x, y, heading + rnd.choice((-1, 1)) * rnd.uniform(.6, 1.2), rnd.randint(12, 30) if depth == 0 else rnd.randint(8, 14), max(.7, thick * left * .62), t, depth + 1))
        if len(points) > 3: out.append((points, rnd.random() + (0 if depth else 1)))
    return out


def vine_web(frame, size=(208, 150), seed=7):
    """One thicket of creeping vines on the ground. The current runs along them as light."""
    grown, beat, fade = stage(frame, 5, 3); w, h = size; im, p = blank(w, h); vines = thicket(seed); mx, my = w / 2, h / 2; far = max(pt[3] for v, _ in vines for pt in v)
    reach = far * (.2, .4, .62, .82, 1)[frame] if frame < 5 else 1e9; f = Field(w, h); leaves = Field(w, h)
    for n, (points, z) in enumerate(vines):
        for j, (a, b) in enumerate(zip(points, points[1:])):
            if a[3] > reach: break
            f.line((mx + a[0], my + a[1]), (mx + b[0], my + b[1]), a[2], b[2], a[3], b[3], z, n + 1, grown=reach, fine=.5)
            if j % 5 == 2 and a[2] > 1.15 and a[3] < reach - 6:          # thorns and leaves to both sides in turn
                dx, dy = b[0] - a[0], b[1] - a[1]; q = math.hypot(dx, dy) or 1; side = 1 if (j // 5 + n) % 2 else -1; nx, ny = -dy / q * side, dx / q * side
                if (j // 5) % 3 == 1 and a[2] > 1.3:
                    long = 6 + a[2] * 1.9
                    for s in range(9): ss = s / 8; leaves.stamp(mx + a[0] + nx * (a[2] + long * ss) + dx / q * long * .5 * ss, my + a[1] + ny * (a[2] + long * ss) * .85 + dy / q * long * .5 * ss, max(.35, (1.5 + a[2] * .4) * math.sin(math.pi * ss ** .75) ** .8), a[3], 0, n + 1)
                else: f.line((mx + a[0] + nx * a[2] * .5, my + a[1] + ny * a[2] * .5), (mx + a[0] + nx * (a[2] + 2.8), my + a[1] + ny * (a[2] + 2.4)), .9, .3, a[3], a[3], z, n + 1)
    band = far * .5; shift = (beat or 0) / 3 * band; cold = fade
    for field, soft_ in ((leaves, True), (f, False)):
        for i, d in enumerate(field.d):
            if d > 0: continue
            x, y = i % w, i // w; t = lit_tone(field, i); along = field.t[i]
            if soft_ and f.d[i] <= 0: continue
            c = (VINE[0], VINE[1], VINE[2], VINE[3], VINE[3])[t] if soft_ else VINE[t]
            if beat is not None:
                q = ((along - shift) % band) / band          # light that runs outwards, with a long tail
                if q > .6 and t and not soft_: c = VOLT[4] if q > .93 and t >= 2 else VOLT[3] if q > .86 and t >= 2 else VOLT[2] if q > .8 or t >= 3 else VOLT[1]
                elif q > .8 and soft_ and t >= 2: c = VOLT[2]
            elif not fade and along > reach - 9 and t and not soft_: c = VOLT[3] if t >= 3 else VOLT[2]          # the tips glow as they grow
            if cold: c = CHAR[min(4, t + 1)] if not soft_ or t == 0 else CHAR[2]
            if fade == 2 and soft(x / 6, y / 5, seed) < .42: continue
            p[x, y] = c if fade < 2 else veil(c, 170)
    if beat is not None:          # sparks leap off where the light is
        rnd = random.Random(beat * 3 + 1); lines = []
        for n, (points, z) in enumerate(vines):
            for a in points[3::7]:
                if a[2] > 1.2 and ((a[3] - shift) % band) / band > .88 and rnd.random() < .6:
                    b = rnd.uniform(0, TAU); lines.append(fork((mx + a[0], my + a[1]), (mx + a[0] + math.cos(b) * 8, my + a[1] + math.sin(b) * 6), rnd, 2, 2))
        zap(p, size, lines, VOLT[4], VOLT[2], VOLT[0])
    return tidy(im)


SEED = ramp("201808 5c3c14 946824 c89c40 f0d078")


def spark_seed(frame):
    """A seed with a sprout, charged."""
    w = h = 16; im, p = blank(w, h); tilt = (.22, .08, -.2, -.06)[frame]; c, s = math.cos(tilt), math.sin(tilt)
    def level(x, y): dx, dy = x + .5 - 8, y + .5 - 9; u, v = dx * c + dy * s, -dx * s + dy * c; return 1 - math.hypot(u / (3.4 - max(0, -v) * .28), v / 4.4), u, v
    grid = [[level(x, y) for x in range(w)] for y in range(h)]
    for y in range(1, h - 1):
        for x in range(1, w - 1):
            v, a, b = grid[y][x]
            if v > 0: edge = min(grid[y - 1][x][0], grid[y + 1][x][0], grid[y][x - 1][0], grid[y][x + 1][0]) <= 0; p[x, y] = SEED[0] if edge else SEED[4] if a < -.6 and b < -.4 and v > .25 else SEED[3] if a + b < .3 else SEED[1] if a + b > 2.6 else SEED[2]
    tip = (8 + s * 5, 4.4)          # the sprout
    for x, y, tone in ((tip[0], tip[1] + 1, VINE[2]), (tip[0], tip[1], VINE[3]), (tip[0] + 1, tip[1] - 1, VINE[4]), (tip[0] + 2, tip[1] - 1, VINE[3]), (tip[0] - 1, tip[1], VINE[1])): put(p, (w, h), round(x), round(y), tone, True)
    rnd = random.Random(frame + 4); a = TAU * (.1, .62, .35, .87)[frame]; start = (8 + math.cos(a) * 4, 9 + math.sin(a) * 4.6)
    zap(p, (w, h), [fork(start, (clamp(8 + math.cos(a + .5) * 7.4, 1, 14), clamp(9 + math.sin(a + .5) * 7.4, 1, 14)), rnd, 1.6, 2)], VOLT[4], VOLT[1])
    return im


# Thunderquake ---------------------------------------------------------------------------------------------------------------------
BOLT = ramp("a85c10 f0a820 ffe060 fffbc0 ffffff")          # edge, body, light, bright, core
DUSTY = ((148, 108, 60, 150), (188, 150, 92, 150), (112, 78, 44, 110))
LIFT = (.42, .86, 1, 1, 1, .97, .9, .55, .25, .09, 0)
SLABS = ((-33, 1, 36, 12, .86, 0), (32, -1, 31, 11, .98, 1), (-8, 1, 21, 7, 1.24, 2))          # where its hinge is, which way it rises, how long, how thick, how steep, which one


def quake_slab(frame, k=1.0):
    """Slabs of earth are heaved up steeply, lightning shoots up out of the crack between them, then they drop back into dust."""
    w, h = round(72 * k), round(72 * k); im, p = blank(w, h); size = (w, h); cx, base = w / 2, h - 4 * k; lift = LIFT[frame]; ghost = frame >= 9
    def slab(x, y):
        for hx, way, long, thick, steep, n in SLABS:
            a = steep * (.1 + .9 * lift) * (1 if n < 2 else min(1, lift * 1.3)); c, s = math.cos(a), math.sin(a); dx, dy = (x + .5 - cx) / k - hx, (base - y - .5) / k + (3 if n < 2 else 1)
            u = dx * way * c + dy * s; v = -dx * way * s + dy * c
            end = long - abs((v * 1.25 + n * 2.2) % 5 - 2.5) * 1.3 - (2 if v < 2.5 else 0)
            foot = -2.7 + 4.6 * soft(x / 2.7 / k + n * 9, n, 6) + (2.5 if dx * way < -2 else 0)          # no straight line below it
            if -4 < u < end and v < thick - 1.2 * soft(u / 3 + n * 5, 0, 4) and -6 < dx * way < end * c + 2.5 and (base - y) / k > foot and (n < 2 or lift > .15): return n, u, v, thick, end
        return None
    grid = [[slab(x, y) for x in range(w)] for y in range(h)]; live = 1 <= frame <= 6
    for y in range(1, h - 1):
        for x in range(1, w - 1):
            g = grid[y][x]
            if not g: continue
            n, u, v, thick, end = g; open_ = [not grid[y + j][x + i] or grid[y + j][x + i][0] != n and n == 2 for i, j in ((1, 0), (-1, 0), (0, -1), (0, 1))]
            c = SOIL[0] if any(open_[:3]) else SOIL[1] if open_[3] else SOIL[4] if v > thick - 3 and noise(x // 2, y, 2) < .8 else SOIL[3] if v > thick - 4.6 else SOIL[1] if soft(x / 5 / k, y / 1.3 / k, 8 + n) < .4 or n == 2 and v < 3 or u > end - 2.2 else SOIL[2]
            if live and u > end - 3.6 and not any(open_) and v < thick - 2: c = BOLT[2] if frame in (2, 4, 5) else BOLT[1]          # lit from the crack
            p[x, y] = c if not ghost else veil(c, 170 if frame == 9 else 110)
    for side in (-1, 1) if frame < 9 else (): heap(p, size, cx + side * 30 * k, 7 * k, 3.2 * k, 5 + side)
    if live:          # the light in the crack and the lightning out of it, a new shape in every picture
        rnd = random.Random(frame * 3 + 2); foot = (cx - 1 * k, base - 5 * k); strong = frame in (2, 4, 5)
        if frame == 1: lines = [fork(foot, (cx + 3 * k, base - 30 * k), rnd, 4 * k, 3)]
        else:
            main = fork(foot, (cx + (-10, 7, -4, 9, -7)[frame - 2] * k, 1), rnd, 8 * k, 4); lines = [main]
            for j in ((5, 9, 12), (6, 11), (4, 8, 13), (7, 10, 13), (9,))[frame - 2]: side = 1 if (j + frame) % 2 else -1; lines.append(fork(main[j], (clamp(main[j][0] + side * rnd.uniform(11, 20) * k, 2, w - 3), max(1, main[j][1] - rnd.uniform(9, 17) * k)), rnd, 3.5 * k, 3))
        zap(p, size, lines, BOLT[4], BOLT[2] if frame < 6 else BOLT[1], BOLT[0], fat=999 if strong and k > .8 else 0)
        for y in range(int(base - 13 * k), int(base)):
            for x in range(int(cx - 9 * k), int(cx + 9 * k)):
                e = math.hypot((x + .5 - cx + k) / (6.5 * k), (y + .5 - base + 5 * k) / (7 * k)) + .35 * soft(x / 2.5, y / 2.5, frame)
                if e < (.75, 1.1, .9, 1.05, 1, .7)[frame - 1] and not grid[y][x]: p[x, y] = BOLT[4] if e < .45 else BOLT[3] if e < .7 else BOLT[2] if e < .9 else BOLT[0]
    if 2 <= frame <= 7:          # clods fly
        for j in range(9):
            a = -math.pi * (.12 + .76 * noise(j, 1, 9)); t = (frame - 2 + j * 2) % 6; far = (8 + 7 * t + 10 * noise(j, 2, 9)) * k; x, y = round(cx + math.cos(a) * far * 1.25), round(base - 8 * k + math.sin(a) * far + t ** 2 * 1.1 * k)
            if 2 < x < w - 3 and 2 < y < h - 3 and not p[x, y][3]: put(p, size, x, y, SOIL[4], True); put(p, size, x, y + 1, SOIL[1], True); put(p, size, x + 1, y, SOIL[3], True); put(p, size, x + 1, y + 1, SOIL[0], True)
    if frame >= 6:          # dust in torn streaks that drift apart
        age = frame - 6; thin = (0, 0, .03, .08, .15)[age]
        for y in range(int(base - 26 * k), h - 1):
            for x in range(1, w - 1):
                dx = (x + .5 - cx) / k; side = 1 if dx > 0 else -1; m = soft((dx - side * age * 3.2) / 9.5, ((base - y) / k - age * 1.1 + abs(dx) * .22) / 2.7, 11) * .75 + soft(dx / 3.6, y / k / 2.1 + age, 12) * .25 - .55 - thin - max(0, (base - y) / k - 9 - age * 2.4) * .03 - max(0, abs(dx) - 20 - age * 2.5) * .04 - max(0, 9 - abs(dx) - age) * .02
                if m > 0 and not p[x, y][3]: p[x, y] = DUSTY[1] if m > .085 else DUSTY[0] if m > .03 else DUSTY[2]
    return tidy(im)


PIT = ramp("0c0604 1c0e06 3c1c08 7c3408 c86010")          # the depth: black, then lit from below


@functools.lru_cache(None)
def rift(seed, wide=208):
    """The hole: per column its upper and its lower edge around a jagged middle line. And its side cracks: lines of (x, y, how wide)."""
    rnd = random.Random(seed); mid = fork((-96, 13), (96, -15), rnd, 9, 4); span = []
    def at(line, x):
        for (ax, ay), (bx, by) in zip(line, line[1:]):
            if ax <= x <= bx: return ay + (by - ay) * (x - ax) / max(1e-6, bx - ax)
        return line[-1][1]
    jags = [[(-97 + i * 194 / 30 + rnd.uniform(-2, 2) * (0 < i < 30), rnd.uniform(-1, 1)) for i in range(31)] for _ in range(2)]
    for x in range(-wide // 2, wide // 2):
        u = (x + 96) / 192; half = 0 if not 0 < u < 1 else 27 * math.sin(math.pi * u) ** 1.7 * (.74 + .3 * math.sin(u * 9 + seed))
        c = at(mid, x); span.append((c - half * (.6 + .22 * at(jags[0], x)) - (2.2 * at(jags[0], x) if half > 2 else 0), c + half * (.5 + .2 * at(jags[1], x)) + (2 * at(jags[1], x) if half > 2 else 0), c))
    cracks = []
    for x0, way, turn, long in ((-34, -1, -.5, 50), (22, -1, .45, 42), (-6, 1, .5, 46), (52, 1, -.3, 30)):
        top, bottom, c = span[x0 + wide // 2]; y0 = top + 1 if way < 0 else bottom - 1; a = (-math.pi / 2 if way < 0 else math.pi / 2) + turn
        line = fork((x0, y0), (clamp(x0 + math.cos(a) * long, -99, 99), clamp(y0 + math.sin(a) * long * .8, -70, 70)), rnd, long * .14, 3); cracks.append([(x, y, max(.4, 4.2 * (1 - i / (len(line) - 1)) ** 1.5)) for i, (x, y) in enumerate(line)])
    return span, cracks, mid


def rift_web(frame, size=(208, 150), seed=5):
    """The ground breaks open: a wide jagged hole with dark walls on its far side, lit from below. Clods are thrown up along its edges."""
    grown, beat, fade = stage(frame, 5, 3); w, h = size; im, p = blank(w, h); span, cracks, mid = rift(seed, w); mx, my = w // 2, h / 2; ph = (beat or 0) / 3
    reach = (22, 44, 66, 86, 100)[frame] if frame < 5 else 200; f = Field(w, h)
    def edges(x):
        top, bottom, c = span[x]; q = clamp((reach - abs(x - mx)) / 16) ** .8
        return my + c - (c - top) * q, my + c + (bottom - c) * q, q
    for line in cracks:
        for a, b in zip(line, line[1:]):
            if abs(a[0]) < reach: q = clamp((reach - abs(a[0])) / 30); f.line((mx + a[0], my + a[1]), (mx + b[0], my + b[1]), a[2] * q, b[2] * q, 0, 0, 0, 1)
    hole = [[0] * w for _ in range(h)]
    for x in range(1, w - 1):
        top, bottom, q = edges(x)
        for y in range(max(1, math.ceil(top)), min(h - 1, int(bottom) + 1)):
            if bottom - top > .8: hole[y][x] = 1
    for i, d in enumerate(f.d):
        if d <= 0: hole[i // w][i % w] = hole[i // w][i % w] or 2
    for y in range(2, h - 2):
        for x in range(2, w - 2):
            kind = hole[y][x]
            if kind:
                above = next((n for n in range(1, 30) if not hole[max(0, y - n)][x]), 30); below = next((n for n in range(1, 30) if not hole[min(h - 1, y + n)][x]), 30); deep = above + below - 1
                wall = min(13, deep * .5 + .5)
                if deep <= 2: c = PIT[0] if kind == 1 or above == 1 else PIT[2]          # a hairline
                elif above <= wall:          # the far wall, the light from below climbs it
                    lit = above / wall + .25 * (soft(x / 3.4, y / 1.6, seed + 4) - .5) + (.12 if beat is not None and (x // 14 + beat) % 3 == 0 else 0) - fade * .35
                    c = PIT[0] if above == 1 else PIT[4] if lit > .95 and deep > 7 else PIT[3] if lit > .8 else PIT[2] if lit > .52 or noise(x // 3, 2, seed) < .25 else PIT[1]
                else:          # the depth: a glow far down and a few bright threads
                    glow = .8 - abs((above - wall) / max(1, deep - wall) - .45) * 2.6 + .5 * (soft(x / 9 + ph * 2, y / 3.5, seed + 6) - .5) + min(.25, (deep - 9) * .015) - fade * .7
                    thread = abs(soft(x / 13 + ph, y / 5 + 3, seed + 7) - .5) < .028 and glow > .25 and not fade
                    c = BOLT[4] if thread and glow > .62 else BOLT[2] if thread else BOLT[1] if glow > .86 else PIT[4] if glow > .6 else PIT[3] if glow > .3 else PIT[2] if glow > .02 else PIT[1] if below > 1 else PIT[0]
                p[x, y] = c if fade < 2 else veil(c, 170); continue
            near = min((n for n in range(1, 8) if hole[y - n][x] == 1), default=0) if y > 8 else 0; far = min((n for n in range(1, 6) if hole[y + n][x] == 1), default=0) if y < h - 7 else 0
            crack = any(hole[y + j][x + i] == 2 for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1), (2, 0), (-2, 0)))
            if not (near or far or crack): continue
            lump = soft(x / 4.3, y / 2.9, seed + 3) + (.2 if near == 1 or far == 1 else .08 if 0 < near < 5 or 0 < far < 4 else 0) - (.14 if crack and not (near or far) else 0)          # clods thrown up along both edges
            if lump < .5 + fade * .05 and not (near == 1 and noise(x // 3, 5, seed) < .7): continue
            up = soft(x / 4.3, (y - 1) / 2.9, seed + 3) + (.2 if near == 2 or far == 0 and near == 0 else 0); down = soft(x / 4.3, (y + 1) / 2.9, seed + 3)
            c = SOIL[4] if near == 1 or (up < .5 and not hole[y - 1][x]) else SOIL[0] if down < .5 and far != 1 and not hole[y + 1][x] else SOIL[3] if noise(x // 2, y // 2, 8) < .45 else SOIL[2]
            if far == 1: c = SOIL[1]
            p[x, y] = c if fade < 2 else veil(c, 170)
    if beat is not None:          # sparks climb out of the depth
        rnd = random.Random(beat * 5 + 1); arcs = []
        for n in range(3):
            x = mx + rnd.randint(-46, 46); top, bottom, q = edges(x); a = (x, top + (bottom - top) * .7); arcs.append(fork(a, (x + rnd.uniform(-7, 7), top - rnd.uniform(3, 10)), rnd, 3, 3))
        zap(p, size, arcs, BOLT[4], BOLT[2], BOLT[0])
    return tidy(im)


# Synapse storm --------------------------------------------------------------------------------------------------------------------
SYN = ramp("3c1464 7c2cb0 c050e0 f490f0 ffd4fa")          # edge, body, light, bright, core
NERVE = ramp("e8b860 fff4a8 ffffe4")
FURROW = ramp("2c0c50 541c8c")          # deep in a fold, its flank
STEM = ((7, 15), (9, 24), (13, 33))


def synapse_core(frame, k=1.0):
    """A floating brain of light, seen a little from the side and from above: two halves, winding folds with dark furrows the light runs through, a stem below."""
    w, h = round(104 * k), round(96 * k); im, p = blank(w, h); size = (w, h); cx, cy = w / 2 - 2 * k, 37 * k + 1.6 * k * math.sin(TAU * (frame - 4) / 6); run = (frame - 4) / 6
    solid = (0, 1, 2, 3, 3, 3, 3, 3, 3, 3, 1, 0)[frame]; apart = (0, 0, 0, 0, 0, 0, 0, 0, 0, 0, .1, .3)[frame]
    def folds(dx, dy, seed): return math.sin((dx * .17 - dy * .05 + 7 * soft(dx / 17 + 9, dy / 12, seed) + 3 * soft(dx / 7, dy / 6 + 4, seed + 1)) * 2.5)
    def part(x, y):
        dx, dy = (x + .5 - cx) / k, (y + .5 - cy) / k; tear = apart * 2.2 * soft(x / 6 / k + frame, y / 4 / k, 9)
        g = folds(dx, dy, 4); near = 1 - math.hypot((dx + 1) / 37, (dy - 3) / (20 if dy < 3 else 16)) + .035 * g - tear          # the half on this side
        near = max(near, 1 - math.hypot((dx + 13) / 15, (dy - 12) / 10.5) + .03 * g - tear)
        if near > 0: return 1, near, g, dx, dy
        g2 = folds(dx + 40, dy - 30, 6); other = 1 - math.hypot((dx - 5) / 34, (dy + 5) / 18.5) + .035 * g2 - tear          # the other half looks out above it
        if other > 0: return 2, min(other, -near * 3 + .02), g2, dx, dy
        small = 1 - math.hypot((dx - 24) / 11.5, (dy - 16) / 7.5) - tear          # the small brain behind and below
        if small > 0: return 3, small, math.sin(dy * 1.9 + dx * .25), dx, dy
        best = 9
        for (ax, ay), (bx, by), ra, rb in ((STEM[0], STEM[1], 4.6, 3.6), (STEM[1], STEM[2], 3.6, 2.2)):
            t = clamp(((dx - ax) * (bx - ax) + (dy - ay) * (by - ay)) / ((bx - ax) ** 2 + (by - ay) ** 2)); best = min(best, math.hypot(dx - ax - (bx - ax) * t, dy - ay - (by - ay) * t) / lerp(ra, rb, t))
        return (4, 1 - best, 1, dx, dy) if best < 1 and not apart else (0, 0, 0, dx, dy)
    grid = [[part(x, y) for x in range(w)] for y in range(h)]
    for y in range(1, h - 1):
        for x in range(1, w - 1):
            kind, v, g, dx, dy = grid[y][x]
            if not kind:
                if solid == 3 and soft(x / 4.2 + run * 6, y / 2.8, 6) > .62 and any(grid[min(h - 1, max(0, y + j))][min(w - 1, max(0, x + i))][0] for i, j in ((2, 0), (-2, 0), (0, 2), (0, -2), (3, 0), (-3, 0))): p[x, y] = veil(SYN[2], 110)
                continue
            edge = any(grid[y + j][x + i][0] != kind and (grid[y + j][x + i][0] == 0 or grid[y + j][x + i][0] < kind) for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1)))
            furrow = abs(g) < .34 and v > .07 and kind < 3 or kind == 3 and g < -.3 and v > .12; deep = abs(g) < .13
            shade = v * .7 - dy * .02 + (.1 if g > 0 else 0) - (.12 if kind == 2 else 0)
            if edge: c = SYN[0]
            elif furrow:
                flow = ((dx * .045 + dy * .03 + 1.4 * soft(dx / 22 + 2, dy / 18, 3) - run) % 1) < .32 and solid == 3 and 4 <= frame <= 9          # the light runs through the furrows
                c = (NERVE[2] if deep else NERVE[1]) if flow else FURROW[0] if deep or kind == 3 else FURROW[1]
            elif kind == 4: c = SYN[3] if v > .5 and dx < 10 else SYN[2] if v > .2 else SYN[1]
            else: c = SYN[4] if shade > .5 and abs(g) > .8 else SYN[3] if shade > .3 else SYN[2] if shade > .08 or abs(g) > .75 else SYN[1]
            if solid < 3 and not (furrow or edge): c = SYN[3] if c == SYN[4] else c
            p[x, y] = c if solid >= 2 else veil(c, 170) if solid == 1 else veil(c if furrow or edge else SYN[2], 110) if furrow or edge or soft(x / 3.2, y / 3.2, frame) > .3 else NONE
    for j, (lean, long) in enumerate(((-5, 9), (1, 14), (6, 10)) if solid >= 1 and not apart else ()):          # a few short nerve threads at the end of the stem
        x0, y0 = cx + STEM[2][0] * k, cy + (STEM[2][1] + 1.5) * k; long = long * k * (.6 if solid == 1 else 1)
        for t in range(int(long)):
            x = round(x0 + lean * k * (t / long) ** .7 + 1.5 * k * math.sin(t / 4 + TAU * run + j * 2) * t / long); y = round(y0 + t)
            if not (1 < x < w - 2 and y < h - 2): break
            put(p, size, x, y, SYN[1] if solid == 3 else veil(SYN[1], 170), True)
            if solid == 3 and t == int(long) - 1 and k > .7:
                for i, q in ((1, 0), (-1, 0), (0, 1), (0, -1)): put(p, size, x + i, y + q, SYN[3], True)
                put(p, size, x, y, NERVE[2] if (frame + j) % 3 == 0 else SYN[4], True)
    return tidy(im)


def synapse_hit(frame):
    """A nerve flashes: an uneven knot with branched threads, the light runs out along them."""
    w = h = 50; im, p = blank(w, h); rnd = random.Random(8); f = Field(w, h); reach = (.34, .7, 1, 1, 1, 1, 1)[frame] * 100; gone = (0, 0, 0, .22, .5, .74, .9)[frame] * 100; ox, oy = 23, 26
    def thread(x, y, a, long, thick, t0, share):
        curl = rnd.uniform(-.13, .13); n = int(long / 1.5); last = None
        for i in range(n + 1):
            u = i / n; t = t0 + u * share; r = max(.5, thick * (1 - u) ** .8)
            if last and gone < t <= reach: f.line(last, (x, y), r, r, t, t, 0, 1)
            last = (x, y); curl = clamp(curl + rnd.uniform(-.08, .08), -.24, .24); a += curl; x += math.cos(a) * 1.5; y += math.sin(a) * 1.5
            if i == int(n * .5) and long > 9: branch.append((x, y, a + rnd.choice((-1, 1)) * rnd.uniform(.6, 1), long * .5, r * .8, t, share * .5))
    branch = []
    for a, long in ((-.45, 23), (1.1, 13), (2.3, 20), (3.6, 15), (4.75, 21)): thread(ox + math.cos(a) * 2, oy + math.sin(a) * 2, a, long, 1.9, 8, 92)
    for b in list(branch): thread(*b)
    if gone < 12: f.stamp(ox, oy, 3.3 if frame else 4.4, 0); f.stamp(ox + 1.8, oy - 1.2, 2.2, 0)
    for i, d in enumerate(f.d):
        if d > 0: continue
        x, y = i % w, i // w; t = lit_tone(f, i); front = f.t[i] > reach - 26 and frame < 3 or f.t[i] < 10 and frame < 3
        c = (SYN[2] if f.r[i] < 1 else SYN[1]) if t == 0 else NERVE[2] if front or frame == 2 else NERVE[1] if frame < 5 else SYN[4]
        p[x, y] = c if frame < 6 else veil(c, 170)
    return tidy(im)


@functools.lru_cache(None)
def nerves(seed):
    """Knots of different size (x, y, how large) and the threads between neighbours and out into the open (points, radii, which knots)."""
    rnd = random.Random(seed); knots = [(0.0, 0.0, 5.2)]; threads = []
    while len(knots) < 17:
        a = rnd.uniform(0, TAU); far = rnd.uniform(.2, .93) ** .7; x, y = math.cos(a) * far * 95, math.sin(a) * far * 66
        if all(math.hypot(x - u, (y - v) / FLAT) > 26 for u, v, _ in knots): knots.append((x, y, rnd.choice((2.8, 3.4, 4.2, 5, 6))))
    done = set()
    for i, (x, y, r) in enumerate(knots):
        near = sorted((j for j in range(len(knots)) if j != i), key=lambda j: math.hypot(knots[j][0] - x, (knots[j][1] - y) / FLAT))[:2 + (i % 3 == 0)]
        for j in near:
            if (min(i, j), max(i, j)) in done: continue
            done.add((min(i, j), max(i, j))); u, v, q = knots[j]; bend = rnd.choice((-1, 1)) * rnd.uniform(.14, .3); mid = ((x + u) / 2 - (v - y) * bend, (y + v) / 2 + (u - x) * bend * FLAT)
            threads.append(([(x, y), ((x + mid[0]) / 2 - (v - y) * bend * .3, (y + mid[1]) / 2), mid, ((u + mid[0]) / 2, (v + mid[1]) / 2 + (u - x) * bend * .2), (u, v)], (.9 + r * .36, 1.0, .6, 1.0, .9 + q * .36), i, j))
        for n in range(2 + (r > 3)):          # loose ends
            a = rnd.uniform(0, TAU); long = rnd.uniform(7, 15) + r; curl = rnd.uniform(-.9, .9); pts = [(x + math.cos(a + curl * s / 3) * long * s / 3, y + math.sin(a + curl * s / 3) * long * s / 3 * FLAT) for s in range(4)]
            threads.append((pts, (.5 + r * .22, .6, .42, .3), i, i))
    return knots, threads


def synapse_web(frame, size=(208, 150), seed=4):
    """A net of living nerves on the ground: soft knots, curved threads that taper, light that travels along them."""
    grown, beat, fade = stage(frame, 4, 4); w, h = size; im, p = blank(w, h); knots, threads = nerves(seed); mx, my = w / 2, h / 2; f = Field(w, h)
    reach = (.3, .55, .8, 1.1)[frame] if frame < 4 else 9
    def far(k): return math.hypot(knots[k][0] / 95, knots[k][1] / 66)
    for n, (pts, radii, i, j) in enumerate(threads):
        if max(far(i), far(j)) > reach: continue
        strand(f, [(mx + x, my + y) for x, y in pts], radii, .1, 1)
    for n, (x, y, r) in enumerate(knots):
        if far(n) > reach: continue
        swell = 1 + .12 * math.sin(TAU * ((beat or 0) / 4 + n * .37)); f.stamp(mx + x, my + y, r * swell * .9, 0, 1 + n * .01, n + 2); f.stamp(mx + x + r * .5, my + y - r * .25, r * .62, 0, 1 + n * .01, n + 2); f.stamp(mx + x - r * .45, my + y + r * .3, r * .55, 0, 1 + n * .01, n + 2)
    for i, d in enumerate(f.d):
        if d > 0: continue
        x, y = i % w, i // w; t = lit_tone(f, i); knot = f.id[i] >= 2; n = f.id[i] - 2
        if knot:
            lit = beat is not None and (beat + n) % 4 == 0 or frame < 4 and far(n) > reach - .3
            c = SYN[0] if t == 0 else (NERVE[2] if t >= 3 else NERVE[1] if t == 2 else SYN[3]) if lit and not fade else SYN[4] if t == 4 else SYN[3] if t == 3 else SYN[2] if t == 2 else SYN[1]
        else: c = (SYN[1] if f.r[i] < .95 else SYN[0]) if t == 0 else SYN[3] if t >= 3 else SYN[2]
        if fade: c = SYN[0] if t == 0 else SYN[1] if not knot or t < 3 else SYN[2]
        if fade == 2 and soft(x / 7, y / 5, seed) < .45: continue
        p[x, y] = c if fade < 2 else veil(c, 170)
    for n, (pts, radii, i, j) in enumerate(threads if beat is not None else ()):          # impulses travel from knot to knot
        if i == j and n % 2: continue
        line = smooth(pts, 10); q = ((beat + (n * 7) % 4) % 4 + .5) / 4; at = line[int(q * (len(line) - 1))]; x, y = int(mx + at[0]), int(my + at[1]); back = line[max(0, int(q * (len(line) - 1)) - 4)]
        if not (3 < x < w - 4 and 3 < y < h - 4): continue
        put(p, size, int(mx + back[0]), int(my + back[1]), NERVE[1], True)
        for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)): put(p, size, x + a, y + b, NERVE[1], True)
        put(p, size, x, y, NERVE[2], True)
    return tidy(im)


def pictures():
    return {
        "phantom_lamp": ([phantom_lamp(i) for i in range(12)], 1, 9, False, False), "wisp_bolt": ([wisp_bolt(d, i) for d in range(8) for i in range(4)], 8, 13, True, False),
        "wisp_burst": ([wisp_burst(i) for i in range(7)], 1, 15, False, False), "moor_web": ([moor_web(i) for i in range(10)], 1, 9, False, False),
        "shock_vine": ([shock_vine(i) for i in range(12)], 1, 13, False, False), "vine_web": ([vine_web(i) for i in range(10)], 1, 11, False, False), "spark_seed": ([spark_seed(i) for i in range(4)], 1, 10, True, False),
        "quake_slab": ([quake_slab(i) for i in range(11)], 1, 13, False, False), "rift_web": ([rift_web(i) for i in range(10)], 1, 11, False, False),
        "synapse_core": ([synapse_core(i) for i in range(12)], 1, 9, False, False), "synapse_hit": ([synapse_hit(i) for i in range(7)], 1, 16, False, False), "synapse_web": ([synapse_web(i) for i in range(10)], 1, 11, False, False),
    }


def icons():
    """One clear motif per pair, 48 px at most."""
    lamp = phantom_lamp(4, .78); brain = synapse_core(6, .46)
    return {"ELECTRIC+GHOST": lamp.crop((4, 22, 52, 70)), "ELECTRIC+GRASS": shock_vine(4, .57), "ELECTRIC+GROUND": quake_slab(2, .66), "ELECTRIC+PSYCHIC": brain.crop(brain.getbbox())}
