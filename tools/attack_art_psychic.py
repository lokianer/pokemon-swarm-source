"""Part of attack_art.py: psychic. Balls and stars of light, spirals that draw the eye in, rings, a bent spoon, crystals, noise."""
import math, random
from PIL import Image
from attack_art import TAU, ball, edged, over, ramp, soft
from attack_art_electric import around, sparks, whirl
from attack_art_fire import sweep, teeth
from attack_art_grass import edged_around
from attack_art_shapes import between, chunk, claws, cloud, cut, dots, flare, framed, gust, heap, loop, one, orbs, painted, ringed, sound, thrust, turned
from attack_art_water import blade, put
from fusion_art import Drawing

MIND = "64105c b42c94 f060b8 ff9cd4 ffd0ec ffffff"
HAZE = "3c1464 7434a8 b06cdc d8a4f8 f2d8ff ffffff"
DEEP = "2c0434 5c1064 94248c cc50b4 f494d8 ffe4f8"
PEARL = "7c5484 c49cc8 ecd0ec faeafa ffffff ffffff"
GOLD = "7c4c04 cc9410 fccc34 ffe874 fffcc0 ffffff"
FROST = "1c5c94 48a8d8 84dcf8 bcf4ff e8fcff ffffff"
LILAC = "48188c 8044d4 b47cfc d8b4ff f0e0ff ffffff"
BLUISH = "3c54a4 7c9cdc b0ccf8 dceaff f6faff ffffff"
SPOON = "34303c 6c6878 a4a4b4 d4d6e0 f6f8fc ffffff"


def glowing(r, colours=MIND, frames=6):
    """A ball of thought with a ring that pulses around it."""
    s = round(2 * r + 8); cells = []; c = ramp(colours)
    for i in range(frames):
        im = Image.new("RGBA", (s, s)); p = im.load(); far = r + 1.2 + 1.6 * (i / frames)
        for k in range(48): a = TAU * k / 48; (put(p, (s, s), s / 2 + math.cos(a) * far, s / 2 + math.sin(a) * far, c[3 if i < 3 else 2]) if (k + i * 2) % 12 < 8 else None)
        cells.append(over(im, ball((s, s), r, colours, i, frames, 1.2)))
    return loop(cells, 13)


def spiral(s=62, frames=8, colours=MIND, arms=2, turns=2.6, flat=.94):
    """A wide spiral that turns and draws everything in, brighter towards its middle."""
    c = ramp(colours); cells = []; m = s / 2
    for i in range(frames):
        def shade(u, v):
            v /= flat; d = math.hypot(u, v) / (m - 1.5); k = (math.atan2(v, u) / TAU * arms + turns * arms * d ** .8 - i / frames) % 1; wide = .56 - .2 * d
            if d > 1 - .07 * (soft(math.atan2(v, u) * 3 + 9, i * .4, 3)) or k > wide: return None
            q = k / wide; return (1.12 - d * .7) * (1.05 - abs(q - .42) * 1.15)
        im = painted(s, s, shade, c, edge=False); im.alpha_composite(ball((s, s), 5.4, [c[2], c[4], c[5], c[5]], swirl=0)); p = im.load()
        for k in range(7): a = TAU * (k / 7 - i / frames / 7 * 3); d = m * (1 - ((i / frames + k * .37) % 1)) * .9; put(p, (s, s), m + math.cos(a) * d, m + math.sin(a) * d * flat, c[5])
        cells.append(im)
    return loop(cells, 14)


def spoon(w=22, h=38):
    """A silver spoon, bent by thought alone."""
    c = ramp(SPOON); d = Drawing(w, h); d.ribbon([(6.4, 34), (7, 26), (9.6, 20), (9.4, 15)], (3.4, 2.6, 2.2, 2.6), c[3]); d.oval(6.4, 34, 1.9, 2, c[3]); d.ribbon([(5.8, 33), (6.4, 26), (9, 20)], (1, 1, .8), c[5]); d.oval(13, 9, 5.4, 6.8, c[2]); d.oval(12.2, 8.2, 4.2, 5.6, c[3]); d.oval(13.6, 10, 2.8, 4, c[1]); d.oval(10.8, 5.8, 1.2, 1.7, c[5]); return d.done(c[0])


def floating(): return loop([around(framed(spoon(), 34, 44), MIND, i, 4, .55, .92, 5) for i in range(4)], 10)


