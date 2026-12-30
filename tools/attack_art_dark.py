"""Part of attack_art.py: darkness. Black balls with a violet rim, rings, clean cuts, smoke, hands and fists that come out of the shadow."""
import math
from PIL import Image
from attack_art import TAU, ball, edged, over, ramp, soft, tidy
from attack_art_fire import blast, flame, fist, hand, sole, sweep, teeth
from attack_art_forms import beads, blow, chop, claws, cleave, crescent, fanged, hole, noise_line, palm, ring16, sack, slit, swipes, swung, edged_out
from attack_art_shapes import bang, spin
from attack_art_water import put

NIGHT = "10081c 34185c 6430a4 a468e0 dcb0ff fff4ff"
DUSK = "240c30 5c2468 9c4ca0 d48cd0 f8c8f0 ffffff"
BLACK = "06040c 181024 342448 5c3c84 9c70d0 e0c4ff"
BLOOD = "30040c 7c0c20 c82434 f8605c ffa898 fff0e4"
WINE = "3c0828 801848 c83c6c f47c98 ffb8c0 fff4f0"
FIST = "180c2c 3c2064 643c9c 9468cc c8a0f0 f8e8ff"
RED_FIST = "340818 78142c b82c48 e45c70 fc9ca0 fff0e8"


def orb(r=7.3, frames=6):
    """A black ball, violet light runs along its rim."""
    c = ramp(BLACK); s = 2 * round(r) + 7; cells = []
    for i in range(frames):
        im = Image.new("RGBA", (s, s)); p = im.load(); t = TAU * i / frames
        for y in range(s):
            for x in range(s):
                u, v = (x + .5 - s / 2) / r, (y + .5 - s / 2) / r; d = math.hypot(u, v); a = math.atan2(v, u)
                if d < 1: g = d ** 3 * (.62 + .38 * math.cos(a - t)) + .22 * (soft(u * 2 + 9, v * 2 + 9 + 4 * i / frames, 4, 4) - .5); p[x, y] = c[max(0, min(5, int(g * 6 + .2)))]
        im = edged_out(edged_out(im, c[3]), c[1]); p = im.load(); [put(p, im.size, s / 2 - r * .42 + a, s / 2 - r * .46 + b, c[5]) for a, b in ((0, 0), (1, 0), (0, 1))]; cells.append(im)
    return cells, 1, 12, True, False


def opening(colours, size=40, speed=13):
    """A disc of night that opens to a ring and frays."""
    c = ramp(colours); cells = []; m = size / 2
    for i in range(6):
        im = Image.new("RGBA", (size, size)); p = im.load(); r = (.5, .86, .96, 1, 1, 1)[i] * (m - 1); hollow = (0, 0, .42, .66, .8, .9)[i]
        for y in range(size):
            for x in range(size):
                u, v = x + .5 - m, y + .5 - m; d = math.hypot(u, v) / r; a = math.atan2(v, u); n = soft(math.cos(a + d * 1.5) * d * 5 + 20, math.sin(a + d * 1.5) * d * 5 + 20 - i * .4, 6)
                if d > 1 - .12 * n or d < hollow + .16 * (n - .4) or i > 3 and n < .3 + .12 * (i - 4): continue
                q = (d - hollow) / (1 - hollow); p[x, y] = c[4 if q > .88 else 3 if q > .74 else 2 if n > .56 else 1 if n > .34 else 0]
        cells.append(edged_out(tidy(im), c[0]))
    return cells, 1, speed, False, False


def pool(frames=4, w=40, h=20):
    """A shadow on the ground from which small tongues rise."""
    c = ramp(BLACK); cells = []
    for i in range(frames):
        im = Image.new("RGBA", (w, h)); p = im.load(); t = i / frames
        for y in range(h):
            for x in range(w):
                u, v = (x + .5 - w / 2) / (w / 2 - 1), (y + .5 - h * .66) / (h * .3); q = u * u + v * v + .5 * (soft(x / 3.4, y / 2.2 + 4 * t, 5, 4) - .5)
                if q < 1: p[x, y] = c[3 if q > .84 else 2 if q > .66 else 1 if soft(x / 4 + 9, y / 1.6 - 4 * t + 8, 8, 4) > .55 else 0]
        for k in range(5):
            x0 = w / 2 + (k - 2) * 7.2; up = 4 + 6 * soft(k * 1.7, 4 * t, 3, 4)
            for s in range(int(up)): x = x0 + 1.3 * math.sin(s * .7 + t * TAU + k); [put(p, (w, h), x + a, h * .62 - s, c[1 if s < up * .6 else 3]) for a in range(-1 if s < up * .4 else 0, 2 if s < up * .7 else 1)]
        cells.append(edged_out(im, c[0]))
    return cells, 1, 8, True, False


