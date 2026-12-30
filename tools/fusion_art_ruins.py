"""More pictures of fused attacks for fusion_art.py: the tombstone, the angel flight, the dust devil and the thunder wedge.

All of them are drawn by this file, nothing comes from the games. The stone and the wedge are bodies that every pixel asks for its
face, with moss and veins from noise. The ghost light is a field that rises and tears. Wings and feathers are blades laid in rows
along an arm that bends. The whirlwind is a funnel wrapped in bands, the ones in front over the ones behind. The grounds: turned
earth with roots and fog in bands, two arms of light with feathers, sand combed into one spiral, a split with crawling current."""
import functools, math, pathlib, random, sys
from PIL import Image

sys.dont_write_bytecode = True
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from fusion_art import lerp, noise, outlined, ramp, smooth
from fusion_art_tree import Field, put, tidy
from fusion_art_spirits import soft, stroke, veil
from fusion_art_wilds import bare, blank, clamp, cropped, frac, lobed, paint, pebble, scatter, shore, stage, wrap

TAU = math.tau
NONE = (0, 0, 0, 0)
WHITE = (255, 255, 255, 255)
FLAT = .72           # the ground is seen from above at an angle: this much as high as wide
# From the line around it to the light.
STONE = ramp("1a1826 3a3a50 5c6078 868ca0 b4bcc8 e0e8ec")
MOSS = ramp("143420 2c6430 58983c 98c85c")
EARTH = ramp("1c1018 34202a 54363a 7a5648 a88460")
GHOST = ramp("064050 0c7c90 20c0c8 78f0e4 d4fff4 ffffff")
PALE = ramp("3a2a22 8a6e54 c8b08c ece0c0")
WILT = ((124, 132, 60, 255), (184, 178, 92, 255), (176, 96, 136, 255), (240, 168, 188, 255), (96, 56, 40, 255))          # stem, stem in the light, petal, petal in the light, heart
WING = ramp("983860 e07c9c f8b4b8 ffdc98 fff4d8 ffffff")
GOLD = ramp("8a5010 d89020 ffc840 ffe890 fffbe0")
SAND = ramp("482808 80501c b88434 dcb058 f4d890 fff6d4")
BUSH = ramp("2c1c0c 6a4a20 a07c38")
SLATE = ramp("0a0c1a 1a1e34 303854 4c5880 7c8cb4 b0c0dc")
VOLT = ramp("1440b4 2c80f0 ffd838 fff49c ffffff")
SCORCH = ((16, 12, 20, 255), (36, 28, 40, 255), (64, 52, 60, 255))


def spark(p, size, x, y, big, tones):
    """A point of light, the larger ones with four rays. tones: heart, rays."""
    x, y = int(x), int(y)
    for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1)) if big else (): put(p, size, x + i, y + j, tones[1], True)
    put(p, size, x, y, tones[0], True)


def over(im, top, at=(0, 0)): im.alpha_composite(top, at); return im


# Tombstone ------------------------------------------------------------------------------------------------------------------------
def slab(u, hh):
    """Is this place part of the gravestone? u from its middle, hh above the ground. A round top whose right shoulder is broken off."""
    if hh < 0 or abs(u) > 12.5: return False
    if hh > 31 and (u / 12.5) ** 2 + ((hh - 31) / 10.5) ** 2 > 1: return False
    return not (u > -2 and hh > 41 - (u + 2) * 1.12 + (noise(int(u / 2.6), 3) - .5) * 3.6)


def mark(u, hh):
    """What is cut into it: a flame over a bowl, no letters."""
    v = hh - 19
    if v > 0 and v < 9.5 and abs(u + .6 * math.sin(v / 2.2)) < 3.3 * (1 - v / 9.5) ** .8: return True
    if v <= 0 and u * u + v * v < 3.3 ** 2: return True
    return 11.5 < hh < 13.6 and abs(u) < 5.2 and (abs(u) > 3 or hh < 12.6)


def stone_tone(u, hh, glow):
    """The tone of a place on the stone: 0-5 of STONE, 10-13 moss, 20-22 light of the ghost."""
    left = not slab(u - 1.5, hh) or not slab(u - 1.1, hh + 1.5); right = not slab(u + 1.6, hh); top = not slab(u, hh + 1.3)
    n = soft(u / 3.1 + 7, hh / 2.6, 4); big = soft(u / 7 + 2, hh / 8, 9)
    chip = u > -2 and not slab(u, hh + 2.2) and not slab(u + 2.2, hh)
    t = 3 if n > .3 or big > .55 else 2
    if n > .82 and big > .45: t = 4
    panel = abs(u) < 8 and 8 < hh < 30 or (30 <= hh and (u / 8) ** 2 + ((hh - 30) / 6) ** 2 < 1)
    inner = abs(u) < 6.6 and 9.4 < hh < 30 or (30 <= hh and (u / 6.6) ** 2 + ((hh - 30) / 4.6) ** 2 < 1)
    if panel and not inner: t = 1 if u < -6 or hh > 30 and u < 3 else 4          # the groove round the field
    if inner and mark(u, hh): t = 21 if glow > .5 and mark(u - .9, hh) and mark(u + .9, hh) else 20 if glow > .5 else 22 if glow > .2 else 1
    elif inner and mark(u - 1, hh + 1) and not glow: t = 4
    cy = 15.5 + (u + 12.5) * .42 + 1.6 * math.sin(u * 1.3)          # a crack that climbs from the left edge
    if u < 1.5 and abs(hh - cy) < .62 and not (inner and mark(u, hh)): t = 0 if u < -4 else 1
    if left or top: t = max(t, 4) if not glow > .5 else 22
    if left and top: t = 5 if glow <= .5 else 21
    if right and not chip: t = 1
    if chip: t = 5 if n > .3 else 4          # the fresh break
    m = soft(u / 4.2 + 30, hh / 3.4, 12)
    grown = (u < -1.5 and not slab(u, hh + 2.2 + 3.4 * m) and m > .3) or (hh < 1.5 + 6.5 * m and m > .36) or (u > 4 and hh < 13 and m > .62) or (u < -8.5 and 17 < hh < 27 and m > .5)
    if grown and not chip: t = 13 if m > .68 else 12 if m > .45 else 11
    return t


def ghost_tone(u, hh, frame, strong):
    """The light behind the stone: it rises in tongues and tears. 0 nothing, 1 dark edge ... 5 white."""
    if strong <= 0 or hh < -1: return 0
    e = abs(u) / (15.5 + 4 * strong); v = (hh - 22) / (30 + 16 * strong) if hh > 22 else (hh - 22) / 26
    body = 1 - math.hypot(e, v) ** 1.5
    tongue = soft(u / 4.6 + 3, hh / 9.5 - frame * .9, 6) - .5; fine = soft(u / 2.3, hh / 4 - frame * 1.6, 8) - .5
    lift = clamp((hh - 14) / 34)
    i = body * (.62 + .5 * strong) + tongue * (.4 + .95 * lift) + fine * .22 * lift - .1 * (1 - strong)
    if hh < 6: i -= (6 - hh) * .05
    return 0 if i < .12 else 1 if i < .2 else 2 if i < .38 else 3 if i < .6 else 4 if i < .84 else 5


