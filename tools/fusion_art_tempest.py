"""More pictures of fused attacks for fusion_art.py: the tempest, the whiteout, the plasma storm and the petal storm.

All of them are drawn by this file, nothing comes from the games. Clouds and snow are heaps of billows that hide each other and are
lit from the upper left, lightning is a line that is broken again and again, wind, water and grass are noise that is stretched along
a flow and cut off at certain values, burn scars are strands that curl up."""
import functools, math, pathlib, random, sys
from PIL import Image

sys.dont_write_bytecode = True
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from fusion_art import lerp, noise, outlined, ramp
from fusion_art_tree import Field, Wood, colonise, put, spark, tidy
from fusion_art_spirits import soft, veil
from fusion_art_glow import around, clamp, loopy, star_ray, torn_ring

TAU = math.tau
NONE = (0, 0, 0, 0)
WHITE = (255, 255, 255, 255)
FLAT = .72           # the ground is seen from above at an angle: this much as high as wide

HEAD = ramp("1c1638 3c3260 5e5688 8a84b4 bcb8dc f2f0ff")          # the thundercloud: the first one is the line around it
INNER = ramp("8c5cd8 d09cff ffdc9c fffbdc")                       # where it is lit from inside
RAIN = ((206, 218, 255, 255), (112, 120, 214, 255), (70, 72, 150, 170))
BOLT = ramp("3c2490 a078ff ffe670 fffcd8")                        # line, glow, light, core
WET = ramp("1c1c4c 3c3c88 6470c0 a4b8f0 eef4ff")
SNOW = ramp("2c4c94 6c94d4 a8c8f0 dcecfc ffffff")
RIME = ramp("1c5c98 3c9cd4 84dcf4 d4fbff")
PLASMA = ramp("38104c 6c28b8 a850e8 f08ce8 ffd8f8 ffffff")
FLAME = ramp("5c1420 d8401c ff8a28 ffd860 fff8c8")
CHAR = ramp("1c0c14 3c1c24")
PINK = ramp("8c2458 d85890 ff94bc ffcce0 fff2f6")
LEAF = ramp("1c5c30 4ca43c 98dc5c dcf890")
POLLEN = (255, 232, 110, 255)


def frac(v): return v - math.floor(v)


def jag(a, b, rnd, sway, depth=4):
    """A line that is broken in its middle again and again, without its last point."""
    if not depth: return [a]
    m = ((a[0] + b[0]) / 2 + rnd.uniform(-sway, sway), (a[1] + b[1]) / 2 + rnd.uniform(-sway, sway) * .35)
    return jag(a, m, rnd, sway * .55, depth - 1) + jag(m, b, rnd, sway * .55, depth - 1)


def trace(p, size, points, core, glow=None, around_it=True):
    """A thin line of light with a glowing edge."""
    cells = []
    for (ax, ay), (bx, by) in zip(points, points[1:]):
        n = max(1, int(max(abs(bx - ax), abs(by - ay)) * 1.5))
        for i in range(n + 1): c = (int(ax + (bx - ax) * i / n), int(ay + (by - ay) * i / n)); c in cells or cells.append(c)
    for x, y in cells if glow else ():
        for i, j in ((1, 0), (0, 1), (-1, 0), (0, -1))[:4 if around_it else 2]: put(p, size, x + i, y + j, glow, True)
    for x, y in cells: put(p, size, x, y, core, True)


def edged(im, lines, line):
    """A line around it, in the colour that belongs to what it surrounds."""
    w, h = im.size; a = im.load(); out = im.copy(); b = out.load()
    for y in range(h):
        for x in range(w):
            if a[x, y][3]: continue
            for i, j in ((0, -1), (-1, 0), (1, 0), (0, 1)):
                if 0 <= x + i < w and 0 <= y + j < h and a[x + i, y + j][3] == 255: b[x, y] = lines.get(a[x + i, y + j], line); break
    return out


def billows(w, h, parts, seed, rough=.16, below=None):
    """Round heaps that hide each other, the later ones in front. For every pixel which one it shows and how much that faces the light."""
    ids = [-1] * (w * h); lit = [0.0] * (w * h)
    for k, (cx, cy, r, *more) in enumerate(parts):
        if r < .6: continue
        sx = more[0] if more else 1
        for y in range(max(0, int(cy - r * 1.2 - 1)), min(h, int(cy + r * 1.2 + 2))):
            for x in range(max(0, int(cx - r * sx * 1.2 - 1)), min(w, int(cx + r * sx * 1.2 + 2))):
                dx, dy = (x + .5 - cx) / sx, y + .5 - cy; rr = r * (1 + rough * 2 * (soft(x / 4 + k * 3, y / 4, seed) - .5))
                if dx * dx + dy * dy < rr * rr and not (below and y >= below(x)): i = y * w + x; ids[i] = k; lit[i] = (-dx * .55 - dy * .83) / rr
    return ids, lit


# Tempest --------------------------------------------------------------------------------------------------------------------------
# A thundercloud seen from the side, from the back to the front: the anvil, the tower, its foot. x, y, radius, how much wider than high.
LOBES = ((77, 11.5, 6.5, 5.6), (81, 15, 12, 1.1), (49, 26, 13, 1.1), (104, 25, 12, 1.15), (75, 29, 19, 1.05), (39, 41, 9, 2.7), (110, 41.5, 8.5, 2.8), (61, 39.5, 9, 1.3), (91, 40.5, 8, 1.4))
FLASH = {3: ((66, 38, 20, .7),), 4: ((66, 38, 28, 1), (100, 34, 14, .6)), 5: ((98, 34, 26, 1),), 6: ((46, 36, 18, .8), (84, 42, 20, .9)), 7: ((76, 40, 25, .85),)}
FORK = {4: ((50, 44), (74, 28)), 5: ((84, 42), (104, 24)), 7: ((60, 44), (92, 34))}


