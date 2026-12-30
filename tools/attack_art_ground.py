"""Part of attack_art.py: ground. Mud, dust, bones, cracks that throw up earth, a drill, sand, and the green force of the land."""
import math, random
from PIL import Image
from attack_art import TAU, Fire, ball, edged, over, ramp, soft, tidy
from attack_art_fire import hand
from attack_art_shapes import aura, cut, drill, framed, heap, loop, lump, one, painted, paw, shard, spikes, turned, whirlwind
from attack_art_water import drop, put, splash, steam
from fusion_art import Drawing

EARTH = "2c140c 643018 a0582c d08c4c f0c484 fff0cc"
CLAY = "3c100c 842c1c c0502c e88454 fcbc90 fff0dc"
MUD = "24120c 4c2c18 7c4c28 ac7440 d8a870 f8e4bc"
DUST = "6c4828 a07848 cca470 e8cc9c fae8c8 fffbf0"
SAND = "5c4024 a47c4c d4b07c f0d8a8 fff0d0 ffffff"
BONE = "4c3c40 9c8c88 d0c4b8 f0e8dc fffcf4 ffffff"
LAND = "0c4018 1c8428 44c83c 94f458 d8ffa0 fcfff0"
HOT = "7c2c04 d07014 fcac2c ffd868 fff4b8 ffffff"
IRON = "6c2404 c0500c f4882c ffbc64 ffe4b0 ffffff"


def dust(colours=DUST, size=34, speed=13, seed=4):
    """A cloud of dust bursts open, rolls outwards and thins out."""
    rng = random.Random(seed); c = ramp(colours); puffs = [(TAU * k * .381966, .18 + .82 * math.sqrt(k / 13) * rng.uniform(.85, 1.1), rng.choice((3.4, 4.6, 6.2))) for k in range(14)]; stones = [(rng.uniform(0, TAU), rng.uniform(.6, 1.1)) for _ in range(12)]; m = size / 2; cells = []
    for i in range(6):
        im = Image.new("RGBA", (size, size)); t = i / 5; far = m * (.3, .55, .68, .74, .8, .84)[i]; large = (.75, 1.1, 1.05, .95, .8, .6)[i]
        for a, f, r in sorted(puffs, key=lambda q: math.sin(q[0]) * q[1]): im.alpha_composite(ball((size, size), r * large, [c[1], c[2], c[3], c[4], c[5]], swirl=.5, seed=int(r * 9), at=(math.cos(a) * far * f, math.sin(a) * far * f * .82 - 2 * t)))
        p = im.load()
        if i > 2:
            for y in range(size):
                for x in range(size):
                    if soft(x / 2.6 + 40, y / 2.6 + i * .4, seed) < .17 * (i - 2): p[x, y] = (0, 0, 0, 0)
        im = tidy(im); p = im.load()
        for k, (a, f) in enumerate(stones): d = m * .96 * f * (1 - (1 - t) ** 2); (drop(p, im.size, m + math.cos(a) * d, m + math.sin(a) * d * .8 - 4 * math.sin(math.pi * t), c, 2 if k % 3 == 0 and i < 4 else 1) if i else None)
        cells.append(im)
    return cells, 1, speed, False, False


def geyser(colours=EARTH, seed=3, w=34, h=36, speed=16):
    """The ground breaks open: a jagged fountain of earth, clods fly up and fall back."""
    rng = random.Random(seed); c = ramp(colours); low = h - 4; clods = [(rng.uniform(-1, 1), rng.uniform(.6, 1.1), rng.uniform(1.4, 2.8)) for _ in range(13)]; jets = [(k, rng.uniform(.75, 1)) for k in range(-3, 4)]; cells = []
    for i in range(6):
        high = (.35, 1, .92, .62, .3, 0)[i] * (h - 6); im = Image.new("RGBA", (w, h))
        if high:
            def shade(u, v):
                best = None
                for k, share in jets:
                    long = high * share * (1 - .15 * abs(k)); q = (low - (v + h / 2)) / max(1, long)
                    if not 0 <= q <= 1: continue
                    off = u - k * 1.6 - k * .26 * q * long; half = 3.4 * (1 - q) ** .7 * (1, 1, .95, .8, .7)[i]; n = soft(u / 1.5 + 20, q * long / 3.6 + i * .9, seed)
                    if abs(off) > max(.5, half) or i > 1 and n < .1 * i * q + .04 * i - .1: continue
                    best = max(best or 0, 1.05 - q * .9 - .05 * abs(k) + .7 * (n - .5))
                return best
            im = painted(w, h, shade, c)
        p = im.load(); t = (i + .3) / 6
        for x, up, r in clods:
            if not i: break
            px, py = w / 2 + x * w * .46 * t ** .6, low - (74 * up * t - 74 * t * t) * h / 40
            if py < low + 2: im.alpha_composite(ball((7, 7), r * (1.15 - .5 * t), [c[1], c[1], c[2], c[3], c[4]], swirl=0), (max(0, min(w - 7, round(px - 3.5))), max(0, min(h - 7, round(py - 3.5)))))
        [put(p, (w, h), w / 2 + e, low + (abs(e) < 7), c[1 + (e % 3 == 0)]) for e in range(-8, 9) if i < 4 and (e * 7) % 5]
        cells.append(im)
    return cells, 1, speed, False, False


