"""Four hauntings, drawn in the style of the world tree and the volcano: the Call of the Grave (ghost and ground), the Plague Breath
(ghost and poison), the Soul Eater (dark and ghost) and the Witching Hour (fairy and ghost).

Each has a colour of its own: bone and ochre with a dim orange light, violet-black with a sickly yellow-green, darkness with a pale
blue-white, pink-violet with moon silver."""
import functools, math, pathlib, random, sys
from PIL import Image, ImageChops, ImageDraw, ImageFilter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

from fusion_art import lerp, noise, outlined, polar, ramp, smooth
from fusion_art_tree import Field, put, tidy
from fusion_art_spirits import soft, veil
from fusion_art_glow import clamp, loopy
from fusion_art_shade import stage
from fusion_art_dragons import blank, glint, light, mound, strand

TAU = math.tau
NONE = (0, 0, 0, 0)
FLAT = .72           # the ground is seen from above at an angle: this much as high as wide

EARTH = ramp("2c1a10 4c2e18 7a5024 a87634 d0a050")          # line, foot, body, light, rim
VAULT = ramp("120a0a 22110c 3a1b0e 5a2a10 8c4414 c06818 f09c30 ffd070")          # from the dark to the light below
BONE = ramp("4c3020 a07c50 d8c08c f4e6bc fffbe6")          # line, shade, body, light, rim
FAR_BONE = ramp("3c2418 80603c b89c68 d8c08c f4e6bc")
RAG = ramp("2c1810 5c3c20 86602c")
EMBER = ramp("6c2408 c8540c f89424 ffd468 fff8d8")


def clipped(im, ground):
    """Nothing below the ground."""
    p = im.load()
    for y in range(ground, im.height):
        for x in range(im.width): p[x, y] = NONE
    return im


def bone(f, a, b, ra, rb, kind, z):
    """One bone with a knob at each end."""
    strand(f, [a, b], [ra, rb], z, kind); f.stamp(a[0], a[1], ra + .42, 0, z, kind); f.stamp(b[0], b[1], rb + .42, 100, z, kind)


# Call of the Grave ----------------------------------------------------------------------------------------------------------------
RAGS = 90


def hand(f, foot, wrist, s, spread, curl, side, kind, sway):
    """A forearm and a hand of bones. All fingers are spread and bent alike, `side` is the way they close."""
    ax, ay = wrist[0] - foot[0], wrist[1] - foot[1]; long = math.hypot(ax, ay); ux, uy = ax / long, ay / long; nx, ny = -uy, ux; heading = math.atan2(uy, ux); z = kind * .1
    def at(along, across, origin=wrist): return (origin[0] + ux * along * s + nx * across * s, origin[1] + uy * along * s + ny * across * s)
    for j, off in enumerate((-1.45, 1.45)): bone(f, at(0, off * 1.25, foot), at(-1, off * .95), 1.5 * s, 1.2 * s, kind + j, z + j * .01)
    for j in range(3): f.stamp(*at(.9 + (j == 1) * .7, (j - 1) * 2.3), 1.45 * s, 50, z + .03, kind + 2)
    for j in range(4):
        fan = (j - 1.5) / 1.5 * -side; size = (.86, 1.0, .95, .78)[j]; a0 = heading + fan * (.16 + .3 * spread); k0 = at(2.2, fan * 3.2); k1 = polar(*k0, a0, 6.6 * s * size)
        bone(f, k0, k1, .95 * s, 1.1 * s, kind + 3 + j, z + .04 + j * .001); ang = a0 + fan * .22 * spread; pt = k1
        for q, reach in enumerate((5.6, 4.3, 3.3)):
            ang += side * curl * (.55, 1.0, .9)[q] + side * .1; nxt = polar(*pt, ang, reach * s * size)
            bone(f, pt, nxt, (1.12, .98, .84)[q] * s, (1.0, .84, .5)[q] * s, kind + 7 + j * 3 + q, z + .05 + j * .002 + q * .0005); pt = nxt
    a0 = heading + side * (.72 + .4 * spread); pt = at(.6, side * 2.9)          # the thumb
    for q, reach in enumerate((5.2, 4.2, 3.2)):
        nxt = polar(*pt, a0, reach * s); bone(f, pt, nxt, (1.15, 1.0, .85)[q] * s, (1.0, .85, .5)[q] * s, kind + 19 + q, z + .06 + q * .001); pt = nxt; a0 -= side * (curl * .75 + .12)
    u = .6; mid = (lerp(foot[0], wrist[0], u), lerp(foot[1], wrist[1], u))          # a rag around the arm, strips of it hang and blow
    for j in range(3):
        x, y = at(-.4, (j - 1) * 2.4, mid); reach = (15, 9, 19)[j] * s; blow = -side * (3 + j * 1.5) * s + sway * 1.6
        strand(f, [(x, y), (x + blow * .35, y + reach * .45), (x + blow * .8 + sway * .5, y + reach * .8), (x + blow, y + reach)], [1.25 * s, 1.15 * s, .9 * s, .4], z + .08, RAGS + j)
    strand(f, [at(-.6, -2.9, mid), at(.5, 2.9, mid)], [1.35 * s, 1.35 * s], z + .09, RAGS + 5)


RISE = (.2, .5, .8, .96, 1, 1, 1, .93, .7, .45, .24, .08)
SPREAD = (.2, .3, .6, .85, 1, .8, .5, .5, .5, .5, .4, .3)
CURL = (.5, .46, .38, .26, .14, .36, .52, .54, .52, .5, .5, .5)