def thunderhead(frame, k=1.0):
    """A few large billows with a light top and a dark underside over a flat dark base, rain hangs from it. 0-2 it gathers, 3-7 it
    boils and is lit from inside, 8-9 it is torn apart."""
    w, h = round(150 * k), round(76 * k); size = (w, h); C = HEAD; step = frame - 7 if frame > 7 else 0; g = (.45, .7, .9)[frame] if frame < 3 else 1; parts = []
    for n, (x, y, r, sx) in enumerate(LOBES):
        beat = math.sin(TAU * (frame - 3) / 5 + n * 1.7) if 3 <= frame < 8 else 0
        x = 75 + (x - 75) * (.72 + .28 * g + .12 * step) + step * 4 * (noise(n, 8) - .5); y = y + (1 - g) * (34 - y) * .5 - .9 * beat - step * 1.5 * noise(n, 9); r = r * (.25 + .75 * g if noise(n, 3) < .6 else g * g) * (1 + .06 * beat) * (1 - .2 * step)
        parts.append((x * k, y * k, r * k, sx))
    def base(x): return (48.5 + .8 * math.sin(x / k / 11) - (1 - g) * 6) * k
    ids, lit = billows(w, h, parts, 5, .11 if k > .6 else .05, base); im = Image.new("RGBA", size); p = im.load(); tones = [0] * (w * h)
    for y in range(h):
        for x in range(w):
            i = y * w + x
            if ids[i] < 0: continue
            if step and soft(x / 9 / k + step * 1.5, y / 6 / k, 12) < .3 * step: ids[i] = -1; continue
            n = .5 * lit[i] + (27 - y / k) / 26 + .22 * (soft(x / 6 / k, y / 5 / k, 15) - .5); t = 5 if n > .95 else 4 if n > .5 else 3 if n > -.05 else 2 if n > -.62 else 1; up = ids[i - w] if y else -1; left = ids[i - w - 1] if y and x else -1
            if (up < 0 or left < 0) and lit[i] > .1 and y < 36 * k: t = 5          # its rim against the sky
            if y > 43.5 * k: t = min(t, 2)          # its base is flat and dark
            if y > 46 * k or (y + 1 < h and ids[i + w] < 0 and y > 40 * k): t = 1
            tones[i] = t; p[x, y] = C[t]
    for fx, fy, far, power in FLASH.get(frame, ()):          # lightning inside it: the undersides glow, what lies in front stays dark
        for y in range(max(0, int((fy - far) * k)), min(h, int((fy + far) * k) + 1)):
            for x in range(max(0, int((fx - far * 1.3) * k)), min(w, int((fx + far * 1.3) * k) + 1)):
                i = y * w + x; t = tones[i]
                if not t: continue
                s = power * (1 - math.hypot((x / k - fx) / 1.3, y / k - fy) / far) + .2 * (soft(x / 6, y / 6, 21) - .5)
                if s <= 0: continue
                if t <= 2: p[x, y] = INNER[min(3, int(s * 4.6))]
                elif t == 3 and s > .4: p[x, y] = INNER[1] if s > .72 else INNER[0]
    if frame in FORK and k > .6:
        a, b = FORK[frame]; line = jag(a, b, random.Random(frame), 5, 3) + [b]; inside = [q for q in line if 0 <= q[0] < w and 0 <= q[1] < h and tones[int(q[1]) * w + int(q[0])]]
        if len(inside) > 2: trace(p, size, inside, BOLT[3], BOLT[2], False)
    im = outlined(tidy(im, 3), C[0]); p = im.load(); rain = (0, .3, .6, 1, 1, 1, 1, 1, .7, .35)[frame]
    for x in range(w if rain and k > .6 else 0):          # a veil of rain hangs from it
        for y in range(40, h):
            col = x + (y - 48) // 2; long = (13 + 17 * soft(col / 9, 3, 7)) * rain * math.sin(math.pi * clamp((col - 16) / 120)) ** .4
            if p[x, y][3] or long < 5 or y < base(x) - 2 or y - 48 > long or noise(col, 6) > .28 + .3 * soft(col / 12, 5, 8): continue
            q = frac(y / 15 - frame * .4 + noise(col, 4))
            if q < .86: p[x, y] = RAIN[0] if q < .2 else RAIN[1] if q < .62 else RAIN[2]
    return im


