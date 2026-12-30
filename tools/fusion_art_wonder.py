"""More pictures of fused attacks for fusion_art.py: the lucky star, the dreamworld, the witch's brew and the moon tide.

All of them are drawn by this file, nothing comes from the games. Most shapes are asked point by point how deep a pixel lies inside
them and get their tones from that depth and from where the light falls, clouds are a few large balls, brew and water are noise
that is bent and cut off at certain values, what flies is thrown and falls."""
import functools, math, pathlib, sys
from PIL import Image

sys.dont_write_bytecode = True
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from fusion_art import lerp, noise, outlined, ramp, smooth
from fusion_art_tree import Field, put, spark, tidy
from fusion_art_spirits import soft, stroke, veil
from fusion_art_glow import around, clamp
from fusion_art_shade import stage

TAU = math.tau
NONE = (0, 0, 0, 0)
WHITE = (255, 255, 255, 255)
FLAT = .72           # the ground is seen from above at an angle: this much as high as wide

GOLD = ramp("c8407c e87a1c ffb62c ffe052 fff6a4 fffff0")          # line, rim, shade, body, light, core
ROSE = ramp("9c2c74 e85c9c ff9cc4 ffd4e6")
RIBBON = (ramp("9c2c74 ff7cb4 ffd0e4"), ramp("1c6c8c 54d4dc c8fcf4"), ramp("5c34a4 b088f8 e8d8ff"))
CLOVER = ramp("0c4c34 1c8444 44c458 98ec6c e4ffa4")
MEADOW = ((20, 92, 60, 170), (40, 140, 76, 170))

CASTLE = ramp("4c2474 b074c4 f0a4d0 ffd4e4 fff4f0")              # line, shade, wall, light, rim light
ROOF = ramp("4c2474 6c44b4 9c74e8 c8a8ff f0e0ff")
TRIM = ramp("b06c2c f0b048 ffe48c fffbd8")
PUFF = ramp("4c2c84 a884dc f0bce4 ffe4f0 ffffff")                # line, deep shade, shade, body, light
NIGHTSKY = ((36, 24, 100, 255), (72, 48, 156, 255), (36, 24, 100, 170))
FLEECE = ramp("3c1c6c 9c84dc dcc8f8 ffffff")
FACE = ramp("3c1c6c 6c4ca4 9478d0")

IRON = ramp("0c0810 1c1828 34304c 5c5884 9c9cd0")
BREW = ramp("14402c 1c8c4c 44d85c a4fc6c f0ffb4")
PINK = ramp("8c1c74 e044a4 ff84cc ffc8ec")
STEAM = ((255, 196, 236, 170), (212, 255, 200, 170), (255, 240, 252, 255))

MOON = ramp("5c5cac b8b0d8 e8dcc0 fff4d4 fffff4")                # line, spots, shade, body, light
SEA = ramp("0c1444 142c74 2450a8 4884d8 8cc0f4")
SILVER = ((176, 188, 240, 255), (232, 236, 255, 255), (255, 208, 236, 255))
DEEP = ((12, 20, 68, 170), (20, 40, 112, 170), (36, 72, 160, 170))


def blank(w, h): im = Image.new("RGBA", (w, h)); return im, im.load()
def solid(im): return im.point([*range(256)] * 3 + [255 if a else 0 for a in range(256)])
def cropped(im): return im.crop(im.getbbox())


def painted(w, h, tone, line=None):
    """Asks `tone` for every pixel, then draws a line around all of it."""
    im, p = blank(w, h)
    for y in range(h):
        for x in range(w):
            c = tone(x + .5, y + .5)
            if c: p[x, y] = c
    return outlined(im, line) if line else im


def ringed(im, line, alpha=255):
    """A line around what is solid only: veils and light keep their open edge."""
    w, h = im.size; a = im.load(); out = im.copy(); b = out.load()
    for y in range(h):
        for x in range(w):
            if a[x, y][3] < alpha and any(0 <= x + i < w and 0 <= y + j < h and a[x + i, y + j][3] == 255 for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1))): b[x, y] = line
    return out


def twinkle(p, size, x, y, big, soft_, core=WHITE):
    """A star of light with four rays."""
    x, y = int(x), int(y)
    for j in range(1, 3 if big else 2):
        for dx, dy in ((j, 0), (-j, 0), (0, j), (0, -j)): put(p, size, x + dx, y + dy, core if j == 1 and big else soft_, True)
    put(p, size, x, y, core, True)


def ball(dx, dy, r):
    """How bright a ball is at a point: from -1 in its shade at the lower right to 1 where the light falls, None outside."""
    q = (dx * dx + dy * dy) / (r * r)
    return None if q > 1 else (-dx * .5 - dy * .8) / r + (1 - q) * .35


# Lucky Star -----------------------------------------------------------------------------------------------------------------------
def star_depth(u, v, big, waist=.56, turn=0.0):
    """How deep a point lies inside a star with five points, the first one at the top. Below 0 outside."""
    a = (math.atan2(u, -v) - turn) % (TAU / 5); a = min(a, TAU / 5 - a); r = math.hypot(u, v); x, y = r * math.cos(a), r * math.sin(a)
    ix, iy = big * waist * math.cos(TAU / 10), big * waist * math.sin(TAU / 10); ex, ey = ix - big, iy; l = math.hypot(ex, ey)
    return -((x - big) * ey - y * ex) / l


def lucky_star(frame, k=1.0, glow=True):
    """A plump golden star that turns round its upright axis: half a turn in eight pictures, both sides look the same. It never gets narrower than a third."""
    side = round(48 * k); m = side / 2; a = math.pi * (frame + .5) / 8; c, s = math.cos(a), math.sin(a); big = 17.5 * k; thick = 5 * k; flip = 1 if c >= 0 else -1; wide = .36 + .64 * abs(c); cy = m + 1.2 * k
    front = flip * s * thick / 2; facing = abs(c)
    def shift(v): return front * clamp((v + big) / (big * .62))          # the points are thin: no rim at the top
    def tone(x, y):
        v = y - cy; off = shift(v); u = (x - m - off) / wide; d = star_depth(u, v, big) + .9 * k
        if d > 0:          # the side that looks at us
            lit = d - (u * .22 + v * .3) * (.5 + .5 * facing)
            if d < 1.5 * k: return GOLD[4] if u + v < 2 * k else GOLD[3]
            return GOLD[5] if lit > 9.5 * k else GOLD[4] if lit > 6.2 * k else GOLD[3] if lit > 1.5 * k or facing > .8 else GOLD[2]
        if max(star_depth((x - m - off * (1 - q / 4)) / wide, v, big) for q in range(1, 9)) + .9 * k > 0: return GOLD[2] if star_depth((x - m - off * .4) / wide, v, big) > -.9 * k else GOLD[1]          # its rim
    im = painted(side, side, tone, GOLD[0]); p = im.load(); size = (side, side)
    if glow:
        halo = ringed(im, (255, 170, 200, 150), 150); im = halo; p = im.load()
        for n in range(5):          # lights that circle it
            turn = TAU * n / 5 + a * 2 + .4; z = math.sin(turn); x, y = m + math.cos(turn) * 21 * k, cy + (n - 2) * 7.5 * k + z * 2
            if abs(x - m) < 9 * k and z < 0: continue
            twinkle(p, size, x, y, (n + frame) % 2 == 0, ROSE[2] if n % 2 else GOLD[3])
        twinkle(p, size, m + front - 6 * k * wide, cy - 7 * k, facing > .6, GOLD[4])
    return im


THROWN = [(noise(n, 1), noise(n, 2), noise(n, 3), noise(n, 4)) for n in range(26)]


FLYING = ((-1.05, 13.4, 5.2, 0), (-.62, 15.8, 4.1, 1), (-.2, 14.2, 5.4, 0), (.24, 16.2, 3.8, 0), (.62, 14.6, 5, 1), (1.04, 13.2, 4.4, 0),
          (-.86, 10.2, 2.7, 2), (-.04, 11.4, 2.9, 2), (.44, 9.8, 2.5, 2), (.86, 11, 2.7, 2), (-.42, 12.6, 0, 3), (.8, 12.2, 0, 3))          # where it leans, how fast, how large, what: star, pink star, coin, ribbon


def thrown(n, t):
    """Where the n-th thing of the fountain is after t pictures, and where it is heading."""
    lean, speed, _, _ = FLYING[n]; vx = math.sin(lean) * speed * .35; vy = speed * (.55 + .45 * math.cos(lean)); fall = 3.4
    return 30 + vx * t, 52 - vy * t + fall * t * t / 2, vx, -vy + fall * t


