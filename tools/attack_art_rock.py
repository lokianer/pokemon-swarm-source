"""Part of attack_art.py: rock. Broken stones that tumble, columns that break out of the ground, crystals and salt."""
import math, random
from PIL import Image
from attack_art import TAU, ball, edged, over, ramp, soft
from attack_art_electric import around
from attack_art_forms import beads, blow, cleave, crystal, gleam, glint, soil, solid, spun, stone
from attack_art_shapes import framed
from attack_art_water import put

EARTH = "3c1c0c 74401c a86830 d49848 f4c878 fff0c0"
DARK = "241c24 463c44 6c6068 948890 bcb2b4 e4dcd8"
SAND = "5c3c20 987048 c89c68 e4c490 f8e4bc fffbe8"
ROSE = "68186c b43cb0 ec70dc ffa0ec ffd0f8 ffffff"
AMBER = "6c2c04 b85c08 f09018 ffc040 ffe890 fffce0"
SAPPHIRE = "14145c 2c34b8 4c64f4 80a0ff bcd4ff ffffff"
PUFF = "5c5444 8c8068 b4a88c d4ccb0 f0ead4 fffff4"


def shatter(colours=EARTH, seed=4, s=36, speed=16):
    """A stone breaks: dust, pieces that fly apart and drop."""
    rng = random.Random(seed); m = s / 2; bits = [(TAU * k / 9 + rng.uniform(-.3, .3), rng.uniform(.6, 1), rng.uniform(2.2, 4), k) for k in range(9)]; dust = [(TAU * k / 6 + rng.uniform(-.4, .4), rng.uniform(.35, .6)) for k in range(6)]; c = ramp(PUFF); cells = []
    for i in range(6):
        t = i / 5; im = Image.new("RGBA", (s, s)); large = (3.6, 5.6, 5.6, 4.6, 3, 1.6)[i] * s / 36
        for a, far in dust: im.alpha_composite(ball((s, s), large, c[1:], swirl=.4, at=(math.cos(a) * m * far * (.3 + 1.1 * t), math.sin(a) * m * far * (.3 + .9 * t) - 3 * t)))
        if i > 2:
            p = im.load()
            for y in range(s):
                for x in range(s):
                    if soft(x / 2.2 + 9, y / 2.2 + i, seed) < .2 * (i - 2): p[x, y] = (0, 0, 0, 0)
        for a, fast, r, k in bits:
            far = m * .9 * fast * (1 - (1 - t) ** 2) ; x, y = math.cos(a) * far, math.sin(a) * far * .8 - 7 * t + 12 * t * t; r *= s / 36 * (1 - .35 * t); im.alpha_composite(stone(r, colours, k, 4, 10)[0][i % 4], (max(0, min(s - 14, round(m + x - r - 2))), max(0, min(s - 14, round(m + y - r - 2))))) if i else None
        cells.append(im)
    return cells, 1, speed, False, False


def spire(size, x, foot, high, wide, colours, seed, lean=.1):
    """A column of stone that stands on the ground, with a slanted top."""
    rng = random.Random(seed); w, h = size; planes = []; mid = foot - high / 2
    for k in range(7): a = TAU * k / 7 + seed; tilt = rng.uniform(.03, .14); v = (math.cos(a) * math.cos(tilt), -math.sin(tilt), math.sin(a) * math.cos(tilt)); planes.append((v, wide / 2 * rng.uniform(.84, 1)))
    for a, tilt, d in ((2.3 + lean, .75, .8), (.7, .62, .74), (-1.4, .5, .86)): planes.append(((math.cos(a) * math.sin(tilt), -math.cos(tilt), math.sin(a) * math.sin(tilt)), high / 2 * d))
    planes.append(((0, 1, 0), high / 2)); return solid(size, planes, colours, at=(x - w / 2, mid - h / 2), grain=.17, seed=seed)


