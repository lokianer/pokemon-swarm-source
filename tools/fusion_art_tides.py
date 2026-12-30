"""More pictures of fused attacks for fusion_art.py: the toxic flood, the hypno tide, the swamp plague and the surf.

All of them are drawn by this file, nothing comes from the games. Four kinds of water that nobody confuses: the flood is a surge of
sludge cut into lanes that follow its back, with an oil film of warped noise on its pool; the hypno tide is glass with one spiral of
light in it; the swamp is a still dark pond with duckweed, reeds and a strider that rows; the surf is a sunlit wall that falls as a
white curtain and runs out over the sand in sheets with lace of foam."""
import functools, math, pathlib, random, sys
from PIL import Image, ImageDraw

sys.dont_write_bytecode = True
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from fusion_art import lerp, noise, outlined, ramp, smooth
from fusion_art_tree import put, spark, tidy
from fusion_art_spirits import soft, veil
from fusion_art_glow import around, clamp, loopy, torn_ring
from fusion_art_sea import cropped, drop, frac

TAU = math.tau
NONE = (0, 0, 0, 0)
WHITE = (255, 255, 255, 255)
FLAT = .72           # the ground is seen from above at an angle: this much as high as wide
# From the line around it to the core.
SLUDGE = ramp("1c0a30 3c1a5c 62308c 8a4cb4 b884dc")
BILE = ramp("2c4a14 5a8a22 96c83a ccee6c f2ffc0")
PINK = (240, 128, 200, 255)
BONE = ramp("4c4460 b4b098 f6f2dc")
FILM = ramp("46247e 7438b0 b454cc f080c4 ffbcd6 cef486 80ce4c 3c9a5c 34608c")          # an oil film from one edge of a band to the other
HYP = ramp("0c1450 1c349c 3464dc 6ca0f8 b4d8ff eaf6ff")
PSI = ramp("48188c 9838c8 e868e0 ffb0f0 fff0ff")
MARSH = ramp("081c14 0e3020 16482c 246a3a 4a9a54")
WEED = ramp("1c4a14 4c9420 8cd034 d4f870")
SHELL = ramp("06282c 0c5450 14887c 3cc4a4 98f0d0")
REED = ramp("1c3010 4c7420 86a838 c4d868")
CAT = ((96, 56, 28, 255), (152, 92, 44, 255))
AMBER = (255, 200, 80, 255)
SURF = ramp("085068 0c8ca4 18c4c4 5cecd8 b4fff0")
SAND = (132, 100, 68, 255)


def blank(w, h): im = Image.new("RGBA", (w, h)); return im, im.load()


def curve(points, n):
    """How high a soft line through the points lies above every whole x."""
    line = smooth(points, 8); out = []; j = 0
    for x in range(n):
        while j < len(line) - 2 and line[j + 1][0] < x: j += 1
        (x0, y0), (x1, y1) = line[j], line[j + 1]; out.append(y0 if x1 <= x0 else lerp(y0, y1, clamp((x - x0) / (x1 - x0))))
    return out


def at(table, u): i = max(0, min(len(table) - 2, int(u))); return lerp(table[i], table[i + 1], clamp(u - i))


def disc(p, size, cx, cy, r, colour):
    for y in range(int(cy - r), int(cy + r) + 1):
        for x in range(int(cx - r), int(cx + r) + 1):
            if math.hypot(x + .5 - cx, y + .5 - cy) <= r + .15: put(p, size, x, y, colour, True)


def bubble(p, size, cx, cy, r, edge, inside):
    """A bubble: a thin skin, one sees through it, a light."""
    for y in range(int(cy - r), int(cy + r) + 1):
        for x in range(int(cx - r), int(cx + r) + 1):
            d = math.hypot(x + .5 - cx, y + .5 - cy)
            if d <= r + .2: put(p, size, x, y, edge if d > r - .9 else inside, True)
    if r >= 1.6: put(p, size, int(cx - r * .4), int(cy - r * .4), WHITE, True)


# Toxic Flood ----------------------------------------------------------------------------------------------------------------------
# The surge from the side, rolling to the right, in a cell of 92: how high its long flat back lies, and the underside of the lip
# that hangs over: a hollow behind it, then the lip droops.
SURGE_TOP = ((0, 0), (9, 2), (18, 6), (30, 9), (42, 11), (53, 13), (61, 18), (67, 24), (74, 27.5), (81, 27), (86.5, 23), (90.5, 17), (93, 13))
SURGE_UNDER = ((69, 0), (70, 5), (72.5, 10.5), (76.5, 14), (80.5, 15), (84, 13), (87, 9.5), (90, 8.5), (93, 11.5))
ROPES = ((74, 6, 0), (78.5, 9, .38), (82.5, 6, .7))          # where sludge hangs from the lip: how long, when
BUBBLES = ((20, .1, 1.5), (33, .55, 2.1), (46, .3, 2.6), (58, .8, 1.9), (71, .45, 2.3), (82, 0, 1.6))
THREADS = ((.5, 1, 21), (2.6, 5, 22), (5, 10, 23))          # the threads it drags behind it: how high, from where


@functools.lru_cache(None)
def surge(): return curve(SURGE_TOP, 94), curve(SURGE_UNDER, 94)


def bones(size, x, y, a, long, tones=BONE, line=SLUDGE[0]):
    """What is left of a fish: a skull, a spine with ribs, a tail."""
    layer = Image.new("RGBA", size); d = ImageDraw.Draw(layer); c, s = math.cos(a), math.sin(a)
    def to(f, side): return (round(x + f * c - side * s), round(y + f * s + side * c))
    for f, r in ((long * .2, 3.2), (long * .02, 3.6), (-long * .16, 3), (-long * .32, 2.2)): d.line([to(f - 1.6, -r), to(f, 0), to(f - 1.6, r)], fill=tones[1])
    d.line([to(-long / 2, 0), to(long / 2, 0)], fill=tones[2]); d.line([to(-long / 2 - 2.6, -2.6), to(-long / 2, 0), to(-long / 2 - 2.6, 2.6)], fill=tones[2])
    d.polygon([to(long / 2 - .5, -2.4), to(long / 2 + 4.6, -.8), to(long / 2 + 4.2, 1.2), to(long / 2 - .5, 2.4)], fill=tones[2]); d.point(to(long / 2 + 1.6, -.6), fill=line)
    return outlined(layer, line)


