"""Pixel tools for tools/arena_tiles.py: takes blocks out of the sources, cuts, recolours and draws them, and writes a sheet and
a tile book (src/world/tile_book.gd) for each arena. The sources are only read.

A picture is a PIL image in RGBA. A list of eight pictures moves."""
import colorsys, math, os, random, sys, tempfile
sys.dont_write_bytecode = True
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))).replace("\\", "/")
OUT = HERE + "/assets/arenas/"
T, SPAN, PHASES, COLUMNS = 16, 64, 8, 32                                # pixels of a tile, of a pattern; pictures of a moving tile; tiles per row of a sheet
SOLID, WET = 1, 2
used = set()                                                            # files in the sources, for CREDITS.md
k = kit = SOURCE = None


def open_source(source):
    """Has to come before everything else. The three tilesets of our own are built anew each time, in tools/.cache."""
    global k, kit, SOURCE
    SOURCE = source; tempfile.tempdir = HERE + "/tools/.cache"; os.makedirs(tempfile.tempdir, exist_ok=True); os.environ["TILESET_SOURCE"] = source; sys.path.insert(0, HERE + "/tools/own_tilesets")
    import mapkit, tilesetkit, make_hollowbrook_tileset, make_mossgate_tileset, make_mossgate_inside_tileset
    k, kit = mapkit, tilesetkit
    for name, make in (("Hollowbrook", make_hollowbrook_tileset), ("Mossgate", make_mossgate_tileset), ("MossgateInside", make_mossgate_inside_tileset)):
        folder = f"{tempfile.tempdir}/tilesets/{name}"; make.build(folder); k.OWN["gTileset_" + name] = folder


# --- taking over ---------------------------------------------------------------------------------------------------------------

