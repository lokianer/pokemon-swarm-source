"""Four fires, drawn in the style of the world tree and the volcano: the Magma Quake (fire and ground), the Toxic Fire (fire and poison),
the Starfire (fairy and fire) and the Ember Swarm (bug and fire).

Each has a colour of its own: red magma under slate-black basalt, acid green with a violet heart, rose and gold, amber seams in coal."""
import functools, math, pathlib, random, sys
from PIL import Image

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

from fusion_art import lerp, noise, outlined, polar, ramp, smooth
from fusion_art_tree import Field, put, tidy
from fusion_art_spirits import soft, veil
from fusion_art_glow import clamp
from fusion_art_shade import stage
from fusion_art_dragons import blank, glint, mound, strand

TAU = math.tau
NONE = (0, 0, 0, 0)
FLAT = .72           # the ground is seen from above at an angle: this much as high as wide

BASALT = ramp("15121c 26222e 3c3644 5a5260 80748a")          # line, shade, body, light, rim
MAGMA = ramp("4c0810 941410 d02c0c f45c10 ff9820 ffd450 fff8c8")          # the first one is the line around it


def cut(v, cuts, tones):
    """The tone of a value: tones[0] below the first cut, the last one above the last."""
    for i, c in enumerate(cuts):
        if v < c: return tones[i]
    return tones[len(cuts)]


def grain(x, y, seed): return soft(x, y, seed) * .62 + soft(x * 2.3 + 7, y * 2.3 + 3, seed + 1) * .38


def lump(p, size, x, y, tones, big=False):
    """A clod or a drop of two or four pixels: light above, dark below."""
    put(p, size, x, y, tones[1], True); put(p, size, x, y + 1, tones[0], True)
    if big: put(p, size, x + 1, y, tones[2] if len(tones) > 2 else tones[1], True); put(p, size, x + 1, y + 1, tones[0], True)


# Magma Quake ----------------------------------------------------------------------------------------------------------------------
HIGH = (7, 12, 17, 22, 24, 22, 20, 18, 16, 13, 10, 7)
HALF = (15, 19, 23, 26, 28, 29, 29, 29, 29, 28, 26, 23)
CRATER = (0, 0, 0, 0, 7, 9, 10, 10, 10, 9, 8, 7)
SEAM = (.025, .035, .045, .055, .08, .075, .07, .065, .055, .045, .035, .03)
TONGUES = ((-3, -2.6, -8.2, 3.3), (2, 1.5, -9.4, 3.8), (5, 4.4, -6.6, 2.9), (-5, -5.0, -5.6, 2.6), (0, -.6, -7.2, 2.4))          # where it starts, how fast it flies sideways and up, how thick


@functools.lru_cache(None)
def plates(seed, n=11):
    rng = random.Random(seed); return [(rng.uniform(-1, 1), rng.uniform(.05, 1.05)) for _ in range(n)]


