"""More pictures of fused attacks for fusion_art.py: the great hornet, the brood spider, the swarm mind and the viper.

All of them are drawn by this file, nothing comes from the games. The creatures are built from limbs as in fusion_art_insects.py. Long
bodies (the abdomen of the hornet, the viper) are tubes along a soft line: every pixel knows how far along the line it lies and on
which side of it, so that stripes, scales and bellies follow the bend. The swarm mind is a drawing made of nothing but lights."""
import functools, math, pathlib, random, sys
from PIL import Image, ImageDraw

sys.dont_write_bytecode = True
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from fusion_art import lerp, noise, ramp
from fusion_art_tree import put, tidy
from fusion_art_spirits import soft, veil
from fusion_art_glow import clamp
from fusion_art_shade import stage
from fusion_art_insects import BAYER, Shape, around, both, closed, curve, dash, either, glass_wing, glaze, glint, inside, less, paint, shift, snapped, solid, speckle, turn

TAU = math.tau
NONE = (0, 0, 0, 0)
WHITE = (255, 255, 255, 255)
FLAT = .72           # the ground is seen from above at an angle: this much as high as wide
# From the line around it to the light.
AMBER = ramp("3a1804 9c4408 e08a10 fcc030 ffec98")
UMBER = ramp("180a06 341608 54280e 80461c b87830")
PANE = ((255, 226, 150, 150), (110, 56, 16, 255), (176, 104, 36, 170), (236, 150, 40, 255))          # wings: pane, rim, vein, spot
FAR_PANE = ((250, 206, 130, 110), (110, 56, 16, 170), (176, 104, 36, 170), (236, 150, 40, 255))
SOIL = ramp("2c1810 583420 8c5c34 bc8c54 e4c088")
STREAK = ((226, 130, 24, 150), (255, 214, 96, 170), (255, 250, 214, 255))


def blank(size): im = Image.new("RGBA", size); return im, im.load()
def faded(im, alpha): return Image.merge("RGBA", (*im.split()[:3], im.getchannel("A").point(lambda v: min(v, alpha))))
def moved(im, dx, dy): out = Image.new("RGBA", im.size); out.paste(im, (round(dx), round(dy))); return out
def holes(im, keep, seed, cell=3.0): out = Image.new("RGBA", im.size); out.paste(im, None, both(solid(im), speckle(im.size, keep, seed, cell))); return out


def tube(size, points, widths, step=.5):
    """A limb along a soft line. For each of its pixels: how far from the middle line, how far along it, on which side (-1 to 1, to
    the right of the way it runs is positive) and how thick it is there."""
    pts = curve(points, step); n = len(pts) - 1; w, h = size; found = {}; far = 0.0
    for i, (x, y) in enumerate(pts):
        q = i / n * (len(widths) - 1); j = min(int(q), len(widths) - 2); r = lerp(widths[j], widths[j + 1], q - j) / 2
        a, b = pts[max(0, i - 3)], pts[min(n, i + 3)]; long = math.hypot(b[0] - a[0], b[1] - a[1]) or 1; ux, uy = (b[0] - a[0]) / long, (b[1] - a[1]) / long
        if i: far += math.hypot(x - pts[i - 1][0], y - pts[i - 1][1])
        for py in range(max(0, int(y - r)), min(h, int(y + r) + 1)):
            for px in range(max(0, int(x - r)), min(w, int(x + r) + 1)):
                dx, dy = px + .5 - x, py + .5 - y; d = math.hypot(dx, dy)
                if d <= r and d < found.get((px, py), (9e9,))[0]: found[px, py] = (d, far, (ux * dy - uy * dx) / max(r, .6), r)
    return found


def skinned(im, body, skin, line):
    """Paints a tube: `skin` says the colour from how far along, which side and how thick, the line goes around it."""
    m = Image.new("L", im.size); q = m.load()
    for at in body: q[at] = 255
    im.paste(line, None, around(m)); p = im.load()
    for at, (d, far, side, r) in body.items(): p[at] = skin(far, side, r)
    return m


# Hornet ---------------------------------------------------------------------------------------------------------------------------
def hornet_skin(far, side, r):
    dark = far % 9.5 < 3.6 and far > 5
    if dark: return UMBER[1] if side < -.45 else UMBER[3] if side > .5 else UMBER[2]
    return AMBER[1] if side < -.5 else AMBER[4] if side > .62 else AMBER[3] if side > .15 else AMBER[2]


@functools.lru_cache(None)
def great_hornet(frame, size=(132, 108)):
    """A huge hornet seen from the side, looking to the right: amber head with a dark eye and jaws, dark breast, a thin waist, a
    striped abdomen that is bent forward under it with the sting ahead, legs hanging, wings so fast that one sees several of them.
    0-3 it flies in, 4-9 it hovers (loop), 10-11 it leaves."""
    im, p = blank(size); b = (frame - 4) % 6; ph = TAU * b / 6
    bob = round(1.6 * math.sin(ph)) if 4 <= frame < 10 else 0; flex = math.sin(ph + 1) if 4 <= frame < 10 else (-1.5, -1, -.5, 0)[frame] if frame < 4 else 0
    tx, ty = 78, 47 + bob
    def wings(tones, base, long, wide, at):
        beat = (0, 2, 1)[frame % 3]
        for k in range(3):
            if k != beat: glass_wing(im, at, math.radians(-(base + (-19, 0, 19)[k])), long * (.94, 1, .94)[k], wide, 1, tones, True)
        glass_wing(im, at, math.radians(-(base + (-19, 0, 19)[beat])), long, wide, 1, tones)
    wings(FAR_PANE, 142, 46, 12, (tx - 3, ty - 9))
    def leg(hip, knee, foot, tones, sway):
        s = math.sin(ph + sway) * 1.6 if 4 <= frame < 10 else -2
        knee = (tx + knee[0] + s * .4, ty + knee[1]); foot = (tx + foot[0] + s, ty + foot[1]); hip = (tx + hip[0], ty + hip[1])
        paint(im, Shape(size).line([hip, knee], [3.6, 2.8]).line([knee, foot], [2.6, 1.6]).line([foot, (foot[0] - 2.5, foot[1] + 3.5)], [1.6, 1]).mask(), tones)
    far = (UMBER[0], UMBER[2], UMBER[3], UMBER[4])
    leg((8, 8), (19, 14), (22, 25), far, 1); leg((-6, 9), (-13, 19), (-9, 30), far, 3)
    spine = [(tx - 11, ty + 3), (tx - 22, ty + 3), (tx - 36, ty + 9), (tx - 42, ty + 23), (tx - 35, ty + 36 + flex * .5), (tx - 24, ty + 42 + flex)]
    tip = (tx - 9, ty + 48 + flex * 2)
    paint(im, Shape(size).line([spine[-1], tip], [3.4, .8]).mask(), (UMBER[0], UMBER[1], UMBER[2], AMBER[4]))
    body = tube(size, spine, [5, 17, 26, 27, 19, 6]); skinned(im, body, hornet_skin, UMBER[0])
    breast = Shape(size).oval(tx, ty, 13, 11).oval(tx - 5, ty - 2, 10, 9.6).mask(); paint(im, breast, (UMBER[0], UMBER[1], UMBER[2], UMBER[3]), deep=2)
    im.paste(UMBER[4], None, both(Shape(size).line([(tx - 9, ty - 6), (tx - 2, ty - 9), (tx + 6, ty - 7)], [1.4, 2.4, 1.4]).mask(), inside(breast)))
    im.paste(AMBER[2], None, both(Shape(size).line([(tx + 9, ty - 7), (tx + 11.5, ty), (tx + 9, ty + 8)], [2.2, 3, 2.2]).mask(), inside(breast)))
    im.paste(AMBER[3], None, both(Shape(size).oval(tx - 9, ty + 3, 2.6, 2.2).mask(), inside(breast)))
    p = im.load(); fur = around(breast).load()          # fur
    for y in range(max(0, ty - 14), ty + 14):
        for x in range(tx - 17, tx + 16):
            if fur[x, y] and (x * 3 + y * 5) % 4 == 0 and y < ty + 2: put(p, size, x, y - 1, UMBER[3], True)
    hx, hy = tx + 20, ty + 3
    paint(im, Shape(size).line([(hx + 3, hy - 8), (hx + 12, hy - 16), (hx + 20, hy - 12 + flex)], [2, 1.8, 1.2]).mask(), (UMBER[0], UMBER[1], UMBER[2], UMBER[4]))
    paint(im, Shape(size).line([(hx + 6, hy - 7), (hx + 16, hy - 12), (hx + 22, hy - 6 + flex)], [2, 1.8, 1.2]).mask(), (UMBER[0], UMBER[2], UMBER[3], UMBER[4]))
    gape = (0, 1.2, 2, 1.2, 0, 0)[b] if 4 <= frame < 10 else 1
    paint(im, Shape(size).line([(hx + 3, hy + 8), (hx + 7.5, hy + 12.5), (hx + 4.5 - gape, hy + 15.5)], [3.4, 2.8, 1]).line([(hx - 1, hy + 8), (hx - 4, hy + 13), (hx - .5 + gape, hy + 15.5)], [3.4, 2.6, 1]).mask(), (UMBER[0], UMBER[2], AMBER[1], AMBER[3]))
    head = Shape(size).oval(hx, hy, 9, 10).oval(hx + 2, hy + 4, 7.4, 7).mask(); paint(im, head, AMBER, deep=2)
    eye = Shape(size).poly(closed([(hx + 1, hy - 8), (hx + 6, hy - 5), (hx + 7.4, hy + 1), (hx + 5, hy + 5), (hx + 2, hy + 3), (hx + 2.6, hy - 2), (hx - .6, hy - 5)], 5)).mask()
    im.paste(UMBER[0], None, eye); im.paste((120, 30, 16, 255), None, inside(eye)); p = im.load(); put(p, size, hx + 3, hy - 5, WHITE, True); put(p, size, hx + 4, hy - 4, AMBER[4], True)
    im.paste(AMBER[4], None, both(Shape(size).line([(hx - 6, hy - 3), (hx - 3, hy - 7.6), (hx, hy - 8.6)], [1.4, 2, 1.2]).mask(), inside(head)))
    near = (UMBER[0], AMBER[1], AMBER[2], AMBER[4])
    leg((9, 9), (21, 17), (25, 29), near, 0); leg((2, 11), (6, 24), (0, 35), near, 1.3); leg((-5, 10), (-12, 21), (-7, 33), near, 2.6)
    wings(PANE, 152, 54, 14, (tx - 1, ty - 9))
    im = snapped(tidy(im, 2))
    if frame < 4:
        out = moved(im, *((-14, -10), (-8, -5), (-3, -2), (0, 0))[frame]); pen = ImageDraw.Draw(out)
        if frame == 0: out = faded(out, 170)
        pen = ImageDraw.Draw(out)
        for j in range((7, 6, 4, 0)[frame]):          # the air it tears along
            y = 18 + j * 11 + (j * 5) % 7; x = 2 + (j * 13) % 14; long = 14 + (j * 7) % 12 - frame * 3
            pen.line([x, y, x + long, y + long * .55], fill=STREAK[0]); pen.line([x + long * .5, y + long * .28, x + long, y + long * .55], fill=STREAK[1])
        return out
    if frame >= 10: return holes(faded(moved(im, (7, 15)[frame - 10], (-4, -9)[frame - 10]), (170, 110)[frame - 10]), (.78, .5)[frame - 10], 5)
    return im


