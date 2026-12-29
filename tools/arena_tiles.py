#!/usr/bin/env python3
"""Makes the tiles of all arenas: a sheet and a tile book for each one in assets/arenas, weather, mist and clouds in assets/world.

    python tools/arena_tiles.py                       everything
    python tools/arena_tiles.py volcano graveyard     only these
    python tools/arena_tiles.py air                   only weather, mist and clouds
    python tools/arena_tiles.py --source PATH         another copy of the sources

One function for each arena. What an arena is made of is taken over from the sources, recoloured or drawn here; how it is put
together stands in data/arenas. Every run also refreshes the table in CREDITS.md."""
import argparse, json, sys
import places
sys.dont_write_bytecode = True
from tile_forge import *
from arena_art import *

SEASONS = ("General", "GeneralSummer", "GeneralAutumn", "GeneralWinter")
ARENAS = {}


def arena(seasons=1):
    def keep(f): ARENAS[f.__name__] = (f, seasons); return f
    return keep


# --- grounds and edges that several arenas share ---------------------------------------------------------------------------------

def meadow(b): return b.grid([[0x8, 0x9, 0x1, 0x9], [0x11, 0x1, 0x8, 0x11], [0x1, 0x8, 0x9, 0x1], [0x10, 0x11, 0x1, 0x10]])


def path_rim(upper, lower, seed=1, line=0.84, wide=3):
    """Like the paths of the games: a soft band of both colours, then a dark jagged line."""
    u, l = mean(upper), mean(lower); return Rim([(1, None), (wide, mix(u, l, 0.55)), (1, shade(u, line))], seed=seed)


def soft_rim(upper, lower, seed=1): u, l = mean(upper), mean(lower); return Rim([(1, None), (2, mix(u, l, 0.65)), (2, mix(u, l, 0.3))], seed=seed)


def bank_rim(earth=("8a6a54", "74543f", "5c4038"), light="c8a888", seed=1, shadow=0.72):
    """Water that lies lower than the land around it."""
    a, m, d = earth
    return Rim(n=[(1, None), (1, light), (2, [a, m, m, d, a]), (1, d), (2, shadow), (1, shadow * 1.15)], w=[(1, None), (1, light), (2, [a, m, d]), (1, d), (1, shadow)], e=[(1, None), (1, light), (2, [a, m, d]), (1, d)], s_=[(1, None), (1, [a, light, a]), (1, d)], seed=seed, radius=7)


def raised_rim(front, light, line, seed=1, high=4, wave=1, radius=12, wet=True):
    """Ground that lies a little higher than what is around it, like an island or a slab: its front can be seen at the lower edge."""
    foam = [(1, light + "70" if isinstance(light, str) else tuple(light) + (110,))] if wet else [(1, (12, 12, 24, 70))]
    return Rim(n=[(1, None), (1, line), (1, light)], w=[(1, None), (1, line), (1, light)], s_=foam + [(1, line), (high, front), (1, light)], seed=seed, wave=wave, radius=radius)


def warning_rim(yellow, black, line):
    """Slanting stripes around a place where one should not stand."""
    stripes = empty(16, 4)
    for x in range(16):
        for y in range(4): stripes.putpixel((x, y), rgb(yellow if (x + y) % 16 < 8 else black) + (255,))
    return Rim([(1, line), (4, stripes), (1, line)], wave=0, radius=3)


def cave_wall(b, f=lambda i: i, spot=0x2CF):
    """Rock walls as in every cave of the games: all of them share the same numbers."""
    top = f(b.grid([[0x291] * 4, [0x291, 0x291, spot, 0x291], [0x291] * 4, [spot, 0x291, 0x291, 0x291]])); s = lambda m: f(b.one(m, "top"))
    def rim(tile, state, px, py):
        west, north = px % 2 == 0, py % 2 == 0
        if state == 0 and north: return s(0x288 if west else 0x28A)
        if state == 1 and north: return f(b.one(0x289))
        if state == 2: return s(0x290 if west else 0x292)
        if state == 3 and not north: return f(b.one(0x29C if west else 0x29B))
        return tile
    front = spread(s(0x299), SPAN, T); return top, rim, front, [s(0x298), s(0x29A), s(0x299), s(0x299)]


# --- things that several arenas share --------------------------------------------------------------------------------------------

def snowed(im, deep=3, seed=2):
    """Snow on everything that can be seen from above."""
    out = im.copy(); px = out.load(); swing = waves(seed, 1)
    for x in range(im.width):
        top = next((y for y in range(im.height) if px[x, y][3] == 255), im.height)
        for i in range(deep + (swing[x % 64] if deep > 2 else 0)):
            if top + i < im.height and px[x, top + i][3] == 255: px[x, top + i] = rgb("e8f0f8" if i < deep - 1 else "a8bcd4") + (255,)
    return out


COTTAGE = [[0x2A4, 0x2A5, 0x2A6, 0x353, 0x2A7], [0x2A8, 0x2A9, 0x2A9, 0x354, 0x2AA], [0x2B0, 0x2B1, 0x2B2, 0x2B3, 0x2AB], [0x2B8, 0x2BF, 0x2B9, 0x2BA, 0x2BB]]


def tree(b, floor, like=None):
    """The fir of the games with its tip. like: the same blocks in summer, because snow on the tree has the colours of the snow around it."""
    im = over(b.grid([[0x0E, 0x0F], [None, None], [None, None]], "top"), b.grid([[None, None], [0x1E, 0x1F], [0x26, 0x27]], "top"), b.grid([[None, None], [None, None], [0x26, 0x27]]))
    return masked(im, tree(like, meadow(like))) if like else without(im, floor)


def palm_tree(b):
    """The palm of the glasshouse in Mossgate, 4 x 5 tiles."""
    return without(b.grid([[0x32F, 0x330, 0x331, 0x332], [0x333, 0x334, 0x335, 0x336], [0x337, 0x338, 0x339, 0x33A], [0x33B, 0x33C, 0x33D, 0x8], [0x8, 0x33E, 0x33F, 0x8]]), meadow(b))


def wide_tree(b):
    """The flat tree of the Safari Zone. The dark ring of grass around it becomes a shadow, so that it fits every ground."""
    return swap(without(b.grid([[0x310, 0x311, 0x312], [0x318, 0x319, 0x31A], [0x30B, 0x306, 0x30C], [0x30D, 0x30E, 0x30F]]), meadow(b)), {"39ac9c": "10142038", "398b62": "10142060", "73cda4": "10142038", "41b48b": None, "a4e6c5": None})


def ripples(base, light, count, seed, dark=None):
    """Eight pictures of water that is only ankle deep: rings of light come, grow and go."""
    r = random.Random(seed); rings = [(r.randrange(SPAN), r.randrange(SPAN), r.randrange(PHASES), r.random() < 0.3) for _ in range(count)]; base = spread(base); out = []
    for p in range(PHASES):
        im = base.copy(); px = im.load()
        def dash(x, y, c):
            q = px[x % SPAN, y % SPAN]; px[x % SPAN, y % SPAN] = mix(q, c, 0.8) + (255,)
        for x, y, start, low in rings:
            age = (p + start) % PHASES; half = (1, 2, 3, 4, 5, 6, 0, 0)[age]; c = dark if low and dark else light
            for i in range(-half, half + 1):
                if age < 3 or abs(i) >= age - 1: dash(x + i, y + (1 if abs(i) > 3 else 0), c)
        out.append(im)
    return out


SHARDS = ([(4, 11, 4, 6, -1), (11, 14, 5, 8, 1)], [(11, 9, 4, 6, 1), (5, 15, 4, 7, -1)], [(8, 13, 5, 9, 0)])


BIG_SPIKES = [(9, 40, 11, 26, -4), (24, 41, 11, 22, 5), (16, 44, 14, 38, 0)]


def crystal(colours, spikes, w=16, h=24):
    """A group of crystals. colours: line, dark side, light side, gleam. spikes: (middle, foot, width, height, lean) each, back to front."""
    line, dark, light, gleam = map(rgb, colours); im = Image.new("RGBA", (w, h)); d = ImageDraw.Draw(im)
    for x, y, wide, high, lean in spikes:
        a = wide / 2; neck = y - high + wide * 0.7; top = (x + lean, y - high); left, right, middle = (x - a + lean * 0.7, neck), (x + a + lean * 0.7, neck), (x + lean * 0.7 - a * 0.15, neck + a * 0.5)
        d.polygon([(x - a, y - 1), left, top, right, (x + a, y - 1), (x, y)], fill=dark + (255,), outline=line + (255,)); d.polygon([(x - a + 1, y - 2), (left[0] + 1, left[1]), (top[0], top[1] + 1), middle, (x - a * 0.1, y - 1)], fill=light + (255,)); d.line([(x - a + 1.5, y - 4), (left[0] + 1.5, left[1] + 1)], fill=gleam + (255,)); im.putpixel((max(0, min(w - 1, round(top[0]))), max(0, min(h - 1, round(top[1]) + 1))), gleam + (255,))
    return im


def streaks(colour, light, dark, seed, count=9):
    """Blank ice: slanting gleams and a few fine cracks."""
    im = empty(colour=colour); r = random.Random(seed); px = im.load()
    for _ in range(count):
        x, y, n = r.randrange(SPAN), r.randrange(SPAN), r.randint(6, 15); two = r.random() < 0.7
        for i in range(n):
            for o in ((0, 1) if i not in (0, n - 1) else (0,)): px[(x + i + o) % SPAN, (y - i) % SPAN] = rgb(light) + (255,)
            if two and 2 < i < n - 1: px[(x + i + 5) % SPAN, (y - i + 1) % SPAN] = rgb(light) + (255,)
    for _ in range(4):
        x, y = r.randrange(SPAN), r.randrange(SPAN); way = r.choice((-1, 1))
        for i in range(r.randint(7, 13)): px[x % SPAN, y % SPAN] = rgb(dark) + (255,); x += r.choice((0, 1, 1)); y += r.choice((way, way, 0))
    return im


def forest(b, floor, f=lambda i: i, like=None):
    """Firs close together, one for each plot: top, rim, front, ends and tips for Book.wall. like: see tree()."""
    grass = lambda rows: f(masked(b.grid(rows), without(like.grid(rows), meadow(like))) if like else without(b.grid(rows), floor)); top = f(b.grid([[0x1C, 0x1D], [0x14, 0x15]])); sides = [grass([[0x1E], [0x16]] * 2), grass([[0x1F], [0x17]] * 2)]
    def rim(tile, state, px, py): return sides[px % 2].crop((0, (py % 2) * T, T, (py % 2 + 1) * T)) if state in (0, 2) else tile
    foot = lambda m: f(b.one(m)); return top, rim, spread(grass([[0x24, 0x25]]), SPAN, T), [grass([[0x26]]), grass([[0x27]]), foot(0x24), foot(0x25)], spread(f(b.grid([[0x0E, 0x0F]], "top")), SPAN, T)


def cap(colour, line, light, wide=2):
    """Top of a wall in a building, and its rim."""
    return empty(colour=colour), Rim([(1, line), (wide, light)], e=[(1, line), (wide, shade(colour, 0.9))], wave=0, radius=2)


def hedge(colours, seed=3):
    """A cut hedge, two rows high: top, rim and front for Book.wall. colours from dark to bright."""
    line, dark, mid, light = colours; leaf = [art("ab\nb.", {"a": light, "b": dark}), art("a.\n.b", {"a": light, "b": dark}), art("aa", {"a": light})]; top = scatter(empty(colour=mid), leaf, 150, seed, 3)
    front = scatter(empty(SPAN, SPAN, mix(dark, mid, 0.35)), [art("ab\nb.", {"a": mid, "b": line}), art("a", {"a": mid}), art("b.\n.b", {"b": line})], 130, seed + 1, 3).crop((0, 0, SPAN, T)); d = ImageDraw.Draw(front); d.line((0, 0, SPAN, 0), fill=rgb(light) + (255,)); d.rectangle((0, 13, SPAN, 15), fill=rgb(line) + (255,))
    return top, Rim([(1, line), (1, light)], e=[(1, line), (1, dark)], wave=1, radius=5, seed=seed), front


def several(o, name, pictures, solid=False):
    """Variants of a small thing: name_1, name_2 and so on."""
    for i, p in enumerate(pictures): o.thing(f"{name}_{i + 1}", p, solid=solid)


def sprinkled(colours, seed, count=9, shapes=("a", "ab", "a\nb")):
    """A tile with a few loose petals or crumbs."""
    r = random.Random(seed); im = empty(T, T); looks = [art(s, colours) for s in shapes]
    for _ in range(count): paste(im, r.choice(looks), r.randrange(15), r.randrange(15))
    return im


def shifted(im, places):
    """The same small drawing at several places of a tile, so that many of them do not stand in rows."""
    out = []
    for x, y in places: t = empty(T, T); paste(t, im, x, y); out.append(t)
    return out


def over_rows(*rows):
    """Pictures one below the other."""
    out = empty(rows[0].width, sum(r.height for r in rows)); y = 0
    for r in rows: out.paste(r, (0, y)); y += r.height
    return out


def blossom(im, colours=("6c3450", "b05c80", "dc88a4", "f4b4c4", "fce0e4")):
    """Green leaves turn into blossoms, wood and shadows stay."""
    f = ramp(*colours, low=0.18, high=0.86)
    def turn(r, g, b): return f(r, g, b) if g > r * 1.08 and g > b * 1.15 else (r, g, b)
    return recolour(im, turn)


def rowing_boat(b):
    """The boat of Hollowbrook without the shadow of its jetty."""
    im = b.grid([[0x37D, 0x384]], "top"); px = im.load()
    for y in range(4):
        for x in range(im.width):
            if px[x, y][3] and px[x, y][0] < px[x, y][2] + 12: px[x, y] = (0, 0, 0, 0)
    return im


def bloom(b, *colours):
    """The red flowers of the games in other colours, from dark to bright."""
    f = ramp(*colours, low=0.3, high=0.8)
    return recolour(without(b.one(0x04), meadow(b)), lambda r, g, b_: f(r, g, b_) if r > g * 1.1 else (r, g, b_))


def tufts(dark, light, places=((1, 3), (6, 8), (4, 1))):
    """A small tuft of dry grass at several places of a tile."""
    return shifted(art("a....b..a\n.a..b..a.\n.ab.b.ab.\n..ab.ab..\n..abbab..", {"a": dark, "b": light}), places)