def heart(s=38):
    """Heart Stamp: a red seal with a heart pressed into it."""
    c = ramp("5c0418 a80c20 e42c34 ff6c60 ffb4a0 fff0e8"); disc = ball((s, s), 17, c[:5], swirl=.2)
    def shape(u, v, k): x, y = u / k, -v / k + .15; return (x * x + y * y - 1) ** 3 - x * x * y ** 3
    p = disc.load()
    for y in range(s):
        for x in range(s):
            u, v = x + .5 - s / 2, y + .5 - s / 2
            if shape(u, v, 9.4) < 0: p[x, y] = c[0] if shape(u - 1.2, v - 1.6, 9.4) >= 0 and u + v < 0 else c[4] if shape(u + 1.1, v + 1.3, 9.4) >= 0 and u + v > 0 else c[1] if v < 1 else (124, 6, 26, 255)
    [put(p, (s, s), 11 + a, 8 + b, c[5]) for a, b in ((0, 0), (1, 0), (2, -1), (-1, 1))]; return disc


def dream(s=40):
    """Dream Eater: a bubble of dreams with a small tail."""
    im = cloud(PEARL, s, s, ((-8, 1, 7), (8, 2, 6.6), (-4, -8, 7.4), (6, -7, 7), (0, 3, 8), (0, -2, 8)))[0][0]; im.alpha_composite(ball((s, s), 3.2, PEARL, swirl=.2, at=(9, 13))); im.alpha_composite(ball((s, s), 2, PEARL, swirl=.2, at=(13, 17))); return im


def hole(frames=6, s=38):
    """Hyperspace Hole: a golden ring, in it a spiral into the dark."""
    cells = []; c = ramp("100418 341050 642088 a048c4 dc94f4 ffe8ff"); g = ramp(GOLD)
    for i in range(frames):
        def shade(u, v): d = math.hypot(u, v) / 14; return None if d > 1 else .92 * d * (.35 + .65 * ((math.atan2(v, u) / TAU * 2 + 2.2 * math.log(d + .08) - i / frames) % 1 < .5)) + .02
        inside = painted(s, s, shade, c); ring = painted(s, s, lambda u, v: None if not 12.6 < math.hypot(u, v) < 18 + .7 * math.sin(math.atan2(v, u) * 6 + TAU * i / frames) else .62 - .02 * (u + v) + .3 * (abs(math.hypot(u, v) - 15) < .9), g); cells.append(over(inside, ring))
    return loop(cells, 13)


def quartz(colours, w=18, h=28):
    """A six-sided crystal with bright and dark sides."""
    c = ramp(colours); d = Drawing(w, h); m = w / 2; l, r, top, low = 2, w - 2, h * .3, h * .74; a, b = m - w * .16, m + w * .2
    d.poly([(m, 1), (l, top), (a, top + 2)], c[4]); d.poly([(m, 1), (a, top + 2), (b, top + 2)], c[5]); d.poly([(m, 1), (b, top + 2), (r, top)], c[3])
    d.poly([(l, top), (a, top + 2), (a, low + 1), (l, low)], c[3]); d.poly([(a, top + 2), (b, top + 2), (b, low + 1), (a, low + 1)], c[4]); d.poly([(b, top + 2), (r, top), (r, low), (b, low + 1)], c[2])
    d.poly([(l, low), (a, low + 1), (m, h - 1)], c[2]); d.poly([(a, low + 1), (b, low + 1), (m, h - 1)], c[3]); d.poly([(b, low + 1), (r, low), (m, h - 1)], c[1]); d.path([(a + 1.2, top + 4), (a + 1.2, low - 3)], 1, c[5]); return d.done(c[0])


def mirror(r=8.6, colours=BLUISH):
    s = round(2 * r + 4); im = painted(s, s, lambda u, v: None if not r - 3.6 < math.hypot(u, v) < r else .6 - .05 * (u + v) + .3 * (abs(math.hypot(u, v) - r + 1.7) < .6), colours); p = im.load(); back = Image.new("RGBA", (s, s)); q = back.load(); light = ramp(colours)[3][:3]
    for y in range(s):
        for x in range(s):
            u, v = x + .5 - s / 2, y + .5 - s / 2
            if math.hypot(u, v) < r - 2.6: q[x, y] = light + (200 if -1 < (u + v) < 2.4 else 95,)
    return over(back, im)