def mound(size, cx, cy, wide, seed=4, teeth=11):
    """A torn rim of earth around a hole: the whole of it and the half that lies in front."""
    rim = Shape(size)
    for j in range(teeth): a = TAU * j / teeth + .3; r = 1 + .34 * noise(j, seed); rim.poly([(cx + math.cos(a - .32) * wide * .8, cy + math.sin(a - .32) * wide * .28), (cx + math.cos(a) * wide * r * 1.18, cy + .4 + math.sin(a) * wide * r * .36), (cx + math.cos(a + .32) * wide * .8, cy + math.sin(a + .32) * wide * .28)])
    rim.oval(cx, cy + .3, wide * .86, wide * .3); rim = rim.mask(); pit = Shape(size).oval(cx, cy - .4, wide * .6, wide * .17).mask(); im = Image.new("RGBA", size)
    paint(im, rim, (SOIL[0], SOIL[1], SOIL[2], SOIL[3])); im.paste(SOIL[0], None, both(pit, rim))
    return im, both(less(rim, pit), Shape(size).poly([(0, cy + .3), (size[0], cy + .3), (size[0], size[1]), (0, size[1])]).mask())


SAC = ((150, 84, 20, 255), (255, 232, 150, 170), (255, 252, 224, 255))          # the venom sac: rim, glass, light


def sting_skin(long):
    def skin(far, side, r):
        u = far / long
        if u > .84: return UMBER[1] if side < .1 else UMBER[3]
        if abs(side - .1) < .3 and r > 1.3 and u > .07: return AMBER[4]
        return AMBER[1] if side < -.5 else AMBER[3] if side > .34 else AMBER[2]
    return skin


def sting_draw(im, top, tip, wide, bend=2.0):
    """A sting as it was torn out: the thick root at the top in a dark torn socket with a small glassy venom sac, a long, slightly
    bent shaft of amber glass with a light core that tapers evenly to a dark needle point, two rows of fine barbs."""
    size = im.size; line = [top, ((top[0] + tip[0]) / 2 + bend, (top[1] + tip[1]) / 2), tip]; pts = curve(line); n = len(pts) - 1
    long = sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(pts, pts[1:])); barbs = Shape(size)
    for k in range(5):
        i = int(n * (.46 + k * .095)); (ax, ay), (cx, cy) = pts[i - 4], pts[i]; far = math.hypot(cx - ax, cy - ay) or 1; ux, uy = (cx - ax) / far, (cy - ay) / far; r = wide / 2 * (1 - i / n) + .3
        for way in (-1, 1): barbs.line([(cx - uy * way * r, cy + ux * way * r), (cx - uy * way * (r + 1.9) - ux * 2.6, cy + ux * way * (r + 1.9) - uy * 2.6)], [1.3, .9])
    im.paste(AMBER[0], None, barbs.mask(60))
    skinned(im, tube(size, line, [wide, wide * .74, wide * .46, wide * .2, .9]), sting_skin(long), AMBER[0])
    x, y = top; sac = Shape(size).oval(x - wide * .5, y - wide * .66, wide * .52, wide * .6).mask(); im.paste(SAC[0], None, around(sac)); im.paste(SAC[1], None, sac); p = im.load(); put(p, size, int(x - wide * .66), int(y - wide * .9), SAC[2], True)
    w = wide; paint(im, Shape(size).poly([(x - w * .7, y + 2), (x - w * .8, y - 1.2), (x - w * .45, y - 2.8), (x - w * .2, y - .8), (x + w * .12, y - 3.2), (x + w * .44, y - 1), (x + w * .8, y - 2.4), (x + w * .7, y + 2), (x, y + 3)]).mask(), (UMBER[0], UMBER[1], UMBER[2], UMBER[4]))


def sting_fall(frame, size=(20, 68)):
    """A sting that falls point first, with the bright streak it leaves above it."""
    im, p = blank(size); pen = ImageDraw.Draw(im)
    for x, top, low, c in ((10, 1, 24, 1), (9, 3, 24, 1), (7, 8 + frame * 5, 26, 0), (12, 12 - frame * 5, 26, 0), (5, 18 - frame * 4, 27, 0), (14, 16 + frame * 4, 27, 0)):
        for y in range(top, low):
            if c or (y + x + frame) % 5: pen.point((x, y), STREAK[1] if c and y > 8 + frame * 3 else STREAK[0])
    for y in range(10 + frame * 2, 24): pen.point((10, y), STREAK[2])
    sting_draw(im, (10.5, 31), (9.5, 67.4), 4.8, 1.3)
    return tidy(im, 2)


CLODS = ((-1.9, -5.2, 2.6, 0), (2.3, -4.8, 2.4, 1), (-.9, -6.6, 1.6, 1), (1.1, -6.2, 2.2, 0), (-2.9, -3.4, 2, 0), (3.2, -3.2, 1.5, 1), (.2, -5.2, 1.8, 0))
SHARDS = ((0, 27, -2.2, -1.6, 2.3, 26), (27, 37.5, 2.8, -1.2, 2.5, -38), (37.5, 48, -1.6, -.4, 2.4, 30))          # from, to along the slant; how it flies; how it turns


@functools.lru_cache(None)
def whole_sting(size=(40, 64)): im = Image.new("RGBA", size); sting_draw(im, (14, 9), (20.5, 61), 5.6, 2.6); return im


def sting_stuck(frame, size=(40, 64)):
    """The sting sticks in the ground with its point and trembles, clods of earth fly, then it splinters along slanted cuts into
    shards of amber that fall. It stands in a small torn mound."""
    sway = (0, 2, -2, 1, -1, 0, 0, 0, 0, 0)[frame]; im = Image.new("RGBA", size)
    if frame < 6:
        if sway: sting_draw(im, (14 + sway, 9), (20.5, 61), 5.6, 2.6 - sway * .6)
        else: im = whole_sting().copy()
    else:
        whole = whole_sting(); t = frame - 6; band = lambda lo, hi: Image.new("L", size).point(lambda v: 0)
        def part(lo, hi):
            m = Image.new("L", size); q = m.load()
            for y in range(size[1]):
                for x in range(size[0]):
                    if lo <= y + (x - 14) * .7 < hi: q[x, y] = 255
            out = Image.new("RGBA", size); out.paste(whole, None, m); return out
        stub = part(48, 99); p = stub.load()
        for x in range(size[0]):          # the fresh cut is bright
            for y in range(1, size[1]):
                if p[x, y][3] and not p[x, y - 1][3]: p[x, y] = AMBER[4]; p[x, y - 1] = AMBER[0]; break
        im.alpha_composite(stub)
        for j, (lo, hi, vx, vy, pull, spin) in enumerate(SHARDS):
            piece = part(lo, hi); box = piece.getbbox(); piece = piece.crop(box); cx, cy = (box[0] + box[2]) / 2, (box[1] + box[3]) / 2
            if t: piece = piece.rotate(-spin * t, Image.NEAREST, expand=True)
            x = cx + vx * (t + .4) * 1.5; y = min(57 - piece.height * .2, cy + vy * (t + .4) * 2 + pull * t * t)
            if t == 3: piece = holes(faded(piece, 170), .62, 3 + j)
            im.alpha_composite(piece, (max(0, min(size[0] - piece.width, round(x - piece.width / 2))), round(y - piece.height / 2)))
        if t == 0:
            p = im.load()
            for i, (dx, dy) in enumerate(((7, 22), (22, 30), (9, 40), (24, 44))): glint(p, size, dx, dy, i % 2 == 0, (AMBER[1], AMBER[3], AMBER[4]))
    if 0 < frame < 5:          # it trembles
        for k in (-1, 1): dash(im, (14 + sway + k * 8, 14), (15 + sway + k * 9, 23), STREAK[0])
    back, front = mound(size, 20, 60, 8.6, 4, 9)
    if frame == 9: back = holes(back, .74, 8)
    out = back.copy(); out.alpha_composite(im); out.paste(back, None, both(front, solid(back))); im = out
    for j, (vx, vy, big, kind) in enumerate(CLODS):          # clods and splinters
        t = frame + .6
        if frame > 4 - j % 2: continue
        x = 20 + vx * t * 1.7; y = 58 + vy * t * 1.9 + .78 * t * t
        if y > 61 or not 3 < x < 37 or y < 3: continue
        if kind: a = j * 1.3 + frame * .9; dash(im, (x - math.cos(a) * big, y - math.sin(a) * big), (x + math.cos(a) * big, y + math.sin(a) * big), AMBER[3]); p = im.load(); put(p, size, int(x), int(y), AMBER[4], True)
        else: paint(im, Shape(size).poly([(x - big, y), (x - big * .3, y - big * .9), (x + big * .9, y - big * .4), (x + big * .7, y + big * .7), (x - big * .4, y + big * .8)]).mask(100), (SOIL[0], SOIL[1], SOIL[2], SOIL[4]))
    return snapped(tidy(im, 2))


CRACKS = ((-.5, 7, 4), (.9, 6, 6), (2.6, 8, 5), (4.0, 6, 7))


