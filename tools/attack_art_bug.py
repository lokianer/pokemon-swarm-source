"""Part of attack_art.py: bugs. Stingers, webs, bees, pollen, pincers and noise."""
import math, random
from PIL import Image
from attack_art import TAU, ball, edged, over, ramp, soft
from attack_art_electric import sparks
from attack_art_fire import sweep, teeth
from attack_art_shapes import aura, bang, between, cross, cut, dart, drill, framed, gust, heap, loop, one, orbs, painted, paw, sound, spiked, thrust, turned
from attack_art_water import put
from fusion_art import Drawing

LIME = "344404 6c8c0c a8cc20 d8f04c f4ffa0 ffffe8"
STING = "0c4030 1c7c50 3cc070 80ec98 c8ffc8 ffffff"
SILK = "7c80a0 b0b4cc d8dcec f0f2fa ffffff ffffff"
SILVER = "4c5484 8c98c4 bcc8e8 e0e8fa f8faff ffffff"
POLLEN = "7c4004 cc8010 fcbc2c ffe060 fff8b4 ffffff"
BLOOD = "5c0418 a81428 e84048 ff8c84 ffd0c4 fff4f0"


def stinger(s=26):
    """A barbed stinger, for every direction."""
    def draw(turn):
        ca, sa = math.cos(turn), math.sin(turn); d = Drawing(s, s); at = lambda f, side: (s / 2 + f * ca - side * sa, s / 2 + f * sa + side * ca); c = ramp(STING); up = -1 if ca >= -.1 else 1
        for side in (-1, 1): d.poly([at(11.5, 0), at(-9.5, side * 6.6), at(-4.4, 0)], c[3 if side == up else 2]); d.poly([at(8, side * .4), at(-6.6, side * 5), at(-4, side * 1.4)], c[4 if side == up else 2])
        d.path([at(10, 0), at(-3.6, 0)], 1, c[5]); return d.done(c[0])
    return draw


def web(s=62, rays=11, rings=6, frames=4, ragged=.1, seed=5):
    """Sticky threads with drops of dew that glisten in turn."""
    c = ramp(SILK); rng = random.Random(seed); m = s / 2; ways = [(TAU * (k + rng.uniform(-ragged, ragged)) / rays, rng.uniform(1 - ragged, 1)) for k in range(rays)]; at = lambda k, r: (m + math.cos(ways[k % rays][0]) * (m - 1.5) * r * ways[k % rays][1], m + math.sin(ways[k % rays][0]) * (m - 1.5) * r * ways[k % rays][1] * .93); base = Image.new("RGBA", (s, s)); p = base.load()
    def thread(a, b, sag, tone):
        for k in range(41): t = k / 40; q = 1 - sag * math.sin(math.pi * t); put(p, (s, s), m + (a[0] + (b[0] - a[0]) * t - m) * q, m + (a[1] + (b[1] - a[1]) * t - m) * q, tone)
    for r in range(rings): [thread(at(k, ((r + 1) / (rings + .15)) ** .9), at(k + 1, ((r + 1) / (rings + .15)) ** .9), .1, c[3] if (r + k) % 3 else c[2]) for k in range(rays)]
    for k in range(rays): thread((m, m), at(k, 1), 0, c[4])
    shadow = Image.new("RGBA", (s, s)); q = shadow.load()
    for y in range(1, s):
        for x in range(s):
            if p[x, y - 1][3] and not p[x, y][3]: q[x, y] = c[0][:3] + (170,)
    base = over(shadow, base); cells = []
    for i in range(frames):
        im = base.copy(); p2 = im.load()
        for k in range(rays):
            for r in range(rings):
                if (k * 5 + r * 3) % (frames * 2) == i * 2: x, y = at(k, ((r + 1) / (rings + .15)) ** .9); [put(p2, (s, s), x + a, y + b, c[5]) for a, b in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1))]
        cells.append(im)
    return loop(cells, 6)


def bee(up, s=24):
    """A bee, seen from the side, its wings beat."""
    c = ramp("281804 94540c f0a41c ffd84c fff4a8 ffffff"); wing = ramp("5c7ca8 a4c8e8 d8f0ff f4fcff"); d = Drawing(s, s)
    d.oval(12.6, 14.4, 6.6, 4.7, c[2]); d.oval(12, 13.2, 5.4, 3, c[3]); d.oval(11, 12.4, 2.6, 1.2, c[4])
    for x in (10.6, 14.2, 17.2): d.ribbon([(x, 9.9 + abs(x - 12.6) * .16), (x + .9, 14.4), (x, 18.8 - abs(x - 12.6) * .16)], (1.7, 1.9, 1.7), c[0])
    d.oval(6, 13.6, 3.5, 3.5, c[2]); d.oval(5.4, 12.6, 2, 1.8, c[3]); d.oval(4.6, 13.8, 1.1, 1.4, c[0]); d.poly([(18.6, 13.4), (22.8, 14.8), (18.6, 16)], c[0]); d.path([(5, 10.4), (3.4, 7.6)], .8, c[0]); d.path([(6.8, 10), (6.4, 7)], .8, c[0]); body = d.done(c[0]); w = Drawing(s, s)
    for x, tilt in ((14, .5), (10.6, -.2)): w.ribbon([(11.6, 10.4), (x + tilt * 4, 6 if up else 9.4), (x + tilt * 7 + 1, 3.6 if up else 10.8)], (2, 5, 4), wing[2]); w.ribbon([(11.6, 10), (x + tilt * 4 - .6, 5.4 if up else 8.8), (x + tilt * 7, 3.2 if up else 10.2)], (.8, 2.4, 1.6), wing[3])
    return over(body, w.done(wing[0]))


