"""More pictures of fused attacks for fusion_art.py: the mind blade, the black ice, the venom crystal and the fever dream.

All of them are drawn by this file, nothing comes from the games. Crystals, shards of ice and the sword are asked pixel by pixel
which face of them lies there, so they can grow, break at slanted cuts and be made smaller. The grounds: iron filings along the
lines of a field between two poles, black ice that mirrors northern light, a rift over a cave of crystals, paint that flows."""
import functools, math, pathlib, random, sys
from PIL import Image

sys.dont_write_bytecode = True
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from fusion_art import Drawing, lerp, noise, outlined, polar, ramp
from fusion_art_tree import put, tidy
from fusion_art_spirits import soft, veil
from fusion_art_wilds import bare, blank, clamp, cropped, frac, shore, stage
from fusion_art_frost import shatter
from fusion_art_edges import fbm, glint, over, render

TAU = math.tau
NONE = (0, 0, 0, 0)
WHITE = (255, 255, 255, 255)
FLAT = .72           # the ground is seen from above at an angle: this much as high as wide
# From the line around it to the light.
STEEL = ramp("12141c 2a2e3e 4a5268 7a869c b2bece ecf2f6")
MAG = ramp("3c0a50 7c1a98 c030c8 f060e0 ffa8f4 fff0ff")
NIGHT = ramp("04060e 0a1022 111c3a 1c2e58 2e4a80")
CYAN = ramp("0c5c80 18a8c8 40e0f0 a8f8fc ffffff")
AURORA = ramp("0c4844 109470 34dc98 a4fcc8")
DUSK = ramp("2c1664 5c30ac 9458e0")
ROCK = ramp("1c1a22 3a3842 5c5a64 84828c b0aeb4 d6d4d6")
VIO = ramp("280a40 581a88 9034c4 c86ce8 ecb4f8 fff0ff")
GRN = ramp("0c3c10 1c8420 58d030 b0f858 f0ffc0")
PINK = ramp("5c0c50 a81880 e838b0 ff78d0 ffc0ec")
TURQ = ramp("0c4858 0c8c98 20c8c0 70f0dc d0fff4")
ACID = ramp("2c4c08 5c9c10 a0dc20 d8f860 f8ffc0")
STALK = ramp("1c3c58 3c7c94 78bcc4 b8e8e0 f0fff8")


