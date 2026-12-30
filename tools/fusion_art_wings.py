"""More pictures of fused attacks for fusion_art.py: the phoenix, the tsunami and the thousand blades.

All of them are drawn by this file, nothing comes from the games. Feathers, roots of soot and engraved lines are strokes that know how thick
and how hot they are, flames, foam and spray are particles that add up in the pixels they cover, water is a bundle of stream lines."""
import functools, math, random
from PIL import Image
from fusion_art import ramp, lerp, noise, smooth
from fusion_art_tree import Wood, colonise, relaxed, tidy

TAU = math.tau
NONE = (0, 0, 0, 0)
FLAT = .72           # the ground is seen from above at an angle: this much as high as wide
FIRE = ramp("5a0c1c 9c1c14 d83c10 f87818 ffb428 ffe45c fffbd8")       # the first one is the line around it
SOOT = ((30, 16, 22, 110), (38, 20, 26, 255), (66, 28, 28, 255))
WHITE = (255, 255, 255, 255)
SEA = ramp("0c2460 1848a0 2878d8 58b0f0 a8e4ff e8f8ff")
MIST = ((28, 88, 196, 170), (40, 120, 216, 150), (88, 176, 240, 150), (168, 228, 255, 110))       # veils of water, from deep to light
STEEL = ramp("243c96 4c78d8 78a8f0 b0d8ff e4f6ff")       # the edge is blue, so that it shines
GOLD = ramp("7c4c18 d89830 ffd860 fff8c0")
HALO = (150, 200, 255, 110)


class Ink:
    """Strokes. For every pixel the stroke that covers it: how far outside its middle line the pixel lies, how thick the stroke is there
    and a number it carries (how hot, how far from the root). Strokes with a higher z lie on top, thin ones have no line around them."""
    def __init__(self, w, h): self.w, self.h = w, h; n = w * h; self.d = [9.0] * n; self.r = [0.0] * n; self.t = [0.0] * n; self.z = [-1e9] * n; self.id = [-1] * n; self.over = [False] * n
    def stamp(self, x, y, r, t, z=0.0, strand=0):
        far = r + 1.05; d, w = self.d, self.w
        for py in range(max(0, int(y - far)), min(self.h, int(y + far) + 1)):
            dy = py + .5 - y
            for px in range(max(0, int(x - far)), min(w, int(x + far) + 1)):
                dx = px + .5 - x; v = math.sqrt(dx * dx + dy * dy) - r; i = py * w + px
                if v > 1 or (v > 0 and r < .8): continue
                if d[i] > 1: self.over[i] = False
                elif strand == self.id[i]:
                    if v >= d[i]: continue
                elif z < self.z[i]: continue
                else: self.over[i] = True
                d[i] = v; self.r[i] = r; self.t[i] = t; self.z[i] = z; self.id[i] = strand
    def line(self, a, b, ra, rb, ta, tb, z=0.0, strand=0, fine=.5):
        n = max(1, math.ceil(math.hypot(b[0] - a[0], b[1] - a[1]) / fine))
        for k in range(n + 1): u = k / n; self.stamp(a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u, ra + (rb - ra) * u, ta + (tb - ta) * u, z, strand)
    def stroke(self, way, wide, heat, z=0.0, strand=0, gap=None):
        """Along a soft curve. `wide` are its radii and `heat` its numbers from the beginning to the end, `gap` a piece (from, to) that is left out."""
        way = smooth(way, 8) if len(way) > 2 else way; n = len(way) - 1
        def at(values, u): t = u * (len(values) - 1); k = min(int(t), len(values) - 2); return lerp(values[k], values[k + 1], t - k)
        for i in range(n):
            u, v = i / n, (i + 1) / n
            if gap and gap[0] < (u + v) / 2 < gap[1]: continue
            self.line(way[i], way[i + 1], at(wide, u), at(wide, v), at(heat, u), at(heat, v), z, strand)


def polar(x, y, angle, far): return (x + math.cos(angle) * far, y + math.sin(angle) * far)
def put(p, size, x, y, colour):
    if 0 <= x < size[0] and 0 <= y < size[1]: p[x, y] = colour


def spark(p, size, x, y, big, soft, core=WHITE):
    """A point of light, the larger ones with four rays."""
    for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1)) if big else ((1, 0),): put(p, size, x + i, y + j, soft)
    put(p, size, x, y, core)


def splat(field, w, h, x, y, r, much, heat=1.0, ry=None):
    ry = ry or r
    for py in range(max(0, int(y - ry)), min(h, int(y + ry) + 2)):
        for px in range(max(0, int(x - r)), min(w, int(x + r) + 2)):
            k = 1 - ((px + .5 - x) / r) ** 2 - ((py + .5 - y) / ry) ** 2
            if k > 0: c = field[py * w + px]; c[0] += k * much; c[1] += k * much * heat