def bone(angle, s=34, long=11.5, colours=BONE):
    c = ramp(colours); d = Drawing(s, s); ca, sa = math.cos(angle), math.sin(angle); at = lambda f, e: (s / 2 + f * ca - e * sa, s / 2 + f * sa + e * ca); up = -1 if ca > -.2 else 1
    d.path([at(-long, 0), at(long, 0)], 4.6, c[2]); [d.oval(*at(end * (long + 1), side * 2.7), 3.1, 3.1, c[2]) for end in (-1, 1) for side in (-1, 1)]; lift = lambda q, k=1.0: (q[0] - .5 * k, q[1] - .8 * k)
    d.path([lift(at(-long, 0)), lift(at(long, 0))], 2.6, c[4]); [d.oval(*lift(at(end * (long + 1), side * 2.7)), 2, 2, c[4]) for end in (-1, 1) for side in (-1, 1)]; [d.oval(*lift(at(end * (long + 1), side * 2.7), 1.4), .8, .8, c[5]) for end in (-1, 1) for side in (-1, 1)]
    return d.done(c[0])


def twirl(frames=6, s=38, wind=True):
    """A bone that whirls around, with a stroke of air behind both ends."""
    cells = []
    for i in range(frames):
        a = math.pi * i / frames - .8
        def shade(u, v): d = math.hypot(u, v); b = (a - math.atan2(v, u)) % math.pi / math.pi; thick = 4.4 * (1 - b / .62); return None if b > .62 or b < .06 or not 17.6 - thick < d < 17.6 else 1 - b * 1.3
        back = painted(s, s, shade, "2c50a4 5890dc 8cc8f8 c8ecff f0fbff ffffff", edge=False) if wind else Image.new("RGBA", (s, s)); cells.append(over(back, framed(bone(a), s, s)))
    return loop(cells, 18)


def stream_of_sand(colours, s=40):
    """Sand that is thrown: many grains, dense at the front, for every direction."""
    c = ramp(colours)
    def draw(turn):
        ca, sa = math.cos(turn), math.sin(turn); rng = random.Random(5); im = Image.new("RGBA", (s, s)); p = im.load()
        for y in range(s):
            for x in range(s):
                u, v = x + .5 - s / 2, y + .5 - s / 2; f, side = u * ca + v * sa, -u * sa + v * ca; q = (17 - f) / 34
                if not 0 <= q <= 1: continue
                half = 5.4 * math.sqrt(max(0, 1 - (1 - q / .16) ** 2)) if q < .16 else 5.4 + 3.6 * (q - .16); n = soft(side / 1.35 + 30, f / 5.2 + 30, 4); fine = soft(x / 1.1 + 7, y / 1.1 + 7, 9)
                if abs(side) < half and n * .7 + fine * .3 > .2 + .4 * q: p[x, y] = c[max(1, min(5, int(5.6 - q * 3.2 - abs(side) / half * 1.3 + (n - .5) * 2.4)))]
        for _ in range(16): f, side = rng.uniform(-18, 12), rng.uniform(-8, 8); put(p, (s, s), s / 2 + f * ca - side * sa, s / 2 + f * sa + side * ca, c[rng.choice((2, 3, 4))])
        return tidy(im)
    return draw


