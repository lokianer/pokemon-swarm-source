"""Part of type_effects.py: pictures of the normal attacks that are drawn here, in the style of the fused attacks, in place of those of the games.

Each of the PARTS has pictures(), (type or move, part of the attack): (cells, directions, pictures per second, loops, varied), and icons(),
move: picture. What a move shows stays what it was, only light, colours and detail are those of the fused attacks. This file has what they share:
glowing things are made of many soft points of heat whose sum is cut into tones, solid things are shaded facets with light in their cracks."""
import importlib, math, random
from PIL import Image

PARTS = ("attack_art_fire", "attack_art_water", "attack_art_electric", "attack_art_grass", "attack_art_rock", "attack_art_ghost", "attack_art_dragon", "attack_art_ice", "attack_art_fighting", "attack_art_poison", "attack_art_ground", "attack_art_flying", "attack_art_psychic", "attack_art_bug", "attack_art_dark", "attack_art_steel", "attack_art_fairy", "attack_art_normal")
TAU = math.tau
# From the dark edge to the bright core.
HEAT = {
    "fire": "7a1408 d0300a f4680e ffa41e ffdc50 fffbd8", "blue": "1a1470 3432d0 4a74f8 6cb4ff b0e6ff f8ffff", "envy": "3a0c3c 7c1c64 b83a80 e2709c f8b0b8 fff0ec",
    "pink": "6e0c58 b81c84 ec48a8 ff84c4 ffc0de fff4fb", "crimson": "56081c a80e2a e02c3a ff6450 ffa88c fff0dc", "gold": "7a4204 bc7806 e8aa10 ffd23c ffee90 fffff0",
    "violet": "2c0c5c 5c22a0 8c48d8 b684f4 dcc0ff fcf4ff", "smoke": "2a2024 44363a 645458 88787a b0a2a0 d8ccc8",
}


def ramp(name): return [tuple(int(c[i:i + 2], 16) for i in (0, 2, 4)) + (255,) for c in HEAT.get(name, name).split()]


SHARES = (.22, .2, .2, .17, .13, .08)


