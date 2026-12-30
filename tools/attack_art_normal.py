"""Part of attack_art.py: the normal type. Golden stars, warm blows, bare hands and fists, dust, horns, a tail, cards."""
import math
from PIL import Image
from attack_art import TAU, ball, edged, over, ramp
from attack_art_fire import blast, hand, notes, sweep
from attack_art_forms import beads, blow, claws, cleave, crescent, crystal, fanged, glint, edged_out, heart, horn, palm, puff, slit, star5, swelling, swipes, swung
from attack_art_grass import vine
from attack_art_shapes import bang, drill, framed, heap, paw, shard, spiked, turned
from fusion_art import Drawing, smooth

GOLD = "6c3404 b86808 f0a414 ffd040 fff094 ffffff"
WARM = "701c04 c44c08 f48c18 ffc448 fff0a0 ffffff"
SAND = "5c3818 98683c cc9c64 e8c890 fcecc8 ffffff"
WIND = "4c5470 8088a8 b4bcd4 d8dcec f4f6fc ffffff"
RED = "500810 981420 dc3034 ff6c5c ffb49c fff0e4"
SKIN = "6c2c20 b06448 e09c78 fcc8a4 ffe8d0 ffffff"
ROSY = "802c3c c4606c f09c9c ffc8c0 ffe8e0 ffffff"
ORANGE = "6c2004 b84808 f07c18 ffa84c ffd89c ffffff"
YELLOW = "6c4004 b07c0c e8b420 ffdc58 fff4ac ffffff"
BROWN = "3c2010 744424 ac7444 d4a470 f0d4a8 fffcec"
SILVER = "2c3044 5c6480 9ca4bc ccd0e0 f0f2fa ffffff"
VIOLET = "200c50 4c24a0 7c4ce0 a884ff d8c8ff ffffff"
HORN = "4c2c1c 8c6448 c8a078 ecccA4 fff0d8 ffffff".lower()
VINE = "18300c 38641c 64983c 98c864 d4f4a0 ffffff"


def one(im): return [im], 1, 12, False, False
def fit(some): w, h = max(q.width for q in some), max(q.height for q in some); return [framed(q, w, h) for q in some]
def trimmed(im): return im.crop(im.getbbox())
def fist(colours): return one(trimmed(hand(colours)))


def tail(frames=5, w=64, h=40):
    """A tail that shoots out along the ground to the right and curls its tip up."""
    c = ramp(HORN); cells = []; way = smooth([(7, 22), (9, 29), (19, 33.4), (34, 32), (48, 26), (57, 16), (59, 6)], 24); n = len(way)
    for i in range(frames):
        grown = (.24, .5, .76, 1, .96)[i]; part = way[:int(n * grown)]; d = Drawing(w, h); m = len(part); wide = lambda q: 7.4 * (1 - q) ** .7 * min(1, grown + .3) + 1.6
        for tone, thick, dy in ((2, 1, 0), (3, .62, -.8), (4, .28, -1.3)): d.ribbon([(x, y + dy) for x, y in part[::4]], [wide(k * 4 / m) * thick for k in range(len(part[::4]))], c[tone])
        for k in range(26, m - 6, 9): (x, y), (e, f) = part[k], part[k + 2]; a = math.atan2(f - y, e - x) + math.pi / 2; r = wide(k / m) * .46; d.path([(x + math.cos(a) * r, y + math.sin(a) * r), (x - math.cos(a) * r * .1, y - math.sin(a) * r * .1)], .8, c[1])
        d.oval(7, 22, wide(0) * .5, wide(0) * .5, c[2]); d.oval(6.4, 21.4, wide(0) * .3, wide(0) * .3, c[3]); cells.append(d.done(c[0]))
    return cells, 1, 12, False, False


def grasping(frames=5, size=(54, 54)):
    """Two green tentacles reach around somebody."""
    cells = []
    for i in range(frames): grown = (.22, .46, .72, 1, .94)[i]; cells.append(over(vine(size, [(4, 14), (8, 22), (22, 24), (38, 19), (49, 8)], 7, VINE, 0, grown), vine(size, [(50, 32), (47, 43), (33, 46), (17, 42), (5, 31)], 8, VINE, 0, grown, seed=4)))
    return cells, 1, 14, False, False


