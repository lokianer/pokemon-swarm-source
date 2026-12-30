"""Part of attack_art.py: ice. Crystals with flat faces, snow, flakes, frosty breath."""
import math, random
from PIL import Image
from attack_art import TAU, ball, edged, over, ramp
from attack_art_electric import Wire, sparks
from attack_art_fire import hand, sole, teeth
from attack_art_shapes import aura, chunk, claws, cloud, cut, framed, gust, heap, loop, lump, one, painted, prism, shard, shatter, spikes, spin, turned
from attack_art_water import put, steam

ICE = "101c78 1c54cc 3c9cf4 84d4ff ccf4ff ffffff"
SNOW = "5480b4 88b4dc b4d8f0 d8eefc f0faff ffffff"
FROST = "183c90 4080d4 78b8f4 acdcff dcf4ff ffffff"
GEM = "3c2c94 6c5cd4 a094f8 c8c0ff e8e4ff ffffff"
SKIN = "183c90 3470cc 60a8f0 94d4ff c8f0ff ffffff"


def flake(r=14, s=32, turn=0.0, colours=FROST, wide=2.3):
    """A snow crystal with six branched arms."""
    wire = Wire(s, s); m = s / 2
    for k in range(6):
        a = turn + TAU * k / 6; at = lambda q, b=0.0, far=0.0: (m + math.cos(a) * r * q + math.cos(a + b) * far, m + math.sin(a) * r * q + math.sin(a + b) * far); wire.line([at(0), at(1)], wide, wide * .55)
        if r > 6: [wire.line([at(q), at(q, side, r * long)], wide * .75, .9) for q, long in ((.42, .3), (.7, .22)) for side in (-1.05, 1.05)]
    wire.line([(m - .4, m), (m + .4, m)], wide * 1.5); return wire.picture(colours)


def small(r, seed=0):
    """A tiny flake for snow that drifts."""
    s = 2 * r + 3; im = Image.new("RGBA", (s, s)); p = im.load(); c = ramp(FROST); m = r + 1
    for e in range(r + 1): [put(p, (s, s), m + a * e, m + b * e, c[5 if e < r else 3]) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))]; [put(p, (s, s), m + a * e, m + b * e, c[4]) for a, b in ((1, 1), (-1, 1), (1, -1), (-1, -1)) if e < r]
    return im


def snowburst(size=42):
    """A snowball swells and bursts into smaller ones."""
    rng = random.Random(4); bits = [(TAU * (k + rng.uniform(-.2, .2)) / 9, rng.uniform(.6, 1), rng.uniform(3.6, 6)) for k in range(9)]; cells = [ball((size, size), 9, SNOW, swirl=.6), ball((size, size), 14, SNOW, swirl=.8)]
    for i in range(4):
        im = Image.new("RGBA", (size, size)); t = i / 3
        for a, fast, r in bits: far = (6 + 11.5 * t) * fast; im.alpha_composite(ball((size, size), max(1.2, r * (1.2 - .85 * t)), SNOW, swirl=.5, seed=int(r * 10), at=(math.cos(a) * far, math.sin(a) * far * .85 + 3 * t * t)))
        p = im.load(); [put(p, im.size, size / 2 + math.cos(k * 1.9) * (9 + 10 * t), size / 2 + math.sin(k * 1.9) * (8 + 9 * t), ramp(SNOW)[5]) for k in range(9)]; cells.append(im)
    return cells, 1, 13, False, False


def breath():
    """Cold breath: puffs with crystals in them."""
    cells, *rest = steam(FROST, 5, big=.9); rng = random.Random(2)
    for i, im in enumerate(cells): t = i / 5; [im.alpha_composite(small(1 + k % 2), (max(0, min(im.width - 7, round(im.width / 2 - 3 + math.cos(k * 1.25) * (5 + 8 * t)))), max(0, min(im.height - 7, round(im.height / 2 - 3 + math.sin(k * 1.25) * (5 + 8 * t)))))) for k in range(5) if i]
    return (cells, *rest)


def rainbow(s=28, frames=6):
    """Aurora Beam: a standing ring in all colours, which run around it."""
    import colorsys
    cells = []
    for i in range(frames):
        im = Image.new("RGBA", (s, s)); p = im.load()
        for y in range(s):
            for x in range(s):
                u, v = (x + .5 - s / 2) / 6.4, (y + .5 - s / 2) / 12.6; d = math.hypot(u, v)
                if .56 < d < 1: a = (math.atan2(v, u) / TAU - i / frames) % 1; q = (d - .56) / .44; r, g, b = colorsys.hls_to_rgb(a, .9 if .35 < q < .62 else .72 if q < .8 else .55, 1); p[x, y] = (round(r * 255), round(g * 255), round(b * 255), 255)
        cells.append(edged(im, ramp("3c3484")[0]))
    return loop(cells, 14)


def rolled(r, s, seed, frames=8): return loop([lump((s, s), r, ICE, i, frames, seed, 12) for i in range(frames)])


