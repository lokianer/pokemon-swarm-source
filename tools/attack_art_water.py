"""Part of attack_art.py: water. Crowns of spray, balls that flow, bubbles, columns, steam, shells and claws."""
import math, random
from PIL import Image
from attack_art import TAU, ball, edged, over, ramp, soft, tidy
from attack_art_fire import clam, hand, notes, sole, sweep, teeth
from fusion_art import Drawing, smooth

WATER = "0c2470 1650c0 2888ec 58c0fc a8e8ff f8ffff"
PALE = "28589c 5898d4 8cc8f0 b8e4fc dcf6ff ffffff"
MUD = "2c1810 5c3820 8c5c34 b88450 dcb484 f8e4c4"
INK = "0c0614 24123c 44246c 6c449c a884d0 ecdcff"
SALT = "2c2480 4c44c0 7470ec a09cfc d0ccff ffffff"
STEAM = "6c7490 98a4bc bcc8dc d8e2f0 f0f6fc ffffff"


def put(p, size, x, y, colour):
    x, y = math.floor(x), math.floor(y)
    if 0 <= x < size[0] and 0 <= y < size[1]: p[x, y] = colour


def drop(p, size, x, y, c, big):
    """A drop of one to four pixels with a light corner."""
    if big > 1: [put(p, size, x + i, y + j, c[2 if i + j > 1 else 3]) for i in (0, 1) for j in (0, 1)]; put(p, size, x, y, c[5])
    else: put(p, size, x, y, c[4]); put(p, size, x, y + 1, c[2])


def splash(colours=WATER, seed=4, speed=15, big=1.0):
    """A crown of spray jumps up, falls back into itself, throws up one drop and ends in a ring."""
    rng = random.Random(seed); w, h = round(44 * big), round(38 * big); size = (w, h); c = ramp(colours); low = h - 8 * big; cells = []
    tips = [(TAU * k / 8 + .4 + rng.uniform(-.15, .15), rng.uniform(.75, 1.1)) for k in range(8)]; drops = [(rng.uniform(0, TAU), rng.uniform(.6, 1.1), rng.uniform(.6, 1.15), rng.random() < .5) for _ in range(20)]
    for i in range(6):
        im = Image.new("RGBA", size); p = im.load(); wide = (6, 11, 14, 15.5, 16.5, 18)[i] * big; tall = (7, 16, 15, 7, 1.5, 0)[i] * big; middle = (0, 0, 5, 14, 9, 0)[i] * big
        for y in range(h):       # the pool
            for x in range(w):
                q = ((x + .5 - w / 2) / wide) ** 2 + ((y + .5 - low) / (wide * .38)) ** 2; ring = .55 + .13 * i
                if q < 1 and (i < 3 or q > ring * ring * .8 and soft(x / 3, y / 2, seed + i) > .12 * i): p[x, y] = c[1 if q < .6 else 2 if q < .86 else 4]
        if tall:
            for back in (True, False):
                for k in range(260):
                    a = TAU * k / 260
                    if (math.sin(a) < 0) != back: continue
                    near = max(s * max(0, 1 - abs((a - b + math.pi) % TAU - math.pi) / .4) for b, s in tips); high = tall * (.4 + .6 * math.sin(min(1, near) * math.pi / 2) ** 2); x, y = w / 2 + math.cos(a) * wide, low + math.sin(a) * wide * .38; out = .32 * math.cos(a)
                    for s in range(int(high) + 1):
                        v = s / max(1, high); grain = soft(a * 3.2 + 30, s / 9 - i * .5, seed); tone = (1 if v < .6 else 2) if back else 5 if v > .88 and near > .35 else 4 if v > .74 or grain > .74 else 3 if grain > .5 or math.cos(a) < -.72 else 2 if grain > .24 else 1
                        put(p, size, x + out * s, y - s, c[tone])
        if middle:
            for s in range(int(middle)): v = s / middle; half = 2.6 * big * (1 - v) ** 1.6 + .6; [put(p, size, w / 2 + k, low - s, c[4 if k < 0 else 3 if k < half * .5 else 2]) for k in range(-round(half), round(half) + 1)]
            im.alpha_composite(ball((7, 7), 3.2 * big if i < 4 else 2.4 * big, c), (round(w / 2 - 3), max(0, round(low - middle - 5 * big))))
        edged(im, c[0]); p = im.load(); t = (i + .4) / 6
        for a, fast, up, fat in drops: x = w / 2 + math.cos(a) * 20 * big * fast * t ** .7; y = low + math.sin(a) * 5 * big * t - (62 * up * t - 66 * t * t) * big * .8; (drop(p, size, x, y, c, 2 if fat and i < 4 else 1) if y < low + 3 and i else None)
        cells.append(im)
    return cells, 1, speed, False, False