def rag(x, seed, deep=3): return int(soft(x / 2.6, 1.5, seed) * deep * 1.3 + noise(int(x) // 2, seed) * 1.7)          # how far the foot is torn there


class Prism:
    """A crystal or a shard: from its foot to its point, with a shoulder on each side and a ridge between two faces."""
    def __init__(self, bx, by, tx, ty, half, left=.55, right=.7, ridge=.2):
        self.b = (bx, by); self.long = math.hypot(tx - bx, ty - by); self.e = ((tx - bx) / self.long, (ty - by) / self.long); self.half, self.left, self.right, self.ridge = half, left, right, ridge
    def at(self, x, y, k=1.0):
        """Where a pixel lies in it: along (0 foot, 1 point), across in pixels, its left and right edge, its ridge. k: how far it has grown."""
        dx, dy = x - self.b[0], y - self.b[1]; ex, ey = self.e; s = (dx * ex + dy * ey) / (self.long * k)
        if s < -.1 or s >= 1: return None
        t = dy * ex - dx * ey; half = self.half * min(1, .45 + .55 * k)
        if ey > 0: t = -t          # left on the screen stays left for crystals that hang
        wl, wr = half * min(1, (1 - s) / (1 - self.left)), half * min(1, (1 - s) / (1 - self.right))
        if t < -wl or t > wr: return None
        return s, t, wl, wr, self.ridge * half * min(1, (1 - s) * 1.6)
    def box(self, w, h, k=1.0):
        ex, ey = self.e; tx, ty = self.b[0] + ex * self.long * k, self.b[1] + ey * self.long * k; r = self.half + 2
        return max(0, int(min(self.b[0], tx) - r)), max(0, int(min(self.b[1], ty) - r)), min(w, int(max(self.b[0], tx) + r) + 1), min(h, int(max(self.b[1], ty) + r) + 1)


def faces(hit, tones):
    """tones: far edge, dark face, dark face lit, light face, light face lit, edge, ridge."""
    s, t, wl, wr, m = hit
    if t < -wl + 1.15: return tones[5]
    if abs(t - m) < .62: return tones[6]
    if t < m: return tones[4] if (t + wl) < (m + wl) * .45 else tones[3]
    return tones[0] if t > wr - 1.15 else tones[2] if t - m < (wr - m) * .4 else tones[1]


# Mind blade -----------------------------------------------------------------------------------------------------------------------
def blade_half(y): return 0 if y < 26 or y >= 91 else 4.4 if y < 74 else 4.4 * (91 - y) / 17


def mind_blade(frame, k=1.0):
    """An upright sword that floats point down, light runs through its core. Six pictures that go round."""
    bob = round(1.4 * math.sin(TAU * frame / 6)); run = 28 + frame * 11 % 66; gloss = 24 + (frame * 11 + 30) % 66
    def tone(x, y):
        y -= bob; dx = x - 22; ring = math.hypot(dx / 8.6, (y - 27.5) / 3.3)
        if .6 < ring < 1.06 and y >= 27.5: return STEEL[5] if ring > .9 and dx < 3 else MAG[3] if abs(dx) < 2 else STEEL[4] if dx < 0 else STEEL[2]          # the guard in front
        hw = blade_half(y)
        if hw and abs(dx) < hw:
            if abs(dx) < 1.35 and y < 85: return WHITE if abs(y - run) < 5 else MAG[5] if abs(y - run) < 9 or abs(dx) < .6 else MAG[4] if y % 7 else MAG[3]
            if abs(dx) < 2.1 and y < 86: return MAG[2]
            if abs(y + dx * 1.5 - gloss) < 3: return WHITE
            if dx < 0: return STEEL[5] if dx < -hw + 1.2 else STEEL[4]
            return STEEL[2] if dx > hw - 1.2 else STEEL[3]
        if .6 < ring < 1.06: return STEEL[3] if dx < 0 else STEEL[1]          # the guard behind
        if 13 <= y < 27 and abs(dx) < 1.7: return MAG[1] if int(y + dx) % 3 == 0 else STEEL[2] if dx > 0 else STEEL[3]
        gem = abs(dx) + abs(y - 9.5)
        if gem < 4.2: return WHITE if gem < 1.2 and frame % 2 == 0 else MAG[4] if dx + (y - 9.5) < -1 else MAG[3] if gem < 3 else MAG[2]
        return None
    im = render(44, 96, tone, k, MAG[0], 1)
    if k != 1: return im
    p = im.load()
    for y in range(4, 96):          # mind force streams up along the blade
        hw = blade_half(y - bob)
        for x in range(44):
            if p[x, y][3]: continue
            dx = x - 22; side = 0 if dx < 0 else 2.3
            if not hw:
                if y - bob > 90 and abs(dx) < 2.5 - (y - bob - 91) * .5 + 1.5 * math.sin(frame * 2.1): p[x, y] = veil(MAG[3], 170)
                continue
            n = (.5 + .5 * math.sin(y * .42 + TAU * frame / 6 + side)) * (.35 + soft(y / 6.0, side, 3)); d = abs(dx) - hw - 1
            if d < .4 + 2.2 * n: p[x, y] = veil(MAG[4], 170)
            elif d < 1 + 4.6 * n: p[x, y] = veil(MAG[2], 110) if n < .75 or (x + y) % 2 else veil(MAG[3], 170)
    for j in range(3):
        if (frame + j) % 3 == 0: glint(p, im.size, 22 + (-13, 12, -9)[j], 40 + j * 19 + bob, j == 1, (WHITE, MAG[4]))
    return im


CUTS = (((5, 46), (63, 6), -5.0, 1.7, MAG), ((8, 8), (60, 42), 4.5, 1.3, STEEL), ((23, 4), (41, 49), 3.0, 1.1, MAG))
SPANS = (((0, .55, 1), (0, 1, 1), (0, 1, 1), (.15, 1, .7), (.5, .95, .45), None),
         (None, (0, .6, 1), (0, 1, 1), (0, 1, .9), (.3, 1, .6), (.6, .95, .4)),
         (None, None, (0, .7, 1), (0, 1, 1), (.2, 1, .7), (.5, .9, .4)))


def mind_slash(frame, size=(68, 52)):
    """Three thin cuts that cross, two of mind and one of steel, one after the other."""
    im = Image.new("RGBA", size)
    for (a, b, bow, wide, tones), spans in zip(CUTS, SPANS):
        if not spans[frame]: continue
        u0, u1, thick = spans[frame]; layer, p = blank(*size); long = math.hypot(b[0] - a[0], b[1] - a[1]); nx, ny = -(b[1] - a[1]) / long, (b[0] - a[0]) / long; n = int(long * 2)
        for i in range(n + 1):
            u = i / n
            if not u0 <= u <= u1: continue
            v = (u - u0) / (u1 - u0); hw = wide * thick * math.sin(math.pi * u) ** .7 * min(1, v * 5, (1 - v) * 5 + .15); off = bow * 4 * u * (1 - u); x, y = a[0] + (b[0] - a[0]) * u + nx * off, a[1] + (b[1] - a[1]) * u + ny * off
            for j in range(-3, 4):
                d = j * .5
                if abs(d) <= hw: put(p, size, int(x + nx * d), int(y + ny * d), WHITE if abs(d) < hw - .6 or hw < .7 else tones[4])
        over(im, outlined(layer, tones[2] if frame < 4 else tones[1]))
        if thick == 1 and u1 < 1:          # the point of the cut is bright
            off = bow * 4 * u1 * (1 - u1); glint(im.load(), size, a[0] + (b[0] - a[0]) * u1 + nx * off, a[1] + (b[1] - a[1]) * u1 + ny * off, True, (WHITE, tones[4]))
    if frame in (2, 3): glint(im.load(), size, 34, 26, frame == 2, (WHITE, MAG[4]))
    return tidy(im, 3)


POLES = ((-67.0, 11.0), (65.0, -13.0))
LINES = 20


@functools.lru_cache(None)
def filings(size, radius, seed):
    """For every pixel of the field between two poles: how far out, which line, how far from the line in pixels, how far along, its grain."""
    w, h = size; places = shore(w, h, radius, seed, .2); out = []; reach = math.hypot(POLES[1][0] - POLES[0][0], POLES[1][1] - POLES[0][1])
    for y in range(h):
        for x in range(w):
            at = places[y * w + x]
            if not at or at[0] > 1: out.append(None); continue
            u, dx, dy = at; far = math.hypot(dx, dy) / radius; dx += 26 * (soft(x / 50, y / 34, seed + 1) - .5); dy += 30 * (soft(x / 50, y / 34, seed + 2) - .5)
            ax, ay, bx, by = dx - POLES[0][0], dy - POLES[0][1], dx - POLES[1][0], dy - POLES[1][1]; ra, rb = math.hypot(ax, ay) + .01, math.hypot(bx, by) + .01
            turn = (math.atan2(ay, ax) - math.atan2(by, bx)) / TAU * LINES + .5; gap = ra * rb * TAU / (reach * LINES); every = 1 if gap > 5.5 else 2 if gap > 2.7 else 4
            line = math.floor(turn / every + .5); off = abs(turn / every - line) * gap * every
            out.append((u, line * every, off, math.log(ra / rb), soft(x / 2.6 + line * every * 7.7, y / 2.6, seed + 3), min(ra, rb), far))
    return out


def filings_web(frame, size=(200, 144), radius=99, seed=71):
    """About twenty long lines of fine steel filings between two poles, free ground between them, a violet shimmer wanders along. 0 to 3 they order themselves, 4 to 7 the shimmer wanders, 8 and 9 they go."""
    grown, beat, fade = stage(frame, 4, 4); w, h = size; im, p = blank(w, h); cells = filings(size, radius, seed)
    front = (.36, .6, .86, 1.3)[frame] if frame < 4 else (1.3, .84, .56)[fade]; gaps = (.13, .3, .42)[fade] + (.16, .1, .05, 0)[min(frame, 3)]; run = (beat if beat is not None else frame) / 4; lit = {}
    for y in range(h):
        for x in range(w):
            c = cells[y * w + x]
            if not c: continue
            u, line, off, along, grain, near, far = c
            if far > front or near < 9: continue
            thick = 1.75 * min(1, (1.02 - u) * 4, (front - far) * 7 + .25) * min(1, near / 26 + .4)
            if off < thick and grain > gaps:
                wave = frac(along * .55 - run + line * .17); lit[x, y] = wave if wave < .2 and not fade and frame >= 2 else None; p[x, y] = STEEL[5] if grain > .7 else STEEL[4] if grain > .4 else STEEL[3]
            elif frame < 3 and off < thick + 3.5 and grain > .8 and far > front - .34: p[x, y] = STEEL[3]; lit[x, y] = None          # loose filings that still wander
    tidy(im, 3); p = im.load(); edge = []
    for (x, y), wave in lit.items():
        if not p[x, y][3]: continue
        low = y + 1 >= h or not p[x, y + 1][3]
        if wave is not None: p[x, y] = MAG[1] if low else WHITE if wave < .07 else MAG[4] if wave < .14 else MAG[3]
        elif low: p[x, y] = STEEL[1]
        elif y and not p[x, y - 1][3] and fade: p[x, y] = STEEL[3]
        if wave is not None and wave < .16 and frame >= 3: edge.append((x, y))
    for x, y in edge:          # the shimmer lights the ground beside the line
        for i, j in ((0, -1), (0, -2), (1, -1), (-1, -1), (0, 2), (1, 0), (-1, 0)):
            if 0 <= x + i < w and 0 <= y + j < h and not p[x + i, y + j][3]: p[x + i, y + j] = veil(MAG[2], 170 if abs(j) < 2 else 110)
    return im


# Black ice ------------------------------------------------------------------------------------------------------------------------
BERG = (Prism(26, 99, 20, 40, 10, .3, .62, -.25), Prism(40, 100, 37, 4, 15, .22, .6, .3), Prism(59, 100, 64, 23, 11, .55, .3, -.3), Prism(15, 99, 5, 70, 6, .4, .6, .2),
        Prism(33, 101, 30, 66, 8, .4, .7, .25), Prism(70, 100, 78, 57, 7, .5, .4, -.2), Prism(50, 101, 53, 62, 8, .45, .65, .2), Prism(8, 97, 4, 83, 3.4, .4, .6, .2), Prism(78, 98, 81, 84, 3.2, .5, .4, -.2),
        Prism(24, 99, 21, 87, 3.4, .4, .6, .25), Prism(61, 99, 65, 85, 3.6, .5, .5, -.2))
BERG_TONES = (NIGHT[0], NIGHT[0], NIGHT[1], NIGHT[1], NIGHT[2], CYAN[2], CYAN[1])
BERG_LATE = (.0, .0, .1, .2, .25, .3, .35, .1, .2, .3, .15)          # the small ones come later


def berg_piece(i, j, step):
    """How far the j-th third of a shard has flown and fallen after it burst."""
    c = BERG[i]; x, y = c.b[0] + c.e[0] * c.long * (j + .5) / 3, c.b[1] + c.e[1] * c.long * (j + .5) / 3; a = math.atan2(y - 80, x - 42); far = step * (2.5 + 3.5 * noise(i, j, 5))
    sx, sy = math.cos(a) * far, math.sin(a) * far * .5 - j * 1.6 * step + (.7 + .5 * noise(i, j, 6)) * step * step; wide = c.half + 3 + abs(c.e[0]) * c.long / 6
    return round(clamp(x + sx, wide + 1, 83 - wide) - x), round(max(sy, 9 + c.long / 6 - y))          # no piece leaves the cell


def berg_tone(grown, flash, cracked, burst=0, seed=83):
    lose = (0, .0, .12, .3, .52)[burst]; shifts = {(i, j): berg_piece(i, j, burst) for i in range(len(BERG)) for j in range(3)}
    def shade(i, hit, x, y):
        s, t, wl, wr, m = hit; c = faces(hit, BERG_TONES)
        if c is CYAN[2]: return CYAN[4] if flash and s > .3 else CYAN[3] if s > .7 or flash else CYAN[2] if s > .25 or (x + y) % 2 else CYAN[1]
        if c is CYAN[1]: return CYAN[3] if flash else CYAN[2] if s > .72 else CYAN[1] if s > .4 and (x + y) % 3 else CYAN[0] if (x + y) % 2 else NIGHT[3]
        if s > .94: return CYAN[3]
        crack = abs(fbm(x / 8 + i * 3, y / 11, seed + i) - .5)
        if crack < cracked and .04 < s < .8: return CYAN[3] if crack < cracked * .4 and (flash or burst) else CYAN[2] if crack < cracked * .5 else CYAN[0]
        if t < m and soft(x / 3 + y / 5, y / 14, seed + 9) > .68: return NIGHT[3]          # a sheen on the lit faces
        if flash and t < m: return NIGHT[4]
        return c
    def tone(x, y):
        if y > 95 - rag(x, seed, 6) - (3 if soft(x / 5.5, 7, seed + 3) > .62 else 0): return None
        for i in range(len(BERG) - 1, -1, -1):
            if burst:
                for j in (2, 1, 0):
                    if noise(i, j, 7) < lose: continue
                    sx, sy = shifts[i, j]; hit = BERG[i].at(x - sx, y - sy)
                    if not hit or min(2, max(0, int(hit[0] * 3 + hit[1] * .05 + .15 * math.sin(i * 5)))) != j: continue
                    edge = frac(hit[0] * 3 + hit[1] * .05 + .15 * math.sin(i * 5))
                    return CYAN[3] if (edge < .07 and j) or (edge > .93 and j < 2) else shade(i, hit, x - sx, y - sy)
                continue
            k = clamp((grown - BERG_LATE[i]) / (1 - BERG_LATE[i]), 0, 1.1) if grown < 1 else grown
            hit = BERG[i].at(x, y, k) if k > .05 else None
            if hit: return shade(i, hit, x, y)
        return None
    return tone


def black_iceberg(frame, k=1.0):
    """A crag of black ice breaks out of the ground: 0 to 2 it rises, 3 it stands and strikes, up to 7 its cracks grow, then it bursts into large pieces."""
    grown = (.3, .62, .9, 1.07)[frame] if frame < 4 else 1.0; cracked = (.0, .0, .008, .014, .014, .018, .024, .032)[min(frame, 7)]
    im = render(84, 96, berg_tone(grown, frame == 3, cracked, max(0, frame - 7)), k, NIGHT[0], 3)
    if k != 1: return im
    p = im.load()
    for j, (x, y) in enumerate(((37, 6), (20, 41), (64, 25), (5, 71), (79, 58))):
        if 3 <= frame < 8 and (frame == 3 or (frame + j) % 3 == 0): glint(p, im.size, x, y - (2 if frame == 3 else 0), j == 0 or frame == 3, (WHITE, CYAN[3]))
    if 2 <= frame < 10:
        for x in range(2, 82):          # thin cold mist beside the foot, the torn foot itself stays free
            for y in range(89, 96):
                if not p[x, y][3] and (x + y) % 2 and not any(p[x, v][3] == 255 for v in range(y - 9, y)) and soft(x / 6 + frame * .4, y / 3, 17) > .6: p[x, y] = veil(CYAN[3], 110 if (x + y) % 2 else 170)
    return im


CHORDS = (((-88, -14), (34, 66)), ((-36, -74), (90, 14)), ((-80, 44), (66, -58)), ((10, -70), (-30, 68)))


@functools.lru_cache(None)
def ice_cracks(size, radius, seed):
    """Long thin cracks that run through the ice from rim to rim and miss the middle, each its own way."""
    w, h = size; rng = random.Random(seed); found = set()
    def walk(x, y, goal, steps, twigs):
        for i in range(steps):
            a = math.atan2(goal[1] - y, goal[0] - x) + rng.uniform(-.75, .75); nx, ny = x + math.cos(a) * 3, y + math.sin(a) * 3
            for s in range(7): found.add((int(w / 2 + lerp(x, nx, s / 6)), int(h / 2 + lerp(y, ny, s / 6) * FLAT)))
            x, y = nx, ny
            if math.hypot(goal[0] - x, goal[1] - y) < 4: break
            if twigs and rng.random() < .04: walk(x, y, polar(x, y, a + rng.choice((-1, 1)) * rng.uniform(.6, 1.1), 40), rng.randint(4, 9), False)
    for start, goal in CHORDS: walk(*start, goal, 90, True)
    return found


@functools.lru_cache(None)
def ice_ground(size, radius, seed):
    w, h = size; places = shore(w, h, radius, seed, .42); out = []
    for y in range(h):
        for x in range(w):
            at = places[y * w + x]
            if not at or at[0] > 1: out.append(None); continue
            u, dx, dy = at; out.append((u, dx, dy, math.hypot(dx, dy) / radius, soft(x / 13, y / 13, seed + 1), soft(x / 10, y / 8, seed + 2), soft(dx / 16 + dy / 9, dy / 5 - dx / 9, seed + 5), soft(dx / 5.5, dy / 70, seed + 6)))
    return out


def black_ice_web(frame, size=(208, 150), radius=102, seed=29):
    """Mirror-black ice on the ground, northern light wanders in it. 0 to 4 it spreads, 5 to 7 the light wanders, 8 and 9 it goes."""
    grown, beat, fade = stage(frame, 5, 3); w, h = size; cells = ice_ground(size, radius, seed); cracks = ice_cracks(size, radius, seed); im, p = blank(w, h)
    front = (.3, .5, .7, .9, 1.25)[frame] if frame < 5 else (1.25, .9, .62)[fade]; drift = TAU * (beat if beat is not None else frame * .4) / 3; ax, ay = .2 * math.cos(drift), .2 * math.sin(drift)
    for y in range(h):
        for x in range(w):
            c = cells[y * w + x]
            if not c: continue
            u, dx, dy, far, wob, hole, sheen, fold = c
            if far + (wob - .5) * .3 > front: continue
            if (u > .45 and hole < (u - .45) * .95) or hole < .14: continue          # the ground looks through
            edge = min(1 - u, (hole - (u - .45) * .95) * 1.4 if u > .45 else 1, (hole - .14) * 2.2, (front - far - (wob - .5) * .3) * 1.2)
            if fade == 2:
                if wob > .46 and hole > .3: p[x, y] = veil(CYAN[1], 170) if edge < .05 or min(wob - .46, hole - .3) < .025 else veil(NIGHT[2], 170) if sheen > .5 else veil(NIGHT[1], 110)
                continue
            if edge < .028: p[x, y] = NIGHT[1]; continue
            if edge < .07: p[x, y] = CYAN[3] if (x * 3 + y) % 5 else WHITE; continue          # rime on the rim
            if edge < .1: p[x, y] = CYAN[0]; continue
            if (x, y) in cracks: p[x, y] = WHITE if sheen > .3 else CYAN[3]; continue
            green = fbm(dx / 52 + ax + fold * .5, dy / 95 + ay, seed + 3) * .8 + fold * .34 + .03 - .2 * far - (.1 if fade else 0); dusk = fbm(dx / 60 - ay + 7 + fold * .4, dy / 80 + ax + 3, seed + 4) * .8 + fold * .3 + .05 - .2 * far - (.1 if fade else 0)
            if sheen > .86 and (x + y) % 2: c = NIGHT[4]          # the gloss of the ice lies over it
            elif green > .58: c = AURORA[3] if green > .74 else AURORA[2] if green > .67 or (green > .65 and (x + y) % 2) else AURORA[1] if green > .615 or (x + y) % 2 else AURORA[0]
            elif dusk > .6: c = DUSK[2] if dusk > .7 else DUSK[1] if dusk > .64 or (x + y) % 2 else DUSK[0]
            elif green > .54: c = AURORA[0]
            else: c = NIGHT[2] if sheen > .7 else NIGHT[1] if sheen > .4 else NIGHT[0]
            p[x, y] = c
    tidy(im, 3); p = im.load()
    if beat is not None:
        rng = random.Random(seed + beat)
        for j in range(9):
            a = TAU * rng.random(); far = radius * .78 * math.sqrt(rng.random()); x, y = int(w / 2 + math.cos(a) * far), int(h / 2 + math.sin(a) * far * FLAT)
            if p[x, y][3] == 255 and p[x, y] in NIGHT: glint(p, size, x, y, j % 3 == 0, (WHITE, CYAN[3]))
    return im


def night_frost(frame):
    """A small dark snow crystal with a cyan edge, it turns."""
    im, p = blank(16, 16); turn = math.radians(frame * 15); tips = []
    for i in range(6):
        a = turn + i * TAU / 6
        for s in range(0, 11): x, y = polar(7.5, 7.5, a, s * .5); p[round(x), round(y)] = NIGHT[1]
        tips.append(polar(7.5, 7.5, a, 5.6))
    im = outlined(im, CYAN[1]); p = im.load()
    for x, y in tips: p[round(x), round(y)] = CYAN[3] if frame % 2 else CYAN[2]
    for i, j in ((7, 7), (8, 7), (7, 8), (8, 8)): p[i, j] = NIGHT[3] if (i + j + frame) % 2 else NIGHT[1]
    return im


# Venom crystal --------------------------------------------------------------------------------------------------------------------
CRYSTAL = (VIO[0], VIO[1], VIO[2], VIO[2], VIO[3], VIO[4], VIO[5])


def lip(a, seed=61):
    """The broken rim of the geode: how far it lies from the middle of the opening in this direction."""
    k = (a % TAU) / TAU * 14; i = int(k); f = k - i
    def tooth(j): j %= 14; return .74 + .22 * noise(j, 0, seed) if j % 2 else 1.0 + .16 * noise(j, 1, seed)
    return lerp(tooth(i), tooth(i + 1), f)


def rock_tone(dx, dy, r, x, y, seed):
    """A lump of grey rock with light from the upper left."""
    far = math.hypot(dx, dy) / r; lit = -.5 * dx / r - .62 * dy / r + .6 * math.sqrt(max(0, 1 - far * far)) + (fbm(x / 7, y / 7, seed) - .5) * .5
    i = 5 if lit > .86 else 4 if lit > .62 else 3 if lit > .36 else 2 if lit > .1 else 1
    return ROCK[max(1, i - 1)] if soft(x / 2.3, y / 2.3, seed + 4) > .84 else ROCK[i]


@functools.lru_cache(None)
def geode_crystals(ox, oy, seed=61):
    rng = random.Random(seed); made = []
    for j in range(13):
        a = TAU * (j + rng.uniform(-.3, .3)) / 13; b = a + rng.uniform(-.35, .35); far = rng.uniform(.5, .78) if j % 3 else rng.uniform(.34, .5); reach = lip(a) * .97
        made.append(Prism(ox + math.cos(a) * 21 * reach, oy + math.sin(a) * 18 * reach, ox + math.cos(b) * 21 * far, oy + math.sin(b) * 18 * far, rng.uniform(2.6, 4.4), .6, .7, rng.choice((-.3, .3))))
    made = sorted(made, key=lambda c: -c.b[1])          # those that stand at the bottom lie in front
    return [Prism(ox + 1, oy + 17, ox + 3, oy - 8, 4.4, .7, .8, .3), Prism(ox - 8, oy + 15, ox - 12, oy - 3, 3.6, .7, .8, -.3), Prism(ox + 9, oy + 14, ox + 13, oy - 1, 3.4, .7, .8, .3)] + made


DRIPS = ((-11, .5), (-4, 1.0), (4, .34), (10, .72))


def geode_tone(lift, opened, crack, spill, pool, dim, bits, seed=61):
    cx, cy = 44, 53 + lift; ox, oy = cx + 3, cy - 6; crystals = geode_crystals(ox, 47); move = oy - 47; liquid = GRN[1:4] if dim else GRN[2:5]
    lumps = [(22, 80 + lift * .4, 6.5), (67, 81 + lift * .3, 5.5), (55, 83 + lift * .2, 4)] + bits
    def tone(x, y):
        if pool and ((x - 44) / (pool * 1.3)) ** 2 + ((y - 81.6) / 2.5) ** 2 < 1: return liquid[2] if ((x - 45) / pool) ** 2 + ((y - 81) / 1.3) ** 2 < .3 else liquid[1] if y < 83 else liquid[0]
        if y > 82 - rag(x, seed, 2): return None
        dx, dy = x - cx, y - cy; a = math.atan2(dy, dx); r = 29 * (1 + .06 * math.sin(3 * a + 1) + .04 * math.sin(5 * a + 2) + .025 * math.sin(11 * a))
        if math.hypot(dx, dy) < r:
            if spill:          # the liquid runs down the rock
                for at, part in DRIPS:
                    sy = y - (oy + 17 * math.sqrt(1 - (at / 21) ** 2) - 3); long = spill * part; off = abs(x - (ox + at + .7 * math.sin(y * .45 + at)))
                    if 0 <= sy < long and off < (1.3 if sy < long - 3.5 else 2.1 if sy < long - 1 else 1.2): return liquid[2] if off < .7 and sy < long - 1 else liquid[1]
                sy = -9
                off = abs(x - (ox - 4 - sy * .28 + 1.1 * math.sin(y * .33))); wide = 2.3 if sy < spill - 3 else 3 if sy < spill - 1 else 1.6
                if -2 <= sy < spill and off < wide: return liquid[2] if off < .8 else liquid[1] if off < wide - .8 else liquid[0]
                if 2 <= sy < spill * .55 and abs(x - (ox + 9 + sy * .3 + .8 * math.sin(y * .4))) < (1.5 if sy < spill * .55 - 2 else 2.2): return liquid[1]
            e = math.hypot((x - ox) / 21, (y - oy) / 18) / lip(math.atan2((y - oy) / 18, (x - ox) / 21))
            if opened and e < opened:
                if e > opened - .13: return (224, 208, 244, 255) if (y - oy) < 6 else ROCK[4]          # the pale shell at the break
                for c in crystals:
                    if c.b[1] < 47: break
                    hit = c.at(x, y - move, opened)
                    if hit: return GRN[3] if hit[0] < .22 and (x + y) % 2 and not dim else faces(hit, CRYSTAL)
                level = oy + 6 + 1.4 * math.sin(x * .55)
                if y > level: return liquid[2] if y < level + 1.4 or soft(x / 3, y / 2, seed + 7) > .74 else liquid[1] if y < level + 7 else liquid[0]
                for c in crystals:
                    if c.b[1] >= 47: continue
                    hit = c.at(x, y - move, opened)
                    if hit: return faces(hit, CRYSTAL)
                glow = (y - oy) / 18 + soft(x / 5, y / 5, seed + 8) * .5
                return GRN[1] if glow > .3 and not dim else GRN[0] if glow > .0 or (x + y) % 2 == 0 and glow > -.2 else VIO[0] if glow > -.5 else (20, 6, 30, 255)
            if crack and abs(x - ox) < 17 * crack and abs(y - (oy + 3 * (abs(frac(x / 9) - .5) * 4 - 1))) < 1.1: return GRN[4] if abs(x - ox) < 11 * crack else GRN[3]
            return rock_tone(dx, dy, r, x, y, seed)
        for bx, by, br in lumps:
            if math.hypot(x - bx, y - by) < br * (1 + .12 * math.sin(4 * math.atan2(y - by, x - bx) + bx)): return rock_tone(x - bx, y - by, br, x, y, seed + 2)
        return None
    return tone


def venom_geode(frame, k=1.0):
    """A round rock rises (0 to 2), cracks (3) and breaks open (4): purple crystals and a green liquid inside, which runs out. 9 to 11 it falls apart."""
    lift = (46, 28, 12)[frame] if frame < 3 else 0; opened = (0, 0, 0, 0, .72, 1)[min(frame, 5)]; crack = (.5 if frame == 2 else 1) if frame in (2, 3) else 0
    spill = (0, 0, 0, 0, 0, 8, 17, 24, 26, 26, 0, 0)[frame]; pool = (0, 0, 0, 0, 0, 0, 4, 9, 14, 15, 13, 9)[frame]; bits = []
    for j, (x, y, vx, vy, r) in enumerate(((33, 33, -6, -7, 4.5), (59, 31, 7, -6, 3.8), (47, 27, 1, -9, 3.2))):          # pieces of the shell
        if frame in (4, 5): t = frame - 3; bits.append((x + vx * t, y + vy * t + 3.5 * (t - 1) ** 2 * 2, r))
    im = render(88, 84, geode_tone(lift, opened, crack, spill, pool, frame >= 9, bits), k, ROCK[0], 2)
    if k != 1: return im
    if frame >= 9:
        step = frame - 8; im = tidy(shatter(im, 46, 50, step, 9, 12, 2.2, 1.5, (.08, .3, .56)[step - 1]), 4)
    p = im.load()
    if 4 <= frame < 9:
        for j, (x, y) in enumerate(((50, 38), (35, 44), (60, 46), (44, 33))):
            if (frame + j) % 2 == 0: glint(p, im.size, x, y, frame == 4 or j == 0, (WHITE, GRN[4] if j % 2 else VIO[4]))
        for x in range(26, 68):          # green light rises out of it
            for y in range(20, 42):
                if not p[x, y][3] and soft(x / 5, y / 7 + frame * .7, 23) > .66 + abs(x - 47) / 60 + (41 - y) / 90: p[x, y] = veil(GRN[3], 110 if (x + y) % 2 else 170)
    return im


# Foot, point, half as wide, where the ridge lies, how deep the chisel cut of the tip is, which side of the tip stands higher.
SPIRE = ((17, 79, 5, 37, 4.3, .5, .15, -1), (28, 80, 40, 30, 5.3, -.55, .2, 1), (22, 81, 25, 6, 7.4, .45, .13, -1), (18, 81, 10, 57, 3.0, -.4, .26, 1), (28, 81, 35, 53, 3.7, .55, .22, -1),
         (8, 77, 4, 66, 2.4, .4, .4, -1), (13, 78, 13, 69, 2.0, -.4, .4, 1), (35, 78, 38, 67, 2.5, .4, .4, 1), (40, 77, 42, 70, 1.9, -.4, .4, -1), (24, 80, 22, 70, 2.3, .4, .4, -1), (31, 79, 32, 72, 1.8, -.3, .4, 1))
SPIRE_BODY = tuple(Prism(bx, by, tx, ty, half, .999, .999, ridge) for bx, by, tx, ty, half, ridge, _, _ in SPIRE)
SPIRE_CUT = ((.5, .05), (.42, -.06), (.56, .04), (.5, -.05), (.46, .06))          # where each large one breaks: how far up, how slanted
SPIRE_LATE = (.15, .25, .0, .4, .35, .0, .1, .05, .2, .3, .15)
SPIRE_TONES = (VIO[0], VIO[1], VIO[2], VIO[2], VIO[3], VIO[4], VIO[4])


def spire_tone(grown, flash, apart, frame, seed=37):
    """apart: 0 whole, 1 the cut shows, 2 the upper parts slide, 3 they lie on the ground."""
    drop = .78 - .11 * (frame - 3) if 3 <= frame < 9 else None
    def tone(x, y):
        if y > 75 - rag(x, seed, 3): return None
        for i in range(len(SPIRE) - 1, -1, -1):
            c = SPIRE_BODY[i]; half, chisel, high = SPIRE[i][4], SPIRE[i][6], SPIRE[i][7]; k = clamp((grown - SPIRE_LATE[i]) / (1 - SPIRE_LATE[i]), 0, 1.1) if grown < 1 else grown
            if k < .08: continue
            large = i < len(SPIRE_CUT); cut, slant = SPIRE_CUT[i] if large else (9, 0); side = 1 if c.e[0] > 0 else -1
            for upper in (True, False):
                if upper and (apart < 2 or not large): continue
                sx, sy = ((side * 3, 5), (side * (7 + i), 16 + i * 3))[apart - 2] if upper else (0, 0)
                hit = c.at(x - sx, y - sy, k)
                if not hit: continue
                s, t, wl, wr, m = hit; top = 1 - chisel * ((t + wl) if high < 0 else (wr - t)) / (wl + wr)          # the tip is cut at a slant like a chisel
                if s >= top: continue
                line = cut + slant * t * .3
                if apart >= 2 and large and (s > line) != upper: continue
                if upper and y > 72: continue
                if apart and large and abs(s - line) < .022: return GRN[4] if apart < 3 else VIO[4]
                made = faces(hit, SPIRE_TONES)
                if s > top - 1.4 / (c.long * k): return VIO[4] if t < m else VIO[3]
                if s > top - chisel * .5 and t >= m: made = VIO[2]          # the small face of the tip
                if flash and made == VIO[3]: made = VIO[4]
                if i == 2 and drop is not None and not upper and apart < 2:          # a drop runs down its edge
                    far = (s - drop) * c.long
                    if t < -wl + 3 and abs(far) < 1.7: return GRN[4] if far < 0 and t > -wl + 1 else GRN[3]
                    if t < -wl + 1.6 and 0 < far < 9: return GRN[2]
                if made not in (VIO[0], VIO[4]) and apart < 3:          # the green liquid glows inside like a cloud, strongest at the root
                    glow = fbm((x - sx) / 9 + i * 3, (y - sy) / 12 + i, seed + 5) * .5 + (1 - s) ** 1.5 * .95 - .66 + (.1 if flash else .04 * math.sin(frame * 2.1 + i)) - (.25 if upper else 0) - (.12 if not large else 0)
                    if glow > 0: return GRN[4] if glow > .4 and t < m else GRN[3] if glow > .22 or (glow > .19 and (x + y) % 2) else GRN[2] if glow > .07 or (x + y) % 2 else made
                return made
        return None
    return tone


def venom_spire(frame, k=1.0):
    """Purple crystals of unequal size lean out of one root, green glows in them: 0 to 2 they shoot up, 3 they strike, 7 they break at slanted cuts, then the upper parts slide off."""
    grown = (.34, .7, .96, 1.07)[frame] if frame < 4 else 1.0; apart = max(0, frame - 6)
    im = render(44, 76, spire_tone(grown, frame == 3, apart, frame), k, VIO[0], 2)
    if k != 1: return im
    p = im.load()
    for j, (x, y) in enumerate(((23, 9), (6, 39), (39, 32))):
        if 3 <= frame < 7 and (frame == 3 or (frame + j) % 3 == 0): glint(p, im.size, x, y, frame == 3 and j == 0, (VIO[5], VIO[4]))
    if frame >= 2:
        for x in range(2, 42):          # venom seeps out between the rubble
            for y in range(71, 76):
                if not p[x, y][3] and (x + y) % 2 and soft(x / 5, y / 2.5, 51 + frame // 3) > .6 + abs(x - 22) / 70: p[x, y] = veil(GRN[3], 170)
    return im


@functools.lru_cache(None)
def druse_ground(size, radius, seed):
    """For every pixel: how open the ground is there (the larger, the earlier it breaks in), its place, how far below the far rim it lies."""
    w, h = size; places = shore(w, h, radius, seed, .46); out = []
    for y in range(h):
        for x in range(w):
            at = places[y * w + x]
            if not at or at[0] > 1.05: out.append(None); continue
            u, dx, dy = at; bridge = max(0, fbm(x / 27, y / 17, seed + 1) - .6) * 1.7 * clamp((u - .3) * 3)
            out.append((1 - u - bridge + (soft(x / 5, y / 5, seed + 2) - .5) * .07, dx, dy, soft(x / 3, y / 2, seed + 3)))
    return out


@functools.lru_cache(None)
def druse_crystals(size, radius, seed):
    w, h = size; cells = druse_ground(size, radius, seed); rng = random.Random(seed); made = []
    while len(made) < 30:
        x, y = rng.randint(24, w - 24), rng.randint(34, h - 14); c = cells[y * w + x]
        if not c or not .15 < c[0] < .85: continue
        if any(abs(x - o.b[0]) < 8 and abs(y - o.b[1]) < 6 for o, _ in made): continue
        long = 9 + 30 * rng.random() ** 1.7; lean = rng.uniform(-.75, .75); long = min(long, y - 8)
        made.append((Prism(x, y, x + math.sin(lean) * long, y - math.cos(lean) * long, clamp(long * .2, 2.4, 6.4), .76, .84, rng.choice((-.3, .3))), c[0]))
    return sorted(made, key=lambda m: m[0].b[1])


def druse_web(frame, size=(208, 150), radius=101, seed=47):
    """The ground splits open over a cave of purple crystals, green glows in the depth. 0 to 4 it breaks in, 5 to 7 the glow breathes, 8 and 9 it closes."""
    grown, beat, fade = stage(frame, 5, 3); w, h = size; cells = druse_ground(size, radius, seed); im, p = blank(w, h)
    least = .13 + ((.74, .54, .36, .18, .0)[frame] if frame < 5 else (0, .2, .46)[fade]); breath = .05 * math.sin(TAU * beat / 3) if beat is not None else -.04 if frame < 5 else -.2
    def is_open(x, y): c = cells[y * w + x] if 0 <= x < w and 0 <= y < h else None; return bool(c) and c[0] > least
    for x in range(w):
        deep = 0
        for y in range(h):
            c = cells[y * w + x]
            if not c: deep = 0; continue
            o, dx, dy, grit = c; o -= least
            if o <= 0:
                deep = 0
                if o > -.075 and fade < 2: p[x, y] = ROCK[0] if o < -.06 else (ROCK[4] if grit > .4 else ROCK[5]) if is_open(x, y - 3) or is_open(x - 3, y) else ROCK[3] if grit > .3 or o < -.035 else ROCK[2]          # the raised rim
                continue
            deep += 1; wall = 5 + int(grit * 2.4) + (2 if o > .1 else 0)
            if fade == 2: p[x, y] = veil(ROCK[0], 170) if deep < 3 or (x + y) % 2 else veil(VIO[0], 110); continue
            if deep <= wall: p[x, y] = ROCK[0] if deep == wall else ROCK[2] if deep < 3 and grit > .35 else ROCK[1] if (y + int(grit * 3)) % 3 else (58, 40, 70, 255); continue          # the far wall of the cave
            glow = fbm(dx / 26, dy / 20, seed + 5) + .2 * clamp(o * 1.5) - .04 + breath
            p[x, y] = GRN[4] if glow > .86 else GRN[3] if glow > .78 else GRN[2] if glow > .7 or (glow > .68 and (x + y) % 2) else GRN[1] if glow > .62 else GRN[0] if glow > .55 or (glow > .5 and (x + y) % 2) else VIO[0] if glow > .44 else (20, 6, 30, 255)
    layer, q = blank(w, h); tips = []
    for c, o in druse_crystals(size, radius, seed):
        k = clamp((o - least) * 3.2, 0, 1) * (1 if fade < 2 else .5)
        if k < .2: continue
        x0, y0, x1, y1 = c.box(w, h, k); tips.append((c.b[0] + c.e[0] * c.long * k, c.b[1] + c.e[1] * c.long * k, c.long))
        for y in range(y0, y1):
            for x in range(x0, x1):
                hit = c.at(x + .5, y + .5, k)
                if not hit or hit[0] < 0: continue
                tone = faces(hit, CRYSTAL)
                if fade: tone = VIO[max(0, VIO.index(tone) - 1 - fade)]
                elif hit[0] < .3 and tone in (VIO[1], VIO[2]) and (x + y) % 2: tone = GRN[1]          # the glow from below
                elif hit[0] < .16 and tone == VIO[3]: tone = GRN[2] if (x + y) % 2 else VIO[3]
                q[x, y] = tone
    over(im, outlined(layer, VIO[0])); tidy(im, 3); p = im.load()
    if beat is not None:
        for j, (x, y, long) in enumerate(tips):
            if long > 15 and (j + beat) % 3 == 0: glint(p, size, x, y + 2, long > 26, (WHITE, VIO[4]))
    return im


# Fever dream ----------------------------------------------------------------------------------------------------------------------
SPOTS = (TURQ, ACID, STALK)
DOTS = ((-.66, .5, 5), (-.34, .3, 7.5), (.03, .56, 6), (.36, .3, 8.5), (.7, .52, 5.5), (-.04, .14, 4.5), (.2, .8, 3.6), (-.5, .78, 3.6), (.58, .16, 3.4))          # across, down, how large
BABIES = ((31, 109, 6.5, 4.5, TURQ), (83, 110, 5.5, 4, ACID), (93, 110, 3.2, 2.6, PINK), (22, 110, 3, 2.4, ACID))


def mushroom_tone(grown, sway, breath, beat, melt, seed=31):
    foot = 110; full = min(1, grown); top = foot - 68 * grown; wide = 51 * (.5 + .5 * full); high = (23 + breath) * (.45 + .55 * full)
    def bend(u): return 58 - 7 * math.sin(u * TAU * .75) * (1 - .45 * u) + sway * u * u - 3 * u
    mid = bend(1)
    def hang(x): d = (x - mid) / wide; return (3 + 6.5 * soft(x / 9, .5, seed) + 4 * max(0, math.sin(x * .36 + 1)) + 6 * d * d) * (.5 + .5 * full) * (1, 1.5, 2.1)[melt]
    def whole(x, y):
        d = (x - mid) / wide
        if abs(d) < 1:          # the cap, a cloth that hangs down unevenly
            up = top + 5 - high * (1 - abs(d) ** 2.6) ** .5; down = top + 5 + hang(x)
            if up <= y < down:
                if y >= down - 1.3: return TURQ[3]
                if y >= down - 2.6: return TURQ[1]
                v = (y - up) / (down - up); lit = v + d * .28; fold = math.sin(x * .36 + 1)
                for j, (sd, sv, r) in enumerate(DOTS):
                    sx = mid + sd * wide; r *= .5 + .5 * full; ex, ey = x - sx, (y - (top + 5 - high * (1 - abs(sd) ** 2.6) ** .5 * (1 - sv) + sv * 5)) * 1.3
                    far = math.hypot(ex, ey) / (r * (1 + .14 * math.sin(3 * math.atan2(ey, ex) + j * 2)))
                    if far < 1 and y < down - 3: tones = SPOTS[(j + beat // 2) % 3]; return tones[1] if far > .8 else tones[4] if math.hypot(ex + r * .25, ey + r * .3) < r * .42 else tones[3]
                i = 4 if lit < .13 else 3 if lit < .36 else 2 if lit < .76 else 1
                if y > top + 4: i = max(1, i - 1) if fold < -.3 else min(4, i + 1) if fold > .82 else i
                return PINK[i]
        if y > foot - rag(x, seed, 3) or y <= top: return None
        u = (foot - y) / (foot - top); c = bend(u); hw = (6.5 - 2.6 * u + 5 * max(0, .1 - u) / .1) * (.6 + .4 * full); dx = x - c
        for at, drop, more, tones in ((.68, .17, 8, PINK), (.38, .1, 5, TURQ)):          # frills around the stalk
            low = at - drop - .025 * math.sin(x * 1.1)
            if low < u <= at and abs(dx) < hw + more * ((at - u) / drop) ** .7:
                return tones[1] if u < low + .03 else tones[4] if u > at - .03 else tones[2] if math.sin(dx * 1.15) < -.2 else tones[3]
        if abs(dx) < hw:
            t = dx / hw; i = 4 if t < -.5 else 3 if t < .1 else 2 if t < .6 else 1
            if y < top + 5 + 15 or .3 < u < .38 - .1 or .5 < u < .51: i = max(1, i - 1)
            if int(y + dx * .4) % 6 == 0 and -.4 < t < .7: i = max(1, i - 1)
            return STALK[i]
        if grown > .8:
            for bx, by, rx, ry, tones in BABIES:
                e = ((x - bx) / rx) ** 2 + ((y - by + 4.5) / ry) ** 2
                if e < 1 and y < by - 3: return tones[4] if e < .5 and x < bx and y < by - 5 else tones[1] if y >= by - 4 else tones[3]
                if abs(x - bx) < 1.5 and by - 3 <= y <= by: return STALK[3]
        return None
    if not melt: return whole
    squash = (1, .76, .5)[melt]
    def melting(x, y):
        drip = 6 * melt * soft(x / 10, 1, seed + 22); made = whole(x, foot - (foot - y - drip * (y < foot - 6)) / squash)
        if made: return made
        e = ((x - 58) / (24 + 12 * melt)) ** 2 + ((y - 107.5) / 3.6) ** 2 + .5 * (soft(x / 5, y / 2, seed + 20) - .5)
        return (PINK, TURQ, ACID)[int(soft(x / 15, y / 5, seed + 21) * 2.99)][1 if e > .72 else 3 if e < .3 and y < 107 else 2] if e < 1 else None
    return melting


def fever_mushroom(frame, k=1.0):
    """A giant dream mushroom with a cap that hangs like cloth. 0 to 3 it shoots up, 4 to 9 it sways and its spots change colour, 10 and 11 it melts."""
    beat = frame - 4 if 4 <= frame < 10 else 0; grown = (.3, .58, .86, 1.06)[frame] if frame < 4 else 1.0; melt = max(0, frame - 9)
    sway = 2.4 * math.sin(TAU * beat / 6) if 4 <= frame < 10 else 0; breath = math.sin(TAU * beat / 6 + 1) if 4 <= frame < 10 else 0
    im = render(116, 112, mushroom_tone(grown, sway, breath, beat, melt), k, PINK[0], 2)
    if k != 1: return im
    p = im.load(); top = 110 - 68 * grown
    for y in range(int(top) + 8, 112):          # green light falls out of the cap and lies on the ground
        for x in range(8, 108):
            if p[x, y][3]: continue
            under = y < top + 34 and abs(x - 58) < 44 * min(1, grown) - (y - top - 8) * .7 and soft(x / 6, y / 9 - beat * .5, 61) > .5 and frame < 10
            ground = y > 105 and ((x - 58) / 40) ** 2 + ((y - 109) / 3.4) ** 2 < 1 and soft(x / 5, y / 2, 63) > .36 and grown > .5
            if under or ground: p[x, y] = veil(ACID[3], 110 if (x + y) % 2 or under else 170)
    if 4 <= frame < 10:
        for j, x in enumerate((20, 34, 76, 90, 44)):          # spores fall
            y = int(top) + 26 + (beat * 3 + j * 7) % 18
            if not p[x, y][3] or p[x, y][3] < 255: glint(p, im.size, x, y, j % 2 == 0, (WHITE, ACID[3] if j % 2 else TURQ[3]))
    return im


def spore_stream(k, x, turn):
    """Where one of the two streams of spores lies at x: they part from the head at the right and wave."""
    wavy = (15.5, 28.5)[k] + (5.0, 4.4)[k] * math.sin(x / (5.6, 6.6)[k] + (0, 2.3)[k] + turn) * clamp((40 - x) / 22 + .25)
    return lerp(22, wavy, clamp((39 - x) / 7))


def spore_puff(frame, size=(48, 44)):
    """A loose veil of spores that drifts to the right: dense in front, thinning out to the left in two waving streams, a haze behind."""
    w, h = size; im, p = blank(w, h); turn = TAU * frame / 6; tones = (PINK, TURQ, ACID)
    for y in range(h):          # the haze
        for x in range(2, 46):
            near = min(abs(y - spore_stream(0, x, turn)), abs(y - spore_stream(1, x, turn))); wide = 1 + 4.5 * clamp((x - 3) / 26); head = ((x - 36) / 9) ** 2 + ((y - 22) / 10.5) ** 2
            n = soft(x / 5 + frame * .5, y / 4, 5)
            upper = abs(y - spore_stream(0, x, turn)) < abs(y - spore_stream(1, x, turn))
            if ((near < wide and n > .34) or (head < 1 and n > .26)) and ((x + y) % 2 or near < wide * .45 or head < .4): p[x, y] = veil((ACID if head < .7 and n > .5 else PINK if upper else TURQ)[2], 110)
    def grain(x, y, big, c, lit):
        x, y = int(x), int(y)
        if not (1 <= x < w - 2 and 1 <= y < h - 2): return
        if big == 2:
            for i, j in ((1, 0), (-1, 0), (0, -1)): put(p, size, x + i, y + j, c[3], True)
            put(p, size, x, y + 1, c[1], True); put(p, size, x + 1, y + 1, c[0], True); put(p, size, x, y, WHITE if lit else c[4], True)
        elif big == 1: put(p, size, x, y, c[4] if lit else c[3], True); put(p, size, x + 1, y, c[3], True); put(p, size, x, y + 1, c[1], True); put(p, size, x + 1, y + 1, c[0], True)
        else: put(p, size, x, y, c[3] if lit else c[2], True); put(p, size, x + 1, y, c[1], True)
    rng = random.Random(9)
    for j in range(44):          # every grain is born in the head, falls behind along its stream and gets smaller
        k = j % 2; x0 = rng.uniform(28, 41); speed = rng.uniform(3.6, 6.2); jitter = rng.uniform(-3.4, 3.4); first = rng.randrange(6); kind = rng.choice((2, 2, 1, 1, 1, 0)); life = (frame + first) % 6
        x = x0 - life * speed; y = spore_stream(k, x, turn) + jitter * (.5 + life * .12) * clamp((40 - x) / 12 + .5)
        if x > 3: grain(x, y, max(0, kind - life // 2), tones[j % 3], (j + frame) % 3 == 0)
    for j in range(16):          # the dense front
        a = rng.uniform(0, TAU); far = math.sqrt(rng.random()); grain(36.5 + math.cos(a) * far * 7.5 + .8 * math.sin(turn + j), 22 + math.sin(a) * far * 9, rng.choice((2, 1, 1, 0)), tones[j % 3], (j + frame) % 2 == 0)
    return im


SHIMMER = ramp("e838b0 f868d8 c888f0 80b0f4 40d8e4 20c8c0")          # from magenta to turquoise
ARCS = ((-2.35, .56, 1.0, 1.6), (-.55, .4, .9, 1.4), (.95, .5, 1.06, 1.5), (2.55, .34, .84, 1.2))          # where, how long, how far out, how thick


def fever_hit(frame, size=(46, 46)):
    """A wobbling bubble that shimmers swells (0, 1) and bursts into a few thin torn arcs and glittering spores (2 to 5)."""
    w, h = size; im, p = blank(w, h); step = frame - 2
    for y in range(h):
        for x in range(w):
            dx, dy = x + .5 - w / 2, y + .5 - h / 2; a = math.atan2(dy, dx); far = math.hypot(dx, dy); hue = min(5, int(abs(frac(a / TAU + .13 + frame * .06) * 2 - 1) * 6))
            if frame < 2:
                d = far - (7.5, 14.5)[frame] * (1 + .13 * math.sin(3 * a + 1 + frame * 1.7) + .08 * math.sin(5 * a - 2 - frame * 2.3)); thin = soft(a * 2.2 + 9, frame, 3)
                if -1.7 < d <= 0: p[x, y] = SHIMMER[hue] if frame == 0 or thin > .22 else NONE
                elif -4.6 < d < -2.6 and -2.7 < a < -1.5: p[x, y] = WHITE
                elif d <= -1.7 and soft(x / 4, y / 4, 5 + frame) > .42 and (x + y) % 2: p[x, y] = veil(SHIMMER[hue], 110)
                continue
            for a0, long, out, thick in ARCS:
                da = (a - a0 - .07 * step + math.pi) % TAU - math.pi; span = long * (1, .86, .66, .44)[step]
                if abs(da) >= span: continue
                r = (17, 19.5, 21, 22)[step] * out * (1 + .07 * math.sin(4 * a + a0)); taper = 1 - (da / span) ** 2
                if abs(far - r) < thick * (1, .9, .75, .6)[step] * taper + .3: p[x, y] = SHIMMER[min(5, int((da / span + 1) * 3))] if far < r + .4 or step > 1 else (124, 36, 150, 255)
    if frame < 2: im = outlined(im.point([*range(256)] * 3 + [*range(256)]), (124, 36, 150, 255)); p = im.load()
    else:
        tidy(im, 3); rng = random.Random(7)
        for j in range(7):          # spores glitter where the bubble was
            a = rng.uniform(0, TAU); far = rng.uniform(5, 15) + step * 1.5
            if (j + step) % 4 < 3 - step // 2: glint(p, size, w / 2 + math.cos(a) * far, h / 2 + math.sin(a) * far, (j + step) % 3 == 0 and step < 3, (WHITE, SHIMMER[j % 6]))
    return im


DEEP = ramp("1c0840 3c1478 6428b0 8c50d8 c098f0")
SWIRLS = ((-36.0, 8.0, 66.0, 5.6), (52.0, -10.0, 40.0, -4.4))          # middle, reach, how far it is wound up


def swirled(dx, dy, more):
    """Winds the paint up around the two swirls, the nearer to their middle the further."""
    for cx, cy, reach, wound in SWIRLS:
        ax, ay = dx - cx, dy - cy; a = (wound + (more if wound > 0 else -more)) * math.exp(-(ax * ax + ay * ay) / (reach * reach) * 2.3); c, s = math.cos(a), math.sin(a)
        dx, dy = cx + ax * c - ay * s, cy + ax * s + ay * c
    return dx, dy


@functools.lru_cache(None)
def fever_ground(size, seed):
    """A pool with the outline of a lens, torn."""
    w, h = size; out = []
    for y in range(h):
        for x in range(w):
            dx, dy = x + .5 - w / 2, (y + .5 - h / 2) / FLAT
            if abs(dx) >= 95: out.append(None); continue
            u = abs(dy) / (88 * (1 - (dx / 95) ** 2) ** 1.05 + .01) + max(0, abs(dx) - 84) / 30 + .24 * (soft(x / 10, y / 8, seed + 1) - .5) + .1 * (soft(x / 4, y / 3.5, seed + 8) - .5)
            out.append((u, dx, dy, math.hypot(dx / 95, dy / 86), soft(x / 13, y / 13, seed + 2), soft(x / 10, y / 8, seed + 3), soft(x / 12, y / 2.6, seed + 4)) if u < 1 else None)
    return out


def fever_web(frame, size=(200, 144), seed=13):
    """The ground melts into marbled paint: four colours are wound up in two swirls of unequal size. 0 to 3 it spreads, 4 to 7 the swirls turn to and fro, 8 and 9 it goes."""
    grown, beat, fade = stage(frame, 4, 4); w, h = size; cells = fever_ground(size, seed); im, p = blank(w, h); paints = (PINK, DEEP, TURQ, ACID)
    front = (.34, .58, .84, 1.4)[frame] if frame < 4 else (1.4, .84, .58)[fade]; more = .3 * math.sin(TAU * beat / 4) if beat is not None else -.9 + .3 * frame if frame < 4 else 0
    for y in range(h):
        for x in range(w):
            c = cells[y * w + x]
            if not c: continue
            u, dx, dy, far, wob, hole, gloss = c
            if far + (wob - .5) * .3 > front: continue
            if u > .56 and hole < (u - .56) * .9: continue
            edge = min(1 - u, (hole - (u - .56) * .9) * 1.4 if u > .56 else 1, (front - far - (wob - .5) * .3) * 1.2)
            sx, sy = swirled(dx, dy, more); s = sy / 15 + sx / 70 + 1.5 * fbm(sx / 46, sy / 40, seed + 5) + .7 * soft(sx / 21, sy / 60, seed + 6); f = frac(s); tones = paints[int(math.floor(s)) % 4]
            if fade == 2:
                if edge > .08 and .15 < f < .8: p[x, y] = veil(tones[2], 170 if (x + y) % 2 else 110)
                continue
            if edge < .035: p[x, y] = tones[0]; continue
            if f < .08: c = tones[0]
            elif f < .24 or (f < .32 and (x + y) % 2): c = tones[1]
            elif gloss > .8 and .4 < f < .8: c = tones[4]          # wet gloss
            elif f > .84 or (f > .74 and (x + y) % 2): c = tones[3]
            else: c = tones[2]
            if fade and c == tones[2] and (x + y) % 2: c = veil(tones[2], 170)
            p[x, y] = c
    return tidy(im, 3)


def pictures():
    """name: (cells, directions, pictures per second, loops, varied)"""
    return {
        "mind_blade": ([mind_blade(i) for i in range(6)], 1, 10, True), "mind_slash": ([mind_slash(i) for i in range(6)], 1, 17), "filings_web": ([filings_web(i) for i in range(10)], 1, 10),
        "black_iceberg": ([black_iceberg(i) for i in range(12)], 1, 12), "black_ice_web": ([black_ice_web(i) for i in range(10)], 1, 9), "night_frost": ([night_frost(i) for i in range(4)], 1, 9, True),
        "venom_geode": ([venom_geode(i) for i in range(12)], 1, 11), "venom_spire": ([venom_spire(i) for i in range(10)], 1, 13), "druse_web": ([druse_web(i) for i in range(10)], 1, 10),
        "fever_mushroom": ([fever_mushroom(i) for i in range(12)], 1, 9), "spore_puff": ([spore_puff(i) for i in range(6)], 1, 10, True), "fever_hit": ([fever_hit(i) for i in range(6)], 1, 14),
        "fever_web": ([fever_web(i) for i in range(10)], 1, 9),
    }


def icons():
    """For cards and lists, at most 48 pixels wide and high."""
    return {"PSYCHIC+STEEL": bare(cropped(mind_blade(1, .5))), "DARK+ICE": bare(cropped(black_iceberg(5, .5))), "POISON+ROCK": bare(cropped(venom_geode(7, .54))), "POISON+PSYCHIC": bare(cropped(fever_mushroom(5, .41)))}
