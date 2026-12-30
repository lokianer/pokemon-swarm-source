"""More pictures of fused attacks for fusion_art.py: the ghost dragon, the dragonslayer, the star dragon and the earth dragon.

All of them are drawn by this file, nothing comes from the games. The ghost dragon is a skeleton of beads and thin strands with spirit
fire in its ribs, the dragonslayer a notched greatsword that breaks along its cracks, the star dragon a strand of night sky with a mane
of light, the earth dragon a worm of rock plates. The grounds are a buried skeleton under fog, a cut, a torn window into the night sky
and a winding furrow."""
import functools, math, pathlib, random, sys
from PIL import Image, ImageDraw, ImageFilter

sys.dont_write_bytecode = True
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from fusion_art import lerp, noise, outlined, ramp, smooth
from fusion_art_tree import Field, put, tidy
from fusion_art_spirits import soft, veil
from fusion_art_glow import clamp
from fusion_art_shade import stage
from fusion_art_dragons import blank, burst, glint, light, strand, under

TAU = math.tau
NONE = (0, 0, 0, 0)
WHITE = (255, 255, 255, 255)
FLAT = .72           # the ground is seen from above at an angle: this much as high as wide
# From the line around it to the light.
BONE = ramp("16282c 44605c 86a08c c4d4ac eef2d4 ffffff")
SPIRIT = ramp("0a3440 0c7c78 20c8a0 84f4c4 e0fff0")
GRAVE = ramp("140e18 2a2230 40363e 5e5050")
STEEL = ramp("12141e 30384e 58647e 8c9ab4 c4d0e0 ffffff")
GILT = ramp("3c2408 885818 d09c30 f8dc78 fffad0")
GEM = ramp("3c0410 98081c e8202c ff7858 ffe8d0")
HOT = ramp("4c0810 b01818 f04c20 ffa440 fff0b8")
NIGHT = ramp("0c082c 1a1458 2c2890 4a4cc4 7c88ec")
MANE = ramp("7c1c6c d848a0 ff8cb8 ffd088 fff8dc")
FEATHER = ramp("30247c 6c5cd0 a89cf0 e0d4ff ffffff")
NEBULA = (150, 84, 212, 255)
ROCK = ramp("2c1a0c 5c3c1a 8c6428 bc9040 e0bc68 f8e4a4")
BELLY = ramp("3c2812 806030 c0a060 ecd898 fff6cc")
SOIL = ramp("1c1008 38220e 583a1a 7c5828 a47c40")
AMBER = ramp("5c2400 e08008 ffd030 fffcc0")


def mask_of(im): return im.getchannel("A").point(lambda v: 255 if v else 0)
def swollen(mask, by): return mask.filter(ImageFilter.MaxFilter(by * 2 + 1)) if by > 0 else mask


def drawn(f, tone, line, im=None):
    """Turns a field of strands into pixels. tone(x, y, i, light) gives the colour inside."""
    w, h = f.w, f.h
    if im is None: im = Image.new("RGBA", (w, h))
    p = im.load(); d = f.d
    for y in range(h):
        for x in range(w):
            i = y * w + x
            if d[i] > 1: continue
            p[x, y] = line if d[i] > 0 else tone(x, y, i, light(f, i))
    return im


def flame(size, cx, base, half, high, clock, seed, tones=SPIRIT, lean=0.0):
    """A fire that stands on `base`: noise that runs upwards, cut into tones, with a dark edge."""
    w, h = size; im, p = blank(w, h)
    for y in range(max(0, int(base - high)), min(h, int(base) + 1)):
        u = clamp((base - y) / high); wide = half * (1 - u) ** .55 * (.55 + .6 * u ** .25) * (.8 + .4 * soft(u * 3 + seed, clock * .7, seed)); mid = cx + lean * u * high + math.sin(u * 5.5 + clock * 1.6 + seed) * 2.6 * u
        if wide < .6: continue
        for x in range(max(0, int(mid - wide - 2)), min(w, int(mid + wide + 3))):
            v = 1 - abs(x + .5 - mid) / wide - u * .28 + (soft(x / 3.1, (y + clock * 4) / 4.6, seed) - .5) * 1.0
            if v > .08: p[x, y] = tones[4] if v > .82 else tones[3] if v > .58 else tones[2] if v > .3 else tones[1]
    return outlined(tidy(im, 3), tones[0])


# Ghost dragon ---------------------------------------------------------------------------------------------------------------------
VERT, RIB, FAR_RIB, WING_, FAR_WING, SKULL, JAW_, HORN_, LIMB = 1, 2, 3, 4, 5, 6, 7, 8, 9
SPINE = ((101, 32), (93, 36), (86, 44), (79, 52), (67, 55.5), (55, 54), (44, 56), (34, 62), (25, 70), (15, 73), (8, 67), (9, 58), (15, 56))


def along(line, step):
    """Points on a line at even distances, with the way the line runs there."""
    out = []; need = 0.0
    for a, b in zip(line, line[1:]):
        far = math.hypot(b[0] - a[0], b[1] - a[1])
        if far <= 0: continue
        while need <= far: k = need / far; out.append((lerp(a[0], b[0], k), lerp(a[1], b[1], k), (b[0] - a[0]) / far, (b[1] - a[1]) / far)); need += step
        need -= far
    return out


def ghost_pose(frame):
    w, h = 132, 100; ph = TAU * (frame - 4) / 6; bob = 2.0 * math.sin(ph); gape = 2 + 5.5 * max(0.0, math.sin(ph - .6)); flap = .2 * math.sin(ph + .8); f = Field(w, h)
    def at(x, y): k = clamp((60 - x) / 50); return (x + 2, y + 9 + bob * (1 - .6 * k) + 3.2 * k * k * math.sin(ph - 1.2 - k * 2))
    beads = along(smooth([at(*q) for q in SPINE], 10), 4.7); n = len(beads); chest = []
    for j, (x, y, dx, dy) in enumerate(beads):          # the spine: beads with a thorn on each
        s = j / (n - 1); r = 1.9 + 1.2 * math.sin(clamp(s / .55) * math.pi) ** .7 if s < .55 else lerp(1.9, .8, (s - .55) / .45); nx, ny = dy, -dx
        if ny > 0: nx, ny = -nx, -ny
        if s > .9: nx, ny = dy, -dx
        f.stamp(x, y, r, s * 100, 3, VERT)
        thorn = (2.4 + 4.2 * math.sin(clamp((s - .1) / .6) * math.pi)) if s < .8 else 1.5
        if j > 1 and s < .93: strand(f, [(x + nx * r * .6, y + ny * r * .6), (x + nx * (r + thorn) - dx * 1.5, y + ny * (r + thorn) - dy * 1.5)], [1.0, .4], 2.6, HORN_)
        if .27 < s < .5 and j % 2 == 0: chest.append((x, y, (s - .27) / .23))
    for j, (x, y, k) in enumerate(chest):          # the ribs, those of the far side shorter and darker
        long = 11 + 9 * math.sin(clamp(k * .9 + .1) * math.pi) ** .6
        strand(f, [(x + 4, y + 1), (x + 3.5, y + long * .5), (x + 5, y + long * .84), (x + 9, y + long * .93)], [1.1, 1.0, .8, .4], 1, FAR_RIB)
        strand(f, [(x, y + 1), (x - 3.4, y + long * .45), (x - 2.4, y + long * .86), (x + 3.4, y + long * 1.04)], [1.7, 1.6, 1.2, .45], 4, RIB)
    sx, sy = at(71, 55); skins = []
    for far, (ox, oy), k in ((True, (9, -3), .82), (False, (0, 0), 1.0)):          # the wing bones: arm, wrist, three long fingers and a claw
        def wp(x, y, c=math.cos(flap * (1.3 if far else 1)), s=math.sin(flap * (1.3 if far else 1))): x, y = (x - 71) * k, (y - 55) * k; return (sx + ox + x * c - y * s, sy + oy + x * s + y * c)
        elbow, wrist = wp(60, 37), wp(69, 17); tips = [wp(42, 4), wp(27, 17), wp(26, 37), wp(41, 46)]; kind = FAR_WING if far else WING_; z = .4 if far else 5
        strand(f, [wp(71, 55), elbow], [2.0 * k, 1.5 * k], z, kind); strand(f, [elbow, wrist], [1.6 * k, 1.3 * k], z, kind); strand(f, [wrist, wp(76, 8)], [1.2, .4], z, kind)
        for j, t in enumerate(tips): m = ((wrist[0] + t[0]) / 2 + (2, 0, -2, -3)[j], (wrist[1] + t[1]) / 2 - (3, 3, 1, -2)[j]); strand(f, [wrist, m, t], [1.25 * k, 1.0 * k, .4], z, kind)
        skins.append((far, wrist, tips))
    for hip, knee, foot, z in (((70, 58), (77, 66), (83, 63.5), 5), ((45, 58), (39, 69), (45, 75), 5)):          # small limbs with claws
        a, b, c = at(*hip), at(*knee), at(*foot); strand(f, [a, b], [1.5, 1.1], z, LIMB); strand(f, [b, c], [1.1, .8], z, LIMB)
        for q in (-.7, 0, .7): ang = math.atan2(c[1] - b[1], c[0] - b[0]) + q; strand(f, [c, (c[0] + math.cos(ang) * 3.6, c[1] + math.sin(ang) * 3.6)], [.75, .4], z, LIMB)
    hx, hy = at(101, 32)          # the skull: a long snout, a jaw on a hinge, horns that point backwards
    strand(f, [(hx - 1, hy - 1.5), (hx + 8, hy - .5), (hx + 19, hy + 3.6)], [5.4, 4.4, 2.5], 6, SKULL)
    strand(f, [(hx - 2, hy + 4.5), (hx + 8, hy + 6 + gape * .5), (hx + 17.5, hy + 6.4 + gape)], [2.3, 1.7, 1.1], 5.5, JAW_)
    for (x, y), (u, v), r in (((-4, -4), (-19, -11), 2.1), ((-1, -6), (-12, -17), 1.8), ((-4, 2), (-11, 5.5), 1.4)): strand(f, [(hx + x, hy + y), (hx + (x + u) / 2, hy + (y + v) / 2 + 1.5), (hx + u, hy + v)], [r, r * .7, .4], 6.2, HORN_)
    return f, skins, (hx, hy, gape, ph), at


