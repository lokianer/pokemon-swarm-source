"""Part of attack_art.py: fighting. Fists, palms and feet in every colour, hard hits, balls of force, a sword and arrows."""
import math, random
from PIL import Image
from attack_art import TAU, Fire, ball, over, ramp, soft
from attack_art_electric import whirl
from attack_art_fire import blast, hand, sole
from attack_art_shapes import aura, bang, cross, cut, dots, flare, framed, gust, heap, loop, lump, one, orbs, painted, palm, shatter, spiked, thrust, turned
from attack_art_water import blade, put, steam
from fusion_art import Drawing

ORANGE = "5c1404 b43c0c f07018 ffa03c ffd088 fff4d8"
RED = "4c0818 941428 dc3038 f8685c ffac98 fff0e4"
YELLOW = "5c3400 b07404 f0b81c ffe04c fff4a4 ffffe8"
AMBER = "54280c a05c20 e49c40 fcc46c ffe4ac fffbe4"
WHITE = "3c4c80 7c90c0 b4c8ec dce8fc f4faff ffffff"
GREEN = "0c4020 1c8438 48c854 88f078 ccffb0 f8fff0"
BROWN = "341808 6c3c20 a86c40 d09c68 ecc89c fff0d8"
PLUM = "300828 701c54 b03c80 dc74a8 f8b0d0 fff0f8"
ROSE = "6c2c34 b86468 ec9c98 ffc8c0 ffe4dc ffffff"
NIGHT = "f0f4ff 14182c 242a44 3c4668 6c7ca8 c4d0f4"
HOT = "7c1804 d8480c fc8c1c ffc83c fff08c ffffec"
FORCE = "440414 8c1020 cc2830 f4584c ff9c80 fff0dc"
BLUE = "0c1c80 1c48e0 3c8cfc 80c8ff c8f0ff ffffff"
STONE = "3c3424 6c6048 a09470 c8bc94 e8dfc0 fffbe8"


def blow(solid, colours=HOT, size=36):
    """What strikes is seen first, then only how hard it hits."""
    cells, *rest = bang(colours, size); return ([framed(solid, size + 2, max(size, solid.height)), *(framed(im, size + 2, max(size, solid.height)) for im in cells[1:])], *rest)


def rising(frames=5, w=20, h=40):
    """Force that shoots out of the ground."""
    c = ramp(HOT); cells = []
    for i in range(frames): f = Fire(w, h); [f.burn(w / 2 + x, h - 5 - up, long, wide, i / frames, seed, wild=.8) for x, up, long, wide, seed in ((0, 2, h - 8, 6, 3), (-5, 0, 18, 3.4, 8), (5, 0, 22, 3.4, 13))]; cells.append(f.picture(c))
    return loop(cells, 13)


def rune(frames=6, s=38):
    """Focus Blast: a ball in a ring on which small lights run around."""
    c = ramp(AMBER); cells = []
    for i in range(frames):
        def shade(u, v): d = math.hypot(u, v); return (.55 - .012 * (u + v) + .3 * (13.4 < d < 14.6)) if 12.4 < d < 16 else None
        im = painted(s, s, shade, c); im = over(im, ball((s, s), 9.4, HOT, i, frames, 1.4))
        for k in range(4): a = TAU * (k / 4 + i / frames / 4); im.alpha_composite(ball((s, s), 3.4 if k else 4.6, HOT, swirl=.2, at=(math.cos(a) * 14, math.sin(a) * 14)))
        cells.append(im)
    return loop(cells, 12)


def rubble():
    """Stones and dust fly up."""
    cells, *rest = steam(STONE, 6, 13, .9); broken = shatter(STONE, 30, seed=9)[0]
    return ([over(im, framed(broken[min(5, i + 2)], *im.size)) if i < 4 else im for i, im in enumerate(cells)], *rest)


def star(points=8, s=38):
    """Meteor Assault: a shining star with many points."""
    def shade(u, v): a = math.atan2(v, u) / TAU * points % 1; near = abs(a - .5) * 2; edge = 17.6 * (.56 + .44 * near ** 1.5); d = math.hypot(u, v); return None if d > edge else 1.1 - d / edge * .75 - (.12 if a < .5 else 0)
    return painted(s, s, shade, YELLOW)