def bricks(colours, line, light, seed=1, w=16, h=8, size=SPAN):
    """A floor or a wall of bricks, each second row is shifted by half a brick."""
    im = empty(size, size, line); d = ImageDraw.Draw(im); r = random.Random(seed)
    for y in range(0, size, h):
        row = [r.choice(colours) for _ in range(size // w)]
        for i in range(size // w + 1):
            x = i * w - (w // 2 if y // h % 2 else 0); c = row[i % (size // w)]; d.rectangle((x, y, x + w - 2, y + h - 2), fill=rgb(c) + (255,)); d.line((x, y, x + w - 2, y), fill=mix(c, light, 0.35) + (255,)); d.line((x, y, x, y + h - 2), fill=mix(c, light, 0.2) + (255,))
    return im


def rock_front(colours, line, seed=1, h=32, fringe=None, layers=0):
    """The front of a cliff, 64 pixels wide: pillars of rock with cracks. fringe: colours of the grass that hangs over it, layers: rows of a quarry."""
    im = empty(SPAN, h); px = im.load(); r = random.Random(seed); n = noise(SPAN, 9, seed); m = noise(SPAN, 4, seed + 1); cs = [rgb(c) for c in colours]; swing = waves(seed, 2)
    for y in range(h):
        for x in range(SPAN):
            v = n[(y // 3) % SPAN][x] * 0.6 + m[y % SPAN][x] * 0.4 - 0.16 * y / h + 0.08; c = cs[max(0, min(len(cs) - 1, int(v * len(cs))))]; px[x, y] = c + (255,)
    d = ImageDraw.Draw(im)
    for _ in range(7):
        x, y = r.randrange(SPAN), r.randrange(2, h - 6)
        for i in range(r.randint(5, 13)):
            if y + i < h: px[(x + i // 4) % SPAN, y + i] = rgb(line) + (255,); px[(x + i // 4 + 1) % SPAN, y + i] = cs[-1] + (255,)
    if layers:
        for y in range(layers, h, layers):
            d.line((0, y, SPAN, y), fill=rgb(line) + (255,)); d.line((0, y + 1, SPAN, y + 1), fill=cs[-1] + (255,))
            for x in range((y // layers % 2) * 6 + 3, SPAN, 12): d.line((x, y - layers + 3, x, y - 3), fill=shade(cs[0], 0.95) + (255,))
    d.rectangle((0, h - 3, SPAN, h - 1), fill=rgb(line) + (255,)); d.line((0, h - 4, SPAN, h - 4), fill=shade(cs[0], 0.85) + (255,))
    if fringe:
        for x in range(SPAN):
            deep = 3 + swing[x] + (x * 7 % 5 == 0) * 2
            for y in range(deep): px[x, y] = rgb(fringe[1] if y < deep - 1 else fringe[0]) + (255,)
    return im


def slabs(colours, line, light, w=16, h=16, seed=1, joint=0.0):
    """A floor of square slabs. joint: share of slabs that are darker."""
    im = empty(colour=line); d = ImageDraw.Draw(im); r = random.Random(seed)
    for y in range(0, SPAN, h):
        for x in range(0, SPAN, w):
            c = r.choice(colours); c = shade(c, 0.92) if r.random() < joint else rgb(c); d.rectangle((x, y, x + w - 2, y + h - 2), fill=c + (255,)); d.line((x, y, x + w - 2, y), fill=mix(c, light, 0.45) + (255,)); d.line((x, y, x, y + h - 2), fill=mix(c, light, 0.3) + (255,)); d.line((x + 1, y + h - 2, x + w - 2, y + h - 2), fill=shade(c, 0.9) + (255,))
    return im


def plain_ends(front):
    """Ends of a wall whose front has windows in its middle: they are cut from a front without any."""
    return [end_of(front, a) for a in ("w", "e", "iw", "ie")]


def bridge(o):
    """Boards over water, for arenas that are put together from pieces."""
    o.ground("bridge", plank_picture(("94744e", "a07e56", "866846"), "5c4430", "bc9a70")); o.edge("bridge", raised_rim(["3c3026", "4a3a2c", "30261e"], "c4a478", "2c2018", 4, 5, 0, 3))


# --- the arenas ------------------------------------------------------------------------------------------------------------------

@arena(seasons=4)
def village_green(o):
    b = Blocks(SEASONS[o.season], "Hollowbrook"); calm = (tone(0.8, 0.92), tone(0.85, 0.9), tone(0.85, 0.95), tone(1.0, 0.7, tint="5c78b0", amount=0.3))[o.season]; things = tone(0.95, 0.97); floor = meadow(b)
    grass = o.ground("grass", recolour(floor, calm)); high = recolour(b.one(0x0D), tone(0.8, 0.9) if o.season < 3 else calm); high = Image.blend(high, empty(16, 16, mean(grass)), 0.35 if o.season < 3 else 0.55)
    o.ground("high", high); o.edge("high", Rim([(1, None), (1, shade(mean(grass), 0.86))], seed=4))
    path = o.ground("path", recolour(b.grid([[0xDC, 0xDC], [0xDC, 0xDC]]), tone(0.72, 0.75))); o.edge("path", path_rim(path, grass, 2))
    cobbles = o.ground("cobbles", recolour(b.one(0x1C1), tone(0.8, 0.72))); o.edge("cobbles", Rim([(1, None), (1, shade(mean(cobbles), 0.72)), (2, shade(mean(cobbles), 1.08)), (1, 0.86)], wave=0, radius=3))
    water = o.ground("water", recolour([p for p in b.moving(0x12B)], tone(0.75, 0.92))); o.edge("water", bank_rim(seed=5))
    cold = (lambda im, deep=3: snowed(im, deep)) if o.season == 3 else (lambda im, deep=0: im); f = lambda rows, part="top": recolour(b.grid(rows, part), things)
    summer = Blocks("General", "Hollowbrook"); o.thing("fir", recolour(tree(b, floor, summer if o.season == 3 else None), things), 2)
    o.thing("bush", f([[0x05]])); o.thing("rock", f([[0x9F]])); o.thing("bench", cold(f([[0x37A, 0x381]]), 2)); o.thing("logs", cold(f([[0x37B, 0x382]]))); o.thing("barrel", cold(f([[0x388]]))); o.thing("pumpkin", cold(f([[0x389]]), 2)); o.thing("sign", cold(f([[0x03]]), 2))
    o.thing("flowers", recolour(without(b.one(0x04), floor), things) if o.season < 3 else recolour(masked(b.one(0x04), without(summer.one(0x04), meadow(summer))), ramp("5a7080", "7e98ac", "a8c0d8", "d8e8f4")), solid=False); o.thing("well", cold(f([[0x37E, 0x385], [0x37F, 0x386], [0x380, 0x387]]), 5), 2)
    o.thing("lamp", f([[0x370], [0x373]]))
    house = lambda rows: cold(recolour(without(b.grid(rows), floor), things), 9); o.thing("house", house([[0x343, 0x344, 0x345, 0x355, 0x346], [0x347, 0x348, 0x348, 0x356, 0x349], [0x34B, 0x34C, 0x34D, 0x34E, 0x34A], [0x34F, 0x2BF, 0x350, 0x351, 0x352]]), 3)
    o.thing("cottage", house(COTTAGE), 3)
    o.thing("fence", f([[0xDE]])); bridge(o)
    leaves = (("3c6430", "548040", "74a050", "a4c870"), ("34582c", "4c7838", "6c9c48", "98bc60"), ("7c4420", "a8602c", "c8883c", "e4b45c"), ("44584c", "5c7464", "7c9484", "a4b8a8"))[o.season]; oak = fruit_tree(leaves, leaves[1:]); o.thing("oak", snowed(oak, 6) if o.season == 3 else oak, 1, flags=".#.")
    for i, m in enumerate((0x38B, 0x38C, 0x38D)): o.thing(f"leaves_{i + 1}", f([[m]]) if o.season == 2 else empty(16, 16), solid=False)


def cracks(size, cells, seed):
    """Distance to the border between the nearest two of some points, without a seam: a net of cracks."""
    r = random.Random(seed); n = size // cells; pts = [((i + r.random()) * n, (j + r.random()) * n) for i in range(cells) for j in range(cells)]; out = [[0.0] * size for _ in range(size)]
    for y in range(size):
        for x in range(size):
            d = sorted(math.hypot(min(abs(x - a), size - abs(x - a)), min(abs(y - c), size - abs(y - c))) for a, c in pts); out[y][x] = d[1] - d[0]
    return out


def glow(size, net, seed, rock, colours):
    """Eight pictures of rock with a net of glowing cracks."""
    n = noise(size, 4, seed); out = []
    for p in range(PHASES):
        im = rock.copy(); px = im.load()
        for y in range(size):
            for x in range(size):
                heat = 0.62 + 0.38 * math.sin(math.tau * (p / PHASES + n[y][x] * 1.5)); d = net[y][x]
                if d < 1.0: px[x, y] = mix(colours[0], colours[1], heat) + (255,)
                elif d < 2.2: px[x, y] = mix(px[x, y], colours[2], 0.35 + 0.25 * heat) + (255,)
        out.append(im)
    return out


def sparking(size, net, seed, rock, dark, light, halo):
    """Eight pictures of cracked ground through which electricity runs now here and now there."""
    n = noise(size, 5, seed); out = []
    for p in range(PHASES):
        im = rock.copy(); px = im.load()
        for y in range(size):
            for x in range(size):
                d = net[y][x]
                if d >= 2.2: continue
                heat = max(0.0, math.sin(math.tau * (p / PHASES + n[y][x] * 3))) ** 3
                if d < 1.0: px[x, y] = mix(dark, light, heat) + (254 if heat > 0.4 else 255,)
                elif heat > 0.4: px[x, y] = mix(px[x, y], halo, 0.6 * heat) + (255,)
        out.append(im)
    return out


def trellis(vines):
    """A wooden frame of 3 x 2 tiles with vines growing on it."""
    im = empty(48, 32); paste(im, shadow(48, 6, 80), 0, 26); paste(im, vines.crop((3, 0, 45, 26)), 3, 4); d = ImageDraw.Draw(im)
    for x in (0, 43): d.rectangle((x, 1, x + 4, 31), fill=rgb("241a18") + (255,)); d.rectangle((x + 1, 2, x + 3, 30), fill=rgb("94684a") + (255,)); d.line((x + 1, 2, x + 1, 30), fill=rgb("c09064") + (255,))
    d.rectangle((0, 1, 47, 5), fill=rgb("241a18") + (255,)); d.rectangle((1, 2, 46, 4), fill=rgb("94684a") + (255,)); d.line((1, 2, 46, 2), fill=rgb("c09064") + (255,)); return im


def window_light(colour="fff0b8", alpha=34):
    """What the sun paints on the floor through the panes of a roof, 5 x 3 tiles."""
    im = empty(80, 48); d = ImageDraw.Draw(im)
    for i in range(3):
        for j in range(2): x, y = 2 + i * 21 + (1 - j) * 11, 2 + j * 23; d.polygon([(x + 10, y), (x + 28, y), (x + 18, y + 20), (x, y + 20)], fill=rgb(colour) + (alpha,))
    return im


def smouldering(boards, seed):
    """Eight pictures of charred boards with embers in the gaps between them."""
    n, m = noise(SPAN, 3, seed, 2), noise(SPAN, 3, seed + 1); out = []
    for p in range(PHASES):
        im = boards.copy(); px = im.load()
        for y in range(SPAN):
            for x in range(SPAN):
                heat = (n[y][x] - 0.56) * 6 + 0.3 * math.sin(math.tau * (p / PHASES + m[y][x] * 2)); gap = y % 4 == 3
                if gap and heat > 0.15: px[x, y] = mix("7c2c18", "e88c38", min(1.0, heat * 0.9)) + (254,)
                elif heat > 0.75: px[x, y] = mix(px[x, y], "9c4020", min(0.6, heat - 0.5)) + (255,)
        out.append(im)
    return out


def molten(colours, seed, size=SPAN, cells=5):
    """Eight pictures of something thick and hot that heaves slowly."""
    a, c = noise(size, cells, seed, 2), noise(size, cells, seed + 1); out = []
    for p in range(PHASES):
        im = Image.new("RGBA", (size, size)); px = im.load()
        for y in range(size):
            for x in range(size):
                v = a[y][x] + 0.13 * math.sin(math.tau * (p / PHASES + c[y][x] * 2)); px[x, y] = rgb(colours[max(0, min(len(colours) - 1, int((v - 0.22) / 0.56 * len(colours))))]) + (255,)
        out.append(im)
    return out


@arena()
def volcano(o):
    b = Blocks("General", "MtEmber"); dark = lambda i: fit_ramp(i, "3a2e34", "4a3a3e", "57444a", "664f50"); wall = lambda i: recolour(i, ramp("2a1c22", "4c2c2e", "74443a", "9a6a54", "b08468", low=0.1, high=0.86))
    floor = o.ground("rock", dark(b.one(0x281))); ash = o.ground("ash", fit_ramp(b.one(0x281), "6a605e", "746a66", "7e746e", "8a807a")); o.edge("ash", soft_rim(ash, floor, 3))
    net = cracks(SPAN, 4, 11); hot = o.ground("embers", glow(SPAN, net, 5, spread(fit_ramp(b.one(0x281), "2c2228", "34282c", "3c2e30", "443434")), ("8c3420", "d87030", "5c2420"))); o.edge("embers", Rim([(1, None), (1, (30, 20, 24, 110)), (2, 0.86)], seed=6))
    lava = o.ground("lava", glowing(molten(("a83018", "c4461c", "da6424", "e88430", "f0a444"), 9))); o.edge("lava", Rim(n=[(1, None), (3, ["2a1c22", "3a2426", "4c2c2e"]), (1, "1e1418"), (2, 0.7), (1, 0.85)], s_=[(1, None), (1, ["4c2c2e", "74443a"]), (1, "f8c868")], w=[(1, None), (2, ["2a1c22", "3a2426"]), (1, "1e1418"), (1, 0.8)], seed=7, radius=8))
    o.wall("cliff", *cave_wall(b, wall))
    s = lambda rows: wall(b.grid(rows, "top")); o.thing("boulder", s([[0x282]])); o.thing("boulders", s([[0x283]])); o.thing("pebbles", relief(b.one(0x283), b.one(0x281), 0.5), solid=False)
    o.thing("crater", relief(b.grid([[0x2D5, 0x2D6], [0x2DD, 0x2DE]]), b.one(0x281)), 2, solid=False)
    black = ("241c28", "3c3040", "5c4c58", "8c7880"); fire = ("f8a838", "ffe488"); vent = boulder(26, 20, ("38262a", "5c3c3a", "84584a", "b0806a"), "1c1216", 5); d = ImageDraw.Draw(vent); d.ellipse((9, 13, 22, 20), fill=rgb("1c1216") + (255,)); d.ellipse((11, 14, 20, 18), fill=rgb(fire[0]) + (255,)); d.ellipse((13, 15, 17, 17), fill=rgb(fire[1]) + (255,))
    o.thing("vent", glowing(vent, colours=fire), 1); o.thing("spire", boulder(14, 27, black, "140e18", 6), 1); o.thing("obsidian", glowing(crystal(("140e18", "3c3040", "6c5c70", "e8d8e0"), BIG_SPIKES, 32, 48), 0.8), 1)
    several(o, "stump", [recolour(stand(STUMP), ramp("1c1418", "3c3032", "5c4c4a", "84726c")), stand(form(mask(12, 24, ("p", (3, 24), (4, 6), (7, 1), (8, 9), (10, 24))), ("241c20", "3c3032", "5c4c4a"), "140e12", 3), 1, 2, 70, 14)], True); several(o, "glint", [glowing(i, 0.3) for i in shifted(art(".a..\naba.\n.a.b", {"a": "c84c20", "b": "f8b050"}), [(3, 4), (9, 8), (5, 11)])])
    flames = [art(f, {"a": "d84c1c", "b": "f89838", "c": "ffe890"}) for f in ("....a.....\n...ab.a...\n.a.abba...\n.abbcbba..\nabbcccbba.\nabcccccba.\n.abcccba..", ".....a....\n..a.aba...\n..abbba.a.\n.abbcbbba.\nabbcccbba.\nabcccccba.\n.abcccba..")]; pot = form(mask(28, 18, ("p", (1, 2), (27, 2), (22, 13), (6, 13)), ("r", 9, 12, 19, 18)), ("38262a", "5c4440", "846458", "b0907c"), "1c1216", 5)
    o.thing("bowl", [glowing(over(stand(pot, 2, 2, 90, 28), on_canvas(flames[p // 2 % 2], 2, 2, 11, 7)), 0.42) for p in range(PHASES)], 1)


@arena()
def rock_cave(o):
    b = Blocks("General", "Cave"); rt = Blocks("General", "RockTunnel"); calm = tone(0.8, 0.82); f = lambda i: recolour(i, tone(0.85, 0.86))
    floor = o.ground("stone", recolour(b.one(0x281), calm)); sand = o.ground("sand", recolour(b.one(0x2FC), tone(0.62, 0.78))); o.edge("sand", path_rim(sand, floor, 3, 0.86, 2))
    gravel = o.ground("gravel", recolour(rt.one(0x281), tone(0.45, 0.72, tint="6c6458", amount=0.35))); o.edge("gravel", Rim([(1, None), (1, shade(mean(gravel), 0.72)), (1, 0.88)], seed=5))
    water = o.ground("water", recolour(b.moving(0x12B), tone(0.72, 0.66, hue=-0.03))); o.edge("water", bank_rim(("6e5a4e", "5a4840", "3c3032"), "9c8874", seed=6))
    o.wall("cliff", *cave_wall(b, f)); s = lambda rows: f(b.grid(rows, "top"))
    o.thing("boulder", s([[0x282]])); o.thing("boulders", s([[0x283]])); o.thing("block", s([[0x29F]])); o.thing("crater", relief(b.grid([[0x2D5, 0x2D6], [0x2DD, 0x2DE]]), b.one(0x281)), 2, solid=False)
    o.thing("pebbles", relief(b.one(0x283), b.one(0x281), 0.5), solid=False); o.thing("sign", s([[0x2CD]]))
    moon = ("2a2c4c", "5c68a0", "98a8d8", "e0ecff"); o.thing("crystal", glowing(crystal(moon, [(5, 21, 6, 14, -2), (11, 22, 6, 11, 2), (8, 23, 6, 17, 0)]), 0.5), 1); several(o, "shards", glowing([crystal(moon, s, 16, 16) for s in SHARDS], 0.5))
    fossil = object_picture("graphics/object_events/pics/misc/fossil.png"); o.thing("fossil", fossil.crop((0, 0, 16, 16)) if fossil.width >= 16 else fossil)
    bridge(o)


@arena()
def ice_cave(o):
    b = Blocks("General", "SeafoamIslands"); f = lambda i: recolour(i, tone(0.95, 0.72, tint="6c88b8", amount=0.12)); cold = lambda i: recolour(i, tone(0.75, 0.7))
    floor = o.ground("frost", cold(b.one(0x281))); ice = o.ground("ice", streaks("7ca4c4", "96bad4", "688eb0", 4)); o.edge("ice", Rim([(1, None), (1, "5c80a4"), (1, "a4c4da"), (1, 0.94)], seed=3))
    snow = o.ground("snow", scatter(empty(colour="94a4c2"), [art("a.a\n.a.", {"a": "8494b6"}), art("aa", {"a": "8898b8"}), art("a", {"a": "a4b4ce"})], 34, 5, 6)); o.edge("snow", Rim(n=[(1, None), (2, "a8b8d2")], s_=[(1, None), (1, "6c7ca4"), (2, "8494b4")], w=[(1, None), (1, "a8b8d2"), (1, "9cacca")], seed=4))
    water = o.ground("water", recolour(b.moving(0x12B), tone(0.7, 0.86, tint="5890c0", amount=0.2))); o.edge("water", bank_rim(("a8bcd8", "8aa2c6", "5c78a4"), "dce8f4", seed=6, shadow=0.8))
    o.wall("cliff", *cave_wall(b, f)); s = lambda rows: f(b.grid(rows, "top"))
    o.thing("boulder", s([[0x282]])); o.thing("snowball", s([[0x283]])); o.thing("block", s([[0x29F]])); cold_ones = ("34507c", "74a8d8", "b4dcf4", "f4fcff")
    o.thing("crystal", glowing(crystal(cold_ones, [(5, 21, 6, 14, -2), (11, 22, 6, 11, 2), (8, 23, 6, 17, 0)]), 0.6)); several(o, "shards", glowing([crystal(cold_ones, s, 16, 16) for s in SHARDS], 0.6)); o.thing("heart", glowing(crystal(cold_ones, BIG_SPIKES, 32, 48), 0.6), 1)
    league = Blocks("Building", "PokemonLeague"); o.thing("pillar", over(f(league.grid([[0x343], [None], [None]], "top")), f(without(league.grid([[None], [0x34A], [0x34D]]), league.one(0x2A8))))); o.thing("hollow", relief(b.grid([[0x2D5, 0x2D6]]), b.one(0x281)), solid=False)


@arena()
def dragon_den(o):
    b = Blocks("General", "RockTunnel"); league = Blocks("Building", "PokemonLeague"); f = lambda i: recolour(i, ramp("1c1830", "342c50", "544878", "7c70a4", "a49cc8", low=0.08, high=0.9))
    floor = o.ground("slate", fit_ramp(b.one(0x281), "3a3e54", "464c66", "525a76", "606a88")); o.edge("slate", raised_rim(["2a2a42", "343450", "2e2e48"], "7c86a6", "1a1a2c", 3))
    im = empty(16, 16, "38646e"); d = ImageDraw.Draw(im)
    for y in range(-8, 24, 8):
        for x in range(-16, 32, 16): d.ellipse((x + (8 if y % 16 else 0) - 8, y - 8, x + (8 if y % 16 else 0) + 7, y + 7), fill=rgb("3e6e78") + (255,), outline=rgb("284e5a") + (255,)); d.arc((x + (8 if y % 16 else 0) - 6, y - 6, x + (8 if y % 16 else 0) + 5, y + 5), 40, 140, fill=rgb("5c929a") + (255,))
    mosaic = o.ground("scales", im); o.edge("scales", Rim([(1, "1c2838"), (2, "b09450"), (1, "6c5830"), (1, 0.8)], wave=0, radius=3))
    shallow = o.ground("shallow", ripples(blots(("2c5a78", "30607e", "346684"), 5, 7), "5c96b0", 22, 3, "264e6a")); o.edge("shallow", Rim(n=[(1, None), (2, "1e2236"), (2, 0.8)], s_=[(1, None), (1, "6a7898")], w=[(1, None), (1, "1e2236"), (1, 0.86)], seed=4))
    deep = o.ground("deep", recolour(b.moving(0x12B), tone(0.8, 0.5, tint="183858", amount=0.35))); o.edge("deep", Rim([(2, None), (2, mix(mean(shallow), mean(deep), 0.5)), (1, 1.12)], seed=5))
    o.wall("cliff", *cave_wall(b, f)); s = lambda rows: f(b.grid(rows, "top")); o.thing("boulder", s([[0x282]])); o.thing("boulders", s([[0x283]]))
    for side, foot, horn, stand in (("l", 0x36A, 0x370, 0x378), ("r", 0x36B, 0x371, 0x379)):
        im = empty(16, 48); im.paste(league.one(foot, "top").crop((0, 8, 16, 16)), (0, 0)); im.paste(league.grid([[horn], [stand]], "top"), (0, 8)); im.paste(league.one(foot, "top").crop((0, 0, 16, 8)), (0, 40)); o.thing("horn_" + side, im)
    o.thing("eggs", eggs(), 2); o.thing("skeleton", recolour(skeleton(), tone(0.4, 0.8, tint="5c5c8c", amount=0.25)), 1, solid=False)
    violet = ("2c1c4c", "7848b0", "b488e0", "f0dcff"); o.thing("crystal", glowing(crystal(violet, [(5, 21, 6, 13, -2), (11, 22, 6, 10, 2), (8, 23, 6, 16, 0)]), 0.5)); several(o, "shards", glowing([crystal(violet, s, 16, 16) for s in SHARDS], 0.5))


@arena()
def jungle(o):
    b = Blocks("General", "FuchsiaCity"); green = lambda i: recolour(i, tone(0.9, 0.78, tint="2c5c34", amount=0.18)); f = lambda i: recolour(i, tone(0.95, 0.86)); floor = meadow(b)
    ground = o.ground("floor", green(floor)); fern = Image.blend(green(b.one(0x0D)), empty(16, 16, mean(ground)), 0.25); fern = o.ground("fern", fern); o.edge("fern", Rim([(1, None), (1, shade(mean(ground), 0.8))], seed=4))
    mud = o.ground("mud", fit_ramp(b.one(0xD9), "4c4228", "5a5030", "665a38", "746842")); o.edge("mud", Rim([(1, None), (2, mix(mean(mud), mean(ground), 0.55)), (1, "443a26")], seed=5))
    brook = o.ground("brook", ripples(blots(("3c7c80", "42848a", "488c90"), 5, 7), "88c0bc", 22, 3, "34706e")); o.edge("brook", bank_rim(("5a4a30", "4c3e28", "34301e"), "7c8c50", seed=6, shadow=0.8))
    o.thing("giant", f(wide_tree(b)), 2, flags="### .#."); o.thing("bush", f(b.grid([[0x2F4]], "top")))
    house = Blocks("General", "MossgateInside"); o.thing("palm", recolour(palm_tree(house), tone(0.95, 0.88)), 1, flags=".##."); root = recolour(without(house.grid([[0x2DA, 0x2DB]]), meadow(house)), tone(0.7, 0.75)); several(o, "roots", [root, root.transpose(Image.FLIP_LEFT_RIGHT)]); o.thing("bloom", recolour(without(b.one(0x04), floor), tone(0.95, 0.9)), solid=False)
    several(o, "leaf", shifted(art("...aab..\n.aabbbc.\naabbbcc.\n.bbbcc..\n..cc....", {"a": "7cc068", "b": "4c9850", "c": "2c6c40"}), [(1, 2), (6, 8), (3, 10)]))
    old = scatter(blots(("5c7460", "647c66", "6c846c"), 5, 3), [art("aab\n.aa", {"a": "4c7848", "b": "5c8850"}), art("ab", {"a": "4c7848", "b": "6c9458"}), art("a", {"a": "485c50"})], 30, 3, 6); d = ImageDraw.Draw(old)
    for y in range(0, SPAN, 16):
        for x in range(0 if y % 32 else 8, SPAN + 8, 32): d.line((x, y, x, y + 15), fill=rgb("44584c") + (255,))
        d.line((0, y, SPAN, y), fill=rgb("44584c") + (255,)); d.line((0, y + 1, SPAN, y + 1), fill=rgb("7c9478") + (255,))
    o.ground("ruin", old); o.edge("ruin", raised_rim(["34483c", "3c5044"], "88a080", "26362e", 3, 3, 1, 6, wet=False)); pale = ("44584c", "64786a", "8c9c84", "bcc8a8"); o.thing("column", column(44, pale, "26362e"), 1); o.thing("broken", column(26, pale, "26362e", True), 1); o.thing("idol", glowing(obelisk(7, pale, "26362e", "f0d868"), colours=["f0d868"]))
    moss = Blocks("General", "Mossgate"); o.thing("rock", f(moss.grid([[0x9F]], "top"))); h = Blocks("GeneralSummer", "Hollowbrook"); o.thing("logs", f(h.grid([[0x37B, 0x382]], "top")))


@arena()
def coast(o):
    b = Blocks("General", "Hollowbrook"); g = Blocks("General", "MossgateInside")
    shallow = o.ground("shallow", ripples(blots(("5ea0bc", "64a8c4", "6cb0ca"), 5, 7), "a0d8e8", 26, 3, "5292b0"))
    deep = o.ground("deep", recolour(b.moving(0x12B), tone(0.72, 0.82))); o.edge("deep", Rim([(2, None), (3, mix(mean(shallow), mean(deep), 0.4)), (2, mix(mean(shallow), mean(deep), 0.75))], seed=5))
    dry = recolour(b.one(0x115), tone(0.64, 0.76)); sand = o.ground("sand", dry, [scatter(spread(dry), [art("aa\n.aa", {"a": "a4946a"}), art("a", {"a": "d4c8a0"})], 40, 6, 5)]); wet = mix(mean(sand), "7c6c50", 0.5)
    o.edge("sand", [Rim([(1 + s, None), (1, "e4f4f4"), (max(1, 4 - s), wet), (2, mix(wet, mean(sand), 0.6))], seed=3) for s in (0, 1, 2, 3, 3, 2, 1, 0)])
    dune = o.ground("dune", recolour(meadow(b), tone(0.62, 0.86, tint="98985c", amount=0.42))); o.edge("dune", path_rim(dune, sand, 6, 0.82, 2))
    jetty = o.ground("jetty", plank_picture()); o.edge("jetty", raised_rim(["4c3828", "5c4430", "3c2c20"], "c8a070", "3a2a1e", 4, 5, 0, 3))
    o.thing("palm", recolour(palm_tree(g), tone(0.9, 0.95)), 1, flags=".##.")
    grey = ("4c5468", "6c7688", "94a0ac", "c0ccd0"); several(o, "reef", [boulder(14, 13, grey, "2c3448", s, "bce4ec") for s in (1, 2, 5)], True); o.thing("crag", boulder(29, 27, grey, "2c3448", 3, "bce4ec"), 1); several(o, "stone", [boulder(14, 12, ("6c6054", "8c7c6c", "ac9c88", "d0c4ac"), "40362e", s) for s in (4, 7)], True)
    several(o, "shell", shifted(SHELL, [(1, 2), (3, 5)])); several(o, "star", shifted(STARFISH, [(2, 1), (3, 4)])); o.thing("boat", rowing_boat(b)); o.thing("parasol", stand(PARASOL, 2, 2, 80, 22), 1, flags="##"); o.thing("towel", on_canvas(TOWEL, 1, 1, 2, 2), solid=False); o.thing("wreck", wreck(), 2, flags="##### ####.")
    several(o, "tuft", shifted(art("""
a....b..a
.a..b..a.
.ab.b.ab.
..ab.ab..
..abbab..""", {"a": "6c7c48", "b": "94a45c"}), [(1, 3), (6, 8), (4, 1)])); o.thing("post", b.grid([[0x370], [0x373]], "top"))


@arena()
def power_plant(o):
    b = Blocks("Building", "PowerPlant"); gym = Blocks("Building", "VermilionGym"); f = lambda i: recolour(i, tone(0.75, 0.82)); s = lambda rows, part="top": f(b.grid(rows, part))
    plates = o.ground("plates", recolour(b.one(0x29F), tone(0.9, 0.7))); grid = o.ground("grid", recolour(b.one(0x2C4), tone(0.7, 0.74))); o.edge("grid", Rim([(1, "3c3a4c"), (1, "a8a4b0"), (1, 0.8)], wave=0, radius=2))
    im = empty(16, 16, "3e4258"); d = ImageDraw.Draw(im); d.rectangle((0, 0, 15, 15), outline=rgb("2e3044") + (255,)); d.line((1, 1, 14, 1), fill=rgb("545a74") + (255,)); d.line((1, 1, 1, 14), fill=rgb("545a74") + (255,)); d.rectangle((6, 6, 9, 9), fill=rgb("4c5270") + (255,)); base = spread(im); live = []; r = random.Random(3)
    arcs = [(r.randrange(SPAN), r.randrange(SPAN), r.randrange(PHASES), zigzag(24, 12, "c89828", "fff08c", i)) for i in range(5)]
    for p in range(PHASES):
        im = base.copy()
        for x, y, start, arc in arcs:
            if (p + start) % PHASES < 2:
                for ox in (0, -SPAN):
                    for oy in (0, -SPAN): paste(im, arc, x + ox, y + oy)
        live.append(glowing(im, 0.55))
    o.ground("live", live); o.edge("live", warning_rim("ccaa3c", "2e2c3a", "24222e"))
    o.ground("cables", empty(colour="2c2e3c")); o.edge("cables", [Rim([(16, cables(p))], wave=0, radius=8) for p in range(PHASES)])
    oil = o.ground("oil", scatter(empty(colour="3c3644"), [art("aaaa.\n.aabb", {"a": "4c4460", "b": "5c6480"}), art("aa", {"a": "586078"})], 12, 4, 10)); o.edge("oil", Rim([(2, None), (1, "2a2632"), (1, "6c6480")], wave=1, seed=4))
    top, rim = cap("a49ca8", "2c2838", "ccc4c8"); front = f(b.grid([[0x28D] * 4, [0x295] * 4])); o.wall("wall", top, rim, front)
    o.thing("generator", s([[0x2F0, 0x2F1, 0x2F2], [0x2F8, 0x2F9, 0x2FA], [0x300, 0x301, 0x302]]), 2); o.thing("console", f(without(b.grid([[0x2EE, 0x2EF], [0x2F6, 0x2F7]]), b.one(0x29F)))); o.thing("drums", f(without(b.grid([[0x2D8], [0x2D9]]), b.one(0x29F)))); o.thing("rubble", s([[0x2B5]])); o.thing("rubbles", s([[0x2B6]])); o.thing("bin", f(gym.grid([[0x2B8]], "top")))
    coil = form(mask(32, 46, ("r", 12, 10, 20, 44), ("r", 4, 38, 28, 46, 2)), ("34344c", "54586c", "888ca0", "c4c8d0"), "22202e", 5); d = ImageDraw.Draw(coil)
    for y in range(17, 37, 4): coil = over(coil, form(mask(32, 46, ("r", 8, y, 24, y + 4, 2)), ("8c5024", "c07c34", "e8b058"), "4c2818", 3))
    coil = over(coil, form(mask(32, 46, ("o", 7, 0, 25, 16)), ("5c6480", "8c98b0", "c0ccd8", "f0f8f8"), "22202e", 9)); sparks = []
    for p in range(PHASES):
        im = stand(coil, 2, 3, 90, 28)
        if p % 4 < 2: paste(im, zigzag(18, 12, "f0c030", "ffffd0", 20 + p), 14 if p < 4 else 0, 0)
        sparks.append(glowing(im, colours=["f0c030", "ffffd0"]))
    o.thing("coil", sparks, 1); o.thing("nest", glowing(nest(), colours=["f8d850", "fff8b0"]), 2, flags="### ###")
    several(o, "screw", shifted(art(".aa.\nabca\nabba\n.aa.", {"a": "4c4a5c", "b": "8c8c9c", "c": "c4c4cc"}), [(3, 4), (10, 9), (6, 11)])); several(o, "cable", [art("""
................
aaa.............
...aa...........
.....a.....aaa..
.....a...aa...a.
......aaa.....a.
..............a.
.............a..
............a...
............a...
.............aaa""", {"a": c}) for c in ("8c4038", "3c4860")])


@arena()
def canyon(o):
    b = Blocks("General", "MtEmber"); clay = lambda i: recolour(i, ramp("4c2820", "7c4430", "a86844", "cc9464", "e0b480", low=0.1, high=0.9)); r = random.Random(8)
    dune = scatter(empty(colour="b8905c"), [art("aaaa....\n....aaa.", {"a": "a87e4e"}), art("aaaaa", {"a": "c49c68"}), art("a.a", {"a": "9c7448"}), art(".aaa.\naa..a", {"a": "ae8656"})], 44, 5, 6)
    sand = o.ground("sand", dune, [scatter(dune, [art(".aa.\nabbc\n.cc.", {"a": "d8b888", "b": "a07850", "c": "7c5838"})], 12, 9, 12)])
    net, im = cracks(SPAN, 4, 5), blots(("a4744a", "a87a4e", "ae8054"), 5, 3); px = im.load()
    for y in range(SPAN):
        for x in range(SPAN):
            if net[y][x] < 0.9: px[x, y] = rgb("744a30") + (255,)
            elif net[y][x] < 1.9: px[x, y] = rgb("bc9064") + (255,)
    cracked = o.ground("clay", im); o.edge("clay", Rim([(1, None), (2, mix(mean(cracked), mean(sand), 0.5))], seed=4))
    gravel = o.ground("gravel", scatter(empty(colour="96705a"), [art(".aa.\nabbc\n.ccc", {"a": "b48c70", "b": "a47c62", "c": "74523e"}), art("ab\nbc", {"a": "ac8468", "b": "9c745c", "c": "74523e"}), art("a", {"a": "7c5a46"})], 60, 7, 5)); o.edge("gravel", Rim([(1, None), (1, "7c5a46"), (1, 1.06)], seed=6))
    bed = o.ground("riverbed", scatter(empty(colour="b89a6c"), [art("..aaaaaa..\naa......aa", {"a": "ac8e62"}), art("aaaaaaa", {"a": "c2a678"})], 26, 11, 7)); o.edge("riverbed", Rim(n=[(1, None), (2, ["8c5c3c", "a4704a"]), (1, "744a30"), (2, 0.86)], s_=[(1, None), (1, "ccae80"), (1, 0.92)], w=[(1, None), (2, ["8c5c3c", "a4704a"]), (1, 0.86)], seed=7, radius=12))
    top, rim, front, ends = cave_wall(b, clay); high = lambda i: over_rows(recolour(i, tone(1, 1.12)), recolour(i, tone(1, 0.86))); o.wall("mesa", top, rim, high(front), [high(e) for e in ends])
    g = Blocks("General", "MossgateInside"); grass = o.ground("oasis", recolour(meadow(g), tone(0.7, 0.84, tint="98a050", amount=0.3))); o.edge("oasis", path_rim(grass, sand, 8, 0.8, 2)); o.ground("pool", ripples(blots(("48889c", "4e90a4", "5698aa"), 5, 7), "90c8d0", 22, 3, "3c7488")); o.edge("pool", bank_rim(("8c6c44", "7c5c3c", "5c442c"), "bca070", seed=6, shadow=0.8)); o.thing("palm", recolour(palm_tree(g), tone(0.9, 0.92)), 1, flags=".##.")
    s = lambda rows: clay(b.grid(rows, "top")); o.thing("boulder", s([[0x282]])); o.thing("boulders", s([[0x283]])); o.thing("cactus", cactus()); o.thing("cactus_small", cactus(small=True)); o.thing("skeleton", skeleton(), 1, solid=False); o.thing("crag", boulder(30, 38, ("6c3c2c", "945a3c", "bc8458", "dcae7c"), "3c2018", 4), 1)
    several(o, "bone", shifted(BONE, [(2, 5), (3, 8)])); several(o, "skull", shifted(SKULL, [(2, 4)])); several(o, "tuft", shifted(art("""
a..b..a..
.a.b.a..b
b.abab.b.
.bababb..
..babb...""", {"a": "7c6038", "b": "a88c50"}), [(2, 4), (6, 9), (5, 2)]))


@arena()
def swamp(o):
    b = Blocks("General", "Mossgate"); bog = o.ground("bog", ripples(blots(("56684e", "5a6e52", "627658"), 5, 7), "8ca078", 20, 3, "4c5c46"))
    sludge = molten(("5a3a68", "64447a", "70508a", "805e9c", "9874b4"), 9, cells=4); r = random.Random(2); spots = [(r.randrange(SPAN), r.randrange(SPAN), r.randrange(PHASES)) for _ in range(12)]; bubble = [art("aa\naa", {"a": "b48cd0"}), art(".aa.\nabca\nabba\n.aa.", {"a": "b48cd0", "b": "7c5a98", "c": "e8d4f8"}), art("..aaa.\n.a.c.a\na.c..a\na....a\n.a..a.\n..aa..", {"a": "b48cd0", "c": "f0e0ff"}), art("a....a\n......\n......\na....a", {"a": "b48cd0"})]
    for p, im in enumerate(sludge):
        for x, y, start in spots:
            i = (p + start) % PHASES
            if i < 4: [paste(im, bubble[i], x - i + ox, y - i + oy) for ox in (0, -SPAN) for oy in (0, -SPAN)]
    sludge = o.ground("sludge", sludge); o.edge("sludge", Rim([(1, None), (1, "3c2848"), (1, "a884c4"), (1, 0.82)], wave=1, seed=8))
    mud = o.ground("mud", fit_ramp(b.one(0xD9), "4e4434", "584c3a", "645642", "70624c")); o.edge("mud", raised_rim(["34301e", "3e3828"], "82745a", "2a2a20", 3, 3))
    moor = o.ground("moor", recolour(meadow(b), tone(0.55, 0.72, tint="5c6030", amount=0.35))); o.edge("moor", raised_rim(["34301e", "3e3828"], "94a060", "2a2a20", 5, 3))
    planks = o.ground("planks", plank_picture(("7c6850", "88745a", "706048"), "4a3c30", "a08c6c")); o.edge("planks", raised_rim(["3a3028", "2e2620"], "a89474", "2a221c", 4, 4, 0, 3))
    for i, t in ((1, False), (2, True)): o.thing(f"tree_{i}", bare_tree(("2c2a28", "464238", "645c4a", "887c60"), "181818", t), 1, flags="##")
    several(o, "reed", [shifted(reed(s), [(x, y)])[0] for s, x, y in ((1, 0, 0), (2, 3, -3), (3, -3, 2), (4, 1, 4))]); several(o, "lily", [on_canvas(LILY, 1, 1), on_canvas(LILY_FLOWER, 1, 1), shifted(LILY, [(0, 1)])[0]]); o.thing("stump", stand(STUMP), solid=True); o.thing("log", recolour(Blocks("GeneralSummer", "Hollowbrook").grid([[0x37B, 0x382]], "top"), tone(0.6, 0.75)))
    h = Blocks("General", "Hollowbrook"); hut = recolour(without(h.grid(COTTAGE), meadow(h)), tone(0.55, 0.62, tint="4c5434", amount=0.34)); d = ImageDraw.Draw(hut)
    for x, y, w, high in ((42, 47, 9, 5), (58, 47, 9, 5), (20, 50, 7, 5)): d.rectangle((x, y, x + w, y + high), fill=rgb("f0c860") + (255,)); d.line((x + w // 2, y, x + w // 2, y + high), fill=rgb("342c24") + (255,))
    o.thing("hut", glowing(hut, colours=["f0c860"]), 3); o.thing("lantern", glowing(lantern(("3c4038", "585c4c", "7c8068", "a4a888"), "c8f078", "20241e"), colours=["c8f078", "fffadc"]))
    purple = ("4c2c64", "744894", "a070c0", "cca4e4"); o.thing("mushroom", stand(mushroom(purple, "f0e0a8"), dark=60), solid=False); o.thing("big_mushroom", stand(mushroom(purple, "f0e0a8", w=30, h=36), 2, 3, 80, 26), 1); o.thing("rock", recolour(b.grid([[0x9F]], "top"), tone(0.5, 0.75, tint="5c6848", amount=0.3)))


@arena()
def dojo_yard(o):
    b = Blocks("General", "Mossgate"); gym = Blocks("Building", "PewterGym"); arena_ = Blocks("Building", "BattleArena"); im = empty(16, 16, "9a968a"); d = ImageDraw.Draw(im)
    for y in range(0, 16, 4):
        for x in range(16): v = round(math.sin(math.tau * x / 16) * 1.2); im.putpixel((x, (y + 1 + v) % 16), rgb("8c887c") + (255,)); im.putpixel((x, (y + 2 + v) % 16), rgb("a8a498") + (255,))
    gravel = o.ground("gravel", im); moss = o.ground("moss", recolour(meadow(b), tone(0.6, 0.78, tint="5c7c48", amount=0.35))); o.edge("moss", soft_rim(moss, gravel, 3))
    paving = o.ground("paving", scatter(blots(("8c8880", "908c86", "96928a"), 6, 2), [art("a", {"a": "7c7870"})], 20, 3, 8)); im = spread(paving); d = ImageDraw.Draw(im)
    for y in range(0, SPAN, 16):
        d.line((0, y, SPAN, y), fill=rgb("6c6860") + (255,)); d.line((0, y + 1, SPAN, y + 1), fill=rgb("a8a49a") + (255,))
        for x in range(8 if y % 32 else 0, SPAN, 32): d.line((x, y, x, y + 15), fill=rgb("6c6860") + (255,)); d.line((x + 1, y + 1, x + 1, y + 15), fill=rgb("a8a49a") + (255,))
    paving = o.ground("paving", im); o.edge("paving", Rim([(1, "5c5850"), (1, "b0aca0"), (1, 0.92)], wave=0, radius=2))
    deck = o.ground("deck", plank_picture(("a87c54", "b48860", "9c7048"), "7c5438", "cca47c")); o.edge("deck", raised_rim(["6c4a34", "5c3e2c"], "d4b08c", "3a261c", 4, 5, 0, 2, wet=False))
    mats = o.ground("mats", recolour(gym.one(0x2D3), tone(0.7, 0.74))); o.edge("mats", Rim([(1, "3c4c38"), (2, "b04438"), (1, "7c2c2c"), (1, 0.86)], wave=0, radius=2))
    pond = o.ground("pond", recolour(b.moving(0x12B), tone(0.55, 0.8, tint="3c7c74", amount=0.3))); o.edge("pond", bank_rim(("8c8a84", "6c6a68", "4c4a50"), "c0bcb0", seed=6, shadow=0.76))
    roof = empty(colour="4c5470"); d = ImageDraw.Draw(roof)
    for y in range(0, SPAN, 8):
        d.line((0, y + 7, SPAN, y + 7), fill=rgb("343a54") + (255,))
        for x in range(0, SPAN, 8): a = x + (4 if y % 16 else 0); d.arc((a, y - 1, a + 7, y + 7), 0, 180, fill=rgb("6c7694") + (255,)); d.line((a, y, a, y + 5), fill=rgb("343a54") + (255,))
    wall = empty(SPAN, 16, "dcd4c0"); d = ImageDraw.Draw(wall); d.rectangle((0, 0, 63, 2), fill=rgb("5c4c4c") + (255,)); d.rectangle((0, 12, 63, 15), fill=rgb("6c5444") + (255,)); d.line((0, 12, 63, 12), fill=rgb("a07c5c") + (255,)); d.rectangle((0, 3, 63, 4), fill=rgb("b0a898") + (255,))
    for x in range(0, SPAN, 32): d.rectangle((x, 3, x + 3, 15), fill=rgb("6c5444") + (255,)); d.line((x, 3, x, 15), fill=rgb("a07c5c") + (255,))
    o.wall("wall", roof, Rim([(1, "282c40"), (2, "8890ac"), (1, "4c5470")], e=[(1, "282c40"), (2, "3c4460")], wave=0, radius=3), wall)
    o.thing("lantern", glowing(lantern(), colours=["f8d878", "fffadc"])); o.thing("bamboo", bamboo(), 1); o.thing("dummy", dummy()); bush = lambda m: arena_.grid([[m]], "top"); grey = ("585c64", "7c8084", "a4a8a4", "ccd0c4"); several(o, "stone", [boulder(14, 12, grey, "34363e", s) for s in (4, 7)], True); o.thing("rock", boulder(28, 24, grey, "34363e", 9), 1)
    pine = recolour(tree(b, meadow(b)), tone(0.8, 0.82)); o.thing("pine", pine, 2); o.thing("cherry", blossom(wide_tree(Blocks("General", "FuchsiaCity"))), 2, flags="### .#."); o.thing("gate", torii(), 1, flags="#..#."); o.thing("bell", temple_bell(), 1)
    several(o, "petals", [sprinkled({"a": "e8a4b4", "b": "f8ccd4"}, s, n) for s, n in ((1, 6), (2, 4), (3, 7), (4, 3))]); several(o, "bonsai", [recolour(arena_.one(m, "top"), tone(0.9, 0.9)) for m in (0x2EB, 0x306, 0x309)], True)


@arena()
def cloud_garden(o):
    b = Blocks("General", "Mossgate"); base = blots(("879ebe", "8ba2c2", "93aac8"), 4, 7, 2); d = ImageDraw.Draw(base); r = random.Random(6)
    for _ in range(9):
        x, y, w = r.randrange(SPAN), r.randrange(SPAN), r.randint(9, 16)
        for ox in (0, -SPAN):
            for oy in (0, -SPAN): d.arc((x + ox, y + oy, x + ox + w, y + oy + w * 0.7), 190, 340, fill=rgb("a6bcd6") + (255,)); d.arc((x + ox + w - 4, y + oy + 2, x + ox + w + 6, y + oy + 10), 200, 340, fill=rgb("a6bcd6") + (255,))
    cloud = o.ground("cloud", base); im = blots(("6c7894", "727e9a", "7a86a2"), 4, 9, 2); flicker = [recolour(im, tone(1, v)) for v in (1, 1, 1.16, 1.02, 1, 1, 1, 1.08)]; storm = o.ground("storm", flicker); o.edge("storm", Rim([(1, None), (3, mix(mean(cloud), mean(im), 0.4)), (2, mix(mean(cloud), mean(im), 0.75))], wave=2, seed=4))
    lawn = o.ground("lawn", recolour(meadow(b), tone(0.65, 0.84, tint="7ca884", amount=0.25))); o.edge("lawn", raised_rim(["6c5848", "84705a", "60503f"], "9cc48c", "4c4a48", 5, 5, wet=False))
    marble = blots(("989eb4", "9ca2b8", "a0a6bc"), 6, 5); d = ImageDraw.Draw(marble)
    for y in range(0, SPAN, 16):
        for x in range(0, SPAN, 16): d.line((x, y, x + 15, y), fill=rgb("b4bace") + (255,)); d.line((x, y, x, y + 15), fill=rgb("b4bace") + (255,)); d.line((x, y + 15, x + 15, y + 15), fill=rgb("828aa2") + (255,)); d.line((x + 15, y, x + 15, y + 15), fill=rgb("828aa2") + (255,))
    for x, y, way in ((3, 10, 1), (38, 20, -1), (22, 52, 1), (54, 40, -1)): d.line((x, y, x + 4, y - 3 * way), fill=rgb("8e94ac") + (255,)); d.line((x + 4, y - 3 * way, x + 8, y - 4 * way), fill=rgb("8e94ac") + (255,))
    marble = o.ground("marble", marble); o.edge("marble", raised_rim(["68708e", "78809e"], "d8cca4", "4a5272", 3, 4, 0, 3, wet=False))
    far = empty(colour="4c7cac"); d = ImageDraw.Draw(far)
    for c, x, y, w, h in (("5c8c74", 6, 12, 22, 9), ("5c8c74", 20, 17, 14, 8), ("6c9c80", 10, 14, 10, 4), ("5c8c74", 40, 44, 16, 8), ("6c9c80", 44, 46, 6, 3)): d.ellipse((x, y, x + w, y + h), fill=rgb(c) + (255,))
    for x, y, w in ((36, 20, 14), (4, 44, 18), (30, 56, 10)): d.rounded_rectangle((x, y, x + w, y + 3), 2, fill=rgb("88acd0") + (255,))
    sky = o.ground("sky", far); o.edge("sky", Rim(n=[(3, None), (2, "acc0da"), (3, "7c94b8"), (2, "6080ac")], s_=[(2, None), (3, "b4c8e0")], w=[(3, None), (2, "acc0da"), (1, "7c94b8")], wave=2, seed=9))
    o.thing("column", column(), 1); o.thing("broken", column(28, broken=True), 1); o.thing("tree", blossom(recolour(tree(b, meadow(b)), tone(1)), ("4c6c8c", "7ca4b8", "a8ccd0", "d0ece0", "f4fcf0")), 2); o.thing("bush", recolour(b.grid([[0x05]], "top"), tone(0.7, 1.0, tint="a8d0c0", amount=0.3))); several(o, "flower", [recolour(without(b.one(0x04), meadow(b)), tone(0.8, 1.02))])
    o.thing("rainbow", rainbow(), 1, solid=False)
    puff = form(mask(28, 14, ("o", 0, 5, 12, 14), ("o", 6, 0, 20, 14), ("o", 15, 4, 28, 14)), ("a8bcd8", "c4d6ea", "dceaf4", "f4fafc"), "8ca4c8", 7); o.thing("puff", stand(puff, 2, 1, 50, 28, 0)); several(o, "wisp", [art("..aaaa....\naa....aa..\n........aa", {"a": "b0c4dc"}), shifted(art(".aaaaa..\na.....aa", {"a": "b0c4dc"}), [(4, 8)])[0]])


@arena()
def symbol_ruins(o):
    b = Blocks("Building", "TanobyRuins"); calm = tone(0.75, 0.8); base = recolour(b.one(0x288), calm); sand = o.ground("sandstone", base)
    drift = o.ground("drift", scatter(empty(colour="b8a070"), [art("..aaaaaa..\naa......aa", {"a": "a89060"}), art("aaaaaaa", {"a": "c8b080"}), art("a", {"a": "94804f"})], 34, 11, 6)); o.edge("drift", Rim([(1, None), (2, mix(mean(drift), mean(sand), 0.55)), (1, 0.93)], seed=4))
    im = scatter(blots(("7a9c98", "80a29e", "86a8a4"), 5, 3), [art("a", {"a": "6c8e8c"})], 24, 3, 7); d = ImageDraw.Draw(im)
    for y in range(0, SPAN, 32):
        for x in range(0, SPAN, 32): d.rectangle((x, y, x + 31, y + 31), outline=rgb("5c7c7c") + (255,)); d.line((x + 1, y + 1, x + 30, y + 1), fill=rgb("a0c0b8") + (255,)); d.line((x + 1, y + 1, x + 1, y + 30), fill=rgb("a0c0b8") + (255,)); d.rectangle((x + 13, y + 13, x + 18, y + 18), outline=rgb("6c8e8c") + (255,))
    plaza = o.ground("plaza", im); o.edge("plaza", raised_rim(["48605f", "3f5555"], "b4d0c4", "2a3c40", 3, 4, 0, 3, wet=False))
    plates = empty(colour="4c6468"); d = ImageDraw.Draw(plates); r = random.Random(7); places = []; order = (0, 4, 2, 8, 6, 9, 3, 1, 5, 7, 0, 4, 3, 1, 6, 2)
    for y in range(4):
        for x in range(4): slab(d, x * 16, y * 16, x * 16 + 15, y * 16 + 15, ("3c5256", "52706f" if (x + y) % 2 else "4e6a6a", "6c8c88")); places.append((x * 16 + 4, y * 16 + 4, order[y * 4 + x], r.randrange(PHASES)))
    frames = []
    for p in range(PHASES):
        im = plates.copy()
        for i, (x, y, number, start) in enumerate(places): heat = max(0.0, math.sin(math.tau * (p + start) / PHASES)) if i % 3 == 0 else 0.0; paste(im, sign(number, mix("2e4044", "e8a8f8", heat), None if heat > 0.3 else "7c9c96"), x, y)
        frames.append(glowing(im, 0.62))
    glyphs = o.ground("glyphs", frames); o.edge("glyphs", Rim([(1, "26363a"), (1, "a88cc0"), (1, "6c5488"), (1, "26363a")], wave=0, radius=2))
    top, rim = cap("9cc0b4", "2c4048", "c8e4d4"); top = scatter(top, [art("aa.\n.aab\n..b", {"a": "7ca49c", "b": "6c948e"}), art("a..\n.a.\n.aa", {"a": "7ca49c"})], 9, 6, 14); o.wall("wall", top, rim, recolour(b.grid([[0x2B9, 0x2D6, 0x2B9, 0x2D2]]), tone(0.9, 0.9)))
    several(o, "obelisk", [glowing(obelisk(i), colours=["e4a4f4"]) for i in (0, 1, 6)], True); pale = ("6c8480", "8ca49c", "b0c8bc", "dcecdc"); o.thing("column", column(44, pale, "34484c"), 1); o.thing("broken", column(26, pale, "34484c", True), 1); o.thing("urn", urn()); o.thing("block", boulder(28, 22, pale, "34484c", 6), 1); several(o, "stone", [boulder(13, 11, pale, "34484c", s) for s in (3, 8)], True)
    several(o, "sign", [shifted(sign(i, "8c8c6c", "c8c89c"), [(3, 4)])[0] for i in (1, 2, 3, 4, 7, 9)]); several(o, "crack", [relief(art("""
aaaa............
aaaaaa..........
......aa........
.......aaaaa....
........a...aa..
.......a........""".replace("a", "b"), {"b": "505040"}), empty(16, 16, "b0b090"), 0.6), relief(art("""
................
...........bb...
.........bb.....
......bbb.......
....bb..bb......
...b......b.....""", {"b": "505040"}), empty(16, 16, "b0b090"), 0.6)])
    big = ("3c2c64", "8c6cc8", "c8a8f0", "fcf0ff"); o.thing("moon_crystal", glowing(crystal(big, BIG_SPIKES, 32, 48), 0.5), 1)


@arena()
def bug_forest(o):
    b = Blocks("General", "ViridianForest"); deep = lambda i: recolour(i, tone(0.78, 0.76, tint="4c6c2c", amount=0.22)); floor = meadow(b); f = lambda i: recolour(i, tone(0.92, 0.86))
    ground = o.ground("floor", deep(floor)); high = o.ground("high", Image.blend(deep(b.one(0x0D)), empty(16, 16, mean(ground)), 0.25)); o.edge("high", Rim([(1, None), (1, shade(mean(ground), 0.8))], seed=4))
    leaves = [art(p, {"a": c, "b": shade(c, 0.78)}) for c in ("9c7c3c", "a8683c", "7c7c3c") for p in (".aa\naab\nb..", "aa.\n.aab", "a.\nab\n.b")]; litter = o.ground("litter", scatter(blots(("5c5434", "625a38"), 7, 3), leaves, 90, 3, 5)); o.edge("litter", Rim([(1, None), (2, mix(mean(litter), mean(ground), 0.5)), (1, 0.85)], wave=1, seed=6))
    web = spread(blots(("6c7c60", "728266"), 6, 4)); d = ImageDraw.Draw(web); thread, faint = rgb("b4bca8") + (255,), rgb("8c9a80") + (255,)
    for cx, cy in ((16, 16), (48, 48)):
        for a in range(0, 360, 45): d.line((cx, cy, cx + math.cos(math.radians(a + 11)) * 21, cy + math.sin(math.radians(a + 11)) * 21), fill=faint)
        for q in (6, 11, 16): d.line([(cx + math.cos(math.radians(a + 11)) * q, cy + math.sin(math.radians(a + 11)) * q) for a in range(0, 361, 45)], fill=thread if q == 11 else faint)
    for x, y in ((48, 14), (14, 48)): d.line((x - 12, y - 7, x + 10, y + 8), fill=faint); d.line((x - 8, y + 9, x + 9, y - 10), fill=faint)
    web = o.ground("web", web); o.edge("web", Rim([(2, None), (1, thread[:3] + (150,)), (1, 0.94)], wave=2, seed=8))
    brook = o.ground("brook", ripples(blots(("447c84", "4a848c", "508c94"), 5, 7), "8cc4c0", 20, 3, "3c7078")); o.edge("brook", bank_rim(("5a4a30", "4c3e28", "34301e"), "8c9c54", seed=6, shadow=0.8))
    s = lambda rows: f(b.grid(rows, "top")); green = b.grid([[None, 0x281, None], [0x288, 0x299, 0x28A], [0x2A0, 0x2A1, 0x2A2], [0x2A3, 0x2A4, 0x2A5]], "top"); o.thing("tree", f(without(green, floor)), 2, flags="### .#."); o.thing("gold_tree", recolour(without(green, floor), ramp("3c2410", "7c4c18", "c08c28", "ecc850", "fcf0a0", low=0.12, high=0.86)), 2, flags="### .#."); o.thing("flowers", f(bloom(b, "e09830", "fcd860", "fffcd8")), solid=False)
    old = Blocks("General", "MossgateInside"); o.thing("web_corner", f(old.grid([[0x324, 0x325], [0x326, 0x327]], "top")), 2, solid=False); o.thing("stump", stand(STUMP)); o.thing("log", f(Blocks("GeneralSummer", "Hollowbrook").grid([[0x37B, 0x382]], "top")))
    amber = ("7c4818", "b87c28", "e4b040", "f8e08c"); hive = form(mask(28, 34, ("o", 5, 0, 23, 14), ("o", 2, 6, 26, 24), ("o", 1, 14, 27, 34)), amber, "3c2414", 9); d = ImageDraw.Draw(hive)
    for y in (9, 16, 23): d.arc((2, y - 5, 26, y + 5), 20, 160, fill=rgb("7c4818") + (255,))
    d.ellipse((10, 20, 18, 28), fill=rgb("2c1810") + (255,)); o.thing("hive", stand(hive, 2, 3, 80, 30), 1); several(o, "toadstool", shifted(mushroom(("7c4c1c", "ac7430", "d8a04c", "f0cc84"), "fff4d8", w=11, h=11), [(1, 4), (4, 2)]))


@arena()
def graveyard(o):
    b = Blocks("General", "PokemonTower"); g = Blocks("Building", "PokemonTower"); night = tone(0.4, 0.62, tint="3c5064", amount=0.35); ground = o.ground("grass", recolour(meadow(b), night))
    soil = o.ground("soil", scatter(blots(("4c4448", "524a4c", "58504f"), 6, 3), [art(".aa\nabb", {"a": "6c625c", "b": "3c363c"}), art("ab", {"a": "645a56", "b": "423a40"}), art("a", {"a": "3e383e"})], 60, 4, 5)); o.edge("soil", Rim([(1, None), (2, mix(mean(soil), mean(ground), 0.5)), (1, 0.84)], seed=3))
    stone = blots(("62687c", "686e82", "70768a"), 6, 5); d = ImageDraw.Draw(stone); r = random.Random(9)
    for y in range(0, SPAN, 16):
        x = r.choice((0, 5, 9)) - 16
        while x < SPAN: w = r.choice((13, 16, 19)); d.rounded_rectangle((x, y, x + w, y + 15), 4, outline=rgb("454a60") + (255,)); d.arc((x + 1, y + 1, x + w - 1, y + 14), 190, 280, fill=rgb("888ea2") + (255,)); x += w
    path = o.ground("path", stone); o.edge("path", Rim([(1, None), (1, "3a3e52"), (1, "7c8298"), (1, 0.9)], wave=1, radius=8, seed=5))
    circle = spread(blots(("44506c", "485470"), 6, 2)); frames = []
    for p in range(PHASES):
        im = circle.copy(); d = ImageDraw.Draw(im); heat = 0.45 + 0.4 * math.sin(math.tau * p / PHASES); c = mix("44506c", "7ce0f0", heat) + (255,)
        for x, y in ((0, 0), (32, 32), (0, 64), (64, 0), (64, 64)): d.ellipse((x - 13, y - 13, x + 13, y + 13), outline=c); d.ellipse((x - 6, y - 6, x + 6, y + 6), outline=c); d.line((x - 21, y, x + 21, y), fill=c); d.line((x, y - 21, x, y + 21), fill=c)
        frames.append(glowing(im, colours=[c[:3]]))
    seal = o.ground("seal", frames); o.edge("seal", Rim([(1, "232a40"), (1, "8cd8e8"), (1, "3c6c84")], wave=0, radius=6)); pool = o.ground("pool", ripples(blots(("2c3c58", "30405e", "344664"), 5, 7), "7c94b8", 18, 3)); o.edge("pool", bank_rim(("4c4c60", "3c3c50", "262a3c"), "7c829c", seed=6, shadow=0.75))
    grave = g.one(0x291, "top"); grey = lambda *c: ramp(*c, low=0.2, high=0.95); looks = [grey("2c3044", "545a74", "8c92a8", "c8ccd8"), grey("2c3438", "4c5c5c", "7c908c", "b4c8c0"), grey("342c40", "5c4c70", "8c78a4", "c4b4d4")]; several(o, "grave", [recolour(grave, f) for f in looks], True); o.thing("grave_gold", recolour(g.one(0x289, "top"), tone(0.8, 0.85)))
    tall = form(mask(16, 28, ("r", 3, 2, 13, 25, 5), ("r", 1, 23, 15, 28, 1)), ("40465c", "646a84", "8c92a8", "bcc2d0"), "1e2234", 4, flat=0.3); d = ImageDraw.Draw(tall)
    for y in (9, 12, 15): d.line((6, y, 10, y), fill=rgb("40465c") + (255,))
    o.thing("stele", stand(tall, 1, 2, 90, 16)); o.thing("fence", FENCE); o.thing("crypt", crypt(), 2); wood = ("201c2c", "3a3344", "544a5a", "756a78")
    for i, t in ((1, False), (2, True)): o.thing(f"tree_{i}", bare_tree(wood, "12101c", t), 1, flags="##")
    o.thing("lantern", glowing(lantern(("343a50", "50586f", "747c94", "a0a8bc"), "7ce0f8", "181c2c"), colours=["7ce0f8", "fffadc"])); flame = [art(f, {"a": "3c7cd0", "b": "7cc8f8", "c": "f0fcff", "d": "c8bca8", "e": "8c8478"}) for f in ("..a.\n.aba\n.bcb\n..c.\n.ddd\n.ded", ".a..\n.ab.\nabcb\n..c.\n.ddd\n.ded")]
    o.thing("candles", [glowing(over(on_canvas(flame[p // 2 % 2], 1, 1, 3, 8), on_canvas(flame[(p // 2 + 1) % 2], 1, 1, 9, 5)), 0.35) for p in range(PHASES)], solid=False); several(o, "bone", shifted(recolour(BONE, tone(0.4, 0.75)), [(2, 5)])); several(o, "weed", shifted(art("a..b.a.\n.a.b.a.\n.ab.ba.\n..aba..", {"a": "3a4c50", "b": "5c7070"}), [(2, 5), (7, 9), (5, 2)])); o.thing("tomb", recolour(g.grid([[0x2CF]], "top"), grey("1e2234", "545a74", "8c92a8", "c8ccd8")))


@arena()
def night_forest(o):
    b = Blocks("General", "Mossgate"); dim = lambda i: recolour(i, tone(0.6, 0.62, tint="203c50", amount=0.38)); floor = meadow(b); ground = o.ground("floor", dim(floor)); fern = o.ground("fern", Image.blend(recolour(b.one(0x0D), tone(0.55, 0.52, tint="1c3448", amount=0.35)), empty(16, 16, mean(ground)), 0.2)); o.edge("fern", Rim([(1, None), (1, shade(mean(ground), 0.75))], seed=4))
    glade = o.ground("glade", recolour(floor, tone(0.45, 0.86, tint="7c98c0", amount=0.35))); o.edge("glade", Rim([(2, None), (3, mix(mean(glade), mean(ground), 0.6)), (3, mix(mean(glade), mean(ground), 0.3))], wave=1, seed=5)); dirt = o.ground("dirt", fit_ramp(b.one(0xD9), "3a3844", "444250", "4e4c5a", "5c5a68")); o.edge("dirt", Rim([(1, None), (2, mix(mean(dirt), mean(ground), 0.5)), (1, 0.85)], seed=7))
    pond = []; base = ripples(blots(("1e2c4c", "223052", "263658"), 5, 7), "6c84b4", 14, 3)
    for p, im in enumerate(base): paste(im, art("..aaaa..\n.abbbba.\nabbbbbba\nabbbbbba\n.abbbba.\n..aaaa..", {"a": "a8b8d8", "b": "f0f4e0"}), 26, 20 + (p // 4)); pond.append(im)
    o.ground("pond", pond); o.edge("pond", bank_rim(("3c4454", "2c3444", "1c2030"), "6c7c94", seed=6, shadow=0.75)); wood = lambda i: recolour(i, tone(0.62, 0.5, tint="12304a", amount=0.36)); top, rim, front, ends, tips = forest(b, floor, wood); o.wall("forest", top, rim, front, ends, tips)
    o.thing("moon_stone", glowing(obelisk(2, ("1c2440", "34405c", "50607c", "7c90a8"), "0c1020", "c8f4ff"), colours=["c8f4ff"]))
    o.thing("fir", wood(tree(b, floor)), 2); o.thing("stump", recolour(stand(STUMP), tone(0.5, 0.6, tint="203c50", amount=0.2))); bark = ("16182a", "2a2c42", "40425a", "5c5e78")
    for i, t in ((1, False), (2, True)): o.thing(f"tree_{i}", bare_tree(bark, "0c0e1c", t), 1, flags="##")
    glow_ = ("1c6c84", "30a0b0", "68dcd8", "d0fff4"); pink = ("6c2c84", "a04cb8", "dc88e4", "ffe0ff"); stem = ("4c5c7c", "7c94b0", "b4d0dc")
    o.thing("glow_big", glowing(stand(mushroom(glow_, "e8fff8", stem, "101c34", 30, 34), 2, 3, 60, 26), 0.42), 1); several(o, "glow", [glowing(i, 0.42) for i in [stand(mushroom(c, "f0ffff", stem, "101c34", 13, 13), 1, 1, 50, 12) for c in (glow_, pink)] + [over(*[on_canvas(mushroom(c, "f0ffff", stem, "101c34", 8, 8), 1, 1, x, y) for c, x, y in ((glow_, 1, 2), (pink, 8, 6), (glow_, 3, 8))])]])
    several(o, "eyes", [glowing(on_canvas(art(e, {"a": "f0d040", "b": "281c10"}), 1, 1, x, y)) for e, x, y in (("aa..aa\nab..ba", 5, 6), (".a..a.\naba.aba\n.a..a.", 4, 7), ("a...a\naa.aa", 6, 5))])
    bridge(o)


@arena()
def factory(o):
    b = Blocks("Building", "BattleFactory"); steel = lambda i: recolour(i, tone(0.4, 0.66, tint="6c7c94", amount=0.3)); floor = o.ground("plates", steel(b.grid([[0x281, 0x282], [0x282, 0x281]]))); im = empty(16, 16, "4a5060"); d = ImageDraw.Draw(im)
    for y in range(0, 16, 4):
        for x in range(0, 16, 8): a = x + (4 if y % 8 else 0); d.line((a, y + 1, a + 4, y + 1), fill=rgb("6c748a") + (255,)); d.line((a, y + 2, a + 4, y + 2), fill=rgb("363b4a") + (255,))
    grate = o.ground("grate", im); o.edge("grate", Rim([(1, "2a2e3c"), (1, "8c94a8"), (1, 0.85)], wave=0, radius=2)); oil = o.ground("oil", scatter(empty(colour="3a3848"), [art("aaaa.\n.aabb", {"a": "4c4866", "b": "5c6888"}), art("aa", {"a": "586482"})], 12, 4, 10)); o.edge("oil", Rim([(2, None), (1, "282834"), (1, "6c6888")], seed=4))
    r = random.Random(5); hot = []
    for p in range(PHASES):
        im = empty(colour="6c3c38"); d = ImageDraw.Draw(im)
        for y in range(4):
            for x in range(4): heat = 0.5 + 0.5 * math.sin(math.tau * (p / PHASES + (x * 5 + y * 3) % 8 / 8)); c = mix("7c4038", "cc6838", 0.25 + 0.45 * heat); slab(d, x * 16, y * 16, x * 16 + 15, y * 16 + 15, (shade(c, 0.7), c, shade(c, 1.2)), "3c2430"); d.rectangle((x * 16 + 5, y * 16 + 5, x * 16 + 10, y * 16 + 10), fill=mix(c, "f8c060", 0.35 * heat) + (255,))
        hot.append(glowing(im, 0.52))
    o.ground("furnace", hot); o.edge("furnace", warning_rim("c8a438", "2c2c3a", "22222e")); o.ground("belt", empty(colour="34363f")); o.edge("belt", [Rim([(16, belt(p))], wave=0, radius=10) for p in range(PHASES)])
    body = ("3c4254", "5c6478", "7c869a", "a8b2c0"); o.wall("machine", machine_top(body), Rim([(1, "1e2230"), (1, "c8d0dc"), (1, "8c96aa")], wave=0, radius=3), machine_front(body)); o.thing("crate", crate()); red = ("6c2c2c", "a04438", "cc6c54", "eca488")
    several(o, "barrel", [barrel(red, "301820"), barrel(("2c4c6c", "44709c", "6c9cc4", "a8d0e8"), "182438")], True)
    gear = form(mask(28, 28, ("o", 3, 3, 25, 25), *[("l", 5, (14, 14), (14 + math.cos(a * math.pi / 4) * 11.5, 14 + math.sin(a * math.pi / 4) * 11.5)) for a in range(8)], ("-", ("o", 10, 10, 18, 18))), ("4c5264", "707a8e", "98a2b4", "ccd4e0"), "1e2230", 4); o.thing("gear", stand(gear, 2, 2, 60, 28, 1), 1); o.thing("gold_gear", stand(wheel(62, 10, ("6c4418", "a47428", "d4a444", "f8e08c"), "2c1c14", spokes=5), 4, 4, 70, 62, 1), 3, flags=".##. #### .##."); several(o, "cog", shifted(form(mask(9, 9, ("o", 1, 1, 8, 8), *[("l", 2, (4.5, 4.5), (4.5 + math.cos(a * math.pi / 3) * 4, 4.5 + math.sin(a * math.pi / 3) * 4)) for a in range(6)], ("-", ("o", 3.4, 3.4, 5.6, 5.6))), ("5c6478", "8c96aa", "c0c8d4"), "2a2e3c", 3), [(2, 5), (6, 3)]))
    pipe = empty(16, 48); d = ImageDraw.Draw(pipe); d.rectangle((3, 2, 12, 46), fill=rgb("1e2230") + (255,))
    for x, c in ((4, "7c869a"), (5, "ccd4e0"), (6, "a8b2c0"), (7, "98a2b4"), (8, "8c96aa"), (9, "7c869a"), (10, "5c6478"), (11, "4c5264")): d.line((x, 2, x, 45), fill=rgb(c) + (255,))
    for y in (2, 24, 41): slab(d, 1, y, 14, y + 5, ("4c5264", "8c96aa", "d8e0e8"), "1e2230")
    o.thing("pipe", stand(pipe, 1, 3, 80, 16, 0), 1)


@arena()
def flower_garden(o):
    b = Blocks("General", "Mossgate"); lawn = o.ground("lawn", recolour(meadow(b), tone(0.62, 0.84, tint="90b464", amount=0.3)))
    pink = o.ground("pink", flower_bed([("d888a8", "f0dca0"), ("e4acc4", "ecd084"), ("c07094", "f0dca0")], ("5c7850", "6c8058", "90a068"), 3, 14, gap=4)); o.edge("pink", Rim([(1, None), (1, "3f683c"), (1, 0.9)], wave=1, seed=3)); gold = o.ground("gold", flower_bed([("dcc060", "a86c30"), ("e4dcb8", "d8a840"), ("d4a04c", "7c4c24")], ("687c40", "748848", "98a858"), 8, 14, gap=4)); o.edge("gold", Rim([(1, None), (1, "3f683c"), (1, 0.9)], wave=1, seed=5)); blue = o.ground("blue", flower_bed([("8c94d8", "f0ecc0"), ("aca4dc", "f0e4a0"), ("747cc0", "e8e4c0")], ("4c7468", "588070", "78a088"), 12, 14, gap=4)); o.edge("blue", Rim([(1, None), (1, "3f683c"), (1, 0.9)], wave=1, seed=6))
    pave = blots(("9e927e", "a49884", "aa9e8a"), 6, 5); d = ImageDraw.Draw(pave)
    for y in range(0, SPAN, 16):
        for x in range(0 if y % 32 else -8, SPAN, 16): d.rounded_rectangle((x, y, x + 15, y + 15), 5, outline=rgb("847860") + (255,)); d.arc((x + 1, y + 1, x + 14, y + 14), 180, 270, fill=rgb("bcb29c") + (255,))
    path = o.ground("path", pave); o.edge("path", Rim([(1, None), (1, "6c6048"), (1, "bab09a"), (1, 0.93)], wave=0, radius=8)); pond = o.ground("pond", recolour(b.moving(0x12B), tone(0.55, 0.96, tint="7cc4c8", amount=0.25))); o.edge("pond", bank_rim(("b0a890", "8c8470", "645c50"), "dcd4bc", seed=6, shadow=0.8)); o.wall("hedge", *hedge(("2c5438", "447c44", "6ca458", "9ccc78")))
    f = lambda i: recolour(i, tone(0.92, 0.96)); s = lambda rows: f(b.grid(rows, "top")); o.thing("fountain", f(without(b.grid([[0x360, 0x361], [0x362, 0x363]]), meadow(b))), 1); several(o, "bed", [s([[i, i + 1, i + 2]]) for i in (0x367, 0x36A, 0x36D)], True); several(o, "pot", [s([[m]]) for m in (0x35A, 0x35B, 0x35C)], True); o.thing("bench", f(Blocks("General", "Hollowbrook").grid([[0x37A, 0x381]], "top"))); o.thing("bush", s([[0x05]])); o.thing("cherry", blossom(wide_tree(Blocks("General", "FuchsiaCity"))), 2, flags="### .#.")
    bush = form(mask(22, 26, ("o", 1, 2, 21, 25)), ("2c5c3c", "468450", "70ac64", "a0d088"), "1c3c2c", 9); o.thing("roses", stand(dots(bush, [(6, 7, 1.5), (13, 5, 1.5), (17, 11, 1.5), (9, 13, 1.5), (4, 14, 1.2), (15, 18, 1.5), (8, 20, 1.2)], ["e86c8c", "f4a8bc", "d84c70"]), 2, 2, 70, 24), 1, flags="##"); several(o, "flower", [recolour(f_, tone(0.9, 1.0)) for f_ in shifted(art(".aa.\nabba\nabba\n.aa.\n..c.\n.cc.", {"a": "f0a0b8", "b": "f8e8a0", "c": "3c6c40"}), [(2, 3), (8, 7)])] + shifted(art(".aa.\nabba\nabba\n.aa.\n..c.\n.cc.", {"a": "f4f0e4", "b": "f0c850", "c": "3c6c40"}), [(5, 5)]))
    arch = empty(48, 48); d = ImageDraw.Draw(arch); d.arc((4, 2, 43, 60), 180, 360, fill=rgb("e4dccc") + (255,), width=3); d.arc((3, 1, 44, 61), 180, 360, fill=rgb("6c5c54") + (255,))
    for x in (4, 41): d.rectangle((x, 28, x + 2, 47), fill=rgb("e4dccc") + (255,)); d.line((x - 1, 28, x - 1, 47), fill=rgb("6c5c54") + (255,)); d.line((x + 3, 28, x + 3, 47), fill=rgb("6c5c54") + (255,))
    r = random.Random(3)
    for i in range(60): a = math.pi * (1 + r.random()); x, y = 23.5 + math.cos(a) * r.uniform(17, 22), 30 + math.sin(a) * r.uniform(25, 30); paste(arch, r.choice([art(".a.\naab\n.b.", {"a": "70ac64", "b": "2c5c3c"})] * 2 + [art("aa\nab", {"a": "f08ca8", "b": "c44c70"})]), int(x) - 1, int(y) - 1)
    o.thing("arch", arch, 1, flags="#.#"); pink_cap = ("a04c74", "d87ca0", "f0a8c0", "fcdce8"); several(o, "fairy", [glowing(stand(mushroom(pink_cap, "fffff0", ("a89c94", "d4c8bc", "f0e8dc"), "4c2c40", n, n), 1, 1, 50, 12), 0.6) for n in (13, 10)])


@arena()
def safari_meadow(o):
    b = Blocks("General", "FuchsiaCity"); floor = meadow(b); gold = lambda i, *c: fit_ramp(i, *c); olive = ramp("26301c", "4c5828", "74803a", "9ca04c", "c4c270", low=0.14, high=0.86); dry = lambda i: recolour(i, lambda r, g, b_: olive(r, g, b_) if g > r * 1.02 else (r * 0.8, g * 0.76, b_ * 0.72))
    grass = o.ground("grass", gold(floor, "927e42", "a6904c", "b09a56", "c0ac68")); high = gold(b.one(0x0D), "6c6034", "8c7c40", "a08c4c", "b8a45c"); o.ground("high", Image.blend(high, empty(16, 16, mean(grass)), 0.3)); o.edge("high", Rim([(1, None), (1, shade(mean(grass), 0.84))], seed=4))
    earth = o.ground("earth", gold(b.grid([[0xDC, 0xDC], [0xDC, 0xDC]]), "846044", "94704e", "9c7854")); o.edge("earth", path_rim(earth, grass, 2, 0.8))
    mud = o.ground("mud", scatter(blots(("6c5640", "745e46", "7c664c"), 5, 3), [art(".aa.\na..a", {"a": "604a38"}), art("aaa", {"a": "8c765a"})], 26, 3, 6)); o.edge("mud", Rim([(1, None), (2, mix(mean(mud), mean(earth), 0.5)), (1, 0.86)], seed=5))
    water = o.ground("water", ripples(blots(("4c7c84", "52848a", "5a8c90"), 5, 7), "90c0bc", 20, 3, "446e78")); o.edge("water", bank_rim(("6c5440", "5c4634", "443428"), "a08a68", seed=6, shadow=0.8))
    top, rim, front, ends = cave_wall(Blocks("General", "MtEmber"), lambda i: recolour(i, ramp("4c3c34", "7c6450", "a0866c", "c0a888", "d8c4a0", low=0.1, high=0.9))); o.wall("kopje", recolour(top, tone(1, 0.86)), rim, front, ends)
    o.thing("acacia", dry(wide_tree(b)), 2, flags="### .#."); o.thing("baobab", baobab(dry(wide_tree(b)).crop((0, 0, 48, 34))), 1, flags="..##.."); o.thing("bush", dry(b.grid([[0x2F4]], "top"))); several(o, "mound", [termites(seed=s) for s in (1, 4)], True); several(o, "rock", [boulder(14, 12, ("6c5848", "947c64", "b89c7c", "d8c09c"), "3c2c24", s) for s in (4, 7)], True); o.thing("boulder", boulder(28, 22, ("6c5848", "947c64", "b89c7c", "d8c09c"), "3c2c24", 9), 1)
    o.thing("tent", tent(("6c5c30", "988444", "c0ac60", "e0d090"), "3a301c"), 2); o.thing("fire", glowing(campfire(), colours=["f08830", "ffd860", "fff8d0"]), 1); o.thing("crate", crate()); o.thing("posts", recolour(b.grid([[0xE6]], "top"), tone(0.8, 0.95))); o.thing("sign", recolour(b.grid([[0x03]], "top"), tone(0.9, 0.95)))
    several(o, "tuft", tufts("74683a", "bcac68")); several(o, "skull", shifted(SKULL, [(2, 4)])); several(o, "bone", shifted(BONE, [(2, 5)])); several(o, "reed", [shifted(reed(s), [(x, y)])[0] for s, x, y in ((1, 0, 0), (3, -2, 2))]); o.thing("flowers", bloom(b, "b04830", "e88848", "fce0a0"), solid=False)
    egg = form(mask(12, 14, ("o", 0, 0, 12, 14)), ("b87c94", "e4a8bc", "f8d4dc", "fff4f4"), "5c3044", 6); several(o, "egg", [stand(egg, 1, 1, 70, 13)], True)


@arena()
def burnt_mansion(o):
    b = Blocks("Building", "PokemonMansion"); char = lambda i: recolour(i, ramp("1c1418", "3c2a28", "644840", "8c6c58", "b49878", low=0.12, high=0.98)); soot = lambda i: recolour(i, tone(0.6, 0.62, tint="3c2c2c", amount=0.25))
    floor = o.ground("tiles", scatter(spread(fit_ramp(b.one(0x284), "4c3e3a", "685650", "78665c", "867266")), [art("a.a\n.a.\n..a", {"a": "54443e"}), art("aa\n.a", {"a": "5a4a44"})], 14, 3, 9)); boards = o.ground("boards", scatter(spread(fit_ramp(b.one(0x286), "4a342c", "5c4236", "6c5040")), [art("aaaa", {"a": "3c2a26"}), art("aa\n.aa", {"a": "3c2a26"})], 14, 5, 9)); o.edge("boards", Rim([(1, "2a1c1c"), (1, "846450"), (1, 0.86)], wave=0, radius=2))
    hole = o.ground("rubble", scatter(blots(("4c423c", "544a42", "5c5248"), 6, 3), [art(".aa.\nabbc\n.cc.", {"a": "8c8070", "b": "746858", "c": "34302c"}), art("ab\nbc", {"a": "7c7064", "b": "645a50", "c": "34302c"}), art("a", {"a": "3a3430"})], 44, 7, 5)); o.edge("rubble", Rim([(1, None), (1, "a08c78"), (1, "241c1c"), (2, 0.72)], wave=2, radius=6, seed=6))
    carpet = empty(colour="7c2c34"); carpet = scatter(carpet, [art("..a..\n.aba.\naba.b\n.aba.\n..a..", {"a": "8c3a3e", "b": "a05048"})], 10, 4, 15); carpet = scatter(carpet, [art("a.a\n.aa", {"a": "4c2024"}), art("aa\na.", {"a": "4c2024"})], 14, 8, 8); o.ground("carpet", carpet); o.edge("carpet", Rim([(1, "2c1418"), (2, "c89850"), (1, "8c6430"), (1, "5c2028")], wave=0, radius=3))
    hot = o.ground("embers", smouldering(spread(fit_ramp(b.one(0x286), "2a1e20", "342628", "3e2e2c")), 5)); o.edge("embers", Rim([(1, None), (1, "a8481c"), (1, "3c1c18"), (1, 0.8)], wave=2, seed=8))
    top, rim = cap("5c3c38", "1a1216", "8c6458"); front = b.grid([[0x2AA, 0x2AA, 0x378, 0x379], [0x2B2, 0x2B2, 0x380, 0x381]]); front = recolour(front, ramp("1c1418", "44302e", "74584c", "a48a70", "c4ac88", low=0.12, high=0.98)); d = ImageDraw.Draw(front)
    for x, y, w, h in ((36, 7, 11, 16), (49, 7, 11, 16)): d.rectangle((x, y, x + w - 1, y + h - 1), fill=rgb("281822") + (255,))
    for x, y in ((37, 14), (50, 12), (55, 16), (42, 11)): d.polygon([(x, y + 9), (x + 2, y), (x + 5, y + 9)], fill=rgb("c85028") + (255,)); d.polygon([(x + 1, y + 9), (x + 2, y + 4), (x + 4, y + 9)], fill=rgb("f0a040") + (255,))
    for x in (41, 54): d.line((x, 7, x, 22), fill=rgb("1c1418") + (255,))
    d.line((36, 14, 59, 14), fill=rgb("1c1418") + (255,)); d.rectangle((46, 5, 49, 23), fill=rgb("74584c") + (255,))
    for x, y in ((4, 3), (12, 7), (24, 2), (20, 11)): d.line((x, y, x + 3, y + 5), fill=rgb("5c443c") + (255,)); d.line((x + 3, y + 5, x + 2, y + 9), fill=rgb("5c443c") + (255,))
    o.wall("wall", scatter(top, [art("aa.\n.aa", {"a": "4a302e"}), art("a", {"a": "74504a"})], 14, 5, 10), rim, front)
    eyes = {"c83030": "ff5030", "f83030": "ff5030"}; statue = without(b.grid([[0x34D], [0x31C]]), b.one(0x284)); red = [c[:3] for _, c in statue.getcolors(4096) if c[3] and c[0] > 170 and c[1] < 80]; statue = soot(statue)
    o.thing("statue", statue); gold = without(b.grid([[0x314], [0x31C]]), b.one(0x284)); o.thing("gold_statue", glowing(fit_ramp(gold, "4c2c14", "8c5c1c", "d0982c", "f8dc70", "fffce0"), 0.62))
    pillar = b.grid([[0x2B5], [0x2BD], [0x2C5], [0x2CD]]); o.thing("pillar", char(without(pillar, b.one(0x284))), 1); o.thing("plant", recolour(without(b.grid([[0x324], [0x323]]), b.one(0x284)), ramp("1c1418", "3c3030", "6c5c50", "a09080"))); o.thing("chair_l", char(without(b.one(0x2F0), b.one(0x284)))); o.thing("chair_r", char(without(b.one(0x2F1), b.one(0x284))))
    table = without(b.grid([[0x310, 0x311, 0x312], [0x318, 0x319, 0x31A], [0x320, 0x321, 0x322]]), b.one(0x284)); ImageDraw.Draw(table).rectangle((0, 42, 47, 47), fill=(0, 0, 0, 0)); o.thing("table", char(table), 2); s = lambda rows: char(without(b.grid(rows), b.one(0x2C1))); several(o, "debris", [s([[0x2CB]]), s([[0x2CC]])], True)
    beam = lambda *p: form(mask(48, 32, *p), ("1c1418", "3a2a28", "5c4238", "846450"), "100a0e", 4, facets=20); o.thing("beams", stand(beam(("l", 7, (4, 26), (43, 12)), ("l", 6, (10, 9), (38, 27))), 3, 2, 80, 46, 0), 1, flags="###")
    fire = ["f08830", "ffd860", "fff8d0", "c8401c"]; o.thing("flame", [glowing(over(stand(form(mask(14, 6, ("o", 0, 0, 14, 6)), ("1c1418", "3a2a28", "5c4238"), "100a0e", 3), 1, 2, 80, 16, 0), on_canvas(f, 1, 2, 1, 5)), colours=fire) for f in flames(14, 25, 2)]); o.thing("blaze", [glowing(over(stand(form(mask(28, 8, ("o", 0, 0, 28, 8)), ("1c1418", "3a2a28", "5c4238"), "100a0e", 3), 2, 3, 80, 32, 0), on_canvas(f, 2, 3, 1, 8)), colours=fire) for f in flames(30, 37, 5, 4)])
    several(o, "ash", [sprinkled({"a": "34282a", "b": "8c7c74"}, s, n) for s, n in ((1, 7), (2, 5), (3, 9))]); several(o, "spark", [glowing(i, 0.3) for i in shifted(art("a..\n.b.\na.a", {"a": "c84c20", "b": "f8b050"}), [(3, 4), (9, 8)])])


@arena()
def lake_bridges(o):
    b = Blocks("General", "Hollowbrook"); f = lambda i: recolour(i, tone(0.92, 0.94)); lake = o.ground("lake", ripples(blots(("487c94", "4e849c", "548ca2"), 4, 7), "88bcc8", 24, 3, "406e88"))
    deep = o.ground("deep", recolour(b.moving(0x12B), tone(0.62, 0.68, tint="24506c", amount=0.25))); o.edge("deep", Rim([(2, None), (3, mix(mean(lake), mean(deep), 0.4)), (2, mix(mean(lake), mean(deep), 0.75))], seed=5))
    pads = ripples(blots(("457a8c", "4b8292", "51888e"), 4, 9), "80b4bc", 12, 5); r = random.Random(12); spots = []; leaf = [LILY, LILY.transpose(Image.FLIP_LEFT_RIGHT), LILY.crop((0, 0, 14, 10)).resize((10, 7), Image.NEAREST), LILY_FLOWER]
    for x, y in ((2, 3), (24, 0), (44, 6), (12, 17), (33, 18), (52, 22), (0, 33), (20, 33), (42, 35), (8, 48), (29, 50), (50, 49)): spots.append((leaf[r.choice((0, 0, 1, 1, 2, 3))], x + r.randint(-2, 2), y + r.randint(-1, 2)))
    for p, im in enumerate(pads):
        for l, x, y in spots:
            for ox in (0, -SPAN, SPAN):
                for oy in (0, -SPAN, SPAN): paste(im, l, x + ox + (1 if p in (2, 3, 4) and x % 3 == 0 else 0), y + oy)
    lilies = o.ground("lilies", recolour(pads, tone(0.85, 0.92))); o.edge("lilies", Rim([(3, None), (1, "3c7488"), (1, None)], wave=2, seed=8))
    isle = o.ground("isle", recolour(meadow(b), tone(0.72, 0.84, tint="6c9c5c", amount=0.25))); o.edge("isle", raised_rim(["54442e", "64523a", "4a3c28"], "94bc74", "2c3428", 4, 4))
    reeds = o.ground("reeds", Image.blend(fit_ramp(b.one(0x0D), "3c5838", "54744a", "6c8c5a", "8ca86c"), empty(16, 16, "5c8454"), 0.3)); o.edge("reeds", raised_rim(["34482c", "3e5434"], "8cac68", "263424", 5, 3))
    jetty = o.ground("jetty", plank_picture(("94744e", "a07e56", "866846"), "5c4430", "bc9a70")); o.edge("jetty", raised_rim(["3c3026", "4a3a2c", "30261e"], "c4a478", "2c2018", 4, 5, 0, 3))
    o.thing("willow", willow(), 1, flags=".##."); o.thing("bush", f(b.grid([[0x05]], "top"))); o.thing("lamp", f(b.grid([[0x370], [0x373]], "top"))); o.thing("post", f(stand(form(mask(8, 20, ("r", 1, 0, 7, 20, 2)), ("4c3828", "745640", "9c7a58", "c8a880"), "241a16", 3), 1, 2, 60, 12, 0))); o.thing("boat", f(rowing_boat(b))); o.thing("barrel", f(b.grid([[0x388]], "top"))); o.thing("logs", f(b.grid([[0x37B, 0x382]], "top"))); o.thing("bench", f(b.grid([[0x37A, 0x381]], "top")))
    house = recolour(without(b.grid(COTTAGE), meadow(b)), lambda r, g, b_: (r * 0.62, g * 0.86, b_ * 0.78) if b_ > r * 1.12 else (r * 0.9, g * 0.84, b_ * 0.78)); o.thing("boathouse", house, 3); grey = ("4c5868", "6c7a88", "949fa8", "bcc8cc"); several(o, "stone", [boulder(14, 13, grey, "2c3844", s, "9cc8d4") for s in (1, 2, 5)], True)
    several(o, "reed", [shifted(reed(s), [(x, y)])[0] for s, x, y in ((1, 0, 0), (2, 3, -3), (3, -3, 2), (4, 1, 4))]); several(o, "lily", [on_canvas(LILY, 1, 1), on_canvas(LILY_FLOWER, 1, 1), shifted(LILY, [(0, 1)])[0]]); o.thing("lotus", lotus(), 1, flags=".##."); o.thing("flowers", f(bloom(b, "6c4c98", "a488d0", "f0e0fc")), solid=False)
    bucket = form(mask(12, 12, ("p", (1, 2), (11, 2), (9, 12), (3, 12))), ("4c5c6c", "7c909c", "a8bcc4", "d8e8e8"), "242c38", 4); ImageDraw.Draw(bucket).ellipse((1, 0, 10, 4), fill=rgb("487c94") + (255,), outline=rgb("242c38") + (255,)); o.thing("bucket", stand(bucket, 1, 1, 60, 13))


@arena()
def thunder_plain(o):
    b = Blocks("General", "SeviiIslands67"); floor = meadow(b); storm = lambda i: recolour(i, tone(0.5, 0.66, tint="4c5468", amount=0.3)); heath = o.ground("heath", storm(floor)); high = o.ground("high", Image.blend(recolour(b.one(0x0D), tone(0.45, 0.6, tint="444c5c", amount=0.3)), empty(16, 16, mean(heath)), 0.3)); o.edge("high", Rim([(1, None), (1, shade(mean(heath), 0.78))], seed=4))
    slab_ = scatter(blots(("646478", "6a6a7e", "727288"), 5, 5), [art("aaa..\n...aa", {"a": "56566a"}), art("aa", {"a": "8484a0"}), art("a", {"a": "56566a"})], 26, 6, 7); stone = o.ground("stone", slab_); o.edge("stone", Rim(n=[(1, None), (1, "3c3c50"), (1, "8c8ca4")], s_=[(1, None), (1, "34344a"), (2, "4c4c62")], w=[(1, None), (1, "3c3c50"), (1, "80809a")], seed=3, radius=9))
    burnt = sparking(SPAN, cracks(SPAN, 4, 8), 6, spread(scatter(blots(("38343c", "3e3a42", "444048"), 6, 4), [art("a", {"a": "54505c"})], 30, 3, 5)), "26222c", "f8dc58", "6c6040"); scorched = o.ground("scorched", burnt); o.edge("scorched", Rim([(1, None), (2, mix("3e3a42", mean(heath), 0.5)), (1, 0.86)], wave=2, seed=7))
    puddle = o.ground("puddle", ripples(blots(("48586c", "4e5e74", "56667c"), 5, 7), "a4b8cc", 34, 3, "404e62")); o.edge("puddle", Rim(n=[(1, None), (1, "2c3444"), (2, 0.82)], s_=[(1, None), (1, "8494a8")], w=[(1, None), (1, "2c3444"), (1, 0.88)], seed=9))
    top, rim, front, ends = cave_wall(Blocks("General", "MtEmber"), lambda i: recolour(i, ramp("24243a", "44445e", "64647e", "8888a0", "a8a8bc", low=0.1, high=0.9))); two = lambda i: over_rows(recolour(i, tone(1, 1.1)), recolour(i, tone(1, 0.84))); o.wall("plateau", storm(floor), rim, two(front), [two(e) for e in ends])
    spark = ["f0c030", "ffffd0"]; o.thing("rod", [glowing(rod(p), colours=spark) for p in range(PHASES)]); o.thing("turbine", [turbine(p) for p in range(PHASES)], 1, flags=".##."); mast = lattice(48, 96, 14, 3, arms=((18, 20), (32, 16))); low = empty(48, 96); paste(low, shadow(40, 10, 80), 4, 86); o.thing("pylon", over(low, mast), 1, flags="#.#")
    grey = ("34344a", "565670", "7c7c96", "a8a8bc"); o.thing("boulder", boulder(28, 24, grey, "1c1c2c", 9), 1); several(o, "rock", [boulder(14, 12, grey, "1c1c2c", s) for s in (4, 7)], True); bark = ("1c1a26", "38343f", "58525c", "7c7480")
    for i, t in ((1, False), (2, True)): o.thing(f"tree_{i}", bare_tree(bark, "120e18", t), 1, flags="##")
    gold = ("7c5410", "d0a020", "f8e058", "fffcd8"); o.thing("crystal", glowing(crystal(gold, [(5, 21, 6, 13, -2), (11, 22, 6, 10, 2), (8, 23, 6, 16, 0)]), 0.5)); o.thing("thunder_stone", glowing(crystal(gold, BIG_SPIKES, 32, 48), 0.5), 1); several(o, "shards", glowing([crystal(gold, s, 16, 16) for s in SHARDS], 0.5)); several(o, "tuft", tufts("3c4450", "7c8890"))
    o.thing("bush", recolour(b.grid([[0x05]], "top"), tone(0.45, 0.7, tint="444c5c", amount=0.2)))


@arena()
def greenhouse(o):
    b = Blocks("General", "MossgateInside"); m = Blocks("General", "Mossgate"); f = lambda i: recolour(i, tone(0.92, 0.94)); slab_ = b.one(0x2C2); clay = empty(colour="7c5c4c"); d = ImageDraw.Draw(clay); r = random.Random(8)
    for y in range(0, SPAN, 16):
        for x in range(0, SPAN, 16): c = r.choice(("a07c66", "a4806a", "9c7862")); d.rectangle((x, y, x + 14, y + 14), fill=rgb(c) + (255,)); d.line((x, y, x + 14, y), fill=rgb("b8967e") + (255,)); d.line((x, y, x, y + 14), fill=rgb("b08c74") + (255,)); d.line((x + 1, y + 14, x + 14, y + 14), fill=rgb("906c58") + (255,))
    green = [art("aa.\n.aba\n..aa", {"a": "5c7c48", "b": "80a45c"}), art("a.\nab", {"a": "5c7c48", "b": "80a45c"}), art("..a\n.a.\n.aa\na..", {"a": "805c4c"})]; paving = o.ground("paving", scatter(clay, [art("a", {"a": "8c6a56"})], 16, 4, 9), [scatter(clay, green, 16, 6, 11)])
    lawn = o.ground("lawn", recolour(meadow(b), tone(0.75, 0.82, tint="5c9c54", amount=0.2))); o.edge("lawn", Rim(n=[(1, "4c5c4c"), (1, "a8b4a0"), (1, "4c6c48")], s_=[(1, "4c5c4c"), (2, "8c9888"), (1, "4c6c48")], wave=0, radius=4))
    soil = blots(("5c4434", "64493a", "6a5040"), 6, 3); d = ImageDraw.Draw(soil); r = random.Random(5)
    for y in range(0, SPAN, 16):
        d.rectangle((0, y + 12, SPAN, y + 15), fill=rgb("4c382c") + (255,)); d.line((0, y + 11, SPAN, y + 11), fill=rgb("7c6048") + (255,))
        for x in range(4, SPAN, 8): paste(soil, r.choice([art("b.b\n.a.\n.a.", {"a": "3c7444", "b": "6cac58"}), art(".b.\nbab\n.a.", {"a": "3c7444", "b": "84bc64"}), art("bb.\n.ab\n.a.", {"a": "2c6c40", "b": "64a45c"})]), x + r.randint(-1, 1), y + 6 + r.randint(-1, 1))
    o.ground("beds", soil); o.edge("beds", raised_rim(["5c4030", "6c4c38", "543828"], "b08c64", "2c2018", 4, 4, 0, 2, wet=False))
    orchids = o.ground("orchids", flower_bed([("c484c8", "f0dc90"), ("e4b4d8", "b04c80"), ("e8e0c4", "e0a048")], ("44704c", "4c7c54", "74a468"), 5, 14, gap=4)); o.edge("orchids", Rim([(1, None), (1, "2c5438"), (1, 0.9)], wave=1, seed=4))
    pool = o.ground("pool", recolour(b.moving(0x12B), tone(0.55, 0.9, tint="4ca0a8", amount=0.3))); o.edge("pool", Rim(n=[(1, "38484c"), (3, "a8b8b0"), (1, "38484c"), (2, 0.74)], w=[(1, "38484c"), (3, "9caca4"), (1, "38484c"), (1, 0.84)], s_=[(1, "38484c"), (3, "bccac0"), (1, "5c7474")], wave=0, radius=6))
    roof = scatter(empty(colour="6c9490"), [art("....a\n...a.\n..a..\n.a...\na....", {"a": "84aca4"}), art("..a\n.a.\na..", {"a": "84aca4"})], 22, 5, 9); d = ImageDraw.Draw(roof)
    for i in range(0, SPAN, 16): d.rectangle((i, 0, i + 1, SPAN), fill=rgb("b0c0b4") + (255,)); d.line((i + 2, 0, i + 2, SPAN), fill=rgb("4c6c6c") + (255,)); d.rectangle((0, i, SPAN, i + 1), fill=rgb("b0c0b4") + (255,)); d.line((0, i + 2, SPAN, i + 2), fill=rgb("4c6c6c") + (255,))
    glass = recolour(b.grid([[0x281, 0x282, 0x299, 0x29A], [0x285, 0x286, 0x29D, 0x29E]]), tone(0.85, 0.86)); o.wall("glass", roof, Rim([(1, "2c3c3c"), (2, "ccd8cc"), (1, "5c7474")], wave=0, radius=2), glass)
    cutout = lambda rows: f(without(b.grid(rows), slab_, 6)); o.thing("palm", f(palm_tree(b)), 1, flags=".##."); several(o, "bed", [cutout([[i, i + 1, i + 2]]) for i in (0x2DC, 0x2DF, 0x2E2, 0x2E5, 0x2E8)], True); several(o, "pot", [cutout([[i]]) for i in (0x301, 0x302, 0x303)], True); o.thing("pots", cutout([[0x304]])); o.thing("can", cutout([[0x305]])); o.thing("sign", cutout([[0x306]]))
    several(o, "vines", [trellis(cutout([row, row[1:] + row[:1]])) for row in ([0x328, 0x329, 0x32A], [0x32C, 0x32B, 0x328])], True); o.thing("sun", window_light(), 3, solid=False); o.thing("fountain", f(without(m.grid([[0x360, 0x361], [0x362, 0x363]]), meadow(m))), 1); o.thing("giant", giant_flower(), 2, flags=".###. .###."); s = lambda rows: f(without(m.grid(rows), meadow(m)))
    o.thing("glasshouse", s([[0x2A2, 0x2A3, 0x2A4, 0x2A5], [0x2A6, 0x2A7, 0x2A8, 0x2A9], [0x2AA, 0x2AB, 0x2AC, 0x2AD], [0x2B2, 0x281, 0x2B3, 0x2B4]]), 2); o.thing("bush", f(b.grid([[0x05]], "top"))); bark = ("2c4c34", "40704a", "5c945c", "90c47c"); trap = form(mask(28, 40, ("l", 4, (14, 38), (12, 26), (14, 18)), ("l", 3, (13, 34), (4, 26)), ("l", 3, (14, 32), (24, 24)), ("o", 0, 20, 9, 29), ("o", 19, 18, 28, 27)), bark, "18301f", 3); trap = over(trap, form(mask(28, 40, ("o", 3, 0, 25, 20)), ("7c2040", "b43c5c", "dc6c84", "f4a8b0"), "34141c", 8)); d = ImageDraw.Draw(trap); d.pieslice((6, 7, 22, 21), 0, 180, fill=rgb("34141c") + (255,))
    for x in range(8, 21, 3): d.line((x, 14, x, 16), fill=rgb("f4ecd8") + (255,))
    o.thing("snapper", stand(trap, 2, 3, 80, 26), 1); several(o, "leaf", shifted(art("...aab..\n.aabbbc.\naabbbcc.\n.bbbcc..\n..cc....", {"a": "7cc068", "b": "4c9850", "c": "2c6c40"}), [(1, 2), (6, 8), (3, 10)])); o.thing("bloom", f(bloom(b, "9c4c90", "d488c8", "fce0f0")), solid=False)


@arena()
def snow_field(o):
    b = Blocks("GeneralWinter", "Hollowbrook"); summer = Blocks("General", "Hollowbrook"); floor = meadow(b); green = meadow(summer); f = lambda i: recolour(i, tone(0.85, 0.9, tint="6c84b0", amount=0.08))
    snow = o.ground("snow", scatter(blots(("8090b2", "8494b6", "8898ba"), 5, 3), [art("a.a\n.a.", {"a": "7484a8"}), art("aa", {"a": "7888aa"}), art("a", {"a": "98a8c6"})], 30, 5, 7))
    drift = scatter(blots(("8c9cbc", "90a0c0"), 4, 7), [art("..aaaaaa..\naa......aa", {"a": "a0b0cc"}), art("aaaaaaa", {"a": "7c8cb0"}), art("..aaaa.\naa....a", {"a": "9cacc8"})], 22, 6, 8); drift = o.ground("drift", drift); o.edge("drift", Rim(n=[(1, None), (2, "a4b4ce")], s_=[(1, None), (1, "6474a0"), (2, "7888ac")], w=[(1, None), (1, "a4b4ce"), (1, "98a8c6")], seed=4))
    step = art("aa..\naab.\n.a..\n....\n...aa\n...aab\n....a", {"a": "5c6c90", "b": "8494b0"}); track = o.ground("track", scatter(blots(("6c7c9e", "7282a4"), 6, 5), [step, step.transpose(Image.FLIP_LEFT_RIGHT)], 9, 8, 13)); o.edge("track", Rim(n=[(1, None), (1, "56668c"), (2, 0.9)], s_=[(1, None), (1, "a0b0ca")], w=[(1, None), (1, "5c6c90"), (1, 0.94)], seed=6))
    ice = o.ground("ice", streaks("6c98bc", "88b0d0", "5880a4", 4, 8)); o.edge("ice", Rim(n=[(1, None), (2, "50749c"), (1, "88b0d0")], s_=[(1, None), (1, "a8c0d8")], w=[(1, None), (1, "50749c"), (1, "80a8c8")], seed=3)); water = o.ground("water", recolour(b.moving(0x12B), tone(0.7, 0.8, tint="386c9c", amount=0.25))); o.edge("water", bank_rim(("8cacc8", "6c90b4", "446c98"), "b4cce0", seed=6, shadow=0.8))
    rays = noise(SPAN, 12, 5); lights = []
    for p in range(PHASES):
        im = spread(streaks("38587c", "5478a0", "2c486c", 9, 7)); px = im.load(); turn = p / PHASES
        for y in range(SPAN):
            for x in range(SPAN):
                at = y / SPAN + 0.11 * math.sin(math.tau * (x / SPAN + turn)) + 0.05 * math.sin(math.tau * (2 * x / SPAN - turn + 0.3)); ray = 0.75 + 0.5 * rays[0][x]
                for place, colour, wide, strong in ((0.25, "48d898", 0.17, 0.62), (0.72, "9c74e0", 0.13, 0.5)):
                    d = (at - place + 0.5) % 1 - 0.5; v = max(0.0, 1 - abs(d) / wide) if d < 0 else max(0.0, 1 - d / (wide * 0.35)); px[x, y] = mix(px[x, y], colour, min(1.0, v * strong * ray)) + (255,)
        lights.append(glowing(im, 0.0))
    o.ground("aurora", lights); o.edge("aurora", Rim([(1, None), (1, "dcf4f0"), (1, "5c9cb0")], seed=8, radius=12)); wood = lambda i: recolour(i, tone(0.8, 0.82, tint="4c6890", amount=0.12)); top, rim, front, ends, tips = forest(b, floor, wood, summer); o.wall("forest", top, rim, front, ends, tips)
    o.thing("fir", f(tree(b, floor, summer)), 2); o.thing("bush", f(b.grid([[0x05]], "top"))); o.thing("rock", f(snowed(b.grid([[0x9F]], "top"), 3))); grey = ("54607c", "7484a0", "98a8bc", "bccad8"); o.thing("boulder", snowed(boulder(28, 24, grey, "2c3450", 9), 6), 1); several(o, "stone", [snowed(boulder(14, 12, grey, "2c3450", s), 3) for s in (4, 7)], True)
    o.thing("snowman", snowman(), 1); o.thing("igloo", igloo(), 2, flags="##### #####"); o.thing("sledge", sledge()); o.thing("fire", glowing(campfire(), colours=["f08830", "ffd860", "fff8d0"]), 1); o.thing("logs", f(snowed(b.grid([[0x37B, 0x382]], "top"), 3))); o.thing("lamp", glowing(f(b.grid([[0x370], [0x373]], "top")), 0.86)); o.thing("sign", f(snowed(b.grid([[0x03]], "top"), 2)))
    cold = ("34507c", "74a8d8", "b4dcf4", "f4fcff"); o.thing("crystal", glowing(crystal(cold, [(5, 21, 6, 14, -2), (11, 22, 6, 11, 2), (8, 23, 6, 17, 0)]), 0.6)); several(o, "shards", glowing([crystal(cold, s, 16, 16) for s in SHARDS], 0.6)); o.thing("twigs", masked(b.one(0x04), without(summer.one(0x04), green)), solid=False)


@arena()
def mountain_pass(o):
    b = Blocks("General", "Mossgate"); r = random.Random(3); scree = scatter(blots(("867c6c", "8c8272", "928878"), 5, 4), [art(".aa.\nabbc\n.ccc", {"a": "a89c88", "b": "988c7a", "c": "645a50"}), art("ab\nbc", {"a": "a09480", "b": "8c8070", "c": "645a50"}), art("a", {"a": "706658"})], 34, 7, 7); scree = o.ground("scree", scree)
    grass = o.ground("grass", recolour(meadow(b), tone(0.6, 0.8, tint="7c9458", amount=0.25))); o.edge("grass", path_rim(grass, scree, 4, 0.8, 2)); road = o.ground("road", fit_ramp(b.grid([[0xDC, 0xDC], [0xDC, 0xDC]]), "84684c", "94785a", "a08466")); o.edge("road", Rim(n=[(1, None), (1, "64503c"), (2, 0.9)], s_=[(1, None), (1, "b49a7a"), (1, 0.94)], w=[(1, None), (1, "6c5640"), (1, 0.93)], seed=5))
    peek = [art(".aa..\nabbbc\n.ccc.", {"a": "6c675f", "b": "8c8272", "c": "b4bac6"}), art("aab\n.cc", {"a": "6c675f", "b": "8c8272", "c": "b4bac6"}), art("ab\ncc", {"a": "6c675f", "b": "8c8272", "c": "a8aebc"})]; snow = o.ground("snow", scatter(blots(("9298a6", "989eac"), 5, 3), [art("aa", {"a": "848a9a"}), art("a", {"a": "b0b6c2"})] * 2 + peek, 36, 5, 7)); melt = lambda *c: [(3, None), *c]; o.edge("snow", Rim(n=melt((2, "b8bec8"), (1, "a6acb8")), s_=melt((1, "5c5a58"), (2, "7c8292")), w=melt((1, "b0b6c2"), (1, "a2a8b4")), wave=3, radius=13, seed=7)); ring = o.ground("ring", scatter(empty(colour="a89468"), [art("aaaa", {"a": "9c885c"}), art("aa\n..aa", {"a": "b4a076"}), art("a", {"a": "8c7a50"})], 30, 9, 6)); o.edge("ring", Rim([(1, "3c2c24"), (1, "e0c890"), (2, "b04c3c"), (1, "3c2c24"), (1, 0.84)], wave=0, radius=10))
    top, rim, front, ends = cave_wall(Blocks("General", "MtEmber"), lambda i: recolour(i, ramp("2c2830", "5c5454", "887c74", "b0a494", "ccc4b0", low=0.1, high=0.9))); two = lambda i: over_rows(recolour(i, tone(1, 1.1)), recolour(i, tone(1, 0.84))); o.wall("cliff", top, rim, two(front), [two(e) for e in ends]); grey = ("4c4648", "746c68", "a0968a", "ccc2ae")
    o.thing("boulder", boulder(28, 24, grey, "282428", 9), 1); several(o, "rock", [boulder(14, 12, grey, "282428", s) for s in (4, 7)], True); o.thing("crag", boulder(30, 38, grey, "282428", 4), 1); o.thing("cairn", cairn()); o.thing("bag", punch_bag(), 1); o.thing("flags", pennants(), 1, flags="#....#"); o.thing("weights", weights()); o.thing("dummy", dummy()); o.thing("tent", tent(("5c2c2c", "9c4038", "c86450", "e89c7c")), 2); o.thing("fire", glowing(campfire(), colours=["f08830", "ffd860", "fff8d0"]), 1); o.thing("trophy", glowing(trophy(), colours=["fffbe0", "fff0a0"]), 1)
    o.thing("fir", recolour(tree(b, meadow(b)), tone(0.7, 0.8)), 2); o.thing("sign", recolour(b.grid([[0x03]], "top"), tone(0.9, 0.95))); o.thing("logs", recolour(Blocks("GeneralSummer", "Hollowbrook").grid([[0x37B, 0x382]], "top"), tone(0.85, 0.9))); o.thing("flowers", recolour(bloom(b, "7080b8", "b0bce8", "f8f4ff"), tone(0.9, 0.92)), solid=False); several(o, "tuft", tufts("5c6444", "a8ac7c"))
    stone = boulder(46, 36, grey, "282428", 12); split = stone.copy(); d = ImageDraw.Draw(split); w, h = split.size; crack = [(w // 2 + 3, 0), (w // 2 - 2, h * 0.35), (w // 2 + 2, h * 0.6), (w // 2 - 1, h)]
    for x in (-3, 3): d.line([(a + x, y) for a, y in crack], fill=rgb("282428") + (255,))
    for x in range(-2, 3): d.line([(a + x, y) for a, y in crack], fill=(0, 0, 0, 0))
    o.thing("split", Image.composite(split, stone, stone.getchannel("A").point(lambda v: 255 if v == 255 else 0)), 1)


@arena()
def sewer(o):
    moss = [art("aa.\n.aa", {"a": "4c6444"}), art("a.\naa", {"a": "566e4a"}), art("a", {"a": "3c4038"})]; stone = o.ground("stone", scatter(bricks(("5c6058", "62665e", "585c56"), "42463f", "8c9084", 3, 32, 16), moss, 22, 4, 8), [scatter(bricks(("5c6058", "62665e", "585c56"), "42463f", "8c9084", 3, 32, 16), [art(".aaa.\naabaa\n.aaaa\n..aa.", {"a": "4c6444", "b": "5c7850"})], 10, 6, 13)])
    base = blots(("4c6048", "50664c", "566c50"), 4, 7); d = ImageDraw.Draw(base); r = random.Random(4); water = ripples(base, "94ac78", 24, 3, "425640"); canal = o.ground("canal", water); o.edge("canal", Rim(n=[(1, "2c302c"), (1, "8c9084"), (4, bricks(("545850", "4c504a"), "34382f", "747868", 5, 8, 4).crop((0, 0, 64, 4))), (1, "20241f"), (3, 0.7)], w=[(1, "2c302c"), (2, "7c8074"), (1, "20241f"), (2, 0.78)], s_=[(1, "2c302c"), (2, "8c9084"), (1, "34382f")], wave=0, radius=4))
    slime = molten(("3e6630", "447034", "4c7c38", "56893e", "649a46"), 9, cells=3); bubble = [art("aa\naa", {"a": "b0e070"}), art(".aa.\nabca\nabba\n.aa.", {"a": "b0e070", "b": "5c9c40", "c": "ecffc0"}), art("..aaa.\n.a.c.a\na.c..a\na....a\n.a..a.\n..aa..", {"a": "b0e070", "c": "f4ffd8"}), art("a....a\n......\n......\na....a", {"a": "b0e070"})]; spots = [(r.randrange(SPAN), r.randrange(SPAN), r.randrange(PHASES)) for _ in range(10)]
    for p, im in enumerate(slime):
        for x, y, start in spots:
            i = (p + start) % PHASES
            if i < 4: [paste(im, bubble[i], x - i + ox, y - i + oy) for ox in (0, -SPAN) for oy in (0, -SPAN)]
    o.ground("slime", glowing(slime)); o.edge("slime", Rim([(1, None), (1, "24401c"), (1, "b0e070"), (1, 0.85)], wave=2, seed=8)); im = empty(16, 16, "34383e"); d = ImageDraw.Draw(im)
    for i in (0, 4, 8, 12): d.line((i, 0, i, 15), fill=rgb("747c84") + (255,)); d.line((i + 1, 0, i + 1, 15), fill=rgb("4c5258") + (255,))
    for y in (0, 8): d.line((0, y, 15, y), fill=rgb("8c949a") + (255,)); d.line((0, y + 1, 15, y + 1), fill=rgb("4c5258") + (255,))
    o.ground("grate", im); o.edge("grate", Rim([(1, "1c2024"), (2, "7c848c"), (1, "2c3036")], wave=0, radius=2)); front = bricks(("6c6858", "746f5e", "646052"), "3c3a32", "a49c84", 7, 16, 8).crop((0, 0, 64, 32)); d = ImageDraw.Draw(front); d.rectangle((0, 28, 63, 31), fill=rgb("2c2c28") + (255,)); d.line((0, 27, 63, 27), fill=rgb("8c8470") + (255,))
    plain = front.copy(); d.ellipse((21, 5, 42, 25), fill=rgb("20241f") + (255,)); d.ellipse((22, 6, 41, 24), fill=rgb("8c949a") + (255,)); d.ellipse((24, 8, 39, 22), fill=rgb("1c2018") + (255,)); d.arc((22, 6, 41, 24), 180, 280, fill=rgb("c8ccd0") + (255,)); d.polygon([(25, 18), (38, 18), (36, 31), (33, 27), (30, 31), (27, 30)], fill=rgb("6cae48") + (255,)); d.line((27, 19, 28, 28), fill=rgb("b0e070") + (255,))
    for x, y in ((4, 9), (46, 3), (54, 19), (44, 14)): paste(front, art("aaa..\n.abaa\n..ab.", {"a": "4c6444", "b": "647c50"}), x, y)
    top, rim = cap("4c5048", "1c201c", "7c8074"); o.wall("wall", scatter(top, [art("aaa\n.a.", {"a": "424840"}), art("aa.\n.aa", {"a": "56604c"})], 26, 5, 8), rim, glowing(front, colours=["6cae48", "b0e070"]), [end_of(plain, a) for a in ("w", "e", "iw", "ie")])
    iron = ("343c4c", "5c687c", "8c9cac", "c4d0d8"); poison = (("5c5410", "98881c", "ccb830", "f0e474"), "2c2814"); drum = barrel(*poison); d = ImageDraw.Draw(drum); mark = art("..a..\n.aaa.\naabaa\naaaaa\n.aaa.", {"a": "3c2c4c", "b": "a070c0"}); paste(drum, mark, 5, 20); o.thing("drum", drum); green = barrel(("24442c", "3c7044", "5c9c5c", "98d08c"), "14281c"); o.thing("drum_green", green); o.thing("valve", valve()); o.thing("crate", recolour(crate(), tone(0.6, 0.75)))
    pipe = empty(16, 48); d = ImageDraw.Draw(pipe); d.rectangle((3, 2, 12, 46), fill=rgb("1c2420") + (255,))
    for x, c in ((4, "5c7060"), (5, "a8bca0"), (6, "8ca088"), (7, "7c9078"), (8, "708470"), (9, "5c7060"), (10, "485c4c"), (11, "3c4c40")): d.line((x, 2, x, 45), fill=rgb(c) + (255,))
    for y in (2, 24, 41): slab(d, 1, y, 14, y + 5, ("3c4c40", "7c9078", "b8ccac"), "1c2420")
    o.thing("pipe", stand(pipe, 1, 3, 80, 16, 0), 1); sack = lambda seed: form(mask(15, 14, ("p", (7, 0), (9, 3), (14, 8), (13, 14), (2, 14), (1, 8), (5, 3))), ("24242c", "3c3c48", "585866", "80808c"), "121218", 5, facets=9, seed=seed); several(o, "sack", [stand(sack(s), 1, 1, 80, 15, 0) for s in (2, 5)], True)
    o.thing("tank", [glowing(tank(p, creature=form(mask(12, 14, ("o", 1, 0, 11, 10), ("l", 2, (3, 8), (2, 13)), ("l", 2, (9, 8), (10, 13)), ("l", 2, (6, 8), (6, 13))), ("6c3c84", "9c60b8", "cc98e0"), "34184c", 4)), 0.5) for p in range(PHASES)], 1); o.thing("light", light_shaft(), 1, solid=False); fungus = ("4c2c64", "744894", "a070c0", "cca4e4"); several(o, "fungus", [glowing(stand(mushroom(fungus, "d8f8a0", ("6c7060", "98a084", "c8d0ac"), "1c1824", n, n), 1, 1, 60, 12), 0.75) for n in (13, 10)])
    several(o, "bone", shifted(recolour(BONE, tone(0.5, 0.75)), [(2, 5)])); several(o, "bottle", shifted(art("..a.\n..a.\n.aba\n.abb\n.abb\n.aba", {"a": "2c5448", "b": "6cac90"}), [(3, 6), (9, 4)])); several(o, "drip", [art("..aa..\n.abba.\nabbbba\n.aaaa.", {"a": "447434", "b": "6cae48"}), shifted(art(".aaa.\nabcba\n.aaa.", {"a": "447434", "b": "6cae48", "c": "b0e070"}), [(6, 8)])[0]])


@arena()
def diglett_tunnels(o):
    crumb = [art(".aa\nabb\n.cc", {"a": "927052", "b": "7e5e44", "c": "543c2c"}), art("ab\ncc", {"a": "8c6a4e", "b": "785a42", "c": "543c2c"}), art("a", {"a": "5a4232"})]; soil = o.ground("soil", scatter(blots(("6a4e3a", "705440", "765a44"), 5, 4), crumb, 26, 7, 8), [scatter(blots(("6a4e3a", "705440", "765a44"), 5, 4), crumb, 60, 9, 5)])
    clay = o.ground("clay", scatter(blots(("84583e", "8a5e42", "906448"), 4, 8), [art("aaa", {"a": "7a5038"}), art("a..\n.aa", {"a": "9c7050"})], 26, 5, 7)); o.edge("clay", Rim(n=[(1, None), (1, "4c3426"), (1, 0.85)], s_=[(1, None), (1, "a87c58")], w=[(1, None), (1, "4c3426"), (1, 0.92)], seed=3))
    rock = blots(("6a6460", "706a66", "76706a"), 5, 6); net = cracks(SPAN, 4, 6); px = rock.load()
    for y in range(SPAN):
        for x in range(SPAN):
            if net[y][x] < 0.9: px[x, y] = rgb("544e4c") + (255,)
            elif net[y][x] < 1.8: px[x, y] = rgb("847c74") + (255,)
    rock = o.ground("rock", rock); o.edge("rock", raised_rim(["544c48", "645a54"], "8c847c", "302826", 5, 2, 1, 6, wet=False)); root = art("aa.......\n.abb....a\n..abbbaa.\n...cccbb.\n.......cc", {"a": "a47c54", "b": "84603f", "c": "3c2a20"}); mould = scatter(blots(("54462f", "5a4c34", "605238"), 5, 9), [root, root.transpose(Image.FLIP_LEFT_RIGHT), root.transpose(Image.ROTATE_90)], 7, 6, 17); mould = o.ground("roots", scatter(mould, [art("aa\n.a", {"a": "6c7c44"}), art("a", {"a": "80904c"})], 22, 8, 7)); o.edge("roots", soft_rim(mould, soil, 6))
    n = noise(SPAN, 10, 4); strip = empty(SPAN, 16); px = strip.load(); swing = waves(5, 2)
    for x in range(SPAN):
        for y in range(16):
            top = 2 + swing[x]; v = n[y * 2][x]
            if y == top: px[x, y] = rgb("4c3426") + (255,)
            elif y > top: px[x, y] = rgb("543a2a" if y > 12 + (x // 5 % 2) else "a67c56" if v > 0.6 else "926a49" if v > 0.42 else "7e5a3e") + (255,)
    o.ground("track", empty(colour="7e5a3e")); o.edge("track", Rim([(16, strip)], wave=0, radius=11)); pool = o.ground("pool", ripples(blots(("3c5c68", "42646e", "486c76"), 5, 7), "8cb8b8", 16, 3, "345460")); o.edge("pool", bank_rim(("6c4c38", "543a2c", "3c281e"), "a07c58", seed=6, shadow=0.75))
    earth = ramp("2c1c16", "543a2a", "7c5a40", "a07c58", "bc986c", low=0.1, high=0.9); top, rim, front, ends = cave_wall(Blocks("General", "DiglettsCave"), lambda i: recolour(i, earth)); two = lambda i: over_rows(recolour(i, tone(1, 1.06)), recolour(i, tone(1, 0.84))); o.wall("earth", top, rim, two(front), [two(e) for e in ends])
    several(o, "hill", [molehill(seed=s) for s in (1, 4)], True); several(o, "hole", [hole(), shifted(hole().crop((1, 4, 15, 14)).resize((9, 7), Image.NEAREST), [(4, 6)])[0]]); o.thing("gate", glowing(mine_gate(), colours=["f8d070", "fffbe0"]), 1, flags="#....#"); grey = ("443c3a", "6c625c", "948a7e", "bcb0a0"); several(o, "stone", [boulder(14, 12, grey, "241e1e", s) for s in (4, 7)], True); o.thing("boulder", boulder(28, 24, grey, "241e1e", 9), 1)
    m = Blocks("General", "Mossgate"); o.thing("root", without(m.grid([[0x376, 0x377]]), meadow(m))); gem = lambda c, s: glowing(crystal(c, s, 16, 16), 0.62); gold, blue = ("6c4410", "c08c28", "f0cc58", "fffbd0"), ("204c6c", "4490b8", "90d4ec", "f0fcff"); several(o, "gem", [gem(c, s) for c in (gold, blue) for s in SHARDS[:2]]); o.thing("geode", glowing(crystal(gold, BIG_SPIKES, 32, 48), 0.62), 1)
    several(o, "bone", shifted(recolour(BONE, tone(0.7, 0.85)), [(2, 5), (4, 8)])); fungus = ("6c3424", "a85c3c", "d49468", "f0cca0"); several(o, "fungus", [stand(mushroom(fungus, "f8e8d0", ("8c7c68", "bcac90", "e0d4b8"), "2c1c18", n, n), 1, 1, 60, 12) for n in (12, 9)]); o.thing("lamp", glowing(lantern(("4c3828", "745640", "9c7c5c", "c4a47c"), "f8d070", "241812"), colours=["f8d070", "fffadc"])); o.thing("skeleton", recolour(stand(skeleton()), tone(0.8, 0.88)), 1)


@arena()
def cliffs(o):
    b = Blocks("General", "Hollowbrook"); turf = lambda i: recolour(i, tone(0.62, 0.86, tint="88a464", amount=0.3)); grass = o.ground("grass", turf(meadow(b)))
    heath = flower_bed([("a4749c", "c49cb8"), ("8c6c98", "b094bc")], ("5c7048", "64784c", "7c9058"), 4, 6, gap=5); heath = o.ground("heath", heath); o.edge("heath", Rim([(1, None), (2, mix(mean(grass), mean(heath), 0.5)), (1, 0.88)], wave=2, seed=4)); path = o.ground("path", fit_ramp(b.grid([[0xDC, 0xDC], [0xDC, 0xDC]]), "8c7a58", "9c8a66", "a89672")); o.edge("path", path_rim(path, grass, 2, 0.84, 2))
    slab_ = blots(("8a8a80", "90908a", "969690"), 5, 5); net = cracks(SPAN, 3, 9); px = slab_.load()
    for y in range(SPAN):
        for x in range(SPAN):
            if net[y][x] < 0.9: px[x, y] = rgb("74746c") + (255,)
            elif net[y][x] < 1.8: px[x, y] = rgb("a4a49a") + (255,)
    ledge = o.ground("ledge", scatter(slab_, [art("aa\n.a", {"a": "8ca070"})], 9, 4, 14)); o.edge("ledge", raised_rim(["6c6c64", "7c7c72"], "b0b0a4", "44463e", 5, 3, 1, 7, wet=False)); chalk = ("7c7868", "948f7c", "a8a38e", "bab59e"); drop = rock_front(chalk, "545040", 7, 12).crop((0, 0, 64, 10))
    sea = o.ground("sea", recolour(b.moving(0x12B), tone(0.6, 0.78, tint="2c6c94", amount=0.25))); o.edge("sea", [Rim(n=[(1, None), (1, "b0c47c"), (10, drop), (1 + s, "c8e0ec"), (1, 0.8)], w=[(1, None), (1, "a4b874"), (3, list(chalk[:3])), (1, "c8e0ec")], e=[(1, None), (1, "8ca060"), (2, list(chalk[:2])), (1, "a8c8dc")], s_=[(1, None), (1, "b0c47c"), (1, "5c6c48")], seed=5, radius=8) for s in (0, 0, 1, 1, 2, 1, 1, 0)])
    lawn = turf(meadow(b)); o.wall("chalk", recolour(lawn, tone(1, 1.08)), Rim(n=[(1, "4c5c38"), (1, "bccc88")], w=[(1, "4c5c38"), (1, "a8bc78")], e=[(1, "4c5c38"), (1, "7c9058")], s_=[(1, "bccc88")], wave=1, radius=9, seed=6), rock_front(chalk, "5c5848", 3, 32, ("4c6434", "84a058")))
    o.thing("lighthouse", glowing(lighthouse(), colours=["ffe890", "fffbe0"]), 2, flags=".##. ####"); o.thing("windmill", [windmill(p) for p in range(PHASES)], 2, flags="..##.. .####."); o.thing("windsock", [windsock(p) for p in range(PHASES)], 1, flags="#.."); o.thing("nests", gulls_rock(), 1); grey = ("6c6c74", "94948f", "b8b4a4", "d8d4c0"); several(o, "stone", [boulder(14, 12, grey, "2c2c34", s) for s in (4, 7)], True); o.thing("boulder", boulder(28, 24, grey, "2c2c34", 9), 1)
    o.thing("bush", turf(b.grid([[0x05]], "top"))); o.thing("bench", b.grid([[0x37A, 0x381]], "top")); o.thing("sign", b.grid([[0x03]], "top")); o.thing("fence", b.grid([[0xDE]], "top")); o.thing("wind_nest", nest(("4c4844", "746c60", "9c9080", "c8bca4"), "24242c", ("5c94bc", "a8d4ec", "f0fcff")), 2)
    several(o, "tuft", tufts("5c7440", "a8bc78")); several(o, "flower", [bloom(b, "6c74b0", "a4b0e0", "f4f4ff"), bloom(b, "b89c40", "f0dc80", "fffce0")]); pine = ("2c4838", "44684c", "648c5c", "8cac74"); lean = over(form(mask(46, 44, ("p", (8, 43), (15, 43), (20, 30), (30, 14), (26, 12), (16, 27)), ("l", 3, (19, 28), (11, 22))), ("44342c", "6c5444", "947860"), "241c1c", 3), form(mask(46, 44, ("o", 14, 5, 44, 17), ("o", 26, 0, 46, 11), ("o", 1, 16, 21, 25), ("o", 20, 14, 38, 22)), pine, "1c2c28", 6)); o.thing("pine", stand(lean, 3, 3, 80, 34), 1, flags="#..")


@arena()
def crystal_field(o):
    spark = [art("a", {"a": "8c80b0"}), art("a", {"a": "4c4068"}), art(".a.\naba\n.a.", {"a": "6c5c90", "b": "a89cd0"})]; sand = o.ground("sand", scatter(blots(("5a4c78", "60527e", "665884"), 4, 6), [art("aaa", {"a": "544670"}), art("aa..\n..aa", {"a": "6e608e"}), *spark[:2]], 34, 5, 7), [scatter(blots(("5a4c78", "60527e", "665884"), 4, 6), spark, 26, 8, 8)])
    rose = o.ground("rose", scatter(blots(("8a6488", "906a8e", "967094"), 5, 9), [art("ab\nb.", {"a": "b08cac", "b": "7c587c"}), art("a", {"a": "a884a4"})], 30, 4, 7)); o.edge("rose", Rim(n=[(1, None), (1, "a884a4")], s_=[(1, None), (1, "604468")], w=[(1, None), (1, "a07c9c")], wave=2, seed=4))
    shine = streaks("38406c", "4c5888", "30365c", 5, 7); r = random.Random(4); stars = [(r.randrange(SPAN), r.randrange(SPAN), r.randrange(PHASES), r.random() < 0.35) for _ in range(20)]; frames = []
    for p in range(PHASES):
        im = shine.copy(); px = im.load()
        for x, y, start, large in stars:
            v = 0.55 + 0.35 * math.sin(math.tau * (p + start) / PHASES); px[x, y] = mix(px[x, y], "f0ecff", v) + (255,)
            if large:
                for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1)): q = (x + i) % SPAN, (y + j) % SPAN; px[q] = mix(px[q], "b0a8f0", v * 0.6) + (255,)
        frames.append(glowing(im))
    o.ground("mirror", frames); o.edge("mirror", Rim([(1, None), (1, "302848"), (1, "a8a0e0"), (1, "505c94")], seed=5, wave=1, radius=12)); net = cracks(SPAN, 5, 8); bed = blots(("4c5684", "525c8a", "586290"), 5, 5); px = bed.load(); n = noise(SPAN, 7, 3)
    for y in range(SPAN):
        for x in range(SPAN):
            if net[y][x] < 0.9: px[x, y] = rgb("3c4470") + (255,)
            elif net[y][x] < 1.9: px[x, y] = rgb("707cac" if n[y][x] > 0.5 else "646ea0") + (255,)
    bed = o.ground("bed", bed); o.edge("bed", raised_rim(["3c4470", "485080"], "8c98c4", "24284a", 3, 3, 1, 5, wet=False)); lines = []
    for p in range(PHASES):
        im = empty(SPAN, 16); px = im.load()
        for x in range(SPAN):
            pulse = max(0.0, math.sin(math.tau * (x / 32 - p / PHASES))) ** 2
            for y in range(4, 16): px[x, y] = rgb("443a60") + (255,)
            px[x, 4] = rgb("342a4c") + (255,); px[x, 7] = mix("7c60b0", "e8c8ff", pulse) + (254,); px[x, 8] = mix("543f80", "a07cd8", pulse) + (254,)
            if x % 16 in (7, 8): px[x, 13] = px[x, 14] = mix("6c50a0", "d8b0ff", 0.4) + (254,)
        lines.append(im)
    o.ground("line", empty(colour="443a60")); o.edge("line", [Rim([(16, im)], wave=0, radius=10) for im in lines]); r = random.Random(9); dark = blots(("141028", "181430", "1e1838"), 3, 7, 2); deep = []
    dust = [(r.randrange(SPAN), r.randrange(SPAN), r.choice(("6c64a0", "9c94cc", "c8b0e0")), r.randrange(PHASES)) for _ in range(30)]
    for p in range(PHASES):
        im = dark.copy(); px = im.load()
        for x, y, c, start in dust: px[x, y] = mix(px[x, y], c, 0.75 + 0.2 * math.sin(math.tau * (p + start) / PHASES)) + (254,)
        deep.append(im)
    o.ground("rift", deep); o.edge("rift", Rim(n=[(1, None), (1, "8c80b0"), (6, rock_front(("342a4c", "443860", "544874"), "241c38", 5, 12).crop((0, 0, 64, 6))), (2, 0.6)], w=[(1, None), (1, "8c80b0"), (3, ["443860", "342a4c"])], s_=[(1, None), (1, "8c80b0"), (1, "342a4c")], wave=1, radius=7, seed=6))
    violet, rosy, ice = ("48287c", "8454c0", "c49cf0", "f8ecff"), ("742c64", "c05c9c", "f0a4cc", "fff0f8"), ("245c84", "4ca4cc", "a4e4f4", "f4ffff"); kinds = (violet, rosy, ice)
    several(o, "spikes", [glowing(crystal(c, [(5, 21, 6, 14, -2), (11, 22, 6, 11, 2), (8, 23, 6, 17, 0)]), 0.6) for c in kinds], True)
    for i, c in enumerate(kinds): o.thing(f"cluster_{i + 1}", glowing(crystal(c, BIG_SPIKES, 32, 48), 0.6), 1)
    several(o, "shard", [glowing(crystal(kinds[i], s, 16, 16), 0.6) for i, s in enumerate(SHARDS)])
    for i, c in enumerate((violet, ice)): o.thing(f"floating_{i + 1}", [glowing(floating(p, c), 0.55) for p in range(PHASES)], 1)
    o.thing("giant", glowing(on_canvas(crystal(violet, [(18, 92, 18, 52, -8), (50, 94, 20, 44, 9), (26, 104, 16, 34, -4), (34, 108, 28, 100, 0), (46, 110, 14, 30, 4)], 68, 112), 5, 7), 0.6), 2, flags="##### .####"); stone = ("342a4c", "544874", "7c70a0", "a89cc4"); several(o, "stone", [boulder(14, 12, stone, "1c1630", s) for s in (4, 7)], True); o.thing("boulder", boulder(28, 24, stone, "1c1630", 9), 1)
    star = form(mask(46, 34, ("p", (4, 16), (14, 4), (32, 2), (43, 12), (44, 25), (34, 33), (12, 33), (2, 26))), ("2c2838", "48425c", "6c6484", "948cac"), "141020", 10, facets=16, seed=5); star = glowing(dots(star, [(14, 12, 2), (27, 9, 1.5), (34, 20, 2), (20, 24, 1.5), (10, 22, 1)], "c0f0ff"), colours=["c0f0ff"]); o.thing("meteor", stand(star, 3, 3, 90, 46), 1)


@arena()
def honey_grove(o):
    b = Blocks("GeneralAutumn", "Hollowbrook"); g = Blocks("General", "Hollowbrook"); f = lambda i: recolour(i, tone(0.72, 0.86)); base = recolour(meadow(b), tone(0.62, 0.82, tint="a89448", amount=0.2)); lawn = o.ground("lawn", base)
    clover = o.ground("clover", flower_bed([("b888a0", "d8b0c0"), ("b8b498", "d0c890")], ("5c7040", "647a46", "7c9454"), 6, 5, gap=6)); o.edge("clover", Rim([(1, None), (2, mix(mean(lawn), mean(clover), 0.5)), (1, 0.88)], wave=2, seed=5)); leaf = [art("aab\n.ab", {"a": "b8743c", "b": "8c4c2c"}), art(".a\naab", {"a": "a85c34", "b": "7c4028"}), art("ab\nb.", {"a": "c89448", "b": "94602c"})]; litter = o.ground("litter", scatter(recolour(base, tone(0.9, 0.84, tint="8c6438", amount=0.35)), leaf * 2, 34, 4, 7)); o.edge("litter", soft_rim(litter, lawn, 6))
    path = o.ground("path", fit_ramp(b.grid([[0xDC, 0xDC], [0xDC, 0xDC]]), "84684a", "947856", "a08462")); o.edge("path", path_rim(path, lawn, 2, 0.84, 2)); honey = molten(("9c6a20", "a67226", "b07c2c", "ba8834", "c6963e"), 6, cells=3); gleam = [art("aaa..\n...aa", {"a": "ecc878"}), art("aa", {"a": "ecc878"})]; honey = [scatter(im, gleam, 8, 7, 14) for im in honey]; o.ground("honey", honey); o.edge("honey", Rim(n=[(1, None), (1, "6c4414"), (1, "ecc060"), (1, 0.88)], s_=[(1, None), (1, "6c4414"), (2, "845418"), (1, "dcae50")], wave=2, seed=8))
    for i, (c, fr, s) in enumerate(((("4c4c24", "6c6c2c", "94903c", "c0b858"), ("8c2820", "d04c38", "f4a088"), 1), (("5c3c20", "8c5c2c", "bc8840", "dcb464"), ("7c5c1c", "e8c848", "fff0a8"), 5), (("5c2c20", "8c4830", "b87048", "d8a070"), ("5c2040", "a04870", "d890b0"), 9))): o.thing(f"tree_{i + 1}", f(fruit_tree(c, fr, seed=s)), 1, flags=".#.")
    several(o, "box", [f(hive_box(c)) for c in (("5c7ca0", "84a4c0", "b0c8d8", "d4e4ec"), ("a88434", "d0b058", "e8d488", "f8ecb8"), ("8c8c84", "b4b4a8", "d4d4c8", "f0f0e8"))], True); o.thing("skep", f(skep()), 1); o.thing("pot", f(honey_pot())); o.thing("scarecrow", f(scarecrow()), 1, flags=".#."); o.thing("hive", glowing(great_hive(), colours=["ffe478"]), 2, flags="##### #####")
    o.thing("barrow", stand(recolour(own_picture("barrow"), tone(0.85, 0.9)), 2, 2, 70, 28, 0), 1); o.thing("fence", f(b.grid([[0xDE]], "top"))); o.thing("bush", f(b.grid([[0x05]], "top"))); o.thing("logs", f(b.grid([[0x37B, 0x382]], "top"))); o.thing("pumpkin", f(b.grid([[0x389]], "top"))); o.thing("barrel", f(b.grid([[0x388]], "top")))
    several(o, "leaf", [f(b.grid([[m]], "top")) for m in (0x38B, 0x38C, 0x38D)]); several(o, "flower", [bloom(g, "a06c1c", "e8b848", "fff4c0"), bloom(g, "8c4c64", "d08ca0", "fce0e8")]); several(o, "tuft", tufts("6c5c2c", "b8a458"))


@arena()
def quarry(o):
    crumb = [art(".aa\nabb\n.cc", {"a": "aca08c", "b": "988c7a", "c": "746a5c"}), art("ab\ncc", {"a": "a89c88", "b": "948876", "c": "746a5c"}), art("a", {"a": "7c7262"})]; floor = blots(("8a7f6e", "908574", "968b7a"), 5, 4); stone = o.ground("stone", scatter(floor, crumb, 24, 7, 8), [scatter(floor, crumb, 60, 9, 5)])
    sand = o.ground("sand", scatter(blots(("9c8258", "a2885e", "a88e64"), 4, 8), [art("aaa", {"a": "907850"}), art("aa..\n..aa", {"a": "b49a70"})], 24, 5, 8)); o.edge("sand", path_rim(sand, stone, 3, 0.86, 2)); gravel = o.ground("gravel", scatter(blots(("766c5e", "7c7264"), 6, 6), [art("aa\nab", {"a": "988c7a", "b": "5c5448"}), art("a\nb", {"a": "8c8070", "b": "5c5448"}), art("aab\n.bb", {"a": "a49884", "b": "645a4e"})], 120, 6, 3)); o.edge("gravel", Rim([(1, None), (1, "5c5448"), (1, 0.92)], wave=2, seed=4))
    net = cracks(SPAN, 4, 6); seam = blots(("665a54", "6c605a", "726660"), 5, 6); px = seam.load(); vein = noise(SPAN, 5, 3)
    for y in range(SPAN):
        for x in range(SPAN):
            if net[y][x] < 1.1: px[x, y] = rgb("b8803c" if vein[y][x] > 0.52 else "4c423e") + (255,)
            elif net[y][x] < 1.9 and vein[y][x] > 0.6: px[x, y] = rgb("e4b468") + (255,)
    seam = o.ground("ore", seam); o.edge("ore", raised_rim(["4c423e", "5a4e48"], "948678", "2c2624", 5, 2, 1, 6, wet=False)); strip = empty(SPAN, 16); px = strip.load(); r = random.Random(8)
    for x in range(SPAN):
        for y in range(2, 16):
            c = rgb(r.choice(("6c6256", "70665a", "766c5e", "645a4e"))); tie = x % 12; c = rgb("3c2c24" if tie in (0, 6) else "6c4c38") if y > 3 and tie < 7 else c; c = rgb({7: "2c3040", 8: "c0ccd4", 9: "8494a4", 10: "3c4454"}[y]) if y in (7, 8, 9, 10) else c; px[x, y] = c + (255,)
        px[x, 2 + (x * 5 % 7 == 0)] = rgb("544a40") + (255,)
    o.ground("rails", empty(colour="6c6256")); o.edge("rails", Rim([(16, strip)], wave=0, radius=11)); rock = ("5c5044", "7c6e5e", "9c8c78", "b8a892"); drop = rock_front(rock, "3c342c", 7, 12, layers=6).crop((0, 0, 64, 10)); pit = o.ground("pit", ripples(blots(("3a7478", "407c80", "468488"), 5, 7), "8cc8c4", 16, 3, "326468")); o.edge("pit", Rim(n=[(1, None), (1, "c0b098"), (10, drop), (2, 0.72)], w=[(1, None), (1, "b0a088"), (4, list(rock[:3])), (1, 0.8)], s_=[(1, None), (1, "c0b098"), (1, "4c4238")], wave=1, seed=5, radius=8))
    top = scatter(blots(("9c907c", "a29682"), 4, 5), crumb, 16, 5, 10); o.wall("terrace", recolour(top, tone(1, 0.98)), Rim(n=[(1, "3c342c"), (2, "b8ac94")], w=[(1, "3c342c"), (1, "b0a48c")], e=[(1, "3c342c"), (2, "7c705e")], s_=[(2, "c0b49c")], wave=1, radius=5, seed=6), rock_front(rock, "3c342c", 3, 32, layers=10))
    sawn = cube(28, 24, 9); o.thing("block", stand(sawn, 2, 2, 80, 30, 0), 1); o.thing("stack", stand(over(on_canvas(sawn, 2, 3, 2, 22), on_canvas(cube(26, 22, 8), 2, 3, 4, 4)), 2, 3, 80, 30, 0), 1); o.thing("small_block", stand(cube(14, 13, 5), 1, 1, 80, 15, 0)); o.thing("cart", ore_cart(), 1); o.thing("cart_stone", ore_cart(("5c564c", "847c6c", "aaa08c", "ccc2aa")), 1); o.thing("heap", heap(("5c564c", "847c6c", "aaa08c", "ccc2aa"), "34302c"), 1); o.thing("heap_ore", heap(("5c4030", "8c643c", "b8883c", "e0b860"), "2c2018", 4), 1)
    o.thing("crane", derrick(), 1, flags="####.."); o.thing("ammonite", ammonite(), 2, flags=".##. ####"); o.thing("crate", crate()); grey = ("5c5248", "847868", "a89a86", "ccbea6"); several(o, "rock", [boulder(14, 12, grey, "2c2620", s) for s in (4, 7)], True); o.thing("boulder", boulder(28, 24, grey, "2c2620", 9), 1); o.thing("skeleton", recolour(stand(skeleton()), tone(0.8, 0.95)), 1)
    pick = art("..aaaa....\n.aabbaaa..\naa..cd.aaa\na...cd...a\n....cd....\n....cd....\n....cd....\n....cd....\n....cd....", {"a": "5c687c", "b": "a8b4c0", "c": "94684a", "d": "6c4830"}); several(o, "tool", [on_canvas(pick, 1, 1, 3, 4), on_canvas(pick.transpose(Image.ROTATE_90), 1, 1, 3, 4)]); several(o, "chip", [scatter(empty(16, 16), [art("aab\n.cc", {"a": "b0a48e", "b": "8c806e", "c": "5c5448"}), art("ab\ncc", {"a": "b0a48e", "b": "8c806e", "c": "5c5448"})], 4, s, 5, 14) for s in (2, 5)])
    several(o, "fossil", [recolour(object_picture("graphics/object_events/pics/misc/fossil.png"), tone(0.8, 0.9))]); o.thing("lamp", glowing(lantern(("4c3828", "745640", "9c7c5c", "c4a47c"), "f8d070", "241812"), colours=["f8d070", "fffadc"]))


@arena()
def haunted_tower(o):
    b = Blocks("Building", "PokemonTower"); floor = o.ground("floor", fit_ramp(b.grid([[0x282, 0x283], [0x284, 0x285]]), "36344e", "3e3a58", "464264", "504a70")); boards = o.ground("boards", plank_picture(("4c3c4c", "524254", "463648"), "30243a", "685670")); o.edge("boards", Rim([(1, "1c1628"), (1, "6c5c78"), (1, 0.8)], wave=0, radius=3))
    weave = empty(16, 16, "5a2c54"); d = ImageDraw.Draw(weave); d.polygon([(8, 3), (13, 8), (8, 13), (3, 8)], outline=rgb("6c3864") + (255,)); d.point((8, 8), fill=rgb("8c5078") + (255,)); d.point((0, 0), fill=rgb("744068") + (255,)); o.ground("carpet", weave); o.edge("carpet", Rim([(1, "1c1024"), (2, "a07c4c"), (1, "341838"), (1, 0.85)], wave=0, radius=3)); fog = [Image.blend(spread(o.pictures["floor"]), im, 0.72) for im in molten(("4c4c74", "545480", "5e5e8c", "686898", "7474a4"), 9, cells=3)]; o.ground("fog", fog); o.edge("fog", Rim([(1, None), (3, "5c5c8850"), (3, "5c5c88a0")], wave=3, seed=5, radius=14)); base = slabs(("4a5a74", "4e5e78", "52627c"), "38465c", "8ca4c0", seed=3); rune = []
    for p in range(PHASES):
        im = base.copy(); d = ImageDraw.Draw(im); c = mix("4e5e78", "a8e8f0", 0.4 + 0.25 * math.sin(math.tau * p / PHASES)) + (254,)
        for x, y in ((31, 31), (-1, -1), (63, -1), (-1, 63), (63, 63)): d.ellipse((x - 12, y - 12, x + 12, y + 12), outline=c); d.polygon([(x, y - 8), (x + 8, y), (x, y + 8), (x - 8, y)], outline=c)
        rune.append(im)
    o.ground("blessed", rune); o.edge("blessed", Rim([(1, "1c2438"), (1, "9cd8e4"), (1, "3c5068")], wave=0, radius=6)); deep = [Image.blend(empty(colour="14101f"), im, 0.35) for im in molten(("1c1830", "282344", "383260", "4c447c"), 4, cells=3)]; o.ground("abyss", deep); o.edge("abyss", Rim(n=[(1, None), (1, "7c6c98"), (4, plank_picture(("3c3048", "443650", "3e324a"), "241c30", "5c4c6c").crop((0, 0, 64, 4))), (3, 0.55)], w=[(1, None), (1, "6c5c88"), (2, "2c2438"), (1, 0.6)], s_=[(1, None), (1, "7c6c98"), (1, "241c30")], wave=2, seed=7, radius=5))
    front = empty(SPAN, 32, "54446c"); d = ImageDraw.Draw(front)
    for x in range(0, SPAN, 8): d.line((x, 5, x, 26), fill=rgb("3c3052") + (255,)); d.line((x + 1, 5, x + 1, 26), fill=rgb("6c5a88") + (255,))
    d.rectangle((0, 0, 63, 4), fill=rgb("7c6a98") + (255,)); d.line((0, 0, 63, 0), fill=rgb("a890c0") + (255,)); d.line((0, 5, 63, 5), fill=rgb("241c34") + (255,)); d.rectangle((0, 26, 63, 31), fill=rgb("3a2e4e") + (255,)); d.line((0, 26, 63, 26), fill=rgb("8472a0") + (255,)); d.line((0, 31, 63, 31), fill=rgb("18121f") + (255,)); plain = front.copy(); d.rounded_rectangle((22, 6, 41, 25), 9, fill=rgb("1c1628") + (255,)); d.rectangle((22, 16, 41, 25), fill=rgb("1c1628") + (255,)); d.rounded_rectangle((24, 8, 39, 25), 7, fill=rgb("88a8dc") + (255,)); d.rectangle((24, 17, 39, 24), fill=rgb("88a8dc") + (255,)); d.polygon([(26, 14), (31, 9), (31, 23), (26, 23)], fill=rgb("b4d0f0") + (255,)); d.line((32, 8, 32, 24), fill=rgb("1c1628") + (255,)); d.line((24, 16, 39, 16), fill=rgb("1c1628") + (255,))
    top, rim = cap("2c2440", "120e1c", "685884"); o.wall("wall", scatter(top, [art("aaa", {"a": "342a4a"}), art("a\na", {"a": "261e38"})], 20, 5, 8), rim, glowing(front, colours=["88a8dc", "b4d0f0"]), plain_ends(plain)); grey = lambda *c: ramp(*c, low=0.2, high=0.95)
    several(o, "grave", [recolour(b.one(0x291, "top"), f) for f in (grey("2c2844", "544c78", "8c80b4", "ccc0e4"), grey("2c3448", "4c5c7c", "7c90b4", "b8cce4"), grey("3c2844", "6c4870", "a478a0", "dcb4d4"))], True); o.thing("grave_gold", recolour(b.one(0x289, "top"), tone(0.85, 0.9))); o.thing("gargoyle", recolour(b.grid([[0x2C6], [0x2CF]], "top"), grey("241e38", "50486c", "8c80a8", "ccc0dc")))
    o.thing("candles", [glowing(candelabra(p), colours=["b084f0", "f0e0ff"]) for p in range(PHASES)], 1, flags="##"); o.thing("clock", tall_clock(), 1); o.thing("organ", glowing(organ(), colours=["b8f0ff"]), 2, flags="###### .####."); o.thing("urn", urn(("342c4c", "5c5080", "8c7cb0", "c0b0dc"), "181024", "d8c8a0")); o.thing("crate", recolour(crate(), tone(0.5, 0.65, tint="4c3c6c", amount=0.25)))
    web = Blocks("General", "MossgateInside"); o.thing("web", recolour(without(web.grid([[0x324, 0x325]]), meadow(web)), tone(0.4, 0.9, tint="9c98c0", amount=0.3)), solid=False); several(o, "bone", shifted(recolour(BONE, tone(0.4, 0.8)), [(2, 5)])); several(o, "crack", [art("a.......\n.aa..a..\n...aa.a.\n....a...\n.....aa.", {"a": "28243c"}).resize((16, 10)), shifted(art("..a...\n.a.a..\na...aa\n.....a", {"a": "28243c"}), [(5, 6)])[0]]); several(o, "candle", [[glowing(on_canvas(art((".a.\n.b.\nccc\nccd\nccd" if (p // 2 + i) % 2 else "a..\n.b.\nccc\nccd\nccd"), {"a": "b084f0", "b": "f0e0ff", "c": "d8d0c8", "d": "a098a8"}), 1, 1, x, y), colours=["b084f0", "f0e0ff"]) for p in range(PHASES)] for i, (x, y) in enumerate(((3, 7), (9, 5)))])


@arena()
def dragon_temple(o):
    jade = slabs(("44646a", "486a6e", "4c6e72"), "34504e", "88b0ac", 32, 16, 4); px = jade.load(); scale = art("..a..\n.a.a.\na...a\n.a.a.\n..a..", {"a": "5c8484"}); [paste(jade, scale, x, y) for x, y in ((13, 5), (45, 37))]; tiles = o.ground("tiles", jade, [scatter(slabs(("44646a", "486a6e", "4c6e72"), "34504e", "88b0ac", 32, 16, 4), [art("aa.\n.aa", {"a": "5c7c54"}), art("a", {"a": "6c8c5c"})], 14, 4, 9)])
    court = o.ground("court", slabs(("8a7c60", "908266", "96886c"), "6c6048", "c0b490", 16, 16, 7)); o.edge("court", raised_rim(["5c503c", "6a5e48"], "b8aa84", "3a3226", 3, 3, 0, 2, wet=False)); weave = empty(32, 32, "6e2c38"); d = ImageDraw.Draw(weave)
    for x, y in ((8, 8), (24, 24)): d.polygon([(x, y - 5), (x + 5, y), (x, y + 5), (x - 5, y)], outline=rgb("8c4444") + (255,)); d.point((x, y), fill=rgb("c08c50") + (255,))
    for x, y in ((24, 8), (8, 24)): d.point((x, y), fill=rgb("8c4444") + (255,)); d.point((x, y - 1), fill=rgb("7c3840") + (255,))
    o.ground("carpet", weave); o.edge("carpet", Rim([(1, "2a1418"), (2, "c09448"), (1, "4c1c28"), (1, 0.88)], wave=0, radius=2)); mist = blots(("6e8c98", "7492a0", "7c98a4"), 4, 7, 2); d = ImageDraw.Draw(mist); r = random.Random(6)
    for _ in range(8):
        x, y, w = r.randrange(SPAN), r.randrange(SPAN), r.randint(9, 15)
        for ox in (0, -SPAN):
            for oy in (0, -SPAN): d.arc((x + ox, y + oy, x + ox + w, y + oy + w * 0.7), 190, 340, fill=rgb("94b0b8") + (255,)); d.arc((x + ox + w - 4, y + oy + 2, x + ox + w + 6, y + oy + 10), 200, 340, fill=rgb("94b0b8") + (255,))
    o.ground("mist", mist); o.edge("mist", Rim([(1, None), (2, "7492a060"), (2, "7492a0b0"), (1, "94b0b8")], wave=3, seed=5, radius=14)); w = Blocks("General", "Mossgate"); o.ground("basin", recolour(w.moving(0x12B), tone(0.55, 0.8, tint="3c8c94", amount=0.35))); o.edge("basin", Rim(n=[(1, "24383a"), (3, "a8bcac"), (1, "24383a"), (2, 0.7)], w=[(1, "24383a"), (3, "94aa9c"), (1, "24383a"), (1, 0.82)], s_=[(1, "24383a"), (3, "bcd0bc"), (1, "4c6c68")], wave=0, radius=5))
    roof = empty(colour="2c6468"); d = ImageDraw.Draw(roof)
    for y in range(0, SPAN, 8):
        for x in range(0, SPAN, 8): a = x + (4 if y // 8 % 2 else 0); [d.pieslice((a + ox, y - 5, a + ox + 7, y + 6), 0, 180, fill=rgb("3c8084") + (255,), outline=rgb("1c484c") + (255,)) for ox in (0, -SPAN)]; [d.line((a + ox + 2, y, a + ox + 2, y + 3), fill=rgb("64a8a4") + (255,)) for ox in (0, -SPAN)]
    front = empty(SPAN, 32, "7c2c2c"); d = ImageDraw.Draw(front); d.rectangle((0, 0, 63, 5), fill=rgb("d0a050") + (255,)); d.line((0, 0, 63, 0), fill=rgb("f0d088") + (255,)); d.line((0, 5, 63, 5), fill=rgb("3c1818") + (255,)); [d.ellipse((x, 0, x + 6, 6), fill=rgb("3c8084") + (255,), outline=rgb("1c484c") + (255,)) for x in range(0, SPAN, 8)]
    for x in range(0, SPAN, 16): d.rectangle((x + 6, 6, x + 9, 27), fill=rgb("a44438") + (255,)); d.line((x + 6, 6, x + 6, 27), fill=rgb("cc6c54") + (255,)); d.line((x + 10, 6, x + 10, 27), fill=rgb("4c1c1c") + (255,))
    d.rectangle((0, 27, 63, 31), fill=rgb("7c8c84") + (255,)); d.line((0, 27, 63, 27), fill=rgb("a8bcac") + (255,)); d.line((0, 31, 63, 31), fill=rgb("1c2828") + (255,)); plain = front.copy()
    for x in (18, 34): d.rectangle((x - 1, 8, x + 12, 25), fill=rgb("3c1818") + (255,)); d.rectangle((x, 9, x + 11, 24), fill=rgb("e8b868") + (255,)); [d.line((x, y, x + 11, y), fill=rgb("8c5030") + (255,)) for y in (14, 19)]; [d.line((x + i, 9, x + i, 24), fill=rgb("8c5030") + (255,)) for i in (4, 8)]
    o.wall("hall", roof, Rim(n=[(1, "143438"), (3, "d0a050"), (1, "7c5c2c")], w=[(1, "143438"), (2, "b88c44"), (1, "1c484c")], s_=[(2, "5c9c98")], wave=0, radius=3), glowing(front, colours=["e8b868"]), plain_ends(plain)); stone = ("3c5c5c", "5c8480", "8cb0a4", "c4dcc8")
    o.thing("column", column(46, stone, "1c3034"), 1); o.thing("broken", column(28, stone, "1c3034", broken=True), 1); o.thing("brazier", [glowing(brazier(p), colours=["f08830", "ffd860", "fff8d0"]) for p in range(PHASES)], 1); o.thing("gong", gong(), 1, flags="#.#"); o.thing("gate", torii(("1c4c50", "34787c", "5ca8a4", "a0dcd0"), "102a2e"), 1, flags="#..#.")
    o.thing("lantern", glowing(lantern(("6c2028", "a43c38", "d46c54", "f0a884"), "f8d878", "2c1014"), colours=["f8d878", "fffadc"])); g = Blocks("Building", "PokemonLeague"); statue = g.grid([[0x240, 0x241], [0x248, 0x249]], "top"); o.thing("bamboo", stand(bamboo(), 2, 3, 70, 30, 0), 1); o.thing("urn", urn(("1c4c50", "34787c", "5ca8a4", "a0dcd0"), "102a2e", "e4bc54")); o.thing("golden", glowing(golden_dragon(), colours=["60f0d8"]), 2, flags=".####. ######"); grey = ("3c5450", "5c7c74", "8ca898", "c0d4bc"); several(o, "stone", [boulder(14, 12, grey, "1c2c2c", s) for s in (4, 7)], True)
    o.thing("bell", temple_bell(), 1, flags="###"); several(o, "leaf", shifted(art("aab\n.bb", {"a": "d88c98", "b": "a85c70"}), [(2, 3), (9, 6), (5, 10)])); several(o, "crack", [shifted(art("a......\n.aa..a.\n...aa.a\n....a..", {"a": "34504e"}), [(4, 5)])[0]]); o.thing("cherry", blossom(wide_tree(Blocks("General", "FuchsiaCity"))), 2, flags="### .#.")


@arena()
def alley(o):
    net = cracks(SPAN, 3, 12); tar = blots(("353a4c", "393e50", "3d4254"), 5, 6); px = tar.load(); n = noise(SPAN, 6, 3)
    for y in range(SPAN):
        for x in range(SPAN):
            if net[y][x] < 0.7 and n[y][x] > 0.55: px[x, y] = rgb("2a2e3e") + (255,)
    tar = scatter(tar, [art("a", {"a": "4c5268"}), art("a", {"a": "2c3040"})], 60, 4, 4); cover = tar.copy(); d = ImageDraw.Draw(cover)
    for x, y in ((24, 20), (56, 52)): d.ellipse((x - 7, y - 6, x + 7, y + 6), fill=rgb("2c3040") + (255,)); d.ellipse((x - 6, y - 5, x + 6, y + 5), fill=rgb("505870") + (255,)); [d.line((x - 4, y + i, x + 4, y + i), fill=rgb("343a4c") + (255,)) for i in (-3, -1, 1, 3)]
    asphalt = o.ground("asphalt", tar); strip = empty(SPAN, 16); px = strip.load()
    for x in range(SPAN):
        for y in range(16): px[x, y] = tar.getpixel((x, y + 16)) if y < 14 or x % 16 > 9 else rgb("8488a0") + (255,)
    o.ground("lane", tar); o.edge("lane", Rim([(16, strip)], wave=0, radius=1)); walk = o.ground("pavement", slabs(("50546a", "54586e", "585c72"), "3c4054", "8084a0", 16, 16, 5, 0.2)); o.edge("pavement", raised_rim(["3c4054", "444860"], "8c90ac", "20232f", 3, 3, 0, 4, wet=False)); yard = o.ground("yard", bricks(("4c3e4a", "50424e", "483a46"), "342a36", "806c78", 6, 16, 8)); o.edge("yard", Rim([(1, "241c28"), (1, "6c5a68"), (1, 0.88)], wave=0, radius=3)); glimmer = []; m = noise(SPAN, 2, 9)
    for p, im in enumerate(ripples(blots(("28304a", "2b334e", "2e3752"), 5, 7), "5c6c9c", 9, 3)):
        px = im.load()
        for y in range(SPAN):
            for x in range(SPAN):
                v = m[y // 2 * 2 % SPAN][(x + round(1.4 * math.sin(math.tau * (p / PHASES + y / 16)))) % SPAN]; px[x, y] = mix(mix(px[x, y], "a45c98", min(0.34, max(0.0, v - 0.58) * 1.5)), "4090a0", min(0.3, max(0.0, 0.4 - v) * 1.4)) + (255,)
        glimmer.append(glowing(im))
    o.ground("puddle", glimmer); o.edge("puddle", Rim([(1, None), (1, "20243a"), (1, "7480a8")], wave=2, seed=5, radius=12)); shine = tar.copy(); px = shine.load(); q = noise(SPAN, 2, 5)
    for y in range(SPAN):
        for x in range(SPAN): px[x, y] = mix(px[x, y], "a050a0" if q[y][x] > 0.5 else "3890a0", 0.18 + abs(q[y][x] - 0.5) * 0.5) + (254,)
    o.ground("neon", shine); o.edge("neon", Rim([(3, "7c50a030"), (3, "7c50a060"), (2, "7c50a090")], wave=2, seed=6, radius=14)); front = bricks(("5a424c", "604852", "543c46"), "34262f", "9c7c88", 7, 16, 8).crop((0, 0, 64, 32)); d = ImageDraw.Draw(front); d.rectangle((0, 0, 63, 2), fill=rgb("7c7c94") + (255,)); d.line((0, 3, 63, 3), fill=rgb("20182a") + (255,)); d.rectangle((0, 29, 63, 31), fill=rgb("241c28") + (255,)); plain = front.copy()
    def pane(x, y, w, h, c): d.rectangle((x - 1, y - 1, x + w, y + h), fill=rgb("20182a") + (255,)); d.rectangle((x, y, x + w - 1, y + h - 1), fill=rgb(c) + (255,)); d.line((x + w // 2, y, x + w // 2, y + h - 1), fill=rgb("20182a") + (255,)); d.line((x - 1, y + h + 1, x + w, y + h + 1), fill=rgb("a08c98") + (255,))
    pane(19, 6, 8, 7, "f0c870"); pane(35, 6, 8, 7, "50688c"); pane(35, 18, 8, 8, "f0c870"); d.rectangle((18, 16, 27, 28), fill=rgb("20182a") + (255,)); d.rectangle((19, 17, 26, 28), fill=rgb("5c3c3c") + (255,)); d.rectangle((20, 18, 25, 21), fill=rgb("e8a858") + (255,)); d.point((25, 24), fill=rgb("e8c878") + (255,)); top, rim = cap("2c3044", "10121c", "6c7088"); lid = art("aaaaaaaa\nabbbbbbc\nabddddbc\nabddddbc\nabbbbbbc\ncccccccc", {"a": "6c7088", "b": "484e64", "c": "1c2030", "d": "343a4e"}); o.wall("house", scatter(top, [lid, art("aaaa", {"a": "363b50"}), art("aa\naa", {"a": "242838"})], 9, 5, 17), rim, glowing(front, colours=["f0c870", "e8a858"]), plain_ends(plain))
    iron = ("343c4c", "5c687c", "8c9cac", "c4d0d8"); o.thing("lamp", glowing(street_lamp(), colours=["fffbe0"]), 1, flags="#..."); o.thing("bin", trash_can()); o.thing("hydrant", hydrant()); sack = lambda seed: form(mask(15, 14, ("p", (7, 0), (9, 3), (14, 8), (13, 14), (2, 14), (1, 8), (5, 3))), ("20222e", "343848", "50566c", "7c849c"), "0e1018", 5, facets=9, seed=seed); several(o, "sack", [stand(sack(s), 1, 1, 80, 15, 0) for s in (2, 5)], True); o.thing("crate", recolour(crate(), tone(0.55, 0.65, tint="3c4468", amount=0.2)))
    for i, (k, c) in enumerate(((9, "60e8d8"), (2, "f0d060"), (6, "f078b8"))): o.thing(f"neon_{i + 1}", glowing(neon(k, c), colours=[c]), 1)
    o.thing("vending", [glowing(vending(p), colours=["e8f8f0", "a8dcd8", "d85c50", "e8b848", "5c9c58", "8c64b0"]) for p in range(PHASES)], 1); o.thing("stall", glowing(night_stall(), colours=["ffc868", "fff4c8"]), 2, flags="##### #####"); o.thing("cat", lucky_cat(), 2, flags=".##. ####"); h = Blocks("General", "Hollowbrook"); o.thing("bench", recolour(h.grid([[0x37A, 0x381]], "top"), tone(0.5, 0.6, tint="3c4468", amount=0.2))); o.thing("barrel", barrel(("2c3c54", "44587c", "6c84a8", "a4b8d0"), "10141f"))
    several(o, "paper", [shifted(art("aab\nabb\n.bb", {"a": "a8a8b8", "b": "7c7c90"}), [(3, 5), (9, 9)])[i] for i in (0, 1)]); several(o, "can", shifted(art("abb\nacc", {"a": "c8ccd8", "b": "b05858", "c": "7c3c44"}), [(5, 7)])); several(o, "stain", [scatter(empty(16, 16), [art(".aaa.\naaaaa\n.aaa.", {"a": "2c304080"})], 2, 3, 4, 12)])


@arena()
def container_port(o):
    crack_ = art("a......\n.aa..a.\n...aa.a\n....a..", {"a": "565c66"}); concrete = o.ground("concrete", slabs(("6c727a", "70767e", "747a82"), "5a606a", "888e96", 32, 32, 6), [over(slabs(("6c727a", "70767e", "747a82"), "5a606a", "888e96", 32, 32, 6), on_canvas(crack_, 64, 64, 8, 10), on_canvas(crack_.transpose(Image.FLIP_LEFT_RIGHT), 64, 64, 44, 46))]); tread = empty(16, 16, "4c5666"); d = ImageDraw.Draw(tread)
    for y in range(0, 16, 8):
        for x in range(0, 16, 8): d.line((x + 1, y + 4, x + 4, y + 1), fill=rgb("66727f") + (255,)); d.line((x + 2, y + 5, x + 5, y + 2), fill=rgb("3a4350") + (255,)); d.line((x + 4, y + 5, x + 7, y + 8), fill=rgb("5c6876") + (255,))
    o.ground("plates", tread); o.edge("plates", Rim([(1, "2c3440"), (1, "8894a2"), (1, 0.88)], wave=0, radius=3)); zone = o.ground("zone", scatter(blots(("7c7a74", "807e78", "84827c"), 5, 8), [art("aa", {"a": "6c6a66"}), art("a", {"a": "94928a"})], 40, 5, 5)); strip = empty(SPAN, 6); d = ImageDraw.Draw(strip); d.rectangle((0, 2, 63, 4), fill=rgb("c0a044") + (255,)); [d.point((x, y), fill=mean(zone) + (255,)) for x, y in ((5, 2), (6, 2), (19, 4), (33, 3), (34, 2), (47, 4), (48, 4), (58, 2))]; o.edge("zone", Rim([(1, "60625f"), (6, strip)], wave=0, radius=4))
    o.ground("oil", scatter(blots(("403e52", "46445a", "4c4a62"), 5, 5), [art("aaaa.\n.aabb", {"a": "5c5678", "b": "5c7088"}), art("aa.\n.bb", {"a": "745c80", "b": "5c7890"})], 14, 4, 9)); o.edge("oil", Rim([(1, None), (1, "34323f"), (1, "6c6888")], wave=2, seed=4, radius=11)); track = empty(SPAN, 16); d = ImageDraw.Draw(track)
    for y, c in ((2, "5a606a"), (3, "7c828a"), (8, "2c323c"), (9, "b4bec8"), (10, "7c8894"), (11, "2c323c")): d.line((0, y, 63, y), fill=rgb(c) + (255,))
    for x in range(0, SPAN, 16): d.rectangle((x + 6, 7, x + 9, 12), fill=rgb("3c434e") + (255,)); d.line((x + 6, 9, x + 9, 9), fill=rgb("b4bec8") + (255,)); d.line((x + 6, 10, x + 9, 10), fill=rgb("7c8894") + (255,))
    o.ground("track", scatter(empty(colour="6a7078"), [art("a", {"a": "5e646c"})], 30, 2, 6)); o.edge("track", Rim([(16, track)], wave=0, radius=11)); quay = bricks(("5c6470", "646c78", "56606a"), "3c434e", "8c949e", 9, 16, 5).crop((0, 0, 64, 10)); d = ImageDraw.Draw(quay)
    for x in (12, 44): d.ellipse((x, 1, x + 7, 8), outline=rgb("1c2028") + (255,), width=2)
    o.ground("basin", ripples(blots(("2c5c78", "306480", "346a86"), 5, 7), "7cb4c8", 16, 3, "285068")); o.edge("basin", Rim(n=[(1, "343a44"), (3, "a4acb2"), (10, quay), (2, 0.7)], w=[(1, "343a44"), (3, "98a0a8"), (2, "4c545e"), (1, 0.8)], s_=[(1, "343a44"), (3, "b0b8bc"), (1, "3c434e")], wave=0, radius=3))
    paints = {"red": ("5c2428", "8c3c38", "ac5448", "cc8070"), "blue": ("24406c", "345c90", "4c78ac", "84a8d0"), "green": ("1c4840", "2c685c", "448070", "78ac98"), "sand": ("745820", "9c7c34", "bc9c50", "dcc480")}; line = "14181f"; r = random.Random(3)
    for name, (a, b_) in (("stack_red", ("red", "blue")), ("stack_blue", ("blue", "sand")), ("stack_green", ("green", "red"))):
        roof = empty(colour=paints[a][2]); d = ImageDraw.Draw(roof); [d.line((x, 0, x, 63), fill=rgb(paints[a][1]) + (255,)) for x in range(4, 64, 4)]; [d.line((x + 1, 0, x + 1, 63), fill=mix(paints[a][2], paints[a][3], 0.5) + (255,)) for x in range(4, 64, 4)]; [d.line((x, 0, x, 63), fill=rgb(line) + (255,)) for x in (0, 63)]; [d.line((0, y, 63, y), fill=mix(paints[a][1], line, 0.4) + (255,)) for y in (0, 32)]
        front = empty(SPAN, 32); paste(front, container(64, 16, paints[a], line, r.randrange(1, 9), 5), 0, 0); paste(front, container(64, 16, paints[b_], line, r.randrange(1, 9), 1), 0, 16); plain = empty(SPAN, 32)
        for x in (0, 16, 32, 48): paste(plain, container(16, 16, paints[a], line), x, 0); paste(plain, container(16, 16, paints[b_], line), x, 16)
        o.wall(name, roof, Rim(n=[(1, line), (2, paints[a][3])], w=[(1, line), (1, paints[a][3])], s_=[(1, paints[a][3])], wave=0, radius=0), front, plain_ends(plain))
    o.thing("crane", harbour_crane(), 1, flags="##.##.."); o.thing("forklift", forklift(), 1); o.thing("anchor", anchor_stone(), 1); o.thing("bollard", bollard()); o.thing("buoy", [buoy(p) for p in range(PHASES)], 1); o.thing("tug", tug_boat(), 2, flags="####### ######."); o.thing("submarine", submarine(), 2, flags="####### ######."); o.thing("crate", crate()); o.thing("crates", stand(over(on_canvas(crate(), 2, 3, 0, 32), on_canvas(crate(), 2, 3, 16, 32), on_canvas(crate(), 2, 3, 8, 17)), 2, 3, 80, 31, 0), 1)
    several(o, "barrel", [barrel(("2c4c6c", "44709c", "6c9cc4", "a8d0e8"), "182438"), barrel(("6c2c2c", "a04438", "cc6c54", "eca488"), "301820")], True); o.thing("lamp", glowing(lantern(("343c4c", "5c687c", "8c9cac", "c4d0d8"), "f8e0a0", "10131c"), colours=["f8e0a0", "fffadc"])); tyre = empty(16, 16); d = ImageDraw.Draw(tyre); d.ellipse((2, 4, 13, 13), outline=rgb("20242e") + (255,), width=3); d.arc((3, 5, 12, 12), 180, 300, fill=rgb("5c6478") + (255,)); several(o, "tyre", [tyre]); rope = empty(16, 16); d = ImageDraw.Draw(rope); [d.ellipse((8 - r_, 9 - r_ * 0.8, 7 + r_, 8 + r_ * 0.8), outline=rgb(c) + (255,)) for r_, c in ((6, "7c6444"), (5, "b89868"), (4, "7c6444"), (3, "b89868"), (2, "7c6444"))]; several(o, "rope", [rope])
    several(o, "crack", [on_canvas(crack_, 1, 1, 4, 5)]); several(o, "bolt", shifted(art("ab\nbc", {"a": "b0b8c4", "b": "7c8694", "c": "3c434e"}), [(4, 9), (10, 5)])); several(o, "gull", [on_canvas(art(".aa.....\nbab.....\n..aaaaa.\n..aaccdd\n...aac..\n...e.e..", {"a": "f0f0ec", "b": "e0a040", "c": "a8b0bc", "d": "3c434e", "e": "d08838"}), 1, 1, 4, 5)])


@arena()
def mushroom_glade(o):
    b = Blocks("General", "Mossgate"); dim = lambda sat, light, tint, amount: lambda i: recolour(i, tone(sat, light, tint=tint, amount=amount)); floor = meadow(b); moss = o.ground("moss", scatter(blots(("2c5450", "305a55", "34605a"), 5, 6), [art("a.a\n.a.", {"a": "427066"}), art("a.\n.a", {"a": "27493f"}), art("a", {"a": "5c8c78"})], 60, 4, 4), [scatter(blots(("2c5450", "305a55", "34605a"), 5, 6), [art(".a.\naba\n.a.", {"a": "8c78a8", "b": "d8c8e8"}), art("a.a\n.a.", {"a": "427066"})], 16, 7, 9)])
    glade = o.ground("glade", scatter(blots(("6c6a90", "726f98", "78759f"), 5, 5), [art("a.a\n.a.", {"a": "8a86b0"}), art("a.\n.a", {"a": "5f5c82"}), art(".a.\naba\n.a.", {"a": "a890c0", "b": "e8dcb0"})], 36, 8, 7)); o.edge("glade", Rim([(2, None), (3, mix(mean(glade), mean(moss), 0.55)), (2, mix(mean(glade), mean(moss), 0.25))], wave=2, seed=5, radius=14)); trail = o.ground("trail", scatter(blots(("786a74", "7e707a", "847680"), 5, 6), [art(".aa.\nabba\n.cc.", {"a": "a898a0", "b": "988894", "c": "5c505c"}), art("aa\ncc", {"a": "988894", "c": "5c505c"})], 18, 6, 8)); o.edge("trail", path_rim(trail, moss, 7, 0.82, 2))
    net = [cracks(SPAN, 4, 5), cracks(SPAN, 6, 11)]; web = blots(("3c3450", "423a58", "483f60"), 5, 9); px = web.load()
    for y in range(SPAN):
        for x in range(SPAN):
            if net[0][y][x] < 0.75: px[x, y] = rgb("8878a4") + (255,)
            elif net[1][y][x] < 0.5: px[x, y] = rgb("64567e") + (255,)
    o.ground("web", scatter(web, [art("a", {"a": "d8c8f0"}), art(".a.\naba\n.a.", {"a": "8878a4", "b": "e8dcfc"})], 12, 3, 12)); o.edge("web", Rim([(1, None), (2, "2c2640"), (1, "6c5c8c")], wave=2, seed=6, radius=13)); pond = [glowing(i, 0.62) for i in ripples(blots(("2c7c88", "328690", "388f98"), 5, 7), "a0e8e0", 16, 3, "286c7c")]; o.ground("pond", pond); o.edge("pond", bank_rim(("4c4c68", "3a3a54", "282840"), "8c84ac", seed=6, shadow=0.72))
    red = ("6c1c2c", "9c3040", "c44c50", "e88078"); lilac = ("3c3070", "5c4c9c", "8470c4", "b8a4ec"); teal = ("145060", "20788a", "3ca4ac", "8cdcd4"); gold = ("6c4418", "a0702c", "cc9c48", "f0cc80"); stem = ("6c6070", "a4969c", "ccc0bc"); line = "1e1426"
    for name, c, spots in (("red", red, "f8e4d8"), ("lilac", lilac, "e8dcff"), ("teal", teal, "d8fff4")): o.thing(f"giant_{name}", stand(mushroom(c, spots, stem, line, 46, 54), 3, 4, 90, 42), 1, flags=".#."); o.thing(f"tall_{name}", stand(mushroom(c, spots, stem, line, 30, 44, 0.8), 2, 3, 80, 26), 1, flags="##")
    several(o, "cap", [stand(mushroom(c, s, stem, line, 14, 14), 1, 1, 70, 13) for c, s in ((red, "f8e4d8"), (lilac, "e8dcff"), (gold, "fff0d0"))], True); o.thing("house", glowing(toadstool_house(red), colours=["f8d078"]), 2, flags=".####. .####."); o.thing("log", mushroom_log(), 1); o.thing("fern", curled_fern(), 1); o.thing("bells", glowing(bell_flower(), colours=["e8f0ff", "fff8d0"])); o.thing("fountain", [glowing(star_fountain(p), colours=["e8c050", "fff4b0"]) for p in range(PHASES)], 3, flags=".###. ##### .###.")
    mossy = ("34444c", "50646c", "78908c", "a4bcac"); several(o, "stone", [boulder(14, 12, mossy, "182028", s) for s in (3, 6)], True); o.thing("boulder", boulder(28, 24, mossy, "182028", 8), 1); o.thing("jar", glowing(lantern(("4c3828", "745640", "9c7c5c", "c4a47c"), "e8f8a0", "241812"), colours=["e8f8a0", "fffadc"]))
    several(o, "tiny", [over(*[on_canvas(mushroom(c, "fff0f0", stem, line, 7, 7), 1, 1, x, y) for c, x, y in s]) for s in (((red, 2, 4), (gold, 8, 7)), ((lilac, 5, 3), (teal, 9, 8), (lilac, 1, 9)))]); several(o, "clover", shifted(art(".a.a.\naabaa\n.aba.\n..c..", {"a": "4c9070", "b": "88c8a0", "c": "346850"}), [(2, 3), (8, 8)])); several(o, "tuft", tufts("24484a", "5c9484"))
    several(o, "spark", [[glowing(on_canvas(art((".a.\naba\n.a." if (p + i * 3) % 8 < 4 else "...\n.a.\n..."), {"a": "a8dcd8", "b": "f4fff8"}), 1, 1, x, y)) for p in range(PHASES)] for i, (x, y) in enumerate(((3, 4), (9, 9)))])


# --- weather, mist and clouds ----------------------------------------------------------------------------------------------------

def air():
    folder = HERE + "/assets/world/"; os.makedirs(folder, exist_ok=True)
    def veil(name, cells, seed, octaves, steps, start, stretch=1):
        n = noise(256, cells, seed, octaves); im = Image.new("RGBA", (256, 256)); px = im.load(); bayer = (0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5)
        for y in range(256):
            for x in range(256):
                v = max(0.0, (n[y * stretch % 256][x] - start) / (1 - start)) * 1.7 * steps; px[x, y] = (255, 255, 255, min(255, round(255 * min(steps, int(v + (bayer[(y % 4) * 4 + x % 4] + 0.5) / 16)) / steps)))
        im.save(folder + name + ".png")
    veil("mist", 4, 3, 3, 5, 0.3, 2)
    n = noise(256, 3, 8, 3); im = Image.new("RGBA", (256, 256)); px = im.load(); level = sorted(v for r in n for v in r)[int(65536 * 0.64)]
    for y in range(256):
        for x in range(256): px[x, y] = (255, 255, 255, 255 if n[y][x] > level + 0.008 or (n[y][x] > level - 0.008 and (x + y) % 2) else 0)
    im.save(folder + "clouds.png")
    def flakes(name, frames, colours, scale=1): ims = [art(f, colours) for f in frames]; w, h = ims[0].size; s = Image.new("RGBA", (w * len(ims), h)); [s.paste(i, (n * w, 0)) for n, i in enumerate(ims)]; s.save(folder + name + ".png")
    flakes("spark", [".b.\nbab\n.b.", "...\n.a.\n...", ".b.\nbab\n.b.", "...\n.b.\n..."], {"a": "ffe08a", "b": "f0702c"})
    flakes("bolt", ["..a..\n.ab..\nabbba\n..ba.\n..a..", ".....\n..b..\n.bab.\n..b..\n.....", "a...a\n.b.b.\n..b..\n.b.b.\na...a", ".....\n.....\n..b..\n.....\n....."], {"a": "f8d040", "b": "fffbd0"})
    flakes("gull", ["aa.....aa\nbbaa.aabb\n...aca...\n....a....", ".........\naaaa.aaaa\nb..aca..b\n....a....", ".........\n...aca...\n.aabbbaa.\naab...baa", ".........\naaaa.aaaa\nb..aca..b\n....a...."], {"a": "f4f8fc", "b": "8c98a8", "c": "e8a040"})
    flakes("sand", ["aabbb..", "..abb.a"], {"a": "ecd0a0", "b": "d8b480"})
    flakes("firefly", [".....\n.....\n..a..\n.....\n.....", ".....\n..b..\n.bab.\n..b..\n.....", ".ccc.\ncbbbc\ncbabc\ncbbbc\n.ccc.", ".....\n..b..\n.bab.\n..b..\n.....", ".....\n.....\n..a..\n.....\n.....", ".....\n.....\n.....\n.....\n....."], {"a": "fcffc8", "b": "dcf080c0", "c": "b8e05050"})
    flakes("petal", [".aa.\nabba\n.ba.", "..aa\n.aba\n.ba.", "....\naabb\n.aa.", "aa..\naba.\n.ab."], {"a": "f09cb4", "b": "fcd4dc"})
    flakes("wind", ["....aaaaaaaaaa....", "..aaaa..aaaaaaaaa.", "aaaaaaaaaa....aaaa", "...aaaaaaaaaaaaa.."], {"a": "ffffffb0"})
    flakes("snow", [".a.\naba\n.a.", "aa.\naa.\n...", "...\n.a.\n..."], {"a": "e4f0fc", "b": "ffffff"})
    flakes("hail", [".aaa.\nabbba\nabbbc\nabbcc\n.ccc.", ".....\n.aa..\n.abc.\n..cc.\n....."], {"a": "d4e8f8", "b": "ffffff", "c": "6c8cb8"})
    flakes("rain", ["...a\n...a\n..b.\n..b.\n..b.\n.b..\n.b..\na...\na..."], {"a": "a8c4e480", "b": "c4dcf4c0"})
    flakes("ash", ["ab\nba", ".a\na.", "a.\n.."], {"a": "a49c9c", "b": "746c70"})
    flakes("leaf", ["..aab\n.abbc\nabbc.\n.c...", ".....\naabbc\n.bbc.\n.....", "baa..\ncbba.\n.cbba\n...c.", "..c..\n.bbc.\naabbc\n....."], {"a": "a4d468", "b": "68a848", "c": "3c7038"})
    flakes("leaf_red", ["..aab\n.abbc\nabbc.\n.c...", ".....\naabbc\n.bbc.\n.....", "baa..\ncbba.\n.cbba\n...c.", "..c..\n.bbc.\naabbc\n....."], {"a": "f4c45c", "b": "dc7c34", "c": "9c4428"})
    flakes("spore", [".b.\nbab\n.b.", "...\n.a.\n...", ".b.\nbab\n.b.", "bbb\nbab\nbbb"], {"a": "f0fce0", "b": "a0e8c880"})
    flakes("mote", [".a.\naba\n.a.", "...\n.b.\n...", "...\n.a.\n...", "...\n.b.\n..."], {"a": "d09cf0", "b": "fbe8ff"})
    flakes("wisp", ["..a..\n.aba.\n.bcb.\nabcba\n.aba.", ".a...\n.aba.\nabcb.\n.bcba\n.aba.", "...a.\n.aba.\n.bcba\nabcb.\n.aba.", "..a..\n.aba.\n.bcb.\nabcba\n..a.."], {"a": "5078d880", "b": "80b8f8d0", "c": "f0fcff"})
    flakes("bubble", [".aa.\na.ba\na..a\n.aa.", ".aa.\nab.a\na..a\n.aa."], {"a": "c8a0e0", "b": "f8ecff"})
    flakes("dragonfly", ["cc...cc..\n.ccbcc...\naaabbaaad\n..cbbcc..\n.cc..cc..", ".........\n...bcc...\naaabbaaad\n..ccbc...\n........."], {"a": "3c8ca0", "b": "2c5c74", "c": "e0f4fcb0", "d": "1c3444"})
    flakes("steam", [".aaa..\naaaaa.\n.aaaaa\n..aaa.", "..aa..\n.aaaa.\naaaaaa\n.aaaa."], {"a": "f0f4f850"})


def main():
    q = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); q.add_argument("only", nargs="*"); q.add_argument("--source", default=places.SOURCE); a = q.parse_args()
    open_source(a.source.replace("\\", "/").rstrip("/"))
    import arena_third
    for name, (make, seasons) in {**ARENAS, **arena_third.ARENAS}.items():
        if a.only and name not in a.only: continue
        book = Book(name, seasons)
        for s in range(seasons): book.begin(s); make(book)
        print(book.write())
    if not a.only or "air" in a.only: air()
    import import_assets; known = HERE + "/tools/imported.json"
    if not a.only and os.path.exists(known): table = {w: v for w, v in json.load(open(known, encoding="utf-8")).items() if w not in {u[0] for u in used}}; json.dump(table, open(known, "w", encoding="utf-8", newline="\n"), indent=1, ensure_ascii=False)
    import_assets.used[:] = sorted(used); import_assets.credits()


if __name__ == "__main__":
    main()
