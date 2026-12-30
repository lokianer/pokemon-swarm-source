"""More pictures of fused attacks for fusion_art.py: the ghost ship, the dance of death and the dragon emperor.

All of them are drawn by this file, nothing comes from the games. Veins on the ground grow like the roots of the world tree, sails and
mist are noise that is cut off at certain values, cloth and bones are strands that get thin towards their ends. What turns with its
direction is drawn as turned shapes, not as turned pixels."""
import functools, math, pathlib, random, sys
from PIL import Image

sys.dont_write_bytecode = True
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from fusion_art import Drawing, lerp, noise, outlined, polar, ramp, smooth
from fusion_art_tree import Field, Wood, colonise, put, relaxed, spark, tidy

TAU = math.tau
NONE = (0, 0, 0, 0)
WHITE = (255, 255, 255, 255)
FLAT = .72           # the ground is seen from above at an angle: this much as high as wide


def veil(colour, alpha): return colour[:3] + (alpha,)
def soft(x, y, seed=0):
    """Noise without steps, between 0 and 1."""
    i, j = math.floor(x), math.floor(y); u, v = x - i, y - j; u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v)
    return lerp(lerp(noise(i, j, seed), noise(i + 1, j, seed), u), lerp(noise(i, j + 1, seed), noise(i + 1, j + 1, seed), u), v)


def stroke(f, points, radii, z=0.0, strand=0, bend=10):
    """A strand along a soft line, `radii` from its beginning to its end. Field.t runs from 0 to 100 along it."""
    line = smooth(points, bend) if len(points) > 2 else [points[0], points[-1]]; last = None; n = len(line) - 1
    for i, at in enumerate(line):
        u = i / n; q = u * (len(radii) - 1); k = min(int(q), len(radii) - 2); r = lerp(radii[k], radii[k + 1], q - k)
        if last: f.line(last[0], at, last[1], r, last[2], u * 100, z, strand, fine=.4)
        last = (at, r, u * 100)


def glaze(p, f, tones, tip=()):
    """Colours what the field holds. tones[strand]: line, shade, body, light, core. The side the light falls on shines, thick strands
    have a core. `tip`: the strands whose ends glow."""
    w, h = f.w, f.h
    for y in range(h):
        for x in range(w):
            i = y * w + x; d = f.d[i]
            if d > 1 or f.id[i] not in tones: continue
            line, shade, body, light, core = tones[f.id[i]]; rr = f.r[i]; inside = d + rr
            lit = f.d[max(0, i - w - 1)] > 0 or f.d[max(0, i - w)] > .4; dark = f.d[min(w * h - 1, i + w + 1)] > 0 and rr > 1.5
            c = line if d > 0 else core if inside <= rr - 1.7 and not dark else light if lit else shade if dark else body
            if d <= 0 and f.id[i] in tip and f.t[i] > 84: c = WHITE if f.t[i] > 95 else core
            if c: p[x, y] = c


# Veins on the ground --------------------------------------------------------------------------------------------------------------
SOUL = ramp("0c4440 188070 38c8a0 88f4c8 dcfff0")
GRAVE = ramp("1c0c38 4c2c9c 7850d0 a888f4 dcccff")
STORM = [(20, 16, 64, 255), (48, 72, 192, 255), (72, 120, 232, 255), (120, 180, 248, 255), (255, 232, 136, 255)]
SUN = (255, 248, 200, 255)
WEBS = {
    "soul_wake": dict(size=(60, 44), radius=29, count=5, goals=44, seed=7, wind=.9, relax=3, thick=1.5, tones=SOUL, line=150,
                      frames=(("grow", .5), ("grow", 1), ("beat", .45), ("beat", .9), ("dim", 0), ("fade", 1), ("fade", 2))),
    "grave_web": dict(size=(176, 126), radius=86, count=9, goals=230, seed=23, wind=.25, relax=0, jag=1.1, thick=2.2, ring=.6, tones=GRAVE, line=255,
                      frames=(("grow", .17), ("grow", .36), ("grow", .57), ("grow", .79), ("grow", 1), ("beat", .2), ("beat", .56), ("beat", .93), ("fade", 1), ("fade", 2))),
    "dragon_web": dict(size=(150, 108), radius=73, count=8, goals=210, seed=4, wind=.4, relax=2, swirl=1.5, thick=2.7, tones=STORM, line=255, hot=SUN,
                       frames=(("grow", .17), ("grow", .36), ("grow", .57), ("grow", .79), ("grow", 1), ("beat", .2), ("beat", .56), ("beat", .93), ("fade", 1), ("fade", 2))),
}


@functools.lru_cache(None)
def web_field(name, size=None, radius=None, goals=None):
    """Veins that run out from the middle and branch like a river delta. Jagged ones are cracks, swirled ones turn like a storm."""
    o = WEBS[name]; radius = radius or o["radius"]; w, h = size or o["size"]; rng = random.Random(o["seed"]); count = o["count"]; wood = Wood(); wood.add(0, 0, -1, 0)
    for i in range(count): a = TAU * (i + .25 + .5 * rng.random()) / count; wood.add(math.cos(a) * radius * .07, math.sin(a) * radius * .07, 0, group=i)
    points = []
    while len(points) < (goals or o["goals"]):
        a = TAU * rng.random(); far = radius * math.sqrt(rng.uniform(.03, 1)) * (.86 + .14 * math.sin(a * 5 + o["seed"])); x, y = math.cos(a) * far, math.sin(a) * far
        if all(math.hypot(x - u, y - v) > radius * .072 for u, v in points): points.append((x, y))
    colonise(wood, points, max(2.0, radius * .034), radius * .4, max(2.4, radius * .05), o["wind"], radius * .1)
    if o["relax"]: relaxed(wood, o["relax"])
    n = wood.tips(); most = max(n[1:]); r = [.42 + o["thick"] * ((v - 1) / max(1, most - 1)) ** .6 * min(1, radius / 60) for v in n]; far = max(wood.t)
    for i in range(1, len(wood.x)):
        if o.get("jag") and wood.kids[i]: wood.x[i] += rng.uniform(-1, 1) * o["jag"]; wood.y[i] += rng.uniform(-1, 1) * o["jag"]
        if o.get("swirl"): a = o["swirl"] * (math.hypot(wood.x[i], wood.y[i]) / radius) ** .8; x, y = wood.x[i], wood.y[i]; wood.x[i], wood.y[i] = x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a)
    f = Field(w, h); mx, my = w / 2, h / 2
    for i in range(1, len(wood.x)): u = wood.up[i]; f.line((mx + wood.x[u], my + wood.y[u] * FLAT), (mx + wood.x[i], my + wood.y[i] * FLAT), r[u], r[i], wood.t[u], wood.t[i])
    if o.get("ring"):          # the circle of the dance, broken
        for k in range(11):
            a = TAU * (k + .5 * rng.random()) / 11; long = rng.uniform(.25, .46); ring = radius * o["ring"] * rng.uniform(.94, 1.06)
            for q in range(int(long * ring / .5)):
                b = a + q * .5 / ring; g = q * .5 / (long * ring); out = ring + 1.6 * math.sin(q * .37 + k) + (1.2 if int(q / 7) % 2 else 0)
                f.stamp(mx + math.cos(b) * out, my + math.sin(b) * out * FLAT, .45 + .75 * math.sin(math.pi * g), far * (.5 + .12 * g))
    knot = radius * .05
    for k in range(9): f.stamp(mx + math.cos(k * .7) * knot * .5, my + math.sin(k * .7) * knot * .36, knot, 0)
    return f, far, [(mx + wood.x[i], my + wood.y[i] * FLAT, wood.t[i]) for i in range(1, len(wood.x))]


