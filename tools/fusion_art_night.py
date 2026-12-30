"""More pictures of fused attacks for fusion_art.py: the raven storm, the lunar eclipse, the haunted forest and the diamond rain.

All of them are drawn by this file, nothing comes from the games. Wings, claws, trunks and thorny twigs are strands that get thin
towards their ends, the eclipse and its ground are circles cut out of circles, fog and corona are noise that is cut off at certain
values, the gems are facets that take turns in catching the light. What turns with its direction is drawn as a turned shape."""
import functools, math, pathlib, random, sys
from PIL import Image

sys.dont_write_bytecode = True
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from fusion_art import lerp, noise, outlined, ramp, smooth
from fusion_art_tree import Field, put, spark, tidy
from fusion_art_spirits import glaze, soft, stroke, veil
from fusion_art_glow import around, clamp, loopy, star_ray, torn_ring
from fusion_art_shade import stage

TAU = math.tau
NONE = (0, 0, 0, 0)
WHITE = (255, 255, 255, 255)
FLAT = .72           # the ground is seen from above at an angle: this much as high as wide
# From the line around it to the core.
RAV = ramp("06050c 12101c 22203a 3a3a66 6670b0 b4c4f0")
RED = ramp("3a0410 8c0c1c d81c20 ff5a28 ffc050 fff6d0")
MOON = ramp("7a2868 d85c9c ff9cc4 ffd0e0 fff2ee")
ECL = ramp("140828 30105a 5a2496 9440c0")
BARK = ramp("140e20 2c2238 4a3c5c 74688a a8a0b4")
FOX = ramp("143c30 2c8858 5cc888 a8f0b0 e8ffd8")
CAP = ramp("3a1466 7a3cc0 b078ec e0c0ff")
PALE = (168, 224, 176, 255)
FOG = ((196, 250, 208, 150), (172, 132, 244, 150), (112, 84, 204, 110))
DIA = ramp("2c3c8c 5c84dc 9cc8ff d8f0ff ffffff")
ROSE = ramp("8c2c6c e060a8 ff9cd0 ffd4ec fff4fa")
BLUE = ramp("2c4ca0 5c90e8 98ccff d4f0ff f4fcff")
PEARL = ramp("5a5c9c a8b4e8 dce6ff f6f8ff ffffff")
SPEC = ((255, 120, 190, 255), (255, 214, 110, 255), (140, 240, 190, 255), (120, 190, 255, 255))


def solid(im): return im.point([*range(256)] * 3 + [255 if a else 0 for a in range(256)])


# Raven storm ----------------------------------------------------------------------------------------------------------------------
WING, BODY, BEAK, FARW, HEAD = 1, 2, 3, 4, 5
RIM = (124, 104, 228, 255)
PLUME = {WING: (RAV[0], RAV[1], RAV[2], RIM, RAV[3]), BODY: (RAV[0], RAV[1], RAV[2], RIM, RAV[3]), HEAD: (RAV[0], RAV[1], RAV[2], RIM, RAV[3]), FARW: (RAV[0], RAV[0], RAV[1], RAV[3], RAV[1]),
         BEAK: (RAV[0], (70, 70, 92, 255), (120, 122, 146, 255), (206, 208, 222, 255), (160, 162, 184, 255))}
# Seen from the side, flying to the right, x ahead and y up. Per beat: wrist and tip of the near wing, where its arm feathers point, where its first and its last finger
# point (degrees), wrist and tip of the far wing. 0 both wings high, 1 level and towards the viewer, 2 down, 3 half up and bent at the wrist.
SIDE = (((-1, 10), (-6.5, 15.5), 218, 205, 150, (4.5, 10.5), (2, 17)), ((-2.5, 1.5), (-10, -1), 262, 250, 200, (2, 6), (-5, 8)),
        ((0, -6.5), (-4.5, -10.5), 160, 178, 215, (5, -5.5), (3, -11.5)), ((.5, 9), (-8, 9.5), 222, 215, 178, (5, 8.5), (-2, 10.5)))
FRONT = (((9, 9), (13, 5)), ((10, 5), (15, 2)), ((8, 2), (11, -5)), ((9, 6), (12, 0)))          # from the front and from behind: wrist and tip


def wing(f, at, sh, wr, tip, sec, fa, fb, k, z, strand, seed, mx=1, big=1.0):
    """An arm from the shoulder over the wrist to the tip. Every feather on it is a strand of its own, so that its edge is torn."""
    def pol(at_, deg, far): a = math.radians(deg); return (at_[0] + math.cos(a) * far * mx, at_[1] + math.sin(a) * far)
    f.line(at(*sh), at(*wr), 1.9 * k, 1.5 * k, 0, 0, z, strand, fine=.4); f.line(at(*wr), at(*tip), 1.5 * k, .9 * k, 0, 0, z, strand, fine=.4)
    for j in range(5):          # the broad ones of the arm
        g = (j + .3) / 5; base = (lerp(sh[0], wr[0], g), lerp(sh[1], wr[1], g)); long = (6.8 - .8 * g + noise(j, seed, 5)) * big
        f.line(at(*base), at(*pol(base, sec + (fa - sec) * g * .5, long)), 1.3 * k, .45, 0, 0, z, strand, fine=.4)
    for j in range(5):          # the fingers
        g = j / 4; base = (lerp(wr[0], tip[0], g), lerp(wr[1], tip[1], g)); long = (6.4 + 2.2 * math.sin(g * 2.4)) * (.8 + .2 * noise(j, seed, 3)) * big
        if j in (1, 3) and noise(j, seed, 7) < .4: long *= .6          # a broken one
        f.line(at(*base), at(*pol(base, lerp(fa, fb, g), long)), 1.0 * k, .38, 0, 0, z, strand, fine=.4)


