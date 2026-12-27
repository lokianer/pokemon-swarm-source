"""Things for tools/arena_tiles.py that are drawn here and not taken over: trees, mushrooms, columns, lanterns and small finds.

Most of them are flat shapes that get a body by form(): light from the upper left, a dark line around, a shadow on the ground."""
from tile_forge import *


# --- shapes ----------------------------------------------------------------------------------------------------------------------

def mask(w, h, *parts):
    """A flat shape. Parts: ("o", x0, y0, x1, y1) ellipse, ("r", x0, y0, x1, y1[, radius]) rectangle, ("p", (x, y), ...) polygon,
    ("l", width, (x, y), ...) line with round ends, ("-", part) cuts away."""
    k4 = 4; im = Image.new("L", (w * k4, h * k4)); d = ImageDraw.Draw(im)
    def draw(p, fill):
        if p[0] == "-": draw(p[1], 0)
        elif p[0] == "o": d.ellipse([v * k4 for v in p[1:3]] + [v * k4 - 1 for v in p[3:5]], fill=fill)
        elif p[0] == "r": d.rounded_rectangle([v * k4 for v in p[1:3]] + [v * k4 - 1 for v in p[3:5]], (p[5] if len(p) > 5 else 0) * k4, fill=fill)
        elif p[0] == "p": d.polygon([(x * k4, y * k4) for x, y in p[1:]], fill=fill)
        else:
            pts = [(x * k4, y * k4) for x, y in p[2:]]; r = p[1] * k4 / 2; d.line(pts, fill=fill, width=round(p[1] * k4))
            for x, y in pts: d.ellipse((x - r, y - r, x + r, y + r), fill=fill)
    for p in parts: draw(p, 255)
    return im.resize((w, h), Image.BOX).point(lambda v: 255 if v > 127 else 0)


def form(shape, colours, line=None, depth=6, light=(-0.55, -0.75), flat=0.0, facets=0, seed=1):
    """Gives a flat shape a body. colours from dark to bright, line: colour of the rim, flat: how much of the light is the same everywhere,
    facets: number of plane faces of a stone, without it the body is round."""
    w, h = shape.size; luck = random.Random(seed); faces = [(luck.uniform(1, w), luck.uniform(1, h)) for _ in range(facets)]; a = shape.load(); far = [[0.0] * (w + 2) for _ in range(h + 2)]; cs = [rgb(c) for c in colours]
    for y in range(h):
        for x in range(w): far[y + 1][x + 1] = 99.0 if a[x, y] else 0.0
    for y in range(1, h + 1):
        for x in range(1, w + 1): far[y][x] = min(far[y][x], far[y - 1][x] + 1, far[y][x - 1] + 1, far[y - 1][x - 1] + 1.4, far[y - 1][x + 1] + 1.4)
    for y in range(h, 0, -1):
        for x in range(w, 0, -1): far[y][x] = min(far[y][x], far[y + 1][x] + 1, far[y][x + 1] + 1, far[y + 1][x + 1] + 1.4, far[y + 1][x - 1] + 1.4)
    high = [[math.sqrt(max(0.0, 1 - (1 - min(1.0, v / depth)) ** 2)) * depth for v in row] for row in far]; out = Image.new("RGBA", (w, h)); o = out.load()
    for y in range(1, h + 1):
        for x in range(1, w + 1):
            if not a[x - 1, y - 1]: continue
            if line and far[y][x] <= 1.0: o[x - 1, y - 1] = rgb(line) + (255,); continue
            u, v = x, y
            if faces: u, v = min(faces, key=lambda p: (p[0] - x) ** 2 + (p[1] - y) ** 2); u, v = max(1, min(w, round(u))), max(1, min(h, round(v)))
            nx, ny = (high[v][u - 1] - high[v][u + 1]) / 2, (high[v - 1][u] - high[v + 1][u]) / 2; n = math.sqrt(nx * nx + ny * ny + 1); v = (nx * light[0] + ny * light[1] + 0.62) / n; v = v * (1 - flat) + 0.62 * flat
            o[x - 1, y - 1] = cs[max(0, min(len(cs) - 1, int((v + 0.45) / 1.35 * len(cs))))] + (255,)
    return out