def web(name, frame, size=None, radius=None, goals=None):
    """It grows, light runs along it, then it breaks up into points of light."""
    o = WEBS[name]; f, far, knots = web_field(name, size, radius, goals); w, h = f.w, f.h; tones = o["tones"]; kind, much = o["frames"][frame]
    grown = far * much if kind == "grow" else 1e9; pulse = far * much if kind == "beat" else None; band = far * .17; fade = much if kind == "fade" else 0
    im = Image.new("RGBA", (w, h)); p = im.load(); line = veil(tones[0], o["line"]); light = tones[3]; hot = o.get("hot", WHITE)
    for y in range(h):
        for x in range(w):
            i = y * w + x; d = f.d[i]; t = f.t[i]
            if d > 1 or t > grown: continue
            rr = min(f.r[i], .45 + (grown - t) * .13); d += f.r[i] - rr; inside = d + rr
            if d > 1: continue
            tone = 4 if inside <= rr - 2.2 else 3 if inside <= rr - 1.05 or (rr >= .95 and inside <= .5) else 2 if d <= 0 else 0 if rr >= .8 or (y and f.d[i - w] <= 0 and f.t[i - w] <= grown) else -1
            if tone < 0: continue
            if tone == 2 and rr < .8: tone = 2 if noise(x // 2, y // 2, 4) < .6 else 3
            if kind == "grow" and t > grown - 7 and tone: tone = 5
            elif kind == "grow" and t > grown - 13 and tone: tone = min(4, tone + 1)
            if pulse is not None and pulse - band < t <= pulse and tone: tone = min(5, tone + (2 if t > pulse - band * .45 else 1))
            if kind == "dim" and tone: tone = max(1, tone - 1)
            if fade:
                keep = noise(x, y, 31)
                if fade == 1: tone = -1 if not tone or keep > .5 else min(5, tone + 1) if keep < .16 else tone
                else: tone = -1 if not tone or keep > .13 or d > -.2 else 4 + (keep < .05)
                if tone < 0: continue
            p[x, y] = hot if tone == 5 else line if tone == 0 else tones[tone]
    for i, (x, y, t) in enumerate(knots):          # sparks where the light runs and where it ends
        if pulse is not None and abs(t - pulse + band * .2) < 3 and noise(i, frame, 5) < .28: spark(p, (w, h), int(x), int(y) - 2 - int(3 * noise(i, 7)), noise(i, 9) < .5, light)
        if fade and noise(i, frame, 12) < (.16, .1)[fade - 1]: spark(p, (w, h), int(x), int(y) - (3, 7)[fade - 1] - int(5 * noise(i, 3)), noise(i, 2) < .3, light)
    return im if fade else tidy(im)


# Ghost ship -----------------------------------------------------------------------------------------------------------------------
PLANK = ramp("141826 28343e 40585c 648a84 94beb0 d0f0dc")
GLOW = (veil(SOUL[1], 110), veil(SOUL[2], 170), SOUL[2], SOUL[3], SOUL[4], WHITE)       # the light of souls from its edge to its core
CLOTH = ((36, 124, 132, 170), (104, 208, 196, 170), (176, 240, 224, 170), (226, 255, 244, 255))       # sails: fold, cloth, light, edge
SPAR, ROPE, RIB, RAIL, GHOST = 1, 2, 3, 4, 5


def table(points, a, b):
    """The height of a soft line through the points at every half pixel from a to b."""
    line = smooth(points, 16); out = {}
    for k in range(int(a * 2), int(b * 2) + 1):
        x = k / 2; out[k] = next((lerp(y0, y1, (x - x0) / (x1 - x0)) for (x0, y0), (x1, y1) in zip(line, line[1:]) if x0 <= x <= x1 and x1 > x0), line[0][1] if x <= line[0][0] else line[-1][1])
    return lambda x: out[max(int(a * 2), min(int(b * 2), round(x * 2)))]


RAIL_LINE = table([(5, 53), (13, 59), (24, 62.5), (44, 63.5), (58, 63), (64, 58), (72, 55), (87, 50)], 5, 87)
KEEL_LINE = table([(5, 53), (8.5, 64), (16, 74), (28, 79.5), (50, 81), (68, 79.5), (78, 74), (84, 64), (87, 50)], 5, 87)


def cloth(p, size, where, strips, seed, frame, low=1.0):
    """A torn sail. where(x, y): how far across it and how far down a pixel lies, both 0 to 1. It hangs in strips of different lengths that part
    towards their ends, holes are eaten into it, and all its edges glow."""
    cells = {}
    for y in range(size[1]):
        for x in range(size[0]):
            at = where(x + .5, y + .5)
            if not at: continue
            u, v = at; k = int(u * strips); long = (.8 + .34 * soft(u * 3.1 + seed, seed * 1.7, seed) + .3 * (noise(k, seed, 2) - .5)) * low
            if v > long or (v > .1 and soft(u * strips * .5 + seed, v * 3.6, seed + 3) > .8): continue
            if min(u * strips - k, k + 1 - u * strips) < (v / long - .58) * .5 * (.4 + noise(k, seed, 4)): continue          # the strips part
            cells[x, y] = (u, v / long)
    for (x, y), (u, end) in cells.items():
        if p[x, y][3] == 255 and p[x, y] not in GLOW: continue
        near = sum((x + i, y + j) in cells for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1)))
        if near < 2 and not any((x + i, y + j) in cells for i, j in ((1, 1), (-1, 1), (1, -1), (-1, -1))): continue
        fold = soft(u * strips * 1.3 + seed, end * 1.6 + math.sin(frame * TAU / 4 + u * 9) * .12, seed + 7)
        if near < 4: p[x, y] = CLOTH[3] if end < .8 else SOUL[3]
        else: p[x, y] = CLOTH[0] if fold < .33 or end > .86 else CLOTH[2] if fold > .62 and end < .6 else CLOTH[1]


def soul_light(p, size, x, y, value):
    """How much light of souls there is in a pixel gives its tone. Below a tenth there is none."""
    if value > .1: put(p, size, x, y, GLOW[5 if value > .88 else 4 if value > .7 else 3 if value > .52 else 2 if value > .36 else 1 if value > .22 else 0], True)


