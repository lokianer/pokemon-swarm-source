"""More pictures of fused attacks for fusion_art.py: hellfire, the shadow dragon, obsidian and the nightmare.

All of them are drawn by this file, nothing comes from the games. Four dark shows, and each has a light of its own at its edges so
that none of them is a black lump: crimson for the gate of hell, magenta for the dragon of shadow, a white violet for the blades of
volcanic glass, a pale pink for the horse of the night. The things are strands that get thin towards their ends; the grounds are
fissures in long bows, shadow that creeps on claws, broken plates of glass and banks of mist with eyes in them."""
import functools, math, pathlib, random, sys
from PIL import Image, ImageDraw

sys.dont_write_bytecode = True
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from fusion_art import lerp, noise, outlined, ramp, smooth
from fusion_art_tree import Field, put, tidy
from fusion_art_spirits import soft, veil
from fusion_art_glow import clamp, loopy
from fusion_art_shade import stage
from fusion_art_dragons import blank, burst, glint, light, mound, strand, way

TAU = math.tau
NONE = (0, 0, 0, 0)
WHITE = (255, 255, 255, 255)
FLAT = .72           # the ground is seen from above at an angle: this much as high as wide
# From the line around it to the light.
CRIM = ramp("40040c 900c18 dc1c24 ff6020 ffbc48 fff4c8")
STONE = ramp("120a0e 24161a 3c2628 5c3c38 8c5c4c")
HORN = ramp("6c0c18 0c0608 1e0c10 44101a f02c3c")
CHAR = ramp("0e0608 1e0e10 341a1a 54302c")
ASH = ramp("3c2c2c 6c5c58 a09490")
NIGHT = ramp("a8188c 0c0818 1c1030 38205c ff5cd8")              # the dragon of shadow: line, shade, body, light, rim
MAGENTA = ramp("5c0c64 a8188c e838c0 ff84e4 ffd8f8")
MEMBRANE = ramp("a8188c 140c26 26163e")
GLASS = ramp("3c2484 08060e 141024 2a2048 5a48a0 b8a0f0 f4ecff")          # line, deep, body, facet, ripple, edge, glint
MARE = ramp("6c3c9c 0c0818 1c1230 3a2458 ffc4ec")               # the horse: line, shade, body, light, rim
PINK = ramp("6c3c9c b468d0 f0a0e0 ffd0f0 fff4fc")               # its flames: line, edge, body, light, core
BONE = ramp("5c3c7c a888b8 e4d0e4 fff4f8")
MIST = ((20, 12, 40, 110), (20, 12, 40, 170), (12, 8, 26, 255))


def solid(im): return im.point([*range(256)] * 3 + [255 if a else 0 for a in range(256)])


def clipped(im, ground):
    """Nothing below the ground."""
    p = im.load()
    for y in range(ground, im.height):
        for x in range(im.width): p[x, y] = NONE
    return im


# Hellfire -------------------------------------------------------------------------------------------------------------------------
PILLAR, ARCH, TUSK = 1, 3, 5
EYE = ("ro....", "ywyo..", ".oyyr.", "...r..")


