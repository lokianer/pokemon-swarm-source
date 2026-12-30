"""Part of attack_art.py: fairies. Hearts, moons, flowers, glitter, pink mist, everything soft and full of light."""
import math, random
from PIL import Image
from attack_art import TAU, ball, ramp
from attack_art_fire import blast, hand, notes
from attack_art_forms import beads, blow, edged_out, gleam, glint, heart, moon, puff, star5, swelling
from attack_art_grass import PETAL, flower, leaves
from attack_art_shapes import aura, cloud, framed, gust, heap, turned, whirlwind

PINK = "6c1048 b83088 f06cc0 ff9cdc ffd0f0 ffffff"
LOVE = "701030 c02c58 f86088 ff98a8 ffd0d0 ffffff"
MIST = "a85890 d488bc f0b0dc ffd0ec ffecf8 ffffff"
GOLD = "704008 b87414 ecb428 ffdc58 fff4a8 ffffff"
PALE = "3c4c20 6c8038 a0ac5c c8d08c ecf0c4 ffffff"
GREEN = "105820 1c9030 48cc48 8cf078 d0ffb8 ffffff"
LEAF = "0c3c14 1c7024 38a438 70d450 c0f888 ffffff"


def stars(frames=8, s=38, count=11, seed=6):
    """Glitter around somebody: stars that open and close, each in its own time, and rise a little."""
    c = ramp(PINK); rng = random.Random(seed); some = []
    while len(some) < count:
        x, y = rng.uniform(5, s - 5), rng.uniform(7, s - 5)
        if all(math.hypot(x - a, y - b) > 7.5 for a, b, *_ in some): some.append((x, y, rng.choice((3, 4, 5)), len(some) * 3 % frames))
    cells = []
    for i in range(frames):
        im = Image.new("RGBA", (s, s)); p = im.load()
        for x, y, r, start in some:
            t = (i - start) % frames; now = (1, 2, r, r, r - 1, 2, 1, 0)[t * 8 // frames]
            if now: glint(p, im.size, round(x), round(y - t * .5), now, c)
        cells.append(edged_out(im, c[2]))
    return cells, 1, 12, True, False


def twinkle():
    c = ramp(PINK); cells = []
    for r in (6, 5, 3, 1): im = Image.new("RGBA", (15, 15)); glint(im.load(), im.size, 7, 7, r, c); cells.append(edged_out(im, c[2]) if r > 1 else im)
    return cells, 1, 12, False, False


def fit(some): w, h = max(q.width for q in some), max(q.height for q in some); return [framed(q, w, h) for q in some]
def beating(r=8, colours=PINK): return fit([heart(r * k, colours) for k in (1, 1.08, 1, .94)]), 1, 7, True, False
def petal(a): return leaves((16, 16), [(8, 8, a, 11, 6.4, .2)], ramp(PETAL))
def trimmed(im): return im.crop(im.getbbox())


def pictures():
    love, jump, shine = beating(), swelling(LOVE), gleam(PINK, 34)
    return {
        ("fairy", "fly"): love, ("fairy", "orbit"): love, ("fairy", "jump"): love, ("disarming_voice", "wave"): love, ("play_rough", "fan"): love, ("fairy", "hit"): jump, ("fairy", "wave"): jump, ("draining_kiss", "mark"): jump, ("fairy", "area"): stars(), ("fairy", "trail"): twinkle(), ("fairy", "fan"): (fit([star5(9, PINK, 1)[0][0], heart(8, PINK)]), 1, 1, False, True),
        ("fairy", "fall"): ([moon(18, PALE)], 1, 12, False, False), ("fairy", "burst"): blast(PINK, 6, 12, 38, "8c4c7c c488b4 f0c4e4"), ("fairy", "stream"): (fit(beads(PINK, 5)[0] + twinkle()[0][:2]), 1, 14, False, True), ("fairy", "lie"): ([flower(9, PETAL, -.3)], 1, 12, False, False), ("fairy", "mark"): blow(PINK), ("alluring_voice", "wave"): (fit([heart(7.6, PINK)] + notes("7c1050 e03c98 ff88cc fff0fa")[0][1:]), 1, 12, False, True),
        ("dazzling_gleam", "wave"): shine, ("moonblast", "hit"): shine, ("fairy_wind", "fan"): turned(gust(PINK)), ("fleur_cannon", "stream"): (fit([flower(8, PETAL, -.3), petal(-.9), petal(.5)]), 1, 12, False, True), ("misty_explosion", "wave"): blast("b05c98 f088c8 ffb4e0 ffd4f0 fff0fa ffffff", 9, 12, 34, "c07cac e4a8d0 fcd8f0"), ("moonblast", "fly"): aura(moon(9.5, GOLD, 8), "8c2c6c c04c90 f07cc0 ffb0dc ffd8f0 ffffff", far=3),
        ("natures_madness", "fall"): beads(GREEN), ("play_rough", "trail"): puff(), ("spirit_break", "mark"): aura(hand("741848 b84078 ec78a8 ffa8c8 ffd8e4 ffffff"), PINK), ("springtide_storm", "fan"): whirlwind(PINK, 26, 32), ("strange_steam", "lie"): cloud(MIST),
    }


def icons():
    wild = leaves((44, 44), [(12, 10, -.7, 17, 8, .15), (30, 9, .5, 15, 7.4, -.15), (22, 22, -.3, 19, 9, .15), (9, 28, .8, 15, 7.4, .1), (35, 27, -1.0, 16, 8, .12), (22, 36, .15, 18, 8, -.15)], ramp(LEAF)); voice = notes("7c1050 e03c98 ff88cc fff0fa")[0][3]; bloom = heap((40, 38), (flower(13, PETAL, -.3), 0, 2), (petal(-.9), 25, 0), (petal(.6), 24, 22))
    return {
        "alluring_voice": heap((42, 34), (heart(12, PINK), 0, 4), (voice, 23, 0)), "disarming_voice": heart(15, PINK), "dazzling_gleam": gleam(PINK, 40)[0][3], "draining_kiss": heart(16, LOVE), "fairy_wind": gust(PINK, 44, 19.5, 10.5)(0), "fleur_cannon": bloom, "misty_explosion": blast("b05c98 f088c8 ffb4e0 ffd4f0 fff0fa ffffff", 9, 12, 44, "c07cac e4a8d0 fcd8f0")[0][2],
        "moonblast": moon(17, GOLD, 8), "natures_madness": wild, "play_rough": heap((42, 40), (puff(r=11)[0][2], 14, 13), (heart(12, LOVE, -.2), 0, 0)), "spirit_break": aura(hand("741848 b84078 ec78a8 ffa8c8 ffd8e4 ffffff"), PINK)[0][0], "springtide_storm": whirlwind(PINK, 36, 44)[0][0], "strange_steam": cloud(MIST, 40, 34, ((-8, 2, 7.6), (8, 3, 7.2), (-4, -5, 7.8), (6, -5, 7), (0, 5, 7.6)))[0][0],
    }
