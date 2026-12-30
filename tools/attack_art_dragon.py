"""Part of attack_art.py: dragons. Fire in blue and violet, meteors, scales, tails, beams of many colours."""
import math
from PIL import Image
from attack_art import TAU, ball, edged, over, ramp, soft
from attack_art_electric import orb, whirl
from attack_art_fire import blast, blaze, embers, flame, meteor, plume
from attack_art_forms import beads, blow, chop, claws, coil, crescent, gleam, hammer, scale
from attack_art_shapes import whirlwind
from attack_art_water import pulse, tail
from fusion_art import Drawing

DRAGON = "1c1070 4028cc 6860f8 98a8ff d0e0ff ffffff"
SOLID = "181058 3c30b0 6460e8 949cfc c8d4ff ffffff"
DEEP = "0c1c78 1454d8 1ca4f8 5ce0ff c4f8ff ffffff"
ROSE = "7c1450 cc3488 ff68a8 ffa0c8 ffd8e8 ffffff"


def dart():
    """Dragon Darts: a small ghostly dragon shoots ahead, its flat head first, the tail thins out behind."""
    c, h, g = ramp("10201c 2c5450 4c8478 7cb8a4 b8e8d4 f0fff8"), ramp("501018 a82838 ec5c60"), ramp("ffe860 201408 ffffff"); cells = []
    for i in range(4):
        w = math.sin(TAU * i / 4); d = Drawing(40, 26); d.ribbon([(20, 14), (13, 15 + w), (7, 13 - w * 1.4), (1.6, 15 + w * 1.6)], (9, 6.6, 4, 1), c[2]); d.ribbon([(19, 12.6), (13, 13.8 + w), (7, 12.2 - w * 1.4)], (4.4, 3, 1.4), c[3]); d.poly([(16, 18), (19, 23.4), (22, 17.6)], c[1]); d.poly([(12, 17), (13, 21.6), (16.4, 17)], c[1])
        d.poly([(24, 8.4), (15, 1.6), (20.6, 11)], h[1]); d.poly([(23, 8), (17, 3.6), (20.8, 9.6)], h[2]); d.poly([(29, 7.6), (22.4, 1), (25.4, 9.4)], h[1]); d.poly([(18, 9), (28, 7), (38.6, 13), (38, 15.4), (27, 19.4), (18, 18)], c[2]); d.poly([(19, 9.6), (28, 7.8), (37, 12.8), (27, 13.4), (19, 13)], c[3]); d.path([(22, 9.6), (28, 8.8), (33, 11)], 1.2, c[4]); d.path([(28, 16.4), (37.6, 14.6)], .8, c[0])
        d.oval(28.6, 11.8, 2.4, 2.4, g[0]); d.oval(29.3, 11.9, 1.2, 1.6, g[1]); cells.append(d.done(c[0]))
    return cells, 1, 12, True, False


def snack():
    """Order Up: a small fish on a ball of rice."""
    c, r = ramp("5c1404 b83408 f46820 ff9c50 ffd0a0 fff4e4"), ramp("6c6880 b8b8cc e4e8f4 ffffff"); d = Drawing(30, 30)
    for x, y in ((9, 23), (14, 24.6), (19, 24), (12, 20.6), (17, 20.8), (22, 21.6)): d.oval(x, y, 3.6, 3, r[1]); d.oval(x - .5, y - .8, 2.7, 2, r[2]); d.oval(x - 1, y - 1.4, 1, .8, r[3])
    d.poly([(19, 13), (26, 5.4), (24.6, 11.6), (28, 17), (20, 17.4)], c[2]); d.path([(21, 14), (25, 8.6)], .9, c[4]); d.path([(22, 15.6), (26, 15.6)], .9, c[1]); d.ribbon([(5, 15.4), (11, 13), (17, 13.8), (22, 15)], (6, 11.6, 10, 5), c[2]); d.ribbon([(5, 13.8), (11, 11.2), (17, 12)], (3, 6, 3.6), c[3]); d.poly([(9, 8.6), (13, 3.8), (17, 8.8)], c[1])
    for x in (12, 15.6, 19): d.path([(x, 9.6), (x + 1.2, 13), (x + .2, 17)], 1.1, c[4])
    d.oval(6.8, 13.6, 1.8, 1.8, r[3]); d.oval(6.3, 13.7, .9, 1, c[0]); d.path([(3, 17), (6, 17.4)], .8, c[0]); return d.done(c[0])


def core():
    """Core Enforcer: a green eye of light with smaller lights that circle in it."""
    c = ramp("0c3c1c 1c7830 38b848 78e868 c8ffa8 ffffff"); s = 46; im = Image.new("RGBA", (s, s)); p = im.load()
    for y in range(s):
        for x in range(s):
            d = math.hypot(x + .5 - s / 2, y + .5 - s / 2); a = math.atan2(y - s / 2, x - s / 2)
            if d < 22: p[x, y] = c[4 if 19 < d < 20.6 else 2 if d > 17.6 else 3 if abs(d - 12.4 - .6 * math.sin(a * 6)) < .8 else 1 if soft(x / 3, y / 3, 4) > .45 else 0]
    edged(im, c[0]); im.alpha_composite(ball((s, s), 7, c, swirl=.5)); [im.alpha_composite(ball((s, s), r, c, swirl=.4, at=(math.cos(a) * 12.4, math.sin(a) * 12.4))) for a, r in ((-2.2, 4.4), (.1, 3), (1.4, 3.6), (2.7, 2.6), (-.9, 2.6))]; return im