def raven(direction, beat, k=1.0, side=40):
    """A crow of shadow. To the sides it is seen from the side, its nose tilted down or up on the diagonals, downwards from the front in a dive, upwards from behind."""
    m = side / 2; f = Field(side, side); d = direction % 8; eyes = []
    if d in (2, 6):
        def at(x, y): return (m + x * k, m - y * k)
        wr, tip = FRONT[beat]
        for sx in (-1, 1): wing(f, at, (sx * 3, 3), (sx * wr[0], wr[1]), (sx * tip[0], tip[1]), 280, 285, 305, k, .5, WING, 3 + sx, sx, .9)
        if d == 2:          # it dives at the viewer
            stroke(f, [at(0, 9), at(0, 4), at(0, 0)], [2 * k, 4 * k, 3.6 * k], 1, BODY); f.stamp(*at(0, -4.5), 3.1 * k, 0, 2, HEAD); f.line(at(0, -5.5), at(0, -9.8), 1.5 * k, .35, 0, 0, 3, BEAK, fine=.4)
            for j in (-1, 0, 1): f.line(at(0, 8), at(j * 2.6, 13.5 - abs(j)), 1.2 * k, .5, 0, 0, 0, FARW, fine=.4)
            eyes = [((sx * 1.9, -3.4), (sx * 2.6, -2.4)) for sx in (-1, 1)]
        else:               # it flies away
            stroke(f, [at(0, -3), at(0, 2), at(0, 6)], [2.6 * k, 3.8 * k, 2.6 * k], 1, BODY); f.stamp(*at(0, 8), 2.4 * k, 0, 2, HEAD); f.line(at(0, 10), at(0, 12.2), 1.0 * k, .3, 0, 0, 3, BEAK, fine=.4)
            for j in range(-2, 3): f.line(at(0, -1.5), at(j * 2.7, -11 + abs(j) * .9), 1.3 * k, .6, 0, 0, 2.5, WING, fine=.4)
            eyes = [((sx * 2.2, 8.6), (sx * 2.2, 8.6)) for sx in (-1, 1)]
    else:
        mir = -1 if d in (3, 4, 5) else 1; tilt = math.radians({0: 0, 4: 0, 1: 35, 3: 35, 7: -35, 5: -35}[d])
        def turn(th, ox=0.0, oy=0.0): c, s = math.cos(th), math.sin(th); return lambda x, y: (m + mir * (x * c + (y - 1.5) * s) * k + ox, m + (x * s - (y - 1.5) * c) * k + oy)
        at = turn(tilt); wr, tip, sec, fa, fb, fwr, ftip = SIDE[beat]
        for sh, a, b, z, strand, seed, big in (((4, 2.2), fwr, ftip, 0, FARW, 2, .85), ((2.5, 1.5), wr, tip, 3, WING, 1, 1.15 if beat == 1 else 1)):          # the wings tilt less than the body
            loose = turn(tilt * .5); here, there = at(*sh), loose(*sh); wing(f, turn(tilt * .5, here[0] - there[0], here[1] - there[1]), sh, a, b, sec, fa, fb, k, z, strand, seed, 1, big)
        for j in range(-2, 3): f.line(at(-6.5, 1), at(-15.2 + abs(j) * .8 - (j < 0), 1 + j * 1.9), 1.25 * k, .55, 0, 0, 1, BODY, fine=.4)          # its fan of a tail
        stroke(f, [at(-7, 1), at(-4, .5), at(0, -1), at(4, 0), at(6.6, 2.5), at(8.6, 4.2)], [1.6 * k, 2.6 * k, 3.4 * k, 3.2 * k, 2.3 * k, 2.6 * k], 2, BODY)
        stroke(f, [at(10.6, 4.5), at(13.4, 4.4), at(15, 3.4), at(15.3, 1.8)], [1.6 * k, 1.3 * k, .8 * k, .3], 2.5, BEAK, 6)          # hooked
        eyes = [((9.7, 5.0), (8.6, 5.3))]; f.stamp(*at(9.2, 5.2), 1.2 * k, 0, 2.2, HEAD)
    im = Image.new("RGBA", (side, side)); p = im.load(); glaze(p, f, PLUME)
    for eye, glow in eyes:
        x, y = at(*glow); p[int(x), int(y)] = RED[2]; x, y = at(*eye); p[int(x), int(y)] = RED[4]
    return tidy(im)


def feather(p, size, cx, cy, angle, long, flat=1.0, tones=RAV):
    """A feather whose tip points along the angle. Its barbs are split here and there."""
    c, s = math.cos(angle), math.sin(angle)
    for y in range(max(0, int(cy - long)), min(size[1], int(cy + long) + 1)):
        for x in range(max(0, int(cx - long)), min(size[0], int(cx + long) + 1)):
            dx, dy = x + .5 - cx, (y + .5 - cy) / flat; u, v = dx * c + dy * s, -dx * s + dy * c; q = (u + long * .5) / long
            if not -.28 < q < 1: continue
            if q < 0:
                if abs(v) < .5: p[x, y] = tones[4]
                continue
            wide = long * .25 * math.sin(math.pi * q ** .7) ** .7; off = abs(v)
            if off > wide + .2 or (off > max(.5, wide * .4) and int(u * 1.3 + 40) % 4 == 0): continue
            p[x, y] = tones[4] if off < .5 else tones[3] if v < 0 and off > wide - .9 else tones[2] if v < 0 else tones[1]


def black_feather(frame):
    im = Image.new("RGBA", (14, 14)); feather(im.load(), (14, 14), 7 + (-1.2, -.4, 1.2, .4)[frame], 7.2, -math.pi / 2 + (-.62, -.12, .62, .12)[frame], 9)
    return outlined(im, RAV[0])