def flowing(r, colours=WATER, frames=6, swirl=1.0, tail=True, speed=12):
    """A ball of water that wobbles, with some drops around it."""
    s = round(r * 2 + 8); cells = []; c = ramp(colours)
    for i in range(frames):
        a = TAU * i / frames; im = ball((s, s), r * (1 + .05 * math.sin(a)), c, i, frames, swirl, squash=1 - .07 * math.sin(a)); p = im.load()
        if tail: [drop(p, (s, s), s / 2 + math.cos(a / 3 + k * TAU / 3) * (r + 2.4), s / 2 + math.sin(a / 3 + k * TAU / 3) * (r + 2.4), c, 1) for k in range(3)]
        cells.append(im)
    return cells, 1, speed, True, False


def bubble(r=8.3, colours="4860b8 7c94e8 a8c0ff d0e0ff ffffff", tint="b8a8ff", frames=4):
    """See-through, with a coloured rim and two lights."""
    s = round(r * 2 + 3); c = ramp(colours); inside = ramp(tint)[0][:3]; cells = []
    for i in range(frames):
        im = Image.new("RGBA", (s, s)); p = im.load(); a0 = TAU * i / frames; rx, ry = r * (1 + .05 * math.sin(a0)), r * (1 - .05 * math.sin(a0))
        for y in range(s):
            for x in range(s):
                u, v = (x + .5 - s / 2) / rx, (y + .5 - s / 2) / ry; q = math.hypot(u, v); a = math.atan2(v, u)
                if q > 1: continue
                if q > 1 - 1.25 / r: p[x, y] = c[1 if math.cos(a - .9) < 0 else 0]
                elif q > 1 - 2.6 / r: p[x, y] = ((c[3] if math.cos(a - .8 - .3 * math.sin(a0)) > .55 else c[2])[:3]) + (170,)
                else: p[x, y] = inside + (110 if v > u * .4 else 70,)
                if q < .8 and abs(q - .62) < .16 and -2.7 < a < -1.9: p[x, y] = c[4]
        put(p, (s, s), s / 2 + r * .42, s / 2 + r * .4, c[4]); cells.append(im)
    return cells, 1, 8, True, False


def column(colours=WATER, frames=6, w=24, h=40):
    """A pillar of water: twisting strands, foam on top and where it stands."""
    c = ramp(colours); cells = []
    for i in range(frames):
        im = Image.new("RGBA", (w, h)); p = im.load(); t = i / frames
        for y in range(4, h - 3):
            v = (h - 4 - y) / (h - 8); half = 5.2 + 1.7 * v ** 3 + 2.2 * max(0, 1 - v * 7) + .8 * math.sin(v * 9 - t * TAU)
            for x in range(w):
                u = (x + .5 - w / 2) / half
                if abs(u) > 1: continue
                twist = math.asin(max(-1, min(1, u))) * 1.6; n = soft(twist * 1.5 + v * 3.2 + 20, y / 6 + t * 4, 5, 4) * .7 + soft(twist * 3 + v * 6 + 9, y / 3 + t * 8, 8, 8) * .3
                p[x, y] = c[max(1, min(5, int((n * 1.25 - .28 * u - .1 + .25 * max(0, v - .75) * 4) * 6)))]
        edged(im, c[0])
        for y0, count, wide, seed in ((6, 6, 6.4, 2), (h - 5, 7, 8.6, 9)):
            for k in range(count): x = w / 2 + wide * (2 * k / (count - 1) - 1); r = 1.7 + 1.2 * soft(k * 1.7, 4 * t + k * 3, seed, 4); im.alpha_composite(ball((8, 8), r, [c[3], c[4], c[5], c[5]], swirl=0), (max(0, min(w - 8, round(x - 4))), max(0, min(h - 8, round(y0 - 4 + (2 * soft(k * 2.3 + 5, 4 * t, seed + 1, 4) - 1) * 2.4)))))
        p = im.load(); [put(p, (w, h), w / 2 + (k - 1.5) * 5, 5 - 5 * math.sin(math.pi * ((t + k * .27) % 1)), c[4]) for k in range(4)]
        cells.append(im)
    return cells, 1, 12, True, False


