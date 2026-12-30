"""Part of attack_art.py: steel. Polished things in which the sky is mirrored, light that runs over them, gears, coins, sparks."""
import math, random
from PIL import Image
from attack_art import TAU, ball, edged, over, ramp, soft
from attack_art_electric import VOLT, around, sparks
from attack_art_fire import blast, embers, hand
from attack_art_forms import anchor, beads, blow, claws, coil, crescent, edged_out, gleam, glint, hammer, horn, palm, puff, star5, swipes
from attack_art_shapes import spin
from attack_art_water import put
from fusion_art import Drawing

STEEL = "1c2034 4c587c 8a98bc c0cce4 eaf0fc ffffff"
IRON = "181820 40424e 727684 a8acb8 dcdfe8 ffffff"
SPARK = "3c4878 7c8cc4 b0c0f0 d8e4ff f4f8ff ffffff"
GOLD = "6c3404 b87008 f0ac14 ffd840 fff49c ffffff"
MIRROR = "0c4478 1c88cc 58c4f8 a4e8ff e0faff ffffff"


def polished(r, colours=STEEL, i=0, frames=1, band=True):
    """A ball of metal: sky above, a dark horizon, ground light below, the horizon turns with it."""
    s = 2 * round(r) + 5; c = ramp(colours); im = Image.new("RGBA", (s, s)); p = im.load(); t = TAU * i / frames
    for y in range(s):
        for x in range(s):
            u, v = (x + .5 - s / 2) / r, (y + .5 - s / 2) / r; q = u * u + v * v
            if q > 1: continue
            z = math.sqrt(1 - q); line = v + .3 * u - .12 * math.sin(3.2 * u + t) - .06; shade = .78 - .5 * max(0, line + 1) * .55 if line < 0 else .16 + .52 * line + .2 * q; shade += .1 * z - (.18 if q > .86 else 0)
            if (u + .36) ** 2 + ((v + .48) * 1.35) ** 2 < .05: shade = 1
            p[x, y] = c[max(1, min(5, int(shade * 6.2)))]
    return edged(im, c[0])


def rolling(r, colours=STEEL, frames=6, speed=12): return [polished(r, colours, i, frames) for i in range(frames)], 1, speed, True, False


def shine(im, colours, frames=6, speed=10, wide=3.4):
    """A streak of light runs over something solid."""
    c = ramp(colours); step = {c[k]: c[min(5, k + 2)] for k in range(1, 6)}; w, h = im.size; cells = []
    for i in range(frames):
        out = im.copy(); p = out.load(); at = -h * .5 + (w + h * 1.0) * i / (frames - 1.6)
        for y in range(h):
            for x in range(w):
                if p[x, y][3] and abs(x + y * .55 - at) < wide: p[x, y] = step.get(p[x, y], p[x, y])
        cells.append(out)
    return cells, 1, speed, True, False


def gear(r=17, teeth=9, frames=4, colours=STEEL, turn=None):
    """A toothed wheel with spokes that turns by one tooth."""
    c = ramp(colours); s = 2 * round(r) + 6; cells = []
    for i in range(frames):
        im = Image.new("RGBA", (s, s)); p = im.load(); t = TAU / teeth * i / frames if turn is None else turn
        for y in range(s):
            for x in range(s):
                u, v = x + .5 - s / 2, y + .5 - s / 2; d = math.hypot(u, v) / r; a = math.atan2(v, u) - t; k = abs((a / TAU * teeth) % 1 - .5) * 2; edge = 1 if k > .56 else .8 if k < .4 else .8 + .2 * (k - .4) / .16; hole = .5 < d < .64 and abs((a / TAU * 3) % 1 - .5) < .36
                if d > edge or d < .17: continue
                if hole: continue
                light = -(u * .5 + v * .7) / (d * r + .01); shade = 3 + (1.6 * light if d > .74 else -1.0 * light if d > .64 else .7 * light if d > .34 else 1.5 * light); near = min(edge - d, abs(d - .74) if d > .6 else 9); p[x, y] = c[max(1, min(5, round(shade + (.8 if near < .05 and light > 0 else 0))))]
        im = edged_out(im, c[0]); cells.append(im)
    return cells, 1, 14, True, False


def caltrop():
    """A foot spike, three points on the ground and one that waits."""
    c = ramp(IRON); d = Drawing(26, 26)
    for tip, a, b, tone in (((3, 21), (11, 13), (14, 18), 1), ((23, 21), (12, 18), (15, 13), 2), ((14.6, 24.4), (10.4, 17), (15.6, 17), 2), ((13, 2), (10, 17), (16.4, 17), 3)): d.poly([tip, a, b], c[tone])
    d.poly([(13, 2), (13.4, 17), (16.4, 17)], c[2]); d.poly([(3, 21), (11, 13), (12, 15)], c[3]); d.oval(13, 16.4, 2.6, 2.2, c[2]); d.path([(12.4, 6), (11.8, 14)], .9, c[5]); return d.done(c[0])