def egg():
    c = ramp("6c5c54 b0a090 dcd0c0 f4ecdc fffcf0 ffffff"); im = Image.new("RGBA", (18, 22)); p = im.load()
    for y in range(22):
        for x in range(18):
            u, v = (x + .5 - 9) / 7.4, (y + .5 - 12) / 9.4; u /= 1 - .16 * max(0, -v); q = u * u + v * v
            if q < 1: p[x, y] = c[5 if (u + .35) ** 2 + (v + .42) ** 2 < .05 else max(1, min(5, int(4.1 - 1.7 * u - 1.9 * v - 1.2 * q)))]
    return edged(im, c[0])


def strain(s=36, count=12):
    """Short strokes around something: a sharp smell or a shock."""
    c = ramp("7c1c40 d04478 ff80a8 ffb4c8 ffe4ec ffffff"); cells = []
    for i in range(4):
        d = Drawing(s, s); near, far = ((5, 8), (8, 13.6), (11, 16), (14, 16.4))[i]
        for k in range(count): a = TAU * k / count + .13; d.path([(s / 2 + math.cos(a) * near, s / 2 + math.sin(a) * near), (s / 2 + math.cos(a) * far, s / 2 + math.sin(a) * far)], (2, 2.4, 2, 1.2)[i], c[4 if i < 2 else 3 if i < 3 else 2])
        cells.append(d.done(c[1]))
    return cells, 1, 16, False, False


def card(colours, lean=0.0, size=(20, 24)):
    """A playing card with a diamond."""
    c = ramp(colours); d = Drawing(*size); ca, sa = math.cos(lean), math.sin(lean); at = lambda x, y: (size[0] / 2 + x * ca - y * sa, size[1] / 2 + x * sa + y * ca); box = lambda w, h: [at(-w, -h), at(w, -h), at(w, h), at(-w, h)]; d.poly(box(6.4, 9), c[4]); d.poly(box(5, 7.6), c[2]); d.poly([at(-5, -7.6), at(5, -7.6), at(-5, 5)], c[3])
    d.poly([at(0, -5), at(3.4, 0), at(0, 5), at(-3.4, 0)], c[5]); return d.done(c[0])


CARDS = "1c1468 3c30b8 6458f0 9c94ff f0f0ff ffffff", "680c20 b0243c f04c58 ff8c88 fff0ec ffffff", "6c4004 b07c0c f0b820 ffdc58 fff8dc ffffff"


def anger(r=8):
    """The sign of anger: four swollen veins, each bent away from the others, the same on both sides."""
    c = ramp(RED); s = 2 * r + 6; m = s / 2; d = Drawing(s, s)
    for sx in (-1, 1):
        for sy in (-1, 1): way = smooth([(m + sx * 1.9 * r / 8, m + sy * r), (m + sx * 2.7 * r / 8, m + sy * 2.7 * r / 8), (m + sx * r, m + sy * 1.9 * r / 8)], 10); d.path(way, r * .36, c[2]); d.path([(x - .4, y - .5) for x, y in way[2:-2]], r * .14, c[4])
    return d.done(c[0])


def throbbing(): return fit([anger(8), anger(9), anger(8), anger(7)]), 1, 9, True, False


def slamming():
    """Slam: a broad burning stroke from above."""
    return sweep("fire", 7, 50, 15, -.35)


def lines(colours, s=30):
    """A quick start: a small sickle of wind and its strokes."""
    c = ramp(colours); out = crescent(colours, 34, 1, 15, way=0.0)[0][0]; d = Drawing(34, 34)
    for y, a, b in ((9, 7, 15), (14, 2, 12), (20, 5, 15), (25, 9, 14)): d.path([(a, y), (b, y)], 1, c[4])
    return over(d.done(c[1]), out)


def gems():
    ice = "0c4c6c 1c88a8 4cc4d8 90ecf4 d8fcff ffffff"; return fit([crystal((22, 22), 9.6, 6, ice, a, roll, tip=.5) for a, roll in ((-1.2, .2), (-.3, .6), (-2.1, .4))]), 1, 1, False, True