def stand(im, w=None, h=None, dark=70, wide=None, lift=1):
    """Puts a drawing onto whole tiles, in the middle of the lower edge, with a shadow under its feet."""
    w, h = w or -(-im.width // T), h or -(-im.height // T); out = empty(w * T, h * T); wide = wide or min(w * T, im.width + 2)
    if dark: paste(out, shadow(wide, max(4, round(wide * 0.36)), dark), (w * T - wide) // 2, h * T - max(4, round(wide * 0.36)))
    paste(out, im, (w * T - im.width) // 2, h * T - im.height - lift); return out


def dots(im, spots, colours):
    """Sets single pixels or small discs: (x, y[, radius])."""
    px = im.load(); c = [rgb(v) + (255,) for v in ([colours] if isinstance(colours, str) else colours)]
    for i, s in enumerate(spots):
        x, y, r = (*s, 0)[:3]
        for b in range(int(y - r), int(y + r) + 1):
            for a in range(int(x - r), int(x + r) + 1):
                if 0 <= a < im.width and 0 <= b < im.height and px[a, b][3] and (a - x) ** 2 + (b - y) ** 2 <= r * r + 0.3: px[a, b] = c[i % len(c)]
    return im


# --- plants ----------------------------------------------------------------------------------------------------------------------

def bare_tree(colours=("2c2430", "4a3c44", "6c5a5c", "94807c"), line="18141e", turn=False):
    """A dead tree, 2 x 3 tiles."""
    s = mask(32, 46, ("p", (12, 46), (13.5, 24), (18.5, 24), (20.5, 46)), ("p", (8, 46), (13, 38), (20, 38), (25, 46)), ("l", 4, (16, 28), (15, 16), (12, 8)), ("l", 3, (16, 24), (22, 16), (27, 13)), ("l", 2.2, (12, 9), (9, 3)), ("l", 2, (12, 10), (16, 2)), ("l", 2, (22, 16), (22, 7), (25, 3)), ("l", 2.4, (15, 21), (7, 17), (3, 11)), ("l", 1.8, (7, 17), (2, 19)), ("l", 1.6, (27, 13), (31, 8)))
    im = form(s, colours, line, 3); im = im.transpose(Image.FLIP_LEFT_RIGHT) if turn else im; return stand(im, 2, 3, 80, 26)


def cactus(colours=("2c6844", "3f8850", "5ca85c", "8ccc74"), line="173a2c", small=False):
    if small: return stand(dots(form(mask(14, 13, ("o", 1, 1, 13, 13)), colours, line, 5), [(4, 4), (7, 3), (10, 5), (5, 8), (8, 7), (10, 9)], "d8f0a8"), 1, 1, 70, 14)
    im = form(mask(16, 29, ("l", 5.6, (8, 5), (8, 28)), ("l", 3.8, (2.6, 11), (2.6, 16), (8, 18)), ("l", 3.8, (13.4, 8), (13.4, 13), (8, 15))), colours, line, 3); return stand(dots(im, [(8, 5), (8, 9), (8, 13), (7, 21), (9, 24), (2, 12), (13, 10), (7, 17)], "d8f0a8"), 1, 2, 70, 12)


def mushroom(cap, spots, stem=("8c7c78", "c4b4a4", "ece0cc"), line="2a1e2c", w=16, h=16, squat=1.0):
    """A toadstool with spots. cap: colours from dark to bright."""
    c = w / 2; top = h * 0.62 * squat; s = form(mask(w, h, ("r", c - w * 0.15, h * 0.4, c + w * 0.15, h, w * 0.06), ("o", c - w * 0.2, h - w * 0.16, c + w * 0.2, h)), stem, line, 3)
    b = mask(w, h, ("o", 0.5, 0.5, w - 0.5, top * 1.55), ("-", ("r", 0, top, w, h))); im = over(s, form(b, cap, line, max(3, w * 0.28))); r = max(0.6, w * 0.055)
    return dots(im, [(c - w * 0.22, top * 0.52, r), (c + w * 0.06, top * 0.3, r * 1.2), (c + w * 0.27, top * 0.62, r), (c - w * 0.02, top * 0.75, r * 0.8), (c - w * 0.34, top * 0.8, r * 0.7)], spots)


def bamboo(stalks=((3, 0), (8, 3), (13, 1), (19, 4), (25, 0), (29, 3)), h=46):
    """A row of bamboo, 2 x 3 tiles."""
    im = empty(32, 48); d = ImageDraw.Draw(im); r = random.Random(5); paste(im, shadow(32, 8, 80), 0, 40)
    for x, y in stalks:
        d.rectangle((x - 1, y + 2, x + 2, h), fill=rgb("1e4430") + (255,)); d.rectangle((x, y + 2, x + 1, h - 1), fill=rgb("4c9458") + (255,)); d.line((x, y + 2, x, h - 1), fill=rgb("84c470") + (255,))
        for j in range(y + 8 + x % 3, h - 1, 9): d.line((x - 1, j, x + 2, j), fill=rgb("1e4430") + (255,)); d.point((x, j + 1), fill=rgb("c0e494") + (255,))
    leaf = [art("aab...\n.abbb.\n..bbcc", {"a": "2c6c40", "b": "4c9c50", "c": "84c868"}), art("...baa\n.bbba.\nccbb..", {"a": "2c6c40", "b": "4c9c50", "c": "84c868"}), art("ab.\nabb\n.bc\n..c", {"a": "2c6c40", "b": "4c9c50", "c": "84c868"})]
    for _ in range(46): paste(im, r.choice(leaf), r.randrange(-3, 30), int(r.random() ** 1.5 * 22) - 1)
    return im


def reed(seed=1, head="7a4c2c"):
    """Cattails, one tile."""
    im = empty(16, 16); d = ImageDraw.Draw(im); r = random.Random(seed)
    for i in range(6):
        x = 2 + i * 2.3 + r.random(); top = r.randint(2, 8); lean = r.choice((-1, 0, 1)); c = r.choice(("3c6440", "507c48", "6c9850")); d.line((x, 15, x + lean, top), fill=rgb(c) + (255,))
        if i % 2 == 0: a = round(x + lean); d.rectangle((a, top - 1, a + 1, top + 3), fill=rgb(head) + (255,)); d.point((a, top), fill=rgb("b08050") + (255,))
    return im


LILY = art("""
....aaaaa.....
..aabbbbbaa...
.abbbcbbbbba..
abbbbcbbbb.a..
abbbccbbb..ba.
abccccccbbbba.
abbbbcbbbbbba.
.abbbbcbbbba..
..aabbbbbaa...
....aaaaa.....""", {"a": "2a6448", "b": "4c9860", "c": "74b878"})
LILY_FLOWER = over(LILY, art("""
..............
......a.a.....
.....abbba....
....abbcbba...
.....abbba....
......aaa.....""", {"a": "d86c98", "b": "f8c0d4", "c": "f8e078"}))


# --- stone and wood --------------------------------------------------------------------------------------------------------------

def lantern(stone=("585c68", "787e88", "a0a6a8", "ccd0c8"), glow="f8d878", line="2a2c38"):
    """A stone lantern, 1 x 2 tiles."""
    im = form(mask(16, 30, ("r", 6, 15, 10, 26), ("r", 3, 25, 13, 30, 1), ("r", 4, 9, 12, 16, 1), ("p", (0, 10), (4, 5), (12, 5), (16, 10), (12, 11), (4, 11)), ("r", 6, 1, 10, 6, 1.5)), stone, line, 4); d = ImageDraw.Draw(im)
    d.rectangle((6, 12, 9, 14), fill=rgb(glow) + (255,)); d.point((6, 12), fill=(255, 250, 220, 255)); return stand(im, 1, 2, 80, 14)


def column(h=44, stone=("6c7088", "9098a8", "bcc4cc", "e4e8e8"), line="3a3c50", broken=False):
    """A column with grooves, one tile wide. broken: the upper part is missing."""
    im = empty(16, h); d = ImageDraw.Draw(im); dark, mid, light, gleam = [rgb(c) + (255,) for c in stone]; l = rgb(line) + (255,); top = 0
    d.rectangle((2, 4, 13, h - 4), fill=mid, outline=l)
    for x, c in ((3, light), (4, gleam), (5, mid), (6, light), (7, light), (8, mid), (9, mid), (10, dark), (11, mid), (12, dark)): d.line((x, 5, x, h - 5), fill=c)
    d.rectangle((0, h - 5, 15, h - 1), fill=mid, outline=l); d.line((1, h - 4, 14, h - 4), fill=gleam); d.line((9, h - 3, 14, h - 3), fill=dark)
    if broken:
        for x in range(16):
            for y in range(4 + (3, 5, 4, 1, 0, 2, 3, 5, 6, 4, 2, 1, 3, 4, 6, 5)[x]): im.putpixel((x, y), (0, 0, 0, 0))
            y = 4 + (3, 5, 4, 1, 0, 2, 3, 5, 6, 4, 2, 1, 3, 4, 6, 5)[x]
            if 1 < x < 14: im.putpixel((x, y), l); im.putpixel((x, y + 1), gleam)
    else: d.rectangle((0, 0, 15, 5), fill=light, outline=l); d.line((1, 1, 14, 1), fill=gleam); d.line((1, 4, 14, 4), fill=dark)
    return stand(im, 1, -(-(h + 1) // T), 80, 16, 0)


def torii(red=("7c2428", "b03c34", "d8604c", "f09478"), line="3a1420"):
    """A gate of red beams, 5 x 4 tiles. Only its posts are solid."""
    im = empty(80, 64); post = lambda x: form(mask(80, 64, ("r", x, 10, x + 7, 63)), red, line, 4)
    for x in (12, 61): paste(im, shadow(14, 6, 90), x - 3, 58); im = over(im, post(x)); im = over(im, form(mask(80, 64, ("r", x - 1, 56, x + 8, 64)), ("26222c", "3c3844", "585460"), "18141c", 4))
    im = over(im, form(mask(80, 64, ("r", 6, 21, 74, 27)), red, line, 4)); return over(im, form(mask(80, 64, ("p", (0, 1), (10, 5), (40, 6), (70, 5), (80, 1), (78, 10), (70, 13), (10, 13), (2, 10))), red, line, 4), form(mask(80, 64, ("p", (0, 1), (10, 5), (40, 6), (70, 5), (80, 1), (79, 5), (70, 9), (40, 9), (10, 9), (1, 5))), ("2c2834", "443e4c", "686070"), "1a1620", 3), form(mask(80, 64, ("r", 36, 12, 44, 22)), ("8c6c34", "c89c4c", "ecd084"), line, 3))


def skeleton(bone=("8c7c6c", "b8a88c", "dccfb0", "f4ecd4"), line="4c3c34"):
    """The bones of something large, 4 x 2 tiles."""
    s = mask(64, 32, ("l", 4, (14, 9), (30, 6), (48, 8), (61, 14)), *[("l", 2.6, (x, 8 - (x > 26) + (x > 44)), (x - 3, 15), (x - 1, 15 + n), (x + 3, 17 + n)) for x, n in ((22, 11), (29, 13), (36, 13), (43, 11), (50, 8))], ("o", 0, 4, 17, 18), ("p", (0, 12), (2, 24), (8, 25), (14, 17)))
    im = form(s, bone, line, 3); d = ImageDraw.Draw(im); d.ellipse((5, 9, 8, 13), fill=rgb(line) + (255,)); d.point((3, 17), fill=rgb(line) + (255,)); return im


BONE = art("""
.aa......aa.
abba....abba
abcbaaaabcba
.abccccccba.
abcbaaaabdba
abba....abba
.aa......aa.""", {"a": "5c4a40", "b": "dccfb0", "c": "f4ecd4", "d": "b8a88c"})
SKULL = art("""
...aaaaaa...
..abcccbba..
.abccccbbda.
.abcccbbbda.
.aeebbeebda.
.aeebbeebda.
.abbaabbdda.
..aabbbdda..
...abadaa...
...adadaa...""", {"a": "4c3c34", "b": "dccfb0", "c": "f4ecd4", "d": "b09c80", "e": "3a2c2c"})
STUMP = art("""
...aaaaaaaa...
.aabbbbbbbbaa.
abbcddddddcbba
abcdbbbbbbdcba
abcdbddddbdcba
abcdbbbbbbdcba
abbcddddddcbba
aeabbbbbbbbaea
aeeaaaaaaaafea
aefeefefeefefa
aeefefeefeefea
aaeefefefeefaa
.aaaaeefeaaaa.
....aaaaaa....""", {"a": "3a2820", "b": "e0b880", "c": "f0d4a0", "d": "b88850", "e": "7c5438", "f": "9c6c44"})
SHELL = art("""
....aaaa....
..aabccbaa..
.abcbccbcba.
abccbccbccba
abcbccccbcba
.abcbccbcba.
..abbccbba..
...aabbaa...
..abbccbba..
...aaaaaa...""", {"a": "8c4c5c", "b": "e8a0a0", "c": "f8d8c8"})
STARFISH = art("""
.....aa.....
....abba....
....abba....
aaaaabbaaaaa
abcbbbbbbcba
.abbbccbbba.
..abbbbbba..
..abbbbbba..
.abbbaabbba.
.abba..abba.
.aaa....aaa.""", {"a": "8c3c2c", "b": "e8784c", "c": "f8b878"})
PARASOL = art("""
...........aaaa...........
.......aaaabbccaaaa.......
.....aabbbcbbccbcccaa.....
...aabbbbccbbccbbccccaa...
..abbbbbcccbbccbbbcccccaa.
.abbbbbccccbbccbbbbccccca.
abbbbbcccccbbccbbbbbcccccda
abbbbccccccbbccbbbbbbccccda
aabbacccaccbbccabbbaccaccaa
...aa.aa..aaaaa.aaa..aa....
............ef............
............ef............
............ef............
............ef............
............ef............
............ef............
............ef............
............ef............""", {"a": "5c2c3c", "b": "e06858", "c": "f4ece0", "d": "c8b8b0", "e": "6c5444", "f": "b09070"})
TOWEL = art("""
aaaaaaaaaaaa
abbbbbbbbbba
acccccccccca
abbbbbbbbbba
adddddddddda
abbbbbbbbbba
abbbbbbbbbba
adddddddddda
abbbbbbbbbba
acccccccccca
abbbbbbbbbba
aaaaaaaaaaaa""", {"a": "3c5c84", "b": "78b4d8", "c": "f4f4ec", "d": "5c94c4"})


def boulder(w, h, colours, line, seed=1, foam=None, dark=80):
    """A stone with plane faces, w x h pixels. foam: colour of the water around it if it stands in the sea."""
    r = random.Random(seed); n = 9; pts = []
    for i in range(n): a = math.tau * i / n + r.uniform(-0.2, 0.2); q = r.uniform(0.86, 1.0); pts.append((w / 2 + math.cos(a) * w / 2 * q, h / 2 + math.sin(a) * h / 2 * (q if math.sin(a) < 0 else 0.96)))
    im = form(mask(w, h, ("p", *pts)), colours, line, min(w, h) * 0.45, facets=max(5, w * h // 34), seed=seed); tw, th = -(-(w + 2) // T), -(-(h + 1) // T)
    if not foam: return stand(im, tw, th, dark)
    out = empty(tw * T, th * T); d = ImageDraw.Draw(out); x, y = (tw * T - w) // 2, th * T - 1; d.ellipse((max(0, x - 2), y - h * 0.5, min(tw * T - 1, x + w + 1), y), fill=rgb(foam) + (255,)); d.ellipse((max(0, x - 2) + 2, y - h * 0.5 + 1, min(tw * T - 1, x + w + 1) - 2, y - 2), fill=rgb(line) + (110,))
    paste(out, im.crop((0, 0, w, h - 2)), x, th * T - h); return out


def dummy():
    """A straw doll for training, 1 x 2 tiles."""
    im = form(mask(16, 28, ("r", 6.5, 14, 9.5, 28)), ("5c4030", "8c6444", "b08860"), "33221c", 3); im = over(im, form(mask(16, 28, ("r", 0, 11, 16, 14.5, 1)), ("5c4030", "8c6444", "b08860"), "33221c", 3), form(mask(16, 28, ("r", 3.5, 8, 12.5, 22, 3)), ("9c7434", "c89c4c", "e4c474", "f4e09c"), "4c3420", 5), form(mask(16, 28, ("o", 4, 0, 12, 9)), ("9c7434", "c89c4c", "e4c474", "f4e09c"), "4c3420", 5)); d = ImageDraw.Draw(im)
    for y in (12, 18): d.line((4, y, 11, y), fill=rgb("a03c30") + (255,)); d.line((5, y + 1, 10, y + 1), fill=rgb("7c2828") + (255,))
    return stand(im, 1, 2, 80, 14)


def plank_picture(colours=("9c7048", "ac7e54", "8c6440"), line="6c4a30", light="c09468", upright=False, size=SPAN):
    """Boards side by side, 64 x 64 pixels."""
    im = empty(size, size); d = ImageDraw.Draw(im); r = random.Random(4)
    for i, y in enumerate(range(0, size, 8)):
        cut_at = (i * 24 + 8) % size
        for x0, x1 in ((0, cut_at), (cut_at, size)) if cut_at else ((0, size),):
            c = colours[(i * 5 + x0 // 8) % 3 if i % 2 else (i // 2 + (x0 > 0)) % 3]; d.rectangle((x0, y, x1 - 1, y + 7), fill=rgb(c) + (255,)); d.line((x0, y, x1 - 1, y), fill=mix(c, light, 0.45) + (255,)); d.line((x0, y + 7, x1 - 1, y + 7), fill=rgb(line) + (255,)); d.line((x1 - 1, y, x1 - 1, y + 7), fill=rgb(line) + (255,))
            for nail in (x0 + 2, x1 - 4): d.point((nail, y + 3), fill=rgb(line) + (255,))
            for _ in range(2): a = r.randrange(x0, max(x0 + 1, x1 - 10)); b = y + r.randint(2, 5); d.line((a, b, a + r.randint(4, 8), b), fill=shade(c, 0.93) + (255,))
    return im.transpose(Image.ROTATE_90) if upright else im


def zigzag(w, h, colour, core, seed):
    """An arc of electricity in a picture of w x h pixels."""
    im = empty(w, h); d = ImageDraw.Draw(im); r = random.Random(seed); x, y = r.randrange(2, w // 3), r.randrange(2, h - 2); pts = [(x, y)]
    while x < w - 3 and len(pts) < 9: x += r.randint(2, 5); y = max(1, min(h - 2, y + r.choice((-4, -3, 3, 4)))); pts.append((x, y))
    d.line(pts, fill=rgb(colour) + (255,), width=2); d.line(pts, fill=rgb(core) + (255,)); return im


# --- buildings, machines and signs -----------------------------------------------------------------------------------------------

def slab(d, x0, y0, x1, y1, colours, line=None):
    """A block with a bright and a dark edge. colours: dark, middle, bright."""
    dark, mid, light = [rgb(c) + (255,) for c in colours]
    if line: d.rectangle((x0, y0, x1, y1), fill=rgb(line) + (255,)); x0, y0, x1, y1 = x0 + 1, y0 + 1, x1 - 1, y1 - 1
    d.rectangle((x0, y0, x1, y1), fill=mid); d.line((x0, y0, x1, y0), fill=light); d.line((x0, y0, x0, y1), fill=light); d.line((x0, y1, x1, y1), fill=dark); d.line((x1, y0, x1, y1), fill=dark)


FENCE = art("""
..a....a....a...
.aba..aba..aba..
..a....a....a...
..a....a....a...
aaaaaaaaaaaaaaaa
bbbbbbbbbbbbbbbb
..a....a....a...
..b....b....b...
..a....a....a...
..a....a....a...
..a....a....a...
aaaaaaaaaaaaaaaa
bbbbbbbbbbbbbbbb
..a....a....a...
..a....a....a...
................""", {"a": "1c2030", "b": "4c5470"})


def crypt(stone=("4c506c", "6c7090", "9094ac", "b8bccc"), line="1e2034"):
    """A small tomb with a dark door, 5 x 4 tiles."""
    im = empty(80, 64); d = ImageDraw.Draw(im); dark, mid, light, gleam = stone; paste(im, shadow(80, 14, 90), 0, 50); d = ImageDraw.Draw(im)
    slab(d, 6, 24, 73, 59, (dark, mid, light), line)
    for y in range(31, 58, 7):
        d.line((8, y, 71, y), fill=rgb(dark) + (255,))
        for x in range(14 if (y // 7) % 2 else 20, 72, 13): d.line((x, y - 6, x, y - 1), fill=rgb(dark) + (255,))
    for x in (8, 62): slab(d, x, 22, x + 9, 59, (mid, light, gleam), line)
    slab(d, 26, 30, 53, 59, (dark, mid, gleam), line); d.rectangle((30, 35, 49, 59), fill=rgb("12121e") + (255,)); d.ellipse((30, 28, 49, 44), fill=rgb("12121e") + (255,))
    for x in (34, 39, 44): d.line((x, 31, x, 58), fill=rgb("3c4260") + (255,))
    d.line((30, 45, 49, 45), fill=rgb("3c4260") + (255,)); d.polygon([(40, 1), (78, 20), (78, 25), (1, 25), (1, 20)], fill=rgb(line) + (255,)); d.polygon([(40, 3), (75, 20), (4, 20)], fill=rgb(mid) + (255,)); d.polygon([(40, 7), (66, 19), (13, 19)], fill=rgb(dark) + (255,)); d.line((40, 3, 5, 20), fill=rgb(gleam) + (255,)); d.rectangle((2, 21, 77, 23), fill=rgb(light) + (255,)); d.line((2, 21, 77, 21), fill=rgb(gleam) + (255,))
    paste(im, art("..aa..\n.abba.\nabccba\nabccba\n.abba.\n..aa..", {"a": gleam, "b": "7cb4e0", "c": "d0f0ff"}), 37, 11); slab(d, 22, 59, 57, 62, (dark, light, gleam), line); return im


# Eye, sun, crescent, spiral, waves, triangle, star, paw, hand and fish: nothing that could be read as a letter.
SIGNS = [g.strip("\n") for g in """
...###...
.##...##.
#..###..#
#..#.#..#
#..###..#
.##...##.
...###...

#...#...#
.#.....#.
...###...
..#####..
#.#####.#
..#####..
...###...
.#.....#.
#...#...#

...###...
..##.....
.###.....
.###.....
.###.....
.####...#
..######.
...####..

#########
........#
.######.#
.#....#.#
.#.##.#.#
.#.#..#.#
.#.####.#
.#......#
.########

..##.....
.#..##..#
#.....##.
.........
..##.....
.#..##..#
#.....##.

#########
.#.....#.
.#.###.#.
..#.#.#..
..#...#..
...#.#...
....#....

....#....
....#....
...###...
#########
.#######.
..#####..
.###.###.
.#.....#.

..#...#..
..#...#..
#...#...#
#..###..#
..#####..
.#######.
.#######.
..##.##..

...#.#...
.#.#.#...
.#.#.#.#.
.#.#.#.#.
.#######.
.#######.
.######..
..####...

.........
..###...#
.#####.##
##.######
#########
.#####.##
..###...#""".strip("\n").split("\n\n")]


def sign(i, colour, below=None):
    """One of the ten signs, cut into stone. below: colour of the lower edge."""
    im = art(SIGNS[i].replace("#", "a"), {"a": colour}); out = empty(im.width, im.height + 1)
    if below: out.alpha_composite(art(SIGNS[i].replace("#", "a"), {"a": below}), (0, 1))
    out.alpha_composite(im); return out


def obelisk(i, stone=("3c5458", "587478", "7c9c9c", "acc8c0"), line="1c2c34", colour="e4a4f4"):
    """A pointed stone with a glowing sign, 1 x 2 tiles."""
    im = form(mask(16, 31, ("p", (3, 6), (8, 0), (13, 6), (14, 27), (2, 27)), ("r", 0.5, 25, 15.5, 31, 1)), stone, line, 5, flat=0.4); g = sign(i, colour); paste(im, g, (17 - g.width) // 2, 11); return stand(im, 1, 2, 80, 16, 0)


def urn(clay=("6c3c30", "985844", "c08060", "e4b08c"), line="341c1c", band="e8d4a4"):
    im = form(mask(14, 16, ("o", 1, 4, 13, 15), ("r", 4, 1, 10, 6), ("r", 3, 0, 11, 2.5), ("r", 4, 13, 10, 16)), clay, line, 5); d = ImageDraw.Draw(im); d.line((3, 8, 10, 8), fill=rgb(band) + (255,)); return stand(im, 1, 1, 70, 14, 0)


def crate(wood=("6c4830", "98683f", "b8844f", "d8a870"), line="38241a"):
    im = empty(16, 16); d = ImageDraw.Draw(im); slab(d, 0, 0, 15, 15, wood[1:], line); d.rectangle((3, 3, 12, 9), fill=rgb(wood[2]) + (255,)); d.line((3, 3, 12, 9), fill=rgb(wood[0]) + (255,)); d.line((3, 9, 12, 3), fill=rgb(wood[0]) + (255,)); d.rectangle((2, 2, 13, 10), outline=rgb(wood[0]) + (255,)); d.line((1, 11, 14, 11), fill=rgb(line) + (255,)); d.rectangle((1, 12, 14, 14), fill=rgb(wood[0]) + (255,)); return im


def machine_front(body=("3c4254", "5c6478", "7c869a", "a8b2c0"), line="1e2230", lamps=("e85c4c", "5cd07c", "f0c84c")):
    """Eight pictures of the front of a large machine, 64 x 32 pixels, with lamps that blink."""
    dark, mid, light, gleam = body; im = empty(64, 32, mid); d = ImageDraw.Draw(im); d.line((0, 0, 63, 0), fill=rgb(gleam) + (255,)); d.line((0, 1, 63, 1), fill=rgb(light) + (255,))
    for x in (0, 32): slab(d, x + 1, 3, x + 30, 25, (dark, mid, light), line)
    d.rectangle((0, 27, 63, 31), fill=rgb(line) + (255,)); d.line((0, 27, 63, 27), fill=rgb(dark) + (255,))
    for y in range(8, 23, 3): d.line((5, y, 14, y), fill=rgb(line) + (255,)); d.line((5, y + 1, 14, y + 1), fill=rgb(light) + (255,))
    d.ellipse((18, 7, 27, 16), fill=rgb(line) + (255,)); d.ellipse((19, 8, 26, 15), fill=rgb("e4e8dc") + (255,)); d.line((22, 12, 25, 9), fill=rgb("c03c30") + (255,)); d.rectangle((36, 7, 50, 15), fill=rgb(line) + (255,)); d.rectangle((37, 8, 49, 14), fill=rgb("1c4c54") + (255,)); d.rectangle((53, 6, 58, 22), fill=rgb(dark) + (255,))
    for y in (8, 12, 16, 20): d.rectangle((54, y, 57, y + 1), fill=rgb(gleam) + (255,))
    out = []; r = random.Random(4); wave = [r.randint(0, 5) for _ in range(12)]
    for p in range(PHASES):
        q = im.copy(); e = ImageDraw.Draw(q)
        for i in range(6): on = (p + i * 3) % 8 < 4; c = rgb(lamps[i % 3]); e.rectangle((37 + i * 2, 18, 37 + i * 2, 19), fill=(c if on else shade(c, 0.45)) + (255,))
        for i in range(3): on = (p + i * 2) % 6 < 3; c = rgb(lamps[(i + 1) % 3]); e.rectangle((18 + i * 4, 19, 19 + i * 4, 20), fill=(c if on else shade(c, 0.45)) + (255,))
        for i in range(12): q.putpixel((38 + i, 13 - wave[(i + p) % 12]), rgb("70f0c0") + (255,))
        out.append(q)
    return out


def machine_top(body=("3c4254", "5c6478", "7c869a", "a8b2c0"), line="1e2230"):
    """The roof of the machine: plates, grilles, a fan. 64 x 64 pixels."""
    dark, mid, light, gleam = body; im = empty(64, 64, mid); d = ImageDraw.Draw(im)
    for y in (0, 32):
        for x in (0, 32): d.rectangle((x, y, x + 31, y + 31), outline=rgb(dark) + (255,)); d.line((x + 1, y + 1, x + 30, y + 1), fill=rgb(light) + (255,)); d.line((x + 1, y + 1, x + 1, y + 30), fill=rgb(light) + (255,))
    for x, y in ((8, 8), (40, 40)):
        d.ellipse((x - 1, y - 1, x + 16, y + 16), fill=rgb(line) + (255,)); d.ellipse((x + 1, y + 1, x + 14, y + 14), fill=rgb(dark) + (255,))
        for a in range(0, 360, 60): d.pieslice((x + 1, y + 1, x + 14, y + 14), a, a + 28, fill=rgb(light) + (255,))
        d.ellipse((x + 5, y + 5, x + 10, y + 10), fill=rgb(gleam) + (255,), outline=rgb(line) + (255,))
    for x, y in ((38, 8), (6, 40)):
        for i in range(0, 16, 4): d.line((x, y + i, x + 18, y + i), fill=rgb(line) + (255,)); d.line((x, y + i + 1, x + 18, y + i + 1), fill=rgb(light) + (255,))
    return im


def belt(p, body="34363f", rib="4c505c", mark="c8a43c", rail=("23252e", "9aa2ae", "686f7c")):
    """Strip for the edge of a conveyor belt that is two tiles wide: rail, ribs and arrows that run. p: number of the picture."""
    im = empty(16, 16, body)
    for t in range(16):
        for z in range(16):
            u = (t - p * 2) % 16; c = body
            if z == 0: c = rail[0]
            elif z < 3: c = rail[1] if z == 1 else rail[2]
            elif z == 3: c = rail[0]
            elif (u - 4) % 8 == 0: c = rib
            if z > 8 and (u - (15 - z)) % 16 in (0, 1): c = mark
            im.putpixel((t, z), rgb(c) + (255,))
    return im


def cables(p, colours=(("5c2830", "984844", "c07868"), ("5c5028", "a08840", "c8b470"), ("28405c", "44688c", "7898b4")), body="2c2e3c", rim=("1c1e2a", "7c8294")):
    """Strip for the edge of a channel with cables, two tiles wide. Sparks of light run along them. p: number of the picture."""
    im = empty(16, 16, body)
    for t in range(16):
        im.putpixel((t, 0), rgb(rim[0]) + (255,)); im.putpixel((t, 1), rgb(rim[1]) + (255,)); im.putpixel((t, 2), rgb(rim[0]) + (255,))
        for i, (dark, mid, light) in enumerate(colours):
            z = 4 + i * 4; spark = (t + p * (2 if i % 2 else -2) + i * 5) % 16 < 3
            for j, c in enumerate((light, mid, dark)): im.putpixel((t, z + j), (rgb("fffbe0") + (254,)) if spark and j < 2 else rgb(c) + (255,))
        if t < 2:
            for z in range(3, 16): im.putpixel((t, z), rgb("3e4254" if t else "1c1e2a") + (255,))
    return im


# --- fire, camps and masts -------------------------------------------------------------------------------------------------------

def flames(w, h, seed=1, tongues=3, colours=("c8401c", "f08830", "ffd860", "fff8d0")):
    """Eight pictures of a fire on an empty canvas. The outermost colour comes first."""
    r = random.Random(seed); c = w / 2; tips = [(w * (0.5 if tongues == 1 else 0.2 + 0.6 * i / (tongues - 1)) + r.uniform(-1, 1), r.uniform(0.62, 0.8) if abs(i - (tongues - 1) / 2) > 0.6 else 0.97, r.random()) for i in range(tongues)]; out = []
    for p in range(PHASES):
        im = empty(w, h)
        for j, colour in enumerate(colours):
            s = 1 - j * 0.24; parts = [("o", c - w * 0.42 * s, h - h * 0.46 * s, c + w * 0.42 * s, h - j * 0.4)]
            for x, high, start in tips:
                sway, tall, foot = math.sin(math.tau * (p / PHASES + start)) * w * 0.09, h * high * s * (0.86 + 0.14 * math.sin(math.tau * (p / PHASES * 2 + start * 3))), c + (x - c) * s; a = w * 0.17 * s
                parts.append(("p", (foot - a, h - h * 0.22 * s), (foot + sway * 0.3 - a * 0.8, h - tall * 0.55), (foot + sway, h - tall), (foot + sway * 0.3 + a * 0.8, h - tall * 0.5), (foot + a, h - h * 0.22 * s)))
            im.paste(rgb(colour) + (255,), (0, 0), mask(w, h, *parts))
        out.append(im)
    return out


def campfire(stone=("44464e", "6c6e74", "94968e", "bcbcac"), wood=("4c3020", "785034", "a07850"), line="221c20"):
    """Eight pictures of a fire in a ring of stones, 2 x 2 tiles."""
    fire = flames(18, 22, 3); out = []; ring = [(math.cos(math.tau * i / 9), math.sin(math.tau * i / 9)) for i in range(9)]
    for f in fire:
        im = empty(32, 32); paste(im, shadow(32, 14, 90), 0, 18)
        for low in (False, True):
            for x, y in ring:
                if (y > 0.1) == low: paste(im, form(mask(9, 7, ("o", 0, 0, 9, 7)), stone, line, 3), round(12 + x * 11), round(20 + y * 5))
            if not low:
                for x0, x1 in ((7, 23), (24, 8)): paste(im, form(mask(32, 32, ("l", 3.4, (x0, 25), (x1, 20))), wood, line, 2), 0, 0)
                paste(im, f, 7, 2)
        out.append(im)
    return out


def tent(cloth=("7c3c2c", "b05c3c", "d4845c", "f0b488"), line="341c1c", inside="2c2028"):
    """A tent with its flap open, 3 x 3 tiles."""
    im = empty(48, 48); paste(im, shadow(48, 14, 90), 0, 34); back = form(mask(48, 48, ("p", (20, 6), (29, 3), (47, 41), (40, 45), (6, 45))), cloth, line, 8, flat=0.25); im.alpha_composite(back); d = ImageDraw.Draw(im)
    d.polygon([(21, 9), (2, 45), (36, 45)], fill=rgb(cloth[2]) + (255,), outline=rgb(line) + (255,)); d.polygon([(21, 11), (4, 44), (12, 44)], fill=rgb(cloth[3]) + (255,)); d.polygon([(21, 18), (13, 45), (28, 45)], fill=rgb(inside) + (255,)); d.polygon([(21, 18), (28, 45), (34, 45)], fill=rgb(cloth[1]) + (255,)); d.line((21, 18, 28, 44), fill=rgb(line) + (255,)); d.line((21, 18, 13, 44), fill=rgb(line) + (255,))
    for x, y in ((21, 4), (20, 6), (22, 6), (21, 7)): d.point((x, y), fill=rgb(cloth[0]) + (255,))
    d.line((3, 45, 0, 47), fill=rgb("c8b898") + (255,)); d.line((44, 44, 47, 47), fill=rgb("c8b898") + (255,)); return im


def lattice(w, h, foot, head, colours=("2c3240", "566078", "8c98ac"), arms=()):
    """A mast of iron bars. foot, head: half of its width below and above; arms: (y, half of the length)."""
    im = empty(w, h); d = ImageDraw.Draw(im); c = w / 2 - 0.5; dark, mid, light = [rgb(v) + (255,) for v in colours]; half = lambda y: head + (foot - head) * max(0, y - 6) / (h - 6)
    y, side = h - 2, 1
    while y > 8:
        up = max(6, y - max(6, half(y) * 1.5)); d.line((c - half(y) * side, y, c + half(up) * side, up), fill=mid); d.line((c + half(y) * side, y, c - half(up) * side, up), fill=dark); d.line((c - half(up), up, c + half(up), up), fill=mid); y = up
    for s, colour in ((-1, light), (1, mid)):
        d.line((c + s * half(6), 6, c + s * half(h - 1), h - 1), fill=colour); d.line((c + s * half(6) + s, 6, c + s * half(h - 1) + s, h - 1), fill=dark)
    d.line((c - 0.5, 0, c - 0.5, 7), fill=light); d.line((c + 0.5, 0, c + 0.5, 7), fill=dark)
    for y, long in arms:
        d.polygon([(c - long, y), (c, y - 5), (c + long, y), (c, y + 1)], outline=dark); d.line((c - long, y, c + long, y), fill=light); d.line((c - long, y + 1, c + long, y + 1), fill=dark)
        for x in (c - long + 1, c + long - 1): d.line((x, y + 2, x, y + 5), fill=rgb("a85c3c") + (255,)); d.point((x, y + 3), fill=rgb("e0a078") + (255,))
    return im


def turbine(p, tower=("5c6478", "98a2b4", "ccd4dc", "f0f4f0"), line="2a3040"):
    """One of eight pictures of a wind turbine, 4 x 6 tiles: its three wings make a third of a turn."""
    im = empty(64, 96); paste(im, shadow(26, 9, 90), 19, 87); im = over(im, form(mask(64, 96, ("p", (30, 30), (34, 30), (36, 93), (28, 93)), ("r", 25, 89, 39, 95, 1)), tower, line, 3)); cx, cy = 32, 30
    for i in range(3):
        a = math.tau * (i / 3 + p / PHASES / 3) - 0.4; ux, uy = math.cos(a), math.sin(a); im = over(im, form(mask(64, 96, ("p", (cx + uy * 1.5, cy - ux * 1.5), (cx + ux * 9 + uy * 3.6, cy + uy * 9 - ux * 3.6), (cx + ux * 29, cy + uy * 29), (cx + ux * 8 - uy * 1.2, cy + uy * 8 + ux * 1.2))), tower[1:], line, 2, flat=0.4))
    return over(im, form(mask(64, 96, ("o", 27.5, 25.5, 36.5, 34.5)), ("a03c34", "d86450", "f8a888"), line, 4))


def rod(p, iron=("3c4254", "6c7688", "a4b0bc", "dce4e4"), line="1c2030"):
    """One of eight pictures of a lightning rod on a stone foot, 2 x 4 tiles."""
    im = empty(32, 64); paste(im, shadow(26, 9, 90), 3, 54); im = over(im, form(mask(32, 64, ("p", (8, 62), (10, 52), (22, 52), (24, 62))), ("4c4c58", "70707c", "9494a0", "b8b8bc"), line, 4), form(mask(32, 64, ("r", 14, 10, 18, 54)), iron, line, 2), form(mask(32, 64, ("p", (16, 0), (18.4, 12), (13.6, 12))), iron, line, 2))
    for y in (22, 30, 38): im = over(im, form(mask(32, 64, ("o", 11, y, 21, y + 6)), ("6c3424", "a85c38", "dc9464"), line, 3))
    im = over(im, form(mask(32, 64, ("o", 11, 9, 21, 19)), iron, line, 5))
    if p % 4 < 2: paste(im, zigzag(16, 12, "f0c030", "ffffd0", 40 + p), 15 if p < 4 else 1, 5)
    return im


# --- the savanna, the lake and the moor ------------------------------------------------------------------------------------------

def termites(clay=("6c3c28", "985c3c", "c08458", "e0b080"), line="38201c", seed=1):
    """A hill that termites built, 2 x 3 tiles."""
    r = random.Random(seed); peaks = [("p", (x - w, 44), (x - w * 0.45, y + 6), (x, y), (x + w * 0.5, y + 7), (x + w, 44)) for x, y, w in ((9, 20 + r.randint(0, 4), 8), (16, 2 + r.randint(0, 3), 9), (23, 14 + r.randint(0, 5), 8))]
    im = form(mask(32, 45, ("o", 1, 32, 31, 45), *peaks), clay, line, 6, facets=54, seed=seed); d = ImageDraw.Draw(im)
    for x, y in ((12, 29), (19, 35), (21, 25), (15, 18), (8, 37), (25, 40), (15, 41)): d.rectangle((x, y, x + 1, y + 1), fill=rgb(line) + (255,)); d.line((x, y + 2, x + 1, y + 2), fill=rgb(clay[3]) + (255,))
    return stand(im, 2, 3, 90, 32, 0)


def baobab(crown, bark=("4c3c38", "786458", "a08c78", "c8b498"), line="281e20"):
    """A very old and thick tree, 6 x 6 tiles. crown: picture of a flat tree top, 48 x 32 pixels."""
    crown = crown.copy(); px = crown.load(); swing = waves(5, 2)
    for x in range(48):
        low = 27 + swing[x] + (2 if 6 < x % 24 < 18 else 0)
        for y in range(low, crown.height): px[x, y] = (0, 0, 0, 0)
        for y, f in ((low - 1, 0.42), (low - 2, 0.7), (low - 3, 0.84)): px[x, y] = shade(px[x, y][:3], f) + (px[x, y][3],)
    im = empty(96, 96); paste(im, shadow(74, 20, 90), 11, 75); trunk = mask(96, 96, ("p", (26, 92), (32, 78), (31, 46), (40, 40), (57, 40), (65, 47), (64, 78), (71, 92), (60, 90), (54, 93), (42, 93), (37, 90)), ("l", 8, (38, 46), (26, 32)), ("l", 8, (58, 46), (70, 32)), ("l", 7, (47, 44), (47, 22)))
    im.alpha_composite(form(trunk, bark, line, 11)); d = ImageDraw.Draw(im)
    for x, y0, y1 in ((38, 52, 84), (44, 48, 76), (51, 56, 88), (58, 50, 80)): d.line((x, y0, x - 1, (y0 + y1) // 2), fill=rgb(bark[0]) + (255,)); d.line((x - 1, (y0 + y1) // 2, x + 1, y1), fill=rgb(bark[0]) + (255,))
    for y in range(40, 56):
        for x in range(96):
            c = im.getpixel((x, y))
            if c[3] == 255: im.putpixel((x, y), shade(c[:3], 0.55 + (y - 40) * 0.028) + (255,))
    for x, y in ((0, 14), (48, 14), (24, 2)): paste(im, crown, x, y)
    return im


def willow(leaf=("2c5440", "407450", "5c9860", "8cbc74"), bark=("44342c", "6c5444", "947860"), line="1c3028", seed=3):
    """A weeping willow, 4 x 5 tiles."""
    im = empty(64, 80); paste(im, shadow(50, 14, 80), 7, 66); im.alpha_composite(form(mask(64, 80, ("p", (24, 78), (29, 62), (28, 34), (37, 34), (36, 62), (42, 78))), bark, "241c1c", 4)); dome = form(mask(64, 80, ("o", 6, 2, 58, 44), ("o", 1, 16, 30, 46), ("o", 34, 16, 63, 46)), leaf, line, 14); im.alpha_composite(dome); d = ImageDraw.Draw(im); r = random.Random(seed)
    for _ in range(70):
        a, b = r.randrange(6, 58), r.randrange(4, 32)
        if im.getpixel((a, b))[3] and im.getpixel((a + 1, b + 1))[3]: im.putpixel((a, b), rgb(leaf[3]) + (255,)); im.putpixel((a + 1, b + 1), rgb(leaf[1]) + (255,))
    for x in range(2, 62, 2):
        low = round(66 - abs(x - 32) * 0.12 - r.randint(0, 12) - (12 if 25 < x < 39 else 0)); y = r.randint(16, 30)
        d.line((x, y, x, low), fill=rgb(leaf[r.choice((1, 1, 2))]) + (255,)); d.line((x + 1, y + 3, x + 1, low - 2), fill=rgb(r.choice((leaf[0], line))) + (255,))
        for j in range(y, low, 5): d.point((x - 1, j + x % 3), fill=rgb(leaf[3]) + (255,))
    return im


def lotus(petal=("a83c6c", "d8709c", "f0a4c0", "fcdce8"), pad=("245844", "3c8058", "5ca070", "8cc48c"), line="4c1c3c"):
    """A water lily as large as a boat, 4 x 3 tiles."""
    im = empty(64, 48); leaf = form(mask(64, 48, ("o", 0, 20, 64, 48), ("-", ("p", (32, 34), (52, 49), (62, 44)))), pad, "18382c", 5, flat=0.4); im.alpha_composite(leaf); d = ImageDraw.Draw(im)
    for a in range(200, 520, 32): d.line((32, 34, 32 + math.cos(math.radians(a)) * 25, 34 + math.sin(math.radians(a)) * 10), fill=rgb(pad[1]) + (255,))
    for count, long, wide, start, y0, lift, first in ((9, 23, 6, 0.3, 32, 0.25, 0), (7, 17, 5, 0.6, 30, 0.6, 1)):
        for a in sorted((start + math.tau * i / count for i in range(count)), key=math.sin):
            x, y = math.cos(a), math.sin(a) * 0.5 - lift; n = math.hypot(x, y); u, v = -y / n * wide, x / n * wide; tip, bow = (32 + x * long, y0 + y * long), (32 + x * long * 0.55, y0 + y * long * 0.55)
            im.alpha_composite(form(mask(64, 48, ("p", (32 - u * 0.4, y0 - v * 0.4), (bow[0] + u, bow[1] + v), tip, (bow[0] - u, bow[1] - v), (32 + u * 0.4, y0 + v * 0.4))), petal[first:], line, 3))
    im.alpha_composite(form(mask(64, 48, ("o", 26, 22, 38, 32)), ("c08828", "f0c848", "fff0a0"), "7c5018", 4)); return im


# --- snow, mountains and sewers --------------------------------------------------------------------------------------------------

def snowman(snow=("8c9cc0", "acbcd8", "ccd8ea", "e8f0f8"), line="4c5880"):
    """A snowman with hat and scarf, 2 x 3 tiles."""
    im = form(mask(32, 46, ("o", 4, 23, 28, 46)), snow, line, 10); im = over(im, form(mask(32, 46, ("o", 8, 9, 24, 26)), snow, line, 8), form(mask(32, 46, ("r", 10, 1, 22, 9), ("r", 6, 8, 26, 11, 1)), ("28283c", "3c3e58", "5c6080"), "181828", 4)); d = ImageDraw.Draw(im)
    d.line((10, 7, 22, 7), fill=rgb("b04840") + (255,)); d.polygon([(8, 23), (24, 23), (23, 26), (9, 26)], fill=rgb("b04840") + (255,)); d.rectangle((19, 25, 22, 33), fill=rgb("b04840") + (255,)); d.line((9, 23, 23, 23), fill=rgb("d87060") + (255,)); d.line((19, 26, 19, 32), fill=rgb("d87060") + (255,)); d.line((19, 33, 22, 33), fill=rgb("742c30") + (255,))
    for x, y in ((13, 15), (18, 15), (13, 16), (18, 16), (15, 31), (15, 36), (15, 41)): d.point((x, y), fill=rgb("24243a") + (255,))
    d.polygon([(15, 17), (16, 19), (9, 20)], fill=rgb("e08838") + (255,)); d.line((3, 30, 7, 33), fill=rgb("4c3830") + (255,)); d.line((1, 26, 3, 30), fill=rgb("4c3830") + (255,)); d.line((28, 28, 25, 33), fill=rgb("4c3830") + (255,)); d.line((30, 24, 28, 28), fill=rgb("4c3830") + (255,)); return stand(im, 2, 3, 80, 30)


def igloo(snow=("7c90b8", "9cb0d0", "bccce2", "dce6f2"), line="485884"):
    """A house of snow blocks, 5 x 3 tiles."""
    im = form(mask(80, 46, ("o", 14, 2, 78, 84), ("-", ("r", 0, 43, 80, 90))), snow, line, 22); d = ImageDraw.Draw(im); inside = im.getchannel("A")
    for i, y in enumerate((14, 23, 32)):
        half = 32 * math.sqrt(max(0.0, 1 - ((43 - y) / 41) ** 2)); d.arc((46 - half, y - 4, 46 + half, y + 5), 0, 180, fill=rgb(snow[0]) + (255,))
        for j in range(-3, 4): x = 46 + (j + (0.5 if i % 2 else 0)) * half / 3.2; b = y + 4; abs(x - 46) < half - 3 and d.line((x, b, x + (x - 46) * 0.06, b + 7), fill=rgb(snow[0]) + (255,))
    im.putalpha(inside); im = over(im, form(mask(80, 46, ("o", 0, 16, 34, 68), ("-", ("r", 0, 45, 80, 90))), snow, line, 8), form(mask(80, 46, ("o", 7, 23, 27, 66), ("-", ("r", 0, 45, 80, 90))), ("1c2440", "28325a"), line, 6)); return stand(im, 5, 3, 80, 78, 0)


def sledge(wood=("6c4028", "a0683c", "cc9458", "ecc088"), iron="5c6480", line="34201c"):
    """A wooden sledge, 2 x 1 tiles."""
    im = empty(32, 16); d = ImageDraw.Draw(im); paste(im, shadow(32, 6, 70), 0, 10); d.arc((-2, 4, 9, 14), 90, 270, fill=rgb(line) + (255,)); d.line((4, 14, 30, 14), fill=rgb(line) + (255,)); d.line((4, 13, 30, 13), fill=rgb(iron) + (255,))
    for x in (9, 18, 27): d.rectangle((x, 8, x + 1, 12), fill=rgb(wood[0]) + (255,))
    for i, y in enumerate((3, 6)): slab(d, 4, y, 30, y + 3, wood[i:i + 3], line)
    d.line((3, 6, 0, 2), fill=rgb("c8b890") + (255,)); return im


def punch_bag(wood=("4c3428", "7c5840", "ac8058"), leather=("5c2024", "903834", "bc5c4c", "e08c74"), line="201618"):
    """A heavy bag in its frame, 2 x 3 tiles."""
    im = empty(32, 48); paste(im, shadow(32, 10, 80), 0, 38)
    for x in (1, 27): im = over(im, form(mask(32, 48, ("r", x, 3, x + 4, 47)), wood, line, 2))
    im = over(im, form(mask(32, 48, ("r", 0, 1, 32, 6)), wood, line, 3), form(mask(32, 48, ("r", 10, 13, 22, 38, 4)), leather, line, 6)); d = ImageDraw.Draw(im)
    for y in range(6, 13, 2): d.point((15 + (y // 2) % 2, y), fill=rgb("a8a8b0") + (255,))
    d.line((11, 18, 20, 18), fill=rgb("e8d8b0") + (255,)); d.line((11, 19, 20, 19), fill=rgb("a89070") + (255,)); d.line((11, 32, 20, 32), fill=rgb(leather[0]) + (255,)); return im


def cairn(stone=("54545c", "7c7c80", "a4a49c", "ccccbc"), line="2a2a34"):
    """Flat stones that somebody has piled up, 1 x 2 tiles."""
    im = empty(16, 30)
    for x0, y0, x1, y1 in ((0, 21, 16, 30), (2, 14, 14, 23), (3, 8, 12, 16), (5, 3, 11, 10), (6, 0, 10, 5)): im = over(im, form(mask(16, 30, ("o", x0, y0, x1, y1)), stone, line, 4))
    return stand(im, 1, 2, 80, 16, 0)


def pennants(colours=("d05048", "e8b848", "58a068", "5088c0", "e8e4d8"), wood=("4c3428", "7c5840", "ac8058"), line="201618"):
    """A line with flags between two posts, 6 x 3 tiles. Only its posts are solid."""
    im = empty(96, 48); d = ImageDraw.Draw(im); y_at = lambda x: 5 + 9 * (1 - ((x - 48) / 42) ** 2); d.line([(x, y_at(x)) for x in range(6, 91)], fill=rgb(line) + (255,))
    for i, x in enumerate(range(12, 82, 9)):
        c = colours[i % len(colours)]; y = y_at(x + 3); d.polygon([(x, y + 1), (x + 7, y_at(x + 7) + 1), (x + 4, y + 11)], fill=rgb(c) + (255,), outline=shade(c, 0.45) + (255,)); d.line((x + 2, y + 2, x + 3, y + 7), fill=mix(c, "ffffff", 0.4) + (255,))
    for x in (3, 88): paste(im, shadow(14, 6, 80), x - 5, 42); im = over(im, form(mask(96, 48, ("r", x, 0, x + 5, 47, 1)), wood, line, 3))
    return im


def weights(iron=("2c3040", "50586c", "8490a4", "b8c4d0"), line="14161f"):
    """A heavy bar with discs, 2 x 1 tiles."""
    im = empty(32, 16); paste(im, shadow(32, 6, 80), 0, 10); im = over(im, form(mask(32, 16, ("r", 2, 7, 30, 10)), iron[1:], line, 2))
    for x in (3, 21): im = over(im, form(mask(32, 16, ("o", x, 1, x + 8, 15)), iron, line, 3))
    return im


def trophy(gold=("7c4c14", "b88424", "ecc048", "fff0a0"), stone=("54545c", "7c7c80", "a4a49c", "ccccbc"), line="2a2024"):
    """The belt of a champion on a stone, 2 x 3 tiles."""
    im = empty(32, 48); paste(im, shadow(32, 12, 90), 0, 36); im = over(im, form(mask(32, 48, ("r", 3, 24, 29, 46, 2), ("r", 1, 22, 31, 28, 1), ("r", 0, 42, 32, 48, 1)), stone, line, 5), form(mask(32, 48, ("p", (1, 11), (11, 8), (21, 8), (31, 11), (31, 18), (21, 21), (11, 21), (1, 18))), ("5c2024", "8c3430", "b45448"), line, 4), form(mask(32, 48, ("o", 8, 4, 24, 24)), gold, line, 6))
    im = over(im, form(mask(32, 48, ("o", 12, 8, 20, 20)), gold[1:], line, 4)); d = ImageDraw.Draw(im); paste(im, art("..a..\n..a..\naaaaa\n.aaa.\n.a.a.", {"a": "fffbe0"}), 14, 11)
    for x in (4, 27): d.rectangle((x, 12, x + 1, 16), fill=rgb(gold[2]) + (255,))
    return im


def giant_flower(petal=("7c2030", "b4383c", "dc6450", "f49c7c"), spot="fcd8bc", leaf=("244c34", "3c7444", "64a058", "9ccc78"), line="34141c"):
    """A flower as large as a hut, 5 x 4 tiles."""
    im = empty(80, 64); paste(im, shadow(76, 22, 90), 2, 42)
    for a in (150, 200, 340, 30, 95): x, y = math.cos(math.radians(a)), math.sin(math.radians(a)) * 0.55; im.alpha_composite(form(mask(80, 64, ("p", (40 - y * 9, 40 + x * 7), (40 + x * 24 - y * 12, 40 + y * 24 + x * 6), (40 + x * 39, 40 + y * 39), (40 + x * 24 + y * 12, 40 + y * 24 - x * 6), (40 + y * 9, 40 - x * 7))), leaf, "16301f", 5))
    for a in (270, 198, 342, 126, 54):
        x, y = 40 + math.cos(math.radians(a)) * 19, 34 + math.sin(math.radians(a)) * 13; one = form(mask(80, 64, ("o", x - 14, y - 11, x + 14, y + 11)), petal, line, 9); im.alpha_composite(dots(one, [(x - 6, y - 3, 1.5), (x + 3, y - 5, 1.5), (x + 6, y + 2, 1.5), (x - 2, y + 4, 1.5), (x - 8, y + 3, 1)], spot))
    im.alpha_composite(form(mask(80, 64, ("o", 27, 24, 53, 45)), ("8c3c1c", "c8702c", "f0a848", "fcdc88"), line, 5)); im.alpha_composite(form(mask(80, 64, ("o", 31, 27, 49, 41)), ("2c1018", "481c24"), line, 4)); return im


def tank(p, liquid=("1c6c40", "34a858", "78e07c", "d4ffc0"), iron=("343c4c", "5c687c", "8c9cac", "c4d0d8"), line="181c28", creature=None):
    """One of eight pictures of a glass tank with something bubbling, 2 x 4 tiles."""
    im = empty(32, 64); paste(im, shadow(32, 12, 100), 0, 52); im = over(im, form(mask(32, 64, ("r", 4, 12, 28, 54, 3)), liquid[:3], line, 7, flat=0.3)); d = ImageDraw.Draw(im); r = random.Random(3)
    if creature: paste(im, creature, 16 - creature.width // 2, 34 - creature.height // 2 + (0, 0, 1, 1, 2, 2, 1, 1)[p])
    for _ in range(9): x, y = r.randrange(8, 24), (r.randrange(40) - p * 5) % 40 + 13; d.rectangle((x, y, x + 1, y + 1), fill=rgb(liquid[3]) + (255,))
    d.line((7, 15, 7, 50), fill=rgb("f0fff0") + (255,)); d.line((9, 15, 9, 30), fill=rgb(liquid[3]) + (255,)); im = over(im, form(mask(32, 64, ("r", 2, 50, 30, 63, 2)), iron, line, 5), form(mask(32, 64, ("r", 2, 4, 30, 14, 2), ("r", 11, 0, 21, 6, 1)), iron, line, 5)); d = ImageDraw.Draw(im)
    for i, x in enumerate((8, 14, 20)): d.rectangle((x, 55, x + 2, 57), fill=rgb(("e85c4c", "f0c84c", "5cd07c")[i] if (p + i * 3) % 8 < 5 else "2c2c34") + (255,))
    return im


def light_shaft(w=48, h=80, colour="e8f4c8", alpha=62):
    """Light that falls through a hole in the ceiling, 3 x 5 tiles. Lies over everything."""
    im = empty(w, h); px = im.load(); c = rgb(colour)
    for y in range(h):
        for x in range(w):
            half = 8 + (w / 2 - 9) * y / h; d = abs(x - w / 2 + 0.5); foot = ((x - w / 2 + 0.5) / (w / 2 - 1)) ** 2 + ((y - h + 9) / 8) ** 2
            if foot < 1: px[x, y] = c + (round(alpha * 1.25),)
            elif d < half and y < h - 9: px[x, y] = c + (round(alpha * (0.45 + 0.55 * y / h) * (1 if d < half - 3 else 0.55)),)
    return im


def valve(colours=("7c2c28", "b84c3c", "e07c5c"), iron=("343c4c", "5c687c", "8c9cac", "c4d0d8"), line="181c28"):
    """A pipe with a red wheel, 1 x 2 tiles."""
    im = form(mask(16, 30, ("r", 5, 8, 11, 30), ("r", 3, 26, 13, 30, 1)), iron, line, 3); wheel_ = form(mask(16, 16, ("o", 1, 1, 15, 15), ("-", ("o", 4, 4, 12, 12)), ("l", 1.6, (3, 8), (13, 8)), ("l", 1.6, (8, 3), (8, 13)), ("o", 6, 6, 10, 10)), colours, line, 3); paste(im, wheel_, 0, 2); return stand(im, 1, 2, 80, 14, 0)


# --- earth, cliffs, honey and floating stones ------------------------------------------------------------------------------------

def molehill(clay=("5c3c28", "84583a", "ac7c52", "d0a478"), line="38241a", seed=1):
    """A heap of thrown up earth with a hole in its top, 2 x 2 tiles."""
    im = form(mask(32, 26, ("o", 1, 5, 31, 42), ("-", ("r", 0, 25, 32, 44))), clay, line, 10, facets=30, seed=seed); im = over(im, form(mask(32, 26, ("o", 9, 4, 23, 12)), ("1c120e", "2c1c14"), line, 3)); return stand(im, 2, 2, 80, 32, 0)


def hole(rim=("9c7450", "c09468"), dark=("1c120e", "2c1c14"), line="4c3424"):
    """The little hole of somebody who lives in the earth, 1 x 1 tile."""
    im = empty(16, 16); d = ImageDraw.Draw(im); d.ellipse((1, 4, 14, 13), fill=rgb(rim[0]) + (255,)); d.arc((1, 4, 14, 13), 180, 330, fill=rgb(rim[1]) + (255,)); d.ellipse((3, 6, 12, 12), fill=rgb(line) + (255,)); d.ellipse((4, 7, 11, 12), fill=rgb(dark[0]) + (255,)); return im


def mine_gate(wood=("4c3020", "785034", "a47850", "c8a070"), line="241812", glow="f8d070"):
    """Props that hold up the roof of a tunnel with a lamp between them, 6 x 4 tiles. Only its posts are solid."""
    im = empty(96, 64)
    for x in (4, 84): paste(im, shadow(18, 8, 90), x - 5, 56); im = over(im, form(mask(96, 64, ("r", x, 8, x + 8, 63, 1)), wood, line, 3))
    for a, b in ((10, 25), (86, 71)): im = over(im, form(mask(96, 64, ("l", 5, (a, 29), (b, 11))), wood, line, 3))
    im = over(im, form(mask(96, 64, ("p", (0, 3), (96, 1), (96, 11), (0, 12))), wood, line, 4), form(mask(96, 64, ("r", 43, 17, 53, 29, 2)), ("3c4254", "6c7688", "a4b0bc"), line, 2)); d = ImageDraw.Draw(im); d.line((48, 11, 48, 17), fill=rgb(line) + (255,)); d.rectangle((45, 20, 50, 26), fill=rgb(glow) + (255,)); d.rectangle((46, 21, 48, 24), fill=rgb("fffbe0") + (255,)); return im


def windsock(p, colours=("d8584c", "ece8dc"), pole=("5c6478", "98a2b4", "ccd4dc"), line="2a3040"):
    """One of eight pictures of a striped sock on a pole that shows the wind, 3 x 4 tiles."""
    im = empty(48, 64); paste(im, shadow(14, 6, 80), 0, 57); im = over(im, form(mask(48, 64, ("r", 4, 1, 9, 63, 1)), pole, line, 2)); d = ImageDraw.Draw(im)
    for x in range(35):
        half = 6 - x * 0.1; y = 11 + x * 0.1 + math.sin(math.tau * (x / 34 - p / 8)) * 2.2 * x / 34; c = rgb(colours[x // 7 % 2]); d.line((9 + x, y - half, 9 + x, y + half), fill=rgb(line) + (255,))
        if 0 < x < 34: d.line((9 + x, y - half + 1, 9 + x, y + half - 1), fill=c + (255,)); d.line((9 + x, y + 1, 9 + x, y + half - 1), fill=shade(c, 0.8) + (255,))
    return im


def lighthouse(white=("8c94a8", "b0b8c4", "d0d4d8", "ece8e0"), red=("6c2830", "a03c3c", "c86054", "e48c7c"), line="2c2c3c", glow="ffe890"):
    """A round tower with red bands and a lamp, 4 x 8 tiles."""
    im = empty(64, 128); paste(im, shadow(62, 24, 90), 1, 104); body = mask(64, 128, ("p", (20, 40), (44, 40), (52, 118), (12, 118)), ("o", 12, 112, 52, 126)); im.alpha_composite(Image.composite(form(body, red, line, 15), form(body, white, line, 15), mask(64, 128, ("r", 0, 52, 64, 69), ("r", 0, 87, 64, 104)))); iron = ("3c4254", "5c6478", "8c98ac")
    im = over(im, form(mask(64, 128, ("r", 22, 17, 42, 37, 2)), ("d8a040", glow, "fffbe0"), line, 6), form(mask(64, 128, ("r", 15, 35, 49, 42, 1)), iron, line, 3), form(mask(64, 128, ("p", (18, 20), (32, 4), (46, 20))), red, line, 5)); d = ImageDraw.Draw(im); d.line((32, 0, 32, 5), fill=rgb(line) + (255,)); d.line((28, 21, 28, 34), fill=rgb(line) + (255,)); d.line((36, 21, 36, 34), fill=rgb(line) + (255,))
    for y in (60, 78): d.rounded_rectangle((29, y, 34, y + 8), 2, fill=rgb(line) + (255,)); d.rectangle((30, y + 2, 32, y + 6), fill=rgb("5c84a8") + (255,))
    d.rounded_rectangle((26, 104, 38, 124), 5, fill=rgb(line) + (255,)); d.rounded_rectangle((28, 106, 36, 123), 4, fill=rgb("7c5438") + (255,)); d.line((32, 107, 32, 123), fill=rgb("54382a") + (255,)); return im


def windmill(p, stone=("6c6458", "948a78", "b8ae98", "d8d0b8"), roof=("5c2c28", "8c443c", "b4685a"), sail=("a89c80", "d8d0b0"), line="2c2428"):
    """One of eight pictures of an old mill whose sails turn slowly, 6 x 7 tiles."""
    im = empty(96, 112); paste(im, shadow(64, 24, 90), 16, 88); im = over(im, form(mask(96, 112, ("p", (34, 44), (62, 44), (72, 104), (24, 104)), ("o", 24, 98, 72, 111)), stone, line, 14), form(mask(96, 112, ("p", (30, 46), (36, 32), (48, 26), (60, 32), (66, 46))), roof, line, 7)); d = ImageDraw.Draw(im)
    for y, half in ((56, 14), (68, 17), (80, 20)):
        for x in range(-half, half, 9): d.line((48 + x + y % 5, y, 48 + x + y % 5 + 4, y), fill=rgb(stone[0]) + (255,))
    d.rounded_rectangle((41, 88, 55, 110), 6, fill=rgb(line) + (255,)); d.rounded_rectangle((43, 90, 53, 109), 5, fill=rgb("6c4830") + (255,)); d.line((48, 91, 48, 109), fill=rgb("48301f") + (255,)); d.rectangle((44, 66, 51, 74), fill=rgb(line) + (255,)); d.rectangle((45, 67, 50, 73), fill=rgb("f0c870") + (255,)); d.line((47, 67, 47, 73), fill=rgb(line) + (255,))
    for i in range(4):
        a = math.tau * (i / 4 + p / 32) + 0.2; ux, uy = math.cos(a), math.sin(a); at = lambda r, s: (48 + ux * r - uy * s, 40 + uy * r + ux * s); d.polygon([at(10, 0), at(39, 0), at(39, 10), at(10, 8)], fill=rgb(sail[1]) + (255,), outline=rgb(line) + (255,))
        for r in (17, 24, 31): d.line([at(r, 1), at(r, 9)], fill=rgb(sail[0]) + (255,))
        d.line([at(11, 5), at(38, 5)], fill=rgb(sail[0]) + (255,)); d.line([at(0, 0), at(39, 0)], fill=rgb(line) + (255,), width=3); d.line([at(2, 0), at(38, 0)], fill=rgb("94684a") + (255,))
    d.ellipse((44, 36, 52, 44), fill=rgb(line) + (255,)); d.ellipse((46, 38, 50, 42), fill=rgb("b8ae98") + (255,)); return im


def skep(straw=("7c5420", "b08434", "d4ac50", "ecd488"), line="3c2814"):
    """An old beehive of straw, 2 x 2 tiles."""
    im = form(mask(28, 28, ("o", 1, 0, 27, 40), ("-", ("r", 0, 27, 28, 42))), straw, line, 10); inside = im.getchannel("A"); d = ImageDraw.Draw(im)
    for y in range(4, 27, 5): d.arc((-2, y - 6, 29, y + 3), 20, 160, fill=rgb(straw[0]) + (255,)); d.arc((-2, y - 5, 29, y + 4), 100, 160, fill=rgb(straw[3]) + (255,))
    d.ellipse((10, 19, 18, 29), fill=rgb(line) + (255,)); im.putalpha(inside); return stand(im, 2, 2, 80, 30, 1)


def hive_box(colours, line="2c2430", roof=("6c7080", "9ca0ac", "c4c8cc")):
    """The wooden box of a beekeeper, 1 x 2 tiles."""
    im = empty(16, 27); d = ImageDraw.Draw(im); [d.rectangle((x, 22, x + 1, 26), fill=rgb(line) + (255,)) for x in (2, 12)]; im = over(im, form(mask(16, 27, ("r", 1, 5, 15, 24)), colours, line, 3), form(mask(16, 27, ("r", 0, 1, 16, 7, 1)), roof, line, 2)); d = ImageDraw.Draw(im); d.line((2, 14, 13, 14), fill=rgb(colours[0]) + (255,)); d.rectangle((5, 19, 10, 20), fill=rgb("201828") + (255,)); d.line((5, 21, 10, 21), fill=rgb(colours[-1]) + (255,)); return stand(im, 1, 2, 80, 16, 0)


def honey_pot(clay=("6c3c28", "985c3c", "c08458", "e0b080"), honey=("b87818", "e4a830", "fcdc78"), line="341c14"):
    """A pot that runs over, 1 x 1 tile."""
    im = over(form(mask(14, 14, ("o", 0, 3, 14, 15), ("-", ("r", 0, 14, 14, 20))), clay, line, 4), form(mask(14, 14, ("r", 2, 1, 12, 5, 1), ("r", 3, 4, 6, 9, 1), ("r", 8, 4, 10, 7, 1)), honey, line, 2)); return stand(im, 1, 1, 70, 14, 0)


def scarecrow(coat=("2c4468", "44648c", "6c8cb0"), straw=("9c7830", "d0a848", "ecd488"), line="241c20"):
    """Somebody of straw with hat and coat, 3 x 3 tiles."""
    im = empty(48, 48); paste(im, shadow(22, 8, 80), 13, 40); wood = ("4c3020", "785034", "a47850"); im = over(im, form(mask(48, 48, ("r", 22, 6, 26, 46)), wood, line, 2), form(mask(48, 48, ("r", 2, 19, 46, 23)), wood, line, 2)); d = ImageDraw.Draw(im)
    for x, way in ((3, -1), (44, 1)): [d.line((x, 21, x + way * 3, 21 + i), fill=rgb(straw[1 + i % 2]) + (255,)) for i in (-4, -2, 0, 2, 4)]
    im = over(im, form(mask(48, 48, ("p", (6, 17), (42, 17), (42, 25), (33, 26), (34, 39), (14, 39), (15, 26), (6, 25))), coat, line, 6), form(mask(48, 48, ("o", 17, 5, 31, 19)), straw, line, 5), form(mask(48, 48, ("r", 11, 6, 37, 9, 1), ("p", (17, 7), (20, 0), (29, 0), (31, 7))), ("5c3c28", "84583a", "ac7c52"), line, 3)); d = ImageDraw.Draw(im)
    for x in (21, 26): d.point((x, 11), fill=rgb(line) + (255,)); d.point((x, 12), fill=rgb(line) + (255,))
    d.line((21, 15, 26, 15), fill=rgb(line) + (255,)); d.rectangle((17, 31, 22, 35), fill=rgb("b85c48") + (255,)); d.line((24, 24, 24, 38), fill=rgb(coat[0]) + (255,)); [d.line((x, 39, x + 1, 42), fill=rgb(straw[1]) + (255,)) for x in range(15, 34, 3)]; return im


def fruit_tree(crown=("4c4c24", "6c6c2c", "94903c", "c0b858"), fruit=("8c2820", "d04c38", "f4a088"), bark=("44302a", "6c5040", "947458"), line="28241a", seed=1):
    """A round tree with fruit, 3 x 4 tiles."""
    im = empty(48, 64); paste(im, shadow(44, 16, 90), 2, 47); im = over(im, form(mask(48, 64, ("p", (20, 36), (28, 36), (30, 60), (18, 60)), ("l", 4, (16, 61), (32, 61))), bark, line, 4)); leaves = form(mask(48, 46, ("o", 1, 12, 27, 42), ("o", 21, 12, 47, 42), ("o", 8, 0, 40, 32), ("o", 12, 18, 36, 46)), crown, line, 13); r = random.Random(seed); px = leaves.load()
    for _ in range(90):
        x, y = r.randrange(3, 44), r.randrange(3, 42)
        if all(px[x + i, y + j][3] and px[x + i, y + j][:3] != rgb(line) for i, j in ((0, 0), (1, 0), (2, 1), (0, 1))): c = shade(px[x, y], r.choice((0.86, 1.12))); px[x, y] = c; px[x + 1, y] = c; px[x + 2, y + 1] = c
    for _ in range(9):
        x, y = r.randrange(6, 40), r.randrange(8, 38)
        if all(px[x + i, y + j][3] for i in range(-2, 5) for j in range(-2, 5)): paste(leaves, art(".dd.\nabbd\ncbbd\n.dd.", {"a": fruit[2], "b": fruit[1], "c": fruit[1], "d": fruit[0]}), x, y)
    im.alpha_composite(leaves, (0, 0)); return im


def great_hive(wax=("7c4c14", "b07820", "dca838", "f8dc80"), line="38200e", glow="ffe478"):
    """The hive of a queen, higher than a house: 5 x 5 tiles."""
    im = empty(80, 80); paste(im, shadow(80, 28, 90), 0, 52); im = over(im, form(mask(80, 80, ("o", 6, 0, 74, 104), ("-", ("r", 0, 77, 80, 110)), ("o", 2, 62, 78, 79)), wax, line, 20)); inside = im.getchannel("A").point(lambda v: 255 if v == 255 else 0); comb = im.copy(); d = ImageDraw.Draw(comb); r = random.Random(5)
    for j, y in enumerate(range(6, 72, 9)):
        for i in range(-1, 8):
            x = i * 11 + (5 if j % 2 else 0) + 4; six = [(x + 5 * math.cos(math.tau * k / 6), y + 5 * math.sin(math.tau * k / 6)) for k in range(6)]
            if all(0 <= a < 80 and 0 <= b < 74 and inside.getpixel((int(a), int(b))) for a, b in six): luck = r.random(); d.polygon(six, fill=(rgb(glow) if luck < 0.22 else rgb(wax[0]) if luck < 0.75 else rgb(wax[1])) + (255,), outline=rgb(line if luck >= 0.22 else wax[1]) + (255,))
    im = Image.composite(comb, im, inside); return over(im, form(mask(80, 80, ("o", 29, 52, 51, 92), ("-", ("r", 0, 78, 80, 100))), ("180c08", "2c1810"), line, 4))


def floating(p, colours=("54307c", "8c58b4", "c494e0", "f4dcfc"), h=30):
    """One of eight pictures of a stone that hovers above the ground, 2 x 3 tiles."""
    im = empty(32, 48); up = round(2 + 2 * math.sin(math.tau * p / 8)); wide = 20 - up; paste(im, shadow(wide, 7, 90), 16 - wide // 2, 40); line, dark, light, gleam = map(rgb, colours); d = ImageDraw.Draw(im); y = 9 - up; m = y + h * 0.42
    d.polygon([(16, y), (24, m), (16, y + h), (8, m)], fill=dark + (255,), outline=line + (255,)); d.polygon([(15, y + 2), (18, m + 2), (15, y + h - 3), (9, m)], fill=light + (255,)); d.line([(14, y + 5), (11, m - 1)], fill=gleam + (255,)); d.line([(18, m + 2), (23, m)], fill=light + (255,)); return im


def gulls_rock(stone=("6c6c74", "94948f", "b8b4a4", "d8d4c0"), line="2c2c34"):
    """A pillar of rock with two small nests on it, 3 x 4 tiles."""
    im = form(mask(42, 58, ("p", (4, 14), (14, 3), (30, 5), (38, 16), (41, 48), (33, 57), (8, 57), (1, 46))), stone, line, 12, facets=26, seed=3); twig = ("5c4028", "8c6844", "b8946c")
    for x, y in ((8, 8), (21, 16)): im = over(im, form(mask(42, 58, ("o", x, y, x + 15, y + 8), ("-", ("o", x + 3, y + 1, x + 12, y + 5))), twig, line, 3), form(mask(42, 58, ("o", x + 4, y - 1, x + 8, y + 4)), ("a8c0cc", "dcecf0"), None, 3), form(mask(42, 58, ("o", x + 8, y, x + 12, y + 5)), ("a8c0cc", "dcecf0"), None, 3))
    return stand(im, 3, 4, 90, 46, 0)


# --- quarry, tower, temple and streets -------------------------------------------------------------------------------------------

def cube(w, h, top, colours=("7c7060", "a09480", "bcb09a", "d4cab4"), line="342c28"):
    """A block that has been sawn out of the rock. top: height of the face that can be seen from above."""
    im = empty(w, h); d = ImageDraw.Draw(im); d.rounded_rectangle((0, 0, w - 1, h - 1), 1, fill=rgb(line) + (255,)); d.rectangle((1, 1, w - 2, top), fill=rgb(colours[2]) + (255,)); d.line((1, 1, w - 2, 1), fill=rgb(colours[3]) + (255,)); d.rectangle((1, top + 1, w - 2, h - 2), fill=rgb(colours[1]) + (255,)); d.line((1, top + 1, w - 2, top + 1), fill=rgb(colours[3]) + (255,)); d.line((w - 2, top + 2, w - 2, h - 2), fill=rgb(colours[0]) + (255,)); d.line((1, h - 2, w - 2, h - 2), fill=rgb(colours[0]) + (255,))
    for x in range(5, w - 3, 5): d.line((x, h - 6, x, h - 3), fill=rgb(colours[0]) + (255,))
    return im


def ore_cart(load=("6c4418", "b07c28", "e4bc50", "fff0a8"), iron=("343c4c", "5c687c", "8c9cac", "bcc8d0"), line="181c28"):
    """A cart full of ore, 2 x 2 tiles."""
    im = empty(32, 32); paste(im, shadow(32, 10, 90), 0, 22); im = over(im, form(mask(32, 32, ("o", 4, 4, 14, 14), ("o", 11, 1, 22, 13), ("o", 18, 4, 28, 14)), load, line, 5, facets=12, seed=4), form(mask(32, 32, ("p", (1, 10), (31, 10), (27, 25), (5, 25))), iron, line, 5), form(mask(32, 32, ("r", 0, 9, 32, 13, 1)), iron, line, 2))
    for x in (6, 19): im = over(im, form(mask(32, 32, ("o", x, 21, x + 8, 30)), iron, line, 3))
    d = ImageDraw.Draw(im); [d.point((x, 17), fill=rgb(iron[3]) + (255,)) for x in (8, 15, 22)]; return im


def heap(colours, line, seed=1):
    """A heap of broken stone, 3 x 2 tiles."""
    im = form(mask(48, 28, ("o", 1, 3, 47, 54), ("-", ("r", 0, 27, 48, 60))), colours, line, 14, facets=70, seed=seed); return stand(im, 3, 2, 80, 48, 0)


def derrick(wood=("4c3424", "785438", "a47c54", "c8a47c"), line="241a18"):
    """A wooden crane that holds a block, 6 x 7 tiles. Only its foot is solid."""
    im = empty(96, 112); paste(im, shadow(50, 18, 90), 2, 94); paste(im, shadow(20, 7, 60), 72, 104)
    for a, b in (((8, 108), (26, 60)), ((46, 108), (28, 60))): im = over(im, form(mask(96, 112, ("l", 5, a, b)), wood, line, 3))
    im = over(im, form(mask(96, 112, ("r", 23, 14, 31, 110, 1)), wood, line, 3), form(mask(96, 112, ("l", 6, (14, 40), (86, 8))), wood, line, 3), form(mask(96, 112, ("r", 4, 104, 50, 111, 1)), wood, line, 3)); d = ImageDraw.Draw(im); rope = rgb("d0c0a0") + (255,); d.line((27, 16, 84, 9), fill=rope); d.line((82, 11, 82, 62), fill=rope); d.line((82, 62, 74, 70), fill=rope); d.line((82, 62, 90, 70), fill=rope); d.line((27, 16, 14, 40), fill=rope); d.ellipse((79, 6, 86, 13), fill=rgb(line) + (255,)); d.ellipse((81, 8, 84, 11), fill=rgb("a8b0b8") + (255,)); paste(im, cube(20, 17, 6), 72, 70); return im


def ammonite(stone=("54443c", "84705c", "b09c80", "dccaa8"), line="2c2222"):
    """A giant snail of stone from long ago, 4 x 4 tiles."""
    im = form(mask(62, 60, ("o", 0, 2, 62, 60)), ("5c564e", "7c766a", "98917f"), "34302c", 5, facets=22, seed=2); cx, cy = 31, 31
    for i in range(64, -1, -1):
        r = 4 + i * 0.33; a = i * 0.235; x, y = cx + math.cos(a) * r, cy + math.sin(a) * r; rr = 1.6 + r * 0.25; im = over(im, form(mask(62, 60, ("o", x - rr, y - rr, x + rr, y + rr)), stone, line if i % 3 == 0 else None, 4)) if rr > 1 else im
    return stand(im, 4, 4, 90, 62, 1)


def candelabra(p, iron=("241c34", "44385c", "6c5c88", "9c8cb8"), flame=("6c3cb0", "b084f0", "f0e0ff"), line="140f20"):
    """One of eight pictures of a candle stand with three quiet flames, 2 x 3 tiles."""
    im = empty(32, 48); paste(im, shadow(22, 8, 80), 5, 40); im = over(im, form(mask(32, 48, ("r", 14, 16, 18, 44), ("o", 8, 41, 24, 47), ("l", 3, (5, 18), (6, 24), (16, 27), (26, 24), (27, 18))), iron, line, 2)); d = ImageDraw.Draw(im)
    for i, (x, y) in enumerate(((5, 17), (16, 13), (27, 17))):
        d.rectangle((x - 2, y - 6, x + 1, y), fill=rgb("d8d0c8") + (255,)); d.line((x + 1, y - 6, x + 1, y), fill=rgb("a098a8") + (255,)); high = 5 + round(math.sin(math.tau * (p / 8 + i / 3))); d.polygon([(x - 2, y - 7), (x, y - 7 - high), (x + 1, y - 7)], fill=rgb(flame[1]) + (255,)); d.point((x - 1, y - 7), fill=rgb(flame[2]) + (255,)); d.point((x, y - 7), fill=rgb(flame[2]) + (255,)); d.point((x, y - 8), fill=rgb(flame[2]) + (255,))
    return im


def tall_clock(wood=("2c1c34", "4c3458", "705080", "9878a8"), gold=("8c6420", "d0a040", "f4dc88"), line="180f20"):
    """A clock as tall as a man that has stopped, 2 x 4 tiles."""
    im = empty(32, 64); paste(im, shadow(30, 10, 90), 1, 54); im = over(im, form(mask(32, 64, ("r", 6, 20, 26, 58)), wood, line, 4), form(mask(32, 64, ("r", 3, 54, 29, 63, 1)), wood, line, 4), form(mask(32, 64, ("p", (3, 24), (3, 10), (16, 1), (29, 10), (29, 24))), wood, line, 5), form(mask(32, 64, ("o", 7, 7, 25, 25)), gold, line, 3)); d = ImageDraw.Draw(im); d.ellipse((9, 9, 22, 22), fill=rgb("ece4cc") + (255,)); [d.point((round(15.5 + math.cos(math.tau * i / 12) * 5.5), round(15.5 + math.sin(math.tau * i / 12) * 5.5)), fill=rgb("6c5878") + (255,)) for i in range(12)]
    d.line((16, 16, 16, 11), fill=rgb(line) + (255,)); d.line((16, 16, 19, 18), fill=rgb(line) + (255,)); d.rectangle((10, 28, 21, 50), fill=rgb(line) + (255,)); d.line((15, 28, 18, 42), fill=rgb(gold[0]) + (255,)); d.ellipse((15, 41, 21, 47), fill=rgb(gold[1]) + (255,)); d.point((17, 43), fill=rgb(gold[2]) + (255,)); return im


def organ(pipe=("4c4468", "7c7498", "b0a8c8", "e4dcf0"), wood=("2c1c34", "4c3458", "705080", "9878a8"), line="180f20", glow="b8f0ff"):
    """An organ that plays by itself, 6 x 6 tiles."""
    im = empty(96, 96); paste(im, shadow(96, 26, 100), 0, 70); im = over(im, form(mask(96, 96, ("r", 6, 34, 90, 78, 2)), wood, line, 6))
    for i in range(11):
        x = 9 + i * 7; top = 6 + abs(i - 5) * 5 if i % 2 else 12 + abs(i - 5) * 5; im = over(im, form(mask(96, 96, ("r", x, top, x + 7, 62, 2)), pipe, line, 3)); d = ImageDraw.Draw(im); d.rectangle((x + 2, 52, x + 4, 54), fill=rgb(line) + (255,)); d.line((x + 2, top + 5, x + 4, top + 5), fill=rgb(pipe[0]) + (255,))
    im = over(im, form(mask(96, 96, ("r", 2, 60, 94, 92, 2)), wood, line, 5), form(mask(96, 96, ("r", 16, 66, 80, 76, 1)), ("c0b8c8", "ece4e8", "fffaf8"), line, 2)); d = ImageDraw.Draw(im); [d.line((x, 67, x, 74), fill=rgb("6c6478") + (255,)) for x in range(20, 80, 4)]; [d.rectangle((x, 67, x + 1, 71), fill=rgb(line) + (255,)) for x in range(23, 78, 8)]
    for x in (8, 84): d.ellipse((x, 64, x + 4, 70), fill=rgb(glow) + (255,)); d.point((x + 2, 66), fill=rgb("ffffff") + (255,))
    [d.rectangle((x, 82, x + 9, 85), fill=rgb(wood[0]) + (255,)) for x in range(24, 72, 13)]; return im


def brazier(p, bronze=("4c3c24", "806434", "b4944c", "e4cc84"), line="20181a"):
    """One of eight pictures of a fire bowl on a foot, 2 x 3 tiles."""
    im = empty(32, 48); paste(im, shadow(26, 9, 90), 3, 39); fire = flames(20, 24, 5)[p]; im = over(im, on_canvas(fire, 2, 3, 6, 3), form(mask(32, 48, ("r", 13, 30, 19, 42), ("o", 7, 39, 25, 47)), bronze, line, 3), form(mask(32, 48, ("p", (2, 22), (30, 22), (25, 33), (7, 33))), bronze, line, 5)); return im


def gong(gold=("7c5418", "b88828", "e4bc54", "fff0a8"), wood=("4c1c20", "843430", "b85848", "dc8c70"), line="241418"):
    """A golden disc in its frame, 3 x 3 tiles."""
    im = empty(48, 48); paste(im, shadow(46, 10, 80), 1, 38)
    for x in (2, 40): im = over(im, form(mask(48, 48, ("r", x, 6, x + 6, 47)), wood, line, 3))
    im = over(im, form(mask(48, 48, ("p", (0, 1), (6, 4), (42, 4), (48, 1), (47, 9), (1, 9))), wood, line, 3), form(mask(48, 48, ("o", 11, 11, 37, 37)), gold, line, 5), form(mask(48, 48, ("o", 18, 18, 30, 30)), gold[1:], gold[0], 5)); d = ImageDraw.Draw(im); d.line((17, 9, 19, 13), fill=rgb("e8dcc0") + (255,)); d.line((30, 9, 28, 13), fill=rgb("e8dcc0") + (255,)); return im


def golden_dragon(gold=("6c4414", "a87424", "dca840", "f8dc84", "fffbd0"), stone=("2c4448", "446468", "688c8c", "98b8b0"), line="2a1a10", eye="60f0d8"):
    """A dragon of gold that winds itself around its stone, 6 x 6 tiles."""
    im = empty(96, 96); paste(im, shadow(94, 30, 100), 1, 66); im = over(im, form(mask(96, 96, ("r", 10, 76, 86, 94, 2)), stone, line, 5), form(mask(96, 96, ("r", 16, 68, 80, 80, 2)), stone, line, 4)); coil = lambda w, *pts: form(mask(96, 96, ("l", w, *pts)), gold, line, 7)
    ring = lambda y, a, b: [(48 + math.cos(math.radians(t)) * 28, y + math.sin(math.radians(t)) * 7) for t in range(a, b, 10)]
    im = over(im, coil(11, *ring(48, 180, 370)), coil(14, *ring(62, 0, 190)), coil(12, *ring(46, 20, 190))); neck = [(26, 44), (24, 34), (30, 25), (42, 21), (52, 23)]; im = over(im, coil(12, *neck)); d = ImageDraw.Draw(im)
    for t in range(15, 180, 18): x, y = 48 + math.cos(math.radians(t)) * 28, 62 + math.sin(math.radians(t)) * 7; d.arc((x - 4, y - 5, x + 4, y + 5), 60, 200, fill=rgb(gold[0]) + (255,))
    head = form(mask(96, 96, ("p", (44, 12), (58, 9), (70, 16), (80, 21), (80, 27), (66, 31), (50, 31), (43, 24)), ("p", (48, 13), (38, 3), (54, 10)), ("p", (56, 11), (52, 0), (63, 11))), gold, line, 7); im = over(im, head); d = ImageDraw.Draw(im); d.rectangle((60, 17, 62, 19), fill=rgb(eye) + (255,)); d.line((66, 27, 79, 25), fill=rgb(line) + (255,)); d.point((77, 21), fill=rgb(line) + (255,)); d.line([(80, 24), (88, 30), (92, 27)], fill=rgb(gold[3]) + (255,)); d.line([(76, 29), (82, 37), (87, 37)], fill=rgb(gold[3]) + (255,))
    for x, y in ((30, 21), (24, 28), (21, 37)): d.polygon([(x, y), (x - 6, y - 5), (x + 3, y - 4)], fill=rgb("b84838") + (255,), outline=rgb(line) + (255,))
    return im


def street_lamp(iron=("181c2c", "303850", "545e7c", "8c98b4"), line="0c0e18", glow="ffd888", beam=46):
    """A street lamp and its light on the ground, 4 x 5 tiles. Only its post is solid."""
    im = empty(64, 80); px = im.load(); c = rgb(glow)
    for y in range(12, 80):
        for x in range(64):
            foot = ((x - 38) / 25) ** 2 + ((y - 70) / 9) ** 2; half = 4 + (y - 12) * 0.36
            if foot < 1: px[x, y] = c + (round(beam * 1.5),)
            elif abs(x - 38) < half and y < 70: px[x, y] = c + (round(beam * (0.3 + 0.5 * (y - 12) / 58)),)
    paste(im, shadow(14, 6, 90), 3, 74); im = over(im, form(mask(64, 80, ("r", 7, 6, 12, 78, 1), ("r", 5, 72, 14, 79, 1), ("l", 3, (9, 8), (14, 4), (34, 4))), iron, line, 2), form(mask(64, 80, ("p", (31, 3), (45, 3), (48, 11), (28, 11))), iron, line, 3)); d = ImageDraw.Draw(im); d.rectangle((31, 11, 45, 13), fill=rgb("fffbe0") + (255,)); return im


def trash_can(steel=("343c4c", "5c687c", "8494a8", "b4c0cc"), line="10131c"):
    """A dented bin with its lid, 1 x 2 tiles."""
    im = over(form(mask(16, 24, ("p", (2, 7), (14, 7), (13, 23), (3, 23))), steel, line, 4), form(mask(16, 24, ("o", 0, 3, 16, 10)), steel, line, 3), form(mask(16, 24, ("r", 6, 0, 10, 4, 1)), steel, line, 2)); d = ImageDraw.Draw(im); [d.line((x, 12, x, 20), fill=rgb(steel[0]) + (255,)) for x in (5, 8, 11)]; return stand(im, 1, 2, 80, 16, 0)


def hydrant(red=("5c1c20", "9c3430", "cc5c4c", "f0a088"), line="201014"):
    """1 x 1 tile and a little higher."""
    im = form(mask(12, 19, ("r", 2, 4, 10, 19, 1), ("o", 2, 0, 10, 9), ("r", 0, 8, 12, 12, 1), ("r", 1, 16, 11, 19)), red, line, 3); return stand(im, 1, 2, 70, 13, 0)


def neon(i, colour, box=("14182c", "242a48", "3c4468"), line="080a14"):
    """A sign that glows in the dark on two posts: a picture, never a letter. 2 x 3 tiles."""
    im = empty(32, 48); paste(im, shadow(28, 7, 80), 2, 41)
    for x in (6, 22): im = over(im, form(mask(32, 48, ("r", x, 26, x + 4, 47)), box, line, 2))
    im = over(im, form(mask(32, 48, ("r", 1, 2, 31, 30, 3)), box, line, 3)); d = ImageDraw.Draw(im); d.rounded_rectangle((3, 4, 28, 27), 3, outline=mix(colour, box[0], 0.35) + (255,)); mark = sign(i, colour); mark = mark.resize((mark.width * 2, mark.height * 2), Image.NEAREST); paste(im, mark, 16 - mark.width // 2, 17 - mark.height // 2); return im


def vending(p, body=("1c3c5c", "2c5c88", "5088b4", "8cbcd8"), line="0c1420"):
    """One of eight pictures of a machine with cold drinks, 2 x 3 tiles."""
    im = empty(32, 48); paste(im, shadow(32, 10, 100), 0, 38); im = over(im, form(mask(32, 48, ("r", 2, 1, 30, 46, 2)), body, line, 4)); d = ImageDraw.Draw(im); d.rectangle((5, 5, 22, 28), fill=rgb("e8f8f0") + (255,)); d.rectangle((6, 6, 21, 27), fill=rgb("a8dcd8") + (255,)); r = random.Random(4)
    for y in (8, 15, 22):
        for x in (7, 11, 15, 19): d.rectangle((x, y, x + 1, y + 3), fill=rgb(r.choice(("d85c50", "e8b848", "5c9c58", "8c64b0"))) + (255,))
        d.line((6, y + 5, 21, y + 5), fill=rgb("5c8c94") + (255,))
    d.rectangle((6, 34, 21, 40), fill=rgb(line) + (255,)); d.rectangle((25, 10, 27, 12), fill=rgb("f0c84c" if p < 5 else "7c6428") + (255,)); d.rectangle((25, 16, 27, 21), fill=rgb(line) + (255,)); return im


def night_stall(cloth=("b84848", "ece0cc"), wood=("4c3428", "785440", "a87c5c"), line="1c1418", glow="ffc868"):
    """A stall with paper lamps, 5 x 5 tiles."""
    im = empty(80, 80); paste(im, shadow(78, 18, 100), 1, 62)
    for x in (4, 70): im = over(im, form(mask(80, 80, ("r", x, 20, x + 6, 78)), wood, line, 3))
    im = over(im, form(mask(80, 80, ("r", 3, 50, 77, 77, 1)), wood, line, 4), form(mask(80, 80, ("r", 1, 46, 79, 53, 1)), wood, line, 3)); d = ImageDraw.Draw(im); r = random.Random(3)
    for x in range(8, 72, 8): c = r.choice(("d87048", "e8c050", "78a858", "c86878")); d.ellipse((x, 41, x + 6, 47), fill=rgb(c) + (255,), outline=shade(c, 0.5) + (255,)); d.point((x + 2, 43), fill=mix(c, "ffffff", 0.6) + (255,))
    for i in range(10): x = i * 8; c = cloth[i % 2]; d.polygon([(4 + x * 0.9, 8), (4 + (x + 8) * 0.9, 8), (x + 8, 26), (x, 26)], fill=rgb(c) + (255,)); d.pieslice((x, 21, x + 7, 31), 0, 180, fill=rgb(c) + (255,)); d.arc((x, 21, x + 7, 31), 0, 180, fill=rgb(line) + (255,)); d.line((x, 24, x + 8, 24), fill=shade(c, 0.8) + (255,))
    d.line((4, 7, 76, 7), fill=rgb(line) + (255,)); d.line((4, 8, 0, 26), fill=rgb(line) + (255,)); d.line((76, 8, 79, 26), fill=rgb(line) + (255,))
    for x in (12, 33, 54): d.line((x + 6, 31, x + 6, 33), fill=rgb(line) + (255,)); d.ellipse((x + 1, 32, x + 11, 41), fill=rgb(glow) + (255,), outline=rgb("a85c28") + (255,)); d.ellipse((x + 4, 34, x + 8, 39), fill=rgb("fff4c8") + (255,))
    return im


def lucky_cat(gold=("7c5014", "b88428", "e4bc50", "fff0a0"), line="2c1a10", stone=("343450", "50506c", "747490", "a0a0b8")):
    """A golden cat that waves, with a coin on its brow, 4 x 5 tiles."""
    im = empty(64, 80); paste(im, shadow(60, 20, 100), 2, 60); im = over(im, form(mask(64, 80, ("r", 6, 66, 58, 79, 2)), stone, line, 4), form(mask(64, 80, ("o", 14, 34, 50, 74), ("o", 10, 58, 28, 72), ("o", 36, 58, 54, 72)), gold, line, 12), form(mask(64, 80, ("l", 9, (46, 44), (54, 32), (52, 20)), ("o", 46, 11, 60, 24)), gold, line, 5), form(mask(64, 80, ("o", 12, 10, 48, 42), ("p", (13, 20), (13, 4), (26, 12)), ("p", (47, 20), (47, 4), (34, 12))), gold, line, 10)); d = ImageDraw.Draw(im)
    d.ellipse((24, 6, 36, 20), fill=rgb(line) + (255,)); d.ellipse((25, 7, 35, 19), fill=rgb("fff4b8") + (255,)); d.ellipse((28, 10, 32, 16), fill=rgb("e0b040") + (255,))
    for x in (20, 36): d.arc((x, 22, x + 6, 30), 190, 350, fill=rgb(line) + (255,))
    d.line((29, 29, 32, 29), fill=rgb("a03c3c") + (255,)); d.arc((25, 28, 30, 34), 20, 170, fill=rgb(line) + (255,)); d.arc((30, 28, 35, 34), 10, 160, fill=rgb(line) + (255,)); d.line((6, 27, 15, 29), fill=rgb(line) + (255,)); d.line((7, 33, 15, 32), fill=rgb(line) + (255,)); d.rectangle((18, 40, 43, 43), fill=rgb("a83c3c") + (255,)); d.ellipse((27, 41, 34, 48), fill=rgb("f8e090") + (255,), outline=rgb(line) + (255,)); return im


# --- harbour and toadstools ------------------------------------------------------------------------------------------------------

def container(w, h, colours, line, sign_=None, seed=0):
    """The long side of a container: a frame and waves in the steel."""
    im = empty(w, h, line); d = ImageDraw.Draw(im); d.rectangle((1, 1, w - 2, h - 2), fill=rgb(colours[1]) + (255,)); [d.line((x, 3, x, h - 4), fill=rgb(colours[0]) + (255,)) for x in range(4, w - 3, 4)]; [d.line((x + 1, 3, x + 1, h - 4), fill=rgb(colours[2]) + (255,)) for x in range(4, w - 3, 4)]
    d.line((1, 1, w - 2, 1), fill=rgb(colours[3]) + (255,)); d.line((1, h - 2, w - 2, h - 2), fill=rgb(colours[0]) + (255,)); d.line((1, 1, 1, h - 2), fill=rgb(colours[2]) + (255,)); d.line((w - 2, 1, w - 2, h - 2), fill=rgb(colours[0]) + (255,))
    if sign_ is not None: mark = sign(sign_, colours[3]); x = 8 + seed * 6; d.rectangle((x - 2, 3, x + mark.width + 1, h - 4), fill=rgb(colours[1]) + (255,)); paste(im, mark.crop((0, max(0, (mark.height - h + 6) // 2), mark.width, mark.height)), x, 3)
    return im


def harbour_crane(steel=("7c5418", "b8842c", "e0b04c", "f8dc8c"), line="2c2018"):
    """A crane on four legs that lifts a container, 7 x 8 tiles. Only its feet are solid."""
    im = empty(112, 128); paste(im, shadow(58, 14, 80), 2, 114); paste(im, shadow(26, 8, 60), 82, 116); d = ImageDraw.Draw(im); bar = lambda w, *pts: form(mask(112, 128, ("l", w, *pts)), steel, line, 2)
    im = over(im, bar(3, (14, 60), (12, 112)), bar(3, (46, 60), (50, 112)), bar(2, (13, 100), (47, 72)), bar(2, (15, 72), (49, 100)), bar(6, (6, 116), (22, 116)), bar(6, (42, 116), (58, 116)), bar(5, (8, 60), (54, 60)), bar(4, (30, 58), (30, 14)), bar(6, (4, 30), (108, 18)), bar(2, (30, 6), (104, 18)), bar(2, (30, 6), (8, 29)), bar(4, (30, 14), (30, 4)))
    im = over(im, form(mask(112, 128, ("r", 2, 26, 14, 42, 1)), ("343c4c", "5c687c", "8494a8", "b4c0cc"), line, 3), form(mask(112, 128, ("r", 24, 36, 42, 54, 1)), ("9ca4ac", "ccd4d8", "ecf0f0"), line, 3)); d = ImageDraw.Draw(im); d.rectangle((33, 40, 39, 46), fill=rgb("5c94ac") + (255,)); d.line((34, 41, 36, 41), fill=rgb("a8dce4") + (255,)); rope = rgb("3c4454") + (255,); d.line((95, 23, 95, 66), fill=rope); d.line((95, 66, 82, 76), fill=rope); d.line((95, 66, 108, 76), fill=rope); paste(im, container(32, 16, ("24406c", "34609c", "5484bc", "88b0dc"), "141c30"), 79, 76); return im


def forklift(colours=("7c5418", "b8842c", "e0b04c", "f8dc8c"), line="241c18"):
    """2 x 2 tiles."""
    im = empty(32, 32); paste(im, shadow(30, 8, 90), 1, 24); d = ImageDraw.Draw(im); im = over(im, form(mask(32, 32, ("r", 24, 3, 27, 28)), ("343c4c", "5c687c", "8494a8"), line, 2), form(mask(32, 32, ("r", 24, 25, 32, 28)), ("343c4c", "5c687c", "8494a8"), line, 2), form(mask(32, 32, ("p", (1, 14), (12, 12), (13, 18), (23, 18), (23, 27), (1, 27))), colours, line, 4)); d = ImageDraw.Draw(im)
    d.line((5, 12, 7, 3), fill=rgb(line) + (255,)); d.line((20, 17, 18, 3), fill=rgb(line) + (255,)); d.rectangle((6, 2, 19, 3), fill=rgb(line) + (255,)); d.rectangle((10, 12, 14, 15), fill=rgb("3c4454") + (255,))
    for x in (2, 15): im = over(im, form(mask(32, 32, ("o", x, 21, x + 9, 30)), ("20242e", "343a48", "5c6478"), "10131a", 3))
    return im


def anchor_stone(iron=("2c3444", "4c586c", "7c8ca0", "b4c4d0"), line="141a26", stone=("5c6468", "848c8e", "acb4b0", "d0d6cc")):
    """An old anchor on its stone, 3 x 4 tiles."""
    im = empty(48, 64); paste(im, shadow(48, 14, 90), 0, 48); im = over(im, form(mask(48, 64, ("r", 4, 48, 44, 62, 2)), stone, "2c3438", 4), form(mask(48, 64, ("l", 5, (24, 10), (24, 46)), ("l", 4, (14, 16), (34, 16)), ("l", 5, (6, 32), (10, 42), (24, 49), (38, 42), (42, 32)), ("p", (2, 36), (6, 26), (13, 34)), ("p", (46, 36), (42, 26), (35, 34)), ("o", 18, 0, 30, 12), ("-", ("o", 21, 3, 27, 9))), iron, line, 3)); return im


def bollard():
    """1 x 1 tile and a little higher."""
    im = form(mask(12, 17, ("r", 2, 4, 10, 17, 1), ("o", 0, 0, 12, 8)), ("1c2230", "343c50", "5c6880", "98a8bc"), "0e121c", 3); d = ImageDraw.Draw(im); d.rectangle((3, 9, 8, 11), fill=rgb("d0a840") + (255,)); return stand(im, 1, 2, 80, 14, 0)


def buoy(p, red=("6c2028", "a83c38", "d86450", "f4a890"), line="2c1218"):
    """One of eight pictures of a buoy that rocks in the water, 2 x 3 tiles."""
    im = empty(32, 48); y = round(math.sin(math.tau * p / 8)); d = ImageDraw.Draw(im); d.ellipse((3, 34, 28, 46), fill=(200, 230, 240, 70)); d.ellipse((5, 36, 26, 45), fill=(20, 40, 70, 90)); im = over(im, form(mask(32, 48, ("p", (11, 32 + y), (14, 12 + y), (18, 12 + y), (21, 32 + y))), ("9ca4ac", "ccd4d8", "f0f4f0"), line, 3), form(mask(32, 48, ("o", 4, 28 + y, 28, 43 + y)), red, line, 5), form(mask(32, 48, ("o", 12, 5 + y, 20, 13 + y)), ("a88028", "e8c050", "fff0a0"), line, 3)); d = ImageDraw.Draw(im); d.line((13, 21 + y, 19, 21 + y), fill=rgb(red[1]) + (255,)); d.line((12, 22 + y, 19, 22 + y), fill=rgb(red[2]) + (255,)); return im


def tug_boat(hull=("6c2028", "9c3434", "c85448", "eca088"), line="241418"):
    """A small ship that pulls the big ones, 7 x 5 tiles."""
    im = empty(112, 80); d = ImageDraw.Draw(im); d.ellipse((2, 58, 110, 80), fill=(20, 40, 64, 90)); white = ("8c949c", "c0c8cc", "e4e8e4", "fcfcf4"); im = over(im, form(mask(112, 80, ("p", (2, 46), (16, 50), (96, 50), (110, 38), (102, 70), (12, 70))), hull, line, 7), form(mask(112, 80, ("p", (0, 43), (14, 47), (96, 47), (111, 35), (110, 41), (97, 53), (13, 53))), white, line, 3), form(mask(112, 80, ("r", 34, 24, 78, 50, 2)), white, line, 5), form(mask(112, 80, ("r", 44, 10, 74, 28, 2)), white, line, 4), form(mask(112, 80, ("r", 40, 7, 78, 13, 1)), hull, line, 3), form(mask(112, 80, ("r", 22, 12, 34, 48, 2)), ("9c6c20", "d0a040", "f0cc70", "fcecb0"), line, 4), form(mask(112, 80, ("r", 21, 10, 35, 18, 1)), ("20242e", "343a48", "5c6478"), line, 3)); d = ImageDraw.Draw(im)
    for x in (48, 57, 66): d.rectangle((x, 16, x + 5, 22), fill=rgb("4c7c98") + (255,)); d.line((x, 16, x + 3, 16), fill=rgb("a0d0dc") + (255,))
    for x in (42, 56, 70): d.ellipse((x, 33, x + 6, 39), fill=rgb("4c7c98") + (255,), outline=rgb(line) + (255,))
    for x in (24, 48, 72): d.ellipse((x, 55, x + 9, 64), outline=rgb("20242e") + (255,), width=3)
    return im


def submarine(gold=("8c6418", "c89830", "ecc850", "fff0a0"), line="2c2414"):
    """A yellow boat that has just come up, 7 x 5 tiles."""
    im = empty(112, 80); d = ImageDraw.Draw(im); d.ellipse((0, 54, 112, 80), fill=(20, 40, 64, 90)); im = over(im, form(mask(112, 80, ("p", (2, 40), (12, 42), (14, 60), (3, 66))), gold, line, 4), form(mask(112, 80, ("o", 8, 30, 108, 72)), gold, line, 12), form(mask(112, 80, ("r", 42, 14, 74, 36, 5)), gold, line, 5), form(mask(112, 80, ("l", 4, (64, 14), (64, 3), (73, 3))), ("5c6478", "8c96aa", "c0c8d4"), line, 2)); d = ImageDraw.Draw(im)
    for x in (32, 52, 72): d.ellipse((x, 42, x + 13, 55), fill=rgb("8c96aa") + (255,), outline=rgb(line) + (255,)); d.ellipse((x + 3, 45, x + 10, 52), fill=rgb("4c9cb8") + (255,)); d.line((x + 4, 47, x + 6, 45), fill=rgb("c8f0f4") + (255,))
    d.arc((6, 60, 106, 78), 10, 170, fill=rgb("d8f0f0") + (255,)); d.rectangle((73, 1, 75, 6), fill=rgb("a8e4f0") + (255,)); return im


def toadstool_house(cap=("6c1c2c", "a4303c", "d85850", "f49888"), line="2c141c", glow="f8d078"):
    """A house in a toadstool, 6 x 6 tiles."""
    im = empty(96, 96); paste(im, shadow(76, 20, 90), 10, 76); im = over(im, form(mask(96, 96, ("p", (26, 44), (70, 44), (76, 92), (20, 92)), ("o", 16, 78, 80, 95)), ("8c7c78", "c4b4a4", "ece0cc", "fcf6e4"), line, 7), form(mask(96, 96, ("r", 66, 2, 74, 26, 1)), ("5c4c4c", "847068", "ac988c"), line, 3)); im = over(im, form(mask(96, 96, ("o", 2, 6, 94, 92), ("-", ("r", 0, 50, 96, 96))), cap, line, 18), form(mask(96, 96, ("o", 4, 43, 92, 57)), ("a88c84", "d4bcac", "f0dccc"), line, 3)); im = dots(im, [(24, 32, 5), (46, 18, 7), (72, 34, 6), (44, 40, 4), (60, 24, 3), (12, 43, 2.5)], "fff0e0"); d = ImageDraw.Draw(im)
    d.rounded_rectangle((39, 63, 57, 93), 8, fill=rgb(line) + (255,)); d.rounded_rectangle((41, 65, 55, 92), 7, fill=rgb("845434") + (255,)); [d.line((x, 67, x, 91), fill=rgb("6c4028") + (255,)) for x in (45, 50)]; d.point((53, 80), fill=rgb("f0d070") + (255,))
    for x in (26, 62): d.ellipse((x, 63, x + 9, 72), fill=rgb(line) + (255,)); d.ellipse((x + 1, 64, x + 8, 71), fill=rgb(glow) + (255,)); d.line((x + 4, 64, x + 4, 71), fill=rgb(line) + (255,)); d.line((x + 1, 67, x + 8, 67), fill=rgb(line) + (255,))
    return im


def bell_flower(colours=("4c4c9c", "7c80d0", "b0b8f4", "e8f0ff"), leaf=("1c4c44", "347864"), line="1c1c3c"):
    """Three glowing bells on one stalk, 1 x 2 tiles."""
    im = empty(16, 32); d = ImageDraw.Draw(im); d.line([(8, 31), (7, 20), (8, 9), (11, 4)], fill=rgb(leaf[1]) + (255,)); d.line([(8, 18), (4, 12)], fill=rgb(leaf[1]) + (255,)); d.polygon([(7, 31), (1, 24), (3, 31)], fill=rgb(leaf[1]) + (255,), outline=rgb(leaf[0]) + (255,)); d.polygon([(9, 31), (15, 25), (13, 31)], fill=rgb(leaf[1]) + (255,), outline=rgb(leaf[0]) + (255,))
    for x, y in ((9, 4), (0, 11), (8, 15)): im = over(im, form(mask(16, 32, ("p", (x + 2, y), (x + 5, y), (x + 7, y + 6), (x, y + 6))), colours, line, 2)); ImageDraw.Draw(im).point((x + 3, y + 7), fill=rgb("fff8d0") + (255,))
    return im


def curled_fern(leaf=("1c4c44", "2c7060", "4c9880", "88c8a4"), line="10302c"):
    """A fern that is still rolled up at its tips, 2 x 2 tiles."""
    im = empty(32, 32); paste(im, shadow(26, 7, 60), 3, 24); d = ImageDraw.Draw(im)
    for pts, c in ((((16, 29), (9, 20), (3, 18)), 1), (((16, 29), (23, 20), (29, 18)), 1), (((16, 29), (11, 12), (6, 9)), 2), (((16, 29), (21, 12), (26, 9)), 2), (((16, 29), (16, 10), (17, 5)), 3)):
        d.line(pts, fill=rgb(line) + (255,), width=4); d.line(pts, fill=rgb(leaf[c]) + (255,), width=2); x, y = pts[-1]; d.ellipse((x - 4, y - 3, x + 3, y + 4), fill=rgb(line) + (255,)); d.ellipse((x - 3, y - 2, x + 2, y + 3), fill=rgb(leaf[c]) + (255,)); d.point((x - 1, y), fill=rgb(line) + (255,)); d.point((x, y), fill=rgb(line) + (255,))
    return im


def star_fountain(p, stone=("5c5484", "8c84b4", "bcb4dc", "ece4fc"), line="241c40", water=("4c8cc0", "80c0e4", "d0f0fc"), gold=("a87c28", "e8c050", "fff4b0")):
    """One of eight pictures of a well with a star above its water, 5 x 6 tiles."""
    im = empty(80, 96); paste(im, shadow(80, 22, 90), 0, 72); im = over(im, form(mask(80, 96, ("o", 2, 56, 78, 94)), stone, line, 6)); d = ImageDraw.Draw(im); d.ellipse((8, 59, 71, 84), fill=rgb(line) + (255,)); d.ellipse((9, 61, 70, 84), fill=rgb(water[0]) + (255,))
    for i in range(3): r = 8 + (p * 3 + i * 8) % 24; d.arc((40 - r, 72 - r * 0.38, 40 + r, 72 + r * 0.38), 0, 360, fill=mix(water[1], water[0], r / 34) + (255,))
    im = over(im, form(mask(80, 96, ("r", 36, 40, 44, 74), ("o", 24, 36, 56, 46)), stone, line, 3)); d = ImageDraw.Draw(im)
    for s in (-1, 1): d.line([(40 + s * 14, 43), (40 + s * 20, 50), (40 + s * 23, 62)], fill=rgb(water[2]) + (255,)); y = 46 + (p * 2) % 16; d.point((40 + s * (17 + (y - 46) // 3), y), fill=rgb(water[1]) + (255,)); d.ellipse((40 + s * 23 - 3, 62, 40 + s * 23 + 3, 65), outline=rgb(water[2]) + (255,))
    y = 19 + round(1.5 * math.sin(math.tau * p / 8)); pts = [(40 + math.cos(math.pi * (i / 5 - 0.5)) * (15 if i % 2 == 0 else 7), y + math.sin(math.pi * (i / 5 - 0.5)) * (15 if i % 2 == 0 else 7)) for i in range(10)]; return over(im, form(mask(80, 96, ("p", *pts)), gold, "6c4c1c", 5))


def mushroom_log(bark=("34283c", "544258", "78627c", "a08ca0"), line="1c1424", caps=("6c2c84", "a04cb8", "dc88e4")):
    """A fallen trunk with small mushrooms on it, 3 x 2 tiles."""
    im = empty(48, 32); paste(im, shadow(46, 10, 80), 1, 22); im = over(im, form(mask(48, 32, ("r", 2, 13, 44, 29, 6)), bark, line, 6, facets=14, seed=3), form(mask(48, 32, ("o", 36, 12, 47, 30)), ("7c6c64", "b0a08c", "d8c8ac"), line, 3)); d = ImageDraw.Draw(im); d.ellipse((39, 17, 44, 25), outline=rgb("8c7c6c") + (255,))
    for x, y, s in ((6, 5, 12), (17, 8, 9), (26, 4, 11)): paste(im, mushroom(caps, "ffe8ff", w=s, h=s, line=line), x, y)
    return im


# --- rare finds ------------------------------------------------------------------------------------------------------------------

def wreck(wood=("4c3428", "745038", "987050", "bc946c"), line="2c1e1c"):
    """A small ship that ran aground long ago, 5 x 3 tiles."""
    im = form(mask(80, 48, ("p", (2, 25), (10, 21), (66, 17), (78, 12), (76, 33), (68, 45), (14, 46), (6, 38))), wood, line, 7, flat=0.35); d = ImageDraw.Draw(im); dark, l = rgb(wood[0]) + (255,), rgb(line) + (255,)
    for y in (29, 34, 39): d.line((7, y, 74 - (y - 29) // 2, y - 4), fill=dark)
    d.polygon([(26, 26), (52, 23), (56, 35), (47, 41), (30, 41), (24, 34)], fill=l)
    for x in (30, 37, 44, 51): d.line((x, 24, x - 2, 40), fill=rgb(wood[2]) + (255,), width=2)
    im = over(form(mask(80, 48, ("p", (15, 24), (24, 1), (28, 2), (21, 24))), wood, line, 3), im); d = ImageDraw.Draw(im); d.line((25, 5, 40, 11), fill=rgb(wood[1]) + (255,), width=2); d.polygon([(27, 7), (39, 12), (36, 20), (31, 16), (28, 21)], fill=rgb("c8bca4") + (255,), outline=rgb("6c6058") + (255,)); return im


def nest(twig=("4c3828", "745638", "9c7a4c", "c4a46c"), line="2a1e18", feather=("e0a828", "f8d850", "fff8b0")):
    """The nest of a large bird with two of its feathers, 3 x 2 tiles."""
    im = form(mask(48, 24, ("o", 1, 3, 47, 24), ("-", ("o", 10, 6, 38, 17))), twig, line, 6); d = ImageDraw.Draw(im); r = random.Random(4)
    for _ in range(38):
        a = r.uniform(0, math.tau); x, y = 24 + math.cos(a) * r.uniform(16, 22), 13 + math.sin(a) * r.uniform(7, 10); b = a + 1.5 + r.uniform(-0.6, 0.6); d.line((x, y, x + math.cos(b) * 6, y + math.sin(b) * 3), fill=rgb(r.choice(twig)) + (255,))
    im = over(on_canvas(form(mask(28, 12, ("o", 0, 0, 28, 12)), twig[:2], None, 8), 3, 2, 10, 14).crop((0, 8, 48, 32)), im); out = stand(im, 3, 2, 80, 46, 0); plume = form(mask(14, 24, ("p", (3, 24), (1, 12), (6, 2), (12, 0), (12, 9), (7, 18))), feather, "7c5010", 4)
    for x, turn in ((13, False), (24, True)): paste(out, plume.transpose(Image.FLIP_LEFT_RIGHT) if turn else plume, x, 0)
    return out


def rainbow(colours=("e08088", "ecb078", "ece098", "94d0a4", "84b0e0", "b094d8"), alpha=150):
    """A rainbow with its ends in small clouds, 8 x 4 tiles."""
    im = empty(128, 64); px = im.load()
    for y in range(60):
        for x in range(128):
            d = math.hypot((x - 63.5) / 58, (y - 60) / 57); i = int((1.0 - d) * 58 / 2.6)
            if d <= 1.0 and i < len(colours): px[x, y] = rgb(colours[i]) + (alpha,)
    puff = form(mask(28, 14, ("o", 0, 5, 12, 14), ("o", 6, 0, 20, 14), ("o", 15, 4, 28, 14)), ("90a4c0", "a8bcd4", "c0d0e2", "d8e4ee"), "7488a8", 7)
    for x in (0, 100): paste(im, puff, x, 50)
    return im


def eggs(kinds=((("2c6c74", "489ca0", "7cccc4", "c4f4e4"), "e8d070"), (("5c3474", "8854a8", "b888d4", "e8ccf4"), "f0b8d8"), (("7c4c1c", "b87c30", "e4b458", "fce8a8"), "c85c3c")), line="1a1a2c", stone=("34344c", "50506c", "74748c", "a0a0b4")):
    """Three spotted eggs in a ring of stones, 3 x 2 tiles."""
    im = empty(48, 32); r = random.Random(3); paste(im, shadow(48, 18, 90), 0, 14)
    def ring(low):
        for i in range(12):
            a = math.tau * i / 12 + 0.2; y = 21 + math.sin(a) * 7
            if (math.sin(a) > 0) == low: b = form(mask(9, 7, ("o", 0, 0, 9, 7)), stone, line, 3); paste(im, b, round(20 + math.cos(a) * 19), round(y - 3))
    ring(False)
    for (colours, spot), x, y in zip(kinds, (6, 27, 16), (5, 6, 9)): paste(im, dots(form(mask(14, 18, ("o", 0, 0, 14, 18)), colours, line, 6), [(5, 5, 1.2), (9, 9, 1.4), (4, 12, 1), (9, 14, 1)], spot), x, y)
    ring(True); return im


def temple_bell(bronze=("4c4428", "7c6c34", "ac984c", "dccc84"), wood=("5c2c28", "8c4438", "b4644c"), line="241a1c"):
    """A bronze bell in its frame, 3 x 3 tiles."""
    im = empty(48, 48); paste(im, shadow(46, 10, 80), 1, 38)
    for x in (3, 39): im = over(im, form(mask(48, 48, ("r", x, 8, x + 6, 47)), wood, line, 3))
    im = over(im, form(mask(48, 48, ("p", (0, 4), (8, 1), (40, 1), (48, 4), (46, 10), (2, 10))), ("2c2834", "443e4c", "686070"), line, 3), form(mask(48, 48, ("r", 22, 9, 26, 16)), bronze, line, 2), form(mask(48, 48, ("o", 14, 13, 34, 32), ("r", 14, 22, 34, 39), ("r", 12, 36, 36, 41, 1)), bronze, line, 6)); d = ImageDraw.Draw(im)
    for y in (24, 33): d.line((16, y, 31, y), fill=rgb(bronze[0]) + (255,))
    for x in (18, 23, 28): d.rectangle((x, 26, x + 2, 30), fill=rgb(bronze[0]) + (255,)); d.point((x, 26), fill=rgb(bronze[3]) + (255,))
    return im


def wheel(size, teeth, colours, line, hole=0.2, spokes=0):
    """A gear seen from above."""
    c = size / 2; tooth = size / teeth * 1.3; ring = [("l", tooth, (c, c), (c + math.cos(math.tau * i / teeth) * (c - tooth * 0.5), c + math.sin(math.tau * i / teeth) * (c - tooth * 0.5))) for i in range(teeth)]
    cut = [("-", ("o", c - size * hole, c - size * hole, c + size * hole, c + size * hole))] if not spokes else [("-", ("o", size * 0.24, size * 0.24, size * 0.76, size * 0.76))] + [("l", size * 0.09, (c, c), (c + math.cos(math.tau * i / spokes) * size * 0.3, c + math.sin(math.tau * i / spokes) * size * 0.3)) for i in range(spokes)] + [("o", c - size * 0.13, c - size * 0.13, c + size * 0.13, c + size * 0.13), ("-", ("o", c - size * 0.05, c - size * 0.05, c + size * 0.05, c + size * 0.05))]
    return form(mask(size, size, ("o", size * 0.11, size * 0.11, size * 0.89, size * 0.89), *ring, *cut), colours, line, max(3, size // 10))


def flower_bed(colours, leaf=("2c5c34", "448444", "6cac58"), seed=1, count=7, size=SPAN, ground=None, gap=7):
    """A carpet of small flowers. colours: (petal, middle) of each kind."""
    r = random.Random(seed); base = ground or blots(leaf[:2], 9, seed); stamps = []
    for petal, heart in colours: stamps += [art(".a.\naba\n.ac", {"a": petal, "b": heart, "c": shade(petal, 0.8)}), art("aa\nca", {"a": petal, "c": shade(petal, 0.8)})]
    return scatter(scatter(base, [art("a.a\n.a.", {"a": leaf[2]}), art("a\na", {"a": leaf[2]}), art(".a\na.", {"a": leaf[0]})], count * 14, seed, 3, size), stamps, count * 12, seed + 1, gap, size)


def barrel(colours, line):
    """A steel drum, one tile wide and a little higher than one."""
    dark, mid, light, gleam = colours; im = empty(14, 20); d = ImageDraw.Draw(im); d.rounded_rectangle((0, 3, 13, 19), 3, fill=rgb(line) + (255,)); d.ellipse((0, 0, 13, 7), fill=rgb(line) + (255,))
    for x, c in ((1, mid), (2, light), (3, gleam), (4, light), (5, light), (6, mid), (7, mid), (8, mid), (9, mid), (10, dark), (11, dark), (12, dark)): d.line((x, 5, x, 17 + (2 < x < 11)), fill=rgb(c) + (255,))
    d.ellipse((1, 1, 12, 6), fill=rgb(light) + (255,)); d.ellipse((3, 2, 10, 5), fill=rgb(mid) + (255,)); d.point((9, 3), fill=rgb(line) + (255,))
    for y in (10, 14): d.line((1, y, 12, y), fill=rgb(dark) + (255,)); d.line((2, y + 1, 6, y + 1), fill=rgb(gleam) + (255,))
    return stand(im, 1, 2, 80, 16, 0)
