"""Part of attack_art.py: flying. Blades and hooks of wind, whirlwinds, feathers, wings, a bird that dives, beaks."""
import math, random
from PIL import Image
from attack_art import TAU, Fire, Glow, edged, over, ramp
from attack_art_fire import embers, flame, notes, sole, sweep
from attack_art_shapes import bang, between, cut, dart, drill, framed, gust, heap, loop, one, orbs, painted, thrust, turned, whirlwind
from attack_art_water import blade, put
from fusion_art import Drawing

WIND = "4c6ca8 88acdc b8d8f4 dcf0ff f6fcff ffffff"
SKY = "1c4c9c 3c88d8 70bcf4 a8e0ff dcf6ff ffffff"
DUSKY = "4c4484 8478bc b8b0e0 dcd8f4 f6f4ff ffffff"
BILL = "7c4404 d08410 fcc02c ffe45c fffab0 ffffff"
STEEL = "303444 646c84 989eb4 c8ceda ecf0f8 ffffff"
LAND = "0c4018 1c8428 44c83c 94f458 d8ffa0 fcfff0"


def curl(colours=WIND, frames=5, s=26):
    """Air that is torn open: hooks of wind that roll away from each other."""
    cells = []
    for i in range(frames):
        im = Image.new("RGBA", (s, s)); large = (.5, .8, 1, .85, .55)[i]; far = (0, 1.5, 3.4, 5.4, 7)[i]
        for k in range(3 if i else 1):
            a = TAU * k / 3 + .5 + i * .35; piece = gust(colours, 20, 7.6 * large, 4.4 * large)(a); im.alpha_composite(piece, (max(0, min(s - 20, round(s / 2 - 10 + math.cos(a) * far))), max(0, min(s - 20, round(s / 2 - 10 + math.sin(a) * far)))))
        cells.append(im)
    return cells, 1, 16, False, False


def fading(colours=WIND): return [cut(gust(colours, 22, r, r * .6)(0), 0) for r in (9, 7, 5)]
def trail(colours=WIND): cells = [framed(im, 20, 14) for im in fading(colours)]; return cells, 1, 11, False, False


def feather(tilt=0.0, w=40, h=18, colours=WIND):
    """A long feather with a quill and gaps in its vane."""
    c = ramp(colours); im = Image.new("RGBA", (w, h)); p = im.load()
    for y in range(h):
        for x in range(w):
            u = (x + .5) / w; q = (u - .06) / .84; bend = h / 2 + 3 * math.sin(u * 3 + .4) - 2 + tilt * (u - .5) * h; off = y + .5 - bend
            if u > .84 and abs(off) < .8: p[x, y] = c[4]; continue
            if not 0 <= q <= 1: continue
            half = 5.6 * math.sin(math.pi * min(1, q * .8 + .14)) ** .7; low = off > 0
            if abs(off) > half * (1 if low else .62) or (q * 7 + abs(off) * .16 * (1 if low else -1)) % 1 < .14 and abs(off) > half * (.45 if low else .3): continue
            p[x, y] = c[5 if abs(off) < .8 else 4 if not low else 3 if off < half * .55 else 2]
    return edged(im, c[0])


def rocking(): return loop([feather(t) for t in (-.55, -.25, .15, -.1)], 6)


def bird(s=62):
    """Dives with its wings laid back, seen from above."""
    c = ramp("24346c 6c88cc a8c4f0 d8e8ff f6faff ffffff"); d = Drawing(s, s); m = s / 2
    for side in (-1, 1):
        x = lambda v: m + side * v
        for k in range(6): d.poly([(x(7 + k * 3.2), 36 - k * 3.4), (x(11 + k * 3.4), 33 - k * 3.6), (x(12.6 + k * 3.3), 11 + k * 1.2), (x(8.6 + k * 3.2), 13 + k * 1.2)], c[1 if k % 2 else 2])
        d.poly([(x(3), 42), (x(10), 41), (x(20), 33), (x(28), 20), (x(24), 17), (x(15), 22), (x(5), 26)], c[3]); d.poly([(x(4), 40), (x(10), 39.6), (x(18), 33), (x(25), 22), (x(16), 27), (x(6), 32)], c[4]); d.path([(x(7), 38.6), (x(15), 33.6), (x(22), 25.6)], 1.2, c[5])
        d.poly([(x(0), 26), (x(5), 5 + 1), (x(8.4), 3), (x(5.4), 24)], c[2]); d.poly([(x(0), 24), (x(1.6), 2), (x(4.6), 3), (x(3.6), 24)], c[3])
    d.poly([(m - 5, 20), (m + 5, 20), (m + 6.4, 36), (m + 4, 48), (m - 4, 48), (m - 6.4, 36)], c[4]); d.poly([(m + 1.4, 20), (m + 5, 20), (m + 6.4, 36), (m + 4, 48), (m + 1.4, 48)], c[3]); d.oval(m, 48, 4.6, 5, c[4]); d.oval(m - 1, 46.4, 2.2, 3, c[5]); g = ramp(BILL); d.poly([(m - 2.4, 51.6), (m + 2.4, 51.6), (m, 58)], g[2]); [d.oval(m + e * 2.8, 49, .9, .9, c[0]) for e in (-1, 1)]
    return d.done(c[0])