PINK, GREEN, ICE, MAGENTA, SKY = "a0205c e85898 ff94c4 ffc4e0 ffecf4 ffffff", "0c4c1c 1c9430 48d850 90fc80 d8ffc8 ffffff", "2c4cb0 5c88ec 90b8ff c4dcff ecf4ff ffffff", "6c0440 c01470 f43c98 ff80bc ffc8e0 ffffff", "0c3090 1c68dc 3ca0ff 80ccff d0f0ff ffffff"


def pictures():
    fire, small = flame(DRAGON), plume(DRAGON); plates = [scale(SOLID, TAU / 2 * i / 6) for i in range(6)], 1, 11, True, False
    return {
        ("dragon", "fly"): fire, ("dragon", "stream"): fire, ("dragon_breath", "fan"): flame(DRAGON, 11, (26, 36), 7.6), ("dragon", "orbit"): fire, ("dragon", "hit"): small, ("dragon", "wave"): small, ("dragon", "area"): blaze(DEEP), ("dragon", "lie"): blaze(DRAGON, big=.86), ("dragon", "trail"): embers(DRAGON), ("dragon", "fan"): whirlwind(DRAGON, 36, 42),
        ("dragon", "fall"): meteor(4, DRAGON, "100830 281c70 443cb0 6c70e8 a4b8ff"), ("dragon", "burst"): blast(DRAGON, 6, 13, 42, "140c30 2c2458 504888"), ("dragon", "mark"): claws(DRAGON), ("dragon_claw", "mark"): claws(DRAGON), ("dragon", "jump"): blow(DRAGON), ("breaking_swipe", "mark"): tail(SOLID),
        ("eternabeam", "stream"): beads(PINK), ("core_enforcer", "stream"): beads(GREEN), ("dragon_energy", "stream"): beads(ICE), ("dynamax_cannon", "stream"): beads(MAGENTA), ("fickle_beam", "stream"): beads(SKY), ("clanging_scales", "wave"): plates, ("scale_shot", "fan"): plates, ("dragon_darts", "fly"): dart(),
        ("dragon_pulse", "stream"): pulse(4, DRAGON), ("dragon_rush", "fan"): blaze(DRAGON), ("dragon_tail", "mark"): ([coil(SOLID)], 1, 12, False, False), ("dual_chop", "mark"): ([chop(SOLID)], 1, 12, False, False), ("glaive_rush", "fan"): crescent(DRAGON), ("order_up", "fly"): ([snack()], 1, 12, False, False), ("roar_of_time", "stream"): orb(6.6, DRAGON, count=5, glow=4),
        ("spacial_rend", "fan"): crescent(ROSE), ("spacial_rend", "hit"): gleam(ROSE, 32), ("twister", "fan"): whirlwind(DRAGON, 26, 32),
    }


def icons():
    rings = Image.new("RGBA", (40, 40)); [rings.alpha_composite(pulse(4, DRAGON)[0][0].resize((22 - 5 * k, 40 - 10 * k), 0), (17 - 9 * k, 5 * k)) for k in (2, 1, 0)]; beam = lambda colours: orb(11, colours, count=5)[0][1]; pair = Image.new("RGBA", (34, 34)); pair.alpha_composite(scale(SOLID, .7), (0, 7)); pair.alpha_composite(scale(SOLID), (11, 0))
    return {
        "eternabeam": beam(PINK), "breaking_swipe": tail(SOLID)[0][2].crop((14, 4, 62, 54)), "clanging_scales": pair, "scale_shot": scale(SOLID), "core_enforcer": core(), "draco_meteor": meteor(1, DRAGON, "100830 281c70 443cb0 6c70e8 a4b8ff")[0][0].crop((2, 18, 50, 64)), "dragon_breath": flame(DRAGON, 3, (38, 50), 11.5)[0][1], "dragon_claw": claws(DRAGON, s=44)[0][1], "dragon_darts": dart()[0][0],
        "dragon_energy": beam(ICE), "dragon_hammer": hammer(SOLID, "2c1c50 5c4090 8c6cc4 bca0f0 e4d0ff ffffff").crop((8, 3, 58, 52)), "dragon_pulse": rings, "dragon_rush": blaze(DRAGON)[0][3], "dragon_tail": coil(SOLID), "dual_chop": chop(SOLID), "dynamax_cannon": beam(MAGENTA), "fickle_beam": beam(SKY), "glaive_rush": crescent(DRAGON, 46, 1, 21, way=-math.pi / 2)[0][0], "order_up": snack(),
        "roar_of_time": whirl("180c60 3c24c0 6c60f8 a8b4ff e0ecff ffffff", s=44)[0][0], "spacial_rend": crescent(ROSE, 46, 1, 21, way=-math.pi / 2)[0][0], "twister": whirlwind(DRAGON, 36, 44)[0][0],
    }