def wisp(f, x, y, long, sway, z, back=1):
    """A drowned soul: a head, and what streams behind it."""
    f.stamp(x, y, 2.7, 0, z, GHOST); stroke(f, [(x + 1, y - 1), (x + back * long * .55, y - long * .45 + sway), (x + back * long, y - long - sway)], [2.2, 1.3, .35], z, GHOST)


def ship(frame):
    """A wreck that sails to the left, held together by the light of souls: its ribs show, its sails are torn and glow."""
    w, h = 92, 88; size = (w, h); turn = TAU * frame / 4; blow = (0, 1.1, 1.8, .9)[frame]; im = Image.new("RGBA", size); p = im.load()
    for y in range(48, h):          # the light in its hull, and the fire of souls it sails on
        for x in range(w):
            top, low = RAIL_LINE(x + .5), KEEL_LINE(x + .5)
            if 5 <= x < 87 and top < y + .5 < low:
                v = (y + .5 - top) / (low - top); soul_light(p, size, x, y, .2 + .62 * (1 - abs(v - .62) * 1.7) * (.5 + .5 * math.cos((x - 44) / 43 * 1.45)) + .62 * (soft(x / 5 + frame * .7, y / 3.6, 9) - .5) + .12 * math.sin(turn + x * .4))
            reach = 3 + 3.4 * math.sin(x * .83 + turn) + 11 * soft(x / 3.1, frame * 1.7, 5) ** 1.5 - max(0, abs(x - 46) - 24) * .4          # tongues that lick up from the ground
            up = 87.4 - y - 2.6 * soft(x / 2.3, 1, 3)
            if reach > 2 and 0 <= up < reach and 7 < x < 87: soul_light(p, size, x, y, (1.12 - up / reach) * (.72 + .45 * soft(x / 2.2, y / 2.5 + frame, 6)))
    f = Field(w, h)
    for x, top, low, r in ((29, 13, 62, 1.0), (50, 4, 62.5, 1.15), (70, 19, 56, 1.0)): stroke(f, [(x, low), (x + .4, lerp(top, low, .5)), (x - .3, top)], [r, r * .9, .55], 1, SPAR)
    stroke(f, [(18, 60.5), (10, 54), (2, 47.5)], [1.1, .9, .5], 1, SPAR)
    for x, y, half in ((29, 19.5, 7), (29, 33, 9), (50, 11.5, 8.5), (50, 29.5, 12.5), (70, 24.5, 8.5), (70, 40, 6)): stroke(f, [(x - half, y + .6), (x, y), (x + half, y + .4)], [.5, .8, .5], 1.5, SPAR)
    for way in ([(2.5, 47), (29, 13.5)], [(29, 13), (50, 4.5)], [(50, 4.5), (70, 19)], [(70, 19), (86, 49)], [(50, 30), (63, 58)], [(29, 33), (17, 59)]): stroke(f, [way[0], (lerp(way[0][0], way[1][0], .5), lerp(way[0][1], way[1][1], .5) + 1.6), way[1]], [.3, .3], .5, ROPE)
    stroke(f, [(70.4, 19), (71.5, 15.5), (69.6, 14)], [.6, .5, .4], 1, SPAR)          # the mast behind is broken
    for i, x in enumerate(range(11, 86, 6)):          # the ribs, some stand out above the rail
        over = (0, 0, 3.5, 0, 0, 2.5, 4, 0, 0, 0, 3, 0, 4.5)[i]; lean = -2.2 if x < 40 else 2.2 if x > 60 else 0
        stroke(f, [(x, RAIL_LINE(x) - over), (x + lean, lerp(RAIL_LINE(x), KEEL_LINE(x), .55)), (x + lean * .3, KEEL_LINE(x + lean * .3) - .5)], [.5, .85, .8], 2, RIB)
    for a, b in ((5, 30), (34, 52), (57, 87)):          # the rail, broken in two places
        for k in range(int(a * 2), int(b * 2) + 1): f.stamp(k / 2, RAIL_LINE(k / 2), .9, 50, 3, RAIL)
    for k in range(10, 175): f.stamp(k / 2, KEEL_LINE(k / 2) - .4, 1.05 if 30 < k < 150 else .8, 50, 3, RAIL)
    stroke(f, [(6, 55), (4.5, 51), (3.5, 46.5)], [1, .8, .5], 3, RAIL); stroke(f, [(86.5, 51), (87, 46)], [.8, .6], 3, RAIL)
    wood = (PLANK[0], PLANK[1], PLANK[2], PLANK[4], PLANK[3])
    glaze(p, f, {SPAR: wood, RIB: (PLANK[0], PLANK[1], PLANK[3], SOUL[3], PLANK[4]), RAIL: wood, ROPE: (None, PLANK[2], PLANK[2], PLANK[3], PLANK[2])})
    for y in range(50, 82):          # planks that are left: most of them along the rail, at the bow and at the stern
        for x in range(5, 87):
            top, low = RAIL_LINE(x + .5), KEEL_LINE(x + .5)
            if not top + .6 < y + .5 < low - .6: continue
            v = (y + .5 - top) / (low - top); k = int(v * 6); board = int((x + noise(k, 3) * 9) / 9); ends = (x + noise(k, 3) * 9) % 9 < 1
            if noise(k, board, 5) > (.96, .8, .52, .34, .3, .42)[k] + .3 * (abs(x - 46) > 30): continue
            seam = int((y + 1.5 - top) / (low - top) * 6) != k
            p[x, y] = PLANK[1] if seam or ends else PLANK[4 if k == 0 else 3 if k < 3 else 2]
    for x, y in ((71, 62), (78, 60), (33, 69), (52, 70)):          # lights in its windows
        for i, j in ((-1, 0), (1, 0), (0, -1), (0, 1)): p[x + i, y + j] = PLANK[0]
        p[x, y] = WHITE if (x + frame) % 3 else SOUL[4]
    def sail(cx, y0, half, high, amp):
        def where(x, y):
            v = (y - y0) / high
            if not 0 <= v < 1.5: return None
            u = (x + (amp + blow) * math.sin(math.pi * min(1, v * .8)) ** .8 + .8 * math.sin(v * 5 + turn + cx) * v - cx + half) / (2 * half)
            return (u, v) if 0 <= u <= 1 else None
        return where
    def jib(x, y):
        v = (y - 16) / 34
        if not 0 <= v < 1.3: return None
        left = lerp(28, 4, min(1, v)) - blow * math.sin(math.pi * min(1, v)); u = (28 - x) / max(1, 28 - left)
        return (u, v) if 0 <= u <= 1 else None
    cloth(p, size, jib, 6, 11, frame, .9); cloth(p, size, sail(29, 20.5, 7, 11, 2), 5, 5, frame); cloth(p, size, sail(29, 34, 9, 19, 2.6), 6, 6, frame)
    cloth(p, size, sail(50, 12.5, 8.5, 15, 2.4), 6, 2, frame); cloth(p, size, sail(50, 30.5, 12.5, 24, 3.2), 8, 3, frame); cloth(p, size, sail(70, 25.5, 8.5, 20, 2.6), 6, 1, frame)
    g = Field(w, h)          # the drowned, and the flame on its mast
    for i, (x, y, long) in enumerate(((39, 58, 7), (61, 47, 8), (79, 47, 7), (20, 41, 6), (86, 62, 5))): wisp(g, x - (i == 4) * frame * .5, y + (0, -1, -1, 0)[(frame + i) % 4], long, math.sin(turn + i * 1.7) * 1.4, 4 + i)
    stroke(g, [(50, 3.5), (55, 2.5 + math.sin(turn)), (60, 4 - math.sin(turn)), (64 + blow, 3 + math.cos(turn))], [1.5, 1.6, 1.1, .4], 3, GHOST)
    glaze(p, g, {GHOST: (veil(SOUL[1], 170), SOUL[2], SOUL[3], SOUL[4], WHITE)}, (GHOST,))
    for i, (x, y, _) in enumerate(((39, 58, 7), (61, 47, 8), (79, 47, 7), (20, 41, 6))): y += (0, -1, -1, 0)[(frame + i) % 4]; p[x - 2, y] = p[x, y] = p[x - 2, y + 1] = p[x, y + 1] = SOUL[0]
    spark(p, size, 87, 44, True, SOUL[3]); spark(p, size, 3, 46, frame % 2 == 0, SOUL[3])
    for i in range(7):          # light that rises from it
        x = 12 + (i * 11 + frame * 3) % 70; y = 84 - (i * 5 + frame * 4) % 16
        if not p[x, y][3] or p[x, y] in GLOW: spark(p, size, x, y, (i + frame) % 3 == 0, SOUL[3])
    return im


