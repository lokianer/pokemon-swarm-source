"""More pictures of fused attacks for fusion_art.py: the ice blade, the frost venom, the crystal star and the blade leaf.

All of them are drawn by this file, nothing comes from the games. The bodies (blade, icicle, star, leaves) are asked pixel by pixel
which face of them lies there, so they can be turned and made smaller. Frost grows as fronds: a quill with barbs. The grounds:
scratches of skates filled with rime, a flower of violet frost, ice with light drifting below it, a meadow of steel blades combed
into waves."""
import functools, math, pathlib, random, sys
from PIL import Image, ImageDraw

sys.dont_write_bytecode = True
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from fusion_art import lerp, noise, outlined, ramp
from fusion_art_tree import Field, put, tidy
from fusion_art_spirits import soft, veil
from fusion_art_wilds import bare, blank, clamp, cropped, lobed, shore, stage
from fusion_art_frost import shatter

TAU = math.tau
NONE = (0, 0, 0, 0)
WHITE = (255, 255, 255, 255)
FLAT = .72           # the ground is seen from above at an angle: this much as high as wide
# From the line around it to the light.
ICE = ramp("16306c 2460b0 409ce0 80ccf4 c4ecfc ffffff")
STEEL = ramp("12141c 2a2e3e 4a5268 7a869c b2bece ecf2f6")
VIO = ramp("280a40 581a88 9034c4 c86ce8 ecb4f8 fff0ff")
GRN = ramp("143c14 2c8424 6cd038 c4f878")
LEAF = ramp("103818 1c6c28 38a838 78dc50 d0f890")
STAR = ramp("2c3c98 f496d2 7cbcf4 a8f0d8 d0f0ff ffffff")          # line, pink shade, blue, mint, pale, light
ROSE = ramp("b03c88 f070b8 ffb0dc ffe4f4")
MINT = ramp("1c9c80 58dcb0 a8f8d8 e4fff4")
GLASS = ramp("2c4ca0 5c94d8 94c8f0 c0e4fc")


def render(w, h, tone, k=1.0, line=None, least=2):
    """Asks every pixel for its colour. k: how large, 1 = as drawn."""
    im, p = blank(round(w * k), round(h * k))
    for y in range(im.height):
        for x in range(im.width):
            c = tone((x + .5) / k, (y + .5) / k)
            if c: p[x, y] = c
    tidy(im, least)
    return outlined(im, line) if line else im


def over(im, top, at=(0, 0)): im.alpha_composite(top, at); return im
def fbm(x, y, seed): return soft(x, y, seed) * .65 + soft(x * 2.1 + 3, y * 2.1 + 5, seed + 7) * .35


def glint(p, size, x, y, big, tones=(WHITE, ICE[4])):
    """A point of light, never a pixel on its own. tones: heart, rays."""
    x, y = int(x), int(y)
    for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1)): put(p, size, x + i, y + j, tones[1], True)
    if big:
        for i, j in ((2, 0), (-2, 0), (0, 2), (0, -2)): put(p, size, x + i, y + j, tones[1], True)
    put(p, size, x, y, tones[0], True)


def splinter(pen, x, y, a, long, wide, tones):
    """A splinter that points along a. tones: line, shade, light."""
    c, s = math.cos(a), math.sin(a); tip = (x + c * long, y + s * long); back = (x - c * long * .5, y - s * long * .5)
    pen.polygon([tip, (x - s * wide, y + c * wide), back, (x + s * wide, y - c * wide)], fill=tones[0])
    pen.polygon([tip, (x - s * wide * .6, y + c * wide * .6), back], fill=tones[1]); pen.polygon([tip, (x + s * wide * .6, y - c * wide * .6), back], fill=tones[2])


# Ice blade ------------------------------------------------------------------------------------------------------------------------
def halberd_tone(X, Y, shine):
    """The blade of a glaive of ice, point down, in a mount of dark steel, in a room of 56 x 92. shine: where the light runs, 0 to 1."""
    u = X - 30
    if 30 <= Y < 91.6:
        t = (Y - 30) / 61.6; taper = min(1.0, (1 - t) * 2.1) ** .72
        left = -(4.6 + 1.2 * t) * taper; right = (6.5 + 7.5 * math.sin(math.pi * t ** .9) ** .8) * taper
        if Y < 37 and abs(u) < 3.2 and Y < 41 - abs(u) * 2.4: pass          # the tongue of the mount lies over it
        elif left <= u <= right:
            ridge = 1.6 * math.sin(math.pi * t) * taper; band = abs(((Y + u * .9) - (30 + shine * 84)))
            if abs(u - ridge) < .62: return ICE[5]
            if u < ridge: tone = 5 if u - left < 1.1 and t < .8 else 4
            else:
                e = right - u; tone = 5 if e < 1.2 else 3 if e < 3.1 else 1 if fbm(X / 4.5, Y / 9, 3) > .6 else 2
            if (Y * .9 + X * 1.7) % 19 < 1 and tone < 5: tone += 1          # cleavage
            if band < 3: tone = min(5, tone + (2 if band < 1.5 else 1))
            return ICE[tone]
    if 21.5 <= Y < 41:          # the mount
        wide = 5.5 + (Y - 21.5) * .62 if Y < 33 else 3.2 if Y < 41 - abs(u) * 2.4 else -1
        if Y >= 31 and Y < 33 and abs(u) > 3.2: wide = 12.6 if (abs(u) > 8.5 or Y < 32) else -1          # two lugs
        if abs(u) <= wide:
            if 25.5 <= Y < 27.2: return STEEL[4] if u < 2 else STEEL[3]
            if Y < 23: return ICE[5] if noise(int(X / 2), 5) < .6 else STEEL[3]          # rime lies on it
            if abs(u) < 1 and 28.5 < Y < 30.5: return ICE[4]          # a rivet of ice
            return STEEL[3] if u < -wide + 2.2 else STEEL[1] if u > wide - 2.6 else STEEL[2]
    if 7 <= Y < 21.5 and abs(u) < 2.1: return STEEL[4] if (Y % 4.5) < 1.2 else STEEL[3] if u < -.4 else STEEL[1]
    d = math.hypot(u, Y - 5.6)
    if d < 3.5: return STEEL[4] if d < 1.6 and u < .5 else STEEL[2] if u + (Y - 5.6) < 1 else STEEL[1]
    return None


def chain(frame, swing=1.0):
    """Hangs from the mount and swings. Its own picture, to be laid over."""
    im, p = blank(56, 92); x, y = 18.6, 31.5; places = []
    for j in range(8):
        a = math.pi / 2 + swing * .42 * ((j + 1) / 8) ** .8 * math.sin(TAU * (frame - j * .42) / 6)
        places.append((x, y, a)); x += math.cos(a) * 3.4; y += math.sin(a) * 3.4
    for j, (x, y, a) in enumerate(places):
        X, Y = round(x), round(y)
        if j % 2 == 0:
            for i, k in ((0, 0), (0, 1), (0, 2), (0, 3)): put(p, im.size, X - 1, Y + k, STEEL[3], True); put(p, im.size, X + 1, Y + k, STEEL[2], True)
            put(p, im.size, X, Y - 1, STEEL[4], True); put(p, im.size, X, Y + 4, STEEL[2], True)
        else:
            for k in range(0, 4): put(p, im.size, X, Y + k, STEEL[4] if k < 2 else STEEL[3], True)
    im = outlined(im, STEEL[0]); pen = ImageDraw.Draw(im); x, y, a = places[-1]; x += math.cos(a) * 4; y += math.sin(a) * 4
    weight = Image.new("RGBA", im.size); wp = ImageDraw.Draw(weight); splinter(wp, x + math.cos(a) * 3, y + math.sin(a) * 3, a, 5.5, 2.6, (ICE[2], ICE[2], ICE[4]))
    return over(im, outlined(weight, ICE[0]))