class Glow:
    """Heat for every pixel. Points add up, so that near ones melt together and lone ones stay small."""
    def __init__(self, w, h): self.w, self.h = w, h; self.heat = [0.0] * (w * h)
    def add(self, x, y, r, heat=1.0, flat=1.0):
        for py in range(max(0, int(y - r * flat)), min(self.h, int(y + r * flat) + 2)):
            for px in range(max(0, int(x - r)), min(self.w, int(x + r) + 2)):
                far = ((px + .5 - x) ** 2 + ((py + .5 - y) / flat) ** 2) / (r * r)
                if far < 1: self.heat[py * self.w + px] += heat * (1 - far) ** 2
        return self
    def line(self, points, wide, heat=1.0):
        """Along points, `wide` and `heat` are numbers or functions of the share of the way."""
        n = len(points) - 1
        for i, (x, y) in enumerate(points): t = i / max(1, n); self.add(x, y, wide(t) if callable(wide) else wide, heat(t) if callable(heat) else heat)
        return self
    def picture(self, colours, top=6, least=.12, shares=SHARES, grain=.35, seed=1):
        """Tones by rank: every tone covers its share of the shape, so nothing turns into one white lump. `top`: the hottest tone, less when it cools."""
        im = Image.new("RGBA", (self.w, self.h)); p = im.load()
        warm = {i: h * (1 - grain + 2 * grain * soft(i % self.w / 3.4, i // self.w / 3.4, seed)) for i, h in enumerate(self.heat) if h > least}
        ranked = sorted(warm, key=warm.get); n = len(ranked); limits = [sum(shares[:k + 1]) / sum(shares[:top]) for k in range(top)]
        for k, i in enumerate(ranked): p[i % self.w, i // self.w] = colours[next((j for j, l in enumerate(limits) if (k + .5) / n < l), top - 1)]
        return tidy(im)


def spot(x, y, seed):
    n = (x * 374761393 + y * 668265263 + seed * 2147483647) & 0xffffffff; n = (n ^ n >> 13) * 1274126177 & 0xffffffff; return ((n ^ n >> 16) & 0xffff) / 65535


def soft(x, y, seed, again=0):
    """Smooth noise from 0 to 1, which repeats after `again` steps downwards."""
    i, j = math.floor(x), math.floor(y); u, v = x - i, y - j; u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v); k, m = (j % again, (j + 1) % again) if again else (j, j + 1)
    return (spot(i, k, seed) * (1 - u) + spot(i + 1, k, seed) * u) * (1 - v) + (spot(i, m, seed) * (1 - u) + spot(i + 1, m, seed) * u) * v


class Fire:
    """Tongues that lick upwards, or in any other direction. Loops without a seam: the noise moves on by its own length."""
    def __init__(self, w, h): self.w, self.h = w, h; self.heat = [-1.0] * (w * h)
    def burn(self, x, y, long, wide, t, seed, angle=-math.pi / 2, wild=1.0, round_at=.24, grain=1.0, hot=1.0):
        """From its foot at (x, y): `long` pixels high, `wide` to both sides, `t` from 0 to 1 is where the loop stands, `wild` how torn it is."""
        ax, ay = math.cos(angle), math.sin(angle)
        for i in range(self.w * self.h):
            px, py = i % self.w + .5 - x, i // self.w + .5 - y; v = (px * ax + py * ay) / long; s = -px * ay + py * ax
            if not -.32 < v < 1.25: continue
            s += wild * wide * .34 * max(0, v) * math.sin(v * 5.5 - t * TAU + seed); fat = math.sqrt(max(0, 1 - ((round_at - v) / (round_at + .12)) ** 2)) if v < round_at else max(0, 1 - (v - round_at) / (1.12 - round_at)) ** .75
            if fat <= .02: continue
            u = abs(s) / (wide * fat); n = .65 * soft(s / (2.6 * grain) + 40, v * long / (5.2 * grain) + t * 4, seed, 4) + .35 * soft(s / (1.5 * grain) + 9, v * long / (2.6 * grain) + t * 8, seed + 7, 8)
            heat = (1 - u ** 1.7) * (1.02 - .62 * max(0, v)) - (.22 + .95 * max(0, v)) * wild * (1 - n) * .95 + .12
            self.heat[i] = max(self.heat[i], heat * hot)
        return self
    def picture(self, colours, cuts=(.0, .13, .29, .47, .65, .82)):
        im = Image.new("RGBA", (self.w, self.h)); p = im.load()
        for i, heat in enumerate(self.heat):
            tone = sum(heat >= c for c in cuts)
            if tone: p[i % self.w, i // self.w] = colours[tone - 1]
        return tidy(im)


def tidy(im):
    """Takes away pixels that stand alone."""
    p = im.load(); w, h = im.size
    for at in [(x, y) for y in range(h) for x in range(w) if p[x, y][3] and not any(p[x + i, y + j][3] for i in (-1, 0, 1) for j in (-1, 0, 1) if (i or j) and 0 <= x + i < w and 0 <= y + j < h)]: p[at] = (0, 0, 0, 0)
    return im


def over(*layers):
    im = layers[0].copy()
    for layer in layers[1:]: im.alpha_composite(layer)
    return im


def arc(x, y, r, start, end, flat=1.0, steps=40): return [(x + math.cos(start + (end - start) * i / steps) * r, y + math.sin(start + (end - start) * i / steps) * r * flat) for i in range(steps + 1)]


def rock(size, r, angle, seed, colours, lit, count=11, light=(-.5, -.68, .54)):
    """A lump of boulders that turns, `lit` glows in the gaps between them."""
    rng = random.Random(seed); w, h = size; im = Image.new("RGBA", size); p = im.load(); points = []
    while len(points) < count:
        v = [rng.gauss(0, 1) for _ in range(3)]; n = math.sqrt(sum(c * c for c in v)); v = [c / n for c in v]
        if all(sum(a * b for a, b in zip(v, u)) < .72 for u, _ in points): points.append((v, rng.uniform(.4, .56)))
    ca, sa = math.cos(angle), math.sin(angle); balls = [((v[0] * ca - v[1] * sa) * .58, (v[0] * sa + v[1] * ca) * .58, v[2] * .58, big) for v, big in points] + [(0, 0, 0, .56)]
    for py in range(h):
        for px in range(w):
            x, y = (px + .5 - w / 2) / r, (py + .5 - h / 2) / r; seen = sorted(((z + math.sqrt(big * big - (x - bx) ** 2 - (y - by) ** 2), k) for k, (bx, by, z, big) in enumerate(balls) if (x - bx) ** 2 + (y - by) ** 2 < big * big), reverse=True)
            if not seen: continue
            z, k = seen[0]; bx, by, bz, big = balls[k]; nx, ny, nz = (x - bx) / big, (y - by) / big, (z - bz) / big
            if lit and k == len(balls) - 1 or len(seen) > 1 and z - seen[1][0] < .05: p[px, py] = lit[2 if z > .5 else 1] if lit else colours[1]; continue
            shade = .6 * (nx * light[0] + ny * light[1] + nz * light[2]) + .4 * (x * light[0] + y * light[1] + max(0, z) * light[2]); p[px, py] = colours[max(1, min(len(colours) - 1, int((shade * .85 + .2) * len(colours))))]
    return edged(im, colours[0])


def ball(size, r, colours, i=0, frames=1, swirl=1.0, seed=3, squash=1.0, at=(0, 0)):
    """A shining ball in which something flows: lit from the upper left, with a light rim on the other side."""
    w, h = size; im = Image.new("RGBA", size); p = im.load(); c = ramp(colours) if isinstance(colours, str) else colours; n = len(c)
    for py in range(h):
        for px in range(w):
            x, y = (px + .5 - w / 2 - at[0]) / r, (py + .5 - h / 2 - at[1]) / r / squash; q = x * x + y * y
            if q > 1: continue
            z = math.sqrt(1 - q); flow = soft(y * 1.7 + x * .8 + 10, (x - y * .4) * 1.6 / (.5 + z * .6) + 4 * i / frames + 20, seed, 4) - .5
            shade = .3 + .55 * (-.5 * x - .62 * y + .6 * z) + .7 * swirl * flow + (.34 if q > .62 and x * .6 + y * .75 > .5 else 0); p[px, py] = c[-1] if (x + .38) ** 2 + ((y + .45) * 1.3) ** 2 < .035 else c[max(1, min(n - 1, int(shade * n)))]
    return edged(im, c[0])


def edged(im, colour):
    """The outermost pixels get dark, the size stays."""
    p = im.load(); w, h = im.size
    for at in [(x, y) for y in range(h) for x in range(w) if p[x, y][3] and any(not (0 <= x + i < w and 0 <= y + j < h) or not p[x + i, y + j][3] for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1)))]: p[at] = colour
    return im


def pictures():
    made = {}
    for name in PARTS: made.update(importlib.import_module(name).pictures())
    return made


def icons():
    made = {}
    for name in PARTS: made.update(importlib.import_module(name).icons())
    return made