def column(colours=DARK):
    """Breaks out of the ground, stands, falls to pieces."""
    cells = []; w, h = 48, 58; e = ramp(EARTH); rng = random.Random(5); chips = [(rng.uniform(-1, 1), rng.uniform(.4, 1), k) for k in range(12)]; group = ((33, 34, 14, 3), (14, 28, 13, 8), (24, 50, 21, 5), (36, 17, 11, 11), (12, 14, 11, 2))
    for i in range(6):
        up = (.35, .92, 1, 1, .62, .25)[i]; im = Image.new("RGBA", (w, h)); t = i / 5
        for x, high, wide, seed in group:
            one = spire((w, h), x, h - 5, high, wide, colours, seed); sink = round((1 - up) * high); cell = Image.new("RGBA", (w, h)); cell.alpha_composite(one.crop((0, 0, w, h - sink)), (0, sink)); cell.paste((0, 0, 0, 0), (0, h - 4, w, h)); im.alpha_composite(cell)
        soil(im, h - 4, 23, seed=4 + i % 2, high=7)
        for side, fast, k in chips:
            q = (t - (.0 if k % 2 else .5)) * 2
            if 0 < q < 1: x, y = w / 2 + side * (12 + 11 * q), h - 8 - 40 * fast * q + 44 * q * q; p = im.load(); [put(p, (w, h), x + a, y + b, e[1 + (a == 0) + (b == 0)]) for a in (0, 1) for b in (0, 1)]
        cells.append(im)
    return cells, 1, 12, False, False


def spikes(frames, speed, colours=SAND, small=False):
    """Pointed stones in a row that push up out of the ground."""
    cells = []; w, h = (24, 26) if small else (34, 34); some = ((17, 11, 7, 3), (5.6, 9, 6.4, 6), (11.4, 20, 9, 4)) if small else ((24.6, 17, 9, 3), (7.6, 15, 9, 6), (29.6, 10, 7, 9), (4, 8, 6, 12), (16, 27, 12, 4))
    for up in frames:
        im = Image.new("RGBA", (w, h))
        for k, (x, high, wide, seed) in enumerate(some):
            grown = high * max(0, min(1, up * 1.35 - (.0 if k == len(some) - 1 else .1 + .06 * k)))
            if grown < 2: continue
            c = crystal((w, h), high, wide / 2, colours, -math.pi / 2 + (x - w / 2) * .018, .5 + seed, 5, .12, at=(x - w / 2, h - 4 - grown - h / 2 + high)); c = c.crop((0, 0, w, h - 4)); im.alpha_composite(c)
        soil(im, h - 3, 8 if small else 15.5)
        cells.append(im)
    return cells, 1, speed, False, False


def fist_sized(): return [framed(stone(r, EARTH, k, 4, 10)[0][k % 4], 16, 16) for k, r in ((4, 5), (7, 4), (9, 3), (2, 2.2))], 1, 9, False, False


def swing():
    return blow("4c2c18 906038 cc9c60 ecd09c fff0d0 ffffff")


def shards16(): return [crystal((26, 26), 11.6, 4.6, ROSE, TAU * k / 16, .35, tip=.5) for k in range(16)], 16, 12, False, False


def gem(colours, long=10, wide=6.6, frames=6): return [crystal((round(wide * 2 + 4), round(long * 2 + 4)), long, wide, colours, -math.pi / 2, TAU / 6 * i / frames, tip=.42) for i in range(frames)], 1, 9, True, False