def shadowed(im, colours=NIGHT, frames=6, room=12):
    """Something that comes out of the dark: a thin flickering coat of night that licks upwards."""
    im = im.crop(im.getbbox()); w, h = im.width + room, im.height + room + 3; c = ramp(colours); cells = []; full = Image.new("RGBA", (w, h)); full.alpha_composite(im, (room // 2, room // 2 + 2)); q = full.load(); rim = [(x, y) for y in range(h) for x in range(w) if q[x, y][3] and any(not q[x + a, y + b][3] for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))]
    for i in range(frames):
        back = Image.new("RGBA", (w, h)); p = back.load(); t = i / frames
        for y in range(1, h - 1):
            for x in range(1, w - 1):
                if q[x, y][3]: continue
                far = min((x - a) ** 2 + ((y - b) * (.62 if y < b else 1.25)) ** 2 for a, b in rim) ** .5; n = soft(x / 2.7 + 9, y / 4.2 + 4 * t, 4, 4) * .7 + soft(x / 1.6 + 30, y / 2.4 + 8 * t, 9, 8) * .3; reach = 1.3 + 6.4 * max(0, n - .3)
                if far < reach: p[x, y] = c[3 if far < reach * .34 else 2 if far < reach * .7 else 1]
        back = edged_out(tidy(back), c[0]); back.alpha_composite(full); cells.append(back)
    return cells, 1, 12, True, False


def grip(colours):
    """A fist seen from its side, thumb on top."""
    from fusion_art import Drawing
    c = ramp(colours); d = Drawing(40, 32); d.poly([(3, 13), (9, 7), (20, 7), (26, 12), (26, 24), (20, 28), (9, 27), (3, 23)], c[2]); d.oval(12.4, 15, 7, 5.6, c[3]); d.oval(10.4, 12.6, 3.6, 2.4, c[4]); d.ribbon([(12, 9), (17, 5), (22, 6.4)], (7, 6.4, 5), c[2]); d.ribbon([(12, 8), (17, 4.4), (21.6, 5.8)], (4, 3.6, 2.4), c[3])
    for k, y in enumerate((11, 15.6, 20.2, 24.6)): long = (35, 37, 36.4, 33)[k]; d.ribbon([(21, y), (28, y), (long, y)], (4.6, 4.7, 4), c[2]); d.ribbon([(22, y - .7), (28, y - .8), (long - .6, y - .7)], (2.4, 2.4, 1.6), c[3 if k < 3 else 2]); d.oval(long - .6, y - .8, 1, .8, c[4]); (d.path([(22, y + 2.3), (long, y + 2.3)], .8, c[0]) if k < 3 else None)
    return d.done(c[0])


def comet():
    """False Surrender: a bow of light that drops down and swings back."""
    cells, *rest = swung("280858 6c24b8 b05cf4 dc9cff f8dcff ffffff", 16, 38, turn=.9); return (cells, *rest)


def pictures():
    small, night, cloud = orb(), hole(BLACK), blast(DUSK, 5, 13, 40, "100818 2c1838 503060"); knuckles, red = shadowed(hand(FIST)), shadowed(hand(RED_FIST), WINE)
    return {
        ("dark", "fly"): small, ("dark", "orbit"): small, ("dark", "hit"): bang(DUSK, 30), ("dark", "area"): opening(NIGHT), ("dark", "trail"): ([ball((11, 11), r, NIGHT, k, 4) for k, r in enumerate((4.3, 3.3, 2.3, 1.5))], 1, 11, False, False), ("dark", "fan"): crescent(NIGHT), ("dark", "fall"): night, ("dark", "burst"): cloud, ("dark", "wave"): blast(DUSK, 5, 14, 34, "100818 2c1838 503060"),
        ("dark", "stream"): ring16("28085c 6c1cc8 a848fc d490ff f8dcff ffffff"), ("dark", "lie"): pool(), ("dark", "mark"): slit(BLOOD), ("night_slash", "mark"): slit(BLOOD), ("dark", "jump"): blow(DUSK), ("feint_attack", "mark"): shadowed(palm(DUSK, -.35)), ("punishment", "mark"): swung(DUSK), ("assurance", "mark"): shadowed(palm("4c0c54 a028a8 e858e8 ff98f8 ffd4ff ffffff", .2)),
        ("beat_up", "jump"): knuckles, ("comeuppance", "mark"): knuckles, ("sucker_punch", "fan"): knuckles, ("wicked_blow", "mark"): knuckles, ("brutal_swing", "area"): spin(DUSK), ("ceaseless_edge", "mark"): cleave(DUSK), ("darkest_lariat", "orbit"): red, ("payback", "mark"): red, ("false_surrender", "mark"): comet(), ("fiery_wrath", "fan"): flame(NIGHT, 11, (28, 38), 8),
        ("fling", "fly"): ([sack()], 1, 12, False, False), ("foul_play", "mark"): shadowed(palm(FIST)), ("knock_off", "mark"): swipes(DUSK), ("kowtow_cleave", "mark"): cleave(WINE, seed=5), ("lash_out", "mark"): swung(WINE, turn=-.6), ("night_daze", "wave"): blast(WINE, 8, 14, 34, "240818 481830 6c3048"), ("power_trip", "mark"): shadowed(sole(FIST)),
        ("ruination", "fall"): beads(NIGHT), ("snarl", "wave"): noise_line(WINE, (34, 26)), ("thief", "mark"): shadowed(palm("1c0c6c 4424c0 7850f4 a88cff dcccff ffffff", .15)), ("throat_chop", "mark"): shadowed(grip("08080c 1c1c28 343448 585878 9898c0 f0f0ff"), WINE), ("wicked_blow", "hit"): blast(BLOOD, 4, 15, 32, "1c0408 380c14 5c1c24"),
    }


def icons():
    bite = lambda colours, glow: over(fanged(colours, (6,))[0][0]); cloud = lambda colours, seed: blast(colours, seed, 13, 44, "100818 2c1838 503060")[0][2]; knuckles, red = shadowed(hand(FIST))[0][0], shadowed(hand(RED_FIST), WINE)[0][0]
    return {
        "feint_attack": shadowed(palm(DUSK, -.35))[0][0], "punishment": swung(DUSK)[0][1], "assurance": shadowed(palm("4c0c54 a028a8 e858e8 ff98f8 ffd4ff ffffff", .2))[0][0], "beat_up": over(blow(NIGHT, s=50)[0][2], centred(hand(FIST), 50)), "comeuppance": knuckles, "sucker_punch": knuckles, "wicked_blow": over(blow(BLOOD, s=50)[0][2], centred(hand(FIST), 50)), "bite": bite("241c30 6c6484 b0a8c4 f0ecfc ffffff ffffff", None), "brutal_swing": spin(DUSK, w=48, h=30)[0][0],
        "ceaseless_edge": cleave(DUSK)[0][2], "crunch": bite("30040c 98202c e07060 ffe4c8 fff8ec ffffff", None), "jaw_lock": bite("20083c 5c2c9c a878e0 ecd8ff fcf4ff ffffff", None), "darkest_lariat": red, "payback": red, "false_surrender": comet()[0][1], "fiery_wrath": flame(NIGHT, 3, (38, 50), 11.5)[0][1], "fling": sack(), "foul_play": shadowed(palm(FIST))[0][0], "knock_off": swipes(DUSK)[0][2], "kowtow_cleave": cleave(WINE, seed=5)[0][2],
        "lash_out": swung(WINE, turn=-.6)[0][1], "night_daze": cloud(WINE, 8), "night_slash": slit(BLOOD)[0][2], "power_trip": shadowed(sole(FIST), room=10)[0][0], "ruination": orb(14)[0][0], "snarl": noise_line(WINE, (46, 34))[0][2], "thief": sack("2c3450 6c7ca4 a8b8d8 dce8fc f8fcff ffffff", "a01c2c"), "throat_chop": shadowed(grip("08080c 1c1c28 343448 585878 9898c0 f0f0ff"), WINE)[0][0],
    }


def centred(im, s): im = im.crop(im.getbbox()); out = Image.new("RGBA", (s, s)); out.alpha_composite(im, ((s - im.width) // 2, (s - im.height) // 2)); return out
