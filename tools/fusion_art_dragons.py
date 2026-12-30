"""More pictures of fused attacks for fusion_art.py: the ice dragon, the thunder dragon, dragonfire and the forest dragon.

All of them are drawn by this file, nothing comes from the games. The dragons are strands that get thin towards their ends and are
lit from the upper left, each with a skin of its own: facets of ice, black scales with glowing seams, bark under moss. The thunder
dragon is a bolt whose kinks are its body. The grounds are scales in bent rows, furrows of claws and moss in flowing bands."""
import functools, math, pathlib, random, sys
from PIL import Image, ImageDraw

sys.dont_write_bytecode = True
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from fusion_art import lerp, noise, outlined, ramp, smooth
from fusion_art_tree import Field, SHAPES, put, tidy
from fusion_art_spirits import soft, veil
from fusion_art_glow import around, clamp
from fusion_art_shade import stage

TAU = math.tau
NONE = (0, 0, 0, 0)
WHITE = (255, 255, 255, 255)
FLAT = .72           # the ground is seen from above at an angle: this much as high as wide
# From the line around it to the light.
ICE = ramp("14245c 2a4a9c 5488d8 98c8f4 d8f0ff ffffff")
CRYSTAL = ramp("182c7c 3c78e0 7cc4ff d4f4ff ffffff")
SNOW = ramp("3c5cac 86a8dc c4dcf4 f0f8ff ffffff")
SCALE = ramp("0a0508 180e14 2a1a24 44303c 6a5060 8c7484")
SEAM = ramp("5c0c08 a81c08 e8500c ff9c20 ffe060 fffcd8")
HORN = ramp("1c0c08 54382c 94745c d8c09c f8ecd0")
SKIN = ramp("240808 50101a 80201c b03c1c")
BARK = ramp("1c120a 38240f 5a3c1a 846030 b08a4c d8bc7c")
MOSS = ramp("143416 286020 469028 80c43c c4ec7c")
ROOT = ramp("22140a 4a2e16 7a5226 ae8240 dcb872")
LEAF = ((214, 244, 132, 255), (124, 200, 64, 255), (44, 118, 44, 255))
AUTUMN = ((255, 236, 140, 255), (236, 172, 56, 255), (164, 92, 32, 255))
BOLT = ramp("34106c 7438d0 f4cc28 fff49c ffffff")
CLOUD = ramp("140e30 2c2458 544c8c 8c88bc c8c8e8")
BURNT = ramp("0c060c 1c1018 34202a 583848")
CAP = ramp("3c1010 a8281c e86438 ffd8a8")


def blank(w, h): im = Image.new("RGBA", (w, h)); return im, im.load()
def cropped(im): return im.crop(im.getbbox())
def way(a): return (math.cos(a), math.sin(a))


def strand(f, points, radii, z=0.0, kind=0, bend=8):
    """A strand along a soft line, `radii` from its beginning to its end. Field.t runs from 0 to 100 along it."""
    line = smooth(points, bend) if len(points) > 2 else list(points); last = None; n = len(line) - 1
    for i, at in enumerate(line):
        u = i / n; q = u * (len(radii) - 1); k = min(int(q), len(radii) - 2); r = lerp(radii[k], radii[k + 1], q - k)
        if last: f.line(last[0], at, last[1], r, last[2], u * 100, z, kind, fine=max(.4, min(last[1], r) * .3))
        last = (at, r, u * 100)


def light(f, i):
    """How a strand is lit from the upper left: 1 shade, 2 body, 3 light, 4 the rim that shines."""
    w = f.w; n = len(f.d); d = f.d; rr = f.r[i]
    if d[max(0, i - w - 1)] > 0 or d[max(0, i - w)] > .4: return 4
    if rr < 3: return 1 if d[min(n - 1, i + w + 1)] > 0 and rr > 1.2 else 2
    gx = d[min(n - 1, i + 1)] - d[max(0, i - 1)]; gy = d[min(n - 1, i + w)] - d[max(0, i - w)]
    if abs(gx) > 2.5 or abs(gy) > 2.5: return 2
    v = .5 - (gx + gy) * .2 * (1 - .55 * clamp(-d[i] / rr)) - .16 * clamp(-d[i] / rr - .5)
    return 3 if v > .66 else 2 if v > .42 else 1


def filled(size, points, colour, line):
    """A skin between bones, with a line around it."""
    im = Image.new("RGBA", size); ImageDraw.Draw(im).polygon([(round(x), round(y)) for x, y in points], fill=colour); return outlined(im, line)


def under(im, back):
    """Lays a picture behind another one."""
    out = back.copy(); out.alpha_composite(im); return out