def drops():
    """What stays behind something that flies."""
    c = ramp(WATER); return [ball((9, 9), r, c, swirl=.4) for r in (3.4, 2.7, 2.0, 1.4)], 1, 12, False, False


def comet(colours=WATER, frames=6):
    """A surge: round head at the front, strands and drops behind it."""
    c = ramp(colours); cells = []; w, h = 40, 26
    for i in range(frames):
        im = Image.new("RGBA", (w, h)); p = im.load(); t = i / frames
        for y in range(h):
            for x in range(w):
                back = (37 - x) / 35; off = (y + .5 - h / 2) + 1.6 * math.sin(back * 5 + t * TAU) * back
                if not 0 <= back <= 1: continue
                half = 8.6 * ((1 - back) / .78) ** .9 if back > .22 else 8.6 * math.sqrt(max(0, 1 - ((.22 - back) / .225) ** 2)); n = soft(off / 2.2 + 20, x / 7 + 4 * t, 3, 4)
                if abs(off) < half * (1.15 - .95 * back * (1 - n) * 1.6): p[x, y] = c[max(1, min(5, int((n * .95 + .22 - .4 * off / max(1, half) * .5 - .12 * back) * 6)))]
        edged(im, c[0]); p = im.load(); [put(p, (w, h), 27 + a, 9 + b, c[5]) for a in range(3) for b in range(2)]
        for k in range(6): age = (t + k / 6) % 1; drop(p, (w, h), 24 - 24 * age, h / 2 + (-1) ** k * (5 + 5 * age) * (.7 + .1 * k), c, 1)
        cells.append(im)
    return cells, 1, 14, True, False


def ring(colours=WATER, seed=6):
    """Drives out to all sides: a point, a ring of water with teeth of spray, drops."""
    rng = random.Random(seed); c = ramp(colours); cells = []; s = 40; teeth_at = [rng.uniform(.8, 1.2) for _ in range(12)]
    for i in range(6):
        im = Image.new("RGBA", (s, s)); p = im.load(); r = (3.5, 7, 11, 14.5, 17, 18.5)[i]; thick = (3.5, 5, 4.6, 3.2, 1.8, 0)[i]
        for y in range(s):
            for x in range(s):
                u, v = x + .5 - s / 2, (y + .5 - s / 2) / .94; a = math.atan2(v, u); k = (a / TAU * 12) % 12; spike = teeth_at[int(k)] * max(0, 1 - abs(k % 1 - .5) * 3.4) * 5 * (i > 0); d = r + spike * .8 - math.hypot(u, v); band = thick + spike
                if thick and 0 <= d <= band and soft(u / 2.6 + 30, v / 2.6 + 30, seed + i) > (0, 0, .08, .22, .5, 1)[i]: q = d / band; p[x, y] = c[2 if q < .25 else 3 if q < .5 else 5 if q < .74 else 4]
        edged(im, c[0]) if thick > 2 else None; p = im.load()
        for k in range(12): a = TAU * (k + .5) / 12; d = r + 2.5 * teeth_at[k]; (drop(p, (s, s), s / 2 + math.cos(a) * d - 1, s / 2 + math.sin(a) * d * .94 - 1, c, 2 if i < 5 else 1) if i > 2 else None)
        cells.append(im)
    return cells, 1, 20, False, False


