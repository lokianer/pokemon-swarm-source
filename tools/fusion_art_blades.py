"""More pictures of fused attacks for fusion_art.py: the moonblade, the headsman's axe, the harpoon and the wrecking ball.

All of them are drawn by this file, nothing comes from the games. Blades, shafts and links are shapes whose distance to their edge
is known for every pixel, so that edge, bevel and core follow the form; what turns with its direction is drawn as a turned shape, not
as turned pixels. The ball is a sphere whose plates, bands and dents lie on its surface and roll with it. The pictures on the ground
are rings: phases of the moon, links of a chain, ripples and broken plates."""
import functools, math, pathlib, random, sys
from PIL import Image

sys.dont_write_bytecode = True
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from fusion_art import noise, ramp
from fusion_art_tree import put, spark, tidy
from fusion_art_spirits import soft, veil
from fusion_art_glow import around, clamp, loopy, star_ray

TAU = math.tau
NONE = (0, 0, 0, 0)
WHITE = (255, 255, 255, 255)
FLAT = .72           # the ground is seen from above at an angle: this much as high as wide
LIGHT = (-.6, -.8)   # where the light comes from on the screen
# From the line around it to the core.
MOON = ramp("4a2468 9a4aa0 e884c8 ffc4e4 c4cce8 eef0ff")          # line, two of rose, light rose, silver, bright silver
BLACK = ramp("14101c 2a2438 443e58 6a6684 a09cb8")
BLOOD = ramp("3a0612 7c0c1c c41c28 ff4c38 ffa878 fff0dc")
STEEL = ramp("1c2c48 4c6c98 8cb0d4 d0e8f8 ffffff")
SEA = ramp("0c3878 1c70c8 50b4f0 a8e4ff e8fcff")
ROCK = ramp("2a1e18 55402e 80644a a98a62 ceb488 f0dcb0")
IRON = ramp("16161e 30343f 505668 7c8498 b4bccc")
EMBER = ramp("7a2a10 d8641c ffa040 ffe090")
DUST = (226, 208, 170)


def paint(size, tone, im=None):
    """Asks for the colour of the middle of every pixel."""
    im = im or Image.new("RGBA", size); p = im.load()
    for y in range(size[1]):
        for x in range(size[0]):
            c = tone(x + .5, y + .5)
            if c: p[x, y] = c
    return im


def stage(frame, grow, beat):
    """How far a picture on the ground has grown (0 to 1), which beat of its pulse it shows (or -1), how far it has faded (0, 1, 2)."""
    return min(1.0, (frame + 1) / grow), (frame - grow) % beat if grow <= frame < grow + beat else -1, max(0, frame - grow - beat + 1)


def fade(im, step, light, dark, seed=31, grain=9.0):
    """What is left of a picture that goes out: first it dims, then it tears into pieces that hold together. No single points."""
    p = im.load(); w, h = im.size
    for y in range(h):
        for x in range(w):
            c = p[x, y]
            if not c[3]: continue
            bright = c[3] == 255 and sum(c[:3]) > 500
            if step == 2 and soft(x / grain, y / (grain * FLAT), seed) < .5 or c[3] < 255 and not bright and step == 2: p[x, y] = NONE
            else: p[x, y] = veil(light, 170 if step == 1 else 150) if bright else veil(dark, 170 if c[3] == 255 and step == 1 else 110)
    return tidy(tidy(im, 3), 3)


def lit(nu, nv, c, s): return (nu * c - nv * s) * LIGHT[0] + (nu * s + nv * c) * LIGHT[1] > 0


def box(u, v, u0, u1, v0, v1):
    """How deep inside a box, below 0 outside."""
    return min(u - u0, u1 - u, v - v0, v1 - v)


def inside(x, y, points):
    """How deep inside a shape with corners, below 0 outside."""
    d = 1e9; within = False
    for i in range(len(points)):
        ax, ay = points[i]; bx, by = points[i - 1]; ex, ey = bx - ax, by - ay; wx, wy = x - ax, y - ay
        t = clamp((wx * ex + wy * ey) / (ex * ex + ey * ey)); d = min(d, math.hypot(wx - ex * t, wy - ey * t))
        if (ay > y) != (by > y) and x < ax + (y - ay) * ex / ey: within = not within
    return d if within else -d


def puff(p, size, cx, cy, r, colour, seed, thin=False):
    """A torn cloud of dust or spray."""
    for y in range(int(cy - r - 1), int(cy + r + 2)):
        for x in range(int(cx - r - 1), int(cx + r + 2)):
            d = math.hypot(x + .5 - cx, (y + .5 - cy) * 1.25) / r; n = soft(x / 2.6 + seed * 9, y / 2.2, seed)
            if d < .5 + .62 * n and not (thin and (x + y) % 2): put(p, size, x, y, colour if d > .3 + .3 * n else veil(colour, 170), d < .2)


def glint(p, size, cx, cy, long, tones, sharp=3.0):
    """A star with four rays. tones: edge, body, core."""
    for y in range(int(cy - long - 1), int(cy + long + 2)):
        for x in range(int(cx - long - 1), int(cx + long + 2)):
            d = star_ray(x + .5 - cx, y + .5 - cy, long, sharp)
            if d > 0: put(p, size, x, y, tones[2] if d > long * .45 else tones[1] if d > 1 else tones[0], True)


def lens(u, v, long, wide):
    """How deep inside a cut with two thin ends."""
    return wide * (1 - (u / long) ** 2) - abs(v) if abs(u) < long else -9