def arrow(s=40):
    """Triple Arrows: an arrow with a wide point, for every direction."""
    def draw(turn):
        ca, sa = math.cos(turn), math.sin(turn); d = Drawing(s, s); at = lambda f, side: (s / 2 + f * ca - side * sa, s / 2 + f * sa + side * ca); c = ramp(ORANGE); w = ramp(BROWN)
        d.path([at(-15, 0), at(10, 0)], 2.2, w[3]); d.path([at(-15, .7), at(10, .7)], .9, w[1]); d.poly([at(18, 0), at(7, -6), at(9.4, 0), at(7, 6)], c[3]); d.poly([at(18, 0), at(7, 6), at(9.4, 0)], c[2]); d.path([at(17, 0), at(9.4, 0)], 1, c[5])
        for f in (-17, -13.4, -9.8): [d.poly([at(f + 4, 0), at(f, side * 5), at(f + 2.6, side * 5), at(f + 6.2, 0)], c[4 if side < 0 else 2]) for side in (-1, 1)]
        return d.done(c[0])
    return draw


def sword():
    """Sacred Sword: a blade that shines."""
    c = ramp("2c3c74 6c84bc a8c0ec d8e8ff f4faff ffffff"); g = ramp(YELLOW); d = Drawing(26, 48); d.poly([(13, 1), (17.6, 8), (17, 32), (9, 32), (8.4, 8)], c[3]); d.poly([(13, 1), (17.6, 8), (17, 32), (13, 32)], c[2]); d.path([(13, 5), (13, 30)], 1.2, c[5]); d.path([(10.2, 9), (10.4, 30)], 1, c[4]); d.path([(4.6, 32.6), (13, 34), (21.4, 32.6)], 3.6, g[2]); d.path([(5, 32), (13, 33.2), (20, 32)], 1.2, g[4]); d.path([(13, 36), (13, 42)], 3.4, ramp(BROWN)[2]); d.oval(13, 44, 2.6, 2.4, g[3]); d.oval(12.4, 43.2, 1, 1, g[5])
    return d.done(c[0])


def globe(r=18):
    """Seismic Toss: the earth."""
    s = 2 * r + 4; im = ball((s, s), r, "0c1c60 1c48b0 3080e4 60b4fc b0e4ff ffffff", swirl=.5); p = im.load(); land = ramp("1c5c3c 38945c 74c878")
    for y in range(s):
        for x in range(s):
            u, v = (x + .5 - s / 2) / r, (y + .5 - s / 2) / r; q = u * u + v * v
            if q < .9:
                z = math.sqrt(1 - q); n = soft(math.atan2(u, z) * 2.3 + 12, v * 2.6 + 12, 5) * .65 + soft(math.atan2(u, z) * 5 + 30, v * 5 + 30, 8) * .35
                if n > .56 and (u + .38) ** 2 + ((v + .45) * 1.3) ** 2 > .05: p[x, y] = land[max(0, min(2, int(1.6 - 1.7 * u * .6 - 1.6 * v * .7)))]
    return im


def lit_hand(colours, light): return aura(hand(colours), light)
def lit_foot(colours, light): return aura(sole(colours), light)