def steam(colours=STEAM, seed=3, speed=13, big=1.0):
    """Puffs that swell, rise and tear."""
    rng = random.Random(seed); c = ramp(colours); s = round(34 * big); puffs = sorted([(rng.uniform(-8, 8), rng.uniform(-4, 9), rng.uniform(4.2, 6.6), rng.uniform(0, .25)) for _ in range(9)], key=lambda q: q[1]); cells = []; mean = sum(q[0] for q in puffs) / 9; low = sum(q[1] for q in puffs) / 9; puffs = [((x - mean) * big, (y - low + 2) * big, r * big, late) for x, y, r, late in puffs]
    for i in range(6):
        im = Image.new("RGBA", (s, s)); t = i / 5
        for x, y, r, late in puffs:
            age = (t - late) / (1 - late)
            if age < 0: continue
            large = r * (.55 + .75 * age) * (1 - max(0, age - .55) * 1.5); x, y = x * (.5 + .75 * age), y * (.6 + .3 * age) - (9 * age - 3) * s / 34
            if large > 1: im.alpha_composite(ball((s, s), large, [c[1], c[2], c[3], c[4], c[5]], swirl=.5, seed=int(r * 9), at=(x, y)))
        p = im.load()
        if i > 2:
            for y in range(s):
                for x in range(s):
                    if soft(x / 2.4 + 40, y / 2.4 + i * .5, seed) < .16 * (i - 2): p[x, y] = (0, 0, 0, 0)
        cells.append(tidy(im))
    return cells, 1, speed, False, False


def blade(colours=WATER, directions=16, s=38):
    """Aqua Cutter: a sickle of water, sharp in front, spray behind, for every direction."""
    c = ramp(colours); cells = []
    for k in range(directions):
        a = TAU * k / directions; ca, sa = math.cos(a), math.sin(a); im = Image.new("RGBA", (s, s)); p = im.load()
        for y in range(s):
            for x in range(s):
                u, v = x + .5 - s / 2, y + .5 - s / 2; f, side = u * ca + v * sa, -u * sa + v * ca; front = 12.5 - side * side / 15.5; thick = 9.5 * (1 - (side / 17) ** 2)
                if abs(side) < 17 and front - thick * (.62 + .5 * soft(side / 2.2 + 30, f / 5 + 9, 4)) < f < front: q = (front - f) / max(1, thick); p[x, y] = c[5 if q < .2 else 4 if q < .36 else 3 if q < .58 else 2 if q < .85 else 1]
        cells.append(edged(im, c[0]))
    return cells, directions, 12, False, False


def needle(directions=16, s=38):
    """Snipe Shot: a pointed drop that turns around itself, for every direction."""
    c = ramp(WATER); cells = []
    for k in range(directions):
        a = TAU * k / directions; ca, sa = math.cos(a), math.sin(a); im = Image.new("RGBA", (s, s)); p = im.load()
        for y in range(s):
            for x in range(s):
                u, v = x + .5 - s / 2, y + .5 - s / 2; f, side = u * ca + v * sa, -u * sa + v * ca; q = (f + 16) / 33
                if not 0 < q < 1: continue
                half = 6.4 * (min(1, q / .24) ** .5 if q < .24 else (1 - (q - .24) / .76) ** .85); w = side / max(.6, half)
                if abs(w) > 1: continue
                turn = math.sin(q * 15 + math.asin(w) * 1.5); p[x, y] = c[5 if turn > .72 else 4 if turn > .2 else 3 if w < .15 else 2 if turn > -.7 else 1]
        cells.append(edged(im, c[0]))
    return cells, directions, 12, False, False


