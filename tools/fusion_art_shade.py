"""More pictures of fused attacks for fusion_art.py: pitch black (dark with dark), deadly venom (poison with poison) and hive fury (bug with bug).

All of them are drawn by this file, nothing comes from the games. The darkness and the veins of poison grow like the roots of the world tree,
the splash of poison is thrown like the lava of the volcano, the honeycomb is built cell by cell."""
import functools, math, random
from PIL import Image
from fusion_art import ramp, noise, smooth
from fusion_art_tree import Field, tidy, put, web_wood
import fusion_art_volcano as volcano

TAU = math.tau
NONE = (0, 0, 0, 0)
FLAT = .72
# Darkness: core, deep, violet, line, glowing edge, hot edge, light.
NIGHT = ramp("0e0816 22102e 461a58 5c1450 a02468 e85478 ffd0d8")
EYE = ramp("3a0410 8c0c1c d81c20 ff5a28 ffc050 fff6d0")
# Poison: line, dark, violet, light violet, acid green, light green, white.
VENOM = ramp("300e46 5c1c80 8c34b8 b860e2 96e63c cefa6e f4ffd6")
MIST = ((206, 250, 110, 255), (206, 186, 244, 170), (140, 92, 196, 170), (84, 40, 132, 110))
# Honey: line, dark amber, amber, gold, light, white.
HONEY = ramp("5a2808 96500e e08c1c ffc430 ffec84 fffbe0")
GLAZE = ((255, 190, 56, 150), (255, 232, 150, 170), (255, 250, 214, 170))
WING = (220, 240, 255, 170)
WHITE = (255, 255, 244, 255)


def stage(frame, grow, beat):
    """Which part of a picture on the ground a frame is: (how far it has grown, which beat of the pulse, how far faded)."""
    if frame < grow: return (frame + 1) / grow, None, 0
    if frame < grow + beat: return 9, frame - grow, 0
    return 9, None, frame - grow - beat + 1