def spirit(frame):
    """A soul that rises: a face of light with dark eyes, its tail is a thread."""
    w, h = 18, 24; f = Field(w, h); s = (0, 1.4, 0, -1.4)[frame]; x, y = 9, 7.5
    f.stamp(x, y, 4.6, 0, 1, GHOST); f.stamp(x, y + 2.2, 3.9, 0, 1, GHOST)
    stroke(f, [(x, y + 3), (x + s, y + 8), (x - s * 1.3, y + 12), (x + s * .7, y + 15.4)], [3.4, 2.2, 1.1, .35], 1, GHOST)
    for k in (-1, 1): stroke(f, [(x + k * 3, y + 3), (x + k * 5.6, y + 6 + s * k), (x + k * 5.2 + s, y + 9.5)], [1.2, .8, .35], 1, GHOST)
    im = Image.new("RGBA", (w, h)); p = im.load(); glaze(p, f, {GHOST: (veil(SOUL[1], 170), SOUL[2], SOUL[3], SOUL[4], WHITE)})
    for k in (-2, 2): p[x + k, 7] = p[x + k, 8] = SOUL[0]; p[x + k - (k > 0), 9] = SOUL[1]
    p[x, 11] = p[x, 12 if frame % 2 else 11] = SOUL[0]; p[x - 1, 11] = SOUL[1]
    return im


def fog(kind):
    """A bank of mist with holes in it."""
    w, h = 48, 20; im = Image.new("RGBA", (w, h)); p = im.load()
    for y in range(h):
        for x in range(w):
            u, v = (x + .5 - 24) / 25, (y + .5 - 11) / 8.5; value = 1.3 - u * u * u * u - v * v - 1.1 * soft(x / 6.5 + kind * 9, y / 2.6, 40 + kind) + .2 * (soft(x / 2.2, y / 1.6, 50 + kind) - .5)
            if value > .28: p[x, y] = (238, 252, 250, 170) if value > .62 and v < .2 else (176, 228, 222, 150) if value > .44 else (118, 190, 190, 110)
    return tidy(im, 3)


# Danse macabre --------------------------------------------------------------------------------------------------------------------
CLOAK = ramp("1c0c38 3a1c70 5a30a0 8050c8 a880e8 d0b8ff")
BONE = ramp("30203c 857896 c4bccc ece8e0 ffffff")
WISP = ramp("180840 3c20a0 7040e0 6888ff a8d8ff ffffff")
MIST = ramp("241050 4c2c9c 7850d0 a888f4 dcccff ffffff")
EYE = (150, 255, 240, 255)
BACK, BONES, HOOD, SKULL, FRONT = 1, 2, 3, 4, 5