def tail(colours=WATER):
    """Aqua Tail: a broad tail of water that swings up from the ground."""
    ways = [[(8, 50), (22, 54), (36, 50), (50, 40)], [(9, 53), (26, 50), (42, 38), (46, 20)], [(12, 54), (32, 46), (40, 28), (28, 11)], [(14, 54), (32, 42), (30, 20), (12, 12)]]; c = ramp(colours); cells = []
    for i, points in enumerate(ways):
        way = smooth(points, 26); im = Image.new("RGBA", (64, 64)); p = im.load(); n = len(way)
        for y in range(64):
            for x in range(64):
                d, k = min(((x + .5 - a) ** 2 + (y + .5 - b) ** 2, k) for k, (a, b) in enumerate(way)); q = k / (n - 1); half = 1.4 + 8.4 * q ** 1.1 * (1 if q < .86 else math.sqrt(max(0, 1 - ((q - .86) / .16) ** 2)) * .9 + .1); d = math.sqrt(d)
                if d > half: continue
                a, b = way[k]; e, f = way[min(n - 1, k + 1)]; g, h = way[max(0, k - 1)]; side = math.copysign(d, (e - g) * (y + .5 - b) - (f - h) * (x + .5 - a)) / half; strand = soft(side * 2.6 + 20, q * 3 - i * .6 + 10, 5)
                if q < .5 and strand < .42 - q * .7: continue
                p[x, y] = c[max(1, min(5, int((strand * 1.05 - .06 - .3 * side + .25 * max(0, q - .7)) * 6)))]
        edged(im, c[0]); p = im.load(); rng = random.Random(i); a, b = way[-1]; [drop(p, (64, 64), a + rng.uniform(-10, 10), b + rng.uniform(-9, 9), c, rng.choice((1, 2))) for _ in range(9)]; cells.append(im)
    return cells, 1, 14, False, False


def jets(colours, frames=4, s=40, points=8):
    """Liquidation: a star of jets that pulses and turns."""
    c = ramp(colours); cells = []
    for i in range(frames):
        im = Image.new("RGBA", (s, s)); p = im.load(); t = i / frames
        for y in range(s):
            for x in range(s):
                u, v = x + .5 - s / 2, y + .5 - s / 2; a = math.atan2(v, u) - TAU / points * t; k = (a / TAU * points) % 1; edge = 8.5 + 10 * max(0, 1 - abs(k - .5) * 2.5) ** 1.3 * (.86 + .14 * math.sin(TAU * t + int(a / TAU * points) * 2)); q = math.hypot(u, v) / edge
                if q < 1: p[x, y] = c[max(1, min(5, int((1.12 - q * .85 + .5 * (soft(k * 3 + 9, math.hypot(u, v) / 4 - 4 * t + 40, 4, 4) - .5)) * 5.6)))]
        cells.append(edged(im, c[0]))
    return cells, 1, 12, True, False


def star(frames=4, s=38):
    """Water Shuriken: four curved blades of water that turn."""
    c = ramp(WATER); cells = []
    for i in range(frames):
        im = Image.new("RGBA", (s, s)); p = im.load()
        for y in range(s):
            for x in range(s):
                u, v = x + .5 - s / 2, y + .5 - s / 2; d = math.hypot(u, v); a = (math.atan2(v, u) - math.pi / 2 * i / frames + d * .028) % (math.pi / 2) / (math.pi / 2) - .5; half = .5 * max(0, 1 - d / 18.4) ** .8 + 1.3 / max(d, 2)
                if d > 18 or abs(a) > half * .62 + (.5 if d < 4.5 else 0): continue
                p[x, y] = c[1] if d < 1.8 else c[2] if d < 3.4 else c[5 if a < -half * .22 else 4 if a < half * .1 else 3 if a < half * .34 else 2]
        cells.append(edged(im, c[0]))
    return cells, 1, 18, True, False


def pulse(frames=4, colours=WATER):
    """Water Pulse: a standing ring that flies, thick in front, with ripples."""
    c = ramp(colours); cells = []
    for i in range(frames):
        im = Image.new("RGBA", (22, 40)); p = im.load(); t = i / frames
        for y in range(40):
            for x in range(22):
                u, v = (x + .5 - 11) / 9.5, (y + .5 - 20) / 18.5; q = math.hypot(u, v); a = math.atan2(v, u); thick = .3 + .13 * math.cos(a) + .05 * math.sin(a * 3 + TAU * t)
                if 1 - thick < q < 1: k = (1 - q) / thick; p[x, y] = c[5 if .3 < k < .55 and math.sin(a * 2 + TAU * t) > -.3 else 4 if k < .6 else 3 if k < .8 else 2]
        edged(im, c[1]); p = im.load()
        for k in range(60): a = TAU * k / 60; q = .5 + .07 * math.sin(TAU * t); (put(p, (22, 40), 11 + math.cos(a) * 9.5 * q, 20 + math.sin(a) * 18.5 * q, c[4] if k % 20 < 13 else c[2]) if k % 15 < 12 else None)
        cells.append(im)
    return cells, 1, 12, True, False