def flaming(s=38):
    """Beak Blast: a glowing bill with flames that stream back, for every direction."""
    def draw(turn):
        f = Fire(s, s); m = s / 2; ca, sa = math.cos(turn), math.sin(turn); back = turn + math.pi
        for spread, long, wide, seed in ((0, 30, 5.4, 3), (.42, 23, 3.8, 8), (-.42, 23, 3.8, 13)): f.burn(m + ca * 11, m + sa * 11, long, wide, .3, seed, angle=back + spread, wild=.8, round_at=.2, grain=.8)
        g = Glow(s, s); g.line([(m + ca * q, m + sa * q) for q in (8, 11, 14, 17)], lambda t: 4.4 - 3 * t, 1); return over(f.picture(ramp("fire")), g.picture(ramp("fire")[2:], 4, grain=0))
    return draw


def hoop(colours=WIND, s=44):
    """Aeroblast: a ring of air with a curl in it."""
    ring = painted(s, s, lambda u, v: None if not 14.4 < math.hypot(u, v) < 21 else 1.05 - abs(math.hypot(u, v) - 17.4) / 3.4 * .8 + .12 * (u + v < 0), colours); return over(ring, framed(gust(colours, 28, 12, 7)(0), s, s))


def seed_shape(s=34):
    """Pluck: the bent food that is snatched away."""
    c = ramp("2c1810 643c20 a06c3c cc9c60 f0cc94 fff0d0"); d = Drawing(s, s); way = [(18, 5), (10, 9), (8, 19), (15, 27), (26, 25)]; d.ribbon(way, (7, 10, 12, 12, 8), c[2]); d.ribbon([(x - 1, y - 1.2) for x, y in way], (3.6, 6, 7.6, 7, 4), c[3]); d.ribbon([(13, 7), (7.4, 13), (7.6, 20)], (1.4, 2.4, 1.6), c[4]); d.oval(8.4, 13, .9, 1.4, c[5]); return cut(d.done(c[0]))


def pictures():
    blades, hooks, big, wing = blade(WIND), turned(gust(WIND)), whirlwind(SKY, 54, 58, 5, 13, .1, 8), sweep(WIND, 5); feathers = rocking(); hit = bang(BILL, 30)
    return {
        ("flying", "fly"): blades, ("air_cutter", "fan"): blades, ("air_slash", "fly"): blades, ("flying", "hit"): curl(), ("flying", "jump"): curl(), ("flying", "area"): big, ("flying", "burst"): whirlwind(SKY, 34, 38), ("hurricane", "fall"): big, ("flying", "trail"): trail(), ("flying", "fan"): hooks, ("flying", "orbit"): whirlwind(WIND, 32, 34), ("flying", "wave"): whirlwind(WIND, 32, 34),
        ("flying", "fall"): one(bird()), ("flying", "stream"): turned(gust(WIND, 24, 10.5, 6.2)), ("flying", "lie"): feathers, ("acrobatics", "jump"): feathers, ("brave_bird", "trail"): feathers, ("flying", "mark"): wing, ("wing_attack", "mark"): wing, ("aerial_ace", "mark"): thrust(WIND), ("aeroblast", "stream"): one(gust(DUSKY, 26, 11.5, 7)(0)),
        ("beak_blast", "fan"): turned(flaming()), ("beak_blast", "trail"): embers(), ("bleakwind_storm", "fan"): whirlwind(SKY, 26, 30), ("brave_bird", "fan"): one(gust(SKY)(0)), ("chatter", "wave"): notes("6c3404 e09810 ffdc40 fffbc8"), ("dragon_ascent", "fan"): flame(LAND, 7, (32, 42), 9), ("drill_peck", "mark"): drill(STEEL), ("drill_peck", "hit"): hit, ("pluck", "hit"): hit,
        ("dual_wingbeat", "mark"): sweep(DUSKY, 9), ("gust", "fly"): whirlwind(WIND, 26, 30), ("oblivion_wing", "stream"): orbs(between("8c2c50 c45880 f090ac ffbccc ffe4ec ffffff", "40082c 7c1848 b82c64 e05c88 ff9cb8 ffe8f0", 7)), ("peck", "mark"): one(dart(BILL)), ("pluck", "mark"): one(dart(BILL)),
    }


def icons():
    plume = feather(-.5, 46, 24); funnel = lambda c, w=38, h=44: whirlwind(c, w, h)[0][1]; wing = heap((46, 46), (sweep(WIND, 5)[0][1], 0, 0))
    return {
        "acrobatics": plume, "brave_bird": plume, "fly": plume, "aerial_ace": thrust(WIND, 42)[0][2], "aeroblast": hoop(), "air_cutter": blade(WIND)[0][12], "air_slash": blade(WIND)[0][12], "beak_blast": flaming(46)(-.78), "bleakwind_storm": funnel(SKY), "bounce": sole(WIND), "chatter": notes("6c3404 e09810 ffdc40 fffbc8")[0][3], "dragon_ascent": flame(LAND, 7, (38, 50), 11.5)[0][2], "drill_peck": drill(STEEL, s=44, long=36, wide=12.5)[0][0],
        "dual_wingbeat": sweep(DUSKY, 9)[0][1], "gust": funnel(WIND), "hurricane": funnel(SKY, 44, 46), "sky_drop": heap((46, 42), (gust(WIND, 30, 13, 7.6)(0), 0, 0), (gust(SKY, 30, 13, 7.6)(math.pi), 15, 11)), "oblivion_wing": orbs(["40082c 7c1848 b82c64 e05c88 ff9cb8 ffe8f0"], 12)[0][0], "peck": dart(BILL, 42, 22), "pluck": seed_shape(), "sky_attack": gust(SKY, 46, 20, 11)(0), "wing_attack": wing,
    }