def lucky_burst(frame):
    """The star bursts into a fountain: a few stars fly up in arcs with thin trails of light, with coins of light and two ribbons, and come down."""
    w, h = 60, 56; size = (w, h); t = (0, .9, 2.3, 3.3, 4.2, 5, 5.7, 6.3)[frame]; f = Field(w, h); im, p = blank(w, h); small = (0, .55, .85, 1, 1, 1, .78, .5)[frame]
    for n, (_, _, big, kind) in enumerate(FLYING):
        x, y, vx, vy = thrown(n, t)
        if kind == 3:
            line = []
            for q in range(9):          # a ribbon: the way it came, waving
                tt = t - q * .2
                if tt < .3: break
                px_, py_, ax, ay = thrown(n, tt); l = math.hypot(ax, ay) or 1; wave = math.sin(q * 1.3 + n + frame * 1.4) * 2.2 * min(1, q / 2); line.append((px_ - ay / l * wave, py_ + ax / l * wave))
            if len(line) > 2 and 1 < frame < 7: stroke(f, line, [.5, 1.1, 1.1, .4], n, 10 + n, 4)
    for y in range(h):
        for x in range(w):
            i = y * w + x
            if f.d[i] <= 0: tones = RIBBON[f.id[i] % 2]; p[x, y] = tones[2] if f.d[i] < -.7 or 30 < f.t[i] < 45 else tones[1]
            elif frame == 1 and 0 <= 54.5 - y < 15 and abs(x + .5 - 30) < 5.5 * (1 - (54.5 - y) / 15) ** 1.4: p[x, y] = WHITE if abs(x + .5 - 30) < 2 * (1 - (54.5 - y) / 15) else GOLD[4]
    for n, (_, _, big, kind) in enumerate(FLYING if frame else ()):
        x, y, _, _ = thrown(n, t); big *= small; turn = n * 1.7 + frame * (.5 + n % 3 * .2)
        if kind == 3 or y > 51 - big: continue
        for py in range(int(y - big - 1), int(y + big + 2)):
            for px_ in range(int(x - big - 1), int(x + big + 2)):
                dx, dy = px_ + .5 - x, py + .5 - y
                if kind < 2:
                    d = star_depth(dx, dy, big + .8, .5, turn)
                    if d > 0: put(p, size, px_, py, WHITE if d > big * .34 else (ROSE[3] if kind else GOLD[4]) if dx + dy < 0 else (ROSE[2] if kind else GOLD[3]), True)
                else:          # a coin that turns
                    wide = big * max(.36, abs(math.cos(turn))); q = (dx / wide) ** 2 + (dy / big) ** 2
                    if q < 1: put(p, size, px_, py, GOLD[5] if q < .3 and dx + dy < .5 else GOLD[2] if q > .62 and dx + dy > 0 else GOLD[4] if q < .62 else GOLD[3], True)
    if frame == 0:          # the star flashes
        for y in range(26, h):
            for x in range(w):
                dx, dy = x + .5 - 30, y + .5 - 42; d = 13 - max(abs(dx), abs(dy)) - min(abs(dx), abs(dy)) * 2.6; q = star_depth(dx, dy, 11)
                if q > 0 or d > 0: p[x, y] = WHITE if q > 1.5 or d > 5 else GOLD[4] if q > 0 else GOLD[3]
    im = outlined(tidy(im), ROSE[0]); p = im.load()
    for n, (_, _, big, kind) in enumerate(FLYING if frame > 1 else ()):          # thin trails of light
        for q in range(2, 9 if kind < 2 else 5):
            tt = t - q * .13 - big * small * .09
            if tt < .2 or kind == 3: break
            x, y, _, _ = thrown(n, tt)
            if 0 <= int(x) < w and 0 <= int(y) < 53 and not p[int(x), int(y)][3] and (frame < 7 or q < 5): p[int(x), int(y)] = GOLD[4] if q < 4 else GOLD[2] if q < 6 else ROSE[1]
    for i in range(-9, 10):          # light on the ground it springs from
        reach = (9, 9, 8, 7, 6, 5, 3, 0)[frame]
        if abs(i) <= reach and (abs(i) < reach - 2 or i % 2): put(p, size, 30 + i, 55, GOLD[4] if abs(i) < reach * .5 else GOLD[2], True); abs(i) < reach * .6 and i % 3 and put(p, size, 30 + i, 54, GOLD[5] if abs(i) < 3 else GOLD[3], True)
    for n in range(6 if frame > 1 else 0):
        x, y, _, _ = thrown(n, t * .62 + .4)
        if 2 < x < w - 3 and 2 < y < 50 and (n + frame) % 2 and not p[int(x), int(y)][3]: twinkle(p, size, x, y, frame == 7, ROSE[2] if n % 2 else GOLD[3])
    return im


def crescent(ux, uy, big, turn):
    """How deep a point lies inside a drift that is bent like a sickle, and how far along it (-1 to 1)."""
    c, s = math.cos(turn), math.sin(turn); x, y = ux * c + uy * s, -ux * s + uy * c
    outer = big - math.hypot(x, y); inner = math.hypot(x + big * .16, y + big * .66) - big * .93
    return min(outer, inner), x / big


@functools.lru_cache(None)
def lucky_parts(size, radius, seed):
    """Drifts of clover, bent like sickles, that all lie the same way: where they are and what grows in them."""
    w, h = size; mx, my = w / 2, h / 2; drifts = [(0.0, -10.0, 40.0, .1)]; n = 0
    while len(drifts) < 13 and n < 900:
        n += 1; a = TAU * noise(n, seed, 1); far = radius * (.42 + .5 * noise(n, seed, 2)); x, y = math.cos(a) * far, math.sin(a) * far; big = (36 - 20 * far / radius) * (.8 + .4 * noise(n, seed, 3))
        if all(math.hypot(x - u, (y - v) * 1.25) > (big + b) * .8 for u, v, b, _ in drifts): drifts.append((x, y, big, .1 + .8 * math.sin(x / radius * 1.5 + y / radius * .8) + .3 * (noise(n, seed, 4) - .5)))
    def where(x, y):
        ux, uy = x - mx, (y - my) / FLAT; ux += 5 * (soft(x / 13, y / 11, seed) - .5); uy += 5 * (soft(x / 13 + 7, y / 11, seed + 1) - .5); best = (-9, 0, -1)
        for j, (dx, dy, big, turn) in enumerate(drifts):
            d, along = crescent(ux - dx, uy - dy, big, turn)
            if d > best[0]: best = (d, along, j)
        return best
    ground = [where(x + .5, y + .5) for y in range(h) for x in range(w)]; plants = []
    for gy in range(0, h, 5):
        for gx in range(0, w, 6):
            x, y = gx + 1 + 4 * noise(gx, gy, seed, 5), gy + 1 + 3 * noise(gx, gy, seed, 6); d, along, j = where(x, y)
            if d > 1.6: plants.append((y, x, d, j, noise(gx, gy, seed, 7), len(plants)))
    return drifts, ground, sorted(plants)


def clover(p, size, x, y, big, tones, lucky):
    """Leaves of clover seen from above: three, or four for the lucky ones."""
    n = 4 if lucky else 3; lobes = [(math.cos(TAU * i / n + .6) * big * .52, math.sin(TAU * i / n + .6) * big * .52 * .8) for i in range(n)]
    for py in range(int(y - big - 1), int(y + big + 2)):
        for px_ in range(int(x - big - 1), int(x + big + 2)):
            dx, dy = px_ + .5 - x, py + .5 - y; best = min(math.hypot(dx - a, (dy - b) / .8) for a, b in lobes) - big * .5
            near = sorted(math.hypot(dx - a, (dy - b) / .8) for a, b in lobes)
            if best < 1: put(p, size, px_, py, tones[0] if best > 0 or (near[1] - near[0] < .75 and big > 2.4) else tones[2] if math.hypot(dx, dy) < .8 else tones[4] if best < -big * .28 and dx + dy < 0 else tones[3], True)


def bloom(p, size, x, y, big, heart, petals, line):
    """A small flower of light with five petals."""
    for py in range(int(y - big - 2), int(y + big + 3)):
        for px_ in range(int(x - big - 2), int(x + big + 3)):
            dx, dy = px_ + .5 - x, (py + .5 - y) / .86; r = math.hypot(dx, dy); d = big * (.62 + .38 * math.cos(5 * math.atan2(dy, dx) + 1.3)) - r
            if d > -1: put(p, size, px_, py, line if d < 0 else heart if r < big * .3 else petals[1] if d > big * .25 or dx + dy < 0 else petals[0], True)