def grave_hand(frame, k=1.0):
    """Two arms of bone reach out of the earth, spread their fingers, clutch and sink. A dim light glows where they came out."""
    w, h = round(52 * k), round(76 * k); size = (w, h); ground = h - 2; im, p = blank(w, h)
    for which in (1, 0):
        late = min(11, max(0, frame - which)) if frame < 7 else min(11, frame + which); rise = RISE[late]; sway = (0, 1, 2, 1, -1, -2, -1, 0, 1, 2, 1, 0)[frame] * (1 - 2 * which)
        s = (1.25, 1.08)[which] * k; sink = (1 - rise) * (66, 52)[which] * k; f = Field(w, h)
        foot = ((15 * k, h + 6 * k + sink), (41 * k, h + 6 * k + sink))[which]; wrist = ((18 * k, h - 42 * k + sink), (37.5 * k, h - 26 * k + sink))[which]
        hand(f, foot, wrist, s, SPREAD[late], CURL[late], 1 - 2 * which, 1, sway); tones = (BONE, FAR_BONE)[which]
        for y in range(min(h, ground)):
            for x in range(w):
                i = y * w + x; d = f.d[i]
                if d > 1: continue
                kind = f.id[i]; tone = light(f, i); low = (ground - y) / (17 * k)
                if kind >= RAGS: c = RAG[0] if d > 0 else RAG[2] if tone >= 3 or soft(x / 2, y / 3, kind) > .62 else RAG[1]
                elif d > 0: c = EMBER[0] if low < .35 else tones[0]
                else: c = (EMBER[2] if low < .3 else EMBER[1]) if tone == 1 and low < .8 and 2 < frame < 9 else tones[tone]
                p[x, y] = c
    clipped(im, ground + 1); wide = (11, 15, 18, 20, 21, 21, 21, 21, 20, 19, 17, 14)[frame] * k
    for x in range(round(w / 2 - wide * .7), round(w / 2 + wide * .7)):          # the light under the earth
        hot = soft(x / 3, frame / 2, 4)
        if hot > .34 and 0 <= x < w and frame < 10:
            for q in range(round((2 + hot * 5) * k * (1 if 2 < frame < 8 else .6))):
                y = ground - 4 * k - q
                if 0 <= y and not p[x, round(y)][3] and soft(x / 2, q / 2 - frame, 7) > .42: p[x, round(y)] = veil(EMBER[2] if q < 2 else EMBER[1], 170 if q < 3 else 110)
    mound(p, size, w / 2 - 6 * k, wide * .72, (4, 6, 7.5, 8, 8, 8, 8, 8, 7.5, 7, 6, 5)[frame] * k, EARTH, 3); mound(p, size, w / 2 + 11 * k, wide * .5, (3, 4, 5, 6, 6, 6, 6, 6, 6, 5, 4.5, 4)[frame] * k, EARTH, 8)
    for x in range(w):          # cracks that glow
        for y in range(h - round(7 * k), h - 1):
            if p[x, y] in (EARTH[2], EARTH[1]) and abs(soft(x / 5, y / 3, 11) - .5) < .045 and 1 < frame < 10: p[x, y] = EMBER[2] if 3 <= frame <= 7 and noise(x, y, frame // 2) < .5 else EMBER[1]
    for j in range(5 if frame < 4 else 0):          # clods fly
        a = -math.pi / 2 + (j - 2) * .5; far = (6 + frame * 6 + 4 * noise(j, 2)) * k; x, y = round(w / 2 + math.cos(a) * far * 1.1), round(ground - 4 * k - math.sin(-a) * far + frame * frame * 1.4 * k)
        if 1 < x < w - 2 and 1 < y < ground - 3 and not p[x, y][3] and not p[x + 1, y + 1][3]:
            for i, q in ((0, 0), (1, 0), (0, 1), (1, 1)): p[x + i, y + q] = EARTH[3] if (i, q) == (0, 0) else EARTH[0] if q else EARTH[2]
    for j in range(4 if 3 <= frame <= 8 else 0):          # embers rise
        q = (frame + j * 2) % 6; x = round(w / 2 + (noise(j, 5) - .5) * 34 * k + math.sin(q + j) * 2); y = round(ground - (10 + q * 6 + 14 * noise(j, 6)) * k)
        if 1 < x < w - 1 and 1 < y < h and not p[x, y][3]: glint(p, size, x, y, q < 2 and j % 2 == 0, (EMBER[0], EMBER[2], EMBER[3]))
    return tidy(im)


def ember_wisp(frame):
    """A small light of the dead: a flame of dim orange with two eyes."""
    w, h = 18, 22; f = Field(w, h); lean = (1.6, .5, -1.4, -.4)[frame]; im, p = blank(w, h)
    strand(f, [(9 + lean * 1.3, 2.2), (9 - lean, 7), (9 + lean * .4, 11), (9, 15)], [.45, 1.5, 3.2, 4.7], 0, 1); f.stamp(9, 15.4, 4.7, 100, 0, 1)
    for y in range(h):
        for x in range(w):
            d = f.d[y * w + x]
            if d > 1: continue
            lick = soft(x / 2.2, y / 2.6 + frame * 1.5, 3); core = math.hypot(x + .5 - 9, (y + .5 - 15.6) * .9)
            p[x, y] = EMBER[0] if d > 0 else EMBER[1] if d > -1.1 - lick * .8 else EMBER[4] if core < 1.9 else EMBER[3] if core < 3.3 + lick * .6 else EMBER[2]
    for x in (7, 10): p[x, 15] = p[x, 16] = EMBER[0]
    for x, y in (((3, 7), (14, 4), (4, 3), (13, 9))[frame],): glint(p, (w, h), x, y, False, (EMBER[0], EMBER[2], EMBER[3]))
    return tidy(im)


@functools.lru_cache(None)
def torn_ground(size, seed):
    """How far each spot of the ground is from breaking in, and where strips of it hold."""
    w, h = size; mx, my = w / 2, h / 2; out = []
    for y in range(h):
        for x in range(w):
            dx, dy = (x + .5 - mx) / 92, (y + .5 - my) / 58; ell = math.hypot(dx, dy) + (soft(x / 24 + seed, y / 17, seed) - .5) * .62 + (soft(x / 7, y / 5, seed + 1) - .5) * .2
            held = abs(soft(x / 34 + .3 * math.sin(y / 14), y / 21, seed + 2) - .5)          # strips of ground that did not fall
            out.append((ell, held, abs(soft(x / 13, y / 8, seed + 3) - .5)))
    return out


def catacomb_web(frame, size=(208, 150), seed=5):
    """The ground has broken in. Below it lies a vault with walls of brick and graves in them, a dim orange light burns down there, roots hang over the rim."""
    grown, beat, fade = stage(frame, 5, 3); w, h = size; im, p = blank(w, h); land = torn_ground(size, seed); reach = (min(1, grown) ** .75) * (1, .93, .78)[fade]
    mask = Image.new("L", size); m = mask.load()
    for y in range(h):
        for x in range(w):
            ell, held, crack = land[y * w + x]
            if ell < .88 * reach and (held > .042 or ell < .2 * reach): m[x, y] = 255
    rim = mask.filter(ImageFilter.MaxFilter(9)).load(); near = mask.filter(ImageFilter.MaxFilter(3)).load(); flick = (0, .07, -.05)[beat] if beat is not None else -.1 if grown <= 1 else -.2 * fade
    for x in range(w):
        deep = 0; tall = (11 + 4 * soft(x / 9, 1, seed)) * min(1, reach + .25)
        for y in range(h):
            ell, held, crack = land[y * w + x]
            if not m[x, y]:
                deep = 0; v = soft(x / 4, y / 3, seed + 4)
                if rim[x, y] and v > .3 - (.25 if near[x, y] else 0) + fade * .12:          # torn earth around it
                    below = y + 1 < h and m[x, y + 1]; above = y > 0 and m[x, y - 1]
                    p[x, y] = (EMBER[1] if fade == 0 and grown > .7 and noise(x // 2, frame, 2) < .7 else EARTH[0]) if above else EARTH[4] if below else EARTH[0] if v < .4 and not near[x, y] else EARTH[3] if v > .7 else EARTH[2] if v > .5 else EARTH[1]
                elif crack < .016 and ell < 1.0 * reach and fade < 2: p[x, y] = EARTH[0]
                continue
            deep += 1
            if fade == 2: p[x, y] = veil(VAULT[0], 170 if deep > 3 else 255); continue
            if deep <= 2: p[x, y] = EARTH[1] if deep == 1 or noise(x // 2, 3) < .4 else EARTH[0]          # the crust, seen from its side
            elif deep <= tall:          # the wall of the far side
                u = (deep - 2) / tall; row = (deep - 3) // 4; joint = (deep - 3) % 4 == 3 or (x + row * 5) % 10 == 0; niche = (x + 9) % 26 - 13; arch = deep - 5
                if tall > 12 and abs(niche) < 5 and arch >= 0 and deep < tall - 1 and (arch > 3 or abs(niche) < 2.2 + arch * .9) and noise((x + 9) // 26, seed) < .75:
                    skull = deep >= tall - 4 and abs(niche) < 2; p[x, y] = (VAULT[0] if (abs(niche) == 1 and deep == round(tall) - 3) else BONE[1] if flick < 0 else BONE[2]) if skull and round(tall) - deep <= 4 and round(tall) - deep >= 2 else VAULT[0]
                else:
                    lit = u * .8 + flick + (soft(x / 11, 2, seed + 6) - .5) * .5
                    p[x, y] = VAULT[1] if joint and lit < .8 else VAULT[2] if joint else VAULT[2] if lit < .4 else VAULT[3] if lit < .66 else VAULT[4]
            else:          # the floor
                glow = soft(x / 15, y / 8, seed + 7) * .7 + soft(x / 5, y / 3 + (beat or 0), seed + 8) * .3 + flick * .8 - max(0, ell / reach - .55) * .5
                slab = (y // 5 + x // 9) % 2 == 0 and (y % 5 == 0 or (x + (y // 5) * 4) % 9 == 0)
                p[x, y] = VAULT[6] if glow > .8 else VAULT[5] if glow > .73 else VAULT[4] if glow > .66 else VAULT[3] if glow > .58 else (VAULT[1] if slab else VAULT[2]) if glow > .48 else VAULT[0] if not slab else VAULT[1]
    for x in range(2, w - 2):          # roots hang over the rim
        if noise(x, seed, 9) > .16 or fade == 2: continue
        top = next((y for y in range(1, h - 1) if m[x, y] and not m[x, y - 1] and land[y * w + x][0] < .8 * reach), None)
        if top is None: continue
        reach_down = round((7 + 15 * noise(x, 3, seed)) * min(1, grown)); px = x; fork = None
        for q in range(-3, reach_down):
            y = top + q
            if y >= h - 1: break
            if q > 0 and not m[px, y]: break
            if q > 2 and noise(x, q // 3, 5) < .4: px += 1 if noise(x, q, 6) < .5 else -1
            px = max(1, min(w - 2, px)); p[px, y] = RAG[2] if q < reach_down * .4 and noise(x, q, 8) < .6 else RAG[1]
            if q < reach_down * .35 and q >= 0: p[px + 1, y] = RAG[0] if m[px + 1, y] else p[px + 1, y]
            if q == reach_down // 2 and noise(x, 7) < .6: fork = (px, y, 1 if noise(x, 8) < .5 else -1)
        if fork:
            fx, fy, side = fork
            for q in range(1, 6):
                fx += side * (q % 2); fy += 1
                if 0 < fx < w - 1 and fy < h and m[fx, fy]: p[fx, fy] = RAG[1]
    return tidy(im)


# Plague Breath --------------------------------------------------------------------------------------------------------------------
CLOAK = ramp("0c0814 1a1028 2c1c44 46306a 7450a4")          # line, shade, body, fold, rim
SICK = ramp("3c4c10 74941c b4d42c e0f268 fbffc8")          # edge, body, light, bright, core
MASK = ramp("241c30 6c6458 a8a480 d8d8ac f8f8d8")
FUME = ((70, 92, 20, 110), (116, 148, 28, 170), (180, 212, 44, 170))
SLEEVE, FAR_SLEEVE, GLOVE, HEAD, BEAK, CROWN, BRIM, CENSER = 1, 2, 3, 4, 5, 6, 7, 8


def fumed(im, amount, seed, tones=FUME, blow=0.0):
    """A figure that forms out of fumes or blows away in them: `amount` of it is gone."""
    if amount <= 0: return im
    w, h = im.size; out, q = blank(w, h); p = im.load()
    for y in range(h):
        for x in range(w):
            sx = x - round(blow * (.3 + soft(x / 16, y / 11, seed + 2)) * (.4 + (h - y) / h)) if blow else x
            c = p[sx, y] if 0 <= sx < w else NONE
            if not c[3]: continue
            n = soft(x / 9, y / 7, seed) * .6 + soft(x / 3.5, y / 3, seed + 1) * .4; n = (n - .2) / .6
            if n < amount - .16: continue
            tx = x
            q[tx, y] = c if n > amount + .05 else tones[2] if n > amount else tones[1] if n > amount - .08 else tones[0]
    return tidy(out)


def plague_doctor(frame, k=1.0):
    """A ghost in the mask of a plague doctor, with a wide hat and a torn cloak, floats and swings a censer. Its eyes glow sickly green."""
    w, h = round(100 * k), round(112 * k); size = (w, h); live = 4 <= frame < 10; clock = (frame - 4) % 6; ph = TAU * clock / 6; bob = 1.6 * math.sin(ph) if live else 0
    def at(x, y): return (x * k, (y + bob + 4) * k)
    im, p = blank(w, h); cloak, c = blank(w, h); glow = (2, 3, 3, 2, 1, 3)[clock] if 3 <= frame <= 10 else 0
    swing = .6 * math.sin(ph + .8); hand_at = at(79 + 1.5 * math.sin(ph + .8), 51 - abs(swing) * 2); far = 22 * k; pot = (hand_at[0] + math.sin(swing) * far, hand_at[1] + math.cos(swing) * far)
    for y in range(h):          # the cloak, its tails wave
        v = y / k - bob - 4
        if v < 33 or v > 106: continue
        for x in range(w):
            depth = max(0.0, v - 60) / 48; u = x / k - 46 - math.sin(ph - v / 12) * 6 * depth * depth - 2.5 * math.sin(ph) * depth; half = 10 + min(v - 33, 14) * .6 + (v - 33) * .17
            if abs(u) > half: continue
            hem = 76 + 29 * clamp((soft(u / 4.6 + 20, 0, 3) - .22) / .62) ** 1.3
            if v > hem or (v > 66 and soft(u / 3, v / 7, 5) > .83 - depth * .16): continue
            fold = soft(u / 3.4 + 9, v / 44, 2); edge = half - abs(u)
            c[x, y] = (SICK[1] if glow > 2 else SICK[0]) if u > 0 and edge < 1.3 and 46 < v < 78 and glow > 1 else CLOAK[4] if u < 0 and edge < 1.2 and v < 84 else CLOAK[1] if fold < .4 or hem - v < 2 else CLOAK[3] if fold > .66 and v < 92 else CLOAK[2]
    for y in range(h):          # the cape over the shoulders
        v = y / k - bob - 4
        for x in range(w):
            u = x / k - 47; half = min(21, 5 + (v - 31) * 1.25)
            if v < 31 or abs(u) > half or v > 47 + 5 * abs(math.sin(u * .5 + 1)) - abs(u) * .12: continue
            low = 47 + 5 * abs(math.sin(u * .5 + 1)) - abs(u) * .12 - v
            c[x, y] = CLOAK[0] if low < 1 else CLOAK[4] if (u < -2 and half - abs(u) < 1.3) or v < 32.2 else CLOAK[2] if low < 2.5 or soft(u / 3, v / 9, 8) < .35 else CLOAK[3]
    cloak = outlined(cloak, CLOAK[0]); im.alpha_composite(cloak); p = im.load()
    f = Field(w, h)
    strand(f, [at(37, 41), at(31, 50), at(30, 60)], [4.2 * k, 4.6 * k, 5.0 * k], .5, FAR_SLEEVE); f.stamp(*at(30, 66), 2.3 * k, 0, .4, GLOVE)
    strand(f, [at(57, 41), at(68, 46), (hand_at[0] - 2 * k, hand_at[1] - 1.5 * k)], [4.4 * k, 4.6 * k, 5.2 * k], 3, SLEEVE); f.stamp(hand_at[0] + 2.5 * k, hand_at[1] + 2 * k, 2.4 * k, 0, 2.9, GLOVE)
    f.stamp(*at(49, 26), 8.4 * k, 0, 4, HEAD); strand(f, [at(54, 27), at(67, 30), at(76, 35), at(82, 42)], [4.7 * k, 3.5 * k, 2.2 * k, .5], 4.5, BEAK)
    strand(f, [at(47, 17), at(46.5, 9.5)], [8.6 * k, 7.4 * k], 5, CROWN); strand(f, [at(25, 18), at(47, 21), at(71, 17)], [1.2 * k, 3.0 * k, 1.2 * k], 6, BRIM)
    f.stamp(pot[0], pot[1], 5.6 * k, 0, 7, CENSER); f.stamp(pot[0], pot[1] - 5.6 * k, 2.2 * k, 0, 7, CENSER)
    n = max(1, round(far))
    for j in range(n + 1):          # the chain
        x, y = round(lerp(hand_at[0] + 2.5 * k, pot[0], j / n)), round(lerp(hand_at[1] + 2 * k, pot[1] - 6 * k, j / n))
        if 0 <= x < w and 0 <= y < h: p[x, y] = MASK[3] if j % 3 == 0 else MASK[1]; put(p, size, x + 1, y, CLOAK[0])
    for y in range(h):
        for x in range(w):
            i = y * w + x; d = f.d[i]
            if d > 1: continue
            kind = f.id[i]; tone = light(f, i)
            if kind in (HEAD, BEAK, GLOVE): c1 = MASK[0] if d > 0 else MASK[tone]
            elif kind == CENSER:
                slit = (x + y) % 4 < 2 and d < -1.2 and abs(y - pot[1]) < 3.4 * k
                c1 = CLOAK[0] if d > 0 else (SICK[4] if glow > 2 else SICK[3] if glow else SICK[1]) if slit else MASK[1] if tone >= 3 else CLOAK[3]
            else:
                band = kind == CROWN and 14.5 <= y / k - bob - 4 < 17.5
                c1 = CLOAK[0] if d > 0 else (SICK[1] if abs(x / k - 50) < 2 else CLOAK[4]) if band else CLOAK[4] if tone == 4 else CLOAK[3] if tone == 3 else CLOAK[2] if tone == 2 or kind == BRIM else CLOAK[1]
            p[x, y] = c1
    for j, (ex, ey, r) in enumerate(((53.6, 24.6, 3.3), (45.4, 25, 2.6))):          # the eyes
        cx, cy = at(ex, ey)
        for y in range(int(cy - r * k - 2), int(cy + r * k + 3)):
            for x in range(int(cx - r * k - 2), int(cx + r * k + 3)):
                d = math.hypot(x + .5 - cx, y + .5 - cy) / k
                if d < r + .9 and 0 <= x < w and 0 <= y < h: p[x, y] = MASK[0] if d > r - .1 else (SICK[1] if not glow else SICK[4] if d < r - 2 + glow * .5 else SICK[3] if d < r - 1 else SICK[2]) if glow else CLOAK[1]
    sx, sy = at(63, 31)          # a seam along the beak
    for j in range(round(13 * k)): put(p, size, round(sx + j), round(sy + j * .36 + j * j * .012 / k), MASK[1], True)
    if frame >= 2:          # what the censer breathes out
        for y in range(h):
            for x in range(w):
                if p[x, y][3]: continue
                best = 0
                for j in range(1, 7):
                    a = .6 * math.sin(ph + .8 - j * .5); bx = hand_at[0] + math.sin(a) * far - j * 1.2 * k; by = hand_at[1] + math.cos(a) * far - (4 + j * 6) * k; r = (3.4 + j * 1.25) * k
                    best = max(best, 1 - math.hypot(x + .5 - bx, y + .5 - by) / r - j * .03)
                if best <= 0: continue
                v = best + (soft(x / 3, y / 3 + clock * .7, 6) - .5) * .9
                if v > .1: p[x, y] = SICK[3] if v > .7 else veil(SICK[2], 255) if v > .52 else FUME[2] if v > .36 else FUME[1] if v > .2 else FUME[0]
        for dx, dy in ((-6, 0), (6, 0), (0, 6), (-5, 4), (5, 4), (-4, -4), (4, -4)) if glow > 1 else ():
            x, y = round(pot[0] + dx * k), round(pot[1] + dy * k)
            if 0 < x < w - 1 and 0 < y < h and not p[x, y][3] and (dx + dy + clock) % 2 == 0: p[x, y] = FUME[2]; put(p, size, x + 1, y, FUME[1])
    im = tidy(im)
    return im if live else fumed(im, (.7, .48, .27, .09)[frame], 4) if frame < 4 else fumed(im, (.4, .72)[frame - 10], 9, blow=(9, 20)[frame - 10] * k)


CURLS = ((41, 26, 12.5, 0.0), (27, 19, 9, 2.1), (28, 35, 8.5, 4.0), (15, 27, 6.5, 1.0))          # where a curl turns, how large it is, how far it is ahead


def plague_fume(frame):
    """Fumes that roll to the right in torn curls. Three dark gaps hint at a face, thin threads trail behind."""
    w, h = 60, 52; im, p = blank(w, h); f = Field(w, h); turn = TAU * frame / 6
    for j, (cx, cy, big, ahead) in enumerate(CURLS):
        pts = [(cx + math.cos(turn + ahead + q * .62) * big * (1 - q * .075), cy + math.sin(turn + ahead + q * .62) * big * (1 - q * .075) * .94) for q in range(9)]
        strand(f, pts, [.5, big * .24, big * .38, big * .4, big * .28, .6], j, j + 1, 6)
    def level(x, y):
        i = y * w + x; d = f.d[i]; face = 1 - math.hypot(x + .5 - 41.5, (y + .5 - 26.5) * 1.05) / 9.5
        v = max(-d / 3.2 if d < 1 else -1, face * .56, max(.42 - math.hypot(x + .5 - lx, y + .5 - ly) / (big * 2.4) for lx, ly, big, _ in CURLS[1:])) + (loopy((x + frame * 5) / 5, y / 4, 3, 6) - .5) * .62 + (soft(x / 2.2, y / 2.2, 9 + frame) - .5) * .16
        thread = 0
        if x < 30:          # threads
            for q, (ty, sway) in enumerate(((13, 3), (22, 2), (31, 3), (39, 2))):
                line = ty + sway * math.sin(x / 6 + turn + q * 1.7) + (26 - ty) * x / 60
                if abs(y + .5 - line) < .6 + x / 26 and loopy((x + frame * 5) / 5, q, 5, 6) > .34 + (30 - x) * .008: thread = .12 + x / 150
        return max(v, thread)
    grid = [[level(x, y) for x in range(w)] for y in range(h)]
    for y in range(h):
        for x in range(w):
            v = grid[y][x]
            if v <= .04: continue
            under = y == h - 1 or grid[y + 1][x] <= .04; lit = v - (y - 26) * .006
            p[x, y] = (SICK[0] if v > .16 else veil(SICK[0], 170)) if under and x > 12 else SICK[4] if lit > .62 else SICK[3] if lit > .46 else veil(SICK[2], 255) if lit > .33 else FUME[2] if lit > .22 else FUME[1] if lit > .12 else FUME[0]
    for ex, ey, rx, ry in ((38, 23, 1.7, 2.3), (45, 23, 1.7, 2.3), (41.5, 30.5, 2.1, (2.2, 2.8, 3.4, 3.2, 2.6, 2.2)[frame])):          # three gaps: its face
        for y in range(int(ey - 5), int(ey + 6)):
            for x in range(int(ex - 4), int(ex + 5)):
                d = ((x + .5 - ex) / rx) ** 2 + ((y + .5 - ey) / ry) ** 2
                if d < 1 and p[x, y][3]: p[x, y] = veil(CLOAK[2], 170) if d < .5 else veil(CLOAK[3], 170)
    return tidy(im, 3)


def fume_hit(frame):
    """Fumes burst and drift away in shreds."""
    w, h = 44, 44; im, p = blank(w, h); wide = (6, 11, 15, 17, 18.5, 19.5)[frame]; less = (0, 0, .1, .2, .3, .4)[frame]; core = (6.5, 5.5, 2.5, 0, 0, 0)[frame]
    def level(x, y):
        dx, dy = x + .5 - 22 - frame * .4, y + .5 - 22 + frame * .5; near = math.hypot(dx, dy * 1.15)
        if near > wide: return -1
        shred = soft((x - frame * 2) / 8 + .2 * math.sin(y / 4), (y + frame * 1.5) / 3.0, 5) * .68 + soft(x / 3, y / 2.6 + frame * .4, 6) * .32
        v = (1 - near / wide) * (.9 - less) + (shred - .5) * (.5 + frame * .36) - less * .55 - max(0, 1 - near / (wide * .5)) * frame * .05
        return max(v, 1 - near / core) if core else v
    grid = [[level(x, y) for x in range(w)] for y in range(h)]
    for y in range(1, h - 1):
        for x in range(1, w - 1):
            v = grid[y][x]
            if v <= 0: continue
            under = grid[y + 1][x] <= 0
            if frame >= 4: p[x, y] = veil(SICK[0], 170) if under and frame == 4 else FUME[2] if v > .3 and frame == 4 else FUME[1] if v > .12 else FUME[0]
            else: p[x, y] = (SICK[0] if frame < 3 else veil(SICK[0], 170)) if under else SICK[4] if v > .7 else SICK[3] if v > .48 else veil(SICK[2], 255) if v > .3 else FUME[2] if v > .14 else FUME[1]
    for j in range(5 if 1 <= frame <= 2 else 0):          # drops fly
        a = TAU * (j + .5) / 5 + .4; x, y = round(22 + math.cos(a) * (wide + 3)), round(22 + math.sin(a) * (wide + 3))
        if 1 < x < w - 2 and 1 < y < h - 2 and not p[x, y][3]: glint(p, (w, h), x, y, j % 2 == 0, (CLOAK[3], SICK[2], SICK[4]))
    return tidy(im, 3)


@functools.lru_cache(None)
def sick_ground(size, seed):
    w, h = size; mx, my = w / 2, h / 2; out = []
    for y in range(h):
        for x in range(w):
            ell = math.hypot((x + .5 - mx) / 98, (y + .5 - my) / 70); out.append((ell + (soft(x / 21, y / 15, seed) - .5) * .5, soft(x / 15, y / 9, seed + 1) * .7 + soft(x / 5, y / 3, seed + 4) * .3, ell))
    return out


def plague_ground(frame, size=(200, 144), seed=7):
    """The grass has gone dark and dead. Yellow-green fumes creep over it in long wisps."""
    grown, beat, fade = stage(frame, 4, 4); w, h = size; im, p = blank(w, h); land = sick_ground(size, seed); reach = min(1, grown) ** .8; ph = TAU * (beat if beat is not None else frame * .5) / 4
    def wisp(x, y):
        ell = land[y * w + x][2]
        if ell > reach * 1.02: return -1
        yy = y + 9 * math.sin(x / 26 + ph + seed) + 4 * math.sin(x / 9 - ph)
        return soft(x / 58 + 3, yy / 6.4, seed + 2) * .72 + soft(x / 15, yy / 3.2, seed + 3) * .28 - .575 - max(0, ell - reach * .62) * .45 - fade * .045
    grid = [[wisp(x, y) for x in range(w)] for y in range(h)]
    for y in range(h):
        for x in range(w):
            torn, fine, ell = land[y * w + x]; v = grid[y][x]
            if v > 0:
                up = grid[y - 1][x] if y else -1; down = grid[y + 1][x] if y < h - 1 else -1
                c = (SICK[4] if v > .09 and fade == 0 else SICK[3]) if up <= 0 else SICK[0] if down <= 0 else FUME[2] if v > .07 else veil(SICK[1], 255) if fine > .6 else FUME[1]
                p[x, y] = c if fade < 2 else FUME[1] if up <= 0 else FUME[0]
            elif torn < .88 * reach and fine < .74 - torn * .22 and fade < 2:          # the dead ground
                p[x, y] = veil(CLOAK[1], 170 if fine < .5 - torn * .12 and torn < .66 * reach and fade == 0 else 110)
    for j in range(46 if fade < 2 else 0):          # dead tufts of grass
        a = TAU * noise(j, 21, seed); far = (.12 + .66 * noise(j, 22, seed) ** .7) * reach; x, y = round(w / 2 + math.cos(a) * far * 90), round(h / 2 + math.sin(a) * far * 62)
        if not (4 < x < w - 4 and 6 < y < h - 2) or not p[x, y][3] or grid[y][x] > 0: continue
        for dx, tall in ((-2, 3), (0, 5), (2, 4)):
            for q in range(tall):
                xx = x + dx + (dx // 2 if q >= tall - 2 else 0)
                if grid[y - q][xx] <= 0: p[xx, y - q] = SICK[0] if q >= tall - 2 and j % 3 else CLOAK[0]
    for j in range(14 if fade == 0 else 0):          # spores
        a = TAU * noise(j, 1, seed); far = (.2 + .6 * noise(j, 2, seed)) * reach; x, y = round(w / 2 + math.cos(a) * far * 92), round(h / 2 + math.sin(a) * far * 62) - ((beat or 0) + j) % 4 * 2
        if 1 < x < w - 1 and 1 < y < h - 1 and grid[y][x] <= 0 and ((beat or 0) + j) % 4 < 3: glint(p, size, x, y, ((beat or 0) + j) % 4 == 1, (SICK[0], SICK[2], SICK[4]))
    return tidy(im)


# Soul Eater -----------------------------------------------------------------------------------------------------------------------
DARK = ramp("06060c 0e0e1c 181a30 262a4c 3c4474")          # deepest, shade, body, light, rim
SOUL = ramp("1c3c7c 3c78c8 78b8f0 bce4ff f4fcff")          # edge, body, light, bright, core
TOOTH = ramp("141c3c 7484ac b8c8e4 f0f8ff")
GONE = ((40, 80, 150, 110), (30, 40, 90, 170), (120, 184, 240, 170))
UPPER = ((-.84, .55, 7, 2), (-.6, 1.0, 9, -2), (-.33, .62, 8, 1), (-.08, .8, 8, -1), (.18, .58, 7, 2), (.44, .74, 8, -1), (.66, 1.05, 9, 2), (.87, .5, 6, -2))          # where along the lip, how long, how wide, how crooked
LOWER = ((-.74, .6, 8, -2), (-.46, .9, 9, 2), (-.2, .52, 7, -1), (.05, .7, 8, 1), (.31, .95, 9, -2), (.56, .56, 7, 1), (.78, .7, 7, -1))


def soul_maw(frame, k=1.0):
    """A maw of darkness opens in the ground and breathes in. Its teeth are crooked, light glows blue-white in its throat, two narrow eyes stand above it."""
    w, h = round(128 * k), round(104 * k); size = (w, h); live = 4 <= frame < 10; clock = (frame - 4) % 6; ground = h - 2; cx = w / 2; im, p = blank(w, h)
    rise = (.36, .64, .88, 1, 1, 1, 1, 1, 1, 1, .9, .62)[frame]; gape = (.1, .4, .78, 1, 1, 1.06, 1.1, 1.06, 1, .96, .3, .04)[frame]; breath = (0, .08, .16, .2, .12, .04)[clock] if live else -.25 if frame in (0, 11) else -.1
    half = 51 * k * (.8 + .2 * rise); high = 86 * k * rise; my = ground - high * .4; mw = 39 * k * (.85 + .15 * rise); mh = max(.6, 23 * k * gape * rise)
    def lips(x): u = (x + .5 - cx) / mw; return (None, None, u) if abs(u) >= 1 else (my - mh * (1 - u * u) ** .5 * .86 + 2 * k * math.sin(u * 3.3), my + mh * (1 - u * u) ** .7 * 1.12 + 1.5 * k * math.sin(u * 2.6 + 1), u)
    for y in range(ground + 1):
        for x in range(w):
            dx = abs(x + .5 - cx) / half; up = (ground - y) / high; torn = loopy(x / (8 * k), y / (9 * k) + clock, 3, 0, 6) * .78 + loopy(x / (3.4 * k), y / (4 * k) + clock * 2, 4, 0, 12) * .22
            level = 1 - (dx ** 2.3 + up ** 2.3) ** (1 / 2.3) + (torn - .5) * (.1 + .5 * up * up + .2 * dx * dx)
            if y < 2 * k or x < 2 * k or x >= w - 2 * k: level -= .3
            if level <= 0: continue
            top, low, u = lips(x)
            if top is not None and top < y + .5 < low:          # the throat
                rr = math.hypot(u, (y + .5 - my - 2 * k) / max(mh, 1)); a = math.atan2(y + .5 - my, x + .5 - cx)
                glow = 1.02 - rr * 1.0 + (loopy(a / TAU * 9 + math.log(rr + .08) * 1.6, rr * 3 + clock, 6, 9, 6) - .5) * .55 + breath
                c = SOUL[4] if glow > .86 else SOUL[3] if glow > .68 else SOUL[2] if glow > .5 else SOUL[1] if glow > .34 else SOUL[0] if glow > .18 else DARK[0]
                for teeth, edge, way_ in ((UPPER, top, 1), (LOWER, low, -1)):
                    for tu, reach, wide, bent in teeth:
                        tx = cx + tu * mw; base = lips(tx)[0 if way_ > 0 else 1]
                        if base is None: continue
                        long = max(2.5 * k, mh * reach * (1.0 if gape > .5 else 1.6)); v = (y + .5 - base) * way_ / long + .1
                        if not 0 <= v < 1: continue
                        mid = tx + bent * k * v * 2; hw = wide * k * .5 * (1 - v) ** .75 + .3; off = x + .5 - mid
                        if abs(off) < hw: c = TOOTH[0] if abs(off) > hw - 1 or v > .93 else TOOTH[3] if off < -hw * .2 else TOOTH[1] if off > hw * .45 else TOOTH[2]
                p[x, y] = c; continue
            lip = top is not None and (top - 1.6 * k <= y + .5 <= low + 1.6 * k)
            smoke = loopy(x / (9 * k), y / (5 * k) + clock, 8, 0, 6)
            p[x, y] = SOUL[0] if level < .045 else DARK[4] if lip and breath > .1 else DARK[3] if lip or level < .1 else DARK[2] if smoke > .6 and level < .5 else DARK[0] if smoke < .3 else DARK[1]
    if rise > .6:          # its eyes
        wide = (0, .4, .7, 1, 1, 1, .7, 1, 1, .5, .6, .2)[frame]
        for s in (-1, 1):
            ex, ey = cx + s * 24 * k, ground - high * .8
            for j in range(round(-11 * k), round(11 * k) + 1):
                e = j / (11 * k); thick = 3.1 * k * wide * (1 - e * e) ** .6; mid = ey - s * j * .36 + abs(e) * 1.5 * k
                for q in range(round(mid - thick - 1), round(mid + thick + 2)):
                    x, y = round(ex + j), q; d = abs(q + .5 - mid)
                    if 0 <= x < w and 0 <= y < ground and d < thick + 1: p[x, y] = DARK[0] if d > thick else SOUL[1] if d > thick - 1 else SOUL[4] if abs(e + s * .25) < .22 else SOUL[3] if d < thick - 1.8 or abs(e) < .6 else SOUL[2]
    for x in range(w):          # the shadow it stands in
        e = abs(x + .5 - cx) / (half * 1.12)
        if e >= 1: continue
        top = round(ground - 2.4 * k * (1 - e * e) * (.4 + soft(x / (5 * k), frame * .3, 2)))
        for y in range(top, h - (1 if noise(x // 2, 3) < .4 else 0)): p[x, y] = SOUL[0] if y == top and not p[x, max(0, y - 1)][3] else DARK[1] if noise(x // 3, y, 5) < .7 else DARK[2]
    for j in range(round(8) if live else 0):          # what it breathes in
        q = (clock + j * 2) % 6; a = TAU * (j * .382 + .07) ; far = (60 - q * 9) * k; x, y = round(cx + math.cos(a) * far * 1.05), round(my + math.sin(a) * far * .8)
        if 1 < x < w - 1 and 1 < y < ground - 2 and not p[x, y][3]: glint(p, size, x, y, q % 3 == 0, (SOUL[0], SOUL[2], SOUL[4]))
    return tidy(im)


def stolen_soul(direction, frame):
    """A small pale soul that is pulled along, with a thin tail and a frightened face."""
    w, h = 34, 38; f = Field(w, h); a = direction * TAU / 8; ph = TAU * frame / 4; ux, uy = math.cos(a), math.sin(a); nx, ny = -uy, ux; im, p = blank(w, h)
    hx, hy = 17 + ux * 6.5, 19 + uy * 7.5; pts = [(hx - ux * far + nx * wave, hy - uy * far * 1.08 + ny * wave) for far, wave in ((0, 0), (6.5, 1.6 * math.sin(ph)), (13, 2.6 * math.sin(ph - 1.3)), (19.5, 3.2 * math.sin(ph - 2.6)))]
    strand(f, pts[::-1], [.45, 1.7, 3.3, 5.3], 0, 1); f.stamp(hx, hy, 5.5, 100, 0, 1)
    for y in range(h):
        for x in range(w):
            i = y * w + x; d = f.d[i]
            if d > 1: continue
            core = math.hypot(x + .5 - hx, y + .5 - hy)
            p[x, y] = SOUL[0] if d > 0 else SOUL[1] if d > -1 and (f.r[i] < 3 or light(f, i) < 3) else SOUL[4] if core < 3.6 else SOUL[3] if d < -1.6 or core < 5 else SOUL[2]
    fx, fy = round(hx + ux * 1.2 - .5), round(hy + uy * .8 - .5)
    for dx in (-2, 1): p[fx + dx, fy - 1] = p[fx + dx, fy] = DARK[2]
    p[fx - 1, fy + 2] = p[fx, fy + 2] = DARK[3]; p[fx - 1, fy + 3] = p[fx, fy + 3] = SOUL[1]
    q = (frame * 2 + direction) % 4; tx, ty = round(pts[3][0] - ux * (2 + q) + nx * (q - 1.5)), round(pts[3][1] - uy * (2 + q) + ny * (q - 1.5))
    if 1 < tx < w - 1 and 1 < ty < h - 1 and not p[tx, ty][3] and q < 3: glint(p, (w, h), tx, ty, False, (SOUL[0], SOUL[1], SOUL[3]))
    return tidy(im)


FANGS = (((-.8, 7, 6, 2), (-.48, 12, 8, -2), (-.14, 8, 7, 1), (.2, 13, 8, -1), (.52, 9, 7, 2), (.82, 6, 6, -2)), ((-.66, 9, 7, -2), (-.3, 13, 8, 2), (.04, 8, 7, -1), (.36, 12, 8, 1), (.7, 8, 7, -2)))          # the lower and the upper row: where, how long, how wide, how crooked


def soul_snap(frame):
    """Two rows of crooked teeth of shadow bite together. Their gums fray into smoke, a blue-white flash runs along the bite."""
    w, h = 56, 48; size = (w, h); ground = h - 2; im, p = blank(w, h); gap = (8, 12, 14, 0, 1, 0, 0, 0)[frame]; grown = (.6, .9, 1, 1, 1, 1, 1, 1)[frame]; cx = 28 + (1 if frame == 4 else 0)
    def gum(x, row): e = (x + .5 - cx) / 25; return None if abs(e) >= 1 else ((39 - 3.5 * e * e + (1 - grown) * 6, e) if row == 0 else (23 + 3.5 * e * e - gap, e))
    for row in (1, 0):
        for x in range(w):          # the gums: smoke
            line = gum(x, row)
            if line is None: continue
            base, e = line; thick = (1 - e * e) ** .6 * ((3 + 9 * loopy(x / 4.5, frame * .5, 3 + row, 0, 0) ** 1.6) if row else 5.5 + 2 * soft(x / 4, 1, 6)) * grown
            for q in range(round(thick) + 1):
                y = round(base) + (q if row == 0 else -q)
                if not 0 <= y <= ground: continue
                v = soft(x / 3, y / 2.4 - frame * .6 * row, 7 + row); far = q / max(1, thick)
                if far > .5 and v > 1.15 - far * .55: continue
                p[x, y] = SOUL[0] if q >= round(thick) and row else DARK[3] if q == 0 else DARK[1] if v < .6 else DARK[2]
        for tu, long, wide, bent in FANGS[row]:          # the teeth
            tx = cx + tu * 23; base = gum(tx, row)[0]; way_ = -1 if row == 0 else 1; long = long * grown
            for y in range(h):
                v = (y + .5 - base) * way_ / long
                if not -.12 <= v < 1: continue
                mid = tx + bent * v * 1.6; hw = wide * .5 * (1 - max(0, v)) ** .7 + .3
                for x in range(max(0, int(mid - hw - 1)), min(w, int(mid + hw + 2))):
                    off = x + .5 - mid
                    if abs(off) < hw and y < ground: p[x, y] = DARK[0] if abs(off) > hw - 1 or v > .9 else SOUL[2] if off < -hw * .35 else DARK[3] if off > hw * .3 else DARK[4]
    if frame < 3:          # light between them
        for y in range(h):
            for x in range(w):
                if p[x, y][3]: continue
                glow = 1 - math.hypot((x + .5 - cx) / 17, (y + .5 - 31 + gap * .5) / (2 + gap * .42)) + (soft(x / 3, y / 3, frame) - .5) * .5
                if glow > .2: p[x, y] = SOUL[3] if glow > .78 else SOUL[2] if glow > .56 else SOUL[1] if glow > .36 else veil(SOUL[0], 170)
    if frame in (3, 4):          # the bite
        for x in range(1, w - 1):
            e = abs(x - cx) / 27; mid = round(31 - 1.5 * e * e + .8 * math.sin(x * 1.3)); thick = (2.4 if frame == 3 else 1.1) * (1 - e ** 1.6)
            for y in range(round(mid - thick), round(mid + thick) + 1):
                if e < 1: p[x, y] = SOUL[4] if abs(y - mid) < thick * .55 else SOUL[3] if frame == 3 else SOUL[2]
        for j in range(7 if frame == 3 else 4):
            a = TAU * j / 7 + .3; x, y = round(cx + math.cos(a) * (19 + 5 * noise(j, 6))), round(31 + math.sin(a) * (12 + 4 * noise(j, 7)))
            if 1 < x < w - 1 and 1 < y < ground - 1 and not p[x, y][3]: glint(p, size, x, y, j % 2 == 0, (SOUL[0], SOUL[2], SOUL[4]))
    im = tidy(im)
    if frame < 5: return im
    out = fumed(im, (.22, .48, .74)[frame - 5], 3, GONE); lifted, q = blank(w, h); o = out.load()          # the teeth break up into smoke that rises
    for y in range(h):
        for x in range(w):
            sy = y + round((frame - 4) * 1.6 * soft(x / 6, y / 6, 2) * (1 - y / h))
            if sy < h and o[x, sy][3]: q[x, y] = o[x, sy]
    return tidy(lifted, 3)


@functools.lru_cache(None)
def stain(size, seed):
    """A stain of darkness: how deep each spot lies in it, and the streams that run through it to the pit."""
    w, h = size; mx, my = w / 2, h / 2; deep = []
    for y in range(h):
        for x in range(w):
            dx, dy = (x + .5 - mx) / 97, (y + .5 - my) / 62; a = math.atan2(dy, dx)
            deep.append((1 - math.hypot(dx, dy) / (.8 + .2 * loopy(a / TAU * 7, 0, seed, 7)) + (soft(x / 17, y / 11, seed + 1) - .5) * .34 + (soft(x / 5, y / 3.6, seed + 2) - .5) * .12, soft(x / 9, y / 5, seed + 3)))
    paths = []; rng = random.Random(seed)
    for j in range(8):
        a = TAU * (j + rng.random() * .7) / 8; far = (.86, .5, .78, .62, .9, .42, .7, .56)[j]; px, py = math.cos(a) * far, math.sin(a) * far; bend = (1.0, -.7, .45, -1.1, .8, 1.2, -.5, .9)[j]; pts = []
        for step in range(60):
            pts.append((px, py)); r = math.hypot(px, py)
            if r < .1 or (step > 6 and any(math.hypot(px - qx, py - qy) < .045 for other in paths for qx, qy in other[4:])): break
            heading = math.atan2(-py, -px) + bend * min(1, r * 1.3) ** .7 + .5 * math.sin(step * .45 + j * 2); px += math.cos(heading) * .04; py += math.sin(heading) * .04
        paths.append(pts)
    f = Field(w, h)
    for j, pts in enumerate(paths): strand(f, [(mx + x * 92, my + y * 58) for x, y in pts[::3] + [pts[-1]]], [.3, .45, .6, .85], j, j + 1, 5)
    return deep, f, [len(pts) for pts in paths]


def maw_web(frame, size=(200, 144), seed=4):
    """A wide wet stain of darkness, deep in the middle. Thin pale blue streams of unequal length run through it to the pit, some join on the way."""
    grown, beat, fade = stage(frame, 4, 4); w, h = size; im, p = blank(w, h); deep, f, longs = stain(size, seed); clock = beat if beat is not None else frame
    less = (1 - min(1, grown)) * .75 + (0, .2, .4)[fade]
    def level(i): v, fine = deep[i]; return v - less - (max(0, fine - .62 + fade * .14) * 2.4 if fade else 0)
    grid = [level(i) for i in range(w * h)]
    for y in range(h):
        for x in range(w):
            i = y * w + x; v = grid[i]
            if v <= 0: continue
            fine = deep[i][1]; rim = x == 0 or x == w - 1 or y == 0 or y == h - 1 or grid[i - 1] <= 0 or grid[i + 1] <= 0 or grid[i - w] <= 0 or grid[i + w] <= 0
            pit = math.hypot((x + .5 - w / 2) / 13, (y + .5 - h / 2) / 7.5); d = f.d[i]
            if fade == 2: p[x, y] = veil(SOUL[0], 170) if rim else veil(DARK[1], 170) if v > .12 else veil(DARK[2], 110); continue
            if rim: c = SOUL[0]
            elif pit < 1: c = DARK[0] if pit < .8 or y < h / 2 else SOUL[2] if beat in (1, 2) else SOUL[1]          # the pit and its lip
            elif d <= .3 + f.t[i] * .004 and v > .05 and fade == 0:          # a stream
                run = (f.t[i] / 100 * longs[f.id[i] - 1] / 11 - clock / 4 + f.id[i] * .3) % 1
                c = SOUL[4] if run < .1 and f.t[i] > 30 else SOUL[3] if run < .24 else SOUL[2] if run < .5 else SOUL[1] if run < .8 else SOUL[0]
            elif v < .07: c = veil(DARK[2], 170)          # its thin wet edge
            elif v < .1 and fine > .4: c = DARK[4] if grid[i - w - 1] < .06 and fine > .55 else DARK[3]          # a wet shine along the rim
            elif fine > .78 - v * .25 and v < .5: c = DARK[3]
            else: c = DARK[0] if v > .52 + fine * .2 else DARK[1] if v > .26 + fine * .16 else DARK[2]
            p[x, y] = c
    return tidy(im, 3)


# Witching Hour --------------------------------------------------------------------------------------------------------------------
WOOD = ramp("24103c 4c2470 7c3ca0 b060c8 e4a0f0")          # line, shade, body, light, rim
SILVER = ramp("4c4c7c 8c94c0 c4cce8 ecf0ff ffffff")
PINKS = ramp("8c2c84 d850b0 ff8cd0 ffc4ec fff0fa")
HAZE = ((216, 80, 176, 110), (255, 140, 208, 170), (255, 196, 236, 170))
SHEET = ramp("6c4cb0 b4a4e4 e4dcf8 ffffff")          # the little ghost: line, shade, body, light


def clock_tone(u, v, ph, hands):
    """What the clock is made of at one spot: u across from its middle, v down from its top."""
    a = abs(u)
    def wood(half, carve=0.0):
        grain = soft(u / 1.6 + 7, v / 13, 3)
        return WOOD[4] if u < -half + 1.4 else WOOD[1] if u > half - 2.6 or grain < .24 + carve else WOOD[3] if u < -half + 3.4 or grain > .74 else WOOD[2]
    if v < 3: return None
    if v < 13:          # the finial
        ball = math.hypot(u, v - 10)
        return (SILVER[3] if u < -.4 and v < 10 else SILVER[2] if ball < 2.2 else SILVER[1]) if ball < 3.1 or (v < 8 and a < .7 + (v - 3) * .22) else (wood(5) if v > 11.5 and a < 5 else None)
    if v < 27:          # two scrolls
        r = math.hypot(a - 14.5, v - 20.5)
        if r < 6.6: return (SILVER[3] if r < 1.4 else SILVER[1]) if r < 2.3 else WOOD[1] if r < 3.5 else WOOD[4] if u * (1 if u < 0 else -1) < 0 and r > 5.3 and v < 20 else WOOD[3] if r > 5 else WOOD[2]
        rise = 27 - (14 - a) * .62
        return (WOOD[4] if v < rise - 3.6 + 1.3 else WOOD[2] if v < rise - 1 else WOOD[1]) if a < 14 and rise - 5 < v else None
    if v < 30: return (SILVER[3] if v < 28 else SILVER[1] if u > 18 else SILVER[2]) if a < 27.5 else None
    if v < 61:          # the hood and the dial
        if a >= 24.5: return None
        r = math.hypot(u, v - 45)
        if r < 13.6:
            if r > 11.6: return SILVER[3] if u + (v - 45) < -6 else SILVER[0] if u + (v - 45) > 9 else SILVER[1]
            for ang, reach, thick in hands:
                along = u * math.cos(ang) + (v - 45) * math.sin(ang); off = abs(-u * math.sin(ang) + (v - 45) * math.cos(ang))
                if -1.5 < along < reach and off < thick * (1.15 - along / reach * .6): return WOOD[0]
            if r < 1.7: return PINKS[1]
            tick = abs(((math.atan2(v - 45, u) / TAU * 12) + .5) % 1 - .5)
            if 8.6 < r < 10.6 and tick < .1: return WOOD[2]
            return SILVER[4] if math.hypot(u + 3, v - 42) < 5.5 else SILVER[2] if math.hypot(u - 4, v - 49) > 6.5 and u + v - 45 > 5 else SILVER[3]
        if a > 20: return WOOD[4] if u < -22.6 or 20 < u < 21.4 else WOOD[1] if int(v) % 5 == 0 else WOOD[3] if a < 22 else WOOD[2]          # turned columns
        return WOOD[1] if r < 15 or soft(u / 2.2, v / 2.2, 5) < .3 else WOOD[3] if soft(u / 2.2, v / 2.2, 5) > .72 else WOOD[2]
    if v < 65: return (SILVER[3] if v < 62.2 else SILVER[1] if u > 16 else SILVER[2]) if a < 27 - (v - 61) * 1.8 else None
    if v < 101:          # the waist with its window
        if a >= 16.5: return None
        inside = a < 10.5 and v < 97.5 and v > 69 + (1 - (1 - (a / 10.5) ** 2) ** .5) * 7
        if not inside: return SILVER[1] if a < 11.6 and 68 < v < 98.6 and v > 67.6 + (1 - (1 - min(1, a / 11.6) ** 2) ** .5) * 7 else wood(16.5)
        swing = .44 * math.sin(ph); bx, by = math.sin(swing) * 22, 71 + math.cos(swing) * 22; r = math.hypot(u - bx, v - by)
        if r < 4.4: return SILVER[4] if math.hypot(u - bx + 1.2, v - by + 1.2) < 1.9 else PINKS[2] if r > 3.3 else SILVER[3] if u - bx + v - by < 1.5 else SILVER[2]
        if v < by and abs(u - bx * (v - 71) / 22) < .75 and v > 67: return SILVER[2]
        return PINKS[0] if r < 6.4 else WOOD[1] if r < 9 and v > 84 else WOOD[0]
    if v < 104: return (WOOD[4] if v < 102 else WOOD[3]) if a < 20 + (v - 101) * 1.2 else None
    if v < 116:          # the foot
        if a >= 23.5: return None
        gem = a / 10 + abs(v - 110) / 4.2
        return (PINKS[3] if gem < .4 else PINKS[1] if u + (v - 110) > 0 else PINKS[2]) if gem < 1 else WOOD[1] if gem < 1.35 or (a < 17.5 and (abs(v - 105.5) < .6 or abs(v - 114.5) < .6 or a > 16.4)) else wood(23.5)
    if v < 119.2: return (SILVER[3] if u < 0 and a > 21 else SILVER[1] if v > 118 else SILVER[2]) if 13 < a < 24.5 - (v - 116) * .7 else None
    return None


def ghost_clock(frame):
    """A crooked grandfather clock that haunts: its pendulum swings, its hands race, pink mist lies around its foot."""
    w, h = 104, 120; size = (w, h); live = 4 <= frame < 10; clock = (frame - 4) % 6; ph = TAU * clock / 6; im, p = blank(w, h)
    hands = ((TAU * clock / 6 - TAU / 4, 10, 1.3), (-TAU * clock / 3 + 1, 6.6, 1.7)); lean = 1.2 * math.sin(ph) if live else 0
    for y in range(h):
        v = y + .5; bend = 5.5 * math.sin(v / 120 * TAU * .8 + .5) - (v - 60) * .05 + lean * (1 - v / 120)
        for x in range(w):
            c = clock_tone(x + .5 - 52 - bend, v, ph, hands)
            if c: p[x, y] = c
    im = outlined(im, WOOD[0]); p = im.load()
    for y in range(92, h):          # mist around its foot
        for x in range(w):
            if p[x, y][3]: continue
            e = math.hypot((x + .5 - 52) / 50, (y + .5 - 110) / 11); v = soft((x + 6 * math.sin(ph + y / 5)) / 11, y / 3.6, 6) - e * .62
            if v > .12 and e < 1: p[x, y] = HAZE[2] if v > .4 else HAZE[1] if v > .24 else HAZE[0]
    for j in range(7):          # small stars around it
        q = (clock + j * 2) % 6; x, y = round(52 + (noise(j, 1) - .5) * 92), round(10 + noise(j, 2) * 84)
        if 2 < x < w - 2 and 2 < y < h - 2 and q < 4 and all(not p[x + i, y + n][3] for i in (-2, 0, 2) for n in (-2, 0, 2)): glint(p, size, x, y, q in (1, 2), (PINKS[1], PINKS[3], SILVER[4]))
    im = tidy(im)
    return im if live else fumed(im, (.74, .5, .28, .09)[frame], 4, HAZE) if frame < 4 else fumed(im, (.36, .68)[frame - 10], 9, HAZE)


def midnight_ghost(frame):
    """A small sweet ghost in a nightcap floats to the right."""
    w, h = 44, 46; size = (w, h); ph = TAU * frame / 6; bob = 1.5 * math.sin(ph); f = Field(w, h); im, p = blank(w, h); hx, hy = 26, 24 + bob
    strand(f, [(hx, hy), (hx - 3, hy + 9), (hx - 10, hy + 15 + 1.5 * math.sin(ph + 1)), (hx - 18, hy + 14 + 2.5 * math.sin(ph + 2.2))], [9.6, 8.6, 4.6, .6], 1, 1); f.stamp(hx, hy, 9.6, 0, 1, 1)
    f.stamp(hx + 9.5, hy + 5 + math.sin(ph), 2.5, 0, 1.5, 2); f.stamp(hx - 7, hy + 6, 2.2, 0, .5, 2)
    drop = 2.5 * math.sin(ph - 1); cap = [(hx - .5, hy - 11), (hx - 7, hy - 16.5), (hx - 15, hy - 15 + drop * .4), (hx - 20, hy - 9 + drop)]
    strand(f, cap, [5.6, 4.4, 2.8, 1.5], 3, 3); strand(f, [(hx - 8.5, hy - 5.5), (hx - 1, hy - 9), (hx + 7.5, hy - 6.5)], [1.6, 1.9, 1.6], 4, 4); f.stamp(cap[3][0] - 1, cap[3][1] + 2, 3, 0, 5, 5)
    for y in range(h):
        for x in range(w):
            i = y * w + x; d = f.d[i]
            if d > 1: continue
            kind = f.id[i]; tone = light(f, i)
            if kind == 3: c = WOOD[1] if d > 0 else PINKS[4] if tone == 4 else (PINKS[2] if tone >= 2 else PINKS[1]) if int(f.t[i] / 13 + .5) % 2 else (WOOD[3] if tone >= 2 else WOOD[2])
            elif kind in (4, 5): c = SILVER[0] if d > 0 else SILVER[4] if tone >= 3 else SILVER[3] if tone == 2 else SILVER[2]
            else: c = SHEET[0] if d > 0 else SHEET[3] if tone >= 3 else SHEET[2] if tone == 2 else SHEET[1]
            p[x, y] = c
    ey = round(hy - 1); blink = frame == 4
    for ex in (round(hx - 1), round(hx + 5)):
        for q in range(1 if blink else 3): p[ex, ey + q + (1 if blink else 0)] = p[ex + 1, ey + q + (1 if blink else 0)] = WOOD[0]
        if not blink: p[ex, ey] = SHEET[3]
    for x, y in ((hx + 1, hy + 4), (hx + 2, hy + 5), (hx + 3, hy + 5), (hx + 4, hy + 4)): p[round(x), round(y)] = WOOD[1]          # it smiles
    for x in (hx - 4, hx - 3, hx + 7, hx + 8): p[round(x), round(hy + 3)] = PINKS[2]
    for j in range(2):          # stars it leaves behind
        q = (frame + j * 3) % 6; x, y = round(hx - 16 - q * 1.6), round(hy - 2 + j * 20 - 6 + q)
        if 2 < x < w - 2 and 2 < y < h - 2 and q < 4 and not p[x, y][3] and not p[x + 2, y][3]: glint(p, size, x, y, q in (1, 2), (PINKS[1], PINKS[3], SILVER[4]))
    return tidy(im)


def ghost_puff(frame):
    """A puff of pink and silver mist with small stars."""
    w, h = 44, 44; im, p = blank(w, h); far = (0, 4, 7, 9.5, 11.5, 13)[frame]; big = (5, 7.6, 7.8, 7.6, 7.4, 7)[frame]
    lobes = [(22 + math.cos(a) * far, 22 + math.sin(a) * far * .9 - frame * .4, big * (.8 + .4 * noise(j, 3))) for j, a in enumerate(TAU * (j + .25) / 5 for j in range(5))]
    def level(x, y): return max(1 - math.hypot(x + .5 - lx, y + .5 - ly) / r for lx, ly, r in lobes) - max(0, 1 - math.hypot(x - 22, y - 22) / (far * .95 + .1)) * frame * .2 - (soft(x / 4, y / 4, 5) * .3 if frame > 2 else 0)
    grid = [[level(x, y) for x in range(w)] for y in range(h)]
    for y in range(1, h - 1):
        for x in range(1, w - 1):
            v = grid[y][x]
            if v <= 0: continue
            rim = min(grid[y - 1][x], grid[y][x - 1], grid[y + 1][x], grid[y][x + 1]) <= 0; lit = v - (y - 22) * .012 - (x - 22) * .008
            if frame >= 4: p[x, y] = (PINKS[1] if frame == 4 else HAZE[0]) if rim else HAZE[2] if lit > .4 else HAZE[1]
            else: p[x, y] = (PINKS[1] if grid[y + 1][x] <= 0 or grid[y][x + 1] <= 0 else PINKS[2]) if rim else SILVER[4] if lit > .62 or frame == 0 else PINKS[4] if lit > .32 else PINKS[3] if lit > .14 else PINKS[2]
    for j in range(4 if frame < 5 else 0):          # stars fly out of it
        a = TAU * (j + .7) / 4; reach = far + 5 + j % 2 * 2; x, y = round(22 + math.cos(a) * reach), round(22 + math.sin(a) * reach)
        if 2 < x < w - 2 and 2 < y < h - 2 and not p[x, y][3]: glint(p, (w, h), x, y, frame in (1, 2, 3) and j % 2 == 0 or frame == 0, (PINKS[1], PINKS[3], SILVER[4]))
    return tidy(im)


def midnight_web(frame, size=(200, 144), seed=3):
    """Moonlight falls slanted through a pointed window onto the ground. Pink mist drifts over it, small stars glimmer."""
    grown, beat, fade = stage(frame, 4, 4); w, h = size; im, p = blank(w, h); reach = min(1, grown); ph = TAU * (beat if beat is not None else frame * .5) / 4
    ax, ay, bx, by = 40, 8, 44, -55; det = ax * by - ay * bx
    def pane(x, y):
        dx, dy = x + .5 - w / 2 + 4, y + .5 - h / 2 - 2; a = (dx * by - dy * bx) / det; b = (ax * dy - ay * dx) / det
        if abs(a) >= 1 or b < -1 or b > 1 or max(abs(a), abs(b)) > reach * 1.05: return 0
        if b > .4 and abs(a) > 1 - ((b - .4) / .6) ** 1.6: return 0
        if abs(a) < .075 and b < .52: return 0          # the bars of the window
        if abs(b + .38) < .042 or abs(b - .16) < .042: return 0
        if b > .4 and abs(abs(a) - (.075 + (b - .52) * .9)) < .06 and b > .52: return 0
        return 1 + (a + b * .4 + 1.4) / 2.8
    grid = [[pane(x, y) for x in range(w)] for y in range(h)]
    def mist(x, y):
        e = math.hypot((x + .5 - w / 2) / 98, (y + .5 - h / 2) / 68)
        return soft((x + 7 * math.sin(ph + y / 9)) / 30, (y + 3 * math.sin(ph + x / 17)) / 6.5, seed) * .7 + soft(x / 9, y / 4, seed + 1) * .3 - .6 - max(0, e - reach * .7) * .6 - fade * .05 if e < reach else -1
    for y in range(h):
        for x in range(w):
            g = grid[y][x]; m = mist(x, y)
            if g:
                rim = not (grid[y - 1][x] and grid[y + 1][x] and grid[y][x - 1] and grid[y][x + 1]) if 0 < y < h - 1 and 0 < x < w - 1 else True; shine = soft(x / 26, y / 18, seed + 2) * .4 + (g - 1) * .66 + .12 * math.sin(ph + x / 21 + y / 30)
                c = (SHEET[0] if fade == 0 else veil(SHEET[0], 170)) if rim else veil(SILVER[4], 170) if shine > .68 else veil(SILVER[3], 170) if shine > .5 else veil(SILVER[2], 170) if shine > .36 else veil(SHEET[1], 170)
                if fade == 2: c = veil(SHEET[1], 110) if not rim else veil(SHEET[0], 110)
                if m > .02 and fade < 2: c = HAZE[2] if m > .09 else HAZE[1]
                p[x, y] = c
            elif m > 0: p[x, y] = (PINKS[1] if mist(x, y + 1) <= 0 and fade == 0 else HAZE[2] if m > .1 else HAZE[1] if m > .04 else HAZE[0]) if fade < 2 else HAZE[0]
    for j in range(13 if fade == 0 else 0):          # small stars
        a = TAU * noise(j, 1, seed); far = (.25 + .7 * noise(j, 2, seed)) * reach; x, y = round(w / 2 + math.cos(a) * far * 90), round(h / 2 + math.sin(a) * far * 62); q = ((beat or 0) + j) % 4
        if 2 < x < w - 2 and 2 < y < h - 2 and q < 3: glint(p, size, x, y, q == 1, (PINKS[1], PINKS[3], SILVER[4]))
    return tidy(im)


def pictures():
    return {
        "grave_hand": ([grave_hand(i) for i in range(12)], 1, 12, False, False), "catacomb_web": ([catacomb_web(i) for i in range(10)], 1, 9, False, False), "ember_wisp": ([ember_wisp(i) for i in range(4)], 1, 9, True, False),
        "plague_doctor": ([plague_doctor(i) for i in range(12)], 1, 9, False, False), "plague_fume": ([plague_fume(i) for i in range(6)], 1, 10, True, False), "fume_hit": ([fume_hit(i) for i in range(6)], 1, 13, False, False), "plague_ground": ([plague_ground(i) for i in range(10)], 1, 9, False, False),
        "soul_maw": ([soul_maw(i) for i in range(12)], 1, 10, False, False), "stolen_soul": ([stolen_soul(d, i) for d in range(8) for i in range(4)], 8, 11, True, False), "soul_snap": ([soul_snap(i) for i in range(8)], 1, 15, False, False), "maw_web": ([maw_web(i) for i in range(10)], 1, 10, False, False),
        "ghost_clock": ([ghost_clock(i) for i in range(12)], 1, 9, False, False), "midnight_ghost": ([midnight_ghost(i) for i in range(6)], 1, 10, True, False), "ghost_puff": ([ghost_puff(i) for i in range(6)], 1, 14, False, False), "midnight_web": ([midnight_web(i) for i in range(10)], 1, 10, False, False),
    }


def icons():
    doctor = plague_doctor(5, .6)
    return {"GHOST+GROUND": grave_hand(4, .62), "GHOST+POISON": doctor.crop((8, 2, 56, 50)), "DARK+GHOST": soul_maw(6, .37), "FAIRY+GHOST": midnight_ghost(1)}
