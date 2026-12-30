"""More pictures of fused attacks for fusion_art.py: the wyrmfly, the glimmer moth, the mantis and the blade beetle.

All of them are drawn by this file, nothing comes from the games. The creatures are built from limbs: every limb is drawn four times
as large, cut down to pixels and then lit from the upper left, with a dark line of its own colour around it. The grounds are a shallow
pond with reeds, a meadow at night, the raked sand of a training ground and the track of six steel feet."""
import functools, math, pathlib, random, sys
from PIL import Image, ImageChops, ImageDraw, ImageOps

sys.dont_write_bytecode = True
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from fusion_art import lerp, noise, ramp, smooth
from fusion_art_tree import put, tidy
from fusion_art_spirits import soft, veil
from fusion_art_glow import clamp
from fusion_art_shade import stage

TAU = math.tau
NONE = (0, 0, 0, 0)
WHITE = (255, 255, 255, 255)
FINE = 4
FLAT = .72           # the ground is seen from above at an angle: this much as high as wide
# From the line around it to the light.
EMERALD = ramp("06281c 0c5c40 18a06c 58dc98 c0fcd4")
DEEP = ramp("06281c 083c2c 0e6448 1c9068 58dc98")
COPPER = ramp("3c1408 8c3c14 d47430 f8b868 fff0c0")
GLASS = ((164, 246, 240, 150), (8, 88, 108, 255), (14, 112, 128, 255), (250, 150, 60, 255))          # wings: pane, rim, vein, spot
FAR_GLASS = ((96, 208, 212, 110), (10, 84, 104, 170), (14, 104, 120, 170), (212, 116, 48, 255))
FACET = ((6, 64, 84, 255), (40, 196, 208, 255), (176, 255, 248, 255), (255, 236, 130, 255))
CLAW = ((12, 92, 64, 255), (120, 232, 120, 255), (255, 232, 120, 255), (255, 252, 220, 255))
BAYER = (0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5)
DUSK = ((28, 96, 116, 110), (16, 68, 98, 150), (10, 44, 80, 170), (6, 30, 50, 255), (70, 156, 152, 255))          # rim, body, heart, blades, blades in the moonlight
HAZE = ((226, 124, 188, 110), (255, 226, 236, 150))
BANK = (22, 104, 120, 255)
WATER = ((176, 240, 232, 150), (104, 212, 226, 150), (60, 180, 212, 170), (236, 255, 250, 170))          # shallow, middle, deep, light
PAD = ramp("14543c 2c8c50 58bc5c a0e070 e0fca0")
REED = ramp("183c24 4c7c34 88b048 c4dc70 f0f8a8")
CATTAIL = ramp("38180c 6c3414 a45c24 d89444 f4cc80")
ROSE = ramp("6c1c58 c84c8c f888b4 ffc0d4 fff0f0")
MINT = ramp("14705c 54c8a0 98f0c8 d4ffe8 ffffff")
CREAM = ramp("8c5c3c e4b880 ffe4b0 fff8dc ffffff")
PLUM = (56, 10, 70, 255)
HEM = (150, 30, 118, 255)
FUR = ramp("5c2850 c88cac f4d0d4 fff0e8 ffffff")
FEELER = ((150, 84, 60, 255), (244, 196, 108, 255), (255, 240, 190, 255))
NIGHT = ((44, 40, 132, 110), (30, 24, 96, 150), (16, 12, 60, 170), (120, 128, 232, 170))          # rim, body, blades, edge
BLOOM = (((255, 140, 186, 255), (255, 214, 230, 255), (140, 30, 96, 255)), ((110, 236, 184, 255), (214, 255, 238, 255), (16, 110, 90, 255)), ((255, 224, 130, 255), (255, 250, 220, 255), (150, 96, 30, 255)))
JADE = ramp("0a3020 146c4c 30ac74 7ce0a4 d8fcdc")
FAR_JADE = ramp("0a3020 0e4836 187458 2c9c70 7ce0a4")
BELLY = ramp("0a3020 6c9c58 b4d888 e4f4b8 ffffe4")
RED = ramp("580814 b41424 f04444 ff9888 ffe0d0")
SLASH = ((16, 112, 72, 255), (64, 200, 120, 255), (150, 244, 170, 255), (236, 255, 232, 255))
SAND = ((228, 198, 134, 170), (146, 98, 54, 255), (252, 234, 184, 255), (240, 214, 150, 255), (112, 70, 40, 255), (200, 160, 100, 255))          # veil, groove, ridge, swept, deep, mark
BAMBOO = ramp("1c4c28 3c8438 78bc50 bce478 f0fcb0")
STEEL = ramp("0e1630 30426c 6a80a8 a8bcd8 e0ecf8 ffffff")
FAR_STEEL = ramp("0e1630 1e2c4c 3c5078 6a80a8 a8bcd8 e0ecf8")
BRASS = ramp("4c2c08 a06c14 e4ac30 ffe078 fffbd0")
DUST = ((132, 100, 70, 170), (204, 172, 124, 170), (236, 214, 170, 150))
SPARK = ((216, 96, 16, 255), (255, 196, 56, 255), (255, 248, 200, 255))
EARTH = ((50, 36, 40, 255), (92, 64, 50, 170), (226, 204, 160, 170))


# Limbs ----------------------------------------------------------------------------------------------------------------------------
def curve(points, step=.5):
    """Points every half pixel along a soft line."""
    line = smooth(points, 10) if len(points) > 2 else list(points); out = []
    for a, b in zip(line, line[1:]):
        n = max(1, int(math.hypot(b[0] - a[0], b[1] - a[1]) / step)); out += [(lerp(a[0], b[0], i / n), lerp(a[1], b[1], i / n)) for i in range(n)]
    return out + [line[-1]]


def closed(points, steps=6): return smooth([*points, points[0]], steps)
def turn(x, y, a, ox=0.0, oy=0.0): c, s = math.cos(a), math.sin(a); return ox + (x - ox) * c - (y - oy) * s, oy + (x - ox) * s + (y - oy) * c
def mix(a, b, t): return tuple(lerp(u, v, t) for u, v in zip(a, b))


class Shape:
    """One limb, drawn larger and cut down to a mask of whole pixels. `k`, `ox`, `oy`, `ky`: where its coordinates lie in the picture."""
    def __init__(self, size, k=1.0, ox=0.0, oy=0.0, ky=None):
        self.size = size; self.k = k; self.ky = k if ky is None else ky; self.ox = ox; self.oy = oy; self.m = Image.new("L", (size[0] * FINE, size[1] * FINE)); self.pen = ImageDraw.Draw(self.m)
    def at(self, x, y): return ((self.ox + x * self.k) * FINE, (self.oy + y * self.ky) * FINE)
    def poly(self, points): self.pen.polygon([self.at(*q) for q in points], fill=255); return self
    def oval(self, x, y, rx, ry=None):
        ry = rx if ry is None else ry; a = self.at(x - rx, y - ry); b = self.at(x + rx, y + ry)
        if b[0] - a[0] >= 1 and b[1] - a[1] >= 1: self.pen.ellipse([a[0], a[1], b[0] - 1, b[1] - 1], fill=255)
        return self
    def line(self, points, wide):
        """Along a soft line, `wide` are its widths from the beginning to the end."""
        pts = curve(points); n = max(1, len(pts) - 1)
        for i, (x, y) in enumerate(pts): q = i / n * (len(wide) - 1); j = min(int(q), len(wide) - 2); r = lerp(wide[j], wide[j + 1], q - j) / 2; self.oval(x, y, r)
        return self
    def mask(self, cut=127): return self.m.resize(self.size, Image.BOX).point(lambda v: 255 if v > cut else 0)


def shift(m, dx, dy): out = Image.new("L", m.size); out.paste(m, (dx, dy)); return out
def both(a, b): return ImageChops.multiply(a, b)
def either(a, b): return ImageChops.lighter(a, b)
def less(a, b): return ImageChops.multiply(a, ImageChops.invert(b))
def around(m): return less(either(either(shift(m, 1, 0), shift(m, -1, 0)), either(shift(m, 0, 1), shift(m, 0, -1))), m)
def inside(m): return both(both(shift(m, 1, 0), shift(m, -1, 0)), both(shift(m, 0, 1), shift(m, 0, -1)))
def mirrored(m): return either(m, ImageOps.mirror(m))
def solid(im): return im.getchannel("A").point(lambda v: 255 if v else 0)


def paint(im, m, tones, line=True, deep=1, light=True):
    """A limb with its line, lit from the upper left. tones: line, shade, body, light."""
    if line: im.paste(tones[0], None, around(m))
    im.paste(tones[2], None, m)
    low = less(m, both(shift(m, -deep, 0), shift(m, 0, -deep))); high = less(m, both(shift(m, 1, 0), shift(m, 0, 1)))
    im.paste(tones[1], None, less(low, high))
    if light: im.paste(tones[3], None, less(high, low))
    return im


def glaze(im, m, colour):
    """Lays a veil over what is there."""
    layer = Image.new("RGBA", im.size); layer.paste(colour, None, m); im.alpha_composite(layer); return im


def snapped(im):
    """Only the fixed steps of alpha."""
    r, g, b, a = im.split(); return Image.merge("RGBA", (r, g, b, a.point(lambda v: 0 if v < 56 else 110 if v < 131 else 150 if v < 161 else 170 if v < 214 else 255)))