def sting_mark(frame, size=(44, 22)):
    """What a sting leaves in the ground: a small crater with a raised rim, a few short cracks and a drop of amber venom."""
    im, p = blank(size); grown = (.6, 1, 1, 1, 1, 1, 1, 1)[frame]; fade = max(0, frame - 4); mx, my = 22, 11.5
    cracks = Shape(size)
    for a, long, seed in CRACKS:
        r = 7 + long * grown; bend = (noise(seed, 1, 3) - .5) * .7
        cracks.line([(mx + math.cos(a) * 6, my + math.sin(a) * 3), (mx + math.cos(a + bend) * (6 + r) / 2 * 1.05, my + math.sin(a + bend) * (6 + r) / 2 * .52), (mx + math.cos(a) * r * 1.1, my + math.sin(a) * r * .5)], [2, 1.3, .8])
    rim = Shape(size)          # clods thrown up around the hole, more of them in front
    for j, a in enumerate((.3, 1.2, 1.9, 2.7, 3.6, 4.5, 5.5)): r = 1.9 + 1.5 * noise(j, 12); far = (5.6 + noise(j, 13)) * grown ** .5; rim.oval(mx + math.cos(a) * far * 1.25, my + .6 + math.sin(a) * far * .56, r * 1.25, r * .8)
    rim = rim.mask(); hole = Shape(size).poly(closed([(mx + math.cos(TAU * j / 9 + .3) * (5 + 1.6 * noise(j, 14)), my + .4 + math.sin(TAU * j / 9 + .3) * (2.2 + .8 * noise(j, 15))) for j in range(9)], 4)).mask(); cm = cracks.mask(90)
    if fade: gone = speckle(size, (.82, .64, .44)[fade - 1], 6, 3); rim, cm, hole = both(rim, gone), both(cm, gone), both(hole, gone)
    tone = (lambda c: c) if fade < 2 else (lambda c: veil(c, 170))
    im.paste(tone(SOIL[0]), None, cm); im.paste(tone(SOIL[0]), None, hole); im.paste(tone((70, 40, 24, 255)), None, both(hole, shift(hole, 0, -2)))
    im.paste(tone(SOIL[0]), None, less(around(rim), hole)); im.paste(tone(SOIL[2]), None, rim); im.paste(tone(SOIL[4]), None, less(rim, shift(rim, 1, 1))); im.paste(tone(SOIL[1]), None, less(rim, shift(rim, -1, -1)))
    p = im.load()
    if 0 < frame < 7:          # a drop of venom beside it
        lit = frame in (2, 3); dx, dy = int(mx) + 11, int(my) + 4
        for i, j, c in ((0, 0, AMBER[4] if lit else AMBER[3]), (1, 0, AMBER[3]), (0, 1, AMBER[2]), (1, 1, AMBER[2]), (0, -1, AMBER[3]), (-1, 0, AMBER[0]), (-1, 1, AMBER[0]), (2, 0, AMBER[0]), (2, 1, AMBER[0]), (0, 2, AMBER[0]), (1, 2, AMBER[0]), (1, -1, AMBER[0]), (0, -2, AMBER[0]), (-1, -1, AMBER[0])):
            if frame < 6 or (i + j) % 2 == 0: put(p, size, dx + i, dy + j, c, True)
    if frame < 2:
        for j in range(5): a = -.4 - j * .6; far = 9 + frame * 5; put(p, size, int(mx + math.cos(a) * far * 1.3), int(my + math.sin(a) * far * .6 - 2), SOIL[3], True); put(p, size, int(mx + math.cos(a) * far * 1.3) + 1, int(my + math.sin(a) * far * .6 - 2), SOIL[1], True)
    return snapped(tidy(im, 2))

# Spider ---------------------------------------------------------------------------------------------------------------------------
SPIDER = ramp("0e0616 28123c 4a2270 7a44ac b484e0")
FAR_SPIDER = ramp("0e0616 1a0c28 30164c 4c2678 7a44ac")
ACID = ramp("143c08 3c8c10 84d818 c8f84c f4ffb0")
VENOM = ((60, 140, 16, 255), (150, 232, 32, 255), (236, 255, 150, 255))
SILK = ramp("544478 9c8cc0 d4cce8 f2eefc ffffff")
EGG = ramp("2c0c50 6c30b0 a870ec dcbcff")
HOT = ((200, 60, 200, 255), (255, 150, 240, 255), (255, 240, 255, 255))
STAIN = ((70, 44, 108, 170), (48, 24, 82, 170), (28, 10, 54, 170))
LEGS = (((15, 66), (58, 54), (66, 78), (71, 98)), ((15, 68), (50, 36), (59, 72), (65, 104)), ((14, 71), (37, 29), (44, 68), (49, 107)), ((11, 74), (23, 45), (27, 78), (29, 107)))          # hip, knee, shin, foot from the middle


def hairy(im, m, colour, seed, up=True):
    """Short hairs that stand off the edge of a limb."""
    p = im.load(); edge = around(m).load(); w, h = im.size
    for y in range(1, h - 1):
        for x in range(1, w - 1):
            if edge[x, y] and noise(x, y, seed) < .3 and not p[x, y - 1][3]: p[x, y - 1] = colour


@functools.lru_cache(None)
def brood_spider(frame, size=(144, 108)):
    """A large hairy spider seen from the front: a round abdomen with an acid green drawing behind a low head with eight red eyes,
    fangs that drip, eight legs whose knees stand higher than its back. 0-3 it climbs out of the ground, 4-9 its front legs feel
    around (loop), 10-11 it sinks."""
    im, p = blank(size); b = (frame - 4) % 6; live = 4 <= frame < 10; ph = TAU * b / 6
    rise = (44, 27, 12, 3)[frame] if frame < 4 else (16, 40)[frame - 10] if frame >= 10 else round(1.2 * math.sin(ph)) + 1
    fold = clamp(rise / 44)
    def leg(side, j, tones, front):
        hip, knee, shin, foot = LEGS[j]; lift = 0
        if j == 3 and live: lift = max(0, math.sin(ph + (0 if side > 0 else math.pi))) * 13
        if j == 2 and live: lift = max(0, math.sin(ph + (2 if side > 0 else 5))) * 3
        k = 1 - fold * .5; a = (72 + side * hip[0], hip[1] + rise); kn = (72 + side * (knee[0] * k + lift * .3), knee[1] + rise * .7 - lift * .5); sh = (72 + side * (shin[0] * k + lift * .9), shin[1] + rise * .3 - lift * .9)
        ft = (72 + side * (foot[0] * (1 - fold * .55) + lift * 1.4), foot[1] - lift * 1.2)
        m = Shape(size).line([a, kn], [5.6, 6.4, 5]).line([kn, sh], [5, 4.4, 3.4]).line([sh, ft], [3.4, 2.4, 1.2]).mask(); paint(im, m, tones); hairy(im, m, tones[3], j * 2 + (side > 0), True)
        paint(im, Shape(size).oval(kn[0], kn[1], 2.2).mask(100), (ACID[0], ACID[1], ACID[2], ACID[3]), line=False); paint(im, Shape(size).oval(sh[0], sh[1], 1.7).mask(100), (ACID[0], ACID[1], ACID[2], ACID[3]), line=False)
    for j in (0, 1):
        for side in (-1, 1): leg(side, j, FAR_SPIDER, False)
    ax, ay = 72, 44 + rise
    belly = Shape(size).oval(ax, ay, 25, 22).oval(ax, ay + 6, 22, 18).mask(); paint(im, belly, SPIDER, deep=3); hairy(im, belly, SPIDER[3], 9); core = inside(inside(belly))
    im.paste(SPIDER[3], None, both(Shape(size).line([(ax - 17, ay - 8), (ax - 9, ay - 17), (ax + 4, ay - 19)], [2, 4, 2]).mask(), core))
    mark = Shape(size).poly([(ax, ay - 16), (ax + 5, ay - 9), (ax + 2, ay - 4), (ax + 8, ay + 3), (ax, ay + 9), (ax - 8, ay + 3), (ax - 2, ay - 4), (ax - 5, ay - 9)])
    for side in (-1, 1):
        mark.line([(ax + side * 9, ay - 13), (ax + side * 16, ay - 6), (ax + side * 17, ay + 1)], [2.4, 3.4, 1.6]).line([(ax + side * 12, ay + 7), (ax + side * 17, ay + 9), (ax + side * 19, ay + 5)], [2, 2.8, 1.4]).oval(ax + side * 5, ay + 14, 2, 1.6)
    mark = both(mark.mask(), core); im.paste(ACID[2], None, mark); im.paste(ACID[3 if not live or b % 3 else 4], None, less(mark, shift(mark, 1, 1))); im.paste(ACID[1], None, less(mark, shift(mark, -1, -1)))
    for j in (2, 3):
        for side in (-1, 1): leg(side, j, SPIDER, True)
    hx, hy = 72, 72 + rise; drip = b if live else -1
    for side in (-1, 1):          # feelers and fangs
        paint(im, Shape(size).line([(hx + side * 11, hy + 6), (hx + side * 15, hy + 14), (hx + side * 12, hy + 21)], [4.4, 3.6, 2]).mask(), SPIDER)
        jaw = Shape(size).line([(hx + side * 5, hy + 7), (hx + side * 6, hy + 16)], [7, 6.4]).mask(); paint(im, jaw, SPIDER); im.paste(ACID[2], None, both(Shape(size).oval(hx + side * 5.5, hy + 11, 1.4, 2.4).mask(), inside(jaw)))
        paint(im, Shape(size).line([(hx + side * 6, hy + 17), (hx + side * 5, hy + 22), (hx + side * 1.6, hy + 25.5)], [3, 2.2, .9]).mask(), (SPIDER[0], (150, 130, 120, 255), (236, 226, 200, 255), WHITE))
    head = Shape(size).oval(hx, hy, 17, 12.5).oval(hx, hy - 4, 13, 10).mask(); paint(im, head, SPIDER, deep=2); hairy(im, head, SPIDER[3], 4)
    im.paste(SPIDER[3], None, both(Shape(size).line([(hx - 11, hy - 6), (hx - 4, hy - 11), (hx + 5, hy - 11)], [1.6, 2.6, 1.4]).mask(), inside(head))); p = im.load()
    glow = live and b in (1, 2, 4)
    for dx, dy, r in ((5.5, 1, 3.3), (-5.5, 1, 3.3), (12, -1, 2.1), (-12, -1, 2.1), (3, -6, 1.5), (-3, -6, 1.5), (8.5, -6, 1.3), (-8.5, -6, 1.3)):
        eye = Shape(size).oval(hx + dx, hy + dy, r, r).mask(110); im.paste(SPIDER[0], None, around(eye)); im.paste((255, 70, 110, 255) if glow else (220, 36, 80, 255), None, eye); p = im.load()
        if r > 2: im.paste((120, 10, 50, 255), None, both(eye, shift(eye, -1, -1)) if r > 3 else less(eye, shift(eye, 1, 1)))
        p = im.load(); put(p, size, int(hx + dx - r * .4), int(hy + dy - r * .5), WHITE if r > 1.4 else (255, 170, 190, 255), True)
    for side in (-1, 1):          # venom that drips
        if drip < 0: continue
        t = (drip + (0 if side > 0 else 3)) % 6; x = int(hx + side * 1.6); y = int(hy + 26 + (0, 1, 2, 6, 11, 16)[t])
        if y < 106:
            for k, c in ((0, VENOM[1]), (-1, VENOM[2] if t < 3 else VENOM[1]), (1, VENOM[0])): put(p, size, x, y + k, c, True)
            if t >= 2: put(p, size, x + 1, y, VENOM[0], True)
    im = tidy(im, 2)
    if not live:          # the earth it breaks through
        deep = rise > 8; cut = Image.new("RGBA", size); cut.paste(im.crop((0, 0, 144, 103)), (0, 0)); im = cut if deep else im; hole = Image.new("RGBA", size)
        if deep:
            wide = 20 + rise * .5; rim = Shape(size)
            for j in range(15): a = TAU * j / 15; r = 1 + .3 * noise(j, 2); rim.poly([(72 + math.cos(a - .26) * wide * .84, 102 + math.sin(a - .26) * 3.4), (72 + math.cos(a) * wide * r * 1.1, 102.4 + math.sin(a) * 5 * r), (72 + math.cos(a + .26) * wide * .84, 102 + math.sin(a + .26) * 3.4)])
            rim.oval(72, 102, wide * .9, 3.8); rim = rim.mask(); pit = Shape(size).oval(72, 101.6, wide * .74, 2.6).mask(); paint(hole, rim, (SOIL[0], SOIL[1], SOIL[2], SOIL[3])); hole.paste(SPIDER[0], None, pit)
            front = both(solid(hole), Shape(size).poly([(0, 102.5), (144, 102.5), (144, 108), (0, 108)]).mask()); low = hole.copy(); hole.alpha_composite(im); hole.paste(low, None, front); im = hole
        if frame == 11: im = holes(faded(im, 170), .74, 12)
    return snapped(im)