def pictures():
    star, wave, dust, loved = star5(14, GOLD), blast("fire", 7, 14, 34), puff(), swelling("701440 c03470 f870a0 ffa4c0 ffd8e4 ffffff"); red, sun = fist(RED), star5(17, YELLOW, 6, 10, points=8, deep=.62); hit = blow(WARM)
    return {
        ("normal", "fly"): star, ("normal", "orbit"): star, ("last_resort", "fan"): star, ("normal", "hit"): bang(WARM, 32), ("normal", "area"): wave, ("normal", "burst"): wave, ("normal", "wave"): wave, ("boomburst", "wave"): wave, ("normal", "trail"): sparkle(), ("normal", "fan"): star5(9, GOLD, 6), ("normal", "fall"): beads(GOLD), ("normal", "stream"): beads(GOLD), ("normal", "lie"): tail(),
        ("normal", "mark"): claws(WARM), ("normal", "jump"): hit, ("tackle", "mark"): hit, ("barrage", "jump"): one(egg()), ("chip_away", "mark"): swipes(SAND), ("constrict", "mark"): grasping(), ("dizzy_punch", "mark"): fist(YELLOW), ("dizzy_punch", "hit"): star5(9, GOLD), ("double_slap", "jump"): one(palm(ORANGE)), ("smelling_salts", "mark"): one(palm(SILVER)), ("smelling_salts", "hit"): strain(),
        ("sonic_boom", "fly"): crescent(WIND), ("spike_cannon", "fan"): turned(shard(BROWN, 34, 15, 5.6)), ("trump_card", "fan"): ([card(q) for q in CARDS], 1, 1, False, True), ("wring_out", "mark"): one(palm(VIOLET, .25)), ("comet_punch", "jump"): fist(ORANGE), ("covet", "mark"): one(palm(ROSY, .2)), ("covet", "hit"): loved, ("return", "mark"): loved,
        ("crush_claw", "mark"): claws(RED), ("cut", "mark"): slit(YELLOW), ("echoed_voice", "wave"): notes("102c78 2c68dc 70b0ff e8f4ff"), ("endeavor", "mark"): fist(BROWN), ("extreme_speed", "trail"): dust, ("head_charge", "trail"): dust, ("quick_attack", "trail"): dust, ("skull_bash", "trail"): dust, ("struggle", "trail"): dust, ("facade", "mark"): red, ("rage", "mark"): red, ("false_swipe", "mark"): cleave(WIND),
        ("frustration", "mark"): throbbing(), ("fury_swipes", "mark"): swipes(YELLOW), ("head_charge", "fan"): one(horn(HORN, 34, 23, (42, 42), -.78)), ("headbutt", "mark"): sun, ("skull_bash", "fan"): sun, ("horn_attack", "mark"): one(horn(SILVER, 36, 19, (42, 42), -.78)), ("horn_drill", "mark"): drill(YELLOW, s=38, angle=0.0, wide=8.5), ("pound", "mark"): one(palm(ROSY)), ("relic_song", "wave"): notes("0c4c1c 24a440 74e870 f0ffe4"),
        ("retaliate", "mark"): swung(RED), ("scratch", "mark"): claws(YELLOW, count=3), ("self_destruct", "wave"): spiked("400408 88101c d42828 ff6440 ffc070 fff4c8"), ("slam", "mark"): slamming(), ("slash", "mark"): cleave(WARM), ("stomp", "mark"): one(paw(ORANGE)), ("strength", "mark"): fist(SKIN), ("super_fang", "mark"): fanged("701004 d04408 f4b058 fff0c0 fffcf0 ffffff"), ("tera_blast", "stream"): gems(), ("vise_grip", "mark"): fanged(SILVER),
    }


def sparkle():
    c = ramp(GOLD); cells = []
    for r in (4, 3, 2, 1): im = Image.new("RGBA", (13, 13)); glint(im.load(), im.size, 6, 6, r, c); cells.append(edged_out(im, c[2]) if r > 1 else im)
    return cells, 1, 12, False, False


def tera():
    """A star out of crystals, all colours in its middle."""
    ice = "0c4c6c 1c88a8 4cc4d8 90ecf4 d8fcff ffffff"; im = Image.new("RGBA", (50, 50))
    for k in range(6): a = TAU * k / 6 - math.pi / 2; far = 13.4; im.alpha_composite(crystal((50, 50), 9.8, 4.6, ice, a, .35, tip=.4, at=(math.cos(a) * far, math.sin(a) * far)))
    im.alpha_composite(crystal((50, 50), 8.4, 7.4, "5c1c70 a848b8 e88cdc ffbcf0 ffe8fc ffffff", -math.pi / 2, .35, tip=.35)); return im


