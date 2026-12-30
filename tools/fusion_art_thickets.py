"""Four thickets, drawn in the style of the world tree and the volcano: the Fairy Thorn (fairy and grass), the Shadow Thorn (dark and
grass), the Stone Garden (grass and rock) and the Overgrown (grass and normal).

Each has a green of its own: mint with glowing pink, black wood with a violet rim, moss on warm grey stone, three calm leaf greens.
All of them are drawn by this file, nothing comes from the games."""
import functools, math, pathlib, random, sys
from PIL import Image

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

from fusion_art import lerp, noise, outlined, ramp, smooth
from fusion_art_tree import Field, put, spark, tidy
from fusion_art_spirits import soft, veil
from fusion_art_wilds import clamp, lobed, stage
from fusion_art_currents import lit_tone

TAU = math.tau
NONE = (0, 0, 0, 0)
WHITE = (255, 255, 255, 255)
FLAT = .72           # the ground is seen from above at an angle: this much as high as wide


def blank(w, h): im = Image.new("RGBA", (w, h)); return im, im.load()
def frac(v): return v - math.floor(v)


def run(f, points, radii, z=0.0, kind=0, bend=8, part=1.0, fine=.5):
    """A strand along a soft line, `radii` from its beginning to its end, of which only the first `part` has grown. Gives back the line."""
    line = smooth(points, bend) if len(points) > 2 else list(points); n = len(line) - 1; line = line[:max(2, round(n * part) + 1)]; last = None
    for i, at in enumerate(line):
        u = i / n; q = u * (len(radii) - 1); j = min(int(q), len(radii) - 2); r = lerp(radii[j], radii[j + 1], q - j)
        if part < 1: r = min(r, .45 + (len(line) - 1 - i) * .3)          # young wood is thin at its end
        if last: f.line(last[0], at, last[1], r, last[2], u * 100, z, kind, fine=max(fine, min(last[1], r) * .3))
        last = (at, r, u * 100)
    return line


def blade(f, base, tip, wide, z, kind, skew=1.0, bend=0.0, least=.4, fine=.5):
    """A leaf from its base to its tip. `skew` above 1: widest near the tip. Field.t runs from 0 to 100 along it."""
    (ax, ay), (bx, by) = base, tip; long = math.hypot(bx - ax, by - ay) or 1; nx, ny = -(by - ay) / long, (bx - ax) / long; n = max(2, math.ceil(long / fine))
    for i in range(n + 1):
        u = i / n; s = math.sin(math.pi * u); f.stamp(ax + (bx - ax) * u + nx * bend * s, ay + (by - ay) * u + ny * bend * s, max(least, wide * max(0, math.sin(math.pi * u ** skew)) ** .7), u * 100, z, kind)


