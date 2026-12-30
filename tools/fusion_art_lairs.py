"""More pictures of fused attacks for fusion_art.py: the stone dragon, the hydra, the dragon's eye and the dragon fist.

All of them are drawn by this file, nothing comes from the games. The stone dragon lies like a heap of rock under wings of slate,
the hydra lifts three thin necks with fins out of violet water, the eye looks out between lids of scales, the fist flies inside a
dragon of fire that winds around its arm. The grounds are a cracked cave floor with a hoard, a swamp, a patch of large scales and
the scorched trace of a long body."""
import functools, math, pathlib, sys
from PIL import Image, ImageDraw

sys.dont_write_bytecode = True
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from fusion_art import lerp, noise, outlined, ramp, smooth
from fusion_art_tree import Field, put, tidy
from fusion_art_spirits import soft, veil
from fusion_art_glow import clamp
from fusion_art_shade import stage
from fusion_art_dragons import blank, glint, strand, under
from fusion_art_drakes import drawn
from fusion_art_fists import Shape, fist_parts, placed

TAU = math.tau
NONE = (0, 0, 0, 0)
WHITE = (255, 255, 255, 255)
FLAT = .72           # the ground is seen from above at an angle: this much as high as wide

STONE = ramp("1e1a1c 46403c 6e6658 968c74 bcb290 e0d8b4")
GREY = ramp("1c1c22 3c3e46 5c6068 80848a a6aaac ccd0cc")
SLATE = ramp("10121c 262e40 3e4a5e 5c6c80 8898a8 c0ccd4")
MOSS = ramp("143014 2c5c1c 4c8c28 80bc3c b8e468")
EMBER = ramp("6c1c04 d85408 ffa01c ffe478 fffcd8")
CAVE = ramp("120e14 2c242c 453a40 5e5254 7c6e66")
COIN = ramp("5c3404 a86c0c e4a81c ffd848 fff8b0")
JEWELS = (ramp("4c0418 c81430 ff6c6c ffd8d0"), ramp("04402c 109c58 5ce89c d8ffe4"), ramp("0c2470 2864d8 70b4ff dcf0ff"))
SCALE = ramp("1c0c34 3c1c64 643494 9054c0 bc84e4 e4c0fc")
THROAT = ramp("2c3408 687810 a8b820 dce048 f8fca0")
VENOM = ramp("1c3c08 3c7c0c 78c414 c0f040 f0ffa8")
BOG = ramp("1c0c2c 34185c 502c8c 7448b8 a070dc")
ISLE = ramp("10281c 1c4c24 34782c 60a438 a0d058")
LID = ramp("10102c 20245c 343c8c 5060b8 7c90dc b4c8f8")
HORN = ramp("2c2010 6c5428 a88c48 dcc880 fcf4c8")
IRIS = ramp("38042c 8c0c58 d81c84 ff5c8c ffa85c ffe070 fffcc8")
BEAM = ramp("5c0844 c01c84 ff58a0 ffa878 ffe888 fffce0")
BLAZE = ramp("54080c b41810 f04818 ff9428 ffd850 fff8c0")
ARMOUR = ramp("1c1418 4c3830 846850 bc9c70 e8d098 fff8d8")
SOOT = ramp("120c0c 261816 3c2620 58382a")


def ease(v): v = clamp(v); return v * v * (3 - 2 * v)
def frac(v): return v - math.floor(v)
def turn(x, y, a): c, s = math.cos(a), math.sin(a); return x * c - y * s, x * s + y * c


def dot(p, size, x, y, colour):
    if 0 <= x < size[0] and 0 <= y < size[1]: p[x, y] = colour