class Blocks:
    """The blocks of a primary and a secondary tileset. all: as in the game, low: the lower layer, top: only the upper one, which is mostly cut out already."""
    def __init__(s, primary, secondary, colours=None):
        s.pair = k.Pair("gTileset_" + primary, "gTileset_" + secondary); s.known = {}; s.pals = [list(p) for p in s.pair.pals]
        for n, p in (colours or {}).items(): s.pals[n] = p
        for q in (s.pair.P, s.pair.Q): q["name"] in k.OWN or used.add(("Kacheln", q["dir"].replace("\\", "/").replace(SOURCE + "/", "")))

    def one(s, m, part="all"):
        if (m, part) in s.known: return s.known[m, part].copy()
        im = Image.new("RGBA", (T, T)); px = im.load()
        for j, e in enumerate(kit.entries(s.pair, m)):
            if (part == "low" and j >= 4) or (part == "top" and j < 4) or (e >> 12) >= len(s.pals): continue
            g, pal = kit.pixels(s.pair, e), s.pals[e >> 12]
            for y in range(8):
                for x in range(8):
                    if g[y][x] and g[y][x] < len(pal): px[(j & 1) * 8 + x, (j >> 1 & 1) * 8 + y] = tuple(pal[g[y][x]]) + (255,)
        s.known[m, part] = im; return im.copy()

    def moving(s, m, part="all"):
        """Eight pictures of a block with the moving water, sand water edge or flower tiles of the games."""
        q = s.pair.P; whole, known, out = q["img"], s.known, []
        for p in range(PHASES):
            im = whole.copy()
            for folder, first, frames in (("water_current_landwatersedge", 416, 8), ("sandwatersedge", 464, 8), ("flower", 508, 5)):
                f = SOURCE + f"/data/tilesets/primary/general/anim/{folder}/{(0, 1, 2, 3, 4, 3, 2, 1)[p] if frames == 5 else p}.png"
                if os.path.exists(f):
                    new = Image.open(f); new.load()
                    for i in range(new.width // 8 * (new.height // 8)): c = new.width // 8; j = first + i; im.paste(new.crop((i % c * 8, i // c * 8, i % c * 8 + 8, i // c * 8 + 8)), (j % 16 * 8, j // 16 * 8))
            q["img"], s.known = im, {}; out.append(s.one(m, part))
        q["img"], s.known = whole, known; return out

    def grid(s, rows, part="all"):
        """Several blocks as one picture. None stays empty; (block, part) for a single other part."""
        im = Image.new("RGBA", (max(map(len, rows)) * T, len(rows) * T))
        for y, r in enumerate(rows):
            for x, m in enumerate(r):
                if m is not None: im.paste(s.one(*m) if isinstance(m, tuple) else s.one(m, part), (x * T, y * T))
        return im


def own_picture(name):
    """A drawing of tools/own_tilesets/mossgate_art.py with the colours of its props, on 32 x 32."""
    import mossgate_art
    rows = getattr(mossgate_art, name)(); im = Image.new("RGBA", (32, 32)); px = im.load()
    for y, row in enumerate(rows, 32 - len(rows)):
        for x, v in enumerate(row):
            if v: px[x, y] = tuple(mossgate_art.PROPS[v]) + (255,)
    return im


def object_picture(rel, palette=None, frame=None):
    """A picture of the sources that is stored with colour numbers. frame: (x, y, w, h)."""
    im = Image.open(SOURCE + "/" + rel); im.load(); used.add(("Gegenstände in den Arenen", rel))
    if im.mode != "P": im = im.convert("P")
    flat = im.getpalette(); pal = [tuple(flat[i:i + 3]) for i in range(0, len(flat), 3)]
    if palette: pal = [tuple(map(int, l.split()[:3])) for l in open(SOURCE + "/" + palette).read().replace("\r", "").split("\n")[3:19] if l.strip()]
    if frame: im = im.crop((frame[0], frame[1], frame[0] + frame[2], frame[1] + frame[3]))
    out = Image.new("RGBA", im.size); a, b = im.load(), out.load()
    for y in range(im.height):
        for x in range(im.width):
            v = a[x, y] & 15
            if v and v < len(pal): b[x, y] = pal[v] + (255,)
    return out


# --- colours -------------------------------------------------------------------------------------------------------------------

def rgb(c):
    """"7a5c40" or (122, 92, 64), with or without alpha."""
    if isinstance(c, str): c = tuple(int(c[i:i + 2], 16) for i in range(0, len(c), 2))
    return tuple(c)


def mix(a, b, t=0.5): a, b = rgb(a), rgb(b); return tuple(round(a[i] + (b[i] - a[i]) * t) for i in range(3))
def shade(c, f): c = rgb(c); return tuple(max(0, min(255, round(v * f))) for v in c[:3]) + c[3:]
def bright(c): return (c[0] * 0.299 + c[1] * 0.587 + c[2] * 0.114) / 255


def recolour(im, f):
    """Sends every colour through f(r, g, b)."""
    if isinstance(im, (list, tuple)): return [recolour(i, f) for i in im]
    out = im.copy(); px = out.load(); known = {}
    for y in range(im.height):
        for x in range(im.width):
            c = px[x, y]
            if c[3] == 0: continue
            if c not in known: known[c] = tuple(max(0, min(255, round(v))) for v in f(*c[:3])[:3]) + (c[3],)
            px[x, y] = known[c]
    return out


def tone(sat=1.0, light=1.0, contrast=1.0, middle=None, tint=None, amount=0.0, hue=0.0):
    """A colour function: more or less colour, light, contrast around a middle, a share of a tint."""
    def f(r, g, b):
        h, l, s = colorsys.rgb_to_hls(r / 255, g / 255, b / 255); r, g, b = (v * 255 for v in colorsys.hls_to_rgb((h + hue) % 1, l, min(1, s * sat)))
        c = [r * light, g * light, b * light]
        if middle: c = [m + (v - m) * contrast for v, m in zip(c, rgb(middle))]
        if tint: c = [v + (t - v) * amount for v, t in zip(c, rgb(tint))]
        return tuple(c)
    return f


def ramp(*colours, low=None, high=None):
    """A colour function: dark becomes the first colour, bright the last one. low and high: brightness that counts as darkest and brightest."""
    cs = [rgb(c) for c in colours]
    def f(r, g, b):
        v = bright((r, g, b)); a, z = low if low is not None else 0.0, high if high is not None else 1.0; v = max(0, min(0.9999, (v - a) / (z - a))) * (len(cs) - 1); i = int(v)
        return mix(cs[i], cs[i + 1], v - i)
    return f


def fit_ramp(im, *colours):
    """The same, with the darkest and the brightest colour of the picture as ends."""
    ims = im if isinstance(im, (list, tuple)) else [im]; v = [bright(c) for i in ims for _, c in i.getcolors(65536) if c[3]]
    return recolour(im, ramp(*colours, low=min(v), high=max(v) + 0.001))


def swap(im, table):
    """Exact colours for others. None makes a colour transparent."""
    t = {rgb(a)[:3]: (rgb(b) if b is not None else None) for a, b in table.items()}; out = im.copy(); px = out.load()
    for y in range(im.height):
        for x in range(im.width):
            c = px[x, y]
            if c[3] and c[:3] in t: n = t[c[:3]]; px[x, y] = (0, 0, 0, 0) if n is None else tuple(n[:3]) + (n[3] if len(n) > 3 else c[3],)
    return out


def glowing(im, least=0.0, colours=None):
    """Marks pixels that stay bright in the dark, see src/world/ground.gdshader: all that are at least so bright, or only some colours. Has to come last."""
    if isinstance(im, (list, tuple)): return [glowing(i, least, colours) for i in im]
    known = {rgb(c)[:3] for c in colours or ()}; out = im.copy(); px = out.load()
    for y in range(im.height):
        for x in range(im.width):
            c = px[x, y]
            if c[3] == 255 and (c[:3] in known if colours else bright(c) >= least): px[x, y] = c[:3] + (254,)
    return out


def mean(im):
    im = im[0] if isinstance(im, (list, tuple)) else im; n, s = 0, [0, 0, 0]
    for c, p in im.getcolors(65536):
        if p[3] > 128: n += c; s = [a + c * b for a, b in zip(s, p)]
    return tuple(round(v / max(1, n)) for v in s)


# --- cutting and joining -------------------------------------------------------------------------------------------------------

def empty(w=SPAN, h=SPAN, colour=(0, 0, 0, 0)): return Image.new("RGBA", (w, h), rgb(colour) if len(rgb(colour)) == 4 else rgb(colour) + (255,))
def over(*ims):
    out = ims[0].copy()
    for i in ims[1:]: out.alpha_composite(i)
    return out


def spread(im, w=SPAN, h=SPAN):
    """Repeats a small picture until it fills w x h."""
    if isinstance(im, (list, tuple)): return [spread(i, w, h) for i in im]
    out = Image.new("RGBA", (w, h))
    for y in range(0, h, im.height):
        for x in range(0, w, im.width): out.paste(im, (x, y))
    return out


def relief(im, floor, strength=1.0):
    """A hollow or a pattern in the floor as light and shadow, so that it fits every ground. floor: the same place without it."""
    m = bright(mean(floor)); out = Image.new("RGBA", im.size); a, f, o = im.load(), spread(floor, *im.size).load(), out.load()
    for y in range(im.height):
        for x in range(im.width):
            c = a[x, y]
            if c[3] and c != f[x, y]: d = (bright(c) - m) * strength; o[x, y] = (255, 246, 230, min(255, round(d * 460))) if d > 0 else (14, 8, 16, min(255, round(-d * 460)))
    return out


def without(im, floor, near=0):
    """Cuts away what looks like the floor: every pixel with a colour of the floor that hangs together with the rim of the picture."""
    colours = {c[:3] for _, c in floor.getcolors(65536)}; px = im.load(); w, h = im.size; out = im.copy(); o = out.load(); todo = [(x, y) for x in range(w) for y in (0, h - 1)] + [(x, y) for y in range(h) for x in (0, w - 1)]; seen = set()
    def is_floor(c): return c[3] == 0 or c[:3] in colours or (near and any(sum(abs(a - b) for a, b in zip(c, f)) <= near for f in colours))
    while todo:
        x, y = todo.pop()
        if (x, y) in seen or not (0 <= x < w and 0 <= y < h) or not is_floor(px[x, y]): continue
        seen.add((x, y)); o[x, y] = (0, 0, 0, 0); todo += [(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)]
    return out


def masked(im, like):
    """Gives a picture the outline of another one, for example of the same block in summer when its snow has the colours of the ground."""
    out = im.copy(); out.putalpha(like.getchannel("A")); return out


def art(rows, colours):
    """A drawing out of letters. Dots and spaces are transparent."""
    rows = [r for r in rows.strip("\n").split("\n")]; w = max(map(len, rows)); im = Image.new("RGBA", (w, len(rows))); px = im.load()
    for y, r in enumerate(rows):
        for x, c in enumerate(r):
            if c in colours: v = rgb(colours[c]); px[x, y] = v if len(v) == 4 else v + (255,)
    return im


def outline(im, colour, corners=False):
    """A line around a cut out picture, drawn inside of its canvas."""
    out = Image.new("RGBA", im.size); shape = Image.new("RGBA", im.size); shape.paste(rgb(colour) + (255,) if len(rgb(colour)) == 3 else rgb(colour), (0, 0), im.getchannel("A").point(lambda v: 255 if v > 127 else 0))
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            if (dx or dy) and (corners or not (dx and dy)): out.alpha_composite(shape, (max(dx, 0), max(dy, 0)), (max(-dx, 0), max(-dy, 0)))
    out.alpha_composite(im); return out


def on_canvas(im, w, h, x=None, y=None):
    """Puts a picture onto an empty one of w x h tiles, by default at the bottom in the middle."""
    out = Image.new("RGBA", (w * T, h * T)); out.alpha_composite(im, ((w * T - im.width) // 2 if x is None else x, h * T - im.height if y is None else y)); return out


def shadow(w, h, alpha=70, colour=(16, 20, 32)):
    im = Image.new("RGBA", (w, h)); ImageDraw.Draw(im).ellipse((0, 0, w - 1, h - 1), fill=rgb(colour) + (alpha,)); return im


def scatter(base, stamps, count, seed, gap=0, size=SPAN):
    """Small drawings spread over a pattern so that it still repeats without a seam. gap: pixels between two of them."""
    out = base.copy(); r = random.Random(seed); placed = []
    for _ in range(count):
        for _ in range(60):
            s = r.choice(stamps); x, y = r.randrange(size), r.randrange(size); cx, cy = x + s.width / 2, y + s.height / 2
            if all(min(abs(cx - a), size - abs(cx - a)) >= gap or min(abs(cy - b), size - abs(cy - b)) >= gap for a, b in placed): break
        else: continue
        placed.append((cx % size, cy % size))
        for ox in (0, -size):
            for oy in (0, -size): paste(out, s, x + ox, y + oy)
    return out


def paste(out, im, x, y):
    """alpha_composite that also takes places partly outside."""
    a, b = max(0, -x), max(0, -y)
    if x + im.width > 0 and y + im.height > 0 and x < out.width and y < out.height: out.alpha_composite(im.crop((a, b, im.width, im.height)), (x + a, y + b))


def noise(size, cells, seed, octaves=1):
    """Smooth values between 0 and 1 that repeat without a seam, as rows."""
    total = [[0.0] * size for _ in range(size)]; weight = 0
    for o in range(octaves):
        n = cells << o; r = random.Random(seed * 31 + o); g = [[r.random() for _ in range(n)] for _ in range(n)]; a = 0.5 ** o; weight += a; f = lambda t: t * t * (3 - 2 * t)
        for y in range(size):
            v = y * n / size; j = int(v); fy = f(v - j)
            for x in range(size):
                u = x * n / size; i = int(u); fx = f(u - i); p, q, s, t = g[j % n][i % n], g[j % n][(i + 1) % n], g[(j + 1) % n][i % n], g[(j + 1) % n][(i + 1) % n]
                total[y][x] += a * ((p + (q - p) * fx) * (1 - fy) + (s + (t - s) * fx) * fy)
    return [[v / weight for v in row] for row in total]


def blots(colours, cells, seed, octaves=1, size=SPAN, limits=None):
    """A calm pattern of large soft blots in a few colours."""
    n = noise(size, cells, seed, octaves); flat = sorted(v for r in n for v in r); limits = limits or [flat[len(flat) * (i + 1) // len(colours) - (1 if i == len(colours) - 1 else 0)] for i in range(len(colours))]; im = Image.new("RGBA", (size, size)); px = im.load()
    for y in range(size):
        for x in range(size): px[x, y] = rgb(next((c for c, l in zip(colours, limits) if n[y][x] <= l), colours[-1])) + (255,)
    return im


# --- edges ---------------------------------------------------------------------------------------------------------------------

def waves(seed, high=1):
    """How far an edge swings at each of 64 pixels. It is back at zero wherever a tile ends, so that every piece fits every other."""
    r = random.Random(seed); out = []
    for _ in range(4):
        v = [0] * 16; i = 1
        while i < 14:
            n = r.randint(2, 4); h = r.choice([-high, 0, high, high // 2 if high > 1 else 0])
            for j in range(i, min(15, i + n)): v[j] = h
            i += n
        for _ in range(2 if high > 1 else 0): v = [v[0]] + [round((v[j - 1] + v[j] * 2 + v[j + 1]) / 4) for j in range(1, 15)] + [v[15]]
        out += v
    return out


class Rim:
    """How a ground ends where a lower one begins: bands from the outside to the inside, (pixels, paint) each. The states are explained in src/world/tile_book.gd.
    paint: None shows the lower ground, a colour, a colour with alpha, a number darkens or brightens the ground itself, a list of colours is mottled, a picture is laid along the edge.
    n, s, w, e: bands for the upper, lower, left and right edge if they differ. wave: pixels the edge swings, radius: of the corners."""
    def __init__(s, bands=(), n=None, s_=None, w=None, e=None, wave=1, radius=15, seed=1):
        s.bands = {"n": n or bands, "s": s_ or bands, "w": w or n or bands, "e": e or w or n or bands}; s.radius = radius; s.waves = {d: [waves(seed * 97 + i * 13 + j, wave) if wave else [0] * 64 for j in range(8)] for i, d in enumerate("nswe")}

    def paint(s, tile, state, px, py):
        """One tile of the ground at the place px, py of the pattern (0 to 3) with its edge."""
        out = tile.copy(); o = out.load(); r = s.radius; side = "w" if px % 2 == 0 else "e"; up = "n" if py % 2 == 0 else "s"
        for y in range(T):
            for x in range(T):
                b, a = (x if px % 2 == 0 else 15 - x) + 0.5, (y if py % 2 == 0 else 15 - y) + 0.5; tx, ty = px * T + x, py * T + y; swing = True      # a, b: distance to the border above or below, and to the one at the side
                if state in (1, 4): d, where, t = a, up, tx
                elif state in (2, 5): d, where, t = b, side, ty
                else: d = min(a, b); where, t = (up, tx) if a <= b else (side, ty)
                if state == 0 and a < r and b < r: d = r - math.hypot(r - a, r - b); swing = False
                elif state == 3: d = math.hypot(a + r, b + r) - r; swing = False; where, t = (up, tx) if b < a else (side, ty)
                elif state == 4 and b < r: d = math.hypot(a + r, r - b) - r; swing = False
                elif state == 5 and a < r: d = math.hypot(r - a, b + r) - r; swing = False
                elif state == 6: d = math.hypot(r - a, r - b) - r if a < r and b < r else -1; swing = False; where, t = ("s" if up == "n" else "n", tx) if a < b else ("e" if side == "w" else "w", ty)
                if d < 0: o[x, y] = (0, 0, 0, 0); continue
                z = 0
                for j, (width, paint) in enumerate(s.bands[where]):
                    z += width
                    if d < z + (s.waves[where][j % 8][t % 64] if swing else 0): o[x, y] = s.colour(paint, o[x, y], tx, ty, t, int(d - z + width)); break
        return out

    @staticmethod
    def colour(paint, own, x, y, t, depth):
        if paint is None: return (0, 0, 0, 0)
        if isinstance(paint, (int, float)): return tuple(min(255, round(v * paint)) for v in own[:3]) + (own[3],)
        if isinstance(paint, Image.Image): return paint.getpixel((t % paint.width, max(0, min(paint.height - 1, depth))))
        if isinstance(paint, list): paint = paint[(x * 7349 ^ y * 9151 ^ (x * y) * 31) % 97 % len(paint)]
        c = rgb(paint); return c if len(c) == 4 else c + (255,)


# --- the book ------------------------------------------------------------------------------------------------------------------

class Book:
    """Collects the tiles of one arena. Tiles that look the same become one, whatever moves goes to the end of the sheet."""
    def __init__(s, name, seasons=1):
        s.name, s.seasons, s.season, s.looks = name, seasons, 0, []; s.tables = [{t: {} for t in ("grounds", "edges", "walls", "tips", "things")} for _ in range(seasons)]; s.pictures = {}

    def begin(s, season): s.season, s.next, s.pictures = season, 0, {}

    def tile(s, frames):
        """Takes one picture or eight of them, gives back a number."""
        frames = frames if isinstance(frames, (list, tuple)) else [frames]
        if s.season == 0: s.looks.append([])
        s.looks[s.next].append([f.convert("RGBA") for f in frames]); s.next += 1; return s.next - 1

    def table(s, kind, name, numbers): s.tables[s.season][kind][name] = numbers

    def ground(s, name, picture, rare=()):
        """picture: 64 x 64 pixels or something smaller that repeats. rare: more of them, a cell of these comes now and then."""
        s.pictures[name] = picture = spread(picture); out = []
        for p in [picture] + [spread(r) for r in rare]: out += [s.tile(cut(p, i % 4, i // 4)) for i in range(16)]
        s.table("grounds", name, out); return picture

    def edge(s, name, rim, picture=None):
        """name: "upper" or "upper>lower". rim: one, or eight of them for an edge that moves."""
        picture = picture or s.pictures[name.split(">")[0]]
        if isinstance(rim, list) and not isinstance(picture, list): picture = [picture] * PHASES
        s.table("edges", name, [s.tile([r.paint(cut(p, i % 4, i // 4), state, i % 4, i // 4) for r, p in zip(rim, picture)] if isinstance(rim, list) else each(cut(picture, i % 4, i // 4), lambda t: rim.paint(t, state, i % 4, i // 4))) for state in range(7) for i in range(16)])

    def wall(s, name, top, rim, front, ends=None, tips=None):
        """top: like a ground. rim: a Rim or a function (tile, state, px, py). front: picture of 64 x 16 or 64 x 32 pixels.
        ends: four pictures as high as the front: left end, right end, and next to a wall that goes on downwards at the left and at the right."""
        top = spread(top); paint = rim.paint if isinstance(rim, Rim) else rim; out = [s.tile(cut(top, i % 4, i // 4)) for i in range(16)]
        out += [s.tile(each(cut(top, i % 4, i // 4), lambda t: paint(t, state, i % 4, i // 4))) for state in range(4) for i in range(16)]
        one = front[0] if isinstance(front, list) else front; rows = one.height // T; ends = ends or [each(front, lambda f, a=a: end_of(f, a)) for a in ("w", "e", "iw", "ie")]
        for y in range(rows): out += [s.tile(cut(e, 0, y)) for e in ends] + [s.tile(cut(front, i % (one.width // T), y)) for i in range(4)]
        s.table("walls", name, out)
        if tips: s.table("tips", name, [s.tile(cut(tips, i, 0)) for i in range(4)])

    def thing(s, name, picture, rows=1, solid=True, flags=None):
        """picture: whole tiles. rows: how many rows of it stand on the ground, everything higher covers a Pokémon behind it.
        flags: text with one letter for each cell of the footprint, # is solid. Without it all of them are as `solid` says."""
        one = picture[0] if isinstance(picture, (list, tuple)) else picture; w, h = -(-one.width // T), -(-one.height // T)
        if one.width % T or one.height % T: picture = each(picture, lambda p: on_canvas(p, w, h))
        out = [w, rows, h - rows]
        for y in range(h):
            for x in range(w):
                n = s.tile(cut(picture, x, y)); foot = y - (h - rows)
                out += [(n, y < h - rows), SOLID if foot >= 0 and (flags.split()[foot][x] == "#" if flags else solid) else 0]
        s.table("things", name, out)

    def write(s):
        """Sheet for each season and the tile book."""
        os.makedirs(OUT, exist_ok=True); assert all(t.keys() == s.tables[0][n].keys() for tab in s.tables for n, t in tab.items()), s.name + ": the seasons differ"
        place, still, moving = {}, [[Image.new("RGBA", (T, T))] * s.seasons], []; where = []; keys = {b"".join(i.tobytes() for i in still[0]): 0}
        for look in s.looks:
            assert len(look) == s.seasons, s.name; frames = [f if len(f) == PHASES else f * PHASES for f in look]; key = [b"".join(f[p].tobytes() for f in frames) for p in range(PHASES)]
            if len(set(key)) == 1: n = keys.setdefault(key[0], len(still)); n == len(still) and still.append([f[0] for f in frames]); where.append(n)
            else:
                key = b"".join(key)
                if key not in place: place[key] = len(moving); moving.append(frames)
                where.append(-1 - place[key])
        number = lambda n: where[n] if where[n] >= 0 else len(still) - 1 - where[n]
        count = len(still) + len(moving) * PHASES; rows = -(-count // COLUMNS); assert rows * T <= 4096, f"{s.name}: {count} tiles do not fit"; files = []
        for q in range(s.seasons):
            im = Image.new("RGBA", (COLUMNS * T, rows * T))
            for i, t in enumerate(still): im.paste(t[q], (i % COLUMNS * T, i // COLUMNS * T))
            for p in range(PHASES):
                for i, t in enumerate(moving): j = len(still) + p * len(moving) + i; im.paste(t[q][p], (j % COLUMNS * T, j // COLUMNS * T))
            files.append(s.name + (f"_{('spring', 'summer', 'autumn', 'winter')[q]}" if s.seasons > 1 else "") + ".png"); im.save(OUT + files[-1])
        lines = [f'[gd_resource type="Resource" script_class="TileBook" load_steps={len(files) + 2} format=3]', "", '[ext_resource type="Script" path="res://src/world/tile_book.gd" id="1"]']
        lines += [f'[ext_resource type="Texture2D" path="res://assets/arenas/{f}" id="{i + 2}"]' for i, f in enumerate(files)] + ["", "[resource]", 'script = ExtResource("1")']
        lines += ["sheets = Array[Texture2D]([" + ", ".join(f'ExtResource("{i + 2}")' for i in range(len(files))) + "])", f"still = {len(still)}", f"moving = {len(moving)}"]
        for kind, table in s.tables[0].items():
            body = []
            for name, v in table.items():
                if kind == "things": v = v[:3] + [n if i % 2 else (number(n[0]) << 16 if n[1] else number(n[0])) for i, n in enumerate(v[3:])]
                else: v = [number(n) for n in v]
                body.append(f'&"{name}": PackedInt32Array({", ".join(map(str, v))})')
            lines.append(f"{kind} = Dictionary[StringName, PackedInt32Array]({{\n" + ",\n".join(body) + "\n})")
        open(OUT + s.name + ".tres", "w", encoding="utf-8", newline="\n").write("\n".join(lines) + "\n"); return f"{s.name}: {len(still)} still and {len(moving)} moving tiles"


def each(picture, f): return [f(p) for p in picture] if isinstance(picture, (list, tuple)) else f(picture)
def cut(picture, x, y): return each(picture, lambda p: p.crop((x * T, y * T, x * T + T, y * T + T)))


def end_of(front, where):
    """Left or right end of a front, or the place where it meets a wall that goes on downwards."""
    x = 0 if where in ("w", "iw") else T; im = front.crop((x, 0, x + T, front.height)); px = im.load()
    for y in range(im.height):
        for i, f in enumerate((0.45, 0.8) if len(where) == 1 else (0.55, 0.7, 0.85)):
            j = i if where in ("w", "iw") else 15 - i; c = px[j, y]
            if c[3]: px[j, y] = tuple(round(v * f) for v in c[:3]) + (c[3],)
    return im