def speckle(size, keep, seed, cell=4.0, dx=0.0, dy=0.0):
    """A mask of shreds."""
    w, h = size; m = Image.new("L", size); m.putdata([255 if soft((i % w + dx) / cell, (i // w + dy) / cell, seed) < keep else 0 for i in range(w * h)]); return m


def glint(p, size, x, y, big, tones):
    """A point of light with a coloured edge. tones: edge, body, core."""
    x, y = int(x), int(y)
    for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1)) if big else ((1, 0),): put(p, size, x + i, y + j, tones[1] if big else tones[0], True)
    if big:
        for i, j in ((2, 0), (-2, 0), (0, 2), (0, -2)): put(p, size, x + i, y + j, tones[0])
    put(p, size, x, y, tones[2], True)


def dash(im, a, b, colour): ImageDraw.Draw(im).line([round(a[0]), round(a[1]), round(b[0]), round(b[1])], fill=colour)


# Wyrmfly --------------------------------------------------------------------------------------------------------------------------
def glass_wing(im, base, angle, long, wide, lead, tones, ghost=False):
    """A long narrow pane of glass with dark veins and a coloured spot near its tip. `lead`: on which side its front edge lies."""
    bx, by = base; ux, uy = math.cos(angle), math.sin(angle); nx, ny = -uy * lead, ux * lead; tip = (bx + ux * long, by + uy * long)
    spine = [base, (bx + ux * long * .5 - nx * wide * .16, by + uy * long * .5 - ny * wide * .16), tip]
    m = Shape(im.size).line(spine, [2.4, wide * .66, wide, wide * .94, 2.6]).mask()
    if ghost: return glaze(im, m, veil(tones[0], 110))
    layer = Image.new("RGBA", im.size); layer.paste(tones[0], None, m); core = inside(m); veins = Shape(im.size)
    veins.line([(bx, by), (bx + ux * long * .5 + nx * wide * .2, by + uy * long * .5 + ny * wide * .2), (tip[0] - ux * 2, tip[1] - uy * 2)], [1.1, 1.1])
    for k in range(1, int(long / 7)):
        t = k * 7 / long; x, y = bx + ux * long * t, by + uy * long * t; veins.line([(x + nx * wide * .5, y + ny * wide * .5), (x - nx * wide * .6 - ux * 3, y - ny * wide * .6 - uy * 3)], [1, 1])
    layer.paste(tones[2], None, both(veins.mask(70), core)); layer.paste(tones[1], None, less(m, core))
    x, y = bx + ux * long * .84 + nx * wide * .22, by + uy * long * .84 + ny * wide * .22; layer.paste(tones[3], None, both(Shape(im.size).line([(x - ux * 2, y - uy * 2), (x + ux * 2, y + uy * 2)], [2.4, 2.4]).mask(90), m))
    im.alpha_composite(layer); return im


@functools.lru_cache(None)
def wyrmfly(frame):
    """Half dragon, half dragonfly, seen from the side and a little from above as it flies to the right: a big breast in the middle,
    four long narrow panes of turquoise glass that beat, a thin straight tail of rings, a dragon's head with horns and large eyes of
    many facets, short claws drawn in."""
    size = (128, 96); im = Image.new("RGBA", size); ph = TAU * frame / 6; bob = round(1.2 * math.cos(ph)); tx, ty = 84, 48 + bob
    def wings(tones, up):
        for dx, base, long, wide, lag in ((-5, 147, 52, 9.5, .9), (3, 113, 43, 8.5, 0)):
            now, was = (math.radians(base + 15 * math.sin(ph - lag - back)) for back in (0, .7)); at = (tx + dx, ty - 5 if up else ty + 1)
            if abs(now - was) > .07: glass_wing(im, at, -was if up else was, long * .97, wide, 1 if up else -1, tones, True)
            glass_wing(im, at, -now if up else now, long, wide, 1 if up else -1, tones)
    wings(FAR_GLASS, True)
    tail = [(tx - 6, ty + 1), (46, ty + 2.5), (11, ty + 4 + 1.3 * math.sin(ph))]; paint(im, Shape(size).line([(tail[2][0] + 2, tail[2][1]), (tail[2][0] - 6, tail[2][1] - 3.2)], [2, .9]).line([(tail[2][0] + 2, tail[2][1]), (tail[2][0] - 6.5, tail[2][1] + 2.8)], [2, .9]).mask(), COPPER)
    body = Shape(size).line(tail, [5.6, 4.4, 3.8, 3]).mask(); paint(im, body, EMERALD); under = both(Shape(size).line([(x, y + 1.6) for x, y in tail], [2.6, 2.2, 1.8]).mask(), body); im.paste(COPPER[2], None, under)
    rings = Shape(size); p = im.load()
    for x in range(18, 76, 7): rings.line([(x, ty - 3), (x - 1, ty + 9)], [1.1, 1.1]); put(p, size, x + 3, int(ty + 1.3 - (x - 11) * .04 - .5), EMERALD[4], True)
    rings = both(rings.mask(70), body); im.paste(EMERALD[0], None, rings)
    for x in (tx - 5, tx + 1, tx + 7):          # short claws, drawn in
        paint(im, Shape(size).line([(x, ty + 5), (x + 3.5, ty + 9.5), (x + 1, ty + 12)], [2.6, 1.9, 1.1]).mask(), DEEP); dash(im, (x + 1, ty + 12), (x - 1, ty + 13), COPPER[3])
    breast = Shape(size).oval(tx, ty, 10, 7.4).oval(tx - 3, ty - 2, 8, 6.6).line([(tx + 7, ty), (tx + 16, ty - 1)], [8, 6.4]).mask(); paint(im, breast, EMERALD, deep=2)
    im.paste(COPPER[2], None, both(Shape(size).oval(tx + 1, ty + 5, 9, 3.4).mask(), inside(breast))); im.paste(COPPER[1], None, both(Shape(size).oval(tx + 1, ty + 7, 9, 2.4).mask(), inside(breast)))
    im.paste(EMERALD[4], None, both(Shape(size).line([(tx - 8, ty - 3), (tx - 2, ty - 6), (tx + 5, ty - 5)], [1.2, 2, 1.2]).mask(), inside(breast))); p = im.load(); back = inside(breast).load()
    for y in range(ty - 5, ty + 3):          # scales
        for x in range(tx - 9, tx + 10):
            if back[x, y] and (x + (y // 2 % 2) * 2) % 4 == 0 and y % 2 == 0 and p[x, y] == EMERALD[2]: p[x, y] = EMERALD[1]; put(p, size, x - 1, y, EMERALD[3], True)
    hx, hy = tx + 19, ty - 1
    def to(points): return [(hx + u, hy + v) for u, v in points]
    gap = (1, 1.8, 2.6, 2.2, 1.4, .8)[frame]
    paint(im, Shape(size).line(to([(-3, -3.5), (-9, -8.5), (-17, -9.5)]), [3, 2, .8]).line(to([(-.5, -5), (-4.5, -12), (-11, -16)]), [2.8, 1.8, .8]).mask(), (COPPER[0], COPPER[2], COPPER[3], COPPER[4]))
    im.paste((132, 16, 28, 255), None, Shape(size).poly(to([(4, 1.5), (14, 1.2), (13, 3.4 + gap), (4, 3.4)])).mask())
    paint(im, Shape(size).poly(to([(0, 2.2), (8, 2.8), (13.5, 3.2 + gap), (12.6, 4.8 + gap), (6, 5.6 + gap * .5), (-.5, 4.8)])).mask(), COPPER)
    paint(im, Shape(size).oval(hx + 2, hy, 6.2, 5.2).poly(to([(4, -4.4), (10, -3.4), (15.4, -.6), (16, 1), (10, 2), (2, 2)])).mask(), EMERALD)
    eye = Shape(size).oval(hx + 2.5, hy - 1.5, 4.2, 3.8).mask(); im.paste(FACET[0], None, around(eye)); im.paste(FACET[1], None, eye); p = im.load(); lit = eye.load()
    for y in range(hy - 6, hy + 3):
        for x in range(hx - 2, hx + 8):
            if lit[x, y] and (x + y) % 2 == 0 and x + y < hx + hy + 2: p[x, y] = FACET[2]
            elif lit[x, y] and x - hx > 4 and y - hy > -1: p[x, y] = FACET[0]
    put(p, size, hx + 1, hy - 3, WHITE, True); put(p, size, hx + 2, hy - 3, FACET[3], True); put(p, size, hx + 14, hy - 1, EMERALD[0], True)
    for u in (10, 12.4): put(p, size, int(hx + u), int(hy + 2.4), WHITE, True)
    wings(GLASS, False)
    for dx in (-5, 3): put(p := im.load(), size, tx + dx, ty + 1, COPPER[4], True); put(p, size, tx + dx + 1, ty + 1, COPPER[2], True); put(p, size, tx + dx, ty, COPPER[2], True)
    return snapped(tidy(im, 2))


def wyrm_spark(frame, size=(48, 44)):
    """Three short curved cuts of claws in green and gold, scales fly off."""
    im = Image.new("RGBA", size); a, b = ((0, .45), (0, .82), (.04, 1), (.28, 1), (.52, 1), (.74, 1))[frame]; thick = (3.4, 4.4, 5, 3.8, 2.8, 2)[frame]; cuts, cores = Shape(size), Shape(size)
    for j, x0 in enumerate((16, 26, 36)):
        far = (.8, 1, .82)[j]
        def at(t): return (x0 + 7 - 18 * t * far + 5.5 * math.sin(math.pi * t), 22 + (t - .5) * 36 * far + (j - 1) * 1.5)
        pts = [at(lerp(a, b, i / 10)) for i in range(11)]; cuts.line(pts, [.5, thick * .7, thick, thick * .55, .5]); cores.line(pts[1:-1], [.4, thick * .4, thick * .46, .4])
    cuts, cores = cuts.mask(100), cores.mask(100)
    if frame < 4: im.paste(CLAW[0], None, around(cuts)); im.paste(CLAW[1], None, cuts); im.paste(CLAW[2], None, inside(cuts)); im.paste(CLAW[3], None, both(cores, inside(cuts)))
    else: im.paste(veil(CLAW[0], 170), None, around(cuts)); im.paste(veil(CLAW[1], 170), None, cuts); im.paste(veil(CLAW[2], 170 if frame == 4 else 110), None, inside(cuts))
    for j in range(5 if frame else 0):          # scales
        ang = TAU * (j + .3) / 5 + .7; far = (5, 10, 14, 17, 19)[frame - 1] * (.8 + .4 * noise(j, 3)); big = (2.8, 2.8, 2.5, 2.1, 1.7)[frame - 1]; x, y = 24 + math.cos(ang) * far * 1.1, 22 + math.sin(ang) * far * .9
        tones = (EMERALD, COPPER)[j % 2]; m = Shape(size).poly([(x - big * 1.2, y), (x, y - big), (x + big * 1.2, y), (x, y + big)]).mask(90)
        im.paste(tones[0], None, around(m)); im.paste(tones[3], None, m); im.paste(tones[4], None, less(m, shift(m, 1, 1)))
    return snapped(tidy(im, 2))


def edge_at(a, seed, bay=.3): return 1 - bay + bay * soft(2.2 + 1.7 * math.cos(a), 2.2 + 1.7 * math.sin(a), seed) + .06 * math.sin(a * 7 + seed)


@functools.lru_cache(None)
def pond(size, seed):
    """For every pixel how far out it lies in the pond (1 is its bank) and whether an islet stands there."""
    w, h = size; mx, my = w / 2, h / 2 + 5; q = [9.0] * (w * h); isle = [False] * (w * h)
    for y in range(h):
        for x in range(w):
            dx, dy = (x + .5 - mx) / 96, (y + .5 - my) / 60; r = math.hypot(dx, dy)
            if r < 1.1: i = y * w + x; q[i] = r / edge_at(math.atan2(dy, dx), seed); isle[i] = r > .28 and soft(x / 19, y / 13, seed + 3) > .73
    return q, isle


LILIES = ((-58, 6, 7, 1), (-30, -22, 6, 0), (8, -6, 8, 1), (40, -27, 6, 0), (56, 12, 7, 1), (-14, 30, 7, 0), (24, 33, 6, 1), (-68, -16, 5, 0), (72, -9, 5, 0), (-36, 14, 5, 0))
REEDS = ((200, 17, 3), (216, 20, 2), (233, 15, 3), (250, 21, 3), (268, 16, 2), (284, 20, 3), (301, 17, 2), (318, 20, 3), (336, 15, 2), (158, 15, 2), (24, 14, 2), (126, 12, 2), (62, 11, 2))
RIPPLES = ((-42, -6, 0), (30, 16, 2), (-8, 20, 1), (54, -14, 3), (-66, 16, 3))


@functools.lru_cache(None)
def reed_web(frame, size=(208, 150), seed=5):
    """A shallow clear pond: light plays on its floor, water lilies float, reeds bend in the wind. 0-3 it wells up from the middle,
    4-7 the light wanders (loop), 8-9 it seeps away."""
    w, h = size; mx, my = w / 2, h / 2 + 5; im = Image.new("RGBA", size); p = im.load(); grown, beat, fade = stage(frame, 4, 4); g = min(1, grown) * (1, .97, .9)[fade]; b = beat or 0
    q, isle = pond(size, seed); px, py = .45 * math.cos(TAU * b / 4), .45 * math.sin(TAU * b / 4)
    for y in range(h):
        for x in range(w):
            i = y * w + x
            if q[i] >= g or isle[i] or fade and soft(x / 9, y / 5, 40 + fade) > (.6, .46)[fade - 1]: continue
            deep = g - q[i]; v = abs(soft(x / 8 + px, y / 6 + py, 11) - soft(x / 8 - px + 40, y / 6 - py + 17, 12))
            c = WATER[0] if deep < .09 + .05 * soft(x / 6, y / 6, 3) else WATER[1] if deep < .42 + .1 * soft(x / 14, y / 10, 4) else WATER[2]
            if fade < 2 and v < .028 and deep > .05: c = WATER[3] if v > .011 else veil(WHITE, 255)
            p[x, y] = veil(c, 110) if fade else c
    water = solid(im)
    if beat is not None or frame == 3:          # rings of light
        for j, (cx, cy, lag) in enumerate(RIPPLES):
            t = (b + lag) % 4; r = 3.5 + 3.4 * t
            for k in range(int(r * 7)):
                a = TAU * k / int(r * 7)
                if noise(k * 5 // int(r * 7 / 5 + 1), j, t) < .16 + .14 * t: continue
                x, y = int(mx + cx + math.cos(a) * r), int(my + cy + math.sin(a) * r * .62)
                if 0 <= x < w and 0 <= y < h and p[x, y][3] and p[x, y][3] < 255: p[x, y] = (244, 255, 252, 255)
    im.paste(BANK if not fade else veil(BANK, 170), None, less(water, inside(water)))
    for j, (cx, cy, r, bloom) in enumerate(LILIES):
        if math.hypot(cx / 96, cy / 60) > g - .14 or fade == 2 and j % 2: continue
        r = r * min(1, .5 + frame * .2) * (1, .85, .7)[fade]; x, y = mx + cx, my + cy + (1 if (b + j) % 4 == 0 else 0); a = 2.1 + j * 1.3
        pad = less(Shape(size).oval(x, y, r, r * .7).mask(), Shape(size).poly([(x, y), (x + math.cos(a) * r * 1.4, y + math.sin(a) * r), (x + math.cos(a + .55) * r * 1.4, y + math.sin(a + .55) * r)]).mask())
        paint(im, pad, PAD); p = im.load()
        if bloom and r > 4:
            x, y = int(x - 1), int(y - 2); big = frame > 2 and not fade
            for i, k in ((1, 1), (-1, 1), (1, -1), (-1, -1)) if big else (): put(p, size, x + i, y + k, (255, 150, 196, 255), True)
            for i, k in ((2, 0), (-2, 0), (0, -2)) if big else (): put(p, size, x + i, y + k, (220, 90, 150, 255), True)
            for i, k in ((1, 0), (-1, 0), (0, 1), (0, -1)): put(p, size, x + i, y + k, (255, 226, 238, 255), True)
            put(p, size, x, y, (255, 236, 120, 255), True)
    lean = (2.2, 3.6, 5, 3.6)[b] if beat is not None else 2.5
    for a, high, count in sorted(REEDS, key=lambda r: math.sin(math.radians(r[0]))):
        a = math.radians(a); far = edge_at(a, seed) * g * .98; bx, by = mx + math.cos(a) * 96 * far, my + math.sin(a) * 60 * far; high = high * min(1, grown) ** 1.5 * (1, .7, .42)[fade]
        if high < 4: continue
        stems, heads = Shape(size), Shape(size)
        for k in range(count):
            x = bx + (0, -4.5, 5)[k]; hh = high * (1, .74, .6)[k]; bend = lean * hh / 16 * (1, 1.25, .8)[k]; top = (x + bend, by - hh)
            stems.line([(x, by + 1), (x + bend * .3, by - hh * .5), top], [1.2, 1.1, 1])
            stems.line([(x, by + 1), (x + (2.5 if k % 2 else -2.5) + bend * .4, by - hh * .4), (x + (5 if k % 2 else -4) + bend * 1.3, by - hh * .66)], [1.1, 1.5, .7])
            if k == 0 and hh > 9: heads.line([(x + bend * .62, by - hh * .68), (x + bend * .9, by - hh * .93)], [2.7, 2.7])
        paint(im, stems.mask(70), REED); paint(im, heads.mask(), CATTAIL)
    return snapped(tidy(im, 3))


# Glimmer moth ---------------------------------------------------------------------------------------------------------------------
FORE = ((1, -5), (14, -17), (32, -28), (50, -34), (58, -32), (60, -26), (55, -18), (53, -10), (46, -4), (36, 2), (20, 3), (2, 2))
HIND = ((2, 0), (18, 3), (34, 5), (41, 12), (39, 22), (32, 29), (27, 36), (28, 46), (32, 54), (30, 57), (24, 52), (20, 42), (17, 32), (10, 24), (3, 14))
STEM = ((1.5, -12), (7, -22), (15, -30), (25, -34))


@functools.lru_cache(None)
def glimmer_moth(frame, size=(128, 104), k=1.0):
    """One large moth of light seen from the front: broad wings in rose, mint and cream with moons as eye spots, two long tails,
    feelers like feathers. 0-3 it opens its wings, 4-9 it beats them slowly (loop), 10-11 it turns to glitter."""
    w, h = size; mx, my = w / 2, h * .44; im = Image.new("RGBA", size)
    s = (.26, .52, .8, 1, 1, .9, .72, .6, .72, .9, 1, 1)[frame]; bob = (0, 0, 0, 0, 0, -1, -2, -2, -1, 0, 0, 1)[frame] * k; glitter = max(0, frame - 9); sway = (0, 0, 0, 0, 0, 1.5, 3, 3.5, 2, .5, 0, 0)[frame]
    def new(): return Shape(size, k, mx, my + bob)
    def fore(q, f=1.0, o=(2, -2)): x, y = o[0] + (q[0] - o[0]) * f, o[1] + (q[1] - o[1]) * f; return (x * s, y - (1 - s) * x * .5)
    def hind(q, f=1.0, o=(4, 7)): x, y = o[0] + (q[0] - o[0]) * f, o[1] + (q[1] - o[1]) * f; x += sway * max(0, y - 28) / 26; return (x * (.25 + .75 * s), y + (1 - s) * x * .12)
    def wing(points, to, f=1.0): return mirrored(new().poly(closed([to(q, f) for q in points])).mask())
    shreds = speckle(size, (.55, .42)[glitter - 1], 20, 4.5 * k, 0, -glitter * 4) if glitter else None
    def cut(m): return both(m, shreds) if glitter else m
    for points, to, tones, spot, big in ((HIND, hind, (ROSE, CREAM, MINT), (25, 15), 5.4), (FORE, fore, (ROSE, MINT, CREAM), (38, -19), 6.8)):
        outer = cut(wing(points, to)); core = inside(outer) if not glitter else outer; paint(im, outer, (PLUM, tones[0][1], tones[0][2], tones[0][3]), line=not glitter, deep=2)
        if not glitter: im.paste(HEM, None, less(outer, inside(core)))
        veins = new(); root = to((2, 1) if to is hind else (2, -2))
        for q in points[1:-1:1]: veins.line([root, to(q)], [1, 1])
        im.paste(tones[0][1], None, both(mirrored(veins.mask(70)), core))
        for f, t in ((.72, tones[1]), (.45, tones[2])):
            m = both(cut(wing(points, to, f)), core); im.paste(t[2], None, m); im.paste(t[3], None, less(m, both(shift(m, 1, 0), shift(m, 0, 1)))); im.paste(t[1], None, less(m, both(shift(m, -1, 0), shift(m, 0, -1))))
        x, y = to(spot); rx = big * (.3 + .7 * s)          # a moon as an eye spot
        ring = mirrored(new().oval(x, y, rx, big).mask()); dark = mirrored(new().oval(x, y, rx * .8, big * .8).mask())
        moon = less(mirrored(new().oval(x, y, rx * .68, big * .68).mask()), mirrored(new().oval(x + rx * .42, y - big * .3, rx * .6, big * .6).mask()))
        im.paste((255, 208, 72, 255), None, both(cut(ring), core)); im.paste((36, 6, 56, 255), None, both(cut(dark), core)); im.paste((255, 255, 236, 255), None, both(cut(moon), core))
    p = im.load()
    def at(u, v): return mx + u * k, my + bob + v * k
    if glitter < 2:          # feelers like feathers, the furry body
        plume = cut(mirrored(new().line(list(STEM), [1.8, 8.4, 7.4, 1.4]).mask())); rib = new().line(list(STEM), [1.1, 1.1]); stem = smooth(list(STEM), 5)
        for i in range(2, len(stem) - 1, 3): (x0, y0), (x1, y1) = stem[i - 1], stem[i + 1]; rib.line([(stem[i][0] - (y1 - y0) * 2.4 - (x1 - x0), stem[i][1] + (x1 - x0) * 2.4 - (y1 - y0)), stem[i], (stem[i][0] + (y1 - y0) * 2.4 - (x1 - x0), stem[i][1] - (x1 - x0) * 2.4 - (y1 - y0))], [1, 1])
        paint(im, plume, (FEELER[0], FEELER[1], FEELER[1], FEELER[2]), line=not glitter); im.paste(FEELER[0], None, both(mirrored(rib.mask(70)), inside(plume)))
        body = new().line([(0, 2), (0, 9), (0, 17), (0, 25)], [10, 9.6, 6.4, 2])
        for i in range(10): a = TAU * i / 10; body.oval(math.cos(a) * 4.8, -3 + math.sin(a) * 3.8, 3)
        for v in (5, 9, 13, 17):
            for sx in (-1, 1): body.oval(sx * (4.6 - (v - 5) * .16), v, 1.7)
        body.oval(0, -3, 6).oval(0, -10.4, 3.8, 3.4); body = cut(body.mask()); paint(im, body, FUR, line=not glitter, deep=2)
        bands = new()
        for v in (7, 11, 15, 19): bands.line([(-5, v), (5, v)], [1, 1])
        im.paste(FUR[1], None, both(bands.mask(70), inside(body))); p = im.load()
        if not glitter and k > .6:
            for sx in (-1, 1): x, y = at(sx * 2.6 - .5, -11); put(p, size, int(x), int(y), PLUM, True); put(p, size, int(x), int(y) + 1, PLUM, True)
    if frame >= 4:          # glitter trickles from the wings
        for j in range((14, 40, 30)[glitter] if k > .6 else 0):
            t = ((frame - 4) + j * 5) % 6 if not glitter else glitter + j % 3; u = (noise(j, 31) - .5) * (104 if not glitter else 116); v = (-16 + noise(j, 32) * 30 if not glitter else -30 + noise(j, 32) * 70) + t * 4.2 + abs(u) * .1
            if abs(u) < 8 and not glitter: continue
            x, y = at(u * (.5 + .5 * s), v); glint(p, size, x, y, (j + t) % 3 == 0, BLOOM[j % 3][2:] + BLOOM[j % 3][:2])
    if glitter: im.putalpha(im.getchannel("A").point(lambda v: 0 if not v else 170 if glitter == 1 else 110)); p = im.load(); [glint(p, size, mx + (noise(j, 41) - .5) * 112 * k, my - 30 + noise(j, 42) * 76, j % 3 > 0, BLOOM[j % 3][2:] + BLOOM[j % 3][:2]) for j in range(24)]
    return snapped(tidy(im, 3))


def glimmer_dust(frame, size=(44, 40), seed=6):
    """A breath of glitter that drifts to the right: fine grains and small stars of light in a soft haze, dense at the front,
    thinning out behind."""
    w, h = size; im = Image.new("RGBA", size); p = im.load(); ph = TAU * frame / 6
    def axis(x): return 20 + 3.2 * math.sin(x / 7 - ph) * (1 - x / w)
    def half(x): u = x / (w - 1); return (2.5 + 10.5 * u ** 1.2) * (math.sqrt(max(0, 1 - ((u - .78) / .22) ** 2)) if u > .78 else 1)
    for y in range(h):
        for x in range(w):
            far = half(x)
            if far < 1: continue
            d = abs(y + .5 - axis(x)) / far; th = (BAYER[(y + frame) % 4 * 4 + (x + frame * 2) % 4] + .5) / 16; dense = (1 - d * d) * (.2 + .8 * x / w) * (.8 + .4 * soft((x + frame * 3) / 6, y / 5, seed))
            if d < 1 and dense > .1 + .5 * th: p[x, y] = HAZE[1] if dense > .5 + .3 * th else HAZE[0]
    for j in range(30):          # grains
        if (frame + j) % 6 >= 4: continue
        x = int(3 + noise(j, seed, 1) ** .6 * 38); y = int(axis(x) + (noise(j, seed, 2) - .5) * 1.7 * half(x)) + ((frame + j) % 2); tones = BLOOM[j % 3]
        put(p, size, x, y, tones[1] if j % 2 else WHITE, True); put(p, size, x - 1, y, tones[0], True)
        if j % 4 == 0: put(p, size, x, y + 1, tones[2], True)
    for j in range(7):          # stars of light
        x = int(8 + noise(j, seed, 5) ** .7 * 30); y = int(axis(x) + (noise(j, seed, 6) - .5) * 1.4 * half(x)); t = (frame + j * 2) % 6; tones = BLOOM[j % 3]
        if t < 4: glint(p, size, x, y, t in (0, 1, 2), (tones[0] if t == 1 else NONE, tones[1] if t else tones[0], WHITE))
        if t == 1 and j % 2 == 0:
            for i, k in ((3, 0), (-3, 0), (0, 3), (0, -3)): put(p, size, x + i, y + k, tones[0])
    return snapped(tidy(im, 2))


def glimmer_hit(frame, size=(44, 44)):
    """A star of light opens, two slivers of moon turn away from it, glitter is left."""
    im = Image.new("RGBA", size); mx = my = 22; far = (6, 13, 19, 15, 0, 0)[frame]; a0 = .3 + frame * .32
    if frame < 5:          # the slivers of the moon
        for way in (0, 1):
            a = a0 + math.pi * way; r = (5, 8, 11, 12, 12)[frame]; d = (4, 8.5, 12.5, 15, 17)[frame]; x, y = mx + math.cos(a) * d, my + math.sin(a) * d
            m = less(Shape(size).oval(x, y, r).mask(), Shape(size).oval(x - math.cos(a) * r * (.34, .3, .26, .18, .12)[frame], y - math.sin(a) * r * .3, r).mask())
            if frame < 3: im.paste(BLOOM[1][2], None, around(m)); im.paste(BLOOM[1][0], None, m); im.paste(BLOOM[1][1], None, inside(m))
            else: im.paste(veil(BLOOM[1][2], 170), None, m); im.paste(veil(BLOOM[1][0], 170 if frame == 3 else 110), None, inside(m) if frame == 3 else m)
    if far:
        star = [(mx + math.cos(TAU * i / 8 + .1) * far * (1, .2)[i % 2] * (1, 1, .62, 1)[i // 2 % 4 if i % 2 == 0 else 0], my + math.sin(TAU * i / 8 + .1) * far * (1, .2)[i % 2] * (1, 1, .62, 1)[i // 2 % 4 if i % 2 == 0 else 0]) for i in range(8)]
        m = Shape(size).poly(star).mask(100); im.paste(ROSE[1], None, around(m)); im.paste(ROSE[3] if frame < 3 else ROSE[2], None, m); im.paste(WHITE, None, inside(m))
    p = im.load()
    for j in range(9 if frame else 0):
        a = TAU * j / 9 + .5; d = (0, 9, 14, 17, 19, 20)[frame] * (.78 + .3 * noise(j, 4))
        if frame == 5 and j % 2: continue
        glint(p, size, mx + math.cos(a) * d, my + math.sin(a) * d * .92, j % 2 == 0 or frame == 4, BLOOM[j % 3][2:] + BLOOM[j % 3][:2])
    return tidy(im, 2)


@functools.lru_cache(None)
def meadow(size, seed):
    """For every pixel how far out it lies in the patch of night, where its tufts of grass stand and where its flowers."""
    w, h = size; mx, my = w / 2, h / 2 + 2; q = [9.0] * (w * h)
    for y in range(h):
        for x in range(w):
            dx, dy = (x + .5 - mx) / 96, (y + .5 - my) / 64; r = math.hypot(dx, dy)
            if r < 1.1: q[y * w + x] = r / edge_at(math.atan2(dy, dx), seed, .16)
    rng = random.Random(seed); tufts, spots = [], []
    for _ in range(6000):
        a = TAU * rng.random(); r = math.sqrt(rng.uniform(.01, .9)); x, y = int(mx + math.cos(a) * r * 92), int(my + math.sin(a) * r * 60)
        if len(spots) < 14 and q[y * w + x] < .78 and y > 14 and all(abs(x - u) > 26 or abs(y - v) > 17 for u, v, *_ in spots): spots.append((x, y, len(spots) % 3, (2, 1, 0, 1, 2, 0, 1)[len(spots) % 7], rng.randrange(4), q[y * w + x]))
        elif len(tufts) < 46 and q[y * w + x] < .9 and all(abs(x - u) > 10 or abs(y - v) > 7 for u, v, *_ in tufts): tufts.append((x, y, rng.uniform(-1.6, 1.6), q[y * w + x]))
    return q, tufts, spots


HEADS = (((0, 0, 1),), ((0, 0, 2), (1, 0, 1), (-1, 0, 1), (0, 1, 1), (0, -1, 1)),
         ((0, 0, 2), (1, 0, 1), (-1, 0, 1), (0, 1, 1), (0, -1, 1), (2, 0, 0), (-2, 0, 0), (0, 2, 0), (0, -2, 0), (1, 1, 0), (-1, 1, 0), (1, -1, 0), (-1, -1, 0)),
         ((0, 0, 2), (1, 0, 2), (-1, 0, 2), (0, 1, 2), (0, -1, 2), (2, 0, 1), (-2, 0, 1), (0, 2, 1), (0, -2, 1), (1, 1, 1), (-1, 1, 1), (1, -1, 1), (-1, -1, 1), (3, 0, 0), (-3, 0, 0), (0, 3, 0), (0, -3, 0), (2, 2, 0), (-2, 2, 0), (2, -2, 0), (-2, -2, 0), (2, 1, 0), (-2, 1, 0), (2, -1, 0), (-2, -1, 0), (1, 2, 0), (-1, 2, 0), (1, -2, 0), (-1, -2, 0)))


@functools.lru_cache(None)
def glimmer_web(frame, size=(200, 144), seed=14):
    """A soft round meadow at night: a patch of deep blue green with a feathered rim, tufts of grass that lean every which way,
    flowers of three sizes that glow, open and close over circles of light, pollen that drifts. 0-3 the night spreads, 4-7 the
    flowers breathe (loop), 8-9 dawn."""
    w, h = size; im = Image.new("RGBA", size); p = im.load(); grown, beat, fade = stage(frame, 4, 4); g = min(1, grown); b = beat or 0; q, tufts, spots = meadow(size, seed)
    for y in range(h):
        for x in range(w):
            d = g - q[y * w + x]
            if d <= 0: continue
            th = (BAYER[y % 4 * 4 + x % 4] + .5) / 16
            if d < .16 and d / .16 < th or fade and th < (.38, .7)[fade - 1]: continue
            zone = 0 if d < .16 + .08 * th else 1 if d < .4 + .12 * th or soft(x / 22, y / 15, seed + 3) > .62 else 2
            p[x, y] = veil(DUSK[zone], 110) if fade == 2 else DUSK[zone]
    def level(lag, big):
        open_ = (0, 1, 2, 1)[(b + lag) % 4] if beat is not None else (0, 0, 0, 1)[frame] if not fade else 0
        return open_, ((0, 1, 2), (1, 2, 3), (1, 2, 3))[big][open_]
    for j, (x, y, kind, big, lag, far) in enumerate(spots):          # circles of light under the flowers
        if far > g - .08 or fade == 2: continue
        open_, n = level(lag, big); rx = (5, 7, 10)[big] * (.55, .8, 1)[open_] + 1; ry = rx * .56
        for k in range(int(-ry), int(ry) + 1):
            for i in range(int(-rx), int(rx) + 1):
                v = (i / rx) ** 2 + (k / ry) ** 2
                if v <= 1 and 0 <= x + i < w and 0 <= y + 3 + k < h and (v < .62 or (i + k) % 2 == 0): p[x + i, y + 3 + k] = veil(BLOOM[kind][1], 150) if v < .34 and open_ else veil(BLOOM[kind][0], 150 if v < .62 and open_ == 2 else 110)
    pen = ImageDraw.Draw(im)
    for j, (x, y, lean, far) in enumerate(tufts):
        if far > g - .07 or fade and j % (4 - fade) == 0: continue
        for i in range(3): tall = 4 + (i * 7 + j) % 4; pen.line([x + i - 1, y, round(x + i - 1 + lean * (1 + i * .5) + (i - 1) * 1.5), y - tall], fill=veil(DUSK[4 if i == j % 3 else 3], 170) if fade == 2 else DUSK[4 if i == j % 3 else 3])
    p = im.load()
    for j, (x, y, kind, big, lag, far) in enumerate(spots):
        if far > g - .08 or fade == 2 and j % 2: continue
        open_, n = level(lag, big); tones = BLOOM[kind]; top = y - 1 - big
        for k in range(top + 1, y + 3): put(p, size, x, k, (40, 120, 84, 255), True)
        for i, k, tone in HEADS[n]: put(p, size, x + i, top + k, (tones[0], tones[1], WHITE)[tone] if n else tones[0], True)
        if not n: put(p, size, x - 1, top, tones[2], True); put(p, size, x, top - 1, tones[0], True)
    if beat is not None:          # pollen
        for j, (x, y, kind, big, lag, far) in enumerate(spots):
            t = (b + lag + 2) % 4; x += (-4, 3, 6, 1)[(j + t) % 4] + j % 3 - 1; y -= 6 + big * 2 + t * 4
            if y > 2: glint(p, size, x, y, t == 1, (BLOOM[kind][2], BLOOM[kind][0], BLOOM[kind][1]))
    return snapped(tidy(im, 2))


# Mantis ---------------------------------------------------------------------------------------------------------------------------
GUARD = ((9, 7), (20, -9), (31, 0))          # elbow, wrist and tip of an arm, seen from its shoulder
REACH = ((11, 2), (27, -4), (45, -11))
DRAWN = ((5, 10), (13, -4), (19, 8))
KATA = (GUARD, None, REACH, None, DRAWN, None)


def pose(i):
    i %= 6
    if KATA[i]: return KATA[i]
    a, b = KATA[i - 1], KATA[(i + 1) % 6]; return tuple(mix(u, v, .55) for u, v in zip(a, b))


@functools.lru_cache(None)
def mantis(frame, size=(112, 112)):
    """A tall mantis that stands upright in a fighting stance, seen from the side, jade green with a red headband. 0-3 it rises,
    4-9 its arms go through their forms (loop), 10-11 it leaves in a whirl of leaves."""
    w, h = size; im = Image.new("RGBA", size); rise = (.42, .66, .88, 1)[frame] if frame < 4 else 1; gone = max(0, frame - 9); t = (frame - 4) % 6; ph = TAU * t / 6
    lean = (0, 1, 2, 1, -1, -1)[t] if 4 <= frame < 10 else 0
    def new(): return Shape(size, 1, 0, 108 * (1 - rise), rise)
    shreds = speckle(size, (.52, .36)[gone - 1], 70, 3, 0, gone * 6) if gone else None
    def lay(shape, tones, cut=127, **more):
        m = shape.mask(cut); m = both(m, shreds) if gone else m; paint(im, m, tones, **more); return m
    hip = (50, 64); neck = (63 + lean, 30); head = (68 + lean * 1.4, 21)
    def leg(a, knee, foot, tones):
        shin = (lerp(knee[0], foot[0], .5) + (1.8 if foot[0] > knee[0] else -1.8), lerp(knee[1], foot[1], .5))
        lay(new().line([a, knee], [4.8, 3.4]).line([knee, shin, foot], [3.2, 2.4, 1.6]).line([foot, (foot[0] + 4.5, foot[1] + .6)], [1.7, 1.1]), tones)
    def arm(shoulder, i, tones):
        e, wr, tip = ((shoulder[0] + u, shoulder[1] + v) for u, v in (pose(i) if 4 <= frame < 10 else DRAWN)); far = math.hypot(tip[0] - wr[0], tip[1] - wr[1]); ux, uy = (tip[0] - wr[0]) / far, (tip[1] - wr[1]) / far; nx, ny = -uy, ux
        lay(new().line([shoulder, e], [4.6, 3.8]), tones)
        blade = new().line([wr, (lerp(wr[0], tip[0], .5) - nx * 3.4, lerp(wr[1], tip[1], .5) - ny * 3.4), tip], [4.6, 3.6, .8])
        for u in (.22, .44, .66): x, y = lerp(wr[0], tip[0], u) - nx * (2 + 2.4 * math.sin(math.pi * u)), lerp(wr[1], tip[1], u) - ny * (2 + 2.4 * math.sin(math.pi * u)); blade.poly([(x - ux * 1.7, y - uy * 1.7), (x + nx * 4.6 + ux, y + ny * 4.6 + uy), (x + ux * 1.9, y + uy * 1.9)])
        lay(blade, (tones[0], tones[2], tones[3], tones[4]))
        lay(new().line([e, wr], [3.8, 6.6, 4.4]), tones, deep=2); lay(new().oval(e[0], e[1], 1.5), BELLY, 100, line=False)
    leg((54, 66), (77, 71), (85, 108), FAR_JADE); leg((47, 66), (37, 57), (41, 108), FAR_JADE)
    arm((66 + lean, 36), t + 3, FAR_JADE)
    lay(new().line([(52, 64), (40, 71), (28, 80), (15, 90)], [6, 14.5, 13, 2.5]), JADE, deep=2)          # the hind body
    lay(new().line([(51, 67), (41, 76), (29, 85), (18, 91)], [2, 6.5, 5.5, 1]), BELLY, line=False)
    rings = new()
    for x, y in ((43, 70), (36, 75), (29, 80), (23, 85)): rings.line([(x, y), (x + 4, y + 8)], [1.1, 1.1])
    if not gone: im.paste(JADE[1], None, both(rings.mask(70), solid(im)))
    lay(new().line([(54, 58), (42, 64), (28, 73), (12, 86)], [3, 7, 6.5, 1.2]), (JADE[0], JADE[2], JADE[3], JADE[4]))          # its wings, folded
    leg((52, 68), (68, 75), (72, 108), JADE); leg((48, 68), (28, 60), (23, 108), JADE)
    lay(new().line([hip, (56 + lean * .4, 47), neck], [10.5, 7.4, 5.6]), JADE, deep=2)
    lay(new().line([(55, 62), (59.5 + lean * .4, 47), (65.5 + lean, 33)], [3, 2.4, 1.4]), BELLY, line=False)
    hx, hy = head
    lay(new().line([(hx - 1, hy - 7), (hx - 9, hy - 16), (hx - 21, hy - 18 + math.sin(ph))], [1.4, 1.2, 1]).line([(hx + 2, hy - 7), (hx - 2, hy - 18), (hx - 12, hy - 20.5 + math.cos(ph))], [1.4, 1.2, 1]), (JADE[0], JADE[1], JADE[2], JADE[2]), 90)
    for j, (dy, long) in enumerate(((2, 22), (-3, 18))):          # the tails of the headband
        wave = math.sin(ph + j * 1.4) * 3
        lay(new().line([(hx - 8, hy - 4), (hx - 8 - long * .5, hy - 4 + dy + wave), (hx - 8 - long, hy - 3 + dy * 2.4 - wave)], [2.8, 3.2, 1.8]), RED)
    def face(points): return [(hx + u * 1.3, hy + v * 1.3) for u, v in points]
    lay(new().poly(closed(face([(-6, -6), (1, -7.5), (8, -4.5), (6.5, 2), (4, 7), (1.5, 7), (-3, 1)]), 5)), JADE)
    lay(new().poly(face([(-6.5, -5), (2, -6.6), (8, -3.8), (7.6, -1.2), (2, -3.8), (-6.2, -2.2)])), RED)
    lay(new().oval(hx + 4.8, hy + 1.6, 3.5, 3.1), (JADE[0], (236, 200, 80, 255), (255, 240, 150, 255), (255, 255, 230, 255)))
    if not gone: p = im.load(); y = int(108 * (1 - rise) + (hy + 2) * rise); put(p, size, int(hx + 5.8), y, JADE[0], True); put(p, size, int(hx + 6.8), y, JADE[0], True); put(p, size, int(hx + 5.8), y + 1, JADE[0], True)
    arm((62 + lean, 39), t, JADE)
    p = im.load()
    if frame < 4 or gone:          # leaves whirl around it
        for j in range(12):
            a = TAU * j / 12 + frame * .9; far = (30, 26, 20, 14, 0, 0, 0, 0, 0, 0, 24, 34)[frame] * (.6 + .6 * noise(j, 8)); x, y = 52 + math.cos(a) * far, 62 - (j % 5) * 9 + math.sin(a) * far * .5 + (0 if not gone else -gone * 4)
            if y > 106: continue
            m = Shape(size).line([(x - 3 * math.cos(a * 2), y - 2 * math.sin(a * 2)), (x + 3 * math.cos(a * 2), y + 2 * math.sin(a * 2))], [1, 2.8, 1]).mask(90); im.paste(BAMBOO[0], None, around(m)); im.paste(BAMBOO[3 if j % 2 else 2], None, m)
    return tidy(im, 3)


def sweep(t): x = lerp(3, 62, t) + 7 * math.sin(math.pi * t); y = lerp(3, 55, t ** 1.2) - 7 * math.sin(math.pi * t); return x, y


def mantis_strike(frame, size=(72, 56)):
    """Two scythes strike from both sides and cross, their paths stay behind as arcs of green and white light."""
    im = Image.new("RGBA", size); a, b = ((0, .12), (0, .26), (.04, 1), (.2, 1), (.4, 1), (.56, 1), (.7, 1), (.82, 1))[frame]; thick = (3.4, 4.6, 5.6, 4.4, 3.4, 2.8, 2.4, 2)[frame]
    arcs, cores, blades = Shape(size), Shape(size), Shape(size)
    for way in (1, -1):
        def at(t): x, y = sweep(t); return (36 + way * (x - 36), y)
        pts = [at(lerp(a, b, i / 12)) for i in range(13)]; arcs.line(pts, [.6, thick * .6, thick, thick * (.9 if frame < 3 else .5), 1 if frame < 3 else .6]); cores.line(pts[2:], [.4, thick * .36, thick * .5, .5])
        if frame < 3:          # the scythe itself, ahead of its path
            tip, back = at(b + .1), at(b - .02); far = math.hypot(tip[0] - back[0], tip[1] - back[1]) or 1; ux, uy = (tip[0] - back[0]) / far, (tip[1] - back[1]) / far; nx, ny = -uy * way, ux * way
            blades.line([back, (lerp(back[0], tip[0], .5) + nx * 3, lerp(back[1], tip[1], .5) + ny * 3), tip], [4.6, 4, .8])
    arcs, cores = arcs.mask(100), cores.mask(100)
    im.paste(SLASH[0] if frame < 6 else veil(SLASH[0], 170), None, around(arcs)); im.paste(SLASH[1] if frame < 6 else veil(SLASH[1], 170), None, arcs); im.paste(SLASH[2] if frame < 6 else veil(SLASH[2], 170), None, inside(arcs))
    if frame < 6: im.paste(SLASH[3], None, both(cores, inside(arcs)))
    if frame < 3: paint(im, blades.mask(), (JADE[0], JADE[1], JADE[3], JADE[4]))
    p = im.load()
    if frame in (2, 3):          # where they cross
        x, y = sweep(.5); y = int(y); long = (11, 7)[frame - 2]; m = Shape(size).poly([(36 - long, y), (36, y - 1.8), (36 + long, y), (36, y + 1.8)]).poly([(36, y - long), (37.6, y), (36, y + long), (34.4, y)]).mask(100); im.paste(SLASH[2], None, around(m)); im.paste(WHITE, None, m)
    for j in range(8 if frame >= 2 else 0):          # splinters of light
        t = frame - 2; ang = TAU * j / 8 + .4; far = 8 + t * 4.4 * (.7 + .5 * noise(j, 2)); x, y = 36 + math.cos(ang) * far * 1.2, 30 + math.sin(ang) * far * .8
        if y < 52 and t < 4 and (t < 2 or j % 2 == 0): glint(p, size, x, y, True, (SLASH[0], SLASH[2], WHITE))
    return snapped(tidy(im, 2))


SWEEPS = ((-8, 70, 96, -2.2, -1.15, 6), (50, -20, 62, .9, 2.1, 6), (-60, -70, 50, .7, 1.75, 5), (-30, 95, 70, -1.45, -.75, 5))
LEAVES = ((-60, -20, .4), (-22, 26, 2.2), (26, -34, 1.2), (58, 14, 2.9), (-6, -8, .9), (-76, 12, 1.9), (44, 36, .2), (76, -18, 2.5), (4, 44, 1.5))


@functools.lru_cache(None)
def raked(size, seed):
    """For every pixel of the training ground: which line of the rake it lies on and how far from it, and which sweep of a foot
    has wiped it: (sweep, how far along it, how far from its middle line, half its width)."""
    w, h = size; mx, my = w / 2, h / 2; rows = [None] * (w * h); wiped = [None] * (w * h)
    for y in range(h):
        for x in range(w):
            v = 0.0; dx = x + .5 - mx; i = y * w + x
            for _ in range(3): v = (y + .5 - my - 2.5 * math.sin(x / 15 + 1.3) - 5 * math.sin(x / 34 + .22 * v)) / 5
            n = round(v); far = 100 * math.sqrt(max(0, 1 - (n / 13.4) ** 2)) * (.74 + .26 * noise(n, seed, 1 if dx < 0 else 2))
            if abs(dx) < far: rows[i] = (n, (v - n) * 5, abs(dx) / far)
            for j, (cx, cy, r, a0, a1, wide) in enumerate(SWEEPS):
                ex, ey = dx - cx, (y + .5 - my - cy) / FLAT; a = math.atan2(ey, ex)
                if not a0 < a < a1: continue
                t = (a - a0) / (a1 - a0); half = wide * math.sin(math.pi * t) ** .7; d = math.hypot(ex, ey) - r
                if abs(d) < half: wiped[i] = (j, t, d, half)
    return rows, wiped


@functools.lru_cache(None)
def dojo_web(frame, size=(208, 150), seed=3):
    """The raked sand of a training ground: long lines of the rake with torn ends, wiped by the long sweeps of feet, leaves of bamboo
    drift over it. 0-3 the lines run out from the middle, 4-7 a sheen wanders along them (loop), 8-9 the wind takes it."""
    w, h = size; mx, my = w / 2, h / 2; im = Image.new("RGBA", size); p = im.load(); grown, beat, fade = stage(frame, 4, 4); g = min(1, grown); b = beat or 0; rows, wiped = raked(size, seed)
    for y in range(h):
        for x in range(w):
            i = y * w + x; c = None; row = rows[i]; mark = wiped[i]
            if mark and mark[1] < g * 1.25 - .2 + mark[0] * .04 and math.hypot((x - mx) / 104, (y - my) / 72) < g:
                j, t, d, half = mark; lines = (-half * .55, 0, half * .55) if half > 2.2 else (0,)
                c = SAND[4] if any(abs(d - o) < .6 for o in lines) else SAND[2] if any(.6 <= o - d < 1.6 for o in lines) else veil(SAND[3], 170) if half > 1.2 else None
            elif row and row[2] < g and abs(row[0]) < 14 * g + .5:
                n, off, far = row
                if -.5 <= off < .5: c = SAND[1]
                elif -1.5 <= off < -.5: c = WHITE if beat is not None and (x * .5 + n * 7 - b * 13) % 52 < 9 else SAND[2]
                elif soft(x / 16, n * 1.7, seed + 4) > .36 and far < .9: c = SAND[0]
            if c and fade:
                if soft(x / 18, y / 3.4, 50 + fade) > (.6, .46)[fade - 1]: c = None
                elif fade == 2 or c[3] < 255: c = veil(c, 170 if fade == 1 and c[3] == 255 else 110)
                else: c = veil(c, 170)
            if c: p[x, y] = c
    for j, (x, y, a) in enumerate(LEAVES):          # leaves of bamboo
        if math.hypot(x / 98, y / 66) > g or fade == 2 and j % 2: continue
        ph = TAU * (b / 4) + j * 1.7; x, y = mx + x + 3.5 * math.cos(ph), my + y + 2 * math.sin(ph) - fade * 3; a += .5 * math.sin(ph + 1); ux, uy = math.cos(a) * 5.5, math.sin(a) * 4
        m = Shape(size).line([(x - ux, y - uy), (x + uy * .2, y - ux * .2), (x + ux, y + uy)], [.9, 3.3, 2.6, .7]).mask(100)
        glaze(im, shift(m, 2, 3), (70, 44, 30, 110)); paint(im, m, BAMBOO); im.paste(BAMBOO[4], None, Shape(size).line([(x - ux * .6, y - uy * .6), (x + ux * .5, y + uy * .5)], [.8, .8]).mask(60))
    return snapped(tidy(im, 3))


# Blade beetle ---------------------------------------------------------------------------------------------------------------------
SHELL = ((12, 45), (13, 33), (23, 22), (39, 17), (54, 19), (62, 27), (64, 38), (61, 49), (48, 53), (28, 54), (16, 51))
NECK = ((61, 25), (70, 22.5), (78, 28), (80.5, 38), (78, 48), (66, 51), (60, 47), (61.5, 35))
SKULL = ((77, 30.5), (84, 31), (88.5, 36), (87.5, 43.5), (81, 47), (77, 43))


@functools.lru_cache(None)
def blade_beetle(frame, size=(104, 72)):
    """A huge stag beetle of polished steel that charges to the right, seen from the side: its jaws are two blades with teeth, its
    plates blue grey with joints of brass, six legs run, dust rises at its feet."""
    w, h = size; im = Image.new("RGBA", size); ph = TAU * frame / 6; bob = (0, -1, -1, 0, -1, -1)[frame]; bite = (2.4, 1.2, 0, .6, 1.6, 2.6)[frame]
    def new(): return Shape(size, .9, 1, 7 + bob)
    def to(x, y): return 1 + .9 * x, 7 + .9 * y + bob
    def leg(hip, reach, phase, tones):
        hip = to(*hip); fx = hip[0] + reach + 6.5 * math.cos(phase); fy = 70.6 - max(0, 4.5 * math.sin(phase)); knee = (lerp(hip[0], fx, .55) + (2 if reach >= 0 else -2), min(hip[1], fy) - 6 + (3 if reach == 0 else 0))
        s = Shape(size).line([hip, knee], [4, 3]).line([knee, (fx, fy - 1)], [2.8, 1.6]).line([(fx, fy - 1), (fx + 3, fy - .4)], [1.6, 1.2]); paint(im, s.mask(), tones)
        paint(im, Shape(size).oval(knee[0], knee[1], 1.6).mask(100), BRASS, line=False)
        return fx, fy, math.sin(phase)
    feet = [leg((68, 49), 10, ph + math.pi, FAR_STEEL), leg((50, 52), 1, ph, FAR_STEEL), leg((34, 51), -9, ph + math.pi, FAR_STEEL)]
    def jaw(points, tones, way):
        s = Shape(size, 1, 0, bob).line(points, [5.6, 5, 3.8, 1]); pts = curve(points)
        for u in (.24, .42, .6, .77):
            i = int(u * (len(pts) - 1)); (x0, y0), (x1, y1) = pts[max(0, i - 3)], pts[min(len(pts) - 1, i + 3)]; far = math.hypot(x1 - x0, y1 - y0) or 1; ux, uy = (x1 - x0) / far, (y1 - y0) / far; nx, ny = -uy * way, ux * way; x, y = pts[i]
            s.poly([(x - ux * 1.7, y - uy * 1.7), (x + nx * 4.4 + ux * 1.2, y + ny * 4.4 + uy * 1.2), (x + ux * 1.9, y + uy * 1.9)])
        paint(im, s.mask(), tones)
    jaw([(77, 37), (84, 29 - bite * .4), (94, 27 - bite * .6), (103, 34.5 - bite * .5)], FAR_STEEL[:1] + FAR_STEEL[2:], 1)
    paint(im, new().poly([(22, 50), (76, 46), (80, 52), (60, 57), (30, 57)]).mask(), (STEEL[0], STEEL[0], STEEL[1], STEEL[1]))          # its belly
    shell = new().poly(closed(list(SHELL))).mask(); paint(im, shell, STEEL, deep=3)
    core = inside(inside(shell)); lower = new().poly([(8, 44), (30, 47), (50, 46), (66, 40), (66, 60), (8, 60)]).mask(); im.paste(STEEL[1], None, both(lower, inside(shell)))
    im.paste(STEEL[3], None, both(new().line([(18, 36), (26, 26), (40, 20.5), (55, 22)], [3, 5, 4.4, 2]).mask(), core))
    im.paste(STEEL[5], None, both(new().line([(20, 33), (27, 25.5), (40, 20.5), (53, 21.5)], [1, 2.4, 2.2, 1]).mask(), core))
    im.paste(STEEL[0], None, both(new().line([(14, 42), (30, 39), (48, 36.5), (62, 31)], [1.2, 1.2]).line([(33, 19), (36, 30), (35, 39)], [1.2, 1.2]).mask(70), inside(shell)))
    im.paste(STEEL[4], None, both(new().line([(14, 43.4), (30, 40.4), (48, 37.9), (62, 32.4)], [1.2, 1.2]).mask(70), core))
    neck = new().poly(closed(list(NECK), 5)).mask(); paint(im, neck, STEEL, deep=2)
    im.paste(STEEL[4], None, both(new().line([(65, 27), (71, 25.5), (76, 30)], [1.6, 2.4, 1.4]).mask(), inside(neck))); im.paste(STEEL[1], None, both(new().poly([(60, 42), (80, 38), (80, 52), (60, 52)]).mask(), inside(neck)))
    paint(im, new().line([(62.5, 25), (63.5, 36), (61.5, 48)], [2.4, 2.6, 2.2]).mask(), BRASS)          # the joint between its plates
    paint(im, new().poly(closed(list(SKULL), 5)).mask(), STEEL)
    p = im.load()
    for x, y in ((20, 44), (30, 30), (46, 25), (56, 30), (44, 46), (72, 44)): x, y = map(int, to(x, y)); put(p, size, x, y, BRASS[3], True); put(p, size, x + 1, y, BRASS[1], True); put(p, size, x, y + 1, BRASS[1], True)
    ex, ey = map(int, to(82, 35))
    for i, j, c in ((0, 0, (255, 236, 130, 255)), (1, 0, (255, 150, 40, 255)), (0, 1, (255, 150, 40, 255)), (1, 1, (160, 60, 16, 255)), (-1, 0, STEEL[0]), (0, -1, STEEL[0]), (1, -1, STEEL[0]), (2, 0, STEEL[0]), (2, 1, STEEL[0]), (0, 2, STEEL[0]), (1, 2, STEEL[0]), (-1, 1, STEEL[0])): put(p, size, ex + i, ey + j, c, True)
    jaw([(77, 44), (85, 50.5 + bite * .4), (95, 50 + bite * .6), (103, 42.5 + bite * .5)], (STEEL[0], STEEL[2], STEEL[3], STEEL[5]), -1)
    feet += [leg((66, 51), 9, ph, STEEL), leg((48, 54), 0, ph + math.pi, STEEL), leg((31, 53), -10, ph, STEEL)]
    dust = Image.new("RGBA", size); pen = ImageDraw.Draw(dust)          # dust at the feet that stand
    for j, (fx, fy, lift) in enumerate(feet):
        if lift > .1: continue
        t = (frame + j) % 3
        for i in range(3):
            x = fx - 5 - t * 4 - i * 5.5; y = 69 - t * 1.4 - i * (1 + t) * 1.1; r = 2.8 - i * .6 - t * .3
            pen.ellipse([x - r, y - r * .8, x + r, y + r * .8], fill=DUST[1 if i < 2 else 2], outline=DUST[0] if i < 2 else None)
    dust.alpha_composite(im); return snapped(tidy(dust, 2))


def jaw_snap(frame, size=(60, 48)):
    """Two blades with teeth snap together like the jaws of a stag beetle, sparks fly where their tips meet."""
    im = Image.new("RGBA", size); open_ = (.5, .26, 0, 0, .16, .32, .46)[frame]; faint = (0, 0, 0, 0, 1, 1, 2)[frame]
    if faint < 3:
        jaws = Shape(size)
        for way in (1, -1):
            def at(x, y): u, v = turn(x, y, open_, 0, 0); return (30 + way * u, 44 + v)
            jaws.line([at(1, 0), at(13, -8), (at(16, -23)), at(9, -34), at(1.2, -38.5)], [4.4, 5.6, 4.8, 3.2, .9])
            for x, y in ((11.5, -11), (12.5, -20), (9, -28.5)): jaws.poly([at(x + 1.5, y + 2.6), at(x - 5.6, y - 1.2), at(x + .6, y - 2.6)])
        m = jaws.mask()
        if faint: m = both(m, speckle(size, (.66, .56, .46)[frame - 4], 30, 3.4))
        paint(im, m, STEEL, deep=2)
        if not faint: paint(im, Shape(size).oval(30, 44, 2.6).mask(), BRASS)
        if faint: im.putalpha(im.getchannel("A").point(lambda v: (170, 170, 110)[frame - 4] if v else 0))
    p = im.load()
    if frame in (2, 3):
        long = (9, 6)[frame - 2]; m = Shape(size).poly([(30 - long, 6.5), (30, 5), (30 + long, 6.5), (30, 8)]).poly([(30, 6.5 - long * .6), (31.3, 6.5), (30, 6.5 + long * .9), (28.7, 6.5)]).mask(100); im.paste(SPARK[1], None, around(m)); im.paste(WHITE, None, m)
    for j in range(9 if frame >= 2 else 0):          # sparks
        t = frame - 2; a = -math.pi * (j + .5) / 9 + (.5 if j % 2 else -.3) * 0; far = 4 + t * 4.2 * (.7 + .5 * noise(j, 6)); drop = t * t * .55; x, y = 30 + math.cos(a) * far * 1.5, 7 + math.sin(a) * far * .7 + drop
        if t >= 3 and j % 2 or not 1 < y < 46 or not 1 < x < 58: continue
        dash(im, (x - math.cos(a) * 2.6, y - math.sin(a) * 1.4 - 1), (x, y), SPARK[0] if t > 2 else SPARK[1]); p = im.load(); put(p, size, int(x), int(y), SPARK[2] if t < 3 else SPARK[1], True)
    return tidy(im, 2)


TRACK = ((10, 9), (30, 22), (34, 8), (52, 23), (56, 9), (70, 22))


def metal_track(frame, size=(76, 32)):
    """What six steel feet leave in the ground: slanted furrows in two rows, earth thrown up beside them, chips of metal that glint."""
    im = Image.new("RGBA", size); shown = (2, 4, 6, 6, 6, 6, 6, 6)[frame]; fade = max(0, frame - 4)
    for j, (x, y) in enumerate(TRACK[:shown]):
        fresh = frame < 2 and j >= shown - 2; long = 5.4 - fade * .7; up = -1 if y < 16 else 1
        rim = Shape(size).line([(x - long, y + up * 2.6), (x, y + up * .4), (x + long + 1, y - up * 2.2)], [1.4, 5.2, 4.4, 1]).mask()
        pit = Shape(size).line([(x - long + 1, y + up * 2.2), (x, y + up * .3), (x + long, y - up * 1.8)], [.8, 3, 2.4, .6]).mask(90)
        if fade > 1: hole = speckle(size, (.62, .5)[fade - 2], 9 + j, 3); rim, pit = both(rim, hole), both(pit, hole)
        im.paste(EARTH[1] if fade < 2 else veil(EARTH[1], 110), None, rim); im.paste(EARTH[2] if fade < 3 else veil(EARTH[2], 110), None, less(less(rim, shift(rim, 0, -1)), pit)); im.paste(EARTH[0] if not fade else veil(EARTH[0], 170 if fade < 3 else 110), None, pit)
        if fade < 3 and j % 2 == 0:          # chips of metal
            for i in range(2):
                cx, cy = x + (12, 3)[i] + noise(j, i, 1) * 4, (16, y - up * 7)[i] + noise(j, i, 2) * 3; a = noise(j, i, 3) * TAU; big = 2.1 - fade * .4 + (1 if fresh else 0)
                m = Shape(size).poly([(cx + math.cos(a + k * 2.2) * big * (1.3, .8, 1)[k], cy + math.sin(a + k * 2.2) * big * (1.3, .8, 1)[k] * .8) for k in range(3)]).mask(90)
                im.paste(STEEL[0], None, around(m)); im.paste(STEEL[3], None, m); im.paste(WHITE if (frame + j + i) % 3 == 0 else STEEL[4], None, less(m, both(shift(m, 1, 0), shift(m, 0, 1))))
        if fresh:
            p = im.load()
            for i in range(2): glint(p, size, x + long + 3 + i * 4, y - up * (3 + i * 2), i == 0, SPARK)
    return snapped(tidy(im, 2))


# Icons ----------------------------------------------------------------------------------------------------------------------------
def pictures():
    """name: (cells, directions, pictures per second, loops, varied)"""
    return {
        "wyrmfly": ([wyrmfly(i) for i in range(6)], 1, 14, True, False), "wyrm_spark": ([wyrm_spark(i) for i in range(6)], 1, 15, False, False), "reed_web": ([reed_web(i) for i in range(10)], 1, 9, False, False),
        "glimmer_moth": ([glimmer_moth(i) for i in range(12)], 1, 9, False, False), "glimmer_dust": ([glimmer_dust(i) for i in range(6)], 1, 11, True, False), "glimmer_hit": ([glimmer_hit(i) for i in range(6)], 1, 15, False, False),
        "glimmer_web": ([glimmer_web(i) for i in range(10)], 1, 9, False, False),
        "mantis": ([mantis(i) for i in range(12)], 1, 10, False, False), "mantis_strike": ([mantis_strike(i) for i in range(8)], 1, 17, False, False), "dojo_web": ([dojo_web(i) for i in range(10)], 1, 10, False, False),
        "blade_beetle": ([blade_beetle(i) for i in range(6)], 1, 12, True, False), "jaw_snap": ([jaw_snap(i) for i in range(7)], 1, 16, False, False), "metal_track": ([metal_track(i) for i in range(8)], 1, 8, False, False),
    }


def icons():
    """For cards and lists, at most 48 pixels wide and high: the head of each of the four."""
    moth = glimmer_moth(4, (48, 44), .37)
    return {"BUG+DRAGON": wyrmfly(1).crop((78, 22, 126, 70)), "BUG+FAIRY": moth.crop(moth.getbbox()), "BUG+FIGHTING": mantis(4).crop((50, 0, 98, 48)), "BUG+STEEL": blade_beetle(2).crop((56, 21, 104, 69))}