def ice_halberd(frame, k=1.0):
    w, h = round(56 * k), round(92 * k); im, p = blank(w, h)
    if k == 1:          # frost smoking off it, behind the blade
        for j in range(9):
            age = ((frame + j * 2.6) % 6) / 6; bx = 30 + (-9, 14, 12, -8, 15, -7, 9, 13, -6)[j]; by = 34 + j * 5.4
            x = bx + 3.5 * math.sin(age * 5 + j * 1.7) + (5 * age if bx > 30 else -5 * age); y = by - age * 17; r = .9 + 2.5 * math.sin(math.pi * age) ** .8
            for py in range(int(y - r - 1), int(y + r + 2)):
                for px in range(int(x - r - 1), int(x + r + 2)):
                    d = math.hypot(px + .5 - x, py + .5 - y)
                    if d < r and r > 1.3: put(p, im.size, px, py, veil(ICE[5] if age < .45 else ICE[4], 170 if age < .7 else 110))
        tidy(im, 3)
    body = render(56, 92, lambda X, Y: halberd_tone(X, Y, frame / 6), k)
    a = body.load(); b = outlined(body, ICE[0]); q = b.load()
    for y in range(h):          # the line around steel is steel
        for x in range(w):
            if q[x, y] == ICE[0] and not a[x, y][3] and any(0 <= x + i < w and 0 <= y + j < h and a[x + i, y + j] in STEEL for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1))): q[x, y] = STEEL[0]
    over(im, b); p = im.load()
    if k == 1:
        over(im, chain(frame)); p = im.load(); pen = ImageDraw.Draw(im)
        for x, a, long in ((24, -2.3, 5), (36, -.75, 6), (20, -2.75, 3.5), (39.5, -.4, 3.5)):          # it stands in a burst of ice
            piece = Image.new("RGBA", im.size); splinter(ImageDraw.Draw(piece), x, 90.5, a, long, 1.9, (ICE[2], ICE[2], ICE[4])); over(im, outlined(piece, ICE[0]))
        p = im.load(); t = frame / 6; gy = 30 + t * 84 - 6
        if 34 < gy < 84: glint(p, im.size, 30 + 5 * math.sin(math.pi * (gy - 30) / 61), gy, True)
        im = im.crop((0, 0, 56, 92))
    return im


def ice_cut(frame):
    """A crescent of ice sweeps round and bursts into splinters."""
    w, h = 60, 44; R = 24; ox, oy = 24, 31; qx, qy = 19.6, 38.6; Ri = 25.2; bulge = math.atan2(-.86, .5)
    shown = (.42, .8, 1, 1, 1, 1)[frame]
    def tone(X, Y):
        dx, dy = X - ox, Y - oy; a = math.atan2(dy, dx) - bulge; a = (a + math.pi) % TAU - math.pi; s = (a + math.pi / 2) / math.pi
        if not 0 < s < shown: return None
        part = int(s * 9); push = max(0, frame - 2) * 2.3 * (.4 + noise(part, 4))
        if frame >= 3 and (noise(part, 5) < (frame - 3) * .34 or noise(int(s * 26), 6) < .16): return None
        c, sn = math.cos(a + bulge), math.sin(a + bulge); X -= c * push; Y -= sn * push
        d1 = R - math.hypot(X - ox, Y - oy); d2 = math.hypot(X - qx, Y - qy) - Ri
        if d1 < 0 or d2 < 0: return None
        if frame < 2 and s > shown - .1: return ICE[5]
        return ICE[5] if d1 < (2.0 if frame < 4 else 1.0) else ICE[4] if d1 < 3.6 or (s * 31) % 3 < .8 else ICE[3] if d2 > 1.3 else ICE[2]
    im = render(w, h, tone, line=ICE[1])
    if frame >= 1:
        flying = Image.new("RGBA", (w, h)); pen = ImageDraw.Draw(flying); rng = random.Random(3)
        for j in range(5):
            a = bulge + (-1.25, -.5, .1, .5, 1.2)[j]; far = R + 2 + (frame - 1) * (1.2, 3.2, 1.8, 3.6, 2.2)[j]; long = (7.5 - frame * .7) * (.5, 1.1, .7, .95, .6)[j]
            if (j + .5) / 5 > shown or long < 1.6 or (frame == 5 and j % 2): continue
            splinter(pen, ox + math.cos(a) * far, oy + math.sin(a) * far, a + (rng.random() - .5) * 1.1, long, 1.3 + long * .12, (ICE[2], ICE[2], ICE[5]))
        over(im, outlined(tidy(flying, 3), ICE[0]))
    return tidy(im, 3)


@functools.lru_cache(None)
def rime_parts(size, radius, seed):
    """Scratches as skates leave them: seven long shallow arcs in two directions. Field.t: how far from the middle, id: which scratch."""
    w, h = size; mx, my = w / 2, h / 2; rng = random.Random(seed); f = Field(w, h); runs = []
    def inside(x, y): a = math.atan2(y, x); return math.hypot(x, y) / (radius * lobed(a, seed, .3))
    def run(points, strong, n):
        keep = [(x, y) for x, y in points if inside(x, y) < 1]
        if len(keep) < 24: return
        runs.append(keep); m = len(keep) - 1; last = None
        for i, (x, y) in enumerate(keep):
            u = i / m; r = strong * min(1, math.sin(math.pi * u) * 2.6) ** .8 * (.8 + .4 * soft(i / 14, n, seed)); at = (mx + x, my + y * FLAT); t = math.hypot(x, y)
            if last: f.line(last[0], at, last[1], r, last[2], t, z=strong + n * .01, strand=n, fine=.45)
            last = (at, r, t)
    for n, (a, off, bend, strong) in enumerate(((-.5, -.7, .3, 1.3), (-.02, -.3, -.24, 1.75), (-.36, .22, .34, 1.3), (.12, .66, -.2, 1.7), (.78, -.6, .3, 1.3), (1.38, .2, -.34, 1.75), (1.02, .62, .2, 1.25))):
        c, s = math.cos(a), math.sin(a); far = radius * 1.4          # each one a long shallow arc that keeps its distance from the middle
        run([(-s * off * radius + c * i * .8 - s * bend * radius * ((i * .8 / far) ** 2 - .3), c * off * radius + s * i * .8 + c * bend * radius * ((i * .8 / far) ** 2 - .3)) for i in range(-int(far / .8), int(far / .8))], strong, n)
    ticks = []          # needles of frost standing off one side of each scratch
    for k, keep in enumerate(runs):
        for i in range(6, len(keep) - 6, 4):
            if soft(i / 7, k, seed + 2) < .6 or noise(i, k, seed + 9) < .35: continue
            (x0, y0), (x1, y1) = keep[i - 2], keep[i + 2]; d = math.hypot(x1 - x0, y1 - y0) or 1; nx, ny = -(y1 - y0) / d, (x1 - x0) / d; side = 1 if k % 2 else -1
            long = 2.5 + 4 * noise(i, k, seed + 3) * math.sin(math.pi * i / len(keep)); lean = .7 * side
            ticks.append((keep[i][0], keep[i][1], (nx * side + (x1 - x0) / d * lean), (ny * side + (y1 - y0) / d * lean), long, math.hypot(*keep[i])))
    return f, ticks, runs