def lucky_web(frame, size=(176, 126), radius=86, seed=5):
    """Clover and small flowers of light spring up in drifts. 0 to 3 they spread, 4 to 7 a wave of light runs over them, 8 and 9 they go."""
    grown, beat, fade = stage(frame, 4, 4); w, h = size; drifts, ground, plants = lucky_parts(size, radius, seed); im, p = blank(w, h); mx, my = w / 2, h / 2
    front = radius * (.3, .56, .82, 1.1)[frame] if grown <= 1 else 1e9
    def age(j): dx, dy, big, _ = drifts[j]; return clamp((front - math.hypot(dx, dy) - big * .3) / 26)
    ages = [age(j) for j in range(len(drifts))]
    for y in range(h):          # the moss they grow on
        for x in range(w):
            d, along, j = ground[y * w + x]
            if j < 0 or d < 0: continue
            if d < (1 - ages[j]) * 9 + fade * 2.2 or (fade == 2 and noise(x // 2, y, 3) < .5): continue
            p[x, y] = MEADOW[1] if d > 3.4 and soft(x / 3, y / 2, 4) > .42 else MEADOW[0]
    wave = None if beat is None else -radius * .9 + beat * radius * .6
    for y, x, d, j, kind, number in plants:
        a = ages[j]
        if d < (1 - a) * 9 + 1.6 or (fade and noise(number, 8) < (.3, .62)[fade - 1]): continue
        lit = wave is not None and abs((x - mx) + (y - my) * .5 - wave) < radius * .24; young = a < .7 or (grown <= 1 and d < (1 - a) * 9 + 5)
        if kind < .3 and d > 2.4:          # a flower of light
            big = 1.4 if young else 4.2 if lit else 3.3; tones = (ROSE[2], ROSE[3]) if number % 3 else (GOLD[3], GOLD[4])
            bloom(p, size, x, y - 1, big, GOLD[5] if number % 3 == 0 or lit else GOLD[3], (tones[1], WHITE) if lit else tones, ROSE[0] if number % 3 else GOLD[1])
            if lit and number % 2: twinkle(p, size, x, y - 1, False, WHITE)
        else:
            lucky = kind > .86; big = (1.6 if young else 4.3 if lucky else 3.1 + .7 * noise(number, 2))
            tones = CLOVER if not lit else (CLOVER[0], CLOVER[2], CLOVER[3], CLOVER[4], (248, 255, 214, 255))
            if lucky and not young: tones = (tones[0], tones[1], GOLD[3], tones[3] if not lit else GOLD[4], GOLD[4])
            clover(p, size, x, y, big, tones, lucky)
    for n in range(30):          # lights that rise
        a = TAU * noise(n, seed, 11); far = radius * math.sqrt(noise(n, seed, 12)); x, y = mx + math.cos(a) * far, my + math.sin(a) * far * FLAT
        if far > front - 8 or ground[int(y) * w + int(x)][0] < -6: continue
        if fade or (beat is not None and (n + beat) % 4 == 0) or (grown <= 1 and far > front - 30 and n % 2): twinkle(p, size, x, y - 3 - fade * 4 - 3 * noise(n, 13), (n + frame) % 3 == 0, GOLD[4] if n % 2 else ROSE[2])
    return im


# Dreamworld -----------------------------------------------------------------------------------------------------------------------
def puffs(p, size, balls, tones=PUFF, squash=.8, alpha=255):
    """A cloud of a few large balls, the lower ones in front. balls: x, y, radius."""
    for bx, by, r in sorted(balls, key=lambda b: b[1]):
        if r < .8: continue
        for y in range(max(0, int(by - r * squash)), min(size[1], int(by + r * squash) + 1)):
            for x in range(max(0, int(bx - r)), min(size[0], int(bx + r) + 1)):
                b = ball(x + .5 - bx, (y + .5 - by) / squash, r)
                if b is not None: c = tones[4] if b > .62 else tones[3] if b > .05 else tones[2] if b > -.42 else tones[1]; p[x, y] = c if alpha == 255 else veil(c, alpha)


TOWERS = ((52, 3.6, 72, 27, 12, 0), (77, 3.6, 72, 39, 11, 0), (64, 9, 77, 36, 21, 1), (41, 6.5, 79, 47, 15, 2), (88, 6.5, 79, 51, 14, 2), (25, 4.6, 80, 60, 11, 0), (103, 4.6, 80, 62, 11, 0))          # x, half as wide, foot, top of the wall, roof, kind
WINDOWS = ((64, 43), (60, 54), (68, 54), (41, 53), (41, 63), (88, 57), (88, 66), (25, 66), (103, 68), (52, 34), (77, 46), (33, 72), (96, 72), (50, 70), (78, 70))
ISLAND = ((64, 84, 19), (43, 85, 15), (86, 86, 15), (25, 87, 11), (104, 87, 11), (54, 92, 12), (77, 93, 11), (12, 89, 6), (117, 89, 6), (65, 98, 7))
COVER = ((64, 52, 24), (40, 62, 19), (90, 64, 19), (62, 30, 15), (24, 72, 13), (104, 73, 13), (76, 44, 14))


def castle_tone(x, y, lit):
    """The castle of the dreamworld: towers with pointed roofs, a wall with a gate, windows that are lit or dark."""
    for n, (wx, wy) in enumerate(WINDOWS):          # windows with a round top
        dx, dy = abs(x - wx), y - wy
        if dx < 1.5 and -2.6 < dy < 2.5 and (dy > -1.5 or dx < .8): return (TRIM[3] if dy < 0 else TRIM[2]) if n in lit else ROOF[0]
    best = None
    for cx, hw, foot, top, roof, kind in TOWERS[::-1]:
        rel = (x - cx) / hw
        if top - roof < y <= top + .5:          # the roof
            half = (hw + 2.2) * ((y - top + roof) / roof) ** 1.25 + .4; q = (x - cx) / half
            if abs(q) < 1: best = ROOF[4] if q < -.55 else ROOF[3] if q < -.05 else ROOF[2] if q < .5 else ROOF[1]
        elif top < y < top + 3.2 and abs(rel) < 1 + 1.4 / hw: best = TRIM[3] if rel < -.4 else TRIM[2] if rel < .45 else TRIM[1]          # a band of gold
        elif top < y < foot and abs(rel) < 1: best = CASTLE[4] if rel < -.66 else CASTLE[3] if rel < -.05 else CASTLE[2] if rel < .52 else CASTLE[1]
        elif kind and top - roof - 7 < y <= top - roof and abs(x - cx) < .9: best = TRIM[2]          # the pole of its flag
        elif kind == 1 and top - roof - 7 < y < top - roof - 2.4 and 0 < x - cx < 6.5 - abs(y - (top - roof - 4.7)) * 1.6: best = ROSE[1] if y < top - roof - 4.7 else ROSE[2]
        if best: return best
    if 26 < x < 102 and y < 81:          # the wall and its gate
        high = 67.5 if int((x - 26) / 3.2) % 2 else 65
        if y > high:
            gx, gy = abs(x - 64), y - 73
            if gx < 4.2 and gy > -math.sqrt(max(0, 17.6 - gx * gx)): return TRIM[3] if gx < 1.6 and gy > -2 else TRIM[2] if gx < 3 else TRIM[0]
            return CASTLE[3] if y < high + 1.3 else CASTLE[1] if y > 76 or int(x * .5 + int(y / 3) * 1.5) % 4 == 0 and int(y) % 3 == 0 else CASTLE[2]
    return None


def dream_castle(frame, k=1.0):
    """A small castle on an island of cloud: 0 to 3 it comes out of the clouds, 4 to 9 it floats and its windows light up in turn, 10 and 11 it goes."""
    w, h = round(128 * k), round(104 * k); size = (w, h); bob = (0, -1, -1, 0, 1, 1)[frame - 4] if 4 <= frame <= 9 else 0; shown = 0 < frame < 11
    cover = (.72, 1, .66, .3, 0, 0, 0, 0, 0, 0, .7, .5)[frame]; land = (.62, .9, 1, 1, 1, 1, 1, 1, 1, 1, .95, .5)[frame]; thin = frame in (0, 11)
    lit = {n for n in range(len(WINDOWS)) if frame >= 3 and (n * 5 + frame) % 6 < 3} if shown else set()
    def scaled(balls, by): return [((64 + (x - 64) * by) * k, (y + bob - (1 - by) * (y - 70) * .0) * k + (1 - by) * 0, r * by * k) for x, y, r in balls]
    im, p = blank(w, h)
    puffs(p, size, scaled(ISLAND[:5], land))
    if shown:
        for y in range(h):
            for x in range(w):
                c = castle_tone((x + .5) / k, (y + .5) / k - bob, lit)
                if c: p[x, y] = c
    puffs(p, size, scaled(ISLAND[5:], land) + [(x * k, (y + bob - 3) * k, r * .62 * k) for x, y, r in ((36, 86, 13), (93, 87, 12), (64, 88, 14))])
    if cover: puffs(p, size, [((64 + (x - 64) * (1.25 - cover * .25)) * k, (y + bob) * k, r * cover * k) for x, y, r in COVER])
    for n in range(0 if thin else 7):          # the cloud trails away below
        x = (20 + n * 15 + 5 * noise(n, 3)) * k; long = (5 + 7 * noise(n, 4) + (5 if 2 < n < 5 else 0)) * k * land
        for q in range(int(long)):
            yy = int((91 + bob) * k + q + (4 * k if 1 < n < 5 else 0)); xx = int(x + math.sin(q / 2.5 + n) * 1.2)
            for i in range(-1 if q < long * .5 else 0, 1 if q < long * .8 else 0 + 1): put(p, size, xx + i, yy, PUFF[2] if q < long * .5 else PUFF[1])
    im = outlined(tidy(im), PUFF[0]); p = im.load()
    for n in range(14):          # stars around it
        a = TAU * noise(n, 1); x, y = (64 + math.cos(a) * (44 + 16 * noise(n, 2))) * k, (48 + math.sin(a) * (30 + 12 * noise(n, 3)) + bob) * k
        if frame and (n + frame) % 3 == 0 and 2 < x < w - 3 and 2 < y < h - 3 and (not p[int(x), int(y)][3] or frame > 9): twinkle(p, size, x, y, n % 2 == 0 and k > .6, TRIM[2] if n % 3 else ROSE[2])
    return im


LEAP = ((3, 0, ((-6, 5, -1, 5), (-3, 5, 1, 5), (5, 5, 2, 5), (8, 5, 3, 5))), (0, -.22, ((-6, 5, -5, 8), (-3, 5, -4, 8), (5, 4, 4, 6), (8, 4, 7, 6))), (-4, -.2, ((-6, 4, -8, 6), (-4, 5, -7, 6), (5, 4, 6, 6), (8, 4, 9, 5))),
        (-6, 0, ((-6, 5, -5, 4), (-3, 5, -4, 4), (5, 5, 4, 4), (8, 5, 5, 4))), (-3, .2, ((-6, 4, -6, 6), (-3, 4, -5, 6), (5, 5, 6, 7), (8, 5, 8, 7))), (1, .14, ((-6, 5, -4, 5), (-3, 5, -3, 5), (5, 5, 2, 7), (8, 5, 3, 7))))          # how high, how tilted, the legs: x, y of the hip, where the foot points


def dream_sheep(frame):
    """A round sheep of cloud leaps to the right."""
    w, h = 40, 34; size = (w, h); up, tilt, legs = LEAP[frame]; cx, cy = 18.5, 17 + up; c, s = math.cos(tilt), math.sin(tilt); im, p = blank(w, h)
    def at(x, y): return (cx + x * c - y * s, cy + x * s + y * c)
    for hx, hy, fx, fy in legs:          # thin dark legs
        a, b = at(hx, hy), at(hx + fx * .55, hy + fy * .95); n = 12
        for i in range(n + 1):
            u = i / n; x, y = lerp(a[0], b[0], u), lerp(a[1], b[1], u)
            for dx in (0, 1): put(p, size, int(x) + dx, int(y), FACE[0] if u > .82 else FACE[1], True)
    puffs(p, size, [(*at(x, y), r) for x, y, r in ((-10.5, -1.5, 3.6), (-6.5, 0, 6.6), (0, -2.5, 8.2), (6.5, -.5, 6.4), (-2.5, 3, 6.6), (4, 3.2, 6))], (PUFF[0], FLEECE[1], FLEECE[2], FLEECE[3], WHITE), .86)
    hx, hy = at(12.5, -1.5)
    for y in range(h):          # its head
        for x in range(w):
            dx, dy = x + .5 - hx, y + .5 - hy; q = (dx / 4.6) ** 2 + (dy / 4) ** 2
            if q < 1: p[x, y] = WHITE if 1 < dx < 3 and -1.6 < dy < .4 and not (2 < dx and dy > -.6) else FACE[0] if 1 < dx < 3 and -1.6 < dy < .4 else FACE[2] if dx + dy < -1 and q < .8 else FACE[1]
            elif (dx + 3.4) ** 2 / 9 + (dy - 1.6 - dx * .5) ** 2 / 2.6 < 1 and dx < -1: p[x, y] = FACE[1]          # an ear
    puffs(p, size, [(hx - 1.5, hy - 4.4, 3.4), (hx + 1.8, hy - 3.9, 2.6)], (PUFF[0], FLEECE[1], FLEECE[2], FLEECE[3], WHITE), .86)
    im = outlined(im, FLEECE[0]); p = im.load()
    for n in range(3):          # what it leaves behind
        x, y = 5 - n * 1.5 + (frame * 5 + n * 7) % 6 * -.6, 22 - n * 6 + up * .5 + n * frame % 3
        if (n + frame) % 2 == 0 and not p[int(x), int(y)][3]: twinkle(p, size, x, y, n == 0, PUFF[2] if n % 2 else TRIM[2])
    return im


def sleep_puff(frame):
    """A puff of cloud bursts into a ring of smaller ones and stars."""
    side = 40; size = (side, side); m = side / 2; im, p = blank(side, side); out = (0, 3, 9, 13, 15.5, 17)[frame]; big = (6.5, 8, 6.2, 4.8, 2.6, 0)[frame]
    balls = [(m, m + 1, big * 1.25)] if frame < 2 else []
    balls += [(m + math.cos(TAU * i / 7 + .4 + frame * .12) * out * (.82 + .3 * noise(i, 1)), m + math.sin(TAU * i / 7 + .4 + frame * .12) * out * (.82 + .3 * noise(i, 1)) * .9, big * (.72 + .5 * noise(i, 2))) for i in range(7) if frame < 5 and (frame < 4 or i % 2)]
    puffs(p, size, balls, PUFF, .88)
    im = outlined(im, PUFF[0]); p = im.load()
    if frame in (1, 2):          # a star flashes in the middle
        long = (0, 9, 6)[frame]
        for y in range(side):
            for x in range(side):
                dx, dy = abs(x + .5 - m), abs(y + .5 - m); d = long - max(dx, dy) - min(dx, dy) * 2.8
                if d > 0: p[x, y] = WHITE if d > 2 else TRIM[3] if d > .8 else TRIM[2]
    for n in range((0, 4, 7, 9, 9, 8)[frame]):
        a = TAU * noise(n, 5) + n; far = out * (.5 + .62 * noise(n, 6)) + 2; x, y = m + math.cos(a) * far, m + math.sin(a) * far
        if 2 < x < side - 3 and 2 < y < side - 3: twinkle(p, size, x, y, (n + frame) % 3 == 0, TRIM[2] if n % 2 else ROSE[2])
    return im


@functools.lru_cache(None)
def cloud_parts(size, radius, seed):
    """A sea of clouds: where they lie and how large they are, and the stars of the night between them."""
    w, h = size; mx, my = w / 2, h / 2; balls = []; n = 0
    while len(balls) < 26 and n < 4000:
        n += 1; a = TAU * noise(n, seed, 1); far = radius * (.05 + .9 * math.sqrt(noise(n, seed, 2))) * (.88 + .12 * math.sin(a * 3 + seed)); x, y = math.cos(a) * far, math.sin(a) * far; r = (14.5 - 7 * (far / radius) ** 2) * (.74 + .5 * noise(n, seed, 3))
        if all(math.hypot(x - u, (y - v) * 1.15) > (r + q) * 1.42 + 3 + 6 * noise(n, len(balls), 4) for u, v, q in balls): balls.append((x, y, r))
    stars = [(mx + math.cos(a) * r, my + math.sin(a) * r * FLAT, r) for a, r in ((noise(n, seed, 5) * TAU, radius * .86 * math.sqrt(noise(n, seed, 6))) for n in range(150))]
    return balls, stars


def cloud_web(frame, size=(200, 144), radius=97, seed=4):
    """A sea of clouds with the night sky in its gaps. 0 to 3 it spreads, 4 to 7 the clouds drift and the stars take turns, 8 and 9 it thins out."""
    grown, beat, fade = stage(frame, 4, 4); w, h = size; mx, my = w / 2, h / 2; balls, stars = cloud_parts(size, radius, seed); front = radius * (.34, .6, .86, 1.12)[frame] if grown <= 1 else 1e9
    now = []
    for n, (x, y, r) in enumerate(balls):
        far = math.hypot(x, y); r *= clamp((front - far) / 28) * (1, .74, .46)[fade]
        drift = 1.3 * math.sin(TAU * beat / 4 + n * 1.7) if beat is not None else 0
        if r > 1.5: now += [(mx + x + drift, my + y * FLAT, r), (mx + x + drift - r * .86, my + y * FLAT + r * .24, r * .62), (mx + x + drift + r * .8, my + y * FLAT + r * .3, r * .54)]
    sky, q = blank(w, h)
    for bx, by, r in now if fade < 2 else ():          # the night shows around every cloud
        reach = r + 15 - fade * 6
        for y in range(max(0, int(by - reach * FLAT)), min(h, int(by + reach * FLAT) + 1)):
            for x in range(max(0, int(bx - reach)), min(w, int(bx + reach) + 1)):
                d = math.hypot(x + .5 - bx, (y + .5 - by) / FLAT) - r
                if d < 15 - fade * 6 - 5 * soft(x / 5, y / 4, seed) and math.hypot(x - mx, (y - my) / FLAT) < radius * (.7 + .26 * soft(x / 30, y / 22, seed + 3)):
                    q[x, y] = NIGHTSKY[1] if soft(x / 14, y / 6, seed + 1) + .25 * soft(x / 4, y / 3, seed + 2) > .72 else NIGHTSKY[0]
    for y in range(h):          # its ragged edge lets the ground through
        for x in range(w):
            if q[x, y][3] and (fade or any(not q[min(w - 1, max(0, x + i)), min(h - 1, max(0, y + j))][3] for i, j in ((2, 0), (-2, 0), (0, 1), (0, -1)))): q[x, y] = veil(q[x, y], 170)
    for n, (x, y, r) in enumerate(stars):
        if r > front - 6 or not (2 < x < w - 3 and 2 < y < h - 3) or q[int(x), int(y)][3] == 0: continue
        turn = (n + (beat if beat is not None else frame)) % 4
        if turn == 0: twinkle(q, size, x, y, n % 3 == 0, TRIM[2] if n % 2 else ROOF[3])
        elif turn < 3: put(q, size, int(x), int(y), TRIM[3] if n % 2 else ROOF[4], True)
    im, p = blank(w, h); puffs(p, size, now, PUFF, FLAT + .06)
    im = outlined(im, PUFF[0]); sky.alpha_composite(im)
    return sky


# Witch's Brew ---------------------------------------------------------------------------------------------------------------------
def brew_tone(x, y, turn=0.0, seed=2):
    """Brew that glows green with swirls of pink in it."""
    v = math.sin(x / 5 + 3.2 * soft(x / 9, y / 6 + turn, seed) + turn * 2) + math.sin(y / 3.5 + 3 * soft(x / 8 + 5, y / 7, seed + 1))
    return PINK[3] if v > 1.5 else PINK[2] if v > 1.05 else BREW[4] if v < -1.45 else BREW[3] if v < -.5 else BREW[2]


def pot_tone(u, v, beat):
    """The cauldron, its foot at (0, 0): black iron, a wide rim, three feet, brew that runs over."""
    by = v + 27; q = (u / 26) ** 2 + (by / 20.5) ** 2
    if v < -41 or v > 0: return None
    rim = (u / 23) ** 2 + ((v + 41.5) / 5.2) ** 2; inner = (u / 19.5) ** 2 + ((v + 42) / 3.5) ** 2
    if inner < 1: return BREW[4] if inner > .78 and v < -42 else brew_tone(u + 60, v * 3, beat * .9)          # what boils in it
    if rim < 1: return IRON[4] if v < -43.5 and abs(u) < 17 else IRON[3] if u < 4 else IRON[2]
    if q < 1 and v > -41:
        for n, (dx, long) in enumerate(((-17, 15), (-6, 24), (9, 13), (18, 20))):          # it runs down the belly
            reach = long * (.55 + .45 * math.sin(TAU * ((beat + n * 2) % 7) / 7)) if beat >= 0 else 0; top = -39 - 3 * (1 - (dx / 23) ** 2)
            wide = 2.6 if v < top + reach - 3 else 3.3; off = abs(u - dx - (v + 40) * dx * .012)
            if top < v < top + reach and off < wide * (1 if v < top + reach - 1.4 else .6): return BREW[4] if off < .8 and v < top + reach - 2 else PINK[2] if n % 2 and off < 1.6 else BREW[3] if u - dx < 0 else BREW[2]
        b = (-u * .5 - by * .8) / 23 + (1 - q) * .35
        if q > .8 and by > 8: return BREW[1]          # the glow of what was spilled
        return IRON[4] if .5 < b < .62 and q < .8 else IRON[3] if b > .28 else IRON[2] if b > -.2 else IRON[1]
    for dx in (-15, 15):          # feet and handles
        if abs(u - dx - (v + 5) * (dx / 30)) < 3.4 - (v + 9) * .12 and -12 < v <= 0: return IRON[2] if u < dx else IRON[1]
        hx, hy = u - dx * 1.82, v + 31
        if 9 < hx * hx + hy * hy < 30 and abs(u) > 24: return IRON[3] if hy < 0 else IRON[2]
    return None


def cauldron(frame, k=1.0):
    """A witch's cauldron: 0 to 2 it lands, 3 to 9 it boils over, 10 and 11 it tips over and goes."""
    w, h = round(84 * k), round(80 * k); size = (w, h); fx, fy = 42, 78.5; beat = frame - 3 if 3 <= frame <= 9 else -1
    drop = (-26, -9, 0)[frame] if frame < 3 else (7, 25)[frame - 10] if frame >= 10 else 0; tilt = (.3, .46)[frame - 10] if frame >= 10 else (-.12, .06, 0)[frame] if frame < 3 else 0
    wide = 1.07 if frame == 2 else 1; high = .9 if frame == 2 else 1; c, s = math.cos(-tilt), math.sin(-tilt)
    def tone(x, y):
        x, y = x / k - fx, y / k - fy - drop; u, v = x * c - y * s, x * s + y * c
        return pot_tone(u / wide, v / high, beat if beat >= 0 else 0 if frame == 2 else -1)
    im = painted(w, h, tone); p = im.load()
    if frame >= 2:          # what was spilled at its feet
        for y in range(int(70 * k), h):
            for x in range(w):
                dx, dy = x / k - fx, y / k - 76; reach = (25, 27, 28, 29, 30, 31, 31, 31, 34, 30)[frame - 2] * (.7 + .5 * soft(x / 6 / k, 3, 9))
                if abs(dx) < reach and abs(dy) < 3.4 * (1 - (dx / reach) ** 2) + .6 * math.sin(x * 1.3) and (frame >= 10 or not p[x, y][3]): p[x, y] = brew_tone(x / k, y / k * 2, frame * .3) if abs(dy) < 2 else BREW[1]
    im = outlined(tidy(im), IRON[0]); p = im.load()
    if beat >= 0 or frame == 2:
        b = max(beat, 0); steam = []
        for n in range(6):          # steam that curls up
            ph = ((b + n * 7 / 6) % 7) / 7; steam.append(((42 + (n % 3 - 1) * 9 + 5 * math.sin(ph * 5 + n)) * k, (33 - 27 * ph) * k, (2.2 + 5.5 * math.sin(math.pi * ph) ** .8) * k, n))
        for bx, by, r, n in steam:
            for y in range(max(0, int(by - r)), min(h, int(by + r) + 1)):
                for x in range(max(0, int(bx - r)), min(w, int(bx + r) + 1)):
                    q = math.hypot(x + .5 - bx, y + .5 - by) / r
                    if q < 1 and soft(x / 3, y / 3 + b, 6 + n) > .2 + q * .36 and p[x, y][3] < 255: p[x, y] = STEAM[2] if q < .34 else STEAM[n % 2]
        for n in range(7):          # bubbles
            ph = ((b + n * 3) % 7) / 7; x, y = (42 + (n - 3) * 5.4 + 2 * math.sin(n * 2.2)) * k, (36 - ph * (9 + 4 * (n % 3))) * k; r = (1.5 + 2.2 * ph) * k
            if ph > .84:
                for i in range(4): put(p, size, int(x + (r + 1.5) * math.cos(i * 1.57 + .8)), int(y + (r + 1.5) * math.sin(i * 1.57 + .8)), BREW[4], True)
                continue
            for yy in range(int(y - r - 1), int(y + r + 2)):
                for xx in range(int(x - r - 1), int(x + r + 2)):
                    d = math.hypot(xx + .5 - x, yy + .5 - y) - r
                    if d < .9: put(p, size, xx, yy, BREW[0] if d > 0 else WHITE if (xx + .5 - x) + (yy + .5 - y) < -r * .7 and d < -.4 else (PINK[2] if n % 3 == 0 else BREW[3]) if d > -1.1 or r < 2 else (PINK[3] if n % 3 == 0 else BREW[4]), True)
    if frame == 2:
        for n in range(8): a = -math.pi * (n + .5) / 8; x, y = (42 + math.cos(a) * 30) * k, (40 + math.sin(a) * 16) * k; put(p, size, int(x), int(y), BREW[4], True); put(p, size, int(x), int(y) + 1, BREW[2], True); put(p, size, int(x) + 1, int(y) + 1, BREW[1], True)
    return im


def brew_bubble(frame):
    """A bubble of brew that wobbles."""
    side = 14; rx, ry = ((4.9, 4.9), (5.4, 4.4), (4.9, 4.9), (4.4, 5.4))[frame]
    def tone(x, y):
        dx, dy = x - 7, y - 7; q = (dx / rx) ** 2 + (dy / ry) ** 2
        if q < 1: return WHITE if (dx + 1.9) ** 2 + (dy + 2.1) ** 2 < 1.6 else BREW[3] if q > .62 and dx + dy < 0 else BREW[2] if q > .62 else PINK[2] if dx + dy > 2.2 and q > .3 else veil(PINK[3], 170)
    return painted(side, side, tone, BREW[0])


SKULL = ("..#########..", ".###########.", "#############", "#############", "##...###...##", "##...###...##", "##...###...##", "######.######", ".#####.#####.", "..#########..", "..#.#.#.#.#..", "..#.#.#.#.#..", "..#########..")
SHEETS = ((-13, 19, 5.6, -8), (-3, 35, 7.4, -5), (11, 27, 6.4, 9))          # where it rises, how high, half as wide, how far its point bends outwards


def brew_ball(p, size, bx, by, r, turn=0.0):
    """A round heavy drop of brew: glossy, with a swirl of pink in it."""
    for y in range(max(0, int(by - r)), min(size[1], int(by + r) + 1)):
        for x in range(max(0, int(bx - r)), min(size[0], int(bx + r) + 1)):
            dx, dy = x + .5 - bx, y + .5 - by; b = ball(dx, dy, r)
            if b is None: continue
            swirl = math.sin(dx * 1.1 - dy * .8 + turn) > .55 and dx * dx + dy * dy < r * r * .6 and r > 2.5
            p[x, y] = WHITE if (dx + r * .36) ** 2 + (dy + r * .4) ** 2 < max(1.2, r * r * .05) else PINK[3] if swirl and b > .2 else PINK[2] if swirl else BREW[4] if b > .52 else BREW[3] if b > .08 else BREW[2] if b > -.4 else BREW[1]


def brew_splash(frame):
    """The brew boils over: out of a wide foot three unequal pointed sheets of liquid rise and bend outwards, thin webs between them, bubbles burst at their edges; then it falls into a flat ring with drops. A skull of steam rises."""
    w, h = 60, 52; size = (w, h); by = 51.5; cx = 30; grow = (.32, .68, .92, 1, .94, .66, .36, .12, 0)[frame]; im, p = blank(w, h); rx = (8, 14, 18, 20, 22, 24, 26, 27.5, 28.5)[frame]; ry = min(rx * .2, 3.2); flat = frame >= 5
    def spine(i, u): x0, _, _, out = SHEETS[i]; return cx + x0 + out * u * u + 1.2 * math.sin(u * 5 + frame + i * 2) * u
    for y in range(h):
        for x in range(w):
            up = by - (y + .5); dx = x + .5 - cx; c = None
            q = math.sqrt((dx / rx) ** 2 + ((y + .5 - 48.4) / ry) ** 2)          # the ring that runs out over the ground
            if abs(q - 1) < 1.6 / rx + .05 and (frame < 7 or (x // 3 + frame) % 3): c = BREW[4] if y < 48 and abs(q - 1) < .05 else BREW[3] if y < 48 else BREW[2]
            foot = (6.5 * grow + (2.2 if not flat else 1) ) * max(0, 1 - (dx / 22.5) ** 2) ** .5 * (.8 + .4 * soft(x / 4, frame * 3, 4))          # its wide foot
            if up < foot and frame < 8: c = BREW[4] if up > foot - 1.2 and dx < 6 else BREW[1] if up < 1.3 or dx > 15 else PINK[2] if math.sin(x / 3.1 + up / 1.5 + frame) > .8 else BREW[3] if up > foot - 3 else BREW[2]
            for i in (0, 2, 1):
                x0, tall, half, out = SHEETS[i]; tall *= grow; u = up / tall if tall > 2 else 9
                if 0 <= u <= 1:
                    wide = half * (1 - u) ** .62 * (.74 + .5 * soft(x / 2.6, y / 3.2 + frame * 1.7, 5 + i)) * (1 if u < .55 else 1 - .5 * (u - .55) * soft(x / 1.5, y / 2, 9)); rel = (x + .5 - spine(i, u)) / max(wide, .3)
                    if abs(rel) < 1:
                        swirl = math.sin(up / 2.8 - rel * 2.2 + i * 2.1 + frame * 1.2)
                        c = BREW[1] if rel > .58 and wide > 2 else WHITE if -.78 < rel < -.52 and math.sin(up / 3 + i) > .5 and wide > 2.4 else BREW[4] if rel < -.4 and wide > 1.6 else PINK[3] if swirl > .94 else PINK[2] if swirl > .72 else BREW[3] if rel < .1 else BREW[2]
            if c is None and frame < 6:          # thin webs between the sheets
                for i, j in ((0, 1), (1, 2)):
                    a, b = cx + SHEETS[i][0], cx + SHEETS[j][0]; t = (x + .5 - a) / (b - a)
                    if 0 < t < 1:
                        top = min(SHEETS[i][1], SHEETS[j][1]) * grow * (.72 - 1.5 * t * (1 - t)); hole = soft(x / 2.6, y / 2.4, 12 + frame // 2)
                        if up < top and (hole < .56 or up > top - 1.3): c = BREW[3] if up > top - 1.3 else PINK[2] if hole < .12 else BREW[2]
            if c: p[x, y] = c
    bubbles = [(spine(i, u) + side * (SHEETS[i][2] * (1 - u) ** .62 + r * .6), by - u * SHEETS[i][1] * grow, r, n) for n, (i, u, side, r) in enumerate(((0, .5, -1, 3.2), (1, .42, -1, 4.4), (1, .74, 1, 2.6), (2, .5, 1, 3.8), (2, .82, -1, 2.2), (1, .2, 1, 2.4), (0, .86, 1, 1.8)))]
    for x, y, r, n in bubbles if 1 <= frame <= 5 else ():
        ph = (n + frame) % 3
        for yy in range(int(y - r - 2), int(y + r + 3)):
            for xx in range(int(x - r - 2), int(x + r + 3)):
                dx, dy = xx + .5 - x, yy + .5 - y; d = math.hypot(dx, dy) - r * (.7, 1, 1.25)[ph]
                if ph == 2:
                    if abs(d) < .7 and int(math.atan2(dy, dx) * 2.3 + 9) % 2: put(p, size, xx, yy, BREW[4], True)          # it has burst
                elif d < 0: put(p, size, xx, yy, WHITE if dx + dy < -r * .7 and d < -.5 else (PINK[2] if n % 3 == 0 else BREW[3]) if d > -1.2 else (PINK[3] if n % 3 == 0 else BREW[4]), True)
    for n, (vx, vy, r) in enumerate(((-6.4, -4.4, 3), (-2.6, -6.6, 3.6), (3.4, -5.6, 3.2), (7, -3.6, 2.6), (-8.4, -2, 2.2), (.6, -7.6, 2.4)) if frame >= 4 else ()):          # drops
        tt = frame - 3.5; x, y = cx - 3 + vx * tt * 1.15, by - 20 + vy * tt + 1.5 * tt * tt
        if 2 < y < 48 - r and r < x < w - r: brew_ball(p, size, x, y, r * (1 if frame < 7 else .8), n + frame)
    im = outlined(tidy(im), BREW[0]); p = im.load()
    if 3 <= frame <= 7:          # the skull of steam
        sx, sy = 20 + frame % 2, (3, 2, 1, 0, 0)[frame - 3]; pale = STEAM[2] if frame < 7 else veil(STEAM[2], 170)
        for j, row in enumerate(SKULL):
            for i, c in enumerate(row):
                edge = j in (0, 12) or i in (0, 12) or (c == "#" and any(not (0 <= i + a < 13 and 0 <= j + b < 13) or (SKULL[j + b][i + a] != "#" and not 3 < j + b < 7) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))))
                if c == "#": put(p, size, sx + i, sy + j, STEAM[0] if edge else pale, True)
                elif 3 < j < 9: put(p, size, sx + i, sy + j, PINK[0] if frame < 7 else veil(PINK[0], 170), True)
        for i in range(-1, 14):
            for j in range(-1, 14):
                if 0 <= sy + j < h and not (0 <= i < 13 and 0 <= j < 13 and SKULL[j][i] == "#") and not (0 <= i < 13 and 3 < j < 9) and any(0 <= i + a < 13 and 0 <= j + b < 13 and SKULL[j + b][i + a] == "#" for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))): put(p, size, sx + i, sy + j, veil(PINK[0], 170), True)
    return im


MIRE = ramp("0a2a22 104434 186044 2c8854 68c078")          # the puddle is darker and duller than what stands in it
MAUVE = ((150, 66, 130, 255), (204, 116, 172, 255))


@functools.lru_cache(None)
def brew_parts(size, radius, seed):
    """One puddle that was spilled: for each point how deep it lies in it, with soft lobes on all sides and a few bays."""
    w, h = size; mx, my = w / 2, h / 2; out = []
    for y in range(h):
        for x in range(w):
            ux, uy = x + .5 - mx + 8 * (soft(x / 17, y / 13, seed) - .5), (y + .5 - my) / FLAT + 8 * (soft(x / 17 + 4, y / 13, seed + 1) - .5); a = math.atan2(uy, ux); r = math.hypot(ux, uy)
            bend = lambda at, wide: math.exp(-((math.atan2(math.sin(a - at), math.cos(a - at)) / wide) ** 2))          # tongues and bays of different size
            reach = min(radius * .96, radius * .9 * (.66 + .16 * around(a, 5, seed + 7) + .08 * around(a, 11, seed + 2) + .3 * bend(.35, .34) + .2 * bend(3.5, .5) + .16 * bend(-1.9, .22) - .4 * bend(2.1, .2) - .3 * bend(-.75, .3) - .22 * bend(-2.75, .16) - .16 * bend(1.15, .14)))
            out.append((reach - r, ux, uy))
    spots = [(mx + math.cos(a) * r, my + math.sin(a) * r * FLAT, n) for n, (a, r) in enumerate((noise(n, seed, 5) * TAU, radius * .7 * math.sqrt(noise(n, seed, 6))) for n in range(22))]
    return out, spots


def brew_web(frame, size=(176, 126), radius=87, seed=6):
    """A dark puddle of brew that glows faintly. 0 to 4 it spreads, 5 to 7 its swirls turn and bubbles burst, 8 and 9 it seeps away."""
    grown, beat, fade = stage(frame, 5, 3); w, h = size; deep, spots = brew_parts(size, radius, seed); im, p = blank(w, h); mx, my = w / 2, h / 2
    less = (0, 5, 12)[fade]; turn = (beat or 0) * TAU / 6 + frame * .1; g = min(1, grown) ** .75
    def at(x, y):
        sx, sy = int(mx + (x + .5 - mx) / g), int(my + (y + .5 - my) / g)
        return deep[sy * w + sx][0] * g - less if 0 <= sx < w and 0 <= sy < h else -1
    for y in range(h):
        for x in range(w):
            d = at(x, y)
            if d <= 0: continue
            _, ux, uy = deep[y * w + x]; calm = soft(x / 26, y / 17, seed + 8)          # large calm areas between the swirls
            v = math.sin(2 * math.atan2(uy, ux) + math.hypot(ux, uy) / 8 / g - turn + 2.6 * soft(x / 19, y / 13, seed + 6)) * clamp((calm - .3) * 4)
            c = MAUVE[1] if v > .95 else MAUVE[0] if v > .82 else MIRE[4] if v < -.96 else MIRE[3] if v < -.78 else MIRE[2] if d < 7 or v < -.4 else MIRE[1]
            if d < 2.2: c = MIRE[4] if at(max(0, x - 1), max(0, y - 1)) <= 0 else MIRE[1]
            elif d < 4.2 and at(max(0, x - 2), max(0, y - 2)) < 1: c = MIRE[3]
            p[x, y] = c
    im = outlined(tidy(im, 3), MIRE[0]); p = im.load()
    if fade == 2:
        for y in range(h):
            for x in range(w):
                if p[x, y][3]: p[x, y] = veil(p[x, y], 170)
    for x, y, n in spots:          # bubbles that grow and burst
        if at(int(x), int(y)) < 7 or fade == 2: continue
        ph = (n + (beat if beat is not None else frame)) % 3; r = (1.5, 2.8, 3.8)[ph] if n % 4 else (1.2, 1.8, 2.4)[ph]
        for yy in range(int(y - r - 1), int(y + r + 2)):
            for xx in range(int(x - r - 1), int(x + r + 2)):
                dx, dy = xx + .5 - x, (yy + .5 - y) / .86; d = math.hypot(dx, dy) - r
                if ph == 2 and n % 4:
                    if abs(d) < .7 and int(math.atan2(dy, dx) * 2.6 + 9) % 2: put(p, size, xx, yy, MIRE[4], True)          # it has burst
                elif d < .9: put(p, size, xx, yy, MIRE[0] if d > 0 else BREW[4] if dx + dy < -r * .75 and d < -.3 else (MAUVE[0] if n % 3 == 0 else MIRE[3]) if d > -1.2 else (MAUVE[1] if n % 3 == 0 else MIRE[4]), True)
    return im


# Moon Tide ------------------------------------------------------------------------------------------------------------------------
def moon_tone(dx, dy, r, seed=3):
    """The face of the moon: pale gold, soft spots, a sickle of shade at the lower right."""
    q = math.hypot(dx, dy)
    if q > r: return None
    if math.hypot(dx + r * .3, dy + r * .26) > r * 1.04: return MOON[1] if q < r - 1.2 or dx + dy < r else MOON[0]
    spot = soft(dx / r * 2.6 + 9, dy / r * 2.6 + 4, seed) + .3 * soft(dx / r * 6, dy / r * 6, seed + 1)
    if spot > .76 and q < r * .92: return MOON[2] if spot < 1.02 else MOON[1]
    return MOON[4] if math.hypot(dx + r * .34, dy + r * .36) < r * .56 or q > r - 1.4 and dx + dy < -r * .5 else MOON[3]


def tide_moon(frame, k=1.0):
    """A large pale moon over its own light on the water: 0 to 3 it rises, 4 to 9 it shines, 10 and 11 it fades."""
    side = round(84 * k); size = (side, side); m = side / 2; r = 23.5 * k; cy = (36 + (30, 17, 7, 1)[frame] if frame < 4 else 36) * k; line = 66 * k; gone = frame - 9 if frame > 9 else 0; beat = frame % 6
    im, p = blank(side, side)
    for y in range(side):
        for x in range(side):
            dx, dy = x + .5 - m, y + .5 - cy
            if y >= line and frame < 3: continue
            c = moon_tone(dx, dy, r)
            if c and gone == 2 and math.hypot(dx + r * .3, dy + r * .26) < r * .93: c = None
            if c: p[x, y] = c
    im = outlined(im, MOON[0]); p = im.load()
    if gone:
        for y in range(side):
            for x in range(side):
                if p[x, y][3] and gone == 1 and p[x, y] != MOON[0]: p[x, y] = veil(p[x, y], 170)
    for y in range(side):          # its halo, torn, turning slowly
        for x in range(side):
            dx, dy = x + .5 - m, y + .5 - cy; q = math.hypot(dx, dy) / k; a = math.atan2(dy, dx)
            if p[x, y][3] or frame < 3 or gone == 2 or y >= line - 2 * k: continue
            tear = around(a + beat * TAU / 54, 9, 4); tear2 = around(a - beat * TAU / 42, 7, 5)
            if abs(q - 29.5) < 1.9 * clamp((tear - .34) * 4) : p[x, y] = (255, 244, 200, 170) if abs(q - 29.5) < .8 and not gone else (255, 214, 232, 110)
            elif abs(q - 35) < 1.3 * clamp((tear2 - .45) * 4) and not gone: p[x, y] = (214, 220, 255, 110)
    for j in range(8):          # its light on the water, in bands that shimmer
        y = int(line + (1 + j * 2.1) * k); half = (22 - j * 2.2) * (.75 + .25 * math.sin(j * 2.1 + beat * TAU / 6)) * k * (1, .7, .4)[gone] * (clamp(frame / 3 + .35) if frame < 4 else 1); shift = 3.2 * math.sin(j * 1.3 + beat * TAU / 6) * k
        if y >= side - 1 or (k < .7 and j % 2): continue
        for x in range(int(m + shift - half), int(m + shift + half) + 1):
            edge = abs(x - m - shift) > half - 2.5 * k
            if (x + j * 3 + beat) % 9 == 0 and not edge: continue          # gaps
            put(p, size, x, y, veil(SILVER[0], 170) if gone else MOON[0] if edge else SILVER[2] if (j + beat) % 3 == 0 and abs(x - m - shift) > half * .5 else MOON[4] if abs(x - m - shift) < half * .45 else SILVER[1], True)
            if not edge and j < 5 and not gone and k > .7: put(p, size, x, y + 1, SEA[2], True)
    for n in range(8):
        a = TAU * noise(n, 2) ; x, y = m + math.cos(a) * (33 + 5 * noise(n, 3)) * k, cy + math.sin(a) * (31 + 5 * noise(n, 4)) * k
        if frame >= 2 and (n + frame) % 3 == 0 and 2 < x < side - 3 and 2 < y < line - 3: twinkle(p, size, x, y, n % 2 == 0, SILVER[2] if n % 2 else MOON[3])
    return im


def moon_wave(frame):
    """A wave that curls over to the right and breaks: dark blue, its crest silver and pink."""
    w, h = 60, 52; size = (w, h); high = (9, 21, 31, 37, 39, 35, 27, 17, 9, 4)[frame]; lip = (0, 0, .35, .7, 1, 1, .8, 0, 0, 0)[frame]; fall = (0, 0, 0, 0, 0, 9, 19, 0, 0, 0)[frame]; ox = (-6, -5, -3, -1, 0, 2, 3, 4, 5, 5)[frame]
    f = Field(w, h); by = 51.5; top = by - high; cx = 31 + ox
    f.line((cx - 30, by - 1.5), (cx + 9, by - 1.5), 2, 3.4, 0, 20, 0, 1, fine=.4)
    stroke(f, [(cx - 27, by - 2), (cx - 15, by - high * .22), (cx - 5, by - high * .62), (cx + 2, top + 3)], [1.6, 2.6 + high * .12, 2.8 + high * .16, 2.2 + high * .09], 1, 1)          # its back
    stroke(f, [(cx - 12, by - 3), (cx - 3, by - high * .34), (cx + 3, by - high * .7)], [3, 2.6 + high * .15, 2 + high * .1], 1, 1)
    stroke(f, [(cx + 4, by - 2), (cx + 2.5, by - high * .45), (cx + 4, top + 5)], [3.6, 2 + high * .07, 1.8 + high * .05], 1, 1)          # its hollow face
    if lip:          # the crest that curls over
        far = 15 * lip; stroke(f, [(cx + 2, top + 3), (cx + 2 + far * .5, top - 1 + fall * .2), (cx + 2 + far, top + 4 + fall * .6), (cx + far, top + 4 + 9 * lip + fall), (cx + far - 4 * lip, top + 6 + 12 * lip + fall)], [3.6, 3.3, 2.8, 2, .6], 2, 2)
    im, p = blank(w, h)
    for y in range(h):
        for x in range(w):
            i = y * w + x; d = f.d[i]
            if d > 0: continue
            up = f.d[max(0, i - w)] > 0 or f.d[max(0, i - w - 1)] > 0; band = math.sin((x - cx) * .22 - (y - by) * .34 + 2.2 * soft(x / 7, y / 6, 3) + frame)
            if f.id[i] == 2: c = SILVER[1] if up or d < -2 else SILVER[2] if band > .2 else SILVER[0]
            elif up: c = SILVER[1] if y < top + high * .5 else SEA[4]
            else: c = SEA[4] if band > .93 and d < -1 else SEA[3] if band > .55 else SEA[1] if band < -.5 or f.d[min(w * h - 1, i + w + 1)] > 0 else SEA[2]
            p[x, y] = c
    foam = []
    if 2 <= frame <= 6: foam += [(cx - 3 + n * 3.4 + lip * 2, top + 1.5 + abs(n - 1.5) * 1.6 + (fall * .3 if n > 2 else 0), 2.6 + (n % 2) * .9) for n in range(5)]
    if lip > .5: foam += [(cx + 15 * lip - 2, top + 15 * lip + fall + 2, 3.4), (cx + 15 * lip - 5.5, top + 17 * lip + fall + 3, 2.6)]
    if frame >= 6:
        spread = (0, 0, 0, 0, 0, 0, 8, 15, 21, 24)[frame]; big = (0, 0, 0, 0, 0, 0, 5.5, 5.4, 4, 2.5)[frame]
        foam += [(cx + 14 - spread * .6 + n * spread * .34, by - 3.5 - big * .5 * (1 + math.sin(n * 2.2)) * (1 if frame < 8 else .4), big * (.62 + .4 * noise(n, 3))) for n in range(6)]
    for n in range(7): foam.append((cx - 27 + n * 6.2 + (frame * 2 + n) % 3, by - 1.2, 1.9 + (n + frame) % 2 * .7))          # where it runs over the ground
    puffs(p, size, [b for b in foam if 2 < b[0] < w - 2], (SEA[0], SILVER[0], SILVER[2], SILVER[1], WHITE), .9)
    im = outlined(tidy(im), SEA[0]); p = im.load()
    for n in range(9):          # glitter
        x, y = cx - 22 + noise(n, 1) * 40, by - 3 - noise(n, 2) * high * 1.05
        if (n + frame) % 3 == 0 and 2 < x < w - 3 and 3 < y < h - 3: twinkle(p, size, x, y, n % 2 == 0, SILVER[2])
    for n in range(8 if 5 <= frame <= 8 else 0):          # spray
        a = -.3 - 2.2 * noise(n, 5); far = (frame - 4) * (4 + 3 * noise(n, 6)); x, y = cx + 15 + math.cos(a) * far, by - 6 + math.sin(a) * far + (frame - 5) ** 2 * .8
        if 2 < x < w - 3 and 2 < y < h - 3: put(p, size, int(x), int(y), WHITE, True); put(p, size, int(x), int(y) + 1, SILVER[0], True); put(p, size, int(x) + 1, int(y), SILVER[2], True)
    return im


@functools.lru_cache(None)
def tide_parts(size, radius, seed):
    """Still water: long bands that lie across and run into one another towards the middle. For each point how deep it is inside its band (below 0 outside), how far from the middle, which band, where across it."""
    w, h = size; mx, my = w / 2, h / 2; out = []
    for y in range(h):
        for x in range(w):
            ux, uy = x + .5 - mx, (y + .5 - my) / FLAT; a = math.atan2(uy, ux); r = math.hypot(ux, uy) / (radius * (.86 + .14 * around(a, 5, seed)))
            yy = y + 3 * math.sin(x / 26 + 1) + 2 * math.sin(x / 11); row = int(yy // 9); v = (yy % 9 - 4.5) / 4.5
            thick = 1.3 - .95 * r * r + .34 * (soft(x / 34 + row * 7.3, row * 3.1, seed) - .5) - clamp((r - .8) * 4) * .5
            out.append((thick - abs(v), r, row, v))
    return out


def moon_web(frame, size=(208, 150), radius=101, seed=7):
    """Still dark water with the broken picture of the moon in it. 0 to 3 it spreads, 4 to 7 silver lights run inwards along its bands, 8 and 9 it goes."""
    grown, beat, fade = stage(frame, 4, 4); w, h = size; parts = tide_parts(size, radius, seed); im, p = blank(w, h); mx, my = w / 2, h / 2; front = (.34, .58, .82, 1.1)[frame] if grown <= 1 else 9
    def depth(x, y): d, r, _, _ = parts[y * w + x]; return d - fade * .3 - clamp((r - front + .2) * 5) * 1.4
    for y in range(h):
        for x in range(w):
            d = depth(x, y)
            if d <= 0: continue
            _, r, row, v = parts[y * w + x]
            sx = x - mx - 5 * math.sin((y // 6) * 1.9 + (beat or 0) * TAU / 4) * (1 + abs(y - my) / 14); moon = math.hypot(sx, (y - my) / .78)
            if moon < 25 and (y % 6) != 5 and fade < 2 and front > .5:          # the moon, cut into strips that slide
                c = MOON[1] if math.hypot(sx + 7, (y - my) / .78 + 6) > 26.5 else MOON[4] if math.hypot(sx + 8, (y - my) / .78 + 8) < 13 else MOON[3]
                if moon > 23.6: c = MOON[0]
                p[x, y] = veil(c, 170) if fade else c; continue
            top_ = depth(x, max(0, y - 1)) <= 0; low = depth(x, min(h - 1, y + 1)) <= 0
            c = DEEP[1] if d < .12 or low else SEA[3] if top_ else SEA[2] if depth(x, max(0, y - 2)) <= 0 else SEA[0] if soft(x / 30, y / 9, seed + 2) > .62 and d > .5 else SEA[1]
            wave = ((r * 3.2 + (beat or 0) / 4) % 1) if beat is not None else (1 - (front - r) * 5) if grown <= 1 else 9          # silver lights that run inwards
            crest = top_ or (-.62 < v < -.38 and soft(x / 16 + row * 3, row, seed + 4) > .4)
            if r > .2 and 0 < wave < .3 and crest and d > .1: c = SILVER[1] if wave < .17 else SILVER[2] if row % 2 else SILVER[0]
            elif crest and not top_ and d > .3: c = SEA[2]
            p[x, y] = veil(c, 170) if fade == 2 else c
    for n in range(22):          # glitter on the water
        a = TAU * noise(n, seed, 3); far = radius * (.25 + .6 * math.sqrt(noise(n, seed, 4))); x, y = int(mx + math.cos(a) * far), int(my + math.sin(a) * far * FLAT)
        if far / radius < front - .15 and depth(x, y) > .3 and (n + frame) % 3 == 0 and fade < 2: twinkle(p, size, x, y, n % 2 == 0, SILVER[2] if n % 3 else MOON[3])
    return tidy(im)


def pictures():
    """name: (cells, directions, pictures per second, loops, varied)"""
    return {
        "lucky_star": ([lucky_star(i) for i in range(8)], 1, 14, True), "lucky_burst": ([lucky_burst(i) for i in range(8)], 1, 14), "lucky_web": ([lucky_web(i) for i in range(10)], 1, 11),
        "dream_castle": ([dream_castle(i) for i in range(12)], 1, 9), "dream_sheep": ([dream_sheep(i) for i in range(6)], 1, 10, True), "sleep_puff": ([sleep_puff(i) for i in range(6)], 1, 14), "cloud_web": ([cloud_web(i) for i in range(10)], 1, 10),
        "cauldron": ([cauldron(i) for i in range(12)], 1, 11), "brew_splash": ([brew_splash(i) for i in range(9)], 1, 13), "brew_web": ([brew_web(i) for i in range(10)], 1, 11), "brew_bubble": ([brew_bubble(i) for i in range(4)], 1, 9, True),
        "tide_moon": ([tide_moon(i) for i in range(12)], 1, 9), "moon_wave": ([moon_wave(i) for i in range(10)], 1, 12), "moonlit_sea": ([moon_web(i) for i in range(10)], 1, 10),
    }


def icons():
    """For cards and lists, at most 48 pixels wide and high: the star, the castle on its cloud, the cauldron, the moon over the water."""
    return {"FAIRY+NORMAL": cropped(solid(lucky_star(0))), "FAIRY+PSYCHIC": cropped(solid(dream_castle(6, .375))), "FAIRY+POISON": cropped(solid(cauldron(5, .57))), "FAIRY+WATER": cropped(solid(tide_moon(6, .57)))}