def glow(w, h, parts, tones, least=.4, dense=2.6, steps=(.2, .4, .58, .76, .92)):
    """Particles (x, y, radius, heat) add up; how much there is in a pixel and how hot it is gives the tone."""
    field = [[0, 0] for _ in range(w * h)]
    for x, y, r, heat in parts: splat(field, w, h, x, y, max(.75, r), 1, heat)
    im = Image.new("RGBA", (w, h)); p = im.load()
    for i, (much, hot) in enumerate(field):
        if much < least: continue
        v = hot / much * (.3 + .7 * min(1, much / dense)); p[i % w, i // w] = tones[sum(v > s for s in steps)]
    return tidy(im, 2)


def mode(found):
    """The most common of the samples of a pixel."""
    best = max(set(found), key=found.count)
    return best if found.count(best) * 2 > len(found) or best is None else max((c for c in found if c), key=found.count) if found.count(None) * 2 < len(found) else None


def drawn(w, h, tone, fine=3):
    """Each pixel gets the colour that most of its samples have."""
    im = Image.new("RGBA", (w, h)); p = im.load(); offs = [(i + .5) / fine for i in range(fine)]
    for y in range(h):
        for x in range(w):
            c = mode([tone(x + i, y + j) for j in offs for i in offs])
            if c: p[x, y] = c
    return im


# Phoenix --------------------------------------------------------------------------------------------------------------------------
def fire_tone(heat, deep, dim=0):
    return FIRE[max(1, min(6, 1 + int((heat + .3 * min(deep, 2.2) / 2.2 - .12) * 5.99) - dim))]


def burning(f, im, dim=None):
    """Strokes as fire: white where they are hot and thick, red at their thin ends, a dark line around."""
    p = im.load(); w = f.w
    for i, d in enumerate(f.d):
        if d > 1: continue
        less = dim(f.id[i]) if dim else 0
        if d > 0: p[i % w, i // w] = FIRE[2 - less] if f.over[i] else FIRE[0]
        else: p[i % w, i // w] = fire_tone(f.t[i], -d)
    return im


def wing(f, k, x, y, arm, back, span, chord, z, strand, frame, heat=1.0):
    """From the shoulder: `arm` is where the arm points, `back` where the feathers next to the body point. Every feather is a flame of its own."""
    wrist = polar(x, y, arm, span * .42); end = polar(*wrist, lerp(arm, back, .16), span * .2); tips = []; n = 11
    for i in range(n):          # the long feathers from the tip of the wing to the body
        u = 1 - i / (n - 1); bx, by = (lerp(x, wrist[0], .2 + u * 1.6), lerp(y, wrist[1], .2 + u * 1.6)) if u < .5 else (lerp(wrist[0], end[0], u * 2 - 1), lerp(wrist[1], end[1], u * 2 - 1))
        a = lerp(back, arm, u ** 1.3 * .96); far = lerp(chord, span * .62, u ** 1.5) * (.93 + .14 * noise(i, frame, strand)); bend = (back - arm) * .12; fat = (1.75 + .5 * math.sin(u * 3)) * max(k, .6)
        way = [(bx, by), polar(bx, by, a - bend, far * .5), polar(bx, by, a - bend * .3, far * .82), polar(bx, by, a + bend * .2, far)]; cut = .66 + .2 * noise(i, frame, 7)
        f.stroke(way, [fat * .7, fat, fat * .95, fat * .62, .45], [.74 * heat, .6 * heat, .42 * heat, .26 * heat, .12 * heat], z + i * .01, strand + i, (cut, cut + .1) if k > .7 and noise(i, frame, 3) < .55 else None)
        tips.append(way[-1])
    for i in range(7):          # short feathers cover where they begin
        u = 1 - i / 6; bx, by = (lerp(x, wrist[0], u * 2), lerp(y, wrist[1], u * 2)) if u < .5 else (lerp(wrist[0], end[0], u * 2 - 1), lerp(wrist[1], end[1], u * 2 - 1))
        a = lerp(back, arm, u ** 1.3 * .9); far = lerp(chord * .5, span * .22, u)
        f.stroke([(bx, by), polar(bx, by, a, far * .6), polar(bx, by, a, far)], [1.9 * max(k, .6), 1.7 * max(k, .6), .5], [.95 * heat, .86 * heat, .6 * heat], z + .2 + i * .01, strand + 20 + i)
    f.stroke([(x, y), wrist, end], [2.2 * max(k, .6), 1.9 * max(k, .6), 1.3 * max(k, .6), .6], [1.05 * heat] * 2, z + .4, strand + 30)
    return tips


def phoenix(frame, k=1.0):
    """Flies to the left. The wings go up, out, down and out, the tail and the crest stream behind. All of it is flame."""
    w, h = round(88 * k), round(82 * k); f = Ink(w, h); y0 = 42 + (1.5, 0, -2, -.5)[frame]; s = max(k, .6)
    def at(x, y): return (x * k, y * k)
    near, far = (((-1.0, .5, 40), (-1.55, -.4, 31)), ((-.4, .45, 35), (-1.0, -.1, 31)), ((1.15, -.2, 38), (.7, -.2, 31)), ((.8, -.1, 31), (.25, -.2, 26)))[frame]
    tips = wing(f, k, *at(31, y0 - 5), far[0], far[1], far[2] * k, 18 * k, -10, 100, frame, .66)
    ends = []
    for i, (dy, long) in enumerate(((-12, 27), (12, 28), (-6, 33), (7, 34), (0, 38))):          # the tail: long quills with barbs, each ends in an eye of fire
        def quill(t): return at(46 + long * t, y0 + 1 + dy * t ** .8 + (1 + 2.6 * t) * math.sin(TAU * (t * 1.1 - frame / 4) + i * 1.9))
        f.stroke([quill(t / 6) for t in range(7)], [1.5 * s, 1.1 * s, .8, .7, .7, .8, .6], [.9, .7, .55, .45, .42, .5, .6], -5 + i * .1, 200 + i)
        for b in range(int(long * k / 2.2)):          # barbs point back, by turns up and down
            t = .16 + b * 2.2 / (long * k);
            if t > .97: break
            x, y = quill(t); nx, ny = quill(t + .03); a = math.atan2(ny - y, nx - x) + (.75 if b % 2 else -.75); far_ = (1.6 + 3.2 * t ** 1.5 * (1.25 - t)) * (1.6 if t > .7 else 1) * s
            f.line((x, y), polar(x, y, a, far_), .7, .45, .5 - .2 * t + (.3 if t > .7 else 0), .2, -5.2 + i * .1, 210 + i * 40 + b)
        f.stroke([quill(.78), quill(.86), quill(.93), quill(1)], [.7, 1.75 * s, 1.3 * s, .45], [.5, .86, .7, .4], -4 + i * .1, 250 + i); ends.append(quill(1))
    body = [at(50, y0 + 1), at(42, y0 + 1.5), at(33, y0 + 1.5), at(26, y0 - 2), at(21.5, y0 - 8), at(17, y0 - 13)]
    f.stroke(body, [1.6 * s, 4.2 * k, 5.4 * k, 3.9 * k, 2.9 * k, 2.9 * k], [.4, .5, .58, .6, .62, .66], 0, 1)
    for i in range(9 if k > .7 else 0):          # small feathers on it, like scales
        x, y = body_at = (44 - i * 2.9, y0 + (1.5 if i < 5 else 1.5 - (i - 4) * 2.3) + (1.6 if i % 2 else -1.4)); f.stroke([at(x, y), at(x + 2.6, y + .9), at(x + 4.6, y + 1.2)], [1.25, 1.1, .5], [.95, .8, .6], .1 + i * .01, 60 + i)
    for i in range(6):          # feathers on the breast and the belly
        x, y = 44 - i * 3.6, y0 + 4.4 - max(0, i - 3) * 2.6; f.stroke([at(x, y), at(x + 3.5, y + 2.4), at(x + 7, y + 2.6 + (i % 2))], [1.2 * s, 1.0, .45], [.6, .45, .25], -.5, 40 + i)
    for i, (a, long) in enumerate(((-.95, 14), (-.55, 18), (-.2, 14), (.1, 9))):          # the crest
        sway = math.sin(TAU * (.3 * i - frame / 4)) * 2; hx, hy = 17.5, y0 - 15
        f.stroke([at(hx, hy), at(*polar(hx, hy, a - .3, long * .5)), at(*polar(hx, hy + sway, a, long))], [1.3 * s, 1.15 * s, .8, .45], [.9, .7, .45, .2], .5 + i * .01, 300 + i, (.7, .8) if i % 2 == 0 and k > .7 else None)
        ends.append(at(*polar(hx, hy + sway, a, long)))
    f.stamp(*at(15, y0 - 14), 4.3 * k, .74, 1, 2)
    f.stroke([at(11.6, y0 - 14.4), at(8, y0 - 13.2), at(4.4, y0 - 11.6)], [1.9 * k, 1.2 * k, .3], [1.3, 1.3, 1.3], 1.5, 3)
    tips += wing(f, k, *at(34, y0 - 3), near[0], near[1], near[2] * k, 21 * k, 5, 400, frame)
    rnd = random.Random(4); parts = []; anchors = tips + ends
    for i in range(round(64 * s)):          # flames that are torn off, each one lives as long as the four pictures take
        x, y = anchors[i % len(anchors)]; age = (frame / 4 + rnd.random()) % 1; out = rnd.uniform(5, 14) * k; up = rnd.uniform(-5, 2) * k; size = rnd.uniform(1.1, 1.9) * s
        parts.append((x + out * age + rnd.uniform(-1, 1), y + up * age + rnd.uniform(-1.5, 1.5), size * (1 - .75 * age), .62 - .5 * age))
    im = glow(w, h, parts, FIRE[1:], .5, 2.2); burning(f, im, lambda strand: 1 if 100 <= strand < 200 else 0); p = im.load()
    x, y = at(13.3, y0 - 14.8); x, y = int(x), int(y)
    put(p, (w, h), x, y, FIRE[0])
    if k > .7: put(p, (w, h), x, y + 1, FIRE[0]); put(p, (w, h), x - 1, y, WHITE)
    for i in range(round(9 * s)):          # sparks around it
        x, y = anchors[(i * 5 + frame * 3) % len(anchors)]; x, y = int(x + (noise(i, frame, 1) - .3) * 16 * k), int(y + (noise(i, frame, 2) - .6) * 14 * k)
        if 1 < x < w - 2 and 1 < y < h - 2 and not p[x, y][3]: spark(p, (w, h), x, y, i % 3 == 0, FIRE[4], FIRE[6])
    return im


def feather(frame):
    """A burning feather that turns while it falls: its quill glows, its tip is on fire."""
    f = Ink(16, 16); a = (-.9, -.3, .3, .9)[frame]; c, s = math.cos(a), math.sin(a)
    def at(x, y): return (8 + x * c - y * s, 8 + x * s + y * c)
    def quill(t): return at(-5.6 + 10.6 * t, 1 - 2.4 * math.sin(t * 2.6) * .7)
    f.stroke([quill(t / 5) for t in range(6)], [.5, .7, .78, .78, .7, .5], [.45, .55, .65, .75, .88, 1], 1, 1)
    for b in range(9):
        t = .22 + b * .085; x, y = quill(t); nx, ny = quill(t + .04); way = math.atan2(ny - y, nx - x)
        for side in (-1, 1): f.line((x, y), polar(x, y, way + side * .95, 2.5 * math.sin(t * 2.9) ** .6 + .3), .62, .45, .36 + .5 * t, .12 + .4 * t, 0, 10 + b * 2 + side)
    tip = quill(1); parts = [(tip[0] + (noise(i, frame) - .5) * 2, tip[1] - i * 1.1, 1.5 - i * .32, 1 - i * .16) for i in range(4)]
    return burning(f, glow(16, 16, parts, FIRE[1:], .4, 1.6))


def flame(frame, w=14, h=20, seed=3, n=46):
    """A small flame on the ground: sparks that rise, lean together and go out."""
    rnd = random.Random(seed); parts = []; mx = w / 2
    for i in range(n):
        x0 = rnd.gauss(0, w * .2); rise = rnd.uniform(.55, 1) * (h - 5) * (1 - abs(x0) / w * 1.1); turn = rnd.uniform(0, TAU); size = rnd.uniform(1.5, 2.5) * w / 14; age = (frame / 4 + rnd.random()) % 1
        parts.append((mx + x0 * (1 - age) ** .8 + 1.5 * math.sin(turn + age * 5) * age, h - 2.2 - rise * age ** .85, size * (1 - .72 * age), 1.02 - .82 * age))
    for i in range(5): x = mx + (i - 2) * w * .17 + (noise(i, frame, seed) - .5) * 2; parts.append((x, h - 1.4, 1.5, .5 if i % 4 else .25))          # the ragged foot
    im = glow(w, h, parts, FIRE[1:], .5, 2.6); p = im.load()
    for x in range(w):          # no flat cut: the lowest row keeps only what burns above it
        if p[x, h - 1][3] and noise(x, seed, frame // 2) < .35: p[x, h - 1] = NONE
    return im


@functools.lru_cache(None)
def web(radius, count, goals, seed, fat, wind=.6):
    """Veins that run out from the middle and branch, seen from above at an angle: the knots, how thick each one is, how far from the middle."""
    rng = random.Random(seed); wood = Wood(); wood.add(0, 0, -1, 0)
    for i in range(count): a = TAU * (i + .25 + .5 * rng.random()) / count; wood.add(math.cos(a) * radius * .1, math.sin(a) * radius * .1, 0, group=i)
    points = []; tries = 0
    while len(points) < goals and tries < 4000:
        tries += 1; a = TAU * rng.random(); far = radius * math.sqrt(rng.uniform(.04, 1)) * (.8 + .2 * math.sin(a * 3 + seed)); x, y = math.cos(a) * far, math.sin(a) * far
        if all(math.hypot(x - u, y - v) > radius * .1 for u, v in points): points.append((x, y))
    colonise(wood, points, max(1.8, radius * .07), radius * .5, max(2.2, radius * .08), wind, radius * .16); relaxed(wood, 1)
    n = wood.tips(); most = max(n[1:]); r = [.45 + fat * ((v - 1) / max(1, most - 1)) ** .6 for v in n]
    return wood, r, max(wood.t)


def ember_trail(frame, size=(44, 32), radius=21, seed=6):
    """What the phoenix leaves on the ground: veins of embers that run out, glow, burn to soot and crumble."""
    wood, r, far = web(radius, 6, 60, seed, .8); w, h = size; mx, my = w / 2, h / 2; f = Ink(w, h); soot = Ink(w, h)
    grown = far * (.5, 1)[frame] if frame < 2 else 1e9
    for i in range(1, len(wood.x)):
        u = wood.up[i]
        if wood.t[i] > grown: continue
        a, b = (mx + wood.x[u], my + wood.y[u] * FLAT), (mx + wood.x[i], my + wood.y[i] * FLAT)
        f.line(a, b, r[u], r[i], wood.t[u], wood.t[i]); r[i] > .7 and soot.line(a, b, r[u] + 1.5, r[i] + 1.5, wood.t[u], wood.t[i], fine=1)
    im = Image.new("RGBA", size); p = im.load()
    for i in range(w * h):
        x, y = i % w, i // w; d = f.d[i]
        if d > 1:
            if 1 <= frame <= 5 and soot.d[i] <= 0 and noise(x // 2, y, 3) < (.75, .9, .9, .75, .45)[frame - 1]: p[x, y] = SOOT[0]          # burnt ground around the veins
            continue
        t = f.t[i] / far; rr = f.r[i]; cool = (0, .12, .42, .7, .95, 1.3, 1.6)[frame]; heat = 1.05 - .5 * t + .3 * min(1, -d / 1.2) - cool + .16 * math.sin(f.t[i] * .7 + frame * 1.9)
        if frame < 2 and f.t[i] > grown - 5: heat = 1.2          # the front is white
        if d > 0: tone = SOOT[1] if frame < 5 or noise(x, y, 5) < .6 else None
        elif heat > .2: tone = FIRE[max(1, min(6, int(heat * 6.2)))]
        elif frame == 6: tone = SOOT[1] if noise(x // 2, y // 2, 8) < .55 and rr > .6 else None
        elif frame == 5: tone = (SOOT[2] if heat > -.25 and rr > .9 else SOOT[1]) if noise(x // 2, y // 2, 9) < .85 or rr > .8 else None
        else: tone = SOOT[2] if heat > 0 or rr > 1.1 else SOOT[1]
        if tone: p[x, y] = tone
    tidy(im, 2)
    for i in range(1, len(wood.x)):          # sparks jump out of it
        if frame in (0, 1, 2, 3) and wood.t[i] <= grown and noise(i, frame, 4) < (.3, .22, .14, .08)[frame]:
            spark(p, size, int(mx + wood.x[i]), int(my + wood.y[i] * FLAT) - 2 - int(3 * noise(i, 6)) - frame, frame < 2 and noise(i, 2) < .4, FIRE[4], FIRE[6] if frame < 3 else FIRE[5])
    return im


# Tsunami --------------------------------------------------------------------------------------------------------------------------
def resampled(way, n):
    """n + 1 points at equal distances along the way."""
    far = [0]
    for a, b in zip(way, way[1:]): far.append(far[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    out = []; k = 0
    for i in range(n + 1):
        goal = far[-1] * i / n
        while k < len(way) - 2 and far[k + 1] < goal: k += 1
        t = (goal - far[k]) / max(1e-6, far[k + 1] - far[k]); out.append((lerp(way[k][0], way[k + 1][0], t), lerp(way[k][1], way[k + 1][1], t)))
    return out


def water(w, h, parts, least=.45, dense=2.4):
    """Foam and spray: white where there is much of it, a veil at its edge."""
    field = [[0, 0] for _ in range(w * h)]
    for x, y, r, heat in parts: splat(field, w, h, x, y, max(.75, r), 1, heat)
    im = Image.new("RGBA", (w, h)); p = im.load()
    for i, (much, hot) in enumerate(field):
        if much < least: continue
        v = hot / much * (.35 + .65 * min(1, much / dense)); p[i % w, i // w] = WHITE if v > .8 else SEA[5] if v > .6 else SEA[4] if v > .42 else SEA[3] if v > .27 else MIST[2]
    return im


def breaker(frame, k=1.0):
    """A piece of a wave that rolls to the left, seen from the side: stream lines run up its face into the roll, light stands in its crest,
    foam is torn off its back and falls from its lip."""
    w, h = round(56 * k), round(62 * k); roll = (0, 1.6, 2.6, 1.2)[frame]; b = 60; turn = TAU * frame / 4; n = 90
    face = resampled(smooth([(4, b), (18, b - 5), (27, b - 17), (26, b - 31), (16 - roll, b - 40), (6 - roll, b - 38), (3.5 - roll, b - 31 + roll)], 12), n)
    back = resampled(smooth([(55, b), (54, b - 6), (47, b - 24), (37, b - 45), (22, b - 53 - roll * .5), (8, b - 45), (3.5 - roll, b - 31 + roll)], 12), n)
    found = {}
    for j in range(81):
        q = j / 80
        for i in range(n * 2 + 1):
            u = i / (n * 2); a = min(n - 1, int(u * n)); t = u * n - a
            x = lerp(lerp(face[a][0], face[a + 1][0], t), lerp(back[a][0], back[a + 1][0], t), q) * k; y = lerp(lerp(face[a][1], face[a + 1][1], t), lerp(back[a][1], back[a + 1][1], t), q) * k
            found[int(x), int(y)] = (u, q)
    im = Image.new("RGBA", (w, h)); p = im.load(); lanes = 17 if k > .7 else 9
    for (x, y), (u, q) in found.items():
        if not (0 <= x < w and 0 <= y < h): continue
        lane = int(q * lanes); light = max(0, 1 - abs(u - .66) / .26) * (1 - q * .8); ragged = .1 * math.sin(u * 37 + q * 11 + lane) + .1 * (noise(lane, int(u * 30), 2) - .5)
        deep = .12 + .46 * (1 - q) + .62 * light - .3 * (1 - u) + ragged
        thread = noise(lane, 3) < .6 and (u * 2.5 + noise(lane, 5) - frame / 4) % 1 < .58 and q * lanes % 1 < .55 and u > .05
        if q > .95 and u < .93: tone = SEA[1] if noise(int(u * 45), 7) < .8 else SEA[3]          # the line of its back, with gaps
        elif q < .06 and u > .3: tone = SEA[5]          # the edge of the face shines
        elif thread: tone = WHITE if deep > .62 else SEA[5] if deep > .34 else SEA[4]
        elif deep > .86: tone = SEA[5]
        elif deep > .66: tone = SEA[4]
        elif deep > .5: tone = SEA[3]
        elif deep > .34: tone = MIST[2] if u < .5 else SEA[2]
        elif deep > .16: tone = MIST[1]
        else: tone = MIST[0]
        p[x, y] = tone
    rnd = random.Random(2); parts = []
    for i in range(round(150 * k)):          # foam on its back, and what the wind tears off it
        u = rnd.uniform(.4, .99); a = min(n - 1, int(u * n)); x, y = back[a]; nx, ny = back[a + 1][1] - back[a][1], back[a][0] - back[a + 1][0]; l = math.hypot(nx, ny) or 1; nx, ny = -nx / l, -ny / l
        age = (frame / 4 + rnd.random()) % 1; wob = rnd.uniform(0, TAU); torn = rnd.random() < .42; out = rnd.uniform(-1, 2.2); size = rnd.uniform(1.5, 2.9) * (.6 + .5 * u)
        if torn: parts.append(((x + nx * out + age * rnd.uniform(5, 13)) * k, (y + ny * out - age * rnd.uniform(1, 8) + 5 * age * age) * k, max(.5, size * .8 * (1 - .8 * age) * max(k, .7)), .95 - .6 * age))
        else: parts.append(((x + nx * out + .8 * math.sin(turn + wob)) * k, (y + ny * out + .8 * math.cos(turn + wob)) * k, size * max(k, .7), .75 + .3 * rnd.random()))
    lx, ly = face[-1]
    for i in range(5):          # threads that fall from the lip
        for j in range(5):
            age = (frame / 4 + j / 5 + noise(i, 9)) % 1; parts.append(((lx + 1 + i * 2.7 + age * (1.5 + i * .5)) * k, (ly + 1 + age * (9 + 3 * i) + i * .8) * k, max(.5, (1.5 - age) * max(k, .7)), 1 - .5 * age))
    for i in range(round(30 * k)):          # the foot: foam that is pushed ahead and left behind
        x = rnd.uniform(1, 55); wob = rnd.uniform(0, TAU); high = rnd.uniform(0, 1) ** 2 * (7 if x < 16 else 4)
        parts.append((x * k, (b + .4 - high + .7 * math.sin(turn + wob)) * k, rnd.uniform(1.6, 3.2) * max(k, .7) * (1 - high / 12), .6 + .45 * rnd.random()))
    im.alpha_composite(water(w, h, parts)); p = im.load()
    for x in range(w):          # the lowest row is ragged
        if noise(x, 4) < .3: p[x, h - 1] = NONE
    for i in range(round(8 * k)):
        a = min(n - 1, int((.5 + .45 * noise(i, 1)) * n)); x, y = int((back[a][0] + 6 + 12 * noise(i, frame, 2)) * k), int((back[a][1] - 5 - 9 * noise(i, frame, 3)) * k)
        if 1 < x < w - 2 and 2 < y < h - 2 and not p[x, y][3]: spark(p, (w, h), x, y, i % 3 == 0, SEA[4])
    return tidy(im, 2)


def swell(frame):
    """The same from the front or from behind: a veil of water under a ragged lip of foam, light in its crest. Pieces stand side by side,
    so everything repeats after 40 pixels."""
    w, h = 40, 54; b = 53; turn = TAU * frame / 4; im = Image.new("RGBA", (w, h)); p = im.load()
    def crest(x): return 10.5 + 1.8 * math.sin(TAU * x / 40 + turn) + 1.3 * math.sin(TAU * x * 3 / 40 - turn + 1)
    def arches(x, y, deep, n, seed): a = (x / 40 * n + seed) % 1; return y + deep * math.sin(math.pi * a) ** .7 * (.8 + .4 * noise(int(x / 40 * n + seed) % n, seed * 10)) + 1.2 * math.sin(turn + x * TAU * 2 / 40)
    strands = [(j * 4 + 2 * noise(j, 1), noise(j, 2) * TAU, noise(j, 3) * 16, 5 + int(noise(j, 4) * 6)) for j in range(10)]
    for y in range(h):
        for x in range(w):
            top = crest(x)
            if y < top: continue
            tone = SEA[4] if y < arches(x, top + 6, 5, 5, .3) else SEA[3] if y < arches(x, top + 13, 6, 4, .7) else SEA[2] if y < arches(x, 30, 5, 3, .1) else MIST[1] if y < arches(x, 41, 4, 4, .5) else MIST[0]
            if tone == SEA[2] and noise(x // 2, (y + frame * 4) // 3, 6) < .22: tone = MIST[2]          # gaps in the veil
            p[x, y] = tone
    for x0, phase, shift, long in strands:          # threads of foam that are pulled up the wall
        for y in range(14, b - 2):
            if (y + shift + frame * 4) % 16 < long + 3:
                x = round(x0 + 1.7 * math.sin(y / 6.5 + phase)) % 40
                if p[x, y][3] and y > crest(x) + 4: p[x, y] = {SEA[4]: WHITE, SEA[3]: SEA[5], SEA[2]: SEA[4], MIST[2]: SEA[4]}.get(p[x, y], SEA[3])
    rnd = random.Random(7); parts = []
    for i in range(70):          # the lip: lumps of foam, threads that run down from it, spray above it
        x = rnd.uniform(0, 40); wob = rnd.uniform(0, TAU); kind = rnd.random(); age = (frame / 4 + rnd.random()) % 1; top = crest(x)
        if kind < .5: parts.append((x + .7 * math.sin(turn + wob), top + rnd.uniform(-1.5, 2.5) + .7 * math.cos(turn + wob), rnd.uniform(2, 3.6), .7 + .4 * rnd.random()))
        elif kind < .78: parts.append((x + 1.2 * math.sin(age * 4 + wob), top + 2 + age * rnd.uniform(6, 15), 1.9 * (1 - .7 * age), .95 - .5 * age))
        else: parts.append((x + rnd.uniform(-3, 3) * age, top - 2 - age * rnd.uniform(4, 9) + 5 * age * age, 1.7 * (1 - .7 * age), 1 - .55 * age))
    for i in range(26): x = rnd.uniform(0, 40); wob = rnd.uniform(0, TAU); high = rnd.uniform(0, 1) ** 2 * 6; parts.append((x, b + .4 - high + .7 * math.sin(turn + wob), rnd.uniform(1.6, 3) * (1 - high / 11), .6 + .45 * rnd.random()))
    foam = water(w * 3, h, [(x + i * 40, y, r, heat) for x, y, r, heat in parts for i in (0, 1, 2)]).crop((40, 0, 80, h)); im.alpha_composite(foam); p = im.load()
    for x in range(w):
        if noise(x, 4) < .3: p[x, h - 1] = NONE
        for y in range(1, h - 1):          # a shade under the foam
            if p[x, y] in (SEA[4], SEA[3]) and p[x, y - 1] in (WHITE, SEA[5]) and y < crest(x) + 4 and noise(x, y, 2) < .7: p[x, y] = SEA[2]
    p[0, 2] = p[1, 2] = p[39, 3] = p[38, 3] = SEA[5]          # spray up to the edges: the piece stays as wide and as high as it is
    return im


def splash(frame):
    """Water that is thrown up as a crown of threads and falls again."""
    rnd = random.Random(5); parts = []; t = (.1, .28, .5, .74)[frame]; w = h = 34
    for i in range(11):
        a = TAU * (i + rnd.uniform(-.3, .3)) / 11; out = rnd.uniform(10, 17); up = rnd.uniform(36, 60); size = rnd.uniform(1.25, 1.75)
        for j in range(7):
            age = t - j * .035
            if age <= 0: continue
            x, y = 17 + math.cos(a) * (4 + out * age), 27 + math.sin(a) * (4 + out * age) * .45 - up * age * (1 - .03 * j) + 62 * age * age
            if y < 28 + 2.5 * noise(i, j): parts.append((x, y, size * (1 - .1 * j) * (1.1 - .45 * t) * (.72 if frame == 0 else 1), 1.05 - .13 * j - .25 * t))
    for i in range(26 if frame < 3 else 0):          # the ring it leaves on the ground
        a = TAU * i / 26; far = (6, 10, 13.5)[frame]; parts.append((17 + math.cos(a) * far, 27.5 + math.sin(a) * far * .3, (1.7, 1.4, 1.05)[frame], (.9, .7, .5)[frame] if math.sin(a) > -.3 else .45))
    return tidy(water(w, h, parts, .45, 2.0), 2)


def foam_web(frame, size=(56, 40), seed=4):
    """What the wave leaves on the ground: a net of foam with water in its meshes. The water drains, the net tears and goes."""
    w, h = size; rnd = random.Random(seed); points = []; mx, my = w / 2, h / 2
    while len(points) < 30:
        x, y = rnd.uniform(-30, 30), rnd.uniform(-30, 30)
        if all(math.hypot(x - u, y - v) > 6.5 for u, v in points): points.append((x, y))
    im = Image.new("RGBA", size); p = im.load(); keep = (1, 1, .9, .74, .54, .34, .18)[frame]; wet = (1, .8, .55, .3, 0, 0, 0)[frame]
    for py in range(h):
        for px in range(w):
            x, y = px + .5 - mx, (py + .5 - my) / FLAT; a = math.atan2(y, x); edge = 26 * (.82 + .1 * math.sin(a * 3 + seed) + .08 * math.sin(a * 7 + 1)); far = math.hypot(x, y)
            if far > edge: continue
            near = sorted((math.hypot(x - u, y - v), i) for i, (u, v) in enumerate(points))[:2]; off = (near[1][0] - near[0][0]) * .5; lane = near[0][1] * 31 + near[1][1]
            thick = (.95 if noise(lane, 1) < .4 else .6) * (1.3 if frame == 0 else 1) * (1 - .45 * (far / edge) ** 3)
            alive = noise(lane, 2) < keep and (frame < 3 or noise(lane, px // 3, py // 3) < keep + .2)
            if off < thick and alive: p[px, py] = (WHITE if (off < thick * .5 or noise(lane, 1) < .4) and frame < 4 else SEA[5] if frame < 5 else SEA[4]) if far < edge - 1.2 else SEA[4]
            elif off < thick + .75 and alive and frame < 3 and noise(lane, 3) < .5: p[px, py] = SEA[3]          # the shade of thick foam
            elif wet and far < edge * (.55 + .45 * wet) and near[0][0] < 2.2 + 3.2 * wet * (.5 + noise(near[0][1], 4)): p[px, py] = (72, 160, 240, 110) if near[0][0] > 1.5 or frame > 1 else MIST[2]
    tidy(im, 2)
    for i, (x, y) in enumerate(points):          # bubbles that burst
        if math.hypot(x, y) < 20 and noise(i, frame, 6) < (.2, .3, .3, .3, .3, .25, .2)[frame]: spark(p, size, int(mx + x + 3), int(my + y * FLAT), frame in (1, 2, 3) and i % 2 == 0, SEA[4])
    return im


# Thousand blades ------------------------------------------------------------------------------------------------------------------
def blade(angle, side=30):
    """A slender sword of light, its point ahead: a white core, steel that shines on the side the light falls on, a blue gleam around it."""
    c, s = math.cos(angle), math.sin(angle); m = side / 2; up = -(-s * -.6 + c * -.8) < 0          # is the light on the side where v is below 0
    def tone(x, y):
        dx, dy = x - m, y - m; u, v = dx * c + dy * s, -dx * s + dy * c; off = abs(v); lit = (v < 0) == up
        if -6 <= u <= 14:          # the blade
            half = 1.7 - .25 * max(0, -u) / 6 if u < 6.5 else 1.7 * max(0, 1 - ((u - 6.5) / 7.5) ** 1.7)
            if off < half:
                if off < .5 and u < 11.5: return WHITE
                if lit: return STEEL[4] if off > half - .7 or int(u + 6) % 5 else WHITE
                return STEEL[2] if off > half - .7 else STEEL[3]
            if off < half + .95 and u < 13.9: return STEEL[0] if not lit or u > 9 else STEEL[1]
        if -8.2 <= u < -6 or (off > 2.6 and -6 <= u < -5 + (off - 2.6) * .7):          # the guard, bent towards the point
            wide = 4.1
            if off < wide: return GOLD[3] if lit and off < wide - .8 and u > -7.6 else GOLD[2] if lit or off < 1.2 else GOLD[1]
            if off < wide + .9: return GOLD[0]
        if -8.9 <= u < -8.2 and off < 4.9: return GOLD[0]
        if -12.2 <= u < -8.2:          # the grip
            if off < 1.0: return STEEL[1] if int(u * 1.5) % 2 else STEEL[0]
            if off < 1.8: return STEEL[0]
        far = math.hypot(u + 12.7, v)
        if far < 1.5: return GOLD[3] if far < .7 else GOLD[2]
        if far < 2.35: return GOLD[0]
        return None
    return drawn(side, side, tone)


def star_tone(dx, dy, long, thin, small=.45):
    """Four long rays and four short ones: how deep inside the star a point lies, below 0 is outside."""
    a, b = abs(dx), abs(dy); cross = 1 - max(a, b) / long - min(a, b) / thin; c, d = abs(dx + dy) * .7071, abs(dx - dy) * .7071
    return max(cross, 1 - max(c, d) / (long * small) - min(c, d) / (thin * .8)) if small else cross


def glint(frame):
    """A star of light where a blade appears."""
    long = (3.6, 7.4, 6.4, 4.2)[frame]; thin = (1.5, 2.0, 1.3, .9)[frame]; turn = .3927 if frame == 3 else 0; c, s = math.cos(turn), math.sin(turn)
    def tone(x, y):
        dx, dy = x - 8, y - 8; dx, dy = dx * c + dy * s, -dx * s + dy * c; v = star_tone(dx, dy, long, thin); far = math.hypot(dx, dy)
        if frame == 2 and abs(far - 5.2) < .5 and v < 0 and noise(int(math.atan2(dy, dx) * 4 + 20), 3) < .6: return STEEL[2]          # a ring that breaks
        return None if v < -.12 or (v < 0 and frame == 3) else STEEL[1] if v < 0 else STEEL[3] if v < .28 else WHITE if v < .62 or frame == 3 else GOLD[3]
    return drawn(16, 16, tone)


def cut(angle, frame):
    """The mark of a cut: a hair of light runs through, stands bright and tears."""
    c, s = math.cos(angle), math.sin(angle); a, b, wide = ((-13, 1, 1.5), (-13, 13, 2.2), (-11.5, 13, 1.5), (-9, 13, .8))[frame]
    def tone(x, y):
        dx, dy = x - 15, y - 15; u, v = dx * c + dy * s, -dx * s + dy * c
        if a < u < b:
            t = (u - a) / (b - a); half = wide * math.sin(math.pi * t ** (.6 if frame < 2 else 1.4)) ** .8; off = abs(v - (-2.4 + 4.6 * (u / 13) ** 2))
            if frame == 3 and noise(int(u / 2.6 + 9), 5) < .3: return None
            if off < half * .42 or off < (.5 if frame == 3 else .34): return WHITE if frame < 3 or t > .5 else STEEL[3]
            if off < half: return STEEL[3] if frame < 3 else STEEL[2]
            if off < half + .8 and half > .5 and frame < 3: return STEEL[1] if frame else STEEL[0]
            echo = abs(v - (.6 + 3.4 * (u / 13) ** 2))          # a second, finer line beside it
            if frame in (1, 2) and echo < .4 and .25 < t < .8: return STEEL[3]
        for i in range(3 if frame in (1, 2) else 0):          # sparks at its end
            px, py = 9.5 + i * 1.6 + frame * 1.4, (-1) ** i * (3.4 + i + frame * 1.4) - 1; q = star_tone(x - 15 - (px * c - py * s), y - 15 - (px * s + py * c), 2.4 - frame * .5, .8, 0)
            if q > 0: return WHITE if q > .45 else STEEL[3]
        return None
    return drawn(30, 30, tone)


SEAL = 9          # how often the seal repeats around its middle


@functools.lru_cache(None)
def seal_lines(k=1.0, seed=3):
    """One ninth of the engraved lines: twigs that grow from the ring outwards and inwards. (x, y, parent, radius, how far from the ring)"""
    rng = random.Random(seed); half = math.pi / SEAL; out = []
    for inner in (False, True):
        wood = Wood(); wood.add(24 * k if inner else 33 * k, 0, -1, 0); points = []; tries = 0
        while len(points) < (7 if inner else 30) * (1 if k > .7 else .5) and tries < 3000:
            tries += 1; a = rng.uniform(-half, half) * .96; far = (rng.uniform(9, 21) if inner else rng.uniform(37, 57 - 9 * (abs(a) / half) ** 2)) * k
            if all(math.hypot(math.cos(a) * far - u, math.sin(a) * far - v) > 4.2 * max(k, .6) for u, v in points): points.append((math.cos(a) * far, math.sin(a) * far))
        colonise(wood, points, 2.2, 15 * max(k, .6), 2.8, .08, 5); relaxed(wood, 2); n = wood.tips(); most = max(n)
        base = len(out); out += [(wood.x[i], wood.y[i], base + wood.up[i] if wood.up[i] >= 0 else -1, .45 + (.95 if k > .7 else .4) * ((n[i] - 1) / max(1, most - 1)) ** .55, wood.t[i] + 10) for i in range(len(wood.x))]
    return out


@functools.lru_cache(None)
def seal_ink(size, k):
    """The whole seal once: lines, rings, knots. The number each stroke carries is how far it is from the nine knots on the ring."""
    w, h = size; mx, my = w / 2, h / 2; f = Ink(w, h); lines = seal_lines(k)
    def at(x, y, turn): c, s = math.cos(turn), math.sin(turn); return (mx + x * c - y * s, my + (x * s + y * c) * FLAT)
    for j in range(SEAL):
        turn = TAU * j / SEAL
        for x, y, up, r, t in lines:
            if up >= 0: f.line(at(lines[up][0], lines[up][1], turn), at(x, y, turn), lines[up][3], r, lines[up][4], t, 0, 1)
        for i in range(-20, 21):          # the ring of light, from each knot to both sides
            a = math.pi / SEAL * i / 20; f.stamp(*at(33 * k * math.cos(a), 33 * k * math.sin(a), turn), 1.3 if k > .7 else .9, abs(i) / 2, 1, 2)
        for i in range(-12, 13): a = math.pi / SEAL * i / 12; f.stamp(*at(24 * k * math.cos(a), 24 * k * math.sin(a), turn), .5, 4 + abs(i) / 2.4, 0, 1)
        for q in range(9): g = q / 8; f.stamp(*at((33 + 7 * g) * k, 0, turn), (2.0 - 1.5 * g) * max(k, .7), 1 + q, 2, 3)          # a point like that of a blade on every knot
        for q in range(7): g = q / 6; f.stamp(*at((33 - 4.5 * g) * k, 0, turn), (2.0 - 1.4 * g) * max(k, .7), 1 + q, 2, 3)
    return f


def blade_seal(frame, size=(116, 84), k=1.0):
    """The ring on the ground out of which the blades rise. 0 to 3 it grows, 4 to 7 it turns and its light runs outwards, 8 and 9 it breaks up."""
    w, h = size; mx, my = w / 2, h / 2; f = seal_ink(size, k); far = 46 * k + 10 * (k > .7); im = Image.new("RGBA", size); p = im.load()
    grown = far * (.14, .4, .7, 1)[frame] if frame < 4 else 1e9; band = far * .2; pulse = far * (.08, .36, .64, .92)[frame - 4] if 4 <= frame < 8 else None
    for i, d in enumerate(f.d):
        if d > 1 or f.t[i] > grown: continue
        x, y = i % w, i // w; rr = f.r[i]; t = f.t[i]; kind = f.id[i]
        if d > 0: tone = 0
        elif kind == 3: tone = 4 if -d > .9 else 3
        elif kind == 2: tone = 4 if -d > .55 else 3 if -d > .15 else 2
        else: tone = 2 if rr < .62 else 4 if -d > .75 else 3 if -d > .3 or rr < .8 else 2
        if frame < 4 and t > grown - 6 and tone: tone = 5
        if pulse is not None and pulse - band < t <= pulse and tone: tone = min(5, tone + (2 if t > pulse - band * .5 else 1))
        if frame >= 8:          # breaks up into points of light
            keep = noise(x, y, 31)
            if frame == 8: tone = -1 if not tone or keep > .55 else min(5, tone + 1)
            else: tone = -1 if not tone or keep > .16 or d > -.15 else 4
            if tone < 0: continue
        p[x, y] = WHITE if tone == 5 else (GOLD[2] if tone == 3 else GOLD[3]) if kind == 3 and tone in (3, 4) and frame < 8 else STEEL[tone]
    if frame < 8:
        tidy(im)
        for ring, n, long in ((28.5, 54, .5), (40, 72, .34)) if frame >= 3 and k > .7 else ():          # signs between the rings, they turn
            for i in range(n * 8):
                a = TAU * i / (n * 8); step = (i / 8 + (frame % 4) / 4 * (1 if ring < 30 else -1)) % 3
                if step < 3 * long + (0 if int(i / 8 + (frame % 4) / 4) % 9 else .5):
                    x, y = int(mx + math.cos(a) * ring), int(my + math.sin(a) * ring * FLAT)
                    if not p[x, y][3]: p[x, y] = STEEL[2] if ring < 30 else STEEL[1]
    lines = seal_lines(k)
    for j in range(SEAL):          # sparks where the light runs, and at the end those that are left
        turn = TAU * j / SEAL; c, s = math.cos(turn), math.sin(turn)
        for i, (x, y, up, r, t) in enumerate(lines):
            x, y = int(mx + x * c - y * s), int(my + (x * s + y * c) * FLAT)
            if pulse is not None and abs(t - pulse + band * .2) < 3 and noise(i, j, frame) < .2: spark(p, size, x, y - 2 - int(3 * noise(i, j, 7)), noise(i, j, 9) < .4, STEEL[3])
            elif frame < 4 and abs(t - grown) < 2.5 and noise(i, j, frame) < .3: spark(p, size, x, y - 1, noise(i, j, 9) < .3, STEEL[3])
            elif frame >= 8 and noise(i, j, frame, 12) < (.12, .08)[frame - 8]: spark(p, size, x, y - (3, 7)[frame - 8] - int(5 * noise(i, j, 3)), noise(i, j, 2) < .3, STEEL[3])
    return im


def pictures():
    """name: (cells, directions, pictures per second, loops, varied)"""
    return {
        "phoenix": ([phoenix(i) for i in range(4)], 1, 13, True), "feather": ([feather(i) for i in range(4)], 1, 9, True), "flame": ([flame(i) for i in range(4)], 1, 12, True),
        "ember_trail": ([ember_trail(i) for i in range(7)], 1, 7),
        "breaker": ([breaker(i) for i in range(4)], 1, 10, True), "swell": ([swell(i) for i in range(4)], 1, 10, True), "splash": ([splash(i) for i in range(4)], 1, 13),
        "foam_web": ([foam_web(i) for i in range(7)], 1, 8),
        "blade": ([blade(TAU * i / 32) for i in range(32)], 32, 1), "glint": ([glint(i) for i in range(4)], 1, 16), "cut": ([cut(TAU * i / 8, f) for i in range(8) for f in range(4)], 8, 18),
        "blade_seal": ([blade_seal(i) for i in range(10)], 1, 12),
    }


def cropped(im): return im.crop(im.getbbox())


def icons():
    """For cards and lists, at most 50 pixels wide and high."""
    bird = cropped(phoenix(1, .56))
    wave = breaker(0, .62)
    fan = Image.new("RGBA", (50, 50)); fan.alpha_composite(blade_seal(5, (50, 30), .42), (0, 20))
    for a in (-128, -52, -90): r = math.radians(a); fan.alpha_composite(blade(r), (round(25 + 9 * math.cos(r)) - 15, round(31 + 13 * math.sin(r)) - 15))
    solid = [*range(256)] * 3 + [255 if a else 0 for a in range(256)]
    return {"FIRE+FLYING": bird, "WATER+WATER": cropped(wave).point(solid), "STEEL+STEEL": cropped(fan).point(solid)}