def spray(im, colours=WATER, i=0):
    """Water that breaks around something solid: a crown of spray behind it, drops in front."""
    w, h = max(im.width, 46), im.height + 6; back = Image.new("RGBA", (w, h)); crown = splash(colours, 7)[0][1 + i % 2]; back.alpha_composite(crown, ((w - crown.width) // 2, h - crown.height + 2)); back.alpha_composite(im, ((w - im.width) // 2, 0))
    front = splash(colours, 9, big=.8)[0][3]; low = Image.new("RGBA", (w, h)); low.alpha_composite(front.crop((0, front.height // 2 + 6, front.width, front.height)), ((w - front.width) // 2 + 1, h - front.height // 2 + 5)); back.alpha_composite(low); p = back.load(); rng = random.Random(3 + i)
    for _ in range(9): a = rng.uniform(-math.pi, 0); d = w * rng.uniform(.4, .5); drop(p, (w, h), w / 2 + math.cos(a) * d - 1, h * .56 + math.sin(a) * d, ramp(colours), rng.choice((1, 2)))
    return back


def wet(im, colours=WATER, frames=4): return [spray(im, colours, i) for i in range(frames)], 1, 9, True, False


def pincer():
    """Crabhammer: the claw of a crab."""
    c = ramp("4c0810 8c1418 cc2c24 f05838 ff9468 ffe0c0"); d = Drawing(38, 40)
    d.ribbon([(16, 36), (17.5, 31), (18, 27)], (6, 5, 8), c[1]); d.poly([(9, 26), (12, 20), (22, 18), (29, 21), (29, 28), (22, 31.5), (13, 31)], c[2])
    d.poly([(9, 25), (7, 16), (9.4, 8.6), (16, 4), (14.6, 9.6), (15.4, 11.6), (14, 13.4), (15.4, 15.6), (17, 20.6)], c[2]); d.poly([(20.4, 20), (21.6, 14), (20.6, 11.8), (22.4, 10.6), (22, 7.4), (28.6, 11.6), (31, 17), (29.4, 24)], c[2])
    d.poly([(10, 23), (8.6, 16), (10.4, 10), (13.4, 7), (12, 13), (13, 18.6), (14, 21)], c[3]); d.poly([(24.4, 19), (25, 13), (28, 14.6), (28.8, 18), (27.6, 22)], c[3]); d.oval(18, 24, 6.6, 3.8, c[3]); d.oval(16, 22.6, 3.4, 1.7, c[4]); d.path([(10, 19), (9.8, 15), (11, 11.6)], 1.2, c[5]); [d.oval(x, y, .9, .9, c[1]) for x, y in ((22, 26.6), (25.4, 24.6), (13.6, 27.4))]
    return d.done(c[0])


def jaws(colours="1c1c58 3c40a0 6c78d8 a0b0f8 d4e0ff ffffff", gaps=(12, 6, 0, 0), speed=12, loops=False):
    """Clamp: two halves of a shell that snap shut."""
    c = ramp(colours); cells = []
    for gap in gaps:
        im = Image.new("RGBA", (40, 46))
        for up in (True, False):
            d = Drawing(40, 46); sign = -1 if up else 1; y0 = 23 + sign * gap; d.poly([(3, y0)] + [(20 - 17 * math.cos(math.pi * k / 14), y0 + sign * (12.5 * math.sin(math.pi * k / 14) + .8 * (k % 2))) for k in range(15)] + [(37, y0)], c[2])
            for k in range(-3, 4): d.ribbon([(20 + k * 5.0, y0 + sign), (20 + k * 3.6, y0 + sign * (7.5 - abs(k) * .8)), (20 + k * 1.3, y0 + sign * 11.6)], (3.4, 2.6, 1), c[3] if k % 2 else c[4])
            d.poly([(3, y0), (37, y0), (35, y0 + sign * 2.4), (5, y0 + sign * 2.4)], c[1]); [d.poly([(4.5 + k * 4.5, y0), (8.5 + k * 4.5, y0), (6.5 + k * 4.5, y0 - sign * 3.6)], c[5]) for k in range(7) if gap]
            im.alpha_composite(d.done(c[0]))
        cells.append(im)
    p = cells[2].load(); w = c if loops else ramp(WATER); [drop(p, (40, 46), 20 + sx * (17 + k), 23 + dy, w, 2) for sx in (-1, 1) for k, dy in ((0, -4), (1, 2), (-1, 6))]
    return cells, 1, speed, loops, False


def lights():
    """Origin Pulse: small balls of light, each in another blue."""
    return [ball((11, 11), 4.7, ["0c2470", "1650c0", "2888ec", "58c0fc", "a8e8ff", "f8ffff"][k:k + 1] and ramp(("0c1c60 1840b0 2c74e4 60b0ff b0e0ff ffffff", "143080 2060d0 40a0f8 80d0ff c8f0ff ffffff", "10406c 1c80b0 34b8dc 78e4f4 c4fcff ffffff", "241c80 4040c8 6c74f4 a0acff d4dcff ffffff")[k]), swirl=.3) for k in range(4)], 1, 14, False, True


def aria():
    b = bubble(8.5)[0][0]; tones = notes("0c2470 2470dc 58c0fc e0f8ff")[0]; w, h = 22, 22; cells = []
    for im in (b, *tones): cell = Image.new("RGBA", (w, h)); cell.alpha_composite(im, ((w - im.width) // 2, (h - im.height) // 2)); cells.append(cell)
    return cells, 1, 12, False, True


WET = "0c2470 1c5cc4 3490ec 64c0fc a8e8ff f0ffff"
GOLD = "5c3808 a06c18 d8a434 f4cc5c ffeca0 fffce0"


def pictures():
    crown, low = splash(), splash(big=.62); pillar, small = column(), flowing(7.2)
    return {
        ("water", "fly"): small, ("triple_dive", "jump"): small, ("water", "hit"): low, ("water", "burst"): crown, ("water", "wave"): splash(big=.76), ("dive", "burst"): crown, ("dive", "wave"): low,
        ("water", "area"): pillar, ("water", "fall"): pillar, ("water_spout", "burst"): pillar, ("waterfall", "fan"): pillar, ("water", "trail"): drops(), ("water", "fan"): comet(), ("flip_turn", "fan"): comet(),
        ("water", "orbit"): flowing(8), ("water", "stream"): flowing(8), ("water", "lie"): flowing(8), ("water", "mark"): sweep(WATER, 5), ("water", "jump"): ring(),
        ("bubble", "fly"): bubble(), ("bubble_beam", "stream"): bubble(), ("clamp", "mark"): jaws(), ("aqua_cutter", "fly"): blade(), ("aqua_step", "mark"): wet(sole(WET)), ("aqua_tail", "mark"): tail(),
        ("brine", "fly"): flowing(8, SALT), ("chilling_water", "fly"): flowing(7.2, PALE), ("chilling_water", "hit"): splash(PALE, big=.62), ("crabhammer", "mark"): wet(pincer()), ("hydro_cannon", "fly"): flowing(12.5, swirl=1.2), ("wave_crash", "fan"): flowing(12.5, swirl=1.2),
        ("hydro_steam", "stream"): steam("3870b8 58a0e0 88c8f8 b4e4ff dcf6ff ffffff"), ("jet_punch", "fan"): wet(hand(WET)), ("liquidation", "fan"): jets("1c1470 3c34c0 5c74f0 78b8ff b8e8ff ffffff"), ("muddy_water", "wave"): splash(MUD, big=.62), ("muddy_water", "hit"): splash(MUD, big=.62),
        ("octazooka", "fly"): flowing(8.4, "040208 100a1c 201434 382858 7864a4 f0e8ff", swirl=.8), ("octazooka", "hit"): splash(INK, big=.68), ("origin_pulse", "fall"): lights(), ("razor_shell", "mark"): wet(clam(GOLD, ramp(WATER)[4])),
        ("scald", "trail"): steam(big=.42), ("steam_eruption", "burst"): steam(), ("steam_eruption", "wave"): steam(), ("snipe_shot", "fly"): needle(), ("sparkling_aria", "wave"): aria(), ("water_pulse", "stream"): pulse(), ("water_shuriken", "fan"): star(),
    }


def icons():
    wet_one = lambda im, colours=WATER: spray(im, colours); three = Image.new("RGBA", (40, 38)); [three.alpha_composite(bubble(r)[0][0], at) for r, at in ((10, (0, 10)), (7, (21, 0)), (5.4, (23, 19)))]; two = Image.new("RGBA", (40, 34)); two.alpha_composite(bubble(10)[0][0], (0, 9)); two.alpha_composite(notes("0c2470 2470dc 58c0fc e0f8ff")[0][2], (20, 2))
    pulses = Image.new("RGBA", (40, 40)); [pulses.alpha_composite(pulse()[0][0].resize((22 - 5 * k, 40 - 10 * k), 0), (17 - 9 * k, 5 * k)) for k in (2, 1, 0)]; clouds = steam()[0][2]; hot = over(ball((34, 34), 11, WATER, at=(0, 5)), steam()[0][1])
    spring = Image.new("RGBA", (46, 46)); spring.alpha_composite(splash()[0][2], (1, 8)); spring.alpha_composite(column(w=20, h=34)[0][0], (13, 0)); dots = Image.new("RGBA", (34, 34)); [dots.alpha_composite(im, at) for im, at in zip(lights()[0], ((12, 0), (0, 10), (22, 13), (10, 22)))]
    dive = Image.new("RGBA", (30, 30)); [dive.alpha_composite(ball((16, 16), r, WATER), at) for r, at in ((7, (0, 12)), (5.4, (11, 2)), (4, (15, 14)))]; bite = Image.new("RGBA", (40, 44)); bite.alpha_composite(teeth("0c2470 80b8e8 e4f6ff ffffff"), (0, -8)); [bite.alpha_composite(ball((12, 12), 4.8, WATER, k), (k * 7, 8 + k % 2)) for k in range(5)]
    return {
        "bubble": bubble(12)[0][0], "bubble_beam": three, "sparkling_aria": two, "clamp": jaws()[0][1], "aqua_cutter": blade()[0][12], "aqua_step": wet_one(sole(WET)), "aqua_tail": tail()[0][1], "brine": ball((30, 30), 12, SALT), "chilling_water": ball((30, 30), 12, PALE),
        "crabhammer": wet_one(pincer()), "dive": splash()[0][2], "fishious_rend": bite, "flip_turn": comet()[0][0], "hydro_cannon": ball((36, 36), 15, WATER, swirl=1.2), "wave_crash": sweep(WATER, 5)[0][1], "hydro_steam": steam("3870b8 58a0e0 88c8f8 b4e4ff dcf6ff ffffff")[0][2], "jet_punch": wet_one(hand(WET)),
        "liquidation": jets("1c1470 3c34c0 5c74f0 78b8ff b8e8ff ffffff")[0][0], "muddy_water": splash(MUD)[0][2], "octazooka": ball((30, 30), 12, "040208 100a1c 201434 382858 7864a4 f0e8ff", swirl=.8), "origin_pulse": dots, "razor_shell": wet_one(clam(GOLD, ramp(WATER)[4])), "scald": hot, "snipe_shot": needle()[0][13],
        "steam_eruption": clouds, "triple_dive": dive, "water_pulse": pulses, "water_shuriken": star()[0][0], "water_spout": spring, "waterfall": column(w=26, h=46)[0][0],
    }
