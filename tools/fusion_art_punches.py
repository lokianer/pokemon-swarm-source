"""More pictures of fused attacks for fusion_art.py: the glacier fist, the spirit fist, the scorpion fist and the falcon fist.

All of them are drawn by this file, nothing comes from the games. Arms, tails and wings are limbs that lie over each other
(Shape of fusion_art_fists.py), filled with ice, spirit light, armour or wind. The grounds are fields worked out once: a plate of
ice with crescent crevasses, smoke that curls along wandering lines, sand in ripples with venom in its valleys, grass combed by wind."""
import functools, math, pathlib, random, sys
from PIL import Image

sys.dont_write_bytecode = True
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from fusion_art import lerp, noise, outlined, ramp, smooth
from fusion_art_tree import put, spark, tidy
from fusion_art_spirits import soft, veil
from fusion_art_glow import around, clamp, loopy
from fusion_art_fists import FLAT, Shape, blank, clod, cropped, fist_parts, frac, palm_parts, placed, stage

TAU = math.tau
NONE = (0, 0, 0, 0)
WHITE = (255, 255, 255, 255)
# From the line around it to the light.
ICE = ramp("0e2a6a 1c58b4 3c90e0 7cc4f4 bce8ff f2fcff")
SNOW = ramp("3a6cb8 9cc0ec d8eaff ffffff")
SPIRIT = ramp("1a1458 3a2ca8 6a58e8 9a94ff c8d0ff f2f8ff")
GHOST = ramp("241460 4a2aa8 6a48d8 7c80f8 9cc4ff c8f4ff")      # the line of a fold, then from violet within to pale cyan at the rim
FALCON = ramp("5a2c04 a8641a e0a028 f6cc58 fff0b8 ffffff")
AIR = ((40, 176, 196, 255), (170, 244, 244, 255))
SMOKE = ramp("32104e 5a2a8a 8a54c0 b88ae4 e2c8fa")
ARMOUR = ramp("260a44 4c1c80 7a3ab4 a868dc d4a4f8 f4e2ff")
VENOM = ramp("0c4414 208a1c 58d02c b0f65c f0ffc4")
DUNE = ramp("3a1c5a 64388e 9058b8 b884dc e0bcf6")
WIND = ramp("7a4808 c4841a f2c03c ffe68c fff7d0 ffffff")
GRASS = ramp("143c18 266a22 46982c 7cc440 bce870 eefcb0")


def glow_tone(sh, i, tones, core=.55):
    """A limb that shines from within: line, fold, then lighter the deeper a pixel lies and the more it faces the light."""
    e = sh.edge(i)
    if e: return tones[2 - e]
    q = -sh.d[i] / (sh.r[i] or 1); lit = sh.light(i)
    return tones[max(1, min(len(tones) - 1, 2 + (q > .28) + (q > core) + (lit > .35) - (lit < -.4)))]


def lump(p, size, cx, cy, r, seed, tones):
    """A small lump with its line: tones are line, shade, middle, light."""
    for y in range(int(cy - r - 2), int(cy + r + 3)):
        for x in range(int(cx - r - 2), int(cx + r + 3)):
            dx, dy = x + .5 - cx, y + .5 - cy; d = math.hypot(dx, dy * 1.15) - r * (.75 + .45 * soft(math.atan2(dy, dx) * 1.4 + 9, seed, seed))
            if d < 0: put(p, size, x, y, tones[3] if dx + dy < -r * .35 else tones[1] if dx + dy > r * .5 else tones[2], True)
            elif d < 1: put(p, size, x, y, tones[0], True)


def feather(p, size, cx, cy, angle, long, tones):
    """A feather: a pointed vane around its shaft, a notch in it. tones: line, vane, light, shaft."""
    c, s = math.cos(angle), math.sin(angle)
    for y in range(int(cy - long), int(cy + long) + 1):
        for x in range(int(cx - long), int(cx + long) + 1):
            dx, dy = x + .5 - cx, y + .5 - cy; u = (dx * c + dy * s) / long; v = -dx * s + dy * c
            if abs(u) > 1: continue
            half = long * .3 * (1 - u * u) ** .7 * (1.1 - .35 * u)
            if .2 < u < .34 and v > half * .3: continue
            if abs(v) < .55 and u < .9: put(p, size, x, y, tones[3], True)
            elif abs(v) < half: put(p, size, x, y, tones[2] if v < 0 else tones[1], True)
            elif abs(v) < half + 1 and abs(u) < .97: put(p, size, x, y, tones[0])