def bees(): return loop([bee(True), bee(False)], 20)


def pollen(r=7.4):
    """A fluffy ball of pollen."""
    s = round(2 * r + 6); im = ball((s, s), r, POLLEN, swirl=.3); p = im.load(); c = ramp(POLLEN)
    for y in range(s):
        for x in range(s):
            u, v = (x + .5 - s / 2) / r, (y + .5 - s / 2) / r
            if u * u + v * v < .8 and (x + y) % 2 == 0 and (x - y) % 4 == 0: p[x, y] = c[max(1, min(5, c.index(p[x, y]) + 1)) if p[x, y] in c else 4]; put(p, (s, s), x, y + 1, c[max(1, c.index(p[x, y]) - 2)])
    for k in range(12): a = TAU * k / 12; put(p, (s, s), s / 2 + math.cos(a) * (r + .9), s / 2 + math.sin(a) * (r + .9), c[3 if k % 2 else 2])
    return im


def roller(frames=4, w=40, h=38):
    """Steamroller: a thorny roll that turns."""
    c = ramp(LIME); cells = []
    for i in range(frames):
        d = Drawing(w, h); top, low = 7, 31
        for k in range(5): d.poly([(6 + k * 6.2, 8), (9.4 + k * 6.2, 8), (7.7 + k * 6.2 + (i % 2) * .6, 2.6)], c[3]); d.poly([(6 + k * 6.2, 30), (9.4 + k * 6.2, 30), (7.7 + k * 6.2, 35.4)], c[1])
        for y in range(top, low + 1): q = (y - top) / (low - top); d.poly([(4, y), (33, y), (33, y + 1.1), (4, y + 1.1)], c[1 if q > .84 or q < .03 else 2 if q > .56 else 4 if .14 < q < .3 else 3])
        d.oval(33, 19, 3.8, 12, c[1]); d.oval(33.4, 19, 2.6, 9.6, c[2]); d.oval(33.8, 19, 1.4, 4, c[0]); d.oval(4.4, 19, 2.2, 11.8, c[2])
        for row in range(-1, 4):
            q = (row + i / frames) / 3
            if not 0 <= q <= 1: continue
            y = 19 - 11.4 * math.cos(math.pi * q); flat = max(.5, 2.4 * math.sin(math.pi * q))
            for k in range(4): x = 8.6 + k * 6.4 + (row % 2) * 3; (d.oval(x, y, 2.4, flat, c[1]), d.oval(x - .5, y - .5, 1.5, flat * .6, c[4]), d.oval(x - .7, y - .7, .6, .5, c[5])) if x < 30 else None
        cells.append(d.done(c[0]))
    return loop(cells, 12)