def tombstone(frame, k=1.0):
    """An old mossy gravestone breaks out of the ground (0-2, hit in 3), a ghost light flares behind it (4-8), it sinks (9-11)."""
    w, h = round(52 * k), round(64 * k); size = (w, h); cx = w / 2; ground = h - 2 * k; thin = max(k, .75)
    sunk = (33, 19, 7, -1.5, 0, 0, 0, 0, 0, 9, 22, 37)[frame]; lean = (-.09, .08, -.05, .04, .03, .03, .03, .03, .03, .06, .1, .15)[frame]
    strong = (0, 0, 0, .3, .72, 1, .86, 1, .8, .55, .3, 0)[frame]; glow = (0, 0, 0, .3, 1, 1, 1, 1, 1, .3, 0, 0)[frame]
    back, q = blank(w, h); G = GHOST; tones = (None, veil(G[0], 170), G[1], G[2], G[3], G[4])
    for y in range(h if strong else 0):
        for x in range(w):
            hh = (ground - y - .5) / k; u = (x + .5 - cx) / k - hh * .03 - 1.2
            t = ghost_tone(u, hh + sunk * .4, frame, strong)
            if t: q[x, y] = tones[t]
    if strong: back = outlined(tidy(back, 4), G[0]); q = back.load()
    for j in range(7 if strong > .5 else 0):          # sparks that rise out of it
        a = noise(j, 31); yy = frac(noise(j, 32) + frame * .13) ; x, y = cx + (a - .5) * 40 * k + math.sin(frame + j) * 2, ground - (30 + yy * 30) * k
        if 2 < x < w - 3 and 2 < y < h - 3 and not q[int(x), int(y)][3] and not q[int(x), int(y) + 2][3] and not q[int(x), int(y) - 2][3]: spark(q, size, x, y, j % 2 == 0 and k > .8, (WHITE, G[3])); put(q, size, int(x), int(y) + 1 + (j % 2), G[1], True)
    im, p = blank(w, h)
    for y in range(h):
        for x in range(w):
            hh = (ground - y - .5) / k + sunk; hs = hh - sunk
            if hs < 0: continue
            u = (x + .5 - cx) / k - hh * lean + sunk * lean
            side = slab(u - 2.6, hh + .9)          # how thick it is shows on the right
            if slab(u, hh):
                t = stone_tone(u, hh, glow)
                p[x, y] = STONE[t] if t < 10 else MOSS[t - 10] if t < 20 else (G[3], G[5], G[1])[t - 20]
            elif side: p[x, y] = STONE[1] if not slab(u - 2.6, hh + 2.2) and noise(x, 3) > .25 else STONE[0] if soft(u, hh / 3, 5) < .3 else STONE[2] if not slab(u - 1.2, hh + .4) else STONE[1]
    im = outlined(im, STONE[0]); p = im.load()
    for x in range(w):          # the earth it stands in, heaped and ragged
        u = (x + .5 - cx) / k; e = 1 - abs(u - 1) / (19 - abs(sunk) * .12)
        if e <= 0: continue
        high = (2.2 + 4.2 * soft(u / 2.6 + 4, frame // 9, 3)) * min(1, e * 2.2) * thin
        if noise(x // 2, 17) < .22 and e < .5: continue
        for j in range(int(high + .5)):
            y = h - 1 - j
            if y < 0: break
            n = noise(x // 2, j // 2, 5)
            p[x, y] = EARTH[0] if j >= int(high + .5) - 1 and noise(x, 7) < .5 else MOSS[1] if j >= int(high + .5) - 1 and noise(x // 3, 9) < .35 else EARTH[3] if n > .72 else EARTH[2] if n > .3 else EARTH[1]
    if frame < 5 or frame > 8:          # clods fly as it breaks out, and as it sinks
        n = frame if frame < 5 else frame - 8
        for j in range(8 if frame < 4 else 4):
            a = math.radians(-164 + j * 21 + 8 * noise(j, 2)); far = ((9, 17, 24, 29, 31)[n] if frame < 5 else (0, 7, 12, 15)[n]) * (.55 + .6 * noise(j, 4))
            x = cx + math.cos(a) * far * 1.05 * k; y = ground - (1 + -math.sin(a) * far * ((1.5, 1.35, 1.05, .6, .1)[n] if frame < 5 else .7)) * k
            if 3 < x < w - 4 and 3 < y < h - 3: pebble(p, size, x, y, (2.2 if j % 3 == 0 else 1.4) * thin, (EARTH[0], EARTH[2], EARTH[3], EARTH[4]), j)
    return over(back, im)


def grave_light(frame, k=1.0):
    """A small ghost light that flickers."""
    w, h = round(18 * k), round(22 * k); im, p = blank(w, h); G = GHOST
    for y in range(h):
        for x in range(w):
            v = (15 * k - y - .5) / k; u = (x + .5 - w / 2) / k
            if v < 0: wide = 4.7 * math.sqrt(max(0, 1 - (v / 4.7) ** 2))
            else: wide = 4.7 * max(0, 1 - v / (12.5 + (frame % 2))) ** 1.25; u -= math.sin(v / 3.4 + TAU * frame / 4) * v / 5.5
            if wide <= 0 or abs(u) >= wide: continue
            e = abs(u) / wide; core = math.hypot(u, (v - .5) / 1.5)
            p[x, y] = WHITE if core < 1.9 else G[4] if core < 3.1 and e < .7 else G[3] if e < .66 else G[2]
    im = outlined(im, G[1]); p = im.load(); a = TAU * frame / 4
    for j in range(2): x, y = w / 2 + math.cos(a + j * 2.6) * 6.4 * k, (15 - 9 * frac(frame / 4 + j * .5)) * k - 2; spark(p, (w, h), min(w - 2, max(1, x)), max(1, y), False, (G[4], G[2]))
    return outlined(im, G[0])


@functools.lru_cache(None)
def tomb_parts(size, radius, seed):
    """What does not move: the turned earth, and the roots and withered flowers that lie in it."""
    w, h = size; mx, my = w / 2, h / 2; rng = random.Random(seed); base = shore(w, h, radius, seed, .42); f = Field(w, h)
    for j, (sx, sy) in enumerate(scatter(rng, 9, radius, seed, 34, .7, .42, .12)):          # roots that wind round the middle, never out of it like rays
        a = math.atan2(sy, sx) + (1 if j % 2 else -1) * rng.uniform(1.0, 1.9); x, y = sx, sy; pts = [(x, y)]; n = rng.randint(9, 14)
        for s in range(n):
            a += (soft(x / 26 + j, y / 26, seed + 3) - .5) * 1.5 + rng.uniform(-.3, .3); x += math.cos(a) * 5; y += math.sin(a) * 5; pts.append((x, y))
            if s in (3, 7) and rng.random() < .8:
                b = a + rng.choice((-1, 1)) * rng.uniform(.6, 1.1); bx, by = x, y; twig = [(bx, by)]
                for _ in range(rng.randint(3, 5)): b += rng.uniform(-.35, .35); bx += math.cos(b) * 4; by += math.sin(b) * 4; twig.append((bx, by))
                stroke(f, [(mx + q[0], my + q[1] * FLAT) for q in twig], [1.0, .7, .42], j % 3, 0, 5)
        stroke(f, [(mx + q[0], my + q[1] * FLAT) for q in pts], [1.9, 1.5, 1.0, .42], j % 3 + .5, 0, 5)
    deco, p = blank(w, h); paint(p, f, {0: (PALE[1], PALE[2], PALE[3])}); deco = outlined(deco, PALE[0]); p = deco.load()
    for j, (sx, sy) in enumerate(scatter(rng, 9, radius, seed + 1, 38, .78, .42, .2)):          # withered flowers: a bent stem, a hanging head, a petal beside it
        x, y = int(mx + sx), int(my + sy * FLAT); side = 1 if j % 2 else -1; high = 5 + j % 3
        if not (10 < x < w - 10 and 12 < y < h - 6): continue
        for s in range(high): put(p, size, x + side * (s * s // 9), y - s, WILT[1] if s % 3 == 1 else WILT[0], True)
        hx, hy = x + side * (high * high // 9 + 2), y - high + 1
        for i, jj, c in ((0, 0, 3), (1, 0, 3), (2, 0, 2), (-1, 1, 3), (0, 1, 4), (1, 1, 2), (2, 1, 2), (3, 1, 2), (0, 2, 2), (1, 2, 4), (2, 2, 2), (1, 3, 2), (0, -1, 3), (1, -1, 3)): put(p, size, hx + i * side, hy + jj, WILT[c], True)
        for i, jj in ((-3, 1), (-4, 1), (-4, 2), (5, 4), (6, 4)): put(p, size, x + i * side, y + jj, WILT[3] if i % 2 else WILT[2], True)
        put(p, size, x - side * 2, y - 2, WILT[0], True); put(p, size, x - side * 3, y - 3, WILT[1], True); put(p, size, x - side * 4, y - 3, WILT[1], True)
    cells = []
    for i, cell in enumerate(base):
        if not cell: cells.append(None); continue
        u, dx, dy = cell; x, y = i % w, i // w
        cells.append((u, soft(x / 9, y / 6.5, seed + 2), soft(x / 17 + 4, y / 12, seed + 3), (dy * .95 + dx * .2) / 44 + (soft(x / 40 + 9, y / 28, seed + 4) - .5) * 1.5, soft(x / 24, y / 8, seed + 6), soft((x - 1.6) / 9, (y - 1.6) / 6.5, seed + 2)))
    return cells, deco


def tomb_web(frame, size=(208, 150), radius=101, seed=31):
    """Grave earth, turned and dark, with pale roots and withered flowers in it. Cyan fog flows over it in bands. 0-4 it spreads
    from the middle, 5-7 the fog drifts (loop), 8-9 the fog goes and the earth pales."""
    grown, beat, fade = stage(frame, 5, 3); w, h = size; cells, deco = tomb_parts(size, radius, seed); im, p = blank(w, h); d = deco.load(); E, G = EARTH, GHOST
    ph = (beat if beat is not None else frame * .8) / 3; reach = grown ** .8 if grown < 1 else 9
    for i, cell in enumerate(cells):
        if not cell: continue
        u, fine, hole, lines, fog, shade = cell; x, y = i % w, i // w; c = None
        open_ = .64 + (1 - u) * .62 - fade * .14; lim = min(1, reach)
        if u <= lim and hole < open_:
            edge = min(lim - u, (open_ - hole) * 1.05)
            if edge < .035: c = E[0] if fade < 2 else veil(E[0], 170)
            elif fade == 2: c = veil(E[1], 110) if fine > .4 else None
            elif d[x, y][3] and not (fade and d[x, y] in (PALE[3],)): c = d[x, y] if not fade else PALE[1] if d[x, y] in (PALE[2], PALE[3]) else d[x, y]
            elif fine > .56: c = (E[3] if shade < .56 and not fade else E[2])          # clods, lit on their upper left
            elif fine < .17: c = E[0] if not fade else veil(E[0], 170)
            else: c = veil(E[1], 170) if fine < .34 or fade else E[1]
            if grown < 1 and u > reach - .07 and fine > .42: c = E[3] if fine > .6 else E[2]          # the front that breaks the ground open
        if fade == 0 and u <= min(1.06, reach + .04):          # fog, lighter in the middle of each band
            band = frac(lines - ph); thick = fog - .34 - max(0, u - .55) * .6 - (.25 if grown < 1 else 0) * (1 - grown)
            if thick > 0 and band < .4 and not (c and d[x, y][3] and (x + y) % 2):
                m = min(band, .4 - band) / .2 * min(1, thick * 6)
                c = veil(G[4], 170) if m > .62 else veil(G[3], 150) if m > .3 else veil(G[1], 170)
        elif fade == 1 and u <= 1 and frac(lines - ph) < .2 and fog > .56: c = veil(G[1], 110)
        if c: p[x, y] = c
    return tidy(im, 2 if fade == 2 else 3)


# Angel flight ---------------------------------------------------------------------------------------------------------------------
FLIGHT = (WING[1], WING[4], WHITE, WING[3], WING[2])          # shade, body, light, further out, tip
COVERT = (WING[3], WHITE, WHITE, WING[4], WING[3])
DOWN = (WING[4], WHITE, WHITE, WHITE, WING[4])


def feather(p, size, bx, by, angle, long, half, tones, k=1.0, cut=0.0):
    """A feather as a blade from its quill at (bx, by): a light spine, a shaded lower edge, a tip of another colour. `cut`: this
    much of its beginning is left out."""
    ca, sa = math.cos(angle), math.sin(angle); far = long + 1
    for y in range(max(0, int(by - far)), min(size[1], int(by + far) + 2)):
        for x in range(max(0, int(bx - far)), min(size[0], int(bx + far) + 2)):
            dx, dy = x + .5 - bx, y + .5 - by; s = dx * ca + dy * sa
            if s < long * cut or s > long: continue
            q = s / long; e = -dx * sa + dy * ca; wide = half * min(1, q * 4 + .3) * (1 - max(0, (q - .66) / .34) ** 2.4) ** .5
            if abs(e) >= wide: continue
            t = 4 if q > .8 else 3 if q > .52 + .08 * math.sin(bx + by) else 1
            if abs(e) < .55 * max(k, .7) and q < .86: t = 2
            elif e > wide - 1.05 * max(k, .6) and wide > 1.3 * k: t = 0 if q < .8 else 4
            elif e < -wide + 1.0 and q < .52: t = 2
            p[x, y] = tones[t]


def arm(fold, beat):
    """The bones of the right wing from the shoulder to the finger, in places from the middle of the cell."""
    a1 = lerp(-84, -62 + 13 * beat, fold); a2 = lerp(64, -33 + 22 * beat, fold); a3 = lerp(112, 6 + 30 * beat, fold)
    x, y = 13, 7 - 2 * beat; pts = [(x, y)]
    for a, far in ((a1, 21), (a2, 22), (a3, 13)): x += math.cos(math.radians(a)) * far * (.6 + .4 * fold); y += math.sin(math.radians(a)) * far * (.6 + .4 * fold); pts.append((x, y))
    return pts, a3


def along_arm(pts, t):
    q = t * (len(pts) - 1); i = min(int(q), len(pts) - 2); u = q - i
    return lerp(pts[i][0], pts[i + 1][0], u), lerp(pts[i][1], pts[i + 1][1], u)


def wing(frame, k):
    """The right wing: flight feathers in a fan, two rows of shorter ones over their quills, down along the arm."""
    w, h = round(140 * k), round(96 * k); size = (w, h); im, p = blank(w, h); cx, cy = w / 2, h / 2
    fold = (.2, .52, .84, 1)[frame] if frame < 4 else 1; beat = math.sin(TAU * (frame - 4) / 6) if 4 <= frame < 10 else (-.3, 0, 0, 0, 0, 0, 0, 0, 0, 0, .3, .6)[frame]
    gone = (0, .38, 1)[max(0, frame - 9)]; bones, a3 = arm(fold, beat); bones = [bones[0], along_arm(bones, .17), *bones[1:]]; n = 15
    line = smooth(bones, 8); count = len(line) - 1
    def place(t): q = t * count; i = min(int(q), count - 1); u = q - i; return lerp(line[i][0], line[i + 1][0], u), lerp(line[i][1], line[i + 1][1], u)
    def turn(t): return math.radians(lerp(lerp(84, 92, fold) + 5 * beat, a3 - 4, t ** 1.15))
    def fit(x, y, a, long):
        ca, sa = math.cos(a), math.sin(a)
        if ca > .05: long = min(long, (66 - x) / ca)
        if ca < -.05: long = min(long, (x - 9) / -ca)
        if sa > .05: long = min(long, (45 - y) / sa)
        if sa < -.05: long = min(long, (y + 45) / -sa)
        return max(3, long)
    rows = ((n, .1, 1.0, 1.0, 3.5, FLIGHT, 0), (11, .06, .93, .47, 3.1, COVERT, 9), (9, .03, .86, .24, 2.7, DOWN, 14))
    for count_, t0, t1, part, half, tones, turned in rows:
        for j in range(count_ - 1, -1, -1):
            t = lerp(t0, t1, j / (count_ - 1)); x, y = place(t); a = turn(t) + math.radians(turned) * (1 - t)
            long = (22 + 23 * math.sin(math.pi * (.18 + .7 * t ** .8))) * (.5 + .5 * fold) * part * (1 - .08 * abs(beat))
            if gone and noise(j, count_, 5) < gone: continue
            long = fit(x, y, a, long) * (1 - gone * .3)
            feather(p, size, cx + x * k, cy + y * k, a, long * k, half * max(k, .62) * (.9 + .25 * t), tones, k, .0)
    if gone < .5:          # the arm itself, soft and white
        for i in range(count * 3 + 1):
            x, y = place(i / (count * 3)); r = lerp(2.9, 1.3, i / (count * 3)) * max(k, .6)
            for yy in range(int(cy + y * k - r), int(cy + y * k + r) + 1):
                for xx in range(int(cx + x * k - r), int(cx + x * k + r) + 1):
                    if 0 <= xx < w and 0 <= yy < h and math.hypot(xx + .5 - cx - x * k, yy + .5 - cy - y * k) < r and not (gone and noise(xx // 3, yy // 3, 2) < .4): p[xx, yy] = WHITE if yy + .5 < cy + y * k + r * .35 else WING[4]
    return im


def angel_wings(frame, k=1.0):
    """A huge pair of wings with room for the Pokémon between them: they unfold (0-3), beat (4-9, loop) and dissolve into
    feathers (10-11)."""
    w, h = round(140 * k), round(96 * k); size = (w, h); half = wing(frame, k); im = half.copy(); im.alpha_composite(half.transpose(Image.FLIP_LEFT_RIGHT))
    im = outlined(im, WING[0]); p = im.load(); cx, cy = w / 2, h / 2
    loose, q = blank(w, h); count = (0, 0, 2, 4, 6, 6, 6, 6, 6, 6, 12, 18)[frame]
    for j in range(count):          # feathers of light that sink
        age = frac(noise(j, 3) + frame * (.11 if frame < 10 else .06)); x = cx + (noise(j, 4) - .5) * (120 if frame >= 10 else 104) * k + math.sin(age * 5 + j) * 3 * k; y = cy + (-30 + age * 70 if frame < 10 else -34 + noise(j, 9) * 50 + (frame - 9) * 9) * k
        if frame == 11: x = cx + (1 if j % 2 else -1) * (16 + 46 * noise(j, 4)) * k; y = cy + (-30 + 62 * noise(j, 9)) * k
        if abs(x - cx) < 13 * k or not (8 < x < w - 8 and 8 < y < h - 8) or (frame < 11 and any(p[int(x) + i, int(y) + jj][3] for i in (-6, 0, 6) for jj in (-6, 0, 6))): continue
        lying(q, size, x, y, 1.1 + math.sin(age * 6 + j * 2) * .9, (11 + 4 * noise(j, 6)) * max(k, .7), 2.7 * max(k, .7))
    im.alpha_composite(outlined(loose, WING[0])); p = im.load()
    for j in range((0, 2, 4, 6, 7, 7, 7, 7, 7, 7, 8, 6)[frame]):
        x = cx + (noise(j, 13, frame // 2) - .5) * 124 * k; y = cy + (noise(j, 14, frame // 2) - .5) * 80 * k + (frame % 2) * 2
        if abs(x - cx) > 13 * k and 3 < x < w - 4 and 3 < y < h - 4 and not any(p[int(x) + i, int(y) + jj][3] for i in (-2, 0, 2) for jj in (-2, 0, 2)): spark(p, size, x, y, j % 2 == 0, (WHITE, GOLD[2])); put(p, size, int(x), int(y) + (2 if j % 2 == 0 else 1), GOLD[1], True)
    return im


def plume(s, e, long, half, shine=-1.0):
    """The colour of a place on a whole feather: s from its tip to the end of its quill, e across, the lower side (e > 0) is rosy."""
    vane = long * .8; v = s / vane
    if v > 1: return (WHITE if s < long * .93 else GOLD[3]) if s < long and abs(e) < .62 else None
    if v <= 0: return None
    wide = (half if e > 0 else half * .84) * math.sin(math.pi * min(1, v ** .9) * .93 + .07) ** .45
    if abs(e) >= wide: return None
    for at, side in ((.3, 1), (.52, -1), (.7, 1), (.16, -1), (.86, -1)):          # slits where the barbs part
        if side * e > .8 and abs(v - at - side * e * .9 / vane) * vane < .56: return None
    if abs(e) < .6: return WHITE
    barb = frac((s - abs(e) * 1.15) / 2.7) < .34; lit = shine >= 0 and frac(v * 1.1 - shine) < .32
    if v < .15: return WING[2] if abs(e) < wide - 1 else WING[1]
    if e < 0: return WING[3] if e < -wide + 1 and not lit else WHITE if lit or not barb else WING[4]
    return WING[2] if e > wide - 1.05 and v < .5 else WING[3] if e > wide - 1.05 or (barb and not lit) else WHITE if lit else WING[4]


def lying(p, size, x, y, angle, long, half):
    """A whole feather with its middle at (x, y), the quill pointing where `angle` says."""
    ca, sa = math.cos(angle), math.sin(angle); far = long / 2 + 1
    for yy in range(max(0, int(y - far)), min(size[1], int(y + far) + 2)):
        for xx in range(max(0, int(x - far)), min(size[0], int(x + far) + 2)):
            dx, dy = xx + .5 - x, yy + .5 - y; s = dx * ca + dy * sa + long / 2; e = -dx * sa + dy * ca - .012 * (s - long / 2) ** 2 + .8
            c = plume(s, e, long, half)
            if c: p[xx, yy] = c


def light_feather(direction, frame, k=1.0):
    """A big shining feather that flies quill first; light runs along it."""
    w, h = round(40 * k), round(32 * k); size = (w, h); im, p = blank(w, h); a = TAU * direction / 8; ca, sa = math.cos(a), math.sin(a); cx, cy = w / 2, h / 2
    sway = (.0, .5, 0, -.5)[frame]
    for y in range(h):
        for x in range(w):
            dx, dy = (x + .5 - cx) / k, (y + .5 - cy) / k; s = dx * ca + dy * sa + 15.6; e = -dx * sa + dy * ca - (.011 + .003 * sway) * (s - 17) ** 2 + 1.3
            c = plume(s, e, 31, 4.7, frame / 4)
            if c: p[x, y] = c
    im = outlined(tidy(im, 3), WING[0]); p = im.load()
    for j in range(2):          # what it leaves behind
        far = 15 + 2 * ((frame + j * 2) % 4); off = (j * 2 - 1) * (3.5 + (frame + j) % 2 * 2); x, y = cx + (-ca * far - sa * off) * k * .84, cy + (-sa * far + ca * off) * k * .84
        if 2 <= x < w - 2 and 2 <= y < h - 2 and not any(p[int(x) + i, int(y) + jj][3] for i in (-1, 0, 1) for jj in (-1, 0, 1)): spark(p, size, x, y, False, (WHITE, GOLD[2])); put(p, size, int(x - ca * 1.5), int(y - sa * 1.5), GOLD[2], True)
    return im


def feather_hit(frame):
    """A flash of gold, then feathers fly apart."""
    w = h = 44; size = (w, h); im, p = blank(w, h); c = 22; rad = (5, 10, 14, 17, 19, 20)[frame]
    for y in range(h):
        for x in range(w):
            dx, dy = x + .5 - c, y + .5 - c; r = math.hypot(dx, dy); a = math.atan2(dy, dx); col = None
            ray = abs(math.sin(a * 4 + .4)) ** 14 * (1 + .5 * math.sin(a * 2))
            if frame < 2:
                edge = rad * (.5 + .8 * ray)
                if r < edge: col = WHITE if r < edge * .5 else GOLD[3] if r < edge * .78 else GOLD[2]
            elif frame < 5:
                thick = (2.2, 1.6, 1.2)[frame - 2] * (.4 + 1.1 * soft(a * 2.2 + 5, frame, 3))
                if abs(r - rad) < thick / 2 and soft(a * 3 + 2, 1, 7) > .42 + .06 * frame: col = GOLD[4] if abs(r - rad) < thick / 4 else GOLD[2]
                elif frame == 2 and r < 5.5 * (.5 + .9 * ray): col = WHITE if r < 3 else GOLD[3]
            if col: p[x, y] = col
    im = outlined(tidy(im, 3), GOLD[1] if frame < 2 else GOLD[0]); p = im.load(); layer, q = blank(w, h)
    for j in range(5 if frame else 0):
        if frame == 5 and j % 2: continue
        a = TAU * (j + .3 * noise(j, 2)) / 5 + .3; far = (0, 5, 10, 13.5, 15.5, 17)[frame] * (.8 + .35 * noise(j, 4)); turn = a + 1.2 + frame * .45 * (1 if j % 2 else -1)
        long = (0, 9, 11, 10.5, 9, 7)[frame]; x, y = c + math.cos(a) * far - math.cos(turn) * long / 2, c + math.sin(a) * far * .9 - math.sin(turn) * long / 2 + (frame - 2) * .6
        lying(q, size, x + math.cos(turn) * long / 2, y + math.sin(turn) * long / 2, turn, long + 3, 2.9 if frame < 5 else 2.3)
    im.alpha_composite(outlined(layer, WING[0])); p = im.load()
    for j in range((0, 0, 4, 6, 6, 5)[frame]):
        a = TAU * noise(j, 9) + j; far = rad * (.55 + .55 * noise(j, 8, frame)); x, y = c + math.cos(a) * far, c + math.sin(a) * far
        if 2 < x < w - 3 and 2 < y < h - 3 and not any(p[int(x) + i, int(y) + jj][3] for i in (-2, 0, 2) for jj in (-2, 0, 2)): spark(p, size, x, y, j % 2 == 0, (WHITE, GOLD[2])); put(p, size, int(x), int(y) + (2 if j % 2 == 0 else 1), GOLD[1], True)
    return im


@functools.lru_cache(None)
def angel_parts(size, radius, seed):
    """What does not move: for every pixel where it lies between the two arms of the spiral, and the feathers that lie in drifts
    along them."""
    w, h = size; mx, my = w / 2, h / 2; rng = random.Random(seed); cells = []
    def arm_at(r, which): return 3.3 * math.log(1 + r / 13) + math.pi * which + .5          # the direction in which this arm lies at this distance
    for y in range(h):
        for x in range(w):
            dx, dy = x + .5 - mx, (y + .5 - my) / FLAT; r = math.hypot(dx, dy); a = math.atan2(dy, dx); u = r / (radius * lobed(a, seed, .22))
            if u > 1.05: cells.append(None); continue
            v = frac((a - arm_at(r, 0)) / math.pi + (soft(x / 26, y / 19, seed) - .5) * .22); off = abs(v - .5) * 2          # 0 in the middle of an arm, 1 between two
            cells.append((u, off, math.log(1 + r / 13) * 1.15, soft(x / 5, y / 3.6, seed + 1), soft(x / 15, y / 10, seed + 2), r))
    deco, p = blank(w, h); spots = []
    for j in range(40):
        which = j % 2; r = radius * (.16 + .8 * ((j // 2 + rng.random()) / 20) ** .8); a = arm_at(r, which) + math.pi / 2 + rng.uniform(-.4, .4) * (1 if r > 30 else .4)
        x, y = math.cos(a) * r, math.sin(a) * r
        if r / (radius * lobed(a, seed, .22)) > .92 or any(math.hypot(x - sx, y - sy) < 13 for sx, sy, _ in spots): continue
        tangent = a + math.pi / 2 + .38 + rng.uniform(-.8, .8) + (math.pi if rng.random() < .3 else 0); long = rng.uniform(13, 19) * (1.1 if r > 40 else .85)
        ta = math.atan2(math.sin(tangent) * FLAT, math.cos(tangent))
        lying(p, size, mx + x, my + y * FLAT, ta, long * math.hypot(math.cos(tangent), math.sin(tangent) * FLAT) + 2, 3.1); spots.append((x, y, r))
    return cells, outlined(deco, WING[0])


def angel_web(frame, size=(200, 144), radius=106, seed=8):
    """Two arms of golden light wind out of the middle, feathers lie in drifts along them. 0-3 they wind outwards, 4-7 light runs
    along them (loop), 8-9 the light goes and the feathers stay a moment."""
    grown, beat, fade = stage(frame, 4, 4); w, h = size; cells, deco = angel_parts(size, radius, seed); im, p = blank(w, h); d = deco.load(); G = GOLD
    ph = (beat if beat is not None else frame) / 4; reach = grown ** .85 if grown < 1 else 9
    for i, cell in enumerate(cells):
        if not cell: continue
        u, off, far, fine, hole, r = cell
        if u > min(1, reach): continue
        x, y = i % w, i // w; c = None
        wide = (.78 - .56 * u ** 1.4) * (.6 + .8 * hole) - fade * .16          # arms get thin towards their ends
        if grown < 1: wide *= min(1, (reach - u) * 5 + .25)
        if d[x, y][3] and (fade < 2 or noise(x // 9, y // 9, 3) < .6): c = d[x, y] if not fade or d[x, y] == WING[0] else WING[2] if d[x, y] in (WING[3], WING[2], WING[1]) else WING[4]
        elif r < 6.5 and fade < 2: c = WHITE if r < 4 and not fade else G[4] if not fade else veil(G[2], 170)
        elif wide > 0 and off < wide:          # each arm is a bundle of strands: a thick bright one, thinner ones beside it, veils between
            m = off / wide; run = frac(far - ph + (fine - .5) * .16) < .34
            if fade == 2: c = veil(G[1], 110) if m < .22 and fine > .4 else None
            elif fade == 1: c = veil(G[2], 170) if m < .2 else veil(G[1], 150) if .5 < m < .62 else None
            elif m < .17: c = WHITE if run else G[4] if fine > .3 else G[3]
            elif m < .27: c = G[3] if run else G[2]
            elif m < .33: c = G[1]
            elif m < .5: c = veil(G[2], 150) if hole > .5 else None
            elif m < .62: c = (G[4] if run else G[2]) if fine > .3 else None
            elif m < .68: c = G[1] if fine > .3 else None
            elif m < .86: c = veil(G[1], 150) if hole > .58 else None
            else: c = G[0] if fine > .42 and m < .95 else None
            if grown < 1 and u > reach - .1 and c: c = WHITE if fine > .4 else G[4]
        if c: p[x, y] = c
    im = tidy(im, 3) if fade < 2 else im; p = im.load()
    for j in range(14 if fade == 0 and grown == 1 else 6 if fade < 2 else 0):          # sparks over the arms
        a = TAU * noise(j, 21, frame % 4 if beat is not None else 0) ; far = radius * (.2 + .7 * noise(j, 22)) * min(1, reach); x, y = w / 2 + math.cos(a) * far, h / 2 + math.sin(a) * far * FLAT
        if 3 < x < w - 4 and 3 < y < h - 4 and p[int(x), int(y)][3] in (170, 150): spark(p, size, x, y, j % 3 == 0, (WHITE, G[3]))
    return im


# Dust devil -----------------------------------------------------------------------------------------------------------------------
def ball(p, size, cx, cy, r, tones, seed, force=True):
    """A round form of dust: light on its upper left, shade below, a bumpy edge. tones: line, shade, body, light."""
    for y in range(max(0, int(cy - r - 2)), min(size[1], int(cy + r + 3))):
        for x in range(max(0, int(cx - r - 2)), min(size[0], int(cx + r + 3))):
            dx, dy = x + .5 - cx, y + .5 - cy; d = math.hypot(dx, dy) - r * (.86 + .28 * soft(math.atan2(dy, dx) * 1.6 + 7, seed, seed + 1))
            if d < 0 and (force or not p[x, y][3]): p[x, y] = tones[3] if dx + dy * 1.3 < -r * .5 else tones[1] if dx * .6 + dy > r * .42 else tones[2]
            elif d < 1 and not p[x, y][3]: p[x, y] = tones[0]


def bush(p, size, x, y, turn, k=1.0):
    """A dry bush that is whirled round: bare twigs out of one knot."""
    for j in range(6):
        a = turn + TAU * j / 6 + .3 * math.sin(j * 2.2); long = (5.5 if j % 2 else 4) * max(k, .7); long_ = long * 1.25
        for s in range(int(long * 1.25) + 1):
            xx, yy = x + math.cos(a + s * .09) * s, y + math.sin(a + s * .09) * s
            put(p, size, int(xx), int(yy), BUSH[2] if s >= long_ - 1 else BUSH[1], True)
            if s == int(long * .55): b = a + (.8 if j % 2 else -.8); put(p, size, int(xx + math.cos(b) * 1.5), int(yy + math.sin(b) * 1.5), BUSH[1], True); put(p, size, int(xx + math.cos(b) * 2.6), int(yy + math.sin(b) * 2.6), BUSH[2], True)
    put(p, size, int(x), int(y), BUSH[0], True)


THINGS = ((30, 0, .0), (52, 1, .4), (68, 0, .7), (86, 0, .25))          # how high, stone or bush, where on its way round


def dust_devil(frame, k=1.0):
    """A leaning funnel of blowing sand: one band of torn streaks winds up round it from a thin foot to a wide open top, its far
    side shows darker through the gaps, a thin veil of sand hangs between. A few stones and a dry bush fly round it."""
    w, h = round(72 * k), round(104 * k); size = (w, h); ground = h - 1; H = 99.0; ph = frame / 8; S = SAND; thin = max(k, .7)
    def axis(hh): q = clamp(hh / H); return 34 + 8 * q ** .9 + 3.2 * math.sin(hh / 21 - TAU * ph) * q ** .6
    def wide(hh): q = clamp(hh / H); return 1.6 + 25 * q ** 1.3 + 1.1 * math.sin(hh / 9 + TAU * ph) * q
    def streaks(turn, m, seed):          # three torn streaks side by side in a band; they go round with it
        lane = min(2, int(m * 3)); return wrap(turn * (1.1 + .3 * lane) + lane * 3.7, lane * 5 + seed, 8, 12), lane, m * 3 - lane
    back, q_ = blank(w, h); front, f_ = blank(w, h)
    for j, (high, kind, at) in enumerate(THINGS):
        a = TAU * (ph + at); far = wide(high) * 1.1 + 2; x = (axis(high) + math.sin(a) * far) * k; y = ground - (high + 3 * math.cos(a)) * k; layer = f_ if math.cos(a) > 0 else q_
        if not (5 < x < w - 6 and 5 < y < h - 6): continue
        if kind: bush(layer, size, x, y, a * 2 + j, k)
        else: pebble(layer, size, x, y, (2.6 if j else 2.1) * thin, (S[0], S[1], S[2], S[4]), j)
    back = outlined(back, S[0])
    im, p = blank(w, h)
    for y in range(h):
        for x in range(w):
            hh = (ground - y - .5) / k; R = wide(hh) + (4.5 * (1 - hh / 5) if hh < 5 else 0); u = (x + .5) / k - axis(hh)
            if hh > H or abs(u) >= R: continue
            e = u / R; phi = math.asin(e); g = 2.7 * math.log(1 + hh / 11); c = None; rise = clamp((H - hh) / 16)
            turn = phi / TAU * 12 - ph * 12; big = wrap(turn * .5 + 3, g * 1.3, 9, 6)
            v = frac(g - phi / TAU - ph); band = (.4 + .3 * big) * (.35 + .65 * rise)
            if hh < 5:          # dust that swirls over the ground at its foot
                n = wrap(turn * 1.4, hh * .8, 4, 12)
                if n > .42 + abs(e) * .3: c = S[4] if n > .74 else S[3] if n > .56 else S[2]
                elif n > .3 and abs(e) < .7: c = veil(S[2], 150)
            elif v < band:          # the band in front
                n, lane, across = streaks(turn, v / band, 1); edge = abs(e) > .86 - .3 * (1 - big)
                if n > .3 + (.22 if edge else 0) + .2 * (lane == 2) * (1 - rise):
                    t = 3 + (lane == 2) - (lane == 0) + (e < -.35) - (e > .5)
                    if n > .72 and across > .35: t += 1
                    elif across < .3 and lane == 0: t -= 1
                    c = S[max(1, min(5, t))]
                elif not edge: c = veil(S[3], 170)
            else:          # the far side, darker, through the gap; a veil of sand between
                turn_ = (math.pi - phi) / TAU * 12 - ph * 12; vb = frac(g - .5 + phi / TAU - ph)
                if vb < band * .8 and abs(e) < .93 and hh > 7:
                    n, lane, across = streaks(turn_, vb / (band * .8), 2)
                    if n > .36: c = S[2] if n > .66 and lane else S[1]
                    elif abs(e) < .8: c = veil(S[1], 150)
                if not c and abs(e) < .74 + .2 * big and hh < H - 6 and wrap(turn * .7 + 5, g * 2.2, 6, 12) > .3 + .3 * abs(e): c = veil(S[2], 110) if abs(e) > .45 or big < .4 else veil(S[3], 150)
            if c: p[x, y] = c
    im = tidy(im, 3); p = im.load(); edge = []
    for y in range(h):          # a dark edge only where solid sand meets the open air on its right or below: streaks, no slabs
        for x in range(w):
            if p[x, y][3] == 255 and p[x, y] not in (S[1],) and ((x + 1 < w and not p[x + 1, y][3]) or (y + 1 < h and not p[x, y + 1][3])): edge.append((x, y))
    for at in edge: p[at] = S[1]
    for j in range(6):          # grains that are thrown out
        a = TAU * noise(j, 7); hh = 12 + 80 * frac(noise(j, 8) + ph); x = (axis(hh) + math.sin(a + ph * TAU) * (wide(hh) + 4)) * k; y = ground - hh * k
        if 2 < x < w - 3 and 2 < y < h - 3 and not any(p[int(x) + i, int(y) + jj][3] for i in (-2, 0, 2) for jj in (-2, 0, 2)): put(p, size, int(x), int(y), S[4], True); put(p, size, int(x) + 1, int(y), S[2], True); put(p, size, int(x), int(y) + 1, S[1], True)
    front = outlined(front, S[0])
    return over(over(back, im), front)


def dust_hit(frame):
    """A torn puff of sand that opens in the middle, streaks fly off."""
    w = h = 40; size = (w, h); im, p = blank(w, h); c = 20; S = SAND
    rad = (7, 12, 15.5, 17.5, 18.5)[frame]; hollow = (0, 0, .3, .52, .7)[frame]; thin = (0, .05, .16, .3, .46)[frame]
    for y in range(h):
        for x in range(w):
            dx, dy = x + .5 - c, (y + .5 - c) * 1.15; r = math.hypot(dx, dy); a = math.atan2(dy, dx)
            edge = rad * (.5 + .34 * soft(a * 1.9 + 7, frame * .6, 3) + .3 * abs(math.sin(a * 3.5 + 1 + frame * .2)) ** 2)          # lobes that reach out
            if r >= edge: continue
            q = r / edge; tear = .6 * soft(a * 4 + 3, r / 3.4 - frame * .8, 5) + .4 * soft(x / 2.6, y / 2.6, 6)
            if q < hollow * (.7 + .6 * tear) or tear < thin + .22 * q: continue
            lit = -(dx + dy) / (r + .01) * .5 + (tear - .5)
            p[x, y] = (WHITE if frame == 0 and q < .4 else S[5]) if lit > .42 and q < .8 else S[4] if lit > .1 else S[3] if lit > -.3 else S[2]
    f = Field(w, h)
    for j in range(8 if frame else 0):          # streaks of sand that fly off
        if frame == 4 and j % 2: continue
        a = TAU * (j + .6 * noise(j, 2)) / 8 + .3; far = rad * (.95 + .35 * noise(j, 3)); near = far * (.35, .45, .55, .68, .8)[frame]; bend = (noise(j, 5) - .5) * .7
        pts = [(c + math.cos(a + bend * u) * lerp(near, far, u), c + math.sin(a + bend * u) * lerp(near, far, u) * .87 + frame * .4 * u) for u in (0, .5, 1)]
        if all(2 < x < w - 3 and 2 < y < h - 3 for x, y in pts): stroke(f, pts, [1.5 - frame * .12, 1.0, .45], j % 3, 0, 5)
    paint(p, f, {0: (S[2], S[4], S[5])})
    return outlined(tidy(im, 3), S[1])


@functools.lru_cache(None)
def dust_parts(size, radius, seed):
    """What does not move: for every pixel where it lies on the one arm of sand that winds outwards."""
    w, h = size; mx, my = w / 2 + 4, h / 2 - 2; cells = []
    for y in range(h):
        for x in range(w):
            dx, dy = x + .5 - mx, (y + .5 - my) / FLAT; r = math.hypot(dx, dy); a = math.atan2(dy, dx); u = r / (radius * lobed(a + 1, seed, .3))
            if u > 1.04: cells.append(None); continue
            warp = (soft(x / 34, y / 24, seed) - .5) * .7; q = a / TAU + r ** .8 / 19 + warp
            cells.append((u, frac(q), q, soft(x / 4.2, y / 3, seed + 1), soft(x / 14, y / 10, seed + 2), a / TAU, wrap(a / TAU * 16 + r / 9, r / 3.2, seed + 3, 16)))
    return cells


def dust_web(frame, size=(176, 126), radius=84, seed=5):
    """Sand combed into one spiral: a broad band that winds out of the middle, dark furrows along it, the ground between its
    turns. 0-3 it winds outwards, 4-7 light and drifting sand run along it (loop), 8-9 it is blown away."""
    grown, beat, fade = stage(frame, 4, 4); w, h = size; cells = dust_parts(size, radius, seed); im, p = blank(w, h); S = SAND
    ph = (beat if beat is not None else frame) / 4; reach = grown ** .8 if grown < 1 else 9
    for i, cell in enumerate(cells):
        if not cell: continue
        u, f, q, fine, hole, turn, streak = cell
        if u > min(1, reach): continue
        x, y = i % w, i // w; c = None
        full = .8 - .42 * u ** 1.8 - fade * .2 + (fine - .5) * .16 + (hole - .5) * .2 - (.35 * (1 - (reach - u) * 6) if grown < 1 and reach - u < 1 / 6 else 0)          # how much of a turn is sand
        if u < .1: full = 1.1
        off = u > .5 and streak < (u - .5) * 1.7 + fade * .1          # towards the rim only streaks are left, they run off along the turn
        if f < full and not off and hole < .9 - fade * .14:
            m = f / full; run = frac(q * 2.2 - ph) < .22 and not fade
            if m > .93 - (.05 if fine < .4 else 0) and u >= .1: c = S[1] if not fade else veil(S[1], 170)          # its shaded lower edge
            elif fade == 2: c = veil(S[2], 110) if fine > .35 else None
            elif m < .07 and u >= .1: c = S[5] if run or fine > .6 else S[4]
            elif abs(m - .52 - (hole - .5) * .3) < .07 and fine > .3 and u >= .1: c = S[2] if not fade else veil(S[2], 170)          # one soft furrow along it
            elif abs(m - .62 - (hole - .5) * .3) < .05 and fine > .4 and not fade: c = S[4]
            else: c = (S[4] if (run and fine > .4) or (m < .3 and fine > .55) else S[3] if fine > .2 or m < .5 else S[2]) if not fade else veil(S[3], 170) if fine > .3 else veil(S[2], 150)
            if grown < 1 and u > reach - .08 and c: c = S[5] if fine > .45 else S[4]
        elif fade < 2 and u > .12 and frac(q * 1.3 + turn - ph) < .3 and fine > .52 + u * .2 + fade * .1 and hole > .3: c = veil(S[4], 150) if fine > .7 else veil(S[2], 150)          # sand that drifts across the gaps
        if c: p[x, y] = c
    return tidy(im, 2 if fade == 2 else 3)


# Thunder wedge --------------------------------------------------------------------------------------------------------------------
LONG = 74.0          # the wedge from its top to its point
VEINS = ((-.52, .24, 6.5, 0.4), (.02, .3, 8.0, 2.1), (.5, .22, 5.6, 4.4))          # where across, how far it swings, how fast, where it begins to swing


def wedge_at(u, v, hot=0):
    """The colour of a place on the wedge of rock, and the piece it belongs to when it breaks. u across, v from its top down to
    its point. `hot`: 0 its veins glow, 1 they flare and it cracks, 2 they are dead."""
    if v < 0 or v >= LONG: return None, 0
    step = int(v / 6); q = clamp((v - 4) / (LONG - 4)); left = 15.5 * (1 - q) ** .82 * (1 + (noise(step, 1) - .5) * .2) + .7; right = 14 * (1 - q) ** .88 * (1 + (noise(step, 2) - .5) * .24) + .7
    if v < 6: cap = math.sqrt(max(0, 1 - ((6 - v) / 6.5) ** 2)); left *= .55 + .45 * cap; right *= .55 + .45 * cap
    if not -left < u < right: return None, 0
    piece = clamp(int((v + u * .5 * (1 if int(v / 14) % 2 else -1) + 2) / 14), 0, 4)
    ridge = -2.5 + 2.4 * math.sin(v / 10 + 1) * (1 - q); n = soft(u / 3 + 5, v / 4, 3)
    if v < 7.5 - abs(u) * .12 and v < 4.5 + 3 * (1 - (u / 15) ** 2): t = 5 if u < -3 and v < 4 else 4          # the top, seen from above
    elif u < ridge: t = 4 if u < -left + 1.6 else 3 if n > .32 else 2
    else: t = 1 if u > right - 1.8 or n < .34 else 2
    if u >= ridge and u < ridge + 1.2 and v > 8: t = 4 if n > .4 else 3          # the edge between its two faces
    if frac(v / 6) < .17 and noise(step, 7) < .6 and t > 1 and v > 8: t -= 1          # layers
    c = SLATE[t]
    span = left + right; mid = (right - left) / 2
    for j, (at, swing, fast, start) in enumerate(VEINS):
        if v < 3 + j * 3: continue
        x = mid + span * .5 * (at + swing * math.sin(v / fast + start)) + (noise(int(v / 3), j, 4) - .5) * 2.2; d = abs(u - x)
        gap = soft(v / 5 + j * 9, j, 6) < (.3 if hot != 1 else .12)
        if gap: continue
        if hot >= 2: c = (VOLT[1], VOLT[0], SLATE[0])[hot - 2] if d < .7 else c
        elif d < (.62 if not hot else .9): c = WHITE if hot or soft(v / 3, j, 8) > .62 else VOLT[3]; break
        elif d < (1.5 if not hot else 1.9): c = VOLT[2] if hot else VOLT[1]
        elif d < 2.4 and t > 1 and not hot: c = VOLT[0]
    if hot == 1 and abs((v + u * .5 * (1 if int(v / 14) % 2 else -1) + 2) / 14 % 1 - .5) > .45 and v > 8: c = WHITE          # where it breaks
    return c, piece


def bolt(rng, a, b, rough, least=3.0):
    """A jagged line from a to b."""
    if math.hypot(b[0] - a[0], b[1] - a[1]) < least: return [a, b]
    m = ((a[0] + b[0]) / 2 + rng.uniform(-1, 1) * rough, (a[1] + b[1]) / 2 + rng.uniform(-1, 1) * rough)
    return bolt(rng, a, m, rough * .55, least)[:-1] + bolt(rng, m, b, rough * .55, least)


def forks(size, starts, seed, strong, k=1.0):
    """Current that shoots out in torn forks: a white heart, yellow, a blue edge. starts: (from, angle, how far)."""
    w, h = size; rng = random.Random(seed); f = Field(w, h)
    def run(a, b, thick, depth):
        line = bolt(rng, a, b, math.hypot(b[0] - a[0], b[1] - a[1]) * .22); n = len(line) - 1
        for i in range(n): f.line(line[i], line[i + 1], lerp(thick, .45, i / n), lerp(thick, .45, (i + 1) / n), 0, 0, depth, 0, fine=.4)
        for i in range(2, n - 1):
            if depth < 1 and rng.random() < .2:
                far = math.hypot(b[0] - a[0], b[1] - a[1]) * rng.uniform(.25, .45) * (1 - i / n + .3); turn = math.atan2(b[1] - a[1], b[0] - a[0]) + rng.choice((-1, 1)) * rng.uniform(.5, 1.1)
                run(line[i], (clamp(line[i][0] + math.cos(turn) * far, 2, w - 3), clamp(line[i][1] + math.sin(turn) * far, 2, h - 3)), max(.5, thick * .6), depth + 1)
    for (x, y), a, far in starts: run((x, y), (clamp(x + math.cos(a) * far, 3, w - 4), clamp(y + math.sin(a) * far, 3, h - 3)), strong * max(k, .7), 0)
    im, p = blank(w, h)
    for i in range(w * h):
        d = f.d[i]
        if d > 1: continue
        r = f.r[i]; p[i % w, i // w] = VOLT[1] if d > 0 else WHITE if r > 1.05 and d < -.75 else VOLT[3] if d < -.3 or r < .9 else VOLT[2]
    return outlined(tidy(im, 3), VOLT[0])


def thunder_wedge(k=1.0):
    """A long wedge of dark rock, point down, with glowing veins, as it falls: air and sparks are torn off upwards."""
    w, h = round(48 * k), round(92 * k); size = (w, h); im, p = blank(w, h); top = 16
    for y in range(h):
        for x in range(w):
            c, _ = wedge_at((x + .5) / k - 24, (y + .5) / k - top)
            if c: p[x, y] = c
    im = outlined(im, SLATE[0]); p = im.load()
    for j, (x, long) in enumerate(((7, 9), (12, 14), (18, 8), (24, 15), (30, 10), (36, 13), (41, 7))):          # the air it tears along
        for s in range(int(long * k)):
            y = int((top - 2 - abs(x - 24) * .16) * k) - 2 - s - (j % 2) * 2
            if 0 <= y < h and not (s % 5 == 3 and j % 2): put(p, size, int(x * k), y, WHITE if s < 2 else VOLT[3] if s < long * .3 else VOLT[1] if s < long * .75 else VOLT[0], True)
    arcs = forks(size, [((10 * k, (top + 5) * k), -1.9, 13 * k), ((38 * k, (top + 5) * k), -1.2, 12 * k), ((24 * k, (LONG + top - 3) * k), 1.4, 2 * k)], 5, .8, k)
    return over(im, arcs)


def heap(p, size, cx, k, spread, seed, tones=EARTH):
    """Earth thrown up round what sticks in the ground, ragged below and above."""
    w, h = size; thin = max(k, .7)
    for x in range(w):
        u = (x + .5 - cx) / k; e = 1 - abs(u) / spread
        if e <= 0 or (noise(x // 2, seed) < .22 and e < .5): continue
        high = int((2.2 + 4.6 * soft(u / 2.6 + 4, seed, 3)) * min(1, e * 2.2) * thin + .5)
        for j in range(high):
            n = noise(x // 2, j // 2, seed)
            p[x, h - 1 - j] = tones[0] if j == high - 1 and noise(x, 7) < .6 else tones[3] if n > .72 else tones[2] if n > .3 else tones[1]


def wedge_slam(frame, k=1.0):
    """The wedge sticks in the ground. Current shoots from it in forks (0-1), dies down (2-5), the wedge cracks (6-8) and falls
    apart (9-11)."""
    w, h = round(88 * k), round(96 * k); size = (w, h); im, p = blank(w, h); cx = w / 2; ground = h - 2 * k; thin = max(k, .7)
    deep = (44, 55, 56, 56, 56, 56, 56, 56, 56, 56, 56, 56)[frame]; hot = (0, 0, 0, 0, 0, 0, 1, 1, 1, 2, 3, 4)[frame]; n = max(0, frame - 8); lean = .09
    for piece in range(4, -1, -1) if n else (0,):          # it falls apart into pieces that tumble to both sides and sink
        q = n / 3; ox = (21, -19, 10, -4, 0)[piece] * q ** .8; oy = (47, 33, 19, 5, 0)[piece] * q ** 1.7; turn = (.9, -1.0, .6, -.25, 0)[piece] * q
        yc = deep - (14 * piece + 7); xc = (yc - 20) * lean - 2; ca, sa = math.cos(turn), math.sin(turn)
        for y in range(h):
            for x in range(w):
                hh = (ground - y - .5) / k
                if hh < 0: continue
                rx, ry = (x + .5 - cx) / k - xc - ox, hh - yc + oy; x0, y0 = xc + rx * ca + ry * sa, yc - rx * sa + ry * ca
                c, which = wedge_at(x0 - (y0 - 20) * lean + 2, deep - y0, hot)
                if c and (not n or which == piece): p[x, y] = c
    im = outlined(im, SLATE[0]); p = im.load()
    heap(p, size, cx + 2 * k, k, (15, 19, 20, 20, 20, 20, 20, 20, 21, 23, 25, 26)[frame], 4)
    if frame < 4 or n:          # clods fly as it strikes, and as it breaks
        m = frame if frame < 4 else n - 1
        for j in range(9 if frame < 4 else 5):
            a = math.radians(-166 + j * 19 + 8 * noise(j, 2)); far = ((12, 22, 29, 33)[m] if frame < 4 else (7, 12, 15)[m]) * (.55 + .6 * noise(j, 4))
            x = cx + math.cos(a) * far * 1.15 * k; y = ground - (1 + -math.sin(a) * far * ((1.4, 1.2, .8, .3)[m] if frame < 4 else .6)) * k
            if 3 < x < w - 4 and 3 < y < h - 3: pebble(p, size, x, y, (2.3 if j % 3 == 0 else 1.5) * thin, (EARTH[0], EARTH[2], EARTH[3], EARTH[4]) if j % 2 or frame < 4 else (SLATE[0], SLATE[2], SLATE[3], SLATE[5]), j)
    o = (cx + 2 * k, ground - 30 * k)
    if frame < 6:          # the current: strong and far at first, then short arcs that crawl over the rock
        strong = (1.5, 1.8, 1.4, 1.1, .9, .8)[frame]; far = (.62, 1, .92, .66, .45, .36)[frame]; count = (5, 6, 5, 4, 3, 3)[frame]; rng = random.Random(frame * 7 + 2); starts = []
        for j in range(count):
            a = math.radians(-198 + (j + .5 + rng.uniform(-.3, .3)) * 216 / count); hh = rng.uniform(8, 50)
            start = (cx + (math.cos(a) * 9 + 2 + (hh - 20) * lean) * k, ground - hh * k); reach = (38 + 10 * abs(math.cos(a))) * far * k
            if math.sin(a) > .1: reach = min(reach, (ground - start[1] + 1) / math.sin(a))
            starts.append((start, a, reach))
        im.alpha_composite(forks(size, starts, frame * 3 + 1, strong, k)); p = im.load()
        if frame < 2:          # the flash where it strikes
            for y in range(h):
                for x in range(w):
                    dx, dy = (x + .5 - o[0]) / k, (y + .5 - ground) / k; r = math.hypot(dx, dy * 1.5); a = math.atan2(dy, dx); edge = (13, 9)[frame] * (.5 + .7 * abs(math.sin(a * 5 + 1)) ** 3)
                    if dy <= 0 and r < edge and not (p[x, y][3] and p[x, y] in SLATE): p[x, y] = WHITE if r < edge * .5 else VOLT[3] if r < edge * .8 else VOLT[2]
    elif frame < 9:          # sparks jump out of the cracks
        rng = random.Random(frame); starts = [((cx + (rng.uniform(-9, 11)) * k, ground - rng.uniform(12, 50) * k), rng.uniform(-3.6, .5), rng.uniform(9, 16) * k) for _ in range(3)]
        im.alpha_composite(forks(size, starts, frame, .7, k))
    return im


@functools.lru_cache(None)
def scorch_parts(size, seed):
    """What does not move: one split that runs across the ground with side cracks, as a field of how far each pixel lies from it."""
    w, h = size; mx, my = w / 2, h / 2; rng = random.Random(seed); f = Field(w, h)
    def at(q): return (mx + q[0], my + q[1] * FLAT)
    def crack(a, b, thick, t0, depth, strand):
        line = bolt(rng, a, b, math.hypot(b[0] - a[0], b[1] - a[1]) * .16, 4.0); n = len(line) - 1; far = math.hypot(b[0] - a[0], b[1] - a[1])
        for i in range(n): f.line(at(line[i]), at(line[i + 1]), lerp(thick, .45, (i / n) ** 1.5), lerp(thick, .45, ((i + 1) / n) ** 1.5), t0 + far * i / n, t0 + far * (i + 1) / n, 3 - depth, strand, fine=.4)
        for i in range(1, n - 1):
            if depth < 2 and rng.random() < (.62 if depth == 0 else .3):
                turn = math.atan2(b[1] - a[1], b[0] - a[0]) + rng.choice((-1, 1)) * rng.uniform(.6, 1.25); long = far * rng.uniform(.3, .55) * (1.1 - i / n)
                crack(line[i], (line[i][0] + math.cos(turn) * long, line[i][1] + math.sin(turn) * long), max(.55, thick * (1 - i / n) * .6), t0 + far * i / n, depth + 1, strand)
    crack((0, 0), (-45, -13), 2.1, 0, 0, 0); crack((0, 0), (44, 15), 2.2, 0, 0, 1)
    return f


def wedge_scorch(frame, size=(100, 72), seed=9):
    """Where the wedge stuck: the ground is split, current crawls along the split (0-5), then it cools and closes (6-8)."""
    w, h = size; f = scorch_parts(size, seed); im, p = blank(w, h); far = (22, 52, 99, 99, 99, 99, 99, 99, 99)[frame]; cold = max(0, frame - 5)
    for i in range(w * h):
        d = f.d[i]; x, y = i % w, i // w; t = f.t[i]; n = soft(x / 4, y / 3, seed); c = None
        if d <= 1 and t <= far:
            live = cold == 0 and frac(t / 21 - frame * .31 + f.id[i] * .4) < .34 and frame > 0
            if d <= -cold * .4:
                c = (WHITE if d < -.9 or (f.r[i] < .9 and n > .5) else VOLT[3] if d < -.25 or f.r[i] < .9 else VOLT[2]) if live else SCORCH[0]
                if frame == 0: c = WHITE
            elif d <= 0: c = veil(SCORCH[0], 170)
            elif cold < 2: c = VOLT[1] if live or frame == 0 else veil(SCORCH[1], 170)
        elif cold < 3:          # burnt ground beside it, and the edge of the lower plate that catches the light
            near = min(f.d[j] if 0 <= j < w * h else 9 for j in (i - w, i - 2 * w, i - 3 * w, i - w - 1)) if y > 3 else 9; here = min(f.d[j] if 0 <= j < w * h else 9 for j in (i - 2, i + 2, i - 2 * w, i + 2 * w, i - 3, i + 3, i + 3 * w, i - 3 * w, i - 4, i + 4))
            tt = max(f.t[j] if 0 <= j < w * h and f.d[j] <= 1 else 0 for j in (i - 2, i + 2, i - 2 * w, i + 2 * w, i - w, i - 3 * w))
            if tt > far: continue
            if near <= 0 and here <= 1 and n > .35 and cold < 2: c = (150, 124, 108, 255) if cold == 0 else veil((150, 124, 108), 170)
            elif here <= 1 and n > .36 + cold * .12: c = veil(SCORCH[2], 110)
        if c: p[x, y] = c
    return tidy(im, 3)


def pictures():
    """name: (cells, directions, pictures per second, loops, varied)"""
    return {
        "tombstone": ([tombstone(i) for i in range(12)], 1, 12), "tomb_web": ([tomb_web(i) for i in range(10)], 1, 9), "grave_light": ([grave_light(i) for i in range(4)], 1, 9, True),
        "angel_wings": ([angel_wings(i) for i in range(12)], 1, 9), "light_feather": ([light_feather(d, i) for d in range(8) for i in range(4)], 8, 12, True), "feather_hit": ([feather_hit(i) for i in range(6)], 1, 14), "angel_web": ([angel_web(i) for i in range(10)], 1, 10),
        "dust_devil": ([dust_devil(i) for i in range(8)], 1, 14, True), "dust_hit": ([dust_hit(i) for i in range(5)], 1, 15), "dust_web": ([dust_web(i) for i in range(10)], 1, 12),
        "thunder_wedge": ([thunder_wedge()], 1, 1), "wedge_slam": ([wedge_slam(i) for i in range(12)], 1, 13), "wedge_scorch": ([wedge_scorch(i) for i in range(9)], 1, 11),
    }


def icons():
    """For cards and lists, at most 48 pixels wide and high."""
    return {"GHOST+ROCK": cropped(bare(tombstone(5, .72))), "FAIRY+FLYING": cropped(bare(angel_wings(4, .34))), "FLYING+GROUND": cropped(bare(dust_devil(1, .46))), "ELECTRIC+ROCK": cropped(bare(thunder_wedge(.5)))}