@functools.lru_cache(None)
def strands(size, radius, count, goals, seed, grown, thick, torn=0.0, knot=0.0, cut=0.0):
    """The field of strands that run out from the middle. `torn`: how much their thickness changes along the way. `cut`: how often they break off."""
    wood, r = web_wood(radius, FLAT, count, goals, seed); w, h = size; mx, my = w / 2, h / 2; far = max(wood.t); grown = min(grown, 1.5)
    r = [(.45 + (v - .42) * thick) * (1 - torn + 2 * torn * noise(i // 3, wood.group[i], seed)) for i, v in enumerate(r)]; f = Field(w, h)
    for i in range(1, len(wood.x)):
        u = wood.up[i]
        if wood.t[i] > far * .3 and noise(i // 3, wood.group[i], seed + 1) < cut: continue
        f.line((mx + wood.x[u], my + wood.y[u]), (mx + wood.x[i], my + wood.y[i]), r[u], r[i], wood.t[u], wood.t[i], grown=far * grown if grown <= 1 else 1e9, fine=.7)
    for k in range(9 if knot else 0): f.stamp(mx + math.cos(k * .7) * knot * .6, my + math.sin(k * .7) * knot * .4, knot * min(1, .4 + grown * .8), 0)
    return wood, r, f, far


# Pitch black ----------------------------------------------------------------------------------------------------------------------
def night_web(frame, size=(208, 150), radius=101, count=11, goals=235, seed=23, thick=1.7):
    """Darkness that creeps out in torn strands. It is black inside and glows violet-red where it ends."""
    grown, beat, fade = stage(frame, 5, 3); wood, r, f, far = strands(size, radius, count, goals, seed, grown, thick, .5, radius * .075, .16); w, h = size
    front = far * grown; pulse = far * (.22, .58, .95)[beat] if beat is not None else None; band = far * .2
    im = Image.new("RGBA", size); p = im.load()
    for y in range(h):
        for x in range(w):
            i = y * w + x; d = f.d[i]
            if d > 1: continue
            rr = f.r[i]; t = f.t[i]; deep = -d
            if deep > 1.3 and t > far * .28 and noise(x // 3, y // 2, seed) < .14: continue          # torn: the map shows through
            tone = 0 if deep > 2.7 else 1 if deep > 1.7 else 2 if deep > .75 else 4 if deep > -.15 else 3 if rr >= .7 or f.d[i - w if y else i] <= 0 else -1
            if tone < 0: continue
            if rr < .8 and tone == 4 and noise(x // 2, y // 2, 4) < .45: tone = 2
            if grown <= 1 and t > front - 8 and tone >= 2: tone = 6 if tone == 4 else 5
            elif grown <= 1 and t > front - 16 and tone >= 3: tone = min(5, tone + 1)
            if pulse is not None and pulse - band < t <= pulse: tone = (1, 2, 4, 4, 5 if t < pulse - band * .5 else 6, 6, 6)[tone]
            if fade:          # it draws back into thin threads
                gap = noise(x // 2, y // 2, 31) < (.25, .5)[fade - 1]
                if deep < (1.1, 2.3)[fade - 1] or gap: continue
                tone = 4 if deep < (1.1, 2.3)[fade - 1] + .8 else 2 if fade == 2 else 1
            p[x, y] = NIGHT[tone]
    for i in range(1, len(wood.x)):          # embers of the glow drift up
        t = wood.t[i]; x, y = int(w / 2 + wood.x[i]), int(h / 2 + wood.y[i])
        if pulse is not None and abs(t - pulse + band * .25) < 4 and noise(i, frame, 5) < .22: put(p, size, x, y - 2 - int(3 * noise(i, 7)), NIGHT[6], True); put(p, size, x, y - 1 - int(3 * noise(i, 7)), NIGHT[5])
        if fade and noise(i, frame, 12) < (.12, .07)[fade - 1]: put(p, size, x, y - 3 * fade - int(5 * noise(i, 3)), NIGHT[5], True); put(p, size, x, y - 3 * fade + 1 - int(5 * noise(i, 3)), NIGHT[4])
    return im if fade else tidy(im)


HAND = dict(sink=(35, 23, 10, 0, 1, 3, 4, 19, 35), curl=(.5, .25, .05, -.16, .3, .78, 1, .95, .9), spread=(.5, .75, .95, 1.12, 1, .82, .7, .7, .6))
FINGERS = (((-5.2, 1.6), -172, (4.2, 3.6, 3.2), 1), ((-4.6, -3.2), -121, (5, 4.4, 4), 1), ((-1.7, -5), -99, (5.6, 5, 4.4), 1), ((1.7, -5), -81, (5.6, 5, 4.4), -1), ((4.6, -3.2), -59, (4.8, 4.2, 3.8), -1))


def shade_hand(frame, size=(32, 52), k=1.0):
    """A hand of shadow with claws: it rises out of the ground, grips and sinks back."""
    w, h = size; bx = w / 2; ground = h - 1; sink, curl, spread = (HAND[n][frame] * (k if n == "sink" else 1) for n in ("sink", "curl", "spread")); f = Field(w, h + 40)
    px, py = bx + .6 * k * math.sin(frame * 1.3), 25.5 * k + sink          # the middle of the palm
    arm = smooth([(bx - 1 * k, ground + 38), (bx + 1.4 * k, py + 17 * k), (bx - 1.1 * k, py + 9 * k), (px, py + 2 * k)], 12)
    for n, (x, y) in enumerate(arm): u = n / (len(arm) - 1); f.stamp(x, y, (2.3 + .9 * u + .5 * math.sin(u * 19)) * k, 0, 0, 1)
    for x, y, r in ((-2.2, .4, 3.7), (2.2, .4, 3.7), (0, -1.6, 3.9), (0, 2.6, 3.2)): f.stamp(px + x * k, py + y * k, r * k, 0, 1, 1)
    for n, ((ox, oy), angle, parts, side) in enumerate(FINGERS):
        a = math.radians(-90 + (angle + 90) * spread); x, y = px + ox * k, py + oy * k; r = (1.75 if n else 1.9) * k
        for j, long in enumerate(parts):
            a += side * curl * (.95 if n else .7) * (.6 if j == 0 else 1); long *= k * (1 - .12 * max(0, curl) * (n in (2, 3))); steps = max(2, int(long * 3))
            for q in range(steps + 1):
                u = q / steps; claw = j == 2 and u > .3; f.stamp(x + math.cos(a) * long * u, y + math.sin(a) * long * u, max(.42, (r - .28 * k * u) * (1 - .78 * u if j == 2 else 1)), 99 if claw else 0, 2 + (curl > .5), 2 + n)
            x, y = x + math.cos(a) * long, y + math.sin(a) * long; r -= .28 * k
    im = Image.new("RGBA", size); p = im.load()
    for y in range(ground + 1):
        for x in range(w):
            i = y * w + x; d = f.d[i]
            if d > 1: continue
            rr = f.r[i]; deep = -d; lit = f.d[max(0, i - w - 1)] > 0 or f.d[max(0, i - w)] > .3          # the glow sits on the edges that face up and left
            if f.t[i] == 99: tone = 3 if d > 0 else 6 if deep > .45 or rr < .75 else 5
            elif d > 0: tone = 4 if lit else 3
            else: tone = 4 if lit and deep < .7 else 0 if deep > 2.1 else 1 if deep > 1.0 else 2
            if tone == 1 and noise(x // 2, (y - int(sink)) // 2, 6) < .2: tone = 2          # it is smoke, not flesh
            p[x, y] = NIGHT[tone]
    rise = frame in (0, 1, 2, 7, 8)
    for i in range(-8, 9):          # the pool of shadow it comes out of
        deepness = (1 if abs(i) > 5 else 2 + (noise(i, frame, 2) < .5)) if frame not in (8,) else (abs(i) < 5 and i % 2)
        for j in range(int(deepness * k + .5) if noise(i, 9) < .82 or abs(i) < 3 else 0): put(p, size, int(bx) + round(i * k), ground - j, NIGHT[4 if j == deepness - 1 and abs(i) > 2 and i % 3 == 0 else 3 if abs(i) > 6 else 1 if j else 0], True)
    for i in range(7 if rise else 3):          # shreds of it fly up
        a = -math.pi / 2 + (i - 3) * .42; far = (5 + (frame % 7) * 2.5 + 5 * noise(i, 3)) * k; x, y = int(bx + math.cos(a) * far * 1.25), int(ground - 1 + math.sin(a) * far)
        put(p, size, x, y, NIGHT[4 if i % 2 else 2]); put(p, size, x, y + 1, NIGHT[3])
    if frame == 6:          # what it gripped
        for i in range(5): a = TAU * i / 5 + .4; put(p, size, int(px + math.cos(a) * 8.5 * k), int(py - 6 * k + math.sin(a) * 6 * k), NIGHT[6], True); put(p, size, int(px + math.cos(a) * 7 * k), int(py - 6 * k + math.sin(a) * 5 * k), NIGHT[5])
    return tidy(im, 2)


def dark_eye(frame):
    """A pair of red eyes in the dark: they open, stare and close."""
    w, h = 26, 14; im = Image.new("RGBA", (w, h)); p = im.load(); wide = (.16, .6, 1, 1, .55, .14)[frame]
    for y in range(h):
        for x in range(w):
            for side in (-1, 1):
                dx, dy = (x + .5 - w / 2) * side - 6.6, y + .5 - 7.2; u, v = dx * .93 - dy * .37, dx * .37 + dy * .93          # the outer corners point up
                q = 1 - (u / 5.6) ** 2
                if q <= 0: continue
                top, low = -3.1 * wide * q ** .8 + .9 * (1 - wide) * 0, 2.0 * wide * q ** 1.3
                if v < top - 1 or v > low + 1: continue
                if v < top or v > low: tone = 0
                else:
                    core = math.hypot(u * .8 + .4, (v + .4) * (1.1 if wide > .5 else 2))
                    tone = 5 if frame in (2, 3) and abs(u + .5) < .55 + .5 * (frame == 3) and abs(v + .4) < 2 else 4 if core < 1.3 else 3 if core < 2.4 else 2 if v < low - .8 or wide < .5 else 1
                p[x, y] = EYE[tone]
    for side in (-1, 1) if frame in (2, 3) else ():          # they glow
        for i, (x, y) in enumerate(((11.5, -2.5), (12, -1), (1.5, 4.5))): put(p, (w, h), int(w / 2 + side * x - (side < 0)), int(7 + y) - (frame == 3 and i == 0), EYE[3 if i < 2 else 2])
    return im


# Deadly venom ---------------------------------------------------------------------------------------------------------------------
@functools.lru_cache(None)
def pools(radius, count, goals, seed, n, gap):
    """Where the poison gathers: on thick veins, well apart. (x, y, how far along, size, number)"""
    wood, r = web_wood(radius, FLAT, count, goals, seed); far = max(wood.t); found = []
    for i in sorted(range(1, len(wood.x)), key=lambda i: -r[i] - 2 * (not wood.kids[i]) * noise(i, 3)):
        if .2 * far < wood.t[i] and all(math.hypot(wood.x[i] - x, (wood.y[i] - y) * 1.4) > gap for x, y, *_ in found): found.append((wood.x[i], wood.y[i], wood.t[i], (.78 + .4 * noise(i, 8)) * (1.1 - .3 * wood.t[i] / far), i))
    return [(0, 0, 0, 1.45, 0)] + found[:n]


def venom_web(frame, size=(176, 126), radius=85, count=7, goals=120, seed=41, n=11, gap=30, big=9.4):
    """Veins of poison that run out over the ground and gather in small pools that bubble."""
    grown, beat, fade = stage(frame, 5, 3); wood, r, f, far = strands(size, radius, count, goals, seed, grown, .8, .25); w, h = size; mx, my = w / 2, h / 2
    front = far * grown; pulse = far * (.2, .56, .93)[beat] if beat is not None else None; band = far * .2
    im = Image.new("RGBA", size); p = im.load()
    for y in range(h):
        for x in range(w):
            i = y * w + x; d = f.d[i]
            if d > 1: continue
            rr = f.r[i]; t = f.t[i]; deep = -d
            tone = 4 if deep > 1.5 else 3 if deep > .8 or (rr < .8 and d <= 0 and noise(x // 2, y // 2, 4) < .4) else 2 if d <= 0 else 0 if rr >= .8 or f.d[i - w if y else i] <= 0 else -1
            if tone < 0: continue
            if grown <= 1 and t > front - 7 and tone: tone = 6 if tone > 2 else 5
            elif grown <= 1 and t > front - 14 and tone: tone = max(4, tone)
            if pulse is not None and pulse - band < t <= pulse and tone: tone = min(6, max(4, tone + 1) + (t > pulse - band * .4))
            if fade:          # it dries up
                if deep < (.25, .9)[fade - 1] or noise(x // 3, y // 3, 31) < (.2, .45)[fade - 1]: continue
                tone = 0 if deep < (.25, .9)[fade - 1] + .7 else 1
            p[x, y] = VENOM[tone]
    for px, py, t, scale, number in pools(radius, count, goals, seed, n, gap):
        if t > front - 3: continue
        age = min(1, (front - t) / (far * .3)) if grown <= 1 else 1; rx = big * scale * (.45 + .55 * age) * (1, .8, .5)[fade]; cx, cy = mx + px, my + py; lit = pulse is not None and pulse - band < t <= pulse
        for y in range(max(0, int(cy - rx)), min(h, int(cy + rx) + 2)):
            for x in range(max(0, int(cx - rx - 2)), min(w, int(cx + rx) + 3)):
                dx, dy = x + .5 - cx, (y + .5 - cy) / FLAT; a = math.atan2(dy, dx); q = math.hypot(dx, dy) / (rx * (.84 + .16 * math.sin(a * 3 + number) + .1 * math.sin(a * 5 + number * 2.3)))
                if q > 1 + 1.1 / rx: continue
                if fade == 2 and noise(x, y, 33) > .4: continue
                sheen = math.hypot(dx + rx * .28, dy + rx * .3) / rx
                p[x, y] = VENOM[0 if q > 1 else 1 if q > .8 and dy > -rx * .2 else 5 if sheen < .2 and rx > 3 else 4 if sheen < .36 or (lit and q < .6) else 3 if q < .62 or lit else 2]
        for b in range(3 if rx > 3.4 and not fade else 1 if rx > 2.4 and fade < 2 else 0):          # bubbles swell and burst, each at its own time
            turn = (frame + b * 2 + number) % 4; a = TAU * noise(number, b, 5) + frame * .2; bx, by = int(cx + math.cos(a) * rx * .5), int(cy + math.sin(a) * rx * .3 * FLAT)
            if turn == 0: put(p, size, bx, by, VENOM[5], True)
            elif turn == 1: [put(p, size, bx + i, by + j - 1, VENOM[4 if (i, j) != (0, 0) else 6], True) for i, j in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1))]
            elif turn == 2:
                for i in range(-2, 3):
                    for j in range(-2, 3):
                        if 1.2 < math.hypot(i, j) < 2.6: put(p, size, bx + i, by + j - 2, VENOM[5 if i + j < 0 else 4], True)
                put(p, size, bx - 1, by - 3, VENOM[6], True)
            else: [put(p, size, bx + i, by + j - 3, VENOM[5 if j < 0 else 4], True) for i, j in ((-3, -1), (3, -2), (0, -4), (-2, 2), (2, 1))]
    for i in range(1, len(wood.x)):          # fumes
        if fade and noise(i, frame, 12) < (.14, .08)[fade - 1]: x, y = int(mx + wood.x[i]), int(my + wood.y[i]) - 3 * fade - int(5 * noise(i, 3)); put(p, size, x, y, VENOM[5], True); put(p, size, x, y + 1, VENOM[3])
    return im if fade else tidy(im)


SPLASH = dict(size=(34, 44), ground=5, power=75, fall=80, rate=110, tongues=4, wide=12, deep=1.4, fat=2.1, dense=1.2, pace=.92, core=.3, mouth=3.4, begin=.15, end=3.7, cool=.15, seed=3, pool=(6, 2.2))


def venom_burst(frame, o=SPLASH, last=6):
    """A splash of poison that shoots up, breaks into drops and falls back: thrown like the lava, in the colours of the poison."""
    im = volcano.jet(o, frame, last); p = im.load(); tone = dict(zip(volcano.LAVA, (VENOM[i] for i in (0, 1, 1, 2, 3, 4, 5))))          # violet, the green light only in its core
    for y in range(im.height):
        for x in range(im.width):
            if p[x, y][3]: p[x, y] = tone[p[x, y]]
    return im


def skull(u, v):
    """0 outside, 1 bone, 2 a hole in it."""
    if (u / 9.6) ** 2 + ((v + 3.2) / 9.2) ** 2 < 1 or (abs(u) < 6.6 - max(0, v - 6) * .55 and 2 < v < 11.2):
        if ((abs(u) - 4.4) / 2.9) ** 2 + ((v + .9 - .25 * abs(u)) / 2.7) ** 2 < 1: return 2          # the eyes, slanted
        if 2.6 < v < 5.8 and abs(u) < (v - 2.2) * .62 and abs(u) > .3: return 2                 # the nose
        if 8 < v < 11.2 and (abs(u) + .45) % 2.6 < .9: return 2                                 # between the teeth
        if 7.2 < v < 8.1 and abs(u) < 5.4: return 2
        return 1
    return 0


def fume(frame, k=1.15):
    """A skull of fumes: it rises out of a wisp, stares, and the wind tears it apart."""
    w, h = 38, 44; im = Image.new("RGBA", (w, h)); p = im.load(); cx = w / 2 + (0, .5, 0, -.5, 0, 1, 2, 3)[frame]; cy = (35, 30, 25, 21, 18, 16, 14, 13)[frame]
    shear = (5, 2.6, 1, 0, .6, 2.6, 5.5, 9)[frame]; gone = (.62, .34, .1, 0, 0, .2, .5, .8)[frame]; size = (.55, .8, .95, 1, 1, 1.05, 1.12, 1.2)[frame] * k
    @functools.lru_cache(None)
    def at(x, y):
        dy = y + .5 - cy; dx = x + .5 - cx - shear * (noise(y // 2, frame, 1) - .5) * 2 - (.9 * math.sin(y / 3.1 + frame * 1.7) if frame not in (3,) else 0)
        dy -= shear * .5 * (noise(x // 3, frame, 2) - .5)
        if gone and noise(x // 2, y // 2, 3 + frame // 3) < gone * (.55 + .45 * min(1, abs(dy) / 9)): return 0
        return skull(dx / size, dy / size)
    for y in range(h):
        for x in range(w):
            c = at(x, y)
            if c == 1:
                edge = not at(x, y - 1) or not at(x - 1, y); low = not at(x, y + 1) or not at(x + 1, y); rim = at(x, y - 1) == 2 or at(x - 1, y) == 2 or at(x + 1, y) == 2 or at(x, y + 1) == 2
                p[x, y] = VENOM[1] if rim else MIST[0] if edge else MIST[2] if low or noise(x // 2, y // 3, 8) < .3 else MIST[1]
            elif c == 2 and frame in (3, 4) and at(x - 1, y) == 2 and at(x + 1, y) == 2 and at(x, y - 1) == 2 and at(x, y + 1) == 2 and (y + .5 - cy) < 1.5 * k: p[x, y] = VENOM[4 + (frame == 4)]          # a light in each eye
    for i in range(26):          # the wisp it rises on and what flies off it
        u = i / 25; y = int(h - 1 - u * (h - 2 - cy - 9 * size)); x = int(w / 2 + 3.4 * math.sin(u * 5 + frame * 1.1) * (.3 + u)); half = 1 + int(2.2 * math.sin(math.pi * min(1, u * 1.3)) + noise(i, frame, 4))
        if frame >= 6 or noise(i, frame, 7) < (.1, .1, .2, .34, .5, .7, 1, 1)[frame] or y < cy + 11.5 * size: continue
        for j in range(-half, half + 1): put(p, (w, h), x + j, y, MIST[0] if j == -half and i % 3 == 0 else MIST[3] if abs(j) == half else MIST[2])
    for i in range((3, 4, 5, 4, 5, 8, 10, 9)[frame]):
        a = TAU * noise(i, 4) + i; far = 11 * size + 3 * noise(i, frame, 5) + (frame > 4) * (frame - 4) * 1.5; x, y = int(cx + math.cos(a) * far * .9 + shear * .4), int(cy - 1 + math.sin(a) * far)
        put(p, (w, h), x, y, MIST[0] if i % 3 == 0 else MIST[1]); put(p, (w, h), x + 1, y, MIST[2]); put(p, (w, h), x, y + 1, MIST[3])
    return tidy(im, 2)


# Hive fury ------------------------------------------------------------------------------------------------------------------------
def hornet(direction, beat):
    """Seen from above, the head flies ahead. Its wings are out in one picture and swept back in the other."""
    w, h = 16, 14; im = Image.new("RGBA", (w, h)); p = im.load(); a = TAU * direction / 8; c, s = math.cos(a), math.sin(a); sweep = (1.4, .7)[beat]; long = (5.4, 5)[beat]
    for y in range(h):
        for x in range(w):
            dx, dy = x + .5 - w / 2, y + .5 - h / 2; u, v = dx * c + dy * s + .9, -dx * s + dy * c; tone = None
            for side in (-1, 1):          # a wing
                wu, wv = u - 2.2, v * side - .9; along = -wu * math.cos(sweep) + wv * math.sin(sweep); across = wu * math.sin(sweep) + wv * math.cos(sweep)
                if 0 < along < long and abs(across) < (1.7, 1.15)[beat] * math.sin(math.pi * (along / long) ** .6) + .2: tone = WHITE if across > .45 else WING
            q = (.3 - u) / 5.7; head = math.hypot(u - 4.7, v); chest = math.hypot(u - 2.2, v)
            if 0 < q < 1 and abs(v) < 2.45 * math.sin(math.pi * q ** .55) ** .8 + .1: tone = HONEY[0] if int(q * 4.6 + .55) % 2 else HONEY[5] if abs(v) < .8 else HONEY[4] if abs(v) < 1.6 else HONEY[3]
            if chest < 1.85: tone = HONEY[3] if chest < .9 else HONEY[2]
            if head < 1.5: tone = EYE[3] if abs(v) > .55 and u > 4.6 else HONEY[0]
            if -6.9 < u < -5.2 and abs(v) < .5: tone = WHITE          # the sting
            if tone: p[x, y] = tone
    q = im.copy().load()
    for y in range(h):          # a line around the body, not around the wings
        for x in range(w):
            if q[x, y][3] != 255 and any(0 <= x + i < w and 0 <= y + j < h and q[x + i, y + j][3] == 255 and q[x + i, y + j] != WHITE for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1))): p[x, y] = HONEY[0]
    return im


def comb(x, y, size):
    """The cell of a honeycomb a point on the ground lies in, and how far it is from its wall."""
    q = (x * math.sqrt(3) / 3 - y / 3) / size; r = y * 2 / 3 / size; s = -q - r; a, b, c = round(q), round(r), round(s)
    if abs(a - q) > abs(b - r) and abs(a - q) > abs(c - s): a = -b - c
    elif abs(b - r) > abs(c - s): b = -a - c
    mx, my = size * math.sqrt(3) * (a + b / 2), size * 1.5 * b; px, py = x - mx, y - my
    return a, b, mx, my, size * math.sqrt(3) / 2 - max(abs(px), abs(px * .5 + py * .866), abs(px * .5 - py * .866))


def hive_web(frame, size=(160, 116), radius=77, cell=8.2, seed=3):
    """A honeycomb of light that is built over the ground cell by cell, from the middle outwards. Some cells are full of honey, most are open."""
    grown, beat, fade = stage(frame, 4, 4); w, h = size; im = Image.new("RGBA", size); p = im.load(); reach = radius * (.3, .56, .82, 1.1)[frame] if frame < 4 else 9e9; before = radius * (0, .3, .56, .82)[frame] if frame < 4 else 9e9
    pulse = radius * (.16, .44, .72, 1)[beat] if beat is not None else None; cells = {}
    def known(a, b, mx, my):
        if (a, b) not in cells:
            far = math.hypot(mx, my); angle = math.atan2(my, mx); edge = radius * (.92 + .07 * math.sin(angle * 3 + seed) + .08 * math.sin(angle * 7 + seed * 2))
            there = far < edge and noise(a + 60, b + 60, seed) > .13 + .45 * (far / radius) ** 2.6; cells[a, b] = (there, far + cell * 1.2 * (noise(a + 60, b + 60, 7) - .5), noise(a + 60, b + 60, 9))
        return cells[a, b]
    for y in range(h):
        for x in range(w):
            gx, gy = x + .5 - w / 2, (y + .5 - h / 2) / FLAT; a, b, mx, my, off = comb(gx, gy, cell); there, far, kind = known(a, b, mx, my)
            if not there or far > reach: continue
            new = far > before; lit = pulse is not None and abs(far - pulse) < radius * .15; full = kind < .27
            if fade:
                if off < 1.05 and noise(x // 2 if fade == 1 else x, y // 2 if fade == 1 else y, 31) < (.5, .1)[fade - 1]: p[x, y] = HONEY[(4, 3)[fade - 1] if off < .5 else (2, 4)[fade - 1]]
                continue
            if off < 1.05: p[x, y] = HONEY[5] if new or (lit and off < .55) else HONEY[4] if off < .5 or lit else HONEY[3] if kind < .6 else HONEY[2]
            elif off < 1.95: p[x, y] = HONEY[1] if not new else HONEY[3]
            elif new: p[x, y] = GLAZE[2] if (x + y) % 2 else GLAZE[1]
            elif full: p[x, y] = GLAZE[2] if lit and off > cell * .5 else GLAZE[1] if off > cell * .52 and (gx - mx) + (gy - my) < 0 else GLAZE[0]
            elif kind > .9 and off > cell * .62: p[x, y] = HONEY[5 if lit else 4]          # an egg of light
    if fade:
        for (a, b), (there, far, kind) in cells.items():
            if there and kind < (.3, .16)[fade - 1]: mx, my = cell * math.sqrt(3) * (a + b / 2), cell * 1.5 * b; x, y = int(w / 2 + mx), int(h / 2 + my * FLAT) - 3 * fade - int(4 * kind * 9 % 4); put(p, size, x, y, HONEY[5], True); put(p, size, x, y + 1, HONEY[3]); put(p, size, x - 1, y, HONEY[3]); put(p, size, x + 1, y, HONEY[3])
    return tidy(im, 2)


def sting(frame):
    """Six stings meet in one point: a flash with six corners, then sparks."""
    side = 24; im = Image.new("RGBA", (side, side)); p = im.load(); m = side / 2; tip = (6.5, 1.2, 0, 0, 0)[frame]; long = (5, 7.5, 0, 0, 0)[frame]; star = (0, 4.2, 6.2, 3, 0)[frame]; ring = (0, 0, 6.5, 9.2, 10.8)[frame]
    for y in range(side):
        for x in range(side):
            dx, dy = x + .5 - m, y + .5 - m; far = math.hypot(dx, dy); angle = math.atan2(dy, dx); colour = None
            six = far * math.cos((angle + .26) % (TAU / 6) - TAU / 12)          # a ring with six corners
            if ring and abs(six - ring) < (.9, .9, 1.1, .8, .6)[frame] and noise(int((angle + 4) * 6), frame, 2) < (1, 1, .86, .55, .3)[frame]: colour = HONEY[(0, 0, 4, 3, 2)[frame]]
            for i in range(6 if long else 0):
                a = TAU * i / 6 + .26; c, s = math.cos(a), math.sin(a); u, v = dx * c + dy * s - tip, abs(-dx * s + dy * c)
                if 0 <= u < long and v < .35 + 1.25 * u / long: colour = HONEY[5] if v < .5 and u < long * .7 else HONEY[4] if u < long * .5 else HONEY[3] if v < .9 else HONEY[2]
            if star:
                reach = star - six * .55 - abs(math.sin((angle + .26) * 3)) * far * 1.25
                if reach > 2.4: colour = HONEY[5]
                elif reach > 1.2: colour = HONEY[4]
                elif reach > .3: colour = HONEY[3]
            if colour: p[x, y] = colour
    for i in range((0, 3, 6, 9, 8)[frame]):
        a = TAU * i / 9 + noise(i, 4); far = (0, 5, 8, 10, 11)[frame] * (.7 + .35 * noise(i, 5)); x, y = int(m + math.cos(a) * far), int(m + math.sin(a) * far)
        put(p, (side, side), x, y, HONEY[5], True)
        if frame < 4 and i % 2 == 0: [put(p, (side, side), x + j, y + k, HONEY[3]) for j, k in ((1, 0), (-1, 0), (0, 1), (0, -1))]
    return tidy(im, 2) if frame < 3 else im


def pictures():
    """name: (cells, directions, pictures per second, loops, varied)"""
    return {
        "night_web": ([night_web(i) for i in range(10)], 1, 11), "shade_hand": ([shade_hand(i) for i in range(9)], 1, 13), "dark_eye": ([dark_eye(i) for i in range(6)], 1, 9),
        "venom_web": ([venom_web(i) for i in range(10)], 1, 11), "venom_burst": ([venom_burst(i) for i in range(7)], 1, 14), "fume": ([fume(i) for i in range(8)], 1, 10),
        "hornet": ([hornet(d, b) for d in range(8) for b in range(2)], 8, 16, True), "hive_web": ([hive_web(i) for i in range(10)], 1, 12), "sting": ([sting(i) for i in range(5)], 1, 16),
    }


def solid(im): return im.point([*range(256)] * 3 + [255 if a else 0 for a in range(256)])


def icons():
    """For cards and lists, at most 50 pixels wide and high."""
    dark = Image.new("RGBA", (48, 50)); dark.alpha_composite(night_web(6, (48, 26), 23, 7, 30, 6, 1.5), (0, 24)); dark.alpha_composite(shade_hand(3).crop((0, 4, 32, 52)), (8, 0))
    venom = Image.new("RGBA", (48, 50)); venom.alpha_composite(venom_web(6, (48, 26), 23, 6, 22, 5, 4, 12, 4.4), (0, 24)); venom.alpha_composite(fume(4, 1.5).crop((0, 0, 38, 40)), (5, 0))
    hive = Image.new("RGBA", (48, 40)); hive.alpha_composite(hive_web(5, (48, 36), 24, 6.4, 5), (0, 4)); big = hornet(7, 0).resize((32, 28), Image.NEAREST); hive.alpha_composite(big, (10, 0))
    return {"DARK+DARK": solid(dark), "POISON+POISON": solid(venom), "BUG+BUG": solid(hive)}