def pictures():
    fist, kick = lit_hand(ORANGE, HOT), lit_foot(ORANGE, HOT); force = spiked(FORCE); open_hand = one(palm(ORANGE)); thorny = one(spiked(FORCE, 38)[0][1])
    return {
        **{(m, u): fist for m, u in (("fighting", "fly"), ("fighting", "fan"), ("fighting", "orbit"), ("close_combat", "fan"), ("dynamic_punch", "mark"), ("hammer_arm", "fall"), ("mach_punch", "fan"), ("rock_smash", "mark"))},
        **{(m, u): kick for m, u in (("fighting", "fall"), ("rolling_kick", "orbit"), ("axe_kick", "fall"), ("double_kick", "jump"), ("high_jump_kick", "fan"))},
        **{(m, u): force for m, u in (("fighting", "area"), ("fighting", "burst"), ("fighting", "wave"), ("final_gambit", "wave"), ("focus_punch", "hit"))},
        ("fighting", "hit"): bang(HOT, 30), ("fighting", "trail"): dots(FORCE), ("fighting", "stream"): orbs((BLUE, BLUE)), ("fighting", "lie"): rising(), ("fighting", "mark"): blow(cut(hand(ORANGE))), ("fighting", "jump"): blow(cut(sole(ORANGE))),
        ("jump_kick", "fan"): lit_foot(YELLOW, HOT), ("karate_chop", "mark"): one(palm(NIGHT, True).rotate(-90, expand=True)), ("sky_uppercut", "mark"): lit_hand(WHITE, YELLOW), ("sky_uppercut", "hit"): flare(YELLOW, 32), ("wake_up_slap", "mark"): one(palm(YELLOW)),
        ("arm_thrust", "mark"): open_hand, ("circle_throw", "orbit"): open_hand, ("submission", "fan"): open_hand, ("aura_sphere", "fly"): whirl(BLUE), ("brick_break", "mark"): one(palm(ROSE, True)), ("collision_course", "fan"): loop([lump((36, 36), 14, "641c04 b84810 f08c28 ffc050 ffe8a0 fffbe0", i, 8, 7, 14) for i in range(8)]),
        ("counter", "mark"): lit_hand(AMBER, HOT), ("cross_chop", "mark"): one(cross(HOT)), ("drain_punch", "mark"): lit_hand(GREEN, GREEN), ("dynamic_punch", "hit"): blast("fire", 8, 15, 34), ("focus_blast", "fly"): rune(), ("focus_punch", "mark"): lit_hand(RED, FORCE), ("force_palm", "mark"): aura(palm(AMBER), HOT),
        ("low_kick", "mark"): one(cut(sole(BROWN))), ("low_sweep", "mark"): one(cut(sole(PLUM))), ("meteor_assault", "stream"): one(star()), ("power_up_punch", "mark"): lit_hand(YELLOW, YELLOW), ("revenge", "mark"): lit_hand(PLUM, PLUM), ("reversal", "mark"): one(palm(RED)), ("rock_smash", "hit"): rubble(),
        ("sacred_sword", "mark"): thrust(WHITE), ("secret_sword", "fan"): blade(BLUE), ("storm_throw", "mark"): one(palm(WHITE)), ("superpower", "fan"): thorny, ("thunderous_kick", "fan"): lit_foot(YELLOW, YELLOW), ("triple_arrows", "fan"): turned(arrow()), ("triple_kick", "jump"): one(cut(sole(AMBER))),
        ("upper_hand", "fan"): one(palm(ROSE)), ("vital_throw", "mark"): one(palm(ROSE)), ("vacuum_wave", "fly"): one(gust(WHITE)(0)),
    }


def icons():
    first = lambda row: row[0][1]; fist, kick = first(lit_hand(ORANGE, HOT)), first(lit_foot(ORANGE, HOT)); thorny = spiked(FORCE, 42)[0][1]; open_hand = palm(ORANGE)
    return {
        **{m: fist for m in ("close_combat", "dynamic_punch", "hammer_arm", "mach_punch", "rock_smash")}, **{m: kick for m in ("rolling_kick", "axe_kick", "double_kick", "high_jump_kick")}, **{m: thorny for m in ("body_press", "final_gambit", "superpower")}, **{m: open_hand for m in ("arm_thrust", "circle_throw", "submission")},
        "jump_kick": first(lit_foot(YELLOW, HOT)), "karate_chop": palm(NIGHT, True).rotate(-90, expand=True), "sky_uppercut": first(lit_hand(WHITE, YELLOW)), "wake_up_slap": palm(YELLOW), "aura_sphere": whirl(BLUE, s=44)[0][0], "brick_break": palm(ROSE, True), "collision_course": lump((40, 40), 16.5, "641c04 b84810 f08c28 ffc050 ffe8a0 fffbe0", 1, 8, 7, 14),
        "counter": first(lit_hand(AMBER, HOT)), "cross_chop": cross(HOT, 46, 32), "drain_punch": first(lit_hand(GREEN, GREEN)), "flying_press": gust(RED, 46, 20, 11)(0), "focus_blast": rune()[0][0], "focus_punch": first(lit_hand(RED, FORCE)), "force_palm": first(aura(palm(AMBER), HOT)), "low_kick": sole(BROWN), "low_sweep": sole(PLUM),
        "meteor_assault": star(), "power_up_punch": first(lit_hand(YELLOW, YELLOW)), "revenge": first(lit_hand(PLUM, PLUM)), "reversal": palm(RED), "sacred_sword": sword(), "secret_sword": blade(BLUE)[0][12], "seismic_toss": globe(), "storm_throw": palm(WHITE), "thunderous_kick": first(lit_foot(YELLOW, YELLOW)),
        "triple_arrows": arrow(46)(-.78), "triple_kick": sole(AMBER), "upper_hand": palm(ROSE), "vital_throw": palm(ROSE), "vacuum_wave": gust(WHITE, 46, 20, 11)(0),
    }