# FIGHTING + ICE: the glacier fist ---------------------------------------------------------------------------------------------------
def ice_tone(sh, i, k, glow):
    e = sh.edge(i)
    if e: return ICE[2 - e]
    w = sh.w; x, y = (i % w) / k, (i // w) / k; lit = sh.light(i); q = -sh.d[i] / (sh.r[i] or 1); g = sh.g[i]
    part = noise(int((x * .9 + y * .5) / 7), int((x * .45 - y) / 9), 5)          # facets cut at a slant
    if g == 0 and q > .62 - .1 * glow and noise(int(y / 3), 8) > .2: return ICE[5] if q > .8 - .1 * glow else ICE[4]         # the light inside
    if g == 1 and q > .7: return ICE[5 if glow else 4]
    return ICE[max(1, min(5, 3 + (lit > .3) - (lit < -.25) + (part > .7) - (part < .27) + (q > .5 and g > 0)))]


def shattered(im, step, ground, k):
    """The ice breaks along slanted cuts: the pieces slide off along them, fall and get fewer."""
    w, h = im.size; src = im.load(); out, p = blank(w, h); slide = (0, 2, 5, 8, 10)[step] * k; drop = (0, 0, 4, 13, 27)[step] * k; lost = (0, 0, .08, .28, .55)[step]
    def piece(x, y): X, Y = x / k, y / k; a = math.floor((Y + .55 * X) / 12); return a, math.floor((X - .5 * Y + 40 + 9 * noise(a, 3)) / 15)
    for y in range(h):
        for x in range(w):
            c = src[x, y]
            if not c[3]: continue
            a, b = piece(x, y)
            if step == 0:
                p[x, y] = ICE[5] if c != ICE[0] and (piece(x + 1, y) != (a, b) or piece(x, y + 1) != (a, b)) else c; continue
            if noise(a, b, 7) < lost or (lost and soft(x / (3 * k), y / (3 * k), 4) < lost * .55): continue
            rank = max(0, 10 - a) * .8; to = (b % 2 * 2 - 1) * slide * .3
            nx = round(x - slide * rank * .3 + to); ny = round(y + slide * rank * .17 + drop * (.35 + rank * .12 + .5 * noise(a, b, 9)))
            if 0 <= nx < w and 0 <= ny <= ground: p[nx, ny] = c
    return out if step == 0 else outlined(tidy(tidy(out, 3), 3), ICE[0])


def glacier_fist(frame, k=1.0, size=(80, 96)):
    """A forearm and its fist of glacier ice break out of the ground, light in it, snow slides off, then it breaks along slanted cuts."""
    w, h = round(size[0] * k), round(size[1] * k); ground = h - 2; sunk = (58, 30, 9)[frame] if frame < 3 else 0; glow = frame in (3, 5, 6); sz = (w, h)
    def at(x, y): return (x * k, (y + sunk) * k)
    sh = Shape(w, h); sh.limb(at(38, 104), at(41, 55), 13 * k, 9.4 * k, 0)
    for a, b, ra, rb, g in placed(fist_parts()[1:], at(42, 33), -TAU / 4 + .06, 1.5 * k, 1, 1): sh.limb(a, b, ra, rb, g)
    im, p = blank(w, h)
    for y in range(ground + 1):
        for x in range(w):
            i = y * w + x
            if sh.g[i] >= 0: p[x, y] = ice_tone(sh, i, k, glow)
    if 2 <= frame <= 6:                # snow on what faces the sky, less and less
        thick = (3, 3, 2, 2, 1)[frame - 2]
        for x in range(1, w - 1):
            tops = [next((y for y in range(ground) if sh.g[y * w + q] >= 0), None) for q in (x - 1, x, x + 1)]
            if None in tops or abs(tops[0] - tops[2]) > 3 * k + 1 or tops[1] < 4 or noise(x // 3, frame // 2, 6) < (0, .1, .3, .5, .6)[frame - 2]: continue
            for j in range(-thick, 1): p[x, tops[1] + j] = SNOW[0] if j == -thick and k > .7 else SNOW[3] if j < 0 else SNOW[1]
    if frame > 7: im = shattered(shattered(im, 0, ground, k), frame - 7, ground, k); p = im.load()
    elif frame == 7: im = shattered(im, 0, ground, k); p = im.load()
    rng = random.Random(7 + frame)
    if 3 <= frame <= 6:                # snow that slides off
        for j in range(6):
            side = j % 2 * 2 - 1; fall = (frame - 3 + j * .6) % 4 / 4
            lump(p, sz, (42 + side * (19 + 7 * fall + 3 * noise(j, 2))) * k, (30 + 14 * (j // 2) + 44 * fall * fall) * k, (2.7 - fall) * max(k, .6), j, SNOW)
    if frame < 3 or frame > 8:         # ice thrown up, ice that lies there
        for j in range(9):
            a = -TAU / 4 + (j - 4) * .33 + rng.uniform(-.1, .1); far = ((12, 26, 38)[frame] if frame < 3 else 9 + j % 3 * 5) + rng.uniform(0, 12)
            lump(p, sz, (40 + math.cos(a) * far * 1.25) * k, ground - 3 * k + math.sin(a) * far * (1 if frame < 3 else .25) * k, rng.uniform(1.6, 3.3) * max(k, .6), j, ICE[:2] + ICE[3:5] if j % 3 else SNOW)
    foot = Shape(w, h); rng = random.Random(5); n = 7 if frame < 10 else 5      # the ragged foot: splinters of ice
    for j in range(n):
        x = (40 + (j - (n - 1) / 2) * 8.4 + rng.uniform(-2, 2)) * k; a = -TAU / 4 + (j - (n - 1) / 2) * .27 + rng.uniform(-.15, .15); long = rng.uniform(7, 15) * (1 if 2 <= frame < 9 else .7) * k
        foot.limb((x, ground + 2 * k), (x + math.cos(a) * long, ground + math.sin(a) * long), 3.6 * k, .4, j)
    for y in range(ground + 1):
        for x in range(w):
            i = y * w + x
            if foot.g[i] >= 0: e = foot.edge(i); p[x, y] = ICE[0] if e == 2 else ICE[1] if e else ICE[4 if foot.light(i) > .1 else 2]
    if frame in (3, 7):
        for j in range(5): spark(p, sz, round((24 + 9 * j + 5 * noise(j, frame)) * k), round((16 + 60 * noise(j, frame, 2)) * k), j % 2 == 0, veil(ICE[4], 170))
    return im


@functools.lru_cache(None)
def glacier_parts(size, seed):
    """A sheet of ice: how deep in it a pixel lies, the floes at its rim, the crescent crevasses, the snow drifts."""
    w, h = size; rx = w / 2 - 3; rng = random.Random(seed); n = w * h; deep = [0.0] * n; gap = [9.0] * n; cut = [0] * n; snow = [0] * n; arcs, drifts = [], []
    while len(arcs) < 9:
        a = rng.uniform(0, TAU); r = rng.uniform(.03, .62) ** .6; at = (math.cos(a) * r * rx * .86, math.sin(a) * r * rx * .86 * FLAT)
        if all(math.hypot(at[0] - o[0], (at[1] - o[1]) * 2.2) > 34 for o in arcs): arcs.append(at + (rng.uniform(-.5, -.1), rng.uniform(24, 46) * (1.15 - .55 * r), rng.uniform(5, 11), rng.uniform(3.0, 5.2)))
    while len(drifts) < 8:
        a = rng.uniform(0, TAU); r = rng.uniform(.3, .86); at = (math.cos(a) * r * rx * .9, math.sin(a) * r * rx * .9 * FLAT)
        if all(math.hypot(at[0] - o[0], (at[1] - o[1]) * 1.6) > 30 for o in drifts): drifts.append(at + (rng.uniform(12, 22), rng.uniform(3.6, 6.4)))
    for y in range(h):
        for x in range(w):
            i = y * w + x; dx, dy = x + .5 - w / 2, y + .5 - h / 2; a = math.atan2(dy / FLAT, dx)
            deep[i] = 1 - math.hypot(dx, dy / FLAT) / (rx * (.82 + .2 * around(a, 5, seed) - .08 * noise(int(a * 6), seed)))
            gx, gy = int(x // 30), int(y // 21); near = sorted(math.hypot(x - (cx + noise(cx, cy, seed)) * 30, (y - (cy + noise(cy, cx, seed + 1)) * 21) * 1.3) for cx in (gx - 1, gx, gx + 1) for cy in (gy - 1, gy, gy + 1))
            gap[i] = near[1] - near[0]
            for j, (mx, my, turn, long, bow, wide) in enumerate(arcs):
                c, s = math.cos(turn), math.sin(turn); u = ((dx - mx) * c + (dy - my) * s) / long
                if abs(u) >= 1: continue
                v = -(dx - mx) * s + (dy - my) * c - bow * (1 - u * u) + 1.6 * math.sin(u * 6 + j); half = wide * (1 - u * u) ** .55
                if abs(v) < half: cut[i] = 4 * j + (1 if v < -half * .1 else 2 if v < half * .55 else 3)
                elif half <= v < half + 1.3 and abs(u) < .9: cut[i] = 4 * j + 4
            v = max(1 - ((dx - mx - (dy - my) * .5) / rx_) ** 2 - ((dy - my) / ry_) ** 2 for mx, my, rx_, ry_ in drifts) - .4 * soft(x / 5, y / 3, seed + 3)
            if v > .08 and not cut[i]: snow[i] = 1
    for y in range(h - 2):
        for x in range(w - 1):
            i = y * w + x
            if snow[i] == 1 and not snow[i + w + w + 1]: snow[i] = 2
            elif not snow[i] and y > 1 and snow[i - w] in (1, 2) and snow[i - w - w] in (1, 2): snow[i] = 3
    return deep, gap, cut, snow


def glacier_web(frame, size=(208, 150), seed=4):
    """A glacier on the ground: one wide sheet of ice that breaks into floes at its rim, deep blue crescent crevasses in which
    light wanders, drifts of snow."""
    w, h = size; grown, beat, faded = stage(frame, 5, 3); deep, gap, cut, snow = glacier_parts(size, seed); im, p = blank(w, h)
    for i in range(w * h):
        m = deep[i]; x, y = i % w, i // w
        if m <= 0 or 1 - m > grown * 1.03: continue
        if (m < .2 and gap[i] < 2.4 + 12 * (.2 - m)) or (faded and m < faded * .2 + .3 * soft(x / 9, y / 6, 8)): continue
        young = grown < 1 and 1 - m > grown - .06
        if cut[i] and not young:
            j, part = divmod(cut[i] - 1, 4); lit = beat is not None and (j + beat) % 3 == 0
            tone = (ICE[0], ICE[2] if lit else ICE[1], ICE[4] if lit else ICE[2], ICE[5])[part]
        elif snow[i] and not young: tone = (SNOW[3] if noise(x // 2, y, 5) > .12 else SNOW[2], SNOW[1], ICE[2])[snow[i] - 1]
        else:
            sheen = frac((x + y * 1.7) / 27 + soft(x / 30, y / 30, 2)) < .07 and noise((x + y * 2) // 11, y // 5, 3) > .5
            band = .6 * soft((x + y * .6) / 15, (y - x * .12) / 5, seed) + .4 * soft(x / 6 + 3, y / 3, seed + 1) + .04
            tone = ICE[5] if young or sheen else ICE[2] if m < .07 else ICE[3] if band > .6 or m < .13 else ICE[4]
        p[x, y] = veil(tone, 170) if faded == 2 else tone
    im = outlined(tidy(tidy(im, 4), 4), ICE[1] if faded < 2 else veil(ICE[1], 170))
    if beat is not None:
        p = im.load()
        for j in range(7):
            x, y = int(w * (.14 + .72 * noise(j, beat, 11))), int(h * (.18 + .64 * noise(j, beat, 12)))
            if p[x, y][3] == 255 and not cut[y * w + x]: spark(p, size, x, y, j % 2 == 0, veil(ICE[5], 170))
    return im


# FIGHTING + GHOST: the spirit fist -------------------------------------------------------------------------------------------------
def arm(sh, shoulder, elbow, hand, group, k, flip=1, open_hand=False):
    """An arm in an open sleeve that widens to its cuff, the forearm out of it, and a closed fist or an open palm at its end."""
    a = math.atan2(hand[1] - elbow[1], hand[0] - elbow[0]); size = (.66 if open_hand else .56) * k; far = (11 if open_hand else 6) * size; wrist = (hand[0] - math.cos(a) * far, hand[1] - math.sin(a) * far)
    cuff = (lerp(elbow[0], wrist[0], .45), lerp(elbow[1], wrist[1], .45))
    sh.limb(shoulder, elbow, 4.8 * k, 5.2 * k, group); sh.limb(elbow, cuff, 5.0 * k, 6.6 * k, group); sh.limb(cuff, wrist, 2.7 * k, 2.7 * k, group + 1)
    for pa, pb, ra, rb, g in placed((palm_parts(.22) if open_hand else fist_parts())[1:], hand, a, size, flip, group + 2): sh.limb(pa, pb, ra, rb, g)


def ghost_tone(sh, i):
    """Spirit light: pale cyan at the rim, violet within, a dark line where one limb lies over another."""
    e = sh.edge(i)
    if e: return GHOST[5] if e == 2 else GHOST[0]
    q = -sh.d[i] / (sh.r[i] or 1); lit = sh.light(i)
    return GHOST[4] if q < .24 and lit > -.5 else GHOST[3] if q < .44 or lit > .6 else GHOST[1] if lit < -.5 and q > .5 else GHOST[2]


def as_mist(im, level, k, shift):
    """The whole figure as mist: 0 a thin veil with soft holes, 1 a denser one, 2 half of it solid already."""
    w, h = im.size; p = im.load(); hole = (.72, .8, .9)[level]
    for y in range(h):
        for x in range(w):
            c = p[x, y]
            if not c[3] or c == WHITE: continue
            v = soft(x / (9 * k), y / (9 * k) + shift, 6)
            if v > hole: p[x, y] = NONE
            elif level == 2: p[x, y] = veil(c, 170) if v > .5 or c[3] < 255 else c
            else: p[x, y] = veil(GHOST[5] if c == GHOST[5] else GHOST[3] if c in GHOST[3:] and level else GHOST[2], (110, 170)[level] if c[3] == 255 else 110)
    return tidy(tidy(im, 3), 3)


def spirit_monk(frame, k=1.0, size=(100, 112)):
    """A monk of spirit light sits cross-legged in the air: a wide round hood over his shoulders, two lights in it, prayer beads,
    a robe with open sleeves, four arms. Two palms are raised and move slowly, two fists meet. Below he turns to mist."""
    w, h = round(size[0] * k), round(size[1] * k); loop = (frame - 4) % 6 if 4 <= frame < 10 else 0; ph = loop * TAU / 6; bob = math.sin(ph) * 1.5 + (frame < 4) * (3 - frame) - (frame > 9) * (frame - 9) * 2 + 3
    def at(x, y): return (x * k, (y + bob) * k)
    sh = Shape(w, h)
    for j in range(5):                 # tails of mist under him
        x = 27 + j * 11.5; sway = math.sin(ph + j * 1.3) * 3.2; long = (14, 21, 12, 19, 15)[j]
        sh.strand([at(x, 84), at(x - sway * .5 + 1.5, 84 + long * .4), at(x + sway * .6 - 2, 84 + long * .75), at(x + sway + 2, 84 + long)], (6.5 * k, 5.2 * k, 3.2 * k, .6), 0, 0, 1, 5)
    sh.limb(at(26, 81), at(61, 87), 8 * k, 5.2 * k, 1); sh.limb(at(74, 81), at(39, 87), 8 * k, 5.2 * k, 2)          # crossed legs
    sh.limb(at(50, 50), at(50, 75), 12.5 * k, 16 * k, 3)                                                           # the robe
    c, s = math.cos(ph), math.sin(ph)
    arm(sh, at(36, 48), at(20 - 2 * s, 55 - 2 * c), at(13 + 3 * s, 34 - 6 * c), 10, k, -1, True)
    arm(sh, at(64, 48), at(80 - 2 * s, 55 + 2 * c), at(87 + 3 * s, 34 + 6 * c), 20, k, 1, True)
    sh.limb(at(50, 29), at(50, 32), 14 * k, 14.4 * k, 30); sh.limb(at(36.5, 42), at(63.5, 42), 9 * k, 9 * k, 30)   # the hood, round, falls over the shoulders
    arm(sh, at(37, 56), at(29, 71), at(43.5 - .8 * c, 69), 40, k)
    arm(sh, at(63, 56), at(71, 71), at(56.5 + .8 * c, 69), 50, k, -1)
    im, p = blank(w, h); sz = (w, h); fx, fy = at(50, 32)
    for y in range(h):
        for x in range(w):
            i = y * w + x; g = sh.g[i]
            if g < 0: continue
            tone = ghost_tone(sh, i)
            if g == 30 and ((x + .5 - fx) / (8.2 * k)) ** 2 + ((y + .5 - fy) / (9.2 * k)) ** 2 < 1: tone = (14, 8, 46, 255)
            elif g == 3 and tone == GHOST[2] and frac(x / (6 * k) + .25 * math.sin(y / (8 * k))) < .25: tone = GHOST[3]          # folds of the robe
            low = (y / k - bob - 70) / 34          # below he is lighter and lets the ground through
            if low > 0 and g < 4:
                v = loopy(x / (5 * k), y / (5 * k) - loop, 3, 0, 6)
                if v + low > 1.12: continue
                if tone[3] == 255 and tone != GHOST[5]: tone = GHOST[4] if tone == GHOST[3] and low > .3 else tone
                if v + low > .62: tone = veil(tone, 170 if v + low < .9 else 110)
            p[x, y] = tone
    for side in (-1, 1):               # two lights in the hood
        x, y = round(fx + side * 3.8 * k - .5), round(fy - .5); big = k > .7 and loop % 3 != 2
        for q in ((0, 0), (0, 1)) + (((-1, 0), (1, 0), (0, -1), (0, 2), (-1, 1), (1, 1)) if big else ()): put(p, sz, x + q[0], y + q[1], GHOST[4] if q[0] or q[1] in (-1, 2) else WHITE, True)
    for j in range(9):                 # prayer beads, the lowest one the largest
        t = j / 8; x, y = at(50 - 11.5 * math.cos(math.pi * t), 46 + 15 * math.sin(math.pi * t)); x, y = round(x - .5), round(y - .5); r = 2 if j == 4 and k > .7 else 1; lit = (j + loop) % 3 == 0
        for dy in range(-r - 1, r + 2):
            for dx in range(-r - 1, r + 2):
                d = abs(dx) + abs(dy) + (k < .7)
                if d <= r + 1: put(p, sz, x + dx, y + dy, (WHITE if lit or j == 4 else GHOST[5]) if d < r else GHOST[5] if d == r else GHOST[0], True)
    im = tidy(im, 3)
    if frame < 3 or frame > 9: im = as_mist(im, frame if frame < 3 else 11 - frame, k, frame * .3)
    return im


def spirit_fist(frame, size=(56, 44), k=.92, seed=3):
    """One closed fist of spirit light flies to the right, knuckles first, three wide torn tongues of mist behind it."""
    w, h = size; im, p = blank(w, h); cx, cy = w - 15.5, h / 2; sh = Shape(w, h); beat = frame * TAU / 6
    for a, b, ra, rb, g in placed(fist_parts(), (cx, cy), 0, k): sh.limb(a, b, ra, rb, g)
    for y in range(h):
        for x in range(w):
            i = y * w + x
            if sh.g[i] >= 0:
                e = sh.edge(i); lit = sh.light(i); g = sh.g[i]
                p[x, y] = GHOST[5] if e == 2 else GHOST[0] if e else (WHITE if lit > .45 else GHOST[5] if lit > -.1 or g == 5 else GHOST[4] if lit > -.6 else GHOST[3]) if g else (GHOST[4] if lit > .3 else GHOST[3] if lit > -.5 else GHOST[2])
                continue
            lx, ly = x + .5 - cx, y + .5 - cy
            if lx > -6: continue
            v = -1.0
            for j, (off, long, fat) in enumerate(((-8, 27, 6.6), (0, 36, 7.6), (8, 23, 6.2))):
                u = (-lx - 6 * k) / long
                if not 0 <= u < 1: continue
                mid = off * (1 + .5 * u) + math.sin(u * 5 + beat + j * 2) * 3.0 * u; half = fat * (1 - u) ** .55 * min(1, .6 + u * 3)
                v = max(v, 1 - abs(ly - mid) / half - (.1 + .9 * u) * loopy((x + frame * 5) / 5, (ly - mid) / 2.6 + j * 7, seed, 6))
            if v <= 0: continue
            p[x, y] = GHOST[1] if v < .14 else veil(GHOST[2], 170) if v < .32 else GHOST[3] if v < .55 else GHOST[4] if v < .78 else GHOST[5]
    return tidy(tidy(im, 3), 3)


def spirit_hit(frame, size=(50, 50), seed=2):
    """Where the fist lands: a short flash, then three torn tongues of ghost fire that rise, thin out and are gone."""
    w, h = size; im, p = blank(w, h); rise = (0, 3, 8, 13, 18, 22)[frame]; thin = (1.0, 1.0, .9, .72, .5, .3)[frame]
    for y in range(h):
        for x in range(w):
            dx, dy = x + .5 - w / 2, y + .5 - (h / 2 + 6); v = -1.0
            if frame < 3:                # the flash: a slim upright spindle and a flat one
                v = max(1 - abs(dx) / (4.5 - frame) - abs(dy) / (17 - frame * 4), 1 - abs(dx) / (15 - frame * 4) - abs(dy) / (3.5 - frame))
            for j, (ox, tall, lean) in enumerate(((-13, 17, -.25), (0, 25, .06), (13, 15, .3))):
                if frame == 0: break
                top = -rise * (.6 + .2 * j) - tall * min(1, frame / 2); u = (dy - top) / tall        # 0 at the tip, 1 at the foot
                if not 0 < u < 1: continue
                mid = ox + lean * (dy - 4) + math.sin(u * 5 + j * 2 + frame * .9) * 3.2 * (1 - u * .5); half = 4.8 * thin * math.sin(math.pi * u ** .62) ** .8
                if half > .4: v = max(v, 1 - abs(dx - mid) / half - (.3 + .5 * (1 - thin)) * loopy(x / 3.2, (y + frame * 4) / 4.5, seed + j))
            if v <= 0: continue
            late = frame > 3
            p[x, y] = (veil(SPIRIT[1], 170) if late else SPIRIT[0]) if v < .14 else (veil(SPIRIT[2], 170) if frame > 2 else SPIRIT[2]) if v < .36 else SPIRIT[3] if v < .6 or late else SPIRIT[5]
    return tidy(tidy(im, 3), 3)


@functools.lru_cache(None)
def incense_parts(size, seed):
    """Smoke on the ground: veils that leave three bowls to both sides in long flat S-curves, wide in their middle. Shape.u runs along
    a veil, Shape.v across it."""
    w, h = size; sh = Shape(w, h); longs = []; bowls = ((-46, 8), (8, -28), (48, 24))
    veils = ((0, 1, 98, 15, .3, -20), (0, -1, 42, 9, 2.0, 12), (1, 1, 80, 13, 1.2, 16), (1, -1, 94, 16, 4.0, 22), (2, -1, 112, 14, 2.6, -16), (2, 1, 38, 8, .7, 10),
             (0, 1, 64, -12, 3.5, 30), (1, -1, 52, -10, .9, -12), (2, -1, 66, 10, 5.0, 26))
    for j, (b, to, long, bend, ph, lift) in enumerate(veils):
        bx, by = bowls[b]; n = 30; line = [(w / 2 + bx + to * long * i / n, h / 2 + by - 3 + (bend * (math.sin(i / n * TAU * .85 + ph) - math.sin(ph)) + lift * i / n) * FLAT) for i in range(n + 1)]
        sh.strand(line, (.8, 3.5, 7.5, 12, 15, 16, 13, 7), j, 0, 1, 3); longs.append(long * 1.1)
    return sh, longs, [(w // 2 + x, h // 2 + y) for x, y in bowls]


def bowl(p, size, bx, by, lit, flow):
    """A small bronze bowl with three incense sticks, their tips glow."""
    for y in range(-3, 4):
        for x in range(-6, 6):
            q = ((x + .5) / 6) ** 2 + ((y + 1) / 2.4) ** 2
            if y < 0 and q < 1: put(p, size, bx + x, by + y, WIND[0] if q > .55 else SMOKE[0], True)
            elif y >= 0 and abs(x + .5) < 5.6 - y * 1.4: put(p, size, bx + x, by + y, WIND[0] if abs(x + .5) > 4.4 - y * 1.4 or y == 3 else WIND[2] if x < -1 else WIND[1], True)
    for j, (x, lean, tall) in enumerate(((-2, -1, 7), (0, 0, 9), (2, 1, 6))):
        for s in range(tall): put(p, size, bx + x + round(lean * s / 4), by - 2 - s, (96, 54, 22, 255), True)
        if lit: tx, ty = bx + x + round(lean * tall / 4), by - 2 - tall; put(p, size, tx, ty, WHITE if (flow + j) % 3 == 0 else WIND[3], True); put(p, size, tx, ty + 1, (255, 150, 40, 255), True)


def incense_web(frame, size=(200, 144), seed=6):
    """Violet incense smoke lies over the ground in wide thin veils that leave three bronze bowls, widen, thin out and tear, a few
    fine bright lines in them."""
    w, h = size; grown, beat, faded = stage(frame, 4, 4); sh, longs, bowls = incense_parts(size, seed); im, p = blank(w, h); flow = beat if beat is not None else frame
    for i in range(w * h):
        g = sh.g[i]
        if g < 0: continue
        u = sh.u[i]; r = max(sh.r[i], 1.5); along = u * longs[g]; v = sh.v[i]
        if u > grown * 1.02: continue
        tear = loopy(along / 15 - flow / 4, v / 4.5 + g * 7, seed + g, 4 if beat is not None else 0)
        val = (-sh.d[i] / r) * (1.3 - .4 * u) - tear * (.2 + .7 * u) - faded * .2 - max(0, u - grown + .12) * 4
        if val < .05 or (u > .22 and loopy(along / 9 - flow / 4, v / 3 + g * 3, seed + 50 + g, 4 if beat is not None else 0) > .9 - .28 * u - faded * .1): continue
        tone = veil(SMOKE[1], 110) if val < .4 or faded == 2 else veil(SMOKE[2], 170)
        wave = v + 2.0 * math.sin(along / 9 + g * 2)
        if val > .16 and not faded and any(abs(wave - off * r) < .62 for off in (-.42, .08, .5)) and loopy(along / 8 - flow / 2, round(wave / r * 4) + g * 9, seed + 30, 2 if beat is not None else 0) > .42: tone = SMOKE[4] if val > .3 else veil(SMOKE[4], 170)
        p[i % w, i // w] = tone
    im = tidy(tidy(im, 4), 3); p = im.load()
    if faded < 2:
        for j, (x, y) in enumerate(bowls):
            if grown > .3: bowl(p, size, x, y, not faded, flow + j)
    return im


# FIGHTING + POISON: the scorpion fist ----------------------------------------------------------------------------------------------
TAIL = {"back": (-108, -114, -104, -80, -46, -12, 22, 62), "wind": (-118, -126, -118, -94, -60, -24, 8, 44), "strike": (-97, -88, -64, -24, 22, 62, 78, 96)}
def tail_pose(frame):
    """The angles of six segments, of the bulb and of the sting, and how deep the tail is still in the ground."""
    def mix(a, b, t): return tuple(lerp(x, y, t) for x, y in zip(TAIL[a], TAIL[b]))
    return ((TAIL["back"], 54), (TAIL["back"], 26), (TAIL["back"], 0), (TAIL["wind"], 0), (TAIL["strike"], 0), (TAIL["strike"], 0), (mix("strike", "back", .3), 0),
            (mix("strike", "back", .8), 6), (TAIL["back"], 28), (TAIL["back"], 52), (TAIL["back"], 74))[frame]


def scorpion_tail(frame, k=1.0, size=(84, 92)):
    """A segmented scorpion tail breaks out of the ground, bends back and stabs down to the right, venom at its sting."""
    w, h = round(size[0] * k), round(size[1] * k); angles, sunk = tail_pose(frame); ground = h - 2; sh = Shape(w, h); sz = (w, h)
    at = (31 * k, (97 + sunk) * k); radii = (9.4, 9.0, 8.4, 7.7, 6.9, 6.1)
    for j, a in enumerate(angles[:6]):                # barrels with a waist between them, a thorn on the back of each
        a = math.radians(a); c, s = math.cos(a), math.sin(a); r = radii[j] * k; mid = (at[0] + c * 7.5 * k, at[1] + s * 7.5 * k); to = (at[0] + c * 14 * k, at[1] + s * 14 * k)
        sh.limb(at, mid, r * .8, r * 1.04, j, 0, .5); sh.limb(mid, to, r * 1.04, r * .7, j, .5, 1)
        sh.limb((to[0] + s * r * .5 - c * 3 * k, to[1] - c * r * .5 - s * 3 * k), (to[0] + s * (r + 3.6 * k) - c * k, to[1] - c * (r + 3.6 * k) - s * k), 2.3 * k, .4, j, .6, .9); at = to
    a = math.radians(angles[6]); to = (at[0] + math.cos(a) * 9 * k, at[1] + math.sin(a) * 9 * k); sh.limb(at, to, 6.4 * k, 7.4 * k, 6, 0, 1); at = to
    a2 = math.radians(angles[7]); mid = (at[0] + math.cos(a) * 9 * k, at[1] + math.sin(a) * 9 * k); tip = (mid[0] + math.cos(a2) * 14 * k, mid[1] + math.sin(a2) * 14 * k)
    sh.strand([at, mid, ((mid[0] + tip[0]) / 2 + math.cos(a) * 1.5 * k, (mid[1] + tip[1]) / 2 + math.sin(a) * 1.5 * k), tip], (5.0 * k, 3.2 * k, 2.0 * k, .4), 7, 0, 1, 5)
    im, p = blank(w, h)
    for y in range(min(h, ground + 1)):
        for x in range(w):
            i = y * w + x; g = sh.g[i]
            if g < 0: continue
            e = sh.edge(i)
            if e: p[x, y] = ARMOUR[0]; continue
            lit = sh.light(i); u = sh.u[i]; r = sh.r[i] or 1; q = -sh.d[i] / r; v = sh.v[i] / r
            if g == 7: p[x, y] = VENOM[4 if q > .45 else 3] if u > .62 else VENOM[2 if q > .4 else 1] if u > .36 else ARMOUR[2 if lit > 0 else 1]; continue
            tone = 2 + (v > .1) + (v > .5 and q > .2) - (v < -.5) + (lit > .55) - (lit < -.6)
            if g < 6 and (u > .86 or u < .1): tone -= 1               # each plate ends in a darker rim
            elif g < 6 and .2 < v < .42 and .2 < u < .75: tone = 5     # the light on its back
            if g == 6 and q > .4 and loopy(x / (2.4 * k), y / (2.4 * k) + frame, 3) > .5: p[x, y] = VENOM[3 if q > .7 else 2]; continue        # the venom shows through the bulb
            p[x, y] = ARMOUR[max(1, min(5, tone))]
    rng = random.Random(3 + frame)
    if frame in (2, 3) and tip[1] < ground - 4: lump(p, sz, tip[0] + .5, tip[1] + (2 + frame) * k, 1.8 * max(k, .7), 1, (VENOM[0], VENOM[1], VENOM[2], VENOM[4]))
    if frame in (4, 5, 6):             # venom splashes where the sting hits
        for j in range(7):
            a = -TAU / 2 + (j + .5) * TAU / 14 + rng.uniform(-.1, .1); far = ((7, 14, 18)[frame - 4] + rng.uniform(0, 5)) * k
            lump(p, sz, tip[0] + math.cos(a) * far * 1.2, min(ground - 2, tip[1] - 2 * k + math.sin(a) * far * (1, 1, .6)[frame - 4]), rng.uniform(1.3, 2.6) * max(k, .7) * (1, 1, .8)[frame - 4], j, (VENOM[0], VENOM[1], VENOM[2], VENOM[4]))
    if frame < 3 or frame > 7:         # earth thrown up
        for j in range(8):
            a = -TAU / 4 + (j - 3.5) * .34 + rng.uniform(-.1, .1); far = ((10, 22, 31, 0, 0, 0, 0, 0, 12, 18, 14)[frame] + rng.uniform(0, 10)) * k
            clod(p, sz, 31 * k + math.cos(a) * far * 1.2, ground - 3 * k + math.sin(a) * far, rng.uniform(1.5, 3.0) * max(k, .6), j, False)
    for j in range(6):                 # the ragged foot
        r = (2.2 + 3.2 * noise(j, 33)) * max(k, .55); clod(p, sz, (31 + (j - 2.5) * 7.4 + noise(j, 31) * 5) * k, ground - r * .75, r, j + 40, False)
    return im


def venom_splash(frame, size=(48, 40), seed=4):
    """Venom splashes up in a few tongues with drops ahead of them, falls back into a puddle and seeps away."""
    w, h = size; im, p = blank(w, h); rng = random.Random(seed); t = (.5, 1.1, 1.8, 2.6, 3.3, 4.0)[frame]; blobs = []; ox, oy = w / 2, h - 9
    for j in range(7):
        vx = (j - 3) * 2.4 + rng.uniform(-.8, .8); vy = -rng.uniform(8, 14) * (1.1 - abs(j - 3) * .1); r = rng.uniform(1.6, 2.5)
        for s in (1.0, .8, .6, .4, .2) if frame < 4 else (1.0,):
            q = t * s; y = oy + vy * q + 3.1 * q * q
            if y < oy + 1 and (s == 1 or frame < 3): blobs.append((ox + vx * q * 1.5, y, r * (.5 + .5 * s) * (1 if frame < 3 else .85)))
    pool = (6, 11, 15, 16, 14, 10)[frame]
    for y in range(h):
        for x in range(w):
            v = sum(max(0, 1 - math.hypot(x + .5 - bx, y + .5 - by) / (r * 2.0)) ** 2 for bx, by, r in blobs) * 1.7
            q = ((x + .5 - ox) / pool) ** 2 + ((y + .5 - oy - 2) / (pool * .3)) ** 2
            if q < 1 and (frame < 4 or soft(x / 3, y / 2, seed) > (.3, .5)[frame - 4]): v = max(v, (1 - q) * .9 + .4)
            if v < .36: continue
            p[x, y] = (ARMOUR[1] if v < .5 else VENOM[1] if v < .7 else VENOM[2] if v < 1.05 else VENOM[3] if v < 1.5 else VENOM[4])
    return tidy(tidy(im, 3), 3)


@functools.lru_cache(None)
def dune_parts(size, seed):
    """Sand in ripples: how deep in the patch a pixel lies, where in its ripple (0 crest to 1 valley), the ripple, along it, how much venom."""
    w, h = size; rx = w / 2 - 3; out = []; c, s = math.cos(-.32), math.sin(-.32)
    for y in range(h):
        for x in range(w):
            dx, dy = x + .5 - w / 2, (y + .5 - h / 2) / FLAT; a = math.atan2(dy, dx); lx, ly = dx * c - dy * s, dx * s + dy * c
            wave = ly * .8 + 6.5 * math.sin(lx / 24 + 3.0 * soft(x / 46, y / 40, seed + 2)) + 22 * soft(x / 50, y / 28, seed)
            m = 1 - math.hypot(dx, dy) / (rx * (.72 + .28 * around(a, 6, seed)))
            out.append((m, frac(wave / 10.5), math.floor(wave / 10.5), lx, soft(x / 30, y / 14, seed + 5) + .25 * m))
    return out


def scorpion_web(frame, size=(208, 150), seed=7):
    """Violet desert sand with ripples of wind that fray at the rim, green venom runs in its valleys."""
    w, h = size; grown, beat, faded = stage(frame, 4, 4); parts = dune_parts(size, seed); im, p = blank(w, h)
    for i, (m, at, lane, lx, wet) in enumerate(parts):
        x, y = i % w, i // w
        if m <= .02 or 1 - m > grown * 1.04: continue
        if m < .2 and (at > .55 or noise(lane, 2) < .3 or m < .2 * noise(lane, int(lx / 30), 3)): continue        # the rim frays along the ripples
        venom = at > .62 and wet > .7 - .12 * (at > .74) and m > .12
        if faded and not venom and (at < .45 or soft(x / 5, y / 3, seed) > .8 - faded * .25): continue
        if venom:
            bead = beat is not None and frac(lx / 34 - beat / 4 + lane * .37) < .2
            tone = VENOM[4] if bead and at > .72 else VENOM[3] if bead or (at > .74 and wet > .84) else VENOM[2] if at > .7 else VENOM[1]
            if faded == 2: tone = veil(VENOM[1], 170)
        else:
            tone = DUNE[4] if at < .1 else DUNE[3] if at < .42 else DUNE[2] if at < .86 else DUNE[1]
            if .1 < at < .86 and noise(x // 2, y, 9) > .9: tone = DUNE[3] if at > .42 else DUNE[2]
            if grown < 1 and 1 - m > grown - .07: tone = DUNE[4]
            if faded: tone = veil(tone, 170 if faded == 1 else 110)
        p[x, y] = tone
    return outlined(tidy(tidy(im, 4), 4), DUNE[0] if not faded else veil(DUNE[0], 170 if faded == 1 else 110))


# FIGHTING + FLYING: the falcon fist --------------------------------------------------------------------------------------------------
def falcon_dive(frame, k=1.0, size=(100, 72)):
    """A golden falcon dives to the right with a fist at its breast: a broad swept wing of six feathers, a fan of a tail, a fierce
    head with hooked beak right above the fist, a few lines of wind around it."""
    w, h = round(size[0] * k), round(size[1] * k); sh = Shape(w, h); ph = frame * TAU / 4; flap = math.sin(ph); sz = (w, h)
    def at(x, y): return (x * k, y * k)
    def quill(root, angle, long, wide, group):
        a = math.radians(angle); mid = (root[0] + math.cos(a) * long * .55, root[1] + math.sin(a) * long * .55); tip = (root[0] + math.cos(a) * long, root[1] + math.sin(a) * long)
        sh.limb(at(*root), at(*mid), wide * .7 * k, wide * k, group, 0, .55); sh.limb(at(*mid), at(*tip), wide * k, wide * .42 * k, group, .55, 1)
    for j in range(3): quill((56 - 3 * j, 45 + 1.5 * j), 118 + j * 13 - flap * 4, 15 + 2 * j, 3.6, j)                    # the far wing, below
    for j in range(5): quill((44, 40.5), 146 + j * 9.5 + flap * 2.5 * (j - 2) / 2, 25 - abs(j - 2) * 1.5, 3.6, 4 + j)                     # the tail, a fan
    sh.limb(at(67, 33), at(42, 40), 9.2 * k, 5.4 * k, 9)                                                                                # the body
    shoulder, wrist = (60, 31), (37, 12.5 + flap * 2.5)
    for j in range(6):                 # the near wing: six feathers, the outer ones longer
        t = j / 5; quill((lerp(shoulder[0], wrist[0], .12 + .88 * t), lerp(shoulder[1], wrist[1], .12 + .88 * t)), lerp(164, 189, t) + flap * 4 * t, lerp(18, 30, t), 4.3, 10 + j)
    sh.strand([at(*shoulder), at(49, 19 + flap), at(wrist[0] - 1, wrist[1] - 1)], (5.4 * k, 4.4 * k, 3.0 * k), 16, 0, 1, 6)
    for pa, pb, ra, rb, q in placed(fist_parts(), at(72, 48), 0, .9 * k, 1, 17): sh.limb(pa, pb, ra, rb, q)
    sh.limb(at(72, 25.5), at(75.5, 26), 8.4 * k, 8.0 * k, 23)
    sh.strand([at(80, 24.5), at(87, 25.5), at(90, 30), at(88, 35.5)], (4.2 * k, 3.5 * k, 2.4 * k, .5), 24, 0, 1, 6)
    im, p = blank(w, h); F = FALCON; dark = (52, 24, 4, 255)
    for y in range(h):
        for x in range(w):
            i = y * w + x; g = sh.g[i]
            if g < 0: continue
            if sh.edge(i): p[x, y] = F[0]; continue
            lit = sh.light(i); u = sh.u[i]; v = sh.v[i]; X, Y = x / k, y / k
            if g < 9 or 10 <= g < 16:                      # a feather: its shaft, a dark bar, a cream tip
                dim = g < 4; tone = 4 if u > .84 else 1 if .64 < u < .74 else 4 if abs(v) < .6 * k and u > .1 else 3 if v > 0 else 2
                p[x, y] = F[max(1, tone - dim - (dim and tone == 4))]
            elif g == 9: p[x, y] = F[4] if Y > 37 + (67 - X) * .16 and lit > -.6 else F[1] if lit < -.5 else F[3] if lit > .3 else F[2]
            elif g == 16: p[x, y] = F[1] if noise(int(u * 9), int(v / (2.2 * k) + 9), 4) > .62 or lit < -.5 else F[3] if lit > .3 else F[2]
            elif g < 23: p[x, y] = F[5] if lit > .4 else F[4] if lit > -.35 else F[3]
            elif g == 23: p[x, y] = dark if 76 < X < 79.5 and 27 < Y < 33.5 - (X - 76) * .6 else (F[2] if lit > -.2 else F[1]) if Y < 22.5 - (X - 72) * .12 else F[5] if lit > 0 else F[4]
            else: p[x, y] = (F[3] if lit > -.3 else F[2]) if u < .4 else dark if lit < .35 else F[1]
    ex, ey = round(76.5 * k), round(23.5 * k)          # the eye under a slanted brow
    if k > .7:
        for i, j, c in ((0, 0, dark), (1, 0, dark), (2, 0, dark), (0, 1, dark), (1, 1, WHITE), (2, 1, dark), (0, 2, F[2]), (1, 2, dark), (2, 2, F[2]), (-2, -2, dark), (-1, -2, dark), (0, -1, dark), (1, -1, dark), (2, -1, dark), (3, 0, dark), (3, -1, dark), (-1, -1, F[1]), (4, 0, dark)):
            put(p, sz, ex + i, ey + j, c, True)
    else: put(p, sz, ex, ey, dark, True); put(p, sz, ex + 1, ey, dark, True)
    for j, (x0, y0, long) in enumerate(((40, 63, 26), (6, 50, 20), (66, 6, 24), (2, 24, 15), (24, 69, 22))):          # lines of wind
        if k < .7: break
        x0 -= (frame * 7 + j * 11) % 28 - 8
        for s in range(long):
            t = s / (long - 1); x = x0 + s
            put(p, sz, x, y0, WHITE if .25 < t < .8 else AIR[1]); put(p, sz, x, y0 + 1, AIR[0] if .12 < t < .9 else NONE)
            if .4 < t < .7: put(p, sz, x, y0 - 1, AIR[1])
    return tidy(im, 3)


def falcon_burst(frame, size=(60, 56), seed=3):
    """Where it lands: a few torn crescents of wind open, golden feathers tumble away."""
    w, h = size; im, p = blank(w, h); far = (5, 11, 16, 20, 23, 25, 26)[frame]; thick = (3.4, 3.4, 3.0, 2.6, 2.2, 1.8, 1.4)[frame]; rng = random.Random(seed)
    arcs = [(j * TAU / 3 + rng.uniform(-.5, .5), (1.0, .62, .84)[j], rng.uniform(.6, .95), rng.uniform(-4, 4), rng.uniform(-3, 3)) for j in range(3)]
    for y in range(h):
        for x in range(w):
            v = -1.0
            for j, (a0, scale, span, ox, oy) in enumerate(arcs):
                dx, dy = x + .5 - w / 2 - ox, y + .5 - h / 2 - oy; rr = math.hypot(dx, dy); off = (math.atan2(dy, dx) - a0 - frame * .16 * (j % 2 * 2 - 1) + math.pi) % TAU - math.pi
                if abs(off) > span: continue
                v = max(v, 1 - abs(rr - far * scale) / (thick * (1 - (off / span) ** 2) ** .7 + .01) - .3 * loopy(x / 3, y / 3, seed + j))
            if frame < 2: v = max(v, 1 - math.hypot(x + .5 - w / 2, y + .5 - h / 2) / (6 - frame * 2))
            if v > 0: p[x, y] = WIND[1] if v < .25 else (WIND[3] if frame < 5 else veil(WIND[3], 170)) if v < .55 else WIND[5]
    im = tidy(tidy(im, 3), 3); p = im.load()
    for j in range(2 if frame in (1, 6) else 4):
        a = j * TAU / 4 + .5 + rng.uniform(-.4, .4); r = far * rng.uniform(.7, 1.1) - 1
        if frame: feather(p, size, w / 2 + math.cos(a) * r, h / 2 + math.sin(a) * r * .9 + frame * frame * .12, a + frame * (.45 + .15 * j), 7.0 if frame < 5 else 5.6, (WIND[0], WIND[3], WIND[5], WIND[1]))
    return im


@functools.lru_cache(None)
def sweep_parts(size, seed):
    """A meadow combed in a spiral: how deep in the patch a pixel lies, its row of blades (the rows wind outwards, twenty to a turn),
    how far along the row, how far from the middle, the angle."""
    w, h = size; out = []; rx = w / 2 - 5; pitch = 1.7 * 20 / TAU
    for y in range(h):
        for x in range(w):
            dx, dy = x + .5 - w / 2, (y + .5 - h / 2) / FLAT; r = math.hypot(dx, dy); a = math.atan2(dy, dx)
            out.append((1 - r / (rx * (.86 + .14 * around(a, 7, seed))), math.floor((r - pitch * a) / 1.7), (r + 6) * a, r, a))
    return out


def updraft_web(frame, size=(200, 144), seed=5):
    """One round patch of meadow grass that the wind has combed flat in a spiral: short blades in three greens that follow the flow,
    a lighter band wanders outwards through it. A few feathers whirl above."""
    w, h = size; grown, beat, faded = stage(frame, 4, 4); parts = sweep_parts(size, seed); im, p = blank(w, h)
    for i, (m, row, along, r, a) in enumerate(parts):
        if m <= 0 or 1 - m > grown * 1.03: continue
        at = (along + noise(row % 20, 3) * 30) / 10; cell = math.floor(at); f = at - cell; shade = noise(cell, row, 9)
        if m < .03 + .24 * noise(cell, row, 5) + faded * .12: continue              # blades stand out at the rim
        x, y = i % w, i // w
        if faded and soft(x / 6, y / 4, seed) > .82 - faded * .2: continue
        lane = noise(row % 20 // 3, 7); gust = beat is not None and frac(r / 56 - a / TAU - beat / 4) < .2
        tone = 1 if f < .17 else 4 if f > .85 and shade > .3 else 2 if shade < .34 else 3 if shade < .8 else 4
        if lane < .3 and tone > 1: tone -= 1
        if gust: tone = min(5, tone + 1 + (tone > 2 and shade > .5))
        if grown < 1 and 1 - m > grown - .03: tone = 5
        p[x, y] = veil(GRASS[tone], 170) if faded == 2 else GRASS[tone]
    im = outlined(tidy(tidy(im, 4), 3), GRASS[0] if faded < 2 else veil(GRASS[0], 170)); p = im.load()
    if faded: return im
    turn = (beat if beat is not None else frame) * TAU / 16        # after four pictures every feather is where the next one was
    for j in range(4):
        a = j * TAU / 4 + turn; r = (.56 + .14 * math.sin(a * 2 + 1)) * grown; x = w / 2 + math.cos(a) * r * w * .44; y = h / 2 + math.sin(a) * r * h * .5 - 8 - 4 * math.sin(a * 3)
        feather(p, size, x, y, a * 2 + 1.2, 6.6, (FALCON[0], FALCON[3], FALCON[4], FALCON[1]))
    return im


def pictures():
    """name: (cells, directions, pictures per second, loops, varied)"""
    return {
        "glacier_fist": ([glacier_fist(i) for i in range(12)], 1, 12), "glacier_web": ([glacier_web(i) for i in range(10)], 1, 9),
        "spirit_monk": ([spirit_monk(i) for i in range(12)], 1, 9), "spirit_fist": ([spirit_fist(i) for i in range(6)], 1, 12, True),
        "spirit_hit": ([spirit_hit(i) for i in range(6)], 1, 15), "incense_web": ([incense_web(i) for i in range(10)], 1, 9),
        "scorpion_tail": ([scorpion_tail(i) for i in range(11)], 1, 13), "venom_splash": ([venom_splash(i) for i in range(6)], 1, 14),
        "scorpion_web": ([scorpion_web(i) for i in range(10)], 1, 10),
        "falcon_dive": ([falcon_dive(i) for i in range(4)], 1, 13, True), "falcon_burst": ([falcon_burst(i) for i in range(7)], 1, 16),
        "updraft_web": ([updraft_web(i) for i in range(10)], 1, 11),
    }


def icons():
    """For cards and lists, at most 48 pixels wide and high."""
    return {"FIGHTING+ICE": cropped(glacier_fist(5, .48)), "FIGHTING+GHOST": cropped(spirit_monk(5, .42)),
            "FIGHTING+POISON": cropped(scorpion_tail(4, .52)), "FIGHTING+FLYING": cropped(falcon_dive(1, .5))}
