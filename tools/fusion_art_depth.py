"""More pictures of fused attacks for fusion_art.py: the deep sea, the abyss, the monolith and zero gravity.

All of them are drawn by this file, nothing comes from the games. The anglerfish, the tentacle and the claw are strands that get thin
towards their ends, the abyss is ground broken into slabs that fall in one after the other, with the far wall of the hole below its
rim, the slab is a small solid that is turned and seen from above at an angle, the standing stone is two faces with runes cut into
them, the dented room is a grid whose lines are pulled towards the middle."""
import functools, math, pathlib, random, sys
from PIL import Image

sys.dont_write_bytecode = True
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from fusion_art import Drawing, lerp, noise, outlined, ramp, smooth
from fusion_art_tree import Field, put, tidy
from fusion_art_spirits import soft, stroke, veil
from fusion_art_glow import around, clamp, loopy, star_ray, torn_ring
from fusion_art_shade import stage

TAU = math.tau
NONE = (0, 0, 0, 0)
WHITE = (255, 255, 255, 255)
FLAT = .72           # the ground is seen from above at an angle: this much as high as wide
# From the line around it to the light.
SEA = ramp("04050c 0a0e22 141c3a 20305a 34507e 5884b0 9cc8e4")
LURE = ramp("0c4a5c 1c98a8 5ce0d8 b8fff0 ffffff")
PLANK = ramp("0c2c6c 2060c8 50a8f8 a8e4ff ffffff")
TOOTH = ((120, 150, 190, 255), (206, 226, 244, 255), WHITE)
TENT = ramp("06050e 100e26 1c1c44 2c3068 44508e 7088c0 b4d0f0")
SUCK = ramp("3a2450 7c5c94 c0a4d0 f0e0f4")
WALL = ramp("160a16 2c1622 4a2a2c 70483a 9a6e4e c8a070 ecd4a0")
MIST = ramp("2c0834 5a1050 8e1e60 c83c70 ff7c84")
VOID = (7, 3, 11, 255)
SHADE = ramp("08040c 120818 26142e a82c6c 180c22")          # line, shade, body, light, core
HORN = ramp("1e0e22 6e6080 aaa0c0 f0ecfa c8c4dc")
STONE = ramp("0e0818 1e1234 32224e 4a386e 6a5894 9484c0 c4b8e8")
RUNE = ramp("7a1460 d02c98 ff6cc0 ffb4e0 fff0fa")
GRASS = ramp("18442c 30783c 58a848 96d464 d0f08c")
SOIL = ramp("2a1810 4a2c1c 6e4428 94623a b8885a")
GRAV = ramp("2c1466 5a2cb4 8c58e8 c0a0ff f0e4ff")
AURA = ((255, 150, 220, 170), (224, 96, 208, 110))
PINK = (255, 150, 220, 255)
DUST = ((226, 204, 164, 170), (176, 146, 110, 150), (112, 86, 68, 110))
ASH = ((204, 190, 216, 170), (150, 132, 172, 150), (96, 80, 122, 110))
GLOOM = ((10, 6, 20, 170), (22, 12, 40, 170), (40, 18, 60, 110))
BRINE = (veil(SEA[1], 170), veil(SEA[1], 110), veil(SEA[2], 110))


def solid(im): return im.point([*range(256)] * 3 + [255 if a else 0 for a in range(256)])
def cropped(im): return im.crop(im.getbbox())
def way(a): return (math.cos(a), math.sin(a))


def cloud(p, size, cx, cy, rx, ry, seed, tones, cut=.36, force=False):
    """Dust, mist or dark water: noise that is cut off, thinner towards its edge."""
    for y in range(max(0, int(cy - ry)), min(size[1], int(cy + ry) + 1)):
        for x in range(max(0, int(cx - rx)), min(size[0], int(cx + rx) + 1)):
            v = soft(x / 4 + seed, y / 3 + seed * 3, seed) - (((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2) * .5
            if v > cut: put(p, size, x, y, tones[0] if v > cut + .24 else tones[1] if v > cut + .11 else tones[2], force)


def glint(p, size, x, y, big, tones=PLANK):
    """A point of light with a coloured edge."""
    for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1)) if big else ((-1, 0),): put(p, size, x + i, y + j, tones[2] if big else tones[1], True)
    put(p, size, x, y, tones[4] if big else tones[3], True)


def needle(p, size, a, b, tones=TOOTH):
    """A thin tooth from its root to its point."""
    n = max(1, round(max(abs(b[0] - a[0]), abs(b[1] - a[1]))))
    for i in range(n + 1): u = i / n; put(p, size, int(a[0] + (b[0] - a[0]) * u), int(a[1] + (b[1] - a[1]) * u), tones[0] if u < .25 and n > 2 else tones[1] if u < .7 else tones[2], True)


@functools.lru_cache(None)
def plates(w, h, count, apart, reach, seed, flat=FLAT, rough=5.0):
    """Ground broken into slabs: their middles, and for every pixel the slab it lies on and how far it is from the crack around it."""
    rng = random.Random(seed); mx, my = w / 2, h / 2; mids = []; tries = 0
    while len(mids) < count and tries < 9000:
        tries += 1; a = TAU * rng.random(); far = math.sqrt(rng.random()); x, y = math.cos(a) * far * reach[0], math.sin(a) * far * reach[1]
        if all(math.hypot(x - u, y - v) > apart for u, v in mids): mids.append((x, y))
    which, gap = [0] * (w * h), [0.0] * (w * h)
    for py in range(h):
        for px in range(w):
            gx = px + .5 - mx + (soft(px / 6, py / 6, seed) - .5) * rough; gy = (py + .5 - my) / flat + (soft(px / 6, py / 6, seed + 1) - .5) * rough; a = b = 1e9; k = 0
            for i, (sx, sy) in enumerate(mids):
                d = (gx - sx) ** 2 + (gy - sy) ** 2
                if d < a: b = a; a = d; k = i
                elif d < b: b = d
            which[py * w + px] = k; gap[py * w + px] = (math.sqrt(b) - math.sqrt(a)) / 2
    return mids, which, gap


# Deep sea -------------------------------------------------------------------------------------------------------------------------
BODY, JAW, FIN, ROD, LIP = 1, 2, 3, 4, 5
THROAT = ((52, 14, 44, 255), (26, 8, 30, 255))
SHINE = ((26, 70, 98, 255), (44, 112, 134, 255))          # its skin in the light of its lure
FINS = ((10, 16, 40, 255), (36, 76, 124, 255), (96, 168, 208, 255))