def ghost_figure(frame):
    f, skins, (hx, hy, gape, ph), at = ghost_pose(frame); w, h = f.w, f.h; size = (w, h); im, p = blank(w, h)
    for far, wrist, tips in skins:          # shreds of skin that hang on the fingers
        if far: continue
        part = Image.new("RGBA", size); ImageDraw.Draw(part).polygon([(round(x), round(y)) for x, y in (wrist, *tips)], fill=veil(SPIRIT[1], 170)); q = part.load()
        for y in range(h):
            for x in range(w):
                if q[x, y][3] and (soft(x / 4.2, y / 6.5, 9) < .47 or math.hypot(x - wrist[0], y - wrist[1]) > 36 + 9 * soft(x / 5, y / 5, 2)): q[x, y] = NONE
        im.alpha_composite(tidy(part, 4))
    fire = flame(size, at(60, 0)[0] - 1, at(60, 75)[1], 12, 30, frame, 4); cut = fire.load()          # the fire in its ribs
    for y in range(h):
        for x in range(w):
            if cut[x, y][3] and y < at(x, 56)[1] - 9 * soft(x / 4, frame * .8, 3): cut[x, y] = NONE
    back = Field(w, h); n = w * h
    for i in range(n):
        if f.d[i] <= 1 and f.id[i] in (FAR_RIB, FAR_WING): back.d[i], back.r[i], back.id[i] = f.d[i], f.r[i], f.id[i]
    def tone(x, y, i, t):
        kind = f.id[i]; v = noise(x // 2, y // 2, 5)
        if kind in (FAR_RIB, FAR_WING): return BONE[(0, 1, 1, 2, 3)[t]]
        if kind == HORN_: return BONE[4 if t == 4 else 1 if t == 1 or f.t[i] < 22 else 3 if f.t[i] > 60 else 2]
        c = (0, 2, 3, 4, 5)[t] if kind in (SKULL, VERT) else (0, 1, 3, 4, 5)[t] if kind == RIB else (0, 1, 2, 3, 4)[t]
        return BONE[c - 1 if v < .16 and c > 2 else c]
    drawn(back, tone, BONE[0], im); im.alpha_composite(tidy(fire, 3))
    for i in range(n):
        if f.id[i] in (FAR_RIB, FAR_WING): f.d[i] = 9.0
    drawn(f, tone, BONE[0], im); p = im.load()
    ex, ey = round(hx + 5), round(hy - 2)          # the socket with a light in it, a nostril, teeth
    for i in range(-2, 3):
        for j in range(-1, 3):
            if abs(i) + abs(j - .5) < 3: p[ex + i, ey + j] = BONE[0]
    p[ex, ey] = SPIRIT[4]; p[ex + 1, ey] = SPIRIT[3]; p[ex, ey + 1] = SPIRIT[2]; p[ex - 1, ey] = SPIRIT[2]; p[round(hx + 18), round(hy + 2)] = BONE[0]
    for j in range(5):
        x = round(hx + 6 + j * 3.1); y = round(hy + 5.2 + j * .62)
        if p[x, y - 1][3]: p[x, y] = WHITE; p[x, y + 1] = BONE[3]
        if gape > 3 and j < 4: x2, y2 = round(hx + 7.5 + j * 3), round(hy + 4.6 + gape * (.5 + j * .15) + j * .1); p[x2, y2] = WHITE; p[x2, y2 - 1] = BONE[4]
    if gape > 4.4:          # spirit fire in its throat
        for j in range(5): x, y = round(hx + 5 + j * 2.4), round(hy + 6.4 + gape * .22 + j * .5); p[x, y] = SPIRIT[3 if j % 2 else 2]; p[x, y + 1] = SPIRIT[2 if gape > 6 else 1]
    return tidy(im)


@functools.lru_cache(None)
def ghost_dragon(frame):
    """The skeleton of a dragon floats: bones gather out of spirit fire, its jaw opens, fire burns in its ribs, it falls into bones and wisps."""
    w, h = 132, 100
    if frame >= 10:
        step = frame - 9; whole = ghost_figure(9)
        im = burst(whole, step, 6, 11, .04, 3.4, .96, lambda c, n, s: c if c[3] < 255 or s == 1 else NONE if c in SPIRIT else c)
        for j, (x, y) in enumerate(((36, 70), (60, 62), (84, 54), (108, 44))):          # what held them together goes up
            im = under(im, flame((w, h), x, y - step * 9, 6 - step, 30 - step * 4, frame + j, 8 + j))
        return tidy(im, 3)
    if frame >= 4: return ghost_figure(frame)
    whole = ghost_figure(4); g = (frame + 1) / 5; im, p = blank(w, h); q = whole.load(); near = swollen(mask_of(whole), (4, 5, 4, 2)[frame]).load()
    for y in range(h):
        for x in range(w):
            far = math.hypot(x - 64, (y - 58) * 1.3) / 66; v = soft(x / 3.4, (y + frame * 5) / 5, 2)
            if q[x, y][3] and far < g * 1.35 - .25 + v * .3: p[x, y] = q[x, y] if far < g * 1.35 - .42 + v * .3 or q[x, y] == BONE[0] else SPIRIT[4]
            elif near[x, y] and v > (.3, .36, .5, .62)[frame] + max(0, far - g - .25) * (1.2 if frame else 3): p[x, y] = SPIRIT[3] if q[x, y][3] else SPIRIT[2] if v > .66 else SPIRIT[1]
    return tidy(outline_only(im, SPIRIT, SPIRIT[0]), 3)


def outline_only(im, tones, line):
    """A line around the pixels of these tones only, where nothing else is."""
    w, h = im.size; a = im.load(); out = im.copy(); b = out.load(); these = set(tones)
    for y in range(h):
        for x in range(w):
            if not a[x, y][3] and any(0 <= x + i < w and 0 <= y + j < h and a[x + i, y + j] in these for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1))): b[x, y] = line
    return out