def glass(r=15, frames=6):
    """A round mirror, a stripe of light wanders over it."""
    c, f = ramp(MIRROR), ramp(STEEL); s = 2 * r + 5; cells = []
    for i in range(frames):
        im = Image.new("RGBA", (s, s)); p = im.load(); at = -1.4 + 2.8 * i / frames
        for y in range(s):
            for x in range(s):
                u, v = (x + .5 - s / 2) / r, (y + .5 - s / 2) / r; d = math.hypot(u, v)
                if d > 1: continue
                if d > .82: light = -(u * .5 + v * .7) / d; p[x, y] = f[max(1, min(5, round(3 + (2 if d > .9 else -2) * light)))]; continue
                k = u + v * .6 - at; p[x, y] = c[1] if d > .77 else c[5 if abs(k) < .16 or abs(k - .36) < .06 else 4 if v < -.35 + .3 * u else 3 if v < .25 + .3 * u else 2]
        cells.append(edged_out(im, f[0]))
    return cells, 1, 10, True, False


def flash(r=13, frames=6):
    """A ball of white light in a cold glow with small arcs."""
    s = 2 * round(r) + 13; return [around(ball((s, s), r, SPARK, i, frames, .8), SPARK, i, 5, .74, .97, 8) for i in range(frames)], 1, 13, True, False


def coin(d, x, y, r, turn, c):
    """One coin in the air, its hole and rim shown from the side it turns to us."""
    q = max(.24, abs(math.cos(turn))); d.oval(x + 1.2, y + .5, r * q, r, c[1]); d.oval(x, y, r * q, r, c[2]); d.oval(x - .3 * q, y - .3, r * q * .78, r * .78, c[3])
    if q > .5: d.oval(x, y, r * q * .5, r * .5, c[2]); d.poly([(x - r * .2 * q, y - r * .22), (x + r * .2 * q, y - r * .22), (x + r * .2 * q, y + r * .22), (x - r * .2 * q, y + r * .22)], c[0])
    d.path([(x - r * q * .5, y - r * .5), (x - r * q * .62, y - r * .1)], 1, c[5])