def mound(p, size, cx, half, high, tones, seed, line=True):
    """A low heap the things stand in. Its foot is ragged, its ends are thin."""
    w, h = size
    for x in range(max(0, int(cx - half)), min(w, int(cx + half) + 1)):
        e = abs(x + .5 - cx) / half
        if e >= 1: continue
        top = h - 1 - high * (1 - e * e) ** .7 * (.7 + .6 * soft(x / 7 + seed, seed * 3.1, seed)); foot = h - 1 - (round(noise(x // 2, seed) * 2.4) if e > .55 or noise(x // 3, seed + 1) < .3 else 0)
        for y in range(max(0, round(top)), foot + 1):
            q = y - round(top); v = soft(x / 5 + seed, y / 2.5, seed + 2)
            p[x, y] = tones[0] if line and (q == 0 or y == foot) else tones[4] if q == 1 else tones[3] if q < 2 + 3 * v else tones[1] if y > foot - 1 - 2 * v else tones[2]


def burst(im, step, seed, cell=7, wide=.1, fall=2.0, keep=.84, recolour=None, rise=0.0):
    """Breaks a picture into splinters that fly apart and fall. step 1 or 2."""
    w, h = im.size; out, q = blank(w, h); p = im.load(); box = im.getbbox()
    if not box: return im
    cx, cy = (box[0] + box[2]) / 2, (box[1] + box[3]) / 2
    for y in range(h):
        for x in range(w):
            c = p[x, y]
            if not c[3]: continue
            gx, gy = (x + y // 2) // cell, (y * 2 - x // 2) // (cell * 2); n = noise(gx, gy, seed)
            if n > keep ** (step * 1.6): continue
            tx = x + round((x - cx) * wide * step * (.5 + n)); ty = y + round((y - cy) * wide * .5 * step + (fall * step * step * (.4 + n) if fall > 0 else fall * step * (.4 + n)) - rise * step)
            if 0 <= tx < w and 0 <= ty < h: q[tx, ty] = recolour(c, n, step) if recolour else c
    return tidy(out)


def leaf(p, size, x, y, which, tones=LEAF, force=True):
    for i, j, t in SHAPES[which % len(SHAPES)]: put(p, size, int(x) + i, int(y) + j, tones[t], force)


def glint(p, size, x, y, big, tones):
    """A point of light with a coloured edge. tones: edge, body, core."""
    for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1)) if big else ((-1, 0),): put(p, size, x + i, y + j, tones[1] if big else tones[0], True)
    put(p, size, x, y, tones[2], True)


def edge_of(a, radius, seed, lobes=7): return radius * (.72 + .28 * around(a, lobes, seed))


# Ice dragon -----------------------------------------------------------------------------------------------------------------------
NECK, HEAD, JAW, SPIKE, ARM, TAIL, FAR = 1, 2, 3, 4, 5, 6, 7


def ice_pose(frame):
    w, h = 124, 92; size = (w, h); live = 4 <= frame < 10; ph = TAU * (frame - 4) / 6 if live else 0
    sink = (54, 34, 17, 6)[frame] if frame < 4 else 0; out = max(0.0, math.sin(ph - .5)) if live else 0; gape = 7 * out if live else (0, 1, 3, 6)[frame] if frame < 4 else 3
    sway = math.sin(ph) if live else 0; swell = .8 * math.cos(ph) if live else 0
    def at(x, y, s=1.0): return (x - 4 + sway * s * (92 - y) / 42, y + sink - (.9 * math.cos(ph) * (92 - y) / 70 if live else 0))
    f = Field(w, h)
    # the folded wings: an arm up to the wrist, fingers that hang down from it
    skins = []
    for far, (ox, oy), k in ((True, (15, -5), .86), (False, (0, 0), 1.0)):
        def wp(x, y): return at(48 + (x - 48) * k + ox, 70 + (y - 70) * k + oy, .6)
        wrist = wp(27 - 2 * swell, 30); tips = [wp(9 - 2 * swell, 58), wp(19 - swell, 72), wp(33, 79)]; kind = FAR if far else ARM; z = .2 if far else 1.2
        strand(f, [wp(48, 70), wp(43, 50), wrist], [2.6 * k, 2.1 * k, 1.6 * k], z, kind)
        for t in tips: strand(f, [wrist, ((wrist[0] + t[0]) / 2 - 2, (wrist[1] + t[1]) / 2), t], [1.3, 1.0, .5], z, kind)
        strand(f, [wrist, (wrist[0] - 2, wrist[1] - 8)], [1.3, .4], z, SPIKE)
        edge = [wrist, tips[0]]
        for a, b in zip(tips, tips[1:]): edge += [((a[0] + b[0]) / 2 + (wrist[0] - (a[0] + b[0]) / 2) * .22, (a[1] + b[1]) / 2 + (wrist[1] - (a[1] + b[1]) / 2) * .22), b]
        skins.append((far, edge + [wp(46, 72), wp(44, 52)]))
    # the neck in a long bow, crystals along its back
    neck = [at(52, 96), at(47, 78), at(51, 61), at(63, 47), at(70, 33), at(77, 23)]; strand(f, neck, [10.5 + swell, 9.2 + swell, 7.4, 5.8, 4.8, 4.5], 2, NECK, 10)
    for j, (x, y, a, long) in enumerate(((38, 72, 205, 8), (41, 60, 215, 10), (50, 48, 228, 11), (60, 37, 236, 10), (67, 26, 240, 8))):
        c, s = way(math.radians(a)); x, y = at(x, y); strand(f, [(x - c * 3, y - s * 3), (x + c * long, y + s * long)], [2.1, .4], 1.6, SPIKE)
    # the head, long and narrow, two horns of crystal that point backwards
    strand(f, [at(75, 21), at(86, 20.5), at(98, 24.5)], [5.2, 4.3, 2.2], 3, HEAD)
    hinge = at(80, 25.5); strand(f, [hinge, (hinge[0] + 9, hinge[1] + 2.2 + gape * .45), (hinge[0] + 16.5, hinge[1] + 1.6 + gape)], [2.7, 2.0, 1.1], 2.6, JAW)
    for (x, y), (u, v), r in (((77, 17.5), (57, 9), 2.5), ((79, 16.5), (68, 1.5), 2.2), ((80, 24), (70, 27), 1.6)): strand(f, [at(x, y), at(u, v)], [r, .4], 3.2, SPIKE)
    # the end of its tail comes out of the snow
    strand(f, [at(80, 95, 0), at(92, 82, .3), at(103, 80, .5), at(112, 71 + sway, .8)], [4.2, 3.2, 2.0, .9], 1.8, TAIL)
    tip = at(112, 71 + sway, .8)
    for a, long in ((-62, 9), (-140, 5), (10, 5)): c, s = way(math.radians(a)); strand(f, [(tip[0] - c, tip[1] - s), (tip[0] + c * long, tip[1] + s * long)], [1.8, .4], 1.9, SPIKE)
    return f, skins, at, (sink, out, gape, ph, live)


@functools.lru_cache(None)
def ice_dragon(frame):
    """A slender dragon of ice rises out of a snowdrift, breathes frost, and breaks into shards."""
    if frame >= 10: return under(burst(ice_figure(9, False), frame - 9, 5, 8, .13, 1.6), ice_drift(frame))
    return under(ice_figure(frame, True), ice_drift(frame))


def ice_drift(frame):
    size = (124, 92); im, p = blank(*size); g = (.5, .72, .9, 1)[frame] if frame < 4 else (1, .85)[max(0, frame - 10)]
    mound(p, size, 60, 44 * g, 13 * g, SNOW, 3)
    mound(p, size, 86, 22 * g, 8 * g, SNOW, 8)
    for j in range(7 if frame < 3 else 0):          # snow it throws up
        a = math.radians(-150 + j * 20); far = 10 + frame * 9 + 5 * noise(j, 2); x, y = int(60 + math.cos(a) * far * 1.5), int(80 + math.sin(a) * far)
        for i, k in ((0, 0), (1, 0), (0, 1), (1, 1), (-1, 0)): put(p, size, x + i, y + k, SNOW[3] if k == 0 else SNOW[1], True)
    return im


def ice_figure(frame, with_breath):
    f, skins, at, (sink, out, gape, ph, live) = ice_pose(frame); w, h = f.w, f.h; size = (w, h); im, p = blank(w, h)
    for far, edge in sorted(skins, key=lambda s: not s[0]):
        skin = filled(size, edge, veil(ICE[1] if far else ICE[2], 170), ICE[0]); q = skin.load()
        for y in range(h):
            for x in range(w):
                if q[x, y][3] == 170 and soft(x / 2.2 + y / 6, y / 9, 4) > .6: q[x, y] = veil(ICE[2] if far else ICE[3], 170)
        im.alpha_composite(skin)
    hx, hy = at(75, 21)
    for y in range(h):
        for x in range(w):
            i = y * w + x; d = f.d[i]
            if d > 1: continue
            kind = f.id[i]
            if d > 0: p[x, y] = ICE[0]; continue
            t = light(f, i)
            if kind == SPIKE: c = CRYSTAL[4] if t == 4 else CRYSTAL[1] if t == 1 or f.t[i] < 25 else CRYSTAL[3] if f.t[i] > 60 else CRYSTAL[2]
            elif kind in (ARM, FAR): c = ICE[(0, 1, 2, 3, 4)[t] if kind == ARM else (0, 1, 1, 2, 3)[t]]
            else:
                c = ICE[(0, 2, 3, 4, 5)[t]]
                if kind in (NECK, TAIL):          # facets
                    facet = soft(x / 4.5 - y / 9, y / 4 + x / 12, 6)
                    if t == 2 and facet > .6: c = ICE[4]
                    elif t == 3 and facet > .5: c = WHITE
                    elif t == 1 and facet < .34: c = ICE[1]
                    elif t == 2 and facet < .2: c = ICE[2]
            p[x, y] = c
    ex, ey = int(hx + 10), int(hy - 2)          # its eye, a nostril, teeth
    for i, c in ((-1, ICE[0]), (0, CRYSTAL[1] if frame else ICE[0]), (1, WHITE if frame else ICE[0]), (2, ICE[0])): p[ex + i, ey] = c
    p[ex, ey - 1] = p[ex + 1, ey - 1] = ICE[0]; put(p, size, int(hx + 21), int(hy + 2), ICE[1], True)
    for j in range(4 if gape > 2.5 else 0): x = int(hx + 11 + j * 3); y = int(hy + 6 + j * .3); p[x, y] = WHITE; p[x, y + 1] = ICE[3]
    if with_breath and live and out > .05:
        layer, q = blank(w, h); mx, my = hx + 23, hy + 5.5 + gape * .5; reach = 27 * min(1, out * 1.6)
        for y in range(h):
            for x in range(int(mx), w):
                u = (x - mx) / 27
                if u * 27 > reach: continue
                cy = my + u * 11 + 1.5 * math.sin(u * 5 + ph); half = 1.8 + u * 10; v = soft((x - frame * 5) / 5, (y - u * 11) / 2.6, 7) * .8 + .2 - abs(y - cy) / half * .6 - u * .1
                if v > .22: q[x, y] = WHITE if v > .5 else ICE[4] if v > .36 else veil(ICE[3], 170)
        layer = outlined(tidy(layer), ICE[2]); q = layer.load()
        for j in range(7):
            u = (j * .17 + frame * .23) % 1; x, y = int(mx + u * reach), int(my + u * 11 + (noise(j, 3) - .5) * u * 18)
            if 1 < x < w - 2 and 1 < y < h - 2 and q[x, y][3]: glint(q, size, x, y, j % 2 == 0, (ICE[2], ICE[4], WHITE))
        im.alpha_composite(layer)
    return tidy(im)


def spike(p, size, base, angle, long, wide, tones=CRYSTAL):
    """One spike of ice: its left side is lit, a white ridge runs along its middle."""
    c, s = way(angle); far = long + wide + 2
    for y in range(max(0, int(base[1] - far)), min(size[1], int(base[1] + far) + 1)):
        for x in range(max(0, int(base[0] - far)), min(size[0], int(base[0] + far) + 1)):
            dx, dy = x + .5 - base[0], y + .5 - base[1]; along = dx * c + dy * s; across = -dx * s + dy * c
            if not -1 < along < long: continue
            half = wide * (1 - along / long) ** .85 * min(1, .55 + (along + 1) / 5); e = half - abs(across)
            if e < -.9: continue
            p[x, y] = tones[0] if e < .25 else tones[4] if abs(across) < .6 and half > 1.6 else (tones[3] if e > 1.2 or along > long * .6 else tones[4]) if across < 0 else tones[1] if e < 1.3 else tones[2]


BUNDLE = ((-98, .5, 3.4, -9), (-52, .62, 3.6, 9), (-86, .78, 4.6, -4), (-60, .86, 4.4, 5), (-72, 1, 5.6, 0))          # angle, length, width, where it stands


@functools.lru_cache(None)
def ice_breath(frame):
    """A bundle of spikes of ice shoots out of the ground, tilted to the right, and breaks."""
    size = (44, 56); im, p = blank(*size); step = max(0, frame - 5); g = (.3, .62, .92, 1.06, 1, 1, 1, 1, 1)[frame]
    for j, (a, long, wide, off) in enumerate(BUNDLE): spike(p, size, (19 + off, 55), math.radians(a), 49 * long * (g if j == 4 else min(1, g * 1.15)), wide * min(1, .5 + g * .6))
    if step: im = burst(im, 1, 4, 9, .07 * step, 1.2 * step, (.97, .88, .7)[step - 1])
    if step == 3: im = burst(im, 1, 9, 6, .1, 3.0, .8)
    p = im.load()
    if frame in (3, 4): glint(p, size, 33, 9 if frame == 4 else 7, True, (CRYSTAL[1], CRYSTAL[3], WHITE))
    if step < 3: mound(p, size, 20, 15 if frame else 9, 4.5 if frame < 6 else 3, SNOW, 5)
    for j in range(6 if frame in (1, 2, 3) else 0):          # frost it throws up
        a = math.radians(-160 + j * 28); far = 7 + frame * 4; x, y = int(20 + math.cos(a) * far * 1.3), int(52 + math.sin(a) * far * .8)
        put(p, size, x, y, SNOW[3], True); put(p, size, x + 1, y, SNOW[3], True); put(p, size, x, y + 1, SNOW[1], True)
    return tidy(im)


@functools.lru_cache(None)
def scale_cracks(size, radius, seed):
    """A few long bent cracks."""
    f = Field(*size); mx, my = size[0] / 2, size[1] / 2; rng = random.Random(seed)
    for j in range(4):
        a = TAU * (j + .5 * rng.random()) / 4; turn = (1 if j % 2 else -1) * rng.uniform(.3, .5); pts = []
        for s in range(9): u = s / 8; far = radius * (.08 + .8 * u); b = a + turn * u * 1.8; pts.append((mx + math.cos(b) * far, my + math.sin(b) * far * FLAT))
        strand(f, pts, [.4, 1.25, .9, 1.1, .7, .4], 1, j)
        k = 3 + j % 3; c = a + turn * k / 8 * 1.8 - turn * 1.1; far = radius * (.08 + .8 * k / 8)          # a twig
        strand(f, [pts[k], (pts[k][0] + math.cos(c) * radius * .16, pts[k][1] + math.sin(c) * radius * .16 * FLAT), (pts[k][0] + math.cos(c - turn * .5) * radius * .3, pts[k][1] + math.sin(c - turn * .5) * radius * .3 * FLAT)], [.8, .6, .4], 1, j)
    return f


def ice_scale_web(frame, size=(176, 126), radius=85, seed=5):
    """Frozen ground: frost in scales that lie in bent rows, some clear, some white, with long cracks through them."""
    grown, beat, fade = stage(frame, 4, 4); w, h = size; mx, my = w / 2, h / 2; im, p = blank(w, h); g = min(1, grown) ** .75; clock = frame if beat is None else beat; cracks = scale_cracks(size, radius, seed)
    for y in range(h):
        for x in range(w):
            dx, dy = x + .5 - mx, (y + .5 - my) / FLAT; r = math.hypot(dx, dy); a = math.atan2(dy, dx); edge = edge_of(a, radius, seed) * g
            if r > edge: continue
            q = 1 - r / edge; i = y * w + x; cd = cracks.d[i]
            if cd <= 1 and q > .06:
                p[x, y] = (ICE[0] if cd <= -.5 else ICE[1]) if cd <= 0 else WHITE if cracks.d[max(0, i - w)] <= 0 and fade < 2 else veil(ICE[2], 170); continue
            u = dx + 7 * math.sin(dy / 20 + seed); v = dy + 13 * math.sin(dx / 31 + 1) + dx * dx / 520; row = math.floor(v / 13); u += 10 * (row % 2) + 4 * noise(row, seed); col = math.floor(u / 20)
            lx, ly = u - col * 20 - 10, v - row * 13; far = math.hypot(lx, ly * 1.15) / 14; kind = noise(col, row, seed + 3)
            if kind * .45 + (1 - q) * .7 + fade * .1 > .8: continue          # torn towards its edge
            lit = beat is not None and (clock + row * 3 + col) % 4 == 0
            if far > 1.04: c = None
            elif far > 1: c = ICE[1]
            elif far > .87: c = ICE[1] if kind < .7 else ICE[2]
            elif far > .68: c = WHITE if kind < .7 or lit else ICE[4]
            elif kind < .3: c = (WHITE if lit else ICE[4]) if far > .3 or soft(x / 3, y / 2, 2) > .4 else ICE[3]
            elif kind < .62: c = veil(WHITE if lit else ICE[4], 170) if far > .42 else veil(ICE[3], 170)
            else: c = veil(ICE[4] if lit else ICE[3], 110) if far > .5 else None
            if c and fade and c[3] == 255 and c not in (ICE[1], ICE[2]): c = veil(c, 170 if fade == 1 else 110)
            if c and fade == 2 and c[3] == 255: c = veil(c, 170)
            if c: p[x, y] = c
    rng = random.Random(seed)
    for j in range(16 if fade < 2 else 0):
        a = TAU * rng.random(); far = rng.uniform(.1, .8) * radius * g; x, y = int(mx + math.cos(a) * far), int(my + math.sin(a) * far * FLAT)
        if (j + clock) % 4 < 2 - fade and p[x, y][3]: glint(p, size, x, y, (j + clock) % 4 == 0, (ICE[2], ICE[4], WHITE))
    return tidy(im)


# Thunder dragon -------------------------------------------------------------------------------------------------------------------
KINKS = ((23, -6), (37, 9), (17, 23), (40, 39), (19, 55), (37, 69), (27, 83))


def bolt_field(size, frame, lift, thin=1.0, part=1.0):
    """The dragon as a bolt: its body in kinks, legs with claws at four of them, its head below with open jaws."""
    f = Field(*size)
    def at(j): x, y = KINKS[j]; return (x + (noise(j, frame, 3) - .5) * 3, y - lift)
    pts = [at(j) for j in range(len(KINKS))]; first = int((1 - part) * 6)
    for j in range(first, 6):
        a, b = pts[j], pts[j + 1]; m = ((a[0] + b[0]) / 2 + (noise(j, frame, 5) - .5) * 4, (a[1] + b[1]) / 2 + (noise(j, frame, 6) - .5) * 3)
        r0, r1 = (1.5 + j * .42) * thin, (1.5 + (j + 1) * .42) * thin; f.line(a, m, r0, (r0 + r1) / 2, j * 10, j * 10 + 5, 1, 1); f.line(m, b, (r0 + r1) / 2, r1, j * 10 + 5, j * 10 + 10, 1, 1)
        if j in (3, 4) and j >= first:          # a leg with three claws
            side = 1 if j == 3 else -1; kx, ky = a[0] + side * 8, a[1] + 4; f.line(a, (kx, ky), 1.6 * thin, 1.1 * thin, 0, 5, .5, 2)
            for turn in (-.75, 0, .75): c, s = way(math.atan2(5, side * 3) + turn); f.line((kx, ky), (kx + c * 5.5, ky + s * 5.5), .9 * thin, .35, 5, 10, .5, 2)
        if j >= first and j < 5:          # its mane
            long = 4 + j * .5; side = -1 if b[0] > a[0] else 1; f.line(m, (m[0] + side * long * .5, m[1] - long), 1.0 * thin, .35, 0, 9, .4, 2)
    hx, hy = pts[6]; hx += 1; hy -= 2          # its head, seen from above: a broad brow, a narrow snout
    f.line((hx, hy - 2), (hx, hy + 6), 4.4 * thin, 6.2 * thin, 60, 70, 2, 3); f.line((hx, hy + 6), (hx, hy + 15), 6.2 * thin, 3.6 * thin, 70, 80, 2, 3); f.line((hx, hy + 15), (hx, hy + 22), 3.6 * thin, 1.7 * thin, 80, 90, 2, 3)
    wig = frame % 2 * 2
    for side in (-1, 1):          # horns and whiskers, both streaming back
        f.line((hx + side * 4.5, hy + 3), (hx + side * 10, hy - 6), 2.0 * thin, 1.4 * thin, 0, 5, 1.5, 2); f.line((hx + side * 10, hy - 6), (hx + side * 9, hy - 16), 1.4 * thin, .35, 5, 10, 1.5, 2)
        f.line((hx + side * 9.5, hy - 5), (hx + side * 14, hy - 9), 1.0 * thin, .35, 5, 10, 1.5, 2)
        for a_, b_ in (((2.5, 17), (10, 16)), ((10, 16), (14.5, 9 + wig * side)), ((14.5, 9 + wig * side), (13, 2 + wig * side))): f.line((hx + side * a_[0], hy + a_[1]), (hx + side * b_[0], hy + b_[1]), .8 * thin, .5, 0, 10, 1.5, 2)
    return f, (hx, hy)


@functools.lru_cache(None)
def dragon_bolt(frame):
    """A bolt in the shape of a dragon dives head first into the ground and bursts there."""
    size = (60, 110); w, h = size; im, p = blank(w, h); lift = (52, 20, 0, 0, 0, 0, 0, 0)[frame]; thin = (1, 1, 1.12, 1, .8, .62, .46, .32)[frame]; part = (1, 1, 1, 1, 1, 1, .84, .67)[frame]
    f, (hx, hy) = bolt_field(size, frame, lift, thin, part)
    for y in range(h):
        for x in range(w):
            i = y * w + x; d = f.d[i]
            if d > 1: continue
            if frame >= 5 and noise(x // 9, y // 13, frame) < (.12, .25, .4)[frame - 5]: continue          # it breaks up
            rr = f.r[i]; p[x, y] = BOLT[0] if d > 0 else (WHITE if frame < 6 else BOLT[3]) if d < -1.5 or (rr < 1.3 and d < -.5) else BOLT[3] if d < -.7 and frame < 7 else BOLT[2]
    if frame < 6:          # its eye
        for i, j in ((-4, 6), (-3, 7), (-2, 8), (-3, 6), (3, 6), (2, 7), (1, 8), (2, 6), (-1, 19), (0, 19)): put(p, size, int(hx) + i, int(hy) + j, BOLT[0] if j < 10 else BOLT[2], True)
    big = (0, 0, 15, 24, 21, 15, 9, 0)[frame]
    for y in range(h - 30, h if big else 0):          # where it hits: rays along the ground
        for x in range(w):
            dx, dy = x + .5 - 30, (y + .5 - (h - 1)) / .62; r = math.hypot(dx, dy); a = math.atan2(dy, dx); reach = big * 1.25 * (.25 + .75 * around(a, 13, 3 + frame // 2) ** 2.6)
            if r > reach or (frame >= 4 and r < big * (.3, .5, .68)[frame - 4] * (.7 + .5 * around(a, 5, 2))): continue
            v = 1 - r / reach; c = WHITE if v > .55 and frame < 5 else BOLT[3] if v > .34 else BOLT[2] if v > .14 else BOLT[0]
            if frame < 4 or not p[x, y][3]: p[x, y] = c
    for j in range(8 if 2 <= frame < 8 else 0):          # sparks
        a = math.radians(-168 + j * 22.5 + 9 * noise(j, 4)); far = (10, 19, 27, 33, 37, 39)[frame - 2] * (.6 + .5 * noise(j, 7)); x, y = int(30 + math.cos(a) * far), int(h - 3 + math.sin(a) * far * .8 + (frame - 2) ** 2 * .5)
        if (j + frame) % (1 + max(0, frame - 5)) == 0 and 1 < x < w - 2 and 1 < y < h - 1: glint(p, size, x, y, j % 2 == 0 and frame < 6, (BOLT[1], BOLT[2], WHITE))
    return outlined(tidy(im), veil(BOLT[1], 170))


LOBES = ((30, 36, 19, 14), (56, 26, 23, 17), (86, 28, 22, 16), (110, 37, 18, 13), (70, 43, 26, 12), (44, 46, 16, 9), (98, 46, 17, 9), (16, 43, 10, 7), (126, 44, 9, 6))


def coil(u, ph):
    """Where the dragon lies in its cloud."""
    return (16 + 108 * u + 7 * math.sin(u * TAU * 2.5 + ph), 35 + 10.5 * math.sin(u * TAU * 2.5 + ph + 1.7) * (1 - .5 * u) - 3 * u)


@functools.lru_cache(None)
def dragon_cloud(frame):
    """A bank of dark clouds, a coiled dragon glows inside it."""
    size = (140, 64); w, h = size; im, p = blank(w, h); live = 3 <= frame < 8; ph = TAU * (frame - 3) / 5 if live else .6 * frame; g = (.45, .72, .92, 1, 1, 1, 1, 1, .78, .5)[frame]; gone = max(0, frame - 7)
    f = Field(w, h); n = 46; glow = (0, .3, .7, 1, 1, 1, 1, 1, .6, 0)[frame]
    for s in range(n):
        a, b = coil(s / n, ph), coil((s + 1) / n, ph); r = 1.0 + 2.6 * math.sin(math.pi * min(1, s / n * 1.25)) ** .7; f.line(a, b, r, r, s, s + 1, 0, 1, fine=.6)
        if s % 3 == 1 and 4 < s < n - 3: f.line(a, (a[0] - 2.5, a[1] - r - 3), 1.0, .35, s, s, 0, 2)          # fins on its back
    head = coil(1, ph); f.line(head, (head[0] + 5, head[1] + .5), 4.2, 3.6, n, n, 1, 1); f.line((head[0] + 5, head[1] - 1), (head[0] + 13, head[1] - 1), 2.6, 1.2, n, n, 1, 1); f.line((head[0] + 5, head[1] + 3), (head[0] + 11, head[1] + 6), 1.8, .7, n, n, 1, 1)
    for hy_ in (-9, -6): f.line((head[0], head[1] - 2), (head[0] - 8 - hy_ * .3, head[1] + hy_), 1.3, .4, n, n, 1, 1)
    f.line((head[0] + 11, head[1]), (head[0] + 15, head[1] + 7), .7, .4, n, n, 1, 1)
    for y in range(h):
        for x in range(w):
            best = -9.0; lit = 0.0
            for cx, cy, rx, ry in LOBES:
                rx *= g; ry *= g; cx = 70 + (cx - 70) * (.6 + .4 * g) + 1.5 * math.sin(ph + cy)
                v = 1 - math.hypot((x + .5 - cx) / rx, (y + .5 - cy) / ry)
                if v > best: best = v; lit = (cy - (y + .5)) / ry - (x + .5 - cx) / rx * .35
            v = best + (soft(x / 5, y / 4, 6) - .5) * .22
            if y > 44: v -= (soft(x / 3.2 + frame * .4, y / 9, 8) - .35) * (y - 44) / 14          # it hangs down in rags
            i = y * w + x; d = f.d[i]; near = glow and d <= 1 and (f.id[i] == 1 or v >= 0); front = near and f.id[i] and (math.sin(f.t[i] / n * TAU * 2.5 + ph + 1.7) > -.3 or f.t[i] > n * .9 or f.t[i] < 3)
            if not front and (v < 0 or gone and soft(x / 9, y / 7, 20) < .16 * gone + .2): continue
            if near and f.id[i] == 2 and not front: near = False
            if near and not front: c = CLOUD[4] if d < -.6 and glow > .5 else BOLT[1] if d < 0 else CLOUD[3]          # behind the cloud it only shines through
            elif near and d < -1.2 and glow > .5: c = WHITE
            elif near and d < 0: c = BOLT[3] if glow > .5 else BOLT[2]
            elif near: c = BOLT[2] if glow > .5 else BOLT[1]
            elif v < .07: c = CLOUD[0]
            else:
                t = 4 if lit > .62 and v < .5 else 3 if lit > .3 else 2 if lit > -.25 else 1
                if glow and any(f.d[min(w * h - 1, max(0, i + o))] <= 1 for o in (-2 * w, 2 * w, -2, 2)): c = BOLT[1] if glow > .5 else CLOUD[3]
                else: c = CLOUD[t]
            if gone == 2 and c[3] == 255 and c not in (CLOUD[0],): c = veil(c, 170)
            p[x, y] = c
    if glow > .5: ex, ey = int(head[0] + 3), int(head[1] - 2); p[ex, ey] = BOLT[0]; p[ex + 1, ey] = BOLT[0]
    for j in range(3 if live else 0):          # small bolts below it
        if (j + frame) % 3: continue
        x, y = 34 + j * 34 + (frame * 7) % 11, 50
        for s in range(9):
            if 0 < x < w - 1 and y < h: p[x, y] = WHITE if s < 6 else BOLT[2]; put(p, size, x - 1, y, BOLT[1], False); put(p, size, x + 1, y, BOLT[1], False)
            y += 1; x += (-1, 0, 1, 1, -1, 0, -1, 1, 0)[(s + j * 2 + frame) % 9]
    return tidy(im)


@functools.lru_cache(None)
def scorch_field(size, radius, seed):
    """Three strokes of a paw around the place the bolt hit, three bent gashes each."""
    f = Field(*size); mx, my = size[0] / 2, size[1] / 2; ends = []
    for j in range(3):
        a = TAU * j / 3 + .4 + .5 * noise(j, seed); turn = a + 1.25
        for k in (-1, 0, 1):
            pts = []; ox, oy = math.cos(a) * radius * (.5 + .15 * k), math.sin(a) * radius * (.5 + .15 * k)
            for s in range(6):
                u = s / 5 - .5; b = turn + u * .7; far = radius * (.8 - .14 * abs(k)) * u
                pts.append((mx + ox + math.cos(b) * far, my + (oy + math.sin(b) * far) * FLAT))
            strand(f, pts, [.4, 1.3, 1.8 - .4 * abs(k), 1.2, .4], 1 if k == 0 else .5, j * 3 + k + 1); ends += [pts[1], pts[3], pts[4]]
    return f, ends


def bolt_scorch(frame, size=(90, 64), radius=44, seed=3):
    """What the bolt leaves: burnt ground, torn like a star, with the marks of claws in it. Current crawls from one to the next."""
    (f, ends) = scorch_field(size, radius, seed); w, h = size; im, p = blank(w, h); mx, my = w / 2, h / 2; cool = max(0, frame - 5); g = (.55, .85, 1, 1, 1, 1, 1, 1, 1)[frame]
    for y in range(h):          # the burnt ground
        for x in range(w):
            dx, dy = x + .5 - mx, (y + .5 - my) / FLAT; r = math.hypot(dx, dy); a = math.atan2(dy, dx); e = radius * g * (.5 + .5 * around(a, 7, seed) ** 1.4)
            if r > e: continue
            q = 1 - r / e; v = soft(x / 4.5, y / 3.5, 4)
            if v > .4 + q * .6 - cool * .07: continue
            c = (BOLT[3] if q > .5 else BOLT[2] if q > .2 else BOLT[1]) if frame == 0 else BURNT[1] if q > .8 and cool < 2 else veil(BURNT[1], 170) if q > .3 and cool < 3 else veil(BURNT[2], 110)
            p[x, y] = c
    for y in range(h):
        for x in range(w):
            i = y * w + x; d = f.d[i]
            if d > 1 or frame == 0: continue
            hot = frame < 3 or (noise(f.id[i], frame, 5) < .34 and frame < 7)
            if d > 0: c = BOLT[1] if hot else BURNT[3] if cool < 3 else veil(BURNT[3], 170)
            elif hot: c = WHITE if d < -.8 else BOLT[3] if frame < 2 else BOLT[2]
            else: c = BURNT[0]
            if cool == 3 and c[3] == 255: c = veil(c, 170)
            p[x, y] = c
    for j in range(4 if 1 <= frame < 7 else 0):          # current that jumps from mark to mark
        a, b = ends[int(noise(j, frame, 7) * len(ends)) % len(ends)], ends[int(noise(j, frame, 8) * len(ends)) % len(ends)]; n = max(2, int(math.hypot(b[0] - a[0], b[1] - a[1]) / 4)); last = a
        if n > 9: continue
        for s in range(1, n + 1):
            u = s / n; at = (a[0] + (b[0] - a[0]) * u + (noise(s, j, frame) - .5) * 6 * (s < n), a[1] + (b[1] - a[1]) * u + (noise(s, j, frame + 9) - .5) * 5 * (s < n)); m = max(1, int(max(abs(at[0] - last[0]), abs(at[1] - last[1]))))
            for t in range(m + 1):
                x, y = int(last[0] + (at[0] - last[0]) * t / m), int(last[1] + (at[1] - last[1]) * t / m)
                for i, k in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    if 0 <= x + i < w and 0 <= y + k < h and p[x + i, y + k] not in (WHITE, BOLT[3]): p[x + i, y + k] = BOLT[1]
                if 0 <= x < w and 0 <= y < h: p[x, y] = WHITE if (t + s) % 3 else BOLT[3]
            last = at
    return tidy(im)


# Dragonfire -----------------------------------------------------------------------------------------------------------------------
@functools.lru_cache(None)
def scale_at(x, y):
    """Scales in rows that are shifted against each other: which one a point lies on and how far from its seam."""
    a = b = 1e9; k = 0; row = y // 6
    for j in range(row - 1, row + 2):
        for c in range((x - 6) // 8, (x + 6) // 8 + 2):
            sx = c * 8 + (4 if j % 2 else 0) + (noise(c, j, 1) - .5) * 5; sy = j * 6 + 3 + (noise(c, j, 2) - .5) * 3.6; d = (x + .5 - sx) ** 2 + ((y + .5 - sy) * 1.25) ** 2
            if d < a: b = a; a = d; k = c * 97 + j
            elif d < b: b = d
    return k, math.sqrt(b) - math.sqrt(a), y + .5 - (k % 97 if False else 0)


def fire_pose(frame):
    w, h = 120, 100; live = 4 <= frame < 10; ph = TAU * (frame - 4) / 6 if live else 0; sink = (58, 38, 19, 6)[frame] if frame < 4 else 0
    roar = (.5 + .5 * math.sin(ph - .4)) if live else (0, .1, .3, .6)[frame] if frame < 4 else .4; beat = math.sin(ph) if live else 0
    def at(x, y): return (x - 6 + roar * 2.2 * (100 - y) / 60, y + sink - roar * 1.6 * (100 - y) / 60)
    f = Field(w, h); skins = []
    for far, (ox, oy), k in ((True, (27, 3), .74), (False, (0, 0), 1.0)):          # wings, half spread
        def wp(x, y): return at(46 + (x - 46) * k + ox, 68 + (y - 68) * k + oy)
        lift = beat * 3 * k; wrist = wp(21, 16 - lift); tips = [wp(8, 4 - lift * 1.4), wp(7, 33 - lift), wp(13, 53 - lift * .5), wp(25, 62)]; kind = FAR if far else ARM; z = .2 if far else 1.2
        strand(f, [wp(46, 68), wp(34, 44 - lift * .5), wrist], [4.2 * k, 3.2 * k, 2.2 * k], z, kind)
        for t in tips: strand(f, [wrist, ((wrist[0] + t[0]) / 2 - 1.5, (wrist[1] + t[1]) / 2 - 1), t], [1.7 * k, 1.3 * k, .5], z, kind)
        strand(f, [wrist, (wrist[0] + 3, wrist[1] - 9)], [1.7, .4], z, SPIKE)
        edge = [wrist, tips[0]]
        for a, b in zip(tips, tips[1:]): edge += [((a[0] + b[0]) / 2 + (wrist[0] - (a[0] + b[0]) / 2) * .3, (a[1] + b[1]) / 2 + (wrist[1] - (a[1] + b[1]) / 2) * .3), b]
        skins.append((far, edge + [wp(40, 70), wp(36, 46)]))
    strand(f, [at(42, 106), at(45, 84), at(54, 65), at(68, 52), at(81, 45)], [23, 21.5 + beat * .6, 17, 13, 11], 2, NECK, 10)
    for j, (x, y, a, long) in enumerate(((25, 76, 200, 9), (30, 62, 212, 11), (40, 50, 228, 12), (53, 41, 244, 12), (66, 35, 256, 10))):          # spines on its back
        c, s = way(math.radians(a)); x, y = at(x, y); strand(f, [(x - c * 4, y - s * 4), (x + c * long, y + s * long)], [3.2, .5], 1.6, SPIKE)
    up = math.radians(-14 - 16 * roar); c, s = way(up); skull = at(82, 43); strand(f, [skull, (skull[0] + c * 13, skull[1] + s * 13 - 1), (skull[0] + c * 30, skull[1] + s * 30 + 1.5)], [10.5, 7.4, 3.6], 3, HEAD)
    low = math.radians(18 + 24 * roar); c2, s2 = way(low); hinge = (skull[0] + 4, skull[1] + 8); strand(f, [(hinge[0] - 5, hinge[1] - 1), (hinge[0] + c2 * 11, hinge[1] + s2 * 11 + 1), (hinge[0] + c2 * 24, hinge[1] + s2 * 24)], [6, 4.4, 2.0], 2.6, JAW)
    for z, (ox, oy), k in ((.4, (9, 2), .82), (3.2, (0, 0), 1.0)):          # big horns
        b = (skull[0] - 1 + ox, skull[1] - 8 + oy); strand(f, [b, (b[0] - 11 * k, b[1] - 12 * k), (b[0] - 14 * k, b[1] - 26 * k), (b[0] - 5 * k, b[1] - 36 * k)], [4.4 * k, 3.6 * k, 2.4 * k, .5], z, SPIKE if z > 1 else FAR)
    strand(f, [(skull[0] - 4, skull[1] + 3), (skull[0] - 13, skull[1] + 9)], [2.6, .5], 3.1, SPIKE)
    return f, skins, at, (sink, roar, beat, ph, live, skull, hinge, up, low)


def glow_pool(frame):
    size = (120, 100); im, p = blank(*size); w, h = size; g = (.45, .7, .9, 1)[frame] if frame < 4 else 1; cold = max(0, frame - 9)
    for y in range(h - 17, h):
        for x in range(w):
            dx, dy = x + .5 - 50, (y + .5 - (h - 8)) / .2; r = math.hypot(dx, dy); a = math.atan2(dy, dx); e = 56 * g * (.7 + .3 * around(a, 9, 4))
            if r > e: continue
            q = 1 - r / e; v = q + (soft(x / 5 + frame * .3, y / 2, 3) - .5) * .5 - cold * .18
            if y == h - 1 and noise(x // 3, 5) < .3: continue
            p[x, y] = SEAM[0] if q < .1 else SEAM[4] if v > .72 else SEAM[3] if v > .52 else SEAM[2] if v > .3 else SEAM[1]
    return im


def ember(c, n, step): return (SEAM[3] if step == 1 else SEAM[2]) if c in SEAM[2:] else SEAM[1] if c in SEAM and step == 2 else c


@functools.lru_cache(None)
def fire_dragon(frame):
    """A heavy black dragon rises from the glow and roars, fire in its throat, and collapses into embers."""
    if frame >= 10: im = burst(fire_figure(9, False), frame - 9, 7, 7, .03, 3.4, .86, ember); return under(im, glow_pool(frame))
    return under(fire_figure(frame, True), glow_pool(frame))


def fire_figure(frame, with_fire):
    f, skins, at, (sink, roar, beat, ph, live, skull, hinge, up, low) = fire_pose(frame); w, h = f.w, f.h; size = (w, h); im, p = blank(w, h); n = w * h
    for far, edge in sorted(skins, key=lambda s: not s[0]):
        skin = filled(size, edge, SKIN[1] if far else SKIN[2], SKIN[0]); q = skin.load(); wx, wy = edge[0]
        for y in range(h):
            for x in range(w):
                if q[x, y] in (SKIN[1], SKIN[2]):
                    r = math.hypot(x - wx, y - wy); vein = soft(x / 3 + y / 7, y / 6 - x / 9, 8 if far else 4)
                    if soft(x / 4, y / 4, 12) > .8 - r / 190: q[x, y] = NONE          # torn
                    elif vein > .66 and not far: q[x, y] = SEAM[2] if vein > .74 and beat > -.5 else SKIN[3]
                    elif vein < .3: q[x, y] = SKIN[0] if far else SKIN[1]
        im.alpha_composite(tidy(skin))
    tx, ty = at(80, 78)          # where the fire sits: its chest and its throat
    for y in range(h):
        for x in range(w):
            i = y * w + x; d = f.d[i]
            if d > 1: continue
            kind = f.id[i]
            if d > 0: p[x, y] = SCALE[0]; continue
            t = light(f, i)
            if kind == SPIKE: c = HORN[(0, 1, 2, 3, 4)[t]] if f.t[i] > 22 else HORN[1 if t < 3 else 2]
            elif kind == FAR: c = SCALE[(0, 1, 1, 2, 3)[t]]
            elif kind == ARM: c = SCALE[(0, 1, 2, 3, 4)[t]]
            else:
                sx, sy = x - round(at(0, 0)[0]), y - round(at(0, 0)[1]); _, gap, _ = scale_at(sx, sy)
                belly = max(clamp(1.3 - math.hypot((x - tx) / 30, (y - ty) / 36)), clamp(1.15 - abs((x - hinge[0]) - (y - hinge[1]) * -.7 + 6) / 13 - max(0, y - hinge[1] - 30) / 20)) if kind == NECK else clamp(.8 - math.hypot(x - hinge[0], y - hinge[1]) / 16)
                heat = belly * (.8 + .2 * beat) + (.2 * roar if live else 0) + (noise(sx // 4, sy // 4, 3) - .5) * .3 - (.6 - frame * .15 if frame < 4 else 0) + clamp((y - (h - 15)) / 12) * .8
                if gap < 1.05:
                    c = SEAM[5] if heat > .95 else SEAM[4] if heat > .78 else SEAM[3] if heat > .6 else SEAM[2] if heat > .42 else SEAM[1] if heat > .26 else SCALE[0]
                else:
                    c = SCALE[(0, 1, 2, 3, 5)[t]]
                    if gap > 3.3 and t in (1, 2): c = SCALE[t + 1]
                    if heat > .85 and gap < 2.3: c = SEAM[1]
            p[x, y] = c
    # the dark of its mouth, the fire in it, teeth
    c1, s1 = way(up); c2, s2 = way(low); tipu = (skull[0] + c1 * 30, skull[1] + s1 * 30 + 4); tipl = (hinge[0] + c2 * 24, hinge[1] + s2 * 24 - 1.5); jx, jy = hinge[0] + 1, hinge[1] - 1
    for y in range(h):
        for x in range(w):
            u, v = x + .5, y + .5; e1 = (tipu[0] - jx) * (v - jy) - (tipu[1] - jy) * (u - jx); e2 = (tipl[0] - tipu[0]) * (v - tipu[1]) - (tipl[1] - tipu[1]) * (u - tipu[0]); e3 = (jx - tipl[0]) * (v - tipl[1]) - (jy - tipl[1]) * (u - tipl[0])
            if e1 > 0 and e2 > 0 and e3 > 0 and (not p[x, y][3] or f.id[y * w + x] in (HEAD, JAW) and f.d[y * w + x] > -2.2):
                far = math.hypot(u - jx, v - jy); hot = roar * 1.2 - far / 21 + (soft(x / 3 - frame, y / 3, 5) - .5) * .5
                p[x, y] = SEAM[5] if hot > .62 else SEAM[4] if hot > .44 else SEAM[3] if hot > .26 else SEAM[2] if hot > .1 else SEAM[0] if hot > -.1 else SCALE[1]
    for j in range(5):
        u = .3 + j * .15; x, y = skull[0] + c1 * 30 * u + 4 * (1 - u), skull[1] + s1 * 30 * u + 5.2 - 1.6 * u + 1; long = 2 + (j % 2) + (roar > .3)
        for s in range(long if roar > .12 else 0): put(p, size, int(x), int(y) + s, HORN[4] if s < long - 1 else HORN[3], True)
        x, y = hinge[0] + c2 * 24 * u, hinge[1] + s2 * 24 * u - 3.4 + u
        for s in range(long - 1 if roar > .12 else 0): put(p, size, int(x), int(y) - s, HORN[4] if s else HORN[3], True)
    ex, ey = int(skull[0] + c1 * 9 + s1 * 4), int(skull[1] + s1 * 9 - c1 * 4)          # its eye glows under a heavy brow
    for i, j, c in ((0, 0, SEAM[5]), (1, 0, SEAM[5]), (-1, 0, SEAM[4]), (2, 0, SEAM[3]), (0, 1, SEAM[3]), (1, 1, SEAM[2]), (-1, 1, SCALE[0]), (2, 1, SCALE[0]), (3, 0, SCALE[0]), (-2, 0, SCALE[0])) + tuple((i, -1 - (i < 0), SCALE[0]) for i in range(-2, 4)) + tuple((i, -2 - (i < 0), SCALE[4]) for i in range(-2, 4)):
        put(p, size, ex + i, ey + j, c if frame > 1 or c in (SCALE[0], SCALE[4]) else SCALE[0], True)
    if with_fire and live and roar > .3:          # flames out of its jaws
        layer, q = blank(w, h); mx, my = (tipu[0] + tipl[0]) / 2 - 9, (tipu[1] + tipl[1]) / 2; a = (up + low) / 2 - .25; c, s = way(a); reach = 25 * roar
        for y in range(h):
            for x in range(int(mx) - 2, w):
                dx, dy = x + .5 - mx, y + .5 - my; along = dx * c + dy * s; across = -dx * s + dy * c
                if not 0 < along < reach: continue
                u = along / reach; v = 1 - abs(across) / (2.5 + 5.5 * math.sin(u * 2.6)) - u * .5 + (soft((x - frame * 4) / 3.5, (y + frame * 2) / 3, 9) - .5) * .9
                if v > .1: q[x, y] = SEAM[5] if v > .7 else SEAM[4] if v > .5 else SEAM[3] if v > .3 else SEAM[2]
        im.alpha_composite(outlined(tidy(layer), SEAM[1]))
    for j in range(8 if frame < 10 else 0):          # sparks that rise
        x = 14 + j * 12 + int(5 * noise(j, 3)); y = h - 8 - (frame * 7 + j * 13) % 42
        if 1 < x < w - 2 and 1 < y < h - 1 and not p[x, y][3] and (j + frame) % 2 == 0: glint(p, size, x, y, False, (SEAM[1], SEAM[3], SEAM[5]))
    return tidy(im)


@functools.lru_cache(None)
def dragon_blaze(frame):
    """A wall of dragonfire that rolls forwards, with torn tongues."""
    size = (48, 72); w, h = size; im, p = blank(w, h); amp = (.5, .8, 1, 1, 1, 1, 1, .84, .62, .4)[frame]; high = (30, 52, 66, 68, 68, 68, 68, 64, 56, 44)[frame]; heat = [0.0] * (w * h)
    for y in range(h):
        for x in range(w):
            v = (h - 1 - y) / high
            if v > 1: continue
            roll = 8 * math.sin(v * 2.6) * v - 2; u = (x + .5 - 21 - roll) / (20 * (1 - .32 * v) * (.8 + .2 * amp))
            tongue = soft(x / 3.4 + v * 2, (y + frame * 6) / 11, 4); lick = soft(x / 6.5, (y + frame * 9) / 7, 7)
            heat[y * w + x] = ((1 - u * u) * (1.0 - v ** 1.3) * amp + (tongue - .5) * (.7 + 1.5 * v) + (lick - .5) * .6 - (.5 if abs(u) > 1 else 0)) * (1 - v ** 8)
    for y in range(h):
        for x in range(w):
            t = heat[y * w + x]
            if t < .24: continue
            if y == h - 1 and noise(x // 2, 3) < .3: continue
            edge = any(not (0 <= x + i < w and 0 <= y + j < h) or heat[(y + j) * w + x + i] < .24 for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1)) if y + j < h)
            p[x, y] = SEAM[0] if edge else SEAM[5] if t > 1.02 else SEAM[4] if t > .8 else SEAM[3] if t > .58 else SEAM[2] if t > .4 else SEAM[1]
    im = tidy(im, 3); p = im.load()
    for j in range(5):
        x = 6 + j * 9 + int(4 * noise(j, frame)); y = h - high - 2 + int(9 * noise(j, 5)) + (j % 2) * 5
        if 1 < x < w - 2 and 1 < y < h - 2 and not p[x, y][3] and (j + frame) % 3 == 0: glint(p, size, x, y, True, (SEAM[1], SEAM[3], SEAM[5]))
    return im


@functools.lru_cache(None)
def furrows(size, radius, seed):
    """Three strokes of a claw, four bent furrows each. Also how far every point of the ground lies from the nearest one."""
    f = Field(*size); mx, my = size[0] / 2, size[1] / 2; near = Field(*size)
    for j in range(3):
        a = TAU * j / 3 + .5 + .3 * noise(j, seed); ox, oy = math.cos(a + 1.9) * radius * .3, math.sin(a + 1.9) * radius * .3
        for k in range(4):
            off = (k - 1.5); long = 1 - .16 * abs(off); pts = []
            for s in range(8):
                u = s / 7; far = radius * (.05 + .86 * long * u); b = a + .62 * (u - .4) ** 2 * 2 - .25 + off * .035
                x, y = ox + math.cos(b) * far - math.sin(a) * off * radius * (.12 + .07 * u), oy + math.sin(b) * far + math.cos(a) * off * radius * (.12 + .07 * u)
                pts.append((mx + x, my + y * FLAT))
            strand(f, pts, [.5, 2.2, 2.9, 2.3, 1.5, .4], 1, j * 4 + k + 1); strand(near, pts, [4, 8, 9, 8, 6, 3], 0, 1)
    return f, near


def blaze_web(frame, size=(200, 144), radius=98, seed=4):
    """Burnt ground with furrows torn by claws, molten rock glows in them."""
    grown, beat, fade = stage(frame, 4, 4); f, near = furrows(size, radius, seed); w, h = size; im, p = blank(w, h); clock = frame if beat is None else beat; reach = 100 * min(1, grown) ** .8 + 2
    for y in range(h):
        for x in range(w):
            i = y * w + x; d = f.d[i]
            if d <= 1 and f.t[i] <= reach:
                t = f.t[i]; k = f.id[i]; rr = f.r[i]; run = (t / 100 * 1.6 - clock / 4 + noise(k, seed)) % 1; hot = (1 if grown <= 1 and t > reach - 22 else .75 if run < .3 else .5) - fade * .3 + (soft(x / 3, y / 3, 6) - .5) * .3
                if d > 0: c = BURNT[0]
                elif d > -.8 or rr < 1.2: c = SEAM[1] if hot > .3 else SEAM[0]
                elif d > -1.7: c = SEAM[3] if hot > .62 else SEAM[2] if hot > .25 else SEAM[1]
                else: c = SEAM[5] if hot > .8 else SEAM[4] if hot > .5 else SEAM[3] if hot > .2 else SEAM[2]
                if fade == 2 and d <= 0: c = veil(SEAM[1] if c in SEAM[2:] else BURNT[1], 170)
                p[x, y] = c; continue
            nd = near.d[i]
            if nd > 1 or near.t[i] > reach: continue
            q = clamp(-nd / near.r[i] * 1.5 + .12); v = soft(x / 6 + seed, y / 4.5, seed + 1) * .7 + soft(x / 2.2, y / 2, 3) * .3
            if v > .3 + q * .55 - fade * .1: continue          # torn
            c = BURNT[1] if q > .6 and v < .36 else veil(BURNT[1], 170) if q > .28 else veil(BURNT[2], 110)
            if fade == 2: c = veil(c, 110) if c[3] > 110 else None
            if c: p[x, y] = c
    rng = random.Random(seed)
    for j in range(22 if fade < 2 else 0):          # embers
        x, y = rng.randrange(8, w - 8), rng.randrange(8, h - 8)
        if (j + clock) % 4 < 2 and f.d[y * w + x] <= 1 and f.t[y * w + x] <= reach: glint(p, size, x, y - 1 - (j + clock) % 4 * 2, (j + clock) % 4 == 0, (SEAM[1], SEAM[3], SEAM[5]))
    return tidy(im)


# Forest dragon --------------------------------------------------------------------------------------------------------------------
BODY, LEG, ANTLER, FERN = 1, 3, 4, 5
TINES = (((0, 0), (-5, -13), (-4, -27), (4, -39), (13, -47)), ((-5, -13), (-15, -19), (-19, -29)), ((-4, -27), (-13, -36), (-12, -46)), ((-4, -24), (7, -27), (14, -22)), ((4, -39), (1, -50), (5, -58)), ((-1, -8), (9, -13), (13, -9)))


def forest_pose(frame):
    w, h = 132, 88; live = 5 <= frame < 10; ph = TAU * (frame - 5) / 5 if live else 0; k = (.2, .42, .64, .85, 1)[frame] if frame < 5 else 1; grown = (0, 0, .3, .68, 1)[frame] if frame < 5 else 1
    breath = math.sin(ph) if live else 0; G = 85; fat = .5 + .5 * k
    def at(x, y): return (x, G - (G - y) * k)
    f = Field(w, h)
    strand(f, [at(30, 72), at(17, 79), at(7, 72), at(9, 61), at(17, 59), at(21, 64)], [5 * fat, 3.6 * fat, 2.6 * fat, 1.8, 1.2, .6], 1, BODY)          # its tail, rolled in
    strand(f, [at(24, 76), at(34, 66), at(50, 57 - breath), at(68, 56 - breath), at(83, 63), at(94, 70)], [5 * fat, 9 * fat, (13 + .7 * breath) * fat, (13 + .7 * breath) * fat, 10 * fat, 8.5 * fat], 2, BODY, 10)
    strand(f, [at(38, 70), at(40, 80), at(52, 84)], [8 * fat, 5 * fat, 2.8 * fat], 2.4, LEG); strand(f, [at(78, 70), at(84, 81), at(98, 84)], [6 * fat, 4.4 * fat, 2.6 * fat], 2.4, LEG)
    head = at(97, 68 - .6 * breath); strand(f, [head, (head[0] + 12, head[1] + 1.5 * k), (head[0] + 22, head[1] + 6 * k), (head[0] + 30, head[1] + 8.5 * k)], [10 * fat, 8.4 * fat, 5.6 * fat, 4.4 * fat], 3, HEAD)
    for j, (x, y, a, long) in enumerate(((33, 60, 232, 6), (43, 50, 248, 7), (56, 43, 262, 7), (69, 43, 276, 7), (81, 50, 292, 6))):          # knots of bark on its back
        c, s = way(math.radians(a)); x, y = at(x, y - breath * (1 < j < 4)); strand(f, [(x - c * 3, y - s * 3), (x + c * long * k, y + s * long * k)], [2.6 * fat, .5], 1.6, ANTLER)
    ends = []
    for far, (bx, by), sc in ((True, (103, 61), .84), (False, (96, 61), 1.0)):          # antlers of branches
        base = at(bx, by - .6 * breath)
        for j, tine in enumerate(TINES):
            pts = [(base[0] + x * sc * (1.25 if far else -1), base[1] + y * sc * (.3 + .7 * grown)) for x, y in tine]; share = grown if j == 0 else clamp(grown * 2 - .9)
            if share <= 0: continue
            pts = [(pts[0][0] + (x - pts[0][0]) * share, pts[0][1] + (y - pts[0][1]) * share) for x, y in pts]
            strand(f, pts, [2.4 * sc, 2.0 * sc, 1.5 * sc, 1.0, .5] if j == 0 else [1.5 * sc, 1.0, .5], .3 if far else 3.4, FAR if far else ANTLER); ends.append((pts[-1], far, j))
    return f, at, ends, (k, grown, breath, ph, live, head, fat)


def fern(p, size, x, y, long, lean, tones=MOSS):
    """A frond: a bent stem with leaflets on both sides that get shorter towards its end."""
    for s in range(int(long)):
        u = s / long; fx = x + lean * u * u * long * .5; fy = y - s; put(p, size, int(fx), int(fy), tones[0] if s < long * .5 else tones[2], True)
        if s % 2 == 0 and s > 0:
            n = max(1, round(4.2 * (1 - u * .8) * min(1, long / 9)))
            for i in range(1, n + 1):
                for side in (-1, 1): put(p, size, int(fx + side * i), int(fy - i * .6 + 1), tones[4] if side < 0 and i >= n - 1 else tones[3] if side < 0 or i < n else tones[1], True)
    put(p, size, int(x + lean * long * .5), int(y - long), tones[4], True)


@functools.lru_cache(None)
def forest_dragon(frame):
    """Bark, moss and ferns rise out of the ground and are a dragon that lies there, opens its eyes and breathes. It falls to leaves."""
    if frame < 10: return forest_figure(frame)
    whole = forest_figure(9); q = whole.load(); w, h = whole.size; im, p = blank(w, h); step = frame - 9; rng = random.Random(3)
    for y in range(h - 1, -1, -1):
        for x in range(w):
            if q[x, y][3] and soft(x / 7, y / 6, 11) > (.42, .6)[step - 1] and y + step * 3 < h: p[x, y + step * 3] = q[x, y]
    for j in range(150):          # every piece of it is a leaf now
        x, y = rng.randrange(w), rng.randrange(h - 6)
        if not q[x, y][3]: continue
        y += round(step * (3 + 9 * rng.random())); x += round(step * 5 * (rng.random() - .4))
        if 1 < x < w - 2 and 1 < y < h - 2: leaf(p, (w, h), x, y, j, AUTUMN if j % 3 == 0 else LEAF)
    mound(p, (w, h), 62, 54, 4, MOSS, 4)
    return tidy(im)


def forest_figure(frame):
    f, at, ends, (k, grown, breath, ph, live, head, fat) = forest_pose(frame); w, h = f.w, f.h; size = (w, h); im, p = blank(w, h); n = w * h
    for y in range(h):
        for x in range(w):
            i = y * w + x; d = f.d[i]
            if d > 1: continue
            kind = f.id[i]
            if d > 0: p[x, y] = BARK[0]; continue
            t = light(f, i); rr = f.r[i]
            if kind == FAR: c = BARK[(0, 1, 1, 2, 3)[t]]
            elif kind == ANTLER: c = BARK[(0, 2, 3, 4, 5)[t]]
            else:
                c = BARK[(0, 1, 2, 3, 4)[t]]; groove = soft(x / 2.3 + y / 9, y / 8 - x / 30, 3)
                if t == 2 and groove > .66: c = BARK[1]
                elif t == 3 and groove > .7: c = BARK[2]
                elif t == 1 and groove < .25: c = BARK[0]
                elif t == 2 and groove < .24: c = BARK[3]
                top = 0          # moss lies on what faces the sky
                for s in range(1, 8):
                    o = i - s * w
                    if o < 0 or f.d[o] > 0 or f.id[o] != kind and f.z[o] < f.z[i]: top = 8 - s; break
                m = top + (soft(x / 4, y / 3, 5) - .5) * 7 + (2.5 if kind == BODY else 0) - (2 if kind == HEAD and x > head[0] + 9 else 0)
                if m > 3.2 and rr > 2: c = MOSS[4] if top >= 7 else MOSS[3] if m > 6.4 else MOSS[2] if m > 4.4 else MOSS[1]
                elif kind != HEAD and soft(x / 5 + 9, y / 4, 7) > .76: c = MOSS[1] if t < 3 else MOSS[2]
            p[x, y] = c
    ex, ey = int(head[0] + 12), int(head[1] - 1)          # its eye, its brow, its nostril, its mouth
    if k > .8:
        open_ = 0 if frame < 5 else 1 if frame == 5 else 2
        rows = {0: ("LLLLLLL.", "..LLLLL."), 1: ("LLLLLLL.", ".LYYYYL.", "..LLLL.."), 2: ("LLLLLLL.", ".LWWLYL.", ".LYYLYL.", "..LLLL..")}[open_]
        for j, row in enumerate(rows):
            for i, ch in enumerate(row):
                if ch != ".": put(p, size, ex - 2 + i, ey - 2 + j, {"L": BARK[0], "Y": AUTUMN[1], "W": AUTUMN[0]}[ch], True)
        mouth = smooth([(head[0] + 13, head[1] + 9.5), (head[0] + 22, head[1] + 10.5), (head[0] + 33, head[1] + 9.5)], 8)
        for x, y in mouth:
            if f.id[int(y) * w + int(x)] == HEAD and f.d[int(y) * w + int(x)] < 0: p[int(x), int(y)] = BARK[0]
        put(p, size, int(head[0] + 31), int(head[1] + 5), BARK[0], True); put(p, size, int(head[0] + 30), int(head[1] + 5), BARK[0], True)
        for (x, y) in ((97, 85), (100, 85), (51, 85), (54, 85)): put(p, size, x, y, HORN[4], True); put(p, size, x, y + 1, HORN[2], True)
    for j, (x, y, long, lean) in enumerate(((30, 62, 9, -.5), (38, 53, 12, -.35), (49, 45, 14, -.2), (62, 43, 15, .12), (74, 46, 12, .3), (86, 55, 9, .45), (18, 60, 7, -.3))):          # ferns on its back
        fx, fy = at(x, y - breath * (1 < j < 5)); fern(p, size, int(fx), int(fy) + 1, max(3, long * k), lean + (.14 * math.sin(ph + j * 1.7) if live else 0))
    for (x, y), far, j in ends:          # leaves at the ends of its antlers
        if grown < .6: continue
        o = round(math.sin(ph + j * 2.1 + far)) if live else 0; tones = AUTUMN if (j + far) % 4 == 1 else LEAF
        for n, (i, k_) in enumerate(((0, -1), (-3, 1), (3, 0), (-1, -4), (2, 3), (-4, -2), (4, -3))[:7 if j != 5 else 4]): leaf(p, size, x + i + (o if n % 2 else 0), y + k_, j + n * 2 + far * 3, LEAF if n % 3 else tones, n < 3)
    for j, (x, y) in enumerate(((60, 20), (92, 34), (124, 30), (78, 26)) if live else ()):          # a leaf comes down now and then
        fy = y + (frame - 5 + j * 2) % 5 * 5; fx = x + round(2 * math.sin(frame + j))
        if not p[fx, fy][3]: leaf(p, size, fx, fy, j + frame, AUTUMN if j % 2 else LEAF)
    mound(p, size, 62, 30 + 26 * k, 4.5, MOSS, 4)
    for j, x in enumerate((8, 22, 46, 70, 112, 122)): fern(p, size, x, h - 3, 4 + (j * 3) % 4 + 2 * k, (-.4, .3, -.2, .4, .3, -.3)[j])
    return tidy(im)


@functools.lru_cache(None)
def root_claw(frame):
    """A claw of roots comes out of the ground, grabs and sinks again."""
    size = (48, 56); w, h = size; im, p = blank(w, h); up = (.3, .62, .9, 1, 1, 1, 1, .8, .5, .2)[frame]; shut = (.5, .4, .15, 0, .75, 1, 1, .95, .9, .9)[frame]; sink = (0, 0, 0, 0, 0, 0, 0, 9, 22, 36)[frame]; f = Field(w, h)
    palm = (23, 57 - 25 * up + sink)
    strand(f, [(25, 60 + sink), (22, 50 + sink * .5 + (1 - up) * 6), palm], [6.5, 5.2, 5.6], 2, 1, 10)          # the arm, one thick root
    for j, (a0, long, z) in enumerate(((-158, 15, 1), (-118, 19, 3), (-76, 20, 2.5), (-34, 17, 1.5), (8, 11, 3.2))):
        a = math.radians(a0 + (a0 + 90) * -.18 * shut); turn = math.radians((1 if a0 < -90 else -1) * (-12 + 88 * shut)) * (1 if j < 4 else -1.2); pts = [palm]; x, y = palm; long *= .5 + .5 * up
        for s_ in range(3): c, s2 = way(a + turn * s_ * .62); x, y = x + c * long * (.42, .34, .3)[s_], y + s2 * long * (.42, .34, .3)[s_]; pts.append((x, y))
        strand(f, pts, [3.4, 3.0, 2.0, .45], z, j + 2, 10)
    for j, (x, y, a0) in enumerate(((20, 49, 200), (26, 46, -20), (21, 55, 170))):          # small roots
        c, s2 = way(math.radians(a0)); y += sink + (1 - up) * 8; strand(f, [(x, y), (x + c * 5, y + s2 * 5 - 2), (x + c * 8, y + s2 * 8 - 6)], [1.3, .9, .4], 1.2, 1)
    for y in range(h):
        for x in range(w):
            i = y * w + x; d = f.d[i]
            if d > 1: continue
            if d > 0: p[x, y] = ROOT[0]; continue
            t = light(f, i); c = ROOT[t]; rr = f.r[i]
            if rr > 1.8 and soft(x / 1.8 + y / 6, y / 7, 3) > .68 and t in (2, 3): c = ROOT[t - 1]          # grooves in the bark
            if rr > 1.6 and soft(x / 4, y / 4, 6) > .62 and t >= 2: c = MOSS[4] if t == 4 else MOSS[3] if t == 3 else MOSS[2]
            if f.id[i] > 1 and f.t[i] > 82: c = ROOT[4] if t >= 2 else ROOT[3]          # pale points
            p[x, y] = c
    g = min(1, .5 + frame * .3) if frame < 7 else (1, .8, .6)[frame - 7]
    mound(p, size, 24, 21 * g, 4.5 * g, BARK, 5)
    for j in range(6 if frame < 3 or frame == 4 else 0):          # earth it throws up
        a = math.radians(-165 + j * 30); far = 8 + frame * 4; x, y = int(24 + math.cos(a) * far * 1.5), int(50 + math.sin(a) * far * .7)
        put(p, size, x, y, BARK[3], True); put(p, size, x + 1, y, BARK[2], True); put(p, size, x, y + 1, BARK[1], True)
    for j, (x, y) in enumerate(((6, 50), (41, 51), (24, 52)) if 2 < frame < 8 else ()): leaf(p, size, x, y - (frame * 3 + j * 4) % 9, j + frame, LEAF, False)
    return tidy(im)


@functools.lru_cache(None)
def moss_plan(size, radius, seed):
    """Where ferns and mushrooms stand: on the bands of moss."""
    rng = random.Random(seed); spots = []; tries = 0
    while len(spots) < 30 and tries < 4000:
        tries += 1; a = TAU * rng.random(); far = radius * math.sqrt(rng.uniform(.01, .8)); x, y = math.cos(a) * far, math.sin(a) * far
        if moss_at(x, y, radius, seed, 1)[0] > .1 and all(math.hypot(x - u, y - v) > 17 for u, v, _ in spots): spots.append((x, y, far / radius))
    return spots


def moss_at(dx, dy, radius, seed, g):
    """How deep a point of the ground lies in a band of moss (below 0: outside), and how far out it lies."""
    r = math.hypot(dx, dy); a = math.atan2(dy, dx); edge = edge_of(a, radius, seed, 6) * g
    if r > edge: return -1, 0
    q = 1 - r / edge; v = dy * .8 + 24 * math.sin(dx / 34 + seed) + 34 * soft(dx / 46 + 20, dy / 46 + 20, seed) + dx * .22; band = abs((v / 25) % 1 - .5) * 2          # 0 in the middle of a band, 1 between two
    return min(.74, q * 2.4) * (.7 + .5 * soft(dx / 11 + 50, dy / 11 + 50, seed + 1)) - band - max(0, soft(dx / 7 + 9, dy / 7, seed + 2) - .7) * 3, q


def moss_web(frame, size=(200, 144), radius=99, seed=2):
    """Moss that grows in flowing bands, with ferns and mushrooms on it."""
    grown, beat, fade = stage(frame, 4, 4); w, h = size; mx, my = w / 2, h / 2; im, p = blank(w, h); g = min(1, grown) ** .75; clock = frame if beat is None else beat; deep = [-1.0] * (w * h)
    for y in range(h):
        for x in range(w): deep[y * w + x] = moss_at(x + .5 - mx, (y + .5 - my) / FLAT, radius, seed, g)[0] - fade * .17
    for y in range(1, h - 1):
        for x in range(1, w - 1):
            v = deep[y * w + x]
            if v <= 0: continue
            tuft = soft(x / 2.6, y / 2.2, 5); shade = deep[(y + 1) * w + x] <= 0 or deep[y * w + x + 1] <= 0; lit = deep[(y - 1) * w + x] <= 0 or deep[y * w + x - 1] <= 0
            c = MOSS[0] if shade else MOSS[4] if lit and tuft > .3 else MOSS[3] if v > .2 and tuft > .56 or lit else MOSS[1] if tuft < .3 and v > .12 else MOSS[2]
            if grown <= 1 and v < .07 and c != MOSS[0]: c = MOSS[4]
            if fade == 2: c = veil(c, 170)
            p[x, y] = c
    for j, (sx, sy, far) in enumerate(moss_plan(size, radius, seed)):
        if far > g * .86 or fade == 2 and j % 2: continue
        x, y = int(mx + sx), int(my + sy * FLAT)
        if j % 3 == 2:          # a mushroom
            big = 1 + (j % 2)
            for i in range(-1 - big, 2 + big):
                for k in range(-big - 1, 1):
                    e = (i / (1.6 + big)) ** 2 + ((k + .2) / (1.3 + big)) ** 2
                    if e <= 1: put(p, size, x + i, y - 3 + k, CAP[0] if e > .62 else CAP[3] if (i + k * 2 + j) % 4 == 0 and e < .4 else CAP[2] if i < 0 else CAP[1], True)
            for k in range(3): put(p, size, x, y - 2 + k, CAP[3], True); put(p, size, x + 1, y - 2 + k, HORN[2], True)
        else: fern(p, size, x, y, (9 + j % 4 * 2) * min(1, .5 + g * .5) * (1 if fade < 2 else .7), (-.5, .4, -.3, .5)[j % 4] + (.18 * math.sin(TAU * clock / 4 + j) if beat is not None else 0))
    rng = random.Random(seed + 1)
    for j in range(14 if fade < 2 else 0):          # spores of light
        x, y = int(mx + rng.uniform(-.7, .7) * radius * g), int(my + rng.uniform(-.6, .6) * radius * g * FLAT) - (j + clock) % 4 * 2
        if (j + clock) % 4 < 2 and deep[(y + (j + clock) % 4 * 2) * w + x] > 0: glint(p, size, x, y, (j + clock) % 4 == 0, (MOSS[2], MOSS[4], (255, 255, 220, 255)))
    return tidy(im)


def pictures():
    return {
        "ice_dragon": ([ice_dragon(i) for i in range(12)], 1, 10, False, False), "ice_breath": ([ice_breath(i) for i in range(9)], 1, 13, False, False), "ice_scale_web": ([ice_scale_web(i) for i in range(10)], 1, 11, False, False),
        "dragon_bolt": ([dragon_bolt(i) for i in range(8)], 1, 16, False, False), "dragon_cloud": ([dragon_cloud(i) for i in range(10)], 1, 9, False, False), "bolt_scorch": ([bolt_scorch(i) for i in range(9)], 1, 11, False, False),
        "fire_dragon": ([fire_dragon(i) for i in range(12)], 1, 10, False, False), "dragon_blaze": ([dragon_blaze(i) for i in range(10)], 1, 13, False, False), "blaze_web": ([blaze_web(i) for i in range(10)], 1, 11, False, False),
        "forest_dragon": ([forest_dragon(i) for i in range(12)], 1, 9, False, False), "root_claw": ([root_claw(i) for i in range(10)], 1, 12, False, False), "moss_web": ([moss_web(i) for i in range(10)], 1, 10, False, False),
    }


def icons():
    return {"DRAGON+ICE": ice_dragon(8).crop((54, 0, 102, 46)), "DRAGON+ELECTRIC": dragon_bolt(2).crop((6, 62, 54, 110)), "DRAGON+FIRE": fire_dragon(6).crop((64, 4, 112, 52)).crop((0, 0, 48, 48)), "DRAGON+GRASS": forest_dragon(7).crop((84, 40, 132, 88))}