def bite(colours):
    """Jaws of an insect snap shut."""
    upper = teeth(colours); upper = upper.crop(upper.getbbox()); lower = upper.transpose(Image.Transpose.FLIP_TOP_BOTTOM); s = 44; cells = []
    for gap in (6, 1, -5, -4): im = Image.new("RGBA", (s, s)); im.alpha_composite(upper, ((s - upper.width) // 2, max(0, s // 2 - upper.height - gap))); im.alpha_composite(lower, ((s - lower.width) // 2, min(s - lower.height, s // 2 + gap))); cells.append(im)
    return cells, 1, 14, False, False


def horn(s=44):
    """Megahorn: the horn of a beetle, a shaft that forks into two hooks. It points to the upper right."""
    c = ramp(LIME); d = Drawing(s, s); shaft = [(6, 38), (14, 33), (21, 26), (25, 19)]; hooks = ([(24, 21), (27, 14), (28, 8), (26, 1)], [(23, 21), (31, 17), (37, 16), (43, 19)], [(18, 30), (22, 31), (26, 31), (30, 34)])
    for way in hooks: d.ribbon(way, (8, 6, 4, .6), c[2])
    d.ribbon(shaft, (14, 11, 9, 8), c[2]); d.ribbon([(x + 1.6, y + 1.6) for x, y in shaft], (8, 6, 4, 2), c[1])
    for way in hooks: d.ribbon([(x - .6, y - .8) for x, y in way], (4, 3, 1.8, .4), c[3])
    d.ribbon([(x - 1.2, y - 1.2) for x, y in shaft], (7, 5, 4, 3.6), c[3]); d.ribbon([(x - 2, y - 2) for x, y in shaft[:3]], (1.8, 1.6, 1), c[5]); d.path([(26, 14), (27, 9)], 1, c[5])
    for x, y, r in ((9.5, 36, 4.4), (14, 32.6, 3.8)): d.path([(x - r, y - r), (x + r, y + r)], 1, c[1])
    return d.done(c[0])


def smack(s=40, frames=5):
    """Skitter Smack: a long feeler sweeps around, its joints come apart."""
    c = ramp(LIME); cells = []
    for i in range(frames):
        im = Image.new("RGBA", (s, s)); start = (-1.2, -1.9, -2.6, -3.4, -4.1)[i]; long = (.9, 1.6, 2.4, 2.7, 1.9)[i]; n = (3, 5, 7, 8, 6)[i]
        for k in range(n):
            q = k / max(1, n - 1); a = start + long * (1 - q); r = (1.4 + 3.2 * q) * (1, 1, 1, .85, .6)[i]
            x, y = math.cos(a) * 14.5, math.sin(a) * 14.5; im.alpha_composite(ball((s, s), r, LIME, swirl=.2, at=(x, y)))
        cells.append(im)
    return cells, 1, 20, False, False


def pictures():
    spike, order, puff, net = turned(stinger()), bees(), spiked(LIME), web(); cut_open = thrust(LIME)
    return {
        ("bug", "fly"): spike, ("bug", "fan"): spike, ("bug", "jump"): spike, ("bug", "hit"): bang(LIME, 30), ("bug", "area"): net, ("bug", "trail"): sparks(LIME), ("bug", "orbit"): order, ("bug", "fall"): order, ("bug", "wave"): order, ("attack_order", "fan"): order, ("infestation", "lie"): order, ("bug", "burst"): spiked(LIME, 36), ("struggle_bug", "wave"): puff, ("bug", "stream"): orbs((BLOOD, "0c5418 1c9c30 48e84c a0ff88 dcffc8 ffffff")),
        ("bug", "lie"): web(36, 8, 4, 4, .16, 8), ("bug", "mark"): cut_open, ("fury_cutter", "mark"): cut_open, ("signal_beam", "stream"): orbs(between("3c8c2c 6cc84c a8f07c d0ffac f0ffe0 ffffff", "0c5418 1c8c30 40cc48 88f078 ccffb8 ffffff", 7)), ("steamroller", "fan"): roller(), ("twineedle", "jump"): one(dart(LIME)), ("fell_stinger", "mark"): one(dart(LIME)), ("bug_bite", "mark"): bite("344404 a8c038 f0f8b8 ffffff"), ("bug_buzz", "wave"): sound(LIME),
        ("first_impression", "fan"): one(cross(LIME)), ("x_scissor", "mark"): one(cross(LIME)), ("leech_life", "mark"): bite("5c0418 e8686c ffd8d0 ffffff"), ("megahorn", "fan"): one(horn()), ("pollen_puff", "fly"): one(pollen()), ("pollen_puff", "hit"): spiked(POLLEN, 32, seed=9), ("silver_wind", "fan"): one(gust(SILVER)(0)), ("skitter_smack", "mark"): smack(), ("u_turn", "fan"): one(gust(LIME)(0)),
    }


def icons():
    swarm = heap((46, 44), (bee(True), 0, 12), (bee(False), 20, 0), (bee(True), 20, 20)); needles = heap((46, 34), (dart(LIME, 34, 16), 0, 0), (dart(LIME, 34, 16), 12, 17))
    return {
        "signal_beam": ball((34, 34), 13, "0c5418 1c8c30 40cc48 88f078 ccffb8 ffffff", swirl=1.2), "steamroller": roller()[0][0], "twineedle": needles, "fell_stinger": dart(LIME, 44, 22), "attack_order": swarm, "infestation": heap((40, 40), (web(40, 8, 4, 4, .16, 8)[0][0], 0, 0), (bee(True), 8, 8)), "bug_bite": bite("344404 a8c038 f0f8b8 ffffff")[0][0], "bug_buzz": sound(LIME, 44, 34)[0][2], "first_impression": cross(LIME, 46, 32), "x_scissor": cross(LIME, 46, 32), "fury_cutter": thrust(LIME, 42)[0][2],
        "leech_life": bite("5c0418 e8686c ffd8d0 ffffff")[0][0], "megahorn": horn(), "pollen_puff": pollen(13), "pounce": paw(LIME, True), "silver_wind": gust(SILVER, 46, 20, 11)(0), "skitter_smack": smack()[0][2], "struggle_bug": spiked(LIME, 42)[0][1], "u_turn": gust(LIME, 46, 20, 11)(0),
    }