def salt(frames=6):
    """A cube of salt that tumbles, small stars on it."""
    colours = "6878a8 a0b0d4 ccd8ee e8f0fc fafdff ffffff"; cells = []; sides = [((1, 0, 0), 1), ((-1, 0, 0), 1), ((0, 1, 0), 1), ((0, -1, 0), 1), ((0, 0, 1), 1), ((0, 0, -1), 1)]
    for i in range(frames):
        t = TAU / 4 * i / frames; im = Image.new("RGBA", (22, 22))
        for r, at, k in ((3.2, (5, 4), 1), (2.6, (-5.4, 3.6), 2), (5, (-.6, -1.6), 0)): im.alpha_composite(solid((22, 22), [(spun(v, .62 + t * (k % 2), .7 + t, .2), d) for v, d in sides], colours, r, at, grain=.05))
        glint(im.load(), im.size, (14, 6, 16)[i // 2], (5, 13, 13)[i // 2], 2, ramp(colours)); cells.append(im)
    return cells, 1, 10, True, False


def pebble(r=6): return stone(r, "4c1410 8c2c24 c45844 e89878 fcd0ac fff4e0", 12, 8, 12, 14, 1.2)


def orbiting(): return beads("4c1068 9430b8 d060ec f09cff ffd4ff ffffff", 4.6)


def pictures():
    one, small, some, large = stone(9.2, EARTH, 5, flat=.66), stone(7.6, EARTH, 8, speed=14, flat=.66), stone(11.4, EARTH, 3), stone(13, EARTH, 14, count=18); broken = shatter(s=32); tomb = column()
    return {
        ("rock", "fly"): one, ("rock_throw", "fly"): one, ("rock", "hit"): broken, ("rock", "burst"): shatter(s=42, seed=7), ("rock", "area"): tomb, ("rock_tomb", "burst"): tomb, ("rock", "trail"): fist_sized(),
        ("rock", "fan"): small, ("rock", "jump"): small, ("accelerock", "fan"): small, ("rock_blast", "fly"): small, ("rock", "orbit"): some, ("ancient_power", "orbit"): some, ("rock_slide", "fall"): some, ("rock", "fall"): large, ("head_smash", "fan"): large, ("rock_tomb", "fall"): large, ("rollout", "orbit"): large,
        ("rock", "stream"): gem(AMBER), ("rock", "lie"): spikes((.2, .55, .9, 1), 10), ("rock", "wave"): spikes((.3, .8, 1, .8, .4), 14, small=True), ("stone_edge", "wave"): spikes((.3, .8, 1, .8, .4), 14, small=True), ("rock", "mark"): swing(),
        ("diamond_storm", "fan"): shards16(), ("diamond_storm", "hit"): gleam(ROSE), ("meteor_beam", "stream"): orbiting(), ("mighty_cleave", "mark"): cleave("4c2c18 906038 cc9c60 ecd09c fff0d0 ffffff"), ("power_gem", "fan"): gem(SAPPHIRE), ("rock_wrecker", "fall"): stone(24, "2c1c14 584030 846450 b09070 d8bc98 f8e8cc", 21, 6, 26, 9, flat=.8),
        ("salt_cure", "fly"): salt(), ("smack_down", "fly"): pebble(), ("stone_axe", "mark"): cleave(AMBER, seed=6),
    }


def icons():
    pile = Image.new("RGBA", (40, 38)); [pile.alpha_composite(stone(r, EARTH, k, 8, 14)[0][k % 8], at) for r, k, at in ((8, 5, (0, 16)), (7, 8, (20, 18)), (8.4, 3, (10, 0)))]; gems = Image.new("RGBA", (42, 42)); [gems.alpha_composite(crystal((30, 30), long, long * .4, ROSE, a, .35, tip=.5), at) for long, a, at in ((14, -.9, (0, 10)), (10, -.7, (14, -0)), (9, -1.1, (14, 14)))]
    comet = around(stone(12, "3c0c5c 7c28a8 b858e0 e098ff f8d4ff ffffff", 14, 8, 18)[0][0].resize((28, 28), 0), "6c1c94 b048d8 ec90ff ffd0ff ffffff ffffff", 1, 5, .8, 1, 3)
    return {
        "accelerock": stone(12, EARTH, 8, flat=.66)[0][1], "rock_blast": pile, "ancient_power": stone(15, EARTH, 3)[0][0], "rock_slide": pile, "diamond_storm": gems, "head_smash": over(blow(AMBER, s=46)[0][2], pad(stone(12, EARTH, 14, count=18)[0][0], 46)), "rollout": stone(16, EARTH, 14, count=18)[0][0], "meteor_beam": comet, "mighty_cleave": cleave("4c2c18 906038 cc9c60 ecd09c fff0d0 ffffff")[0][2],
        "power_gem": gem(SAPPHIRE, 17, 11)[0][1], "rock_throw": stone(13, EARTH, 5, flat=.66)[0][0], "rock_tomb": column()[0][2].crop((3, 8, 45, 58)), "rock_wrecker": stone(21, "2c1c14 584030 846450 b09070 d8bc98 f8e8cc", 21, 6, 26, flat=.8)[0][0], "salt_cure": big_salt(), "smack_down": stone(12, "4c1410 8c2c24 c45844 e89878 fcd0ac fff4e0", 12, 8, 12, long=1.2)[0][0], "stone_axe": cleave(AMBER, seed=6)[0][2], "stone_edge": spikes((1,), 1)[0][0],
    }


def big_salt():
    colours = "6878a8 a0b0d4 ccd8ee e8f0fc fafdff ffffff"; im = Image.new("RGBA", (40, 38)); sides = [((1, 0, 0), 1), ((-1, 0, 0), 1), ((0, 1, 0), 1), ((0, -1, 0), 1), ((0, 0, 1), 1), ((0, 0, -1), 1)]
    for r, at, k in ((5.6, (9, 8), 1), (4.6, (-11, 8.4), 2), (9.4, (-1, -3), 0)): im.alpha_composite(solid((40, 38), [(spun(v, .62, .7 + k, .2), d) for v, d in sides], colours, r, at, grain=.05))
    glint(im.load(), im.size, 27, 7, 4, ramp(colours)); glint(im.load(), im.size, 9, 17, 3, ramp(colours)); return im


def pad(im, w, h=None): h = h or w; out = Image.new("RGBA", (w, h)); out.alpha_composite(im, ((w - im.width) // 2, (h - im.height) // 2)); return out