def angler(frame, k=1.0):
    """An anglerfish seen from the side. Its lure lights its face first when it comes out of the dark."""
    w, h = round(92 * k), round(76 * k); size = (w, h); live = 4 <= frame < 9; ph = TAU * (frame - 4) / 5 if live else 0
    gape = math.radians(30 + 21 * math.cos(ph) if live else (16, 20, 28, 42, 0, 0, 0, 0, 0, 34, 20)[frame]); sw = math.sin(ph + .9) if live else .3
    dy = (0, -1, -1, 0, 1)[frame - 4] if live else (9, 6, 3, 1, 0, 0, 0, 0, 0, 3, 7)[frame]; thin = max(k, .62)
    def at(x, y): return (x * k, (y + dy) * k)
    f = Field(w, h)
    for j in range(7):          # its tail
        a = math.radians(128 + j * 17.5 + 6 * math.sin(ph)); long = 10 + 1.5 * abs(j - 3); f.line(at(15, 44), at(15 + math.cos(a) * long, 44 + math.sin(a) * long), 1.5 * k, .45, 0, 10, 0, FIN, fine=.4)
    for j in range(5):          # spines on its back
        bx, by = 27 + j * 5.5, (36.5, 30, 25.5, 22.5, 21)[j]; a = math.radians(-115 + j * 6 + 4 * math.sin(ph + j)); long = (6, 9, 11, 10, 8)[j]
        f.line(at(bx, by + 2), at(bx + math.cos(a) * long, by + math.sin(a) * long), 1.4 * thin, .4, 0, 10, 1, FIN, fine=.4)
    for j in range(4): a = math.radians(96 + j * 19); long = (7, 9, 8, 6)[j]; f.line(at(31, 57), at(31 + math.cos(a) * long, 57 + math.sin(a) * long), 1.3 * thin, .4, 0, 10, 1, FIN, fine=.4)
    stroke(f, [at(13, 44), at(22, 43.5), at(34, 42), at(46, 41), at(51, 41)], [2.4 * k, 7 * k, 16.5 * k, 20.5 * k, 19.5 * k], 2, BODY)
    stroke(f, [at(55, 35), at(65, 33.5), at(74, 35.5)], [13.5 * k, 9 * k, 4.2 * k], 2, BODY)
    A, B, J = (60, 45.5), (77.5, 39), (56, 51); up = math.atan2(B[1] - J[1], B[0] - J[0]); low = up + gape; jc, js = way(low); px_, py_ = -js, jc          # along the jaw and below it
    stroke(f, [at(*A), at(*B)], [2 * thin, 1.5 * thin], 2.2, LIP)
    def on_jaw(d, off, turn=0.0): c2, s2 = way(low + turn); return (J[0] + c2 * d + px_ * off, J[1] + s2 * d + py_ * off)
    stroke(f, [at(J[0] - 7, J[1] + 5), at(*on_jaw(9, 4.5)), at(*on_jaw(19, 3)), at(*on_jaw(27, 0, -.22))], [8 * k, 6.4 * k, 4.3 * k, 1.8 * thin], 3, JAW)
    for j in range(5):          # the fin on its side
        a = math.radians(118 + j * 17 + 8 * math.sin(ph + 1)); long = (10, 13, 14, 12, 9)[j]; f.line(at(42, 50), at(42 + math.cos(a) * long, 50 + math.sin(a) * long), 1.5 * thin, .4, 0, 10, 4, FIN, fine=.4)
    T = (83.5 + 3.2 * sw, 15.5 - 1.2 * abs(sw))
    stroke(f, [at(57.5, 22.5), at(60, 11), at(68, 4.5), at(78 + 1.2 * sw, 6), at(*T)], [1.2 * thin, 1.0 * thin, .85 * thin, .7 * thin, .6 * thin], 5, ROD)
    bulb = at(T[0], T[1] + 3.2); R = 3.3 * thin; tip = at(*on_jaw(26, -2, -.1)); im = Image.new("RGBA", size); p = im.load(); jx, jy = at(*J)
    def inside_mouth(x, y):
        a = math.atan2(y - jy, x - jx); return up + .08 < a < low - .04
    gill = smooth([at(43, 31), at(40.5, 40), at(43, 50)], 8)
    for y in range(h):
        for x in range(w):
            i = y * w + x; d = f.d[i]
            if d > 1: continue
            kind = f.id[i]; rr = f.r[i]; deep = d + rr; lit = f.d[max(0, i - w - 1)] > 0 or f.d[max(0, i - w)] > .4; dark = f.d[min(w * h - 1, i + w + 1)] > 0 and rr > 1.5
            if kind == FIN:
                if d > 0: c = FINS[0] if rr >= .8 else None
                else: c = FINS[2] if f.t[i] > 6.5 else LURE[1] if f.t[i] > 4 and lit else FINS[1]
            elif kind == ROD: c = SEA[0] if d > 0 else LURE[2] if lit else LURE[1]
            else:
                far = math.hypot(x + .5 - jx, y + .5 - jy)
                if kind == BODY and far > 4 * k and inside_mouth(x + .5, y + .5): c = THROAT[0] if far < 9 * k else THROAT[1]          # the back of its mouth
                elif d > 0: c = SEA[0]
                else:
                    t = 5 if lit else 1 if dark or deep <= rr - 1.7 else 2
                    if t < 5 and y > 1 and (f.d[max(0, i - 2 * w - 2)] > 0 or f.d[i - 2 * w] > .4) and rr > 3: t = 4          # its back shines
                    if kind == LIP: t = 5 if lit else 3
                    glow = clamp(1 - math.hypot(x + .5 - bulb[0], y + .5 - bulb[1]) / (50 * k)) + (noise(x // 2, y // 2, 3) - .5) * .08
                    if t < 5: t = max(t, 8 if glow > .62 else 7 if glow > .47 else 3 if glow > .34 else 2 if glow > .22 else 0)
                    if t == 1 and soft(x / (5 * k) + 2, y / (4 * k), 9) > .58: t = 2          # its mottled skin
                    if t <= 2 and noise(x // 2, y // 2, 12) < .03: t += 1
                    c = SEA[t] if t < 7 else SHINE[t - 7]
            if c: p[x, y] = c
    for x, y in gill:
        if f.id[int(y) * w + int(x)] == BODY and f.d[int(y) * w + int(x)] < -1: p[int(x), int(y)] = SEA[0]; put(p, size, int(x) + 1, int(y), SEA[4], True)
    (ax, ay), (bx, by) = at(*A), at(*B)
    for y in range(h):          # the dark between its jaws
        for x in range(w):
            if p[x, y][3]: continue
            u, v = x + .5, y + .5; e1 = (bx - jx) * (v - jy) - (by - jy) * (u - jx); e2 = (tip[0] - bx) * (v - by) - (tip[1] - by) * (u - bx); e3 = (jx - tip[0]) * (v - tip[1]) - (jy - tip[1]) * (u - tip[0])
            if e1 > 0 and e2 > 0 and e3 > 0: p[x, y] = veil(SEA[0], 170)
    for j in range(6):          # needles, the upper and the lower ones by turns
        u = .08 + j * .165; d = 7 + u * 20; root = (ax + (bx - ax) * u, ay + (by - ay) * u + 1.5 * thin); long = min((5, 8, 6, 9, 6, 4)[j] * k, 1.5 + d * math.sin(gape) * k)
        needle(p, size, root, (root[0], root[1] + long)); long > 6 * k and put(p, size, int(root[0]) + 1, int(root[1]), TOOTH[0], True)
        d = 8.4 + j * 3.3; root = at(*on_jaw(d, -1.2)); long = min((4, 6, 8, 6, 9, 7)[j] * k, 1.5 + d * math.sin(gape) * k)
        needle(p, size, root, (root[0], root[1] - long)); long > 6 * k and put(p, size, int(root[0]) - 1, int(root[1]), TOOTH[0], True)
    for j, (x, y) in enumerate(((22, 45), (27, 46.5), (32, 47.5), (37, 47.5), (66, 40.5), (70, 39.5)) if k > .7 else ()):          # small lights along its side
        x, y = at(x, y); p[int(x), int(y)] = LURE[3 if (j + frame) % 3 == 0 else 2]; put(p, size, int(x), int(y) + 1, LURE[0], True)
    reach = (10, 26, 46, 74, 0, 0, 0, 0, 0, 42, 13)[frame] * k
    if reach:          # what its lure does not light yet stays a shadow
        for y in range(h):
            for x in range(w):
                if not p[x, y][3]: continue
                q = math.hypot(x + .5 - bulb[0], y + .5 - bulb[1]) + (soft(x / 5, y / 5, 5) - .5) * 16 * k
                if q > reach: p[x, y] = veil(SEA[1], 170) if q < reach + 13 * k and soft(x / 3 + 7, y / 3, 8) < .78 - (q - reach) / (13 * k) * .45 else NONE
        cloud(p, size, w * .52, h * .6, (22, 30, 34, 30, 0, 0, 0, 0, 0, 32, 26)[frame] * k, (13, 18, 19, 15, 0, 0, 0, 0, 0, 18, 15)[frame] * k, 3 + frame, BRINE, .4)
    ex, ey = at(62.5, 31.5); er = 2.7 * thin
    for y in range(int(ey - er - 1), int(ey + er + 2)):          # its small eye
        for x in range(int(ex - er - 1), int(ex + er + 2)):
            q = math.hypot(x + .5 - ex, y + .5 - ey)
            if q < er and 0 <= x < w and 0 <= y < h and (frame or q < 1.2): p[x, y] = WHITE if q < .8 else LURE[2] if q < er - 1 else SEA[0]
    beat = (frame % 2) * .8
    for y in range(max(0, int(bulb[1] - R - 9)), min(h, int(bulb[1] + R + 10))):          # the lure
        for x in range(max(0, int(bulb[0] - R - 9)), min(w, int(bulb[0] + R + 10))):
            dx, dy_ = x + .5 - bulb[0], y + .5 - bulb[1]; q = math.hypot(dx, dy_); ray = star_ray(dx, dy_, (7.5 + 2 * beat) * thin)
            if q < R * .5: p[x, y] = WHITE
            elif q < R * .82: p[x, y] = LURE[3]
            elif q < R: p[x, y] = LURE[2]
            elif ray > 1.6: p[x, y] = LURE[3]
            elif ray > 0 or q < R + 1: p[x, y] = LURE[1] if ray > 0 else LURE[0]
            elif q < R + 3.2 + beat: put(p, size, x, y, veil(LURE[2], 170))
            elif q < R + 5.6 + beat and noise(x // 2, y // 2, frame) < .8: put(p, size, x, y, veil(LURE[1], 110))
    return tidy(im)


# Per picture: the line the tentacle follows from its foot, how thick it is there.
ARMS = (
    ([(22, 67.5), (22, 62), (21, 57)], 4.6), ([(22, 67.5), (23, 55), (20, 43), (17, 34)], 5.4), ([(22, 67.5), (24, 51), (19, 35), (15, 21), (19, 8)], 5.8),
    ([(22, 67.5), (23, 52), (18, 38), (17, 22), (24, 10), (32, 7)], 6), ([(22, 67.5), (22, 52), (17, 38), (18, 23), (27, 12), (35, 15), (34, 23)], 6),
    ([(22, 67.5), (21, 52), (17, 38), (20, 24), (29, 16), (36, 21), (33, 29), (27, 27)], 6), ([(22, 67.5), (21, 53), (18, 40), (21, 28), (30, 22), (36, 28), (32, 35), (26, 32), (28, 27)], 6),
    ([(22, 67.5), (21.5, 54), (19, 41), (22, 30), (30, 25), (35, 30), (31, 36), (26, 33), (28.5, 29)], 6.2), ([(22, 67.5), (22, 57), (20, 47), (23, 39), (31, 36), (34, 42), (29, 46), (26, 42)], 5.8),
    ([(22, 67.5), (22, 61), (22, 54), (26, 50), (30, 53), (27, 57)], 5), ([(22, 67.5), (22, 63), (24, 59), (27.5, 61)], 4), (None, 0),
)


def tentacle(frame):
    """A dark arm with pale suckers on the inside of its curl. It whips up, curls, grabs and sinks."""
    w, h = 44, 68; size = (w, h); points, fat = ARMS[frame]; im = Image.new("RGBA", size); p = im.load()
    if points:
        line = smooth(points, 12); n = len(line) - 1; far = [0.0]
        for a, b in zip(line, line[1:]): far.append(far[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
        f = Field(w, h)
        for i, (x, y) in enumerate(line): f.stamp(x, y, fat * (1 - far[i] / far[-1]) ** .72 + .75, i)
        for y in range(h):
            for x in range(w):
                i = y * w + x; d = f.d[i]
                if d > 1: continue
                if d > 0: p[x, y] = TENT[0]; continue
                k = int(f.t[i]); a, b = line[max(0, k - 1)], line[min(n, k + 1)]; tx, ty = b[0] - a[0], b[1] - a[1]; l = math.hypot(tx, ty) or 1; rr = f.r[i]; along = far[k]
                v = ((x + .5 - line[k][0]) * -ty + (y + .5 - line[k][1]) * tx) / l; vn = v / max(.7, rr); lit = f.d[max(0, i - w - 1)] > 0 or f.d[max(0, i - w)] > .4
                if vn > .28:          # its pale underside
                    c = SUCK[0] if vn > .84 and not lit else SUCK[1]
                    if rr > 1.5: sr = min(1.9, rr * .44); q = math.hypot((along + 1.3) % 5.2 - 2.6, (v - .6 * rr) * 1.1); c = SUCK[0] if q < sr * .42 else SUCK[3] if q < sr else c
                    elif int(along / 2.2) % 2: c = SUCK[2]
                else:
                    c = TENT[5] if lit and vn < -.3 else TENT[1] if vn > .1 else TENT[2]
                    spot = math.hypot((along + 2) % 7 - 1.6, (vn + .12) * rr)
                    if rr > 2.2 and spot < 1.5: c = LURE[3] if spot < .75 else LURE[1]          # lights along its back
                    elif -.62 < vn < -.3 and int(along / 3.1) % 3 and rr > 1.6: c = TENT[4]          # it is wet
                    elif c == TENT[2] and noise(x // 2, y // 2, 4) < .2: c = TENT[1]
                    elif c == TENT[2] and rr > 2.4 and vn < -.05: c = TENT[3]
                p[x, y] = c
    wide = (7, 10, 11, 10, 9, 9, 9, 9, 10, 11, 10, 8)[frame]
    for i in range(-wide, wide + 1):          # the black water it comes out of
        high = 1 + (noise(i, 3) < .55) + (abs(i) < wide * .55) - (abs(i) > wide - 2)
        for j in range(max(1, high)): put(p, size, 22 + i, h - 1 - j, veil(SEA[1], 170) if j == high - 1 and high > 1 else SEA[1], abs(i) > 5 or j == 0)
        if noise(i, frame, 7) < .3 and abs(i) < wide - 1: put(p, size, 22 + i, h - max(1, high), PLANK[1], True)
    for i in range((5, 6, 4, 0, 0, 0, 0, 0, 3, 5, 6, 4)[frame]):          # it splashes
        a = -math.pi / 2 + (i - 2.5) * .5; q = (5, 9, 12, 0, 0, 0, 0, 0, 5, 8, 10, 6)[frame] + 4 * noise(i, 3); x, y = int(22 + math.cos(a) * q * 1.3), int(h - 3 + math.sin(a) * q)
        if 0 < x < w - 1 and 1 < y < h and not p[x, y][3]: put(p, size, x, y, PLANK[2], True); put(p, size, x, y + 1, PLANK[0], True)
    return im


def deep_web(frame, size=(200, 144), radius=97, seed=6):
    """Black water wells up in a pool with a torn edge. Plankton drifts towards its middle along bent ways, the water boils here and there."""
    grown, beat, fade = stage(frame, 4, 4); w, h = size; mx, my = w / 2, h / 2; im = Image.new("RGBA", size); p = im.load(); g = min(1, grown) ** .8; clock = frame if beat is None else beat
    for y in range(h):
        for x in range(w):
            dx, dy = x + .5 - mx, (y + .5 - my) / FLAT; r = math.hypot(dx, dy); a = math.atan2(dy, dx); edge = radius * (.7 + .3 * around(a, 7, seed)) * g
            if r > edge: continue
            q = 1 - r / edge; hole = soft(x / 12 + seed, y / 8, seed + 1)
            if hole > .62 + q * .6 - fade * .17: continue          # torn towards its edge
            swirl = loopy(a / TAU * 14 + 2.6 * math.log(r / 8 + 1), r / 11, seed + 2, 14)
            if q < .06 or hole > .55 + q * .6 - fade * .17: c = PLANK[0] if fade < 2 else veil(PLANK[0], 170)
            elif q < .17: c = veil(SEA[2], 110)
            elif q < .4 or swirl > .5: c = veil(SEA[1], 170)
            else: c = SEA[0]
            if q > .12 and swirl > .66: c = SEA[3] if swirl < .76 or q < .3 else SEA[4]          # streaks that turn towards the middle
            if grown <= 1 and q < .12 and c[3] == 255: c = PLANK[2]
            if fade == 2 and c[3] == 255: c = veil(c, 170)
            p[x, y] = c
    rng = random.Random(seed)
    for j in range(9 if fade < 2 else 0):          # where it wells up
        a = TAU * rng.random(); far = rng.uniform(.12, .66) * radius * g; x, y = mx + math.cos(a) * far, my + math.sin(a) * far * FLAT; age = (clock - j) % 4
        if not p[int(x), int(y)][3]: continue
        if age == 0: torn_ring(p, size, x, y, 1.6, 1.6, (SEA[3], SEA[5], PLANK[3]), seed + j, .9, 3, FLAT)
        else: torn_ring(p, size, x, y, 2.5 + 3.4 * age, 2.1 - .45 * age, (SEA[3], SEA[4], SEA[5] if age == 1 else SEA[4]), seed + j, .74 - .1 * age, 5, FLAT)
    for j in range(15):          # plankton
        a0 = TAU * (j + .6 * noise(j, seed)) / 15; twist = 1.5 + 1.1 * noise(j, 4); n = 10 + j % 4
        for s in range(n):
            u = (s + clock / 4) / n % 1; far = (radius * .84 * g * (1 - u) ** 1.2 + 5) * (1 + .07 * math.sin(u * 23 + j)); a = a0 + twist * u * 2.4 + .3 * math.sin(u * 13 + j * 2)
            x, y = int(mx + math.cos(a) * far), int(my + math.sin(a) * far * FLAT) - (0, 3, 7)[fade]
            if not (1 < x < w - 2 and 1 < y < h - 2) or not p[x, y + (0, 3, 7)[fade]][3] or (fade and (s + j) % (fade + 1)): continue
            glint(p, size, x, y, u > .36 or (s + j) % 3 == 0)
    return im if fade else tidy(im)


# The abyss ------------------------------------------------------------------------------------------------------------------------
@functools.lru_cache(None)
def pit(size, radius, seed):
    """The slabs of the ground and when each of them falls: those near the middle first."""
    mids, which, gap = plates(size[0], size[1], 124, 15.5 * radius / 74, (radius * 1.32, radius * 1.32), seed)
    key = [math.hypot(x, y) / (radius * (.78 + .26 * around(math.atan2(y, x), 7, seed))) + .1 * (noise(i, seed) - .5) for i, (x, y) in enumerate(mids)]
    return which, gap, key


def abyss_web(frame, size=(208, 150), radius=74, seed=3):
    """The ground breaks into slabs that fall in. What is left is a hole: below its far rim its wall of rock, then nothing, and far below a mist that turns."""
    w, h = size; mx, my = w / 2, h / 2; which, gap, key = pit(size, radius, seed); im = Image.new("RGBA", size); p = im.load(); k = radius / 74
    level = (0, .3, .58, .84, 1, 1, 1, 1, 1, 1, .62, .25)[frame]; reach = (.8, 1.02, 1.14, 1.2, 1.2, 1.2, 1.2, 1.2, 1.2, 1.2, 1.12, .95)[frame]; beat = frame - 5 if 5 <= frame < 10 else 0
    sink = min(1, level + .2); open_ = [key[c] < level for c in which]; n = w * h; up, dn, lf, rt = [0] * n, [0] * n, [0] * n, [0] * n
    for x in range(w):
        run = 0
        for y in range(h): i = y * w + x; run = run + 1 if open_[i] else 0; up[i] = run
        run = 0
        for y in range(h - 1, -1, -1): i = y * w + x; run = run + 1 if open_[i] else 0; dn[i] = run
    for y in range(h):
        run = 0
        for x in range(w): i = y * w + x; run = run + 1 if open_[i] else 0; lf[i] = run
        run = 0
        for x in range(w - 1, -1, -1): i = y * w + x; run = run + 1 if open_[i] else 0; rt[i] = run
    deep = 36 * k * (.5 + .5 * level); cx, cy = mx, my + 9 * k
    for y in range(h):
        for x in range(w):
            i = y * w + x; kk = key[which[i]]; g = gap[i]
            if not open_[i]:
                edge = any(0 <= x + a < w and 0 <= y + b < h and open_[(y + b) * w + x + a] for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))); torn = soft(x / 8 + 3, y / 6, seed + 4)
                if edge: p[x, y] = WALL[0]
                elif frame < 10 and kk < sink: p[x, y] = WALL[0] if g < .8 else veil(WALL[0], 170) if kk < level + .1 or g < 1.7 else veil(WALL[1], 110)          # a slab that sinks
                elif kk < 1 and g < (.9 if frame < 10 else .7) and (kk < level + .42 or torn < .5): p[x, y] = WALL[0] if g < .55 else veil(WALL[0], 170)          # cracks where it will break
                elif kk < reach and g < (.8 if kk < 1.1 else .55) * (1.5 - 1.6 * torn): p[x, y] = WALL[0] if g < .45 and kk < 1.1 else veil(WALL[0], 170)          # torn cracks around it
                continue
            u = up[i]; high = min(deep, (u + dn[i]) * .56); z = u + (soft(x / 3.2, 0, seed) - .5) * 6 + (soft(x / 11, y / 9, seed + 1) - .5) * 4; side = 3 + 5 * soft(y / 5, 1, seed + 2)
            if z < high or u <= 2:          # the far wall of rock, darker the deeper it goes
                t = 5 - int(clamp(max(0, z) / high if high else 0) * 4.99)
                if u <= 2: t = 6
                elif int((u + soft(x / 8, 3, seed) * 5) / 4) % 2 == 0 or g < .7: t -= 1
                p[x, y] = WALL[clamp(t, 1, 6)]; continue
            if lf[i] < side or rt[i] < side: p[x, y] = WALL[(1, 2)[lf[i] <= 1] if lf[i] < side else (2, 4)[rt[i] <= 1 + (y % 3 == 0)]]; continue          # its walls at the sides
            dx, dy = x + .5 - cx, (y + .5 - cy) / FLAT; r = math.hypot(dx, dy); a = math.atan2(dy, dx); strong = clamp(1.45 - 1.75 * r / (radius * (.78 + .26 * around(a, 7, seed))))
            v = (.7 * loopy(a / TAU * 15 + r * .085 / k - beat, r / (7 * k), seed, 5) + .3 * loopy(a / TAU * 30 + r * .2 / k - 2 * beat, r / (4 * k), seed + 1, 10)) * (.4 + .6 * strong) if frame >= 4 and strong else 0
            p[x, y] = MIST[4] if v > .75 else MIST[3] if v > .67 else MIST[2] if v > .59 else MIST[1] if v > .52 else MIST[0] if v > .45 else VOID
    for j in range((0, 3, 5, 7, 9, 0, 0, 0, 0, 0, 9, 7)[frame]):          # dust where it breaks
        a = TAU * (j + noise(j, frame)) / 9; far = radius * (.8 + .26 * around(a, 7, seed)) * (level if frame < 10 else 1) + 4
        cloud(p, size, mx + math.cos(a) * far, my + math.sin(a) * far * FLAT - 3, 13 * k, 7 * k, j + frame, DUST, .44, True)
    return tidy(im)


@functools.lru_cache(None)
def slab_shape():
    rng = random.Random(5); return tuple((math.cos(a) * r, math.sin(a) * r) for a, r in ((TAU * (i + rng.uniform(-.25, .25)) / 7, rng.uniform(8.5, 12)) for i in range(7)))


def falling_slab(frame):
    """A piece of ground, a flat stone with earth on it, that tips over the rim and falls: smaller and darker with every picture."""
    w, h = 36, 40; cx, cy, k, tip, roll, dark = ((18, 10, 1, 0, 0, 0), (18, 11, 1, 24, 6, 0), (18, 14, .95, 55, 14, .1), (18, 19, .82, 100, 24, .3), (18, 24, .68, 152, 32, .5), (18, 28, .54, 208, 38, .68),
                                                (18, 31, .4, 265, 42, .82), (18, 33.5, .27, 318, 46, .92))[frame]
    ca, sa, cb, sb = math.cos(math.radians(tip)), math.sin(math.radians(tip)), math.cos(math.radians(roll)), math.sin(math.radians(roll)); thick = 7
    def turned(x, y, z): y, z = y * ca - z * sa, y * sa + z * ca; return (x * cb - y * sb, x * sb + y * cb, z)
    top = slab_shape(); A = [turned(x, thick / 2, z) for x, z in top]; B = [turned(x, -thick / 2, z) for x, z in top]; n = len(top)
    faces = [(A, "top"), (B, "bottom")] + [([A[i], A[(i + 1) % n], B[(i + 1) % n], B[i]], "side") for i in range(n)]; seen = []
    for points, kind in faces:
        mid = [sum(q[i] for q in points) / len(points) for i in range(3)]; a, b, c = points[0], points[1], points[2]; u = [b[i] - a[i] for i in range(3)]; v = [c[i] - a[i] for i in range(3)]
        nx, ny, nz = u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]; l = math.sqrt(nx * nx + ny * ny + nz * nz) or 1; nx, ny, nz = nx / l, ny / l, nz / l
        if nx * mid[0] + ny * mid[1] + nz * mid[2] < 0: nx, ny, nz = -nx, -ny, -nz
        if ny * .72 + nz * .69 <= .02: continue          # it faces away
        light = -nx * .5 + ny * .62 + nz * .6
        seen.append((mid[1] * .72 + mid[2] * .69, points, (1 + (light < .5) if kind == "top" else 3 if kind == "bottom" else 4 if light > .45 else 5 if light > .05 else 6, 0, 0, 255)))
    d = Drawing(w, h)
    for _, points, colour in sorted(seen, key=lambda s: s[0]): d.poly([(cx + x * k, cy + (z * .72 - y * .69) * k) for x, y, z in points], colour)
    im = d.done(); p = im.load()
    def deeper(colour): return tuple(round(lerp(q, e, dark)) for q, e in zip(colour, (26, 8, 34))) + (255,)
    for y in range(h):          # earth and grass on top, layers of rock at its sides
        for x in range(w):
            if not p[x, y][3]: continue
            face = p[x, y][0]; u, v = int((x - cx) / k / 1.6 + 40), int((y - cy) / k / 1.6 + 40); n = noise(u, v, 3)
            if face < 3: c = GRASS[2 + (face == 1)][:3] if noise(int((x - cx) / k / 2 + 40), int((y - cy) / k / 1.4 + 40), 8) < .2 else ((150, 118, 80), (196, 164, 112), (222, 196, 146))[(n > .2) + (n > .88)] if face == 1 else ((122, 92, 66), (160, 128, 88))[n > .25]
            elif face == 3: c = (44, 26, 38) if n < .35 else (62, 38, 46)
            else: c = ((150, 108, 74), (108, 74, 58), (74, 48, 48))[face - 4]; c = tuple(q * 4 // 5 for q in c) if int((y - cy) / k * .7 + 40) % 3 == 0 or n < .14 else c
            p[x, y] = deeper(c)
    im = outlined(im, tuple(round(lerp(q, e, dark)) for q, e in zip((34, 18, 26), MIST[1][:3])) + (255,)); p = im.load()
    for i in range((0, 3, 4, 4, 3, 2, 0, 0)[frame]):          # earth that trickles off it
        x, y = int(cx + (noise(i, frame, 1) - .5) * 22 * k), int(cy - 4 - noise(i, frame, 2) * 7)
        if 0 < x < w - 1 and 0 < y < h - 1 and not p[x, y][3] and not p[x, y + 1][3]: p[x, y] = (150, 112, 78, 255); p[x, y + 1] = (74, 48, 44, 255)
    if frame == 7:
        for i in range(3): x, y = int(cx + (i - 1) * 3), int(cy + 3 - abs(i - 1)); put(p, (w, h), x, y, MIST[1], True); put(p, (w, h), x, y - 1, MIST[2], True)
    return im


ARM, TALON = 1, 2
HAND = ((46, .1, .5, 0), (28, .2, .35, 0), (12, .6, .15, 1), (2, 1, 0, 1), (0, 1, .14, 2), (4, .8, .55, 2), (9, .55, .95, 1), (24, .4, 1, 0), (44, .3, 1, 0), (80, 0, 1, 0))


def abyss_claw(frame, k=1.0):
    """A hand of shadow and stone with four talons: it comes up, spreads, grabs and tears back down."""
    w, h = round(48 * k), round(64 * k); size = (w, h); sink, spread, curl, glow = HAND[frame]; thin = max(k, .7); f = Field(w, h); im = Image.new("RGBA", size); p = im.load()
    def at(x, y): return (x * k, (y + sink) * k)
    def aim(a): return (math.sin(a), -math.cos(a))
    stroke(f, [at(25, 70), at(26, 55), at(23.5, 43), at(23, 35)], [6.4 * k, 5.2 * k, 4.3 * k, 5.4 * k], 1, ARM); f.stamp(*at(23, 30.5), 6.3 * k, 0, 1.2, ARM); tips = []
    fingers = [(lerp(shut, wide, spread), 23, 30, long, 95, 1) for wide, shut, long in ((-60, -25, 15), (-25, -9, 19.5), (7, 5, 20.5), (38, 20, 16.5))] + [(lerp(66, 108, spread), 26.5, 34, 11, -40, .8)]
    for j, (deg, ox, oy, long, bend, fat) in enumerate(fingers):
        a = math.radians(deg); b = a + math.radians(curl * bend * .62); c = a + math.radians(curl * bend * 1.5 + (14 if bend > 0 else -14))
        base = (ox + aim(a)[0] * 5, oy + aim(a)[1] * 5); mid = (base[0] + aim(a)[0] * long * .44, base[1] + aim(a)[1] * long * .44); nail = (mid[0] + aim(b)[0] * long * .3, mid[1] + aim(b)[1] * long * .3)
        end = (nail[0] + aim(c)[0] * long * .36, nail[1] + aim(c)[1] * long * .36); z = 2 + j * .1
        stroke(f, [at(*base), at(*mid), at(*nail)], [2.7 * k * fat, 2.2 * k * fat, 1.7 * thin * fat], z, ARM); f.line(at(*nail), at(*end), 1.6 * thin * fat, .3, 0, 0, z + .05, TALON, fine=.4); tips.append(at(*end))
    for y in range(h):
        for x in range(w):
            i = y * w + x; d = f.d[i]
            if d > 1: continue
            line, shade, body, light, core = HORN if f.id[i] == TALON else SHADE; rr = f.r[i]; deep = d + rr
            lit = f.d[max(0, i - w - 1)] > 0 or f.d[max(0, i - w)] > .4; dark = f.d[min(w * h - 1, i + w + 1)] > 0 and rr > 1.5
            c = line if d > 0 else core if deep <= rr - 1.7 and not dark else light if lit else shade if dark else body
            if f.id[i] == ARM and d < -.9:
                ys = y - sink * k; vein = abs(soft(x / (4.2 * k) + 3, ys / (4.2 * k), 6) - .5)
                if vein < (.02, .034, .05)[glow]: c = (MIST[2], MIST[3], MIST[4])[glow] if vein > .014 or not glow else (MIST[3], MIST[4], WHITE)[glow]          # light of the depth in its cracks
                elif noise(int(x / (2.6 * k)), int(ys / (2.6 * k)), 9) < .3 and rr > 2: c = (86, 70, 100, 255) if lit or noise(x, int(ys), 2) < .3 else (52, 40, 66, 255)          # plates of stone
            p[x, y] = c
    if frame in (7, 8):          # what its talons tore
        for j, (x, y) in enumerate(tips[:4]):
            x0 = w / 2 + (j - 1.5) * 8.5 * k - 3 * k; y0 = (7 + abs(j - 1.5) * 4) * k; y1 = min(y, h - 7 * k); n = max(2, int(y1 - y0))
            for q in range(n):
                u = q / n; xx = int(lerp(x0, x, u ** 1.6) + 2.2 * k * math.sin(u * math.pi)); yy = int(y0 + q)
                if frame == 8 and (u > .6 or noise(q // 4, j, 3) < .45): continue
                put(p, size, xx, yy, MIST[4] if u > .8 and frame == 7 else MIST[3] if u > .45 else MIST[2] if frame == 7 else veil(MIST[2], 170)); put(p, size, xx + 1, yy, veil(MIST[1], 170) if u > .2 else veil(MIST[0], 110))
    n = (2, 1, 0, 0, 0, 0, 0, 1, 2, 3)[frame]
    cloud(p, size, w / 2, h - 2.5 * k, (13, 15, 17, 18)[n] * k, (4.5, 6, 8, 9)[n] * k, 3 + frame, GLOOM, .34 + (frame == 9) * .06)
    for i in range(-10, 11):          # the rim it reaches over
        if noise(i, 3) < .66 - abs(i) * .04: put(p, size, int(w / 2 + i * k), h - 1, WALL[1] if i % 2 else WALL[2], True); noise(i, 5) < .3 and put(p, size, int(w / 2 + i * k), h - 2, WALL[3], True)
    for i in range((4, 4, 2, 0, 3, 0, 3, 5, 5, 4)[frame] if k >= 1 else 0):
        x, y = int(w / 2 + (noise(i, frame, 1) - .5) * 34), int(h - 5 - noise(i, frame, 2) * (14 if frame in (0, 1, 8, 9) else 50))
        if 1 < x < w - 2 and 1 < y < h - 2 and not p[x, y][3]: glint(p, size, x, y, i % 2 == 0, (0, MIST[1], MIST[2], MIST[3], MIST[4]))
    return tidy(im)


# The monolith ---------------------------------------------------------------------------------------------------------------------
# Signs made of lines between the points of a grid, three wide and four high.
SIGNS = (((0, 0, 0, 3), (0, 0, 2, 1), (2, 1, 0, 2)), ((1, 0, 1, 3), (0, 1, 1, 0), (1, 0, 2, 1)), ((0, 0, 2, 3), (2, 0, 0, 3)), ((0, 0, 0, 3), (2, 0, 2, 3), (0, 1, 2, 2)),
         ((1, 0, 0, 1.5), (0, 1.5, 1, 3), (1, 0, 2, 1.5), (2, 1.5, 1, 3)), ((0, 0, 2, 1), (2, 1, 0, 2), (0, 2, 2, 3)), ((1, 0, 1, 3), (0, 2, 1, 3), (1, 3, 2, 2)), ((0, 3, 1, 0), (1, 0, 2, 3), (.5, 1.5, 1.5, 1.5)))
GLOWS = (((74, 20, 84, 255), RUNE[0], RUNE[1]), (RUNE[0], RUNE[2], RUNE[3]), (RUNE[1], RUNE[3], WHITE))


def off_line(x, y, a, b, c, d):
    ux, uy = c - a, d - b; t = clamp(((x - a) * ux + (y - b) * uy) / (ux * ux + uy * uy)); return math.hypot(x - a - ux * t, y - b - uy * t)


def rune(p, size, cx, cy, which, sx, sy, level, allowed=None):
    """A sign of light. level: 0 it glimmers, 1 it glows, 2 it flares."""
    tones = GLOWS[level]; wide = (1.2, 1.45, 2.3)[level]; lines = [((a - 1) * sx, (b - 1.5) * sy, (c - 1) * sx, (d - 1.5) * sy) for a, b, c, d in SIGNS[which]]
    for y in range(max(0, int(cy - 1.5 * sy - 3)), min(size[1], int(cy + 1.5 * sy + 4))):
        for x in range(max(0, int(cx - sx - 3)), min(size[0], int(cx + sx + 4))):
            if allowed and not allowed(x, y): continue
            d = min(off_line(x + .5 - cx, y + .5 - cy, *l) for l in lines)
            if d < wide: p[x, y] = tones[2] if d < (.6 if level < 2 else .95) else tones[1] if d < wide * .62 else tones[0]


@functools.lru_cache(None)
def standing_stone(k=1.0, level=1, broken=0.0):
    """A black-violet stone, taller than wide: its front and its right side, its top cut at a slant. Signs glow down its front."""
    w, h = round(40 * k), round(84 * k); size = (w, h); im = Image.new("RGBA", size); p = im.load(); cx = w / 2; top = 2 * k; H = h - top; left, edge = [0.0] * h, [0.0] * h
    mids, which, gap = plates(w, h, 11, 15 * k, (15 * k, 40 * k), 13, 1.0, 4.0)
    for y in range(h):
        t = (y + .5 - top) / H
        if t < 0: continue
        c = cx + (1 - t) * 1.6 * k - 1.2 * k; hw = (8.4 + 4.4 * t ** .8) * k; xl = c - hw + (soft(y / (6 * k), 1, 3) - .5) * 3.2 * k; xr = c + hw + (soft(y / (7 * k), 5, 4) - .5) * 3.2 * k
        side = xr - (5.2 + 1.6 * soft(y / (9 * k), 2, 6)) * k; left[y], edge[y] = xl, side
        for x in range(w):
            px = x + .5
            if not xl <= px <= xr: continue
            dt = y + .5 - (top + abs(px - (c - 3.5 * k)) * .55 + soft(x / (3 * k), 9, 8) * 2.2 * k)
            if dt < 0 or y + .5 > h - noise(x // 2, 77) * 3.4 * k - (abs(px - c) / hw) ** 2 * 3.5 * k: continue          # its ragged foot
            v = soft(x / (5 * k) + 3, y / (8 * k), 11)
            if px > side: tone = 2 if dt < 2 * k else 0 if noise(x // 2, y // 3, 5) < .22 else 1; tone = 3 if px - side < 1 and noise(y // 3, 2) < .62 else tone
            else:
                tone = 3 if v > .62 else 1 if v < .26 else 2; dl = px - xl
                if dl < 1.4 * k: tone = 5 if noise(y // 2, 6) < .72 else 4
                elif dl < 3 * k: tone = 4 if v > .4 else 3
                if dt < 2.4 * k: tone = 5 if dt < 1.3 * k else 4
                elif abs(soft(x / (4 * k), y / (7 * k), 21) - .5) < .026 or noise(x // 2, y // 2, 31) < .035: tone = 1
            if broken and gap[y * w + x] < 1.5 * broken: tone = -1 if gap[y * w + x] < .75 * broken else 5 if noise(x, y, 9) < .3 * level else 3          # it cracks
            p[x, y] = STONE[tone + 1]
    signs = ((.17, 0), (.335, 4), (.5, 1), (.665, 5), (.83, 3)) if k > .7 else ((.25, 0), (.5, 4), (.75, 1))
    def front(x, y): return p[x, y][3] and left[y] + 1.5 < x + .5 < edge[y] - .8
    for t, sign in signs:
        y = int(top + H * t); rune(p, size, (left[y] + edge[y]) / 2 + .3, y, sign, 2.7 * max(k, .8), 3.1 * max(k, .78), level, front)
    return outlined(im, STONE[0]), which, mids


def monolith(): return standing_stone()[0]


def monolith_slam(frame):
    """The stone has struck the ground: dust, its signs flare and send bows of light to both sides, it cracks and falls to pieces."""
    w, h = 56, 92; size = (w, h); im = Image.new("RGBA", size); p = im.load(); level = (2, 2, 2, 2, 1, 1, 1, 0, 1, 0, 0, 0)[frame]; broken = (0, 0, 0, 0, 0, .4, .7, 1, 1, 1, 1, 1)[frame]
    bury = 2 if frame == 0 else 5; step = max(0, frame - 7); stone, which, mids = standing_stone(1.0, level, broken); ox, oy = 8, h - 84 + bury; q = stone.load(); mx = w / 2
    if 1 <= frame <= 4:          # bows of light
        R = (9, 16, 22.5, 27)[frame - 1]; thick = (2.4, 2.0, 1.5, 1.0)[frame - 1]
        for y in range(h):
            for x in range(w):
                dx, dy = x + .5 - mx, (y + .5 - 46) / 2.5; r = math.hypot(dx, dy); th = thick * clamp(1.25 - abs(dy) / (R * .62)) * clamp((.72 - around(math.atan2(dy, dx), 9, frame)) * 5)
                d = abs(r - R)
                if th > .4 and d < th + .9: p[x, y] = (WHITE if frame < 3 else RUNE[4]) if d < th * .4 else RUNE[2] if d < th else RUNE[0]
    for y in range(84):
        for x in range(40):
            if not q[x, y][3]: continue
            c = which[y * 40 + x]; sx, sy = mids[c]; n = max(0, step - (1 - (sy + 42) / 84) * 1.25) if step else 0
            if step == 4 and noise(x // 2, y // 2, 3) < .45: continue
            tx, ty = x + ox + round(sx * .13 * n + (noise(c, 3) - .5) * 2.4 * n), y + oy + round(4.6 * n * n)
            if 0 <= tx < w and 0 <= ty < h: p[tx, ty] = q[x, y]
    if step:          # what is left of it
        high, wide = (5, 9, 12, 11)[step - 1], (15, 20, 24, 26)[step - 1]
        for x in range(w):
            top = high * (1 - ((x + .5 - mx) / wide) ** 2) * (.55 + .7 * soft(x / 3, 1, 9))
            for j in range(int(top) if abs(x + .5 - mx) < wide else 0):
                y = h - 1 - j; v = noise(x // 2, y // 2, 14); p[x, y] = STONE[0] if j == int(top) - 1 and v < .5 else RUNE[1] if v < .04 else STONE[5 if j >= int(top) - 2 else 2 + int(v * 3)]
    for i in range(-17, 18):          # the ground it broke
        if noise(i, 3) < .8 - abs(i) * .03: put(p, size, int(mx) + i, h - 1, STONE[1] if i % 2 else STONE[2], True); noise(i, 5) < .3 and put(p, size, int(mx) + i, h - 2, STONE[1])
    if frame == 0:
        for y in range(h - 16, h):
            for x in range(w):
                v = star_ray(x + .5 - mx, (y + .5 - (h - 4)) * 1.5, 15)
                if v > 4: p[x, y] = WHITE
                elif v > 1.2: p[x, y] = RUNE[3]
                elif v > -.6: p[x, y] = RUNE[1]
    puffs = (((13, 87, 13, 5), (43, 87, 13, 5)), ((9, 85, 12, 7), (47, 85, 12, 7)), ((8, 82, 11, 9), (48, 82, 11, 9)), ((8, 80, 10, 9), (48, 80, 10, 9)), (), (), (), (), ((28, 87, 22, 6),), ((28, 85, 26, 9),), ((28, 83, 27, 11),), ((28, 82, 27, 11),))[frame]
    for j, (x, y, rx, ry) in enumerate(puffs): cloud(p, size, x, y, rx, ry, 5 + j + frame, ASH, .36 + (.1 if frame in (3, 11) else .04 if frame in (2, 10) else 0), frame >= 8)
    for i in range((6, 7, 6, 4, 2, 2, 3, 3, 5, 6, 6, 5)[frame]):
        if frame < 3: a = -math.pi / 2 + (i - 3) * .42; far = 9 + frame * 7 + 5 * noise(i, 3); x, y = int(mx + math.cos(a) * far * 1.5), int(h - 4 + math.sin(a) * far)
        else: x, y = int(mx + (noise(i, frame, 1) - .5) * 48), int(8 + noise(i, frame, 2) * 70) - (frame > 8) * 4
        if 1 < x < w - 2 and 1 < y < h - 2 and not p[x, y][3]:
            if frame < 3 and i % 2: p[x, y] = STONE[4]; p[x, y + 1] = STONE[1]
            else: glint(p, size, x, y, i % 3 == 0, RUNE)
    return tidy(im)


def rune_web(frame, size=(90, 64), radius=42, seed=7):
    """The ground around the stone breaks into slabs. Light runs through the cracks, a sign lights up on some of the slabs."""
    w, h = size; mx, my = w / 2, h / 2; mids, which, gap = plates(w, h, 30, 10.5, (radius, radius), seed, FLAT, 4.0); im = Image.new("RGBA", size); p = im.load()
    front = (15, 31, 99, 99, 99, 99, 99, 99, 99)[frame]; heat = (4, 4, 3, 3, 2, 2, 1, 0, 0)[frame]; thin = (1, 1, 1, 1, 1, 1, .8, .6, .4)[frame]
    for y in range(h):
        for x in range(w):
            dx, dy = x + .5 - mx, (y + .5 - my) / FLAT; r = math.hypot(dx, dy); a = math.atan2(dy, dx)
            if r > min(front, radius * (.74 + .3 * around(a, 5, seed))): continue
            g = gap[y * w + x]; th = (2.1 * (1 - r / radius) + .62) * thin
            if g > th or (frame >= 7 and soft(x / 4, y / 3, 4) < .2 + (frame - 7) * .2): continue
            hot = heat if r < front - 9 else 4
            if g < th * .42 and th > .9 and hot: p[x, y] = (0, RUNE[1], RUNE[2], RUNE[3], WHITE)[hot]
            else: p[x, y] = (46, 22, 70, 255) if frame < 7 else veil((46, 22, 70), 170)
    if frame == 0:
        for y in range(h):
            for x in range(w):
                v = star_ray(x + .5 - mx, (y + .5 - my) / FLAT, 13)
                if v > 4: p[x, y] = WHITE
                elif v > 1: p[x, y] = RUNE[3]
    chosen = []
    for i in sorted(range(len(mids)), key=lambda i: noise(i, seed)):
        x, y = mids[i]; r = math.hypot(x, y)
        if 15 < r < radius * .76 and all(math.hypot(x - u, y - v) > 17 for u, v, _ in chosen) and len(chosen) < 7: chosen.append((x, y, i))
    for j, (x, y, i) in enumerate(chosen):
        r = math.hypot(x, y); level = (None, None, 2 if r < 24 else None, 2, 1, 2 if j % 2 else 1, 1 if j % 2 else 0, None if j % 2 else 0, None)[frame]; sx, sy = int(mx + x), int(my + y * FLAT)
        if level is not None: rune(p, size, sx + .5, sy + .5, (j * 3 + 1) % 8, 2.3, 1.75, level)
        elif frame >= 7 and (j + frame) % 2: glint(p, size, sx, sy - 3 - (frame - 7) * 3, j % 3 == 0, RUNE)
    return tidy(im)


# Zero gravity ---------------------------------------------------------------------------------------------------------------------
LIFT = ((-22, 1, 0), (-14, 1, 0), (-4, 2, 0), (6, 2, 0), (16, 2, 0), (26, 2, 0), (34, 2, 0), (37, 3, 0), (14, 2, 0), (-7, 0, 0), (-15, 0, 3), (-22, 0, 5))


def float_rock(frame):
    """A clump of earth with grass on it and roots below. It tears loose, rises in a pink light, hangs there and falls back."""
    w, h = 44, 72; size = (w, h); lift, aura, split = LIFT[frame]; im = Image.new("RGBA", size); p = im.load(); ground = h - 2; y0 = ground - lift - 26; sway = (frame % 3 - 1) * .8
    for i in range(-13, 14):          # the hole it leaves
        if frame in (0, 11): continue
        high = 1 + (abs(i) < 9) + (abs(i) < 5 and noise(i, 2) < .6)
        for j in range(high): put(p, size, 22 + i, h - 1 - j, SOIL[0] if j < high - 1 or abs(i) > 11 else SOIL[1], True)
        if noise(i, 6) < .34: put(p, size, 22 + i, h - 1 - high, SOIL[2 + (i % 2)], True)
    rock = Image.new("RGBA", size); q = rock.load()
    for v in range(27):
        y = y0 + v
        if not 0 <= y < ground - (1 if frame < 9 else 0): continue
        c = 22 + 1.5 * math.sin(v / 6); body = 13 * (1 - (max(0, v - 4) / 22.5) ** 1.6) ** .62 if v < 26 else 0; cap = 13 - max(0, 3 - v) * 1.3
        xl = c - min(body, cap) - (soft(v / 3, 1, 5) - .5) * 4 * (v > 3); xr = c + min(body, cap) + (soft(v / 3, 7, 6) - .5) * 4 * (v > 3)
        for x in range(w):
            px = x + .5
            if not xl <= px <= xr: continue
            u = (px - xl) / max(1, xr - xl); n = noise(x // 2, v // 2, 8); turf = 4.2 + 1.6 * soft(x / 3, 2, 3)
            if v < turf: c_ = GRASS[4] if v < 1 and n < .5 else GRASS[3] if v < 1.6 or (u < .3 and n < .6) else GRASS[1] if v > turf - 1.3 else GRASS[2]
            elif n < .1 and v > 7: c_ = (156, 150, 156, 255) if u < .5 else (104, 98, 112, 255)          # stones in it
            else: c_ = SOIL[4 if u < .14 else 3 if u < .36 and n < .7 else 1 if u > .8 or (n > .8 and v % 5 < 2) else 2]
            tx = x + (split if px > c else -split)
            if 0 <= tx < w: q[tx, y] = c_
    rock = outlined(rock, SOIL[0]); q = rock.load()
    for x in range(1, w - 1):          # blades of grass
        if noise(x, 4) < .34 and 1 < y0 < ground and q[x, y0][3] and q[x - 1, y0][3] and q[x + 1, y0][3]:
            q[x, y0 - 1] = GRASS[2]
            if noise(x, 9) < .4: q[x, y0 - 2] = GRASS[3]
    for y in range(ground, h):
        for x in range(w): q[x, y] = NONE
    if aura:          # the light that lifts it
        near = {}
        for y in range(h):
            for x in range(w):
                if not q[x, y][3]: continue
                for j in range(-3, 4):
                    for i in range(-3, 4):
                        d = math.hypot(i, j)
                        if d <= 3.2 and 0 <= x + i < w and 0 <= y + j < h and not q[x + i, y + j][3]: near[(x + i, y + j)] = min(near.get((x + i, y + j), 9), d)
        for (x, y), d in near.items():
            if y >= ground: continue
            if d < 1.5: c = (PINK if aura == 3 else AURA[0]) if aura > 1 else AURA[1]
            elif d < 2.5: c = AURA[0] if aura == 3 else AURA[1] if aura == 2 and noise(x // 2, y // 2, frame) < .75 else None
            else: c = AURA[1] if aura == 3 and noise(x // 2, y // 2, 5) < .6 else None
            if c: put(p, size, x, y, c)
    for j in range(6 if frame < 9 else 0):          # roots
        x = 22 + (j - 2.5) * 3.6; v = 25 - abs(j - 2.5) * 3.2; long = (9, 14, 11, 15, 10, 8)[j] * (1.5 if frame == 2 else 1)
        for s in range(int(long)):
            y = int(y0 + v + s); xx = int(x + 1.6 * math.sin(s / 3 + j * 2) * min(1, s / 4) + sway * s / 8)
            if 0 <= y < ground and 0 <= xx < w and not q[xx, y][3]: q[xx, y] = (206, 172, 122, 255) if s < long * .6 else (132, 98, 70, 255)
    im.alpha_composite(rock); p = im.load()
    if frame == 8:          # it falls
        for i in range(5):
            x = 12 + i * 5
            for y in range(max(1, y0 - 16 - i % 2 * 5), y0 - 4):
                if noise(y // 3, i, 2) < .7 and not p[x, y][3]: p[x, y] = AURA[0] if y > y0 - 10 else AURA[1]
    puffs = ((), (), (), (), (), (), (), (), (), ((9, 66, 11, 6), (35, 66, 11, 6), (22, 68, 16, 4)), ((7, 63, 10, 8), (37, 63, 10, 8), (22, 66, 18, 6)), ((22, 64, 20, 8),))[frame]
    for j, (x, y, rx, ry) in enumerate(puffs): cloud(p, size, x, y, rx, ry, 4 + j + frame, DUST, .36 + (frame == 11) * .1, True)
    if frame == 11:          # a heap of earth
        for x in range(w):
            top = 6 * (1 - ((x + .5 - 22) / 15) ** 2) * (.5 + .8 * soft(x / 3, 1, 4))
            for j in range(int(top) if abs(x - 21.5) < 15 else 0): n = noise(x // 2, j // 2, 3); p[x, h - 1 - j] = SOIL[0] if j == int(top) - 1 and n < .4 else GRASS[2] if n < .14 else SOIL[1 + int(n * 3)]
    for i in range((3, 4, 5, 4, 4, 4, 5, 7, 3, 6, 5, 3)[frame]):          # crumbs fall, sparks rise
        if frame in (9, 10): a = -math.pi / 2 + (i - 2.5) * .5; far = 9 + (frame - 9) * 8 + 5 * noise(i, 3); x, y = int(22 + math.cos(a) * far * 1.3), int(h - 5 + math.sin(a) * far)
        else: x, y = int(22 + (noise(i, frame, 1) - .5) * 30), int(clamp(y0 + 26 + noise(i, frame, 2) * (ground - y0 - 26), 3, ground - 2)) if i % 2 or frame > 8 else int(clamp(y0 - 4 + noise(i, frame, 5) * 30, 3, ground - 2))
        if 1 < x < w - 2 and 1 < y < h - 3 and not p[x, y][3] and not p[x, y + 1][3]:
            if i % 2 or frame >= 9: p[x, y] = SOIL[3]; p[x, y + 1] = SOIL[1]
            elif frame < 9: glint(p, size, x, y, i % 4 == 0, (0, AURA[1], PINK, PINK, WHITE))
    return im


def flake(p, size, cx, cy, rx, ry, lift, seed):
    """A flat chip of earth and its shadow on the ground below it."""
    for y in range(int(cy - ry - lift - 2), int(cy + ry + 3)):
        for x in range(int(cx - rx - 2), int(cx + rx + 3)):
            if not (0 <= x < size[0] and 0 <= y < size[1]): continue
            dx = (x + .5 - cx) / rx; wob = (noise(x // 2, seed) - .5) * .5; e = dx * dx + ((y + .5 - cy + lift) / ry) ** 2 + wob
            if e < 1:
                dy = (y + .5 - cy + lift) / ry; p[x, y] = SOIL[0] if e > .62 and dy > 0 else SOIL[4] if dy < -.45 or (dx < -.5 and dy < .2) else SOIL[3] if dy < .1 else SOIL[2]
                if lift == 0: p[x, y] = SOIL[0] if e > .5 else veil(SOIL[1], 170)
            elif lift and dx * dx + ((y + .5 - cy - 1) / ry) ** 2 + wob < .8: put(p, size, x, y, veil(GRAV[0], 110))


def gravity_web(frame, size=(200, 144), radius=90, seed=8):
    """A net of violet light that sags into a funnel in the middle, as if the room were dented there. Flakes of the ground hover over it."""
    grown, beat, fade = stage(frame, 4, 4); w, h = size; mx, my = w / 2, h / 2 - 9; im = Image.new("RGBA", size); p = im.load(); front = radius * grown if grown <= 1 else 1e9
    wob = math.sin(TAU * beat / 4) if beat is not None else 0; D = 25 * (1 + .2 * wob) * min(1, grown) ** .7 * (1, .55, .2)[fade]; ca, sa = way(.42); S = 21; thin = (1, .8, .55)[fade]
    band = radius * (1 - (beat + .5) / 4) if beat is not None else None; f = Field(w, h)
    def spot(gx, gy): r = math.hypot(gx, gy); pull = 1 - .3 / (1 + r * r / 500); return (mx + gx * pull, my + gy * pull * FLAT + D / (1 + r * r / 560))
    def far(i, axis): return min(front, radius * (.7 + .3 * noise(i, axis, seed)))
    for axis in (0, 1):
        for i in range(-4, 5):
            last = None
            for q in range(-radius, radius + 1, 2):
                a, b = (i * S, q) if axis else (q, i * S); gx, gy = a * ca - b * sa, a * sa + b * ca; r = math.hypot(gx, gy)
                if r > far(i, axis): last = None; continue
                at = spot(gx, gy); rad = (.45 + 1.05 * clamp(1 - r / (radius * .85))) * thin * clamp((far(i, axis) - r) / 16 + .3)
                if last: f.line(last[0], at, last[1], rad, last[2], r, 0, 1)
                last = (at, rad, r)
    for i in range(-4, 5):          # knots where the lines cross
        for j in range(-4, 5):
            gx, gy = i * S * ca - j * S * sa, i * S * sa + j * S * ca; r = math.hypot(gx, gy)
            if r < min(far(i, 1), far(j, 0)) - 6 and fade < 2: f.stamp(*spot(gx, gy), (1.0 + 1.0 * clamp(1 - r / (radius * .85))) * thin, r, 1, 2)
    for y in range(h):
        for x in range(w):
            i = y * w + x; d = f.d[i]
            if d > 1: continue
            rr = f.r[i]; r = f.t[i]
            if d > 0:
                if rr >= .8: p[x, y] = veil(GRAV[0], 170)
                continue
            tone = 4 if f.id[i] == 2 and d < -.5 else 3 if f.id[i] == 2 or (rr > 1.05 and d < -.8) else 2
            if grown <= 1 and r > front - 9: tone = 5
            elif band is not None and band - 19 < r <= band: tone += 1
            p[x, y] = WHITE if tone >= 5 else GRAV[tone]
    cx, cy = spot(0, 0)
    for y in range(int(cy - 6), int(cy + 7)):          # the dent
        for x in range(int(cx - 8), int(cx + 9)):
            r = math.hypot(x + .5 - cx, (y + .5 - cy) / FLAT)
            if r < 6 and fade < 2 and 0 <= y < h: p[x, y] = WHITE if r < 1.6 else PINK if r < 2.9 else GRAV[1] if r < 4.2 else veil(GRAV[0], 170)
    rng = random.Random(seed); spots = []
    while len(spots) < 20:
        a = TAU * rng.random(); q = rng.uniform(30, 92); x, y = math.cos(a) * q, math.sin(a) * q
        if all(math.hypot(x - u, y - v) > 20 for u, v, *_ in spots): spots.append((x, y, rng.uniform(4, 7.5), rng.randrange(4), q))
    for j, (x, y, rx, phase, q) in sorted(enumerate(spots), key=lambda s: s[1][1]):
        if q > front - 6: continue
        rise = 3 + 4 * (1 - q / 95); lift = round(rise * min(1, (front - q) / 40)) if grown <= 1 else round(rise + 1.2 * math.sin(TAU * (beat + phase) / 4)) if beat is not None else round(rise * (.5, 0)[fade - 1])
        sx, sy = spot(x, y); flake(p, size, sx, sy, rx, rx * .48, lift, j)
        if beat is not None and (j + beat) % 4 == 0: glint(p, size, int(sx), int(sy - lift - 5 - j % 3), j % 2 == 0, (0, AURA[1], PINK, PINK, WHITE))
    return tidy(im)


def gravity_mote(frame):
    """A pebble in a pink light."""
    rows = (".....", ".hhl.", "hllmd", "lmmdd", ".mdd.", "....."); im = Image.new("RGBA", (12, 12)); p = im.load(); oy = 3 + (0, -1, 0, 1)[frame]; tones = {"h": SOIL[4], "l": SOIL[3], "m": SOIL[2], "d": SOIL[1]}
    for y, row in enumerate(rows):
        for x, c in enumerate(row):
            if c in tones: p[x + 3, y + oy] = tones[c]
    im = outlined(im, SOIL[0]); p = im.load(); ring = Image.new("RGBA", (12, 12)); q = ring.load()
    for y in range(12):
        for x in range(12):
            if p[x, y][3]: continue
            near = min((math.hypot(i, j) for j in range(-2, 3) for i in range(-2, 3) if 0 <= x + i < 12 and 0 <= y + j < 12 and p[x + i, y + j][3]), default=9)
            if near < 1.5: q[x, y] = AURA[0] if (x + y + frame) % 4 else PINK
            elif near < 2.4 and (x * 3 + y + frame) % 4 == 0: q[x, y] = AURA[1]
    ring.alpha_composite(im)
    return ring


def pictures():
    """name: (cells, directions, pictures per second, loops, varied)"""
    return {
        "angler": ([angler(i) for i in range(11)], 1, 10), "tentacle": ([tentacle(i) for i in range(12)], 1, 12), "deep_web": ([deep_web(i) for i in range(10)], 1, 10),
        "abyss_web": ([abyss_web(i) for i in range(12)], 1, 10), "falling_slab": ([falling_slab(i) for i in range(8)], 1, 12), "abyss_claw": ([abyss_claw(i) for i in range(10)], 1, 12),
        "monolith": ([monolith()], 1, 1), "monolith_slam": ([monolith_slam(i) for i in range(12)], 1, 12), "rune_web": ([rune_web(i) for i in range(9)], 1, 11),
        "float_rock": ([float_rock(i) for i in range(12)], 1, 12), "gravity_web": ([gravity_web(i) for i in range(10)], 1, 11), "gravity_mote": ([gravity_mote(i) for i in range(4)], 1, 9, True),
    }


def icons():
    """For cards and lists, at most 48 pixels wide and high: the anglerfish, the claw, the stone with its signs, the clump that floats."""
    def bare(im): return im.point([*range(256)] * 3 + [255 if a == 255 else 0 for a in range(256)])
    return {"DARK+WATER": cropped(outlined(bare(angler(5, .5)), SEA[4])), "DARK+GROUND": cropped(outlined(bare(abyss_claw(4, .72)), MIST[1])), "PSYCHIC+ROCK": cropped(outlined(solid(standing_stone(.56, 2)[0]), STONE[4])),
            "GROUND+PSYCHIC": cropped(solid(float_rock(7).crop((0, 0, 44, 48))))}