def dancer(frame):
    """A skeleton in a torn cloak that hops from one leg to the other: three pictures to each side. Its cloak hangs in strands that end in light."""
    w, h = 32, 40; s = 1 if frame < 3 else -1; step = frame % 3; C, B = CLOAK, BONE; f = Field(w, h)
    bob = (0, -2, -1)[step]; lean = s * (0, 1, 1)[step]; flare = (0, 2.6, 1.3)[step]
    hx, hy = 16 + lean, 11.5 + bob; nx, ny = 16 + lean * .5, 19.5 + bob; px, py = 16, 27.5 + bob; hem = 33.5 + bob * .4
    for k in range(9):          # the cloak behind it
        u = k / 8; x0 = nx - 5.6 + 11.2 * u; x1 = nx - 10.5 - flare + (21 + 2 * flare) * u - lean * 1.6; long = hem - ny + 3.4 * noise(k, 3) - 1 + flare * abs(u - .5) * -1.2
        stroke(f, [(x0, ny - .5), (lerp(x0, x1, .55), ny + long * .5), (x1 - s * flare * .5, ny + long)], [2.4, 2.1, 1.3, .45], 0, BACK)
    stroke(f, [(nx, ny), (px, py)], [.75, .75], 2, BONES)
    for t, wide in ((.2, 3.4), (.47, 3.8), (.74, 2.8)):
        x, y = lerp(nx, px, t), lerp(ny, py, t)
        for k in (-1, 1): stroke(f, [(x, y - .4), (x + k * wide * .6, y - .2), (x + k * wide, y + .9)], [.6, .6], 2, BONES)
    for k in (-1.3, 1.3): f.stamp(px + k, py + .3, 1.5, 50, 2, BONES)
    legs = (((4.5, 33.5), (3.5, 38)), ((4.5, 33.5), (3.5, 38))) if step == 0 else (((6.5, 30.5), (10, 34)), ((3, 33), (2.5, 37))) if step == 1 else (((6.5, 32.5), (9, 37)), ((4, 33.5), (3, 38)))
    for k, (knee, foot) in zip((s, -s), legs):
        stroke(f, [(px + k * 2, py + 1), (16 + k * knee[0], knee[1]), (16 + k * foot[0], foot[1])], [.9, .8, .75], 2, BONES, 1); f.stamp(16 + k * (foot[0] + 1.2), foot[1] + .35, 1.15, 50, 2, BONES); f.stamp(16 + k * knee[0], knee[1], 1.1, 50, 2, BONES)
    for k in (-1, 1):          # the cloak at its sides
        for j in range(2):
            x1 = nx + k * (10.5 + flare - j * 3.2) - lean * 1.6; long = hem - ny + 1 + 2.5 * noise(k + 2, j, 9) - j * 2
            stroke(f, [(nx + k * (6 - j * 1.6), ny - 1), (lerp(nx + k * 6, x1, .6), ny + long * .5), (x1 - s * flare * .6, ny + long)], [2.2, 1.8, 1.1, .4], 3, FRONT)
    arms = (((4, 3), (7, 1)), ((4, 3), (7, 1))) if step == 0 else (((4.5, -2), (6, -8)), ((4.5, 1.5), (8, 4))) if step == 1 else (((5, -1), (7, -6)), ((4.5, 2.5), (7.5, 3)))
    for k, (elbow, hand) in zip((s, -s), arms):
        x, y = nx + k * 5, ny + .5; stroke(f, [(x, y), (x + k * elbow[0], y + elbow[1]), (x + k * hand[0], y + hand[1])], [.85, .8, .75], 4, BONES, 1); f.stamp(x + k * hand[0], y + hand[1], 1.35, 50, 4, BONES)
    stroke(f, [(nx - 6.3, ny - .4), (nx, ny + .6), (nx + 6.3, ny - .4)], [1.5, 1.7, 1.5], 5, HOOD)
    stroke(f, [(hx - s * 1.5, hy - 5.6), (hx - s * 7.5, hy - 7), (hx - s * 12, hy - 3.4 - flare + (2 if step == 0 else 0))], [3.6, 2.3, 1.3, .45], 5, HOOD)          # the tip of the hood hangs to the side it comes from
    f.stamp(hx, hy - .6, 7.4, 0, 5, HOOD); f.stamp(hx, hy + .5, 5.3, 0, 6, SKULL); f.stamp(hx - .9, hy + 4.9, 2.3, 0, 6, SKULL); f.stamp(hx + .9, hy + 4.9, 2.3, 0, 6, SKULL)
    im = Image.new("RGBA", (w, h)); p = im.load(); bone = (B[0], B[1], B[2], B[3], B[4])
    glaze(p, f, {BACK: (C[0], C[0], C[1], C[2], C[1]), BONES: bone, SKULL: (B[0], B[2], B[3], B[4], B[3]), HOOD: (C[0], C[2], C[3], C[5], C[4]), FRONT: (C[0], C[2], C[3], C[4], C[5])}, (BACK, FRONT, HOOD))
    x, y = round(hx), round(hy); glow = EYE if step else WHITE
    for k in (-3, 2):          # eyes that glow in dark sockets, and it grins
        for i, j in ((0, -1), (1, -1), (-1, 0), (2, 0), (-1, 1), (2, 1), (0, 2), (1, 2)): p[x + k + i, y + j] = B[0]
        p[x + k, y] = p[x + k + 1, y] = p[x + k, y + 1] = p[x + k + 1, y + 1] = B[0]; p[x + k + (k < 0), y + (step == 1)] = glow; p[x + k + (k < 0), y + 1 - (step == 1)] = EYE
    p[x, y + 3] = B[0]; p[x - 1, y + 4] = p[x, y + 4] = B[1]
    for i in (-3, -1, 1): p[x + i, y + 6] = B[0]
    p[x - 4, y + 5] = p[x + 3, y + 5] = B[0]
    x, y = round(nx), round(ny + 3)          # a flame where its heart was
    if p[x, y] not in bone[2:]: p[x, y] = WISP[4]
    for i, j, c in ((0, 1, WISP[5]), (-1, 1, WISP[3]), (1, 1, WISP[3]), (0, 2, WISP[3])):
        if p[x + i, y + j] not in bone[2:]: p[x + i, y + j] = c
    return im


def ghost_flame(frame, w=12, h=16):
    """A flame of cold light that stands: its core is white, its edge frays."""
    im = Image.new("RGBA", (w, h)); p = im.load(); turn = TAU * frame / 4
    for y in range(h):
        for x in range(w):
            up = (h - .5 - y) / (h - 1.5); mid = w / 2 + 1.5 * math.sin(turn) * up ** 1.5 + .9 * math.sin(up * 5 + turn * 2) * up
            wide = (w * .58) * math.sin(math.pi * min(1, max(0, up) * .7 + .2)) ** .8 * max(0, 1 - up) ** .45
            if wide <= .2: continue
            v = 1.05 - abs(x + .5 - mid) / wide - .5 * soft(x / 1.7, y / 2.3 + frame * 1.9, 3) * (.3 + up) - .16 * (up < .08)
            if v > 0: p[x, y] = WISP[5] if v > .72 and up < .6 else WISP[4] if v > .5 else WISP[3] if v > .3 else WISP[2] if v > .13 else veil(WISP[1], 170)
    return tidy(im, 3)


def wail(frame):
    """A skull of mist that swells, opens its mouth and bursts. The map shows through its eyes and its mouth."""
    side = 44; im = Image.new("RGBA", (side, side)); p = im.load(); r = (7, 11, 14.5, 17.5, 18.5, 19.5)[frame]; cx, cy = 22, 21 - r * .1; M = MIST
    gape = (.14, .22, .32, .44, .56, 0)[frame]; hot = frame == 4
    for y in range(side):
        for x in range(side):
            dx, dy = x + .5 - cx, y + .5 - cy; far = math.hypot(dx, dy); a = math.atan2(dy, dx); swirl = soft(x / 3.3 + frame * 1.3, y / 3.3 - frame * 1.1, 7); fine = soft(x / 1.6, y / 1.6 + frame, 8)
            if frame == 5:          # it bursts: shreds fly outwards
                band = 1 - abs(far - r * .86) / (r * .3); v = band * .9 + (soft(a * 4.4 + 9, far / 5, 11) - .5) * 1.5
                if v > .62: p[x, y] = M[4] if v > .96 else veil(M[3], 170) if v > .78 else veil(M[2], 110)
                continue
            head = 1 - math.hypot(dx, (dy + r * .1) * 1.04) / (r * .97); jaw = 1 - max(abs(dx) / (r * .56), abs(dy - r * .62) / (r * .5)) ** 2
            col = dx / (r * .3) + 2.5; down = (dy - r * .8) / (r * (.34 + .34 * noise(int(col), 6)))          # what hangs below it
            drip = (1 - down) * (1 - abs(col % 1 - .5) * (2 + 2.6 * down)) if 0 <= down < 1 and abs(dx) < r * .7 else -1
            shape = max(head * 2.4, jaw * 1.5, drip * 1.1)
            if shape < -.25: continue
            v = shape + (swirl - .5) * .7 + (fine - .5) * .25
            if v < .12: continue
            ex = abs(dx) - r * .38; ey = dy + r * .02 + abs(dx) * .12; eye = (ex / (r * .23)) ** 2 + (ey / (r * .29)) ** 2; mouth = (dx / (r * .25)) ** 2 + ((dy - r * .62) / (r * gape)) ** 2
            nose = abs(dx) < (dy - r * .2) * .55 and r * .2 < dy < r * .36
            hole = min(eye, mouth)
            if hot and abs(((a * 7 / TAU + .37 * swirl) % 1) - .5) < .11 and far > r * .5: continue          # it tears
            if hole < 1 or nose:
                if frame < 4 and 0 < frame and eye < .12: p[x, y] = WHITE          # a light deep in each eye
                elif frame < 4 and hole > .55 and not nose: p[x, y] = veil(M[0], 170)
                elif nose and frame < 4: p[x, y] = M[1]
                continue
            tone = 5 if v > 1.5 else 4 if v > 1.02 else 3 if v > .66 else 2 if v > .4 else 1 if v > .24 else 0
            if hole < 1.5 and tone > 1: tone = 1
            if hot: tone = min(5, tone + 1)
            p[x, y] = M[tone] if tone > 1 else veil(M[2], 170) if tone else veil(M[1], 110)
    return tidy(im, 3)