BROOD = ((-1, -.2, 0), (1, -.1, 1), (-.7, .5, 2), (.8, .55, 3), (.1, .8, 4))


def tiny_spider(im, x, y, step, tones=SPIDER):
    """A spider of seven pixels that runs."""
    p = im.load(); size = im.size; x, y = int(x), int(y)
    for i in (-1, 1):
        for k in range(3): put(p, size, x + i * (2 + (k + step) % 2), y - 1 + k + (-1 if (k + step) % 2 else 0), tones[0], True); put(p, size, x + i * 3, y + k, tones[0], True) if (k + step) % 2 else None
    for i, j, c in ((0, -1, tones[2]), (-1, 0, tones[1]), (0, 0, ACID[2]), (1, 0, tones[2]), (0, 1, tones[1]), (-1, -1, tones[0]), (1, -1, tones[0]), (-1, 1, tones[0]), (1, 1, tones[0]), (0, 2, tones[1]), (0, -2, tones[0]), (0, 3, tones[0])): put(p, size, x + i, y + j, c, True)


def egg_burst(frame, size=(60, 64)):
    """A cocoon of silk swells out of the ground on its threads and bursts: green venom, small spiders that run off, torn shreds that
    stay behind. The hit is frame 4."""
    im, p = blank(size); mx = 30; grown = (.42, .62, .82, 1.06, 1, 1, 1, 1, 1, 1, 1, 1)[frame]; rx, ry = 12.5 * grown, 17 * grown; cy = 59 - ry; late = max(0, frame - 8)
    threads = Shape(size)
    for dx, top in ((-21, .35), (-13, .1), (15, .15), (22, .4), (-6, -.1), (8, -.1)): threads.line([(mx + dx * min(1, grown), 62), (mx + dx * .45, 59 - ry * (.5 + top)), (mx + dx * .12, cy - ry * .2)], [1.4, 1, 1])
    tm = threads.mask(80)
    shell = Shape(size).oval(mx, cy, rx, ry).oval(mx, cy + ry * .25, rx * 1.06, ry * .74).mask()
    if frame >= 4:          # what is left of it: a torn cup
        teeth = [(mx - 16, 64), (mx - 16, cy + 3)]
        for k in range(9): teeth.append((mx - 14 + k * 3.5, cy + (9 if k % 2 else -1 - 5 * noise(k, 7)) + (frame - 4) * .8 + abs(k - 4) * -1.6))
        shell = both(shell, Shape(size).poly(teeth + [(mx + 16, cy + 3), (mx + 16, 64)]).mask())
        for side in (-1, 1): shell = either(shell, Shape(size).line([(mx + side * 10, cy + 6), (mx + side * (15 + min(3, frame - 4) * 1.6), cy + 3 + (frame - 4) * 1.4), (mx + side * (19 + min(3, frame - 4) * 1.5), cy + 10 + (frame - 4) * 2.4)], [4.4, 3.4, 1.2]).mask())
    if late: gone = speckle(size, (.8, .62, .42)[late - 1], 4, 3.2); shell, tm = both(shell, gone), both(tm, gone)
    im.paste(SILK[0] if late < 2 else veil(SILK[0], 170), None, tm); im.paste(SILK[2], None, less(tm, shift(tm, 0, -1))) if late < 2 else None
    cocoon = Image.new("RGBA", size); paint(cocoon, shell, SILK, deep=2)
    wrap = Shape(size)
    for k in range(-4, 6): wrap.line([(mx - rx, cy + k * 5.2 + 3), (mx, cy + k * 5.2 - 1 + (k % 2) * 2), (mx + rx, cy + k * 5.2 - 4)], [1, 1])
    cocoon.paste(SILK[1], None, both(wrap.mask(70), inside(shell)))
    if frame >= 4: cocoon.paste(EGG[0], None, both(inside(shell), Shape(size).oval(mx, cy + 8 + (frame - 4) * .8, 8.5, 3.4).mask())); cocoon.paste(VENOM[0], None, both(inside(shell), Shape(size).oval(mx, cy + 9.4 + (frame - 4) * .8, 6, 1.8).mask()))
    if frame == 3:          # green light in its seams
        seam = both(Shape(size).line([(mx - 5, cy - 13), (mx + 1, cy - 4), (mx - 3, cy + 3), (mx + 4, cy + 10)], [1.4, 2.2, 1.4, 1.2]).line([(mx + 1, cy - 4), (mx + 8, cy - 8)], [1.4, 1]).mask(), inside(shell)); cocoon.paste(VENOM[1], None, seam); cocoon.paste(VENOM[2], None, less(seam, shift(seam, 1, 0)))
    if late >= 2: cocoon = faded(cocoon, (170, 110)[late - 2])
    im.alpha_composite(cocoon); p = im.load()
    if 4 <= frame < 9:          # venom
        t = frame - 4
        if t < 2:
            jet = Shape(size)
            for j in range(7): a = -math.pi * (j + .6) / 7.2; far = (15, 23)[t] * (.7 + .5 * noise(j, 3)); jet.line([(mx + math.cos(a) * 4, cy + 4 + math.sin(a) * 4), (mx + math.cos(a) * far * .9, cy + 4 + math.sin(a) * far)], [3.6 - t, 1])
            if t == 0: jet.oval(mx, cy + 3, 7, 5)
            jm = jet.mask(); im.paste(VENOM[0], None, around(jm)); im.paste(VENOM[1], None, jm); im.paste(VENOM[2], None, inside(jm)); p = im.load()
        for j in range(10):
            a = -math.pi * (j + .5) / 10; v = 5.2 * (.7 + .6 * noise(j, 5)); x = mx + math.cos(a) * v * (t + 1) * 1.05; y = cy + 2 + math.sin(a) * v * (t + 1) * 1.25 + .9 * (t + 1) ** 2
            if not (2 < x < 57 and 2 < y < 61) or t == 0: continue
            for i, k, c in ((0, 0, VENOM[2]), (0, 1, VENOM[1]), (1, 0, VENOM[1]), (0, -1, VENOM[0]), (-1, 0, VENOM[0]), (1, 1, VENOM[0])): put(p, size, int(x) + i, int(y) + k, c, True)
    if frame >= 4:          # the brood
        for ux, uy, j in BROOD:
            t = frame - 4 - j * .4
            if t < 0: continue
            x = mx + ux * (5 + t * 4.6); y = 57 + uy * (1 + t * 1.1) - 3 * max(0, 1 - t * .6)
            if 4 < x < 56 and y < 61 and frame < 11: tiny_spider(im, x, y, frame + j)
    return snapped(tidy(im, 2))


def torn(q, size, seed, coarse, fine, slant=0.0):
    """Tears the rim of a patch: bays and tongues that only eat into it. coarse, fine: (wide, high, how deep)."""
    w, h = size; out = q[:]
    for y in range(h):
        for x in range(w):
            i = y * w + x
            if q[i] < 1.2: u = x + y * slant; v = y - x * slant * .4; out[i] = q[i] + coarse[2] * soft(u / coarse[0], v / coarse[1], seed + 11) * (.35 + q[i]) + fine[2] * soft(u / fine[0], v / fine[1], seed + 12)
    return out


def blot(dx, dy, seed, bay=.3):
    """How far out a point lies in a patch with bays, 1 is its rim."""
    r = math.hypot(dx, dy); a = math.atan2(dy, dx)
    return r / (1 - bay + bay * soft(2.2 + 1.7 * math.cos(a), 2.2 + 1.7 * math.sin(a), seed) + .05 * math.sin(a * 6 + seed))


@functools.lru_cache(None)
def silk_ground(size, seed):
    """Where the veils of silk lie, where their threads run and where the nests are."""
    w, h = size; mx, my = w / 2, h / 2; q, sheet, thread = [9.0] * (w * h), [0.0] * (w * h), [1.0] * (w * h)
    for y in range(h):
        for x in range(w):
            i = y * w + x; q[i] = blot((x + .5 - mx) / 100, (y + .5 - my) / 71, seed, .34)
            if q[i] > 1.2: continue
            bend = soft(x / 40, y / 30, seed + 5) * 34; sheet[i] = soft((x + bend + y * .5) / 34, (y - x * .22 + bend) / 13, seed + 1) * .7 + soft(x / 9, y / 7, seed + 2) * .3
            thread[i] = min(abs(soft((x - y * .7 + bend) / 30, (y + x * .2) / 16, seed + 3) - .5), abs(soft((x + y * .9) / 44 + 7, (y - bend) / 22, seed + 4) - .5) * 1.3)
    whole = q; q = torn(q, size, seed, (9, 6, .17), (3.2, 2.5, .1)); rng = random.Random(seed); nests = []
    for _ in range(4000):
        x, y = rng.randrange(24, w - 24), rng.randrange(16, h - 14)
        if q[y * w + x] < .74 and all(abs(x - u) > 44 or abs(y - v) > 30 for u, v, *_ in nests) and len(nests) < 7:
            eggs = []
            for k in range(rng.randrange(6, 10)): a = TAU * rng.random(); r = math.sqrt(rng.random()); eggs.append((round(math.cos(a) * r * 9), round(math.sin(a) * r * 5.4), rng.random() < .5))
            nests.append((x, y, sorted(set(eggs), key=lambda e: e[1])))
    return q, sheet, thread, nests, whole