def hell_gate(frame, k=1.0):
    """A gate of stone that wears black horns. Fire of crimson and black burns in it, and something looks out of it."""
    w, h = round(120 * k), round(108 * k); size = (w, h); live = 4 <= frame < 10; clock = (frame - 4) % 6
    sink = ((78, 50, 23, 6)[frame] if frame < 4 else 0 if live else (32, 68)[frame - 10]) * k; ground = h - 2
    def at(x, y): return (w / 2 + (x - 60) * k, h - (108 - y) * k + sink)
    def wide(*r): return [max(.5, v * k) for v in r]
    f = Field(w, h)
    strand(f, [at(33, 110), at(32, 86), at(34, 62), at(37, 46)], wide(9.5, 7.6, 7.2, 6.6), 1, PILLAR)
    strand(f, [at(87, 110), at(88, 86), at(86, 62), at(83, 46)], wide(9.5, 7.6, 7.2, 6.6), 1, PILLAR + 1)
    strand(f, [at(60 - 24 * math.cos(a), 47 - 23 * math.sin(a)) for a in (j * math.pi / 8 for j in range(9))], wide(6.6, 5.6, 6.8, 5.6, 6.6), 1.5, ARCH, 6)
    for s in (-1, 1):          # the horns
        strand(f, [at(60 + s * 23, 38), at(60 + s * 39, 33), at(60 + s * 49, 19), at(60 + s * 45, 6), at(60 + s * 36, 1.5)], wide(6.2, 5.6, 4.2, 2.6, .5), 2, TUSK, 10)
        strand(f, [at(60 + s * 9, 25), at(60 + s * 14, 13), at(60 + s * 10, 4)], wide(3.6, 2.5, .5), 2, TUSK + 1, 8)
        for y, long in ((72, 1), (92, .8)): strand(f, [at(60 + s * 32, y), at(60 + s * (40 + 3 * long), y - 5 * long), at(60 + s * (43 + 4 * long), y - 14 * long)], wide(3.2, 2, .45), .5, TUSK + 2, 8)
    im, p = blank(w, h); cx, cy = at(60, 47); inside = set()
    for y in range(min(h, ground)):
        for x in range(w):
            i = y * w + x; d = f.d[i]
            if d > 1:          # the fire in it
                dx, dy = (x + .5 - cx) / (24 * k), (y + .5 - cy) / (23 * k)
                if (dy < 0 and dx * dx + dy * dy < 1) or (dy >= 0 and abs(dx) < 1.14):
                    up = (ground - y) / (62 * k); lick = loopy(y / (9 * k) + clock, x / (6 * k), 3, 6) * .62 + loopy(y / (5 * k) + clock * 2, x / (3.4 * k), 4, 12) * .38
                    level = 1.04 - up * 1.5 - abs(dx) * .22 + (lick - .5) * 1.25 - (0 if live else .45 if frame in (3, 10) else .9)
                    p[x, y] = CRIM[5] if level > .82 else CRIM[4] if level > .62 else CRIM[3] if level > .42 else CRIM[2] if level > .2 else CRIM[1] if level > .02 else CRIM[0] if level > -.14 else CHAR[0] if lick > .4 or up < .5 else veil(CRIM[0], 170)
                    inside.add((x, y))
                continue
            kind = f.id[i]; t = f.t[i]; tone = light(f, i)
            if kind >= TUSK:
                c = HORN[0] if d > 0 else HORN[4] if tone == 4 else HORN[3] if tone == 3 or (int(t / 7) % 2 and f.r[i] > 2 * k and tone == 2 and d > -2.4) else HORN[tone]
            else:
                rows = t * (.62 if kind == ARCH else .5) + kind * .37; joint = rows % 1 < .13 and d < -.8; chip = soft(x / (3 * k) + kind, y / (3 * k), 7)
                c = STONE[0] if d > 0 else STONE[1] if joint or (chip < .2 and tone < 4) else STONE[4] if tone == 4 else STONE[3] if tone == 3 or (chip > .78 and tone == 2) else STONE[tone]
            p[x, y] = c
    for y in range(min(h, ground)):          # what the fire lights
        for x in range(w):
            i = y * w + x
            if f.d[i] > 1 or f.id[i] >= TUSK or (x, y) in inside: continue
            sx = 1 if x < cx else -1; near = 1 if (x + sx, y) in inside or (x, y + 1) in inside else 2 if (x + 2 * sx, y) in inside or (x, y + 2) in inside else 3 if (x + 3 * sx, y) in inside and k > .7 else 0
            if near: p[x, y] = (CRIM[3] if (clock + y // 5) % 3 == 0 and live else CRIM[2]) if near == 1 else CRIM[1] if near == 2 else CRIM[0]
    if 3 <= frame <= 10:          # its eyes
        glow = (2, 3, 3, 2, 1, 3)[clock] if live else 1; look = (0, 0, 1, 1, 0, -1)[clock] if live else 0; tones = {"w": CRIM[5] if glow > 1 else CRIM[4], "y": CRIM[4] if glow > 1 else CRIM[3], "o": CRIM[3] if glow > 2 else CRIM[2], "r": CRIM[1]}
        for s in (-1, 1):
            ex, ey = at(60 + s * 7, 50)
            for j, row in enumerate(EYE if k > .7 else EYE[1:3]):
                for q, ch in enumerate(row):
                    x, y = round(ex + s * (q - 5) * (1 if k > .7 else .7)) + look, round(ey) + j
                    if ch != "." and (x, y) in inside: p[x, y] = tones[ch]
    clipped(im, ground + 1)
    for s in (-1, 1): mound(p, size, w / 2 + s * 27 * k, (15 if frame in (0, 1, 2, 11) else 12) * k, (6 if frame in (0, 1, 11) else 4.4) * k, STONE, 3 + s)
    for x in range(round(w / 2 - 16 * k), round(w / 2 + 16 * k)):          # the sill glows
        if (x, ground - 1) in inside or frame in (0, 1, 2, 11):
            hot = loopy(x / 3, clock, 9, 0, 6); p[x, ground] = CRIM[1]; p[x, ground - 1] = CRIM[3] if hot > .6 and live else CRIM[2]; p[x, ground + 1] = CRIM[0] if hot > .3 else NONE
    for j in range(round(9 * k) if live or frame == 3 else 0):          # sparks rise
        q = (clock + j * 2) % 6; x = round(w / 2 + (noise(j, 5) - .5) * 40 * k + math.sin(q + j) * 2); y = round(at(0, 40 - q * 7 - 20 * noise(j, 6))[1])
        if 0 < x < w - 1 and 1 < y < h and not p[x, y][3]: glint(p, size, x, y, q < 2 and j % 3 == 0, (CRIM[1], CRIM[3], CRIM[5] if q < 3 else CRIM[3]))
    return tidy(im)


TONGUES = ((0, 60, 9, 8.2), (-10, 39, -7, 5.8), (9, 46, 6, 6.2), (-3, 28, 5, 4.2))          # where it stands, how high, how far its claw hooks, how thick


def hell_flame(frame):
    """A black flame whose tips are claws. Its edge is crimson, its heart glows."""
    w, h = 44, 68; size = (w, h); g = (.34, .68, .94, 1.03, 1, .98, 1, .86, .6, .34)[frame]; f = Field(w, h); heart = Field(w, h); dying = max(0, frame - 6)
    for j, (off, high, hook, thick) in enumerate(TONGUES):
        if dying == 3 and j != 0: continue
        sway = 2.6 * math.sin(frame * 1.9 + j * 2.1); tall = high * g * (1 + .08 * math.sin(frame * 2.6 + j)); bx = 22 + off; top = 67 - tall; s = 1 if hook > 0 else -1
        pts = [(bx - off * .5, 68), (bx + sway * .3 - s * 2.5, 67 - tall * .34), (bx + sway * .7 + s * 1.5, 67 - tall * .68), (bx + sway - s * 1.5, top + 3), (bx + sway + hook * .45, top), (bx + sway + hook * g, top + abs(hook) * .62 * g)]
        strand(f, pts, [thick * 1.06, thick * (.92 - .1 * dying), thick * .62, thick * .38, thick * .24, .4], j, j + 1, 9)
        strand(heart, [(bx - off * .7, 68), (bx + sway * .25 - s * 2, 67 - tall * .3), (bx + sway * .5 + s, 67 - tall * (.56 - .12 * dying))], [thick * .56, thick * .4, .4], j, 1, 8)
    im, p = blank(w, h)
    for y in range(h):
        for x in range(w):
            i = y * w + x; d = f.d[i]
            if d > 1: continue
            torn = soft(x / 2.6, (y + frame * 9) / 4.5, 5); hd = heart.d[i]
            if dying and torn < .16 * dying and d > -3: continue
            if y >= h - 2 and noise(x // 2, 9) < (.55 if y == h - 1 else .25): continue          # a ragged foot
            c = CRIM[2] if d > 0 else CRIM[3] if frame == 3 and d > -1 else CRIM[1] if d > -1.15 or (d > -2.1 and torn > .6) else CRIM[0] if d > -1.9 else CHAR[0] if torn > .34 else CHAR[1]
            if hd <= .6 and dying < 3: c = CRIM[5] if hd < -2.3 and frame < 7 else CRIM[4] if hd < -1.2 else CRIM[3] if hd < -.2 else CRIM[2]
            p[x, y] = c
    for j in range(7 if frame < 9 else 3):          # what flies off it
        q = (frame + j * 3) % 5; x = round(22 + (noise(j, 2) - .5) * 30 + q * (noise(j, 3) - .5) * 4); y = round(60 - 52 * g * noise(j, 4) - q * 4)
        if 1 < x < w - 2 and 1 < y < h - 1 and not p[x, y][3] and frame: put(p, size, x, y, CRIM[3] if q < 2 else CRIM[2], True); put(p, size, x, y + 1, CRIM[1] if j % 2 else CHAR[0], True)
    return tidy(im)


@functools.lru_cache(None)
def fissures(size, radius, seed):
    """Fissures that run in long bows around the middle, each with a fork or two. Also how far every point lies from the nearest one."""
    f = Field(*size); near = Field(*size); mx, my = size[0] / 2, size[1] / 2; rng = random.Random(seed); n = 0
    for j in range(11):
        a = TAU * (j + .3 * rng.random()) / 11 + .5; far = radius * (.07 + .2 * (j * 2 % 3)); x, y = math.cos(a) * far, math.sin(a) * far; heading = a + 1.0 + .3 * rng.random(); bend = -(.011 + .008 * rng.random()) * (1 if j % 4 else -.8)
        long = radius * (1.0 - .2 * (j * 2 % 3) + .4 * rng.random()); pts = []; forks = []; step = 6.0; s = 0.0
        while s < long and math.hypot(x, y) < radius * (.93 + .07 * noise(j, seed)):
            pts.append((mx + x, my + y * FLAT)); heading += bend * step + (rng.random() - .5) * .2; x += math.cos(heading) * step; y += math.sin(heading) * step; s += step
            if len(pts) in (5, 10) and rng.random() < .75: forks.append((x, y, heading - (.7 + .3 * rng.random()) * (1 if len(pts) == 5 else -1), s / long * 100))
        if len(pts) < 4: continue
        n += 1; widths = [.45, 1.2, 1.9, 1.0, 1.7, .8, 1.3, .7, .4]; strand(f, pts, widths, 1, n); strand(near, pts, [7, 12, 15, 13, 14, 11, 5], 0, 1)
        for x, y, heading, t0 in forks:
            twig = []
            for q in range(5): twig.append((mx + x, my + y * FLAT)); heading -= bend * 9; x += math.cos(heading) * 5; y += math.sin(heading) * 5
            g = Field(*size); strand(g, twig, [1.2, .9, .4], .5, n); strand(near, twig, [8, 7, 3], 0, 1)
            for i, d in enumerate(g.d):
                if d <= 1 and f.d[i] > 1: f.d[i] = d; f.r[i] = g.r[i]; f.t[i] = t0 + g.t[i] * .22; f.id[i] = n
    for j in range(7): a = TAU * j / 6; far = radius * .2 * (j < 6); near.stamp(mx + math.cos(a) * far * 1.3, my + math.sin(a) * far * FLAT, radius * .2, far, 0, 1)
    return f, near


def hell_web(frame, size=(200, 144), radius=98, seed=6):
    """Charred ground. Crimson glows in fissures that run in long bows."""
    grown, beat, fade = stage(frame, 4, 4); f, near = fissures(size, radius, seed); w, h = size; im, p = blank(w, h); clock = frame if beat is None else beat; reach = 106 * min(1, grown) ** .85 + 2
    for y in range(h):
        for x in range(w):
            i = y * w + x; d = f.d[i]
            if d <= 1 and f.t[i] <= reach:
                t = f.t[i]; rr = f.r[i]; run = (t / 100 * 1.4 - clock / 4 + noise(f.id[i], seed) * .5) % 1
                hot = (1 if grown <= 1 and t > reach - 20 else .8 if run < .26 else .46) - fade * .3 + (soft(x / 3, y / 3, 6) - .5) * .32
                if d > 0: c = CHAR[0]
                elif d > -.75 or rr < 1.1: c = CRIM[1] if hot > .3 else CRIM[0]
                elif d > -1.6: c = CRIM[3] if hot > .8 else CRIM[2] if hot > .28 else CRIM[1]
                else: c = CRIM[5] if hot > .9 else CRIM[4] if hot > .7 else CRIM[3] if hot > .46 else CRIM[2]
                if fade == 2 and d <= 0: c = veil(CRIM[1] if c in CRIM[2:] else CHAR[1], 170)
                p[x, y] = c; continue
            nd = near.d[i]
            if nd > 1 or near.t[i] > reach + 6: continue
            q = clamp(-nd / near.r[i] * 1.5 + .1); v = soft(x / 7 + seed, y / 5, seed + 1) * .64 + soft(x / 2.3, y / 2, 3) * .36
            if v > .42 + q * .62 - fade * .1: continue          # torn
            flake = noise(x // 3 + y // 5, y // 2, 8)
            c = (CHAR[2] if flake < .1 else CHAR[1]) if q > .55 and v < .4 else veil(CHAR[1], 170) if q > .26 else veil(CHAR[2], 110)
            if q > .3 and flake > .965 and fade < 2: c = ASH[1]
            if fade == 2: c = veil(c, 110) if c[3] > 110 else None
            if c: p[x, y] = c
    rng = random.Random(seed)
    for j in range(26 if fade < 2 else 0):          # embers
        x, y = rng.randrange(8, w - 8), rng.randrange(8, h - 8)
        if (j + clock) % 4 < 2 and f.d[y * w + x] <= 1 and f.t[y * w + x] <= reach: glint(p, size, x, y - 1 - (j + clock) % 4 * 2, (j + clock) % 4 == 0, (CRIM[1], CRIM[3], CRIM[5]))
    return tidy(im)


# Shadow dragon --------------------------------------------------------------------------------------------------------------------
SPINE, CREST, BONE_, FANG = 1, 2, 3, 4
GIRTH = (2.0, 4.9, 3.6, 4.6, 6.0, 5.6, 4.8, 4.0, 3.2, 2.5, 1.8, 1.1, .45)
WING = ((22, 0), (34, 21), (27, 49), (7, 46), (-12, 33), (-13, 2))          # shoulder, wrist, three finger tips, where the skin meets the body: along it, away from it


def shadow_dragon(direction, frame):
    """A serpent of shadow seen from above at an angle. It winds as it flies, its torn wings beat, magenta light runs along its edges."""
    w, h = 126, 106; size = (w, h); a = TAU * direction / 8; ca, sa = math.cos(a), math.sin(a); ph = TAU * frame / 4; flap = .12 + .5 * math.sin(ph)
    def at(u, v, z=0.0): return (w / 2 + u * ca - v * sa, h / 2 + (u * sa + v * ca) * .76 - z + 2)
    def side(s): return (1.5 + 9.5 * s ** .8) * math.sin(TAU * (s * 1.55) - ph)
    f = Field(w, h); canvas, cp = blank(w, h); v0 = side(.3)
    for s in (-1, 1):          # the wings below the body
        def wp(u, v): q = v * math.cos(flap * (1 if v < 30 else 1.25)); return at(u - (4 * flap if v > 30 else 0), v0 + s * (3 + q), abs(v) * math.sin(flap) * .55)
        sh, wr, t1, t2, t3, root = (wp(*q) for q in WING)
        def toward(a_, b_, k): m = ((a_[0] + b_[0]) / 2, (a_[1] + b_[1]) / 2); return (lerp(m[0], wr[0], k), lerp(m[1], wr[1], k))
        skin = [sh, wr, t1, toward(t1, t2, .2), lerp_pt(t1, t2, .5), toward(t1, t2, .34), lerp_pt(t1, t2, .8), t2, toward(t2, t3, .22), lerp_pt(t2, t3, .55), toward(t2, t3, .46), t3, toward(t3, root, .3), root]
        part = Image.new("RGBA", size); pen = ImageDraw.Draw(part); pen.polygon([(round(x), round(y)) for x, y in skin], fill=MEMBRANE[1])
        hole = toward(t2, t3, .62); pen.polygon([(round(hole[0] + i), round(hole[1] + j)) for i, j in ((-2, 0), (0, -2), (2, 0), (0, 2))], fill=NONE)
        q = part.load()
        for y in range(h):
            for x in range(w):
                if q[x, y][3] and (soft(x / 5 + s, y / 5, 3 + direction) > .52) == (flap > .1): q[x, y] = MEMBRANE[2]
        canvas.alpha_composite(outlined(part, MEMBRANE[0]))
        strand(f, [sh, wr], [2.3, 1.5], 2, BONE_); strand(f, [wr, wp(41, 25)], [1.2, .4], 2, BONE_)
        for t in (t1, t2, t3): strand(f, [wr, toward(wr, t, .12), t], [1.3, 1.0, .45], 2, BONE_)
    line = [at(55 - 119 * j / 36, side(j / 36)) for j in range(37)]; strand(f, line, GIRTH, 3, SPINE, 3)
    hu, hv = 55 - 119 * .09, side(.09)
    for s in (-1, 1):          # horns and the fin of its tail
        strand(f, [at(hu - 1, hv + s * 3), at(hu - 8, hv + s * 7.5), at(hu - 16, hv + s * 8.5)], [1.9, 1.3, .4], 4, CREST)
        strand(f, [at(hu + 3, hv + s * 4), at(hu - 2, hv + s * 9)], [1.2, .4], 2.5, CREST)
        tu, tv = 55 - 119 * .93, side(.93); strand(f, [at(tu, tv), at(tu - 6, tv + s * 5.5), at(tu - 13, tv + s * 4)], [1.4, 1.5, .4], 2.5, CREST)
    cp = canvas.load()
    for y in range(h):
        for x in range(w):
            i = y * w + x; d = f.d[i]
            if d > 1: continue
            kind = f.id[i]; tone = light(f, i); rr = f.r[i]; t = f.t[i]; mid = d + rr
            if kind == BONE_ and d > 0 and cp[x, y][3]: continue
            if kind == SPINE and t > 82 and soft(x / 2.2, y / 2.2, 5) < (t - 82) / 30 and d > -1.4: continue          # its tail frays
            c = NIGHT[0] if d > 0 else NIGHT[4] if tone == 4 else NIGHT[tone]
            if kind == SPINE and d <= 0:
                if mid < .75 and rr > 2.4 and 16 < t < 90: c = MAGENTA[2] if int(t / 2.4 + frame) % 3 == 0 else MAGENTA[0]          # light along its back
                elif rr > 3 and tone < 4 and int(t / 2.4) % 2 and 1.6 < mid < rr - 1.2: c = NIGHT[3] if tone > 1 else NIGHT[2]          # scales
            if kind == CREST and d <= 0 and tone < 4: c = NIGHT[3] if tone > 1 else NIGHT[2]
            if kind == BONE_ and d <= 0: c = MAGENTA[1] if tone == 4 else NIGHT[3]
            cp[x, y] = c
    for s in (-1, 1):          # eyes
        x, y = at(hu + 5.5, hv + s * 2.7); x, y = int(x), int(y)
        if 1 <= x < w - 1 and 1 <= y < h - 1:
            cp[x, y] = MAGENTA[4]; bx, by = round(-ca), round(-sa)
            if (bx, by) != (0, 0): cp[x + bx, y + by] = MAGENTA[3]
    return tidy(canvas)


def lerp_pt(a, b, k): return (lerp(a[0], b[0], k), lerp(a[1], b[1], k))


def shadow_bite(frame):
    """The head of a dragon of shadow rears out of a pool of darkness and snaps shut."""
    w, h = 56, 52; size = (w, h); step = max(0, frame - 4); pose = min(frame, 4); gape = (.2, .5, .8, 0, .04)[pose]; tilt = (.1, -.12, -.3, .16, .12)[pose]; lift = (20, 7, 0, 3, 3)[pose]; push = (0, 0, -2, 4, 3)[pose]
    f = Field(w, h); hx, hy = 19 + push, 27 + lift
    def out(a, far, off=0.0): c, s = way(a); return (hx + c * far - s * off, hy + s * far + c * off)
    strand(f, [(21, 56), (17 + push * .4, 43 + lift * .6), (hx - 1, hy + 3)], [6.5, 4.6, 4.4], 1, SPINE)
    up = tilt - gape * .62; low = tilt + gape * .62 + .1
    strand(f, [out(up, -3, -2), out(up, 9, -3.2), out(up, 21, -1.4), out(up, 32, 1.2)], [5.2, 5.0, 3.0, 1.3], 3, SPINE)
    strand(f, [out(low, -2, 3), out(low, 10, 4.2), out(low, 21, 3.2), out(low, 29, 1.2)], [3.4, 3.0, 2.0, .9], 2, SPINE + 4)
    for j, (far, long) in enumerate(((31, 7.5), (25, 5), (19.5, 5.5), (14, 4))): strand(f, [out(up, far, .5), out(up, far - 1.2, .5 + long)], [1.5, .3], 4 + j * .1, FANG)
    for j, (far, long) in enumerate(((28, 6), (22, 4.5), (16.5, 4.5))): strand(f, [out(low, far, 2), out(low, far - .8, 2 - long)], [1.3, .3], 2.5, FANG)
    for far, off, long in ((0, -5, 15), (5, -6, 9)): strand(f, [out(up, far, off), out(up, far - long * .6, off - long * .5), out(up, far - long * 1.25, off - long * .55)], [2.4, 1.6, .4], 3.5, CREST)
    for j in range(3): strand(f, [out(up, -4 - j * 3, 1 + j * 4), out(up, -10 - j * 3, 0 + j * 5)], [1.8, .4], .5, CREST)          # a mane of shadow
    im, p = blank(w, h)
    if gape > .1: ImageDraw.Draw(im).polygon([tuple(map(round, out(up, 2, 2))), tuple(map(round, out(up, 27, 2))), tuple(map(round, out(low, 25, 1))), tuple(map(round, out(low, 2, 1)))], fill=veil(MAGENTA[0], 170))
    for y in range(h):
        for x in range(w):
            i = y * w + x; d = f.d[i]
            if d > 1: continue
            kind = f.id[i]; tone = light(f, i); t = f.t[i]; rr = f.r[i]
            if kind == FANG: c = MAGENTA[1] if d > 0 else MAGENTA[4] if d < -.5 or tone == 4 else MAGENTA[3]
            else:
                c = NIGHT[0] if d > 0 else NIGHT[4] if tone == 4 else NIGHT[tone]
                if kind in (SPINE, SPINE + 4) and d <= 0 and tone < 4 and rr > 2.6 and int(t / 9) % 2 and d > -2.6: c = NIGHT[3] if tone > 1 else NIGHT[2]
                if kind == CREST and d <= 0 and tone < 4: c = NIGHT[3]
            p[x, y] = c
    ex, ey = out(up, 12.5, -3.4); ex, ey = round(ex), round(ey)
    for i, j, c in ((0, 0, MAGENTA[4]), (1, 0, MAGENTA[4]), (-1, -1, MAGENTA[3]), (2, 1, MAGENTA[3]), (0, 1, MAGENTA[1]), (1, -1, MAGENTA[1])): put(p, size, ex + i, ey + j, c, True)
    if frame == 3:          # it has bitten
        for j in range(7):
            b = -.9 + j * .32 + tilt; far = 34 + 5 * (j % 2); x, y = out(b * .55, far); glint(p, size, round(x), round(y), j % 2 == 0, (MAGENTA[1], MAGENTA[3], WHITE))
        for j in range(5): b = tilt + (j - 2) * .2; x0, y0 = out(b, 36); x1, y1 = out(b, 41 + 3 * (j % 2)); ImageDraw.Draw(im).line([round(x0), round(y0), round(x1), round(y1)], fill=MAGENTA[3 if j % 2 else 2])
    clipped(im, h - 1)
    if step: im = burst(im, step, 6, 6, .05, -2.6, (.9, .74, .5)[step - 1], lambda c, n, s: MAGENTA[1] if n < .12 * s and c[3] == 255 else veil(c, 170) if s == 3 else c); p = im.load()
    for x in range(w):          # the pool it comes out of
        e = abs(x + .5 - 22) / ((17, 21, 23, 23, 22, 19, 14, 8)[frame])
        if e >= 1: continue
        top = h - 1 - round(2.6 * (1 - e * e) ** .5 * (.6 + .8 * soft(x / 5, frame, 2)))
        for y in range(top, h): p[x, y] = MAGENTA[1] if y == top else NIGHT[2] if y == top + 1 and noise(x // 2, 4) < .5 else NIGHT[1]
    return tidy(im)


@functools.lru_cache(None)
def creep(size, radius, seed):
    """A flat pool of shadow, and tongues of smoke that leave it in bows and curl up where they get thin."""
    f = Field(*size); mx, my = size[0] / 2, size[1] / 2; rng = random.Random(seed)
    for j in range(9):          # the pool
        a = TAU * j / 8 + .4; far = radius * (.2 if j < 8 else 0) * (.7 + .6 * rng.random()); f.stamp(mx + math.cos(a) * far * 1.3, my + math.sin(a) * far * FLAT, radius * (.1 + .07 * rng.random()) if j < 8 else radius * .17, 20 if j < 8 else 0, 0, 1)
    for j in range(9):          # the tongues
        a = TAU * (j + .5 * rng.random()) / 9; long = radius * (.72 + .5 * ((j * 4) % 9) / 8); heading = a + .25; x, y = math.cos(a) * radius * .12, math.sin(a) * radius * .12; pts = []; step = long / 11; turn = 1 if j % 3 else -1
        for q in range(12): pts.append((mx + x * 1.12, my + y * FLAT)); heading += turn * (.03 + .0075 * q * q) * (1.3 if q > 7 else 1); x += math.cos(heading) * step * (1 if q < 8 else .62); y += math.sin(heading) * step * (1 if q < 8 else .62)
        g = Field(*size); strand(g, pts, [10, 9.5, 7.5, 5.5, 3.8, 2.6, 1.6, .5], 0, 1)
        for i, d in enumerate(g.d):
            if d <= 1 and d < f.d[i]: f.d[i] = d; f.r[i] = g.r[i]; f.t[i] = 28 + g.t[i] * .72
    return f


def shadow_web(frame, size=(200, 144), radius=98, seed=3):
    """A torn pool of shadow on the ground. Smoke leaves it in long tongues, magenta light runs along some of its edges."""
    grown, beat, fade = stage(frame, 4, 4); f = creep(size, radius, seed); w, h = size; im, p = blank(w, h); clock = frame if beat is None else beat; reach = 100 * min(1, grown) ** .8 + 1
    for y in range(h):
        for x in range(w):
            i = y * w + x; d = f.d[i]
            if d > 1 or f.t[i] > reach: continue
            t = f.t[i]; rr = f.r[i]; v = soft(x / 6 + seed, y / 4.4, seed + 1) * .66 + soft(x / 2.4, y / 2.1, 4) * .34; e = d + (v - .5) * min(7, rr * .75) + fade * .7
            if e > 1: continue
            glow = soft(x / 17, y / 13, 9); run = (t / 100 * 1.2 - clock / 4 + glow * .5) % 1; lit = (run < .28 and beat is not None) or (grown <= 1 and t > reach - 14)
            if e > 0: c = (MAGENTA[3] if lit else MAGENTA[2]) if glow > .56 else MAGENTA[1] if glow > .44 or lit else NIGHT[3]
            elif e > -1.2: c = (MAGENTA[2] if lit else MAGENTA[0]) if glow > .5 else NIGHT[3] if rr > 2 else NIGHT[2]
            elif e > -3.2 and rr > 6: c = veil(NIGHT[3], 170) if e > -2.2 else veil(NIGHT[2], 170)
            elif v > .68 and rr > 7: c = None if v > .715 else MAGENTA[0]          # small holes
            else: c = NIGHT[1] if v < .36 else NIGHT[2] if v < .5 else veil(NIGHT[2], 170) if v < .58 else NIGHT[3] if glow > .6 else NIGHT[2]
            if c and fade == 2: c = veil(NIGHT[2] if c[3] == 255 and c not in MAGENTA else c, 110) if noise(x // 2, y // 2, 9) < .8 else None
            if c: p[x, y] = c
    return tidy(im)


# Obsidian -------------------------------------------------------------------------------------------------------------------------
def blade(p, size, base, angle, long, wide, seed, lit=0):
    """A blade of volcanic glass, struck off a core: a broad black face, a narrow one that catches the light, one edge that shines."""
    c, s = way(angle); far = long + wide + 2
    for y in range(max(0, int(base[1] - far)), min(size[1], int(base[1] + far) + 1)):
        for x in range(max(0, int(base[0] - far)), min(size[0], int(base[0] + far) + 1)):
            dx, dy = x + .5 - base[0], y + .5 - base[1]; along = dx * c + dy * s; across = -dx * s + dy * c
            if not -1 < along < long: continue
            u = max(0.0, along / long); half = wide * min(1, .72 + u * .9) * (1 - u) ** .62; step = int(along / (5 + seed % 3))
            left = across + half * (1 - .2 * noise(step, seed)); right = half * (1 - .34 * noise(int(along / 9), seed + 1) * (u > .25)) - across; e = min(left, right)
            if e < -.9: continue
            ridge = across + half * (.42 + .1 * math.sin(u * 4 + seed)); wave = (along * .7 + (across - half) ** 2 * .22 + seed * 3) % 11 < 1 and u < .8
            if e < .2: tone = 0
            elif left < 1.25 and left <= right: tone = 6 if lit or noise(step, seed + 2) < .7 else 5
            elif ridge < 0: tone = 5 if lit > 1 else 4 if lit or (along + seed * 5) % 13 < 2 else 3
            elif ridge < 1: tone = 4 if lit else 3
            else: tone = (3 if lit else 2) if wave or right < 1.3 else 2 if lit > 1 else 1
            p[x, y] = GLASS[tone]


BLADES = ((-110, .4, 6.6, -15), (-66, .5, 7.2, 15), (-99, .7, 8.6, -8), (-77, .6, 8.2, 9), (-87, 1, 12.5, 1))          # angle, length, width, where it stands
RUBBLE = (GLASS[0], GLASS[1], GLASS[2], GLASS[3], GLASS[5])


def splinters(size, step, k=1.0):
    """What is left of the blades: large splinters with three corners that fly apart and fall."""
    w, h = size; im = Image.new("RGBA", size); pen = ImageDraw.Draw(im)
    for j in range(13):
        if step == 3 and j % 3 == 0: continue
        a, long, wide, off = BLADES[j % 5]; c, s = way(math.radians(a)); far = 80 * long * (.2 + .75 * noise(j, 1)); ox, oy = w / 2 + (off + c * far) * k, h - 1 + s * far * k
        out = (ox - w / 2) * .16 + (noise(j, 2) - .5) * 9; x = ox + out * step * 1.5; y = min(h - 3, oy - (7 * step - 3.4 * step * step) * (.5 + noise(j, 3)) * 1.6); big = (4.5 + 5 * noise(j, 4)) * k * (1 if step < 3 else .8); turn = noise(j, 5) * TAU + step * (noise(j, 6) - .5) * 2.4
        pts = [(x + math.cos(turn + q) * big * m, y + math.sin(turn + q) * big * m) for q, m in ((0, 1.25), (2.3, .7), (3.9, .8))]; mid = ((pts[0][0] + pts[2][0]) / 2, (pts[0][1] + pts[2][1]) / 2)
        pen.polygon([(round(u), round(v)) for u, v in pts], fill=GLASS[1]); pen.polygon([(round(u), round(v)) for u, v in (pts[0], pts[1], mid)], fill=GLASS[3 if j % 2 else 2]); pen.line([round(pts[0][0]), round(pts[0][1]), round(pts[1][0]), round(pts[1][1])], fill=GLASS[6])
    return outlined(im, GLASS[0])


def obsidian_spike(frame, k=1.0):
    """A few broad blades of black glass shoot out of the ground, stand and shatter."""
    w, h = round(56 * k), round(84 * k); size = (w, h); im, p = blank(w, h); step = max(0, frame - 7); g = (.18, .52, .88, 1.05, 1, 1, 1, 1, .5, .24, 0)[frame]
    for j, (a, long, wide, off) in enumerate(BLADES if g else ()):
        blade(p, size, (w / 2 + off * k, h - 1), math.radians(a), 80 * k * long * (g if j == 4 else min(1, g * 1.12)) * (1 if not step else .7 + .6 * noise(j, 8)), max(2.6, wide * k) * min(1, .5 + g * .6) * (1.25 if step else 1), j * 3 + 1, 2 if frame == 3 else 1 if frame == 4 + j % 3 or frame == 7 else 0)
    if frame == 7:          # it cracks
        pen = ImageDraw.Draw(im)
        for j in range(4): x, y = w / 2 + (noise(j, 1) - .5) * 20, h - 16 - 50 * noise(j, 2); pen.line([round(x - 6), round(y - 4 + 8 * noise(j, 3)), round(x), round(y), round(x + 5), round(y + 5 - 10 * noise(j, 4))], fill=GLASS[6])
    if step: im.alpha_composite(splinters(size, step, k)); p = im.load()
    if frame in (3, 4, 5, 6): x, y = ((30, 4), (22, 26), (41, 34), (13, 46))[frame - 3]; glint(p, size, round(x * k), round(y * k), frame != 5, (GLASS[4], GLASS[5], WHITE))
    mound(p, size, w / 2, (23 if frame else 12) * k, (3.4 if frame < 8 else 2.4) * k, RUBBLE, 5)
    for j in range(7 if frame in (1, 2, 3) else 0):          # splinters it throws up
        a = math.radians(-165 + j * 25); far = (6 + frame * 5) * k; x, y = int(w / 2 + math.cos(a) * far * 1.3), int(h - 4 + math.sin(a) * far * .9)
        put(p, size, x, y, GLASS[5], True); put(p, size, x + 1, y, GLASS[0], True); put(p, size, x, y + 1, GLASS[2], True)
    return tidy(im)


def glass_shard(frame):
    im, p = blank(14, 14); a = math.radians(-70 + frame * 45); c, s = way(a); blade(p, (14, 14), (7 - c * 6, 7 - s * 6), a, 12.5, 3.6, frame + 2, frame % 2); return im


LOBES = ((0, 0, 33), (-47, -9, 26), (45, 7, 28), (-17, 27, 23), (22, -27, 23), (-72, 9, 17), (75, -9, 16), (50, 29, 18), (-45, -29, 16), (-48, 33, 13), (62, -34, 11))
STRUCK = ((-10, -6, 1.0), (38, 12, 4.2), (-52, -4, 2.6), (14, -30, 5.4), (-20, 32, .2), (70, -10, 3.4), (52, 34, 4.9), (-74, 14, 2.0))          # where it was struck, and which way the shell opens


@functools.lru_cache(None)
def glass_flow(size, seed):
    """One flow of glass in large lobes, and a few long cracks through it."""
    w, h = size; f = Field(w, h); cracks = Field(w, h); rng = random.Random(seed)
    for x, y, r in LOBES: f.stamp(w / 2 + x, h / 2 + y, r, math.hypot(x, y / FLAT) / 101 * 100, 0, 1)
    for j in range(4):
        a = TAU * j / 4 + .7; x, y = math.cos(a) * 8, math.sin(a) * 8; heading = a + .4; pts = []
        for q in range(9): pts.append((w / 2 + x, h / 2 + y * FLAT)); heading += (-.16 if j % 2 else .13) + (rng.random() - .5) * .5; x += math.cos(heading) * 12; y += math.sin(heading) * 12
        strand(cracks, pts, [.5, .9, .7, .9, .5, .4], 0, j + 1, 3)
    inside = [-9.0] * (w * h)          # how far inside the torn rim every point lies
    for y in range(h):
        for x in range(w):
            i = y * w + x
            if f.d[i] <= 1: a = math.atan2(y - h / 2, x - w / 2); inside[i] = -f.d[i] - 7 * abs((a * 9 + noise(int(a * 9), seed)) % 2 - 1) * (.4 + noise(int(a * 4.5), seed + 1))
    return f, cracks, inside


def obsidian_web(frame, size=(208, 150), radius=101, seed=8):
    """A flow of black glass on the ground. Where it broke it is rippled like a shell, its rim is torn, light wanders across it."""
    grown, beat, fade = stage(frame, 5, 3); f, cracks, inside = glass_flow(size, seed); w, h = size; im, p = blank(w, h); reach = 100 * min(1, grown) ** .9 + 2; band = None if beat is None else (.22, .5, .78)[beat] * (w + h)
    def depth(x, y):
        """How far inside the glass a point lies; below 0 it is outside."""
        if not (0 <= x < w and 0 <= y < h): return -9
        i = y * w + x; e = inside[i]
        if e <= -9: return -9
        e = e - max(0, f.t[i] - reach + 16) * (1.2 if grown <= 1 else 0) - fade * 3.5 * (1 + noise(x // 9, y // 7, 3))
        return -9 if cracks.d[i] <= -.1 and e < 26 else e
    for y in range(h):
        for x in range(w):
            e = depth(x, y)
            if e <= 0:
                if e > -9 or depth(x + 1, y) > 0 or depth(x, y + 1) > 0 or depth(x - 1, y) > 0 or depth(x, y - 1) > 0:          # its rim: bright where the light comes from
                    if depth(x + 1, y) > 0 or depth(x, y + 1) > 0: p[x, y] = GLASS[6] if grown <= 1 or (band and abs(x + y - band) < 18) else GLASS[5]
                    elif depth(x - 1, y) > 0 or depth(x, y - 1) > 0: p[x, y] = GLASS[0]
                continue
            lit = band is not None and abs(x + y - band + 10 * soft(x / 20, y / 20, 2)) < 11; tone = 1 if soft(x / 26, y / 18, seed) < .56 else 2
            if e < 4 and depth(x + 3, y + 2) <= 0: tone = 3          # the glass is thin at its far edge
            for sx, sy, turn in STRUCK:
                dx, dy = x - w / 2 - sx, (y - h / 2 - sy) / FLAT; r = math.hypot(dx, dy)
                if r < 30 and math.cos(math.atan2(dy, dx) - turn) > .1 + r * .012:
                    if (r + 1.5 * math.sin(math.atan2(dy, dx) * 3)) % 6 < 1.1 and r > 3: tone = 5 if lit else 4 if r < 14 else 3
                    elif r < 9: tone = max(tone, 2)
                    break
            if lit and tone < 3: tone += 1
            c = GLASS[tone]
            if fade: c = veil(c, 170 if fade == 1 else 110)
            p[x, y] = c
    rng = random.Random(seed)
    for j in range(18 if beat is not None else 0):          # glints
        x, y = rng.randrange(12, w - 12), rng.randrange(12, h - 12)
        if abs(x + y - band) < 24 and depth(x, y) > 2: glint(p, size, x, y, j % 2 == 0, (GLASS[4], GLASS[5], WHITE))
    return tidy(im)


# Nightmare ------------------------------------------------------------------------------------------------------------------------
BODY, SKULL, NEAR, FAR_, FLAME = 1, 2, 3, 4, 5


def flame_tone(d, rr, torn):
    return PINK[0] if d > 0 else PINK[1] if d > -.9 or rr < 1 else PINK[4] if d < -2.6 else PINK[3] if d < -1.6 or torn > .6 else PINK[2]


def lick(f, x, y, angle, long, thick, seed, clock, z=2.0, kind=FLAME):
    """A tongue of flame that waves."""
    pts = []; c, s = way(angle)
    for q in range(5): u = q / 4; off = math.sin(u * 4 + seed * 1.7 + clock * 2.1) * long * .16 * u; pts.append((x + c * long * u - s * off, y + s * long * u + c * off))
    strand(f, pts, [thick, thick * .8, thick * .45, .4], z, kind, 6)


def nightmare_horse(frame):
    """A horse of the night at a gallop. Its head is a skull, its mane, its tail and its hooves burn pale."""
    w, h = 88, 68; size = (w, h); ph = TAU * frame / 6; bob = 1.6 * math.sin(ph + .9); rock = 2.2 * math.sin(ph + .3); f = Field(w, h)
    hip = (28, 33 + bob + rock); chest = (55, 31 + bob - rock); head = (68, 15 + bob - rock * 1.3)
    def leg(origin, phase, hind, far):
        th = .92 * math.cos(phase); fold = max(0.0, -math.sin(phase)); a1 = th + (.34 if hind else .06); a2 = a1 - (.5 if hind else .0) - (.75 if hind else 1.2) * fold + (.0 if hind else .1)
        knee = (origin[0] + 11.5 * math.sin(a1), origin[1] + 11.5 * math.cos(a1)); hoof = (knee[0] + 13 * math.sin(a2), knee[1] + 13 * math.cos(a2))
        strand(f, [origin, knee, hoof], [4.4 if hind else 3.8, 2.5, 1.7] if not far else [3.6, 2.2, 1.5], .5 if far else 3.5, FAR_ if far else NEAR)
        for q in range(3): lick(f, hoof[0] - q + 1, hoof[1] + .5, math.pi + .5 + q * .35 - th * .4, 5.5 + 2.5 * fold + q, 1.9, q + far * 3 + hind * 5, frame, 3.6 if not far else .6)
    leg((51, 36 + bob - rock * .8), ph + .5, False, True); leg((31, 37 + bob + rock * .8), ph + math.pi + .75, True, True)
    strand(f, [(hip[0] - 3, hip[1]), (41, 32.5 + bob), chest], [8.2, 6.6, 8.8], 3, BODY)
    strand(f, [(chest[0] + 1, chest[1] - 3), (63, 23 + bob - rock), head], [6.6, 4.8, 3.6], 3.2, BODY)
    leg((54, 37 + bob - rock * .8), ph, False, False); leg((28, 38 + bob + rock * .8), ph + math.pi + .2, True, False)
    strand(f, [(head[0] - 1, head[1] - 1.5), (head[0] + 6, head[1] + 2.5), (head[0] + 13, head[1] + 9)], [4.7, 3.9, 2.5], 4, SKULL)
    strand(f, [(head[0] + 1, head[1] + 4), (head[0] + 9, head[1] + 11.5)], [1.8, 1.1], 3.6, SKULL)
    for q in range(2): strand(f, [(head[0] - 2 + q * 3, head[1] - 4), (head[0] - 4 + q * 3, head[1] - 9)], [1.5, .4], 3.8, BODY)          # ears
    for q in range(7):          # the mane, then the tail
        u = q / 6; x, y = lerp(head[0] - 3, chest[0] - 4, u), lerp(head[1] - 3, chest[1] - 7, u) - 2.5 * math.sin(u * math.pi)
        lick(f, x, y, math.pi + .42 - .25 * u + .12 * math.sin(ph + q), 11 + 5 * math.sin(u * math.pi) + 2 * math.sin(ph * 2 + q * 2), 2.5, q, frame, 3.1)
    for q in range(4): lick(f, hip[0] - 7, hip[1] - 3 + q, math.pi - .28 + q * .22 + .1 * math.sin(ph + q), 21 - q * 3.5 + 2 * math.sin(ph + q * 2), 3.1 - q * .3, q + 9, frame, 2.8 + q * .01)
    im, p = blank(w, h)
    for y in range(h):
        for x in range(w):
            i = y * w + x; d = f.d[i]
            if d > 1: continue
            kind = f.id[i]; rr = f.r[i]; t = f.t[i]
            if kind == FLAME:
                torn = soft(x / 2.3, y / 2.3 + frame * 3, 4)
                if torn < .2 and d > -1.2 and t > 40: continue
                p[x, y] = flame_tone(d, rr, torn); continue
            tone = light(f, i)
            if kind == SKULL: c = BONE[0] if d > 0 else BONE[3] if tone >= 3 else BONE[2] if tone == 2 else BONE[1]
            elif kind == FAR_: c = (58, 34, 92, 255) if d > 0 else MARE[1]
            else:
                c = MARE[0] if d > 0 else MARE[4] if tone == 4 else MARE[tone]
                if kind == BODY and d <= 0 and tone < 4 and rr > 6 and 30 < t < 80 and int(t / 6.5) % 2 and -4.6 < d < -1.4 and f.r[i] > 6.2: c = MARE[3]          # ribs
            p[x, y] = c
    ex, ey = round(head[0] + 3), round(head[1])          # the socket of its eye, and what burns in it
    for i, j, c in ((0, 0, MARE[1]), (1, 0, MARE[1]), (0, 1, MARE[1]), (1, 1, PINK[2]), (2, 1, MARE[1]), (1, 2, MARE[1]), (-1, 0, BONE[1]), (2, 0, MARE[1])): put(p, size, ex + i, ey + j, c, True)
    put(p, size, ex + 1, ey, PINK[4] if frame % 2 else PINK[3], True)
    for q in range(3): put(p, size, round(head[0] + 8 + q * 2), round(head[1] + 8.5 + q * 1.8), BONE[0], True)          # teeth
    put(p, size, round(head[0] + 13), round(head[1] + 8), MARE[1], True)
    return tidy(im)


def shoe(f, cx, cy, big, thick, flat=1.0, turn=math.pi / 2, kind=1):
    """A horseshoe; `turn`: where it is open."""
    pts = [(cx + math.cos(turn + .85 + j * (TAU - 1.7) / 10) * big * (1 + .12 * abs(j - 5) / 5), cy + math.sin(turn + .85 + j * (TAU - 1.7) / 10) * big * flat * (1 + .22 * abs(j - 5) / 5)) for j in range(11)]
    strand(f, pts, [thick * .6, thick, thick, thick, thick * .6], 1, kind, 4); return pts


FACE = ("..#######..", ".#########.", "###########", "###########", "##oo###oo##", "#ooo###ooo#", "#oo##.##oo#", "####...####", ".####.####.", ".#########.", "..#.#.#.#..", "..#.#.#.#..")


def nightmare_hit(frame):
    """A burst of pale flame. For a moment a face of smoke looks out of it, like a skull."""
    w = h = 48; size = (w, h); f = Field(w, h); big = (5, 10, 15, 17, 16, 13)[frame]; cx, cy = 24, 26
    for j in range(11):
        a = -math.pi / 2 + (j - 5) * .56 + .2 * math.sin(j * 2.3); long = big * (1.15 if abs(j - 5) < 3 else .8) * (.7 + .5 * noise(j, 3)); start = (0, 0, 2, 4, 7, 9)[frame]
        lick(f, cx + math.cos(a) * start, cy + math.sin(a) * start, a + .2 * math.sin(frame + j), long, (2.6, 3.8, 3.8, 3.2, 2.3, 1.5)[frame], j, frame, 2)
    if frame < 4: f.stamp(cx, cy - 1, (4.5, 8, 9.5, 8.5)[frame], 0, 3, FLAME)
    im, p = blank(w, h)
    for y in range(h):
        for x in range(w):
            i = y * w + x; d = f.d[i]; torn = soft(x / 2.6, y / 2.6 + frame * 2, 6)
            if d > 1 or (frame >= 3 and torn < .13 * (frame - 2) and (d > -1.6 or frame > 4)): continue
            c = flame_tone(d - (1.4 if frame < 2 else 0), f.r[i], torn)
            if frame == 5: c = veil(PINK[1], 170) if d <= 0 else veil(PINK[0], 170)
            elif frame == 4 and c == PINK[4]: c = PINK[3]
            p[x, y] = c
    if frame in (2, 3):          # the face
        for j, row in enumerate(FACE):
            for q, ch in enumerate(row):
                x, y = cx - 5 + q, cy - 8 + j + (frame == 3)
                if ch == "#": p[x, y] = MARE[3] if j < 2 or q < 2 else MARE[1] if q > 8 or j > 8 else MARE[2]
                elif ch == "o": p[x, y] = PINK[4] if frame == 2 and row[max(0, q - 1)] == "o" and j == 5 else MARE[1] if frame == 3 else PINK[3]
    if frame == 4:          # it goes up in smoke
        for j, row in enumerate(FACE):
            for q, ch in enumerate(row):
                if ch == "#" and noise(q // 2, j // 2, 4) < .6: p[cx - 5 + q + (j % 3 - 1), cy - 11 + j] = veil(MARE[2], 170)
    if frame < 2: glint(p, size, cx, cy - 2, True, (PINK[1], PINK[3], WHITE))
    return tidy(im)


def nightmare_trail(frame):
    """The prints of its hooves burn in dark mist, one after the other."""
    w, h = 80, 34; size = (w, h); f = Field(w, h); im, p = blank(w, h); age = {}
    for j, (cx, cy) in enumerate(((13, 22), (38, 15), (62, 24))):
        s = frame - j
        if s < 0 or s > 6: continue
        pts = shoe(f, cx, cy, 6.2, (2.4, 2.2, 2, 1.8, 1.6, 1.5, 1.3)[s], FLAT, math.pi, j + 1); age[j + 1] = s
        for q, (x, y) in enumerate(pts if s < 4 else []):
            if q % 2 == 0 or s < 2: lick(f, x, y, -math.pi / 2 - .35 + .1 * q, (10, 8.5, 6, 3.5)[s] * (.6 + .7 * noise(q, j)), (2.1, 1.9, 1.5, 1.1)[s], q + j, frame, 2 + y * .01, 10 + j)
    for y in range(h):
        for x in range(w):
            i = y * w + x; d = f.d[i]; torn = soft(x / 2.6, y / 2.6 + frame * 2, 6)
            if d <= 1:
                kind = f.id[i]
                if kind >= 10: c = flame_tone(d, f.r[i], torn) if not (torn < .2 and d > -1) else None
                else: s = age[kind]; c = flame_tone(d - 1, 2, torn) if s < 2 else flame_tone(d, 2, torn) if s < 4 else (PINK[1] if d <= 0 and torn > .4 else PINK[0]) if s == 4 else (veil(PINK[0], 170) if d <= 0 else None) if s == 5 else veil(PINK[0], 110) if d <= 0 else None
                if c: p[x, y] = c; continue
            v = soft(x / 9, y / 3.4, 3) * .6 + torn * .4; near = min((abs(x - (13 + 25 * j)) / 20) ** 2 + ((y - 21) / 11) ** 2 + (0 if 0 <= frame - j else 9) + max(0, frame - j - 4) * .35 for j in range(3))
            if near + v * 1.1 < 1.25: p[x, y] = MIST[1] if near + v < .8 else MIST[0]
    return tidy(im)


EYES = ((-62, -8, 15), (-10, -34, 13), (50, -22, 17), (-36, 26, 17), (38, 28, 14))          # where, and half as wide


def nightmare_web(frame, size=(200, 144), radius=98, seed=5):
    """Banks of dark mist that drift. Eyes open in them, half, and look around."""
    grown, beat, fade = stage(frame, 4, 4); w, h = size; mx, my = w / 2, h / 2; im, p = blank(w, h); drift = 5 * math.sin(TAU * beat / 4) if beat is not None else 0; reach = min(1, grown)
    lids = []; row = None
    for j, (ex, ey, half) in enumerate(EYES):
        far = math.hypot(ex, ey / FLAT) / radius; wide = (0, .3, .55, .62)[min(3, frame)] if grown <= 1 and far < reach else 0 if grown <= 1 else ((.62, .62, .2, .62), (.62, .7, .62, .15))[j % 2][(beat + j) % 4] if beat is not None else (.3, 0)[fade - 1]
        lids.append((mx + ex, my + ey, half, wide, ((-2, 0, 2, 0)[(beat + j) % 4] if beat is not None else 0), far))
    def level(x, y):
        dx, dy = x + .5 - mx, (y + .5 - my) / FLAT; ell = math.hypot(dx, dy) / radius
        v = soft((x + drift + 18 * math.sin(y / 15 + seed)) / 30, y / 8, seed) * .62 + soft((x - drift) / 9, y / 4, seed + 1) * .38
        for ex, ey, half, wide, look, far in lids:
            if far <= reach + .2: v += .34 * max(0, 1 - math.hypot(x - ex, (y - ey) * 1.5) / (half * 1.8))
        return v + .3 - ell * .42 - max(0, ell - .93) * 4 - max(0, ell - reach) * 3 - (fade * .07)
    for y in range(h):
        above = row if y else [0] * w; row = [level(x, y) for x in range(w)]
        for x in range(w):
            v = row[x]
            if v < .56: continue
            p[x, y] = (148, 84, 196, 170) if above[x] < .56 and v > .57 and fade < 2 else MIST[0] if v < .62 or fade == 2 else MIST[1] if v < .82 else MIST[2] if noise(x // 2, y, 3) < .8 else MIST[1]
    for ex, ey, half, wide, look, far in lids:          # the eyes
        if far > reach + .05 or (fade == 2): continue
        for dx in range(-half, half + 1):
            u = dx / half; arch = (1 - u * u) ** .8; top = -half * .56 * arch; low = half * .34 * arch * (wide / .62 if wide else 0); lid = top + (half * .56 * arch + low) * (1 - wide * 1.08) if wide else 0
            for dy in range(round(top) - 1, round(max(low, 0)) + 2):
                x, y = round(ex) + dx, round(ey) + dy
                if not (0 <= x < w and 0 <= y < h): continue
                if not wide: c = PINK[1] if dy == 0 and abs(u) < .9 else MIST[2] if dy == 1 and abs(u) < .8 else None          # shut: a line of light
                elif dy < top - .5 or dy > low + .5: c = None
                elif dy < top + .6 or dy < lid: c = MIST[2] if dy > top + .6 or abs(u) < .96 else None          # the lid
                elif dy < lid + 1: c = MARE[0]
                elif dy > low - .6: c = PINK[1]
                else:
                    r = math.hypot(dx - look, (dy - 1) * 1.15)
                    c = MARE[1] if abs(dx - look) < 1 and r < half * .36 else PINK[4] if r < half * .2 else PINK[2] if r < half * .42 else PINK[1] if r < half * .5 else PINK[3] if dy < low - 1.6 else PINK[2]
                if c: p[x, y] = c
    return tidy(im)


def pictures():
    return {
        "hell_gate": ([hell_gate(i) for i in range(12)], 1, 10, False, False), "hell_flame": ([hell_flame(i) for i in range(10)], 1, 14, False, False), "hell_web": ([hell_web(i) for i in range(10)], 1, 11, False, False),
        "shadow_dragon": ([shadow_dragon(d, i) for d in range(8) for i in range(4)], 8, 9, True, False), "shadow_bite": ([shadow_bite(i) for i in range(8)], 1, 15, False, False), "shadow_web": ([shadow_web(i) for i in range(10)], 1, 10, False, False),
        "obsidian_spike": ([obsidian_spike(i) for i in range(11)], 1, 13, False, False), "obsidian_web": ([obsidian_web(i) for i in range(10)], 1, 10, False, False), "glass_shard": ([glass_shard(i) for i in range(4)], 1, 12, True, False),
        "nightmare_horse": ([nightmare_horse(i) for i in range(6)], 1, 13, True, False), "nightmare_hit": ([nightmare_hit(i) for i in range(6)], 1, 14, False, False), "nightmare_trail": ([nightmare_trail(i) for i in range(8)], 1, 9, False, False), "nightmare_web": ([nightmare_web(i) for i in range(10)], 1, 10, False, False),
    }


def icons():
    bite = shadow_bite(2); horse = nightmare_horse(3)
    return {"DARK+FIRE": hell_gate(5, .4), "DARK+DRAGON": bite.crop((8, 2, 56, 50)), "DARK+ROCK": obsidian_spike(4, .57), "DARK+PSYCHIC": horse.crop((40, 0, 88, 48))}
