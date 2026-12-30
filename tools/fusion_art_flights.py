"""More pictures of fused attacks for fusion_art.py: the sky dragon, the ghost owl, the poison cloud and the steel falcon.

All of them are drawn by this file, nothing comes from the games. The sky dragon is a long white body that winds in waves behind small
clouds, the owl a soft field of feathers that ends in mist, the poison cloud a few large balls lit green from below, the falcon a
bundle of bevelled blades. The grounds are the shadow of clouds, moonlight with the shadows of branches, eaten earth and feathers of
steel stuck in the ground."""
import functools, math, pathlib, random, sys
from PIL import Image, ImageDraw, ImageOps

sys.dont_write_bytecode = True
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from fusion_art import lerp, noise, outlined, ramp, smooth
from fusion_art_tree import Field, Wood, colonise, put, relaxed, tidy
from fusion_art_spirits import soft, veil
from fusion_art_glow import clamp
from fusion_art_shade import stage
from fusion_art_dragons import blank, glint, light, strand

TAU = math.tau
NONE = (0, 0, 0, 0)
WHITE = (255, 255, 255, 255)
FLAT = .72           # the ground is seen from above at an angle: this much as high as wide
# From the line around it to the light.
SKY = ramp("16306c 3470c4 64b0ec a4d8fc dcf2ff ffffff")
GOLD = ramp("6c3408 c07814 f0b428 ffe064 fff8c8")
PUFF = ramp("4c74c0 8cb0e4 bcd8f8 e4f2ff ffffff")
GALE = ramp("102c74 1c84b4 40d8d0 a8fff0 ffffff")
OWL = ramp("241c5c 56649c 8a9ed0 bccef0 e6f0ff ffffff")
EYE = ((255, 228, 130, 255), (255, 250, 214, 255))
MOON = ((66, 78, 168, 170), (112, 134, 216, 150), (168, 188, 244, 150), (220, 232, 255, 150))          # moonlight from its rim to its middle
BOUGH = ((34, 28, 92, 170), (22, 16, 60, 255))
FUME = ramp("220c40 4c2484 7c44b8 a874dc d4acf8")
ACID = ramp("123c14 2c8420 78d028 c8fc58 f4ffc4")
PIT = ((34, 20, 40, 255), (20, 12, 26, 255))
STEEL = ramp("121a34 3c4c74 7688ac b4c4dc e4ecf8 ffffff")
ORANGE = ramp("7c1c08 e0560c ffa424 ffe890")