def magma_bulge(frame, k=1.0):
    """The ground swells to a dome of cracked crust, bursts, heavy tongues of magma fly up and run down, the crust cools and sinks."""
    w, h = round(76 * k), round(68 * k); size = (w, h); base = h - 2; cx = w / 2; high = HIGH[frame] * k; half = HALF[frame] * k; crater = CRATER[frame] * k; im, p = blank(w, h)
    hot = (0, 1, 2, 3, 4, 4, 3, 3, 2, 1, 0, 0)[frame]; seeds = plates(3); f = Field(w, h); tau = frame - 4
    for j, (off, vx, vy, thick) in enumerate(TONGUES if 0 <= tau <= 5 else ()):
        head = tau * .95 + 1.0 - j * .12; tail = max(0, tau - 2.2 - j * .2) * 1.5
        if tail >= head - .2: continue
        def at(s): return (cx + (off + vx * s) * k, base - high * .78 + (vy * s + 1.15 * s * s) * k)
        steps = [lerp(tail, head, q / 5) for q in range(6)]; thin = clamp(1.2 - tau * .12, .45, 1)
        strand(f, [at(s) for s in steps], [thick * k * thin * v for v in ((1.0, .8, .66, .6, .7, .95) if tail == 0 else (.3, .55, .7, .75, .85, .95))], j * .1, j + 1, 6)
    for side in ((-1, 1) if tau >= 1 else ()):          # what runs down the flanks
        reach = clamp((tau - .5) / 3.5) * (.86 if side < 0 else .7); pts = []
        for q in range(7):
            e = side * lerp(crater / half * .7, reach + .12, q / 6) if half else 0; pts.append((cx + e * half + side * math.sin(q * 1.7) * 1.2 * k, base - high * (1 - e * e) ** .6 + 1.5 * k + q * .5 * k))
        strand(f, pts, [2.6 * k, 2.2 * k, 2.4 * k, 1.7 * k, 2.0 * k, 1.3 * k, 1.5 * k], 1, 8 + (side > 0), 6)
    cold = max(0, frame - 8)
    for x in range(w):
        e = (x + .5 - cx) / half
        if abs(e) >= 1: continue
        top = base - high * (1 - e * e) ** .6 * (.86 + .28 * soft(x / (8 * k) + 3, 2.5, 4))
        if abs(x + .5 - cx) < crater: top += (1 - abs(x + .5 - cx) / crater) ** .7 * high * .3 + 2 * noise(x // 2, 6)
        foot = base + 1 - round(noise(x // 2, 9) * (2.8 if abs(e) > .5 else 1.9))
        for y in range(max(0, round(top)), foot + 1):
            v = (base - y) / max(1, high); best = second = 9.0; which = 0
            for i, (sx, sy) in enumerate(seeds):
                d = math.hypot((e - sx) * 1.15, v - sy) + .1 * soft(x / (3 * k), y / (3 * k), 5 + i % 3)
                if d < best: best, second, which = d, best, i
                elif d < second: second = d
            gap = second - best; seam = SEAM[frame] * (1.25 - .5 * abs(e)) * (.6 + .8 * soft(x / (6 * k), y / (6 * k), 12)); q = y - round(top)
            if gap < seam:
                u = gap / seam; glow = hot + (1 if u < .45 else 0) - (1 if abs(e) > .7 else 0)
                c = BASALT[0] if glow <= 0 else MAGMA[clamp(glow + (1 if frame == 4 and v > .5 else 0), 1, 6)] if u < .8 or hot > 2 else MAGMA[1]
            else:
                tilt = e * .9 - v * .5 + (noise(which, 3) - .5) * .9 + (soft(x / (2.5 * k), y / (2.5 * k), 7) - .5) * .5
                c = BASALT[0] if q == 0 or y >= foot else BASALT[4] if q == 1 and tilt < .5 else BASALT[3] if tilt < -.35 else BASALT[2] if tilt < .35 else BASALT[1]
            p[x, y] = c
        if crater and abs(x + .5 - cx) < crater * .8 and frame < 10:          # the mouth glows
            for y in range(round(top), min(h, round(top) + round((4 - cold * 1.5) * k))): p[x, y] = MAGMA[clamp(6 - (y - round(top)) - cold * 2 - (frame > 6), 1, 6)]
    for y in range(h):          # the magma itself
        for x in range(w):
            i = y * w + x; d = f.d[i]
            if d > 1 or y > base: continue
            r = f.r[i]; deep = -d / max(r, 1); lick = soft(x / (3 * k), y / (4 * k) - frame, 9); cool = (1 if tau >= 4 else 0) + (f.id[i] >= 8 and tau >= 3) + cold
            c = MAGMA[0] if d > 0 else MAGMA[clamp(round(1.6 + deep * 4.2 + lick * 1.4 + (r > 2.6 * k) * .6) - cool, 1, 6)]
            if cold >= 2 and f.id[i] >= 8: c = BASALT[0] if d > 0 else BASALT[1] if lick < .5 else MAGMA[1]
            p[x, y] = c
    if frame == 4:          # shards of the crust fly off
        for j in range(6):
            a = -math.pi / 2 + (j - 2.5) * .42; x, y = polar(cx, base - high, a, (9 + 5 * noise(j, 1)) * k); lump(p, size, round(x), round(y), (BASALT[0], BASALT[3], BASALT[2]), j % 2 == 0)
    for j in range(7 if 4 <= frame <= 9 else 0):          # drops
        s = tau * .9 + .5 + noise(j, 2); vx = (noise(j, 3) - .5) * 13; x = round(cx + vx * s * k); y = round(base - high * .8 + (-(7 + 4 * noise(j, 4)) * s + 1.2 * s * s) * k)
        if 1 < x < w - 2 and 1 < y < base - 2 and not p[x, y][3] and not p[x + 1, y + 1][3]: lump(p, size, x, y, (MAGMA[0], MAGMA[4 if frame < 8 else 2], MAGMA[5 if frame < 8 else 3]), j % 3 == 0)
    for j in range(5):          # clods at the foot
        x = round(cx + (noise(j, 21) - .5) * 2.3 * half); y = base - (j % 2)
        if 1 < x < w - 2 and frame > 0 and abs(x - cx) > half * .7: lump(p, size, x, y, (BASALT[0], BASALT[3], BASALT[2]), j % 2 == 0)
    return tidy(im)


@functools.lru_cache(None)
def floes(size, seed):
    """Floes of very different size: for every spot the floe it belongs to, how far it lies from the edge of that floe and from the middle."""
    w, h = size; mx, my = w / 2, h / 2; rng = random.Random(seed); pts = []
    for j in range(46):
        a = rng.uniform(0, TAU); far = rng.uniform(0, 1) ** .7; big = rng.choice((2, 4, 7, 11, 16, 22)) * (1 - .45 * far)
        pts.append((mx + math.cos(a) * far * 98, my + math.sin(a) * far * 68, big))
    out = []
    for y in range(h):
        for x in range(w):
            best = second = 1e9; which = 0; bend = (soft(x / 9, y / 7, seed) - .5) * 7 + (soft(x / 3.2, y / 2.6, seed + 1) - .5) * 3
            for i, (sx, sy, big) in enumerate(pts):
                d = math.hypot(x + .5 - sx, (y + .5 - sy) / FLAT) - big
                if d < best: best, second, which = d, best, i
                elif d < second: second = d
            ell = math.hypot((x + .5 - mx) / 86, (y + .5 - my) / 61) + max(0, abs(x + .5 - mx) / mx - .86, abs(y + .5 - my) / my - .86) * 5 + (soft(x / 26 + seed, y / 19, seed + 2) - .5) * .56 + (soft(x / 8, y / 6, seed + 3) - .5) * .2
            out.append((which, second - best + bend, ell))
    return out


DRIFT = ((0, 0), (1, 0), (0, 1))


def magma_web(frame, size=(208, 150), seed=6):
    """Wide floes of dark crust drift on red magma, which is brightest in the middle."""
    w, h = size; grown, beat, fade = stage(frame, 5, 3); field = floes(size, seed); im, p = blank(w, h); reach = min(1.0, grown) * .98 + .04
    heat = 1.2 if beat is None and not fade else (1.0, 1.14, 1.06)[beat] if not fade else (.5, .2)[fade - 1]
    for y in range(h):
        for x in range(w):
            which, gap, ell = field[y * w + x]
            if ell > reach: continue
            mx, my = DRIFT[(beat + which) % 3] if beat is not None and noise(which, 5) < .6 else (0, 0)
            if mx or my:
                sx, sy = x - mx, y - my; other = field[sy * w + sx] if 0 <= sx < w and 0 <= sy < h else (-1, 0, 0)
                gap = other[1] if other[0] == which else -1
            rim = reach - ell; wide = (2.2 + 5.5 * clamp(1 - ell * 1.1) + 3 * soft(x / 17, y / 13, seed + 9)) * (1.12 if beat is None and not fade else 1)
            if rim < .035 + .03 * soft(x / 4, y / 3, 15):
                if fade == 2: continue
                p[x, y] = BASALT[0] if rim < .02 or noise(x // 2, y // 2, 3) < .5 else BASALT[1]; continue          # the scorched rim
            if gap < wide:          # magma
                if fade == 2 and (gap > wide * .3 or soft(x / 9, y / 7, 31) < .45): continue
                u = clamp(gap / wide, 0, 1); flow = grain(x / 13 + (beat or 0) * .5, y / 9, 22)
                v = (1 - ell) * 1.05 * heat + (flow - .5) * .7 - u * u * .45 + (.25 if gap < 0 else 0)
                p[x, y] = cut(v, (.08, .26, .46, .68, .9, 1.12), MAGMA) if u < .88 or v > .5 else MAGMA[0]
            else:
                inner = gap - wide - (1.5 if fade == 2 else 0)
                if inner < 0 or (fade == 2 and noise(which, 33) < .4): continue
                lit = field[max(0, (y - 1) * w + max(0, x - 1))][1] < wide + (1 if not (mx or my) else 9); tex = soft(x / 5, y / 3.5, 40 + which % 5)
                c = BASALT[0] if inner < 1 else BASALT[4] if lit and inner < 2.6 else BASALT[3] if inner < 4.5 + 4 * tex and tex > .42 else BASALT[1] if tex < .3 else BASALT[2]
                if abs(soft(x / 8, y / 6, 50 + which) - .5) < .028 and inner > 3: c = MAGMA[1] if heat < 1.1 else MAGMA[2]          # a crack that glows
                if inner < 2.2 and heat > 1.2 and not lit: c = MAGMA[1]
                p[x, y] = c
    return tidy(im, 3)


# Toxic Fire -----------------------------------------------------------------------------------------------------------------------
ACID = ramp("0c3410 1a6c14 44b818 98ec24 dcff70 f8ffd0")          # line, edge, body, light, bright, core
VIO = ramp("1c0a30 4c1488 9030cc d870f4 f8c8ff")
SOOT = (30, 14, 44)
RUST = ramp("28120c 54220e 8c3a14 bc5c20 e08c40")
TIN = ramp("1c1c28 4c5060 8088a0 c0c8d8")


def lick(p, size, x, y, high, wide, lean, tones):
    """A small flame that stands on (x, y). tones: edge, body, light, core."""
    for q in range(high):
        u = q / high; half = wide / 2 * ((u / .22) ** .5 * .9 + .1 if u < .22 else ((1 - u) / .78) ** .85); cx = x + lean * u * u * high * .3 + math.sin(q * .8 + lean * 3 + x) * (.5 + wide * .12) * u
        for i in range(math.floor(cx - half - 1), math.ceil(cx + half + 1) + 1):
            d = abs(i + .5 - cx) - half
            if d < .7: put(p, size, i, y - q, tones[0] if d > -.3 else tones[3] if u < .3 and d < -1.3 else tones[2] if u < .6 and d < -.6 else tones[1], True)
    put(p, size, round(x + lean * high * .3), y - high, tones[0], True)


def curl(p, size, cx, cy, r, start, sweep, colour, thick=1.1, keep=True):
    """A curl of smoke: a piece of a ring that gets thinner towards its end."""
    for y in range(int(cy - r - 2), int(cy + r + 3)):
        for x in range(int(cx - r - 2), int(cx + r + 3)):
            dx, dy = x + .5 - cx, y + .5 - cy; u = ((math.atan2(dy, dx) - start) % TAU) / sweep
            if u <= 1 and abs(math.hypot(dx, dy) - r) < thick * (1.15 - .7 * u) and 0 <= x < size[0] and 0 <= y < size[1] and (not keep or not p[x, y][3]): p[x, y] = colour


FLARE = (.36, .7, 1.06, .88, .8, .9, 1.08, .92, .8, .6, .38, .2)


def toxic_flame(frame, k=1.0):
    """A tall licking flame of acid green with a violet heart, narrow at the foot. Its tips turn to black-violet smoke."""
    w, h = round(48 * k), round(80 * k); size = (w, h); g = FLARE[frame]; f = Field(w, h); heart = Field(w, h); cx = w / 2; im, p = blank(w, h); dying = max(0, frame - 8)
    sway = math.sin(frame * 2.2) * 3 * k; tall = 66 * k * g; fat = (1 - .2 * dying) * (.8 + .2 * g)
    def at(u, off=0.0): return (cx + off * k + sway * u * u + math.sin(u * 4.6 + frame * 1.9) * 3.4 * k * u, h - 1 - tall * u)
    strand(f, [at(0), at(.1, .6), at(.28, -1), at(.48, 1), at(.68, -1), at(.88, .5), at(1)], [1.4 * k, 4.6 * k * fat, 8.6 * k * fat, 7.4 * k * fat, 4.6 * k * fat, 2.2 * k, .4], 0, 1, 9)
    for j, (u0, side, top, thick) in enumerate(((.3, -1, .84, 4.0), (.4, 1, .93, 3.6), (.18, 1, .56, 3.0))[:3 - dying]):          # tongues beside the tip
        s = side * (1 + .3 * math.sin(frame * 2.6 + j * 2)); a = at(u0, side * 3.5); u1 = top * (.9 + .1 * math.sin(frame * 3.1 + j)); b = at(u1, s * 9.5 * fat)
        strand(f, [a, at(lerp(u0, u1, .4), s * 8.5 * fat), at(lerp(u0, u1, .75), s * 10.5 * fat), b], [thick * k * fat, thick * k * .9 * fat, thick * k * .55, .4], 0, 1, 9)
    if dying < 3:          # the heart: a flame inside the flame, with tongues of its own
        top = .56 - .1 * dying + .05 * math.sin(frame * 2.9); strand(heart, [at(.05), at(.15, .4), at(.28, -.8), at(top * .8, .8), at(top, -.4)], [.8 * k, 2.7 * k * fat, 3.3 * k * fat, 1.5 * k, .4], 0, 1, 8)
        for side, u0, u1, reach in ((-1, .16, .43, 4.6), (1, .2, .36, 4.2)):
            u1 += .05 * math.sin(frame * 2.3 + side); strand(heart, [at(u0, side * 1.5), at(lerp(u0, u1, .5), side * reach * fat), at(u1, side * (reach + 1.2) * fat)], [1.9 * k * fat, 1.5 * k * fat, .4], 0, 1, 6)
    for y in range(h):
        for x in range(w):
            i = y * w + x; d = f.d[i]
            if d > 1: continue
            torn = soft(x / (2.6 * k), (y + frame * 9 * k) / (4.6 * k), 5); u = (h - 1 - y) / max(1, tall); smoke = u - (.7 + .16 * soft(x / (5 * k), frame * .7, 6)) + dying * .12
            if smoke > 0 and dying < 2:          # the tips are smoke
                if torn < .3 + smoke * .9: continue
                p[x, y] = veil(SOOT, 255) if d > -.4 or smoke < .05 else veil(VIO[0], 255) if torn > .62 else veil(SOOT, 170); continue
            if d > -1.6 and torn < .18 + .1 * dying and u > .12: continue
            deep = -d + torn * 1.5 - max(0, u - .45) * 4
            c = ACID[0] if d > 0 else ACID[1] if deep < 1.3 else ACID[2] if deep < 2.7 else ACID[3] if deep < 4.3 else ACID[4] if deep < 6.2 else ACID[5]
            if frame in (2, 6) and d <= 0 and deep > 1.3: c = ACID[min(5, ACID.index(c) + 1)]
            hd = heart.d[i]
            hd += (.5 - torn) * 1.6
            if hd <= 0 and d < -1.6: c = VIO[2] if hd > -.9 else VIO[3] if hd > -2.2 else VIO[4]
            p[x, y] = c
    for j in range(4 if 0 < frame < 11 else 0):          # sparks of poison
        q = (frame + j * 2) % 5; x = round(cx + (noise(j, 2) - .5) * 30 * k + q * (noise(j, 3) - .5) * 4); y = round(h - (14 + 44 * noise(j, 4) * g + q * 4) * k)
        if 1 < x < w - 2 and 1 < y < h - 1 and not p[x, y][3]: glint(p, size, x, y, False, (ACID[0], ACID[3], ACID[5]) if q < 3 else (VIO[0], VIO[2], VIO[3]))
    for q in range(2 if 0 < frame else 0):          # and curls of smoke above
        age = (frame + q * 2) % 4; r = (2.6 + age * .9) * k; x, y = at(1); x += (q * 2 - 1) * (3 + age) * k; y -= (1 + age * 3 + q * 2) * k
        if y - r > 1: curl(p, size, x, y, r, (frame * 1.3 + q * 2.6) % TAU, 4.6 - age * .5, veil(SOOT, (255, 255, 170, 110)[age]), 1.3 * k ** .5)
    return tidy(im)


def chem_barrel(frame):
    """A rusty barrel rolls to the right, seen from its end. Green liquid slops out of it and burns."""
    w, h = 40, 44; size = (w, h); im, p = blank(w, h); turn = frame * TAU / 6; hop = (0, -1, -2, -1, 0, 0)[frame]; fx, fy = 22.5, 29.5 + hop; long = 8; R = 9.6
    for y in range(h):
        for x in range(w):
            px, py = x + .5 - fx, y + .5 - fy; front = math.hypot(px, py * 1.04)
            if front <= R:          # the lid that faces us
                a = math.atan2(py, px) - turn; ux, uy = math.cos(a) * front, math.sin(a) * front; blot = soft(ux / 3.2 + 9, uy / 3.2 + 9, 3)
                c = RUST[0] if front > R - 1 else TIN[2] if front > R - 2.1 and px + py < 2 else RUST[1] if front > R - 2.1 else RUST[4] if blot > .74 else RUST[3] if blot > .5 else RUST[2] if blot > .26 else RUST[1]
                if front < R - 2.1 and px + py > 5.5 + blot * 2: c = RUST[1] if c != RUST[1] else RUST[0]          # the shade below
                if math.hypot(ux - 4.6, uy) < 1.5: c = RUST[0]          # the bung, where the liquid comes out
                elif abs(uy) < .55 and -6 < ux < 1.5: c = RUST[1]
                p[x, y] = c; continue
            s = clamp(-py / long) if abs(px) < R + 1 else 0; best = None          # the side: the lid pushed back and up
            for q in range(long * 2 + 1):
                sy = -q / 2; d = math.hypot(px, (py - sy) * 1.04)
                if d <= R: best = (q / (long * 2), d); break
            if best is None: continue
            s, d = best; back = math.hypot(px, (py + long) * 1.04); a = math.acos(clamp(px / R, -1, 1)) + turn; blot = soft(a * 2.2 % (TAU * 2.2) , s * 3, 6)
            c = RUST[0] if back > R - 1 and py < -long else RUST[4] if px < -3 and blot > .55 else RUST[3] if px < 2 else RUST[2] if px < 6 or blot > .6 else RUST[1]
            if any(abs(s - v) < .09 for v in (.3, .78)): c = TIN[3] if px < -4 else TIN[2] if px < 3 else TIN[1]          # hoops
            elif any(.09 <= s - v < .2 for v in (.3, .78)): c = RUST[1]
            if math.sin(a * 3) > .93 and c in (RUST[2], RUST[3]): c = RUST[1]
            p[x, y] = c
    im = outlined(im, RUST[0]); p = im.load(); bung = (fx + math.cos(turn) * 4.6, fy + math.sin(turn) * 4.6); f = Field(w, h)
    for j in range(3): q = (frame + j * 2) % 6; f.stamp(bung[0] - 1.5 - q * 1.7, bung[1] + .6 * q * q * .5 + j, 1.7 - q * .16, 0, 0, 1)          # it slops out in drops
    for j in range(3): f.stamp(12 - j * 4.4 + (frame * 1.5) % 4.4 - 2, 41.2 - (j % 2) * .7, 2.6 - j * .5, 0, 0, 2)          # and lies behind
    for y in range(h):
        for x in range(w):
            d = f.d[y * w + x]
            if d > 1 or (p[x, y][3] and f.id[y * w + x] == 2): continue
            p[x, y] = ACID[0] if d > 0 else ACID[5] if d < -1.2 else ACID[4] if d < -.5 else ACID[2]
    for j, (x, y, high, wide) in enumerate(((13, 21 + hop, 13, 6), (19, 13 + hop, 10, 5), (25, 11 + hop, 6, 3.6), (8, 40, 7, 4.4))):          # the flames blow back
        tall = round(high * (.72 + .5 * noise(j, frame, 4))); lean = -1.5 - .5 * noise(j, frame, 5); lick(p, size, x - (frame + j) % 2, y, tall, wide, lean, FIRE)
        tx, ty = round(x + lean * tall * .3), y - tall
        if j < 3:
            for i, q, c in ((0, 0, VIO[2]), (-1, -1, VIO[1]), (-2, -2, veil(SOOT, 255)), (-1, -2, veil(SOOT, 255)), (-3, -3, veil(SOOT, 170)), (-3, -4, veil(SOOT, 170))): put(p, size, tx + i, ty + q, c, True)
    return tidy(im)


PUFFS = ((.3, .5, 1.0), (1.3, .6, .85), (2.2, .5, .95), (3.3, .62, .8), (4.2, .52, 1.0), (5.3, .6, .86), (.9, .2, .9), (3.9, .16, .8))          # where, how far out, how big
SWELL = (.3, .6, .86, 1.0, 1.1, 1.18, 1.25, 1.3, 1.34)
WISPS = ((-15, -7, 9, 2.2, 1), (13, -15, 6.5, 5.6, -1), (14, 9, 5, .6, 1), (-5, 14, 3.6, 3.6, -1))          # where a curl of smoke is, its radius, where it begins, which way it winds


def wisp(p, size, cx, cy, r, start, sweep, way, thick, tones, tear, seed):
    """A thick torn curl of smoke that thins towards its end. tones: line, shade, body, light."""
    box = r + thick * 1.3 + 2
    for y in range(max(0, int(cy - box)), min(size[1], int(cy + box) + 1)):
        for x in range(max(0, int(cx - box)), min(size[0], int(cx + box) + 1)):
            dx, dy = (x + .5 - cx) * way, y + .5 - cy; u = ((math.atan2(dy, dx) - start) % TAU) / sweep
            if u > 1: continue
            wide = thick * (1.0 - .72 * u) * (.8 + .4 * soft(u * 5, seed, 3)) * min(1, (u / .16) ** .6 + .12); far = math.hypot(dx, dy) - r; d = abs(far) - wide; torn = soft(x / 3.1, y / 3.1, seed)
            if d > .8 or torn < tear * (.6 + u): continue
            p[x, y] = tones[0] if d > -.3 else tones[3] if far < -wide * .2 and torn > .5 and d < -1 else tones[1] if far > wide * .3 else tones[2]


def barrel_blast(frame):
    """The barrel bursts: a round ball of green fire with a violet heart, which breaks open into torn curls of smoke. Rusty staves and hoops fly."""
    w, h = 72, 72; size = (w, h); cx, cy = 36, 39; im, p = blank(w, h); far = SWELL[frame] * 24; f = Field(w, h)
    for j, (a, out, big) in enumerate(PUFFS if frame < 6 else ()):
        a += (noise(j, 9) - .5) * .5; reach = out * far; r = big * (4.5, 7.5, 9.5, 10.5, 10.5, 9)[frame]; f.stamp(cx + math.cos(a) * reach, cy + math.sin(a) * reach * .9, r, 0, 0, 1)
    opened = (0, 0, 0, 0, .3, .62)[frame] if frame < 6 else 1
    for y in range(h):
        for x in range(w):
            i = y * w + x; d = f.d[i]
            if d > 1: continue
            dx, dy = x + .5 - cx, y + .5 - cy; r = math.hypot(dx, dy); boil = grain(x / 5.5, y / 5.5 - frame * .9, 8); torn = soft(x / 2.8, y / 2.8 + frame * 2, 5)
            if d > -2 and torn < .2: continue
            if opened and boil < opened * .62 and d < -1: continue          # it breaks open in ragged holes
            inside = 1 - r / (far * 1.05); v = inside * 1.25 + (-d) * .09 + (boil - .5) * .7 + (.35 if frame == 1 else 0) - opened * .3
            shade = (dx + dy) * .03 + (.5 - boil) * .8          # violet on the side away from the light
            c = ACID[0] if d > 0 else ACID[cut(v, (.2, .5, .82, 1.08), (1, 2, 3, 4, 5))]
            if frame == 0: c = ACID[0] if d > 0 else ACID[5] if d < -1.5 else ACID[4]
            elif d <= 0 and v < .5 and shade > .25: c = VIO[1] if v < .2 or d > -1 else VIO[2]
            elif d < -1.5 and r < far * .45 and boil > .47: c = VIO[4] if frame == 1 else VIO[3] if boil > .56 else VIO[2]          # the heart
            if opened and d <= 0 and boil < opened * .62 + .07: c = VIO[0]
            p[x, y] = c
    for j, (ox, oy, r, start, way) in enumerate(WISPS if frame >= 5 else ()):          # the curls it breaks into
        age = frame - 4; grow = (.55, .8, 1, 1.12, 1.2)[age]; tones = ((VIO[0], ACID[1], ACID[3], ACID[4]), (VIO[0], VIO[1], ACID[2], ACID[3]), (VIO[0], VIO[1], VIO[2], ACID[2]), (veil(SOOT, 255), VIO[0], VIO[1], VIO[2]), (veil(SOOT, 170), veil(SOOT, 170), veil(VIO[0], 170), veil(VIO[1], 170)))[age]
        if age == 1 and j > 1: continue
        wisp(p, size, cx + ox * grow, cy + oy * grow - age * 1.6, r * grow, start + age * .5 * way, 4.9 - age * .35, way, (3.6, 3.9, 3.7, 3.2, 2.6)[age] * (.75 + r / 20), tones, (0, .12, .2, .26, .32)[age], 11 + j)
    s = frame + .7
    for j in range(5):          # staves
        a = j * 1.26 + .5; speed = 4.4 + 1.5 * noise(j, 1); x = cx + math.cos(a) * speed * s; y = cy + math.sin(a) * speed * s * .8 - 3.0 * s + .3 * s * s; spin = a + frame * (1.0 + noise(j, 2)) * (1 if j % 2 else -1); half = 4
        if frame == 0: continue
        for q in range(-6, 7):
            u = q / 6; bx = x + math.cos(spin) * half * u - math.sin(spin) * (1 - u * u) * 1.3; by = y + math.sin(spin) * half * u + math.cos(spin) * (1 - u * u) * 1.3
            for i, c in ((-1, RUST[4] if j % 2 else RUST[3]), (0, RUST[2]), (1, RUST[0])): put(p, size, round(bx), round(by) + i, c, True)
    for j in range(2 if frame else 0):          # hoops
        a = (2.6, 5.8)[j]; speed = (4.2, 3.7)[j]; x = cx + math.cos(a) * speed * s; y = cy + math.sin(a) * speed * s * .7 - 3.6 * s + .36 * s * s; flat = .35 + .5 * abs(math.sin(frame * .7 + j * 2)); tilt = .5 + frame * .4 * (1 - 2 * j)
        for q in range(48):
            t = q / 48 * TAU; ex, ey = math.cos(t) * 5.2, math.sin(t) * 5.2 * flat; bx = round(x + ex * math.cos(tilt) - ey * math.sin(tilt)); by = round(y + ex * math.sin(tilt) + ey * math.cos(tilt))
            put(p, size, bx, by + 1, RUST[0], True)
        for q in range(48):
            t = q / 48 * TAU; ex, ey = math.cos(t) * 5.2, math.sin(t) * 5.2 * flat; bx = round(x + ex * math.cos(tilt) - ey * math.sin(tilt)); by = round(y + ex * math.sin(tilt) + ey * math.cos(tilt))
            put(p, size, bx, by, TIN[3] if math.sin(t) < -.3 else RUST[3] if math.sin(t) < .5 else TIN[1], True)
    return tidy(im)


BLOBS = ((-6, 2, 31), (-44, -12, 20), (40, 14, 25), (-18, 34, 15), (22, -30, 16), (-72, 10, 14), (72, -10, 14), (56, 38, 11), (-50, 36, 10), (-30, -38, 10), (50, -36, 9), (86, 20, 7), (-88, -14, 7), (6, 52, 8), (-4, -54, 7))


@functools.lru_cache(None)
def puddles(size, grown, seed):
    """How much liquid lies at each spot: more than 1 is puddle. Round pools of very different size with necks between them."""
    w, h = size; mx, my = w / 2, h / 2; out = []; live = []
    for bx, by, r in BLOBS:
        far = math.hypot(bx / 84, by / 50); k = clamp((grown * 1.25 - far) * 2.6)
        if k > 0: live.append((mx + bx, my + by, (r * k) ** 2))
    for y in range(h):
        for x in range(w):
            wob = (soft(x / 9, y / 7, seed) - .5) * 6; wab = (soft(x / 8, y / 6, seed + 4) - .5) * 4; v = 0.0
            for bx, by, rr in live: q = rr / ((x + .5 + wob - bx) ** 2 + ((y + .5 + wab - by) / FLAT) ** 2 + 1); v += q * q
            out.append(v)
    return out


FIRE = (ACID[0], ACID[2], ACID[4], ACID[5])


def chem_web(frame, size=(200, 144), seed=4):
    """Burning green puddles that run into each other. Violet lies on them like oil, low flames stand at their rims."""
    w, h = size; grown, beat, fade = stage(frame, 4, 4); field = puddles(size, min(1.0, grown), seed); im, p = blank(w, h); level = (1, 1.8, 5)[fade]; b = beat or 0; rims = []
    def at(x, y): return field[min(h - 1, max(0, y)) * w + min(w - 1, max(0, x))] / level
    for y in range(h):
        for x in range(w):
            v = field[y * w + x] / level
            if v < 1: continue
            up = at(x - 2, y - 2); down = at(x + 3, y + 2); swirl = soft(x / 9 + b * .4, y / 6, 10)
            if min(at(x - 1, y), at(x + 1, y), at(x, y - 1), at(x, y + 1)) < 1: c = ACID[0]; rims.append((x, y))
            elif fade == 2: c = ACID[2] if up < 1 else VIO[0] if swirl < .4 else ACID[1]
            elif grown < 9 and v < 2.2: c = ACID[4]          # it spreads, bright at the front
            elif up < 1: c = ACID[4] if swirl > .3 else ACID[3]          # light on the rim that faces it
            elif down < 1: c = ACID[1]
            elif at(x + 10, y + 7) < 1 and at(x + 4, y + 3) >= 1 and swirl > .22: c = VIO[2] if swirl > .5 else VIO[1]          # the oil lies in bows along the far rim
            elif at(x - 6, y - 4) < 1 and at(x - 4, y - 3) >= 1 and swirl > .55: c = ACID[3]
            else: c = ACID[3] if swirl > .8 else VIO[1] if swirl < .16 and not fade else ACID[2]
            p[x, y] = c
    for x, y in rims:          # low flames at the rims
        if x % 6 == (y // 3 * 2) % 6 and noise(x // 6, y // 3, seed) < (.75 if at(x, y + 3) >= 1 else .2) and fade < 2:
            high = round((5 + 8 * noise(x // 6, y // 3, (b + x // 6) % 4, 3)) * (.6 if fade else 1) * (.7 if grown < 9 else 1)); lick(p, size, x, y + 1, high, 3.4 + noise(x, y, 5) * 2.4, (noise(x, b, 4) - .5) * 1.8, (ACID[0], ACID[3], ACID[4], ACID[5]))
            if high > 7 and noise(x, y, 6) < .6: put(p, size, x, y - high - 2, veil(SOOT, 170), True); put(p, size, x + 1, y - high - 3, veil(SOOT, 170), True); put(p, size, x + 1, y - high - 2, veil(VIO[1], 170), True)
    return tidy(im, 3)


# Starfire -------------------------------------------------------------------------------------------------------------------------
ROSE = ramp("641038 b02858 ec5070 ff8c80 ffc478 ffe8a4 fffbe8")          # line, deep rose, rose, salmon, gold, pale gold, white
SPARK = (ROSE[0], ROSE[4], ROSE[6])


SHINE = ramp("6c0c44 c41c64 ff5a58 ffa244 ffd65c fff2b0 ffffff")          # line, magenta, orange-rose, orange, gold, pale gold, white
POINTS = (10.5, 8.2, 9.6, 7.6, 9.0)          # the five points are not alike
TAILS = ((0, 37, 2.5, 0), (-1, 28, 2.0, 1.9), (1, 23, 1.9, 3.7))          # which side, how long, how wide, where its wave begins


def star_shape(turn, scale):
    pts = []
    for j in range(10): a = turn - math.pi / 2 + j * TAU / 10; r = (POINTS[j // 2] if j % 2 == 0 else 3.9) * scale; pts.append((math.cos(a) * r, math.sin(a) * r))
    return pts


def within(poly, x, y):
    hit = False
    for (ax, ay), (bx, by) in zip(poly, poly[1:] + poly[:1]):
        if (ay > y) != (by > y) and x < ax + (y - ay) / (by - ay) * (bx - ax): hit = not hit
    return hit


def star_glint(p, size, x, y, tones=(SHINE[1], SHINE[4], SHINE[6])):
    """A glint in the shape of a star: four rays, the upright ones longer."""
    for i, j, c in ((0, -2, tones[1]), (0, 2, tones[1]), (-2, 0, tones[0]), (2, 0, tones[0]), (0, -1, tones[2]), (0, 1, tones[2]), (-1, 0, tones[1]), (1, 0, tones[1]), (0, 0, tones[2]), (0, -3, tones[0]), (0, 3, tones[0])): put(p, size, x + i, y + j, c, True)


def fire_star(direction, frame):
    """A falling star with five glowing points of rose and gold. Three fine flames trail behind it, sparks between them."""
    w, h = 56, 56; size = (w, h); a = direction * TAU / 8; ca, sa = math.cos(a), math.sin(a); hx, hy = 28 + ca * 15, 28 + sa * 15; im, p = blank(w, h)
    turn = (0, .17, .32, .15)[frame] + a; beat = (1, .93, 1, .9)[frame]; shapes = [star_shape(turn, beat * q) for q in (1, .74, .5)]
    for y in range(h):          # the tail first, the star lies on it
        for x in range(w):
            dx, dy = x + .5 - hx, y + .5 - hy; u = dx * ca + dy * sa; v = -dx * sa + dy * ca
            if u > -3: continue
            for side, long, wide, phase in TAILS:
                t = (-u - 3) / long
                if t >= 1: continue
                mid = side * (3.4 + 6.2 * t ** .8) + math.sin(t * 7 + phase - frame * TAU / 4) * (1.1 + 1.6 * t); val = 1 - abs(v - mid) / (wide * (1 - t) ** .8 + .45)
                if val <= 0 or soft(u / 4 + frame * 1.7, side * 5 + 2, 4) < .2 * t: continue
                if val > .42: c = SHINE[5] if t < .12 else SHINE[4] if t < .34 else SHINE[3] if t < .56 else SHINE[2] if t < .8 else SHINE[1]
                else: c = SHINE[2] if t < .3 else SHINE[1] if t < .78 else veil(SHINE[1], 170)
                p[x, y] = c; break
    star, sp = blank(w, h)
    for y in range(max(0, int(hy - 12)), min(h, int(hy + 13))):
        for x in range(max(0, int(hx - 12)), min(w, int(hx + 13))):
            dx, dy = x + .5 - hx, y + .5 - hy; r = math.hypot(dx, dy)
            if r < 2.7 or within(shapes[2], dx, dy): sp[x, y] = SHINE[6]
            elif r < 3.8 or within(shapes[1], dx, dy): sp[x, y] = SHINE[5] if r < 4.6 else SHINE[4]
            elif within(shapes[0], dx, dy): sp[x, y] = SHINE[4] if r < 4.8 else SHINE[3] if r < 6.8 else SHINE[2]
    im.alpha_composite(outlined(star, SHINE[0])); p = im.load()
    for j in range(4):          # sparks between the flames
        t = ((frame + j * 1.3) % 4) / 4 * .62 + .2; side = ((j % 2) * 2 - 1) * (2.2 + 4 * t) * (.5 if j < 2 else 1.9) ; x = round(hx - ca * (36 * t + 3) - sa * side); y = round(hy - sa * (36 * t + 3) + ca * side)
        if 3 < x < w - 4 and 3 < y < h - 4 and not p[x, y][3] and not p[x + 1, y][3] and not p[x - 1, y][3]:
            if (j + frame) % 4 == 0: star_glint(p, size, x, y)
            else: glint(p, size, x, y, False, (SHINE[1], SHINE[4], SHINE[6]))
    return tidy(im)


PETALS = ((.1, 18, 1.0, 1), (1.05, 12.5, .85, -1), (1.8, 16.5, 1.0, 1), (2.75, 11.5, .8, 1), (3.6, 18.5, 1.05, -1), (4.5, 13.5, .9, 1), (5.4, 15.5, .95, -1),
          (.6, 9.5, .78, -1), (2.3, 10.5, .8, 1), (3.2, 8.5, .7, -1), (4.1, 10.5, .78, 1), (5.9, 9.5, .75, 1))          # where, how long, how broad, which way it bends
BLOOM = (.36, .64, .88, 1.0, 1.06, 1.12, 1.18, 1.24)


def starfire_burst(frame, k=1.0):
    """Fire that blooms like a flower: layers of licking petals, gold within and magenta at the edge, around a white heart. Then it opens in the middle and only glowing rims stay."""
    w, h = round(64 * k), round(64 * k); size = (w, h); cx, cy = w / 2, h / 2 + k; g = BLOOM[frame] * k; f = Field(w, h); im, p = blank(w, h); gone = max(0, frame - 4)
    for j, (a, long, broad, bend) in enumerate(PETALS):
        if gone and j >= 7 and (gone > 1 or j % 2): continue
        a += .12 * math.sin(frame * 1.3 + j); far = long * g * 1.3; start = far * (0, .3, .5, .68)[gone] * (.8 + .4 * noise(j, 3)); thin = (1, .92, .8, .62)[gone]; lash = bend * (.05 + .28 * (frame % 2))
        pts = [polar(cx, cy, a + bend * (.02 + .2 * (q / 3) ** 2) + lash * (q / 3) ** 3, lerp(start, far, q / 3)) for q in range(4)]
        strand(f, pts, [(1.2 if gone else .7) * k * thin, 3.7 * broad * k * thin * min(1, g / k + .2), 3.0 * broad * k * thin, .4], (j < 7) * .1 + j * .01, j + 1, 8)
    for y in range(h):
        for x in range(w):
            i = y * w + x; d = f.d[i]
            if d > 1: continue
            t = f.t[i] / 100; kind = f.id[i]; torn = soft(x / (2.6 * k), y / (2.6 * k) + frame * 2, 5 + kind % 3)
            if torn < .14 + gone * .07 and d > -1.8 * k: continue
            if gone:          # only the rims still glow
                if d < -1.7 * k - (.9 * k if gone == 1 and t < .6 else 0): continue
                p[x, y] = SHINE[0] if d > 0 and gone < 3 else SHINE[1] if d > 0 else SHINE[cut(1 - t + (torn - .5) * .5 - gone * .12, (.1, .36, .62), (2, 3, 4, 5))] if d > -1 * k or gone == 1 else SHINE[5]; continue
            v = 1.16 - t * 1.05 + (-d) * .1 / k + (torn - .5) * .3 + (.25 if kind > 7 else 0)
            c = SHINE[0] if d > 0 else SHINE[1] if d > -.9 and v < .6 else SHINE[cut(v, (.12, .34, .58, .84, 1.12), (1, 2, 3, 4, 5, 6))]
            p[x, y] = c
    r0 = (4.2, 5.6, 6.2, 6.0, 5.2, 0, 0, 0)[frame] * k          # the heart
    for y in range(int(cy - r0 - 2), int(cy + r0 + 3)):
        for x in range(int(cx - r0 - 2), int(cx + r0 + 3)):
            r = math.hypot(x + .5 - cx, y + .5 - cy) + (soft(x / 2, y / 2, frame) - .5) * 1.6
            if r < r0 and 0 <= x < w and 0 <= y < h: p[x, y] = SHINE[6] if r < r0 - 1.6 * k else SHINE[5] if r < r0 - .5 * k else SHINE[4]
    for j in range(8 if frame > 1 else 0):          # sparks between the petals
        a = j * .8 + .45; far = (11 + frame * 2.5 + 5 * noise(j, 6)) * k; x, y = polar(cx, cy, a, far); x, y = round(x), round(y)
        if 3 < x < w - 4 and 3 < y < h - 4 and not p[x, y][3] and not p[x - 1, y][3] and not p[x + 1, y][3]:
            if (j + frame) % 3 == 0 and k == 1: star_glint(p, size, x, y)
            else: glint(p, size, x, y, False, (SHINE[1], SHINE[4], SHINE[6]))
    return tidy(im)


BLAZE = (SHINE[0], SHINE[2], SHINE[4], SHINE[6])
PYRES = ((-46, -6, 24, 9), (-33, 3, 15, 6.5), (-58, 7, 11, 5.5), (32, -22, 19, 8), (45, -13, 12, 6), (12, 28, 27, 10), (28, 34, 14, 7), (66, 14, 16, 7))          # groups of flames: where, how high, how broad


@functools.lru_cache(None)
def ember_bed(size, seed):
    """One wide bed of embers: how far out each spot lies and how the glow drifts over it in long soft bands."""
    w, h = size; mx, my = w / 2, h / 2; out = []
    for y in range(h):
        for x in range(w):
            ell = math.hypot((x + .5 - mx) / 94, (y + .5 - my) / 64) + (soft(x / 30 + seed, y / 13, seed) - .5) * .5 + (soft(x / 9, y / 5, seed + 1) - .5) * .16
            ell += max(0, abs(x + .5 - mx) / mx - .9, abs(y + .5 - my) / my - .88) * 4
            out.append((ell, [grain((x + q * 5) / 34 + math.sin(y / 15 + seed) * .5, y / 8.5, seed + 2) for q in range(4)]))
    return out


def starfire_web(frame, size=(200, 144), seed=5):
    """A wide bed of glowing embers, rose and gold: the glow lies on it in long soft drifts, a few flames stand in it in groups, glints like stars."""
    w, h = size; grown, beat, fade = stage(frame, 4, 4); bed = ember_bed(size, seed); im, p = blank(w, h); reach = min(1.0, grown) * .98 + .03; b = beat or 0; mx, my = w / 2, h / 2
    for y in range(h):
        for x in range(w):
            ell, drifts = bed[y * w + x]
            if ell > reach: continue
            v = drifts[b] * 1.25 + (1 - ell / reach) * .42 - .34 - fade * .16 + (.14 if grown < 9 and ell > reach - .2 else 0)
            if v < .26: continue
            cell = (x // 2, (y + (x // 2) % 2) // 2); coal = noise(*cell, seed)
            if coal < .07 + max(0, v - .4) * .5 and fade < 2:          # an ember: a point of light on a dark one
                hot = noise(*cell, b, 4); p[x, y] = (SHINE[6] if hot > .7 else SHINE[5]) if (y + (x // 2) % 2) % 2 == 0 else SHINE[3 if v > .62 else 1]; continue
            p[x, y] = veil(SHINE[0], 170) if v < .31 else veil(SHINE[1], 170) if v < .46 or fade == 2 else SHINE[1] if v < .52 else SHINE[2] if v < .68 else SHINE[3] if v < .84 or fade else SHINE[4]
    for j, (ox, oy, high, wide) in enumerate(sorted(PYRES, key=lambda q: q[1])):          # a few flames, in groups
        if math.hypot(ox / 94, oy / 64) > reach - .12 or fade == 2 or (fade and j % 2): continue
        x, y = round(mx + ox), round(my + oy); tall = round(high * (.78 + .34 * noise(j, b, 6)) * (.6 if fade or grown < 9 else 1)); lean = (noise(j, b, 7) - .4) * 1.5
        lick(p, size, x - round(wide * .45), y, round(tall * .55), wide * .6, lean - .8, BLAZE); lick(p, size, x + round(wide * .5), y + 1, round(tall * .42), wide * .5, lean + .9, BLAZE); lick(p, size, x, y + 1, tall, wide, lean, BLAZE)
    for j in range(12 if fade < 2 else 5):          # glints like stars
        x = round(14 + noise(j, 11) * (w - 28)); y = round(12 + noise(j, 12) * (h - 24)); ell = bed[y * w + x][0]
        if ell < reach - .08 and (j + b) % 4 < 2: star_glint(p, size, x, y) if (j + b) % 4 == 0 else glint(p, size, x, y, True, (SHINE[1], SHINE[4], SHINE[6]))
    return tidy(im, 3)


SHOW = (.34, .58, .82, 1.0)
WING, TAIL, BODY, ARM, HEAD, HAIR = 1, 4, 5, 6, 8, 9


def fire_fairy(frame):
    """A small friendly being made of rose-gold flame: a round head with a tuft of fire, a body that tapers to a tail, wings of flame. It raises its arms."""
    w, h = 72, 88; size = (w, h); im, p = blank(w, h); s = SHOW[frame] if frame < 4 else (1.0, .82, .56)[max(0, frame - 9)]; beat = (frame - 4) % 6; ph = beat * TAU / 6; leaving = max(0, frame - 9)
    bob = math.sin(ph) * 1.6 - leaving * 7; ox, oy = w / 2, 50 + bob; f = Field(w, h); flap = math.sin(ph + .6); raise_ = .5 + .5 * math.sin(ph - .5) if 4 <= frame < 10 else frame / 6 if frame < 4 else 1
    def T(x, y): return (ox + x * s, oy + y * s)
    def limb(points, radii, z, kind, bend=8): strand(f, [T(*q) for q in points], [r * s if r > .5 else r for r in radii], z, kind, bend)
    for side in (-1, 1):          # wings: three feathers of flame each
        for j, (a, long, thick) in enumerate(((-1.0, 27, 4.4), (-.38, 23, 4.0), (.34, 15, 3.0))):
            a = a - flap * .2 * (1.2 - j * .3); tip = polar(side * 4, -9, a, long); mid = polar(side * 4, -9, a + .26, long * .55); out = (side * abs(tip[0] - side * 4) + side * 4, tip[1] - 3 - j)
            limb([(side * 3, -8), (side * abs(mid[0] - side * 4) + side * 4, mid[1]), out, (out[0] + side * 1.5, out[1] - 5 + j * 2)], [1.6, thick, thick * .62, .4], j * .01, WING + j)
    sway = math.sin(ph + 1) * 3.5
    limb([(0, -10), (0, -4), (0, 3), (sway * .3 + 1.5, 11), (-sway * .6 - 1, 19), (sway, 26), (sway * 1.6 + 2, 33)], [3.2, 4.3, 4.7, 3.9, 2.8, 1.6, .4], 1, TAIL)
    for side in (-1, 1):
        hand = (side * (12.5 - raise_ * 2), -12 - raise_ * 9)
        limb([(side * 3.5, -8.5), (side * 9, -9 - raise_ * 3), hand], [1.9, 1.6, 2.0], 1.2, ARM + (side > 0), 5); limb([hand, (hand[0] + side * 1.2, hand[1] - 4.5 - (beat % 2))], [1.9, .4], 1.2, ARM + (side > 0), 4)
    lick_ = math.sin(ph * 2 + 1) * 2.2
    limb([(0, -24), (-1.5 + lick_ * .3, -29), (1.5 + lick_, -34), (-.5 + lick_ * 1.6, -38.5)], [4.6, 3.3, 1.7, .4], 2.1, HAIR); limb([(-4, -23), (-7 - lick_ * .5, -27.5)], [2.6, .4], 2.1, HAIR, 4); limb([(4.5, -22.5), (8 + lick_ * .4, -26)], [2.2, .4], 2.1, HAIR, 4)
    hx, hy = T(0, -18.5); f.stamp(hx, hy, 7.6 * s, 0, 2, HEAD)
    for y in range(h):
        for x in range(w):
            i = y * w + x; d = f.d[i]
            if d > 1: continue
            kind = f.id[i]; r = f.r[i]; t = f.t[i] / 100; torn = soft(x / 2.6, y / 2.8 + frame * 2.2, 5)
            if leaving and soft(x / 6, y / 7, 14) < .24 * leaving + (.16 if kind < TAIL else 0): continue
            if kind < TAIL:          # wings: rose, gold towards the body, torn at the tips
                if torn < .1 + t * .34 and d > -2: continue
                v = 1 - t * 1.1 + (-d) * .16 + (torn - .5) * .4; c = ROSE[0] if d > 0 else ROSE[cut(v, (.2, .55, .86, 1.2), (1, 2, 3, 4, 5))]
            elif kind == TAIL:
                if torn < (t - .4) * .5 and d > -1.4: continue
                v = 1.2 - t * 1.15 + (-d) * .13 + (torn - .5) * .25 - (x - ox) * .04; c = ROSE[0] if d > 0 else ROSE[cut(v, (.25, .5, .78, 1.08, 1.5), (1, 2, 3, 4, 5, 6))]
            elif kind == HAIR: v = 1 - t * .9 + (-d) * .2; c = ROSE[0] if d > 0 else ROSE[cut(v, (.25, .6, .95), (2, 3, 4, 5))]
            else:
                lit = (x - hx if kind == HEAD else x - ox) * .05 + (y - hy if kind == HEAD else 0) * .05; v = (-d) * .22 - lit + (.25 if kind == HEAD else 0)
                c = ROSE[0] if d > 0 else ROSE[cut(v, (.2, .5, 1.0), (3, 4, 5, 6))] if kind in (HEAD, BODY) else ROSE[cut(v, (.25, .6), (3, 4, 5))]
            p[x, y] = c
    if s > .7 and not leaving:          # a friendly face
        ex, ey = round(hx), round(hy + 1 * s); shut = beat == 4 and frame >= 4
        for side in (-1, 1):
            x = ex + side * 3 - (side < 0)
            for q in ((0,) if shut else (-1, 0, 1)): p[x, y_ := ey + q] = ROSE[0]
            if not shut: p[x, ey - 1] = ROSE[1]; put(p, size, x + side, ey + 2, ROSE[3], True); put(p, size, x + side * 2, ey + 2, ROSE[3], True)
        for q in (-1, 0): p[ex + q, ey + 4] = ROSE[1]
        p[ex - 2, ey + 3] = ROSE[1]; p[ex + 1, ey + 3] = ROSE[1]
    for j in range(6 if frame else 2):          # sparks around it
        if leaving == 2 and j > 2: break
        q = (frame + j * 2) % 6; a = j * 1.05 + frame * .2; x, y = polar(ox, oy - 6 - q * 2, a, (20 + q * 2.4 + 6 * noise(j, 3)) * s); x, y = round(x), round(y)
        if 1 < x < w - 2 and 1 < y < h - 2 and not p[x, y][3] and not p[x - 1, y][3] and not p[x + 1, y][3]: glint(p, size, x, y, q == 2, SPARK)
    return tidy(im)


# Ember Swarm ----------------------------------------------------------------------------------------------------------------------
COAL = ramp("0e0a0e 241a1e 3c2c2e 5c4640")
AMBER = ramp("5c1c04 b03c04 ec7408 ffb020 ffe060 fffad0")          # the first one is the line around it
BURNT = ramp("1c100c 36190f 582a18 7e4022 a66034")          # line, shade, body, light, rim
ASH = (128, 116, 110, 255)
GLOW = (AMBER[0], AMBER[2], AMBER[4], AMBER[5])
SPIRES = ((40, 88, 20, 0), (60, 64, 15, 1), (23, 50, 15, 2), (73, 34, 11, 3), (11, 26, 9, 4), (49, 38, 13, 5))          # where, how high, half as wide at the foot, which
HOLES = ((40, 60, 3.6, 4.6, 0), (45, 40, 2.6, 3.4, 0), (36, 24, 2.4, 2.8, 0), (60, 38, 3.0, 3.6, 1), (62, 18, 2.2, 2.6, 1), (23, 30, 3.0, 3.4, 2), (26, 13, 2.2, 2.4, 2), (72, 14, 2.4, 2.6, 3), (50, 14, 3.4, 3.6, 5), (12, 11, 2.0, 2.2, 4), (34, 44, 1.8, 2.0, 0))          # x, how high above the ground, radii, in which spire
RISE = (.3, .56, .82, 1, 1, 1, 1, 1, 1, 1, .92, .6)


def fire_hive(frame):
    """A tall mound of burnt earth with many spires, as termites build it. Its openings glow, small flames stand on it."""
    w, h = 88, 100; size = (w, h); base = h - 2; rise = RISE[frame]; im, p = blank(w, h); beat = (frame - 4) % 6; breath = .5 + .5 * math.sin(beat * TAU / 6) if 4 <= frame < 10 else (0, .2, .5, .8)[frame] if frame < 4 else 1.4
    dead = max(0, frame - 9); tops = {}
    for y in range(h):
        for x in range(w):
            up = base - y; best = None
            for cx, high, half, which in SPIRES:
                high = high * rise * (1 if which else 1 - .12 * dead); lean = math.sin(up / 13 + which * 2) * 3.2 + (which - 2) * .02 * up
                if up > high: continue
                wide = half * (1 - (up / high) ** 1.35) ** .78 * (.74 + .52 * soft(up / 5.5 + which * 9, which, 3)) + .8; e = (x + .5 - cx - lean) / wide
                if abs(e) < 1 and (best is None or which > best[2] or (which == 0 and best[2] == 0)): best = (e, wide, which, high)
            if best is None: continue
            e, wide, which, high = best; edge = (1 - abs(e)) * wide
            if up < round(noise(x // 3, 8) * 2.6): continue          # a ragged foot
            flute = soft((x + math.sin(up / 9 + which) * 3) / 2.6, up / 16, 11 + which); lump_ = soft(x / 5, up / 4, 15)
            if dead == 2 and soft(x / 9, y / 8, 19) < .36: continue
            v = -e * .55 + (flute - .5) * .9 + (lump_ - .5) * .5 - (.25 if up < 5 else 0)
            c = BURNT[0] if edge < 1 else BURNT[4] if e < -.5 and edge < 2.2 else BURNT[cut(v, (-.42, .16, .56), (1, 2, 3, 3))] if False else BURNT[3] if v > .42 else BURNT[2] if v > -.1 else BURNT[1]
            if dead: c = COAL[1] if c in (BURNT[1], BURNT[2]) and lump_ > .4 else COAL[2] if c == BURNT[3] else c
            crack = abs(soft(x / 4 + which * 5 + math.sin(up / 8) * .8, up / 26, 21) - .5)          # seams that glow when it breathes
            if crack < .012 + .014 * breath * (1 + 2 * dead) and edge > 1.5 and up > 4 and lump_ > .3: c = AMBER[3 if dead else 2] if breath > .6 and noise(x // 2, y // 2, beat) < .6 else AMBER[1]
            p[x, y] = c
            if abs(e) < .35 and (which not in tops or y < tops[which][1]): tops[which] = (x, y)
    for hx, up, rx, ry, which in HOLES if rise > .5 else ():          # openings
        up *= rise; rx *= 1 + .5 * dead; ry *= 1 + .5 * dead; lean = math.sin(up / 13 + which * 2) * 3.2 + (which - 2) * .02 * up; hx = hx + lean; hy = base - up; pulse = (breath + .5 * noise(hx, which, 2) - .25) if dead < 2 else .2
        for y in range(int(hy - ry - 2), int(hy + ry + 3)):
            for x in range(int(hx - rx - 2), int(hx + rx + 3)):
                if not (0 <= x < w and 0 <= y < h) or not p[x, y][3]: continue
                d = math.hypot((x + .5 - hx) / rx, (y + .5 - hy) / ry)
                if d < 1: v = (y + .5 - hy) / ry * .5 + .5 + pulse * .5 - d * .3; p[x, y] = BURNT[0] if d > .78 and y < hy else AMBER[cut(v, (.25, .55, .85, 1.15), (1, 2, 3, 4, 5))]
                elif d < 1.4 and p[x, y] != BURNT[0] and y < hy: p[x, y] = BURNT[1]
        if pulse > .45 and rise == 1 and ry > 2.3: lick(p, size, round(hx), round(hy - ry * .6), round(3 + pulse * 4 + dead * 3), 2.6, (noise(which, beat) - .5) * 2, GLOW)
    for which, (x, y) in tops.items():          # a flame on every spire
        if rise > .7 and dead < 2 and which in (0, 2, 3): lick(p, size, x, y + 1, round((5 + 4 * noise(which, beat, 3) + breath * 3) * (1 + .5 * dead)), 3.4 + (which == 0) * 1.4, (noise(which, beat, 4) - .5) * 2.4, GLOW)
    for j in range(7 if frame else 0):          # sparks
        q = (frame + j * 2) % 6; x = round(12 + noise(j, 5) * 64 + math.sin(q + j) * 2); y = round(base - (20 + noise(j, 6) * 60) * rise - q * 4)
        if 2 < x < w - 2 and 2 < y < h - 2 and not p[x, y][3] and not p[x + 1, y][3] and not p[x - 1, y][3] and not p[x, y + 1][3]: glint(p, size, x, y, q == 1, (AMBER[0], AMBER[3], AMBER[5]))
    if frame < 11: mound(p, size, 17, 15 * min(1, rise + .2), 5 * rise, BURNT, 3); mound(p, size, 66, 17 * min(1, rise + .2), 6 * rise, BURNT, 8); mound(p, size, 44, 9, 3.4 * rise, BURNT, 5)
    for j in range(6 if frame < 4 or dead else 0):          # clods at the foot
        x = round(8 + noise(j, 21, frame // 2) * 72); lump(p, size, x, base - 1 - (j % 2), (BURNT[0], BURNT[3], BURNT[2]), j % 2 == 0)
    return tidy(im)


def ember_bug(direction, frame):
    """A beetle of glowing coal, seen from above: a dark shell with orange seams, wings of small flame, sparks behind it."""
    w, h = 40, 34; size = (w, h); a = direction * TAU / 8; ca, sa = math.cos(a), math.sin(a); ox, oy = 20 + ca * 2, 17 + sa * 2; f = Field(w, h); im, p = blank(w, h)
    def T(u, v): return (ox + u * ca - v * sa, oy + u * sa + v * ca)
    flap = (0, 1, 0, -1)[frame]
    for side in (-1, 1):          # wings of flame
        strand(f, [T(1.5, side * 3.5), T(-3, side * (8.5 + flap * 1.5)), T(-9, side * (9.5 + flap * 2.5)), T(-14, side * (6.5 + flap * 2))], [1.6, 2.9, 1.9, .4], 0, 1 + (side > 0), 6)
        strand(f, [T(0, side * 3.5), T(-5, side * (5.2 - flap)), T(-11, side * (3.6 - flap))], [1.4, 1.9, .4], 0, 1 + (side > 0), 6)
        for j, u in enumerate((4.2, .5, -3.6)):          # legs
            step = ((frame + j + (side > 0)) % 2) * 1.2 - .6; strand(f, [T(u, side * 3.6), T(u + step + (1 - j) * 1.2, side * 7.2)], [.55, .5], .5, 3, 2)
        strand(f, [T(8.4, side * 1.2), T(10.8, side * 2.8), T(11.8, side * 1.4)], [.7, .6, .45], .5, 3, 4)          # jaws
    strand(f, [T(-7.4, 0), T(-4.5, 0), T(-1, 0), T(1.8, 0)], [2.6, 5.0, 5.2, 4.3], 1, 4, 4); strand(f, [T(3.4, 0), T(5.4, 0)], [4.0, 3.0], 1.1, 5, 2); f.stamp(*T(7.8, 0), 2.3, 0, 1.2, 6)
    for y in range(h):
        for x in range(w):
            i = y * w + x; d = f.d[i]
            if d > 1: continue
            kind = f.id[i]; dx, dy = x + .5 - ox, y + .5 - oy; u = dx * ca + dy * sa; v = -dx * sa + dy * ca
            if kind in (1, 2):
                torn = soft(x / 2.2, y / 2.2 + frame * 2, 3); t = f.t[i] / 100
                if torn < t * .4 and d > -1.2: continue
                c = AMBER[0] if d > 0 else AMBER[cut(1 - t + (-d) * .3 + (torn - .5) * .4, (.3, .6, .95, 1.3), (1, 2, 3, 4, 5))]
            elif kind == 3: c = COAL[0]
            else:
                lit = -(dx + dy) * .09 + (-d) * .12 + (.15 if kind == 5 else 0); c = COAL[0] if d > 0 else COAL[3] if lit > .75 else COAL[2] if lit > .3 else COAL[1]
                hot = frame in (0, 2)
                if kind == 4 and d < -.3 and (abs(v) < .62 or abs(soft(u / 2.6 + 9, v / 2.6 + 9, 2) - .5) < .035 and d < -1): c = AMBER[3 if hot else 2] if abs(v) < .62 else AMBER[1]          # seams
                elif kind == 5 and d <= 0 and f.d[i] > -1.0 and u < 3.4: c = AMBER[2 if hot else 1]
                elif kind == 6 and abs(abs(v) - 1.3) < .65 and abs(u - 8.3) < .65: c = AMBER[4]          # eyes
            p[x, y] = c
    for j in range(3):          # sparks behind it
        q = (frame + j) % 4; ux, uy = T(-13 - q * 2.2 - j, (j - 1) * 3.4 + (noise(j, frame) - .5) * 2); x, y = round(ux), round(uy)
        if 1 < x < w - 2 and 1 < y < h - 2 and not p[x, y][3] and not p[x - 1, y][3] and not p[x + 1, y][3]: glint(p, size, x, y, False, (AMBER[0], AMBER[3], AMBER[5]) if q < 2 else (AMBER[0], AMBER[1], AMBER[2]))
    return tidy(im)


def ember_bite(frame):
    """The jaws of a great beetle, of glowing coal, snap shut from both sides. Sparks fly where their points meet."""
    w, h = 42, 42; size = (w, h); cx, cy = 21, 22; f = Field(w, h); im, p = blank(w, h); shut = (.0, .6, 1, 1, 1, 1)[frame]; gone = max(0, frame - 3); thin = (1, 1, 1, .85, .6, .4)[frame]
    for side in (-1, 1):
        foot = (cx + side * (7 - shut * 2), cy + 16); belly = (cx + side * (17 - shut * 4), cy + 3); tip = (cx + side * (12 - shut * 11.2), cy - 15 + shut * 3)
        strand(f, [foot, (foot[0] + side * 6, cy + 11), belly, ((belly[0] + tip[0]) / 2 + side * 4.5, tip[1] + 6), tip], [1.7 * thin, 2.3 * thin, 2.4 * thin, 1.7 * thin, .4], side * .1, 1 + (side > 0), 8)
        strand(f, [(belly[0] - side * 1, belly[1] - 3), (belly[0] - side * 6, belly[1] - 5.5 + shut)], [1.5 * thin, .4], side * .1, 1 + (side > 0), 3)          # a tooth
        strand(f, [(belly[0] - side * .5, belly[1] + 4.5), (belly[0] - side * 4.4, belly[1] + 4)], [1.3 * thin, .4], side * .1, 1 + (side > 0), 3)
    for y in range(h):
        for x in range(w):
            i = y * w + x; d = f.d[i]
            if d > 1: continue
            torn = soft(x / 2.6, y / 2.6 + frame, 5)
            if gone and torn < .22 * gone: continue
            heat = -d + (.9 if frame in (2, 3) else 0) + (torn - .5) * .8 - gone * .7 + (cy - y) * .03
            p[x, y] = COAL[0] if d > 0 else COAL[1] if heat < .55 else AMBER[cut(heat, (1.0, 1.5, 2.1, 2.7), (1, 2, 3, 4, 5))]
    if frame in (2, 3, 4):          # sparks where they meet
        for j in range(6):
            a = -math.pi / 2 + (j - 2.5) * .7 + (noise(j, 2) - .5) * .5; far = 3 + (frame - 2) * 5 + 4 * noise(j, 3); long = (5, 4, 2)[frame - 2] + 2 * noise(j, 4)
            for q in range(round(long)):
                x, y = polar(cx, cy - 12, a, far + q); put(p, size, round(x), round(y), AMBER[5] if q > long - 2 and frame == 2 else AMBER[3] if q > 1 else AMBER[1], True)
        if frame == 2:
            for x, y, c in ((0, 0, AMBER[5]), (-1, 0, AMBER[4]), (1, 0, AMBER[4]), (0, -1, AMBER[4]), (0, 1, AMBER[4]), (-2, 0, AMBER[3]), (2, 0, AMBER[3]), (0, -2, AMBER[3]), (0, 2, AMBER[3])): put(p, size, cx + x, cy - 12 + y, c, True)
    return tidy(im)


@functools.lru_cache(None)
def scorch(size, seed):
    """How far the fire has to come to reach each spot, and where islands of grass hold out."""
    w, h = size; mx, my = w / 2, h / 2; out = []
    for y in range(h):
        for x in range(w):
            e = math.hypot((x + .5 - mx) / 90, (y + .5 - my) / 62) + (soft(x / 23 + seed, y / 16, seed) - .5) * .62 + (soft(x / 7, y / 5, seed + 1) - .5) * .24 + (soft(x / 2.6, y / 2.1, seed + 2) - .5) * .07
            e += max(0, abs(x + .5 - mx) / mx - .88, abs(y + .5 - my) / my - .86) * 4
            out.append((e, soft(x / 17 + 40, y / 12, seed + 3) + (soft(x / 5, y / 4, seed + 4) - .5) * .2, grain(x / 8, y / 5.5, seed + 5), soft(x / 11, y / 8, seed + 6)))
    return out


def char_web(frame, size=(200, 144), seed=8):
    """Charred grass. Lines of glowing edges eat outwards and into the islands that still stand."""
    w, h = size; grown, beat, fade = stage(frame, 4, 4); field = scorch(size, seed); im, p = blank(w, h); b = beat or 0
    reach = (.34, .58, .8, .96)[frame] if frame < 4 else 1 + (0, .014, .028, .014)[b] if not fade else 1.03; front = []
    for y in range(h):
        for x in range(w):
            e, isle, fine, broad = field[y * w + x]; g = min(reach - e, (.64 + (reach - e) * .34 + b * .006 - isle) * .9)
            if g <= 0: continue
            if g < .045:          # the edge that burns
                if fade == 2: continue
                live = broad > .3 and not fade; flick = noise(x // 2, y // 2, b + frame, 3)
                c = (AMBER[5] if flick > .7 else AMBER[4]) if g < .016 and live else AMBER[3] if g < .026 and live else AMBER[2] if live and g < .036 or (fade == 1 and broad > .45 and g < .02) else AMBER[1] if g < .03 or fade or live else COAL[1]
                p[x, y] = c
                if live and g < .012: front.append((x, y))
                continue
            if fine > .7 - min(.12, g * .3) or (fade and broad < .22 * fade + .1): continue          # gaps: the ground shows
            c = COAL[0] if fine < .3 else COAL[3] if fine > .64 else COAL[2] if fine > .5 else COAL[1]
            if g < .075 and not fade: c = AMBER[0]
            cell = noise(x // 3, y // 4, seed)
            if cell < .05 and x % 3 == 1 and y % 4 < 2: c = ASH if y % 4 == 0 else COAL[3]          # ash
            elif cell > .93 and y % 4 == 1 and x % 3 < 2 and fade < 2: c = AMBER[3 if (b + x) % 2 else 2] if x % 3 == 0 else AMBER[1]          # an ember
            p[x, y] = c
    im = outlined(im, COAL[0]); p = im.load()
    for x, y in front:          # here and there a flame on the edge
        if x % 5 == 2 and noise(x // 5, y // 3, seed) < .3: lick(p, size, x, y, round(3 + 4 * noise(x, y, b, 2)), 2.6, (noise(x, b) - .5) * 2, GLOW)
    for j in range(40):          # stubble
        x = round(noise(j, 31) * (w - 8)) + 4; y = round(noise(j, 32) * (h - 10)) + 6; e, isle, fine, broad = field[y * w + x]; g = min(reach - e, (.64 + (reach - e) * .34 - isle) * .9)
        if g > .05 and (fade < 2 or j % 2):
            for q in range(2 + j % 3): put(p, size, x + (q > 1) * (1 - 2 * (j % 2)), y - q, COAL[0], True)
            if g < .16 and not fade: put(p, size, x + (1 - 2 * (j % 2)), y - 2 - j % 3, AMBER[3], True)
    return tidy(im, 3)


def pictures():
    return {
        "magma_bulge": ([magma_bulge(i) for i in range(12)], 1, 12, False, False), "magma_web": ([magma_web(i) for i in range(10)], 1, 9, False, False),
        "toxic_flame": ([toxic_flame(i) for i in range(12)], 1, 12, False, False), "chem_barrel": ([chem_barrel(i) for i in range(6)], 1, 12, True, False), "barrel_blast": ([barrel_blast(i) for i in range(9)], 1, 15, False, False), "chem_web": ([chem_web(i) for i in range(10)], 1, 10, False, False),
        "fire_star": ([fire_star(d, i) for d in range(8) for i in range(4)], 8, 12, True, False), "starfire_burst": ([starfire_burst(i) for i in range(8)], 1, 14, False, False), "starfire_web": ([starfire_web(i) for i in range(10)], 1, 10, False, False), "fire_fairy": ([fire_fairy(i) for i in range(12)], 1, 9, False, False),
        "fire_hive": ([fire_hive(i) for i in range(12)], 1, 9, False, False), "ember_bug": ([ember_bug(d, i) for d in range(8) for i in range(4)], 8, 14, True, False), "ember_bite": ([ember_bite(i) for i in range(6)], 1, 15, False, False), "char_web": ([char_web(i) for i in range(10)], 1, 10, False, False),
    }


def icons():
    return {"FIRE+GROUND": magma_bulge(5, .62), "FIRE+POISON": toxic_flame(2, .6), "FAIRY+FIRE": starfire_burst(4, .75), "BUG+FIRE": outlined(ember_bug(7, 0), AMBER[1])}