def drift(count=6):
    """Pieces of a snow storm to choose from."""
    rng = random.Random(9); cells = []
    for k in range(count):
        im = Image.new("RGBA", (18, 18)); im.alpha_composite(flake(6.4, 18, k * .3, wide=1.7) if k % 3 == 0 else framed(small(3 - k % 2), 18, 18)); p = im.load(); [put(p, im.size, rng.uniform(1, 17), rng.uniform(1, 17), ramp(FROST)[rng.choice((4, 5))]) for _ in range(4)]; cells.append(im)
    return cells, 1, 1, False, True


def pictures():
    spear, broken = turned(shard(ICE)), shatter(ICE); fist = aura(hand(SKIN), FROST); ball_of_snow = one(ball((36, 36), 15.5, SNOW, swirl=.8))
    return {
        ("ice", "fly"): spear, ("ice", "jump"): spear, ("icicle_spear", "fan"): spear, ("ice", "hit"): shatter(ICE, 30), ("ice", "burst"): broken, ("sheer_cold", "wave"): broken, ("ice", "area"): snowburst(), ("ice", "trail"): sparks(FROST),
        ("ice", "fan"): ([flake(6.4, 16, .2, wide=1.7), prism((16, 16), 5, FROST, 1.1)], 1, 12, False, True), ("ice", "orbit"): loop([flake(14.5, 34, TAU / 6 * i / 4) for i in range(4)], 14), ("ice", "fall"): one(shard(ICE)(math.pi / 2)), ("ice", "stream"): ([framed(small(3), 12, 12), ball((12, 12), 4.2, SNOW), framed(small(2), 12, 12), ball((12, 12), 3, SNOW)], 1, 10, False, True),
        ("ice", "lie"): spikes(ICE, (.3, .6, .85, 1), speed=10), ("ice", "wave"): spikes(ICE, (.35, .8, 1, .9, .5)), ("ice", "mark"): claws(FROST), ("ice_ball", "orbit"): rolled(12, 32, 5), ("aurora_beam", "stream"): rainbow(), ("avalanche", "fall"): rolled(14, 36, 8), ("blizzard", "fan"): drift(),
        ("freeze_dry", "fly"): one(chunk((34, 34), 14.5, ICE, 5)), ("frost_breath", "stream"): breath(), ("ice_hammer", "fall"): fist, ("ice_punch", "mark"): fist, ("ice_shard", "fly"): one(prism((20, 24), 7.4, GEM)), ("ice_spinner", "area"): spin(FROST), ("icy_wind", "fan"): one(gust(SNOW)(0)),
        ("mountain_gale", "fall"): ball_of_snow, ("triple_axel", "jump"): one(cut(sole(SKIN))),
    }


def icons():
    whole = shatter(ICE)[0]; three = heap((40, 40), (small(3), 26, 2), (flake(11, 26), 0, 8), (small(2), 28, 28), (small(1), 30, 18)); fist = aura(hand(SKIN), FROST)[0]; ring = rainbow(48)[0][0]; big = [prism((22, 30), 8.4, GEM), prism((16, 20), 5.4, GEM)]
    bite = heap((40, 44), (teeth("183c90 80c0f0 e4f8ff ffffff"), 0, 0), (spikes(ICE, (1,), 40, 24)[0][0], 0, 2)); wind = gust(SNOW)(0)
    return {
        "ice_ball": lump((36, 36), 14, ICE, 1, 8, 5, 12), "aurora_beam": wide_ring(), "avalanche": lump((40, 40), 16, ICE, 0, 8, 8, 12), "mountain_gale": ball((40, 40), 16, SNOW, swirl=.8), "blizzard": three, "freeze_dry": chunk((38, 38), 16, ICE, 5), "sheer_cold": whole[1], "frost_breath": breath()[0][2], "ice_fang": bite,
        "ice_hammer": fist[0], "ice_punch": fist[1], "ice_shard": heap((34, 36), (big[1], 0, 12), (big[0], 10, 2)), "ice_spinner": spin(FROST, w=48, h=30)[0][0], "icicle_spear": shard(ICE, 46, 21, 7.4)(-1.18), "icy_wind": wind, "triple_axel": sole(SKIN),
    }


def wide_ring():
    """The ring of Aurora Beam from the front."""
    import colorsys
    im = Image.new("RGBA", (38, 38)); p = im.load()
    for y in range(38):
        for x in range(38):
            d = math.hypot(x + .5 - 19, y + .5 - 19); a = math.atan2(y - 19, x - 19) / TAU % 1
            if 11 < d < 18: q = (d - 11) / 7; r, g, b = colorsys.hls_to_rgb(a, .9 if .35 < q < .6 else .72 if q < .8 else .55, 1); p[x, y] = (round(r * 255), round(g * 255), round(b * 255), 255)
    return edged(im, ramp("3c3484")[0])