@functools.lru_cache(None)
def rime_sheet(size, radius, seed):
    """Thin ice in patches: for every pixel how far from the middle, how thick, whether light lies on it."""
    w, h = size; out = []
    for y in range(h):
        for x in range(w):
            dx, dy = x + .5 - w / 2, (y + .5 - h / 2) / FLAT; far = math.hypot(dx, dy); u = far / (radius * lobed(math.atan2(dy, dx), seed, .3))
            out.append((far, fbm(dx / 34 + 5, dy / 26 + 5, seed + 6) + .08 - .3 * u ** 3, soft(dx / 13 + dy / 20, dy / 4, seed + 7) > .62) if u < .96 else None)
    return out


def rime_web(frame, size=(200, 144), radius=98, seed=9):
    """0 to 3 the scratches run outwards over thin ice, 4 to 7 a shimmer of steel runs along them, 8 and 9 they go."""
    grown, beat, fade = stage(frame, 4, 4); w, h = size; f, ticks, runs = rime_parts(size, radius, seed); im, p = blank(w, h); mx, my = w / 2, h / 2
    front = radius * (.34, .6, .86, 1.3)[frame] if frame < 4 else 1e9
    def gone(x, y): return fade and soft(x / 6, y / 6, seed + 5) < (.34, .62)[fade - 1]
    for i, at in enumerate(rime_sheet(size, radius, seed)):          # thin ice in patches, the ground shows through
        if at and at[0] < front - 8 and at[1] > .4 + fade * .08: p[i % w, i // w] = ICE[2] if at[1] < .428 + fade * .08 else (WHITE if at[1] > .6 else ICE[4]) if at[2] else veil(ICE[4] if fade < 2 else ICE[3], 170)
    tidy(im, 3); frost, q = blank(w, h)
    for k, (x, y, nx, ny, long, t) in enumerate(ticks):
        if t > front - 6 or fade == 2 or (fade and k % 2): continue
        for j in range(1, round(long) + 1): put(q, size, int(mx + x + nx * j), int(my + (y + ny * j) * FLAT), ICE[5] if j < long * .6 else ICE[4], True)
    over(im, outlined(tidy(frost, 2), veil(ICE[1], 170))); p = im.load()
    for y in range(h):
        for x in range(w):
            i = y * w + x
            if f.d[i] > 0 or f.t[i] > front or gone(x, y): continue
            d, r = f.d[i], f.r[i]; cut = d <= -r + .8 or r < 1          # the cut itself, rime on both sides of it
            if fade == 2: p[x, y] = veil(STEEL[2] if cut else ICE[3], 170); continue
            c = (STEEL[2] if r > 1.15 else ICE[1]) if cut else ICE[5] if (x + y) % 3 else ICE[4]
            if front - f.t[i] < 9: c = ICE[5]
            if beat is not None:          # the shimmer
                wave = (f.t[i] / 46 + f.id[i] * .37 - beat / 4) % 1
                if wave < .13: c = STEEL[5] if cut else WHITE
                elif wave < .3 and cut: c = STEEL[3]
            p[x, y] = c
    if beat is not None:
        for k, keep in enumerate(runs):
            for i in range(10, len(keep) - 10, 3):
                x, y = keep[i]; t = math.hypot(x, y)
                if abs(((t / 46 + k * .37 - beat / 4) % 1) - .06) < .012 and noise(k, i // 30, beat) < .6: glint(p, size, mx + x, my + y * FLAT, noise(k, i, 3) < .5, (WHITE, STEEL[5]))
    return tidy(im, 3)


# Frost venom ----------------------------------------------------------------------------------------------------------------------
def icicle_tone(X, Y):
    """A crooked icicle in a room of 40 x 72, point down, with poison frozen into it."""
    if not 9 <= Y < 71.5: return None
    t = (Y - 9) / 62.5; mid = 20 + 4.2 * math.sin(t * 3.4 + .4) - 5 * t * t + 2.5; wide = 9.2 * (1 - t) ** .72 * (1 + .13 * math.sin(Y / 2.6) + .1 * math.sin(Y / 1.3 + 1)) + .5
    u = X - mid
    if abs(u) > wide or Y < 11.5 + 3.4 * abs(((X * .21) % 2) - 1) + 2 * noise(int(X / 3), 7): return None          # broken off above
    core = wide * (.58 - .2 * t) * (.75 + .5 * soft(Y / 6, 2, 11)); v = u + wide * .12
    if abs(v) < core and Y > 15 and t < .9:
        d = abs(v) / core; drop = soft(X / 2.6, Y / 3.4, 12)
        if drop > .74 and d < .8: return GRN[3] if drop > .84 else GRN[2]          # bubbles of poison
        return VIO[1] if d > .78 or v > core * .45 else VIO[3] if v < -core * .3 and d < .7 else VIO[2]
    if u < -wide + 1.5: return ICE[5]
    if u < -wide * .35: return ICE[4]
    if u > wide - 1.6: return ICE[2]
    return ICE[3] if (Y + X) % 9 > 1.2 else ICE[4]


@functools.lru_cache(None)
def venom_icicle(k=1.0, falls=True):
    im = render(40, 72, icicle_tone, k, ICE[0], 3)
    if falls and k == 1:          # the air it falls through
        pen = ImageDraw.Draw(im)
        for x, y, long in ((15, 0, 9), (22, 1, 6), (28, 0, 10), (33, 12, 8), (9, 14, 7)): pen.line([x, y, x, y + long], fill=veil(ICE[3], 170)); pen.line([x, y + long * .55, x, y + long], fill=ICE[4])
    return im


SPIKES = ((41, -.2, 24, 4.6), (31, .16, 28, 5), (52, .74, 33, 5.2), (19, -.78, 31, 4.8), (45, .34, 47, 6.6), (27, -.4, 45, 6.2), (36, -.04, 60, 7.4))          # foot, lean, length, width: the ones in front first
CUTS = (.36, .68)          # where a spike breaks, along it


def spike_at(X, Y, x0, lean, long, wide):
    """Where a point lies in a crystal that stands at x0 and leans: along it, across it, half its width there. Or None."""
    dx, dy = X - x0, Y - 72.5; c, s = math.cos(lean), math.sin(lean); u = dx * s - dy * c; v = dx * c + dy * s
    if not 0 <= u <= long: return None
    sh = long * .24; half = wide * (.28 + .72 * u / sh) if u < sh else wide * (long - u) / (long - sh)
    return (u, v, half) if abs(v) <= half else None


def spike_tone(j, u, v, half, long, wide, cracked):
    """Faces of pale ice, a ridge, and the poison that glows inside."""
    ridge = wide * .24 * (1 - u / long); sh = long * .24
    if cracked and any(abs(u + v * .7 - c * long) < .7 for c in CUTS): return ICE[1]
    if abs(v - ridge) < .55: return WHITE
    vein = abs(v - ridge * .4 + 1.2 * math.sin(u / 4.5 + j)) / (half * .34 * (.5 + .9 * soft(u / 6, j, 14)) + .01)
    if vein < 1 and long * .08 < u < long * .66 and half > 2.6: return VIO[4] if vein < .3 else VIO[3] if v < ridge or vein < .62 else VIO[2]
    if v < ridge: return ICE[5] if v < -half + 1.3 or (u + v * .9) % 12 < 1 else ICE[4]
    return ICE[2] if v > half - 1.3 or u < sh * .7 else ICE[3]


def crystals(grown, light=0, broken=0):
    """A cluster of uneven spikes of ice with poison frozen into them. broken: 1 they come apart along slanted cuts, 2 only stumps stand."""
    def tone(X, Y):
        for j, (x0, lean, long, wide) in enumerate(SPIKES):
            g = clamp(grown * 1.2 - (len(SPIKES) - 1 - j) * .03); long *= g; wide *= .5 + .5 * g; side = 1 if lean > 0 else -1
            for k in range(3 if broken else 1):          # its pieces, the upper ones slide off
                if broken == 2 and k == 1 and j % 2: continue
                ox, oy = ((0, 0), (side * 2.5, 4 + j % 3), (side * 6, 11 + j % 4))[k] if broken == 1 else ((0, 0), (side * (7 + j), long * .3), (side * (11 + j % 3 * 3), long * .56))[k] if broken else (0, 0)
                at = spike_at(X - ox, Y - oy, x0, lean, long, wide)
                if not at: continue
                u, v, half = at; q = (u + v * .7) / long
                if broken and not (-9 if k == 0 else CUTS[k - 1] + .02) <= q < ((1 if k == 2 else CUTS[k] - .02) if broken == 1 or k else CUTS[0] * .8): continue
                return spike_tone(j, u, v, half, long, wide, light == 8 and not broken)
        return None
    im = outlined(render(72, 72, tone, least=3), ICE[1]); p = im.load()
    if grown > .8 and broken < 2:          # drops of poison hang on a few edges
        for j, at, side in ((6, .56, -1), (4, .4, 1), (5, .66, -1), (2, .5, 1))[:4 if not broken else 2]:
            x0, lean, long, wide = SPIKES[j]; half = wide * (1 - at) / .76; c, sn = math.cos(lean), math.sin(lean)
            drop(p, im.size, x0 + sn * long * at + c * side * (half + 1), 72.5 - c * long * at + sn * side * (half + 1) + 1, 1.9)
    return im


def vapour(frame):
    """Violet and green vapour that rises in thin torn wisps. frame 0 to 6."""
    im, p = blank(72, 72); high = (18, 34, 50, 60, 66, 70, 70)[frame]; thin = (0, 0, 0, .05, .14, .26, .4)[frame]
    for j in range(7):
        x0 = 36 + (-15, -9, -4, 1, 6, 11, 16)[j]; top = high * (.55 + .45 * noise(j, 31)); rise = frame * 6
        for q in range(int(top)):
            u = q / top; y = 71 - q; x = x0 + (4 + 5 * u) * math.sin((q + rise) / 7.5 + j * 1.9) + (x0 - 36) * u * .5
            thick = (1.6 + 3.6 * math.sin(math.pi * min(1, u * 1.1)) ** .7) * (.5 + .9 * soft((q + rise) / 6, j, 33))
            if soft((q + rise) / 4.5, j * 3, 34) < .32 + thin + .12 * u or thick < 1.2 or (frame >= 4 and u < (frame - 3) * .2): continue          # torn
            n = round(thick)
            for i in range(n):
                edge = i == 0 or i == n - 1
                c = veil(VIO[2], 170) if edge and n > 2 else veil(VIO[3], 170) if n < 3 or u > .7 else GRN[3] if i == n // 2 and j % 2 and n > 3 else veil(GRN[2], 170) if j % 2 and i == n // 2 else VIO[4] if i == n // 2 else veil(VIO[3], 170)
                put(p, im.size, int(x) + i - n // 2, y, c, True)
    return tidy(im, 3)


def venom_shatter(frame):
    """The icicle shatters, vapour rises out of it, freezes into a cluster of crystals and breaks. Stands."""
    w, h = 72, 72; im, p = blank(w, h)
    if frame < 3:          # splinters of the icicle
        whole, _ = blank(w, h); whole.alpha_composite(venom_icicle(1.0, False).crop((0, 12, 40, 72)), (16, 12))
        over(im, tidy(shatter(whole, 36, 76, frame + .45, 5, cell=9, out=5.5, fall=.5, lose=frame * .3), 3)); p = im.load()
        if frame < 2:          # the flash on the ground
            for y in range(58, 72):
                for x in range(w):
                    d = math.hypot((x + .5 - 36) / (17 + frame * 9), (y + .5 - 71) / (9 - frame * 2)); n = soft(x / 3, y / 3, 30 + frame)
                    if d < 1 and n > .2 + d * .5: put(p, im.size, x, y, WHITE if d < .45 else VIO[4] if d < .7 else VIO[3], True)
    if 4 <= frame <= 8: over(im, crystals((.3, .56, .82, 1, 1)[frame - 4], frame))
    if frame >= 9: over(im, crystals(1, 0, frame - 8))
    if 1 <= frame <= 7: over(im, vapour(frame - 1))
    p = im.load()
    if frame in (7, 8):
        for j, (x, y) in enumerate(((35, 14), (15, 38), (60, 36), (27, 50), (50, 54))):
            if (j + frame) % 2: glint(p, im.size, x, y, j < 3, (WHITE, GRN[3]))
    return tidy(im, 3)


def drop(p, size, x, y, r):
    """A drop of poison with its line."""
    for py in range(int(y - r - 2), int(y + r + 3)):
        for px in range(int(x - r - 2), int(x + r + 3)):
            dx, dy = px + .5 - x, py + .5 - y; d = math.hypot(dx, dy / .85)
            if d < r: put(p, size, px, py, WHITE if dx + dy < -r * .7 and d < r * .75 else GRN[3] if dx + dy < 0 else GRN[2], True)
            elif d < r + 1: put(p, size, px, py, GRN[0], True)


DROPS = ((13, -7, 2.9), (-17, 6, 2.5), (-5, -15, 1.9), (6, 14, 2.2), (-29, -5, 1.7), (27, 6, 1.7))


@functools.lru_cache(None)
def mark_parts(size, radius, seed):
    """A patch of ice broken into a few large plates, and veins of poison that wander through it. For every pixel: how far out, which plate, how near a crack."""
    w, h = size; rng = random.Random(seed); seeds = []
    while len(seeds) < 9:
        a = TAU * rng.random(); far = radius * .9 * math.sqrt(rng.random()); at = (math.cos(a) * far, math.sin(a) * far)
        if all(math.hypot(at[0] - x, at[1] - y) > radius * .36 for x, y in seeds): seeds.append(at)
    plates = []
    for y in range(h):
        for x in range(w):
            dx, dy = x + .5 - w / 2, (y + .5 - h / 2) / FLAT; u = math.hypot(dx, dy) / (radius * lobed(math.atan2(dy, dx), seed, .42)) + (soft(x / 6, y / 6, seed + 1) - .5) * .14
            if u >= 1: plates.append(None); continue
            wx, wy = dx + 9 * (soft(x / 11, y / 11, seed + 2) - .5), dy + 9 * (soft(x / 11, y / 11, seed + 3) - .5); near = sorted((math.hypot(wx - sx, wy - sy), k) for k, (sx, sy) in enumerate(seeds))
            plates.append((u, near[0][1], near[1][0] - near[0][0]))
    veins = Field(w, h)
    for j, (a, long) in enumerate(((.35, 40), (1.75, 26), (2.9, 38), (4.05, 30), (5.3, 24))):
        for fork in (0, 1):
            x, y = math.cos(a) * 3, math.sin(a) * 3; b = a; last = None; reach = long if not fork else long * .75
            for i in range(int(reach)):
                if fork and i == int(long * .4): b += (.9 if j % 2 else -.9)
                b += (soft(i / 6, j * 5 + fork, seed + 4) - .5) * .5; x += math.cos(b); y += math.sin(b); r = (.85 if not fork else .5) * (1 - i / reach) ** .5 + .25; at = (w / 2 + x, h / 2 + y * FLAT)
                if last and (not fork or i > long * .4): veins.line(last, at, r, r, i - 1, i, z=1 - fork, strand=j)
                last = at
    return plates, veins


def venom_mark(frame, size=(96, 68), radius=44, seed=17):
    """A cracked patch of frosted ice with veins of violet poison in it. 0 to 2 it spreads, 3 to 5 the poison glows along the veins, 6 to 8 it melts."""
    w, h = size; plates, veins = mark_parts(size, radius, seed); im, p = blank(w, h); front = (.5, .8, 1.1)[frame] if frame < 3 else 1.1; melt = max(0, frame - 5)
    for y in range(h):
        for x in range(w):
            at = plates[y * w + x]
            if not at: continue
            u, plate, crack = at; i = y * w + x
            if u > front or crack < .8 + 2.4 * max(0, u - .55): continue          # the cracks gape towards the rim
            lost = melt and noise(plate, seed + 5) < (.3, .6, .86)[melt - 1]
            vein = veins.d[i] <= 1 and veins.t[i] < (14, 28, 99)[min(frame, 2)]
            if vein and not lost:
                d = veins.d[i]; wave = 3 <= frame <= 5 and abs(veins.t[i] - (6, 17, 28)[frame - 3]) < 5
                p[x, y] = (VIO[4] if d > 0 else WHITE if wave else VIO[3] if d < -.5 else VIO[2]); continue
            if lost: continue
            rim = crack < 2.2 + 2.4 * max(0, u - .55) or u > front - .07
            sheen = soft(x / 9 + y / 14, y / 3.5, seed + 6)
            c = ICE[1] if rim and (crack < 1.6 + 2.4 * max(0, u - .55) or u > front - .035) else WHITE if rim else ICE[5] if sheen > .7 else ICE[4] if (plate % 3 or sheen > .45) else ICE[3]
            p[x, y] = veil(c, 170) if melt == 3 else c
    tidy(im, 3); p = im.load()
    for j, (x, y, r) in enumerate(DROPS):
        at = plates[int(h / 2 + y * FLAT) * w + int(w / 2 + x)]
        if not at or at[0] > front - .15 or (melt and j >= 6 - melt * 2): continue
        drop(p, size, w / 2 + x, h / 2 + y * FLAT, r * (1 if frame > 1 else .7))
        if 3 <= frame <= 5 and (j + frame) % 3 == 0: glint(p, size, w / 2 + x - 1, h / 2 + y * FLAT - 1, False, (WHITE, GRN[3]))
    return im


# Crystal star ---------------------------------------------------------------------------------------------------------------------
LIGHT = -2.2          # where the light comes from


def face(angle, ridge=False):
    """The colour of a face of ice whose normal points along angle."""
    if ridge: return STAR[5]
    lit = math.cos(angle - LIGHT)
    return STAR[5] if lit > .72 else STAR[4] if lit > .2 else STAR[3] if lit > -.3 else STAR[2] if lit > -.74 else STAR[1]


def star_tone(X, Y, turn, grown, tilt=.86):
    """A snow crystal with six arms in a room of 112 x 112, lying slightly tilted. turn: how far it has turned."""
    dx, dy = X - 56, (Y - 56) / tilt; far = math.hypot(dx, dy); L = 53 * grown
    if far > L + 1: return None
    found = None; hexd = 0
    for i in range(6):
        a = turn + i * TAU / 6; c, s = math.cos(a), math.sin(a); u = dx * c + dy * s; v = -dx * s + dy * c; hexd = max(hexd, abs(dx * math.cos(a + TAU / 12) + dy * math.sin(a + TAU / 12)))
        if u < 0 or abs(v) > L * .3: continue
        side = 1 if v > 0 else -1; wide = min(3.5, (L - u) * .62)
        if abs(v) <= wide: return face(a + side * math.pi / 2, abs(v) < .55)
        for at, long, thick in ((.26, .3, 2.5), (.5, .25, 2.3), (.72, .15, 1.9)) if grown > .5 else ((.4, .22, 2.0),):
            bu = (u - at * L) * .5 + abs(v) * .866; bv = -(u - at * L) * .866 + abs(v) * .5; long *= L * clamp(grown * 1.6 - .5 - at * .3)
            if 0 <= bu <= long and abs(bv) <= min(thick, (long - bu) * .7): found = face(a + side * TAU / 6 + (1 if bv * side > 0 else -1) * math.pi / 2, abs(bv) < .5)
            if at == .26 and grown > .9:          # a twig on the first branch
                tu = (bu - long * .55) * .5 + abs(bv) * .866 if bv > 0 else -1
                if bv > 0 and 0 <= tu <= 6 and abs(-(bu - long * .55) * .866 + bv * .5) <= min(1.4, (6 - tu) * .7): found = face(a + side * TAU / 3)
    if found: return found
    core = 10.5 * min(1, grown * 1.4)
    if hexd < core:
        sector = turn + (round((math.atan2(dy, dx) - turn) / (TAU / 6)) + .0) * TAU / 6
        return STAR[5] if far < 2.6 or abs(hexd - core * .62) < .6 else face(sector + (0 if hexd < core * .62 else math.pi))
    if hexd < 19 * grown and grown > .7: return veil(STAR[2], 170) if (hexd > 17.6 * grown or abs(hexd - 14) < .5) else veil(STAR[4], 110)          # a thin plate between the arms
    return None


def crystal_star(frame, k=1.0):
    if frame >= 10: return star_broken(frame - 9, 5 * TAU / 36 + .26)
    """0 to 3 it grows, 4 to 9 it turns by one arm and glitters, 10 and 11 it shatters."""
    step = min(frame, 9); turn = (step - 4) * TAU / 36 + .26; grown = (.3, .55, .8, 1)[min(step, 3)]
    im = render(112, 112, lambda X, Y: star_tone(X, Y, turn, grown), k, least=3); im = outlined(im, STAR[0]); p = im.load()
    if k == 1 and frame >= 2:
        for i in range(6):
            a = turn + i * TAU / 6
            for far, when in ((52, 0), (30, 1), (16, 2)):
                if (i * 2 + step + when) % 6 == 0 or (far == 52 and (i + step) % 3 == 0): glint(p, im.size, 56 + math.cos(a) * far * grown, 56 + math.sin(a) * far * grown * .86, far > 20, (WHITE, ROSE[2] if i % 2 else MINT[2]))
    return im


def star_broken(step, turn, tilt=.86):
    """The star comes apart: every arm breaks at two slanted cuts, the pieces drift outwards and fall."""
    def tone(X, Y):
        for i in range(6):
            a = turn + i * TAU / 6; c, s = math.cos(a), math.sin(a)
            for k in (2, 1, 0):
                if k == 0 and (i or step == 2): continue          # the heart stays for one picture
                if step == 2 and noise(i, k, 5) < .34: continue
                side = 1 if (i + k) % 2 else -1; out = (0, 2.2, 4.2)[k] * step; ox = c * out - s * side * 1.6 * step * (k > 0); oy = (s * out + c * side * 1.6 * step * (k > 0)) * tilt + (0, 2.5, 4)[k] * step * step * .7
                dx, dy = X - ox - 56, (Y - oy - 56) / tilt; u = dx * c + dy * s; v = -dx * s + dy * c; q = (u + v * .8) / 53
                if k == 0: fits = math.hypot(dx, dy) < 21 and all((dx * math.cos(turn + j * TAU / 6) + dy * math.sin(turn + j * TAU / 6) - (dy * math.cos(turn + j * TAU / 6) - dx * math.sin(turn + j * TAU / 6)) * .8) / 53 < .34 for j in range(6))
                else: fits = abs(math.atan2(v, u)) < TAU / 12 and (.36, .66)[k - 1] <= q < (.64, 9)[k - 1]
                if fits:
                    found = star_tone(X - ox, Y - oy, turn, 1, tilt)
                    if found: return found
        return None
    return outlined(render(112, 112, tone, least=3), STAR[0])



def star_shard(direction, frame, w=40, h=28):
    """A slim shard of ice that flies along its point, glitter behind it."""
    a = direction * TAU / 8; c, s = math.cos(a), math.sin(a)
    def tone(X, Y):
        dx, dy = X - w / 2, Y - h / 2; u = dx * c + dy * s; v = -dx * s + dy * c
        if not -2.5 <= u <= 13: return None
        wide = 3.3 * (u + 2.5) / 5 if u < 2.5 else 3.3 * (13 - u) / 10.5
        if abs(v) > wide: return None
        if abs(v) < .5 or (frame % 2 == 0 and abs(u - 6 - v) < .7): return STAR[5]
        n = a + (math.pi / 2 if v > 0 else -math.pi / 2) + (.9 if u < 2.5 else -.25) * (1 if v > 0 else -1); lit = math.cos(n - LIGHT)
        if u < 2.5: return ROSE[2] if lit > 0 else ROSE[1]
        return STAR[4] if lit > .3 else STAR[3] if lit > -.3 else STAR[2]
    im = render(w, h, tone, line=STAR[0]); p = im.load(); tail, q = blank(w, h)
    for j in range(5):          # glitter that falls behind
        far = 4.5 + (j + frame / 4) * 2.1; off = (noise(j, 3) - .5) * 2 * (1 + far * .28) * (1 if (j + frame // 4) % 2 else -1); x, y = w / 2 - c * far - s * off, h / 2 - s * far + c * off
        tones = ((WHITE, ROSE[2]), (ROSE[3], ROSE[1]), (WHITE, MINT[2]), (ROSE[3], ROSE[1]), (ROSE[2], ROSE[0]))[j]
        if far < 9: glint(q, (w, h), x, y, False, tones)
        elif far < 12.6: put(q, (w, h), int(x), int(y), tones[0], True); put(q, (w, h), int(x - round(c)), int(y - round(s)), tones[1], True)
    for j in range(3, 9): put(q, (w, h), int(w / 2 - c * j), int(h / 2 - s * j), ROSE[2] if j < 6 else ROSE[1], False)
    return over(tail, im)


def shard_hit(frame):
    """The shard bursts: a flash, then uneven splinters and glitter."""
    w, h = 44, 44; im, p = blank(w, h); rng = random.Random(6); layer = Image.new("RGBA", (w, h)); pen = ImageDraw.Draw(layer)
    if frame < 2:
        r = (6, 9.5)[frame]
        for y in range(h):
            for x in range(w):
                dx, dy = x + .5 - 22, y + .5 - 22; d = math.hypot(dx, dy) + 2.4 * soft(math.atan2(dy, dx) * 2.2 + 7, frame, 5) * (frame + 1)
                if d < r: p[x, y] = WHITE if d < r - 2.6 else ROSE[2] if (math.atan2(dy, dx) + 4) % 2.1 < 1.05 else MINT[2]
        im = outlined(im, ROSE[0])
    for j in range(8):
        a = TAU * (j + rng.random() * .8) / 8; big = rng.random(); far = (5, 10, 14, 17.5, 20, 22)[frame] * (.55 + .45 * big); long = (5, 8.5, 7.5, 6, 4.5, 3)[frame] * (.45 + .75 * big)
        if frame >= 4 and j % (frame - 2) == 0: continue
        if long >= 2.2: splinter(pen, 22 + math.cos(a) * far, 22 + math.sin(a) * far, a + (rng.random() - .5) * .5, long, 1.3 + big * .9, (STAR[2], STAR[2] if j % 3 else ROSE[1], STAR[5]))
    over(im, outlined(tidy(layer, 3), STAR[0])); p = im.load()
    for j in range(9):          # glitter between them
        a = TAU * rng.random(); far = (0, 7, 12, 15, 17, 19)[frame] * (.4 + .7 * rng.random())
        if frame == 0 or (frame >= 3 and (j + frame) % 2) or (frame == 5 and j % 3): continue
        glint(p, (w, h), 22 + math.cos(a) * far, 22 + math.sin(a) * far, frame < 3 and j % 3 == 0, ((WHITE, ROSE[1]), (WHITE, MINT[1]), (ROSE[3], ROSE[0]))[j % 3])
    return im


@functools.lru_cache(None)
def crystal_cracks(size, radius, seed):
    """Three long cracks that fork once."""
    w, h = size; rng = random.Random(seed); f = Field(w, h)
    for j in range(3):
        a = TAU * (j + rng.random() * .6) / 3; x, y = math.cos(a + 2) * radius * .25, math.sin(a + 2) * radius * .25; last = (x, y); t = 0
        for i in range(int(radius * .8)):
            a += (soft(i / 9, j, seed) - .5) * .14; x += math.cos(a); y += math.sin(a); t += 1
            f.line((w / 2 + last[0], h / 2 + last[1] * FLAT), (w / 2 + x, h / 2 + y * FLAT), .45, .45, math.hypot(*last), math.hypot(x, y), strand=j); last = (x, y)
    return f


def crystal_web(frame, size=(200, 144), radius=98, seed=23):
    """Frozen ground, pink and mint light drifts below the ice in a few large shapes. 0 to 3 it spreads, 4 to 7 the light wanders, 8 and 9 it goes."""
    grown, beat, fade = stage(frame, 4, 4); w, h = size; places = shore(w, h, radius, seed, .42); cracks = crystal_cracks(size, radius, seed); im, p = blank(w, h)
    front = (.36, .6, .84, 1.2)[frame] if frame < 4 else (1.2, .86, .6)[fade]; drift = TAU * (beat if beat is not None else frame * .5) / 4
    ax, ay = .42 * math.cos(drift), .42 * math.sin(drift)
    for y in range(h):
        for x in range(w):
            at = places[y * w + x]
            if not at: continue
            u, dx, dy = at; far = math.hypot(dx, dy) / radius
            if u > 1 or far + (soft(x / 13, y / 13, seed + 1) - .5) * .3 > front: continue
            hole = soft(x / 10, y / 8, seed + 2)
            if u > .5 and hole < (u - .5) * .9: continue          # the ground looks through near the shore
            edge = min(1 - u, (hole - (u - .5) * .9) * 1.4 if u > .5 else 1, (front - far - (soft(x / 13, y / 13, seed + 1) - .5) * .3) * 1.2)
            if fade == 2:
                if soft(x / 9, y / 6, seed + 8) > .4: p[x, y] = veil(GLASS[0] if edge < .035 else GLASS[2], 170 if edge < .035 or (x + y) % 2 else 110)
                continue
            if edge < .03: p[x, y] = GLASS[0]; continue
            if edge < .075: p[x, y] = WHITE if (x * 3 + y) % 5 else GLASS[3]; continue          # rime on the rim
            rose = fbm(dx / 62 + ax, dy / 34 + ay, seed + 3) + .07 - .2 * far; mint = fbm(dx / 34 - ay + 9, dy / 58 + ax + 4, seed + 4) + .05 - .2 * far
            if fade: rose -= .08; mint -= .08
            sheen = soft(dx / 15 + dy / 24, dy / 5 - dx / 30, seed + 5); glow = max(rose, mint); tones = ROSE if rose >= mint else MINT
            if sheen > .8: c = WHITE if glow > .6 else GLASS[3]          # the ice lies over the light
            elif glow > .5: c = tones[3] if glow > .66 else tones[2] if glow > .58 or (glow > .56 and (x + y) % 2) else tones[1] if glow > .525 or (x + y) % 2 else GLASS[2]
            else: c = GLASS[2] if sheen > .5 else veil(GLASS[1], 170)
            i = y * w + x
            if cracks.d[i] <= 0: c = WHITE if c[3] == 255 and c not in ROSE else GLASS[3]
            p[x, y] = c
    tidy(im, 3); p = im.load()
    if beat is not None:
        rng = random.Random(seed + beat % 2)
        for j in range(12):
            a = TAU * rng.random(); far = radius * .8 * math.sqrt(rng.random()); x, y = int(w / 2 + math.cos(a) * far), int(h / 2 + math.sin(a) * far * FLAT)
            if p[x, y][3] == 255 and (j + beat) % 2 == 0: glint(p, size, x, y, j % 3 == 0, (WHITE, GLASS[3]))
    return im


# Blade leaf -----------------------------------------------------------------------------------------------------------------------
def saw_tone(X, Y, turn, tilt=.82):
    """A wheel of five leaves of steel with a green edge, in a room of 60 x 60."""
    dx, dy = X - 30, (Y - 29) / tilt; far = math.hypot(dx, dy)
    if far > 30: return None
    if far < 5.2: return STEEL[5] if far < 1.5 else STEEL[1] if far > 3.9 else STEEL[4] if dx + dy < -1 else STEEL[3]
    for i in range(5):
        a = turn + i * TAU / 5; c, s = math.cos(a), math.sin(a); u = dx * c + dy * s; v = -dx * s + dy * c
        if not 3 <= u <= 29: continue
        q = (u - 3) / 26; v += 7.5 * q * q - 1.5          # the leaf bends back against the turn
        wide = 7.2 * math.sin(math.pi * q ** .62) ** .8
        if abs(v) > wide: continue
        lit = math.cos(a - .5 - LIGHT)
        if wide - abs(v) < 1.35: return LEAF[4] if lit > .5 and v < 0 else LEAF[3] if v < 0 or lit > 0 else LEAF[2]          # the green edge
        if abs(v) < .55 and q > .08: return STEEL[5]          # midrib
        if (u * 1.0 - abs(v) * 1.5) % 5.2 < .9 and q > .15: return STEEL[2]          # veins
        tone = 4 if v < 0 else 3
        if lit < -.3: tone -= 1
        if lit > .6 and v < 0 and wide + v < 3.4: tone = 5
        return STEEL[tone]
    return None


def leaf_saw(frame, k=1.0):
    turn = frame * TAU / 30
    top = render(60, 60, lambda X, Y: saw_tone(X, Y, turn), k, least=3); w, h = top.size; im, p = blank(w, h)
    under = top.point([0] * 256 + [0] * 256 + [0] * 256 + [255 if a else 0 for a in range(256)]); t = under.load()
    for y in range(h):          # its thickness, seen slightly from the side
        for x in range(w):
            if t[x, y][3]: p[x, min(h - 1, y + (2 if k == 1 else 1))] = LEAF[1] if (x + y) % 3 else STEEL[2]
    over(im, top); im = outlined(im, LEAF[0]); p = im.load()
    if k == 1:
        for i in range(5):          # the air it cuts
            a = turn + i * TAU / 5 - .32
            for j in range(9):
                b = a - .1 - j * .045; x, y = 30 + math.cos(b) * 28.6, 29 + math.sin(b) * 28.6 * .82
                if j not in (4, 5): put(p, im.size, int(x), int(y), veil(LEAF[4] if j < 4 else LEAF[3], 170))
    return im


def lens(X, Y, a, b, wide, bend=0.0):
    """Where a point lies in a cut that is pointed at both ends: along it (0 to 1) and across it (1 = its edge), or None."""
    ux, uy = b[0] - a[0], b[1] - a[1]; long = math.hypot(ux, uy); ux /= long; uy /= long; t = ((X - a[0]) * ux + (Y - a[1]) * uy) / long
    if not 0 < t < 1: return None
    d = -(X - a[0]) * uy + (Y - a[1]) * ux - bend * math.sin(math.pi * t); half = wide * math.sin(math.pi * t) ** .75
    return (t, d / half) if abs(d) < half else None


def scrap(im, x, y, a, long, silver):
    """Half a leaf, cut off."""
    c, s = math.cos(a), math.sin(a); pen = ImageDraw.Draw(im); tip = (x + c * long, y + s * long); l = (x - s * long * .36, y + c * long * .36); r = (x + s * long * .36, y - c * long * .36)
    pen.polygon([tip, l, r], fill=STEEL[4] if silver else LEAF[3]); pen.line([x, y, *tip], fill=STEEL[5] if silver else LEAF[4])


def leaf_cut(frame):
    """Two cuts like blades of grass, one after the other, and what they mow off."""
    w, h = 52, 44; one = ((5, 35), (48, 8)); two = ((9, 9), (46, 37))
    s1 = ((0, .58, 1), (0, 1, 1), (0, 1, 1), (.1, 1, .5), (.35, 1, .22), None)[frame]; s2 = (None, (0, .6, .8), (0, 1, 1), (0, 1, .8), (.2, 1, .4), (.5, 1, .16))[frame]
    def tone(X, Y):
        for (a, b), shown, wide, bend in ((two, s2, 3.7, -2.5), (one, s1, 4.8, 3)):
            if not shown: continue
            at = lens(X, Y, a, b, wide * shown[2], bend)
            if not at or not shown[0] <= at[0] <= shown[1]: continue
            d = abs(at[1]); thin = shown[2] < .45
            if shown[1] < 1 and at[0] > shown[1] - .08: return WHITE
            return WHITE if d < .34 and not thin else STEEL[4] if d < .62 and not thin else LEAF[4] if d < .8 or thin else LEAF[3]
        return None
    im = render(w, h, tone, line=LEAF[1]); flying, _ = blank(w, h); rng = random.Random(8)
    for j in range(8):
        a = TAU * (j + rng.random() * .7) / 8; far = (0, 4, 9, 14, 18, 21)[frame] * (.5 + .6 * rng.random()); long = (0, 4.5, 6.5, 6.5, 5.5, 4.2)[frame] * (.6 + .5 * rng.random())
        if frame == 0 or (frame == 5 and j % 3 == 0): continue
        scrap(flying, 27 + math.cos(a) * far, 22 + math.sin(a) * far * .9, a + frame * .7 + j, long, j % 3 == 0)
    return over(im, outlined(tidy(flying, 3), LEAF[0]))


def leaf_trail(frame, size=(80, 34)):
    """A mown strip: stubble and scraps of silver. 0 and 1 it appears, 2 to 4 it lies, 5 to 7 it goes."""
    w, h = size; im, p = blank(w, h); rng = random.Random(4); shown = (.6, 1, 1, 1, 1, .7, .45, .22)[frame]; fade = max(0, frame - 4)
    for y in range(h):          # the bare strip
        for x in range(w):
            u = (x + .5 - w / 2) / 38; v = (y + .5 - h / 2) / (9.5 * (1 - abs(u) ** 2.4) ** .5 + .01) if abs(u) < 1 else 9
            n = soft(x / 5, y / 3, 9)
            if abs(v) + (n - .5) * .9 < .92 and n > .2 + fade * .12 and (frame > 0 or u < .3): p[x, y] = veil(LEAF[0], 110 if fade > 1 or abs(v) > .55 else 170)
    tidy(im, 3); stalks = sorted(((rng.uniform(6, 74), rng.uniform(8, 27), rng.random(), rng.random()) for _ in range(46)), key=lambda s: s[1])
    top, q = blank(w, h)
    for j, (x, y, a, b) in enumerate(stalks):
        if abs(y - h / 2) > 10 * (1 - abs((x - w / 2) / 36) ** 2.2) ** .5 or a > shown or (frame == 0 and x > 52): continue
        x, y = int(x), int(y); high = 2 + int(b * 3); lean = (-1, 0, 0, 1)[j % 4]
        for k in range(high): put(q, size, x + (lean if k >= high - 1 and high > 2 else 0), y - k, LEAF[2] if k == 0 else LEAF[3], True); put(q, size, x + 1 + (lean if k >= high - 1 and high > 2 else 0), y - k, LEAF[1] if k == 0 else LEAF[2], True)
        put(q, size, x + (lean if high > 2 else 0), y - high, LEAF[4], True)          # the fresh cut
    over(im, outlined(top, LEAF[0])); scraps, _ = blank(w, h)
    for j in range(9):
        x = rng.uniform(9, 71); y = rng.uniform(9, 26); a = rng.uniform(0, TAU)
        if j / 9 >= shown + .1 or (frame == 0 and x > 50): continue
        lift = (7, 2, 0, 0, 0, 0, 0, 0)[frame] * (.5 + (j % 3) * .4)
        scrap(scraps, x, y - lift, a + (frame if frame < 2 else 0), 4.2 + (j % 3) * .9, True)
    over(im, outlined(tidy(scraps, 3), STEEL[1])); p = im.load()
    if 1 <= frame <= 5:
        for j in range(3):
            if (j + frame) % 3 == 0: glint(p, size, (18, 42, 63)[j], (19, 13, 21)[j], False, (WHITE, STEEL[5]))
    return im


@functools.lru_cache(None)
def meadow(size, radius, seed):
    """Where the blades of steel grass stand, from the back to the front: place, how far out, how long, a number of its own."""
    w, h = size; rng = random.Random(seed); out = []
    for gy in range(-16, 17):
        for gx in range(-14, 15):
            x = gx * 7.6 + rng.uniform(-3, 3) + (gy % 2) * 3.8; y = gy * 6.4 + rng.uniform(-2.4, 2.4); far = math.hypot(x, y) / (radius * lobed(math.atan2(y, x), seed, .4))
            tuft = soft(x / 19 + 40, y / 15 + 40, seed + 1)
            if far < 1 and tuft > .3 + .3 * far ** 3: out.append((x, y, far, rng.uniform(12, 19) * (1 - .4 * far ** 4), rng.random()))
    return out


def blade_grass_web(frame, size=(200, 144), radius=95, seed=31):
    """A meadow of steel blades combed into waves. 0 to 3 it spreads, 4 to 7 glints run across and the waves roll, 8 and 9 it goes."""
    grown, beat, fade = stage(frame, 4, 4); w, h = size; im, p = blank(w, h); pen = ImageDraw.Draw(im); mx, my = w / 2, h / 2
    front = (.34, .6, .85, 1.1)[frame] if frame < 4 else 1.1; roll = TAU * (beat if beat is not None else 0) / 4
    shade = (22, 50, 52, 255)
    for x, y, far, long, pick in meadow(size, radius, seed):
        if far > front or (fade and pick < (.4, .7)[fade - 1]): continue
        long *= clamp((front - far) * 5, .35, 1)
        wave = math.sin(x / 24 + y / 37 + 4 * soft(x / 55 + 9, y / 55 + 9, seed + 2) - roll)          # the comb
        a = -.5 + .7 * wave; lie = .6 + .25 * math.cos(x / 24 + y / 37 - roll)
        bx, by = mx + x, my + y * FLAT; cx, cy = bx + math.cos(a) * long * .5, by + math.sin(a) * long * .5 * lie - long * .2; ex, ey = bx + math.cos(a + .6 * wave) * long, by + math.sin(a + .6 * wave) * long * lie - long * .1
        shine = beat is not None and ((x * .8 - y * 1.25) / 70 - beat / 4 + .08 * pick) % 1 < .14
        if fade == 2: pen.line([bx, by, cx, cy, ex, ey], fill=veil(shade if pick < .9 else STEEL[3], 170)); continue
        for i, j in ((0, 1), (0, -1), (1, 0), (-1, 0), (1, 1)): pen.line([bx + i, by + j, cx + i, cy + j, ex + i, ey + j], fill=shade)
        qx, qy = lerp(bx, cx, .45), lerp(by, cy, .45)
        pen.line([bx + 1, by, cx + 1, cy], fill=STEEL[2] if not shine else STEEL[4]); pen.line([bx, by, cx, cy], fill=STEEL[3] if not shine else STEEL[5])
        pen.line([bx + 1, by, qx + 1, qy], fill=LEAF[1]); pen.line([bx, by, qx, qy], fill=LEAF[3] if not shine else LEAF[4])
        pen.line([cx, cy + 1, ex, ey + 1], fill=STEEL[3] if not shine else STEEL[5]); pen.line([cx, cy, ex, ey], fill=WHITE if shine else STEEL[5] if wave > .1 else STEEL[4])
        pen.point((ex, ey), fill=WHITE if shine or wave > .5 else STEEL[5])
    p = im.load()
    if beat is not None:
        for j, (x, y, far, long, pick) in enumerate(meadow(size, radius, seed)):
            if pick > .88 and ((x * .8 - y * 1.25) / 70 - beat / 4) % 1 < .14: glint(p, size, mx + x + 5, my + y * FLAT - 4, pick > .94, (WHITE, MINT[2]))
    return tidy(im, 3)


# ----------------------------------------------------------------------------------------------------------------------------------
def pictures():
    """name: (cells, directions, pictures per second, loops, varied)"""
    return {
        "ice_halberd": ([ice_halberd(i) for i in range(6)], 1, 12, True), "ice_cut": ([ice_cut(i) for i in range(6)], 1, 16), "rime_web": ([rime_web(i) for i in range(10)], 1, 11),
        "venom_icicle": ([venom_icicle()], 1, 1), "venom_shatter": ([venom_shatter(i) for i in range(11)], 1, 13), "venom_mark": ([venom_mark(i) for i in range(9)], 1, 10),
        "crystal_star": ([crystal_star(i) for i in range(12)], 1, 9), "star_shard": ([star_shard(d, i) for d in range(8) for i in range(4)], 8, 14, True), "shard_hit": ([shard_hit(i) for i in range(6)], 1, 15),
        "crystal_web": ([crystal_web(i) for i in range(10)], 1, 10),
        "leaf_saw": ([leaf_saw(i) for i in range(6)], 1, 16, True), "leaf_cut": ([leaf_cut(i) for i in range(6)], 1, 16), "leaf_trail": ([leaf_trail(i) for i in range(8)], 1, 9),
        "blade_grass_web": ([blade_grass_web(i) for i in range(10)], 1, 11),
    }


def icons():
    """For cards and lists, at most 48 pixels wide and high."""
    return {"ICE+STEEL": bare(cropped(ice_halberd(1, .52))), "ICE+POISON": bare(cropped(venom_icicle(.66, False))), "FAIRY+ICE": bare(cropped(crystal_star(5, .42))), "GRASS+STEEL": bare(cropped(leaf_saw(1, .78)))}