def raven_web(frame, size=(60, 44)):
    """Torn streaks of shadow where the flock swept over the ground, and the feathers it lost."""
    w, h = size; im = Image.new("RGBA", size); p = im.load(); mx, my = w / 2, h / 2; f = Field(w, h); rng = random.Random(9)
    reach = (38, 78, 100, 100, 100, 100, 100)[frame]; gone = (0, 0, 0, .12, .34, .6, .82)[frame]
    for j in range(6):
        y = my + (j - 2.5) * 5.6 + rng.uniform(-1.5, 1.5); x = mx - 25 + rng.uniform(-3, 8); long = rng.uniform(30, 46); bow = rng.uniform(-5, 5)
        stroke(f, [(x, y + 4), (x + long * .35, y + bow * .5 - 1), (x + long * .7, y - bow * .4 - 3), (x + long, y - 6)], [.3, 2.5, 1.7, .3], j, 20 + j)
    for y in range(h):
        for x in range(w):
            i = y * w + x; d = f.d[i]
            if d > .3 or f.t[i] > reach or f.t[i] < gone * 100 - 8 or noise(x // 3, y // 2, 5) < .16 + gone * .5: continue
            p[x, y] = (12, 9, 30, 170) if d < -.9 else (12, 9, 30, 110)
    layer = Image.new("RGBA", size); q = layer.load(); rng = random.Random(4)
    for j in range(7):
        a = TAU * (j + rng.random() * .7) / 7; far = rng.uniform(.45, .92); turn = rng.uniform(0, TAU); x, y = mx + math.cos(a) * 22 * far, my + math.sin(a) * 14 * far
        long = rng.uniform(8, 10.5) * (0, .6, .85, 1, 1, .85, .62)[frame]
        if long and (frame > 2 or j % 2) and (frame < 5 or j % 3 != frame % 3): feather(q, size, x, y, turn, long, FLAT)
    im.alpha_composite(outlined(layer, RAV[0])); p = im.load()
    for j in range((0, 2, 3, 4, 4, 3, 2)[frame]):          # embers of their eyes
        a = TAU * noise(j, 3) + frame * .3; x, y = int(mx + math.cos(a) * 16), int(my + math.sin(a) * 9) - frame
        put(p, size, x, y, RED[3], True); put(p, size, x, y + 1, RED[1], True)
    return tidy(im, 3)


def raven_hit(frame):
    """Three claws tear through: white-hot, then red, then black."""
    side = 32; size = (side, side); f = Field(side, side); m = side / 2; reach = (.55, 1, 1, 1, 1)[frame]; fat = (1.6, 2.2, 1.8, 1.2, .8)[frame]
    for j in (-1, 0, 1):
        o = 6.5 * j; line = smooth([(m + 8 + o - abs(j), m - 11 + 2.5 * abs(j)), (m + 4.5 + o, m - 4), (m - 1.5 + o, m + 3.5), (m - 8 + o + abs(j), m + 11 - 2.5 * abs(j))], 8); n = len(line) - 1; last = None
        for i, at in enumerate(line[:int(n * reach) + 1]):
            u = i / n; r = fat * math.sin(math.pi * min(1, u + .04)) ** .7 + .3
            if last: f.line(last[0], at, last[1], r, last[2], u * 100, j, 10 + j, fine=.4)
            last = (at, r, u * 100)
    tones = ((RED[1], RED[3], RED[4], RED[5], WHITE), (RAV[0], RED[2], RED[3], RED[5], WHITE), (RAV[0], RAV[1], RED[1], RED[3], RED[4]), (RAV[0], RAV[1], RAV[2], RED[2], RED[1]), (veil(RAV[0], 170), RAV[1], RAV[1], RAV[3], RAV[2]))[frame]
    im = Image.new("RGBA", size); p = im.load(); glaze(p, f, {9: tones, 10: tones, 11: tones})
    if frame == 4:
        for y in range(side):
            for x in range(side):
                if int(f.t[y * side + x] / 13 + f.id[y * side + x]) % 2: p[x, y] = NONE
    layer = Image.new("RGBA", size); q = layer.load()
    for j in range(3 if 0 < frame < 4 else 0):          # feathers fly
        a = (-2.5, .2, 2.2)[j] + frame * .25; far = 6 + 3.2 * frame; feather(q, size, m + math.cos(a) * far, m + math.sin(a) * far, a + 1.2 + frame * .8, 7.5 - frame * .6)
    im.alpha_composite(outlined(layer, RAV[0]))
    for j in range((3, 6, 5, 4, 3)[frame]):
        a = TAU * noise(j, 4) + j; far = 5 + 3 * frame + 4 * noise(j, 5); x, y = int(m + math.cos(a) * far), int(m + math.sin(a) * far)
        if 0 < x < side and 0 < y < side and not p[x, y][3]: put(p, size, x, y, RED[3 if frame < 3 else 2], True); put(p, size, x - 1, y - 1, RED[1])
    return tidy(im)


# Lunar eclipse --------------------------------------------------------------------------------------------------------------------
def eclipse(frame, k=1.0):
    """A moon that the shadow covers until only its burning ring is left. The shadow lets the ground through."""
    side = round(84 * k); size = (side, side); im = Image.new("RGBA", size); p = im.load(); c = side / 2; R = 15 * k; thin = max(k, .6)
    off = (1.75, 1.0, .45, 0, 0, 0, 0, 0, 0, 0, 0)[frame] * R; sx, sy = c + off, c - off * .3; power = (0, 0, .3, .7, 1, 1, 1, 1, 1.45, 0, 0)[frame]; beat = frame - 4 if 4 <= frame < 8 else 0
    for y in range(side if frame < 9 else 0):
        for x in range(side):
            dx, dy = x + .5 - c, y + .5 - c; r = math.hypot(dx, dy); rs = math.hypot(x + .5 - sx, y + .5 - sy); col = None
            if r < R:
                if rs < R:          # the shadow on the moon
                    v = soft(x / (3.2 * k) + 5, y / (3.2 * k) + 9, 3)
                    col = ECL[2] if rs > R - 1.2 * thin and off else ECL[1] if rs > R - 2.2 * thin else (38, 20, 74, 255) if v > .6 else (12, 6, 26, 255) if v < .34 else ECL[0]
                    if frame == 8 and abs(soft(x / (4 * k), y / (4 * k), 7) - .5) < .035: col = MOON[3]
                else:
                    v = soft(x / (3.2 * k) + 5, y / (3.2 * k) + 9, 3); col = MOON[1] if r > R - 1.2 * thin else MOON[2] if v > .6 else MOON[4] if dx + dy < -R * .45 and v < .45 else MOON[3]
            elif r < R + 1 and rs >= R + 1: col = MOON[0]
            elif rs < R and not power: col = veil(ECL[0], 110)
            if power and r >= R and col is None:
                a = math.atan2(dy, dx); b = a - (r - R) / k * .022 * (1 + .5 * math.sin(a * 2 + beat * 1.57)); L = k * min(26.5, power * (2.6 + 25 * (max(0, .65 * around(b, 7, 5) + .35 * loopy(b / TAU * 7, beat, 9, 7, 4) - .28) / .72) ** 1.7 + 7 * (max(0, around(b, 19, 6 + beat) - .35) / .65) ** 1.4))
                if rs < R + L + 1:
                    q = (r - R) / L
                    if q > .3 and r - R > 2.2 * thin and around(b, 48, 11) < .16 + .34 * min(1, q): continue          # torn into rays
                    if q < 1: col = WHITE if q < .16 or (r - R < 1.6 * thin and power >= .7) else MOON[4] if q < .3 else MOON[3] if q < .5 else MOON[2] if q < .76 else MOON[1]
                    elif r - R < L + 1: col = veil(ECL[2], 170)
                elif rs < R: col = veil(ECL[0], 110)
            if col: p[x, y] = col
    if frame == 3:          # the last bead of light
        bx, by = c - R * .82, c - R * .58
        for y in range(side):
            for x in range(side):
                v = star_ray(x + .5 - bx, y + .5 - by, 7 * k)
                if v > 2.4 * k: p[x, y] = WHITE
                elif v > .6: p[x, y] = MOON[3]
                elif v > -.5: p[x, y] = MOON[1]
    if frame == 9: torn_ring(p, size, c, c, R * .9, 1.7 * thin, (ECL[1], ECL[3], MOON[1]), 6, .62, 7); torn_ring(p, size, c, c, R * 1.6, 3.3 * thin, (veil(ECL[2], 170), MOON[2], WHITE), 4, .78, 9)
    if frame == 10: torn_ring(p, size, c, c, R * 2.25, 1.9 * thin, (veil(ECL[2], 170), MOON[1], MOON[3]), 4, .56, 9)
    for i in range(round((0, 0, 0, 3, 6, 6, 6, 6, 9, 12, 9)[frame] * k)):
        a = TAU * noise(i, frame, 21); far = R * ((1.5, 1.5, 1.5, 1.5, 1.5, 1.5, 1.5, 1.5, 1.9, 1.2, 1.9)[frame] + .7 * noise(i, frame, 22)); x, y = int(c + math.cos(a) * far), int(c + math.sin(a) * far)
        if 1 < x < side - 2 and 1 < y < side - 2 and not p[x, y][3]: spark(p, size, x, y, i % 3 == 0, MOON[1])
    return tidy(im)


RINGS = ((16, 3.2), (36, 5), (58, 6.5), (80, 7.5), (99, 7))
DUSK = (ECL[0], ECL[1], ECL[2], ECL[3], MOON[1], MOON[2], MOON[3], WHITE)


def eclipse_web(frame, size=(208, 150), radius=101, seed=5):
    """Crescents inside each other, each one a circle cut out of a circle, their backs of rose light, their bellies dark."""
    grown, beat, fade = stage(frame, 5, 3); w, h = size; mx, my = w / 2, h / 2; k = radius / 101; im = Image.new("RGBA", size); p = im.load()
    front = radius * (.3 + .76 * grown) if grown <= 1 else 1e9; pulse = radius * (.2, .55, .92)[beat] if beat is not None else None; band = radius * .2; thin = (1, .58, .28)[fade]
    moons = [(R * k, e * k * thin, e * k * thin + R * k * .27, R * k - e * k * thin + R * k * .27, i * 2.3 + seed) for i, (R, e) in enumerate(RINGS)]
    for y in range(h):
        for x in range(w):
            dx, dy = x + .5 - mx, (y + .5 - my) / FLAT; r = math.hypot(dx, dy)
            if r > min(front, radius + 1): continue
            tone = None
            for R, e, o, ri, a in moons:
                if abs(r - R + e) > e + 2: continue
                out = R - r; inn = math.hypot(dx - o * math.cos(a), dy - o * math.sin(a)) - ri; deep = min(out, inn)
                if deep > 0:
                    if deep > 1.6 and noise(x // 3, y // 2, seed) < .13: continue          # torn: the map shows through
                    tone = 5 if out < 1.3 else 4 if out < 2.5 else 3 if inn < 1 else 0 if deep > 3.4 else 1 if deep > 2.1 else 2
                elif -1.1 < out <= 0 and inn > 0: tone = -1
            if tone is None: continue
            if tone < 0: p[x, y] = veil(ECL[1], 170); continue
            if grown <= 1 and r > front - 7: tone = 7
            if pulse is not None and pulse - band < r <= pulse: tone = min(7, tone + (2 if r > pulse - band * .5 else 1))
            p[x, y] = DUSK[tone]
    for i in range(4 if fade < 2 else 0):          # thin arcs of light between them
        R = (RINGS[i][0] + RINGS[i + 1][0]) / 2 * k; lit = pulse is not None and pulse - band < R <= pulse
        if R < front - 3: torn_ring(p, size, mx, my, R, 1.25, (veil(ECL[2], 170), MOON[3] if lit else MOON[1], WHITE if lit else MOON[2]), seed + i, .55 - .17 * fade, 7 + 2 * i, FLAT, False)
    for i, (R, e, o, ri, a) in enumerate(moons):          # their horns glitter
        for side in (-1, 1):
            b = a + side * math.acos(clamp((R * R + o * o - ri * ri) / (2 * R * o), -1, 1)); x, y = int(mx + math.cos(b) * R), int(my + math.sin(b) * R * FLAT) - (3 * fade + (2 if fade else 0) * (i % 2))
            lit = pulse is not None and pulse - band < R <= pulse + 3
            if R < front - 2 and (lit or fade or (i + frame + (side > 0)) % 3 == 0): spark(p, size, x, y, lit or (fade == 1 and i % 2 == 0), MOON[2])
    return tidy(im)


def crystal(im, bx, by, angle, long, wide, tones, horn=False, bend=0.0, parts=((0, 1, 0, 0),), hot=0.0):
    """A shard that stands on (bx, by) and leans by `angle` from straight up. tones: line, edge, shadow side, light side, ridge, a second light and a
    second shadow for its facets. `horn`: it gets thin all the way and bends. parts: (from, to, ahead, aside), the first two as shares of its length."""
    if long < 1.5: return
    w, h = im.size; layer = Image.new("RGBA", im.size); q = layer.load(); ux, uy, nx, ny = math.sin(angle), -math.cos(angle), math.cos(angle), math.sin(angle)
    far = long + wide + 16; x0, x1, y0, y1 = max(0, int(bx - far)), min(w, int(bx + far) + 1), max(0, int(by - far)), min(h, int(by + far) + 1)
    for y in range(y0, y1):
        for x in range(x0, x1):
            for s0, s1, ahead, aside in parts:
                dx, dy = x + .5 - bx - ux * ahead - nx * aside, y + .5 - by - uy * ahead - ny * aside; s = dx * ux + dy * uy
                if not s0 * long - (4 if s0 == 0 else 0) <= s < s1 * long: continue
                g = max(0, s / long); v = dx * nx + dy * ny - bend * g * g; half = wide * (1 - g) ** .6 + .25 if horn else wide * min(1, (long - s) / (wide * 1.7), .55 + max(0, s) / (wide * 1.5))
                if abs(v) > half: continue
                ridge = -half * .25; tone = 4 if abs(v - ridge) < .5 or g > 1 - hot else 1 if v > half - 1 and half > 2 else 3 if v < ridge else 2
                if tone in (2, 3) and int((s * .9 - v + 40) / (9 if horn else 6)) % 2: tone += 3
                q[x, y] = tones[tone]; break
    im.alpha_composite(outlined(layer, tones[0]))


LIGHT_SIDE = (ECL[1], ECL[0], ECL[2], MOON[3], WHITE, MOON[4], ECL[3])
DARK_SIDE = (ECL[1], ECL[0], ECL[2], MOON[2], MOON[4], MOON[3], ECL[3])


def moon_shard(frame):
    """A horn of the moon stabs out of the ground: one side moonlight, the other shadow."""
    w, h = 28, 52; size = (w, h); im = Image.new("RGBA", size); p = im.load(); bx = 12.5; grow = (.3, .75, 1.06, 1, 1, 1, .9, .6)[frame]; long = 45 * grow
    parts = (((0, .3, 0, 0), (.36, .64, 3, -2.5), (.7, 1, 7, 2.5)), ((0, .2, 0, 0), (.42, .58, 9, -5), (.76, .9, 15, 4)))[frame - 6] if frame >= 6 else ((0, 1, 0, 0),)
    crystal(im, bx, h, .05, long, 4.7, LIGHT_SIDE, True, 5.5, parts, (.5, .25, .1, 0, 0, 0, 0, 0)[frame])
    small = (.4, .8, 1.1, 1, 1, 1, .7, .4)[frame]
    crystal(im, bx - 5, h, -.62, 13 * small, 2.3, LIGHT_SIDE, True, -1.5); crystal(im, bx + 5.5, h, .74, 10.5 * small, 2.1, DARK_SIDE, True, 1.5); crystal(im, bx - 1.5, h, -.2, 6 * small, 1.6, DARK_SIDE, True)
    for i in range(-9, 10):          # the ground it breaks
        if noise(i, 3) < .62 - abs(i) * .04 and frame < 7: put(p, size, int(bx) + i, h - 1, ECL[1] if i % 2 else ECL[2]); noise(i, 5) < .3 and put(p, size, int(bx) + i, h - 2, ECL[1])
    if 3 <= frame < 6:          # light runs down its ridge
        g = (.82, .52, .24)[frame - 3]; s = long * g; spark(p, size, int(bx + math.sin(.05) * s + 5.5 * g * g - .8), int(h - math.cos(.05) * s), True, MOON[2])
    for i in range((4, 5, 3, 2, 3, 2, 7, 6)[frame]):
        if frame < 3: a = -math.pi / 2 + (i - 2) * .55; far = 5 + frame * 4 + 4 * noise(i, 3); x, y = int(bx + math.cos(a) * far * 1.2), int(h - 3 + math.sin(a) * far)
        elif frame < 6: x, y = int(bx + 4 + (noise(i, frame, 1) - .5) * 20), int(6 + noise(i, frame, 2) * 34)
        else: x, y = int(bx + 3 + (noise(i, 1) - .5) * 22), int(8 + noise(i, 2) * 30 + (frame - 6) * 5)
        if 1 < x < w - 2 and 1 < y < h - 2 and not p[x, y][3]: spark(p, size, x, y, i % 3 == 0, MOON[2] if i % 2 else ECL[3])
    return im


# Haunted forest -------------------------------------------------------------------------------------------------------------------
TRUNK, ARM, TWIG = 1, 2, 3
HIDE = (BARK[0], BARK[1], BARK[2], PALE, BARK[3])


def twig(f, rng, x, y, a, long, r, depth):
    """A crooked branch that forks."""
    for i in range(3):
        a += rng.uniform(-.5, .5); nx, ny = x + math.sin(a) * long / 3, y - math.cos(a) * long / 3; f.line((x, y), (nx, ny), r, max(.35, r * .82), 0, 0, 0, TWIG, fine=.4); x, y, r = nx, ny, max(.35, r * .82)
    for side in (-1, 1) if depth else (): twig(f, rng, x, y, a + side * rng.uniform(.4, .85), long * .72, max(.35, r * .7), depth - 1)


def mist(p, size, cx, cy, rx, ry, seed):
    for y in range(max(0, int(cy - ry)), min(size[1], int(cy + ry) + 1)):
        for x in range(max(0, int(cx - rx)), min(size[0], int(cx + rx) + 1)):
            v = soft(x / 5 + seed, y / 3.5 + seed * 3, seed) - (((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2) * .5
            if v > .36: p[x, y] = FOG[0] if v > .6 else FOG[1] if v > .47 else FOG[2]


def ghost_tree(frame, k=1.0):
    """A dead tree with a face in its bark. It rises, its two arms grab by turns, its eyes glow, then it sinks into mist."""
    w, h = round(52 * k), round(72 * k); size = (w, h); bx = w / 2; sink = ((58, 42, 26, 11, 0) + (0,) * 6 + (9, 28, 50))[frame] * k; by = h + sink; thin = max(k, .62)
    def at(x, y): return (bx + x * k, by - y * k)
    f = Field(w, h); rng = random.Random(7); live = 5 <= frame <= 10
    stroke(f, [at(0, -1), at(-1.5, 10), at(2, 20), at(-1, 30), at(1.5, 38), at(0, 45)], [5.6 * k, 5.0 * k, 6.2 * k, 6.4 * k, 4.0 * k, 2.4 * k], 2, TRUNK)
    for x1, x2, y1 in ((-3, -14, 2.2), (3, 13, 2), (-2, -8, 3.4), (2, 8.5, 3)): stroke(f, [at(x1, y1 + 1), at((x1 + x2) / 2, y1 * .8), at(x2, .5)], [2.3 * k, 1.4 * k, .4], 1, TRUNK)
    gl = (0, .6, 1, .5, 0, .5)[frame - 5] if live else .15; gr = (.5, 0, .5, 1, .6, .1)[frame - 5] if live else .15
    for side, g, high in ((-1, gl, 37), (1, gr, 33.5)):
        sh = (side * 1.5, high); el = (side * lerp(10.5, 12.5, g), lerp(high + 8, high + 3.5, g)); hand = (side * lerp(16, 17.5, g), lerp(high + 17, high - 5, g))
        stroke(f, [at(*sh), at(*el), at(*hand)], [2.3 * k, 1.7 * k, 1.15 * thin], 1, ARM); way = math.atan2(hand[1] - el[1], hand[0] - el[0])
        for j in range(4):          # fingers that curl as they grab
            a = way + (j - 1.5) * .45 * (1 - .35 * g); long = 5.2 + 1.3 * (j % 2); mid = (hand[0] + math.cos(a) * long * .55, hand[1] + math.sin(a) * long * .55); b = a - side * (.3 + 1.15 * g)
            stroke(f, [at(*hand), at(*mid), at(mid[0] + math.cos(b) * long * .5, mid[1] + math.sin(b) * long * .5)], [1.0 * thin, .75 * thin, .3], 1, ARM)
    for a, long in ((-.55, 9), (.12, 11), (.8, 8)): twig(f, rng, *at(0, 44), a, long * k, 1.9 * thin, 2 if k > .7 else 1)
    im = Image.new("RGBA", size); p = im.load(); glaze(p, f, {TRUNK: HIDE, ARM: HIDE, TWIG: (BARK[0], BARK[1], BARK[2], BARK[4], BARK[3])})
    for y in range(h):
        for x in range(w):
            i = y * w + x
            if f.id[i] == TRUNK and f.d[i] < -1.2 and p[x, y] in (BARK[2], BARK[3]) and ((x + int(2.4 * math.sin(y / (4.5 * k)))) % 3 == 0 or noise(x // 2, y // 3, 8) < .12): p[x, y] = BARK[1] if p[x, y] == BARK[2] or x > bx + k else BARK[2]          # its bark
            xr, yr = (x + .5 - bx) / k, (by - y - .5) / k; ax = abs(xr + .8); am = abs(xr - .2); brow = 30 + (ax - 1.2) * .7
            if f.id[i] != TRUNK or f.d[i] > -.6: continue
            if 1.1 < ax < 4.7 and abs(yr - brow) < 1.3: p[x, y] = (WHITE if frame % 2 else FOX[4]) if live and abs(yr - brow) < .7 else FOX[3] if live else BARK[0]
            elif 20.8 < yr < 27.4 and am < 2.4 - abs(yr - 24.2) * .62: p[x, y] = FOX[2] if live and am < 1 and abs(yr - 24) < 1.8 else FOX[0] if live else BARK[0]
    if frame >= 12:
        for y in range(h):
            for x in range(w):
                if p[x, y][3]: p[x, y] = veil(p[x, y], 170)
    if frame < 4: mist(p, size, bx, h - 2.5 * k, (11, 15, 16, 14)[frame] * k, (5, 7, 7, 5)[frame] * k, 3 + frame)
    if frame >= 11: n = frame - 11; mist(p, size, bx, h - (4, 7, 9)[n] * k, (19, 23, 25)[n] * k, (8, 13, 16)[n] * k, 9 + n)
    for i in range(round(5 * k) if live else round(4 * k) if frame >= 11 else 0):          # foxfire around it
        x, y = int(bx + (noise(i, frame, 1) - .5) * 44 * k), int(h - (10 + noise(i, frame, 2) * 52) * k)
        if 1 < x < w - 2 and 1 < y < h - 2 and not p[x, y][3]: spark(p, size, x, y, i % 3 == 0, FOX[2])
    return tidy(im)


@functools.lru_cache(None)
def brambles(size, radius, seed):
    """Thorny twigs that creep around the middle instead of away from it, and where the mushrooms of the fairy ring stand."""
    w, h = size; mx, my = w / 2, h / 2; f = Field(w, h); rng = random.Random(seed)
    def at(a, r): return (mx + math.cos(a) * r, my + math.sin(a) * r * FLAT)
    for j in range(14):
        inner = j >= 10; a = TAU * (j + rng.uniform(-.2, .2)) / (4 if inner else 10) + inner * .4; r = radius * (rng.uniform(.14, .2) if inner else rng.uniform(.58, .74)); turn = 1 if j % 2 else -1
        n = rng.randint(13, 17) if inner else rng.randint(30, 42); rad = 1.0 if inner else 1.3; last = at(a, r)
        for i in range(n):
            a += turn * 2.6 / r; r += rng.uniform(.1, .5) + 1.1 * math.sin(i / 3 + j) + inner * .5; now = at(a, r); nr = rad * (1 - i / n) ** .8 + .45
            if r > radius - 3 or (inner and r > radius * .43): break
            f.line(last, now, rad * (1 - max(0, i - 1) / n) ** .8 + .45, nr, r, r, j % 3, TWIG, fine=.5)
            if i % 4 == 2: side = 1 if i % 8 == 2 else -1; f.line(now, at(a + turn * 1.4 / r, r + side * 3.6), .7, .25, r, r, j % 3, TWIG, fine=.4)          # a thorn
            if i % 9 == 5 and nr > .8:          # a side twig
                b, q, spot = a, r, now
                for _ in range(4): b += turn * 2.2 / q; q += 1.7 * (1 if i % 2 else -1); nxt = at(b, q); f.line(spot, nxt, .7, .5, q, q, j % 3, TWIG, fine=.5); spot = nxt
            last = now
    shrooms = []
    for j in range(12): a = TAU * (j + rng.uniform(-.25, .25)) / 12; r = radius * (.5 + rng.uniform(-.035, .035)); shrooms.append((int(mx + math.cos(a) * r), int(my + math.sin(a) * r * FLAT), rng.choice((0, 1, 1, 2, 2, 3)), r, j))
    for j in range(5): a = TAU * (j + rng.random()) / 5; r = radius * rng.uniform(.74, .9); shrooms.append((int(mx + math.cos(a) * r), int(my + math.sin(a) * r * FLAT), rng.choice((0, 0, 1)), r, 20 + j))
    return f, sorted(shrooms, key=lambda m: m[1])


def mushroom(p, size, x, y, kind, lit):
    a, cap, stem = ((3, 2, 2), (4, 3, 3), (5, 3, 4), (6, 4, 5))[kind]
    for i in range(-a, a + 2): put(p, size, x + i, y + 1, veil(FOX[2], 170) if lit else veil(FOX[0], 150))
    for j in range(stem): put(p, size, x, y - j, (236, 232, 214, 255), True); put(p, size, x + 1, y - j, (150, 136, 160, 255), True)
    for j in range(cap):
        cut = cap - 1 - j; yy = y - stem - cut
        for i in range(-a + 1 + cut, a + 1 - cut):
            edge = i in (-a + 1 + cut, a - cut)
            if lit: c = FOX[1] if edge else FOX[4] if j == 0 or (i + j * 2) % 3 == 0 else FOX[3]
            else: c = CAP[0] if edge else CAP[3] if (i + j * 2) % 3 == 0 and j else CAP[2] if j == 0 else CAP[1]
            put(p, size, x + i, yy, c, True)


def forest_web(frame, size=(190, 136), radius=92, seed=4):
    """Fog over the ground, a fairy ring of mushrooms in it, thorny twigs around it."""
    grown, beat, fade = stage(frame, 5, 3); w, h = size; mx, my = w / 2, h / 2; f, shrooms = brambles(size, radius, seed); im = Image.new("RGBA", size); p = im.load()
    front = radius * 1.1 * grown if grown <= 1 else 1e9; pulse = radius * (.26, .56, .92)[beat] if beat is not None else None; band = radius * .22
    for y in range(h):
        for x in range(w):
            dx, dy = x + .5 - mx, (y + .5 - my) / FLAT; r = math.hypot(dx, dy)
            if r > min(front, radius): continue
            v = soft(x / 22 + frame * .4, y / 6, seed) * .7 + soft(x / 8, y / 3.5 + frame * .25, seed + 1) * .3 - (r / radius) ** 4 * .16 - fade * .07 + .05 * math.cos((r / radius - .5) * 7)
            if grown <= 1 and r > front - 9: v -= .08
            if v > .57: p[x, y] = FOG[0] if v > .7 else FOG[1] if v > .63 else FOG[2]
    if front > radius * .55 and fade < 2:
        lit = beat == 1; torn_ring(p, size, mx, my, radius * .5, 1.5, (veil(FOX[0], 170), FOX[3] if lit else FOX[1], FOX[4] if lit else FOX[2]), seed, .66 - .2 * fade, 11, FLAT)
    for y in range(h):
        for x in range(w):
            i = y * w + x; d = f.d[i]
            if d > 1: continue
            t = f.t[i]; rr = f.r[i]
            if t > front or (fade and rr < (.8, 1.0)[fade - 1]): continue
            if d > 0:
                if rr >= .75 and not fade: p[x, y] = BARK[0]
                continue
            lit = f.d[max(0, i - w - 1)] > 0 or f.d[max(0, i - w)] > .4
            c = BARK[3] if d < -1.25 else PALE if lit and rr > .9 else (88, 70, 118, 255) if rr < .75 else BARK[2]
            if grown <= 1 and t > front - 8: c = FOX[4]
            elif pulse is not None and pulse - band < t <= pulse: c = FOX[4] if lit or d < -1.25 else FOX[2]
            elif fade == 2: c = FOX[3] if lit else FOX[1]
            p[x, y] = c
    for x, y, kind, r, j in shrooms:
        if r > front - 4: continue
        lit = pulse is not None and pulse - band < r <= pulse + 4 or (j + frame) % 5 == 0 or (grown <= 1 and r > front - 14)
        if (fade == 2 and j % 3) or (fade == 1 and j % 2):
            if j % 2 == 0: spark(p, size, x, y - 3 - 3 * fade, j % 4 == 0, FOX[2])
        else:
            mushroom(p, size, x, y, kind, lit)
            if lit and j % 2: spark(p, size, x + 1, y - 12 - j % 3, False, FOX[2])
    return tidy(im)


def wisp(frame):
    """A will-o'-the-wisp: a small pale flame that sways."""
    w, h = 14, 18; f = Field(w, h); sway = (-1.7, -.6, 1.7, .6)[frame]
    stroke(f, [(7, 12.4), (7 + sway * .3, 9), (7 - sway * .55, 6), (7 + sway, 2.6 + frame % 2)], [3.3, 2.4, 1.3, .3], 1, 1)
    im = Image.new("RGBA", (w, h)); p = im.load(); glaze(p, f, {1: ((70, 36, 140, 255), FOX[1], FOX[2], FOX[3], FOX[4])})
    for y in range(h):
        for x in range(w):
            if math.hypot(x + .5 - 7, y + .5 - 12.6) < 1.75: p[x, y] = WHITE
    put(p, (w, h), 6 + frame % 2, 16, veil(FOX[2], 170)); put(p, (w, h), 7 + frame % 2, 16, veil(FOX[2], 170))
    return im


# Diamond rain ---------------------------------------------------------------------------------------------------------------------
FACETS = (DIA[1], DIA[3], ROSE[2], WHITE, DIA[2])
CROWN = (DIA[2], WHITE, ROSE[3])


def gem(im, tx, ty, ux, uy, k, turn):
    """A cut diamond: its point at (tx, ty), its flat top towards (ux, uy). Its facets take turns in catching the light."""
    nx, ny = -uy, ux; deep, half, crown, table = 9 * k, 6.2 * k, 3.4 * k, 3.8 * k; layer = Image.new("RGBA", im.size); q = layer.load(); far = int(deep + crown + half) + 2
    for y in range(max(0, int(ty) - far), min(im.size[1], int(ty) + far)):
        for x in range(max(0, int(tx) - far), min(im.size[0], int(tx) + far)):
            dx, dy = x + .5 - tx, y + .5 - ty; s = dx * ux + dy * uy; v = dx * nx + dy * ny
            if 0 <= s < deep:
                hw = half * s / deep + .35
                if abs(v) <= hw:
                    n = min(4, int((v / hw + 1) * 2.5)); q[x, y] = DIA[1] if k > 1.3 and s > 3 * k and abs(((v / hw + 1) * 2.5) % 1 - .5) > .5 - .32 / max(1, hw * .4) and 0 < round((v / hw + 1) * 2.5) < 5 else FACETS[(n + turn + (2 if s > deep * .7 and n != 2 else 0)) % 5]
            elif deep <= s < deep + crown:
                hw = half - (half - table) * (s - deep) / crown
                if abs(v) <= hw: q[x, y] = WHITE if s < deep + max(1, .6 * k) and abs(v) < hw - 1 else (DIA[4] if abs(v) < table * .55 else DIA[3]) if s > deep + crown - max(1.2, .9 * k) else DIA[1] if k > 1.3 and abs(abs(v) - table * (.55 + .45 * (s - deep) / crown)) < .55 else CROWN[(min(2, int((v / hw + 1) * 1.5)) + turn) % 3]
    im.alpha_composite(outlined(layer, DIA[0]))


def diamond(frame, k=1.0):
    """It falls down and to the left, its point ahead, and draws three beams of light behind it."""
    w, h = round(36 * k), round(56 * k); size = (w, h); sx, sy = w * 11.5 / 40, h * 51.5 / 64; ux, uy, nx, ny = .43, -.903, .903, .43; f = Field(w, h)
    for j, (off, reach, fat) in enumerate(((0, 1, 2.5), (-5.2, .7, 1.5), (5.2, .8, 1.5))):
        points = []
        for n in range(5):
            s = (17 + 30 * reach * n / 4) * k; side = (off * (1 - .35 * n / 4) + math.sin(n * 1.3 + j * 2 - frame * TAU / 4) * .9 * n / 4) * k; points.append((sx + ux * s + nx * side, sy + uy * s + ny * side))
        stroke(f, points, [fat * k, fat * .8 * k, fat * .5 * k, .3], 3 - j, 10 + j)
    im = Image.new("RGBA", size); p = im.load()
    glaze(p, f, {10: (veil(DIA[0], 170), DIA[2], DIA[3], DIA[4], WHITE), 11: (veil(ROSE[0], 170), ROSE[1], ROSE[2], ROSE[3], ROSE[4]), 12: (veil(DIA[0], 170), DIA[1], DIA[2], DIA[3], DIA[4])})
    for y in range(h):          # the beams thin out
        for x in range(w):
            if not p[x, y][3]: continue
            s = ((x - sx) * ux + (y - sy) * uy) / (47 * k)
            if s > .45 and loopy((x * nx + y * ny) / 1.6, s * 11 - frame, 5, 0, 4) > 1.17 - s * .62: p[x, y] = NONE
    for i in range(round(9 * k)):
        s = (noise(i, 1) + frame / 4) % 1; side = (noise(i, 2) - .5) * (8 + 9 * s) * k; x, y = int(sx + ux * (17 + 29 * s) * k + nx * side), int(sy + uy * (17 + 29 * s) * k + ny * side)
        if 1 <= x < w - 1 and 1 <= y < h - 1 and not p[x, y][3]: spark(p, size, x, y, i % 3 == 0 and s < .7, ROSE[2] if i % 2 else DIA[2])
    tidy(im); gem(im, sx, sy, ux, uy, 1.55 * k, frame)
    return im


def prism(tone): return (tone[0], tone[1], tone[2], tone[3], WHITE, tone[4], tone[1])
SHARDS = ((-10, -1.0, 12, 2.4, BLUE), (10.5, .95, 11, 2.4, ROSE), (-5, -.5, 22, 3.1, ROSE), (5.5, .48, 24, 3.1, BLUE), (0, -.06, 31, 3.7, PEARL), (-2.5, -.28, 13, 2.3, BLUE), (3, .3, 11, 2.1, ROSE))


def diamond_burst(frame):
    """Where it strikes, crystals of rose, white and light blue shoot up like a fan, stand for a moment and break."""
    w, h = 44, 44; size = (w, h); im = Image.new("RGBA", size); p = im.load(); bx = w / 2; grow = (.25, .62, 1.07, 1, 1, 1, .9)[frame]; hot = (1, .4, .15, 0, 0, 0, 0)[frame]
    for n, (dx, a, long, wide, tone) in enumerate(SHARDS):
        side = 1.6 if n % 2 else -1.6
        parts = (((0, .34, 0, 0), (.42, .7, 3.5, side), (.78, 1, 8, -side)), ((0, .16, 0, 0), (.5, .62, 9, side * 2), (.84, .95, 16, -side * 2)))[frame - 5] if frame >= 5 else ((0, 1, 0, 0),)
        crystal(im, bx + dx * (.5 + .5 * min(1, grow)), h, a, long * grow * (1 if frame or n == 4 else .6), wide * (.7 + .3 * min(1, grow)), prism(tone), parts=parts, hot=hot)
    if frame < 2:          # the flash of the strike
        cy = h - 7; long = (11, 7)[frame]
        for y in range(h):
            for x in range(w):
                v = star_ray(x + .5 - bx, (y + .5 - cy) * 1.25, long)
                if v > long * .45: p[x, y] = WHITE
                elif v > long * .2: p[x, y] = ROSE[3]
                elif v > 0: p[x, y] = ROSE[2]
                elif v > -.8 and not p[x, y][3]: p[x, y] = ROSE[0]
    for i in range(-12, 13):          # splinters at its foot
        if noise(i, 9) < .7 - abs(i) * .035 and 0 < frame: put(p, size, int(bx) + i, h - 1, (DIA[0], ROSE[1], BLUE[2], PEARL[2])[i % 4]); noise(i, 11) < .3 and frame < 6 and put(p, size, int(bx) + i, h - 2, (ROSE[2], BLUE[3])[i % 2])
    for i in range((0, 3, 6, 5, 6, 9, 9)[frame]):
        if frame < 5: n = (i + frame) % len(SHARDS); dx, a, long, wide, tone = SHARDS[n]; x, y = int(bx + dx + math.sin(a) * (long + 3) * grow + (noise(i, frame, 1) - .5) * 5), int(h - math.cos(a) * (long + 3) * grow + (noise(i, frame, 2) - .5) * 5)
        else: a = -math.pi * noise(i, 3); far = 12 + 10 * noise(i, 4) + (frame - 5) * 5; x, y = int(bx + math.cos(a) * far * .95), int(h - 5 + math.sin(a) * far) + (frame - 5) * 3
        if 1 < x < w - 2 and 1 < y < h - 2 and not p[x, y][3]: spark(p, size, x, y, i % 3 == 0, (ROSE[2], BLUE[2])[i % 2])
    return im


def prism_web(frame, size=(72, 52), seed=3):
    """Light that is broken into its colours: torn bows that widen on the ground."""
    w, h = size; mx, my = w / 2, h / 2; im = Image.new("RGBA", size); p = im.load(); grow = (.3, .52, .72, .88, 1, 1.07, 1.12, 1.15)[frame]; hold = (.98, .92, .84, .76, .68, .58, .47, .37)[frame]
    for y in range(h):
        for x in range(w):
            dx, sy = x + .5 - mx, y + .5 - my; dy = sy / FLAT; r = math.hypot(dx, dy) or 1; a = math.atan2(dy, dx); scale = math.hypot(dx, sy) / r
            for j, R in enumerate((10, 20, 30.5)):
                if frame < j: continue
                d = (R * grow * (1 - .12 * j * (frame < 4) * (4 - frame) / 4) - r) * scale; th = 5.2 * clamp((hold - (j == 0) * .1 - around(a + j * 1.7 + seed, 5 + 2 * j, seed + j)) * 4)
                if 0 <= d < th: p[x, y] = SPEC[min(3, int(d / 1.25))] if th - d > .6 or d < 1.25 else SPEC[min(3, int(d / 1.25))]
            v = star_ray(dx, sy * 1.3, (8.5, 7, 5, 2.5, 0, 0, 0, 0)[frame])
            if v > 2: p[x, y] = WHITE
            elif v > .2: p[x, y] = (255, 240, 250, 255)
    tidy(im, 3); im = outlined(im, (70, 44, 130, 170)); p = im.load()
    for i in range((3, 5, 6, 6, 6, 5, 4, 3)[frame]):
        a = TAU * noise(i, 4) + i * 1.3; far = (6 + 26 * noise(i, 5)) * grow; x, y = int(mx + math.cos(a) * far), int(my + math.sin(a) * far * FLAT) - (frame > 4) * (frame - 4)
        if 1 < x < w - 2 and 1 < y < h - 2 and not p[x, y][3]: spark(p, size, x, y, i % 3 == 0 and frame < 6, SPEC[i % 4])
    return im


def pictures():
    """name: (cells, directions, pictures per second, loops, varied)"""
    return {
        "raven": ([raven(d, b) for d in range(8) for b in range(4)], 8, 14, True), "raven_web": ([raven_web(i) for i in range(7)], 1, 8), "black_feather": ([black_feather(i) for i in range(4)], 1, 9, True),
        "raven_hit": ([raven_hit(i) for i in range(5)], 1, 15),
        "eclipse": ([eclipse(i) for i in range(11)], 1, 11), "eclipse_web": ([eclipse_web(i) for i in range(10)], 1, 11), "moon_shard": ([moon_shard(i) for i in range(8)], 1, 14),
        "ghost_tree": ([ghost_tree(i) for i in range(14)], 1, 10), "forest_web": ([forest_web(i) for i in range(10)], 1, 11), "wisp": ([wisp(i) for i in range(4)], 1, 9, True),
        "diamond": ([diamond(i) for i in range(4)], 1, 12, True), "diamond_burst": ([diamond_burst(i) for i in range(7)], 1, 14), "prism_web": ([prism_web(i) for i in range(8)], 1, 12),
    }


def cropped(im): return im.crop(im.getbbox())


def icons():
    """For cards and lists, at most 48 pixels wide and high: the raven, the ring of the eclipse, the tree with its face, the diamond."""
    jewel = Image.new("RGBA", (44, 44)); gem(jewel, 22, 40.5, 0, -1, 2.55, 1); p = jewel.load()
    for x, y, big in ((6, 6, True), (38, 4, False), (40, 30, True), (3, 26, False)): spark(p, (44, 44), x, y, big, ROSE[2])
    return {"DARK+FLYING": cropped(outlined(solid(raven(0, 0, 1.15, 48)), RAV[4])), "DARK+FAIRY": cropped(solid(eclipse(5, .56))), "GHOST+GRASS": cropped(outlined(solid(ghost_tree(7, .66)), BARK[2])), "FAIRY+ROCK": cropped(solid(jewel))}