def shield(s=38):
    """Psyshield Bash: a shining dome of light."""
    im = Image.new("RGBA", (s, s)); p = im.load(); c = ramp(MIND)
    for y in range(s):
        for x in range(s):
            u, v = (x + .5 - s / 2) / 17.6, (y + .5 - s / 2) / 17.6; d = math.hypot(u, v)
            if d > 1: continue
            if d > .94: p[x, y] = c[1]
            elif d > .8: p[x, y] = c[4 if u + v < -.3 else 3 if u + v < .7 else 2]
            else: cell = abs(((u * 3.4 + v * 1.9) % 1) - .5) < .06 or abs(((-u * 3.4 + v * 1.9) % 1) - .5) < .06; p[x, y] = (c[4] if cell else c[3])[:3] + ((225 if cell else 150) if (u + .3) ** 2 + (v + .35) ** 2 > .07 else 255,)
            if (u + .34) ** 2 + ((v + .42) * 1.5) ** 2 < .035: p[x, y] = c[5]
    return im


def eye(w=44, h=34):
    """Freezing Glare: a cold eye."""
    c = ramp(FROST); im = Image.new("RGBA", (w, h)); p = im.load(); lens = lambda u, v, k: (u * u + (v + 14 * k) ** 2 < (24 * k) ** 2) and (u * u + (v - 14 * k) ** 2 < (24 * k) ** 2)
    for y in range(h):
        for x in range(w):
            u, v = x + .5 - w / 2, y + .5 - h / 2
            if not lens(u, v, 1): continue
            d = math.hypot(u, v); a = math.atan2(v, u); ray = soft(a * 5 + 20, d / 6, 3); p[x, y] = c[0] if not lens(u * 1.09, v * 1.18, 1) else (16, 28, 60, 255) if d < 2.6 or abs(u) < 1.6 and d < 6 else c[1 if d > 8 else 4 if ray > .62 else 3 if ray > .4 else 2] if d < 8.8 else c[3] if v < -4.4 else c[5]
    [put(p, (w, h), w / 2 - 4 + a, h / 2 - 4 + b, c[5]) for a in (0, 1) for b in (0, 1)]; [put(p, (w, h), w / 2 + s * (17 + k), h / 2 - 6 - k, c[4]) for s in (-1, 1) for k in range(4)]; return im


def prismatic(s=42):
    """Prismatic Laser: a clear crystal that splits the light."""
    im = chunk((s, s), 15, "3c58b0 7098e4 a4ccfc d4ecff f4fcff ffffff", 8, 7); back = Image.new("RGBA", (s, s)); p = back.load()
    for k, colour in enumerate(("ff6c6c", "ffb84c", "fff068", "7cf08c", "70c4ff", "d08cff")):
        c = ramp(colour)[0]; a = .12 + k * .2
        for q in range(70): r = 10 + q * .22; [put(p, (s, s), s / 2 + math.cos(a) * r - math.sin(a) * e, s / 2 + math.sin(a) * r + math.cos(a) * e, c) for e in (0, 1)]
    return over(back, im)


RAINBOW = ["841c2c cc3c44 fc7c74 ffb0a4 ffe0d8 ffffff", "843c0c d07820 fcb04c ffd48c fff0d0 ffffff", "7c6004 c8a414 fce048 fff08c fffcd4 ffffff", "1c6c2c 3cac48 80e87c b8f8a8 e8ffe0 ffffff", "1c5c94 48a0dc 84d4fc bcecff e8faff ffffff", "4c288c 8854d0 c094fc e0c4ff f6ecff ffffff"]