def song(colours):
    """Two joined notes, large."""
    c = ramp(colours); d = Drawing(38, 40)
    for x, y in ((9, 31), (27, 28)): d.oval(x, y, 6, 4.6, c[1]); d.oval(x - .6, y - .8, 4.4, 3, c[2]); d.oval(x - 1.8, y - 1.8, 1.7, 1, c[4]); d.path([(x + 4.6, y - 1), (x + 4.6, y - 22)], 2.6, c[2]); d.path([(x + 4, y - 3), (x + 4, y - 20)], .9, c[3])
    d.poly([(12.4, 7), (32.8, 3.6), (32.8, 10), (12.4, 13.4)], c[3]); d.path([(13.4, 8.2), (31.8, 5.1)], 1.4, c[4]); return d.done(c[0])


def middled(back, im): return over(back, framed(trimmed(im), *back.size))


def icons():
    knock = lambda colours, s=50: blow(colours, s=s)[0][2]; red = hand(RED); boom = blast("fire", 7, 14, 46)[0]; angry = heap((42, 38), (trimmed(red), 0, 12), (anger(8), 20, 0)); dust = lambda r: puff(r=r)[0][2]; heap3 = heap((44, 40), (dust(8), 0, 16), (dust(8), 21, 18), (dust(7), 12, 0))
    pink = "701440 c03470 f870a0 ffa4c0 ffd8e4 ffffff"; cards = Image.new("RGBA", (42, 34)); [cards.alpha_composite(card(CARDS[k], lean, (24, 28)), at) for k, lean, at in ((1, -.42, (0, 4)), (2, .42, (18, 4)), (0, 0, (9, 1)))]
    return {
        "barrage": heap((38, 38), (egg(), 0, 14), (egg(), 19, 15), (egg(), 10, 0)), "chip_away": swipes(SAND, s=46)[0][1], "constrict": trimmed(grasping()[0][3]).resize((46, 36), 0), "dizzy_punch": heap((44, 42), (trimmed(hand(YELLOW)), 0, 18), (star5(9, GOLD, 1)[0][0], 20, 0)), "double_slap": palm(ORANGE), "smelling_salts": palm(SILVER), "sonic_boom": crescent(WIND, 46, 1, 21, way=-math.pi / 2)[0][0], "spike_cannon": shard(BROWN, 46, 20, 7.4)(-.9),
        "trump_card": cards, "wring_out": palm(VIOLET, .25), "boomburst": boom[2], "comet_punch": middled(knock(WARM), hand(ORANGE)), "covet": heap((44, 40), (heart(11, pink), 0, 12), (heart(8, "6c1048 b83088 f06cc0 ff9cdc ffd0f0 ffffff"), 22, 0), (heart(7, "6c1048 b83088 f06cc0 ff9cdc ffd0f0 ffffff"), 25, 20)), "crush_claw": claws(RED, s=44)[0][1], "cut": slit(YELLOW)[0][2], "echoed_voice": song("0c1c5c 1c4cbc 4488f0 88c0ff e8f4ff ffffff"),
        "endeavor": trimmed(hand(BROWN)), "explosion": blast("fire", 4, 13, 48)[0][1], "extreme_speed": lines(WIND), "facade": trimmed(red), "false_swipe": cleave(WIND)[0][2], "frustration": anger(16), "rage": angry, "fury_swipes": swipes(YELLOW, s=46)[0][1], "head_charge": horn(HORN, 40, 27, (46, 46), -.78), "headbutt": star5(20, YELLOW, 1, 12, points=8, deep=.62)[0][0], "skull_bash": middled(star5(21, WARM, 1, 12, points=8, deep=.7)[0][0], dust(8)),
        "horn_attack": horn(SILVER, 42, 22, (46, 46), -.78), "horn_drill": drill(YELLOW, s=46, angle=-.4, long=38, wide=11)[0][0], "last_resort": star5(18, GOLD, 1)[0][0], "pound": palm(ROSY), "quick_attack": lines("6c5c40 b09c74 dcccA8 f4ecd4 fffcf0 ffffff".lower()), "relic_song": song("083814 188034 38bc50 84ec7c ecffe0 ffffff"), "retaliate": swung(RED)[0][1], "return": heart(16, pink), "scratch": claws(YELLOW, s=42, count=3)[0][1],
        "self_destruct": spiked("400408 88101c d42828 ff6440 ffc070 fff4c8", 44)[0][1], "slam": slamming()[0][2], "slash": cleave(WARM)[0][2], "stomp": paw(ORANGE), "strength": middled(knock(GOLD), hand(SKIN)), "struggle": heap3, "super_fang": fanged("701004 d04408 f4b058 fff0c0 fffcf0 ffffff", (6,))[0][0], "tackle": knock(WARM, 44), "tera_blast": tera(), "vise_grip": fanged(SILVER, (4,))[0][0],
    }