# Dragon emperor -------------------------------------------------------------------------------------------------------------------
SCALE = ramp("141040 28288c 3048c0 4878e8 78b4f8 c0e8ff")
GOLD = ramp("5a2c08 a05c14 d89428 f8cc48 ffec98 fffbe0")
BELLY = ramp("5a2c08 b08038 e8c470 fff0b8")
HORN = ramp("402820 96744c d0b078 f4e0b0 fffbe8")
MANE = ramp("480c24 a01c30 e04838 ff9048 ffd890")
BLAZE = ramp("240c58 4c24a8 5c5ce8 68b8ff ffe488 fffbe0")
LIGHT = (-.6, -.8)       # where the light comes from


class Part:
    """A drawing measured from its middle: x in the direction it flies, y towards its belly. Where it flies to the left it is mirrored,
    so that its back stays on top."""
    def __init__(self, side, angle, flip=None):
        self.d = Drawing(side, side); self.m = side / 2; self.c, self.s = math.cos(angle), math.sin(angle); self.f = flip or (-1 if self.c < -1e-6 else 1)
    def at(self, x, y): y *= self.f; return (self.m + x * self.c - y * self.s, self.m + x * self.s + y * self.c)
    def lit(self, x, y): y *= self.f; return (x * self.c - y * self.s) * LIGHT[0] + (x * self.s + y * self.c) * LIGHT[1]
    def poly(self, points, colour): self.d.poly([self.at(*p) for p in points], colour); return self
    def dot(self, x, y, r, colour): self.d.oval(*self.at(x, y), r, r, colour); return self
    def oval(self, x, y, rx, ry, colour): return self.poly([(x + math.cos(TAU * i / 20) * rx, y + math.sin(TAU * i / 20) * ry) for i in range(20)], colour)
    def ribbon(self, points, wide, colour): self.d.ribbon([self.at(*p) for p in points], wide, colour); return self
    def path(self, points, wide, colour): self.d.path([self.at(*p) for p in points], wide, colour); return self
    def done(self, line=None, keep=None):
        """keep(x, y): which pixels stay, so that an end can be left open for the piece that joins there."""
        im = self.d.done(line); b = im.load()
        for py in range(im.height if keep else 0):
            for px in range(im.width):
                dx, dy = px + .5 - self.m, py + .5 - self.m
                if not keep(dx * self.c + dy * self.s, (dy * self.c - dx * self.s) * self.f): b[px, py] = NONE
        return im


def over(*layers):
    out = layers[0].copy()
    for im in layers[1:]: out.alpha_composite(im)
    return out


def hide(p, spine):
    """Its skin along x: blue scales above, pale plates below. spine: (x, half its width). Every lane has the tone of the light that falls on it,
    every scale a bright edge ahead, and light runs along its back."""
    edges = (-1, -.58, -.16, .3, .68, 1)
    def half(x): return next((lerp(h0, h1, (x - x0) / (x1 - x0)) for (x0, h0), (x1, h1) in zip(spine, spine[1:]) if min(x0, x1) <= x <= max(x0, x1)), 0)
    for i, (a, b) in enumerate(zip(edges, edges[1:])):
        light = p.lit(0, (a + b) / 2); belly = i > 2; tone = max(1, min(4, round(2.7 + 1.7 * light)))
        p.poly([(x, h * a) for x, h in spine] + [(x, h * b) for x, h in reversed(spine)], BELLY[max(1, min(3, round(2.25 + 1.5 * light)))] if belly else SCALE[tone])
        for x in range(-30, 31, 5):          # scales, and the folds between the plates
            x += 2.5 if i % 2 else 0; h = half(x)
            if h < 3.5: continue
            if i == 4: p.path([(x, h * .42), (x, h)], 1.1, BELLY[1])
            elif i < 3:
                p.ribbon([(x + .6, h * a + .25), (x + 2, h * (a + b) / 2), (x + .6, h * b - .25)], [1, 1.3, 1], SCALE[min(5, tone + 1)])
                if i == 1: p.dot(x - 1.6, h * (a + b) / 2, .62, SCALE[tone - 1])
    p.path([(x, -h + .9) for x, h in spine if h > 2.5], .8, SCALE[5])
    return p


def fin(p, x, y, size=1.0):
    """A golden fin on its back that leans against the flight. Its edge glows, its tip is thin."""
    tip = (x - 6 * size, y - 4.8 * size); front = (x + 4 * size, y); bend = (x + .8 * size, y - 3.2 * size)
    p.poly([front, bend, tip, (x - 3.4 * size, y - 2 * size), (x - 3.4 * size, y)], GOLD[3]).poly([front, bend, tip, (x - 1 * size, y - 1.8 * size)], GOLD[4])
    p.path([(x - 1.4 * size, y), (x - 3.6 * size, y - 3.2 * size)], .7, GOLD[2]).ribbon([(front[0] - .8, y - 1), (bend[0] - .3, bend[1] - .2), tip], [.9, .9, .6], GOLD[5])
    return p


def body(angle, side=24, leg=False):
    """One piece of it. Its ends are open: the next piece lies ten pixels behind it."""
    back = fin(Part(side, angle), 0, -4.6).done(GOLD[0])
    skin = hide(Part(side, angle), [(-14, 5.5), (14, 5.5)]).done(SCALE[0], lambda x, y: x * x + y * y < 9.6 ** 2)
    if not leg: return over(back, skin)
    p = Part(side, angle); B, G = SCALE, GOLD; limb = [(-1, 2.5), (2.5, 7), (5.5, 9)]
    p.ribbon(limb, [4.6, 3.6, 2.6], B[2]).ribbon([(x - .4, y - .5) for x, y in limb], [2.4, 1.8, 1], B[3]).ribbon([(x - .9, y - 1) for x, y in limb[:2]], [.9, .8], B[5])
    for a in (-.35, .45, 1.3): p.ribbon([(5.5, 9.4), polar(5.5, 9.4, a + .2, 3), polar(5.5, 9.4, a, 5.6)], [2.2, 1.8, .7], G[3]).ribbon([(5.5, 9), polar(5.5, 9, a + .2, 3), polar(5.5, 9.2, a, 5.2)], [1, 1, .5], G[5])
    return over(back, skin, p.done(B[0]))