def toxic_wave(frame, k=1.0):
    """A low long surge of sludge that rolls to the right, seen from the side: its back sinks away flat to the left and ends in
    long threads that drag over the ground, its front is a roll with a lip that hangs over and droops, with a hollow behind it
    and ropes of sludge in the hollow. Pale green scum on top and in puddles at its foot, bubbles that rise and burst, the bones
    of a fish carried along. Six pictures that come round."""
    w, h = round(92 * k), round(60 * k); size = (w, h); by = h - 1; ph = frame / 6; S, B = SLUDGE, BILE; tops, unders = surge(); im, p = blank(w, h)
    tall = 1 + .04 * math.sin(TAU * ph); thin = max(k, .7)
    def top(u): return at(tops, u) * tall + 2 * math.sin(TAU * (u / 30 - ph)) * clamp((u - 14) / 14) * clamp((62 - u) / 10)
    def under(u): return at(unders, u) * tall if u >= 69 else 0
    for x in range(w):
        u = (x + .5) / k; T = top(u); U = under(u)
        if u < 12: continue
        foam = (1.2 + 2.4 * loopy(u / 5 - ph * 6, 0, 5, 6) + (1.3 if u > 60 else 0)) * clamp((u - 12) / 16) * min(1, k * 1.4)
        low = 3.2 * max(0, loopy(u / 3.4 - ph * 6, 3, 31, 6) - .5) * clamp((66 - u) / 8) if u < 69 else U          # it has no straight foot
        for y in range(h):
            g = (by - y + .5) / k
            if g > T or g < low: continue
            dt = (T - g) / thin * k; du = (g - U) / thin * k
            if u > 73: dr = math.hypot(u - 81.5, g - 19 * tall); lane = dr / 3.2; gate = loopy(math.atan2(g - 19 * tall, u - 81.5) / TAU * 6 + ph * 2, int(lane), 3, 2)          # the front rolls
            else: lane = dt / 4.4; gate = loopy(u / 7 - ph * 6, int(lane), 3, 6)
            part = frac(lane)
            if dt < foam: c = B[4] if loopy(u / 2.5 - ph * 12, g / 2.5, 7, 12) > .42 else B[3]
            elif dt < foam + 1.3 and u > 22: c = B[2]
            elif u >= 69 and du < 1.8: c = S[1]          # the underside of the lip is dark
            elif u < 66 and g > 2.5 and dt > foam + 2 and part > .5 and gate < .24 and k > .7: continue          # slits one sees through
            elif part < .36 and gate > .4: c = (PINK if gate > .88 else B[2] if gate > .7 else B[1]) if part < .2 and gate > .58 else S[4]          # oil runs along it
            elif u >= 69 and du < 4: c = S[2]
            else: c = S[3] if dt < 9 and gate > .3 else S[2] if g > 3 or gate > .5 else S[1]
            p[x, y] = c
    for j, (high, start, seed) in enumerate(THREADS):          # long threads of sludge drag behind it
        for x in range(int(start * k), int(28 * k)):
            u = (x + .5) / k
            if loopy(u / 5 - ph * 6, j, seed, 6) < .3: continue
            g = min(high * clamp((u - start) / 7 + .35) + .9 * math.sin(u / 4.5 + j * 2 - TAU * ph), max(0, top(u) + 1.5)); y = by - max(0, int(g * k))
            put(p, size, x, y, B[2] if loopy(u / 3 - ph * 6, j + 5, seed, 6) > .74 else S[3], True)
            if u > start + 9 and k > .7: put(p, size, x, min(by, y + 1), S[2], True)
        if k > .7: bubble(p, size, start * k, by - high * .35 * k - 1, 1.6, S[3], S[4])          # a bead at its end
    for ru, long, o in ROPES:          # ropes of sludge hang in the hollow, grow and let go of a drop
        t = frac(ph + o); L = long * (.45 + .55 * t) * k; x = int(ru * k); y0 = int(by - under(ru) * k); yy = y0
        for q in range(int(L)):
            yy = y0 + q
            if yy >= by - 3: break
            put(p, size, x, yy, S[4] if q > L - 2.5 else S[3], True)
            if q < L * .55 and k > .7: put(p, size, x + 1, yy, S[2], True)
        put(p, size, x, yy + 1, B[3], True)
        fy = y0 + long * k + t * 1.6 * (by - 5 - y0 - long * k)
        if t < .6 and fy < by - 4 and k > .7: put(p, size, x, int(fy), B[3], True); put(p, size, x, int(fy) + 1, S[3], True)
    for x in range(w):          # scum at its foot, in puddles behind it and ahead of it
        u = (x + .5) / k; e = min(1, (u - 24) / 6, (92 - u) / 3); high = (1.3 + 3.4 * loopy(u / 4.5 - ph * 6, 2, 8, 6)) * e * min(1, k * 1.3)
        if u < 24 or (u < 50 and loopy(u / 6 - ph * 6, 5, 33, 6) < .5) or (u > 70 and loopy(u / 5 - ph * 6, 6, 34, 6) < .4): continue
        for q in range(int(high + .5)):
            if q == 0 and noise(x // 2, 7) < .3: continue
            last = q >= int(high + .5) - 1; p[x, by - q] = (B[4] if noise(x // 2, frame, 5) < .4 else B[3]) if last and high > 3 else B[2] if last else S[1] if q == 0 else B[1] if loopy(u / 2.5 - ph * 6, q / 2, 9, 6) < .42 else S[2]
    for n, (u0, o, big) in enumerate(BUBBLES if k > .7 else BUBBLES[2:5]):          # bubbles rise from it and burst
        t = frac(ph + o); u = u0 + 3 * t; x, y = u * k, by - (top(u) + 1.5 + t * 8) * k; r = (1 + big * t) * min(1, k * 1.3)
        if t < .84: bubble(p, size, x, y, r, B[3], veil(B[2], 110))
        else:
            for i, j in ((-1, -1), (1, -1), (-1, 1), (1, 1)): put(p, size, int(x + i * r), int(y + j * r), B[4], True); put(p, size, int(x + i * r) + 1, int(y + j * r), B[3], True)
    if k > .7:
        sway = math.sin(TAU * ph); u = 40 + 1.5 * sway
        im.alpha_composite(bones(size, u, by - top(u) + 4, -.2 + .14 * sway, 13))
        im.alpha_composite(bones(size, 76 - sway, by - top(76) + 6.5 + .6 * sway, .1 - .2 * math.cos(TAU * ph), 8)); p = im.load()
    im = outlined(im, S[0]); p = im.load(); rnd = random.Random(8)
    for n in range(5 if k > .7 else 0):          # drops fly off the roll
        t = frac(ph + rnd.random()); u0, far, lift = rnd.uniform(66, 88), rnd.uniform(-9, 3), rnd.uniform(3, 6.5); x = u0 + far * t; y = by - top(u0) - 1 - lift * 4 * t * (1 - t) - 1
        if 1 < x < w - 3 and 1 < y < h - 3 and not p[int(x), int(y)][3]: drop(p, size, x, y, (B[1], B[3]), n % 2 == 0)
    return im


def toxic_wake(frame):
    """What the surge leaves behind: long oily streaks that shimmer, thin out and seep away. 0-1 wet, 2-5 they lie, 6-7 they go."""
    w, h = 76, 32; size = (w, h); im, p = blank(w, h); S, B = SLUDGE, BILE; least = (.5, .46, .47, .49, .52, .56, .61, .67)[frame]; thin = frame >= 6
    for y in range(h):
        for x in range(w):
            dx, dy = (x + .5 - w / 2) / 37, (y + .5 - h / 2) / 15; e = 1 - dx * dx - dy * dy
            if e <= 0: continue
            v = (.66 * soft(x / 15 + 3, y / 1.7, 21) + .34 * soft(x / 6 + frame * .3, y / 1.3, 22)) * min(1, e * 2.4 + .3)
            if v < least: continue
            sheen = soft(x / 9 + 7, y / 3.4, 23); deep = v - least
            if deep < .05: c = veil(S[1], 110 if thin else 170)
            elif deep < .11: c = veil(S[2], 170) if thin else S[2]
            elif frame < 2 and deep > .17: c = B[4] if frame == 0 and deep > .22 else B[3]
            elif deep > .12: c = (PINK if sheen > .7 else B[2] if sheen > .46 else FILM[1]) if not thin else veil(B[1], 170)
            else: c = S[3] if sheen > .4 else S[2]
            p[x, y] = c
    tidy(im, 3); im = outlined(im, veil(S[0], 110 if thin else 170)); p = im.load(); rnd = random.Random(4)
    for n in range(4):          # the last bubbles
        x, y, o = rnd.uniform(12, 64), rnd.uniform(9, 22), rnd.randrange(4); t = frame - o
        if 0 <= t < 3 and p[int(x), int(y)][3]: bubble(p, size, x, y, 1.2 + t * .7, B[3], veil(B[2], 110))
        elif t == 3:
            for i, j in ((-2, -2), (2, -2), (-2, 2), (2, 2)): put(p, size, int(x) + i, int(y) + j, B[3], True)
    return im


SPLAT = ((-2.5, 15, 1), (-1.75, 11, .8), (-1.05, 16, 1.1), (-.35, 12, .9), (.5, 15, 1), (1.4, 10, .8), (2.3, 14, 1), (3.3, 11, .9))          # its tongues: where to, how far, how thick


def toxic_hit(frame):
    """Sludge bursts: thick tongues shoot out of a pale green core, tear off, become drops and fall."""
    side = 44; size = (side, side); m = side / 2; im, p = blank(side, side); S, B = SLUDGE, BILE
    out = (.42, .76, 1, 1.14, 1.24, 1.3)[frame]; core = (6.5, 7, 5, 3, 0, 0)[frame]; cut = (0, 0, .25, .55, .8, .9)[frame]; fat = (1, 1, .92, .8, .66, .5)[frame]; fall = (0, 0, .5, 1.5, 3.2, 5.5)[frame]
    blobs = [(m, m + 1, core)] if core else []
    for a, far, big in SPLAT:
        for n in range(8):
            t = n / 7
            if t < cut and not (n == 0 and frame < 3): continue
            r = (lerp(2.9, 1.2, t) if n < 7 else 2.5) * big * fat          # a bead at its end
            if frame >= 4 and n < 7 and (n % 2 or frame == 5): continue
            d = far * out * (.25 + .75 * t); blobs.append((m + math.cos(a) * d, m + 1 + math.sin(a) * d * .9 + fall * t * t, r))
    for y in range(side):
        for x in range(side):
            v = 0
            for bx, by_, r in blobs:
                d = (x + .5 - bx) ** 2 + (y + .5 - by_) ** 2
                if d < r * r: v = max(v, r * (1 - d / (r * r)))          # how deep inside the thickest of them
            if not v: continue
            p[x, y] = (B[4] if frame < 2 else B[3]) if v > 3.4 else B[2] if v > 1.7 and frame < 5 else B[1] if v > 1.25 and frame < 4 else S[4] if v > .9 else S[3] if v > .45 else S[2]
    tidy(im, 3); im = outlined(im, S[0]); p = im.load()
    if frame < 2:          # the flash in it
        for y in range(side):
            for x in range(side):
                dx, dy = abs(x + .5 - m), abs(y + .5 - m - 1); v = (6.5, 4.5)[frame] - max(dx, dy) - min(dx, dy) * 2.2
                if v > 1.4: p[x, y] = WHITE
                elif v > .2: p[x, y] = B[4]
    rnd = random.Random(frame * 3 + 1)
    for n in range((0, 2, 3, 3, 2, 0)[frame]):
        a = rnd.uniform(0, TAU); d = rnd.uniform(5, 13) * out; x, y = m + math.cos(a) * d, m + math.sin(a) * d - 2
        if 3 < x < side - 4 and 3 < y < side - 4: bubble(p, size, x, y, rnd.uniform(1.4, 2.4), B[3], veil(B[2], 110))
    return im


@functools.lru_cache(None)
def film(w, h, radius, seed):
    """What does not move in the pool: for every pixel how far out it lies, where it is in the marbled film, whether there is
    film at all and where the ground looks through."""
    mx, my = w / 2, h / 2; out = []
    for y in range(h):
        for x in range(w):
            dx, dy = x + .5 - mx, (y + .5 - my) / FLAT; r = math.hypot(dx, dy)
            if r > radius * 1.1: out.append(None); continue
            a = math.atan2(dy, dx); u = r / (radius * (.74 + .36 * soft(math.cos(a) * 1.5 + 5, math.sin(a) * 1.5 + 5, seed)))
            if u > 1.03: out.append(None); continue
            wx = dx + 52 * (soft(dx / 36 + 9, dy / 36, seed + 1) - .5); wy = dy + 52 * (soft(dx / 36, dy / 36 + 7, seed + 2) - .5)
            m = .66 * soft(wx / 30 + 20, wy / 30 + 20, seed + 3) + .34 * soft(wx / 11, wy / 11, seed + 4)
            out.append((u, m, soft(wx / 24 + 50, wy / 24 + 50, seed + 5), soft(dx / 8 + 3, dy / 8, seed + 6)))
    return out


def toxic_pool(frame, size=(200, 144), radius=90, seed=4):
    """A pool of dark water with an oil film on it that flows in marbled bands of violet, pink and green; the ground looks through
    where it is shallow. 0-3 it spreads from the middle, 4-7 the film shifts to and fro (loop), 8-9 it seeps away."""
    w, h = size; field = film(w, h, radius, seed); im, p = blank(w, h); S, B = SLUDGE, BILE
    reach = (.3, .56, .82, 1.1)[frame] if frame < 4 else 9; beat = frame - 4 if 4 <= frame < 8 else 0; shift = .09 * math.sin(TAU * beat / 4); dry = (0, .12, .27)[max(0, frame - 7)]
    for i, cell in enumerate(field):
        if not cell: continue
        u, m, f, hole = cell
        if u > reach or u > 1 - dry * .5 or hole < .14 + .52 * u ** 4 + dry: continue
        band = frac(m * 6.4 + shift)
        if frame < 4 and u > reach - .07: c = B[4] if hole > .5 else B[3]
        elif f > .36 + dry and band > .16:
            c = FILM[min(8, int((band - .16) / .84 * 9))]
            if dry and c in FILM[5:]: c = veil(c, 170)
        else: c = veil((14, 10, 44, 255) if frac(m * 9) > .3 else (40, 26, 92, 255), 110 if dry else 170)
        p[i % w, i // w] = c
    tidy(im, 3); im = outlined(im, veil(S[0], 110 if dry else 170)); p = im.load(); rnd = random.Random(frame * 7 + 2)
    for n in range(7 if 2 < frame < 8 else 0):          # it glints
        x, y = int(rnd.uniform(.2, .8) * w), int(rnd.uniform(.2, .8) * h)
        if p[x, y] in FILM[3:6]: spark(p, size, x, y, n % 2 == 0, FILM[4])
    return im


# Hypno Tide -----------------------------------------------------------------------------------------------------------------------
def hypno_orb(frame, k=1.0):
    """A floating ball of water like glass with one bright spiral in it. 0-3 water streams together, 4-9 the spiral is drawn
    inwards while drops circle the ball (loop), 10-11 it bursts into drops."""
    side = round(100 * k); size = (side, side); m = side / 2; im, p = blank(side, side); H, P = HYP, PSI
    grow = (.36, .6, .83, 1)[frame] if frame < 4 else 1; t = ((frame - 4) % 6) / 6 if frame >= 4 else frame * .13; burst = max(0, frame - 9); R = 33 * k * grow * (1, 1.1, 1.22)[burst]
    for j in range(7 if frame < 4 else 0):          # streams of water wind into it, torn into drops
        a0 = TAU * (j + .3 * noise(j, 4)) / 7 + .5; far = (47, 46, 41, 33)[frame] * k * (.74 + .26 * noise(j, 2))
        for core in (False, True):
            for n in range(60):
                f = n / 59; r = lerp(R * .9, far, f); a = a0 + (r - R * .9) / k * .036 + .12 * math.sin(f * 7 + j); x, y = m + math.cos(a) * r, m + math.sin(a) * r
                rad = lerp(2.3, .6, f) * min(1, k * 1.3) * (1 - frame * .12) * (.8 + .4 * soft(f * 6, j, 3)) * clamp(1.5 * math.sin(f * (9 + j % 3 * 2) + frame * 1.6 + j * 2) + 1.1 - f * .5)
                if core and rad > 1.3: disc(p, size, x - .4, y - .4, rad * .4, H[5])
                elif not core: disc(p, size, x, y, rad, H[3] if n % 9 < 6 else H[4])
    for y in range(side):
        for x in range(side):
            dx, dy = x + .5 - m, y + .5 - m; r = math.hypot(dx, dy)
            if r > R * 1.2: continue
            a = math.atan2(dy, dx); rr = r / (R * (1 + .06 * math.sin(2 * a + TAU * t) + .04 * math.sin(3 * a - TAU * t + 1) + .025 * math.sin(5 * a + 2 * TAU * t + 2) + .05 * max(0, math.sin(a)) ** 3))          # it wobbles and sags
            if rr > 1: continue
            if burst and (rr < (.5, .8)[burst - 1] or soft(x / (4.5 * k) + frame * 3, y / (4.5 * k), 12) < (.46, .62)[burst - 1]): continue
            s = frac(rr * 2.6 - a / TAU + t); wide = (.58 - .42 * rr) * (.78 + .44 * around(a, 5, 3)); e = min(s, wide - s) / max(.01, wide) * 2; lit = (dx + dy) / R
            glow = s < wide and rr < .82 and (rr < .3 or around(a + rr * 4, 6, 5) < .64) and not burst          # the spiral is torn and fades outwards
            hx, hy = (dx + .42 * R) / (.2 * R), (dy + .47 * R) / (.12 * R)
            if hx * hx + hy * hy < 1 or (dx + .6 * R) ** 2 + (dy + .2 * R) ** 2 < (2.2 * k) ** 2: c = WHITE          # the light on it
            elif rr < .12 and not burst: c = P[4]
            elif glow:
                level = e * (1.3 - rr * 1.15) * (.6 if frame < 2 else 1)
                c = P[4] if level > .78 else P[3] if level > .52 else P[2] if level > .3 else veil(P[2], 170) if level > .12 else veil(P[3], 110)
            elif rr < .2 and not burst: c = veil(P[3], 170)
            elif rr > .95: c = H[3]
            elif rr > .88: c = H[4] if lit > .1 else veil(H[3], 170)
            elif rr > .52 and lit > .5: c = veil(H[5], 170) if rr > .72 and lit > .8 else veil(H[4], 170)          # light gathers on the far side
            elif rr > .45 and lit < -.55: c = veil(H[2], 150)
            else: c = veil(H[3], 110)
            p[x, y] = c
    if burst: tidy(im, 4)
    rnd = random.Random(5)
    for j in range(6 if 4 <= frame < 10 else 0):          # drops are pulled along around it, each with a tail
        a = TAU * (j + t) / 6; far = R + (7 + 3 * math.sin(j * 2.3)) * k
        def spot(b): return m + math.cos(b) * far, m + math.sin(b) * far * .42 + math.cos(b) * 9 * k
        for q in (3, 2, 1) if k > .7 else (): x, y = spot(a - q * .075); put(p, size, int(x), int(y), H[3] if q > 1 else H[4], True)
        x, y = spot(a); drop(p, size, x, y, (H[3], WHITE), k > .7 and j % 2 == 0)
    if 4 <= frame < 10 and k > .7:          # and one falls from it
        y = m + R + 1 + t * 11; put(p, size, int(m), int(y) - 1, H[3], True); drop(p, size, m, y, (H[3], WHITE), t < .7)
    for n in range(18 if burst else 0):
        a = TAU * (n + rnd.random() * .6) / 18; far = min(47, (37, 43)[burst - 1] + rnd.uniform(-4, 5)) * k; x, y = m + math.cos(a) * far, m + math.sin(a) * far + (0, 3)[burst - 1] * (1 + math.sin(a))
        if 2 < x < side - 4 and 2 < y < side - 4 and (burst == 1 or n % 3): drop(p, size, x, y, (H[3], WHITE) if n % 3 else (P[2], P[4]), n % 2 == 0)
    im = outlined(im, H[1]); p = im.load()
    for n in range(6 if frame >= 3 else 0):          # pink sparks
        a = rnd.uniform(0, TAU); far = R * rnd.uniform(.25, 1.25); x, y = int(m + math.cos(a) * far), int(m + math.sin(a) * far)
        if (n + frame) % 3 == 0 and 2 < x < side - 3 and 2 < y < side - 3: spark(p, size, x, y, n % 2 == 0 and k > .7, P[3])
    return im


STRANDS = ((0, 1, 2), (.37, .76, 5), (.7, .52, 9))          # the strands of the spout: where around it, how thick


def hypno_spout(frame):
    """A waterspout, narrow at its foot and wide at its top: three uneven strands of water wind up around a violet light, torn
    in places, one sees through between them; foam lies at its foot and sprays from its crown.
    0-2 it shoots up, 3 it stands and throws its crown, 4-7 it turns and thins, 8-9 it falls apart."""
    w, h = 48, 76; size = (w, h); by = h - 1; cx = w / 2; im, p = blank(w, h); H, P = HYP, PSI
    rise = (.36, .64, .88, 1, 1, 1, 1, 1, .92, .78)[frame]; thin = (1, 1, 1, 1, 1, .95, .86, .74, .6, .46)[frame]; spin = frame / 9; high = int(66 * rise); torn = max(0, frame - 7)
    def lean(tt): return 2.4 * math.sin(tt * 3 + frame * .5) * tt
    def reach(tt): return (2.4 + 13.5 * tt ** 1.35) * (1 + .08 * math.sin(tt * 7 + frame))
    for y in range(by, by - high, -1):
        tt = (by - y) / 66; A = reach(tt); mid = cx + lean(tt); phase = tt * 1.55 + .12 * math.sin(tt * 6.5) - spin; strands = []
        for i, (off, thick, seed) in enumerate(STRANDS):
            if soft(tt * 6 + frame * .4, seed, 6) < .25 + .16 * torn or (tt > rise - .1 and noise(y, i, frame) < .5): continue          # torn, and frayed at the top
            ang = TAU * (phase + off); strands.append((math.cos(ang), mid + A * math.sin(ang), thick * (.75 + .9 * soft(tt * 9, seed, 4)) * thin))
        strands.sort()
        for x in range(int(mid - A), int(mid + A) + 1):          # thin water between them, torn
            s = (x + .5 - mid) / A
            if abs(s) < 1 and tt < rise - .04 and soft(s * 2 + tt * 5 - spin * 3, tt * 8, 12) > .36 + .2 * torn: put(p, size, x, y, H[3] if abs(s) > 1 - 1.2 / A else veil(H[2], 150) if abs(s) > .6 else veil(H[3], 110), True)
        for depth, sx, wd in strands:          # those behind
            if depth >= 0: continue
            half = (1 + .5 * (1 + depth)) * wd * 1.2
            for x in range(int(sx - half), int(sx + half) + 1): put(p, size, x, y, H[2] if abs(x + .5 - sx) < half * .5 else H[1], True)
        if 1 <= frame < 8 and tt < rise - .08 and soft(tt * 5 - frame * .6, 3, 8) > .36:          # the light inside, it flickers
            for x, c in ((-1, P[2]), (0, P[4] if noise((y + frame * 3) // 3, 1) < .5 else P[3]), (1, P[1])): put(p, size, int(mid) + x, y, c, True)
        for depth, sx, wd in strands:          # those in front, lit from the left
            if depth < 0: continue
            half = (1.6 + 1.9 * depth) * wd
            for x in range(int(sx - half), int(sx + half) + 1):
                s = (x + .5 - sx) / max(.5, half); put(p, size, x, y, H[5] if s < -.4 and depth > .3 else H[4] if s < 0 else H[3] if s < .55 else H[2], True)
    top = by - high; tt = high / 66; rnd = random.Random(frame + 3)
    for i in range(10 if frame < 8 else 0):          # foam at its crown
        a = TAU * i / 10 + frame * .7; r = 1.1 + 1.2 * noise(i, frame, 3); x, y = cx + lean(tt) + math.cos(a) * reach(tt) * (.7 + .4 * noise(i, 7)), top + 3 + math.sin(a) * 2.6 + (noise(i, frame, 9) - .5) * 8          # uneven, no rim
        disc(p, size, x, y + .8, r, H[4]); disc(p, size, x - .4, y - .2, r * .75, WHITE)
    for i, (ox, oy, r) in enumerate(((-4.5, 2, 2.7), (3.5, 1.6, 3), (0, 3.6, 2.4), (8, 1, 1.8), (-9, 1, 1.8))):          # and at its foot
        r *= (.8, 1, 1.1, 1.1)[min(3, frame)] if frame < 8 else .8; disc(p, size, cx + ox + (frame + i) % 2, by - oy + .8, r, H[4]); disc(p, size, cx + ox + (frame + i) % 2 - .4, by - oy - .2, r * .72, WHITE)
    im = outlined(tidy(im, 3), H[0]); p = im.load()
    for n in range(12 if 2 <= frame <= 7 else 0):          # spray from its crown
        a = TAU * n / 12 + .3; f = frame - 1.5; far = reach(tt) + 1 + f * 1.4; x, y = cx + lean(tt) + math.cos(a) * far * (.8 + .4 * noise(n, 2)), top + 2 + math.sin(a) * 3 - (2 + 3.5 * noise(n, frame // 2, 5)) + max(0, f - 3) * 1.6
        if 2 < x < w - 4 and 2 < y < h - 4 and not p[int(x), int(y)][3] and (n + frame) % 3: drop(p, size, x, y, (H[3], WHITE) if n % 3 else (P[2], P[4]), n % 2 == 0 and frame < 6)
    for n in range(5):          # and at its foot
        x, y = cx + (-15, -11, 12, 16, -6)[n] + (frame * 3 + n) % 3, by - 4 - (frame * 2 + n * 3) % 6
        if 2 < x < w - 4 and not p[int(x), int(y)][3] and (n + frame) % 2: drop(p, size, x, y, (H[3], WHITE), False)
    for n in range(9 if torn else 0):          # it falls in drops
        x, y = cx + rnd.uniform(-15, 15), rnd.uniform(top, by - 6) + torn * 3
        if 2 < x < w - 4 and not p[int(x), int(y)][3]: drop(p, size, x, y, (H[3], WHITE), n % 2 == 0)
    for n in range(4 if 2 <= frame < 8 else 0):
        x, y = int(cx + rnd.uniform(-12, 12)), int(rnd.uniform(top + 4, by - 8))
        if not p[x, y][3]: spark(p, size, x, y, n == 0, P[3])
    return im


@functools.lru_cache(None)
def coil(w, h, pitch, first, last, seed):
    """One spiral arm on the ground: for every pixel that can lie in it how far along the arm (as an angle and in pixels), how far
    beside its middle and how wide the arm is there. It is uneven and pinched in places."""
    mx, my = w / 2, h / 2; out = []
    for y in range(h):
        for x in range(w):
            dx, dy = x + .5 - mx, (y + .5 - my) / FLAT; dx, dy = dx + 13 * (soft(dx / 34 + 7, dy / 34, seed + 4) - .5), dy + 13 * (soft(dx / 34, dy / 34 + 7, seed + 5) - .5)          # it is not a drawn circle
            r = math.hypot(dx, dy); a = math.atan2(dy, dx); sv = r / pitch - a / TAU; n = round(sv); th = a + TAU * n; d = (sv - n) * pitch
            if not first <= th <= last + .3: out.append(None); continue
            al = pitch * th * th / (2 * TAU); wide = (2.4 + 10.5 * soft(th * .62 + 3, 0, seed) ** 1.25 + 2.2 * (soft(al / 6, 0, seed + 3) - .5)) * min(1, (th - first) / 1.6 + .2); gap = soft(th * 1.3 + 40, 1, seed + 1)
            if gap < .25: wide *= max(0, gap - .08) / .17          # it is torn open in places
            out.append((th, d, wide, al) if abs(d) <= wide * 1.4 + 2 else None)
    return out


def hypno_web(frame, size=(200, 144), pitch=25, seed=6):
    """Water drawn into one slow open spiral: a band of uneven width, streaks run along it towards the middle, a pink-violet
    light pulses in its middle, foam where it ends. 0-3 it winds outwards, 4-7 it flows (loop), 8-9 it thins and goes."""
    w, h = size; first, last = 2.1, TAU * 3.42; field = coil(w, h, pitch, first, last, seed); im, p = blank(w, h); H, P = HYP, PSI
    end = lerp(first, last, (.3, .55, .8, 1)[frame]) if frame < 4 else last; phase = (frame - 4) / 4 if 4 <= frame < 8 else 0; dry = (0, .3, .58)[max(0, frame - 7)]
    for i, cell in enumerate(field):
        if not cell: continue
        th, d, wide, al = cell
        if th > end: continue
        x, y = i % w, i // w; tip = (end - th) / .9; W = wide * min(1.3, tip * .6 + .75 if tip > .35 else tip * 2 + .25) * (1 - dry)
        if abs(d) > W: continue
        lane = d / W; li = min(5, int((lane + 1) * 3)); st = loopy(al / (7, 9, 8, 10, 7.5, 9)[li] - phase * 3, 0, seed + 10 + li, 3); gate = soft(al / 31, li * 3.7, seed + 2)
        if W < 1.2: continue
        if tip < 1.5 and th > 5 and abs(frac(lane * 2.5 + .5) - .5) < .2 and soft(al / 4 + li * 9, 0, 7) > .46 - .3 * max(0, 1 - tip): c = WHITE if soft(al / 2, li, 8) > .3 else H[5]          # threads of foam where it ends
        elif lane > .58 and soft(al / 13, 2, 9) > .5 and not dry: c = (WHITE if soft(x / 2.5, y / 2, 8) > .4 else H[5]) if lane < .9 else H[4]          # and in places on its outer edge
        elif abs(lane) > .78: c = veil(H[1], 170) if dry or gate > .6 else H[1]
        elif abs(lane) < .2 and W > 3.5: c = (P[4] if st > .74 else P[3] if st > .56 else P[2] if st > .44 else veil(P[1], 170)) if not dry else veil(P[2], 170)          # the light in its middle
        elif st > .64: c = H[4]
        elif st > .47: c = H[3]
        else: c = veil(H[2] if gate > .45 else H[1], 110 if dry else 170)
        p[x, y] = c
    tidy(im, 3); im = outlined(im, veil(H[0], 110 if dry else 170)); p = im.load(); rnd = random.Random(frame * 5 + 1)
    for n in range(8 if frame < 8 else 2):
        x, y = int(rnd.uniform(.1, .9) * w), int(rnd.uniform(.1, .9) * h)
        if p[x, y][3] == 255 and p[x, y] in (H[3], H[4], P[2], P[3]): spark(p, size, x, y, n % 3 == 0, P[3])
    return im


# Swamp Plague ---------------------------------------------------------------------------------------------------------------------
TILT = .84           # the strider is seen from above, a little from the side


def water_strider(direction, frame, k=1.0):
    """A big water strider seen from above: a slim teal shell, amber eyes, four long bent legs that row, two short ones that
    grab, small rings on the water where its feet stand. Four pictures row once."""
    w, h = round(60 * k), round(50 * k); size = (w, h); a = TAU * direction / 8; ca, sa = math.cos(a), math.sin(a); cx, cy = w / 2, h / 2; S = SHELL
    def scr(f, s): return (cx + (f * ca - s * sa) * k, cy + (f * sa + s * ca) * TILT * k)
    row = (1, .3, -.6, .2)[frame]; legs = []
    for side in (-1, 1):
        legs.append(((7, 1.4 * side), (10.5, 4.4 * side), (13.6 + (frame % 2) * .8, 2.2 * side), False))          # the short ones that grab
        legs.append(((4, 2 * side), (7.5 + 2 * row, 10 * side), (10 + 5.5 * row, 19 * side), True))          # the middle ones row
        legs.append(((-3, 2 * side), (-9 - row, 8 * side), (-16.5 - 1.5 * row, 14.5 * side), True))          # the hind ones steer
    im, p = blank(w, h)
    for n, (_, _, foot, wet) in enumerate(legs):          # rings where its feet dent the water
        if not wet or k < .9: continue
        fx, fy = scr(*foot); age = (frame + n) % 4; r = 1.8 + 1.25 * age
        for i in range(40):
            b = TAU * i / 40
            if around(b + n, 6, n + frame) > (.7 if age < 3 else .5): continue
            put(p, size, int(fx + math.cos(b) * r), int(fy + math.sin(b) * r * .6), veil(S[4], 170 if age < 2 else 110) if math.sin(b) < .2 else veil(S[1], 150 if age < 3 else 110))
    layer = Image.new("RGBA", size); d = ImageDraw.Draw(layer); q = layer.load()
    for root, knee, foot, wet in legs:
        d.line([scr(*root), scr(*knee)], fill=S[3]); d.line([scr(*knee), scr(*foot)], fill=S[2] if wet else S[3])
        kx, ky = scr(*knee); put(q, size, int(kx), int(ky), S[4], True)
        if wet: fx, fy = scr(*foot); put(q, size, int(fx), int(fy), S[4], True)
    for y in range(h):
        for x in range(w):
            X, Y = (x + .5 - cx) / k, (y + .5 - cy) / (TILT * k); f = X * ca + Y * sa; s = -X * sa + Y * ca
            belly = ((f + 6.5) / 8.6) ** 2 + (s / (2.7 if f > -6.5 else 2.7 - .1 * (-6.5 - f))) ** 2; chest = ((f - 3.4) / 4.5) ** 2 + (s / 3.4) ** 2; head = ((f - 8.9) / 2.5) ** 2 + (s / 2.4) ** 2
            if (f - 9.9) ** 2 + (abs(s) - 1.9) ** 2 < 1.25 ** 2: q[x, y] = AMBER
            elif head < 1: q[x, y] = S[3] if head < .5 else S[2]
            elif chest < 1: q[x, y] = S[4] if abs(s) < .8 and f < 6 else S[3] if chest < .6 else S[2]
            elif belly < 1:
                seam = frac((f + 20) / 3.1) < .26
                q[x, y] = S[1] if seam and abs(s) > .6 else S[4] if abs(s) < .75 and not seam else S[1] if belly > .72 else S[3] if s * (-sa * .5 - .5) + abs(s) * .2 > .4 else S[2]
    im.alpha_composite(outlined(layer, S[0]))
    return im


def claw(p, size, m, sgn, shut, tones):
    """One of the two legs that grab: a bent blade that ends in a point."""
    o = (1 - shut) * 8; line = smooth([(m + sgn * (13 + o), m - 15), (m + sgn * (17 + o * .7), m - 4), (m + sgn * (12 + o * .8), m + 6), (m + sgn * (1.5 + o), m + 12)], 14); n = len(line) - 1
    for layer in range(3):
        for i, (x, y) in enumerate(line):
            t = i / n; r = lerp(1.2, 3.6, t / .4) if t < .4 else lerp(3.6, .5, (t - .4) / .6)
            if layer == 0: disc(p, size, x, y, r, tones[1])
            elif layer == 1 and r > 1.6: disc(p, size, x - sgn * 1.1, y - .5, r - 1.3, tones[3])
            elif layer == 2 and t > .82: disc(p, size, x, y, .7, WHITE)


def strider_bite(frame):
    """Two bent claws snap shut from both sides, a flash, then the water they struck jumps up in a torn ring and in drops."""
    side = 46; size = (side, side); m = side / 2; im, p = blank(side, side); S = SHELL
    if frame < 3:
        for sgn in (-1, 1): claw(p, size, m, sgn, (0, .6, 1)[frame], S)
    else:
        f = frame - 3; torn_ring(p, size, m, m + 8, (10, 15, 19)[f], (2.6, 2.2, 1.7)[f], (S[1], S[3], S[4]), 4 + f, (.8, .72, .6)[f], 7, .5)
        if f < 2: torn_ring(p, size, m, m + 8, (4, 8)[f], 1.6, (S[1], S[2], S[4]), 9 + f, .66, 5, .5)
    im = outlined(im, S[0]); p = im.load(); rnd = random.Random(7)
    if frame in (2, 3):          # the flash where they meet
        long = (9.5, 6)[frame - 2]
        for y in range(side):
            for x in range(side):
                dx, dy = abs(x + .5 - m), abs(y + .5 - m - 9); v = long - max(dx, dy) - min(dx, dy) * 2.4
                if v > 1.5: p[x, y] = WHITE
                elif v > .3: p[x, y] = S[4]
                elif v > -.7 and not p[x, y][3]: p[x, y] = S[2]
    for n in range(11 if frame >= 2 else 0):          # drops jump up
        a = -math.pi / 2 + rnd.uniform(-1.2, 1.2); t = frame - 1.4; v = rnd.uniform(4.5, 8); x, y = m + math.cos(a) * v * t, m + 8 + math.sin(a) * v * t + 1.1 * t * t
        if 2 < x < side - 4 and 2 < y < side - 4 and (frame < 5 or n % 2): drop(p, size, x, y, (S[2], S[4]) if n % 3 else (WEED[1], WEED[3]), n % 2 == 0 and frame < 5)
    return im


def bank(a, radius, seed): return radius * (.72 + .34 * soft(math.cos(a) * 1.5 + 3, math.sin(a) * 1.5 + 3, seed) + .2 * (soft(math.cos(a) * 3.6 + 7, math.sin(a) * 3.6 + 7, seed + 9) - .5))


@functools.lru_cache(None)
def pond(w, h, radius, seed):
    """What does not move in the pond: for every pixel how far out it lies, how deep it is, how ragged its bank is. And where
    the reeds stand and the larvae swim."""
    mx, my = w / 2, h / 2; out = []
    for y in range(h):
        for x in range(w):
            dx, dy = x + .5 - mx, (y + .5 - my) / FLAT; r = math.hypot(dx, dy)
            if r > radius * 1.1: out.append(None); continue
            u = r / bank(math.atan2(dy, dx), radius, seed)
            out.append((u, soft(dx / 24 + 9, dy / 24, seed + 1), soft(dx / 6, dy / 6, seed + 2)) if u < 1.04 else None)
    rnd = random.Random(seed); reeds = []
    for n in range(30):
        a = TAU * (n + rnd.random() * .7) / 30; front = math.sin(a) > .35
        if front and rnd.random() < .55: continue
        far = bank(a, radius, seed) * rnd.uniform(.86, .97); x, y = mx + math.cos(a) * far, my + math.sin(a) * far * FLAT
        for b in range(rnd.choice((2, 3, 3, 4))):
            tall = min(rnd.uniform(5, 9) if front else rnd.uniform(9, 18), y - 3); reeds.append((y + rnd.uniform(-1, 1), x + rnd.uniform(-3.5, 3.5), tall, rnd.uniform(-.28, .28), rnd.random() < .4 and tall > 9, far / bank(a, radius, seed), n))
    larvae = [(TAU * rnd.random(), rnd.uniform(.12, .62), rnd.uniform(0, TAU), rnd.random()) for _ in range(9)]
    return out, sorted(reeds), larvae


def marsh_web(frame, size=(208, 150), radius=88, seed=15):
    """A dark green pond: duckweed lies on it in patches that drift, reeds and cattails stand at its bank, pale larvae wriggle
    below the surface. 0-3 it spreads from the middle, 4-7 everything drifts and sways (loop), 8-9 it seeps away."""
    w, h = size; mx, my = w / 2, h / 2; field, reeds, larvae = pond(w, h, radius, seed); im, p = blank(w, h); M, G = MARSH, WEED
    reach = (.3, .56, .82, 1.1)[frame] if frame < 4 else 9; beat = frame - 4 if 4 <= frame < 8 else 0; dry = (0, .1, .24)[max(0, frame - 7)]
    ox, oy = round(2.2 * math.cos(TAU * beat / 4)), round(1.4 * math.sin(TAU * beat / 4))          # the duckweed drifts in a small circle
    for i, cell in enumerate(field):
        if not cell: continue
        u, deep, rag = cell
        if u > reach or u > 1 - dry + (rag - .5) * .14: continue
        x, y = i % w, i // w; front = frame < 4 and u > reach - .06; X, Y = x - ox, y - oy
        weed = .6 * soft(X / 15 + 5, Y / 11, seed + 3) + .4 * soft(X / 6, Y / 5 + 9, seed + 4) - dry * .6; gy = Y // 3; gx = (X + gy % 2 * 2) // 4; lx, ly = (X + gy % 2 * 2) % 4 - int(noise(gx, gy, 5) * 2), Y % 3 - int(noise(gx, gy, 6) * 2)
        if u > .9 + (rag - .5) * .16: c = veil(M[1], 110) if rag > .3 else None          # the muddy bank
        elif front: c = M[4] if rag > .5 else M[3]
        elif weed > .5 and noise(gx, gy, 7) < (weed - .46) * 7 and 0 <= lx < 2 + (noise(gx, gy, 8) < .4) and 0 <= ly < 2:          # small leaves, none like the other
            pale = noise(gx, gy, 9); c = (G[3] if pale < .45 else G[2]) if lx == 0 and ly == 0 else G[1] if ly == 1 and lx else G[2] if pale < .7 else G[1]
        elif weed > .56: c = M[0] if deep > .4 else M[1]          # their shadow
        elif frac(y / 6 + soft(x / 22, y / 9, seed + 5) * 2.4) < .17 and soft((x + beat * 3) / 8, y / 2.2, seed + 6) > .56 and not dry: c = M[4] if deep > .45 else M[3]          # the sky in it
        else: c = M[1] if deep > .56 and u < .8 else veil(M[2], 110 if dry else 170) if deep < .34 or u > .78 else M[2] if deep < .45 else veil(M[1], 170)
        if c: p[x, y] = c
    for n, (a, far, turn, speed) in enumerate(larvae):          # larvae below the surface
        r = bank(a, radius, seed) * far
        if far > reach or dry > .2: continue
        lx, ly = mx + math.cos(a) * r, my + math.sin(a) * r * FLAT; wr = TAU * (beat / 4 + speed)
        for j in range(9):
            x, y = int(lx + math.cos(turn) * j * 1.1 - math.sin(turn) * math.sin(j * 1.1 + wr) * 1.5), int(ly + (math.sin(turn) * j * 1.1 + math.cos(turn) * math.sin(j * 1.1 + wr) * 1.5) * FLAT)
            if 0 <= x < w and 0 <= y < h and p[x, y] in (M[1], M[2], veil(M[2], 170), veil(M[1], 170)): p[x, y] = (232, 248, 160, 255) if j < 2 else (150, 190, 104, 255) if j < 6 else veil((150, 190, 104, 255), 170)
    tidy(im, 3); im = outlined(im, veil(M[0], 110 if dry else 170))
    layer, q = blank(w, h); up = (0, 0, .35, .75)[frame] if frame < 4 else (1, .7, .4)[max(0, frame - 7)]
    for by, bx, tall, lean, cat, far, n in reeds:          # reeds and cattails at its bank
        if far > reach or not up: continue
        tall *= up; sway = math.sin(TAU * beat / 4 + n) * 1.3
        for j in range(int(tall)):
            f = j / tall; x, y = int(bx + lean * j + sway * f * f), int(by - j)
            put(q, size, x, y, REED[3] if f > .86 and not cat else REED[2] if (j + n) % 5 else REED[1], True)
            if f < .4: put(q, size, x + 1, y, REED[1], True)
            if cat and .62 < f < .92: put(q, size, x, y, CAT[1], True); put(q, size, x + 1, y, CAT[0], True)
    im.alpha_composite(outlined(layer, REED[0]))
    return im


# Surf -----------------------------------------------------------------------------------------------------------------------------
HOLLOW = (6, 58, 82, 255)


def surf_breaker(frame, k=1.0):
    """One wide breaking wave seen from the front and a little from the side, the far end to the right. Its crest curls over and
    down as a lip of bright water one can see through, with a ragged fringe; under the lip lies the dark hollow of the tube, below
    it the face with streaks drawn up it. Both ends run out in foam. 0-3 it rises and curls, 4-6 the lip falls, far end first,
    hits and throws up spray in uneven plumes, 7-11 the foam runs out flat and tears."""
    w, h = round(120 * k), round(92 * k); size = (w, h); by = h - 1; U = SURF; im, p = blank(w, h)
    rise = (.32, .6, .85, 1, 1, .95, .74, .5, .34, .22, .14, .08)[frame]; foamy = (0, 0, 0, 0, 0, 0, 0, .5, .8, 1, 1, 1)[frame]; curl = (0, .3, .68, 1, 1, 1, 1, 0, 0, 0, 0, 0)[frame]; gone = (.24, .34, .44, .54, .64)[frame - 7] if frame >= 7 else 0
    crest = {}
    for x in range(w):
        u = (x + .5) / k; s = clamp((u - 2) / 116) if foamy else clamp((u - 5) / 110)
        if not 0 < s < 1: continue
        env = math.sin(math.pi * s ** .85) ** (.62 - .3 * foamy); base = 10 * s ** 1.6 * k; ends = clamp(min(s, 1 - s) / .16)
        H = 62 * k * rise * env * (.93 + .14 * soft(u / 15, frame * .5, 4) + .07 * (soft(u / 2.6, frame, 20) - .5)) * (1 - .28 * s)
        fall = clamp((frame - 3.3 - 1.2 * (1 - s)) / 1.6) if frame >= 4 else 0
        part = curl * (.25 + .1 * soft(u / 9, 3, 5)); lipbot = lerp(H * (1 - part), 2.5 * k, fall)
        fringe = (2.6 * soft(u / 2.5, frame, 6) + ((4 + 4 * fall) * noise(x // 2, frame, 8) if noise(x // 2, frame, 7) < .3 else 0)) * k * min(1, curl * 4)          # water runs off the lip in strings
        hol = H * .3 * math.sin(math.pi * clamp((s - .1) / .82)) ** .7 * min(1, curl * 1.6) * (1 - fall)
        plume = 66 * k * (.2 + .8 * soft(u / 6 + frame * 3, 1, 15) ** 1.4) * (.72, 1.08)[frame - 5] * ends * (1 - .25 * s) if frame in (5, 6) and fall > .8 else 0
        top = max(H, plume)
        if top < 1.2: continue
        crest[x] = (by - base - H, fall); streak = noise(x, 7) < .34
        for y in range(max(0, int(by - base - top)), int(by - base) + 1):
            g = by - base - y + .5; dt = H - g
            if foamy:          # what is left of it is foam
                lump = soft(u / 3 + frame * 2, g / (2 * k) + frame, 9)
                if lump < gone + .2 * (1 - ends) and g > 1.5 * k: continue
                p[x, y] = WHITE if lump > gone + .26 or dt < 1.5 * k else U[4] if lump > gone + .12 else veil(U[3], 170) if g > 2 * k else U[2]; continue
            if plume and g < plume:          # spray bursts up where the lip has hit
                lump = soft(u / 3, g / (3 * k) - frame * 2, 16); edge = .16 + .5 * (g / plume) ** 1.6
                if lump > edge: p[x, y] = WHITE if lump > edge + .08 else U[4]; continue
            if g > H: continue
            foam = soft(u / 2.5, g / (2.5 * k) + frame, 17)
            if ends < 1 and foam > ends * .9 + .1:          # its ends are foam
                if foam > .5 or g < 2 * k: p[x, y] = WHITE if foam > .62 else U[4]
            elif dt < (1.5 + 1.5 * soft(u / 3, frame, 8)) * k: p[x, y] = WHITE if foam > .34 else U[4]          # foam on its crest
            elif g < (1.5 + 2.5 * soft(u / 3.5 + frame, 2, 12)) * k: p[x, y] = WHITE if soft(u / 2, frame, 13) > .45 else U[4]          # and where it stands
            elif curl and g > lipbot - fringe:          # the lip: bright water, the sun shines through it
                if g < lipbot - fringe + 2 * k: p[x, y] = WHITE
                elif streak: p[x, y] = WHITE if noise(x, 9) < .5 else U[4]
                else: p[x, y] = U[4] if dt < (H - lipbot) * .35 else veil(U[3], 170) if soft(u / 6, g / (9 * k), 6) > .5 and k > .7 else U[3]
            elif g > lipbot - fringe - hol: p[x, y] = U[1] if frac(g / (3.4 * k) + soft(u / 14, 1, 8) * 2) < .22 else HOLLOW          # the hollow under it
            else:
                v = g / max(1, lipbot - hol); tone = 2 if v > .42 else 1
                if g > lipbot - fringe - hol - 2.2 * k and hol > 2: tone = 1
                if frac((u + g / k * .3 * (1 if s < .45 else -1)) / 5.6) < .22 and soft(u / 4, g / (14 * k), 5) > .3: tone += 1          # streaks are drawn up its face
                p[x, y] = U[tone]
    tidy(im, 3); im = outlined(im, U[0]); p = im.load(); rnd = random.Random(frame * 9 + 4)
    for n in range(round(18 * k) if 1 <= frame <= 8 else 0):          # spray torn off its lip, it flies back to the right
        x = int(rnd.uniform(.08, .92) * w)
        if x not in crest: continue
        top, fall = crest[x]; lift = rnd.uniform(2, 6 + 9 * (fall > .6)) * k if frame < 7 else rnd.uniform(2, 14) * k; x += int(lift * .7); y = top - lift
        if 2 < y < h - 3 and 1 < x < w - 3 and not p[x, int(y)][3]: drop(p, size, x, y, (U[2], WHITE), n % 2 == 0 and k > .7)
    for n in range(5 if 1 <= frame <= 4 and k > .7 else 0):          # the sun on it
        x, y = int(rnd.uniform(.2, .8) * w), int(rnd.uniform(.3, .85) * h)
        if p[x, y] in (U[2], U[3]): spark(p, size, x, y, n % 2 == 0, U[4])
    return im


SCALLOP = ("0111110", "1232321", "1232321", "0123210", "0011100")
WHELK = ("001100", "012210", "123421", "012321", "001110")
SHELLS = {"1": (124, 76, 84, 255), "2": (255, 238, 214, 255), "3": (244, 156, 150, 255), "4": (255, 196, 110, 255)}


def surf_web(frame, size=(208, 150), seed=9):
    """A wet beach: one wide thin sheet of water slides over the sand, its edges are long shallow curves with a thin broken line
    of foam, older lines of foam and drawn-out streaks lie inside it, the sand around it is dark and wet, shells lie at its edge.
    0-3 it runs out from the middle, 4-7 it slides to and fro (loop), 8-9 it runs back and leaves wet sand."""
    w, h = size; mx, my = w / 2, h / 2; im, p = blank(w, h); U = SURF; beat = frame - 4 if 4 <= frame < 8 else 0
    grow = (.34, .6, .85, 1)[frame] if frame < 4 else (1, .78, .5)[max(0, frame - 7)]; dry = frame >= 8; shells = []
    def edges(dx, g, swing):
        e = max(0, 1 - (dx / (99 * g)) ** 2) ** .62
        return (my + dx * .05 - (45 * e * g + (5 * math.sin(dx / 37 + 4) - 3 * math.sin(dx / 17) + 2 * swing * math.cos(dx / 45 + 1)) * e), my + dx * .05 + 51 * e * g + (6 * math.sin(dx / 31 + 1) + 4 * math.sin(dx / 13 + 2) + 4 * swing * math.sin(dx / 40)) * e, e)
    for x in range(w):
        dx = x + .5 - mx; a = TAU * beat / 4; yt, yb, e = edges(dx, grow, math.sin(a)); st, sb, se = edges(dx, 1, 1.2) if frame >= 4 else (yt, yb, e)          # the sheet now, and as far as it ever came
        sand = 3 + 4 * soft(x / 9, 2, seed)
        lines = [(lerp(yt, yb, f) + (4 * math.sin(dx / (23 + 7 * n) + n * 2) + 2 * math.sin(a - n * 1.3)) * e, n) for n, f in enumerate((.2, .42, .63, .83))]
        for y in range(h):
            c = None; d = min(y + .5 - yt, yb - y - .5); out = max(st - y - .5, y + .5 - sb)
            if e > 0 and d > 0:
                low = (y - yt) / max(1, yb - yt); flow = soft(x / 17 + 3, (y - lerp(yt, yb, .5)) / 1.5 + dx * dx / 2600, seed + 1)
                c = veil(U[3], 110) if d < 5 or low > .8 else veil(U[2], 150) if min(low, 1 - low) > .3 and soft(x / 30, y / 12, seed + 2) > .4 else veil(U[3], 150)
                if flow > .7: c = veil(U[4], 170)          # streaks drawn out along it
                elif flow < .17 and d > 4: c = veil(U[1], 150)
                for ly, n in lines:          # older lines of foam, thin and broken
                    if abs(y + .5 - ly) < .62 and soft(x / 8 + n * 31, n, seed + 3) > .44 and d > 2: c = WHITE if soft(x / 3, n, seed + 4) > .3 else U[4]
                    elif 0 < y + .5 - ly - .6 < 1 and soft(x / 8 + n * 31, n, seed + 3) > .5 and d > 3: c = veil(U[1], 150)
                edge = soft(x / 7, 7 + (y > my), seed + 5)
                if d < 1.3 and edge > (.2 if y > my else .4): c = WHITE          # the line of foam at its edge
                elif 2.6 < d < 3.7 and edge > .55 and soft(x / 2.5, 9, seed + 6) > .3: c = U[4]          # and its lace
            elif se > 0 and out < sand: c = veil(SAND, 150 if out < 1.2 and not dry else 110) if out > 0 or dry else None          # wet sand
            elif se <= 0 and abs(y - my - dx * .05) < 2 and abs(dx) < 99 * (grow if frame < 4 else 1) + 4: c = veil(SAND, 110)
            if dry and se > 0 and -1.6 < out < 0 and soft(x / 6, 3, seed + 7) > .56: c = veil(U[4], 170)          # what the foam leaves
            if c: p[x, y] = c
        if x in (30, 58, 96, 131, 160, 183): shells.append((x, int(sb + (2, -5, 3, 2, -6, 2)[len(shells)])))
    tidy(im, 3); im = outlined(im, veil(SAND, 110)); p = im.load(); rnd = random.Random(seed)
    for n, (x, y) in enumerate(shells if frame >= 2 else ()):          # shells
        rows = SCALLOP if n % 3 else WHELK
        if n % 2: rows = [row[::-1] for row in rows]
        if frame < 4 and abs(x - mx) > 99 * grow - 8: continue
        for j, row in enumerate(rows):
            for i_, ch in enumerate(row):
                if ch != "0": put(p, size, x + i_ - 3, min(h - 6, y) + j - 2, SHELLS[ch], True)
    for n in range(8 if 2 <= frame < 8 else 0):          # the sun on the water
        x, y = int(rnd.uniform(.15, .85) * w), int(rnd.uniform(.15, .85) * h)
        if (n + frame) % 2 == 0 and 0 < p[x, y][3] < 255: spark(p, size, x, y, n % 2 == 0, U[4])
    return im


def surf_drop(frame):
    """A drop of sea water that tumbles."""
    side = 14; size = (side, side); m = side / 2; im, p = blank(side, side); U = SURF; a = (-1.9, -1.35, -1.75, -2.25)[frame]; long = (4.4, 5.2, 4.4, 3.6)[frame]
    for n in range(12):
        f = n / 11; disc(p, size, m + .5 + math.cos(a) * long * f, m + 1.5 + math.sin(a) * long * f, lerp(3.3, .5, f ** .8), U[2] if f < .5 else U[3])
    disc(p, size, m - .6, m + .6, 1.5, U[3]); put(p, size, int(m) - 2, int(m), WHITE, True); put(p, size, int(m) - 1, int(m) - 1, U[4], True); put(p, size, int(m) + 1, int(m) + 3, U[1], True)
    im = outlined(im, U[0]); p = im.load()
    if frame % 2: put(p, size, (11, 2)[frame // 2], (3, 10)[frame // 2], U[4], True); put(p, size, (11, 2)[frame // 2], (4, 11)[frame // 2], U[1], True)
    return im


def pictures():
    """name: (cells, directions, pictures per second, loops, varied)"""
    return {
        "toxic_wave": ([toxic_wave(i) for i in range(6)], 1, 12, True), "toxic_wake": ([toxic_wake(i) for i in range(8)], 1, 8), "toxic_hit": ([toxic_hit(i) for i in range(6)], 1, 14),
        "toxic_pool": ([toxic_pool(i) for i in range(10)], 1, 10),
        "hypno_orb": ([hypno_orb(i) for i in range(12)], 1, 9), "hypno_spout": ([hypno_spout(i) for i in range(10)], 1, 12), "hypno_web": ([hypno_web(i) for i in range(10)], 1, 10),
        "water_strider": ([water_strider(d, i) for d in range(8) for i in range(4)], 8, 12, True), "strider_bite": ([strider_bite(i) for i in range(6)], 1, 14), "marsh_web": ([marsh_web(i) for i in range(10)], 1, 9),
        "surf_breaker": ([surf_breaker(i) for i in range(12)], 1, 11), "surf_web": ([surf_web(i) for i in range(10)], 1, 11), "surf_drop": ([surf_drop(i) for i in range(4)], 1, 10, True),
    }


def icons():
    """For cards and lists, at most 48 pixels wide and high."""
    solid = [*range(256)] * 3 + [255 if a else 0 for a in range(256)]
    return {"POISON+WATER": cropped(toxic_wave(1, .5)).point(solid), "PSYCHIC+WATER": cropped(hypno_orb(6, .56)).point(solid), "BUG+WATER": cropped(water_strider(7, 0, .88)).point(solid), "NORMAL+WATER": cropped(surf_breaker(3, .4)).point(solid)}