def glazed(p, f, tones, alpha=255, keep=None):
    """Colours what the field holds, lit from the upper left. tones[kind]: line, shade, body, light, rim."""
    w = f.w
    for i, d in enumerate(f.d):
        if d > 0 or f.id[i] not in tones or (keep and not keep(i % w, i // w)): continue
        c = tones[f.id[i]][lit_tone(f, i)]; p[i % w, i // w] = c if alpha == 255 else veil(c, alpha)


def pasted(im, piece, x, y):
    """Lays a small picture over a large one, its upper left corner at x y."""
    im.paste(piece, (round(x), round(y)), piece.point([0] * 768 + [255 if a else 0 for a in range(256)]).getchannel("A"))


# Fairy thorn ----------------------------------------------------------------------------------------------------------------------
MINT = ramp("0e4a40 1c8c68 48c890 90ecb8 dcffe4")          # line, shade, body, light, rim
FERN = ramp("0e4a40 188058 34b078 78e0a0 c8ffd8")
ROSE = ramp("7a1050 c42c7c f060a4 ff9ccc ffe2f2")
PINK = (255, 170, 216, 255)
STEMS = ((((0, 0), (-9, -26), (-8, -52), (2, -70), (13, -75)), 7.6), (((1, 0), (8, -20), (17, -36), (22, -50)), 6.6),
         (((-1, 0), (-6, -18), (-17, -30), (-23, -43)), 6.2), (((0, 0), (3, -26), (2, -44), (-2, -56)), 5.6))
BLOOM = (0, 0, .3, .5, 1.12, 1, 1, 1, .9, .78, .6, 0)          # how far the roses have opened
SHOOT = (.3, .56, .82, 1, 1, 1, 1, 1, 1, 1, 1, 1)
WILT = (0, 0, 0, 0, 0, 0, 0, 0, .25, .5, .75, 1)


def rose(p, size, cx, cy, r, turn=0.0, bright=False, tones=ROSE):
    """A rose seen from the front: petals that wind around its heart."""
    for y in range(int(cy - r - 2), int(cy + r + 3)):
        for x in range(int(cx - r - 2), int(cx + r + 3)):
            dx, dy = x + .5 - cx, y + .5 - cy; a = math.atan2(dy, dx); d = math.hypot(dx, dy * 1.08); rim = r * (1 + .09 * math.sin(5 * a + turn * 3))
            if d > rim + 1: continue
            if d > rim: put(p, size, x, y, tones[0], True); continue
            s = frac(d / max(1.6, r * .4) + a / TAU + turn)
            if d < r * .2: c = tones[4] if bright else tones[1]
            elif s < .24 and r > 3: c = tones[4] if bright and d < r * .6 else tones[1] if d > r * .5 else tones[0]
            else: c = tones[4] if bright and dx + dy < 0 else tones[3] if dx + dy < -r * .2 else tones[2]
            put(p, size, x, y, c, True)


def fairy_rose(frame, k=1.0):
    """A slender rose bush shoots up in a bow, its roses open and glow, the petals fly off and it wilts to glitter."""
    w, h = round(64 * k), round(88 * k); im, p = blank(w, h); size = (w, h); cx, base = w / 2, h - 3 * k; shoot, wilt, bloom = SHOOT[frame], WILT[frame], BLOOM[frame]
    f = Field(w, h); heads = []; sway = (0, 0, 0, 0, 1.5, -1, .6, 0, 0, 0, 0, 0)[frame]
    for j, (points, r) in enumerate(STEMS):
        n = len(points) - 1; pts = [(cx + (x * (1 + .2 * wilt * i / n) + sway * (i / n) ** 2) * k, base + y * (1 - .34 * wilt * (i / n) ** 1.5) * k) for i, (x, y) in enumerate(points)]
        line = run(f, pts, [2.1 * k, 1.6 * k, 1.2 * k, .9 * k], j * .1, 1, 10, shoot); heads.append((line[-1], r * k)); m = len(line)
        for q in range(7, m - 4, 7):          # thorns and leaves to both sides in turn
            (x, y), (bx, by) = line[q], line[q + 1]; side = 1 if (q // 7 + j) % 2 else -1; long = math.hypot(bx - x, by - y) or 1; nx, ny = -(by - y) / long * side, (bx - x) / long * side
            if (q // 7) % 2 == j % 2 and wilt < 1: blade(f, (x + nx, y + ny), (x + nx * 8.5 * k + 1, y + ny * 7 * k - 3 * k + wilt * 5 * k), 2.3 * k, 1 + j * .1, 2, 1.2, side * 1.2)
            else: f.line((x, y), (x + nx * 3.4 * k, y + ny * 3.4 * k - k), .9 * k, .3, 0, 0, j * .1, 1)
    for j in range(5):          # a tuft at its foot, so that it does not stand on a cut
        a = -math.pi / 2 + (j - 2) * .62; long = (9, 13, 8, 12, 10)[j] * k * min(1, shoot + .3)
        blade(f, (cx + (j - 2) * 1.5 * k, base + 1), (cx + (j - 2) * 1.5 * k + math.cos(a) * long, base + 1 + math.sin(a) * long * .8 + wilt * 3), 1.9 * k, 2 + j * .1, 2, .8, (j - 2) * .6)
    gone = (0, 0, 0, 0, 0, 0, 0, 0, .12, .34, .6, 1)[frame]
    def kept(x, y): return noise(x // 2, y // 2, 31) >= gone
    glazed(p, f, {1: MINT, 2: FERN}, 255 if frame < 10 else 170, kept)
    for j, ((x, y), r) in enumerate(heads):
        if not bloom:          # a bud at the tip of the shoot
            if r > 4 * k: put(p, size, int(x), int(y) - 1, ROSE[2], True); put(p, size, int(x), int(y) - 2, ROSE[3], True)
            continue
        if frame >= 10 and j % 2: continue
        rose(p, size, x, y - 1, max(2.2, r * bloom), j * .3 + frame * .04, frame == 4)
    rnd = random.Random(frame * 3 + 7)
    if frame == 4:          # they open with a flash
        for (x, y), r in heads:
            for n in range(5): a = TAU * (n + rnd.random()) / 5; spark(p, size, int(x + math.cos(a) * (r + 4 * k)), int(y - 1 + math.sin(a) * (r + 4 * k)), n % 2 == 0, PINK)
    for n in range((0, 0, 0, 0, 3, 7, 9, 9, 8, 6, 3, 0)[frame] if k > .8 else 0):          # petals fly off
        (x, y), r = heads[n % 4]; a = TAU * noise(n, 3) - .4; far = (frame - 3.4) * (3.2 + 2.6 * noise(n, 5)) * k; px, py = int(x + math.cos(a) * far + far * .35), int(y + math.sin(a) * far * .7 - far * .25 + max(0, frame - 7) ** 2 * .9)
        if not (2 <= px < w - 3 and 2 <= py < h - 3): continue
        flip = (frame + n) % 3
        for i, j, c in (((0, 0, 3), (1, 0, 2), (0, 1, 2), (1, 1, 1), (2, 1, 0), (1, 2, 0)), ((0, 0, 3), (1, 0, 3), (2, 0, 2), (1, 1, 1), (2, 1, 0)), ((0, 0, 2), (0, 1, 3), (1, 1, 2), (1, 2, 1), (0, 2, 0)))[flip]: put(p, size, px + i, py + j, ROSE[c], True)
    if frame >= 8:          # glitter where it was
        for n in range((0, 6, 11, 14, 12)[frame - 7] if k > .8 else 3):
            (x, y), r = heads[n % 4]; u = noise(n, 9, frame // 2); gx, gy = lerp(cx, x, u) + (noise(n, 4, frame) - .5) * 16 * k, lerp(base, y, u) + (noise(n, 5, frame) - .5) * 12 * k - (frame - 8) * 1.5
            if 2 < gx < w - 3 and 2 < gy < h - 3: spark(p, size, int(gx), int(gy), frame >= 10 or noise(n, frame, 6) < .5, PINK if n % 3 else MINT[3])
    return tidy(im, 3 if frame >= 9 else 2)


def rose_petal(frame):
    """A petal that turns over as it flies."""
    w, h = 18, 16; im, p = blank(w, h); turn = TAU * frame / 6; tilt = .5 + .5 * math.sin(turn); c, s = math.cos(tilt), math.sin(tilt); thin = math.cos(turn); high = max(1.5, 5.6 * abs(thin)); under = thin < 0
    def level(x, y):
        dx, dy = x + .5 - 9, y + .5 - 8; u, v = dx * c + dy * s, -dx * s + dy * c; uu = u / 6.6
        if abs(uu) >= 1: return -1, u, v
        return 1 - abs(v) / (max(1.2, high) * math.sqrt(1 - uu * uu) * (1 - .32 * uu)), u, v
    for y in range(h):
        for x in range(w):
            e, u, v = level(x, y)
            if e <= 0: continue
            rim = any(level(x + i, y + j)[0] <= 0 for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1)))
            p[x, y] = ROSE[0] if rim and (v > 0 or high < 2.4) else (ROSE[1] if e < .5 else ROSE[2]) if under else ROSE[4] if e > .55 and v < 0 and high > 3 else ROSE[3] if v < .5 or rim else ROSE[2]
    return im


LAWN = ramp("0c3c30 147048 2ca058 7cd468 d0f890")
CAPS = (ramp("5a1048 b82c78 ec5c9c ff9cc4 ffe4f0"), ramp("0c4444 1c9080 48d0a8 a0f4d0 ecfff4"), ramp("5c3c10 d08820 f8c040 ffe890 fffbe0"))
STALK = ((255, 246, 220, 255), (226, 198, 176, 255))
GLOW = (255, 252, 196, 255)
MIST = ((208, 226, 255, 110), (255, 238, 250, 150))          # a veil in two steps, the outer one coloured so that it shows on snow


def ring_far(a): return 79 * (1 + .12 * math.sin(2 * a + .8) + .07 * math.sin(3 * a + 2.1) + .04 * math.sin(5 * a + .3))


@functools.lru_cache(None)
def ring_parts(size, seed):
    """An uneven arc of dark lush grass that is open at one side. Per pixel how far out it lies (1 = on the arc), how far along the arc
    (0 to 1, None in the gap), and three kinds of noise. Then where the mushrooms and the flowers stand."""
    w, h = size; mx, my = w / 2, h / 2 + 4; rnd = random.Random(seed); gap, open_ = 1.0, .42; cells = []
    for y in range(h):
        for x in range(w):
            dx, dy = x + .5 - mx, (y + .5 - my) / FLAT; a = math.atan2(dy, dx); q = math.hypot(dx, dy) / ring_far(a); s = ((a - gap - open_) % TAU) / (TAU - 2 * open_)
            cells.append((q, s if s <= 1 else None, soft(x / 5 + seed, y / 4, seed + 1), soft(x / 1.6, y / 3.6, seed + 2), soft(x / 8, y / 6, seed + 3)) if q < 1.4 else None)
    shrooms = []
    for i in range(11):
        s = (i + .2 + .6 * rnd.random()) / 11; a = gap + open_ + s * (TAU - 2 * open_); far = ring_far(a) * (1 + rnd.uniform(-.07, .07)); big = rnd.choice((1.5, 1.9, 1.2, 2.2, 1.0)) * (.6 + .4 * math.sin(math.pi * s) ** .5)
        shrooms.append((mx + math.cos(a) * far, my + math.sin(a) * far * FLAT, big, 0 if i % 3 else 1, s))
        if rnd.random() < .6: a += rnd.choice((-1, 1)) * .07; far *= rnd.choice((.9, 1.1)); shrooms.append((mx + math.cos(a) * far + 2, my + math.sin(a) * far * FLAT + 1, big * .55, rnd.choice((0, 1, 2)), s))
    flowers = []
    for i in range(22): a = TAU * rnd.random(); far = ring_far(a) * (rnd.uniform(.15, .7) if i % 3 == 0 else rnd.uniform(.86, 1.14)); flowers.append((int(mx + math.cos(a) * far), int(my + math.sin(a) * far * FLAT), i))
    return cells, sorted(shrooms, key=lambda m: m[1]), flowers


def mushroom(big, kind, lit):
    """A small mushroom seen from the side, with its line."""
    half, high, stalk = max(2, round(4.2 * big)), max(2, round(3.4 * big)), max(1, round(3.6 * big)); w, h = half * 2 + 3, high + stalk + 3; im, p = blank(w, h); cx = w // 2; tones = CAPS[kind]
    for y in range(stalk + 1):
        for x in (range(cx - 1, cx + 1) if half > 3 else (cx,)): p[x, h - 2 - y] = STALK[0] if x < cx or half <= 3 else STALK[1]
    for y in range(high):
        e = half * math.sqrt(max(0, 1 - ((high - 1 - y) / high) ** 2)) + .6
        for x in range(w):
            if abs(x - cx + .5) <= e:
                top = y + 1; c = GLOW if lit and y == high - 1 else tones[1] if y == high - 1 else tones[4] if lit and x - cx < -e * .1 and y < high * .6 else tones[3] if x - cx < -e * .25 or (lit and y < high * .5) else tones[2]
                if half > 3 and noise(x // 2, y // 2, kind, int(big * 9)) < .2 and 0 < y < high - 1 and abs(x - cx) < e - 1: c = WHITE
                p[x, top] = c
    return outlined(im, tones[0])


def fairy_ring_web(frame, size=(208, 150), seed=5):
    """A fairy ring: an uneven arc of small glowing mushrooms and flowers in dark soft grass, light mist in its middle."""
    grown, beat, fade = stage(frame, 5, 3); w, h = size; im, p = blank(w, h); cells, shrooms, flowers = ring_parts(size, seed)
    wide = (.3, .55, .8, .95, 1)[frame] if frame < 5 else 1; tall = (0, .3, .55, .8, 1)[frame] if frame < 5 else (1, .62, .34)[fade]; reach = (.34, .62, .86, 1, 1)[frame] if frame < 5 else 1; drift = (beat or 0) * 5 + frame
    for i, cell in enumerate(cells):
        if not cell: continue
        q, s, rough, fine, hole = cell; x, y = i % w, i // w
        if s is not None:          # the arc of grass, thin at both ends
            half = (.15 + .07 * rough) * math.sin(math.pi * s) ** .45 * wide; e = (half - abs(q - 1)) / .2 + (rough - .5) * .5 - (.5 if fade == 2 and fine < .5 else 0)
            if e > 0 and hole > .25 and s < .5 + wide * .5 and s > .5 - wide * .5:
                p[x, y] = LAWN[0] if e < .2 or hole < .29 else LAWN[4] if fine > .86 and e > .4 else LAWN[3] if fine > .68 else LAWN[2] if fine > .4 else LAWN[1]
                if fade == 2: p[x, y] = veil(p[x, y], 170)
                continue
        if q < .86 * reach and not fade:          # mist that lies in the hollow, with holes
            v = soft((x + drift) / 30, y / 15, seed + 20) * .72 + soft((x - drift * .5) / 11, y / 7, seed + 21) * .28 - .43 - max(0, q - .25) * .3 - (1 - reach) * .1
            if v > 0: p[x, y] = MIST[1] if v > .09 else MIST[0]
    if not fade:          # a few tiny lights drift in the mist
        for n in range(7):
            a = TAU * noise(n, seed, 1) + (beat or 0) * .5; far = (.12 + .4 * noise(n, seed, 2)) * reach; x, y = int(w / 2 + math.cos(a) * far * 76), int(h / 2 + 4 + math.sin(a) * far * 52)
            if noise(n, frame, 7) < .75: spark(p, size, x, y, noise(n, frame, 8) < .4, PINK)
    for x, y, n in flowers:          # small flowers, some of them shut
        if cells[y * w + x] and cells[y * w + x][0] > reach * 1.2 or fade == 2: continue
        open_ = (n + (beat or 0)) % 4 != 0 and tall > .5; c = (PINK, WHITE, (255, 236, 150, 255))[n % 3]
        for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1)) if open_ else ((0, -1),): put(p, size, x + i, y + j, c, True)
        put(p, size, x, y, (255, 200, 60, 255) if open_ else c, True); put(p, size, x, y + (2 if open_ else 1), LAWN[0], True)
    for n, (x, y, big, kind, s) in enumerate(shrooms):
        if abs(s - .5) > wide * .5 or tall * big < .3: continue
        lit = beat is not None and (s * 2 - beat / 3) % 1 < .4 or frame == 4
        if lit:          # its light on the ground around it
            for j in range(-3, 4):
                for i in range(-9, 10):
                    if math.hypot(i / (5 + 4.5 * big), j / 3.2) < 1 and 0 <= x + i < w and 0 <= y + j < h:
                        c = p[int(x + i), int(y + j)]; p[int(x + i), int(y + j)] = veil(CAPS[kind][3], 150) if c[3] < 255 else LAWN[4] if c in (LAWN[3], LAWN[2]) else LAWN[3] if c == LAWN[1] else c
        m = mushroom(big * tall, kind, lit); pasted(im, m, x - m.width / 2, y - m.height + 2)
        if lit and big > .9 and noise(n, frame, 3) < .7: spark(p, size, int(x + (noise(n, frame) - .5) * 12), int(y - m.height - 2 - 3 * noise(n, frame, 2)), big > 1.2, CAPS[kind][3])
    return tidy(im)


# Shadow thorn ---------------------------------------------------------------------------------------------------------------------
THORN = ramp("08060e 16101e 281c3a 5c34a4 b880ff")          # line, shade, body, light, rim
NIGHT = ramp("0a0812 1a1426 2a2040 3c2c5c 5a4488")
GLOOM = ((34, 14, 70, 170), (72, 36, 136, 150), (124, 76, 208, 110))
PIT = ((12, 6, 28, 170), (36, 18, 80, 150), (96, 56, 176, 110))
VIOLET = (200, 140, 255, 255)
RIBS = ((-1, 27, 66), (1, 29, 61), (-1, 21, 52), (1, 23, 45), (-1, 14, 36))          # from the back to the front: which side, how far out, how high
CLOSE = (0, 0, 0, .55, 1, .9, 1, .94, 1, 1, 1, 1)
CLAW = (.36, .7, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1)
GONE = (0, 0, 0, 0, 0, 0, 0, 0, .2, .45, .7, .9)


def mound(p, size, cx, by, half, high, seed, tones):
    """Earth thrown up around a foot. Ragged below, thin at its ends."""
    for x in range(max(1, int(cx - half)), min(size[0] - 1, int(cx + half) + 1)):
        e = abs(x + .5 - cx) / half; top = round(by - high * max(0, 1 - e * e) ** .8 * (.35 + .9 * soft(x / 3.3 + seed, seed, seed))); foot = round(by) + (1 if noise(x // 2, seed) < .45 and e < .7 else 0)
        for y in range(top, min(size[1] - 1, foot) + 1): p[x, y] = tones[0] if (y == top and e > .8) or y == foot else tones[4] if y == top else tones[3] if y == top + 1 and noise(x, seed, 3) < .6 else tones[1] if noise(x // 2, y, seed) < .3 else tones[2]


def smoke(p, size, weight, frame, seed, tones=GLOOM):
    """Shadow smoke with holes that rises where `weight` is above 0."""
    w, h = size
    for y in range(1, h - 1):
        for x in range(1, w - 1):
            if p[x, y][3]: continue
            e = weight(x, y)
            if e <= 0: continue
            m = soft(x / 7.5 + 1.2 * math.sin(y / 9 + frame), (y + frame * 6) / 7.5, seed) + .2 * soft(x / 3, (y + frame * 8) / 3.4, seed + 1) - .86 + .4 * min(e, .6)
            if m > 0: p[x, y] = tones[0] if m > .1 else tones[1] if m > .04 else tones[2]


def shadow_thorn(frame, k=1.0):
    """Black thorn branches claw out of the ground from both sides, bend over the target like ribs and close. Then they turn to smoke."""
    w, h = round(72 * k), round(88 * k); im, p = blank(w, h); size = (w, h); cx, base = w / 2, h - 3 * k; close, part, gone = CLOSE[frame], CLAW[frame], GONE[frame]; f = Field(w, h); feet = []
    for i, (side, out, high) in enumerate(RIBS):
        by = base - (4 - i) * 3.2 * k; bx = cx + side * out * k; high *= k; shake = (noise(i, frame, 5) - .5) * (1.6 if 3 <= frame < 8 else 0) * k
        t = lerp(-12, 2 + 2.5 * (i % 3), close) * k; tx = cx - side * t + shake; top = by - high * lerp(1, .9, close)
        pts = [(bx, by), (bx + side * 5 * k, by - .42 * high), (lerp(bx, tx, .5) + side * 3 * k, by - high * lerp(.9, .86, close)), (tx, top + lerp(2, 5, close) * k), (tx - side * lerp(2, 5, close) * k, top + lerp(8, 19, close) * k)]
        line = run(f, pts, [3.6 * k, 3 * k, 2.3 * k, 1.5 * k, .45], i, 1, 10, part); feet.append((bx, by, i))
        for q in range(6, len(line) - 8, 7):          # thorns on their backs
            (x, y), (nx_, ny_) = line[q], line[q + 1]; long = math.hypot(nx_ - x, ny_ - y) or 1; ox, oy = -(ny_ - y) / long * -side, (nx_ - x) / long * -side
            far = 6.6 * k * (1 - q / len(line) * .45); f.line((x, y), (x + ox * far + (nx_ - x) / long * 3 * k, y + oy * far + (ny_ - y) / long * 3 * k), 1.5 * k, .3, 0, 0, i, 1)
    tones = {1: THORN if frame != 3 else (THORN[0], THORN[2], THORN[3], THORN[4], WHITE)}
    glazed(p, f, tones, 255 if frame < 10 else 170, (lambda x, y: noise(x // 2, y // 3, 17) >= gone) if gone else None)
    if frame < 10:
        for bx, by, i in feet: mound(p, size, bx, by + 1, 7.5 * k * min(1, .5 + part), 3.6 * k, i + 2, NIGHT)
    if frame in (3, 4):          # they cut where they meet
        rnd = random.Random(frame)
        for n in range(4 if frame == 3 else 2):
            a = -.9 + n * .7 + rnd.uniform(-.2, .2); mx, my = cx + rnd.uniform(-7, 7) * k, base - (26 + n * 9) * k; long = (9 if frame == 3 else 5) * k
            for s in range(int(-long), int(long) + 1): x, y = int(mx + math.cos(a) * s), int(my + math.sin(a) * s - .03 * s * s); put(p, size, x, y, WHITE if abs(s) < long * .5 else VIOLET, True); put(p, size, x, y + 1, THORN[3], False)
    if frame >= 7: smoke(p, size, lambda x, y: (1 - math.hypot((x - cx) / (31 * k), (y - (base - 34 * k)) / (40 * k))) * (.5 + gone), frame, 3)
    return tidy(im)


BARK = ramp("0c0a12 1c1826 302a3e 544880 9c80e8")
CROW = ramp("06060c 14121e 26243e 44427a")
BIRD = ("..........000...", ".........01210..", ".........02e2bb.", ".........01210b.", "........012210..", ".....000122210..", "...0011223210...", "..01112232210...", ".011122222210...", "0011.0122210....", "00....01110.....", "0......b.b......", ".......b.b......")
LIMBS = (((0, 0), (-4, -22), (5, -42), (-3, -58), (2, -70)), ((3, -44), (-14, -56), (-30, -57), (-42, -69), (-51, -67)), ((-1, -59), (14, -68), (28, -64), (40, -73), (52, -69)),
         ((2, -70), (-6, -84), (-18, -91), (-23, -104)), ((2, -70), (10, -85), (21, -95), (19, -110)), ((2, -29), (13, -36), (20, -33)))
GIRTH = ((7.2, 5.6, 5, 4.4, 3.6), (3.6, 3, 2.3, 1.6, .6), (3.4, 2.9, 2.3, 1.6, .6), (3.4, 2.4, 1.6, .6), (3.2, 2.4, 1.6, .6), (3, 2.4, 1.7))


@functools.lru_cache(None)
def twigs(seed):
    """Crooked twigs on the limbs of the dead tree: the limb they sit on, their points, how thick, when they grow."""
    rnd = random.Random(seed); out = []
    for j, points in enumerate(LIMBS[1:5], 1):
        line = smooth(list(points), 8)
        for u in (.3, .46, .62, .78, .92):
            i = int(u * (len(line) - 1)); (x, y), (bx, by) = line[i], line[min(len(line) - 1, i + 1)]; a = math.atan2(by - y, bx - x) + rnd.choice((-1, 1)) * rnd.uniform(.6, 1.2); long = rnd.uniform(9, 19) * (1.2 - u * .5); pts = [(x, y)]
            for s in range(3): a += rnd.uniform(-.45, .45); x, y = clamp(x + math.cos(a) * long / 3, -55, 55), clamp(y + math.sin(a) * long / 3 - 1, -112, -8); pts.append((x, y))
            out.append((j, pts, 1.7 - u, u))
            if rnd.random() < .7: a += rnd.choice((-1, 1)) * 1.0; out.append((j, [pts[2], (clamp(pts[2][0] + math.cos(a) * 6, -56, 56), clamp(pts[2][1] + math.sin(a) * 6, -113, -8))], .8, u + .1))
    return out


def crow(p, size, x, y, frame, k=1.0):
    """A crow that sits and looks to the right. x y is where its feet stand."""
    tones = {"0": CROW[0], "1": CROW[1], "2": CROW[2], "3": CROW[3], "b": (136, 126, 150, 255), "e": VIOLET}; nod = frame % 6 in (2, 3); caw = frame % 6 == 3
    for j, row in enumerate(BIRD):
        for i, c in enumerate(row):
            if c == ".": continue
            dx, dy = (i + (1 if nod and j < 5 else 0), j + (1 if nod and j < 4 else 0))
            put(p, size, int(x) - 9 + dx, int(y) - 12 + dy, tones[c], True)
    if caw: put(p, size, int(x) + 6, int(y) - 8, tones["b"], True); put(p, size, int(x) + 7, int(y) - 7, tones["b"], True)


def dead_tree(frame, k=1.0):
    """A bare crooked tree. Two violet lights look out of its knothole, a crow sits on it. It falls to smoke."""
    w, h = round(120 * k), round(120 * k); im, p = blank(w, h); size = (w, h); cx, base = w / 2, h - 3 * k; g = (.3, .55, .8, 1)[frame] if frame < 4 else 1; sway = math.sin(TAU * (frame - 4) / 6) if 4 <= frame < 10 else 0
    gone = (.3, .66)[frame - 10] if frame >= 10 else 0; lean = gone * 5
    def at(x, y, j=0, u=0.0): q = -y / 70; return cx + (x + sway * (1.5 * q * q + 1.4 * u * math.sin(j * 1.9 + 1)) + lean * q * q) * k, base + (y + sway * u * 1.2 * math.cos(j * 2.3) + gone * 6 * q) * k
    f = Field(w, h); perch = None
    for j, (points, radii) in enumerate(zip(LIMBS, GIRTH)):
        part = clamp(g * 1.9) if j == 0 else clamp((g - .3) / .5); n = len(points) - 1
        if part > 0: line = run(f, [at(x, y, j, (i / n) ** 2 if j else 0) for i, (x, y) in enumerate(points)], [r * k for r in radii], 10 - j, 1, 8, part); perch = line[int(len(line) * .52)] if j == 2 else perch
    for j, pts, thick, u in twigs(4) if k > .6 else ():
        part = clamp((g - .5 - u * .2) / .3)
        if part > 0: run(f, [at(x, y, j, u + i * .12) for i, (x, y) in enumerate(pts)], [thick * k, thick * .7 * k, .4], 3, 1, 3, part)
    for side, far, low in ((-1, 17, 1), (1, 15, 1), (-1, 9, 2), (1, 21, 0), (1, 7, 2)):          # roots, so that it does not stand on a cut
        run(f, [(cx + side * 3 * k, base - 5 * k), (cx + side * far * .55 * k, base - 2 * k), (cx + side * far * k * min(1, g * 2), base + low * k * .6)], [3.2 * k, 2 * k, .5], 11, 1, 6)
    glazed(p, f, {1: BARK}, 255 if frame < 11 else 170, (lambda x, y: noise(x // 2, y // 3, 23) >= gone) if gone else None)
    if 3 <= frame < 10 and k > .6:          # the knothole and what looks out of it
        hx, hy = at(1, -31); blink = frame == 7
        for y in range(-5, 6):
            for x in range(-4, 5):
                if math.hypot(x / 4.2, y / 5.2) < 1: put(p, size, int(hx + x), int(hy + y), BARK[0] if math.hypot(x / 3.2, (y + .5) / 4.2) < 1 else BARK[3] if x + y > 0 else BARK[1], True)
        for side in (-1, 1):
            ex, ey = int(hx + side * 1.6 - .5), int(hy - 1)
            if blink: put(p, size, ex, ey + 1, THORN[3], True)
            else: put(p, size, ex, ey, WHITE if frame != 3 else VIOLET, True); put(p, size, ex, ey + 1, VIOLET, True); put(p, size, ex, ey - 1, THORN[3], True)
    if perch and 4 <= frame < 10: crow(p, size, perch[0], perch[1] - 1.6 * k, frame - 4, k)
    if frame >= 10: smoke(p, size, lambda x, y: (1 - math.hypot((x - cx) / (52 * k), (y - (base - 58 * k)) / (58 * k))) * (.75 + gone * .5), frame, 6)
    return tidy(im)


@functools.lru_cache(None)
def briar(seed, radius=84):
    """Thorny tendrils that start at different places on the rim of the pool of darkness and curl, all about as far. Per tendril its
    points (x, y, how thick, how far along: the pool comes first)."""
    rnd = random.Random(seed); out = []; todo = []
    for i in range(9):
        a = TAU * (i + rnd.uniform(.1, .9)) / 9; far = radius * lobed(a, seed + 1, .5) * rnd.uniform(.7, .86)
        todo.append((math.cos(a) * far, math.sin(a) * far, a + rnd.uniform(-.5, .5), rnd.randint(17, 20), rnd.uniform(2.3, 3), radius * .55, 0, rnd.choice((-1, 1)) * rnd.uniform(.02, .034)))
    while todo:
        x, y, heading, steps, thick, t, depth, curl = todo.pop(0); points = []
        for n in range(steps):
            left = 1 - n / steps; points.append((x, y * FLAT, .5 + thick * left ** .7, t))
            curl *= 1.13 if depth else 1.09; heading += clamp(curl, -.7, .7); x += math.cos(heading) * 2.7; y += math.sin(heading) * 2.7; t += 2.7          # it rolls up towards its end
            if abs(x) > 99 or abs(y * FLAT) > 70: break
            if not depth and n in (4, 9) and rnd.random() < .8: todo.append((x, y, heading - math.copysign(rnd.uniform(.7, 1.1), curl), rnd.randint(8, 11), max(.8, thick * left * .62), t, 1, -math.copysign(.1, curl)))
        if len(points) > 3: out.append(points)
    return out


@functools.lru_cache(None)
def gloom_ground(size, seed):
    """Two kinds of noise per pixel: where the darkness lies and where it has holes."""
    w, h = size; return [(soft(x / 9 + seed, y / 7, seed + 5), soft(x / 4, y / 3, seed + 6)) for y in range(h) for x in range(w)]


def shadow_thorn_web(frame, size=(208, 150), seed=3):
    """A wide flat pool of darkness with uneven lobes. Thorny tendrils creep out of its rim and curl. Violet glints on the thorns."""
    grown, beat, fade = stage(frame, 4, 4); w, h = size; im, p = blank(w, h); mx, my = w / 2, h / 2; tendrils = briar(seed); far = max(pt[3] for t in tendrils for pt in t)
    reach = far * (.24, .5, .76, 1)[frame] if frame < 4 else 1e9; f = Field(w, h); dark = Field(w, h); tips = []
    for n, points in enumerate(tendrils):
        for j, (a, b) in enumerate(zip(points, points[1:])):
            if a[3] > reach: break
            f.line((mx + a[0], my + a[1]), (mx + b[0], my + b[1]), a[2], b[2], a[3], b[3], n, n + 1, grown=reach, fine=.6)
            if j % 2 == 0: dark.stamp(mx + a[0], my + a[1], a[2] * 1.3 + 2.6, a[3])
            if j % 3 == 1 and a[2] > .9 and a[3] < reach - 5:          # thorns to both sides in turn
                dx, dy = b[0] - a[0], b[1] - a[1]; q = math.hypot(dx, dy) or 1; side = 1 if (j // 3 + n) % 2 else -1; nx, ny = -dy / q * side, dx / q * side; long = 2.6 + a[2] * 1.3
                tip = (mx + a[0] + nx * (a[2] + long) + dx / q * 2, my + a[1] + ny * (a[2] + long) * .85 + dy / q * 2); f.line((mx + a[0] + nx * a[2] * .5, my + a[1] + ny * a[2] * .5), tip, 1.1, .3, a[3], a[3], n, n + 1); tips.append(tip)
    ground = gloom_ground(size, seed); pool = 88 * min(1, grown * 1.7); breath = (0, .04, .08, .04)[beat] if beat is not None else 0
    for i, d in enumerate(dark.d):          # the darkness: a pool in the middle and a shadow under every tendril
        x, y = i % w, i // w; rough, fine = ground[i]; dx, dy = x + .5 - mx, (y + .5 - my) / FLAT; a = math.atan2(dy, dx)
        e = max(1 - math.hypot(dx, dy) / (pool * lobed(a, seed + 1, .5)), -d / 9 if d <= 0 else -1) + (rough - .5) * .22 + breath
        if e <= 0 or (fine < .3 and e < .3) or (rough < .2 and e > .3) or (fade and fine < .3 + fade * .15): continue          # calm inside, torn at its rim, a few holes
        p[x, y] = PIT[0] if e > .26 else PIT[1] if e > .09 else PIT[2]
    band = far * .6; shift = (beat or 0) / 4 * band
    for i, d in enumerate(f.d):
        if d > 0: continue
        x, y = i % w, i // w; t = lit_tone(f, i); c = THORN[t]
        if beat is not None and t >= 3 and ((f.t[i] - shift) % band) / band > .7: c = WHITE if t == 4 else THORN[4]
        elif frame < 4 and f.t[i] > reach - 8 and t >= 2: c = THORN[4]
        if fade == 2 and ground[i][1] < .45: continue
        p[x, y] = c if not fade else veil(c, 170)
    if beat is not None:          # glints on the thorns
        for n, (x, y) in enumerate(tips):
            if noise(n, beat, seed) < .16 and 2 < x < w - 3 and 2 < y < h - 3: spark(p, size, int(x), int(y), noise(n, beat, 2) < .6, VIOLET)
    return tidy(im)


# Stone garden ---------------------------------------------------------------------------------------------------------------------
STONE = ramp("26262c 4a4a50 74746e 9e9e8c cacab0")
MOSS = ramp("14401c 2c7028 549c30 90c848 d4f080")
SOIL = ramp("24160c 44280f 6c4418 946428 bc8c40")
TRUNK = ramp("24160c 4c3018 7c5428 a87c40 d0a868")
CROWN = ramp("0c4020 1c7434 38a844 78d858 d0fc98")
EYE = ((150, 255, 110, 255), (232, 255, 200, 255), (40, 120, 40, 255))
RISE = (.3, .58, .86, 1, 1, 1, 1, 1, 1, 1, 1, 1)
# The stones of the guardian: from, to, how thick, how far in front, how deep its moss hangs.
BODY = (((-11, -2), (-11, -13), 7.5, 1, 0), ((11, -2), (11, -13), 7.5, 1, 0), ((-4, -24), (4, -24), 12.5, 2, 0), ((-10, -45), (10, -45), 16.5, 3, 5), ((-4, -66), (4, -66), 9.5, 4, 5),
        ((-25, -52), (-25, -52), 9.5, 5, 6), ((25, -52), (25, -52), 9.5, 5, 6), ((-28, -44), (-31, -22), 6.5, 4.5, 0), ((28, -44), (31, -22), 6.5, 4.5, 0), ((-32, -12), (-32, -12), 9, 6, 4), ((32, -12), (32, -12), 9, 6, 4))
LIFT = (0, 0, 0, .4, 1, 1, 1, .2, .2, 0, 0)          # how much of a breath each stone takes


def bird(p, size, x, y, tones, right=True):
    """A very small bird."""
    s = 1 if right else -1
    for i, j, c in ((0, 0, 1), (-1, 0, 1), (1, 0, 1), (0, 1, 2), (-1, 1, 1), (1, -1, 1), (2, -1, 3), (-2, 0, 0), (-2, -1, 0), (0, -1, 1), (1, -2, 0)): put(p, size, int(x) + i * s, int(y) + j, tones[c], True)
    put(p, size, int(x) + s, int(y) - 1, (20, 16, 24, 255), True)


def moss_guardian(frame, k=1.0):
    """A stone golem overgrown with moss, a small tree on its head. It rises out of the ground, breathes and crumbles."""
    w, h = round(96 * k), round(112 * k); im, p = blank(w, h); size = (w, h); cx, base = w / 2, h - 3 * k; rise = RISE[frame]; b = math.sin(TAU * (frame - 4) / 6) if 4 <= frame < 10 else 0; fall = (0, .5, 1)[max(0, frame - 9)]
    sunk = (1 - rise) * 78 + fall * 7; f = Field(w, h); green = Field(w, h)
    def at(x, y, n=0, lift=1.0): return cx + (x + fall * (noise(n, 7) - .5) * 22) * k, base + (y + sunk - b * lift + fall * (4 + 14 * noise(n, 8)) * (-y / 60)) * k
    for n, ((ax, ay), (bx, by), r, z, hang) in enumerate(BODY): f.line(at(ax, ay, n, LIFT[n]), at(bx, by, n, LIFT[n]), (r + (.6 * b if n == 3 else 0)) * k, (r + (.6 * b if n == 3 else 0)) * k, 0, 0, z, n + 1, fine=1.2)
    lean = b * 1.2 + fall * 9          # the tree on its head and the ferns on its shoulders
    run(green, [at(2, -74, 4), at(4 + lean * .4, -84, 4), at(2 + lean, -92, 4)], [2 * k, 1.5 * k, 1.1 * k], 0, 20, 6)
    for i, (x, y, r) in enumerate(((-5, -96, 5.6), (6, -100, 6.8), (12, -92, 4.6), (0, -104, 4.6), (-11, -91, 3.8), (3, -93, 4.2), (-2, -89, 3))): green.stamp(*at(x + lean * 1.2, y, 4), r * k, 0, 1 + i * .3 + (2 if i == 1 else 0), 21 + i)
    for side in (-1, 1):
        for i, (dx, dy) in enumerate(((-13, -8), (-6, -13), (4, -11))): blade(green, at(side * 25, -60, 5), at(side * (25 - dx) + b, -60 + dy, 5), 2.1 * k, 5 + i * .1, 30 + i, 1.1, side * 1.5)
        run(green, [at(side * 33, -40, 7), at(side * 35, -30, 7), at(side * 34 + b, -19, 7)], [.9 * k, .8 * k, .4], 5, 33, 4)
    def keep(x, y): return y < base + 1
    glazed(p, f, {n + 1: STONE for n in range(len(BODY))}, 255, keep)
    tops = {}
    for i, d in enumerate(f.d):
        if d <= 0 and (i % w, f.id[i]) not in tops: tops[(i % w, f.id[i])] = i // w
    for i, d in enumerate(f.d):          # moss on what looks upwards, cracks in what does not
        if d > 0 or not keep(i % w, i // w): continue
        x, y = i % w, i // w; n = f.id[i] - 1; deep = (y - tops[(x, n + 1)]) / k; hang = BODY[n][4] * (.5 + 1.1 * soft(x / (3.5 * k) + n, n * 3, 9)); line = p[x, y] == STONE[0]
        if hang and deep < hang: p[x, y] = MOSS[0] if line or deep > hang - 1.2 else MOSS[4] if deep < 1.6 and noise(x, n, 2) < .7 else MOSS[3] if deep < hang * .5 or noise(x // 2, y // 2, 4) < .25 else MOSS[2]
        elif not line and abs(soft(x / (4.5 * k) + n * 5, y / (4.5 * k), 13) - .5) < .028: p[x, y] = STONE[1] if p[x, y] != STONE[1] else STONE[0]
        elif not line:          # every stone has a side in the light and one in the shade
            (ax, ay), (bx, by), r = BODY[n][:3]; (ax, ay), (bx, by) = at(ax, ay, n, LIFT[n]), at(bx, by, n, LIFT[n]); side = ((x - clamp(x, min(ax, bx), max(ax, bx))) + (y - clamp(y, min(ay, by), max(ay, by))) * 1.2) / (r * k)
            if side < -.72 and noise(x // 2, y // 2, n, 6) < .9: p[x, y] = STONE[4] if side < -1.12 else STONE[3]
            elif side > 1.02: p[x, y] = STONE[1]
    glazed(p, green, {20: TRUNK, **{21 + i: CROWN for i in range(7)}, **{30 + i: MOSS for i in range(4)}}, 255, keep)
    hx, hy = at(0, -66, 4, LIFT[4])
    if not fall and rise > .5:          # its face: two calm lights
        lit = frame >= 3; wide = frame == 3
        for side in (-1, 1):
            ex, ey = int(hx + side * 4.6 * k - .5), int(hy - 1 * k)
            for i in range(-1, 3):
                for j in range(-1, 3): put(p, size, ex + i, ey + j, STONE[0], True)
            for i in range(2):
                for j in range(2): put(p, size, ex + i, ey + j, (EYE[1] if (i, j) == (0, 0) or wide else EYE[0]) if lit and not (frame == 8 and j == 0) else EYE[2], True)
            if wide: spark(p, size, ex, ey, True, EYE[0])
        for i in range(-2, 3): put(p, size, int(hx) + i, int(hy + 4.6 * k) - (1 if abs(i) == 2 else 0), STONE[1], True)
    if 4 <= frame < 10 and k > .8:          # small birds on its shoulder
        hop = (0, 1, 0, 0, 1, 0)[frame - 4]; sx, sy = at(-25, -62, 5, LIFT[5]); bird(p, size, sx - 3, sy - 1 - hop, ((120, 40, 20, 255), (240, 120, 60, 255), (255, 232, 180, 255), (255, 208, 60, 255)), frame not in (6, 7))
        bird(p, size, sx + 5, sy - (1 - hop), ((30, 60, 120, 255), (90, 160, 240, 255), (240, 248, 255, 255), (255, 208, 60, 255)), False)
    if frame < 4 or fall: mound(p, size, cx, base, (34 - 8 * rise + fall * 6) * k, (9 - 4 * rise + fall * 3) * k, 5, SOIL)
    else:
        for side in (-1, 1): mound(p, size, cx + side * 11 * k, base, 9 * k, 4 * k, 5 + side, MOSS)
    if fall == 1:
        for y in range(h):
            for x in range(w):
                if p[x, y][3] and noise(x // 2, y // 2, 41) < .4: p[x, y] = NONE
                elif p[x, y][3]: p[x, y] = veil(p[x, y], 170)
    return tidy(im)


# The faces of the boulder: where each looks (x, y, towards us) and how far from the middle it lies. Eight cut its outline, four large
# ones look at us: the top in the light, the left flank, the right one, the dark underside.
FACES = ((-1, 0, 0, .95), (1, 0, 0, 1), (0, 1.12, 0, .9), (0, -1.12, 0, .84), (-.7, -.72, 0, .9), (.74, -.7, 0, .92), (-.7, .74, 0, 1), (.72, .72, 0, .97),
         (-.1, -.75, .65, .73), (-.72, -.12, .68, .74), (.62, .02, .78, .77), (.05, .72, .68, .76))


def boulder(x, y, r):
    """What of the boulder lies here, in its own measure: None, or how its face is lit (0 to 1) and how near the next face is."""
    best, deep, next_ = None, 1e9, 1e9
    for nx, ny, nz, far in FACES:
        v = far * r - nx * x - ny * y
        if v < 0: return None
        if not nz: continue
        v /= nz
        if v < deep: best, deep, next_ = (nx, ny), v, deep
        elif v < next_: next_ = v
    return clamp(.5 - best[0] * .3 - best[1] * .55), next_ - deep


def clods(p, size, cx, base, half, seed, k=1.0, thrown=0.0):
    """Soil thrown up at a foot: loose clods of many sizes, some of them lie apart."""
    for n in range(11):
        q = (n + .5) / 11 * 2 - 1 + (noise(n, seed) - .5) * .2; big = (1.6 + 2.6 * noise(n, seed, 2)) * k * (1 - .35 * abs(q)); x = cx + q * half * (1 + thrown * .25); y = base - big * .6 + 1 - thrown * 5 * k * noise(n, seed, 3) * (n % 3 == 0)
        for py in range(int(y - big - 1), int(y + big + 2)):
            for px in range(int(x - big * 1.4 - 1), int(x + big * 1.4 + 2)):
                dx, dy = (px + .5 - x) / 1.35, py + .5 - y; d = math.hypot(dx, dy) - big * (.8 + .35 * soft(math.atan2(dy, dx) * 1.3 + 9, n, seed))
                if d < 0 and py <= base + 1: put(p, size, px, py, SOIL[0] if d > -1 else SOIL[4] if dx + dy * 1.5 < -big * .7 else SOIL[3] if dy < -big * .1 else SOIL[1] if dy > big * .35 else SOIL[2], True)


def garden_stone(frame, k=1.0):
    """A mossy boulder breaks out of the ground, grass, ferns and small flowers burst from its two cracks, then it splits."""
    w, h = round(64 * k), round(68 * k); im, p = blank(w, h); size = (w, h); cx, base = w / 2, h - 3 * k; r = 20.5 * k; rise = (.35, .7, .95, 1)[frame] if frame < 4 else 1; split = (0, .3, .62, .85, 1)[max(0, frame - 6)]
    cy = base - r * .9 + (1 - rise) * 40 * k
    def crack(y): return -2 * k + (soft(y / (5 * k), 3, 8) - .5) * 9 * k - y * .08          # where the stone breaks, from its top to its foot
    def second(y): return 10.5 * k + (soft(y / (4 * k), 7, 8) - .5) * 6 * k + y * .22          # a shorter crack in its right flank
    def cap(x): return -r * .47 + r * .34 * soft(x / (3.2 * k) + 5, 2, 7) ** 1.5 + (2.5 * k if noise(int(x / (2 * k)), 4) < .22 else 0)          # how far down the moss hangs
    def to_stone(x, y, side): lean = side * split * .34; c, s = math.cos(lean), math.sin(lean); dx, dy = x + .5 - cx - side * split * 6 * k, y + .5 - base - split * 5 * k; return dx * c + dy * s, -dx * s + dy * c + base - cy
    def to_cell(sx, sy, side): lean = side * split * .34; c, s = math.cos(lean), math.sin(lean); dy = sy - (base - cy); return sx * c - dy * s + cx + side * split * 6 * k, sx * s + dy * c + base + split * 5 * k
    kinds = {}
    for y in range(h):
        for x in range(w):
            if y > base: continue
            for side in (-1, 1):
                sx, sy = to_stone(x, y, side)
                if (sx - crack(sy)) * side < (.6 * k if frame >= 3 else -.1): continue
                rx, ry = sx + (soft(sx / 3 + 20, sy / 3, 4) - .5) * 2.2 * k, sy + (soft(sx / 3, sy / 3 + 20, 6) - .5) * 2.2 * k; hit = boulder(rx, ry, r); hang = cap(sx) - sy
                if hang > 0 and (hit or boulder(rx * .87, ry * .87 + 1.5 * k, r)):          # the moss cap is thick and hangs over the edge
                    kinds[x, y] = (1, MOSS[1] if hang < 2.2 * k else MOSS[4] if sy < -r * .8 + 3 * k * soft(sx / 3, 1, 3) and noise(x, y, 3) < .75 else MOSS[3] if sy < -r * .62 or noise(x // 2, y // 2, 5) < .2 else MOSS[2]); break
                if not hit: continue
                light, edge = hit; c_ = STONE[4] if light > .85 else STONE[3] if light > .6 else STONE[2] if light > .2 else STONE[1]
                if edge < .9 * k and light > .6: c_ = STONE[4]          # the edges between its faces catch the light
                elif noise(x // 2, y // 2, 12) < .06: c_ = STONE[max(1, STONE.index(c_) - 1)]
                if frame >= 3 and (abs(sx - crack(sy)) < 1.5 * k or (abs(sx - second(sy)) < .8 * k and -r * .5 < sy < r * .25)): c_ = STONE[0]
                if frame == 3 and c_ in (STONE[4], STONE[3]): c_ = WHITE if c_ == STONE[4] else STONE[4]
                kinds[x, y] = (0, c_); break
    for (x, y), (kind, c_) in kinds.items():
        if any((x + i, y + j) not in kinds for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1))) and y < int(base): c_ = (STONE, MOSS)[kind][0]
        elif kind and kinds.get((x, y + 1), (1,))[0] == 0: c_ = MOSS[0]
        p[x, y] = c_ if frame < 10 else veil(c_, 170)
    if frame >= 4:          # what bursts out of the two cracks: a wide tuft of grass and ferns, small flowers
        f = Field(w, h); g = (.45, .8, 1)[min(2, frame - 4)]; flowers = []; sway = (0, 0, 0, .6, -.6, 0, 0)[frame - 4]
        for tuft, (side, sx, long) in enumerate(((-1, crack(-r * .8) - 1.5 * k, 17), (1, second(-r * .5) + 1, 12))):
            x0, y0 = to_cell(sx, -r * (.8 if tuft == 0 else .52), side)
            for n in range(7):          # grass
                a = -math.pi / 2 + (n - 3) * .36 + (noise(n, tuft, 5) - .5) * .3 + sway * .05; far = long * k * g * (.62 + .5 * noise(n, tuft, 6)) * (1 - .1 * abs(n - 3))
                blade(f, (x0 + (n - 3) * .7 * k, y0 + 2 * k), (x0 + (n - 3) * .7 * k + math.cos(a) * far, y0 + math.sin(a) * far), 1.3 * k, n * .1, 1, .7, (n - 3) * .8)
            for n, lean in enumerate((-1.05, .95)):          # a fern to each side
                a = -math.pi / 2 + lean; far = long * .95 * k * g; last = None
                for q in range(9):
                    u = q / 8; at = (x0 + math.cos(a + lean * u * .7) * far * u, y0 + 1 + math.sin(a + lean * u * .7) * far * u)
                    if last: f.line(last, at, .7 * k, .5 * k, 0, 0, 2, 2)
                    if 0 < q < 8 and k > .7:
                        for out in (-1, 1): b = a + lean * u * .7 + out * 1.25; reach = 4.4 * k * math.sin(math.pi * u ** .8) + 1; blade(f, at, (at[0] + math.cos(b) * reach, at[1] + math.sin(b) * reach), 1.05 * k, 2.1, 2, 1, 0, .35)
                    last = at
            for n in range(3 if tuft == 0 else 2):          # flowers on thin stalks
                a = -math.pi / 2 + ((-.5, .12, .62), (-.3, .4))[tuft][n] + sway * .05; far = long * k * g * ((1.12, 1.3, .98), (1.2, .95))[tuft][n]; tip = (x0 + math.cos(a) * far, max(3, y0 + math.sin(a) * far))
                f.line((x0, y0 + k), tip, .55 * k, .5 * k, 0, 0, 1.5, 2); flowers.append((tip, n + tuft))
        glazed(p, f, {1: MOSS, 2: LAWN}, 255 if frame < 10 else 170)
        for (x, y), n in flowers if g > .7 and frame < 10 else ():
            c, heart = ((WHITE, (255, 200, 50, 255)), ((255, 232, 96, 255), (240, 140, 30, 255)))[n % 2]
            for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1)): put(p, size, int(x) + i, int(y) + j, c, True)
            put(p, size, int(x), int(y), heart, True)
            for i, j in ((1, 1), (-1, 1), (1, -1), (-1, -1), (2, 0), (-2, 0), (0, -2)) if k > .7 else (): put(p, size, int(x) + i, int(y) + j, (70, 96, 40, 255) if c == WHITE else (120, 84, 20, 255), False)
    if frame < 10: clods(p, size, cx, base, (17 + 4 * rise + split * 6) * k, 9, k, 1 if frame in (2, 3) else .4 if frame == 4 else 0)
    if frame in (2, 3, 4):          # chips fly
        for n in range(8):
            a = -math.pi * (n + .5) / 8; far = (16 + (frame - 2) * 9 + 6 * noise(n, 2)) * k; x, y = int(cx + math.cos(a) * far * 1.15), int(base - 4 * k + math.sin(a) * far * .8 + (frame - 2) ** 2 * 3)
            if 1 < x < w - 3 and 1 < y < h - 3 and not p[x, y][3]: put(p, size, x, y, STONE[3], True); put(p, size, x + 1, y, STONE[2], True); put(p, size, x, y + 1, STONE[1], True); put(p, size, x + 1, y + 1, STONE[0], True)
    return tidy(im)


GRAVEL = ramp("5c4a3c 9c8a70 c8baa0 e6dcc4 fffcec")          # rim, groove, body, ridge, shimmer
SLATE = ramp("22242e 464a58 6c7280 989ea6 c8ccd0")
ISLES = ((-44, -14, 25, 3), (38, 16, 21, 5), (6, -34, 12, 8), (-12, 34, 10, 2))          # moss islands: x, y, how large, seed
FLATS = ((-8, 6, 12), (62, -22, 9), (-70, 22, 8), (24, 46, 7))          # flat stones


@functools.lru_cache(None)
def garden_parts(size, seed):
    """A raked garden. Per pixel: how far out (1 = at its rim), the furrow it lies in and where across it (0 to 1), which island (or -1)
    and how deep inside, which stone and how deep inside, noise."""
    w, h = size; mx, my = w / 2, h / 2; cells = []
    for y in range(h):
        for x in range(w):
            dx, dy = x + .5 - mx, (y + .5 - my) / FLAT; a = math.atan2(dy, dx); q = math.hypot(dx, dy) / (101 * lobed(a, seed, .3))
            if q > 1.2: cells.append(None); continue
            near, isle, deep = 99.0, -1, 0.0
            for n, (ix, iy, r, s) in enumerate(ISLES):
                b = math.atan2(dy - iy, dx - ix); d = math.hypot(dx - ix, (dy - iy) * 1.15) - r * (.72 + .5 * soft(b * 1.6 + 7, s, s))
                if d < near: near = d
                if d < 0: isle, deep = n, -d
            stone, into = -1, 0.0
            for n, (ix, iy, r) in enumerate(FLATS):
                b = math.atan2(dy - iy, dx - ix); d = math.hypot(dx - ix, (dy - iy) * 1.25) - r * (.8 + .35 * soft(b * 1.3 + 3, n, 4))
                if d < 0: stone, into = n, -d
                near = min(near, d + 2)
            flow = dy * .95 + 11 * math.sin(dx / 34 + 1) + 5 * math.sin(dx / 15 + dy / 40); v = (near + .5 if near < 17 + 4 * math.sin(a * 3 + seed) else flow + 400) / 6.4
            cells.append((q, math.floor(v), v - math.floor(v), isle, deep, stone, into, soft(x / 3, y / 2.5, seed + 2)))
    return cells


def garden_web(frame, size=(208, 150), seed=6):
    """A zen garden: pale gravel raked in flowing furrows around moss islands and flat stones. Light wanders over the furrows."""
    grown, beat, fade = stage(frame, 5, 3); w, h = size; im, p = blank(w, h); cells = garden_parts(size, seed); reach = (.3, .52, .74, .92, 1)[frame] if frame < 5 else 1
    for i, cell in enumerate(cells):
        if not cell: continue
        q, row, across, isle, deep, stone, into, rough = cell; x, y = i % w, i // w
        e = reach - q - (.1 if across < .42 else 0) - .16 * abs(math.sin(row * 2.4))          # the furrows end like the teeth of a comb
        if fade and rough < .3 + fade * .16: continue
        if stone >= 0 and q < reach:
            c = SLATE[0] if into < 1.1 else SLATE[4] if into < 2.4 and rough > .5 and cells[i - w] and cells[i - w][6] < into else SLATE[3] if rough > .62 else SLATE[1] if rough < .22 else SLATE[2]
        elif isle >= 0 and q < reach:
            c = MOSS[0] if deep < 1.1 else MOSS[1] if deep < 2.2 and rough < .5 else MOSS[4] if rough > .84 else MOSS[3] if rough > .6 else MOSS[1] if rough < .2 else MOSS[2]
            if beat is not None and rough > .93 and (x + y + beat) % 3 == 0: c = WHITE
        elif e > 0:
            if across < .3 and q > reach * (.42 + .4 * abs(math.sin(row * 1.7))): continue          # further out the ground shows in the furrows
            c = GRAVEL[0] if e < .025 else GRAVEL[1] if across < .3 else GRAVEL[0] if across < .42 and q > reach * (.42 + .4 * abs(math.sin(row * 1.7))) else GRAVEL[3] if .5 < across < .78 else GRAVEL[2]
            if beat is not None and (row - beat * 2) % 6 == 0 and across > .4: c = GRAVEL[4] if rough > .25 else GRAVEL[3]
            elif frame < 5 and e < .1 and across > .5: c = GRAVEL[4]
        else: continue
        p[x, y] = c if fade < 2 else veil(c, 170)
    return tidy(im)


# Overgrown ------------------------------------------------------------------------------------------------------------------------
LEAVES = (ramp("0c3418 1a6030 2c8c40 58bc54 b4ec84"), ramp("1c3c0c 3c6c14 6c9c20 a0cc3c e0f488"), ramp("083830 106050 1c8c6c 48c090 a8f0c4"))
DRY = ramp("2c1808 5c3414 8c5820 b88438 e0b860")
BERRY = ((112, 12, 28, 255), (220, 40, 52, 255), (255, 140, 130, 255))
# The great leaves: where they lean (degrees from straight up), how long, how wide, which green, how they bend.
FRONDS = ((-68, 33, 8.5, 2, 3), (-38, 47, 11, 0, -2), (-11, 61, 12, 1, 2), (17, 56, 12, 0, -3), (43, 45, 10.5, 2, 2), (70, 31, 8.5, 1, -2))
SPREAD = (.35, .55, .8, 1, 1.1, .96, 1.02, 1, 1.05, 1.25, 1.5, 1.72)
LONG = (.28, .52, .8, 1, 1.04, 1, 1, 1, .97, .92, .82, .74)


def leaf_paint(p, f, axes, tones, alpha=255, keep=None, flash=False):
    """Leaves with a rib and veins, one half of each in the light. axes[kind]: base, tip, how it bends, which tones."""
    w = f.w
    for i, d in enumerate(f.d):
        if d > 0 or f.id[i] not in axes: continue
        x, y = i % w, i // w
        if keep and not keep(x, y): continue
        (ax, ay), (bx, by), bend, tone = axes[f.id[i]]; t = tones[tone]; long = math.hypot(bx - ax, by - ay) or 1; ux, uy = (bx - ax) / long, (by - ay) / long; u = ((x + .5 - ax) * ux + (y + .5 - ay) * uy) / long
        v = -(x + .5 - ax) * uy + (y + .5 - ay) * ux - bend * math.sin(math.pi * clamp(u)); lt = lit_tone(f, i)
        if lt == 0: c = t[0]
        elif abs(v) < .62 and u < .93: c = t[4]
        elif frac(u * long / 6 + abs(v) * .3) < .17 and f.r[i] > 2.4 and abs(v) > 1.2: c = t[1] if v * (1 if ux > 0 else -1) > 0 or uy > .2 else t[2]
        else: c = (t[3] if lt >= 2 else t[2]) if (v < 0) == (ux >= 0) else (t[2] if lt >= 2 else t[1])
        if flash and c in (t[3], t[4]): c = t[4] if c == t[3] else WHITE
        p[x, y] = c if alpha == 255 else veil(c, alpha)


def overgrowth(frame, k=1.0):
    """Giant leaves, a fern and tendrils unroll out of the ground, calm and large. Then they dry to brown and fall."""
    w, h = round(76 * k), round(76 * k); im, p = blank(w, h); size = (w, h); cx, base = w / 2, h - 3 * k; spread, grow = SPREAD[frame], LONG[frame]; dry = max(0, frame - 7); f = Field(w, h); axes = {}; tones = (*LEAVES, DRY)
    sway = (0, 0, 0, 0, 0, -1, 1, 0, 0, 0, 0, 0)[frame] * .03
    for j, (lean, long, wide, tone, bend) in sorted(enumerate(FRONDS), key=lambda m: -abs(m[1][0])):
        a = math.radians(lean) * spread + sway * (j - 2.5) - math.pi / 2; long *= grow * k; foot = (cx + (j - 2.5) * 1.6 * k, base); neck = (foot[0] + math.cos(a) * long * .13, foot[1] + math.sin(a) * long * .13); droop = dry * dry * .4 * k * abs(math.cos(a))
        tip = (cx + (j - 2.5) * 1.6 * k + math.cos(a) * long, min(base + 1, base + math.sin(a) * long + droop * 2)); curl = bend * k + (1 - grow) * 9 * k * (1 if bend > 0 else -1) + dry * .9 * k * (1 if lean > 0 else -1)
        f.line(foot, neck, 1.5 * k, 1.3 * k, 0, 0, 20 - abs(lean) * .1, 40 + j); blade(f, neck, tip, wide * k * (.5 + .5 * grow) * (1 - dry * .07), 20 - abs(lean) * .1 + .01, 10 + j, 1.15, curl)
        axes[10 + j] = (neck, tip, curl, 3 if dry >= 2 or (dry == 1 and j % 2 == 0) else tone); axes[40 + j] = (foot, neck, 0, 3 if dry >= 2 else tone)
    for side, lean, long in ((-1, -25, 25), (1, 29, 21)) if k > .7 else ():          # a young fern on each side, its tip still rolled up
        a0 = math.radians(lean) * spread - math.pi / 2; pts = []; n = 14; g = clamp(grow)
        for q in range(n + 1): u = q / n; a = a0 + side * (u ** 2.2 * (5.2 - 1.6 * g) + dry * .2 * u); pts.append((cx + side * 6 * k + (math.cos(a0) * long * g * u * .8 + math.cos(a) * u * 5) * k, min(base, base - 1 + (math.sin(a0) * long * g * u * .8 + math.sin(a) * u * 5 + dry * dry * u * 1.5) * k)))
        run(f, pts, [1.9 * k, 1.7 * k, 1.5 * k, 1.1 * k], 30.5 + side, 52 + (side > 0), 3); axes[52 + (side > 0)] = ((0, 0), (1, 9), 0, 3 if dry >= 2 else 1)
    for side, lean, long in ((-1, -52, 47), (1, 56, 43)) if k > .7 and frame > 0 else ():          # tendrils that unroll
        a0 = math.radians(lean) * min(1.1, spread) - math.pi / 2; pts = []; n = 16; g = clamp(grow * 1.1 - .2)
        for q in range(n + 1): u = q / n; a = a0 + side * u ** 2.4 * (5.6 - 3.4 * g + dry * .2); pts.append((clamp(cx + (math.cos(a0) * long * g * u * .86 + math.cos(a) * u * 4.5) * k, 2, w - 3), min(base, base + (math.sin(a0) * long * g * u * .86 + math.sin(a) * u * 4.5 + dry * dry * u * 2.6) * k)))
        run(f, pts, [1.1 * k, .9 * k, .6 * k], 40, 60 + (side > 0), 3); axes[60 + (side > 0)] = ((0, 0), (1, 9), 0, 3 if dry >= 3 else 1)
    gone = (0, .1, .3, .55)[dry - 1] if dry else 0
    leaf_paint(p, f, {n: v for n, v in axes.items() if n < 50}, tones, 255 if frame < 11 else 170, (lambda x, y: noise(x // 3, y // 2, 13) >= gone) if gone else None, frame == 4)
    for i, d in enumerate(f.d):          # fern and tendrils: plain strands
        if d <= 0 and f.id[i] >= 50 and noise(i % w // 3, i // w // 2, 13) >= gone: c = tones[axes[f.id[i]][3]][min(4, lit_tone(f, i) + (1 if f.id[i] >= 60 else 0))]; p[i % w, i // w] = c if frame < 11 else veil(c, 170)
    for n, (x, y) in enumerate(((-13, -9), (9, -14), (-4, -24), (19, -6), (-22, -4))) if 3 <= frame < 10 and k > .7 else ():          # a red berry here and there
        bx, by = int(cx + x * spread * k), int(base + y * k + dry * 1.5 * (n % 2))
        for i, j, c in ((0, 0, 1), (1, 0, 1), (0, 1, 1), (1, 1, 0), (-1, 0, 0), (0, -1, 0), (2, 0, 0), (0, 2, 0), (-1, 1, 0), (1, -1, 0), (2, 1, 0), (1, 2, 0)): put(p, size, bx + i, by + j, BERRY[c], True)
        put(p, size, bx, by, BERRY[2], True)
    if frame < 11: mound(p, size, cx, base, 11 * k, 3.2 * k, 2, SOIL)
    return tidy(im)


@functools.lru_cache(None)
def rosettes(seed, radius=100):
    """Plants seen from above: where each stands, how far from the middle, its leaves (where they point, how long, how wide), its green."""
    rnd = random.Random(seed); found = []; tries = 0
    while len(found) < 15 and tries < 3000:
        tries += 1; a = TAU * rnd.random(); far = math.sqrt(rnd.random()) * .82 * radius * lobed(a, seed, .34); x, y = math.cos(a) * far, math.sin(a) * far
        if all(math.hypot(x - u, y - v) > 31 for u, v, *_ in found): found.append((x, y))
    out = []
    for n, (x, y) in enumerate(found):
        count = rnd.randint(3, 5); turn = rnd.random() * TAU; big = rnd.uniform(.85, 1.2) * (1.2 - .35 * math.hypot(x, y) / radius); kind = n % 3
        out.append((x, y, math.hypot(x, y) / radius, [(turn + TAU * (i + rnd.uniform(-.32, .32)) / count, rnd.uniform(24, 40) * big, rnd.uniform(7.5, 11) * big * (1.15 if kind == 1 else .9), rnd.uniform(-4, 4)) for i in range(count)], kind))
    return sorted(out, key=lambda m: m[2])


def undergrowth_web(frame, size=(208, 150), seed=8):
    """Dense undergrowth seen from above: large leaves of many plants that lie over each other. Spots of light wander over them."""
    grown, beat, fade = stage(frame, 4, 4); w, h = size; im, p = blank(w, h); mx, my = w / 2, h / 2; f = Field(w, h); axes = {}; reach = (.3, .58, .84, 1.1)[frame] if frame < 4 else 9; n = 0
    for x, y, far, leaves, kind in rosettes(seed):
        g = clamp((reach - far * .9) / .3)
        if g <= 0: continue
        for a, long, wide, bend in leaves:
            n += 1; long *= .35 + .65 * g; base = (mx + x + math.cos(a) * 2, my + (y + math.sin(a) * 2) * FLAT); tip = (mx + x + math.cos(a) * long, my + (y + math.sin(a) * long) * FLAT)
            blade(f, base, tip, wide * (.6 + .4 * g) * (.8 + .2 * abs(math.cos(a))), noise(n, seed) + (1 - far), n, 1.2 if kind != 1 else .85, bend, .4, 1.0); axes[n] = (base, tip, bend, 3 if fade else kind)
    tones = (*LEAVES, DRY)
    leaf_paint(p, f, axes, tones, 255 if fade < 2 else 170, (lambda x, y: noise(x // 3, y // 2, 19) >= .4) if fade == 2 else None)
    if beat is not None:          # light falls through the canopy in spots that wander
        ox, oy = math.cos(TAU * beat / 4) * 7, math.sin(TAU * beat / 4) * 5
        for i, d in enumerate(f.d):
            if d > 0: continue
            x, y = i % w, i // w; c = p[x, y]; t = tones[axes[f.id[i]][3]]
            if soft((x + ox) / 17, (y + oy) / 12, seed + 3) > .6 and c in t and c != t[0]: p[x, y] = t[min(4, t.index(c) + 1)] if c != t[4] else WHITE
    for n, (x, y, far, leaves, kind) in enumerate(rosettes(seed)):          # a red berry in the heart of some
        if n % 3 == 0 and far * .9 < reach - .3 and not fade:
            bx, by = int(mx + x), int(my + y * FLAT)
            for i, j, c in ((0, 0, 2), (1, 0, 1), (0, 1, 1), (1, 1, 0), (-1, 0, 0), (0, -1, 0), (2, 0, 0), (0, 2, 0), (-1, 1, 0), (1, -1, 0), (2, 1, 0), (1, 2, 0)): put(p, size, bx + i, by + j, BERRY[c], True)
    return tidy(im)


def leaf_scrap(frame):
    """A leaf that turns over as it flies."""
    w = h = 16; im, p = blank(w, h); turn = TAU * frame / 6; tilt = .6 + .7 * math.sin(turn); c, s = math.cos(tilt), math.sin(tilt); thin = math.cos(turn); high = max(1.3, 4.4 * abs(thin)); t = LEAVES[0] if thin >= 0 else LEAVES[1]
    def level(x, y):
        dx, dy = x + .5 - 8, y + .5 - 8; u, v = dx * c + dy * s, -dx * s + dy * c; uu = u / 6.8
        return (-1, u, v) if abs(uu) >= 1 else (1 - abs(v) / (high * (1 - uu * uu) ** .8 * (1 + .25 * uu)), u, v)
    for y in range(h):
        for x in range(w):
            e, u, v = level(x, y)
            if e <= 0: continue
            rim = any(level(x + i, y + j)[0] <= 0 for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1)))
            p[x, y] = t[0] if rim and (v > 0 or high < 2 or abs(u) > 5) else t[4] if abs(v) < .55 and high > 2 else t[3] if v < 0 else t[2]
    return im


def pictures():
    return {
        "fairy_rose": ([fairy_rose(i) for i in range(12)], 1, 12, False, False), "rose_petal": ([rose_petal(i) for i in range(6)], 1, 10, True, False),
        "fairy_ring_web": ([fairy_ring_web(i) for i in range(10)], 1, 9, False, False),
        "shadow_thorn": ([shadow_thorn(i) for i in range(12)], 1, 13, False, False), "dead_tree": ([dead_tree(i) for i in range(12)], 1, 9, False, False),
        "shadow_thorn_web": ([shadow_thorn_web(i) for i in range(10)], 1, 9, False, False),
        "moss_guardian": ([moss_guardian(i) for i in range(12)], 1, 8, False, False), "garden_stone": ([garden_stone(i) for i in range(11)], 1, 12, False, False),
        "garden_web": ([garden_web(i) for i in range(10)], 1, 9, False, False),
        "overgrowth": ([overgrowth(i) for i in range(12)], 1, 12, False, False), "undergrowth_web": ([undergrowth_web(i) for i in range(10)], 1, 10, False, False),
        "leaf_scrap": ([leaf_scrap(i) for i in range(6)], 1, 10, True, False),
    }


def icons():
    """One clear motif per pair, 48 px at most."""
    im, p = blank(44, 46); f = Field(44, 46); run(f, [(20, 45), (17, 36), (21, 27)], [2, 1.8, 1.6], 0, 1, 6)
    for side in (-1, 1): blade(f, (19, 37), (19 + side * 14, 31 + side * 2), 4.2, 1, 2, 1.1, side * 2)
    glazed(p, f, {1: MINT, 2: FERN}); rose(p, (44, 46), 22, 16, 14.5, .2); spark(p, (44, 46), 37, 5, True, PINK); spark(p, (44, 46), 6, 26, True, PINK)
    golem = moss_guardian(5, .6).crop((0, 0, 58, 48)); gp = golem.load()
    for x in range(58):          # a bust: its lower edge is ragged
        for y in range(44 + int(3 * noise(x // 2, 5)), 48): gp[x, y] = NONE
    claw = shadow_thorn(5, .54); cp = claw.load(); lighter = dict(zip(THORN, ((44, 26, 84, 255), (72, 42, 134, 255), THORN[3], THORN[4], (232, 208, 255, 255))))          # black wood would vanish in a dark menu
    for x in range(claw.width):
        for y in range(claw.height): cp[x, y] = lighter.get(cp[x, y], cp[x, y])
    return {"FAIRY+GRASS": im, "DARK+GRASS": claw, "GRASS+ROCK": golem.crop(golem.getbbox()), "GRASS+NORMAL": overgrowth(5, .63)}