def tail(angle):
    """It narrows into a tuft like a golden flame: strands with thin ends and a core of light."""
    back = fin(fin(Part(30, angle), 2.5, -4.2, .9), -4, -2.4, .7).done(GOLD[0])
    skin = hide(Part(30, angle), [(12, 5.5), (4, 5.2), (-3, 3.4), (-8, 1.8)]).done(SCALE[0], lambda x, y: x < 2 or x * x + y * y < 9.6 ** 2)
    p = Part(30, angle); G = GOLD
    ways = [[(-5.5, -.4), (-9, -3.2), (-11.6, -7)], [(-5.5, 0), (-10.5, .4), (-14, -1)], [(-5.5, .6), (-9, 3.4), (-11, 7)]]
    for way in ([(-6, -.2), (-10.4, -1.6), (-13.6, -4.6)], [(-6, .4), (-10.2, 2.2), (-13.4, 3.6)]): p.ribbon(way, [2.4, 2, .7], G[3])          # thin strands between the tufts
    for wide, colour in (([6, 5.4, 1.2], G[2]), ([4.2, 3.6, .6], G[3])):
        for way in ways: p.ribbon(way, wide, colour)
    for way in ways: p.ribbon(way[:2], [2.2, 1.2], G[4]).ribbon(way, [1, .8, .4], G[5])
    return over(back, skin, p.done(G[0]))


def antler(p, x, y, tones):
    line, fill, light = tones
    beams = (([(x, y), (x - 2.5, y - 6), (x - 7.5, y - 11)], [3, 2.4, 1.2]), ([(x - 1.8, y - 4.4), (x + 1.6, y - 9.4)], [2, 1]), ([(x - 5, y - 8.6), (x - 10.5, y - 8)], [1.8, .9]))
    for way, wide in beams: p.ribbon(way, [w + 2 for w in wide], line)
    for way, wide in beams: p.ribbon(way, wide, fill)
    if light:
        p.ribbon([(x - .6, y - .6), (x - 3.1, y - 6.2), (x - 7.6, y - 11.3)], [1.2, 1, .6], light)
        for way, _ in beams: p.dot(*way[-1], .75, WHITE)          # their tips glow


def dragon_head(angle, gape):
    """The head from the side, its mouth shut or open. Its neck is open where the first piece of the body joins."""
    neck = hide(Part(48, angle), [(-22, 5.5), (0, 5.5)]).done(SCALE[0], lambda x, y: x > -13)
    p = Part(48, angle); B, G, M = SCALE, GOLD, MANE; sway = 1.4 * gape; turn = .5 * gape
    def jaw(x, y): x -= 4; y -= 3; return (4 + x * math.cos(turn) - y * math.sin(turn), 3 + x * math.sin(turn) + y * math.cos(turn))
    antler(p, 7.5, -6, (HORN[0], HORN[1], None))
    manes = ((-1.5, -5.5, -2.55, 9), (-5.5, -6, -2.75, 10.5), (-9.5, -5.6, -2.95, 9.5), (-12, -3.5, 3.1, 7), (-2.5, 4.4, 2.6, 7))
    ways = [[(x, y), polar(x, y, a + .3, long * .5), polar(x, y + sway * (-1) ** i, a, long)] for i, (x, y, a, long) in enumerate(manes)]
    for wide, colour in (([5.4, 4.6, 2.2], M[0]), ([3.4, 2.6, .6], M[2])):
        for way in ways: p.ribbon(way, wide, colour)
    for way in ways: p.ribbon([(x + .3, y - .5) for x, y in way[:2]], [1.5, 1.1], M[3]).ribbon([(x + .2, y - .5) for x, y in way], [.8, .7, .45], M[4])          # every strand has a core of light
    # the lower jaw
    low = [jaw(2, 4.2), jaw(10, 4.6), jaw(18, 4)]
    if gape:
        p.poly([(4, 1), (19, 1), jaw(18, 3.5), jaw(5, 3.5)], (104, 12, 40, 255)).ribbon([jaw(6, 3), jaw(12, 2.2), jaw(16.5, 2.6)], [1.6, 2.4, 1.2], (236, 84, 100, 255))
        p.ribbon([(4.5, 2.4), jaw(8, 2.2), jaw(11, 1.6)], [2.2, 1.6, .6], BLAZE[4]).dot(5, 2.4, .8, BLAZE[5])          # fire glows in its throat
    p.ribbon(low, [6.4, 5.6, 4.6], B[0]).ribbon(low, [4.4, 3.6, 2.6], BELLY[2]).ribbon([jaw(3, 3.4), jaw(10, 3.6), jaw(17.6, 3.2)], [1.4, 1.4, 1], BELLY[3])
    beard = [jaw(8, 6), jaw(5.5, 9), jaw(2, 10 + sway)]
    p.ribbon(beard, [4, 3.4, 2], M[0]).ribbon(beard, [2, 1.6, .5], M[2]).ribbon(beard, [.9, .8, .4], M[4])
    # the skull and the snout
    snout = [(4, -1.5), (12, -1.3), (19.6, -.8)]
    p.dot(4, -1.5, 7.8, B[0]).ribbon(snout, [14, 10, 9], B[0]).dot(20.2, -2.6, 3.4, B[0]).dot(8.6, -5, 4.2, B[0])
    p.dot(4, -1.5, 6.8, B[1]).ribbon(snout, [12, 8, 7], B[1]).dot(20.2, -2.6, 2.4, B[1])
    p.dot(3.8, -2, 6.2, B[2]).ribbon([(4, -2), (12, -1.9), (19.4, -1.5)], [11, 6.8, 5.8], B[2]).dot(20, -2.9, 2.1, B[2]).dot(8.6, -5, 3.2, B[2])
    p.dot(3.2, -2.8, 5.2, B[3]).ribbon([(4, -3), (12, -2.8), (19, -2.6)], [8, 4.6, 3.6], B[3]).dot(19.8, -3.3, 1.6, B[3]).dot(8.4, -5.4, 2.6, B[3])
    for x, y in ((1.5, .6), (-1.2, -2.6), (4.6, 1.2), (14.5, -.6), (17, -1.2)): p.ribbon([(x - .6, y - 1.1), (x + .5, y), (x - .6, y + 1.1)], [.8, 1, .8], B[2] if x > 10 else B[4])          # scales on its cheek and its snout
    p.ribbon([(0, -6), (6, -6.6), (13, -4.4), (19.5, -4.2)], [2.2, 2, 1.4, 1.4], B[4]).ribbon([(-1, -6.6), (5, -7.2), (9, -6.4)], [.9, .9, .6], B[5])
    p.dot(21.2, -2.2, .8, B[0])
    for x in (17.8, 13.4, 9.4): p.poly([(x - 1.5, 1.4), (x + 1.5, 1.4), (x - .2, 5.2 if x > 17 else 4.2)], WHITE)
    if gape: p.poly([jaw(15.4, 2.6), jaw(17.6, 2.6), jaw(16.8, -.8)], WHITE)
    p.ribbon([(5, 2.6), (12, 2.3), (16, 2.3)], [1.2, 1.2, 1.2], B[0])
    # eye, brow, ear
    p.oval(10.6, -2.6, 2.9, 2.4, B[0]).oval(10.6, -2.6, 2, 1.5, (255, 240, 120, 255)).dot(11.4, -2.6, .85, (176, 16, 40, 255)).dot(9.8, -3.1, .6, WHITE)
    brow = [(2.5, -8), (8, -7.4), (13.6, -4.8)]
    p.ribbon(brow, [4.2, 3.8, 2.4], G[0]).ribbon(brow, [2.4, 2, .8], G[3]).ribbon([(2.5, -8.4), (7, -8), (11.5, -6.4)], [1, 1, .6], G[5])
    p.poly([(-1, -1), (-7.5, -4.6), (-6.5, .4), (-3.5, 3.2)], B[0]).poly([(-1.6, -.8), (-6.2, -3.2), (-5.6, 0), (-3.4, 2)], B[4]).path([(-2, -.4), (-5.6, -1.2)], 1, B[2]).path([(-2.4, -1.6), (-6, -3.2)], .7, B[5])
    antler(p, 2.5, -7.6, (HORN[0], HORN[3], HORN[4]))
    whisker = [(20.4, .6), (22, 4.6), (19, 8.4), (13.5, 8.6 + sway), (9, 11.4 + sway), (5.5, 11 + sway * 2)]
    second = [(19.6, 1), (20, 5.4), (16, 6.2 - sway), (12.5, 5.2 - sway)]
    p.ribbon(second, [2.4, 2.2, 2, 1.6], G[0]).ribbon(second, [1, .9, .8, .5], G[3])
    p.ribbon(whisker, [3, 3, 2.8, 2.6, 2.2, 1.6], G[0]).ribbon(whisker, [1.5, 1.4, 1.3, 1.2, .9, .5], G[4]).ribbon(whisker[:4], [.7, .7, .6, .5], G[5])
    return over(neck, p.done(B[0]))