def mound(w=42, h=24):
    """Dig: a heap of earth that is pushed up on the way."""
    im = Image.new("RGBA", (w, h)); c = ramp(CLAY); rng = random.Random(2); some = ((7, 18, 3.4), (12, 16, 4.6), (19, 13.6, 5.6), (27, 11.4, 6.6), (34, 13.6, 6), (15, 19.4, 3.6), (23, 18.4, 4.6), (31, 18.6, 4.6), (37.4, 18.8, 3.4))
    for k, (x, y, r) in enumerate(some): im.alpha_composite(lump((16, 16), r * w / 42, CLAY, k, 8, k + 2, 8), (max(0, min(w - 16, round(x * w / 42 - 8))), max(0, min(h - 16, round(y * h / 24 - 8)))))
    p = im.load(); [drop(p, (w, h), rng.uniform(w * .45, w - 2), rng.uniform(0, h * .22), c, 2 if k % 3 == 0 else 1) for k in range(7)]; return im


def horseshoe():
    """High Horsepower: an iron shoe with nails."""
    c = ramp(IRON); d = Drawing(34, 38); way = [(9.4, 34), (6.4, 25), (6, 15), (11, 7.4), (17, 5.2), (23, 7.4), (28, 15), (27.6, 25), (24.6, 34)]; d.ribbon(way, (5.4, 7, 7.4, 7.4, 7.4, 7, 5.4), c[2]); d.ribbon([(x - .8, y - .8) for x, y in way], (2.4, 3.4, 3.8, 3.8, 3.8, 3, 2.2), c[3]); d.ribbon([(5.4, 22), (5.2, 15), (10, 7.4), (16, 5)], (1, 1.4, 1.4, 1), c[5])
    for x, y in ((7.6, 28.4), (6.4, 21.4), (8.4, 13.6), (13.6, 7.6), (20.4, 7.6), (25.6, 13.6), (27.6, 21.4), (26.4, 28.4)): d.oval(x, y, 1.1, 1.1, c[0])
    return cut(d.done(c[0]))


def mudball(r, frames=6): s = round(2 * r + 8); return loop([over(muck(s, r, i, frames), clods(s, r, i / frames)) for i in range(frames)], 11)


def clods(s, r, t):
    im = Image.new("RGBA", (s, s)); p = im.load(); c = ramp(MUD); [drop(p, (s, s), s / 2 + math.cos(TAU * (k / 4 + t / 4)) * (r + 1.8), s / 2 + math.sin(TAU * (k / 4 + t / 4)) * (r + 1.8), c, 2 if k % 2 else 1) for k in range(4)]; return im


def stamp(colours=MUD):
    """What strikes is a paw, then only dust is left."""
    cells, *rest = dust(DUST, 34, 18); return ([framed(paw(colours), 36, 36), *(framed(im, 36, 36) for im in cells[1:5])], *rest)


def pictures():
    clod = loop([lump((18, 18), 6.4, CLAY, i, 6, 3, 8) for i in range(6)]); cloud, small = dust(size=34), dust(MUD, 30, seed=6); club, up = twirl(), geyser(LAND, w=24, h=26)
    return {
        ("ground", "fly"): clod, ("ground", "hit"): splash(CLAY, 5, 16, .5), ("ground", "area"): cloud, ("ground", "trail"): dots_of_earth(), ("ground", "lie"): dots_of_earth(), ("ground", "fan"): turned(stream_of_sand(SAND)), ("ground", "orbit"): loop([bone(math.pi * i / 6 - .4) for i in range(6)], 16), ("ground", "fall"): mudball(15),
        ("ground", "burst"): dust(EARTH, 34, 12, 7), ("ground", "stream"): geyser(), ("ground", "wave"): small, ("bulldoze", "wave"): small, ("ground", "mark"): stamp(), ("ground", "jump"): club, ("bone_club", "mark"): club, ("bone_rush", "jump"): club, ("magnitude", "wave"): dust(DUST, 30, 13, 9), ("magnitude", "hit"): cloud, ("fissure", "wave"): cloud,
        ("mud_bomb", "fly"): mudball(9.6), ("dig", "fan"): one(mound()), ("drill_run", "fan"): drill(DUST), ("earth_power", "wave"): geyser("4c1804 943c0c dc7420 fcb44c ffe49c fffff0", w=24, h=26), ("headlong_rush", "fan"): aura(hand(DUST), DUST), ("high_horsepower", "fan"): one(horseshoe()), ("lands_wrath", "wave"): up, ("lands_wrath", "hit"): geyser(LAND, 5, 28, 30),
        ("precipice_blades", "wave"): spikes(EARTH, (.35, .8, 1, .9, .5)), ("sandsear_storm", "fan"): whirlwind(SAND, 26, 30), ("scorching_sands", "fan"): one(stream_of_sand(HOT)(0)), ("stomping_tantrum", "mark"): one(paw(DUST)), ("thousand_arrows", "fan"): turned(shard(LAND)), ("thousand_waves", "wave"): splash(LAND, big=.72),
    }