@functools.lru_cache(None)
def bone_flame(frame):
    """Spirit fire shoots up, ribs and claws of bone break out of it and sink again."""
    w, h = 44, 64; size = (w, h); cx, base = 22, 62; high = (16, 34, 50, 60, 57, 51, 43, 32, 21, 11)[frame]; half = (6, 8, 10, 11.5, 10.5, 9.5, 8, 7, 5.5, 4)[frame]; k = (0, .25, .7, 1, 1, .96, .84, .6, .32, 0)[frame]
    im = flame(size, cx, base, half, high, frame, 3); p = im.load()
    for x in range(w):          # light on the ground it stands in, torn
        e = abs(x + .5 - cx) / (half * 1.55)
        if e < 1 and noise(x // 2, frame // 2, 7) > .3 * e + .12:
            for y in range(base, base + (2 if e < .7 and noise(x // 3, 1, frame) > .4 else 1)): p[x, y] = SPIRIT[2] if e < .5 else SPIRIT[1]
    if frame == 3:          # the hit
        for y in range(base - 40, base):
            for x in range(cx - 4, cx + 5):
                if p[x, y] in SPIRIT[3:] and abs(x - cx) < 2 + 2.5 * soft(x / 2, y / 4, 2): p[x, y] = WHITE
    if k <= 0: return tidy(im, 3)
    f = Field(w, h)
    for s, (out, up, r), z in ((-1, (15, 46, 2.1), 3), (1, (14, 38, 1.9), 3), (-1, (8, 24, 1.4), 4), (1, (9.5, 28, 1.5), 4), (1, (4, 52, 1.2), 1)):          # ribs that bend towards each other, a claw at each end
        up *= k; top = base - up; x0 = cx + s * 3
        strand(f, [(x0, base + 1), (cx + s * out, base - up * .34), (cx + s * out * .92, base - up * .72), (cx + s * out * .5, top + 1), (cx + s * out * .3, top + (4 if z == 3 else 2))], [r, r, r * .85, r * .55, .4], z, 1 if z > 1 else 2, 8)
        if z == 3:
            for j, v in enumerate((.3, .52, .74)): x, y = cx + s * out * (.99, 1.0, .86)[j], base - up * v; strand(f, [(x, y), (x + s * (4.5 - j), y - 2.5 - j)], [1.0, .4], z - .5, 3)
    def tone(x, y, i, t):
        if f.id[i] == 2: return BONE[(0, 1, 1, 2, 3)[t]]
        c = (0, 1, 3, 4, 5)[t]; return BONE[c - 1 if noise(x // 2, y // 3, 5) < .2 and c > 2 else c] if y < base - 3 else BONE[1 if t < 3 else 2]
    return tidy(drawn(f, tone, BONE[0], im), 3)


@functools.lru_cache(None)
def buried(size, reach, rise, seed):
    """The skeleton in the ground: beads of its spine, ribs that stand in arches over it, a skull. `reach`: how far from the middle it shows."""
    w, h = size; mx, my = w / 2, h / 2; f = Field(w, h)
    line = smooth([(mx + x, my + y) for x, y in ((-82, 12), (-72, 33), (-51, 39), (-30, 24), (-9, 8), (13, 1), (35, -11), (53, -29))], 12); beads = along(line, 6.4); n = len(beads)
    for j, (x, y, dx, dy) in enumerate(beads):
        far = math.hypot(x - mx, (y - my) / FLAT) / 98; s = j / (n - 1)
        if far > reach: continue
        if noise(j, seed) > .16: f.stamp(x, y - 1, 2.2 + 1.3 * math.sin(s * math.pi), 0, 2 + y / 100, VERT)
        if not (.3 < s < .93) or j % 2: continue
        high = (10 + 15 * math.sin(clamp((s - .3) / .63) * math.pi) ** .6) * min(1, rise * (.55 + (reach - far) * 2.2)) * (.85 + .3 * noise(j, seed + 1))
        far_ = math.hypot(dx, dy / FLAT); nx, ny = -dy / FLAT / far_, dx / far_ * FLAT; wide = 9 + high * .42
        for side in (-1, 1):          # a rib comes out of the earth beside the spine, rises and bends over it
            if noise(j, side, seed + 2) < .1: continue
            fx, fy = x + nx * side * wide, y + ny * side * wide; cut = noise(j, side, seed + 3) < .3          # some are broken off
            pts = [(fx, fy + 1), (fx + nx * side * 3, fy - high * .5), (x + nx * side * wide * .72, y + ny * side * wide * .72 - high * .92), (x + nx * side * wide * .22, y + ny * side * wide * .22 - high * 1.08)]
            strand(f, pts[:3] if cut else pts, [2.2, 1.9, 1.4] if cut else [2.2, 1.9, 1.4, .45], 3 + fy / 100, (RIB if side * ny > 0 else FAR_RIB) + 16 * (j + (side > 0)))
    hx, hy = mx + 55, my - 32          # the skull at the end of the spine, half sunk
    if math.hypot(55, 32 / FLAT) / 98 < reach + .1:
        up = min(1, rise * 1.3)
        strand(f, [(hx - 2, hy + 2), (hx + 7, hy - 5 * up), (hx + 19, hy - 8 * up)], [5.4, 4.8, 2.6], 5, SKULL)
        for (x, y), (u, v) in (((-5, -2), (-19, -8)), ((-1, -5), (-9, -17))): strand(f, [(hx + x, hy + y * up), (hx + (x + u) / 2 - 1, hy + (y + v) / 2 * up + 1), (hx + u, hy + v * up)], [2.0, 1.5, .4], 5.2, HORN_)
    return f, line


@functools.lru_cache(None)
def bone_field(frame, size=(200, 144), seed=4):
    """Torn dark earth in which the skeleton of a dragon lies half buried. Fog of spirit light drifts over it in bands."""
    grown, beat, fade = stage(frame, 4, 4); w, h = size; mx, my = w / 2, h / 2; reach = min(1, grown) * 1.02; clock = beat if beat is not None else frame
    f, line = buried(size, round(reach, 2), (.45, .7, .9, 1)[frame] if frame < 4 else (1, .7, .4)[fade], seed); im, p = blank(w, h)
    pts = line[::5]
    def earth(x, y):
        dx, dy = x + .5 - mx, (y + .5 - my) / FLAT; ell = math.hypot(dx, dy) / 98; near = min(math.hypot(x - a, (y - b) / FLAT) for a, b in pts) / 40
        v = soft(x / 12 + seed, y / 6.5, seed) * .55 + soft(x / 4.3, y / 3, seed + 1) * .45
        return v + .52 - near * .56 - max(0, ell - .93) * 4 - max(0, ell - reach) * 3 - fade * .09
    row = None
    for y in range(h):
        above = row if y else [0] * w; row = [earth(x, y) for x in range(w)]
        for x in range(w):
            v = row[x]
            if v < .5: continue
            clod = soft(x / 3.1, y / 2.1, 6)
            c = GRAVE[0] if v < .535 else GRAVE[3] if above[x] < .5 or clod > .74 and v > .58 else GRAVE[2] if clod > .46 else GRAVE[1]
            p[x, y] = veil(c, 170) if fade == 2 or fade == 1 and v < .6 else c
    def tone(x, y, i, t):
        kind = f.id[i] % 16
        if kind == FAR_RIB: return BONE[(0, 1, 2, 3, 4)[t]]
        c = (0, 1, 3, 4, 5)[t] if kind != HORN_ else (0, 1, 2, 3, 4)[t]; return BONE[c - 1 if noise(x // 2, y // 3, 5) < .22 and c > 2 else c]
    if fade < 2: drawn(f, tone, BONE[0], im)
    hx, hy = int(mx + 61), int(my - 32 - 5 * min(1, (.45, .7, .9, 1)[min(frame, 3)] * 1.3))          # the socket
    if p[hx, hy] in BONE and fade < 2:
        for i, j in ((-1, 0), (0, 0), (1, 0), (2, 0), (0, 1), (1, 1), (0, -1), (1, -1)): p[hx + i, hy + j] = BONE[0]
        p[hx, hy] = SPIRIT[4 if clock % 2 else 3]; p[hx + 1, hy] = SPIRIT[2]
    fog, q = blank(w, h); drift = clock * 8          # the fog: long thin bands that drift
    for y in range(h):
        for x in range(w):
            dx, dy = x + .5 - mx, (y + .5 - my) / FLAT; ell = math.hypot(dx, dy) / 98
            if ell > reach + .04: continue
            band = soft((x - drift) / 44 + seed, y / 5.2, 8) * .72 + soft((x - drift * 1.7) / 13, y / 2.6, 9) * .28 - max(0, ell - .74) * 1.5 - (.1 if grown <= 1 else 0) * (4 - frame) / 4 - fade * .09
            if band > .6: q[x, y] = veil(SPIRIT[4], 170) if band > .79 and fade < 2 else veil(SPIRIT[3], 170) if band > .69 else veil(SPIRIT[2], 170) if band > .63 else veil(SPIRIT[1], 110)
    im.alpha_composite(tidy(fog, 4))
    return tidy(im, 3)


# Dragonslayer ---------------------------------------------------------------------------------------------------------------------
NOTCH = ((56, -1, 3.2), (65, 1, 2.0), (73, 1, 3.4), (84, -1, 2.4), (93, 1, 1.8), (101, -1, 2.8), (108, 1, 1.6))          # where the edge is chipped: row, side, how deep
CRACKS = ((45.5, .1), (63, -.5), (82, .42), (100, -.3))          # where it breaks: the row in the middle, how steep


def blade_half(y, side):
    if y < 44 or y > 118: return -1
    half = 8.6 - (y - 44) * .032 if y < 100 else 6.8 * max(0, 1 - (y - 100) / 18.5) ** .8
    for row, s, deep in NOTCH:
        if s == side and abs(y - row) < deep: half -= (deep - abs(y - row)) * 1.15
    return half


def crack_at(k, x): row, steep = CRACKS[k]; return row + steep * (x - 32) + (1.6 if (x // 3 + k) % 2 else -1.2)


@functools.lru_cache(None)
def sword(glow=0.0, cracked=0.0, flash=False):
    """A greatsword, point down: a notched blade, a guard of two dragon wings, a red gem. `glow`: how hot its fuller is."""
    w, h = 64, 120; cx = 32; im, p = blank(w, h); pen = ImageDraw.Draw(im)
    for y in range(44, 119):          # the blade
        for x in range(w):
            dx = x + .5 - cx; side = -1 if dx < 0 else 1; half = blade_half(y, side); e = half - abs(dx)
            if e <= 0: continue
            scratch = noise(x + y // 5, y // 3, 3)
            if abs(dx) < 1 and y < 99: c = STEEL[1] if not glow else HOT[min(4, int(1 + glow * 3.4 * (.7 + .5 * soft(1, y / 6 - glow * 3, 2))))]
            elif glow > .6 and abs(dx) < 2 and y < 97 and (y // 3) % 3: c = HOT[1] if side > 0 else HOT[2]
            elif side < 0: c = STEEL[5] if e < 1.2 else STEEL[3] if scratch < .13 else WHITE if (x + y * .55) % 43 < 3.2 and e > 2 else STEEL[4]
            else: c = STEEL[3] if e < 1.2 else STEEL[1] if scratch < .13 else STEEL[2]
            p[x, y] = WHITE if flash and c in STEEL[3:] else c
    for s in (-1, 1):          # the guard: two wings of dark steel with bones of gold
        def q(x, y): return (cx + s * x, y)
        skin = [q(3, 35), q(14, 27), q(24, 25), q(20, 31), q(23, 38), q(17, 38), q(17, 46), q(11, 42), q(4, 45)]
        pen.polygon(skin, fill=STEEL[1])
        for y in range(24, 48):
            for x in range(w):
                if p[x, y] == STEEL[1] and y < 44 and (y - 27) < abs(x - cx) * .5 - 1: p[x, y] = STEEL[2]
        for tip in (q(24, 25), q(23, 38), q(17, 46)): pen.line([q(14, 27), tip], fill=GILT[2])
        pen.line([q(3, 36), q(14, 27)], fill=GILT[2], width=2); pen.line([q(3, 35), q(13, 27)], fill=GILT[3]); pen.line([q(14, 27), q(15, 22)], fill=GILT[3])
    pen.rectangle([cx - 6, 40, cx + 5, 45], fill=GILT[2]); pen.line([cx - 6, 40, cx + 5, 40], fill=GILT[3]); pen.line([cx - 6, 45, cx + 5, 45], fill=GILT[1])
    for y in range(10, 34):          # the grip, wound
        for x in range(cx - 2, cx + 2): p[x, y] = GILT[1] if (y + (x - cx)) % 4 == 0 else (72, 28, 36, 255) if x < cx else (44, 16, 26, 255)
    pen.polygon([(cx - 1, 2), (cx - 4, 7), (cx - 1, 11), (cx, 11), (cx + 3, 7), (cx, 2)], fill=GILT[2]); p[cx - 1, 4] = p[cx - 2, 6] = GILT[4]; p[cx + 1, 8] = GILT[1]
    for y in range(33, 43):          # the gem
        for x in range(cx - 5, cx + 5):
            r = math.hypot(x + .5 - cx, y + .5 - 37.5)
            if r < 4.6: p[x, y] = GILT[1] if r > 3.6 else GEM[4] if glow > .5 and r < 1.6 else GEM[4 if glow else 3] if math.hypot(x + 1.5 - cx, y - 36) < 1.3 else GEM[1] if x - cx + y - 37 > 2 else GEM[3 if glow else 2]
    im = outlined(im, STEEL[0]); p = im.load()
    if cracked:          # bright lines where it will break
        for k in range(len(CRACKS)):
            for x in range(w):
                y = round(crack_at(k, x))
                if 0 <= y < h and p[x, y][3] and p[x, y] != STEEL[0] and abs(x - cx) < (9 if k else 7) * cracked + 1: p[x, y] = HOT[4] if cracked > .7 else HOT[3]; p[x, y - 1] = HOT[2] if p[x, y - 1][3] and p[x, y - 1] not in (HOT[4], HOT[3]) else p[x, y - 1]
    return im


def slayer_sword(frame=0):
    """The sword while it falls: thin streaks of air above it."""
    im = sword().copy(); p = im.load(); w, h = im.size
    for j, (x, top, low) in enumerate(((9, 4, 22), (15, 0, 19), (22, 6, 21), (41, 1, 20), (48, 5, 23), (55, 2, 20), (27, 0, 6), (36, 0, 5))):
        for y in range(top, low):
            if not p[x, y][3]: p[x, y] = veil(STEEL[4], 170) if y > low - 7 else veil(STEEL[3], 110)
            if j % 3 == 0 and y > low - 9 and not p[x + 1, y][3]: p[x + 1, y] = veil(STEEL[2], 110)
    return im


def pieces(im):
    """The sword cut along its cracks."""
    w, h = im.size; p = im.load(); out = [blank(w, h) for _ in range(len(CRACKS) + 1)]
    for y in range(h):
        for x in range(w):
            if p[x, y][3]: out[sum(1 for k in range(len(CRACKS)) if y > crack_at(k, x))][1][x, y] = p[x, y]
    return [o[0] for o in out]


# For each piece: where its middle ends up in the cell, and how far it turns on the way.
FALLEN = ((76, 109, -96), (25, 113, 74), (43, 116, -80), (62, 117, 100))


@functools.lru_cache(None)
def slayer_slam(frame):
    """The sword stands in the ground it has struck. Sparks fly, it glows, cracks and falls apart."""
    w, h = 104, 124; size = (w, h); im, p = blank(w, h); cx = 52; ox, oy = cx - 32, 22          # its point is 18 deep in the ground
    glow = (0, 0, .35, .6, .85, 1, 1, 1, .7, .4, .15, 0)[frame]; cracked = (0, 0, 0, 0, 0, 0, .5, 1, 1, 1, 1, 1)[frame]
    whole = sword(glow, cracked, frame == 0)
    if frame < 8: im.paste(whole.crop((0, 0, 64, h - oy)), (ox, oy))
    else:
        t = (.1, .5, 1, 1)[frame - 8]; parts = pieces(whole)
        for k in (4, 3, 2, 1, 0):
            part = parts[k]
            if k == 4: im.alpha_composite(part.crop((0, 0, 64, h - oy)), (ox, oy + (0, 1, 3, 5)[frame - 8])); continue          # the point stays in the ground
            box = part.getbbox(); mx, my = (box[0] + box[2]) / 2, (box[1] + box[3]) / 2; ex, ey, turn = FALLEN[k]; cut = part.crop(box).rotate(-turn * t, Image.NEAREST, expand=True)
            x = lerp(ox + mx, ex, t); y = lerp(oy + my, ey, t * t) - 10 * math.sin(t * math.pi) * (k % 2)
            if frame == 11: cut.putalpha(cut.getchannel("A").point(lambda v: 170 if v else 0))
            im.alpha_composite(cut, (max(0, round(x - cut.width / 2)), max(0, min(h - cut.height, round(y - cut.height / 2)))))
    p = im.load(); rng = random.Random(7)
    for x in range(cx - 24, cx + 25):          # the ground it broke: clods in a low torn ring
        e = abs(x + .5 - cx) / 24; top = h - 1 - 6.5 * max(0, 1 - e) ** .6 * (.5 + soft(x / 3.2, 2, 3)) * (1 if frame else .6)
        if noise(x // 2, 5) < .16 + e * .3: continue
        for y in range(round(top), h - (1 if noise(x // 2, 9) < .35 else 0)):
            c = SOIL[0] if y == round(top) or y == h - 1 else SOIL[3] if y == round(top) + 1 and noise(x, 3) > .4 else SOIL[2] if soft(x / 2.5, y / 2, 4) > .5 else SOIL[1]
            if abs(x - cx) > 7 - (h - y) * .3 or y > h - 5: p[x, y] = c
    for side in (-1, 1):          # cracks in the ground, lit while the sword glows
        x, y = cx + side * 9, h - 3
        for k in range((12, 18, 23)[min(frame, 2)] + (5 if side > 0 else 0)):
            x += side; y += (0, 1, 0, 0, -1, 0, 0, 1, -1, 0)[(k + (3 if side > 0 else 0)) % 10]; y = max(h - 5, min(h - 1, y))
            if k % 7 != 5: p[x, y] = HOT[min(4, int(glow * 4.2 * (1 - k / 30)))] if glow > .2 and frame < 10 else (58, 26, 30, 255)
    if frame < 3:          # the shock: sparks that fly out flat, white, then red
        far = (22, 40, 50)[frame]
        for j in range(34):
            a = rng.uniform(math.pi, TAU); long = rng.uniform(.4, 1) * far; back = long * (.3, .55, .8)[frame]; c, s_ = math.cos(a), math.sin(a) * rng.uniform(.25, .75)
            for k in range(int(back), int(long) + 1):
                x, y = round(cx + c * k * 1.04), round(h - 5 + s_ * k + (k * k) * .006 * frame)
                u = (k - back) / max(1, long - back)
                put(p, size, x, y, WHITE if u > .7 and frame < 2 else HOT[4] if u > .5 else HOT[3] if u > .3 or frame < 1 else HOT[2] if u > .12 else HOT[1], True)
                if j % 3 == 0 and frame < 2: put(p, size, x, y - 1, HOT[3] if u > .5 else HOT[2], False)
        if frame < 2:
            for x in range(cx - 13 + frame * 4, cx + 14 - frame * 4):
                for y in range(h - 12 + frame * 2, h - 3):
                    if math.hypot((x - cx) / 13, (y - h + 7) / 5) < 1 - frame * .3 and not (p[x, y] in STEEL[2:] and frame): p[x, y] = WHITE if math.hypot((x - cx) / 13, (y - h + 7) / 5) < .6 else HOT[4]
    elif frame < 10:          # embers that rise beside the blade while it glows
        for j in range(9):
            x = cx + rng.choice((-1, 1)) * rng.randrange(9, 22); y = h - 14 - rng.randrange(0, 70); y -= (frame * 5 + j * 11) % 30
            if 3 < y < h - 8 and (frame + j) % 3 and not p[x, y][3] and glow > .3: glint(p, size, x, y, (frame + j) % 3 == 1, (HOT[1], HOT[2], HOT[4]))
    return tidy(im)


@functools.lru_cache(None)
def slayer_mark(frame):
    """One long straight cut in the ground, thin as a needle at its ends. It is white with heat, then its edges glow and cool; scales of metal lie beside it."""
    w, h = 110, 78; size = (w, h); im, p = blank(w, h); heat = (1.3, 1.15, .95, .78, .6, .44, .3, .16, .06)[frame]; shown = (.6, 1, 1, 1, 1, 1, 1, 1, 1)[frame]; rng = random.Random(3)
    ax, ay, bx, by = 5, 51, 105, 26; long = math.hypot(bx - ax, by - ay); ux, uy = (bx - ax) / long, (by - ay) / long; dark = (58, 26, 30, 255)
    def edge(s, side): return (.5 + 4.6 * math.sin(clamp(s / max(.3, shown)) * math.pi) ** 1.25) * (.7 + .6 * noise(int(s * 21 + side), side, 4))
    def bend(s): q = s * 4.2 % 1; return 1.5 * (abs(q - .5) * 4 - 1) * math.sin(s * math.pi)
    def inside(x, y):
        s = ((x - ax) * ux + (y - ay) * uy) / long
        if not 0 < s < shown: return None
        off = (-(x - ax) * uy + (y - ay) * ux) - bend(s); side = -1 if off < 0 else 1; return edge(s, side) * (FLAT if side > 0 else .85) - abs(off), side, s
    for y in range(h):
        for x in range(w):
            got = inside(x, y)
            if not got or got[0] <= 0: continue
            e, side, s = got; flick = (soft(x / 3, y / 3 + frame, 6) - .5) * 1.2
            if heat > 1.1: c = WHITE if e > 1.6 else HOT[4] if e > .8 else HOT[3]
            elif e < 1: c = HOT[min(4, max(0, int(heat * 4.4 + flick)))] if heat > .1 else dark
            elif e < 2 and heat > .5: c = HOT[min(3, max(0, int(heat * 3.2 + flick - .6)))]
            else: c = (44, 10, 22, 255) if side < 0 and e < 2.6 else (18, 6, 14, 255)
            p[x, y] = c
    im = outlined(im, dark if heat < 1.1 else HOT[1]); p = im.load()
    for j, (s, side) in enumerate(((.17, -1), (.3, 1), (.36, 1), (.58, -1), (.83, 1), (.74, -1))):          # a few thin cracks run off it at a slant, each with a kink
        reach = rng.uniform(6, 17) * min(1, .4 + frame * .3); x0 = ax + ux * s * long; y0 = ay + uy * s * long + bend(s); lean = rng.choice((-.8, -.4, .5, .9)); kink = rng.randrange(3, 7)
        if s > shown - .05: continue
        x, y = x0, y0
        for k in range(int(reach + edge(s, side))):
            x += lean if k < kink else -lean * .6; y += side * FLAT; qx, qy = round(x), round(y)
            if 0 <= qx < w and 0 <= qy < h and not p[qx, qy][3]: p[qx, qy] = HOT[min(3, max(0, int(heat * 3.2 - k * .14)))] if heat > .36 else dark
    for j in range(9):          # scales of metal: small plates, lit from the upper left
        s = rng.uniform(.06, .94); side = rng.choice((1, -1)); far = rng.uniform(7, 16) * min(1, .5 + frame * .25); x = round(ax + ux * s * long - uy * side * far + rng.uniform(-3, 3)); y = round(ay + uy * s * long + bend(s) + side * far * FLAT)
        if s > shown or not (3 < x < w - 6 and 3 < y < h - 5) or frame > 6 and j % 2: continue
        shine = (j + frame) % 4 == 0; plate = (("eeee..", "ehhme.", ".emmde", "..eeee"), ("..e..", ".ehe.", ".ehme", "ehmde", "eeeee"), ("..eee", ".ehme", "ehmde", "eeee."))[j % 3]
        for k, row in enumerate(plate):
            for i, ch in enumerate(row):
                if ch != ".": p[x + i, y + k] = {"e": STEEL[0], "h": WHITE if shine else STEEL[5], "m": STEEL[4] if shine else STEEL[3], "d": STEEL[2]}[ch]
    if frame == 8:
        for y in range(h):
            for x in range(w):
                if p[x, y][3]: p[x, y] = veil(p[x, y], 170)
    return tidy(im)


# Star dragon ----------------------------------------------------------------------------------------------------------------------
BODY, HEAD_, MANE_, PLUME, WING2, ANTLER = 1, 2, 3, 4, 5, 6
GIRTH = (2.2, 4.1, 3.3, 2.6, 3.2, 4.3, 4.5, 4.0, 3.4, 2.8, 2.2, 1.6, 1.1)
STARS = tuple((.16 + .68 * noise(j, 1, 9), noise(j, 2, 9) * 1.3 - .65, j % 4 == 0) for j in range(15))          # where along the body, how far from its middle, large


@functools.lru_cache(None)
def star_dragon(direction, frame):
    """A slender dragon of night sky seen from above at an angle. It winds as it flies; stars shine in its body, its mane and tail are light."""
    w, h = 120, 96; size = (w, h); a = TAU * direction / 8; ca, sa = math.cos(a), math.sin(a); ph = TAU * frame / 4; flap = .25 + .55 * math.sin(ph)
    def at(u, v, z=0.0): return (w / 2 + u * ca - v * sa, h / 2 + (u * sa + v * ca) * .76 - z + 1)
    def side(s): return (.8 + 6.6 * s ** .8) * math.sin(TAU * s * 1.25 - ph)
    def along_(s): return 52 - 88 * s
    f = Field(w, h)
    for sgn in (-1, 1):          # small soft wings: three round feathers each
        u0, v0 = along_(.36), side(.36); c = math.cos(flap); lift = math.sin(flap)
        for j, (du, dv, r) in enumerate(((-13, 21, 2.7), (-13, 14, 2.5), (-10, 8, 2.2))):
            tip = at(u0 + du - 3 * lift, v0 + sgn * (3 + dv * c), 2 + dv * lift * .5); mid = at(u0 + du * .25, v0 + sgn * (3 + dv * c * .62), 2 + dv * lift * .32)
            strand(f, [at(u0 + 1, v0 + sgn * 2.5, 1), mid, tip], [1.6, r, r * .62], 1.4 + j * .1, WING2 + 16 * (j + (3 if sgn > 0 else 0)))
    for k in range(3):          # the tail: three ribbons of light
        pts = []
        for j in range(7):
            s = .9 + j * .055; q = j / 6; pts.append(at(along_(s) + 1, side(min(s, 1.0) if j < 2 else .98 + q * .2) * (1 if j < 2 else .8) + (k - 1) * (1 + 8.5 * q ** .8) + 2.4 * math.sin(q * 5 - ph + k * 2) * q))
        strand(f, pts, [1.5, 1.9, 1.7, 1.3, .9, .4], 2.2 + k * .1, PLUME + 16 * k, 4)
    line = [at(along_(j / 36), side(j / 36)) for j in range(37)]; strand(f, line, GIRTH, 3, BODY, 3)
    for j in range(8):          # the mane: locks of light that stream back from both sides of its neck
        s = .15 + (j // 2) * .058; sgn = (1, -1)[j % 2]; u, v = along_(s), side(s); long = 9 + 4 * noise(j, 3); wave = 2.2 * math.sin(ph + j * 1.7); g = GIRTH[min(12, round(s * 12))]
        strand(f, [at(u, v + sgn * (g - .6), 1), at(u - long * .5, v + sgn * (g + 3.2 + j % 3) + wave * .4, 2), at(u - long, v + sgn * (g + 3.5 + (j * 2) % 3) + wave, 1)], [1.5, 1.4, .4], 4 + j * .05, MANE_ + 16 * j)
    hu, hv = along_(.045), side(.045)
    for sgn in (-1, 1): strand(f, [at(hu - 2, hv + sgn * 2.5), at(hu - 8, hv + sgn * 7, 1), at(hu - 15, hv + sgn * 6, 1.5)], [1.4, 1.1, .4], 5, ANTLER + 16 * (sgn > 0))
    im, p = blank(w, h); n = w * h; twinkle = frame
    def tone(x, y, i, t):
        kind = f.id[i] % 16; run = f.t[i]
        if kind == BODY:
            if t == 2 and soft(run / 8 + 2, -f.d[i] * .8 + x * .03, 5) > .6: return NEBULA
            return NIGHT[(0, 1, 2, 3, 4)[t]]
        if kind in (MANE_, PLUME): c = 1 + (run > 22) + (run > 58 if kind == MANE_ else run > 45) + (t == 4 and run > 30); return MANE[min(4, c - (1 if t == 1 and c > 1 else 0))]
        if kind == ANTLER: return MANE[4 if t == 4 else 3]
        return FEATHER[(0, 1, 2, 3, 4)[t] if run > 30 else (0, 1, 1, 2, 3)[t]]
    d = f.d
    for y in range(h):
        for x in range(w):
            i = y * w + x
            if d[i] > 1: continue
            kind = f.id[i] % 16
            p[x, y] = (MANE[0] if kind in (MANE_, PLUME, ANTLER) else NIGHT[0] if kind == BODY else FEATHER[0]) if d[i] > 0 else tone(x, y, i, light(f, i))
    for j, (s, k, big) in enumerate(STARS):          # the stars in its body
        g = GIRTH[min(12, int(s * 12))]; x, y = at(along_(s), side(s) + k * g); x, y = int(x), int(y)
        if not (1 < x < w - 2 and 1 < y < h - 2) or f.id[y * w + x] != BODY or d[y * w + x] > -.6: continue
        lit = (j + twinkle) % 4
        if big and lit < 2:
            for q, r in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                if f.id[(y + r) * w + x + q] == BODY and d[(y + r) * w + x + q] <= 0: p[x + q, y + r] = (176, 196, 255, 255) if lit == 0 else NIGHT[4]
        p[x, y] = WHITE if lit < 3 else (255, 232, 150, 255)
    ex, ey = at(hu + 1.5, hv, .5); ex, ey = int(ex), int(ey)          # its eye
    if p[ex, ey][3]: p[ex, ey] = MANE[4]; q = (ex + (1 if ca > .3 else -1 if ca < -.3 else 0), ey + (1 if sa > .3 else -1 if sa < -.3 else 0)); p[q] = MANE[3] if p[q][3] else p[q]
    for j in range(6):          # dust of stars behind it
        q = ((j * .17 + frame * .25) % 1); x, y = at(along_(1.0) - 8 - q * 18, side(1.0) * .7 + (noise(j, 4) - .5) * 26 * (.4 + q)); x, y = int(x), int(y)
        if 2 < x < w - 3 and 2 < y < h - 3 and not p[x, y][3] and not p[x + 1, y][3] and not p[x, y + 1][3]: glint(p, size, x, y, j % 2 == 0 and q < .6, (MANE[0], MANE[2], MANE[4]))
    return tidy(im)


@functools.lru_cache(None)
def star_bite(frame):
    """A star bursts: a few uneven rays, then dust of stars."""
    w, h = 52, 52; size = (w, h); im, p = blank(w, h); mx, my = 26, 26; rng = random.Random(5)
    rays = [(rng.uniform(0, TAU / 7) + j * TAU / 7 + rng.uniform(-.25, .25), rng.choice((.42, .6, .78, 1.0)), rng.uniform(.8, 1.3)) for j in range(7)]
    core = (5.5, 7.5, 6, 3.5, 0, 0, 0)[frame]; reach = (10, 19, 24, 25, 25, 25, 25)[frame]; back = (0, 0, .25, .55, .8, 1, 1)[frame]
    def tone(v): return WHITE if v > .75 else MANE[4] if v > .5 else MANE[3] if v > .3 else MANE[2] if v > .12 else MANE[1]
    for y in range(h):
        for x in range(w):
            dx, dy = x + .5 - mx, y + .5 - my; r = math.hypot(dx, dy); ang = math.atan2(dy, dx); best = -1
            if core and r < core * (.75 + .25 * math.cos(ang * 4)): best = 1 - r / core * .7
            for a, long, thick in rays:
                if frame > 4: break
                da = (ang - a + math.pi) % TAU - math.pi; far = r * math.cos(da); off = abs(r * math.sin(da))
                if abs(da) > 1.2 or far > reach * long or far < reach * long * back: continue
                u = far / (reach * long); half = (2.6 * thick * (1 - u) ** .7 + .3) * (1 if frame < 3 else .7)
                if off < half: best = max(best, (1 - off / half) * (1.05 - u * .6) - frame * .08)
            if best > 0: p[x, y] = tone(best)
    im = outlined(tidy(im, 3), MANE[0]); p = im.load()
    for j in range(8 if frame > 1 else 0):          # the dust: a few stars that drift outwards, shrink and go out
        a = j * TAU / 8 + rng.uniform(-.3, .3); far = rng.uniform(.5, 1) * (4 + frame * 3.1); x, y = int(mx + math.cos(a) * far), int(my + math.sin(a) * far); big = (2, 2, 2, 2, 2, 1, 0)[frame] - (j % 3 == 1) - (frame > 3 and j % 2)
        if big < 0 or not (4 < x < w - 5 and 4 < y < h - 5) or frame < 4 and p[x, y][3] and p[x, y] != MANE[0]: continue
        twinkle(p, x, y, big, (MANE[0], MANE[2], MANE[4]) if j % 2 else (NIGHT[2], NIGHT[4], (216, 228, 255, 255)))
    return im


def twinkle(p, x, y, big, tones):
    """A small star with four rays. tones: edge, ray, core."""
    if big == 0:
        for q, r in ((1, 0), (-1, 0), (0, 1), (0, -1)): p[x + q, y + r] = tones[0]
        p[x, y] = tones[2]; return
    for q, r in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        p[x + q, y + r] = tones[1]; p[x + q * 2, y + r * 2] = tones[1] if big > 1 else tones[0]
        if big > 1: p[x + q * 3, y + r * 3] = tones[0]
    for q, r in ((1, 1), (-1, 1), (1, -1), (-1, -1)): p[x + q, y + r] = tones[0]
    p[x, y] = WHITE


RIPS = ((0, 0, -.3, 95, 27), (-24, 4, .9, 70, 23), (40, -6, -1.3, 62, 19), (-58, -6, -1.0, 36, 12), (64, 14, .55, 34, 11))          # the rips of the window: where, which way, half as long, half as wide


@functools.lru_cache(None)
def star_sky(frame, size=(200, 144), seed=7):
    """A window torn into the ground: one long rip and a few that run off it. Below it lies a night sky: a milky way, stars that twinkle."""
    grown, beat, fade = stage(frame, 4, 4); w, h = size; mx, my = w / 2, h / 2; im, p = blank(w, h); clock = beat if beat is not None else frame
    open_ = (.3, .58, .82, 1)[frame] if frame < 4 else (1, .78, .45)[fade]
    turned_ = [(ox, oy, math.cos(a), math.sin(a), long, wide) for ox, oy, a, long, wide in RIPS]
    def level(x, y):
        dx, dy = x + .5 - mx, (y + .5 - my) / FLAT; best = -1.0; torn = (soft(x / 7 + seed, y / 5, seed) - .5) * .5 + (soft(x / 2.6, y / 2.2, seed + 1) - .5) * .16 + .2 * abs((x + y * .5) / 9 % 1 - .5)
        for k, (ox, oy, c, s_, long, wide) in enumerate(turned_):
            ax = (dx - ox) * c + (dy - oy) * s_; ac = -(dx - ox) * s_ + (dy - oy) * c; long *= open_ if k == 0 else clamp(open_ * 1.6 - .6)
            if long < 3 or abs(ax) >= long: continue
            best = max(best, 1 - abs(ac) / (wide * (.35 + .65 * open_) * (1 - (ax / long) ** 2) ** .8 + .01) + torn)
        return best
    rows = [[level(x, y) for x in range(w)] for y in range(h)]; drift = (0, 1, 2, 1)[clock % 4]
    for y in range(h):
        for x in range(w):
            v = rows[y][x]
            if v <= 0: continue
            up3 = rows[max(0, y - 3)][x] <= 0; up1 = rows[max(0, y - 1)][x] <= 0; rim = up1 or rows[min(h - 1, y + 1)][x] <= 0 or rows[y][max(0, x - 1)] <= 0 or rows[y][min(w - 1, x + 1)] <= 0
            if rim: p[x, y] = MANE[3 if (x // 3 + y // 2 + clock) % 4 else 4] if fade < 2 else MANE[1]; continue
            if up3: p[x, y] = (52, 24, 84, 255) if rows[max(0, y - 2)][x] <= 0 else NIGHT[0]; continue          # the far wall of the hole
            band = (x - mx) * .42 + (y - my) * 1.0 + 9 * math.sin(x / 26 + 1); milk = 1 - abs(band + drift) / 15; cloud = soft((x + drift) / 7, y / 4.5, 3) * .6 + soft(x / 2.6, y / 2.2, 4) * .4
            m = milk * .75 + cloud * .5
            c = NIGHT[0] if soft(x / 17, y / 11, 8) < .42 else NIGHT[1]
            if milk > 0:
                if m > 1.0: c = (236, 200, 255, 255) if cloud > .68 else MANE[2] if cloud > .6 else NEBULA
                elif m > .84: c = NEBULA if cloud > .56 else NIGHT[3]
                elif m > .62: c = NIGHT[3] if cloud > .5 else NIGHT[2]
                elif m > .4: c = NIGHT[2] if cloud > .45 else NIGHT[1]
            p[x, y] = c
    rng = random.Random(seed)
    for j in range(150):          # the stars
        x, y = rng.randrange(6, w - 6), rng.randrange(6, h - 6); lit = (j + clock) % 4
        if min(rows[y + r][x + q] for q, r in ((0, 0), (3, 0), (-3, 0), (0, 3), (0, -5))) <= .02 or fade == 2 and j % 2: continue
        if j % 5 == 0 and lit < 2: twinkle_soft(p, x, y, lit == 0, (176, 196, 255, 255) if j % 12 else MANE[2])
        elif lit < 3: p[x, y] = WHITE if lit < 2 else NIGHT[4]; p[x + 1, y] = NIGHT[4] if j % 3 == 0 else p[x + 1, y]
    im = outlined(im, MANE[0])
    if fade == 2:
        p = im.load()
        for y in range(h):
            for x in range(w):
                if p[x, y][3]: p[x, y] = veil(p[x, y], 170)
    return tidy(im, 3)


def twinkle_soft(p, x, y, big, colour):
    for q, r in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        p[x + q, y + r] = colour
        if big: p[x + q * 2, y + r * 2] = NIGHT[3]
    p[x, y] = WHITE


# Earth dragon ---------------------------------------------------------------------------------------------------------------------
NECK_, FRONT, CROWN, CHIN, THORN = 1, 2, 3, 4, 5


def earth_pose(frame):
    w, h = 128, 96; live = 4 <= frame < 10; ph = TAU * (frame - 4) / 6 if live else 0
    sink = (60, 38, 18, 5)[frame] if frame < 4 else (26, 62)[frame - 10] if frame >= 10 else 0
    roar = max(0.0, math.sin(ph - .3)) if live else (0, 0, .15, .3)[frame] if frame < 4 else .2; gape = 2.5 + 11 * roar; turn = (-.2 * math.cos(ph) if live else -.2) - (.25 if frame >= 10 else 0); sway = 2.5 * math.sin(ph) if live else 0
    def at(x, y): k = clamp((96 - y) / 60); return (x + 5 + sway * k, y + sink)
    px, py = at(70, 35)
    def head(x, y): c, s = math.cos(turn), math.sin(turn); x, y = x - 70, y - 35; return (px + x * c - y * s, py + x * s + y * c)
    f = Field(w, h)
    neck = [at(42, 104), at(38, 78), at(44, 56), at(56, 41), at(70, 35)]
    for j, k in enumerate((.12, .26, .4, .54, .68, .82, .94)):          # blunt thorns of rock along its back
        line = smooth(neck, 10); q = line[int(k * (len(line) - 1))]; r = line[min(len(line) - 1, int(k * (len(line) - 1)) + 2)]; dx, dy = r[0] - q[0], r[1] - q[1]; far = math.hypot(dx, dy) or 1; nx, ny = dy / far, -dx / far; long = 15 + 3 * math.sin(k * math.pi) + (j % 2) * 2; rad = lerp(14.5, 10.5, k)
        strand(f, [(q[0] + nx * (rad - 3), q[1] + ny * (rad - 3)), (q[0] + nx * (rad + long - 13) - dx / far * 2, q[1] + ny * (rad + long - 13) - dy / far * 2)], [3.6, .7], 1.5, THORN + 16 * j)
    strand(f, neck, [15.5, 14.5, 13, 11.5, 10.5], 2, NECK_, 10)
    strand(f, [at(52, 104), at(49, 80), at(54, 62), at(63, 50), head(74, 43)], [7.5, 7, 6.2, 5.4, 4.6], 2.5, FRONT, 10)          # the softer front of its throat
    strand(f, [head(72, 33), head(88, 32), head(103, 36), head(113, 41)], [10.5, 9.6, 7, 4.6], 4, CROWN, 8)
    strand(f, [head(76, 43), head(90, 46 + gape * .45), head(101, 46.5 + gape * .8), head(108, 45 + gape)], [5.2, 4.4, 3.4, 2.4], 3, CHIN, 8)
    for (x, y), (u, v), r in (((76, 25), (60, 15), 3.4), ((82, 24), (71, 9), 3.0), ((70, 38), (58, 40), 2.6), ((90, 25), (86, 17), 2.0)): strand(f, [head(x, y), head((x + u) / 2 - 1, (y + v) / 2 + 2), head(u, v)], [r, r * .72, .5], 4.2, THORN + 16 * (8 + int(r * 3)))
    return f, head, at, (sink, gape, ph, live, roar)


@functools.lru_cache(None)
def earth_dragon(frame):
    """The head and neck of a worm dragon of rock break out of the ground. It roars and turns its head, sand runs off it, it dives back."""
    f, head, at, (sink, gape, ph, live, roar) = earth_pose(frame); w, h = f.w, f.h; size = (w, h)
    def tone(x, y, i, t):
        kind = f.id[i] % 16; run = f.t[i]; facet = soft(x / 5.5 - y / 11, y / 4.2 + x / 13, 6); crack = noise(x // 2 + y // 4, y // 2, 4) < .07
        if kind == FRONT:
            if run * .22 % 1 < .13: return BELLY[1]
            return BELLY[(0, 1, 2, 3, 4)[t] if facet < .7 or t != 2 else 3]
        if kind == THORN: return ROCK[5 if t == 4 else 1 if t == 1 or run < 20 else 4 if run > 62 else 3 if t == 3 else 2]
        if kind == NECK_ and run * .09 % 1 < .1 and f.d[i] < -1: return ROCK[1]          # the seams between its plates
        c = (0, 1, 2, 3, 5)[t]
        if t == 2 and facet > .64: c = 3
        elif t == 3 and facet > .58: c = 4
        elif t == 2 and facet < .22 or crack and t > 1: c = c - 1
        return ROCK[c]
    im = drawn(f, tone, ROCK[0]); p = im.load()
    ex, ey = head(92, 30); ex, ey = round(ex), round(ey)          # an amber eye under a heavy brow, a nostril, teeth of rock
    if 3 < ey < h - 3:
        for i in range(-3, 4):
            for j in range(-2, 3):
                if abs(i) + abs(j) * 1.4 < 4.2: p[ex + i, ey + j] = ROCK[0]
        for i, j, c in ((-1, 0, AMBER[1]), (0, 0, AMBER[2]), (1, 0, AMBER[3]), (2, 0, AMBER[1]), (0, 1, AMBER[1]), (1, 1, AMBER[2]), (-1, 1, AMBER[0]), (1, -1, AMBER[1]), (0, -1, AMBER[0])): p[ex + i, ey + j] = c
        p[ex + 1, ey] = ROCK[0] if roar > .5 else AMBER[3]
        nx, ny = head(110, 37); nx, ny = round(nx), round(ny)
        if 1 < ny < h - 2 and p[nx, ny][3]: p[nx, ny] = p[nx + 1, ny] = ROCK[0]
        for j in range(5):
            x, y = head(88 + j * 4.6, 41.5 + j * .9); x, y = round(x), round(y)
            if 1 < y < h - 4 and 1 < x < w - 2 and p[x, y - 1][3]:
                for k in range(3 if j % 2 == 0 else 2): p[x, y + k] = BELLY[4]; p[x + 1, y + k] = BELLY[2] if k < 2 else p[x + 1, y + k]
            x, y = head(90 + j * 4, 43.5 + gape * (.5 + j * .11) + j * .2); x, y = round(x), round(y)
            if gape > 5 and 4 < y < h - 2 and 1 < x < w - 2 and p[x, y + 1][3]: p[x, y] = BELLY[4]; p[x, y - 1] = BELLY[3]; p[x + 1, y] = BELLY[2]
    back, bp = blank(w, h)
    for j, (x0, y0) in enumerate(((60, 62), (67, 58), (36, 60), (80, 56), (48, 78))):          # sand that runs off it
        x0, y0 = at(x0, y0); x0 = round(x0 + (j * 3 + frame) % 3 - 1); top = round(y0) + (frame * 4 + j * 5) % 9
        if frame < 2 or frame > 10: continue
        for y in range(max(0, top), h - 5):
            if (y - frame * 5 + j * 3) % 11 < 7 and not p[x0, y][3]: bp[x0, y] = BELLY[3] if (y + j) % 3 else BELLY[2]; bp[x0 + 1, y] = BELLY[1] if (y - frame * 5 + j * 3) % 11 < 4 and not p[x0 + 1, y][3] else bp[x0 + 1, y]
    im = under(im, back); p = im.load()
    g = (.55, .8, .95, 1)[frame] if frame < 4 else (1, .9)[frame - 10] if frame >= 10 else 1          # the earth it broke through
    heap, hp = blank(w, h)
    for cx, half, high, seed in ((57, 47 * g, 15 * g, 3), (32, 21 * g, 9 * g, 8), (90, 25 * g, 8 * g, 5)):
        for x in range(max(0, int(cx - half)), min(w, int(cx + half) + 1)):
            e = abs(x + .5 - cx) / half
            if e >= 1: continue
            top = h - 1 - high * (1 - e * e) ** .7 * (.6 + .8 * soft(x / 5 + seed, seed * 3.1, seed)); foot = h - 1 - (round(noise(x // 2, seed) * 2.4) if e > .5 or noise(x // 3, seed + 1) < .3 else 0)
            for y in range(max(0, round(top)), foot + 1):
                q = y - round(top); v = soft(x / 3.4 + seed, y / 2.4, seed + 2)
                hp[x, y] = SOIL[0] if q == 0 and noise(x // 2, seed + 4) > .25 or y == foot else SOIL[4] if q == 1 and v > .35 else SOIL[3] if q < 2 + 4 * v and v > .3 else SOIL[1] if v < .34 else SOIL[2]
    im.alpha_composite(heap); p = im.load()
    for j in range(9 if frame < 4 or frame >= 10 else 0):          # clods it throws up
        a = math.radians(-165 + j * 19 + 14 * noise(j, 7)); step = frame if frame < 4 else frame - 9; far = (12 + step * 9) * (.6 + .7 * noise(j, 2)); x, y = int(57 + math.cos(a) * far * 1.5), int(88 + math.sin(a) * far * 1.25 + step * step * 1.2)
        if not (2 < x < w - 4 and 2 < y < h - 4): continue
        for i, k, c in ((0, 0, SOIL[4]), (1, 0, SOIL[3]), (0, 1, SOIL[2]), (1, 1, SOIL[1]), (2, 0, SOIL[1] if j % 2 else None), (2, 1, SOIL[0] if j % 2 else None), (-1, 0, SOIL[0]), (-1, 1, SOIL[0]), (0, 2, SOIL[0]), (1, 2, SOIL[0]), (0, -1, SOIL[0]), (1, -1, SOIL[0])):
            if c: put(p, size, x + i, y + k, c, True)
    return tidy(im)


@functools.lru_cache(None)
def fangs(rise, shut):
    w, h = 48, 68; cx, base = 24, 67; f = Field(w, h)
    for s, big, z in ((1, 1.0, 2), (-1, 1.0, 3), (1, .56, 4), (-1, .5, 4.2)):
        up = (52 if big == 1 else 27) * rise * (1.0 if s < 0 else .8 if big == 1 else 1.15); x0 = cx + s * (13 if big == 1 else 7)
        tip = (lerp(x0 + s * 2, (cx + 7 if s < 0 else cx - 5) if big == 1 else x0 - s * 2.5, shut), base - up); mid = (x0 + s * (3.6 - 1.4 * shut) * big, base - up * .5); low = (x0 + s * 1.5, base - up * .2)
        strand(f, [(x0, base + 4), low, mid, ((mid[0] + tip[0]) / 2 + s * 2.4 * big, (mid[1] + tip[1]) / 2 - up * .06), tip], [5.6 * big + .6, 5.4 * big + .5, 4.6 * big + .4, 2.8 * big + .3, .45], z, 1 + int(z * 2), 8)
    return f


@functools.lru_cache(None)
def earth_fang(frame):
    """Curved fangs of rock come out of the ground, snap shut, and crumble."""
    w, h = 48, 68; size = (w, h); cx = 24; rise = (.3, .58, .82, .96, 1, 1, 1)[min(frame, 6)]; shut = (0, 0, 0, .3, 1, 1, 1)[min(frame, 6)]; f = fangs(rise, shut)
    def tone(x, y, i, t):
        run = f.t[i]; small = f.id[i] >= 9; facet = soft(x / 4.2 + y / 9, y / 3.6, 5 + f.id[i])
        if run * .1 % 1 < .1 and f.d[i] < -1 and run < 78: return ROCK[1]
        c = (0, 1, 2, 3, 5)[t] if not small else (0, 2, 3, 4, 5)[t]
        if run > 84 and t > 1: c = min(5, c + 1)
        elif t == 2 and facet > .62: c += 1
        elif t >= 2 and facet < .24: c -= 1
        return ROCK[c]
    im = drawn(f, tone, ROCK[0]); p = im.load()
    if frame == 4:          # the hit: they strike each other
        for j, (q, r) in enumerate(((0, -5), (-5, -3), (5, -3), (-7, 2), (7, 1), (-3, -8), (4, -8))):
            x, y = cx + q, 15 + r
            for k in range(3): put(p, size, x + (q > 0) * k - (q < 0) * k, y - (k if r < 0 else 0), WHITE if k < 2 else BELLY[3], True)
    if frame >= 7: im = burst(im, frame - 6, 3, 6, .07, 1.5, .9); p = im.load()
    g = (.5, .8, 1, 1, 1, 1, 1, 1, .95, .85, .7)[frame]
    for mx_, half, high, seed in ((cx, 21.5 * g, 7 * g, 4), (cx - 9, 10 * g, 5 * g, 9)):          # the rubble they stand in
        for x in range(max(0, int(mx_ - half)), min(w, int(mx_ + half) + 1)):
            e = abs(x + .5 - mx_) / half
            if e >= 1: continue
            top = h - 1 - high * (1 - e * e) ** .7 * (.5 + soft(x / 3.4 + seed, seed, seed)); foot = h - 1 - (round(noise(x // 2, seed) * 2.6) if e > .45 or noise(x // 3, seed + 1) < .35 else 0)
            for y in range(round(top), foot + 1):
                q = y - round(top); v = soft(x / 3 + seed, y / 2.2, seed + 2); p[x, y] = SOIL[0] if q == 0 and noise(x // 2, seed + 4) > .3 or y == foot else SOIL[4] if q == 1 and v > .4 else SOIL[3] if v > .56 else SOIL[1] if v < .3 else SOIL[2]
    return tidy(im)


@functools.lru_cache(None)
def furrow(size, seed):
    """The winding line a dragon dug: for every pixel how far from it, and where along it."""
    w, h = size; mx, my = w / 2, h / 2; f = Field(w, h)
    strand(f, [(mx + x * .9, my + y) for x, y in ((-93, -12), (-72, -37), (-44, -31), (-23, -8), (0, 0), (23, 8), (45, 31), (73, 36), (94, 12))], [20, 20], 1, 1, 12)
    return f


@functools.lru_cache(None)
def burrow_web(frame, size=(208, 150), seed=6):
    """One long winding furrow, torn up from below: an open trench with a lit wall, the earth thrown up in clods on both sides. A back of rock moves along in it."""
    grown, beat, fade = stage(frame, 5, 3); w, h = size; f = furrow(size, seed); im, p = blank(w, h); d = f.d; n = w * h; reach = min(1, grown) * 51
    at_ = (24, 50, 76)[beat] if beat is not None else -99          # where its back shows
    exist = [0] * n
    for y in range(h):
        for x in range(w):
            i = y * w + x
            if d[i] > 0: continue
            t = f.t[i]; away = abs(t - 50)
            if away > reach: continue
            end = clamp((reach - away) / 3.5 + .3); q = (d[i] + 20) / end
            trench = 1.5 + 6.5 * soft(t / 5.5 + seed, 1, seed) ** 1.3 + (2.5 if abs(t - at_) < 9 else 0)
            if q < trench: exist[i] = 1; continue
            clod = soft(x / 4.4 + seed, y / 3.2, seed + 1) * .68 + soft(x / 11, y / 8, seed + 2) * .32
            if q < 19.5 and clod > .2 + clamp((q - trench - 3) / 12) * .5 + fade * .06: exist[i] = 2
    for y in range(1, h - 1):
        for x in range(1, w - 1):
            i = y * w + x; e = exist[i]
            if not e: continue
            t = f.t[i]; gx = d[i + 1] - d[i - 1]; gy = d[i + w] - d[i - w]; lit = gx + gy < -.2; q = d[i] + 20; v = soft(x / 2.3, y / 2, 4)
            if e == 1:
                wall = exist[i - w] == 2 or exist[i - 1] == 2 or exist[max(0, i - 2 * w)] == 2          # under the far rim: shade
                near = exist[i + w] == 2 or exist[i + 1] == 2 or exist[min(n - 1, i + 2 * w)] == 2          # the wall that looks at the light
                if abs(t - at_) < 9 and q < 5.6 and fade == 0: c = ROCK[1] if int(t * 1.1) % 3 == 0 else ROCK[5] if gx + gy < -.1 and q > 2 else ROCK[4] if q < 3 else ROCK[2]          # the plates of its back
                else: c = (22, 12, 8, 255) if wall else SOIL[3] if near and v > .3 else SOIL[2] if near else SOIL[2] if v > .72 else SOIL[1]
            else:
                edge = not (exist[i - 1] and exist[i + 1] and exist[i - w] and exist[i + w])
                if edge: c = SOIL[0] if not exist[i + w] or not exist[i + 1] or exist[i + w] == 1 else BELLY[2] if lit else SOIL[4]
                else: c = (BELLY[2] if v > .62 else SOIL[4] if v > .3 else SOIL[3]) if lit or v > .7 else (SOIL[3] if v > .45 else SOIL[2])
                if grown <= 1 and abs(t - 50) > reach - 5 and v > .4: c = BELLY[3]          # fresh dust where it grows
                elif abs(t - at_) < 11 and v > .56: c = BELLY[3]
            p[x, y] = veil(c, 170) if fade == 2 or fade == 1 and e == 2 and q > 12 else c
    return tidy(im, 3)


def pictures():
    return {
        "ghost_dragon": ([ghost_dragon(i) for i in range(12)], 1, 9, False, False), "bone_flame": ([bone_flame(i) for i in range(10)], 1, 13, False, False), "bone_field": ([bone_field(i) for i in range(10)], 1, 10, False, False),
        "slayer_sword": ([slayer_sword()], 1, 1, False, False), "slayer_slam": ([slayer_slam(i) for i in range(12)], 1, 13, False, False), "slayer_mark": ([slayer_mark(i) for i in range(9)], 1, 11, False, False),
        "star_dragon": ([star_dragon(d, i) for d in range(8) for i in range(4)], 8, 9, True, False), "star_bite": ([star_bite(i) for i in range(7)], 1, 15, False, False), "star_sky": ([star_sky(i) for i in range(10)], 1, 10, False, False),
        "earth_dragon": ([earth_dragon(i) for i in range(12)], 1, 9, False, False), "earth_fang": ([earth_fang(i) for i in range(11)], 1, 12, False, False), "burrow_web": ([burrow_web(i) for i in range(10)], 1, 10, False, False),
    }


def icons():
    return {"DRAGON+GHOST": ghost_dragon(7).crop((79, 16, 127, 64)), "DRAGON+STEEL": sword(.6).crop((8, 13, 56, 61)), "DRAGON+FAIRY": star_dragon(2, 0).crop((36, 48, 84, 96)), "DRAGON+GROUND": earth_dragon(7).crop((74, 8, 122, 56))}