def coins(frames=6, some=((9, 7, 4.8, 0), (22, 11, 5.2, 1.2), (12, 21, 5.4, 2.1), (26, 25, 4.6, .5), (8, 34, 4.8, 1.7), (21, 37, 5.2, 2.7)), size=(33, 44)):
    c = ramp(GOLD); cells = []
    for i in range(frames):
        im = Image.new("RGBA", size)
        for k, (x, y, r, start) in enumerate(some): d = Drawing(*size); coin(d, x, y, r, start + math.pi * i / frames, c); im.alpha_composite(d.done(c[0]))
        p = im.load(); k = (i // 2) % len(some); glint(p, size, round(some[k][0] - 2), round(some[k][1] - 3), 2, c); cells.append(im)
    return cells, 1, 11, True, False


def weight():
    """Heavy Slam: a weight of two iron blocks with a handle."""
    c = ramp(IRON); d = Drawing(36, 38); d.ribbon([(12, 12), (13, 5), (18, 3.4), (23, 5), (24, 12)], (3.4, 3.6, 3.8, 3.6, 3.4), c[2]); d.ribbon([(12.4, 10), (13.4, 5), (18, 3.2)], (1.4, 1.5, 1.4), c[4]); d.poly([(8, 11), (28, 11), (33, 34), (3, 34)], c[2]); d.poly([(8, 11), (15, 11), (12.6, 34), (3, 34)], c[3]); d.poly([(23, 11), (28, 11), (33, 34), (26, 34)], c[1]); d.path([(8.4, 12), (27.4, 12)], 1.7, c[4]); d.path([(7.4, 15), (5, 28)], 1.4, c[5]); d.path([(3.6, 32.6), (32.4, 32.6)], 2, c[1]); d.path([(13, 24), (24, 24)], 3, c[1]); d.path([(13, 23.4), (24, 23.4)], 1.6, c[4]); return d.done(c[0])


def twinkle(colours=SPARK):
    c = ramp(colours); cells = []
    for r in (6, 5, 3, 2, 1): im = Image.new("RGBA", (15, 15)); glint(im.load(), im.size, 7, 7, r, c); cells.append(edged_out(im, c[1]) if r > 3 else im)
    return cells, 1, 12, False, False


def trimmed(im): return im.crop(im.getbbox())


def single(im): return [im], 1, 12, False, False


def pictures():
    small, wheel, knuckles, struck = rolling(6.7), gear(), shine(trimmed(hand(STEEL)), STEEL), blow(SPARK, s=32)
    return {
        ("steel", "fly"): small, ("gyro_ball", "orbit"): small, ("magnet_bomb", "fly"): small, ("steel", "hit"): struck, ("steel", "wave"): struck, ("steel", "jump"): struck, ("steel", "area"): wheel, ("steel", "orbit"): wheel, ("gear_grind", "orbit"): wheel, ("spin_out", "fan"): wheel, ("steel", "trail"): twinkle(), ("steel", "fan"): star5(9, STEEL, 6),
        ("steel", "fall"): single(anchor(STEEL)), ("anchor_shot", "fly"): single(anchor(STEEL)), ("steel", "burst"): blast(SPARK, 5, 13, 40, "2c3048 505878 8890a8"), ("metal_burst", "wave"): blast(SPARK, 5, 14, 34, "2c3048 505878 8890a8"), ("steel", "stream"): beads("2c3890 5c6ce0 90a4fc c0d0ff ecf2ff ffffff"), ("steel", "lie"): single(caltrop()),
        ("steel", "mark"): claws(SPARK), ("metal_claw", "mark"): claws(SPARK), ("mirror_shot", "fly"): glass(), ("mirror_shot", "hit"): gleam(MIRROR, 32), ("bullet_punch", "fan"): knuckles, ("double_iron_bash", "jump"): knuckles, ("meteor_mash", "mark"): knuckles, ("doom_desire", "fall"): beads(GOLD), ("doom_desire", "burst"): blast("fire", 8, 13, 42), ("flash_cannon", "fly"): flash(),
        ("gigaton_hammer", "fall"): single(hammer(STEEL, "2c1420 6c2c44 a84c68 d88098 f8bcc8 ffffff")), ("gyro_ball", "area"): spin(SPARK), ("hard_press", "mark"): shine(trimmed(palm(STEEL)), STEEL), ("iron_head", "fan"): shine(horn(STEEL, 34, 24, (40, 40), -.78, 0), STEEL), ("iron_tail", "mark"): single(coil(IRON)), ("magnet_bomb", "trail"): sparks(VOLT),
        ("make_it_rain", "fall"): coins(), ("make_it_rain", "hit"): blow(GOLD, s=32), ("meteor_mash", "hit"): gleam(GOLD, 32), ("smart_strike", "mark"): shine(horn(IRON, 36, 18, (40, 40), -.78), IRON), ("steel_roller", "orbit"): rolling(14.7, frames=8), ("steel_roller", "trail"): puff(), ("steel_wing", "mark"): swipes(SPARK), ("sunsteel_strike", "fan"): star5(17, GOLD, 6, 12, points=8, deep=.62), ("sunsteel_strike", "trail"): embers("gold"),
        ("tachyon_cutter", "fan"): crescent(SPARK),
    }


def icons():
    two = Image.new("RGBA", (48, 44)); two.alpha_composite(gear(14, 9, 1, STEEL, .1)[0][0], (0, 10)); two.alpha_composite(gear(9, 7, 1, IRON, .3)[0][0], (24, 0)); knuckles = trimmed(hand(STEEL)); hit = lambda colours: middled(blow(colours, s=50)[0][2], knuckles); balls = Image.new("RGBA", (40, 38)); [balls.alpha_composite(around(padded(polished(r, IRON), 6), VOLT, k, 4, .7, .97, 3), at) for k, (r, at) in enumerate(((8.3, (0, 10)), (6.3, (17, 0))))]
    return {
        "mirror_shot": glass(17)[0][3], "anchor_shot": anchor(STEEL), "bullet_punch": shine(knuckles, STEEL)[0][2], "double_iron_bash": hit(SPARK), "meteor_mash": hit(GOLD), "doom_desire": star5(20, "7c2c08 d86810 fcac28 ffdc60 fff4b0 ffffff", 1, 12, points=8, deep=.6)[0][0], "flash_cannon": flash(15)[0][0], "gear_grind": two, "spin_out": gear(19, 9, 1)[0][0], "gigaton_hammer": hammer(STEEL, "2c1420 6c2c44 a84c68 d88098 f8bcc8 ffffff").crop((8, 3, 58, 52)),
        "gyro_ball": over(spin(SPARK, w=48, h=34)[0][0], onto(polished(9.3), 48, 34)), "hard_press": shine(trimmed(palm(STEEL)), STEEL)[0][2], "heavy_slam": weight(), "iron_head": shine(horn(STEEL, 40, 28, (46, 46), -.78, 0), STEEL)[0][3], "iron_tail": coil(IRON), "magnet_bomb": balls, "make_it_rain": coins(1, ((11, 10, 7.4, .2), (26, 14, 7, 2.4), (13, 27, 7.6, 2.9), (30, 31, 7.2, .3)), (42, 42))[0][0],
        "metal_burst": blast(SPARK, 5, 13, 44, "2c3048 505878 8890a8")[0][1], "metal_claw": claws(SPARK, s=44)[0][1], "smart_strike": horn(IRON, 42, 21, (46, 46), -.78), "steel_roller": polished(18.7), "steel_wing": swipes(SPARK, s=46)[0][1], "sunsteel_strike": star5(21, GOLD, 1, 12, points=8, deep=.62)[0][0], "tachyon_cutter": crescent(SPARK, 46, 1, 21, way=-math.pi / 2)[0][0],
    }


def padded(im, by): return onto(im, im.width + by, im.height + by)
def onto(im, w, h): out = Image.new("RGBA", (w, h)); out.alpha_composite(im, ((w - im.width) // 2, (h - im.height) // 2)); return out
def middled(back, im): return over(back, onto(im, *back.size))