def splat(field, side, x, y, r, much, heat):
    for py in range(max(0, int(y - r)), min(side, int(y + r) + 2)):
        for px in range(max(0, int(x - r)), min(side, int(x + r) + 2)):
            k = 1 - ((px + .5 - x) / r) ** 2 - ((py + .5 - y) / r) ** 2
            if k > 0: c = field[py * side + px]; c[0] += k * much; c[1] += k * much * heat


def dragon_fire(frame, side=24, seed=3):
    """Its fire: tongues that are thrown out of a bright core and curl. They let go of it, get thin and blue and tear into shreds."""
    rng = random.Random(seed); age = frame / 5; m = side / 2; field = [[0, 0] for _ in range(side * side)]
    if frame < 3: splat(field, side, m, m, (4.2, 4.6, 3.2)[frame], 3, 1.3 - .2 * frame)
    for j in range(6):
        a0 = TAU * (j + rng.uniform(-.25, .25)) / 6; curl = rng.uniform(1, 1.9) * (1 if j % 2 else -1) * (.3 + age); long = (m - 1) * rng.uniform(.8, 1) * (.45 + .55 * min(1, age * 2)); thick = rng.uniform(2.1, 2.9) * (1.05 - .55 * age); gap = rng.uniform(0, 1)
        for q in range(49):
            u = q / 48
            if u < age * 1.15 - .5 or (age > .65 and (u * 3 + gap) % 1 < (age - .5) * .9): continue          # the tongue lets go of the core and tears
            a = a0 + curl * u * u; far = long * u ** .8 + 1
            splat(field, side, m + math.cos(a) * far, m + math.sin(a) * far - age * 2 * u, max(.9, thick * (1 - u * .6)), .6, 1.3 - u * .7 - age * .42)
    im = Image.new("RGBA", (side, side)); p = im.load(); B = BLAZE
    for i, (much, hot) in enumerate(field):
        if much < .5: continue
        v = hot / much * (.45 + .55 * min(1, much / 2)); p[i % side, i // side] = B[5] if v > .92 else B[4] if v > .7 else B[3] if v > .5 else B[2] if v > .3 else B[1]
    tidy(im, 3)
    for j in range(5 if frame > 2 else 0):          # sparks stay
        a = TAU * rng.random(); far = (m - 3) * (.5 + .5 * rng.random()) * (.7 + .3 * age); spark(p, (side, side), int(m + math.cos(a) * far), int(m + math.sin(a) * far - age * 2), j < 2 and frame < 5, B[3])
    return im


def pictures():
    """name: (cells, directions, pictures per second, loops, varied)"""
    around = [TAU * i / 16 for i in range(16)]
    return {
        "ship": ([ship(i) for i in range(4)], 1, 6, True), "spirit": ([spirit(i) for i in range(4)], 1, 8, True), "fog": ([fog(i) for i in range(3)], 1, 1, False, True),
        "soul_wake": ([web("soul_wake", i) for i in range(7)], 1, 8),
        "dancer": ([dancer(i) for i in range(6)], 1, 9, True), "ghost_flame": ([ghost_flame(i) for i in range(4)], 1, 12, True), "wail": ([wail(i) for i in range(6)], 1, 12),
        "grave_web": ([web("grave_web", i) for i in range(10)], 1, 11),
        "dragon_head": ([dragon_head(a, g) for a in around for g in (0, 1)], 16, 1), "dragon_body": ([body(a) for a in around], 16, 1), "dragon_claw": ([body(a, 30, True) for a in around], 16, 1),
        "dragon_tail": ([tail(a) for a in around], 16, 1), "dragon_fire": ([dragon_fire(i) for i in range(6)], 1, 13),
        "dragon_web": ([web("dragon_web", i) for i in range(10)], 1, 12),
    }


def icons():
    """For cards and lists, at most 50 pixels wide and high."""
    dance = Image.new("RGBA", (44, 40)); dance.alpha_composite(ghost_flame(0), (1, 20)); dance.alpha_composite(ghost_flame(2), (31, 20)); dance.alpha_composite(dancer(1), (6, 0))
    head = dragon_head(0, 1); big = ship(0).load(); boat = Image.new("RGBA", (46, 44)); b = boat.load()
    for y in range(44):          # half as large: of every four pixels the brightest, if two of them are filled
        for x in range(46):
            four = [c for c in (big[x * 2 + i, y * 2 + j] for i in (0, 1) for j in (0, 1)) if c[3]]
            if len(four) > 1: b[x, y] = max(four, key=lambda c: (c[3] == 255, c[1]))[:3] + (255,)
    return {"GHOST+WATER": boat, "GHOST+GHOST": dance.crop(dance.getbbox()), "DRAGON+DRAGON": head.crop(head.getbbox())}