@functools.lru_cache(None)
def bolt_lines(seed=11):
    rnd = random.Random(seed); main = jag((24, 0), (20, 90), rnd, 8, 5) + [(20, 90)]; twigs = []
    for share, side in ((.16, -1), (.3, 1), (.46, -1), (.6, 1), (.76, -1)):
        a = main[int(share * len(main))]; b = (clamp(a[0] + side * rnd.uniform(9, 15), 3, 36), a[1] + rnd.uniform(11, 20)); line = jag(a, b, rnd, 3.4, 3) + [b]; twigs.append(line)
        if rnd.random() < .7: c = line[len(line) // 2]; d = (clamp(c[0] - side * rnd.uniform(2, 6), 3, 36), c[1] + rnd.uniform(7, 12)); twigs.append(jag(c, d, rnd, 2, 2) + [d])
    return main, twigs


def strike(p, size, cx, cy, big, hot, seed):
    """Where lightning hits the ground: a torn star of light that lies flat, and a crown that leaps up."""
    w, h = size
    for y in range(max(0, int(cy - big * .5 - 1)), min(h, int(cy + big * .5 + 2))):
        for x in range(max(0, int(cx - big - 1)), min(w, int(cx + big + 2))):
            dx, dy = x + .5 - cx, (y + .5 - cy) / .42; r = math.hypot(dx, dy); reach = big * (.42 + .8 * around(math.atan2(dy, dx), 10, seed))
            if r < reach: put(p, size, x, y, BOLT[3] if r < reach * .42 and hot else BOLT[2] if r < reach * .72 and hot else BOLT[1], True)
    for i in range(-3, 4):
        high = big * (.25 + .7 * noise(i, seed, 2)) * (1 - abs(i) * .12); x = int(cx + i * big * .27)
        for q in range(int(high)): put(p, size, x, int(cy) - 1 - q, BOLT[3] if q < high * .45 and hot else BOLT[2] if q < high * .8 else BOLT[1], True)


def tempest_bolt(frame, k=1.0):
    """A thick branched bolt from the top of the cell to the ground: a thin leader, the strike, an afterglow that breaks up."""
    w, h = 40, 96; size = (w, h); main, twigs = bolt_lines(); f = Field(w, h); thick, thin, shown, burst, hot = ((.55, .45, .55, 0, 1), (.95, .6, 1, 5, 1), (2.5, 1.05, 1, 12, 1), (2.0, .95, 1, 17, 1), (1.25, .7, 1, 15, 1), (.62, .45, 1, 11, 0), (.45, 0, 1, 6, 0))[frame]
    def run(line, r0, r1, strand, hold):
        n = len(line) - 1
        for i in range(n):
            if line[i][1] > 90 * shown or noise(i // 5, strand, frame, 4) > hold: continue
            f.line(line[i], line[i + 1], lerp(r0, r1, i / n), lerp(r0, r1, (i + 1) / n), 0, 0, strand, strand)
    run(main, thick, thick * .92, 1, (1, 1, 1, 1, 1, .7, .34)[frame])
    for i, line in enumerate(twigs if thin else ()): run(line, thin, .42, 2 + i, (1, 1, 1, 1, .8, .5, 0)[frame])
    im = Image.new("RGBA", size); p = im.load()
    for y in range(h):
        for x in range(w):
            i = y * w + x; d = f.d[i]
            if d > 1: continue
            deep = -d; rr = f.r[i]
            if d > 0: c = BOLT[0] if rr > .5 and (hot or d < .45) else None
            elif not hot: c = BOLT[1]
            else: c = BOLT[3] if deep > 1.25 or (rr < 1 and deep > .2) else BOLT[2] if deep > .45 or rr < 1 else BOLT[1]
            if c: p[x, y] = c
    if frame == 0:
        tip = min((q for q in main if q[1] <= 90 * shown), key=lambda q: -q[1]); spark(p, size, int(tip[0]), int(tip[1]), True, BOLT[2])
    if burst: strike(p, size, 20, 91.5, burst, hot, frame // 2)
    for i in range((0, 0, 4, 7, 8, 7, 5)[frame]):          # sparks leap off the ground
        a = -math.pi / 2 + (i - 3.5) * .42; far = (frame - 1) * 4.2 * (.6 + .5 * noise(i, 3)); x, y = int(20 + math.cos(a) * far * 1.5), int(90 + math.sin(a) * far - 1)
        if 1 < x < w - 2 and 1 < y < h - 2: spark(p, size, x, y, i % 2 == 0 and frame < 6, BOLT[2] if hot else BOLT[1])
    return edged(im, {}, BOLT[0]) if hot else tidy(im, 3)


@functools.lru_cache(None)
def puddles(w, h, radius, seed):
    """Where water stands: for every pixel how deep, and how far from the middle."""
    mx, my = w / 2, h / 2; out = []
    for y in range(h):
        for x in range(w):
            r = math.hypot(x + .5 - mx, (y + .5 - my) / FLAT) / radius
            out.append((soft(x / 17 + 3, y / 12, seed) * .6 + soft(x / 7, y / 5, seed + 1) * .4 - .5 * clamp((r - .8) / .2) + .14 * clamp(1 - r / .2), r))
    return out


@functools.lru_cache(None)
def current(w, h, radius, seed):
    """Current that crawls from the middle through the puddles and branches like roots, but crooked like lightning."""
    rnd = random.Random(seed); field = puddles(w, h, radius, seed); wood = Wood(); wood.add(0, 0, -1, 0); goals = []; tries = 0
    for i in range(6): a = TAU * (i + .25 + .5 * rnd.random()) / 6; wood.add(math.cos(a) * radius * .07, math.sin(a) * radius * .07, 0, group=i)
    while len(goals) < 190 and tries < 20000:
        tries += 1; x, y = rnd.randrange(w), rnd.randrange(h); gx, gy = x + .5 - w / 2, (y + .5 - h / 2) / FLAT
        if field[y * w + x][0] > .56 and all(math.hypot(gx - u, gy - v) > radius * .075 for u, v in goals): goals.append((gx, gy))
    colonise(wood, goals, max(2.0, radius * .034), radius * .45, max(2.4, radius * .05), .9, radius * .05)
    n = wood.tips(); most = max(n[1:]); r = [.45 + 1.25 * ((v - 1) / max(1, most - 1)) ** .55 * min(1, radius / 70) for v in n]
    for i in range(7, len(wood.x)): wood.x[i] += rnd.uniform(-1.1, 1.1); wood.y[i] += rnd.uniform(-1.1, 1.1)
    wood.y = [y * FLAT for y in wood.y]
    return wood, r


def tempest_web(frame, size=(200, 144), radius=98, seed=9):
    """Ground under a storm: dark puddles with bright reflections, current that branches through them, rings where the rain falls.
    0-3 it spreads from the strike in the middle, 4-7 loop, 8-9 it seeps away."""
    w, h = size; field = puddles(w, h, radius, seed); wood, thick = current(w, h, radius, seed); W = WET; mx, my = w / 2, h / 2; far = max(wood.t)
    part = (.3, .55, .8, 1.05)[frame] if frame < 4 else 9; grown = far * part if frame < 4 else 1e9; fade = frame - 7 if frame > 7 else 0; shift = frame % 4; level = .53 + .04 * fade
    pulse = far * (.1 + .27 * shift) if 4 <= frame < 8 else None; band = far * .2; wets = [0.0] * (w * h)
    for i, (v, r) in enumerate(field):
        if v > level - .1 and r < part * (1.04 - .12 * noise(i % w // 7, i // w // 7, 2)): wets[i] = v
    f = Field(w, h)
    for i in range(1, len(wood.x) if fade < 2 else 0):
        u = wood.up[i]
        if fade and noise(int(wood.t[i] / 9), wood.group[i], 5) < .5: continue
        f.line((mx + wood.x[u], my + wood.y[u]), (mx + wood.x[i], my + wood.y[i]), thick[u], thick[i], wood.t[u], wood.t[i], grown=grown)
    im = Image.new("RGBA", size); p = im.load()
    for y in range(1, h - 1):
        for x in range(1, w - 1):
            i = y * w + x; wet = wets[i]; d = f.d[i]; c = None
            if wet > level:
                rim = min(wets[i - 1], wets[i + 1], wets[i - w], wets[i + w]) <= level; glint = soft(x / 6 + shift * 5, y / 1.5 + 9, seed + 5)
                if fade: c = veil(W[0], 170) if rim else veil(W[1], 170 if fade == 1 else 110) if glint < .78 or fade == 2 else veil(W[3], 170)
                else: c = W[0] if rim else W[3] if min(wets[i - w - 1], wets[i - w]) <= level + .025 else W[4] if glint > .82 else W[2] if glint > .7 else W[1]
            if d <= 1:
                rr = f.r[i]; t = f.t[i]
                if d > 0: c = BOLT[0] if rr >= .75 and not fade else c
                elif fade: c = BOLT[1]
                else:
                    tone = 2 if (rr > 1 and d < -.7) or (rr <= 1 and noise(x // 2, y // 2, 8) < .45) else 1
                    if frame < 4 and t > grown - 12: tone = 3
                    elif pulse is not None and pulse - band < t <= pulse: tone = min(3, tone + (2 if t > pulse - band * .45 else 1))
                    c = BOLT[tone]
            if c: p[x, y] = c
    rnd = random.Random(seed + 2)
    for n in range(26 if fade < 2 else 0):          # rings where drops fall into the puddles
        x, y = rnd.randrange(10, w - 10), rnd.randrange(8, h - 8); age = (n + frame) % 4; rx = 1.6 + 1.5 * age
        if field[y * w + x][1] > part - .1 or (fade and n % 2): continue
        for q in range(28):
            a = TAU * q / 28; px, py = int(x + math.cos(a) * rx), int(y + math.sin(a) * rx * FLAT)
            if wets[py * w + px] > level + .01 and p[px, py] in (W[1], W[2], W[3], W[4], veil(W[1], 170)): p[px, py] = W[4] if age < 3 else W[3]
        if age == 0 and wets[y * w + x] > level and not fade: spark(p, size, x, y - 1, False, W[3])
    for i in range(7, len(wood.x)):          # sparks where the light runs
        if fade or wood.t[i] > grown: continue
        if (pulse is not None and abs(wood.t[i] - pulse + band * .2) < 3 and noise(i, frame, 5) < .3) or (frame < 4 and wood.t[i] > grown - 5 and noise(i, 4) < .4): spark(p, size, int(mx + wood.x[i]), int(my + wood.y[i]) - 2, noise(i, 9) < .5, BOLT[2])
    if frame < 4: strike(p, size, w // 2, h // 2, (11, 14, 10, 6)[frame], frame < 3, frame)          # the strike it spreads from
    return tidy(im, 3)


# Whiteout -------------------------------------------------------------------------------------------------------------------------
def blizzard(direction, frame, dirs=16):
    """A torn gust of snow that races in its direction, ice needles in it. Four pictures loop."""
    w, h = 52, 40; size = (w, h); a = TAU * direction / dirs; c, s = math.cos(a), math.sin(a); long = 1 / math.hypot(c / 24.5, s / 18.6); wide = 8.2; S = SNOW
    im = Image.new("RGBA", size); p = im.load()
    needles = [(-long + frac(noise(n, 5) + frame / 4 + n * .23) * 2 * long, (n - 3) * 2.1 + noise(n, 6), 3.6 + 2.4 * noise(n, 7)) for n in range(7)]
    for y in range(h):
        for x in range(w):
            dx, dy = x + .5 - w / 2, y + .5 - h / 2; u, v = dx * c + dy * s, -dx * s + dy * c; q = (u + long) / (2 * long)
            if not 0 < q < 1: continue
            width = wide * min(1, q * 1.5) ** .6 * math.sqrt(1 - clamp((q - .7) / .3) ** 2) + .01
            tex = loopy(u / 12 - frame, v / 1.5 + 20, 4, 4) * .65 + loopy(u / 6 - frame * 2, v / 1.1 + 40, 5, 8) * .35
            dens = (1 - (abs(v) / width) ** 1.6) * (.2 + .62 * q ** 1.5) + (tex - .5) * 2.3 * (1.1 - .55 * q)
            col = None
            if dens > .3: col = S[4] if dens > .62 else S[3]
            for un, vn, half in needles:
                if abs(u - un) / half + abs(v - vn) / 1.3 < 1 and abs(vn) < width + 1.5 and -long + 5 < un < long - 3: col = RIME[3] if abs(v - vn) < .6 and abs(u - un) < half * .6 else RIME[2] if u > un - half * .3 else RIME[1]
            if col: p[x, y] = col
    tidy(im, 3)
    for y in range(h - 1):          # every shred is blue below
        for x in range(w):
            if p[x, y] in (S[3], S[4]) and not p[x, y + 1][3]: p[x, y] = S[2] if y and p[x, y - 1][3] else S[3]
    return edged(im, {RIME[1]: RIME[0], RIME[2]: RIME[0], RIME[3]: RIME[0]}, S[0])


HOAR = (48, 98, 196, 255)          # the line around hoarfrost: deep enough to be seen on snow


@functools.lru_cache(None)
def frost_ferns():
    """Ferns of ice that reach out of the patch: a stalk and the needles on both sides of it, lying flat."""
    rnd = random.Random(3); out = []
    for n in range(9):
        a = TAU * (n + rnd.uniform(-.3, .3)) / 9; long = rnd.uniform(13, 18); bend = rnd.uniform(-.3, .3); stalk = []; needles = []
        def at(q, turn=0.0, off=0.0): b = a + bend * q / long; return (28 + math.cos(b) * (8 + q) + math.cos(b + turn) * off, 20 + (math.sin(b) * (8 + q) + math.sin(b + turn) * off) * .7)
        for q in range(int(long) + 1): stalk.append(at(q))
        for q in range(2, int(long) - 1, 3):
            for side in (-1, 1): needles.append((q, at(q), at(q, side * .9, 2 + 4.4 * math.sin(math.pi * (q + 1) / (long + 2)))))
        out.append((stalk, needles))
    return out


def frost_trail(frame):
    """A patch of hoarfrost that a blizzard leaves on the ground, ferns of ice reach out of it: 0-1 it grows, 2-4 it glitters, 5-6 it melts."""
    w, h = 56, 40; size = (w, h); S = SNOW; g = (.5, .82, 1, 1, 1, .92, .7)[frame]; melt = (0, 0, 0, 0, 0, .2, .42)[frame]; im = Image.new("RGBA", size); p = im.load()
    for y in range(h):
        for x in range(w):
            dx, dy = (x + .5 - 28) / (15.5 * g), (y + .5 - 20) / (9.6 * g)
            e = dx * dx + dy * dy
            if e + .55 * (soft(x / 5, y / 4, 2) - .5) > 1 or (soft(x / 2.6, y / 2.1, 5) < .24 + melt and e > .4 - melt): continue
            v = soft(x / 3.2, y / 2.4, 7); p[x, y] = veil(S[3], 170) if frame == 6 and v < .5 else S[4] if v > .5 else RIME[3] if v > .36 else S[3]
    for stalk, needles in frost_ferns():
        n = max(2, int(len(stalk) * (.4, .75, 1, 1, 1, .8, .5)[frame]))
        trace(p, size, stalk[:n], S[4])
        for q, a, b in needles:
            if q < n - 1: trace(p, size, [a, b], RIME[3] if frame < 5 else RIME[2])
    im = edged(tidy(im, 3), {}, HOAR); p = im.load()
    for n, (stalk, _) in enumerate(frost_ferns()):          # glints on the tips and on the patch
        if 1 < frame < 6 and (n + frame) % 3 == 0: x, y = stalk[int(len(stalk) * .8)]; spark(p, size, int(x), int(y), n % 2 == 0, RIME[2])
        if 1 < frame < 5 and (n + frame) % 4 == 1: spark(p, size, int(28 + (noise(n, 1) - .5) * 20), int(20 + (noise(n, 2) - .5) * 11), True, RIME[2])
    return im


def whiteout_hit(frame):
    """Snow bursts apart in lumps, needles of ice fly out of it."""
    w = h = 34; size = (w, h); S = SNOW; m = 17; rnd = random.Random(8); parts = []
    for n in range(9):
        a = TAU * n / 9 + rnd.uniform(-.25, .25); far = (2.5, 6.5, 9.8, 12, 13.2)[frame] * rnd.uniform(.6, 1.1); r = (4.6, 5, 4.2, 3.1, 2)[frame] * rnd.uniform(.65, 1.1)
        parts.append((m + math.cos(a) * far, m + math.sin(a) * far * .92 - frame * .5, r))
    if frame < 2: parts.append((m, m, (3.5, 4.5)[frame]))
    ids, lit = billows(w, h, parts, 6, .2); im = Image.new("RGBA", size); p = im.load()
    for i, k in enumerate(ids):
        if k < 0: continue
        n = lit[i]; p[i % w, i // w] = S[4] if n > .2 else S[3] if n > -.3 else S[2] if n > -.7 else S[1]
    for n in range(8 if frame else 0):          # needles
        a = TAU * (n + .5) / 8; c, s = math.cos(a), math.sin(a); far = (0, 6, 10.5, 13, 14.5)[frame] * (.8 + .3 * noise(n, 3)); half = (0, 3.6, 3.4, 2.6, 1.8)[frame]; cx, cy = m + c * far, m + s * far
        if frame == 4 and n % 2: continue
        for y in range(int(cy - half - 1), int(cy + half + 2)):
            for x in range(int(cx - half - 1), int(cx + half + 2)):
                dx, dy = x + .5 - cx, y + .5 - cy; u, v = dx * c + dy * s, -dx * s + dy * c
                if abs(u) / half + abs(v) / 1.15 < 1: put(p, size, x, y, RIME[3] if abs(v) < .55 else RIME[2] if u > 0 else RIME[1], True)
    im = edged(tidy(im, 3), {RIME[1]: RIME[0], RIME[2]: RIME[0], RIME[3]: RIME[0]}, S[0]); p = im.load()
    if frame < 2:
        for y in range(h):
            for x in range(w):
                if star_ray(x + .5 - m, y + .5 - m, (12, 11)[frame], 2.6) > 0: p[x, y] = WHITE
    for n in range((0, 3, 5, 6, 6)[frame]): a = TAU * noise(n, 9) + n; far = (0, 8, 11, 13, 14.5)[frame] * (.5 + .5 * noise(n, 4)); spark(p, size, int(m + math.cos(a) * far), int(m + math.sin(a) * far), n % 2 == 0, RIME[2])
    return im


# Plasma Storm ---------------------------------------------------------------------------------------------------------------------
def plasma(frame, k=1.0):
    """A ball of plasma: threads of light wind from its core to its skin, flames lick out of it, arcs leap around it. Six pictures loop."""
    side = round(52 * k); size = (side, side); m = side / 2; P = PLASMA; F = FLAME; ball = 12.5 * k; im = Image.new("RGBA", size); p = im.load(); turn = frame / 6
    for y in range(side):
        for x in range(side):
            dx, dy = x + .5 - m, y + .5 - m; r = math.hypot(dx, dy); a = math.atan2(dy, dx)
            skin = ball * (1 + .12 * (loopy(a / TAU * 8, frame / 2, 3, 8, 3) - .5))
            if r < skin:
                bend = TAU * turn / 5 + .55 * math.sin(r / k / 2.4 - TAU * turn) + r / k * .06; near = min(abs((a - bend - TAU * n / 5 + math.pi) % TAU - math.pi) for n in range(5)) * r / k
                c = P[5] if r < 3.2 * k or near < .65 else P[4] if r < 5 * k or near < 1.3 else P[3] if near < 2.2 or r > skin - 1.2 else P[2] if near < 3.4 or noise(x // 2, y // 2, 3) < .35 else P[1]
                if r > skin - 1.2 and near < 1.6: c = P[5]
                p[x, y] = c; continue
            lick = 15 * k * loopy((a - r / k * .06) / TAU * 12, frame / 2, 5, 12, 3) ** 2.1 * (1.15 - .3 * math.sin(a))          # flames, higher at the top
            q = (r - skin) / max(lick, .01)
            if q < 1 and lick > 1.6 * k: p[x, y] = F[3] if q < .3 else F[2] if q < .68 else F[1]
    rnd = random.Random(frame + 40)
    for n in range(3):          # arcs that leap from its skin and come back to it
        a0 = TAU * (n + turn) / 3 + rnd.uniform(-.6, .6); span = rnd.uniform(.5, 1.5) * rnd.choice((-1, 1)); high = rnd.uniform(5, 11.5) * k; free = rnd.random() < .5; line = []
        for q in range(9): t = q / 8; a = a0 + span * t; r = ball - 1 + high * (math.sin(math.pi * t) ** .8 if not free else t ** .7) + (rnd.uniform(-2.2, 2.2) * k if 0 < q < 8 else 0); line.append((m + math.cos(a) * r, m + math.sin(a) * r))
        trace(p, size, line, P[5], P[3], False)
        e = line[-1 if free else 4]; spark(p, size, int(clamp(e[0], 2, side - 3)), int(clamp(e[1], 2, side - 3)), free, P[4])
    return edged(tidy(im, 3), {F[1]: F[0], F[2]: F[0], F[3]: F[0]}, P[0])


@functools.lru_cache(None)
def whorls(w, h, radius, seed):
    """Burn scars that sweep around the middle like the arms of a whirl and curl up at their ends like ferns, tongues lick out of
    them: lines of (x, y, thickness, t)."""
    rnd = random.Random(seed); mx, my = w / 2, h / 2; lines = []; count = 10
    for n in range(count):
        a0 = TAU * (n + rnd.uniform(-.28, .28)) / count; r0 = radius * (rnd.uniform(.08, .2) if n % 2 else rnd.uniform(.36, .5)); pitch = rnd.uniform(.34, .5); reach = radius * (rnd.uniform(.5, .64) if n % 2 else rnd.uniform(.84, .97)); thick = rnd.uniform(1.5, 2.3)
        at = []; turn = 0; r = r0
        while r < reach: at.append((math.cos(a0 + turn) * r, math.sin(a0 + turn) * r)); turn += 1.4 / r; r = r0 * math.exp(pitch * turn)
        arm = len(at); x, y = at[-1]; way = math.atan2(y - at[-2][1], x - at[-2][0]); bend = rnd.uniform(8, 11) * min(1, radius / 80)
        while bend > 1.5: way += 1.2 / bend; x += math.cos(way) * 1.2; y += math.sin(way) * 1.2; at.append((x, y)); bend *= .955          # the tip curls up
        line = []; t = r0
        for i, (x, y) in enumerate(at):
            if i: t += math.hypot(x - at[i - 1][0], y - at[i - 1][1])
            u = i / len(at); wide = .45 + thick * math.sin(math.pi * min(1, u * 1.05 + .03)) ** .8 * (.35 + 1.1 * soft(i / 7, n * 7, 3)) * min(1, radius / 70)
            line.append((mx + x, my + y * FLAT, wide, t))
        lines.append(line); i = int(arm * .22)
        while i < arm - 6 and radius > 50:          # tongues that lick outwards and are swept back
            x, y = at[i]; way = math.atan2(at[i + 1][1] - y, at[i + 1][0] - x) - rnd.uniform(1.9, 2.4); long = rnd.uniform(6, 13); curl = rnd.uniform(.5, 1.1)
            lines.append([(mx + x + math.cos(way + curl * g / 7) * long * g / 7, my + (y + math.sin(way + curl * g / 7) * long * g / 7) * FLAT, max(.42, line[i][2] * .62 * (1 - g / 7.5)), line[i][3] + g * 1.5) for g in range(8)])
            i += int(rnd.uniform(9, 17))
    return lines


@functools.lru_cache(None)
def scorch(w, h, radius, seed):
    """How much the ground is charred: along the scars, torn by noise. And how far from the middle that scar is there."""
    g = Field(w, h); fat = 9 * min(1, radius / 70)
    for n, line in enumerate(whorls(w, h, radius, seed)):
        for x, y, wide, t in line[::3]: g.stamp(x, y, fat * (.5 + .5 * min(1, wide / 1.6)), t, 0, 0)
    return [(-9, 0) if d > 1 else (.3 - d / fat * 1.1 + .8 * (soft(i % w / 7, i // w / 5, seed + 1) - .5) + .5 * (soft(i % w / 2.6, i // w / 2.2, seed + 2) - .5), t) for i, (d, t) in enumerate(zip(g.d, g.t))]


def plasma_web(frame, size=(200, 144), radius=98, seed=6):
    """Scorched ground with burn scars that curl up and glow from violet to orange. 0-3 they spread, 4-7 the glow runs along them, 8-9 they cool."""
    w, h = size; lines = whorls(w, h, radius, seed); far = max(line[-1][3] for line in lines) + 2; grown = far * (.3, .55, .8, 1.02)[frame] if frame < 4 else 1e9; cool = frame - 7 if frame > 7 else 0
    pulse = far * (.12 + .25 * (frame - 4)) if 4 <= frame < 8 else None; band = far * .2; P = PLASMA; F = FLAME; f = Field(w, h)
    for n, line in enumerate(lines):
        for (ax, ay, ar, at), (bx, by, br, bt) in zip(line, line[1:]): f.line((ax, ay), (bx, by), ar, br, at, bt, 0, n, grown)
    im = Image.new("RGBA", size); p = im.load(); burnt = scorch(w, h, radius, seed)
    for y in range(h):
        for x in range(w):
            i = y * w + x; d = f.d[i]; black, where = burnt[i]
            if d > 1:
                if black > .42 and where < grown - 4: p[x, y] = CHAR[0] if black > 1.0 and noise(x, y, 4) < .4 else veil(CHAR[1], 170) if black > .66 else veil(CHAR[0], 110)
                continue
            rr = f.r[i]; t = f.t[i]; deep = -d
            if d > 0: p[x, y] = CHAR[0]; continue
            tone = 3 if deep > 1.6 else 2 if deep > .8 or (rr < 1.1 and deep > .45) else 1
            if frame < 4 and t > grown - 9: tone = min(4, tone + 2)
            elif frame < 4 and t > grown - 20: tone = min(4, tone + 1)
            if pulse is not None:
                ahead = frac((t - pulse) / far)          # the glow runs outwards and comes again
                if ahead > 1 - band / far: tone = min(4, tone + (2 if ahead > 1 - band / far * .5 else 1))
            if cool == 1: p[x, y] = (F[0], F[1], F[2], F[2], F[3])[tone]
            elif cool == 2: p[x, y] = CHAR[0] if tone < 2 or noise(x, y, 7) < .6 else F[1]
            else: p[x, y] = (F[1], F[2], P[2], P[3], P[5])[tone]
    for n, line in enumerate(lines):          # sparks where the glow runs, embers when it cools
        x, y, _, t = line[-1]
        if t > grown: continue
        if pulse is not None and frac((t - pulse) / far) > .75 and n % 2 == frame % 2: spark(p, size, int(x), int(y) - 2, n % 3 == 0, P[3])
        elif frame < 4 and t > grown - 24: spark(p, size, int(x), int(y) - 1, True, P[3])
        elif cool and noise(n, frame, 3) < .5: spark(p, size, int(x), int(y) - 2 * cool, False, F[2])
    return tidy(im, 3)


def plasma_hit(frame):
    w = h = 36; size = (w, h); m = 18; P = PLASMA; F = FLAME; im = Image.new("RGBA", size); p = im.load()
    torn_ring(p, size, m, m, (4, 8, 11.5, 14, 15.5)[frame], (2.6, 2.8, 2.4, 1.9, 1.3)[frame], (F[1], F[2], F[3]), 3 + frame // 2, (.8, .72, .62, .52, .4)[frame], 9)
    star = (9, 14, 10, 5, 0)[frame]
    for y in range(h):
        for x in range(w):
            dx, dy = x + .5 - m, y + .5 - m; deep = max(star_ray(dx, dy, star, 2.4), star_ray((dx + dy) * .707, (dx - dy) * .707, star * .62, 2.4)); r = math.hypot(dx, dy)
            if star and (deep > 2.4 or r < star * .28): p[x, y] = P[5]
            elif star and (deep > 1.1 or r < star * .4): p[x, y] = P[4]
            elif star and (deep > 0 or r < star * .5): p[x, y] = P[3] if frame < 3 else P[2]
    rnd = random.Random(frame + 3)
    for n in range((0, 5, 5, 4, 3)[frame]):
        a = TAU * n / 5 + .5 + frame * .3; r0 = (0, 5, 8, 10, 12)[frame]; r1 = (0, 12, 15, 16, 16.5)[frame]; a1 = a + rnd.uniform(-.4, .4)
        line = jag((m + math.cos(a) * r0, m + math.sin(a) * r0), (m + math.cos(a1) * r1, m + math.sin(a1) * r1), rnd, 2.2, 2) + [(m + math.cos(a1) * r1, m + math.sin(a1) * r1)]
        trace(p, size, line, P[5] if frame < 4 else P[4], P[3] if frame < 4 else P[2])
    return edged(tidy(im, 2), {F[1]: F[0], F[2]: F[0], F[3]: F[0]}, P[0])


def plasma_arc(frame):
    """A spark that flies off: a short crooked arc with a glowing head."""
    w = h = 16; size = (w, h); P = PLASMA; im = Image.new("RGBA", size); p = im.load(); rnd = random.Random(frame * 5 + 2); a = TAU * frame / 4 + .4
    ends = (8 - math.cos(a) * 5.5, 8 - math.sin(a) * 5.5), (8 + math.cos(a) * 5, 8 + math.sin(a) * 5); line = jag(*ends, rnd, 3.2, 2) + [ends[1]]
    trace(p, size, line, P[5], P[3]); c = line[2]; e = (clamp(c[0] + rnd.uniform(-5, 5), 2, 13), clamp(c[1] + rnd.uniform(-5, 5), 2, 13)); trace(p, size, [c, e], P[4], None)
    x, y = int(ends[1][0]), int(ends[1][1])
    for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1)): put(p, size, x + i, y + j, FLAME[3], True)
    put(p, size, x, y, WHITE, True)
    return edged(im, {FLAME[3]: FLAME[1]}, P[1])


# Petal Storm ----------------------------------------------------------------------------------------------------------------------
PETAL = (PINK[1], PINK[2], PINK[3])
PALE = (PINK[2], PINK[3], PINK[4])
BLADE = (LEAF[1], LEAF[2], LEAF[3])
LINES = {LEAF[1]: LEAF[0], LEAF[2]: LEAF[0], LEAF[3]: LEAF[0]}


def petal(p, size, x, y, angle, long, wide, tones, sharp=False):
    """A petal whose round end points along its angle, a leaf if it is sharp. tones: its foot, its body, its light side."""
    c, s = math.cos(angle), math.sin(angle); far = long / 2 + 1
    for py in range(int(y - far), int(y + far) + 2):
        for px in range(int(x - far), int(x + far) + 2):
            dx, dy = px + .5 - x, py + .5 - y; u, v = dx * c + dy * s, -dx * s + dy * c; q = u / long + .5
            if not 0 <= q <= 1: continue
            half = wide / 2 * math.sin(math.pi * (q if sharp else q ** 1.5)) ** (.9 if sharp else .7) + .15
            if abs(v) <= half: put(p, size, px, py, tones[0] if q < .24 or (sharp and abs(v) < .5 and q < .8) else tones[2] if dx + dy < -.4 else tones[1], True)


def petal_swirl(frame, k=1.0):
    """A small whirl of petals and leaves around a bright core. The inner ones run faster, all are back in place after six pictures."""
    side = round(36 * k); size = (side, side); m = side / 2; im = Image.new("RGBA", size); p = im.load(); turn = frame / 6
    for count, hop, far, long, phase in ((3, 1, 5.6, 5, .3), (5, 1, 9.8, 5.6, 1.1), (8, 2, 14, 5.6, 2)):
        for n in range(count):          # the way each one came
            a = phase + TAU * (n + hop * turn) / count
            for q in range(1, 11):
                b = a - q * .65 / far; r = (far + q * .05) * k; x, y = int(m + math.cos(b) * r), int(m + math.sin(b) * r * .92)
                if p[x, y][3] == 0: p[x, y] = PINK[4] if q < 5 else PINK[3] if q < 8 else veil(PINK[2], 170)
    for count, hop, far, long, phase in ((3, 1, 5.6, 5, .3), (5, 1, 9.8, 5.6, 1.1), (8, 2, 14, 5.6, 2)):
        for n in range(count):
            a = phase + TAU * (n + hop * turn) / count; green = count == 8 and n % 2; flutter = .62 + .38 * abs(math.cos(math.pi * (n * 6 + frame * hop) / 6 * (1 if count != 5 else 0) + n + frame * math.pi / 3 * (count == 5)))
            if count == 5: flutter = .6 + .4 * abs(math.cos(a * 2.5))
            elif count == 3: flutter = .6 + .4 * abs(math.cos(a * 1.5))
            else: flutter = .6 + .4 * abs(math.cos(a * 2))
            petal(p, size, m + math.cos(a) * far * k, m + math.sin(a) * far * k * .92, a + math.pi / 2 + .35, long * k, (2.9 if green else 4) * flutter * k, BLADE if green else PALE if count == 3 else PETAL, green)
    for y in range(side):
        for x in range(side):
            dx, dy = x + .5 - m, y + .5 - m; deep = star_ray(dx, dy, (4.6 if frame % 2 else 3.6) * k, 2.2); r = math.hypot(dx, dy)
            if deep > 1 or r < 1.6 * k: p[x, y] = WHITE
            elif deep > 0 or r < 2.6 * k: p[x, y] = POLLEN
    return edged(im, LINES, PINK[0])


@functools.lru_cache(None)
def fountain():
    rnd = random.Random(12); out = []
    for n in range(42): out.append((rnd.uniform(-3.4, 3.4), rnd.uniform(9, 20), rnd.uniform(0, TAU), rnd.uniform(.8, 1.5) * rnd.choice((-1, 1)), rnd.random(), rnd.uniform(4.6, 6.4)))
    return out


def petal_burst(frame):
    """The whirl bursts: a fountain of petals shoots up, opens and rains down."""
    w = h = 48; size = (w, h); im = Image.new("RGBA", size); p = im.load(); t = frame + .5; bx, by = 24, 45
    if frame < 5:          # the jet of light they ride on
        high = (9, 19, 25, 22, 12)[frame]
        for q in range(high):
            u = q / high; half = (2.6 - 1.9 * u) * (1 if frame < 3 else .6) + .4; x0 = bx + 1.6 * math.sin(q / 4 + frame)
            for x in range(int(x0 - half), int(x0 + half) + 1): put(p, size, x, by - q, WHITE if abs(x - x0) < half * .4 and frame < 3 else veil(PINK[4], 170) if u < .6 else veil(PINK[3], 150))
    for n, (vx, vy, a, spin, kind, long) in enumerate(fountain()):
        if frame == 0 and n > 14 or frame == 6 and n % 4 == 0: continue
        x = bx + vx * t * (1 + .03 * t); y = by - vy * t + 2.5 * t * t
        if y > by - 1 or y < 3 or not 3 < x < w - 4: continue
        green = kind < .25; flutter = .55 + .45 * abs(math.cos(a + frame * 1.3))
        petal(p, size, x, y, a + spin * frame, long * (.8 if frame == 0 else 1), (3 if green else 4.3) * flutter, BLADE if green else PALE if kind > .75 else PETAL, green)
    for n in range(-3, 4):          # what lies at its foot
        if frame < 6 or n % 2: petal(p, size, bx + n * 2.6 + (noise(n, 3) - .5) * 2, by + .6 - abs(n) * .5 + noise(n, 4) * 1.4, -math.pi / 2 + n * .42, 4.4 + 2.4 * noise(n, 5) - abs(n) * .5, 2.8, BLADE if n % 2 else PETAL, n % 2)
    if frame < 2:
        for y in range(h):
            for x in range(w):
                deep = star_ray(x + .5 - bx, (y + .5 - by + 3) * 1.2, (9, 6)[frame], 2.2)
                if deep > 1.2: p[x, y] = WHITE
                elif deep > 0: p[x, y] = POLLEN
    im = edged(im, LINES, PINK[0]); p = im.load()
    for n in range((2, 4, 6, 7, 7, 6, 5)[frame]): x = bx + (noise(n, 1) - .5) * (10 + frame * 5.5); y = by - 4 - noise(n, 2) * (10 + frame * 4.5) + max(0, frame - 4) * 5; spark(p, size, int(x), int(y), (n + frame) % 3 == 0, POLLEN)
    return im


FLOWER = (".ddd./dlpld/dpypd/dlppd/.ddd.", ".dd../dlpd./dpypd/.dlpd/..dd.", ".dd./dlpd/dppd/.dd.", "dd./dlpd/.dd.")
TONE = {"d": PINK[0], "p": PINK[2], "l": PINK[4], "y": POLLEN, "r": PINK[1]}


def bloom(p, size, x, y, kind, dark=False):
    rows = FLOWER[kind].split("/"); ox, oy = x - len(rows[0]) // 2, y - len(rows) // 2
    for j, row in enumerate(rows):
        for i, c in enumerate(row):
            if c != ".": put(p, size, ox + i, oy + j, PINK[1] if dark and c == "p" else PINK[3] if dark and c == "l" else TONE[c], True)


@functools.lru_cache(None)
def spiral_field(w, h, radius, seed):
    """What does not move: for every pixel where it lies on the spiral the wind has blown: which arm, how far along it, how far inside."""
    mx, my = w / 2, h / 2; k = radius / 73; out = []
    for y in range(h):
        for x in range(w):
            dx, dy = x + .5 - mx, (y + .5 - my) / FLAT; r = math.hypot(dx, dy) / k; a = math.atan2(dy, dx)
            if r < 2.5: out.append(None); continue
            lr = math.log(r / 8); arm = a - 2.2 * lr; along = 2.2 * a + lr          # the arms and what runs across them
            inside = 1 - r / (73 * (.84 + .3 * soft(x / 13 + 7, y / 13, seed)))
            if inside < 0: out.append(None); continue
            blade = loopy(along * 10 / (2.2 * TAU), arm * 44 / TAU, seed + 1, 10, 44) * .7 + loopy(along * 20 / (2.2 * TAU), arm * 88 / TAU, seed + 2, 20, 88) * .3
            out.append((r, arm, .5 + .5 * math.cos(3 * arm + 1), blade + .5 * min(inside, .25) + .2 * clamp((r - 5) / 12) - .32, inside))
    return out


def petal_web(frame, size=(150, 108), radius=73, seed=8):
    """Grass that a whirlwind has blown flat in a spiral, blossoms and petals drift along its three arms. 0-3 it spreads, 4-7 loop, 8-9 it goes."""
    w, h = size; field = spiral_field(w, h, radius, seed); k = radius / 73; mx, my = w / 2, h / 2; grown = (.3, .55, .8, 1.05)[frame] * 73 if frame < 4 else 1e9; fade = frame - 7 if frame > 7 else 0
    im = Image.new("RGBA", size); p = im.load(); level = .5 + .09 * fade; green = [0.0] * (w * h)
    for i, cell in enumerate(field):
        if cell and cell[0] < grown: green[i] = cell[3] - .1 * (cell[2] > .8)
    for y in range(1, h - 1):
        for x in range(1, w - 1):
            i = y * w + x; v = green[i]
            if not v: continue
            r, arm, band, _, inside = field[i]
            if v > level: p[x, y] = LEAF[0] if min(green[i - 1], green[i + 1], green[i - w], green[i + w]) <= level else LEAF[3] if v > level + .13 and green[i - w] < v else LEAF[2] if v > level + .05 else LEAF[1]
            elif band > .74 and noise(x // 2, y // 2, 3) < (.3, .2, 0)[fade] * (.5 + band) and inside > .04: p[x, y] = PINK[3] if noise(x // 2, y // 2, 5) < .5 else PINK[2]
    shift = frame % 4 / 2
    for arm in range(3):          # blossoms drift along the arms
        for n in range(-2, round(66 * k / 4.6)):
            r = 9 + (n + shift) * 4.6
            if r < 7 or r > min(grown - 3, 69): continue
            sway = (soft(r / 7, arm * 9, 4) - .5) * 15 + (5.5 if n % 2 else -5.5) * (soft(r / 9, arm * 5, 6)); a = (TAU * arm / 3 - 1 / 3) + 2.2 * math.log(r / 8) + sway / r
            x, y = int(mx + math.cos(a) * r * k), int(my + math.sin(a) * r * k * FLAT); cell = field[y * w + x] if 2 < x < w - 3 and 2 < y < h - 3 else None
            if not cell or cell[4] < .05 or (fade and noise(n, arm, fade) < .34 * fade): continue
            bloom(p, size, x, y, (n + arm) % 2 if k > .7 else 2 + n % 2, n % 4 == 1)
            if n % 2 and r < grown - 9: x2, y2 = int(mx + math.cos(a + .13) * (r + 2.5) * k), int(my + math.sin(a + .13) * (r + 2.5) * k * FLAT); bloom(p, size, x2, y2, 2 + (n + arm) % 2, n % 3 == 0)
    for n in range(round(14 * k) if frame >= 2 else 0):          # light in the middle and on the blossoms
        a = TAU * noise(n, 2) + frame * .5; r = (4 + 62 * noise(n, 3)) * k
        if r < grown and (n + frame) % 3 == 0 and not (fade == 2 and n % 2): spark(p, size, int(mx + math.cos(a) * r), int(my + math.sin(a) * r * FLAT), n % 4 == 0, POLLEN)
    if frame < 8:
        for y in range(int(my) - 5, int(my) + 6):
            for x in range(int(mx) - 6, int(mx) + 7):
                deep = star_ray(x + .5 - mx, (y + .5 - my) / FLAT, (5, 6.5, 6, 4.5, 4.5, 5.5, 4.5, 5.5)[frame], 2.4)
                if deep > 1.2: p[x, y] = WHITE
                elif deep > 0: p[x, y] = POLLEN
    return tidy(im, 3)


def pictures():
    """name: (cells, directions, pictures per second, loops, varied)"""
    return {
        "thunderhead": ([thunderhead(i) for i in range(10)], 1, 9), "tempest_bolt": ([tempest_bolt(i) for i in range(7)], 1, 17), "tempest_web": ([tempest_web(i) for i in range(10)], 1, 12),
        "blizzard": ([blizzard(d, i) for d in range(16) for i in range(4)], 16, 14, True), "frost_trail": ([frost_trail(i) for i in range(7)], 1, 8), "whiteout_hit": ([whiteout_hit(i) for i in range(5)], 1, 15),
        "plasma": ([plasma(i) for i in range(6)], 1, 14, True), "plasma_web": ([plasma_web(i) for i in range(10)], 1, 12), "plasma_hit": ([plasma_hit(i) for i in range(5)], 1, 15), "plasma_arc": ([plasma_arc(i) for i in range(4)], 1, 16, True),
        "petal_swirl": ([petal_swirl(i) for i in range(6)], 1, 14, True), "petal_burst": ([petal_burst(i) for i in range(7)], 1, 14), "petal_web": ([petal_web(i) for i in range(10)], 1, 11),
    }


def solid(im): return im.point([*range(256)] * 3 + [255 if a else 0 for a in range(256)])
def cropped(im): return im.crop(im.getbbox())


def icons():
    """For cards and lists, at most 48 pixels wide and high."""
    cloud = cropped(thunderhead(5, .32)); bolt = cropped(tempest_bolt(3).crop((0, 64, 40, 96)))
    tempest = Image.new("RGBA", (48, 48)); tempest.alpha_composite(bolt, ((48 - bolt.width) // 2, 48 - bolt.height)); tempest.alpha_composite(cloud, ((48 - cloud.width) // 2, 0))
    white = Image.new("RGBA", (48, 44)); white.alpha_composite(cropped(blizzard(15, 1)), (0, 0)); hit = cropped(whiteout_hit(1)); white.alpha_composite(hit.crop((0, 0, min(hit.width, 22), hit.height)), (26, 44 - hit.height))
    return {"ELECTRIC+FLYING": solid(cropped(tempest)), "FLYING+ICE": solid(cropped(white)), "ELECTRIC+FIRE": solid(cropped(plasma(1, .9))), "FLYING+GRASS": solid(cropped(petal_swirl(1, 1.3)))}