# Moonblade ------------------------------------------------------------------------------------------------------------------------
def moon_blade(frame, k=1.0, side=48):
    """A crescent that spins clockwise: the outer edge is the blade and bright as silver, the hollow glows rose."""
    m = side / 2; turn = TAU * frame / 8; c, s = math.cos(turn), math.sin(turn); big, small, off = 18 * k, 15.2 * k, 7.6 * k
    def tone(x, y):
        dx, dy = x - m, y - m; u, v = dx * c + dy * s, -dx * s + dy * c; far = math.hypot(u, v); out = big - far; cut = math.hypot(u - off, v) - small; d = min(out, cut) / max(k, .6)
        if d > 0:
            a = math.atan2(v, u)
            if out < cut: return WHITE if d < 1.25 else MOON[5] if d < 2.5 or noise(int(a * 6 + 40), frame // 2, 2) < .3 else MOON[4]
            return MOON[1] if d < 1.0 else MOON[2] if d < 2.1 else MOON[3] if d < 3.3 or noise(int(a * 6 + 40), frame // 2, 2) < .3 else MOON[4]
        if d > -1: return MOON[0]
        for n, lag in enumerate((.5, 1.0, 1.5) if k >= 1 else ()):          # where it was a moment ago: only its edges are left
            cl, sl = math.cos(lag), math.sin(lag); u2, v2 = u * cl - v * sl, u * sl + v * cl; out2 = big - math.hypot(u2, v2); cut2 = math.hypot(u2 - off, v2) - small
            if min(out2, cut2) > 0 and (out2 < 2.7 - n * .7 or cut2 < 1.7 - n * .4) and noise(int(math.atan2(v2, u2) * 7 + 30), frame, 5 + n) > .06 + n * .13:
                return (MOON[3], veil(MOON[2], 170), veil(MOON[1], 150))[n] if out2 < cut2 else (veil(MOON[2], 170), veil(MOON[1], 150), veil(MOON[1], 110))[n]
    im = paint((side, side), tone); p = im.load()
    for i in range(4 if k >= 1 else 0):          # the stars it strikes off
        a = turn - .5 - i * 1.5 + (i % 2) * 3.3; far = (20.5 if i % 2 else 12) * k
        if (i + frame) % 2 == 0: spark(p, (side, side), int(m + math.cos(a) * far), int(m + math.sin(a) * far), i < 2, MOON[2])
    return im


MOONS = 8

def moon_web(frame, size=(130, 94), radius=50, seed=4):
    """The phases of the moon in a circle around a dial of rays."""
    w, h = size; mx, my = w / 2, h / 2; grown, beat, gone = stage(frame, 4, 4); reach = (.34, .62, 1.3, 9)[frame] if frame < 4 else 9; big = 9.2
    def tone(x, y):
        dx, dy = x - mx, (y - my) / FLAT; r = math.hypot(dx, dy); a = math.atan2(dy, dx); rn = r / radius; new = frame < 4 and rn > reach - .16
        if rn > reach: return None
        i = round((a + TAU / 4) / (TAU / MOONS)) % MOONS; ca = TAU * i / MOONS - TAU / 4; lx, ly = dx - math.cos(ca) * radius, dy - math.sin(ca) * radius; q = math.hypot(lx, ly)
        hot = beat >= 0 and (i - beat) % 4 == 0
        if q < big + 1 and frame >= 2:
            if q > big: return MOON[0]
            phase = i / MOONS; nx, ny = lx / big, ly / big; line = math.cos(TAU * phase) * math.sqrt(max(0, 1 - ny * ny)); off = nx - line if phase <= .5 else -line - nx
            if frame == 2 or i == 0 or off < 0: return veil(MOON[1], 170) if q > big - 1.4 or (hot and q > big - 2.6) else veil(MOON[0], 170)
            sea = soft(lx / 2.6 + i * 7, ly / 2.6, seed)
            return MOON[3] if off < .2 and i != 4 else WHITE if q > big - 1.4 or (hot and sea > .45) else MOON[4] if sea < .42 else MOON[5]
        if q < big + 3 and hot and noise(int(math.atan2(ly, lx) * 4 + 20), beat, 3) < .7: return veil(MOON[3], 150) if q < big + 2 else veil(MOON[2], 110)
        if q < big + 2.2 and frame >= 2: return None
        if abs(r - radius) < 1.0:          # the path the moons run on
            dash = int(a / TAU * 72 + 100 + (beat if beat > 0 else 0) * .5) % 3
            return WHITE if new else (MOON[2] if abs(r - radius) < .5 else MOON[1]) if dash else None
        ray = a / TAU * 16; j = round(ray); across = abs(ray - j) * TAU / 16 * r          # the dial
        if 12 < r < (27 if j % 2 == 0 else 21) and across < (1.3 - (r - 12) * .05 if j % 2 == 0 else .62): return WHITE if new or (beat >= 0 and (j // 2 - beat) % 4 == 0 and r > 18) else MOON[2] if j % 2 == 0 else MOON[1]
        if abs(r - 29.6) < .9: return WHITE if new else MOON[1] if int(a / TAU * 48 + 100) % 4 else MOON[3]
        if abs(r - 10.5) < .7 and int(a / TAU * 24 + 100) % 2: return MOON[1]
    im = outlined_dark(paint(size, tone), veil(MOON[0], 170)); p = im.load()
    for i in range(MOONS if frame >= 3 else 0):          # stars between the moons
        a = TAU * (i + .5) / MOONS - TAU / 4; far = radius * (.8 if i % 2 else 1.14)
        if (i + frame) % 2 == 0: spark(p, size, int(mx + math.cos(a) * far), int(my + math.sin(a) * far * FLAT), (i + frame) % 4 == 0, MOON[2])
    return fade(im, gone, MOON[3], MOON[1], 12) if gone else im


def moon_dust(frame):
    """Dust of the moon: a small crescent that turns into points of light and rises."""
    side = 16; im = Image.new("RGBA", (side, side)); p = im.load(); m = side / 2
    if frame < 3:
        small = moon_blade(frame * 2 + 5, (.3, .36, .3)[frame], 16); im.alpha_composite(small)
    if frame == 0: glint(p, (side, side), m, m, 4.5, (MOON[2], MOON[5], WHITE))
    for i in range((3, 5, 6, 6, 4)[frame]):
        a = TAU * noise(i, 3) + i * 2.1; far = 2.5 + frame * 1.15 + 1.5 * noise(i, 4); x, y = int(m + math.cos(a) * far), int(m + math.sin(a) * far * .8 - frame * .7)
        if frame < 4 and i % 2 == 0: spark(p, (side, side), x, y, True, MOON[2] if frame < 3 else veil(MOON[2], 170))
        else: put(p, (side, side), x, y, MOON[3] if frame < 4 else veil(MOON[2], 170)); put(p, (side, side), x, y + 1, veil(MOON[2] if frame < 4 else MOON[1], 170))
    return im


def moon_cut(frame):
    """The cut of the crescent: a thin sickle of light that flashes and tears."""
    side = 34; m = side / 2; c, s = math.cos(-.62), math.sin(-.62); long = (9, 16, 16.5, 16.5, 16)[frame]; wide = (2.0, 2.9, 2.3, 1.7, 1.2)[frame]
    def tone(x, y):
        dx, dy = x - m, y - m; u, v = dx * c + dy * s, -dx * s + dy * c; v += 5.5 - 5.5 * (u / 16) ** 2 - 2          # bent like a sickle
        d = lens(u, v, long, wide); torn = noise(int(u * .4 + 30), frame, 7) < (0, 0, .1, .34, .56)[frame]
        if not torn and d > -1:
            if d < 0: return MOON[0] if frame < 3 else None
            if frame >= 3: return veil(MOON[2], 170) if d < .7 or frame == 4 else MOON[3]
            return (MOON[1] if v > 0 else MOON[2]) if d < .8 else MOON[3] if d < 1.5 and v > 0 else MOON[5] if d < 1.7 else WHITE
        d = lens(u, v - 4.2, long * .8, .8)          # its echo
        if d > 0 and 0 < frame < 4 and noise(int(u * .5 + 30), frame, 8) > .3: return (MOON[3], veil(MOON[2], 170), veil(MOON[1], 150))[frame - 1]
    im = paint((side, side), tone); p = im.load()
    if frame < 3: glint(p, (side, side), m - 1, m - 1, (6, 9, 5)[frame], (MOON[2], MOON[5], WHITE))
    for i in range((0, 4, 7, 7, 5)[frame]):
        a = -.62 + (i % 2) * math.pi + (noise(i, 2) - .5) * 1.5; far = 4 + frame * 2.6 + 4 * noise(i, 3); x, y = int(m + math.cos(a) * far), int(m + math.sin(a) * far - 2)
        if frame < 4: spark(p, (side, side), x, y, i % 2 == 0, MOON[2])
        else: put(p, (side, side), x, y, veil(MOON[3], 170)); put(p, (side, side), x + 1, y, veil(MOON[2], 170)); put(p, (side, side), x, y + 1, veil(MOON[2], 170))
    return im


# Headsman's Axe -------------------------------------------------------------------------------------------------------------------
HOLES = ((-.66, 2.0), (0, 2.7), (.66, 2.0))          # where the blade is pierced: angle, size
SPIKE = ((16.4, -1.5), (21, -11), (25.6, -1.5))
POINT = ((32, -2.4), (41, 0), (32, 2.4))


def axe_tone(u, v, k, c, s):
    """The axe that lies along u, its shaft from -41 to 41, its edge towards v. k: how many pixels one unit is."""
    one = 1 / k; du, dv = u - 21, v - 2; r = math.hypot(du, dv)
    if r < 24 and dv > -6:          # the blade: a broad crescent around its eye
        a = math.atan2(du, dv); wide = 1.69; q = abs(a) / wide
        if q < 1.06:
            nick = 1.1 if noise(int(a * 8 + 20), 4) < .16 else 0; edge = 20.5 - nick - r; back = r - 5 - 14 * min(1, q) ** 1.5; d = min(edge, back, (wide - abs(a)) * r + .4)
            if d > 0:
                for at, size in HOLES:
                    hole = math.hypot(du - 11.6 * math.sin(at), dv - 11.6 * math.cos(at)) - size
                    if hole < 0: return None
                    if hole < one: return BLACK[0]
                if edge < 1.0: return BLOOD[5] if nick else BLOOD[4]
                if edge < 2.2: return BLOOD[3]
                if edge < 3.4: return BLOOD[2]
                if edge < 4.4 + 1.2 * noise(int(a * 14 + 40), 6): return BLOOD[1]
                grain = noise(int(a * 12 + 40), 5)
                return BLACK[4] if back < 1.1 and lit(-math.sin(a), -math.cos(a), c, s) else BLACK[3] if back < 1.1 or grain > .68 else BLACK[1] if grain < .25 or edge < 6 else BLACK[2]
            if d > -one: return BLOOD[0] if edge <= back else BLACK[0]
            if -3.2 < edge < 0 and q < .97 and noise(int(a * 15 + 60), 9) < .62: return veil(BLOOD[2], 150) if edge > -one * 2 else veil(BLOOD[1], 110)
    d = box(u, v, 14.5, 27.5, -2.8, 6.5)          # the eye that holds the blade
    if d > -one: return BLACK[0] if d < 0 else BLACK[4] if d < 1 and (v < 0) == lit(0, -1, c, s) else BLOOD[2] if abs(u - 21) < 1.1 and abs(v - 1.5) < 2.4 else BLACK[2] if int(u) % 4 else BLACK[1]
    for shape in (SPIKE, POINT):
        d = inside(u, v, shape)
        if d > -one: return BLACK[0] if d < 0 else BLACK[3] if d < 1 else BLACK[2]
    d = 1.7 - abs(v) if -39 < u < 33 else 2.9 - math.hypot(u + 39, v)          # the shaft and its knob
    if d > -one:
        if d < 0: return BLACK[0]
        if u < -37: return BLACK[3] if d > 1.4 else BLACK[2]
        if -35 < u < -17: return (BLOOD[1] if d < 1 else BLOOD[2]) if int((u + v * .9 + 60) / 2.3) % 2 else BLOOD[0]
        return BLACK[3] if d < 1.1 and lit(0, 1 if v > 0 else -1, c, s) else BLACK[1] if d < 1.1 or int(u + 60) % 9 == 0 else BLACK[2]


def axe(direction, k=1.0, side=84, of=32):
    a = TAU * direction / of; c, s = math.cos(a), math.sin(a); m = side / 2
    def tone(x, y): dx, dy = x - m, y - m; return axe_tone((dx * c + dy * s) / k, (-dx * s + dy * c) / k, k, c, s)
    return paint((side, side), tone)


TRAIL = 64           # how far from the user the middle of the trail lies

def axe_trail(direction, side=60, of=32):
    """What the blade leaves behind: a crescent around the user, wide and hot where the blade is, torn into strands behind it."""
    a = TAU * direction / of; c, s = math.cos(a), math.sin(a); m = side / 2
    def tone(x, y):
        dx, dy = x - m, y - m; u, v = dx * c + dy * s + TRAIL, -dx * s + dy * c; far = math.hypot(u, v); at = math.atan2(v, u)
        out = (far - 46) / 37
        if not 0 < out < 1: return None
        head = .31 - .2 * (out - .5) ** 2 * 4 * .5; t = (at + .36) / (head + .36)          # 0 where it ends, 1 at the blade
        if not 0 < t < 1: return None
        band = int(far / 1.7); begin = (1 - out) ** .7 * .95 + .22 * (noise(band, 3) - .5); held = (t - begin) / (1 - begin + .01)
        if held < 0 or noise(band, int(at * 30 + 40), 8) < .1 + .3 * (1 - held) or (out < .82 and held < .8 and noise(band, 11) < .2): return None
        heat = held * .62 + out * .3 + .26 * noise(band, 5) + (.3 if t > .93 else 0)
        return BLOOD[4] if heat > 1.02 else BLOOD[3] if heat > .84 else BLOOD[2] if heat > .62 else BLOOD[1] if heat > .4 else veil(BLOOD[1], 170) if heat > .26 else veil(BLOOD[0], 150)
    return tidy(paint((side, side), tone), 3)


@functools.lru_cache(None)
def scars(count, seed):
    """Cuts across the circle: middle, angle, half length, width."""
    rng = random.Random(seed); out = []
    for i in range(count):
        a = TAU * (i + rng.uniform(-.2, .2)) / count; far = rng.uniform(.4, .66); out.append((math.cos(a) * far, math.sin(a) * far, a + math.pi / 2 + rng.uniform(-.75, .75), rng.uniform(.3, .46), rng.uniform(2.6, 3.6)))
    return out


def axe_web(frame, size=(176, 126), radius=84, seed=13):
    """The circle of judgement: a ring of notches, a chain inside it, and the scars of the cuts across both."""
    w, h = size; mx, my = w / 2, h / 2; grown, beat, gone = stage(frame, 4, 4); reach = (.42, .7, .9, 9)[frame] if frame < 4 else 9; cuts = scars(6, seed); links = 30; long = TAU * .6 * radius / links
    def tone(x, y):
        dx, dy = x - mx, (y - my) / FLAT; r = math.hypot(dx, dy); rn = r / radius
        if rn > 1.02: return None
        for i, (cx, cy, turn, half, wide) in enumerate(cuts):          # the scars lie on top
            if frame < 1 + i // 2: continue
            ex, ey = dx - cx * radius, dy - cy * radius; u = ex * math.cos(turn) + ey * math.sin(turn); v = -ex * math.sin(turn) + ey * math.cos(turn); d = lens(u, v + 1.2 * math.sin(u / 7 + i), half * radius, wide)
            if d > -1.1:
                fresh = frame == 1 + i // 2; hot = beat >= 0 and (i - beat) % 4 == 0
                if d < 0: return BLOOD[0]
                if fresh: return WHITE if d > .8 else BLOOD[4]
                return (BLOOD[3] if hot else BLOOD[2]) if d < .9 else (BLOOD[5] if d > 1.9 else BLOOD[4]) if hot else BLOOD[1] if d < 1.7 else BLACK[0]
        if rn > reach: return None
        a = math.atan2(dy, dx); new = frame < 4 and rn > reach - .15
        if abs(rn - .6) * radius < 4.2:          # the chain
            t = (a / TAU * links) % 1 * long; v = (rn - .6) * radius; ring = math.hypot((t - long * .36) / (long * .36), v / 2.9)
            glow = beat >= 0 and (int(a / TAU * links + links) - beat * 2) % 8 < 2
            if abs(v) < 1.15 and t > long * .56: return WHITE if new else BLACK[0] if abs(v) > .55 or t > long - .7 else BLOOD[3] if glow else BLACK[3]
            if .5 < ring < 1.28: return WHITE if new else BLACK[0] if ring > 1 or ring < .58 else BLOOD[3] if glow else BLACK[3] if v < 0 else BLACK[2]
            return None
        tick = a / TAU * 48; j = round(tick); across = abs(tick - j) * TAU / 48 * r; lights = beat >= 0 and (j - beat) % 4 == 0
        if abs(rn - .94) * radius < 1.3: return WHITE if new else BLOOD[3] if lights and across < 2 else BLOOD[2] if abs(rn - .94) * radius < .6 else BLOOD[1]
        if abs(rn - .8) * radius < .75: return WHITE if new else BLOOD[1] if int(tick * 2 + 200) % 5 else None
        if .8 < rn < .94 and across < (1.0 if j % 4 == 0 else .55) and (j % 2 == 0 or rn > .87): return WHITE if new else BLOOD[4] if lights else BLOOD[2] if j % 4 == 0 else BLOOD[1]
        if abs(rn - .36) * radius < .7 and int(tick + 200) % 3: return BLOOD[1]          # the inner ring, a dashed line
        if .36 < rn < .44 and across < .6 and j % 6 == 0: return BLOOD[2]
    im = outlined_dark(paint(size, tone), veil(BLOOD[0], 170)); p = im.load()
    for i in range(18 if 4 <= frame < 8 else 0):          # embers rise from the scars
        cx, cy, turn, half, _ = cuts[i % 6]; u = (noise(i, 3) - .5) * 2 * half * radius * .8; x, y = int(mx + cx * radius + math.cos(turn) * u), int(my + (cy * radius + math.sin(turn) * u) * FLAT) - 2 - (frame + i) % 4 * 2
        if (i + frame) % 3 == 0: put(p, size, x, y, BLOOD[4], True); put(p, size, x, y + 1, BLOOD[3], True); put(p, size, x, y + 2, veil(BLOOD[2], 170))
    return fade(im, gone, BLOOD[3], BLOOD[1], 14) if gone else im


def outlined_dark(im, colour, of=None):
    """A dark edge around what is bright, so that it does not vanish on sand and snow. `of`: only around these colours."""
    w, h = im.size; a = im.load(); out = im.copy(); b = out.load()
    for y in range(h):
        for x in range(w):
            if a[x, y][3]: continue
            for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                if 0 <= x + i < w and 0 <= y + j < h and a[x + i, y + j][3] == 255 and (of is None or a[x + i, y + j] in of): b[x, y] = colour; break
    return out


def axe_hit(frame):
    """The blow of the axe: a deep red cut, black splinters fly off both sides."""
    side = 40; m = side / 2; c, s = math.cos(.7), math.sin(.7); long = (8, 18.5, 19, 19, 0)[frame]; wide = (2.6, 4.2, 3.0, 1.8, 0)[frame]
    def tone(x, y):
        dx, dy = x - m, y - m; u, v = dx * c + dy * s, -dx * s + dy * c; d = lens(u, v, long, wide) if long else -9
        if d < -1 or noise(int(u * .7 + 30), frame, 7) < (0, 0, .1, .42, 1)[frame]: return None
        if d < 0: return BLOOD[0]
        if frame == 3: return BLOOD[1] if d < .9 else BLOOD[2]
        return BLOOD[2] if d < .9 else BLOOD[3] if d < 1.7 else BLOOD[4] if d < 2.5 or frame == 2 else WHITE
    im = paint((side, side), tone); p = im.load()
    if frame < 2: glint(p, (side, side), m, m, (7, 10)[frame], (BLOOD[2], BLOOD[4], WHITE), 2.4)
    for i in range((0, 6, 8, 8, 6)[frame]):          # splinters of black steel
        way = 1 if i % 2 else -1; along = (noise(i, 2) - .5) * 26; out = (frame * 3.6 + 2 * noise(i, 3)) * way; x, y = m + c * along - s * out, m + s * along + c * out + frame * frame * .25
        size = 2.6 - frame * .3 + noise(i, 4); turn = i * 1.3 + frame * .8; shape = [(x + math.cos(turn + t) * size * f, y + math.sin(turn + t) * size * f) for t, f in ((0, 1.3), (2.2, .8), (4.1, .9))]
        for py in range(int(y - 4), int(y + 5)):
            for px in range(int(x - 4), int(x + 5)):
                d = inside(px + .5, py + .5, shape)
                if d > -.7: put(p, (side, side), px, py, BLACK[0] if d < 0 else BLOOD[3] if frame == 1 else BLACK[3] if d < .7 else BLACK[2], True)
    for i in range((0, 0, 5, 7, 7)[frame]):          # embers
        a = TAU * noise(i, 5) + i; far = 5 + frame * 2.4 + 3 * noise(i, 6); x, y = int(m + math.cos(a) * far), int(m + math.sin(a) * far) - frame
        put(p, (side, side), x, y, BLOOD[4] if frame < 4 else BLOOD[3]); put(p, (side, side), x, y + 1, BLOOD[2]); put(p, (side, side), x + 1, y + 1, veil(BLOOD[1], 170))
    return im


# Harpoon --------------------------------------------------------------------------------------------------------------------------
HEAD = ((19.5, 0), (11.5, -3.8), (5.5, -7), (9, -1.5), (9, 1.5), (5.5, 7), (11.5, 3.8))
BARBS = (((4.5, -1), (-1.5, -4.6), (1, -1)), ((4.5, 1), (-1.5, 4.6), (1, 1)))


def harpoon_tone(u, v, k, c, s):
    """The harpoon that flies along u, water winds around its shaft and streams off behind it."""
    one = 1 / k; d = inside(u, v, HEAD)
    if d > -one: return STEEL[0] if d < 0 else STEEL[4] if abs(v) < .65 and u > 9 else STEEL[3] if lit(0, 1 if v > 0 else -1, c, s) else STEEL[1] if d < 1 else STEEL[2]
    if -17 < u < 9 and abs(v) > 1.2:          # water streams along both sides of the shaft
        side = v > 0; fat = .55 + .6 * clamp((u + 17) / 9); d = fat - abs(abs(v) - 2.7 - .75 * math.sin(u * .75 + side * 2.2) - .8 * clamp((u - 4) / 5))
        if d > -one and noise(int(u * .45 + 30), side, 5) > .14: return SEA[1] if d < 0 else SEA[4] if d > .5 and math.sin(u * .75 + side * 2.2) > .55 else SEA[3] if d > .3 else SEA[2]
    for shape in BARBS:
        d = inside(u, v, shape)
        if d > -one: return STEEL[0] if d < 0 else STEEL[3] if lit(0, 1 if v > 0 else -1, c, s) else STEEL[2]
    d = 1.25 - abs(v) if -15 < u < 10 else -9          # the shaft
    if d > -one: return STEEL[0] if d < 0 else STEEL[4] if int(u + 40) % 7 == 0 else STEEL[3] if lit(0, 1 if v > 0 else -1, c, s) else STEEL[1]
    ring = abs(math.hypot(u + 16.6, v) - 2.1)          # the eye for the chain
    if ring < 1 + one: return STEEL[0] if ring > 1 else STEEL[3] if ring < .5 else STEEL[2]
    if 2 < u < 18.5 and abs(abs(v) - (2.8 + (19.5 - u) * .5)) < 1.0 and abs(v) > 2 and noise(int(u * .5 + 30), v > 0, 4) < .72:          # the water its point throws aside
        return (SEA[3] if abs(abs(v) - (2.8 + (19.5 - u) * .5)) < .5 else SEA[2]) if u > 11 else veil(SEA[2], 170) if u > 6 else veil(SEA[1], 150)
    if -19.5 < u < -8 and abs(v) < 2.2 + (-8 - u) * .36:          # spray behind it
        streak = noise(int(v * 1.4 + 20), 6); begin = -9 - 5 * streak
        if u < begin and noise(int(v * 1.4 + 20), int(u * .6 + 40), 7) < .58: return veil(SEA[2], 170) if u > begin - 4 else veil(SEA[1], 150)


def harpoon(direction, k=1.0, side=40, of=32):
    a = TAU * direction / of; c, s = math.cos(a), math.sin(a); m = side / 2
    def tone(x, y): dx, dy = x - m, y - m; return harpoon_tone((dx * c + dy * s) / k, (-dx * s + dy * c) / k, k, c, s)
    return tidy(paint((side, side), tone), 2)


def link(direction, every, tones, thick, water=None, of=16, side=14):
    """One piece of a chain that joins with the next one after `every` pixels: a link seen from above and one seen from its side."""
    a = TAU * direction / of; c, s = math.cos(a), math.sin(a); m = side / 2; long = every * .4; reach = every / 2 + 2
    def tone(x, y):
        dx, dy = x - m, y - m; u, v = dx * c + dy * s, -dx * s + dy * c
        if abs(u) > reach: return None
        t = (u + every / 2) % every - every / 2; ring = math.hypot((t + every * .25) / long, v / (thick * 2.45))
        bar = water or tones; wide = thick + .5 if water else thick * .72
        if abs(v) < wide + 1 and (t > every * .1 or t < -every * .46): return bar[0] if abs(v) > wide or abs((t - every * .32 + every) % every - every * .5) > every * .5 - 1 + 9 * (thick < 1) else bar[4] if v < 0 and lit(0, -1, c, s) or v > 0 and lit(0, 1, c, s) else bar[2]
        hole = 1 - thick / (thick * 2.45) * 1.05
        if hole - .12 < ring < 1.3: return tones[0] if ring > 1 or ring < hole else tones[3] if lit(t + every * .25, v, c, s) else tones[1 if thick > 1 else 2]
    return paint((side, side), tone)


def harpoon_web(frame, size=(110, 80), radius=53, seed=6):
    """Rings that run out over the water and a compass rose of steel in their middle."""
    w, h = size; mx, my = w / 2, h / 2; grown, beat, gone = stage(frame, 4, 4); reach = (.3, .56, .82, 9)[frame] if frame < 4 else 9; shift = max(beat, 0) / 4; rose = (.5, .8, 1, 1)[frame] if frame < 4 else 1
    def tone(x, y):
        dx, dy = x - mx, (y - my) / FLAT; r = math.hypot(dx, dy); rn = r / radius
        if rn > 1.03: return None
        a = math.atan2(dy, dx); pick = round((a + TAU / 4) / (TAU / 8))
        for j in (pick + pick % 2, pick, pick + 1, pick - 1) if r > 3.2 else ():          # the long points lie on top
            ja = TAU * j / 8 - TAU / 4; t = dx * math.cos(ja) + dy * math.sin(ja); n = -dx * math.sin(ja) + dy * math.cos(ja); long = radius * (.66 if j % 2 == 0 else .4) * rose; base = 5.4 if j % 2 == 0 else 4.2
            if not 2 < t < long: continue
            half = base * (t / 7.5 if t < 7.5 else (long - t) / (long - 7.5)) ; d = half - abs(n)
            if d > -1:
                glow = beat >= 0 and (j - beat * 2) % 8 == 0
                return STEEL[0] if d < 0 else STEEL[4] if abs(n) < .5 or glow and n > 0 else (STEEL[3] if n > 0 else STEEL[1]) if j % 2 == 0 else (STEEL[2] if n > 0 else STEEL[1])
        if rn > reach: return None
        new = frame < 4 and rn > reach - .16
        if abs(r - 23.5) < .7 or (21 < r < 23.5 and abs((a / TAU * 32) % 1 - .5) > .38): return WHITE if new else STEEL[1]          # the ring of degrees
        for i in range(4):          # ripples
            at = .32 + (i + shift) * .185; thick = 2.1 * (1 - ((at - .32) / .74) ** 2) * clamp((.68 - around(a + i * 1.7, 7, seed + i)) * 4) * clamp((at - .3) * 12); d = abs(rn - at) * radius
            if thick > .35 and d < thick + 1: return veil(SEA[0], 170) if d > thick else SEA[4] if new or d < thick * .3 and thick > 1.3 else SEA[3] if d < thick * .6 else SEA[2] if dy < 0 else SEA[1]
    im = paint(size, tone); p = im.load()
    if frame >= 2: spark(p, size, int(mx), int(my - radius * .66 * FLAT) - 1, frame % 2 == 0, SEA[3])          # north
    for i in range(10 if 3 <= frame < 8 else 0):
        a = TAU * noise(i, 4) + i; far = radius * (.5 + .45 * noise(i, 5, frame % 4 // 2))
        if (i + frame) % 3 == 0: spark(p, size, int(mx + math.cos(a) * far), int(my + math.sin(a) * far * FLAT) - 2, False, SEA[3])
    return fade(im, gone, SEA[3], SEA[1], 16) if gone else tidy(im)


def harpoon_hit(frame):
    """It strikes: a star of steel and a crown of water that flies apart."""
    side = 36; m = side / 2; ring = (4.5, 9, 12.5, 15, 16.5)[frame]; thick = (1.6, 2.4, 1.9, 1.3, .9)[frame]
    def tone(x, y):
        dx, dy = x - m, y - m; r = math.hypot(dx, dy); a = math.atan2(dy, dx); th = thick * clamp((.72 - frame * .07 - around(a, 9, 3 + frame // 2)) * 5); d = abs(r - ring)
        if th > .4 and d < th + 1: return (veil(SEA[0], 170) if frame < 3 else None) if d > th else veil(SEA[2], 170) if frame == 4 else SEA[4] if d < th * .35 and frame < 2 else SEA[3] if d < th * .6 else SEA[2] if dy < 0 else SEA[1]
    im = paint((side, side), tone); p = im.load()
    for i in range((0, 8, 10, 10, 8)[frame]):          # drops
        a = TAU * (i + noise(i, 2)) / 10; far = ring + 2 + 2.5 * noise(i, 3); x, y = int(m + math.cos(a) * far), int(m + math.sin(a) * far + frame * frame * .2)
        put(p, (side, side), x, y, SEA[4] if frame < 3 else SEA[3], True); put(p, (side, side), x, y + 1, SEA[2] if frame < 4 else veil(SEA[2], 170), True); put(p, (side, side), x - 1, y + 1, veil(SEA[1], 170)); put(p, (side, side), x, y + 2, veil(SEA[0], 170))
    if frame < 3: glint(p, (side, side), m, m, (8, 12, 7)[frame], (STEEL[1], STEEL[3], WHITE), 2.6)
    return im


# Wrecking Ball --------------------------------------------------------------------------------------------------------------------
def unit(v): n = math.sqrt(sum(c * c for c in v)); return tuple(c / n for c in v)
def cross(a, b): return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
AXIS = unit((1, .5, .3)); EAST = unit(cross(AXIS, (0, 0, 1))); NORTH = cross(AXIS, EAST)          # it rolls around AXIS
SUN = unit((-.55, -.68, .48))
DARK = ramp("0c0c12 1e2029 343846 525a6e 8890a6 d0d8e4")
DEEP = (22, 14, 12, 255)
# On its surface, the same in each quarter turn: angle around the axis, height along it (and size).
DENTS = ((.4, .34, .23), (1.17, -.34, .21), (.78, .02, .16), (.35, -.72, .15), (1.2, .74, .15))
STUDS = tuple((TAU / 8 + q * TAU / 4, up) for q in range(4) for up in (-.5, .5))
SCRAPES = ((.2, .12, .7), (-.16, .95, 1.5), (.6, .9, 1.4), (-.56, .2, .62))          # height, from and to around the axis


def wrecking_ball(frame, k=1.0, side=56, dust=True):
    """A ball of black iron, dented so deep that the rock inside shows, with blunt studs and scrapes that still glow. Two straps cross at
    its poles and everything on it repeats in each quarter, so a quarter turn brings back the same picture: eight steps of it."""
    size = (side, side); m = side / 2; base = 19 * k; turn = frame / 8 * TAU / 4; im = Image.new("RGBA", size); p = im.load()
    for i in range(6 if dust else 0):          # the dust it tears off
        age = (frame + i * 3) % 8; a = .35 + i * .5
        if age < 6: puff(p, size, m + math.cos(a) * (base - 2 + age * 1.0), m + math.sin(a) * (base - 2 + age * 1.0) * .9 + 2 - age * .5, 2.6 + age * .45, veil(DUST, 170) if age < 3 else veil(DUST, 110), i * 8 + age, age > 3)
    def tone(x, y):
        dx, dy = x - m, y - m; far = math.hypot(dx, dy); a = math.atan2(dy, dx); edge = base + 1.1 * k * (loopy(a / TAU * 11, frame * .5, 3, 11, 4) - .5) * 2; warm = dx * .55 + dy * .7 > base * .3
        if far > edge: return (EMBER[0] if warm else DARK[0]) if far < edge + 1 else veil(EMBER[1], 150) if warm and far < edge + 2.1 and noise(int(a * 9 + 30), frame % 2, 3) < .7 else None
        nx, ny = dx / edge, dy / edge; nz = math.sqrt(max(0, 1 - nx * nx - ny * ny)); high = nx * AXIS[0] + ny * AXIS[1] + nz * AXIS[2]; flat = math.sqrt(max(0, 1 - high * high))
        around_ = (math.atan2(nx * NORTH[0] + ny * NORTH[1] + nz * NORTH[2], nx * EAST[0] + ny * EAST[1] + nz * EAST[2]) - turn) % (TAU / 4)
        sun = nx * SUN[0] + ny * SUN[1] + nz * SUN[2]; shade = (sun > .72) + (sun > .4) - (sun < .08) - (sun < -.25)
        if warm and far > edge - 1.5 * k: return EMBER[2] if far > edge - .8 * k and sun < -.4 else EMBER[1]
        tx, ty = around_ / (TAU / 4) * 5, high * 4 + 10; rough = loopy(tx * 2.5, ty * 2.5, 22, 0, 0)
        for at, up, big in DENTS:          # the rock shows through
            d = math.hypot((around_ - at) * flat, high - up) / big
            if d < 1: return DARK[0] if d > .86 else ROCK[max(1, min(5, 3 + shade - (d > .6) + (rough > .62) - (rough < .3)))]
        for up, begin, end in SCRAPES:
            d = abs(high - up - .03 * math.sin(around_ * 9))
            if d < .05 and begin < around_ < end and noise(int(around_ * 14), int(up * 10), 4) < .8: return (EMBER[3] if d < .02 else EMBER[2] if d < .035 else EMBER[0]) if sun < .75 else EMBER[3]
        band = flat * min(math.sin(around_), math.cos(around_))
        if band < .16 or abs(high) > .93:          # the straps
            if band < .075 and min(abs(abs(high) - .26), abs(abs(high) - .68)) < .075: return DARK[5] if sun > .1 else DARK[3]          # rivets
            if .125 < band < .16 and abs(high) <= .93 or .93 < abs(high) < .95: return DARK[0]
            return DARK[max(1, min(5, 3 + shade))]
        level = 2 + shade + (rough > .66) - (rough < .26) - 2 * (abs(loopy(tx, ty, 21, 5, 0) - .5) < .025)
        return DARK[5] if sun > .93 else DARK[max(1, min(4, level))]
    paint(size, tone, im); studs = []
    for at, up in STUDS:
        flat = math.sqrt(1 - up * up); c, s = math.cos(at + turn) * flat, math.sin(at + turn) * flat; n = tuple(up * AXIS[i] + c * EAST[i] + s * NORTH[i] for i in range(3))
        if n[2] > .02: studs.append(n)
    for nx, ny, nz in sorted(studs, key=lambda n: n[2]):          # blunt studs, those at its rim stand out of it
        cx, cy = m + nx * base * 1.05, m + ny * base * 1.05; r = 3.3 * k * (.8 + .2 * nz)
        for py in range(int(cy - r - 1), int(cy + r + 2)):
            for px in range(int(cx - r - 1), int(cx + r + 2)):
                dx, dy = px + .5 - cx, py + .5 - cy; d = math.hypot(dx, dy)
                if d < r + 1: lit_ = (dx * -.6 + dy * -.8) / r; put(p, size, px, py, DARK[0] if d > r else DARK[5] if lit_ > .45 else DARK[4] if d < r * .5 or lit_ > .1 else DARK[3] if lit_ > -.35 else DARK[1], True)
    for i in range(3 if dust else 0):          # crumbs
        age = (frame + i * 3 + 1) % 8; a = 1.0 + i * .9
        if age < 5:
            x, y = int(m + math.cos(a) * (base + 2 + age * 1.3)), int(m + math.sin(a) * (base + 2 + age * 1.3) + age * age * .2 - 1)
            put(p, size, x, y, ROCK[4], True); put(p, size, x + 1, y, ROCK[3], True); put(p, size, x, y + 1, ROCK[2], True); put(p, size, x + 1, y + 1, ROCK[0], True)
    return im


TURNS = 2.0          # the furrow winds this often around the middle
BEGIN, END = .09, .8

def spiral(t, radius, off=0.0):
    """Where the furrow is after the part t of its way, clockwise on the screen from the middle outwards. `off`: pixels further out."""
    a = -TAU / 4 + t * TURNS * TAU; r = (BEGIN + (END - BEGIN) * t) * radius + off; return math.cos(a) * r, math.sin(a) * r * FLAT


def furrow(t, seed): return (2.4 + 3.0 * min(1, t * 2.2)) * (.75 + .5 * soft(t * 38, 0, seed)) * clamp((1.03 - t) * 14) * clamp(t * 30 + .3)


@functools.lru_cache(None)
def ploughed(size, radius, seed):
    """The furrow the ball has ploughed: for every pixel how far it lies from the middle line of the trench (outwards above 0), how far
    along it and how wide the trench is there. And what lies along it: slabs, rubble, embers, cracks."""
    w, h = size; mx, my = w / 2, h / 2; side = [99.0] * (w * h); along = [-1.0] * (w * h); wide = [0.0] * (w * h); rng = random.Random(seed)
    for y in range(h):
        for x in range(w):
            dx, dy = x + .5 - mx, (y + .5 - my) / FLAT; r = math.hypot(dx, dy) / radius; a = (math.atan2(dy, dx) + TAU / 4) % TAU; i = y * w + x
            for n in range(3):
                t = (a / TAU + n) / TURNS
                if t > 1.04: break
                s = (r - BEGIN - (END - BEGIN) * t) * radius
                if abs(s) < abs(side[i]): side[i] = s; along[i] = t; wide[i] = furrow(t, seed) + 1.6 * soft(x / 3, y / 3, seed + 1) - .8
    slabs, rubble, embers, cracks = [], [], [], []; t = .05
    while t < .99:
        r = (BEGIN + (END - BEGIN) * t) * radius; t += rng.uniform(7, 15) / (r * TURNS * TAU); heavy = rng.random() < .45
        if t < .99 and rng.random() < .88: x, y = spiral(t, radius, furrow(t, seed) + rng.uniform(2.5, 5) + 2 * heavy); slabs.append((mx + x, my + y, (rng.uniform(8, 12.5) if heavy else rng.uniform(4, 7)) * (.7 + .4 * t), (rng.uniform(6.5, 10.5) if heavy else rng.uniform(3.5, 6)) * (.65 + .45 * t), rng.uniform(-3, 3), t, len(slabs)))
        if rng.random() < .5: x, y = spiral(t, radius, rng.uniform(-.5, .5) * furrow(t, seed)); rubble.append((mx + x, my + y, rng.uniform(1.2, 2.3), t))
        if rng.random() < .3: x, y = spiral(t, radius, -furrow(t, seed) - rng.uniform(1.5, 3)); rubble.append((mx + x, my + y, rng.uniform(1.3, 2.2), t))
        for _ in range(2): q = t + rng.uniform(-.01, .01); x, y = spiral(q, radius, rng.uniform(-.55, .55) * furrow(q, seed)); embers.append((int(mx + x), int(my + y), q))
        if rng.random() < .45:          # a short crack that runs away from the trench
            out = rng.random() < .7; x, y = spiral(t, radius, (furrow(t, seed) + .5) * (1 if out else -1)); a = -TAU / 4 + t * TURNS * TAU + (0 if out else math.pi) + rng.uniform(-.7, .7); line = []
            for _ in range(rng.randrange(5, 12) if out else rng.randrange(3, 7)): a += rng.uniform(-.6, .6); x += math.cos(a); y += math.sin(a) * FLAT; line.append((int(mx + x), int(my + y)))
            cracks.append((line, t))
    return side, along, wide, slabs, rubble, embers, cracks


def stone(p, size, x, y, big, seed):
    """A piece of rubble: light from above, its shadow below."""
    for py in range(int(y - big - 1), int(y + big + 2)):
        for px in range(int(x - big - 1), int(x + big + 2)):
            dx, dy = px + .5 - x, (py + .5 - y) * 1.25; d = math.hypot(dx, dy) / (big * (.7 + .5 * around(math.atan2(dy, dx), 5, seed)))
            if d < 1.25: put(p, size, px, py, ROCK[0] if d > 1 else ROCK[5] if dy < -big * .3 and dx < big * .2 else ROCK[4] if dy < 0 and dx < big * .5 else ROCK[3] if dx < 0 else ROCK[2] if dy < big * .5 else ROCK[1], True)


def slab(p, size, x, y, wide, high, lean, seed):
    """A slab of broken ground that stands up: its upper edge catches the light, its foot is dark."""
    if high < 1.6: return
    shape = [(x - wide / 2, y), (x - wide / 2 + lean + wide * .1, y - high * (.7 + .3 * noise(seed, 1))), (x + lean * 1.2 + wide * .2 * (noise(seed, 2) - .5), y - high), (x + wide / 2 + lean, y - high * (.5 + .35 * noise(seed, 3))), (x + wide / 2, y)]
    for py in range(int(y - high - 2), int(y + 2)):
        for px in range(int(x - wide / 2 - 4), int(x + wide / 2 + 5)):
            d = inside(px + .5, py + .5, shape)
            if d > -1: put(p, size, px, py, ROCK[0] if d < 0 or py + .5 > y - .9 else ROCK[1] if py + .5 > y - 2 else ROCK[5] if inside(px + .5, py - .8, shape) < 0 else ROCK[2] if noise(px // 2, py // 2, seed) < .16 else ROCK[4] if px + .5 < x + lean * .7 else ROCK[3], True)


def wreck_web(frame, size=(176, 126), radius=85, seed=7):
    """The furrow the ball ploughs: a trench that winds out of the middle, clockwise, with slabs of ground thrown up along its outer edge.
    Frames 0-5 it opens behind a glowing front, 6 it lies there, 7-8 it crumbles away. Plays once."""
    w, h = size; side, along, wide, slabs, rubble, embers, cracks = ploughed(size, radius, seed); im = Image.new("RGBA", size); p = im.load()
    reach = (.13, .29, .46, .63, .81, 1.05)[frame] if frame < 6 else 2; gone = max(0, frame - 6); narrow = (1, .62, .34)[gone]; inside_ = [False] * (w * h)
    for y in range(h):
        for x in range(w):
            i = y * w + x; t = along[i]
            if not 0 <= t <= reach or (gone == 2 and soft(x / 8, y / 6, 5) < .5): continue
            half = wide[i] * narrow * clamp((reach - t) * 40 + .5); deep = 1 - abs(side[i]) / half if half > .4 else -1
            if deep < 0: continue
            inside_[i] = True; hot = frame < 6 and t > reach - .07; cooling = frame < 6 and t > reach - .2
            p[x, y] = (WHITE if deep > .6 else EMBER[3] if deep > .32 else EMBER[2]) if hot else EMBER[1] if cooling and deep > .5 and noise(x // 2, y // 2, 3) < .5 else DEEP if deep > .42 else ROCK[0] if deep > .16 else ROCK[1]
    for y in range(2, h):          # the far wall of the trench is seen from the front
        for x in range(w):
            i = y * w + x
            if inside_[i] and p[x, y] in (DEEP, ROCK[0]) and not (inside_[i - w] and inside_[i - 2 * w]) and side[i] and wide[i] > 3.5: p[x, y] = ROCK[2] if inside_[i - w] else ROCK[1]
    for line, t in cracks:
        for n, (x, y) in enumerate(line if t < reach - .03 and gone < 2 else ()): put(p, size, x, y, ROCK[0] if n < len(line) - 2 else ROCK[1])
    for i, (x, y, big, t) in enumerate(rubble):
        if t < reach - .02 and (gone < 2 or i % 2): stone(p, size, x, y - (3 if frame < 6 and t > reach - .1 else 0), big * (1, .9, .75)[gone], i)
    for n, (x, y, t) in enumerate(embers if gone < 2 else ()):          # embers in the trench
        if t > reach - .03 or not inside_[y * w + x] or (n + frame) % 3 == 0 and frame < 6 or gone and n % 2: continue
        put(p, size, x, y, EMBER[3] if (n + frame) % 2 and not gone else EMBER[2], True); put(p, size, x + 1, y, EMBER[1] if not gone else EMBER[0], True); put(p, size, x, y + 1, EMBER[0], True)
    for x, y, broad, high, lean, t, n in sorted(slabs, key=lambda s: s[1]):
        if t < reach - .01 and (gone < 2 or n % 3 == 0): up = clamp((reach - t) / .09) if frame < 6 else 1; slab(p, size, x, y - (2 if up < 1 else 0), broad * (1, .9, .7)[gone], high * up * (1, .62, .4)[gone], lean, n)
    for i in range(5 if frame < 6 else 4 if gone else 0):          # dust where it breaks open, and where it falls in
        t = min(1, reach) - .02 - i * .025 if frame < 6 else noise(i, frame, 6); x, y = spiral(t, radius, furrow(t, seed) * (noise(i, frame, 2) - .3) * 2.4)
        if 8 < w / 2 + x < w - 8 and 8 < h / 2 + y - 3 < h - 8: puff(p, size, w / 2 + x, h / 2 + y - 3 - i, 3.2 + 1.2 * noise(i, 3) + i * .5, veil(DUST, 170) if i < 3 and not gone else veil(DUST, 110), i + frame * 5, i > 2 or gone > 0)
    return tidy(im, 3)


def wreck_hit(frame):
    """It hits: a flash, a burst of dust and heavy lumps of rock that fly up and fall."""
    size = (48, 42); w, h = size; mx, my = w / 2, h / 2 + 8; im = Image.new("RGBA", size); p = im.load()
    for i in range((3, 7, 8, 8, 7, 5)[frame]):          # dust bursts out and rises
        a = -math.pi * (i + .5 + .4 * noise(i, 6)) / 8 if i < 8 else 0; fast = 3.2 + 2 * noise(i, 7); far = fast * (frame + .6) * (1 - frame * .07); big = (3, 4.6, 5.6, 6, 5.6, 4.6)[frame] * (.7 + .5 * noise(i, 8))
        x, y = mx + math.cos(a) * far * 1.25, my + math.sin(a) * far * .8 - frame * .8
        if big + 1 < x < w - big - 1 and big < y < h - big * .8: puff(p, size, x, y, big, veil(DUST, 170) if frame < 4 else veil(DUST, 110), i + 20 + frame // 2 * 7, frame >= 4 and i % 2 == 0)
    for i in range(0, 0 if frame == 5 else 9, 2):          # the ground that breaks under it
        x = mx + (i - 4) * 3.4 + 2 * noise(i, 1); long = (3, 7, 8, 7, 4, 0)[frame] * (.6 + .6 * noise(i, 2)) * (1 - abs(i - 4) / 7)
        for q in range(int(long)): put(p, size, int(x + q * (1 if i > 4 else -1) * .8), int(my + 3 - q * .5 + (i % 2)), ROCK[0] if q < long - 1 else ROCK[1], True)
    for i in range(0 if frame == 0 else 7):          # lumps of rock, three of them heavy
        a = -math.pi / 2 + (i - 3) * .36 + (noise(i, 2) - .5) * .25; fast = (4.6, 6.4, 5.4, 6.8, 5, 6.6, 4.4)[i]; big = (4.6, 2.2, 3.8, 1.9, 4.2, 2.3, 2.0)[i] * (1 - frame * .06)
        x = mx + math.cos(a) * fast * frame * 1.25; y = my - 4 + math.sin(a) * fast * frame * 1.25 + frame * frame * 1.25
        if big + 1 < x < w - big - 1 and big + 1 < y < h - 2 and (frame < 5 or i % 2 == 0): stone(p, size, x, y, big, i * 3 + frame // 2)
    if frame < 3: glint(p, size, mx, my - 3, (9, 13, 6)[frame], (EMBER[1], EMBER[3], WHITE), 2.2)
    return tidy(im, 2)


def pictures():
    """name: (cells, directions, pictures per second, loops, varied)"""
    return {
        "moon_blade": ([moon_blade(i) for i in range(8)], 1, 18, True), "moon_web": ([moon_web(i) for i in range(10)], 1, 12), "moon_dust": ([moon_dust(i) for i in range(5)], 1, 11), "moon_cut": ([moon_cut(i) for i in range(5)], 1, 17),
        "axe": ([axe(d) for d in range(32)], 32, 1), "axe_trail": ([axe_trail(d) for d in range(32)], 32, 1), "axe_web": ([axe_web(i) for i in range(10)], 1, 12), "axe_hit": ([axe_hit(i) for i in range(5)], 1, 16),
        "harpoon": ([harpoon(d) for d in range(32)], 32, 1), "harpoon_chain": ([link(d, 9, STEEL, .9, SEA) for d in range(16)], 16, 1), "harpoon_web": ([harpoon_web(i) for i in range(10)], 1, 12), "harpoon_hit": ([harpoon_hit(i) for i in range(5)], 1, 15),
        "wrecking_ball": ([wrecking_ball(i) for i in range(8)], 1, 12, True), "ball_chain": ([link(d, 10, IRON, 1.1) for d in range(16)], 16, 1), "wreck_web": ([wreck_web(i) for i in range(9)], 1, 11), "wreck_hit": ([wreck_hit(i) for i in range(6)], 1, 14),
    }


def cropped(im): return im.crop(im.getbbox())
def solid(im): return im.point([*range(256)] * 3 + [255 if a else 0 for a in range(256)])


def icons():
    """For cards and lists, at most 48 pixels wide and high."""
    ball = Image.new("RGBA", (48, 48)); ball.alpha_composite(cropped(wrecking_ball(0, .76, 48, False)), (15, 15))
    for i in range(3): ball.alpha_composite(link(10, 10, IRON, 1.1), (11 - round(i * 7.07) + 3, 11 - round(i * 7.07) + 3))
    return {"FAIRY+STEEL": cropped(solid(moon_blade(7))), "DARK+STEEL": cropped(solid(axe(27, .58, 50))), "STEEL+WATER": cropped(solid(harpoon(28, 1.15, 48))), "NORMAL+ROCK": cropped(solid(ball))}