def pictures():
    thought, star, wide = glowing(6), flare(MIND, 32), spiral(); noise = sound(MIND)
    return {
        ("psychic", "fly"): thought, ("psychic", "jump"): thought, ("move psychic", "wave"): thought, ("psychic", "hit"): star, ("psychic", "burst"): flare(MIND, 38), ("expanding_force", "wave"): star, ("zen_headbutt", "mark"): star, ("psychic", "area"): wide, ("psychic", "lie"): wide, ("psychic", "trail"): dots(MIND), ("psychic", "fan"): blade(HAZE), ("psycho_cut", "fly"): blade(HAZE),
        ("psychic", "orbit"): floating(), ("psychic", "fall"): orbs(between("8c3c84 cc64b4 fc98d8 ffc4ec ffe8fa ffffff", MIND, 7)), ("extrasensory", "stream"): orbs(between("8c3c84 cc64b4 fc98d8 ffc4ec ffe8fa ffffff", MIND, 7)), ("psychic", "stream"): turned(ringed(MIND)), ("psychic", "wave"): flare(MIND, 32, 15), ("psychic", "mark"): claws(MIND, 3), ("heart_stamp", "mark"): one(heart()), ("synchronoise", "wave"): noise,
        ("dream_eater", "fly"): one(dream()), ("eerie_spell", "wave"): glowing(6.6, DEEP), ("esper_wing", "fan"): one(gust(MIND)(0)), ("freezing_glare", "stream"): orbs(between("7cb0d0 a8dcf0 d0f4fc ecfcff ffffff ffffff", FROST, 7)), ("hyperspace_hole", "fly"): hole(), ("lumina_crash", "fall"): orbs(between(PEARL, MIND, 7)), ("lumina_crash", "burst"): flare("a03c84 dc7cbc ffb8e0 ffdcf0 fff4fb ffffff", 36), ("luster_purge", "stream"): orbs(between(PEARL, BLUISH, 7)),
        ("mirror_coat", "wave"): one(mirror()), ("mist_ball", "fly"): cloud(PEARL, 34, 30), ("mystical_power", "fly"): glowing(6, DEEP), ("photon_geyser", "fall"): orbs(between("a08c3c d8c464 fcec98 fff8c4 fffee8 ffffff", GOLD, 7)), ("photon_geyser", "burst"): flare(GOLD, 38), ("prismatic_laser", "stream"): orbs(RAINBOW), ("psyblade", "mark"): thrust(MIND), ("psychic_noise", "wave"): sound(DEEP), ("psycho_boost", "fly"): whirl("1c0424 4c0c50 841c78 b83ca0 ec84d0 ffe0f8"),
        ("psyshield_bash", "fan"): one(shield()), ("psyshock", "fan"): one(quartz(MIND)), ("psystrike", "fall"): one(quartz(LILAC)), ("psystrike", "burst"): flare(LILAC, 38), ("psywave", "fan"): one(ringed(MIND)(0)), ("stored_power", "fly"): glowing(6, "842c6c c860a0 f898c8 ffc4e0 ffe8f4 ffffff"), ("twin_beam", "stream"): one(ball((11, 11), 4.6, "64081c b41828 f43c3c ff8c78 ffd4c4 ffffff", swirl=.3)),
    }


def icons():
    orb = lambda c: around(ball((40, 40), 12.6, c, swirl=1.3), c, 1, 4, .72, .95, 5); star = lambda c, k=3: flare(c, 44)[0][k]; twin = heap((40, 40), (flare(GOLD, 28)[0][1], 0, 12), (flare(GOLD, 28)[0][1], 13, 0)); gem = lambda c: heap((36, 40), (quartz(c, 15, 24), 0, 14), (quartz(c, 20, 36), 14, 0))
    return {
        "heart_stamp": heart(), "synchronoise": sound(MIND, 44, 34)[0][2], "dream_eater": dream(), "eerie_spell": orb(DEEP), "esper_wing": gust(MIND, 46, 20, 11)(0), "expanding_force": star(MIND), "zen_headbutt": star(MIND, 4), "extrasensory": star(MIND, 2), "freezing_glare": eye(), "future_sight": star(HAZE, 1), "hyperspace_hole": hole()[0][0], "lumina_crash": star("a03c84 dc7cbc ffb8e0 ffdcf0 fff4fb ffffff"), "stored_power": orb("842c6c c860a0 f898c8 ffc4e0 ffe8f4 ffffff"),
        "luster_purge": orb(BLUISH), "mirror_coat": mirror(15), "mist_ball": cloud(PEARL, 42, 36, ((-9, 2, 7.6), (9, 3, 7.4), (-4, -6, 8), (6, -5, 7), (0, 5, 8)))[0][0], "mystical_power": orb(DEEP), "photon_geyser": star(GOLD, 2), "prismatic_laser": prismatic(), "psyblade": thrust(MIND, 42)[0][2], "psychic": orb(MIND), "psychic_fangs": teeth("64105c e888c8 ffe4f4 ffffff"), "psychic_noise": sound(DEEP, 44, 34)[0][2],
        "psycho_boost": whirl("1c0424 4c0c50 841c78 b83ca0 ec84d0 ffe0f8", s=44)[0][0], "psycho_cut": blade(HAZE)[0][12], "psyshield_bash": shield(), "psyshock": gem(MIND), "psystrike": gem(LILAC), "psywave": heap((40, 40), (ringed(MIND, 40, 7.5, 18)(0), 7, 0), (ringed(MIND, 28, 5, 12, 2.8)(0), -0, 6)), "twin_beam": twin,
    }