def dots_of_earth():
    c = ramp(EARTH); return [ball((9, 9), r, [c[0], c[1], c[2], c[3]], swirl=.3) for r in (2.8, 2.1, 1.5)], 1, 9, False, False


def icons():
    three = heap((40, 38), (lump((22, 22), 8.6, CLAY, 0, 6, 3, 8), 0, 10), (lump((18, 18), 7, CLAY, 2, 6, 5, 8), 20, 0), (lump((18, 18), 6.6, CLAY, 4, 6, 8, 8), 18, 19)); club = twirl(s=42)[0][5]
    return {
        "bone_club": club, "bone_rush": heap((46, 40), (bone(-.8, 34), 0, 5), (bone(-.8, 34), 11, 0)), "magnitude": dust()[0][1], "mud_bomb": mudball(13)[0][0], "bulldoze": dust(MUD, 38, seed=6)[0][2], "dig": mound(46, 26), "drill_run": drill(DUST, s=44, long=36, wide=12.5)[0][0], "earth_power": geyser("4c1804 943c0c dc7420 fcb44c ffe49c fffff0", w=40, h=44)[0][1], "fissure": fissure(),
        "headlong_rush": aura(hand(DUST), DUST)[0][1], "high_horsepower": horseshoe(), "lands_wrath": geyser(LAND, w=40, h=44)[0][1], "mud_shot": three, "precipice_blades": spikes(EARTH, (1,), 40, 34)[0][0], "sandsear_storm": whirlwind(SAND, 34, 40)[0][0], "scorching_sands": stream_of_sand(HOT)(0), "stomping_tantrum": paw(DUST), "thousand_arrows": shard(LAND, 46, 21, 7.4)(-1.18), "thousand_waves": splash(LAND)[0][2],
    }


def fissure(w=44, h=36):
    """The ground tears open, light comes from the depth."""
    c = ramp(EARTH); hot = ramp(HOT); im = painted(w, h, lambda u, v: None if (u / 21) ** 2 + (v / 14) ** 2 > 1 + .3 * (soft(u / 3 + 9, v / 3 + 9, 4) - .6) else .25 + .5 * soft(u / 4 + 20, v / 2.4 + 20, 6) - v * .012, c); p = im.load()
    for x in range(3, w - 3):
        q = (x - 3) / (w - 7); mid = h / 2 + 4.5 * (soft(q * 6 + 3, 1, 7) - .5) * 2 - 1; wide = 5.2 * math.sin(math.pi * q) ** .8 * (.6 + .7 * soft(q * 9 + 5, 4, 3))
        for y in range(h):
            d = y + .5 - mid
            if abs(d) < wide and p[x, y][3]: p[x, y] = c[0] if abs(d) > wide - 1.2 else hot[1 if d < -wide * .2 else 2 if d < wide * .3 else 3 if d < wide * .6 else 4]
            elif 0 <= d - wide < 1.2 and p[x, y][3]: p[x, y] = c[4]
    return im


def muck(s, r, i, frames):
    """Wet earth: dull, with lumps and one gloss."""
    im = ball((s, s), r, MUD.rsplit(" ", 1)[0], i, frames, .5); p = im.load(); c = ramp(MUD)
    for y in range(s):
        for x in range(s):
            u, v = (x + .5 - s / 2) / r, (y + .5 - s / 2) / r; q = u * u + v * v
            if q > .84: continue
            z = math.sqrt(1 - q); a = soft(u / (.5 + z * .5) * 3.4 + 20, v * 3.4 + 20 + 4 * i / frames, 6, 24); b = soft((u + .16) / (.5 + z * .5) * 3.4 + 20, (v + .2) * 3.4 + 20 + 4 * i / frames, 6, 24); tone = c.index(p[x, y]) if p[x, y] in c else 2; p[x, y] = c[max(1, min(4, tone + (1 if a - b > .1 else -1 if a - b < -.1 else 0)))]
    [put(p, (s, s), s / 2 - r * .42 + a, s / 2 - r * .5 + b, c[5]) for a, b in ((0, 0), (1, 0), (2, 0), (0, 1))]; return im