def rubble(p, size, cx, half, high, tones, seed, moss=0.0):
    """A low ragged heap of broken stone that things stand in."""
    w, h = size
    for x in range(max(0, int(cx - half)), min(w, int(cx + half) + 1)):
        e = abs(x + .5 - cx) / half
        if e >= 1: continue
        top = h - 1 - high * (1 - e * e) ** .7 * (.45 + 1.0 * soft(x / 4.5 + seed, seed * 3.1, seed)); foot = h - 1 - (round(noise(x // 2, seed) * 2.4) if e > .5 or noise(x // 3, seed + 1) < .3 else 0)
        for y in range(max(0, round(top)), foot + 1):
            q = y - round(top); v = soft(x / 3.2 + seed, y / 2.2, seed + 2)
            c = tones[0] if q == 0 and noise(x // 2, seed + 4) > .2 or y == foot else tones[4] if q == 1 and v > .3 else tones[3] if q < 2 + 4 * v and v > .3 else tones[1] if v < .34 else tones[2]
            if moss and q in (0, 1) and soft(x / 6 + seed, 2, seed + 7) < moss: c = MOSS[3 if q == 1 else 1]
            p[x, y] = c


# Slate ----------------------------------------------------------------------------------------------------------------------------
def slab(im, root, angle, long, wide, seed, tones=SLATE, dim=0, cut=None, moss=0.0, hot=False):
    """A plate of slate that stands on `root` and points along `angle`: a long shard with a slanted end, layered along its length.
    `cut`: (how far along, how steep, how far the upper piece has slid, how far it has fallen)."""
    if long < 3: return im
    w, h = im.size; c, s = math.cos(angle), math.sin(angle); k = wide / 2
    shape = [(-2, -k * .62), (long * (.55 + .1 * noise(seed, 1)), -k), (long, -k * (.5 - .3 * noise(seed, 2))), (long * .95, k * .1), (long * (.66 + .1 * noise(seed, 3)), k * .92), (-2, k * .62)]
    mask = Image.new("L", (w, h)); ImageDraw.Draw(mask).polygon([(root[0] + x * c - y * s, root[1] + x * s + y * c) for x, y in shape], fill=255)
    box = mask.getbbox()
    if not box: return im
    m = mask.load(); p = im.load(); base = 2 + int(noise(seed, 4) * 1.6) - dim; piece, q = blank(w, h)
    for y in range(box[1], box[3]):
        for x in range(box[0], box[2]):
            if not m[x, y]: continue
            dx, dy = x + .5 - root[0], y + .5 - root[1]; u = dx * c + dy * s; v = -dx * s + dy * c
            rim = x == 0 or y == 0 or x == w - 1 or y == h - 1 or not (m[x - 1, y] and m[x + 1, y] and m[x, y - 1] and m[x, y + 1])
            if rim: t = 0
            else:
                lit = not m[max(0, x - 2), y] or not m[x, max(0, y - 2)] or not m[max(0, x - 1), max(0, y - 1)]
                layer = frac(v / 2.7 + noise(seed, 5)) < .3 and noise(int(u / 9), int(v / 2.7 + 9), seed) > .2
                t = base + (2 if lit else 0) - (1 if layer else 0) + (1 if soft(u / 9 + seed, v / 4, seed) > .66 else 0) - (1 if not m[min(w - 1, x + 2), min(h - 1, y + 2)] else 0)
                t = max(1, min(5 if lit else 4, t))
            col = tones[t]
            if moss and t and u < long * .8 and soft(x / 5 + seed, y / 4, seed + 3) < moss * (1.2 - u / long): col = MOSS[2 if t < 3 else 3]
            if cut:
                edge = u - cut[0] * long - v * cut[1]          # the slanted cut it breaks along
                if hot and abs(edge) < .8 and not rim: col = tones[0]
                if edge > 0 and (cut[2] or cut[3]):
                    tx, ty = x + round(cut[2] * (1 if cut[1] > 0 else -1)), y + round(cut[3])
                    if 0 <= tx < w and 0 <= ty < h: q[tx, ty] = col
                    continue
            p[x, y] = col
    im.alpha_composite(piece)
    return im


RIDGE = ((11, 23, -.34, 13, 0), (22, 39, -.2, 15, 1), (35, 60, -.04, 17, 2), (48, 44, .16, 15, 3), (60, 26, .34, 13, 4))          # where a plate stands, its length, how it leans, its width


@functools.lru_cache(None)
def slate_wing(frame):
    """Plates of slate shoot out of the ground in a row like the ridge on a dragon's back, then break along slanted cuts and fall."""
    w, h = 72, 72; size = (w, h); im, p = blank(w, h)
    rise = (.3, .66, .92, 1.08, 1, 1, 1, 1, .98, .5, .22)[frame]; broke = max(0, frame - 6)
    for x0, long, lean, wide, j in sorted(RIDGE, key=lambda r: abs(r[0] - 35), reverse=True):
        late = clamp(rise * 1.25 - abs(x0 - 35) * .008) if frame < 3 else rise
        cut = (.42 + .2 * noise(j, 1, 3), 1.6 if j % 2 else -1.6, (0, 3, 7, 9, 14)[broke] if broke else 0, (0, 2, 11, 15, 30)[broke] if broke else 0) if frame >= 5 else None
        slab(im, (x0, h - 3), -TAU / 4 + lean, long * late if frame < 9 else long * (cut[0] - .08) * (1 if frame == 9 else .55), wide if frame < 9 else wide * (1.1 if frame == 9 else 1.0), 20 + j, cut=cut if frame < 9 else None, hot=frame in (5, 6))
    if frame == 3:          # the hit: their rims flash
        for y in range(1, h - 1):
            for x in range(1, w - 1):
                if p[x, y][3] and p[x, y] != SLATE[0] and (not p[x - 1, y - 1][3] or p[x - 1, y][:3] == SLATE[0][:3] and not p[x - 2, y][3]): p[x, y] = WHITE
    back, bp = blank(w, h)
    g = (.5, .8, 1, 1.08, 1, 1, 1, 1, 1, 1, .85)[frame]
    rubble(bp, size, 35, 33 * g, 7.5 * g, STONE, 4)
    for j in range(8 if frame < 4 or frame >= 7 else 0):          # chips that fly up when it comes and when it breaks
        step = frame + 1 if frame < 4 else frame - 6; a = math.radians(-160 + j * 20 + 14 * noise(j, 7)); far = (7 + step * 6.5) * (.6 + .7 * noise(j, 2)); x, y = int(35 + math.cos(a) * far * 1.5), int(h - 12 + math.sin(a) * far * 1.6 + step * step * 1.3)
        if not (2 < x < w - 4 and 2 < y < h - 4): continue
        for i, k, c in ((0, 0, SLATE[4]), (1, 0, SLATE[3]), (0, 1, SLATE[2]), (1, 1, SLATE[1]), (-1, 0, SLATE[0]), (-1, 1, SLATE[0]), (0, 2, SLATE[0]), (1, 2, SLATE[0]), (0, -1, SLATE[0]), (1, -1, SLATE[0]), (2, 0, SLATE[0]), (2, 1, SLATE[0])): bp[x + i, y + k] = c
    out = under(back, im) if frame < 9 else under(im, back)
    if frame == 10: out = Image.composite(out, Image.new("RGBA", size), out.getchannel("A").point(lambda v: 170 if v else 0)); out.putalpha(out.getchannel("A").point(lambda v: 170 if v else 0))
    return tidy(out, 3)


# Stone dragon ---------------------------------------------------------------------------------------------------------------------
BODY, BELLY_, NECK, HEAD, JAW, HORN_, LEG, TAIL = 1, 2, 3, 4, 5, 6, 7, 8


def stone_pose(wake, ph=0.0, live=False):
    """It lies on its belly, the tail around its side. `wake`: from asleep, head on its paw, to head up."""
    w, h = 136, 112; f = Field(w, h); nod = math.sin(ph) * 2.5 if live else 0; breath = math.sin(ph) * .7 if live else 0
    def n(a, b): return (lerp(a[0], b[0], wake), lerp(a[1], b[1], wake))
    strand(f, [(47, 99), (30, 102), (14, 100), (7, 92), (11, 84), (18, 83)], [8, 6.5, 5, 3.6, 2.4, 1.0], 1, TAIL, 10)
    strand(f, [(38, 90), (52, 84 - breath), (70, 84 - breath), (84, 89)], [14, 17 + breath, 16 + breath, 13], 2, BODY, 10)
    strand(f, [(44, 100), (56, 97), (60, 104), (72, 106)], [9, 8, 5, 4], 3.4, LEG, 8)          # the hind leg, folded
    shoulder = (86, 90)
    neck = [shoulder, n((98, 92), (95, 72 + nod * .3)), n((107, 96), (100, 54 + nod * .7)), n((113, 97), (104, 42 + nod))]
    strand(f, neck, [12.5, 10.5, 9, 8], 3, NECK, 10)
    hx, hy = neck[-1]; tilt = lerp(.12, .16 + (.1 * math.sin(ph + 1) if live else 0), wake)
    def head(x, y): a, b = turn(x, y, tilt); return (hx + a, hy + b)
    gape = (1.5 + 3.5 * max(0, math.sin(ph - .8))) if live else .6
    strand(f, [head(-3, -1), head(7, -2), head(16, 0), head(23, 2.5)], [8.6, 7.8, 5.6, 4.0], 5, HEAD, 8)
    strand(f, [head(0, 5), head(9, 5.5 + gape * .5), head(20, 6 + gape)], [4.6, 3.8, 2.4], 4, JAW, 8)
    for (a, b, c), r in ((((-2, -6), (-11, -10), (-19, -9)), 3.0), (((2, -7), (-5, -14), (-12, -17)), 2.6), (((-4, 3), (-11, 4), (-15, 8)), 2.2)): strand(f, [head(*a), head(*b), head(*c)], [r, r * .7, .5], 5.5, HORN_ + 16 * int(r * 3))
    strand(f, [(88, 96), (100, 102), (114, 105), (121, 104)], [7, 6, 5, 3.6], 4.5, LEG + 16, 8)          # the forearm it rests on
    return f, head, neck


WINGS = ((-2.86, 46, 15, 0), (-2.45, 54, 17, 1), (-2.0, 50, 16, 2), (-1.55, 38, 13, 3))          # where a plate of the near wing points when it is spread, its length, its width


@functools.lru_cache(None)
def stone_dragon(frame):
    """A heap of mossy rock breaks open and is a sleeping dragon. It lifts its head, its eyes glow, its wings of slate move, then it
    lies down and is stone again."""
    w, h = 136, 112; size = (w, h); live = 4 <= frame < 10; ph = TAU * (frame - 4) / 6 if live else 0
    wake = (0, 0, .35, .78, 1, 1, 1, 1, 1, 1, .4, 0)[frame]; dead = frame in (0, 11); grey = (1, .7, .35, .1, 0, 0, 0, 0, 0, 0, .5, 1)[frame]
    f, head, neck = stone_pose(wake, ph, live); mossy = lerp(.3, .52, grey)
    def tone(x, y, i, t):
        kind = f.id[i] % 16; run = f.t[i]; facet = soft(x / 6.5 - y / 12, y / 4.6 + x / 14, 6); crack = noise(x // 2 + y // 4, y // 2, 4) < .07
        tones = GREY if dead or noise(x // 3, y // 3, 2) < grey else STONE
        if kind == HORN_: return tones[5 if t == 4 else 1 if t == 1 else 4 if run > 55 else 3]
        if kind in (NECK, BODY, TAIL) and run * (.1 if kind == BODY else .14) % 1 < .12 and f.d[i] < -1.2 and not dead: return tones[1]          # the seams between its plates
        c = (0, 1, 2, 3, 5)[t]
        if t == 2 and facet > .62: c = 3
        elif t == 3 and facet > .58: c = 4
        elif t == 2 and facet < .24 or crack and t > 1: c -= 1
        if t >= 3 and kind in (BODY, NECK, TAIL, HEAD, LEG) and soft(x / 7 + 3, y / 5, 9) < mossy and (t == 4 or f.d[i] > -5): return MOSS[4 if t == 4 else 3 if facet > .4 else 2]
        if frame == 1 and abs(soft(x / 9, y / 7, 12) - .5) < .03 and t > 0: return EMBER[3]          # it cracks
        return tones[c]
    im = drawn(f, tone, STONE[0]); p = im.load()
    spread = (0, 0, .3, .75, 1, 1, 1, 1, 1, 1, .4, 0)[frame]; beat = math.sin(ph - .6) * .16 if live else 0; root = (74, 78)
    back, bp = blank(w, h)
    for a, long, wide, j in WINGS[1:3]:          # the far wing
        slab(back, (root[0] + 9, root[1] - 3), lerp(-2.95 + j * .06, a + .34 - beat * .7, spread), long * lerp(.62, .82, spread), wide * .9, 40 + j, dim=1, moss=mossy * .5 if grey > .3 else 0)
    im = under(im, back); p = im.load()
    for a, long, wide, j in WINGS:
        slab(im, root, lerp(-3.05 + j * .1, a + beat * (1.2 - j * .2), spread), long * lerp(.66, 1, spread), wide, 30 + j, moss=mossy * (.9 if grey > .3 else .45))
    strand_ = Field(w, h); strand(strand_, [(66, 86), (74, 78), (80, 80)], [5.5, 6.5, 5], 1, BODY)          # the shoulder the plates grow out of
    im = drawn(strand_, lambda x, y, i, t: (MOSS[3] if t == 4 and mossy > .4 else (GREY if dead else STONE)[(0, 1, 2, 3, 5)[t]]), STONE[0], im); p = im.load()
    ex, ey = head(9, -3); ex, ey = round(ex), round(ey)
    if not dead and frame != 1:
        glow = live or frame == 3
        for i in range(-3, 4):
            for j in range(-2, 2):
                if abs(i) + abs(j) * 1.5 < 4: dot(p, size, ex + i, ey + j, STONE[0])
        if glow:
            for i, j, c in ((-1, 0, EMBER[1]), (0, 0, EMBER[3]), (1, 0, EMBER[4]), (2, 0, EMBER[2]), (0, -1, EMBER[1]), (1, -1, EMBER[2]), (0, 1, EMBER[0]), (1, 1, EMBER[1]), (3, 0, EMBER[0])): dot(p, size, ex + i, ey + j, c)
            if frame in (5, 8): dot(p, size, ex + 1, ey - 2, EMBER[2]); dot(p, size, ex + 3, ey - 1, EMBER[1])
        else: dot(p, size, ex, ey, STONE[2]); dot(p, size, ex + 1, ey, STONE[2])
        nx, ny = head(22, 0); dot(p, size, round(nx), round(ny), STONE[0]); dot(p, size, round(nx) + 1, round(ny), STONE[0])
        for j in range(4):          # teeth of rock
            x, y = head(11 + j * 3.6, 4.2 + j * .5); x, y = round(x), round(y)
            if 1 < x < w - 2 and 1 < y < h - 3 and p[x, y - 1][3]: p[x, y] = STONE[5]; p[x, y + 1] = STONE[4] if j % 2 == 0 else p[x, y + 1]
    for j, (x, y) in enumerate(((122, 106), (118, 107), (75, 108))):          # claws
        for k in range(3): dot(p, size, x + k * 2 - (0 if j < 2 else 2), y + (k % 2), STONE[5]); dot(p, size, x + k * 2 + 1 - (0 if j < 2 else 2), y + 1, STONE[0])
    heap, hp = blank(w, h)
    rubble(hp, size, 66, 62, 8, GREY if dead else STONE, 3, moss=.42); im.alpha_composite(heap); p = im.load()
    if frame in (1, 2, 10):          # shards of its shell
        for j in range(10):
            a = math.radians(-170 + j * 17 + 12 * noise(j, 7)); step = 1 if frame == 1 else 2; far = (16 + step * 13) * (.6 + .6 * noise(j, 2)); x, y = int(66 + math.cos(a) * far * 1.7), int(84 + math.sin(a) * far * 1.2 + step * step * 1.5)
            if not (2 < x < w - 4 and 2 < y < h - 4): continue
            for i, k, c in ((0, 0, GREY[4]), (1, 0, GREY[3]), (0, 1, GREY[2]), (1, 1, GREY[1]), (2, 0, GREY[1] if j % 2 else None), (2, 1, GREY[0] if j % 2 else None), (-1, 0, GREY[0]), (-1, 1, GREY[0]), (0, 2, GREY[0]), (1, 2, GREY[0]), (0, -1, GREY[0]), (1, -1, GREY[0])):
                if c: put(p, size, x + i, y + k, c, True)
    return tidy(im)


# Cave floor with a hoard ----------------------------------------------------------------------------------------------------------
HEAPS = ((-6, 4, 32, 110), (-58, -14, 21, 56), (52, 22, 23, 64), (28, -36, 18, 40))          # heaps of coins: where, how far they spill, how many coins
GLOW = ramp("2c0a0a 5c1408 98300c d86414 ffac30")


@functools.lru_cache(None)
def lair_floor(size, seed):
    """Per pixel: (how far from the middle 0..1, the slab it belongs to or -1, how deep in a gap 0..1 or -1 on a slab)."""
    w, h = size; mx, my = w / 2, h / 2; stones = []
    for j in range(-2, 3):
        for i in range(-3, 4): stones.append((mx + (i + (j % 2) * .5) * 37 + (noise(i, j, seed) - .5) * 22, my + j * 31 + (noise(i, j, seed + 1) - .5) * 17))
    out = []
    for y in range(h):
        for x in range(w):
            dx, dy = (x + .5 - mx) / 102, (y + .5 - my) / 73; q = math.hypot(dx, dy) / (.95 + .05 * math.sin(math.atan2(dy, dx) * 3 + seed))
            if q > 1.06: out.append((q, -1, -1)); continue
            wx = x + 9 * (soft(x / 19, y / 15, seed + 2) - .5) + 3 * (soft(x / 5, y / 4, seed + 4) - .5); wy = y + 8 * (soft(x / 17 + 5, y / 13, seed + 3) - .5) + 3 * (soft(x / 5 + 3, y / 4, seed + 5) - .5)
            near = sorted((math.hypot(wx - sx, (wy - sy) * 1.25), k) for k, (sx, sy) in enumerate(stones))[:2]
            gap = (near[1][0] - near[0][0]) / 2; wide = 1.3 + 1.9 * soft(x / 23, y / 17, seed + 6)
            for hx, hy, far, _ in HEAPS: wide += 3.2 * clamp(1 - math.hypot(x - mx - hx, (y - my - hy) * 1.3) / far)
            sx, sy = stones[near[0][1]]; whole = math.hypot((sx - mx) / 102, (sy - my) / 73) < .86 + .1 * noise(near[0][1], 5, seed)          # at the rim whole slabs are missing
            deep = 1 - gap / wide if gap < wide else -1
            if not whole or deep >= 0 and q > .9: out.append((q, -1, -1)); continue
            out.append((q, near[0][1], deep))
    return out


@functools.lru_cache(None)
def lair_coins(size, seed):
    """Where the coins and gems lie, the far ones first: (x, y, how far from the middle of the floor, kind)."""
    w, h = size; mx, my = w / 2, h / 2; floor = lair_floor(size, seed); out = []
    for k, (hx, hy, far, count) in enumerate(HEAPS):
        for j in range(count * 2):
            a = noise(j, k, seed + 7) * TAU; r = noise(j, k, seed + 8) ** 1.5 * far; x, y = int(mx + hx + math.cos(a) * r), int(my + hy + math.sin(a) * r * .7)
            if not (2 < x < w - 5 and 2 < y < h - 4): continue
            cell = floor[y * w + x]
            if cell[1] < 0 or cell[0] > .9: continue
            if r > far * .5 and cell[2] < .2: continue          # further out they lie in the gaps only
            kind = 1 + (j // 37 % 2) if j % 37 == 5 and r < far * .6 else 0
            out.append((x, y, cell[0], kind))
    return sorted(out, key=lambda c: (c[1], c[0]))


@functools.lru_cache(None)
def lair_web(frame, size=(208, 150), seed=5):
    """The floor of a cave from above: large slabs of dark rock with wide gaps, warm light comes up through them. The hoard has spilled
    out of the gaps: heaps of single gold coins, a few red and green gems."""
    grown, beat, fade = stage(frame, 5, 3); w, h = size; floor = lair_floor(size, seed); im, p = blank(w, h); reach = min(1.0, grown) * 1.02; n = w * h
    warm = (.25, .55, .85)[beat] if beat is not None else -1
    for y in range(h):
        for x in range(w):
            q, slab_, gap = floor[y * w + x]
            if slab_ < 0 or q > reach: continue
            if fade and soft(x / 8 + 3, y / 6, seed + 11) < .24 * fade: continue
            if gap >= 0:          # light from below
                hot = clamp(1 - abs(q - warm) / .3) if warm >= 0 else .3 if grown <= 1 and q > reach - .3 else 0; v = soft(x / 4.5, y / 3.5, seed + 9)
                c = GLOW[0] if gap < .34 else GLOW[1] if gap < .62 or fade else GLOW[min(4, 2 + (hot > .35 and gap > .8) + (hot > .7 and v > .45))]
                if fade == 2: c = veil(GLOW[0], 170)
            else:
                up = floor[max(0, (y - 2) * w + x - 2)]; low = floor[min(n - 1, (y + 2) * w + x + 2)]; low1 = floor[min(n - 1, (y + 1) * w + x + 1)]
                facet = soft(x / 9 - y / 17, y / 6 + x / 19, seed + 12 + slab_); v = soft(x / 3.1, y / 2.6, seed + 8); base = 2 + (noise(slab_, 3, seed) > .55)
                if low1[2] >= 0 or low1[1] < 0: c = GLOW[0] if low1[2] >= 0 and fade == 0 else CAVE[0]          # the edge the light catches from below
                elif up[2] >= 0 or up[1] != slab_: c = CAVE[4]
                elif low[2] >= 0 or low[1] != slab_: c = CAVE[1]
                else: c = CAVE[min(4, base + 1) if facet > .68 else base - 1 if facet < .26 or v < .12 else base]
                if fade == 2 or fade == 1 and q > .7: c = veil(c, 170)
            p[x, y] = c
    size_ = (w, h); count = 0
    for x, y, q, kind in lair_coins(size, seed):
        if q > reach - .06 or fade and noise(x, y, seed) < fade * .36: continue
        count += 1
        if kind:
            t = JEWELS[kind - 1]
            for i, k, c in ((0, -2, t[0]), (-1, -1, t[2]), (0, -1, t[3]), (1, -1, t[1]), (-2, 0, t[0]), (-1, 0, t[2]), (0, 0, t[2]), (1, 0, t[1]), (2, 0, t[0]), (-1, 1, t[1]), (0, 1, t[1]), (1, 1, t[0]), (0, 2, t[0]), (-2, -1, t[0]), (2, -1, t[0]), (-1, -2, t[0]), (1, -2, t[0]), (-2, 1, t[0]), (2, 1, t[0]), (-1, 2, t[0]), (1, 2, t[0])): dot(p, size_, x + i, y + k, c)
            continue
        bright = noise(x, y, seed + 2) > .6
        for i, k, c in ((0, 0, COIN[4 if bright else 3]), (1, 0, COIN[3]), (2, 0, COIN[2]), (0, 1, COIN[2]), (1, 1, COIN[2 if bright else 1]), (2, 1, COIN[1]), (0, 2, COIN[0]), (1, 2, COIN[0]), (2, 2, COIN[0]), (3, 1, COIN[0]), (-1, 1, COIN[0])): dot(p, size_, x + i, y + k, c)
        if fade < 2 and (beat is not None and (count + beat * 7) % 19 == 0 or beat is None and grown > .7 and count % 31 == 0): glint(p, size_, x + 1, y, True, (COIN[1], COIN[4], WHITE))
    return tidy(im, 3)


# Hydra ----------------------------------------------------------------------------------------------------------------------------
FRONT, FIN, SKULL, CHIN = 9, 10, 11, 12
NECKS = (          # the far one first: its foot, the points of its neck, how thick, which way its head looks, when it sways
    (((36, 104), (22, 84), (20, 58), (30, 37), (44, 25)), 7.4, -.14, 2.1),
    (((62, 106), (54, 86), (56, 66), (68, 51), (84, 45)), 8.6, .14, 0.0),
    (((86, 106), (95, 97), (101, 88), (106, 82), (111, 80)), 6.6, .36, 4.2))


def hydra_field(frame):
    w, h = 140, 112; f = Field(w, h); live = 4 <= frame < 10; ph = TAU * (frame - 4) / 6 if live else 0; heads = []
    for j, (line, thick, look, when) in enumerate(NECKS):
        sink = ((70, 34, 10, 0), (86, 52, 22, 3), (60, 40, 16, 2))[j][frame] if frame < 4 else ((14, 52), (26, 72), (20, 50))[j][frame - 10] if frame >= 10 else 0
        sway = math.sin(ph + when) * (5.5 if live else 0); n = len(line) - 1
        pts = [(x + sway * (i / n) ** 1.4 + (2.5 * math.sin(ph * 2 + when + i) * (i / n) if live else 0), y + sink + (1.5 * math.cos(ph + when) * i / n if live else 0)) for i, (x, y) in enumerate(line)]
        soft_ = smooth(pts, 10); z = 2 + j * 3
        for k in range(3, len(soft_) - 8, 7):          # fins along the back of the neck
            (x0, y0), (x1, y1) = soft_[k], soft_[k + 2]; dx, dy = x1 - x0, y1 - y0; far = math.hypot(dx, dy) or 1; nx, ny = dy / far, -dx / far; r = lerp(thick, thick * .62, k / len(soft_)); long = 5 + 2.5 * ((k // 7) % 2)
            strand(f, [(x0 + nx * (r - 2), y0 + ny * (r - 2)), (x0 + nx * (r + long) - dx / far * 3.5, y0 + ny * (r + long) - dy / far * 3.5)], [2.6, .5], z - .5, FIN + 16 * j)
        strand(f, pts, [thick, thick * .92, thick * .8, thick * .7, thick * .62], z, NECK + 16 * j, 10)
        front = []
        for k in range(0, len(soft_) - 3, 4): (x0, y0), (x1, y1) = soft_[k], soft_[k + 2]; dx, dy = x1 - x0, y1 - y0; far = math.hypot(dx, dy) or 1; r = lerp(thick, thick * .62, k / len(soft_)); front.append((x0 - dy / far * r * .5, y0 + dx / far * r * .5))
        strand(f, front, [thick * .5, thick * .36], z + .5, FRONT + 16 * j, 4)
        hx, hy = pts[-1]; turn_ = look + (.2 * math.sin(ph + when + 1.2) if live else 0); gape = (2.2 + 5.5 * max(0, math.sin(ph * 1 + when + 2))) if live else 1.2; k = thick / 8.6
        def head(x, y, hx=hx, hy=hy, a=turn_, k=k): u, v = turn(x * k, y * k, a); return (hx + u, hy + v)
        strand(f, [head(-3, -1), head(7, -2.5), head(17, -1), head(25, 1)], [7.4 * k, 6.8 * k, 4.8 * k, 3.2 * k], z + 2, SKULL + 16 * j, 8)
        strand(f, [head(0, 4), head(10, 4.5 + gape * .5), head(21, 4.5 + gape)], [4.0 * k, 3.2 * k, 1.8 * k], z + 1, CHIN + 16 * j, 8)
        for (a, b, c), r in ((((-1, -6), (-9, -11), (-18, -12)), 2.6), (((-4, 0), (-12, -2), (-19, 1)), 2.2)): strand(f, [head(*a), head(*b), head(*c)], [r * k, r * k * .7, .5], z + 2.2, FIN + 16 * j)
        heads.append((head, gape, sink))
    return f, heads


def marsh(p, size, cx, cy, rx, ry, clock, seed, tones=BOG):
    """Standing water seen from the side: a flat torn pool with streaks of light."""
    w, h = size
    for y in range(max(0, int(cy - ry - 2)), min(h, int(cy + ry + 3))):
        for x in range(max(0, int(cx - rx - 2)), min(w, int(cx + rx + 3))):
            e = math.hypot((x + .5 - cx) / rx, (y + .5 - cy) / ry) + .34 * (soft(x / 7 + seed, y / 2.2, seed) - .5)
            if e > 1: continue
            streak = soft((x + clock * 3) / 9 + seed, y / 1.3, seed + 1)
            c = tones[0] if e > .9 else tones[4] if streak > .74 and e < .8 else tones[3] if streak > .6 else tones[1] if streak < .3 else tones[2]
            if c == tones[0] or streak > .6 or p[x, y][3] == 0: p[x, y] = c
            else: p[x, y] = veil(c, 170) if p[x, y][3] == 0 else c


@functools.lru_cache(None)
def hydra(frame):
    """Three heads on long necks with fins rise out of violet water, sway against each other and drip venom, then sink again."""
    w, h = 140, 112; size = (w, h); f, heads = hydra_field(frame); live = 4 <= frame < 10
    def tone(x, y, i, t):
        kind = f.id[i] % 16; far = f.id[i] // 16 == 0; run = f.t[i]; c = (0, 1, 2, 3, 5)[t]
        if kind == FRONT:
            if run * .3 % 1 < .16: return THROAT[1]
            return THROAT[(0, 1, 2, 3, 4)[t]]
        if kind == FIN: return VENOM[4 if t == 4 else 1 if t == 1 else 3 if run > 45 else 2]
        scale = (x + (y // 3) * 2) % 5 == 0 and y % 3 == 0          # rows of small scales
        if t == 2 and scale: c = 3
        elif t == 3 and scale: c = 4
        elif t == 1 and scale: c = 2
        if far and c > 1: c -= 1
        return SCALE[c]
    im = drawn(f, tone, SCALE[0]); p = im.load()
    for j, (head, gape, sink) in enumerate(heads):
        k = NECKS[j][1] / 8.6; ex, ey = head(8, -3); ex, ey = round(ex), round(ey)
        if not (3 < ey < h - 12 and 3 < ex < w - 4): continue
        for a in range(-2, 3):
            for b in range(-1, 2):
                if abs(a) + abs(b) * 1.5 < 3: dot(p, size, ex + a, ey + b, SCALE[0])
        dot(p, size, ex, ey, THROAT[4]); dot(p, size, ex + 1, ey, THROAT[3]); dot(p, size, ex - 1, ey, THROAT[2]); dot(p, size, ex, ey - 1, THROAT[2])
        for q in range(4):          # teeth
            x, y = head(11 + q * 3.4, 3.2 + q * .3); x, y = round(x), round(y)
            if 1 < x < w - 2 and 1 < y < h - 12 and p[x, y - 1][3] and gape > 2: p[x, y] = WHITE; p[x, y + 1] = THROAT[4] if q % 2 == 0 else p[x, y + 1]
        if gape > 3:          # venom runs from its jaws
            x, y = head(18, 5 + gape); x, y = round(x), round(y); long = int(gape * 2.2) + (frame + j) % 3
            for q in range(long):
                if 0 < y + q < h - 10 and 0 < x < w - 1: p[x, y + q] = VENOM[4 if q < 2 else 3]; p[x - 1, y + q] = VENOM[1] if q % 3 else p[x - 1, y + q]
        if live:
            x, y = head(17, 9); x = round(x) + 1; y = round(y) + 6 + ((frame * 7 + j * 9) % 26)
            if y < h - 10:
                for a, b, c in ((0, 0, VENOM[4]), (0, 1, VENOM[3]), (1, 1, VENOM[2]), (0, 2, VENOM[2]), (0, -1, VENOM[1]), (-1, 1, VENOM[0]), (1, 0, VENOM[0]), (2, 1, VENOM[0]), (0, 3, VENOM[0]), (1, 2, VENOM[0]), (-1, 0, VENOM[0]), (-1, 2, VENOM[0])): dot(p, size, x + a, y + b, c)
    grow = (.5, .8, 1, 1.06)[frame] if frame < 4 else (.9, .7)[frame - 10] if frame >= 10 else 1
    pool, pp = blank(w, h); marsh(pp, size, 68, 103.5, 66 * grow, 7.5, frame, 3)
    for j, (cx, half, high) in enumerate(((22, 13, 6), (116, 15, 7), (62, 10, 4))):          # moss on the water
        for x in range(int(cx - half * grow), int(cx + half * grow) + 1):
            e = abs(x + .5 - cx) / (half * grow)
            if e >= 1: continue
            top = 108 - high * (1 - e * e) ** .6 * (.6 + .8 * soft(x / 4 + j, 3, 5)) - (0 if j < 2 else -1)
            for y in range(round(top), 110 - (x + j) % 2): pp[x, y] = ISLE[0] if y == round(top) and noise(x // 2, j, 2) > .3 or y >= 109 - (x + j) % 2 else ISLE[4] if y == round(top) + 1 else ISLE[3] if y < top + 3 else ISLE[2] if (x + y) % 3 else ISLE[1]
    for j, (line, thick, look, when) in enumerate(NECKS):          # rings where the necks leave the water
        if heads[j][2] > 60: continue
        cx = line[0][0] + 1; cy = 101.5 + j * 2.2; r = thick + 4 + (frame + j) % 3 * 1.5
        for a in range(40):
            if (a + frame) % 5 == 0: continue
            x, y = int(cx + math.cos(a / 40 * TAU) * r), int(cy + math.sin(a / 40 * TAU) * r * .3)
            if 0 <= x < w and 0 <= y < h and pp[x, y][3] and math.sin(a / 40 * TAU) > -.2: pp[x, y] = BOG[4]
    for j in range(5):          # bubbles
        x = 14 + int(noise(j, 3, 8) * 110); y = 100 + int(noise(j, 4, 8) * 6); t = (frame + j * 2) % 6
        if t < 3 and pp[x, y][3]:
            for a, b in ((0, -1), (-1, 0), (1, 0), (0, 1)) if t else ((0, 0),): pp[x + a, y + b] = BOG[4] if t < 2 else VENOM[3]
    mask = pool.getchannel("A").point(lambda v: 255 if v else 0)
    im.paste(pool, (0, 0), mask)
    return tidy(im)


@functools.lru_cache(None)
def venom_spit(frame):
    """A long gush of venom that flies to the right: three strands that twist around each other, torn, with drops behind it."""
    w, h = 48, 36; size = (w, h); im, p = blank(w, h); my = h / 2; clock = frame / 6
    for y in range(h):
        for x in range(w):
            best = -9
            for j in range(3):
                reach = (45, 40, 36)[j] + 2 * math.sin(TAU * (clock + j / 3)); tail = (7, 3, 12)[j]
                if not tail < x < reach: continue
                u = (x - tail) / (reach - tail); mid = my + (j - 1) * 3.2 * u ** .7 + math.sin(u * 5.5 + j * 2.1 - clock * TAU) * 3.4 * (.35 + .65 * (1 - u))
                wide = (4.6 - j * .7) * math.sin(min(1, u * 1.15) ** .8 * math.pi) ** .6 * (.72 + .5 * soft((x - frame * 8) / 6 + j * 5, j, 3, )) + .3
                best = max(best, 1 - abs(y + .5 - mid) / wide - .2 * (1 - u))
            if best <= 0: continue
            hole = soft((x - frame * 8) / 5.2, y / 3.4, 4) * (1.25 - x / w * .7)
            if hole > .72 and best < .75: continue
            p[x, y] = VENOM[4] if best > .72 else VENOM[3] if best > .48 else VENOM[2] if best > .24 else veil(VENOM[1], 170) if hole > .5 else VENOM[1]
    im = outlined(tidy(im, 3), VENOM[0]); p = im.load()
    for j in range(5):          # drops it loses
        x = int((40 - j * 9 - frame * 4 + (j * 5) % 7) % 40) + 2; y = int(my + (j - 2) * 5.5 + math.sin(j * 2.2) * 3)
        if p[x, y][3] or p[x + 1, y][3] or not 2 < y < h - 3: continue
        for a, b, c in ((0, 0, VENOM[4]), (1, 0, VENOM[3]), (-1, 0, VENOM[1]), (2, 0, VENOM[0]), (-2, 0, VENOM[0]), (0, -1, VENOM[0]), (1, -1, VENOM[0]), (0, 1, VENOM[0]), (1, 1, VENOM[0]), (-1, -1, VENOM[0]), (-1, 1, VENOM[0])): dot(p, size, x + a, y + b, c)
    return im


@functools.lru_cache(None)
def spit_pool(frame):
    """The venom hits the ground: it splashes up in a crown, spreads into a puddle that foams, and seeps away in patches."""
    w, h = 56, 36; size = (w, h); im, p = blank(w, h); cx, cy = 28, 25
    wide = (9, 16, 21, 24, 25, 25, 24, 22)[frame]; gone = (0, 0, 0, 0, .1, .24, .4, .56)[frame]
    for y in range(h):
        for x in range(w):
            dx, dy = (x + .5 - cx) / wide, (y + .5 - cy) / (wide * .42); a = math.atan2(dy, dx)
            e = math.hypot(dx, dy) / (.74 + .26 * math.sin(a * 5 + 1) * soft(a * 2 + 5, 2, 6) + .2 * (soft(x / 5, y / 3.5, 7) - .5))
            if e > 1: continue
            v = soft(x / 4.6 + 3, y / 3.2, 8)
            if v < gone * 1.5 - .08 + .2 * (1 - e) * 0: continue
            c = VENOM[4] if v > .8 and e < .7 else VENOM[3] if v > .58 and e < .85 else VENOM[2] if e < .8 or v > .5 else VENOM[1]
            p[x, y] = veil(c, 170) if frame >= 6 or e > .86 and frame > 2 else c
    im = outlined(tidy(im, 3), VENOM[0]); p = im.load()
    for j in range(9 if frame < 4 else 0):          # the crown of the splash
        a = math.radians(-168 + j * 19.5 + 10 * noise(j, 7)); far = (5 + frame * 5.2) * (.55 + .6 * noise(j, 2)); top = int(cy - 2 + math.sin(a) * far * 1.5 + frame * frame * 1.1); x = int(cx + math.cos(a) * far * 1.5)
        long = (5, 4, 3, 2)[frame] + j % 2
        for q in range(long):
            y = top + q; xx = x + round(math.cos(a) * q * -.4)
            if 1 < xx < w - 2 and 1 < y < cy + 2: p[xx, y] = VENOM[4 if q < long // 2 else 3]; p[xx + 1, y] = VENOM[1]; p[xx - 1, y] = VENOM[0] if not p[xx - 1, y][3] else p[xx - 1, y]; p[xx + 2, y] = VENOM[0] if not p[xx + 2, y][3] else p[xx + 2, y]
        if 1 < x < w - 2 and 2 < top < cy: dot(p, size, x, top - 1, VENOM[0]); dot(p, size, x + 1, top - 1, VENOM[0])
    for j in range(7):          # foam
        t = frame - 2 - j % 3
        if not 0 <= t < 4: continue
        x = cx + int((noise(j, 1, 5) - .5) * wide * 1.4); y = cy + int((noise(j, 2, 5) - .5) * wide * .5)
        if not p[x, y][3] or p[x, y][:3] == VENOM[0][:3]: continue
        ring = ((0, -1), (-1, 0), (1, 0), (0, 1)) if t in (1, 2) else ((0, 0),) if t == 0 else ((-2, 0), (2, 0), (0, -2))
        for a, b in ring: dot(p, size, x + a, y + b, WHITE if t < 3 else VENOM[4])
    return im


# Swamp ----------------------------------------------------------------------------------------------------------------------------
ISLES = ((-46, -12, 26, 14, 1), (30, -26, 22, 12, 2), (38, 22, 28, 15, 3), (-20, 28, 18, 10, 4), (-78, 16, 13, 8, 5), (78, -6, 12, 7, 6), (-8, -6, 11, 7, 7))          # islands of moss: where, half as wide, half as deep


@functools.lru_cache(None)
def swamp_parts(size, seed):
    """Per pixel: how far out in the water (-1: none), how deep inside an island (0: none), how near the next shore."""
    w, h = size; mx, my = w / 2, h / 2; out = []
    for y in range(h):
        for x in range(w):
            dx, dy = (x + .5 - mx) / 101, (y + .5 - my) / 72; far = math.hypot(dx, dy); a = math.atan2(dy, dx)
            rim = .78 + .2 * math.sin(a * 4 + seed) * soft(a * 1.7 + 4, 1, seed) + .22 * (soft(x / 15, y / 11, seed) - .5); q = far / rim
            isle = 9.0
            for ix, iy, rx, ry, k in ISLES:
                ex, ey = (x + .5 - mx - ix) / rx, (y + .5 - my - iy) / ry; ia = math.atan2(ey, ex)
                isle = min(isle, (math.hypot(ex, ey) / (.8 + .2 * math.sin(ia * 3 + k * 2) + .24 * (soft(x / 6 + k, y / 5, seed + 2) - .5)) - 1) * min(rx, ry * 1.4))
            out.append((q if q < 1 or isle < 0 else -1, isle))
    return out


@functools.lru_cache(None)
def hydra_web(frame, size=(208, 150), seed=7):
    """A swamp: dark violet water with light that creeps around islands of moss, bubbles rise and burst."""
    grown, beat, fade = stage(frame, 4, 4); w, h = size; mx, my = w / 2, h / 2; parts = swamp_parts(size, seed); im, p = blank(w, h); reach = min(1.0, grown) * 1.03; clock = frame if beat is None else 4 + beat
    for y in range(h):
        for x in range(w):
            q, isle = parts[y * w + x]
            if q < 0 or math.hypot((x + .5 - mx) / 101, (y + .5 - my) / 72) > reach * (.86 + .14 * soft(x / 9, y / 7, seed + 3)): continue
            if isle < 0:
                if fade == 2 and soft(x / 5, y / 4, seed + 4) < .4: continue
                up = parts[max(0, (y - 2) * w + x - 2)][1]; v = soft(x / 3.4, y / 2.7, seed + 5); low = parts[min(len(parts) - 1, (y + 2) * w + x + 1)][1]
                c = ISLE[0] if isle > -1.1 else ISLE[4] if up > -1.2 and v > .25 else ISLE[1] if low > -.8 else ISLE[3] if isle > -4.5 and up > low or v > .78 else ISLE[1] if v < .2 else ISLE[2]
                p[x, y] = veil(c, 170) if fade == 2 else c; continue
            hole = soft(x / 14 + 3, y / 10, seed + 6)
            if hole < .2 + .3 * q * q + fade * .12: continue
            ring = (isle - clock * 1.6) % 8.5 if isle < 20 else 9; flow = soft((x + clock * 2) / 16, y / 4.2, seed + 7)
            c = BOG[4] if isle < 1.6 else BOG[3] if ring < 1.2 and soft(x / 6, y / 5, seed + 8) > .34 and isle < 16 else BOG[3] if flow > .76 else BOG[1] if flow < .3 or q > .84 else BOG[2]
            p[x, y] = veil(c, 170) if fade or q > .7 and flow < .55 or q > .9 else c
    im = outlined(tidy(im, 3), BOG[0]); p = im.load()
    if grown > .7 and fade < 2:
        for j in range(13):          # bubbles: a ring that grows, then a few drops
            x, y = int(mx + (noise(j, 1, seed) - .5) * 160), int(my + (noise(j, 2, seed) - .5) * 110); t = (clock + j * 3) % 7
            if p[x, y][:3] not in (BOG[1][:3], BOG[2][:3], BOG[3][:3]) or t > 3: continue
            if t == 0: dot(p, size, x, y, BOG[4]); dot(p, size, x + 1, y, BOG[4])
            elif t < 3:
                r = 1 + t
                for a in range(12):
                    xx, yy = round(x + math.cos(a / 12 * TAU) * r * 1.3), round(y + math.sin(a / 12 * TAU) * r * .9)
                    if a != 7: dot(p, size, xx, yy, WHITE if a in (8, 9) else BOG[4])
            else:
                for a, b in ((-3, -1), (3, -2), (0, -3)): dot(p, size, x + a, y + b, VENOM[4]); dot(p, size, x + a, y + b + 1, VENOM[2])
    return im


# Dragon eye -----------------------------------------------------------------------------------------------------------------------
PUPIL = (22, 4, 30, 255)
BROW = ((-27, 9, -.55), (-10, 12, -.25), (8, 12, .05), (25, 9, .4))          # horns on the brow: where, how long, how they lean


@functools.lru_cache(None)
def dragon_eye(frame, k=1.0):
    """A piece of a dragon's face: a broad patch of hide in large scales that tear off into magenta mist at the rim, a heavy brow with
    short horns, and under it one huge eye. Its lids open, the slit of the pupil wanders, the iris shimmers from magenta to gold, it closes."""
    w, h = round(144 * k), round(92 * k); size = (w, h); cx, cy = 72 * k, 53 * k; a, bu, bl = 29 * k, 17 * k, 13 * k; live = 4 <= frame < 10; ph = TAU * (frame - 4) / 6 if live else 0
    wide = (.06, .4, .8, 1, 1, 1, 1, 1, 1, 1, .5, .06)[frame]; grow = (.62, .84, .96, 1, 1, 1, 1, 1, 1, 1, .88, .66)[frame]
    look = (math.sin(ph) * 8 if live else (0, 0, -3, -2)[frame] if frame < 4 else 3) * k; lift = math.cos(ph) * 1.2 * k if live else 0
    thin = max(.6, k); rim = 3.6 * thin; sw, sh = 13 * thin, 7.5 * thin          # the size of a scale
    def about(X, Y):
        """How far outside the open eye a point lies, and how far the hide reaches in that direction."""
        b = bu if Y < 0 else bl; ro = ((abs(X) / a) ** 1.7 + (Y / b) ** 2) ** .54; an = math.atan2(Y, X); side = abs(math.cos(an)) ** 1.5
        reach = (37 * side + (13 if Y < 0 else 25) * (1 - side)) * k * grow * (.82 + .36 * soft(an * 1.3 + 5, 2, 8))
        return ro, math.hypot(X, Y) * (1 - 1 / max(ro, .01)), reach
    @functools.lru_cache(None)
    def there(col, row):
        X = col * sw + sw / 2 + (row % 2) * sw / 2 - cx; Y = row * sh + sh - cy; ro, d, reach = about(X, Y); own = noise(col, row, 7)
        return (d - rim) / max(1, reach) - .6 * (own - .5) if ro > .8 else -1          # below 1: it is there, near 1: it fades
    im, p = blank(w, h); px, py = cx + look, cy + lift
    for y in range(h):
        for x in range(w):
            X = x + .5 - cx; Y = y + .5 - cy; ex = (abs(X) / a) ** 1.7; ro, d, reach = about(X, Y)
            Yn = Y - (1 - wide) * bl * .55 * max(0, 1 - ex); bn = (bu if Yn < 0 else bl) * max(.06, wide); rn = (ex + (Yn / bn) ** 2) ** .54
            if rn < 1 and ex < 1:          # the eye itself
                dx, dy = x + .5 - px, y + .5 - py; r = math.hypot(dx, dy * 1.05); an = math.atan2(dy, dx)
                slit = (3.4 + 1.2 * math.cos(ph * 2) if live else 3.0) * thin * max(0, 1 - (dy / 15 / k) ** 2) ** .6
                fibre = soft(an * 7 + 3, r / 9, 4); v = r / 22 / k + .22 * (fibre - .5); spark = soft(an * 5 + frame * .9, r / 7 + frame * .35, 9)
                if abs(dx) < slit: c = PUPIL if abs(dx) < slit - 1 or slit < 1.2 else IRIS[0]
                elif rn > .93: c = IRIS[0]
                elif Yn < 0 and rn > .78 - .1 * thin: c = IRIS[1]          # the shade of the upper lid
                elif v < .22: c = IRIS[6] if spark > .45 else IRIS[5]
                elif v < .42: c = IRIS[5] if spark > .7 or fibre > .7 else IRIS[4]
                elif v < .64: c = IRIS[4] if spark > .74 else IRIS[3]
                elif v < .86: c = IRIS[3] if fibre > .66 else IRIS[2]
                else: c = IRIS[2] if fibre > .7 else IRIS[1]
                if Yn > 0 and .84 < rn <= .93 and abs(X) < a * .6 and wide > .7: c = IRIS[5]          # wet along the lower lid
                p[x, y] = c; continue
            if ro < 1:          # the lids over it
                p[x, y] = LID[0] if rn < 1.1 + .1 / thin else (LID[4] if ro < .62 else LID[3] if ro < .9 else LID[2]) if Yn < 0 else LID[2] if ro < .85 else LID[1]; continue
            if d < 1.3: p[x, y] = LID[0]; continue
            if d < rim: p[x, y] = LID[3 if Y < -2 * k else 2] if d < rim - 1 else LID[1]; continue
            wx = x + 3 * math.sin(y / 13) * thin; wy = y + 2.5 * math.sin(x / 17) * thin; done = False
            for row in (int(wy // sh) - 2, int(wy // sh) - 1, int(wy // sh)):          # the hide: a scale lies over the ones below it
                col = math.floor((wx - (row % 2) * sw / 2) / sw); lx = (wx - (row % 2) * sw / 2 - col * sw - sw / 2) / (sw * .54); ly = (wy - row * sh) / (sh * 1.7); t = there(col, row)
                if t < 0 or t > 1: continue
                small = clamp((t - .55) * 1.6) * .5; edge = 1 - small - (.5 * lx * lx + .5 * lx ** 4) / (1 - small) ** 2 - ly
                if ly < small * .4 + .2 * lx * lx or edge <= 0: continue
                own = noise(col, row, 9); lit = clamp(.5 - Y / (60 * k) + (own - .5) * .5)
                c = 1 if edge < .09 else (5 if lit > .55 else 4) if edge < .24 and lx < .35 else 1 if ly < .3 else 2 if ly < .5 or lit < .35 else 3 if lit < .75 else 4
                if live and c > 1 and abs(frac((X + Y) / (70 * k) - frame / 6) - .5) < .05: c += 1
                p[x, y] = veil(LID[max(1, c - 1)], 170) if t > .72 else LID[min(5, c)]; done = True; break
            if not done and d < reach + 14 * k:          # mist where the hide ends
                m = soft(x / 9 - frame * .45, y / 6 + frame * .3, 5); over = .4 + .5 * clamp((d - reach * .55) / (reach * .45 + 14 * k)) - (1 - grow) * .3
                if m > over: p[x, y] = veil(IRIS[3], 170) if m > over + .16 else veil(IRIS[2], 110)
    f = Field(w, h); line = []          # the brow and its horns
    for j in range(9): X = lerp(-41, 39, j / 8) * k; top = -bu * max(0, 1 - (abs(X) / a) ** 1.7) ** .5; line.append((cx + X, cy + top - (8.5 - 2.5 * abs(j - 4) / 4) * k * (.5 + .5 * grow) + (2.5 * k if j in (0, 8) else 0)))
    strand(f, line, [1.6 * thin, 4.2 * k, 5.6 * k, 6.2 * k, 6.2 * k, 5.6 * k, 4.4 * k, 3 * k, 1.4 * thin], 2, 1, 6)
    for x0, far, lean in BROW:
        j = (x0 + 41) / 80 * 8; q = line[int(j)]; x = cx + x0 * k; y = q[1] - 3 * k; far *= k * grow
        strand(f, [(x, y + 3 * k), (x + lean * far * .5, y - far * .5), (x + lean * far * 1.2, y - far)], [3.2 * k, 2.3 * k, .5], 3, 2 + int(x0 + 30))
    def tone(x, y, i, t):
        if f.id[i] == 1: return LID[(0, 1, 3, 4, 5)[t] - (1 if frac(f.t[i] / 12.5) < .12 and t < 4 else 0)]
        return HORN[4 if t == 4 else 1 if t == 1 or f.t[i] < 18 else 3 if f.t[i] > 60 or t == 3 else 2]
    brow = drawn(f, tone, LID[0]); q = brow.load()
    for y in range(h):          # horns have their own line
        for x in range(w):
            i = y * w + x
            if 0 < f.d[i] <= 1 and f.id[i] != 1: q[x, y] = HORN[0]
    im.alpha_composite(brow); p = im.load()
    if wide > .7:          # light on the wet eye
        for i, j, c in ((-8, -8, WHITE), (-7, -8, WHITE), (-6, -8, WHITE), (-9, -7, WHITE), (-8, -7, WHITE), (-7, -7, WHITE), (-6, -7, IRIS[6]), (-8, -6, WHITE), (-7, -6, IRIS[6]), (-9, -6, IRIS[6]), (7, 5, WHITE), (8, 5, IRIS[6]), (7, 6, IRIS[6])) if k == 1 else ((-3, -3, WHITE), (-4, -3, IRIS[6])): dot(p, size, int(px) + i, int(py) + j, c)
    return tidy(im)


@functools.lru_cache(None)
def gaze_beam(frame):
    """A shaft of magenta and gold light falls on one enemy: wide and thin as mist above, narrow and bright at the ground. Scales of
    light whirl around it, then it goes out from the top down."""
    w, h = 40, 88; size = (w, h); im, p = blank(w, h); cx, foot = 20, 80
    power = (.35, .7, 1.15, 1, .9, 1, .85, .62, .4)[frame]; down = (.45, 1, 1, 1, 1, 1, 1, 1, 1)[frame]; top = (0, 0, 0, 0, 0, 0, .25, .52, .78)[frame] * foot
    for y in range(int(top), int(foot * down) + 1):
        u = y / foot; half = lerp(13.5, 4.0, u ** .8) * power * (.88 + .24 * soft(y / 11 - frame * .9, 3, 5)); gone = clamp((y - top) / 16) if frame >= 6 else clamp((foot * down - y) / 8 + .4) if frame == 0 else 1
        core = .34 * (.45 + 1.0 * soft(y / 6 - frame * 2.1, 1, 7)) * lerp(.6, 1.4, u)
        for x in range(w):
            e = abs(x + .5 - cx) / half + .34 * (soft(x / 2.1, y / 9 - frame * 1.1, 6) - .5)
            if e > 1: continue
            level = 3 if e < core * .5 and u > .3 else 2 if e < core else 1 if e < .6 else 0
            if gone < 1: level -= (gone < .7) + (gone < .35 and soft(x / 2, y / 3, 9) < .6)
            if level < 0: continue
            p[x, y] = (veil(BEAM[1], 110), veil(BEAM[2], 170), BEAM[4] if u > .22 else veil(BEAM[4], 170), BEAM[5])[level]
    rx = (0, 5, 15, 13, 12, 12, 11, 8, 5)[frame]          # light on the ground
    for y in range(foot - 7, h if rx else 0):
        for x in range(w):
            e = math.hypot((x + .5 - cx) / rx, (y + .5 - foot) / (rx * .4)) + .36 * (soft(x / 3.2 + frame, y / 2.1, 3) - .5)
            if e > 1: continue
            c = BEAM[5] if e < .3 and 2 <= frame < 6 else BEAM[4] if e < .5 and frame < 7 else veil(BEAM[2], 170) if e < .78 else veil(BEAM[1], 110)
            if p[x, y][3] < c[3] or c[3] == 255: p[x, y] = c
    im = tidy(im, 3); p = im.load()
    for j in range(9 if frame >= 2 else 0):          # scales of light whirl around it
        t = frame - 2 - (j % 3) * .5; y = int(foot - 5 - t * (6 + j % 4 * 2) - j * 6.5)
        if t < 0 or y < 3: continue
        an = j * 2.4 + frame * 1.15; x = int(cx + math.cos(an) * (lerp(13.5, 4, (y / foot) ** .8) * .8 + 2.5))
        if math.sin(an) < -.5 and p[x, y][3] == 255: continue
        for i, k, c in ((0, -1, BEAM[4]), (-1, 0, BEAM[2]), (0, 0, BEAM[5]), (1, 0, BEAM[3]), (0, 1, BEAM[1])) + (((1, -1, BEAM[3]), (-1, 1, BEAM[1])) if j % 2 else ()): dot(p, size, x + i, y + k, c)
    for j in range(7 if frame >= 6 else 0):          # flakes where it goes out
        x = int(cx + (noise(j, 1, 4) - .5) * 22 * (1 - top / foot * .5)); y = int(top + 6 - noise(j, 2, 4) * 20 - (frame - 6) * 3)
        if y < 2: continue
        dot(p, size, x, y, BEAM[4]); dot(p, size, x, y + 1, BEAM[2]); dot(p, size, x + 1, y, BEAM[3] if j % 2 else BEAM[2])
    return im


# Ground of scales -----------------------------------------------------------------------------------------------------------------
PLATE = ramp("240a38 541868 8c2c90 c44ca8 f07cb0 ffb898 ffe8a0")


def scale_far(col, row, size, seed):
    x = col * 20 + 10 + (row % 2) * 10 - size[0] / 2; y = row * 9 + 8 - size[1] / 2; a = math.atan2(y / 66, x / 94)
    return math.hypot(x / 94, y / 66) / (.9 + .1 * math.sin(a * 3 + seed) + .05 * math.sin(a * 5 + 1)), x / 94, y / 66


@functools.lru_cache(None)
def scale_parts(size, seed):
    """Per pixel the scales that could cover it, the upper one first: (column, row, across -1..1, along 0..1, how far from its rim).
    Towards the rim of the patch the scales are smaller."""
    w, h = size; out = []
    for y in range(h):
        for x in range(w):
            wx = x + 6 * math.sin(y / 23 + seed) + 3 * math.sin(y / 9 + x / 37); wy = y + 5 * math.sin(x / 29 + seed * 2) + 2.5 * math.sin(x / 11 + y / 31); some = []
            for row in (int(wy // 9) - 2, int(wy // 9) - 1, int(wy // 9)):
                col = math.floor((wx - (row % 2) * 10) / 20); lx = (wx - (row % 2) * 10 - col * 20 - 10) / 10.6; ly = (wy - row * 9) / 15
                small = clamp((scale_far(col, row, size, seed)[0] - .5) * 1.5) * .5; edge = 1 - small - (.5 * lx * lx + .5 * lx ** 4) / (1 - small) ** 2 - ly
                if ly >= small * .4 + .22 * lx * lx and edge > 0: some.append((col, row, lx, ly, edge))
            out.append(some)
    return out


@functools.lru_cache(None)
def scale_web(frame, size=(200, 144), seed=3):
    """The ground is the skin of a dragon: broad scales that lie over each other in wavy rows, smaller and paler towards the rim.
    A shimmer of gold runs over them."""
    grown, beat, fade = stage(frame, 4, 4); w, h = size; parts = scale_parts(size, seed); im, p = blank(w, h); reach = min(1.0, grown)
    shine = (-.5, -.1, .3, .7)[beat] if beat is not None else -9
    @functools.lru_cache(None)
    def there(col, row):
        far = scale_far(col, row, size, seed)[0]
        return far < reach and noise(col, row, seed) > .5 * far ** 5 + fade * .22
    for y in range(h):
        for x in range(w):
            for col, row, lx, ly, edge in parts[y * w + x]:
                if not there(col, row): continue
                far, sx, sy = scale_far(col, row, size, seed); glow = abs(sx * .7 + sy * .7 - shine); n = noise(col, row, seed + 2)
                c = 1 if edge < .08 else (5 if lx < .2 else 4) if edge < .22 else 2 if ly < .5 else 3 if lx > -.5 or ly < .62 else 4
                if abs(lx) < .07 and .36 < ly < .8 and c > 1: c += 1          # a keel down its middle
                if n > .78 and c > 1: c += 1
                if glow < .17 and c > 1: c += 2 if glow < .08 else 1
                if grown < 1 and c > 1 and far > reach - .3: c += 1
                if far > .8 and c > 2: c -= 1
                c = PLATE[min(6, c)]
                p[x, y] = veil(c, 170) if fade == 2 or fade == 1 and n < .4 or far > .74 else c
                break
    return tidy(im, 3)


# Dragon fist ----------------------------------------------------------------------------------------------------------------------
def blaze(f, back=False, clock=0, seed=2):
    """Strands of fire: a core that glows, red at the rim."""
    def tone(x, y, i, t):
        deep = clamp(-f.d[i] / max(1.2, f.r[i])); flick = soft((x + clock * 5) / 4.2, y / 3.4, seed)
        c = 5 if deep > .72 and flick > .3 else 4 if deep > .5 else 3 if deep > .26 or flick > .7 else 2
        if f.r[i] < 2.2: c = min(c, 4 if deep > .5 else 3)
        return BLAZE[max(1, c - (2 if back else 0))]
    return drawn(f, tone, BLAZE[0])


@functools.lru_cache(None)
def dragon_punch(frame):
    """An armoured fist flies to the right. A dragon of fire winds around its arm, its open jaws ahead of the knuckles."""
    w, h = 128, 96; size = (w, h); clock = frame / 6; ph = clock * TAU; ax, ay = 74, 58
    def coil(s): amp = (3 + 9.5 * math.sin(min(1, s * 1.5) * math.pi / 2)) * (1 - clamp((s - .82) / .18) ** 2 * .45); a = s * TAU * 2.6 - ph; return (7 + s * 58 + 2 * math.sin(a * .5), ay - 1 + amp * math.sin(a) - 8 * clamp((s - .8) / .2) ** 2, math.cos(a))
    def girth(s): return .7 + 3.9 * math.sin(min(1, s * 1.35) * math.pi / 2) ** .8
    far, near = Field(w, h), Field(w, h); n = 110; last = None
    def side_ok(z, y): return z > 0 and y < ay + 2 or z <= 0 and y < ay - 6
    for i in range(n + 1):
        s = i / n; x, y, z = coil(s)
        if last:
            f = near if z + last[2] > 0 else far
            f.line(last[:2], (x, y), girth(last[3]), girth(s), last[3] * 100, s * 100, 1, 1, fine=.6)
            if i % 6 == 2 and s > .28 and side_ok(z + last[2], y):          # flames along its back
                dx, dy = x - last[0], y - last[1]; d = math.hypot(dx, dy) or 1; side = 1 if dx > 0 else -1; long = 3.5 + 4 * soft(i * .7, frame * 1.3, 5); r = girth(s)
                strand(f, [(x + dy / d * side * (r - 1.5), y - dx / d * side * (r - 1.5)), (x + dy / d * side * (r + long * .6) - 4, y - dx / d * side * (r + long * .6)), (x + dy / d * side * (r + long) - 9, y - dx / d * side * (r + long) + 1)], [2.0, 1.3, .4], 0, 2)
        last = (x, y, z, s)
    im = blaze(far, True, frame); p = im.load()
    arm = Shape(w, h); k = 1.22          # the arm in its armour
    arm.limb((30, ay + 1), (ax - 20, ay), 5.2, 7.2, 6)
    for a, b, ra, rb, g in placed(fist_parts(), (ax, ay), 0, k): arm.limb(a, b, ra, rb, g)
    for y in range(h):
        for x in range(w):
            i = y * w + x; g = arm.g[i]
            if g < 0: continue
            e = arm.edge(i); deep = -arm.d[i]; lit = arm.light(i)
            if e == 2: c = ARMOUR[0]
            elif e == 1: c = ARMOUR[1]
            else:
                c = 4 if lit > .3 and deep > 1 else 3 if lit > -.2 else 2
                if g == 6: c = (c - 1 if int(arm.u[i] * 5.2) % 2 else c) if abs(frac(arm.u[i] * 5.2) - .5) < .4 else 1          # the plates of its sleeve
                elif g == 0 and deep > 3.4 and lit > 0: c = 5
                elif 1 <= g <= 4 and deep > 1.8 and lit > .1: c = 5
                c = ARMOUR[max(1, c)]
            p[x, y] = c
    for j in range(4):          # studs on the knuckles
        x, y = round(ax + (9.4, 10.2, 9.7, 8.4)[j] * k), round(ay + (-7.7 + 5.15 * j) * k)
        dot(p, size, x, y, BLAZE[4]); dot(p, size, x - 1, y, BLAZE[2])
    im.alpha_composite(blaze(near, False, frame)); p = im.load()
    f = Field(w, h); x0, y0, _ = coil(1); bob = math.sin(ph) * 1.5; gape = 5 + 3 * math.sin(ph + 1)          # its neck and head, over the fist
    strand(f, [(x0, y0), (74, 38 + bob * .5), (86, 31 + bob), (96, 30 + bob), (104, 35 + bob)], [4.4, 4.8, 5.2, 5.4, 5.8], 2, 1, 8)
    def head(x, y): a, b = turn(x, y, .2); return (103 + a, 36 + bob + b)
    strand(f, [head(-2, 0), head(7, -1.5), head(15, 0), head(22, 2.5)], [7, 6.4, 4.8, 3.2], 4, 3, 8)
    strand(f, [head(-1, 5), head(7, 6.5 + gape * .5), head(18, 6.5 + gape)], [4.2, 3.3, 1.9], 3, 4, 8)
    for (a, b, c), r in ((((-1, -6), (-10, -11 + bob * .5), (-20, -10 - bob)), 2.8), (((-5, -2), (-14, -4), (-24, -1 + bob)), 2.4), (((-4, 3), (-11, 6), (-17, 11)), 2.0), (((3, -7), (-3, -14), (-11, -19 - bob)), 2.0)): strand(f, [head(*a), head(*b), head(*c)], [r, r * .7, .4], 4.5, 5)
    im.alpha_composite(blaze(f, False, frame + 2, 4)); p = im.load()
    ex, ey = head(8, -3); ex, ey = round(ex), round(ey)
    for a, b, c in ((-1, 0, BLAZE[1]), (0, 0, WHITE), (1, 0, WHITE), (2, 0, BLAZE[1]), (0, -1, BLAZE[1]), (1, -1, BLAZE[1]), (0, 1, BLAZE[1]), (1, 1, BLAZE[1]), (-2, -1, BLAZE[1]), (-1, -1, BLAZE[1])): dot(p, size, ex + a, ey + b, c)
    for q in range(5):          # teeth of light
        x, y = head(9 + q * 3.2, 3.6 + q * .5); x, y = round(x), round(y)
        if p[x, y - 1][3]: dot(p, size, x, y, WHITE); dot(p, size, x, y + 1, BLAZE[5])
        x, y = head(8 + q * 2.6, 5.8 + gape * (.45 + q * .12)); x, y = round(x), round(y)
        if q < 4 and p[x, y + 1][3]: dot(p, size, x, y, WHITE)
    for j in range(7):          # sparks it leaves behind
        x = int((30 - j * 11 - frame * 7 + j * j * 3) % 46) + 2; y = int(ay + (noise(j, 3, 6) - .5) * 38)
        if p[x, y][3] or p[x + 1, y][3]: continue
        dot(p, size, x, y, BLAZE[4]); dot(p, size, x + 1, y, BLAZE[2]); dot(p, size, x + 2, y, BLAZE[1])
        if j % 2: dot(p, size, x - 1, y, BLAZE[5]); dot(p, size, x + 3, y, BLAZE[0])
    return tidy(im)


SLASHES = (([(10, 12), (25, 19), (38, 34), (44, 58)], 2.7, 0), ([(22, 5), (39, 14), (52, 31), (57, 54)], 3.2, .5), ([(38, 3), (53, 11), (64, 26), (68, 45)], 2.5, 1))          # the marks of three claws


@functools.lru_cache(None)
def dragon_impact(frame):
    """Three claws of fire tear through the air from the upper left, sparks fly from where they hit, the marks burn out."""
    w, h = 72, 64; size = (w, h); f = Field(w, h)
    for line, thick, late in SLASHES:
        t = frame - late; soft_ = smooth(line, 12); n = len(soft_) - 1
        a = clamp((t - 2.5) / 4.5); b = clamp((t + .6) / 2.2)          # from where to where the mark shows
        if b <= a: continue
        k = thick * (1 if t < 3 else max(.3, 1 - (t - 3) * .17)); last = None
        for i in range(int(a * n), int(b * n) + 1):
            u = (i / n - a) / max(.01, b - a); r = k * math.sin(u * math.pi) ** 1.5 * (.6 + .6 * u) * (.8 + .4 * soft(i / 4 + late * 5, frame * .7, 8)) + .3
            if last and not (frame >= 5 and soft(i / 5.5 + late * 7, frame, 3) < (frame - 4) * .2): f.line(last[0], soft_[i], last[1], r, 0, u * 100, 1, 1, fine=.5)
            last = (soft_[i], r)
    im = blaze(f, False, frame, 6); p = im.load()
    if frame < 5:          # the hit
        cx, cy = 43, 34
        for j in range(11):
            a = math.radians(j * 33 + 18 * noise(j, 4) + 8); r0 = (3, 7, 12, 17, 22)[frame] * (.7 + .5 * noise(j, 1)); long = (5, 7, 6, 4, 2)[frame] * (.6 + .8 * noise(j, 2))
            for q in range(int(long)):
                x, y = round(cx + math.cos(a) * (r0 + q) * 1.1), round(cy + math.sin(a) * (r0 + q) * .9)
                if 1 <= x < w - 1 and 1 <= y < h - 1 and not p[x, y][3]: p[x, y] = BLAZE[5 if q > long * .5 else 3]; p[x, y + 1] = BLAZE[1] if not p[x, y + 1][3] else p[x, y + 1]
        if frame < 2:
            for a, b in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1), (2, 0), (-2, 0), (0, 2), (0, -2), (1, 1), (-1, -1), (1, -1), (-1, 1)): dot(p, size, cx + a * (frame + 1), cy + b * (frame + 1), WHITE)
    return tidy(im)


TRAIL = ((-97, -8), (-80, -30), (-52, -36), (-26, -20), (0, 0), (26, 20), (52, 36), (80, 30), (97, 8))          # the drag mark, a broad open S
PRINTS = ((.2, 1), (.36, -1), (.52, 1), (.66, -1), (.82, 1))          # claw prints: where along it, on which side


@functools.lru_cache(None)
def coil_field(size):
    w, h = size; mx, my = w / 2, h / 2; f = Field(w, h); pts = [(mx + x, my + y) for x, y in TRAIL]; around = Field(w, h)
    strand(f, pts, [1.2, 7, 11, 12.5, 12, 12.5, 11, 7, 1.2], 1, 1, 12); strand(around, pts, [4, 12, 17, 19, 18, 19, 17, 12, 4], 1, 1, 12)
    return f, around, smooth(pts, 12)


@functools.lru_cache(None)
def coil_web(frame, size=(208, 150), seed=4):
    """Scorched earth where a dragon dragged its body: a broad winding mark, burnt black in the middle, its torn edges still glowing,
    claw prints beside it, embers. Both ends run out thinly."""
    grown, beat, fade = stage(frame, 5, 3); w, h = size; f, around, line = coil_field(size); im, p = blank(w, h); d = f.d; reach = min(1.0, grown) * 52; n = w * h
    at = (22, 50, 78)[beat] if beat is not None else -99
    for y in range(h):
        for x in range(w):
            i = y * w + x
            if around.d[i] > 0: continue
            t = f.t[i] if d[i] <= 1 else around.t[i]
            if abs(t - 50) > reach: continue
            r = around.r[i] / 1.52; q = (around.d[i] + around.r[i]) ; inside = (around.r[i] - q)          # how far from the middle line
            mid = around.r[i] + around.d[i]; v = soft(x / 3.3, y / 2.6, seed); streak = soft(t / 1.1 + seed, mid / 2.2, seed + 3)
            rim = r * (.6 + .8 * soft(t / 4.2 + (9 if d[min(n - 1, i + w)] > d[i] else 0), 1, seed + 1)) * clamp((reach - abs(t - 50)) / 4 + .4)
            hot = clamp(1 - abs(t - at) / 20) if at >= 0 else (.6 if grown <= 1 and abs(t - 50) > reach - 12 else 0)
            if fade and v < .22 * fade: continue
            if mid < rim - 1.7:          # burnt black
                long = soft(t / 5.5 + seed, mid / 1.5 + (4 if d[min(n - 1, i + w)] > d[i] else 0), seed + 8)
                if long > .86 - .42 * (mid / rim) ** 2: continue          # torn open along the drag
                c = SOOT[0] if streak < .4 else SOOT[1] if streak < .74 or mid < rim * .4 else veil(SOOT[2], 170)
                if v > .9 and fade == 0 and noise(x // 2, y // 2, seed + 2 + (beat or 0)) > .55: c = BLAZE[3 if hot > .3 else 2]          # embers
                c = veil(c[:3] + (255,), 170) if fade == 2 else c
            elif mid < rim:          # the thin glowing edge, broken
                broken = soft(t / 1.7 + (5 if d[min(n - 1, i + w)] > d[i] else 0), 3, seed + 6)
                if broken < .36 + fade * .2: c = SOOT[1] if fade < 2 else veil(SOOT[1], 170)
                else: c = BLAZE[min(5, (2, 1, 1)[fade] + (2 if hot > .5 else 1 if hot > .15 or broken > .74 else 0) + (1 if mid < rim - .9 and fade == 0 else 0))]
            elif fade < 2 and soft(x / 4.1, y / 3.1, seed + 5) > .34 + .5 * clamp((mid - rim) / (around.r[i] - rim + .01)) + fade * .12: c = veil(SOOT[1 if noise(x // 2, y // 2, seed) > .3 else 2], 170)          # soot around it
            else: continue
            p[x, y] = c
    size_ = (w, h)
    for j, (where, side) in enumerate(PRINTS):          # claw prints beside it
        if abs(where * 100 - 50) > reach - 4 or fade == 2: continue
        k = int(where * (len(line) - 1)); (x0, y0), (x1, y1) = line[k], line[min(len(line) - 1, k + 3)]; dx, dy = x1 - x0, y1 - y0; far = math.hypot(dx, dy) or 1; dx, dy = dx / far, dy / far
        bx, by = x0 - dy * side * 23, y0 + dx * side * 23 * .8
        for toe in (-1, 0, 1):
            ca, sa = math.cos(toe * .42), math.sin(toe * .42); tx, ty = dx * ca - dy * sa, dx * sa + dy * ca
            for step in range(12 if toe == 0 else 9):
                x, y = round(bx - dy * toe * 3.6 + tx * (step - 2)), round(by + dx * toe * 3.6 + ty * (step - 2) * .8); c = SOOT[0] if fade == 0 else veil(SOOT[0], 170)
                dot(p, size_, x, y, c)
                if step > 2: dot(p, size_, x, y + 1, c)
                if step > 4: dot(p, size_, x + 1, y, c)
            if fade == 0 and (abs(where * 100 - at) < 22 or grown <= 1): dot(p, size_, round(bx - dy * toe * 3.6 + tx * 7), round(by + dx * toe * 3.6 + ty * 5.6), BLAZE[2])
    return tidy(im, 3)


# The sheets -----------------------------------------------------------------------------------------------------------------------
def pictures():
    return {
        "stone_dragon": ([stone_dragon(i) for i in range(12)], 1, 9, False, False), "slate_wing": ([slate_wing(i) for i in range(11)], 1, 13, False, False), "lair_web": ([lair_web(i) for i in range(10)], 1, 9, False, False),
        "hydra": ([hydra(i) for i in range(12)], 1, 9, False, False), "venom_spit": ([venom_spit(i) for i in range(6)], 1, 13, True, False), "spit_pool": ([spit_pool(i) for i in range(8)], 1, 12, False, False), "hydra_web": ([hydra_web(i) for i in range(10)], 1, 9, False, False),
        "dragon_eye": ([dragon_eye(i) for i in range(12)], 1, 9, False, False), "gaze_beam": ([gaze_beam(i) for i in range(9)], 1, 14, False, False), "scale_web": ([scale_web(i) for i in range(10)], 1, 10, False, False),
        "dragon_punch": ([dragon_punch(i) for i in range(6)], 1, 12, True, False), "dragon_impact": ([dragon_impact(i) for i in range(8)], 1, 15, False, False), "coil_web": ([coil_web(i) for i in range(10)], 1, 10, False, False),
    }


def icons():
    return {"DRAGON+ROCK": stone_dragon(6).crop((84, 20, 132, 68)), "DRAGON+POISON": hydra(5).crop((22, 6, 70, 54)), "DRAGON+PSYCHIC": dragon_eye(6, .33), "DRAGON+FIGHTING": dragon_punch(1).crop((80, 20, 128, 68))}