@functools.lru_cache(None)
def haze(w, h, cx, cy, seed, period=0):
    """Soft noise between 0 and 1 for every pixel, cells of cx by cy pixels. `period`: it repeats after that many cells to the right
    and is then that wide."""
    gw = (period or -(-w // cx)) + 4; gh = -(-h // cy) + 4; small = Image.new("L", (gw, gh))
    small.putdata([int(noise((i % gw) % (period or 1 << 30), i // gw, seed) * 255) for i in range(gw * gh)])
    big = small.resize((gw * cx, gh * cy), Image.BICUBIC).crop((cx * 2, cy * 2, cx * 2 + (period * cx if period else w), cy * 2 + h))
    return [v / 255 for v in ImageOps.autocontrast(big, cutoff=1).getdata()]


def inked(f, tone, line, im=None):
    """Turns a field of strands into pixels. tone(x, y, i, light) gives the colour inside, line(kind) the one around it."""
    w, h = f.w, f.h
    if im is None: im = Image.new("RGBA", (w, h))
    p = im.load(); d = f.d
    for y in range(h):
        for x in range(w):
            i = y * w + x
            if d[i] > 1: continue
            c = line(f.id[i]) if d[i] > 0 else tone(x, y, i, light(f, i))
            if c: p[x, y] = c
    return im


def torn(im, keep, seed, cell=5, alpha=255):
    """Leaves only shreds of a picture."""
    w, h = im.size; p = im.load()
    for y in range(h):
        for x in range(w):
            c = p[x, y]
            if not c[3]: continue
            if soft(x / cell + seed, y / cell * 1.4, seed) > keep: p[x, y] = NONE
            elif alpha < c[3]: p[x, y] = veil(c, alpha)
    return im


# Small clouds ---------------------------------------------------------------------------------------------------------------------
def puff(im, cx, cy, lobes, k=1.0, seed=0, alpha=255, tones=PUFF):
    """A small cloud of a few large balls, flat and ragged below, with a blue edge so that it shows on snow."""
    w, h = im.size; p = im.load(); balls = [(cx + dx * k, cy + dy * k, r * k) for dx, dy, r in lobes]
    x0 = int(min(b[0] - b[2] for b in balls)) - 1; x1 = int(max(b[0] + b[2] for b in balls)) + 2; y0 = int(min(b[1] - b[2] for b in balls)) - 1; y1 = int(max(b[1] + b[2] for b in balls)) + 2
    def high(x, y):
        best = (-9, 0, 0)
        for bx, by, r in balls:
            dx, dy = x + .5 - bx, y + .5 - by; v = 1 - math.hypot(dx, dy) / r
            if v > best[0]: best = (v, dx / r, dy / r)
        return best
    for y in range(max(0, y0), min(h, y1)):
        for x in range(max(0, x0), min(w, x1)):
            v, nx, ny = high(x, y); floor = cy + (2.2 + 1.6 * soft(x / 4 + seed, seed)) * k
            if v < 0 or y > floor: continue
            edge = y + 1 > floor or any(high(x + i, y + j)[0] < 0 for i, j in ((1, 0), (-1, 0), (0, -1)))
            lit = -nx * .25 - ny * .9 + v * .25
            c = tones[0] if edge else tones[4] if lit > .5 else tones[3] if lit > .12 else tones[2] if lit > -.3 or y < floor - 3 * k else tones[1]
            p[x, y] = veil(c, alpha) if alpha < 255 else c
    return im


CLOUDS = {"a": ((-9, 0, 6), (-1, -4, 8), (8, -1, 6.5), (14, 1, 4)), "b": ((-7, 0, 5), (0, -3, 6.5), (7, 0, 5)), "c": ((-12, 0, 6), (-4, -5, 8.5), (6, -6, 9), (14, -1, 7), (21, 1, 4.5)),
          "d": ((-5, 0, 4), (1, -2, 5), (6, 0, 3.5))}


# Sky dragon -----------------------------------------------------------------------------------------------------------------------
GIRTH = (4.4, 5.8, 6.3, 6.0, 5.8, 5.4, 4.7, 3.8, 2.8, 1.8, 1.1)
CREST, MANE, HORN, WHISKER, CLAW, TUFT, HEAD, JAW, LEG, FAR_LEG = range(1, 11)
GILT = (CREST, MANE, HORN, WHISKER, CLAW, TUFT)


def girth(s): q = clamp(s) * (len(GIRTH) - 1); k = min(int(q), len(GIRTH) - 2); return lerp(GIRTH[k], GIRTH[k + 1], q - k)


def dragon_spine(frame, count=260):
    """Where the body runs: (x, y, thickness, how far from the head) from the head to the tail. The waves run backwards along it."""
    ph = TAU * ((frame - 4) % 6) / 6; shift = (96, 62, 32, 10)[frame] if frame < 4 else 0; out = []
    for j in range(count + 1):
        s = j / count; amp = 4.5 + 10.5 * math.sin(math.pi * clamp(s * .93 + .07) ** .8)
        out.append((147 - 122 * s - shift + 5.5 * math.sin(TAU * 1.62 * s - ph + 1.3) * min(1, s * 4), 45 + amp * math.sin(TAU * 1.62 * s - ph), girth(s), s))
    return out


@functools.lru_cache(None)
def sky_dragon(frame):
    """A long eastern dragon seen from the side, white with a sky blue belly and a mane of gold. It slides out of a cloud, winds through
    the air in waves and goes back into cloud."""
    w, h = 176, 88; size = (w, h); n = w * h; line = dragon_spine(frame); ph = TAU * ((frame - 4) % 6) / 6
    def at(s): return line[round(clamp(s) * (len(line) - 1))]
    def way(s): a, b = at(s + .012), at(s - .012); l = math.hypot(b[0] - a[0], b[1] - a[1]) or 1; return (b[0] - a[0]) / l, (b[1] - a[1]) / l          # towards the head
    # the body: for every pixel how far it is from the middle line, and on which side
    bd = [9.0] * n; bs = [0.0] * n; bv = [0.0] * n
    for x, y, r, s in line:
        tx, ty = way(s); nx, ny = -ty, tx
        for py in range(max(0, int(y - r - 1)), min(h, int(y + r + 2))):
            for px in range(max(0, int(x - r - 1)), min(w, int(x + r + 2))):
                dx, dy = px + .5 - x, py + .5 - y; v = math.hypot(dx, dy) - r; i = py * w + px
                if v < bd[i] and v <= 1: bd[i] = v; bs[i] = s; bv[i] = (dx * nx + dy * ny) / r
    back, front = Field(w, h), Field(w, h)
    for j in range(27):          # the crest along its back
        s = .05 + j * .034; x, y, r, _ = at(s); tx, ty = way(s); nx, ny = -ty, tx; long = (2.6 + 1.6 * (j % 2)) * min(1, .5 + r / 5)
        strand(back, [(x - nx * r * .5, y - ny * r * .5), (x - nx * (r + long * .6) - tx * 1.5, y - ny * (r + long * .6) - ty * 1.5), (x - nx * (r + long) - tx * 4, y - ny * (r + long) - ty * 4)], [1.5, 1.1, .4], 1, CREST + 16 * j)
    def leg(f, s, kind, swing, z):
        x, y, r, _ = at(s); x0, y0 = x + .5, y + r * .5; knee = (x0 - 3.2 + swing, y0 + 4.8); foot = (x0 + 1.6 + swing * 1.8, y0 + 8.6)
        strand(f, [(x0, y0), knee, foot], [2.5, 1.9, 1.3], z, kind)
        for k, (i, j_) in enumerate(((3.8, .8), (3.0, 3.0), (.6, 4.0))): strand(f, [foot, (foot[0] + i * .6, foot[1] + j_ * .5 - .6), (foot[0] + i, foot[1] + j_)], [1.0, .8, .35], z + .2, CLAW + 16 * (k + (4 if kind == LEG else 0) + (8 if s > .4 else 0)))
    leg(back, .25, FAR_LEG, -1.2 * math.sin(ph), 2); leg(back, .63, FAR_LEG, 1.2 * math.sin(ph + 1), 2)
    leg(front, .2, LEG, 1.4 * math.sin(ph), 2); leg(front, .58, LEG, -1.4 * math.sin(ph + 1), 2)
    xt, yt, _, _ = at(1.0); tx, ty = way(.99)          # the tuft of its tail
    for k in (-1, 0, 1):
        wave = 2.2 * math.sin(ph + k * 1.3 + 2)
        strand(back, [(xt + tx * 2, yt + ty * 2), (xt - tx * 5 + ty * k * 2.5, yt - ty * 5 - tx * k * 2.5 + wave * .4), (xt - tx * 11 + ty * k * 5, yt - ty * 11 - tx * k * 5 + wave)], [1.4, 1.7, .4], 3, TUFT + 16 * (k + 1))
    hx, hy, _, _ = at(0); tx, ty = way(.02); a = max(-.5, min(.5, math.atan2(ty, tx))) * .8 - .06; ca, sa = math.cos(a), math.sin(a)
    def H(u, v): u *= 1.32; v *= 1.32; return (hx + u * ca - v * sa, hy + u * sa + v * ca)
    gape = .5 + .7 * (frame % 3 == 1); wag = math.sin(ph * 2 + .5)
    strand(back, [H(1, -3.4), H(-3.5, -8.5), H(-10, -11.5)], [1.8, 1.3, .5], 4, HORN)          # the horn of the far side
    strand(front, [H(1.5, 3.4), H(7.5, 4.8 + gape), H(12.5, 4.2 + gape)], [2.7, 2.0, 1.1], 4, JAW)
    strand(front, [H(3, 5.6), H(1, 9), H(-3.5, 10.5 + wag)], [1.5, 1.2, .4], 4.5, WHISKER + 16)          # its beard
    strand(front, [H(-3.5, 0), H(3, -.9), H(9, -.4), H(13.5, .2)], [5.4, 5.8, 4.3, 3.2], 5, HEAD)
    front.stamp(*H(13.6, -.9), 3.0, 100, 5, HEAD)
    for j in range(7):          # the mane streams back along its neck
        v0 = -4.4 + j * 1.45; long = 7.5 + 2.5 * noise(j, 3) + (2.5 if j in (1, 2) else 0); wave = 2.4 * math.sin(ph + j * 1.1); lift = -2.5 + abs(j - 3) * .4
        strand(front, [H(-3.5, v0), H(-3.5 - long * .5, v0 * 1.3 + lift + wave * .4), H(-3.5 - long, v0 * 1.6 + lift * 1.6 + wave)], [1.9, 1.8, .4], 6 + j * .05, MANE + 16 * j)
    strand(front, [H(-.5, -3.6), H(-6, -8), H(-13.5, -9.5)], [1.9, 1.4, .5], 7, HORN + 16); strand(front, [H(-6, -8), H(-7.5, -12.5)], [1.2, .5], 7, HORN + 32)
    strand(front, [H(13, 1.4), H(16.5, 4.5), H(17.5, 9 + wag * 1.5), H(14.5, 12.5 + wag * 2)], [.75, .6, .5, .4], 8, WHISKER + 32)
    strand(front, [H(13, .2), H(16.5, -2.5), H(17.5, -7.5 - wag * 1.5), H(15, -11 - wag * 2)], [.75, .6, .5, .4], 8, WHISKER + 48)
    def line_of(kind): k = kind % 16; return GOLD[0] if k in GILT else SKY[0]
    for i in range(n):          # its near legs grow out of its flank without a line
        if front.id[i] % 16 == LEG and front.d[i] > 0 and bd[i] < -.5: front.d[i] = 9.0
    def tone(x, y, i, t, f):
        k = f.id[i] % 16
        if k in GILT: return GOLD[(1, 1, 2, 3, 4)[t]] if k != CLAW else GOLD[(2, 2, 3, 4, 4)[t]]
        if k == HEAD: return (SKY[3], SKY[4], SKY[4], WHITE, WHITE)[t]
        if k == JAW: return SKY[(2, 2, 3, 4, 4)[t]]
        if k == LEG: return SKY[(2, 2, 3, 4, 5)[t]]
        return SKY[(1, 1, 2, 2, 3)[t]]
    im = inked(back, lambda x, y, i, t: tone(x, y, i, t, back), line_of); p = im.load()
    for y in range(h):          # the body: white back, pale flank with scales, blue plates on its belly
        for x in range(w):
            i = y * w + x; d = bd[i]
            if d > 1: continue
            if d > 0: p[x, y] = SKY[0]; continue
            v = bv[i]; run = bs[i] * 205; r = girth(bs[i])
            if v > .42 and r > 1.8: c = SKY[1] if int(run / 3.4) % 2 == 0 and v < .8 and int(run / 3.4 + .75) != int(run / 3.4) else SKY[2] if v > .72 else SKY[3 if int(run / 3.4) % 2 else 2]
            elif v < -.5: c = WHITE
            elif r > 3 and .12 < v <= .42 and int(run / 3.4) % 2 == 0: c = SKY[3]
            else: c = SKY[4] if v > -.1 else WHITE
            p[x, y] = c
    inked(front, lambda x, y, i, t: tone(x, y, i, t, front), line_of, im)
    ex, ey = H(6.4, -1.6); ex, ey = round(ex), round(ey)          # its eye under a golden brow
    for i in (-1, 0, 1, 2): put(p, size, ex + i, ey - 1 - (i < 0), GOLD[1], True)
    put(p, size, ex, ey, SKY[0], True); put(p, size, ex + 1, ey, GOLD[3], True); put(p, size, ex + 2, ey, SKY[0], True); put(p, size, ex, ey + 1, SKY[2], True); put(p, size, ex + 1, ey + 1, SKY[2], True)
    nx_, ny_ = H(14.6, -1.2); put(p, size, round(nx_), round(ny_), SKY[1], True)
    if frame < 4:          # it has not come out of the cloud yet
        edge = 30
        for y in range(h):
            for x in range(min(w, edge + 6)):
                if p[x, y][3] and x < edge + 5 * soft(y / 6, frame, 3): p[x, y] = NONE
    if frame >= 10: torn(im, (.6, .4)[frame - 10], 9, 9, (255, 170)[frame - 10])
    bob = [round(math.sin(ph + k * 1.7)) for k in range(5)]; grow = (1.75, 1.55, 1.3, 1.1)[frame] if frame < 4 else (1.2, .9)[frame - 10] if frame >= 10 else 1
    out, _ = blank(w, h)
    if frame < 10: puff(out, 126, 71 + bob[0], CLOUDS["b"], 1, 2); puff(out, 44, 20 - bob[1], CLOUDS["d"], 1.1, 5)          # clouds behind it
    out.alpha_composite(im)
    alpha = 255 if frame < 10 else (255, 170)[frame - 10]
    puff(out, 20 + (4 if frame < 4 else 0), 52 + (0 if frame < 4 else bob[2]), CLOUDS["c"], grow * (1 if frame < 4 else .78), 1, alpha)          # the cloud it comes out of
    if frame >= 2: puff(out, 82, 60 + bob[3], CLOUDS["a"], 1.0 * (grow if frame >= 10 else 1), 3, alpha)
    if frame >= 3: puff(out, 121, 33 - bob[4], CLOUDS["b"], .85 * (grow if frame >= 10 else 1), 4, alpha)
    if frame >= 10: puff(out, 146, 50, CLOUDS["a"], (1.0, .8)[frame - 10], 6, alpha); puff(out, 52, 40, CLOUDS["b"], (1.0, .8)[frame - 10], 7, alpha)
    return tidy(tidy(out, 3), 3) if frame >= 10 else tidy(out)


# Cuts of wind ---------------------------------------------------------------------------------------------------------------------
CUTS = (([(41, 3), (25, 10), (13, 25), (8, 43)], 2.0, 0), ([(52, 6), (35, 14), (23, 30), (19, 52)], 2.5, .06), ([(60, 13), (46, 20), (36, 34), (33, 50)], 1.9, .14))


@functools.lru_cache(None)
def gale_claw(frame):
    """Three curved cuts of wind, thin, white and turquoise with a dark blue edge."""
    w, h = 64, 56; f = Field(w, h); head = (.4, .8, 1, 1, 1, 1)[frame]; tail = (0, 0, .05, .3, .55, .78)[frame]
    for k, (points, wide, late) in enumerate(CUTS):
        line = smooth(points, 12); n = len(line) - 1; a, b = round(clamp(tail + late * .6) * n), round(clamp(head - late * (1 - frame / 5)) * n)
        if b - a < 3: continue
        last = None; thin = (1, 1, 1, .8, .62, .45)[frame]
        for i in range(a, b + 1):
            u = (i - a) / (b - a); r = max(.3, wide * thin * math.sin(math.pi * u ** .62) ** .8)
            if last: f.line(last[0], line[i], last[1], r, last[2], u * 100, k, k, fine=.4)
            last = (line[i], r, u * 100)
    im, p = blank(w, h)
    for y in range(h):
        for x in range(w):
            i = y * w + x; d = f.d[i]
            if d > 1: continue
            if frame >= 4 and soft(x / 3.5 + frame, y / 3.5, 5) > (.62, .45)[frame - 4]: continue
            lit = f.d[max(0, i - w - 1)] > 0
            c = GALE[0] if d > 0 else (GALE[4] if d < -.9 or lit else GALE[3]) if frame < 3 else GALE[3] if d < -.8 or lit else GALE[2] if frame < 5 else GALE[1]
            if d > 0 and frame >= 3: c = GALE[1] if frame >= 4 else GALE[0]
            p[x, y] = veil(c, 170) if frame == 5 else c
    return tidy(im)


@functools.lru_cache(None)
def cloud_shade_web(frame, size=(208, 150)):
    """The shadow of clouds on the ground: a few large soft forms with holes. Torn white swathes of mist drift over it to the right."""
    grown, beat, fade = stage(frame, 4, 4); w, h = size; mx, my = w / 2, h / 2; rx, ry = w / 2 - 3, h / 2 - 3
    big = haze(w + 8, h, 30, 22, 11); small = haze(w, h, 9, 7, 12); wide = 40; mist = haze(wide, h, 8, 4, 13, 5); fine = haze(w, h, 4, 3, 14)
    reach = min(1.0, grown * .97) if grown <= 1 else 1.0; sway = (0, 2, 3, 1)[beat] if beat is not None else 0; scroll = (beat or 0) * 10 + (frame * 10 if beat is None else 0)
    swathes = ((-74, 70, -40, 12, 40, .9, 8, .22), (-92, 36, 2, 10, 52, 2.2, 10, -.16), (-24, 94, 14, -11, 44, .3, 9, .2), (-80, 20, 52, 8, 36, 4.0, 7, -.24), (6, 88, -58, 7, 30, 1.4, 6, .1))          # from, to, row, bend, wave, where it begins, half as wide
    im, p = blank(w, h); white = bytearray(w * h)
    for y in range(h):
        for x in range(w):
            dx, dy = x + .5 - mx, y + .5 - my; e = math.hypot(dx / rx, dy / ry); i = y * w + x
            if e > 1: continue
            v = big[y * (w + 8) + x + 4 - sway] * .78 + small[i] * .22; rim = e + (.5 - v) * .5 + (.12 if fade else 0) * fade
            if rim < reach * .96:
                s = v - .36 - max(0, e - .62) * .7 - fade * .07
                if s > 0: p[x, y] = (22, 36, 84, 150) if s > .14 and fade < 2 else (30, 48, 104, 110)
            if rim > reach: continue
            for x0, x1, row, bend, wave, start, half, slope in swathes:
                if not x0 < dx < x1: continue
                u = (dx - x0) / (x1 - x0); mid = row * FLAT + bend * math.sin(dx / wave + start) + slope * dx; q = abs(dy - mid) / (half * FLAT * math.sin(math.pi * u) ** .6 + .01)
                if q >= 1: continue
                t = mist[y * wide + (x - scroll + int(row) * 7) % wide] * .7 + fine[i] * .3
                if t > .3 + q * q * .46 + fade * .13: white[i] = 2 if t > .5 + q * .45 else 1
    for y in range(1, h - 1):
        for x in range(1, w - 1):
            i = y * w + x
            if white[i]:
                c = PUFF[4] if white[i] == 2 else veil(PUFF[3], 170)
                p[x, y] = veil(c, 170) if fade == 2 else c
            elif white[i + 1] or white[i - 1] or white[i - w] or white[i + w]: p[x, y] = veil(PUFF[0], 170 if fade < 2 and (white[i - w] or white[i - 1]) else 110)
    return tidy(im, 3)


# Ghost owl ------------------------------------------------------------------------------------------------------------------------
BODY, FACE, MIST_, COVERT, QUILL = 1, 2, 3, 4, 5
RAISED = ((-138, 30), (-114, 28), (-132, 30), (142, 28), (124, 25), (136, 28))          # where the near wing points in each frame, how long it is


def owl_head(im, cx, cy, r, bright=False):
    """The round head of a barn owl turned to us: a pale heart of a face, two big glowing eyes, a small beak."""
    w, h = im.size; p = im.load(); fx = cx + r * .07; er = r * .25; eyes = ((fx - r * .36, cy - r * .04), (fx + r * .36, cy - r * .04))
    def face(x, y):
        dx, dy = x + .5 - fx, y + .5 - cy
        if any(math.hypot(x + .5 - ex, y + .5 - ey + r * .1) < r * .47 for ex, ey in eyes): return True
        return 0 <= dy < r * .8 and abs(dx) < r * .8 * (1 - dy / (r * .8)) ** .75
    for y in range(max(0, int(cy - r - 2)), min(h, int(cy + r + 3))):
        for x in range(max(0, int(cx - r - 2)), min(w, int(cx + r + 3))):
            dx, dy = x + .5 - cx, y + .5 - cy; d = math.hypot(dx, dy)
            if d > r + 1: continue
            if d > r: p[x, y] = OWL[0]; continue
            if face(x, y):
                rim = not all(face(x + i, y + j) for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1)))
                c = OWL[1] if rim else OWL[4] if dy > r * .3 or abs(x + .5 - fx) < r * .12 and dy < r * .2 else WHITE
            else:
                lit = -(dx * .5 + dy * .8) / r; c = OWL[4] if lit > .62 else OWL[3] if lit > .1 else OWL[2]
                if c == OWL[3] and noise(x // 2, y // 2, 4) > .78: c = OWL[2]
            p[x, y] = c
    for ex, ey in eyes:          # the eyes glow
        for y in range(int(ey - er - 2), int(ey + er + 3)):
            for x in range(int(ex - er - 2), int(ex + er + 3)):
                if not (0 <= x < w and 0 <= y < h): continue
                d = math.hypot(x + .5 - ex, y + .5 - ey)
                if d < er * (.62 if bright else .5): p[x, y] = EYE[1]
                elif d < er - .15: p[x, y] = EYE[0]
                elif d < er + .85: p[x, y] = GOLD[1] if d < er + .3 and r > 15 else OWL[0]
        if r > 15:
            for i, j in ((0, 0), (1, 0), (0, 1), (-1, 0), (0, -1)): p[int(ex) + i, int(ey) + j] = OWL[0]          # in the icon they have a pupil
            p[int(ex) - 1, int(ey) - 2] = WHITE
    bw, bh = max(1, round(r * .11)), max(2, round(r * .3)); bx, by = round(fx - .5), round(cy + r * .2)          # its beak
    for j in range(bh):
        half = round(bw * (1 - j / bh))
        for i in range(-half, half + 1): put(p, (w, h), bx + i, by + j, GOLD[0] if j == bh - 1 else GOLD[1] if i == half and half else GOLD[2], True)
    return im


def owl_wing(size, sx, sy, turn, long, far):
    """A broad wing of a few large soft feathers that hang back from the arm. `far`: the one behind the body, darker."""
    w, h = size; f = Field(w, h); a = math.radians(turn); dx, dy = math.cos(a), math.sin(a)
    def arm(q): return (sx + dx * long * q + 3.5 * math.sin(math.pi * q), sy + dy * long * q)
    for j in range(6):
        q = j / 5; ax, ay = arm(.12 + q * .8); fx, fy = -1 * (1 - q * q) + dx * (.25 + 1.3 * q * q), (.14 if dy < 0 else -.2) * (1 - q * q) + dy * (.25 + 1.3 * q * q); l = math.hypot(fx, fy); fx, fy = fx / l, fy / l
        much = (21 - 7 * q) * (.9 if far else 1)
        strand(f, [(ax, ay), (ax + fx * much * .5, ay + fy * much * .5 + 1.2), (ax + fx * much, ay + fy * much + 1)], [3.8, 4.4, 1.7], 1 + j * .02, QUILL + 16 * j)
    strand(f, [arm(0), arm(.5), arm(1)], [5.2, 4.4, 2.2], 2, COVERT, 4)
    im, p = blank(w, h); d = f.d
    for y in range(h):
        for x in range(w):
            i = y * w + x
            if d[i] > 1: continue
            t = light(f, i); covert = f.id[i] == COVERT
            if d[i] > 0:
                inner = all(0 <= x + q < w and 0 <= y + r < h and d[(y + r) * w + x + q] <= 1 for q, r in ((1, 0), (-1, 0), (0, 1), (0, -1)))
                p[x, y] = (OWL[1] if not far else OWL[0]) if inner else OWL[0]
            elif far: p[x, y] = OWL[(1, 1, 1, 2, 2)[t]]
            else: p[x, y] = OWL[(3, 3, 4, 4, 5)[t]] if covert else OWL[(2, 2, 3, 3, 4)[t] - (1 if 60 < f.t[i] < 72 and t > 1 else 0)]
    return im


@functools.lru_cache(None)
def ghost_owl(frame):
    """A big ghostly barn owl in a silent glide to the right, its face turned to us. Its near wing beats slowly, its belly and tail trail
    away as mist."""
    w, h = 96, 80; size = (w, h); turn, long = RAISED[frame]; bob = (0, -1, 0, 1, 2, 1)[frame]; up = turn < 0
    out = owl_wing(size, 65, 38 + bob, turn + (24 if up else 16), long * (.9 if up else 1.05), True)
    f = Field(w, h)
    for k in (-1, 0, 1):          # mist where its tail would be
        wave = 2.6 * math.sin(TAU * frame / 6 + k * 1.4)
        strand(f, [(46, 50 + bob + k * 2.5), (32, 51 + bob + k * 6 + wave * .4), (19, 50 + k * 8 + wave), (6, 48 + k * 9 - wave)], [5.6, 4.6, 3.2, 1.2], .5 + k * .1, MIST_ + 16 * (k + 1), 6)
    strand(f, [(64, 43 + bob), (55, 47 + bob), (42, 51 + bob)], [10.0, 10.0, 6.8], 3, BODY, 5)
    im, p = blank(w, h); d = f.d
    for y in range(h):
        for x in range(w):
            i = y * w + x
            if d[i] > 1: continue
            kind = f.id[i] % 16; t = light(f, i); gone = clamp((48 - x) / 46) + (.1 if kind == MIST_ else 0)
            if gone > .1 and soft(x / 6 + frame * .5, y / 4.5, 3) < gone * .85 - .14: continue          # it dissolves towards its tail
            if kind == MIST_: c = OWL[1] if d[i] > 0 else OWL[(3, 3, 4, 4, 5)[t]]
            else: c = OWL[0] if d[i] > 0 else OWL[2] if t in (2, 3) and noise(x // 2 + y // 3, y // 2, 8) > .8 and d[i] < -1.5 else OWL[(2, 3, 4, 4, 5)[t]]
            p[x, y] = veil(c, 110 if gone > .62 else 170) if gone > .3 else c
    out.alpha_composite(im); out.alpha_composite(owl_wing(size, 57, 41 + bob, turn, long, False))
    owl_head(out, 69, 32 + bob, 11.5, frame % 3 == 1)
    return tidy(out)


MARKS = (([(8, 9), (9, 19), (16, 29)], 1.7), ([(19, 3), (18, 16), (23, 30)], 2.0), ([(33, 4), (29, 16), (30, 28)], 1.7), ([(27, 43), (24, 40), (23, 35)], 1.4))
PLUMES = ((12, 30, .5, 1.5, 7), (31, 33, 2.4, -1.2, 8), (22, 22, 1.4, .6, 6))          # where a feather begins to fall, its angle, how it drifts, its length


@functools.lru_cache(None)
def owl_hit(frame):
    """The grip of four claws, then a few ghost feathers drift down."""
    w, h = 46, 46; size = (w, h); f = Field(w, h); head = (.55, 1, 1, 1, 1, 1)[frame]; tail = (0, 0, .1, .45, .8, 1)[frame]
    for k, (points, wide) in enumerate(MARKS):
        line = smooth(points, 10); n = len(line) - 1; a, b = round(tail * n), round(head * n); last = None
        if b - a < 3: continue
        for i in range(a, b + 1):
            u = (i - a) / (b - a); r = max(.3, wide * (1, 1, .85, .7, .5, .4)[frame] * (1 - u) ** .5 * min(1, u * 5 + .25))
            if last: f.line(last[0], line[i], last[1], r, last[2], u * 100, k, k, fine=.4)
            last = (line[i], r, u * 100)
    if frame >= 2:
        for k, (x, y, turn, drift, long) in enumerate(PLUMES):
            age = frame - 2; x += drift * age + 1.5 * math.sin(age * 1.3 + k); y += 2.4 * age; t = turn + .35 * math.sin(age * 1.5 + k * 2); ex, ey = x + math.cos(t) * long, y + math.sin(t) * long * .8
            if k == 2 and frame == 5: continue
            f.line((x, y), ((x + ex) / 2, (y + ey) / 2), .4, 1.8, 0, 50, 5 + k, 8 + k, fine=.4); f.line(((x + ex) / 2, (y + ey) / 2), (ex, ey), 1.8, .5, 50, 100, 5 + k, 8 + k, fine=.4)
    im, p = blank(w, h)
    for y in range(h):
        for x in range(w):
            i = y * w + x; d = f.d[i]
            if d > 1: continue
            lit = f.d[max(0, i - w - 1)] > 0
            if f.id[i] >= 8:
                c = OWL[0] if d > 0 else OWL[5] if lit else OWL[3] if d > -.9 else OWL[4]
                p[x, y] = veil(c, (255, 255, 170, 110)[frame - 2])
            else:
                c = OWL[0] if d > 0 else (WHITE if frame < 2 or d < -1 else OWL[4]) if frame < 3 else OWL[3 if lit else 2]
                if frame == 1 and d < -1.1: c = EYE[1]
                p[x, y] = veil(c, 170) if frame >= 3 else c
    return tidy(im)


@functools.lru_cache(None)
def crown(seed=7):
    """The crown of one gnarled tree as its shadow falls from the upper left: a thick limb that splits into crooked branches and twigs."""
    rnd = random.Random(seed); wood = Wood(); wood.add(-84, -47, -1, 0); wood.add(-78, -42, 0); goals = []
    for _ in range(3000):
        if len(goals) >= 84: break
        a = rnd.uniform(0, TAU); far = math.sqrt(rnd.uniform(.02, 1)); x, y = 4 + math.cos(a) * far * 84, 2 + math.sin(a) * far * 55
        if math.hypot(x + 84, y + 47) > 26 and all(math.hypot(x - u, (y - v) * 1.3) > 11.5 for u, v in goals): goals.append((x, y))
    colonise(wood, goals, 3.2, 80, 5.0, .6, 8.0); relaxed(wood, 2); n = wood.tips(); most = max(n)
    return wood, [.4 + 3.7 * ((v - 1) / max(1, most - 1)) ** .72 for v in n]


@functools.lru_cache(None)
def crown_field(sway, more=0.0):
    """`sway`: how far the wind moves the ends. `more`: that much thicker, to find the places far from every branch."""
    wood, r = crown(); far = max(wood.t); f = Field(200, 144)
    def at(i): b = sway * (wood.t[i] / far) ** 1.6; return (100 + wood.x[i] + b * .6, 72 + wood.y[i] + b)
    for i in range(1, len(wood.x)): u = wood.up[i]; f.line(at(u), at(i), r[u] + more, r[i] + more, wood.t[u], wood.t[i], fine=.7)
    leaves = [(at(i), i) for i in range(len(wood.x)) if not wood.kids[i] and wood.t[i] > far * .35]
    return f, leaves


FERNS = ((-40, 6), (-8, -24), (30, 10), (56, -14), (2, 34), (-58, 30), (34, 40), (-24, -6), (66, 20))
FROND = ((236, 248, 255, 255), (156, 196, 236, 255), (84, 108, 184, 255))
LIGHT = ((104, 126, 214, 110), (148, 170, 236, 150), (212, 226, 255, 150))          # moonlight: its rim, the light, the spots where it falls freely
SHADE = ((58, 52, 128, 170), (30, 24, 84, 170), (22, 16, 62, 255))


@functools.lru_cache(None)
def owl_web(frame, size=(200, 144)):
    """A forest floor in moonlight: one soft patch of silver-blue light and over it the shadow of a gnarled tree crown. The light falls
    in rounded spots between its branches, the twigs sway."""
    grown, beat, fade = stage(frame, 4, 4); w, h = size; mx, my = w / 2, h / 2; rx, ry = w / 2 - 3, h / 2 - 3
    big = haze(w, h, 30, 22, 21); small = haze(w, h, 9, 7, 22); sway = (0, 1, 2, 1)[beat] if beat is not None else 0; f, leaves = crown_field(sway); wide, _ = crown_field(0, 1.4); spots = haze(w, h, 13, 10, 23)
    reach = min(1.0, grown) if grown <= 1 else 1.0; im, p = blank(w, h); lit = bytearray(w * h)
    for y in range(h):
        for x in range(w):
            dx, dy = x + .5 - mx, y + .5 - my; e = math.hypot(dx / rx, dy / ry); i = y * w + x; v = big[i] * .7 + small[i] * .3
            l = reach * .93 - e - (.5 - v) * .3 - fade * .13
            if l <= 0 or e > .99: continue
            if l < .05 and (x + y) % 2: continue          # its rim is loose
            d = f.d[i]
            if d <= .5 and l > .05:
                c = SHADE[2] if d < -1.6 and f.r[i] > 2.4 else SHADE[1] if d <= -.3 or f.r[i] > 1 else SHADE[0]
                p[x, y] = veil(c, 110) if fade == 2 else c; continue
            step = 0 if l < .12 else 2 if wide.d[i] > 1 and l > .2 and spots[i] > .52 else 1
            if fade: step = max(0, step - fade)
            lit[i] = step; p[x, y] = veil(LIGHT[step], 110) if fade == 2 else LIGHT[step]
    for (x, y), i in leaves:          # a few leaves still hang from the twigs
        x, y = round(x), round(y) + 2
        if i % 4 == 0 or not (3 < x < w - 4 and 2 < y < h - 6) or not p[x, y][3]: continue
        for q, r_ in ((0, 0), (0, 1), (1, 1), (-1, 1), (0, 2), (1, 2), (-1, 2), (0, 3), (1, 3), (0, 4)) if i % 2 else ((0, 0), (1, 1), (0, 1), (1, 2), (2, 2), (0, 2), (1, 3), (2, 3), (2, 4)):
            if p[x + q, y + r_][3]: p[x + q, y + r_] = veil(SHADE[1], 110) if fade == 2 else SHADE[1]
    for j, (gx, gy) in enumerate(FERNS if fade < 2 else ()):          # ferns on the ground catch the light
        x, y = round(mx + gx), round(my + gy)
        if lit[y * w + x] < 1 or f.d[y * w + x] <= 1: continue
        bright = beat is not None and (beat + j) % 4 == 0
        for k, (q, r_) in enumerate(((0, 0), (-2, -1), (2, -1), (-4, -3), (4, -3), (0, -3), (-5, -5), (5, -5), (0, -6))):
            if not lit[(y + r_) * w + x + q]: continue
            c = FROND[0] if k >= 5 or bright and k >= 3 else FROND[1] if k else FROND[2]
            put(p, size, x + q, y + r_, c, True); put(p, size, x + q + (1 if q > 0 else -1 if q < 0 else 0), y + r_ - 1, c, True); put(p, size, x + q, y + r_ + 1, FROND[2], False)
        if bright: put(p, size, x, y - 8, WHITE, True); put(p, size, x, y - 7, WHITE, True)
    return tidy(im, 3)


# Poison cloud ---------------------------------------------------------------------------------------------------------------------
BALLS = ((38, 37, 20), (67, 29, 24), (97, 35, 21), (119, 45, 13), (17, 47, 12), (52, 49, 16), (83, 51, 17), (106, 53, 11), (30, 55, 9))
DRIPS = ((29, 0), (47, 3), (63, 1), (81, 4), (98, 2), (111, 5))


@functools.lru_cache(None)
def toxic_cloud(frame, k=1.0):
    """One low thundercloud of poison: a few large balls, violet above, lit sick green from below. It boils, and it drips."""
    w, h = round(136 * k), round(84 * k); size = (w, h); ph = TAU * ((frame - 4) % 6) / 6
    big = (.4, .62, .82, .94)[frame] if frame < 4 else (.94, .82)[frame - 10] if frame >= 10 else 1; apart = (1.5, 1.28, 1.12, 1.03)[frame] if frame < 4 else 1
    balls = [((68 + (x - 68) * apart) * k, (40 + (y - 40) * apart + math.sin(ph + j * 2.1) * .8) * k, r * big * (1 + .07 * math.sin(ph + j * 1.9)) * k) for j, (x, y, r) in enumerate(BALLS)]
    def high(x, y):
        best = (-9, 0, 0, 0)
        for j, (bx, by, r) in enumerate(balls):
            dx, dy = x + .5 - bx, y + .5 - by; v = 1 - math.hypot(dx, dy) / r
            if v > best[0]: best = (v, dx / r, dy / r, j)
        return best
    grid = [high(x, y) for y in range(h) for x in range(w)]; low = [-1] * w
    for x in range(w):
        for y in range(h - 1, -1, -1):
            if grid[y * w + x][0] >= 0: low[x] = y; break
    im, p = blank(w, h); thin = haze(136, 84, 9, 8, 31)
    for y in range(h):
        for x in range(w):
            v, nx, ny, j = grid[y * w + x]
            if v < 0: continue
            if (frame >= 10 or frame < 2) and thin[min(83, int(y / k)) * 136 + min(135, int(x / k))] < (.3, .52, .45, .25)[frame - 10 if frame >= 10 else frame + 2]: continue
            edge = any(not (0 <= x + i < w and 0 <= y + q < h) or grid[(y + q) * w + x + i][0] < 0 for i, q in ((1, 0), (-1, 0), (0, 1), (0, -1)))
            below = low[x] - y; lit = -nx * .35 - ny * .7 + (v - .5) * .5 + (soft(x / (7 * k), y / (5 * k), 9) - .5) * .22; under = below < (4.5 + 3 * soft(x / (6 * k), frame * .5, 2) + 1.5 * math.sin(ph + x / (9 * k))) * k and ny > .1
            if under: c = ACID[0] if edge else ACID[4] if below < 1.6 * k and noise(x // 3, frame % 6, 5) > .45 else ACID[3] if below < 2.6 * k else ACID[2] if below < 4.6 * k else ACID[1]
            elif edge: c = FUME[0]
            else:
                seam = v < 2.2 / balls[j][2] and ny > -.2          # where one ball lies behind another
                c = FUME[1] if seam or lit < -.38 else FUME[4] if lit > .58 else FUME[3] if lit > .2 else FUME[2]
                if c == FUME[2] and below < 9 * k and ny > .25: c = (86, 104, 96, 255) if below > 6.5 * k else (96, 152, 60, 255)          # the green light climbs into the violet
            p[x, y] = veil(c, 170) if frame == 0 or frame == 11 else c
    if 3 <= frame < 11 and k == 1:
        for x in range(8, w - 8):          # sick light falls out of it
            if low[x] < 0 or soft(x / 6, 3, 6) < .42: continue
            long = round(3 + 9 * soft(x / 8 + .5, 1, 7) + 2 * math.sin(ph + x / 7))
            for q in range(1, long + 1):
                y = low[x] + q
                if y < h - 1 and not p[x, y][3] and (q < long - 1 or x % 2): p[x, y] = veil(ACID[2], 150 if q < long * .45 else 110)
        for x, late in DRIPS:          # and drops
            if low[x] < 0: continue
            fall = ((frame - 4 + late) % 6); y = low[x] + 2 + round(fall * 3.3 + fall * fall * .35)
            if frame == 3 and late > 2 or y > h - 3: continue
            for q, c in ((-2, veil(ACID[2], 170)), (-1, ACID[3]), (0, ACID[4]), (1, ACID[0])):
                if 0 <= y + q < h and (q >= -1 or fall > 1): p[x, y + q] = c
            p[x + 1, y] = ACID[1]; p[x - 1, y] = ACID[1]
    return tidy(im)


RAIN = ((7, 30, 0), (11, 18, -16), (14, 34, -6), (17, 22, -26), (20, 28, -12), (23, 15, -34))          # where a streak lands, how long it is, how late
CROWN = ((-9, .5), (-5.5, 1), (-2, .75), (2, 1), (5.5, .8), (9, .55))          # the drops of the splash: how far to the side, how high


@functools.lru_cache(None)
def acid_rain(frame):
    """A few thin slanted green streaks come down, a low crown of drops leaps up, a small puddle fizzes away."""
    w, h = 30, 72; size = (w, h); im, p = blank(w, h); ground = 68; lean = .2
    if frame <= 4:
        for j, (gx, long, late) in enumerate(RAIN):
            head = late + 27 * (frame + 1) - 6; top = head - long
            for y in range(max(0, round(top)), min(ground, round(head)) + 1):
                x = round(gx - (ground - y) * lean); q = (y - top) / long
                if not 0 < x < w - 1: continue
                put(p, size, x, y, ACID[4] if q > .86 else ACID[3] if q > .5 else veil(ACID[2], 170) if q > .2 else veil(ACID[2], 110), True)
                if q > .5: put(p, size, x + 1, y, veil(ACID[0], 170), False)
    if frame >= 2:
        age = frame - 2; half = (4, 7, 9, 9, 7, 5)[age]
        for x in range(w):          # the puddle
            e = abs(x + .5 - 15) / half
            if e >= 1: continue
            thick = round(1.6 * (1 - e * e) ** .5 + noise(x // 2, 7) * 1.2); low = ground + 1 + round(noise(x // 3, 9) * 1.3)
            for q in range(thick + 1):
                c = ACID[0] if q == 0 else ACID[3] if q == thick else ACID[4] if (x + age) % 5 == 0 else ACID[2]
                if 0 <= low - q < h: p[x, low - q] = veil(c, 170) if age == 5 else c
        high = (3, 6.5, 4, 0, 0, 0)[age]; wide = (.5, .85, 1.1, 0, 0, 0)[age]
        for j, (side, rise) in enumerate(CROWN if high else ()):          # the crown of drops
            x, y = round(15 + side * wide), round(ground - 1 - high * rise)
            for i, q, c in ((0, 0, ACID[3]), (0, -1, ACID[4]), (1, 0, ACID[1]), (0, 1, ACID[0])): put(p, size, x + i, y + q, c, True)
            if age == 1: put(p, size, x - (1 if side > 0 else -1), y + 2, veil(ACID[2], 170), False)
        for j, bx in enumerate((11, 18) if age >= 2 else ()):          # two bubbles
            if (age + j) % 2 and age < 5:
                for i, q in ((0, -1), (1, 0), (0, 1), (-1, 0)): put(p, size, bx + i, ground - 2 + q - (age - 2), ACID[4] if q < 0 or i < 0 else ACID[1], True)
            else: put(p, size, bx, ground - 1, ACID[4], True); put(p, size, bx + 1, ground - 1, ACID[3], True)
    return tidy(im)


SCALLOPS = tuple((math.cos(j * TAU / 15 + .5 * noise(j, 1, 6)) * 68 * (.94 + .1 * noise(j, 2, 6)), math.sin(j * TAU / 15 + .5 * noise(j, 1, 6)) * 38 * (.94 + .1 * noise(j, 3, 6)), 14 + 6 * noise(j, 4, 6)) for j in range(15))
BROWN = ((74, 48, 28, 255), (52, 32, 22, 255), (34, 21, 18, 255))
BUBBLES = ((-30, 8), (16, -14), (44, 20), (-56, -6), (4, 34), (62, -8), (-14, -34), (-70, 22))
WISPS = ((-44, -6, 0), (30, 6, 1), (4, -22, 2), (-10, 22, 3))


@functools.lru_cache(None)
def acid_web(frame, size=(200, 144)):
    """Ground that is being eaten away: one hollow, wider than high, with a soft scalloped rim that glows green. It is dark brown
    inside, with a few puddles of acid."""
    grown, beat, fade = stage(frame, 4, 4); w, h = size; mx, my = w / 2, h / 2; g = min(1.0, .3 + grown * .7) if grown <= 1 else 1.0
    big = haze(w, h, 26, 18, 41); small = haze(w, h, 8, 6, 42); pool = haze(w, h, 15, 10, 45); im, p = blank(w, h); deep = [0.0] * (w * h)
    for y in range(h):
        for x in range(w):
            X, Y = (x + .5 - mx) / g, (y + .5 - my) / g
            if abs(X) > 97 or abs(Y) > 69: continue
            d = (1 - math.hypot(X / 72, Y / 41)) * 40
            for cx, cy, r in SCALLOPS:
                if abs(X - cx) < r and abs(Y - cy) < r: d = max(d, r - math.hypot(X - cx, Y - cy))
            i = y * w + x; d = d * g + (small[i] - .5) * 1.6
            if d <= 0: continue
            deep[i] = d; a = math.atan2(Y, X) / TAU; lit = beat is not None and (a * 3 + beat / 4 + big[i] * .4) % 1 < .34
            if d < 1.1: c = ACID[0]
            elif d < 2.8: c = (ACID[4] if lit else ACID[3]) if fade == 0 else ACID[3 - fade]
            elif d < 4.6: c = ACID[2] if fade < 2 else ACID[1]
            elif d < 5.9: c = ACID[1]
            elif d < 7.6: c = (50, 52, 24, 255)
            else:
                t = d / 34 + (big[i] - .5) * .7; c = BROWN[0] if t < .3 else BROWN[1] if t < .62 else BROWN[2]
                if d > 11 and pool[i] > .74 and fade < 2: c = ACID[1] if pool[i] < .78 else ACID[3] if small[i] > .7 and fade == 0 else ACID[2]
            p[x, y] = veil(c, 170) if fade == 2 else c
    if beat is not None:
        for j, (bx, by) in enumerate(BUBBLES):          # the acid bubbles
            x, y = round(mx + bx), round(my + by * FLAT)
            if p[x, y][:3] != ACID[2][:3] or (beat + j) % 4 > 1: continue
            for i, q in ((0, -1), (1, 0), (0, 1), (-1, 0)): put(p, size, x + i, y + q, ACID[4] if q < 0 or i < 0 else ACID[3], True)
        for j, (bx, by, when) in enumerate(WISPS):          # thin fumes
            age = (beat - when) % 4; x0, y0 = mx + bx, my + by - age * 3
            for q in range(5 + age * 2):
                x = round(x0 + 2.2 * math.sin(q / 2.4 + j + age * .6)); y = round(y0 - q)
                for i in (0, 1): put(p, size, x + i, y, veil(ACID[4] if i == 0 else ACID[3], (170, 150, 110, 110)[age]), False)
    return tidy(im, 3)


# Steel falcon ---------------------------------------------------------------------------------------------------------------------
DIM = [STEEL[0], STEEL[1], STEEL[1], STEEL[2], STEEL[3]]          # the steel of the far wing


def blade(pen, base, tip, wide, tones, fat=.4, ridge=False):
    """A feather like a blade: a bevel, one half in the light and one in the shade."""
    bx, by = base; tx, ty = tip; dx, dy = tx - bx, ty - by; long = math.hypot(dx, dy) or 1; nx, ny = -dy / long * wide, dx / long * wide; mx, my = bx + dx * fat, by + dy * fat
    if ny < 0: nx, ny = -nx, -ny          # the lower half lies in the shade, and a dark line parts it from the feather below
    pen.polygon([base, (mx - nx, my - ny), tip], fill=tones[3]); pen.polygon([base, (mx + nx, my + ny), tip], fill=tones[2]); pen.line([base, (mx + nx, my + ny), tip], fill=tones[0])
    if ridge: pen.line([base, tip], fill=tones[4])


def falcon_head(pen, at, k):
    """Its head from the side: a dark hood, a dark mark down its cheek, a fierce orange eye, a hooked beak."""
    cx, cy = at(21, -3); r = 6.4 * k; box = [cx - r, cy - r, cx + r, cy + r]
    pen.ellipse(box, fill=STEEL[3]); pen.chord(box, 186, 352, fill=STEEL[1]); pen.chord([cx - r * .8, cy - r * .2, cx + r * .9, cy + r], 20, 150, fill=STEEL[4] if k > 1.5 else STEEL[3])
    pen.polygon([at(21.6, -2.6), at(24.6, -1.8), at(23.2, 3.6), (at(20.4, 2.6))], fill=STEEL[1])
    pen.polygon([at(26, -5.6), at(30.4, -4.2), at(32.6, -1), at(31.4, 2.6), at(29.6, -.2), at(26.2, .8)], fill=GOLD[2])
    pen.polygon([at(30.4, -4.2), at(32.6, -1), at(31.4, 2.6), at(30.4, -.6)], fill=STEEL[1]); pen.line([at(26.4, -2.2), at(30, -2)], fill=GOLD[0])
    ex, ey = at(23.4, -3.9); e = max(1.0, 1.25 * k)
    pen.ellipse([ex - e, ey - e, ex + e, ey + e], fill=ORANGE[2])
    if k > 1.5: pen.ellipse([ex - e * .45, ey - e * .45, ex + e * .45, ey + e * .45], fill=STEEL[0]); pen.ellipse([ex - e, ey - e, ex + e, ey + e], outline=ORANGE[1])
    pen.line([at(20.4, -6.2), at(25.8, -5.2)], fill=STEEL[0], width=max(1, round(k * .7)))
    return (ex, ey)


@functools.lru_cache(None)
def steel_falcon(frame):
    """A falcon of polished steel in a stoop to the right and slightly down, seen from the side. Both wings are swept back as long blades."""
    w, h = 92, 64; size = (w, h); c, s = math.cos(.28), math.sin(.28); shake = (0, .8, 0, -.8)[frame]
    def at(u, v): return (49 + u * c - v * s, 37 + u * s + v * c)
    im, _ = blank(w, h); pen = ImageDraw.Draw(im)
    for tip in ((-30, -26.5 - shake), (-34, -22.5 - shake * .7), (-36, -18 - shake * .4)): blade(pen, at(-2, -11.5), at(*tip), 2.8, DIM, .3)          # the far wing
    blade(pen, at(12, -7), at(-4, -13), 3.0, DIM, .5)
    for tip in ((-36, -3 + shake * .3), (-37.5, .6), (-36, 4.2), (-32.5, 7.4 - shake * .3)): blade(pen, at(-19, .5), at(*tip), 2.0, STEEL, .6)          # its short tail, a fan
    top = [at(18, -8), at(8, -9.2), at(-8, -7), at(-22, -2.6)]; low = [at(-22, 3), at(-6, 7.4), (at(8, 8.4)), at(15, 6.4), at(19, 2)]; mid = [at(19, -2), at(6, -1), at(-8, 0), at(-22, .2)]          # its body, chest forward
    pen.polygon(top + mid[::-1], fill=STEEL[3]); pen.polygon(mid + low, fill=STEEL[2]); pen.line(top, fill=STEEL[4])
    for u in (12, 6.5, 1): pen.line([at(u, -1), at(u - 2.6, 3.4), at(u - 1.6, 7.4)], fill=STEEL[1])          # plates on its chest
    pen.polygon([at(-9, 6.2), at(-1.5, 7.6), at(-2.5, 10.6), at(-8, 9.6)], fill=GOLD[1]); pen.line([at(-7.4, 9.2), at(-3, 10)], fill=STEEL[0])          # its talons, tucked in
    for base, tip in (((5.5, -1.5), (-19, 3.4 + shake * .2)), ((2, -3.4), (-27, .4 + shake * .3)), ((-2, -5.4), (-34, -3.6 + shake * .4))): blade(pen, at(*base), at(*tip), 3.4, STEEL, .34)          # the near wing: arm feathers
    for tip in ((-39.5, -8.4 + shake * .6), (-41.5, -13.6 + shake * .8), (-40.5, -19 + shake)): blade(pen, at(-6, -8.2), at(*tip), 3.2, STEEL, .3)          # and the long ones of its hand
    blade(pen, at(11.5, -5), at(-9, -9.8), 3.5, STEEL, .5, True)
    eye = falcon_head(pen, at, 1.0)
    im = outlined(im, STEEL[0]); p = im.load(); x, y = int(eye[0]), int(eye[1])
    p[x, y] = ORANGE[2]; p[x + 1, y] = ORANGE[3]; p[x, y + 1] = ORANGE[1]; p[x + 1, y + 1] = STEEL[0]
    run = (.2, .42, .64, .86)[frame]          # light runs along the blades
    for base, tip, big in (((-6, -8.2), (-41.5, -13.6), True), ((2, -3.4), (-27, .4), False), ((11.5, -5), (-9, -9.8), False)):
        gx, gy = at(lerp(base[0], tip[0], run), lerp(base[1], tip[1], run)); gx, gy = int(gx), int(gy)
        if p[gx, gy][3] and p[gx, gy] != STEEL[0]: glint(p, size, gx, gy, big, (STEEL[4], STEEL[5], WHITE))
    for j, (u, v, long) in enumerate(((-44, -20, 13), (-40, 7, 10))):          # two thin streaks of air behind it
        long += (2, 0, -2, 0)[(frame + j * 2) % 4]
        for q in range(long):
            x, y = at(u - q, v); x, y = int(x), int(y)
            if 0 <= x < w and 0 <= y < h and not p[x, y][3]: p[x, y] = WHITE if q < 2 else veil(STEEL[4] if q < long // 2 else STEEL[3], 170 if q < long - 3 else 110)
    return tidy(im)


@functools.lru_cache(None)
def dive_cut(frame):
    """One long narrow silver cut, orange sparks leap off it."""
    w, h = 60, 44; size = (w, h); f = Field(w, h); line = smooth([(4, 37), (20, 27), (38, 16), (56, 6)], 14); n = len(line) - 1
    head = (.5, 1, 1, 1, 1, 1)[frame]; tail = (0, 0, .04, .25, .55, 1)[frame]; wide = (2.0, 2.6, 2.0, 1.4, .9, 0)[frame]; a, b = round(tail * n), round(head * n); last = None
    for i in range(a, b + 1) if b - a > 3 else ():
        u = (i - a) / (b - a); r = max(.3, wide * math.sin(math.pi * u ** .8) ** .9)
        if last: f.line(last[0], line[i], last[1], r, last[2], u * 100, 0, 0, fine=.4)
        last = (line[i], r, u * 100)
    im, p = blank(w, h)
    for y in range(h):
        for x in range(w):
            i = y * w + x; d = f.d[i]
            if d > 1: continue
            lit = f.d[max(0, i - w)] > 0
            c = STEEL[0 if frame < 4 else 1] if d > 0 else WHITE if frame < 3 and (d < -.8 or lit) else STEEL[4] if lit or frame < 2 else STEEL[3]
            p[x, y] = veil(c, 170) if frame == 4 else c
    if frame >= 1:          # sparks
        age = frame - 1; rnd = random.Random(8)
        for j in range(9):
            u = rnd.uniform(.25, .9); x0, y0 = line[round(u * n)]; turn = rnd.choice((-1, 1)) * rnd.uniform(.5, 1.5) - .55; speed = rnd.uniform(3.2, 6.0); life = rnd.choice((3, 4, 4, 5)) if j % 3 else 5
            if age >= life or (age == 0 and j % 2): continue
            far = speed * (age + .6); x, y = x0 + math.cos(turn) * far, y0 + math.sin(turn) * far + age * age * .45; bx, by = x - math.cos(turn) * (4.2 - age * .4), y - math.sin(turn) * (4.2 - age * .4)
            steps = max(2, round(math.hypot(x - bx, y - by)))
            for q in range(steps + 1):
                t = q / steps; c = ORANGE[3] if t > .7 and age < 2 else ORANGE[2] if t > .35 else ORANGE[1]
                if age >= life - 1: c = veil(ORANGE[1], 170)
                put(p, size, round(lerp(bx, x, t)), round(lerp(by, y, t)), c, True)
            if age < 2 and j % 3 == 0: glint(p, size, round(x), round(y), True, (ORANGE[1], ORANGE[2], ORANGE[3]))
    return tidy(im)


STUCK = ((-6, 12, -.14, 58, 7.0, .06, 5), (-52, 4, .5, 46, 6.2, .16, -6), (42, -4, -.46, 50, 6.6, .1, 6), (72, 24, .3, 38, 5.6, .24, -4), (-78, 28, -.32, 40, 5.8, .2, 5),
         (20, 46, .62, 42, 6.2, .14, -5), (-30, 48, -.56, 44, 6.2, .2, 4), (-22, -20, .22, 36, 5.4, .28, -4))          # x, y from the middle, lean, length, width, how deep it sticks, how it curves


@functools.lru_cache(None)
def feather_shape(j):
    """The pixels of one feather of steel: (x, y from where it stands, how far along it, how far from its shaft in pixels, the same as a part
    of its width). A shaft, a vane that is widest in its lower third and has slits, slightly curved."""
    _, _, lean, long, wide, _, bend = STUCK[j]; ux, uy = math.sin(lean), -math.cos(lean); vx, vy = math.cos(lean), math.sin(lean)
    line = [(ux * long * t + vx * bend * math.sin(math.pi * t * .9), uy * long * t + vy * bend * math.sin(math.pi * t * .9)) for t in (k / 70 for k in range(71))]
    def half(t): return .8 if t < .08 else .8 + (wide - .8) * ((t - .08) / .26) ** .7 if t < .34 else max(.5, wide * (1 - ((t - .34) / .66) ** 1.8))
    slits = ((.3, 1), (.46, -1), (.58, 1), (.7, -1), (.8, 1)); out = []
    xs = [q[0] for q in line]; ys = [q[1] for q in line]
    for y in range(int(min(ys) - wide - 2), int(max(ys) + wide + 3)):
        for x in range(int(min(xs) - wide - 2), int(max(xs) + wide + 3)):
            best = min(range(71), key=lambda k: (x + .5 - line[k][0]) ** 2 + (y + .5 - line[k][1]) ** 2); t = best / 70; a, b = line[max(0, best - 1)], line[min(70, best + 1)]
            tx, ty = b[0] - a[0], b[1] - a[1]; l = math.hypot(tx, ty); o = ((x + .5 - line[best][0]) * ty - (y + .5 - line[best][1]) * tx) / -l; wd = half(t)
            if abs(o) > wd or (best in (0, 70) and math.hypot(x + .5 - line[best][0], y + .5 - line[best][1]) > wd): continue
            if any((o > 0) == (side > 0) and abs(o) > 1.2 and abs((t - at_) * long + (wd - abs(o)) * .9) < .8 for at_, side in slits): continue
            out.append((x, y, t, o, abs(o) / wd))
    return tuple(out)


@functools.lru_cache(None)
def feather_blade_web(frame, size=(200, 144)):
    """A few long feathers of steel stuck in the ground, upright and slanted, at different depths. The ground is cracked where they stand,
    glints run up them."""
    grown, beat, fade = stage(frame, 4, 4); w, h = size; mx, my = w / 2, h / 2; reach = min(1.0, grown) if grown <= 1 else 1.0
    im, p = blank(w, h); top, q = blank(w, h); order = sorted(range(len(STUCK)), key=lambda j: math.hypot(STUCK[j][0] / 95, STUCK[j][1] / 60))
    for n, j in enumerate(order):
        when = min(3, n // 2)          # they come down from the middle outwards, two at a time
        if grown <= 1 and frame < when: continue
        x, y, lean, long, wide, deep, bend = STUCK[j]; bx, by = round(mx + x), round(my + y); new = grown <= 1 and frame == when
        sink = deep + (.0 if not fade else .12 * fade); rise = 6 if new else 0; rnd = random.Random(j)
        for k in range(5):          # the ground is cracked where it stands
            a = k * TAU / 5 + rnd.uniform(-.4, .4); far = rnd.uniform(4, 9) * (.6 if new else 1); x1, y1 = bx + math.cos(a) * far * .55, by + math.sin(a) * far * .4; x2, y2 = bx + math.cos(a + .35) * far, by + math.sin(a + .35) * far * FLAT
            ImageDraw.Draw(im).line([(bx, by), (x1, y1), (x2, y2)], fill=veil((30, 26, 40), 170 if fade == 2 else 255))
        if fade == 2: continue
        for i in range(round(long * (1 - sink) * .3)):          # its shadow
            for k in range(-1, 3 if 2 < i < long * .2 else 2): put(p, size, bx + 1 + i, by + 1 + k + i // 4, (18, 24, 52, 110), False)
        run = (((beat if beat is not None else frame) + j) % 4) / 4 + .2
        for dx, dy, t, o, e in feather_shape(j):
            if t < sink: continue
            px, py = bx + dx - round(math.sin(lean) * long * sink), by + dy + round(math.cos(lean) * long * sink) - rise
            if not (0 <= px < w and 0 <= py < h): continue
            barb = ((t * long + abs(o) * .9) % 3.4) < 1; shine = abs(t - run) < .05 and not fade
            if abs(o) < .62: c = WHITE if shine or t > .5 else STEEL[4]
            elif o < 0: c = WHITE if shine else STEEL[4] if e > .78 and not barb else STEEL[2] if barb else STEEL[3]
            else: c = STEEL[4] if shine else STEEL[1] if barb or e > .8 else STEEL[2]
            q[px, py] = c
        if new:
            for k in (-1, 1): put(p, size, bx + k * 4, by - 2, veil(STEEL[4], 170), True); put(p, size, bx + k * 5, by - 3, veil(STEEL[4], 170), True)
    top = outlined(top, STEEL[0])
    if fade == 1:
        q = top.load()
        for y in range(h):
            for x in range(w):
                if q[x, y][3]: q[x, y] = veil(q[x, y], 170)
    im.alpha_composite(top)
    return tidy(im, 2)


@functools.lru_cache(None)
def owl_icon():
    im, _ = blank(44, 44); pen = ImageDraw.Draw(im); pen.ellipse([5, 28, 38, 56], fill=OWL[2]); pen.ellipse([9, 30, 34, 56], fill=OWL[3]); im = outlined(im, OWL[0]); return owl_head(im, 22, 20, 18.5, True)


@functools.lru_cache(None)
def falcon_icon():
    k = 2.1; im, _ = blank(48, 46); pen = ImageDraw.Draw(im)
    def at(u, v): return (19 + (u - 21) * k, 19 + (v + 3) * k)
    pen.polygon([at(14, -8.5), at(19, -8), at(23, 4.5), at(20, 9.5), at(15.5, 8.5), at(12.5, 1)], fill=STEEL[2]); pen.polygon([at(14, -8.5), at(17, -8.4), at(16.5, 0), at(13, 1)], fill=STEEL[3])
    pen.line([at(14, 4), at(17, 6), at(21.5, 4.6)], fill=STEEL[1])
    ex, ey = falcon_head(pen, at, k); im = outlined(im, STEEL[0]); p = im.load(); p[int(ex) - 1, int(ey) - 2] = WHITE; p[int(ex), int(ey) - 2] = ORANGE[3]
    return im.crop(im.getbbox())


def pictures():
    return {
        "sky_dragon": ([sky_dragon(i) for i in range(12)], 1, 9, False, False), "gale_claw": ([gale_claw(i) for i in range(6)], 1, 15, False, False), "cloud_shade_web": ([cloud_shade_web(i) for i in range(10)], 1, 9, False, False),
        "ghost_owl": ([ghost_owl(i) for i in range(6)], 1, 9, True, False), "owl_hit": ([owl_hit(i) for i in range(6)], 1, 14, False, False), "owl_web": ([owl_web(i) for i in range(10)], 1, 9, False, False),
        "toxic_cloud": ([toxic_cloud(i) for i in range(12)], 1, 8, False, False), "acid_rain": ([acid_rain(i) for i in range(8)], 1, 15, False, False), "acid_web": ([acid_web(i) for i in range(10)], 1, 9, False, False),
        "steel_falcon": ([steel_falcon(i) for i in range(4)], 1, 12, True, False), "dive_cut": ([dive_cut(i) for i in range(6)], 1, 17, False, False), "feather_blade_web": ([feather_blade_web(i) for i in range(10)], 1, 11, False, False),
    }


def icons():
    cloud = toxic_cloud(6, .35)
    return {"DRAGON+FLYING": sky_dragon(6).crop((128, 20, 176, 68)), "FLYING+GHOST": owl_icon(), "FLYING+POISON": cloud.crop(cloud.getbbox()), "FLYING+STEEL": falcon_icon()}