@functools.lru_cache(None)
def egg_web(frame, size=(208, 150), seed=7):
    """Ground under torn veils of silk: a dark stain, sheets with holes in them, threads that hang from one to the next, and nests of
    small violet eggs that light up in turn. 0-3 it spreads, 4-7 the nests glow one after the other (loop), 8-9 it goes."""
    w, h = size; im, p = blank(size); grown, beat, fade = stage(frame, 4, 4); g = min(1.13, grown * 1.13); q, sheet, thread, nests, whole = silk_ground(size, seed)
    for y in range(h):
        for x in range(w):
            i = y * w + x; d = g - q[i]
            if fade and soft(x / 5, y / 4, seed + 9) < (.42, .7)[fade - 1]: continue
            if d <= 0:          # threads hang out over the torn rim
                if whole[i] < g * 1.04 and thread[i] < .02: p[x, y] = SILK[0] if soft(x / 6, y / 6, seed + 6) > .5 else SILK[2]
                continue
            s = sheet[i] - (.1 if d < .1 else 0); t = thread[i]; c = None
            f = soft((x * .34 + y + sheet[i] * 40) / 2.3, (x - y * .34) / 15, seed + 8) if s > .56 else 1
            if s > .585 and f > .5 - (s - .585) * 1.6: c = veil(SILK[4], 170) if f > .68 else veil(SILK[2], 170) if f > .56 else SILK[1]
            elif s > .56 and f > .4: c = SILK[0] if f < .5 else SILK[1]
            elif t < .026 and d > .05: c = SILK[2] if soft(x / 6, y / 6, seed + 6) > .4 else SILK[0]
            elif s > .5: c = STAIN[2] if s > .54 else STAIN[1]
            else: c = STAIN[0] if d > .07 or s > .4 else STAIN[1]
            p[x, y] = c
    for j, (x, y, eggs) in enumerate(nests):
        if q[y * w + x] > g - .1: continue
        lit = beat is not None and beat == j % 4; warm = beat is not None and (beat - 1) % 4 == j % 4
        for k in range(-7, 8):          # the hollow the eggs lie in
            for i in range(-13, 14):
                v = (i / 13) ** 2 + (k / 7.4) ** 2
                if v <= 1 - .3 * noise(i // 2, k // 2, j) and not (fade == 2 and noise(i // 2, k // 2, 3) < .5): p[x + i, y + k] = veil(HOT[0], 170) if lit and v > .5 else veil((120, 40, 150), 170) if warm and v > .66 else STAIN[2]
        for ex, ey, big in eggs:
            if fade == 2 and (ex + ey) % 2: continue
            tones = (HOT[0], HOT[1], HOT[2], WHITE) if lit else (EGG[0], EGG[2], EGG[3], HOT[2]) if warm else EGG
            for i, k, c in ((0, 0, 2), (1, 0, 1), (0, 1, 1), (1, 1, 1), (-1, 0, 0), (-1, 1, 0), (2, 0, 0), (2, 1, 0), (0, -1, 0), (1, -1, 0), (0, 2, 0), (1, 2, 0)) if not big else ((0, 0, 3), (1, 0, 2), (0, 1, 2), (1, 1, 1), (2, 0, 1), (2, 1, 1), (0, 2, 1), (1, 2, 1), (-1, 0, 0), (-1, 1, 0), (3, 0, 0), (3, 1, 0), (0, -1, 0), (1, -1, 0), (2, -1, 0), (0, 3, 0), (1, 3, 0), (2, 2, 0), (-1, 2, 0)):
                put(p, size, x + ex + i, y + ey + k, tones[c], True)
        if lit:
            for i, (dx, dy) in enumerate(((-9, -8), (7, -10), (12, -5))): glint(p, size, x + dx, y + dy, i == 1, HOT)
    return snapped(tidy(im, 2))


# Swarm mind -----------------------------------------------------------------------------------------------------------------------
GLOOM = ((66, 26, 136, 150), (32, 10, 86, 170), (16, 4, 48, 170))          # the veil behind the lights: rim, wings, body
PINK = ((150, 24, 130, 255), (255, 110, 214, 255), (255, 214, 246, 255))          # lights: edge, body, core
LILAC = ((84, 40, 170, 255), (176, 124, 255, 255), (232, 214, 255, 255))
PALE = ((170, 70, 170, 255), (255, 226, 250, 255), WHITE)
INK = (52, 12, 100, 255)          # the dark edge of what is made of light
DUSK = ((86, 46, 152, 170), (58, 26, 118, 170), (36, 14, 84, 170), (26, 8, 58, 255), (150, 108, 222, 255))          # rim, body, heart, blades, blades in the light


def wing_form(side, cx=64.0, k=1.0):
    def at(x, y): return (cx + side * x * k, 60 + (y - 60) * k)
    return [at(*q) for q in ((10, 51), (22, 41), (38, 31), (50, 20), (59, 9), (61, 22), (58, 38), (51, 53), (40, 66), (27, 75), (13, 76))], at, ((59, 9), (61, 22), (58, 38), (51, 53), (40, 66), (27, 75))


@functools.lru_cache(None)
def scarab_lights(k=1.0, cx=64.0, size=(128, 112), seed=3):
    """The scarab as a drawing made of lights: where each one sits, which part it belongs to and where it comes from."""
    rng = random.Random(seed); lights = []
    def at(x, y): return (cx + x * k, 60 + (y - 60) * k)
    def along(points, apart, part, close=False):
        line = curve(closed(points, 5) if close else points, .5); last = None
        for q in line:
            if last is None or math.hypot(q[0] - last[0], q[1] - last[1]) >= apart: lights.append((q[0], q[1], part)); last = q
    body = Shape(size); wings = Shape(size)
    shell = [at(*q) for q in ((0, 49), (9, 52), (13, 62), (12, 74), (7, 83), (0, 86), (-7, 83), (-12, 74), (-13, 62), (-9, 52))]; collar = [at(*q) for q in ((0, 39), (8, 41), (11, 46), (8, 51), (0, 52), (-8, 51), (-11, 46), (-8, 41))]
    head = [at(*q) for q in ((0, 31), (4, 32), (6, 36), (4, 40), (-4, 40), (-6, 36), (-4, 32))]
    body.poly(closed(shell, 5)).poly(closed(collar, 5)).poly(closed(head, 5))
    along(shell, 2.9 * k ** .5, 0, True); along(collar, 2.9 * k ** .5, 0, True); along(head, 2.9 * k ** .5, 0, True); along([at(0, 53), at(0, 84)], 3.2, 3)
    for side in (-1, 1):
        form, to, rim = wing_form(side, cx, k); wings.poly(closed(form, 5)); along(form, 2.7 * k ** .5, 1, True)
        for j, tip in enumerate(rim): along([to(11, 56 + j * 3), to(lerp(11, tip[0], .55), lerp(56 + j * 3, tip[1], .5) - 3), to(tip[0] * .93, tip[1] + 2)], 3.6, 2)
        for leg in (((9, 43), (17, 37), (15, 29), (11, 27)), ((8, 82), (15, 90), (13, 99), (9, 102))): body.line([to(*q) for q in leg], [2.4, 2]); along([to(*q) for q in leg], 2.8, 3)
        along([to(2, 31), to(5, 26), to(9, 25)], 2.6, 3)
    out = []
    for x, y, part in lights:
        a = TAU * rng.random(); far = rng.uniform(16, 44); out.append((x, y, part, x + math.cos(a) * far, y + math.sin(a) * far * .8, rng.randrange(12)))
    return out, body.mask(), wings.mask()


def grown_mask(m, times):
    for _ in range(times): m = either(m, either(either(shift(m, 1, 0), shift(m, -1, 0)), either(shift(m, 0, 1), shift(m, 0, -1))))
    return m


@functools.lru_cache(None)
def swarm_mind(frame, size=(128, 112), k=1.0, cx=64.0):
    """Hundreds of pink, violet and white fireflies that draw one great scarab with spread wings, a dark violet veil behind them.
    0-3 the lights gather, 4-9 the figure breathes and glitters (loop), 10-11 it scatters."""
    im, p = blank(size); lights, body, wings = scarab_lights(k, cx, size); b = (frame - 4) % 6; live = 4 <= frame < 10; ph = TAU * b / 6
    near = (.12, .45, .78, .96)[frame] if frame < 4 else (.72, .36)[frame - 10] if frame >= 10 else 1
    dim = (0, 1, 2, 3)[frame] if frame < 4 else (2, 0)[frame - 10] if frame >= 10 else 3
    if dim:
        both_ = either(body, wings); rim = less(grown_mask(both_, 3), grown_mask(both_, 1)); fill = grown_mask(both_, 1)
        q = wings.load(); p = im.load(); far = Image.new("L", size); f = far.load()          # the wings are a veil with holes between their ribs
        for y in range(size[1]):
            for x in range(size[0]):
                if q[x, y]:
                    a = math.atan2(y - 56, abs(x - cx) - 8); v = soft(a * 5.2 + 9, math.hypot(x - cx, y - 56) / 30, 4)
                    if v > .34: f[x, y] = 255 if v > .5 or (x + y) % 2 == 0 else 0
        if dim < 3: gone = speckle(size, (.4, .62)[dim - 1], 6, 3); im.paste(GLOOM[0], None, both(either(far, body), gone))
        else: im.paste(GLOOM[1], None, far); im.paste(GLOOM[2], None, grown_mask(body, 1)); rim = less(grown_mask(body, 2), grown_mask(body, 1)); im.paste(GLOOM[0], None, rim)
    p = im.load(); breath = 1 + .025 * math.sin(ph) if live else 1
    for j, (x, y, part, fx, fy, n) in enumerate(lights):
        if live:
            x = cx + (x - cx) * breath; y = 60 + (y - 60) * breath
            if part in (1, 2): y -= abs(x - cx) * .05 * math.sin(ph + .6)
        x = lerp(fx, x, near); y = lerp(fy, y, near)
        if near < 1: turnby = (1 - near) * 1.1; x, y = turn(x, y, turnby if frame < 4 else -turnby, cx, 60)
        if not (1 < x < size[0] - 2 and 1 < y < size[1] - 2): continue
        if frame >= 10 and (j + frame) % 3 == 0: continue
        if k < .6 and (part >= 2 or j % 2): continue          # the small one for the icon is only its outline
        tones = (PALE, PINK, LILAC, PINK)[part] if (n + j) % 5 else PALE
        twinkle = (n + (b if live else frame)) % 6
        if part == 2 and twinkle in (3, 4): tones = (LILAC[0], LILAC[0], LILAC[1])
        if twinkle in (0, 3) and part != 2 and near > .7 and j % 2 == 0: glint(p, size, x, y, True, tones)
        elif part != 2 and k >= .6:          # the large lights of its outline
            xi, yi = int(x), int(y)
            for i, k2 in ((-1, 0), (-1, 1), (2, 0), (2, 1), (0, -1), (1, -1), (0, 2), (1, 2)):
                if 0 <= xi + i < size[0] and 0 <= yi + k2 < size[1] and p[xi + i, yi + k2][3] < 255: p[xi + i, yi + k2] = tones[1] if twinkle < 5 else tones[0]
            for i, k2 in ((-1, -1), (2, -1), (-1, 2), (2, 2)):
                if 0 <= xi + i < size[0] and 0 <= yi + k2 < size[1] and p[xi + i, yi + k2][3] < 255: p[xi + i, yi + k2] = tones[0]
            for i, k2 in ((0, 0), (1, 0), (0, 1), (1, 1)): put(p, size, xi + i, yi + k2, WHITE if twinkle < 3 or (i, k2) == (0, 0) else tones[2], True)
        else:
            xi, yi = int(x), int(y); put(p, size, xi, yi, tones[2] if twinkle < 4 else tones[1], True)
            for i, k2 in ((1, 0), (0, 1)): put(p, size, xi + i, yi + k2, tones[1] if twinkle < 4 else tones[0], True)
            for i, k2 in ((-1, 0), (0, -1), (1, 1)): put(p, size, xi + i, yi + k2, tones[0])
        if near < 1 and frame != 0: put(p, size, int(lerp(fx, x, .9 if frame < 4 else 1.08)), int(lerp(fy, y, .9 if frame < 4 else 1.08)), tones[0])
    return im


def mind_wasp(frame, size=(48, 36)):
    """A small firefly of the swarm that flies to the right: a fat glowing pink abdomen in rings, a dark violet breast and head,
    two large wings of violet glass that beat, a short trail of dots of light."""
    im, p = blank(size); bob = (0, -1, -1, 0, 1, 1)[frame]; y0 = 22 + bob
    for j in range(4):          # the trail
        if (j + frame) % 4 == 3: continue
        x = 10 - j * 3.4 - (frame % 2) * 1.6; y = y0 + 2 + (1, -2, 2, 0)[(j + frame // 2) % 4]
        if x > 1: glint(p, size, x, y, j == 0 and frame % 2 == 0, (INK, PINK[1], PINK[2]))
    beat = (-1.15, -.5, .25, .6, .05, -.65)[frame]
    for back in (1, 0):
        a = beat * (.8 if back else 1) + back * .42 - 2.0; base = (30 - back * 2.4, y0 - 3); tip = (base[0] + math.cos(a) * 16, base[1] + math.sin(a) * 15)
        m = Shape(size).line([base, ((base[0] + tip[0]) / 2 - 2.6, (base[1] + tip[1]) / 2 - 1.4), tip], [2, 9.6, 5.4]).mask(); im.paste(INK, None, around(m)); im.paste((150, 100, 236, 170) if not back else (104, 60, 196, 170), None, m)
        if not back: im.paste((226, 206, 255, 170), None, both(inside(m), Shape(size).line([base, ((base[0] + tip[0]) / 2 - 1.6, (base[1] + tip[1]) / 2 - .6), tip], [1, 1.6, 1]).mask(80)))
    belly = Shape(size).oval(20.5, y0 + 1.6, 8, 5.2).oval(15.4, y0 + 2.6, 4.4, 3.6).mask(); chest = Shape(size).oval(30.4, y0, 4.6, 4.3).oval(36.6, y0 - .4, 3.3, 3.3).mask()
    im.paste(INK, None, around(either(belly, chest))); im.paste((88, 34, 150, 255), None, chest); im.paste(LILAC[1], None, less(chest, either(shift(chest, 0, 1), shift(chest, 1, 0))))
    im.paste(PINK[1], None, belly); im.paste(PINK[2], None, inside(belly)); im.paste(WHITE, None, inside(inside(belly))); im.paste((214, 50, 180, 255), None, less(belly, shift(belly, 0, -1)))
    p = im.load(); q = belly.load()
    for x in (16, 20, 24):          # its rings
        for y in range(size[1]):
            if q[x, y]: p[x, y] = (196, 40, 170, 255) if p[x, y] != PINK[1] else PINK[0]
    put(p, size, 37, y0 - 1, PINK[2], True); put(p, size, 38, y0 - 1, PINK[1], True); dash(im, (38, y0 - 4), (42, y0 - 7 + frame % 2), INK); dash(im, (37, y0 - 4), (40, y0 - 8 + frame % 2), INK)
    for x, dx in ((32, 2), (30, -1), (27, -2)): dash(im, (x, y0 + 4), (x + dx, y0 + 8), INK)
    return snapped(tidy(im, 2))


def mind_sting(frame, size=(44, 44)):
    """A needle of light goes in at a slant, fireflies jump out of the wound and go out one by one."""
    im, p = blank(size); mx, my = 22, 23
    if frame < 4:
        long = (15, 21, 15, 8)[frame]; wide = (3.2, 2.4, 1.6, 1)[frame]; start = (0, 0, 7, 12)[frame]
        a = (mx - long * .62 - start * .62 + (frame > 1) * 0, my - long * .78 - start * .78); m = Shape(size).line([a, (mx - 2, my - 2.6), (mx + .5, my + .5)], [.8, wide, .8]).mask(90)
        im.paste(PINK[0], None, around(m)); im.paste(PINK[1] if frame < 3 else LILAC[1], None, m); im.paste(WHITE, None, inside(m)) if frame < 2 else None
    if frame < 3:
        r = (5, 7, 4)[frame]; m = Shape(size).poly([(mx - r, my), (mx - 1, my - 1), (mx, my - r * .7), (mx + 1, my - 1), (mx + r, my), (mx + 1, my + 1), (mx, my + r * .7), (mx - 1, my + 1)]).mask(90); im.paste(PINK[0], None, around(m)); im.paste(WHITE if frame < 2 else PINK[2], None, m)
    p = im.load()
    for j in range(9):
        a = TAU * (j + .37 * noise(j, 4)) / 9 + .5; far = (3 + frame * 3.4) * (.6 + .55 * noise(j, 8)); x = mx + math.cos(a) * far * 1.1; y = my + math.sin(a) * far * .9 - frame * .6
        if frame == 0 or frame >= 3 and (j + frame) % 3 == 0 or frame == 5 and j % 2: continue
        tones = (PINK, LILAC, PALE)[j % 3]
        if frame < 4 and j % 3 == 0: glint(p, size, x, y, True, tones)
        else: put(p, size, int(x), int(y), tones[2] if frame < 4 else tones[1], True); put(p, size, int(x) + 1, int(y), tones[1], True); put(p, size, int(x), int(y) + 1, tones[0], True); put(p, size, int(x) - 1, int(y), tones[0], True)
    return tidy(im, 2)


FLOCKS = (((-96, 14), (-62, -22), (-20, -30), (18, -8), (50, 22), (90, 26)), ((-84, 44), (-44, 30), (-10, 42), (30, 54), (66, 40), (92, -6)), ((-70, -42), (-30, -52), (14, -46), (48, -52), (84, -30)), ((-40, 62), (-20, 12), (8, 4), (28, 24), (30, 60)))


@functools.lru_cache(None)
def night_grass(size, seed):
    w, h = size; mx, my = w / 2, h / 2 + 1; q = [blot((x + .5 - mx) / 97, (y + .5 - my) / 69, seed, .24) for y in range(h) for x in range(w)]
    whole = q; q = torn(q, size, seed, (3, 12, .2), (10, 7, .12)); rng = random.Random(seed); tufts = []
    for _ in range(9000):
        x, y = rng.randrange(8, w - 8), rng.randrange(12, h - 4)
        if len(tufts) < 84 and whole[y * w + x] < (.98 if len(tufts) < 40 else .8) and (len(tufts) >= 40 or whole[y * w + x] > .7) and all(abs(x - u) > 9 or abs(y - v) > 7 for u, v, *_ in tufts): tufts.append((x, y, rng.uniform(-1.6, 1.6)))
    paths = [curve([(mx + x, my + y * .95) for x, y in flock], 1.0) for flock in FLOCKS]
    return q, tufts, paths, whole


@functools.lru_cache(None)
def mind_swarm_web(frame, size=(200, 144), seed=21):
    """Grass at night, dark violet, over which lights flow in long curved flocks. 0-3 the night spreads, 4-7 the flocks flow on by
    one place (loop), 8-9 it goes."""
    w, h = size; im, p = blank(size); grown, beat, fade = stage(frame, 4, 4); g = min(1.13, grown * 1.13); q, tufts, paths, whole = night_grass(size, seed); b = beat or 0
    glow = Image.new("L", size); pen = ImageDraw.Draw(glow)
    for j, path in enumerate(paths):
        for i in range(0, len(path) - 6, 6): r = 5 * math.sin(math.pi * i / len(path)) ** .6; pen.ellipse([path[i][0] - r * 1.4, path[i][1] - r * .8, path[i][0] + r * 1.4, path[i][1] + r * .8], fill=128)
        for i in range(0, len(path) - 6, 3): r = 1.7 * math.sin(math.pi * i / len(path)) ** .6; pen.ellipse([path[i][0] - r * 1.4, path[i][1] - r * .8, path[i][0] + r * 1.4, path[i][1] + r * .8], fill=255)
    lit = glow.load()
    for y in range(h):
        for x in range(w):
            d = g - q[y * w + x]
            if d <= 0: continue
            if fade and soft(x / 3, y / 8, seed + 9) < (.4, .68)[fade - 1]: continue
            rough = soft(x / 3, y / 9, seed + 5)
            zone = 0 if d < .07 + .1 * rough else 1 if d < .3 + .16 * rough or soft(x / 24, y / 15, seed + 3) > .6 else 2
            c = DUSK[zone]
            if lit[x, y] and fade < 2: c = (222, 104, 232, 170) if lit[x, y] > 200 else (134, 54, 180, 170) if zone else c
            p[x, y] = c
    pen = ImageDraw.Draw(im)
    for j, (x, y, lean) in enumerate(tufts):
        if whole[y * w + x] > g - .02 or fade and j % (4 - fade) == 0: continue
        for i in range(3): tall = 4 + (i * 7 + j) % 5; c = DUSK[4 if i == j % 3 else 3]; pen.line([x + i - 1, y, round(x + i - 1 + lean * (1 + i * .5) + (i - 1) * 1.5), y - tall], fill=veil(c, 170) if fade == 2 else c)
    p = im.load()
    for j, path in enumerate(paths):          # the bright middle of each flock
        n = len(path)
        for i, (x, y) in enumerate(path):
            if fade == 2 or math.sin(math.pi * i / n) < .22 or q[int(y) * w + int(x)] > g - .04: continue
            run = (i - b * 4 - (2 if beat is None else 0) + j * 5) % 16
            if run < 11 and not (fade and run > 5): put(p, size, int(x), int(y), WHITE if 3 <= run < 7 else PINK[2] if run < 9 else PINK[1], True); put(p, size, int(x), int(y) + 1, PINK[1] if 2 <= run < 8 else (200, 80, 214, 255))
    for j, path in enumerate(paths):
        n = len(path); apart = 5.0; count = int(n / apart)
        for k in range(count * 2):
            row = k // 2; u = (row + (b + (.5 if beat is None else 0)) / 4 + (k % 2) * .43) * apart
            if u >= n - 1: continue
            x, y = path[int(u)]; x2, y2 = path[min(n - 1, int(u) + 3)]; long = math.hypot(x2 - x, y2 - y) or 1; nx, ny = -(y2 - y) / long, (x2 - x) / long
            wide = 7 * math.sin(math.pi * u / n) ** .7 + 1; off = (noise(row, j * 7 + k % 2, 5) - .5) * 2 * wide; x += nx * off; y += ny * off * .8
            xi, yi = int(x), int(y)
            if not (2 < xi < w - 3 and 2 < yi < h - 3) or q[yi * w + xi] > g - .04: continue
            if fade and (row + k) % (3 - fade + 1) == 0 or fade == 2 and row % 2: continue
            tones = (PINK, LILAC, PALE, PINK, PALE)[(row * 3 + j + k) % 5]
            if (row + j * 2 + k) % 4 == 0: glint(p, size, xi, yi, True, tones)
            else:
                put(p, size, xi, yi, tones[2], True); bx, by = int(x - (x2 - path[int(u)][0]) / long * 1.6), int(y - (y2 - path[int(u)][1]) / long * 1.6)
                if (bx, by) != (xi, yi): put(p, size, bx, by, tones[1], True)
                else: put(p, size, xi - 1, yi, tones[1], True)
                put(p, size, xi, yi + 1, tones[0])
    return snapped(tidy(im, 2))


# Viper ----------------------------------------------------------------------------------------------------------------------------
OLIVE = ramp("1a2208 465218 78882a a8b648 d6de84")
CREAM = ramp("5c4c20 b09c58 ecdca4 fff8d8")
MARK = ((62, 22, 110, 255), (118, 56, 180, 255), (170, 112, 226, 255))
MOUTH = ((96, 14, 60, 255), (206, 70, 120, 255), (250, 150, 170, 255))
POISON = ((70, 20, 120, 255), (150, 70, 220, 255), (220, 170, 255, 255))
DRY = ((150, 108, 58, 170), (226, 196, 128, 170), (244, 222, 160, 170), (120, 82, 44, 255), (255, 240, 196, 255), (176, 134, 76, 255))          # rim, sand, drift, groove, ridge, stone
STRAW = ramp("3a3410 6c6820 a49c3c d4c868")
SLOUGH = ((150, 130, 96, 255), (250, 244, 220, 170), (222, 208, 170, 170), (255, 255, 244, 255))
# Where its body runs from the ground to its neck, where its head is, how it is turned and how wide its jaws are open.
BITE = (([(0, 0), (0, -9)], (0, -11), -1.57, 0), ([(0, 0), (-5, -15), (0, -28)], (2, -33), -1.0, .12), ([(0, 0), (-9, -18), (5, -34), (-6, -50)], (-4, -57), -.62, .55),
        ([(0, 0), (-11, -20), (6, -36), (2, -54)], (7, -61), -.16, 1), ([(0, 0), (-8, -18), (8, -31), (24, -42)], (33, -46), .2, 1), ([(0, 0), (-7, -18), (9, -29), (27, -36)], (37, -38), .3, .14),
        ([(0, 0), (-8, -18), (7, -31), (19, -41)], (27, -45), .12, 0), ([(0, 0), (-9, -18), (4, -32), (-1, -46)], (4, -52), -.2, 0), ([(0, 0), (-5, -14), (2, -26)], (6, -31), -.42, 0),
        ([(0, 0), (-1, -12)], (0, -15), -.9, 0), ([(0, 0), (0, -3)], (0, -4), -1.35, 0), None)


def viper_skin(far, side, r):
    if side > .42: return CREAM[1] if far % 3.6 < 1.1 or side > .86 else CREAM[3] if side < .6 else CREAM[2]
    if abs(far % 12 - 6) / 6 + abs(side + .32) / .6 < .82: return MARK[0] if abs(far % 12 - 6) / 6 + abs(side + .32) / .6 > .56 else MARK[1] if side > -.5 else MARK[2]
    return OLIVE[1] if side > .22 else OLIVE[4] if -.84 < side < -.6 else OLIVE[3] if side < -.36 else OLIVE[2]


def viper_head(im, at, angle, gape, tongue=False):
    """Its head from the side: a flat skull with a brow over a yellow eye, a cream lower jaw, two long fangs."""
    size = im.size; up = angle - gape * .42; low = angle + gape * .78
    def top(x, y): return turn(at[0] + x, at[1] + y, up, at[0] - 2, at[1] + 1)
    def bottom(x, y): return turn(at[0] + x, at[1] + y, low, at[0] - 2, at[1] + 1)
    if gape > .1: paint(im, Shape(size).poly([top(-2, 0), top(17, 1), bottom(15, 3), bottom(-2, 3)]).mask(), (MOUTH[0], MOUTH[0], MOUTH[1], MOUTH[2]), light=gape > .5)
    if tongue: s = Shape(size).line([top(18, 2), top(26, 3), top(30, 1)], [1.2, 1]).line([top(26, 3), top(30, 5.4)], [1, 1]).mask(80); im.paste((214, 40, 70, 255), None, s)
    paint(im, Shape(size).poly(closed([bottom(-5, 2), bottom(6, 2.2), bottom(16, 2.6), bottom(18.4, 4), bottom(15, 6), bottom(5, 7.4), bottom(-5, 7)], 4)).mask(), (OLIVE[0], CREAM[1], CREAM[2], CREAM[3]))
    if gape > .3:
        for x in (9, 13): paint(im, Shape(size).poly([bottom(x - 1, 2.6), bottom(x + .4, -.4 - gape), bottom(x + 1.4, 2.6)]).mask(100), (CREAM[0], CREAM[2], CREAM[3], WHITE), line=False)
    long = 3 + gape * 6.5
    for x, k in ((12.5, .8), (16.5, 1)):          # fangs
        paint(im, Shape(size).poly([top(x - 1.5, 1), top(x + 1.6, 1), top(x - .2 - gape * 1.5, 1.4 + long * k), top(x - 1.2 - gape, 1 + long * k * .6)]).mask(90), (OLIVE[0], (190, 180, 150, 255), (244, 240, 220, 255), WHITE))
    skull = Shape(size).poly(closed([top(-6, -6), top(4, -8.4), top(12, -7), top(19, -3.6), top(21.6, -.6), top(20, 1.6), top(8, 2.4), top(-5, 3)], 4)).mask(); paint(im, skull, OLIVE, deep=2)
    core = inside(skull); im.paste(CREAM[2], None, both(Shape(size).line([top(4, 1.4), top(19, .8)], [1.6, 1.4]).mask(), core)); im.paste(MARK[1], None, both(Shape(size).poly([top(-4, -6), top(3, -7.4), top(6, -5), top(1, -3), top(-5, -3)]).mask(), core))
    im.paste(OLIVE[4], None, both(Shape(size).line([top(6, -7), top(13, -5.6), top(18, -3)], [1, 1.6, 1]).mask(), core))
    eye = Shape(size).oval(*top(10.4, -2.6), 2.3, 2.1).mask(110); im.paste(OLIVE[0], None, around(eye)); im.paste((255, 214, 40, 255), None, eye); p = im.load(); ex, ey = top(10.4, -2.6); put(p, size, int(ex), int(ey), OLIVE[0], True); put(p, size, int(ex), int(ey) - 1, OLIVE[0], True); put(p, size, int(ex) - 1, int(ey) - 1, WHITE, True)
    dash(im, top(6.4, -5.6), top(13.6, -4.4), OLIVE[0]); p = im.load(); put(p, size, *map(int, top(19, -1.6)), OLIVE[0], True)


@functools.lru_cache(None)
def viper_bite(frame, size=(104, 92), bx=45):
    """A thick olive and cream snake with violet diamonds shoots out of the ground in an S, opens its jaws and bites to the right,
    then glides back into its hole. The hit is frame 4."""
    im, p = blank(size); pose = BITE[frame]; ground = 88; wide = (9, 11, 12, 12, 12, 12, 12, 12, 11, 10, 8, 6)[frame]
    back, front = mound(size, bx, ground, wide + 4.5 + (2 if frame in (0, 11) else 0), 4 + frame % 2 * 0)
    if pose:
        spine, head, angle, gape = pose; pts = [(bx + x, ground + 1 + y) for x, y in spine]; at = (bx + head[0], ground + head[1])
        neck = turn(at[0] - 5, at[1] + 1, angle, at[0], at[1]); line = [*pts, neck] if len(pts) > 2 or frame in (1, 8) else [pts[0], neck]
        n = len(line); widths = [wide] + [wide + 1] * max(0, n - 3) + [wide - .5, 8.6][:n - 1] if n > 2 else [wide, 8.6]
        skinned(im, tube(size, line, widths), viper_skin, OLIVE[0])
        if frame != 10: viper_head(im, at, angle, gape, frame in (1, 2, 7))
        else: viper_head(im, (at[0], at[1] + 2), angle, 0)
        if frame == 10: im = im.crop((0, 0, size[0], ground)).crop((0, 0, *size))
    if frame == 4:          # the hit
        p = im.load(); hx, hy = bx + 50, ground - 40
        for i, (dx, dy) in enumerate(((0, -9), (6, 1), (-1, 10), (5, -17))): glint(p, size, hx + dx, hy + dy, i < 2, POISON)
    if frame in (3, 4, 5):          # venom
        p = im.load(); spine, head, angle, gape = pose; t = frame - 3
        for j in range(4): x = bx + head[0] + 15 + j * 3 + t * 3; y = ground + head[1] + 6 + j * 2 + t * (3 + j); put(p, size, int(x), int(y), POISON[1], True); put(p, size, int(x), int(y) - 1, POISON[2], True); put(p, size, int(x), int(y) + 1, POISON[0], True); put(p, size, int(x) + 1, int(y), POISON[0], True)
    out = back.copy(); out.alpha_composite(im); out.paste(back, None, front)
    if frame == 11: out = holes(faded(out, 170), .7, 6)
    p = out.load()
    for j, (vx, vy, big, kind) in enumerate(CLODS):          # earth
        t = (frame if frame < 4 else frame - 9) + .5
        if not 0 < t < 3.6: continue
        x = bx + vx * t * 3.4 * (1 if frame < 4 else .6); y = ground - 3 + vy * t * 2.1 * (1 if frame < 4 else .5) + 1.1 * t * t
        if y < ground and 2 < x < size[0] - 3: m = Shape(size).oval(x, y, big * .9, big * .8).mask(100); paint(out, m, (SOIL[0], SOIL[1], SOIL[2], SOIL[3]))
    return snapped(tidy(out, 2))


def viper_hit(frame, size=(44, 44)):
    """Two fangs go in and leave two holes from which violet drops run."""
    im, p = blank(size)
    for k, (fx, fy) in enumerate(((16, 20), (27, 18))):
        if frame < 3:
            long = (13, 17, 9)[frame]; top = (fx - 5 - (2 - frame) * 2, fy - long); m = Shape(size).line([top, (fx - 3.4, fy - long * .5), (fx, fy)], [(4.6, 3.6, 2)[frame], (3.4, 2.6, 1.4)[frame], .8]).mask(90)
            im.paste(POISON[0] if frame < 2 else POISON[1], None, around(m)); im.paste(WHITE if frame < 2 else POISON[2], None, m)
            if frame < 2: im.paste(CREAM[2], None, less(m, shift(m, 1, 0)))
        p = im.load()
        if frame >= 1:          # the cut and the drops that fall out of it
            fade = max(0, frame - 3); cut = Shape(size).line([(fx - 1.6, fy - 3), (fx, fy + 1), (fx + .6, fy + 3.4)], [1, 2.6 - fade * .6, 1]).mask(90)
            im.paste(POISON[1] if fade < 2 else veil(POISON[1], 170), None, around(cut)); im.paste(POISON[0], None, cut); p = im.load()
            for n in range(3):
                t = frame - 1 - n * 1.2
                if t < 0 or frame == 5 and n == 0: continue
                x = fx + (1, -2, 2)[n] + k; y = int(fy + 6 + t * 4.4 + t * t * .5)
                if y > 40: continue
                for i, j, c in ((0, 0, 2), (0, 1, 1), (1, 1, 1), (1, 0, 1), (0, -1, 1), (0, -2, 0), (-1, 0, 0), (-1, 1, 0), (2, 0, 0), (2, 1, 0), (0, 2, 0), (1, 2, 0), (1, -1, 0)): put(p, size, x + i, y + j, POISON[c] if frame < 5 else POISON[min(c, 1)], True)
    if frame in (1, 2):
        for i, (dx, dy) in enumerate(((-9, -3), (12, -6), (9, 9))): glint(p, size, 21 + dx * (1 + frame * .3), 20 + dy * (1 + frame * .3), frame == 1 and i < 2, POISON)
    return snapped(tidy(im, 2))


WINDS = ((-58, -20, 0), (22, -34, 1), (-14, 28, 2))          # where a snake went sideways over the sand
BURROWS = ((-70, 22, 8), (52, 6, 9), (-8, -30, 7), (30, 44, 7))
SHED = ((40, -8), (58, -20), (74, -12), (82, 4), (70, 16))


@functools.lru_cache(None)
def dry_ground(size, seed):
    w, h = size; mx, my = w / 2, h / 2; q = [blot((x + .5 - mx) / 101, (y + .5 - my) / 72, seed, .3) for y in range(h) for x in range(w)]; q = torn(q, size, seed, (26, 3.4, .3), (7, 2.6, .1), .6)
    rng = random.Random(seed); tufts = []
    for _ in range(6000):
        x, y = rng.randrange(8, w - 8), rng.randrange(12, h - 4); far = q[y * w + x]
        if len(tufts) < 34 and (.55 < far < .93 or rng.random() < .12 and far < .9) and all(abs(x - u) > 13 or abs(y - v) > 9 for u, v, *_ in tufts) and all(math.hypot(x - mx - u, (y - my - v) * 1.5) > 15 for u, v, _ in BURROWS): tufts.append((x, y, rng.uniform(-1.5, 1.5), rng.randrange(3)))
    return q, tufts


@functools.lru_cache(None)
def viper_web(frame, size=(208, 150), seed=16):
    """Dry sand between tufts of yellowed grass: the slanted parallel marks of a snake that went sideways, holes with thrown up
    rims, a shed skin. 0-4 it spreads, 5-7 the grass sways and grains glint in the marks (loop), 8-9 it goes."""
    w, h = size; im, p = blank(size); grown, beat, fade = stage(frame, 5, 3); g = min(1.13, grown * 1.13); q, tufts = dry_ground(size, seed); b = beat or 0; mx, my = w / 2, h / 2
    for y in range(h):
        for x in range(w):
            d = g - q[y * w + x]
            if d <= 0: continue
            if fade and soft((x + y * .6) / 9, (y - x * .25) / 3, seed + 9) < (.4, .68)[fade - 1]: continue
            v = soft((x + y * .6) / 26, (y - x * .25) / 7, seed + 2)
            p[x, y] = DRY[0] if d < .035 + .05 * soft(x / 5, y / 3, seed + 4) else DRY[2] if v > .6 else DRY[0] if v < .26 else DRY[1]
    def shown(x, y): return 0 <= int(x) < w and 0 <= int(y) < h and q[int(y) * w + int(x)] < g - .08
    layer = Image.new("RGBA", size); groove, ridge = Shape(size), Shape(size)
    for wx, wy, kind in WINDS:          # each mark is a slanted stroke with a hook at its end
        for k in range(6):
            x = mx + wx + k * 13; y = my + wy + k * 5.4 + (k % 2) * 1.5; long = 19 + (k * 5 + kind * 3) % 7
            if not shown(x + 4, y) or not shown(x + long * .8, y - long * .4): continue
            pts = [(x - 3, y + 3.6), (x, y + .4), (x + long * .5, y - long * .2), (x + long, y - long * .46), (x + long + 3.4, y - long * .46 - 3.4)]
            ridge.line([(u + .6, v + 1.3) for u, v in pts], [1.4, 2.6, 3, 2.2, 1]); groove.line(pts, [1.2, 2.2, 2.6, 1.8, .9])
    gm, rm = groove.mask(), less(ridge.mask(), groove.mask())
    if fade: gone = speckle(size, (.66, .42)[fade - 1], 5, 3); gm, rm = both(gm, gone), both(rm, gone)
    layer.paste(DRY[4], None, rm); layer.paste(DRY[3], None, gm); layer.paste(DRY[5], None, less(gm, shift(gm, 0, 1)))
    for k, (ux, uy, wide) in enumerate(BURROWS):
        if not shown(mx + ux, my + uy) or fade == 2 and k % 2: continue
        hole, _ = mound(size, mx + ux, my + uy, wide, 7 + k, 9); layer.alpha_composite(hole if not fade else faded(hole, 170))
    if shown(mx + SHED[2][0], my + SHED[2][1]) and fade < 2:          # the shed skin
        body = tube(size, [(mx + x, my + y) for x, y in SHED], [1.6, 5.4, 6, 5.4, 4.4, 1.2])
        skin = Image.new("RGBA", size); skinned(skin, body, lambda far, side, r: SLOUGH[3] if side < -.5 else SLOUGH[0] if far % 4 < 1.2 and abs(side) < .8 or int(far / 2 + side * 3) % 3 == 0 else SLOUGH[1] if side < .3 else SLOUGH[2], SLOUGH[0])
        layer.alpha_composite(skin if not fade else holes(skin, .6, 3))
    im.alpha_composite(layer); pen = ImageDraw.Draw(im)
    for j, (x, y, lean, kind) in enumerate(tufts):
        if not shown(x, y) and q[y * w + x] > g - .03 or fade and j % (4 - fade) == 0: continue
        sway = (0, .8, -.6)[(b + j) % 3] if beat is not None else 0
        for i in range(4): tall = 5 + (i * 7 + j) % 5; c = STRAW[(1, 3, 2, 1)[(i + kind) % 4]]; pen.line([x + i - 1, y, round(x + i - 1 + (lean + sway) * (1 + i * .4) + (i - 1.5) * 1.6), y - tall], fill=c)
        pen.line([x - 2, y + 1, x + 3, y + 1], fill=STRAW[0])
    p = im.load()
    if beat is not None:          # grains that glint
        for j, (wx, wy, kind) in enumerate(WINDS):
            k = (b * 2 + j) % 6; x = mx + wx + k * 13 + 8; y = my + wy + k * 5.4 - 3
            if shown(x, y): glint(p, size, x, y, True, (DRY[3], DRY[4], WHITE))
            k = (b * 2 + j + 3) % 6; x = mx + wx + k * 13 + 14; y = my + wy + k * 5.4 - 6
            if shown(x, y): glint(p, size, x, y, False, (DRY[3], DRY[4], WHITE))
    return snapped(tidy(im, 2))


# Icons ----------------------------------------------------------------------------------------------------------------------------
def pictures():
    """name: (cells, directions, pictures per second, loops, varied)"""
    return {
        "great_hornet": ([great_hornet(i) for i in range(12)], 1, 14, False, False), "sting_fall": ([sting_fall(i) for i in range(2)], 1, 10, True, False), "sting_stuck": ([sting_stuck(i) for i in range(10)], 1, 14, False, False),
        "sting_mark": ([sting_mark(i) for i in range(8)], 1, 10, False, False),
        "brood_spider": ([brood_spider(i) for i in range(12)], 1, 9, False, False), "egg_burst": ([egg_burst(i) for i in range(12)], 1, 13, False, False), "egg_web": ([egg_web(i) for i in range(10)], 1, 9, False, False),
        "swarm_mind": ([swarm_mind(i) for i in range(12)], 1, 10, False, False), "mind_wasp": ([mind_wasp(i) for i in range(6)], 1, 13, True, False), "mind_sting": ([mind_sting(i) for i in range(6)], 1, 15, False, False),
        "mind_swarm_web": ([mind_swarm_web(i) for i in range(10)], 1, 9, False, False),
        "viper_bite": ([viper_bite(i) for i in range(12)], 1, 13, False, False), "viper_hit": ([viper_hit(i) for i in range(6)], 1, 15, False, False), "viper_web": ([viper_web(i) for i in range(10)], 1, 9, False, False),
    }


def icons():
    """For cards and lists, at most 48 pixels wide and high: the head of the hornet, the face of the spider, the scarab of lights, the open jaws of the viper."""
    scarab = swarm_mind(5, (56, 120), .36, 28.0); viper = Image.new("RGBA", (48, 48))
    skinned(viper, tube((48, 48), [(13, 47), (9, 36), (15, 26)], [12, 11, 8.6]), viper_skin, OLIVE[0]); viper_head(viper, (19, 21), -.16, 1)
    return {"BUG+NORMAL": great_hornet(5).crop((68, 22, 116, 70)), "BUG+POISON": brood_spider(5).crop((48, 44, 96, 92)), "BUG+PSYCHIC": scarab.crop(scarab.getbbox()), "NORMAL+POISON": viper}
