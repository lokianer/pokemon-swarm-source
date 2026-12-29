"""The third arena of every type, for tools/arena_tiles.py: what they are made of, and the things that only they have."""
from arena_tiles import *

ARENAS = {}
def arena(f): ARENAS[f.__name__] = (f, 1); return f


# --- grounds ---------------------------------------------------------------------------------------------------------------------

PEBBLES = lambda light, mid, dark: [art(".aa\nabb\n.cc", {"a": light, "b": mid, "c": dark}), art("ab\ncc", {"a": light, "b": mid, "c": dark}), art("a", {"a": dark})]
BLADES = lambda light, dark: [art("a.a\n.a.", {"a": light}), art("a.\n.a", {"a": dark}), art("aa", {"a": dark})]


def plain(colours, marks=(), count=26, seed=1, cells=5, gap=6):
    """Large soft blots with small marks on them."""
    base = blots(colours, cells, seed); return scatter(base, list(marks), count, seed + 3, gap) if marks else base


def cracked(colours, line, light, cells=4, seed=5, width=1.0):
    """A floor that is broken into plates."""
    im = blots(colours, 5, seed + 2); px = im.load(); net = cracks(SPAN, cells, seed)
    for y in range(SPAN):
        for x in range(SPAN):
            if net[y][x] < width: px[x, y] = rgb(line) + (255,)
            elif net[y][x] < width + 0.9: px[x, y] = rgb(light) + (255,)
    return im


def tracks(bed, seed=8, tie=("3c2c24", "6c4c38"), steel=("2c3040", "c0ccd4", "8494a4", "3c4454")):
    """Strip for the edge of a railway that is two tiles wide."""
    strip = empty(SPAN, 16); px = strip.load(); r = random.Random(seed)
    for x in range(SPAN):
        for y in range(2, 16):
            c = r.choice(bed); t = x % 12; c = tie[0 if t in (0, 6) else 1] if y > 3 and t < 7 else c; c = steel[y - 7] if 7 <= y <= 10 else c; px[x, y] = rgb(c) + (255,)
    return strip


def bubbling(im, light, dark, glint, count=10, seed=4):
    """Bubbles that rise in something thick. im: eight pictures."""
    r = random.Random(seed); spots = [(r.randrange(SPAN), r.randrange(SPAN), r.randrange(PHASES)) for _ in range(count)]
    look = [art("aa\naa", {"a": light}), art(".aa.\nabca\nabba\n.aa.", {"a": light, "b": dark, "c": glint}), art("..aaa.\n.a.c.a\na.c..a\na....a\n.a..a.\n..aa..", {"a": light, "c": glint}), art("a....a\n......\n......\na....a", {"a": light})]
    for p, one in enumerate(im):
        for x, y, start in spots:
            i = (p + start) % PHASES
            if i < 4: [paste(one, look[i], x - i + a, y - i + b) for a in (0, -SPAN) for b in (0, -SPAN)]
    return im


def panel(h, body, light, dark, line, foot=None, every=16):
    """The front of an inner wall out of panels, 64 pixels wide."""
    im = empty(SPAN, h, body); d = ImageDraw.Draw(im); d.rectangle((0, 0, 63, 2), fill=rgb(light) + (255,)); d.line((0, 3, 63, 3), fill=rgb(line) + (255,))
    for x in range(0, SPAN, every): d.line((x, 4, x, h - 6), fill=rgb(dark) + (255,)); d.line((x + 1, 4, x + 1, h - 6), fill=rgb(light) + (255,))
    d.rectangle((0, h - 5, 63, h - 1), fill=rgb(foot or dark) + (255,)); d.line((0, h - 1, 63, h - 1), fill=rgb(line) + (255,)); return im


def lit(o, name, picture, colours, *more, **named): o.thing(name, glowing(picture, colours=colours), *more, **named)
def stones(o, colours, line, foam=None): several(o, "stone", [boulder(14, 12, colours, line, s, foam) for s in (4, 7)], True); o.thing("boulder", boulder(28, 24, colours, line, 9, foam), 1)


# --- things ----------------------------------------------------------------------------------------------------------------------

def hay_bale(straw=("7c5420", "b08434", "d4ac50", "ecd488"), line="3c2814"):
    """A round bale, 2 x 2 tiles."""
    im = form(mask(28, 24, ("o", 0, 0, 18, 24), ("r", 9, 0, 22, 24), ("o", 14, 0, 28, 24)), straw, line, 7); d = ImageDraw.Draw(im)
    for r, c in ((7, straw[0]), (5, straw[3]), (3, straw[0]), (1, straw[3])): d.ellipse((9 - r, 12 - r * 1.25, 9 + r, 12 + r * 1.25), outline=rgb(c) + (255,))
    return stand(im, 2, 2, 80, 30)


def milk_cart(wood=("4c3428", "7c5840", "ac8058", "d0a878"), line="201618"):
    """A handcart with cans, 3 x 2 tiles."""
    im = over(form(mask(44, 28, ("r", 4, 10, 36, 20, 1), ("l", 2.6, (34, 13), (43, 9))), wood, line, 4), *[form(mask(44, 28, ("r", x, 3, x + 8, 13, 2), ("r", x + 2, 0, x + 6, 4)), ("5c687c", "8c9cac", "bcc8d0", "ecf0f0"), "2a3040", 4) for x in (7, 17, 27)])
    return stand(over(im, form(mask(44, 28, ("o", 11, 14, 25, 28), ("-", ("o", 15, 18, 21, 24))), wood, line, 2)), 3, 2, 80, 42)


def geyser(p, stone=("6c5c50", "94806c", "bca88c", "e0d0b0"), line="342a26"):
    """One of eight pictures of a hot spring that shoots up, 2 x 4 tiles."""
    im = empty(32, 64); paste(im, shadow(32, 10, 80), 0, 54); im = over(im, on_canvas(form(mask(30, 16, ("o", 0, 1, 30, 16)), stone, line, 6), 2, 4)); d = ImageDraw.Draw(im); d.ellipse((8, 51, 23, 58), fill=rgb("5c9ca0") + (255,), outline=rgb(line) + (255,))
    high = (4, 14, 30, 42, 44, 34, 18, 6)[p]; r = random.Random(p)
    for y in range(high):
        wide = 2 + (y / high) ** 2 * 5; at = 16 + math.sin(y * 0.5 + p) * 0.8; d.line((at - wide, 54 - y, at + wide, 54 - y), fill=rgb("d4f0ec" if (y + p) % 5 else "a8d8d8") + (225,))
    for _ in range(high // 3): x, y = 16 + r.randint(-11, 11), 54 - high + r.randint(-5, 12); d.ellipse((x - 1, y - 1, x + 1, y + 1), fill=rgb("f0fcf8") + (230,))
    return im


def bath_tub(wood=("5c3c28", "8c6040", "b88858", "dcb484"), line="28180f"):
    """A tub of cedar wood with hot water, 3 x 2 tiles."""
    im = form(mask(42, 27, ("o", 0, 0, 42, 18), ("p", (0, 9), (42, 9), (39, 24), (3, 24)), ("o", 3, 16, 39, 27)), wood, line, 4); d = ImageDraw.Draw(im); [d.line((x, 14, x + (x < 21) - (x > 21), 24), fill=rgb(wood[0]) + (255,)) for x in range(6, 40, 5)]
    d.ellipse((3, 2, 38, 14), fill=rgb("5ca0a4") + (255,), outline=rgb(line) + (255,)); d.arc((8, 4, 24, 11), 180, 320, fill=rgb("c4ece8") + (255,)); d.ellipse((26, 6, 31, 9), fill=rgb("ece8d8") + (255,)); return stand(im, 3, 2, 80, 44)


def coral(colours, line, seed=1, w=30, h=30):
    """A branching coral. 2 x 2 tiles."""
    r = random.Random(seed); parts = []
    def grow(x, y, angle, long, wide):
        a, b = x + math.cos(angle) * long, y + math.sin(angle) * long; parts.append(("l", wide, (x, y), (a, b)))
        if long > 4.5: grow(a, b, angle - r.uniform(0.35, 0.7), long * 0.76, wide * 0.86); grow(a, b, angle + r.uniform(0.35, 0.7), long * 0.76, wide * 0.86)
    grow(w / 2, h - 1, -math.pi / 2, h * 0.3, 6.4); return stand(form(mask(w, h, *parts), colours, line, 3), 2, 2, 70, 24)


def pearl_shell(shell=("5c4478", "8c6ca4", "bc9ccc", "e8d0f0"), line="281c38"):
    """An open shell with its pearl, 2 x 2 tiles."""
    top = form(mask(28, 24, ("o", 1, 0, 27, 19)), shell, line, 7); d = ImageDraw.Draw(top); [d.line((14, 17, 14 + math.cos(a) * 11, 9 - math.sin(a) * 7), fill=rgb(shell[0]) + (255,)) for a in (0.3, 0.9, 1.57, 2.2, 2.8)]
    im = over(top, form(mask(28, 24, ("o", 0, 12, 28, 24)), shell, line, 4)); d = ImageDraw.Draw(im); d.ellipse((3, 13, 24, 19), fill=rgb("e0a8b8") + (255,), outline=rgb(line) + (255,)); return stand(over(im, form(mask(28, 24, ("o", 10, 9, 18, 17)), ("a8a8c8", "dcdcf0", "ffffff"), "5c5c80", 4)), 2, 2, 70, 28)


def old_car(paint, line="16181f", glass="6c8c9c"):
    """A car without wheels that rusts, 4 x 2 tiles."""
    im = form(mask(58, 30, ("r", 1, 12, 57, 27, 4), ("p", (12, 14), (18, 2), (38, 2), (47, 14))), paint, line, 6); d = ImageDraw.Draw(im); d.polygon([(16, 12), (20, 5), (27, 5), (27, 12)], fill=rgb(glass) + (255,), outline=rgb(line) + (255,)); d.polygon([(30, 12), (30, 5), (37, 5), (42, 12)], fill=rgb("2c3440") + (255,), outline=rgb(line) + (255,)); d.line((22, 6, 19, 11), fill=rgb("b8d0d8") + (255,))
    for x in (8, 40): d.ellipse((x, 19, x + 10, 29), fill=rgb("1c2028") + (255,)); d.ellipse((x + 3, 22, x + 7, 26), fill=rgb("5c6470") + (255,))
    for x, y in ((5, 15), (30, 20), (50, 16), (24, 17)): paste(im, art("ab.\nbba\n.b.", {"a": "a8643c", "b": "7c4428"}), x, y)
    d.rectangle((53, 15, 56, 18), fill=rgb("d8d0a0") + (255,)); return stand(im, 4, 2, 90, 60, 0)


def big_battery(p, shell=("343844", "545c70", "848ca0", "b8c0cc"), line="14161f"):
    """One of eight pictures of a cell as tall as a man with its charge, 2 x 3 tiles."""
    im = over(form(mask(24, 40, ("r", 8, 0, 16, 6, 1)), ("7c5418", "c08c30", "ecc860"), line, 3), form(mask(24, 40, ("r", 1, 4, 23, 40, 3)), shell, line, 7)); d = ImageDraw.Draw(im); d.rectangle((6, 10, 17, 34), fill=rgb("10131c") + (255,))
    for i in range(4):
        if i <= p // 2: d.rectangle((8, 29 - i * 6, 15, 32 - i * 6), fill=rgb("f0d048") + (255,)); d.line((8, 29 - i * 6, 15, 29 - i * 6), fill=rgb("fff8c0") + (255,))
    return stand(im, 2, 3, 90, 26, 0)


def tyre_stack(line="0f1118"):
    """Three old tyres, 1 x 2 tiles."""
    im = empty(16, 26)
    for y in (12, 6, 0): im = over(im, form(mask(16, 26, ("o", 0, y, 16, y + 13)), ("24262e", "3c404c", "5c6270", "808898"), line, 4)); ImageDraw.Draw(im).ellipse((5, y + 3, 10, y + 7), fill=rgb(line) + (255,))
    return stand(im, 1, 2, 80, 16, 0)


def scrap(seed, w=SPAN, h=32):
    """Pressed scrap iron, layer on layer."""
    r = random.Random(seed); im = empty(w, h, "3a3c44"); d = ImageDraw.Draw(im); paints = (("5c4038", "8c5c48", "ac7c60"), ("3c4c60", "587088", "7c98ac"), ("4c5458", "707c80", "98a4a4"), ("5c5434", "847848", "a89c64"), ("44504c", "607068", "88988c"))
    for y in range(0, h, 8):
        x = -r.randrange(10)
        while x < w: wide = r.randint(9, 19); a, b, c = r.choice(paints); slab(d, x, y, x + wide - 1, y + 7, (a, b, c), "20222a"); [d.line((x + i, y + 3, x + i + 2, y + 4), fill=rgb(a) + (255,)) for i in range(3, wide - 4, 5)]; x += wide
    d.line((0, h - 1, w, h - 1), fill=rgb("181a20") + (255,)); return im


def stick_front(stalks, leaf, line, h=32):
    """The front of a bamboo thicket, 64 pixels wide."""
    im = empty(SPAN, h, stalks[0]); d = ImageDraw.Draw(im)
    for i, x in enumerate(range(0, SPAN, 4)):
        c = stalks[1 + i * 5 % 3 % 2]; d.rectangle((x, 0, x + 2, h - 2), fill=rgb(c) + (255,)); d.line((x, 0, x, h - 2), fill=rgb(stalks[3]) + (255,)); d.line((x + 3, 0, x + 3, h - 1), fill=rgb(line) + (255,)); [d.line((x, y, x + 2, y), fill=rgb(line) + (255,)) for y in range(3 + i * 7 % 9, h - 2, 10)]
    d.line((0, h - 1, SPAN, h - 1), fill=rgb(line) + (255,)); r = random.Random(3)
    for _ in range(26): paste(im, art("aab..\n.abbb", {"a": leaf[0], "b": leaf[1]}), r.randrange(SPAN - 4), r.randrange(7))
    return im


def ice_hole(ice=("7c94b4", "a8c0d8", "d0e0ec", "f0f8fc")):
    """A hole in the ice with a rod and a bucket, 3 x 2 tiles."""
    im = empty(48, 32); d = ImageDraw.Draw(im); d.ellipse((2, 13, 31, 29), fill=rgb(ice[0]) + (255,)); d.ellipse((3, 12, 30, 27), fill=rgb(ice[2]) + (255,)); d.ellipse((6, 14, 27, 26), fill=rgb("1c3c5c") + (255,)); d.arc((8, 16, 25, 25), 20, 160, fill=rgb("4c80a8") + (255,))
    d.line((36, 28, 19, 2), fill=rgb("6c4830") + (255,), width=2); d.line((19, 2, 17, 20), fill=rgb("e4ecf4") + (255,)); paste(im, form(mask(11, 12, ("p", (0, 1), (11, 1), (9, 12), (2, 12))), ("4c5c6c", "7c909c", "a8bcc4", "d8e8e8"), "242c38", 4), 35, 18); return im


def scoreboard(p, box=("1c2030", "343c50", "545e78", "8c98b0"), line="0c0e18"):
    """One of eight pictures of a board that shows how two sides stand, 5 x 4 tiles. Only its posts are solid."""
    im = empty(80, 64); [paste(im, shadow(14, 6, 90), x - 4, 58) for x in (14, 60)]
    im = over(im, form(mask(80, 64, ("r", 14, 30, 20, 63), ("r", 60, 30, 66, 63)), box, line, 3), form(mask(80, 64, ("r", 2, 2, 78, 36, 2)), box, line, 4)); d = ImageDraw.Draw(im); d.rectangle((6, 6, 73, 32), fill=rgb("10141f") + (255,)); lamps = [(10, "e85c4c", (7, 6)[p > 3]), (44, "58a8e8", (4, 5)[p > 5])]
    for x, c, n in lamps: [d.rectangle((x, 28 - i * 3, x + 11, 29 - i * 3), fill=rgb(c if i < n else "242c3c") + (255,)) for i in range(7)]; d.ellipse((x + 16, 12, x + 23, 19), fill=rgb(c if p % 4 < 2 else "3c2c3c") + (255,))
    return im


def winner_statue(stone=("6c5c34", "a48c48", "d4b864", "f8e8a4"), line="342810", foot=("54545c", "7c7c80", "a4a49c", "ccccbc")):
    """A golden fighter on a block, 2 x 4 tiles."""
    s = mask(26, 40, ("o", 9, 1, 17, 10), ("p", (6, 11), (20, 11), (17, 25), (9, 25)), ("l", 4, (7, 13), (2, 7), (5, 1)), ("l", 4, (19, 13), (24, 18), (18, 21)), ("l", 5, (11, 24), (8, 38)), ("l", 5, (15, 24), (19, 38)))
    im = empty(32, 62); paste(im, form(mask(30, 18, ("r", 1, 4, 29, 18), ("r", 4, 0, 26, 6)), foot, "2a2a34", 5), 1, 44); paste(im, form(s, stone, line, 4), 3, 7); return stand(im, 2, 4, 90, 32, 0)


def pyramid(stone=("8c6440", "b4885a", "d0a874", "e8c894"), line="4c3420"):
    """A stepped tomb in the sand, 6 x 5 tiles."""
    im = empty(96, 80); paste(im, shadow(96, 22, 90), 0, 58); d = ImageDraw.Draw(im); r = random.Random(3)
    for i in range(8):
        a, b, y = 2 + i * 5.5, 94 - i * 5.5, 70 - i * 8; m = 50 + i * -0.2; d.polygon([(a, y + 8), (a + 3, y), (m, y), (m, y + 8)], fill=rgb(stone[2]) + (255,)); d.polygon([(m, y), (b - 3, y), (b, y + 8), (m, y + 8)], fill=rgb(stone[1]) + (255,)); d.line((a + 3, y, m, y), fill=rgb(stone[3]) + (255,)); d.line((m, y, b - 3, y), fill=rgb(stone[2]) + (255,)); d.line((a, y + 8, b, y + 8), fill=rgb(stone[0]) + (255,))
        for x in range(int(a) + 6 + i % 2 * 5, int(b) - 5, 11): d.line((x, y + 1, x, y + 7), fill=rgb(stone[0]) + (255,))
    d.polygon([(46, 7), (50, 1), (54, 7)], fill=rgb("f4dc98") + (255,)); d.rectangle((41, 57, 57, 78), fill=rgb(stone[3]) + (255,)); d.rectangle((44, 61, 54, 78), fill=rgb("20140f") + (255,)); return outline(im, line)


def antenna(p, iron=("3c4458", "6c7890", "a4b0c0"), lamp="f0503c"):
    """One of eight pictures of a mast with a red light, 2 x 5 tiles."""
    im = lattice(32, 78, 8, 2, iron, arms=((18, 9), (30, 12))); d = ImageDraw.Draw(im); d.ellipse((13, 0, 18, 5), fill=rgb(lamp if p < 4 else "5c2428") + (255,)); return stand(im, 2, 5, 80, 24, 0)


def water_tank(wood=("4c3830", "745848", "a08064", "c8a884"), line="241a18"):
    """A round tank on four legs, 3 x 5 tiles."""
    im = empty(48, 78); d = ImageDraw.Draw(im)
    for x in (8, 38): d.rectangle((x, 44, x + 3, 77), fill=rgb("3c4458") + (255,)); d.line((x, 44, x, 77), fill=rgb("8c98ac") + (255,))
    d.line((10, 48, 38, 72), fill=rgb("545e74") + (255,)); d.line((38, 48, 10, 72), fill=rgb("545e74") + (255,)); im = over(im, form(mask(48, 78, ("r", 4, 14, 44, 48, 2)), wood, line, 12)); d = ImageDraw.Draw(im); [d.line((x, 16, x, 46), fill=rgb(wood[0]) + (255,)) for x in range(9, 44, 5)]; [d.line((5, y, 42, y), fill=rgb("5c6478") + (255,)) for y in (21, 40)]
    return stand(over(im, form(mask(48, 78, ("p", (1, 16), (24, 1), (47, 16), (44, 20), (4, 20))), ("5c3430", "8c4c40", "b87058"), line, 6)), 3, 5, 90, 44, 0)


def air_unit(p, box=("4c5464", "7c8698", "a8b2c0", "d0d8e0"), line="20242f"):
    """One of eight pictures of a cooler with its fan, 2 x 2 tiles."""
    im = form(mask(30, 28, ("r", 0, 0, 30, 28, 1)), box, line, 4); d = ImageDraw.Draw(im); d.ellipse((6, 2, 23, 17), fill=rgb("20242f") + (255,)); a = p / PHASES * math.tau / 3
    for i in range(3): t = a + i * math.tau / 3; d.line((14.5, 9.5, 14.5 + math.cos(t) * 7, 9.5 + math.sin(t) * 6), fill=rgb("98a4b4") + (255,), width=3)
    [d.line((4, y, 25, y), fill=rgb(box[0]) + (255,)) for y in (20, 22, 24)]; return stand(im, 2, 2, 80, 32, 0)


def tall_mirror(p, frame=("5c4020", "a07830", "d8b050", "fceca0"), line="22161f"):
    """One of eight pictures of a mirror in a golden frame, 2 x 3 tiles."""
    im = form(mask(26, 44, ("o", 0, 0, 26, 26), ("r", 0, 12, 26, 40, 2), ("r", 3, 38, 23, 44, 1)), frame, line, 3); glass = mask(26, 44, ("o", 4, 4, 22, 24), ("r", 4, 13, 22, 36)); g = glass.load(); px = im.load()
    for y in range(44):
        for x in range(26):
            if g[x, y]: v = (x + y * 0.8 - p * 7) % 56; px[x, y] = mix("6c78b8", "e8f0ff", 0.85 if v < 4 else 0.5 if v < 9 else 0.18 + 0.12 * (y / 44)) + (255,)
    return stand(im, 2, 3, 80, 28, 0)


def crystal_ball(p, glow_=("5c3c9c", "8c64d0", "c4a0f4", "f4e8ff"), foot=("5c4020", "a07830", "d8b050"), line="22143a"):
    """One of eight pictures of a ball with a cloud in it, 2 x 2 tiles."""
    im = over(form(mask(24, 30, ("p", (6, 20), (18, 20), (22, 30), (2, 30))), foot, line, 4), form(mask(24, 30, ("o", 1, 0, 23, 22)), glow_, line, 9)); a = p / PHASES * math.tau
    d = ImageDraw.Draw(im); x, y = 12 + math.cos(a) * 4, 12 + math.sin(a) * 3; d.ellipse((x - 3, y - 2, x + 3, y + 2), fill=rgb(glow_[3]) + (255,)); return stand(im, 2, 2, 80, 26, 0)


def cocoon(silk=("7c7c60", "a8a880", "d0d0a8", "f0f0d4"), line="2c2c20"):
    """Somebody sleeps in here until spring, 1 x 2 tiles."""
    im = form(mask(15, 27, ("o", 1, 1, 14, 26), ("l", 2, (7, 0), (7, 4))), silk, line, 6); d = ImageDraw.Draw(im); [d.arc((0, y, 14, y + 7), 20, 160, fill=rgb(silk[0]) + (255,)) for y in (2, 7, 12, 17)]; return stand(im, 1, 2, 80, 14, 0)


def ancient_tree(bark=("2c2420", "54443a", "7c6858", "a89480"), leaf=("24402c", "3c6438", "5c8848", "88ac60"), line="16140f"):
    """A tree older than the wood around it, 6 x 6 tiles."""
    im = empty(96, 96); paste(im, shadow(80, 22, 100), 8, 74); im = over(im, form(mask(96, 96, ("p", (34, 92), (38, 40), (58, 40), (62, 92)), ("l", 9, (38, 78), (20, 92)), ("l", 9, (58, 78), (78, 92)), ("l", 7, (42, 50), (22, 34)), ("l", 7, (54, 50), (76, 32)), ("l", 6, (48, 84), (48, 94))), bark, line, 9)); d = ImageDraw.Draw(im); d.ellipse((42, 56, 53, 72), fill=rgb("100c0c") + (255,)); d.arc((40, 53, 55, 74), 160, 380, fill=rgb(bark[3]) + (255,)); r = random.Random(6)
    for x, y, w, h in ((0, 14, 42, 28), (52, 12, 44, 30), (20, 0, 54, 34), (30, 18, 38, 24)):
        blob = form(mask(96, 96, ("o", x, y, x + w, y + h)), leaf, line, 12); im = over(im, blob)
        for _ in range(26): paste(im, art("ab\nb.", {"a": leaf[r.randrange(2, 4)], "b": leaf[r.randrange(0, 2)]}), int(x + w * (0.15 + 0.7 * r.random())), int(y + h * (0.15 + 0.7 * r.random())))
    return im


def show_case(inside, frame=("2c3444", "54607c", "8c98b0", "c8d0dc"), wood=("4c3028", "74503c", "9c7454"), line="16181f"):
    """A glass case with a small find in it, 2 x 2 tiles."""
    im = over(form(mask(30, 30, ("r", 0, 15, 30, 30, 1)), wood, line, 4), form(mask(30, 30, ("r", 0, 0, 30, 18, 1)), frame, line, 3)); d = ImageDraw.Draw(im); d.rectangle((3, 3, 26, 14), fill=rgb("4c6478") + (255,)); d.rectangle((3, 11, 26, 14), fill=rgb("7c3440") + (255,)); paste(im, inside, 15 - inside.width // 2, 13 - inside.height); d.line((5, 11, 12, 4), fill=rgb("c0d8e4") + (255,)); d.line((8, 11, 14, 5), fill=rgb("90acbc") + (255,)); return stand(im, 2, 2, 80, 32, 0)


def dinosaur(bone=("7c6c58", "ac9c80", "d4c8a8", "f4ecd4"), line="3c3028", foot=("54545c", "7c7c80", "a4a49c")):
    """The bones of a giant, put together again, 7 x 6 tiles."""
    ribs = [("l", 2.6, (x, y), (x - 2, y + 9), (x + 1, y + 9 + n)) for x, y, n in ((42, 34, 8), (48, 33, 12), (54, 34, 13), (60, 36, 11), (66, 39, 7))]
    s = mask(112, 90, ("l", 5, (24, 18), (32, 28), (46, 33), (62, 36), (74, 42), (90, 54), (106, 70)), *ribs, ("p", (2, 8), (14, 2), (27, 8), (28, 18), (18, 20), (4, 17)), ("p", (6, 20), (24, 21), (18, 26), (8, 25)), ("l", 4.4, (70, 42), (62, 58), (72, 70), (66, 84), (58, 85)), ("l", 4.4, (74, 42), (82, 58), (80, 72), (86, 84), (78, 85)), ("l", 2.6, (40, 34), (34, 46), (29, 45)), ("l", 2.6, (44, 35), (40, 50), (35, 50)))
    im = empty(112, 96); paste(im, shadow(104, 20, 90), 4, 76); im = over(im, on_canvas(form(mask(104, 12, ("r", 0, 0, 104, 12, 2)), foot, "2a2a34", 4), 7, 6, 4, 83)); d = ImageDraw.Draw(im); d.line((52, 40, 52, 84), fill=rgb("3c4458") + (255,), width=2); paste(im, form(s, bone, line, 3), 0, 0); d = ImageDraw.Draw(im); d.ellipse((12, 7, 17, 12), fill=rgb(line) + (255,)); [d.line((x, 20, x + 1, 23), fill=rgb("fffbe8") + (255,)) for x in range(8, 23, 3)]; return im


def menhir(stone=("3c4450", "5c6874", "88949c", "b8c0bc"), line="1c222c", seed=2, w=18, h=38):
    """A standing stone, 2 x 3 tiles."""
    r = random.Random(seed); im = form(mask(w, h, ("p", (1, h), (2 + r.random() * 2, 8), (w * 0.35, 1), (w * 0.75, 0), (w - 2, 7 + r.random() * 4), (w - 1, h))), stone, line, 7, facets=11, seed=seed); d = ImageDraw.Draw(im); d.arc((4, 13, w - 6, 22), 0, 300, fill=rgb(stone[0]) + (255,)); return stand(im, 2, 3, 80, w + 6)


def stalagmite(stone, line, seed=1, w=13, h=26):
    """1 x 2 tiles."""
    return stand(form(mask(w, h, ("p", (0, h), (w * 0.3, h * 0.4), (w * 0.5, 0), (w * 0.66, h * 0.45), (w, h))), stone, line, 5, facets=8, seed=seed), 1, 2, 80, 16)


def anvil(iron=("2c3444", "4c586c", "7c8ca0", "b4c4d0"), wood=("4c3424", "785438", "a47c54"), line="141a26"):
    """An anvil on its block, 2 x 2 tiles."""
    return stand(over(form(mask(26, 26, ("r", 6, 13, 21, 26, 2)), wood, line, 4), form(mask(26, 26, ("p", (0, 3), (26, 1), (25, 6), (18, 8), (18, 12), (21, 15), (6, 15), (9, 12), (9, 8), (3, 7))), iron, line, 4)), 2, 2, 80, 24)


def fairy_ring(caps=(("6c3c7c", "a064ac", "d49cd8"), ("3c5c9c", "6c94cc", "b0d0f0")), stem=("8c94b0", "c4cce0", "f0f0f8"), line="241c3c"):
    """Small mushrooms in a circle, 3 x 3 tiles, nobody gets caught on it."""
    im = empty(48, 48)
    for i in sorted(range(9), key=lambda i: math.sin(i * math.tau / 9)): a = i * math.tau / 9; paste(im, mushroom(caps[i % 2], "f8f0ff", stem, line, 10, 10), round(19 + math.cos(a) * 18), round(20 + math.sin(a) * 15))
    return im


# --- the arenas ------------------------------------------------------------------------------------------------------------------

@arena
def country_road(o):
    b = Blocks("General", "Hollowbrook"); floor = meadow(b); grass = o.ground("grass", recolour(floor, tone(0.85, 0.86, tint="7ca058", amount=0.18)))
    straw = fit_ramp(b.one(0x0D), "80682c", "967c38", "a89048", "b8a45c"); o.ground("grain", Image.blend(straw, empty(16, 16, mean(straw)), 0.35)); o.edge("grain", Rim([(1, None), (2, "7c642c"), (1, 1.1)], seed=4, wave=2))
    o.ground("bloom", scatter(spread(recolour(floor, tone(0.7, 0.84, tint="7c9c5c", amount=0.2))), [art(".a.\naba\n.a.", {"a": "c06858", "b": "f0d078"}), art(".a.\naba\n.a.", {"a": "8478b8", "b": "e8dcf0"}), art("a", {"a": "d8c878"})], 34, 6, 7)); o.edge("bloom", soft_rim(o.pictures["bloom"], grass, 6))
    road = o.ground("road", plain(("8c745c", "947c62", "9a8268"), PEBBLES("b09a7c", "a08a6e", "6c5846"), 24, 3)); o.edge("road", path_rim(road, grass, 2, 0.8)); o.ground("brook", ripples(blots(("487ca0", "4e84a8", "548cb0"), 5, 7), "90c4dc", 22, 3, "406e90")); o.edge("brook", bank_rim(seed=6, shadow=0.8))
    dim = tone(0.9, 0.92); o.thing("fir", recolour(tree(b, floor), dim), 2); o.thing("apple", fruit_tree(("34582c", "4c7838", "6c9c48", "a0c468")), 1, flags=".#."); o.thing("bush", recolour(b.grid([[0x05]], "top"), dim)); o.thing("rock", recolour(b.grid([[0x9F]], "top"), dim)); o.thing("sign", recolour(b.grid([[0x03]], "top"), dim)); o.thing("posts", recolour(b.grid([[0xE6]], "top"), dim)); o.thing("fence", stand(FENCE)); o.thing("bale", hay_bale(), 1)
    o.thing("cart", milk_cart(), 1); o.thing("mill", [windmill(p) for p in range(PHASES)], 2, flags=".####. .####."); o.thing("scarecrow", scarecrow(), 1, flags=".#."); o.thing("cairn", cairn()); o.thing("bench", b.grid([[0x37A, 0x381]], "top")); o.thing("logs", b.grid([[0x37B, 0x382]], "top")); several(o, "tuft", tufts("5c7c40", "90b060")); several(o, "flower", [bloom(b, "7c4c9c", "a880cc", "f0e0fc"), bloom(b, "a8702c", "dca848", "fcf0a8")])
    bridge(o)


@arena
def hot_springs(o):
    stone = o.ground("stone", plain(("7c706c", "827670", "887c76"), PEBBLES("a09488", "8c8078", "5c5250"), 30, 4)); crust = o.ground("sulfur", cracked(("a08c4c", "a89454", "ae9a5c"), "7c6834", "bca868", 5, 6)); o.edge("sulfur", path_rim(crust, stone, 5, 0.75, 2))
    moss = o.ground("moss", plain(("5c7050", "627656", "687c5a"), BLADES("80946c", "506448"), 34, 7)); o.edge("moss", soft_rim(moss, stone, 7)); deck = o.ground("deck", plank_picture(("8c6444", "986e4c", "80583c"), "5c3c28", "b48c64")); o.edge("deck", raised_rim(["4c3424", "5c402c", "3c281c"], "bc9468", "2c1c14", 4, 4, 0, 3, wet=False))
    o.ground("spring", ripples(blots(("5c9ca0", "64a4a6", "6cacac"), 4, 7), "bce4dc", 26, 3, "508c94")); o.edge("spring", Rim(n=[(1, None), (2, ["b4a894", "a09480"]), (1, "4c4440"), (2, 0.78)], s_=[(1, None), (2, ["b4a894", "a09480"]), (1, 1.12)], w=[(1, None), (2, ["b4a894", "a09480"]), (1, 0.85)], seed=5, radius=13))
    grey = ("5c5454", "80746c", "a89c8c", "d0c4b0"); stones(o, grey, "2c2628"); o.thing("geyser", [geyser(p) for p in range(PHASES)], 1); o.thing("tub", bath_tub(), 1); o.thing("bamboo", bamboo(), 1); lit(o, "lantern", lantern(), ["f8d878", "fffadc"]); o.thing("gate", torii(), 1, flags="#..#."); o.thing("cairn", cairn()); o.thing("cherry", blossom(wide_tree(Blocks("General", "FuchsiaCity"))), 2, flags="### .#.")
    vent = boulder(26, 20, ("6c5838", "94804c", "bca868", "dccc90"), "342a1c", 5); ImageDraw.Draw(vent).ellipse((9, 9, 18, 15), fill=rgb("2c2018") + (255,)); o.thing("vent", vent, 1); o.thing("bench", Blocks("General", "Hollowbrook").grid([[0x37A, 0x381]], "top")); several(o, "petal", [sprinkled({"a": "e8a0b4", "b": "f8d0d8"}, s, 4) for s in (1, 2)]); several(o, "crumb", [sprinkled({"a": "c8b46c", "b": "8c7840"}, s, 6) for s in (3, 4)])


@arena
def sea_cave(o):
    b = Blocks("General", "SeafoamIslands"); f = lambda i: recolour(i, tone(0.7, 0.56, tint="2c5c78", amount=0.35)); shallow = o.ground("shallow", ripples(blots(("356c84", "3a748c", "407c94"), 5, 7), "7cc0cc", 24, 3, "2c5c74"))
    deep = o.ground("deep", recolour(b.moving(0x12B), tone(0.7, 0.55, tint="123c5c", amount=0.35))); o.edge("deep", Rim([(2, None), (3, mix(mean(shallow), mean(deep), 0.4)), (2, mix(mean(shallow), mean(deep), 0.75))], seed=5))
    rock = o.ground("rock", plain(("485870", "4e5e76", "54667c"), PEBBLES("70849a", "5c7088", "34445a"), 26, 5)); o.edge("rock", raised_rim(["34445a", "3c4c62"], "8ca4b4", "1c2838", 4, 3)); sand = o.ground("sand", plain(("8c8878", "928e7e", "989484"), [art("aaa", {"a": "a8a494"}), art("aa..\n..aa", {"a": "7c7868"})], 24, 8)); o.edge("sand", Rim([(1, None), (1, "b0d8dc"), (2, mix(mean(sand), mean(shallow), 0.5))], seed=3))
    reef = ripples(blots(("4c6c8c", "547494", "5c7c9a"), 4, 9), "94c8d4", 10, 5); r = random.Random(12); spots = [(r.choice((".a.a\nabab\n.ab.\n..a.", "a.a\nbab\n.b.")), r.randrange(SPAN), r.randrange(SPAN), r.choice((("d07890", "f0a8b0"), ("d8945c", "f4c48c"), ("a474c0", "d4a8e4")))) for _ in range(20)]
    for im in reef: [paste(im, art(s, {"a": c[0], "b": c[1]}), x + i, y + j) for s, x, y, c in spots for i in (0, -SPAN) for j in (0, -SPAN)]
    o.ground("reef", reef); o.edge("reef", Rim([(2, None), (1, "7cc0cc"), (1, None)], wave=2, seed=8)); o.wall("cliff", *cave_wall(b, f)); stones(o, ("3c4c64", "5c7088", "88a0b0", "bcd0d8"), "1c2838", "9cd0d8")
    pink = ("7c2c4c", "b84c6c", "e47c90", "fcc0c4"); gold = ("7c4420", "bc7434", "e8a858", "fcdc9c"); lilac = ("4c2c74", "7c54a8", "ac84d4", "e0c4f8"); [o.thing(f"coral_{i + 1}", coral(c, "2c1428", s), 1) for i, (c, s) in enumerate(((pink, 1), (gold, 4), (lilac, 8)))]; o.thing("pearl", pearl_shell(), 1); o.thing("wreck", recolour(wreck(), tone(0.7, 0.8, tint="2c5c78", amount=0.2)), 2, flags="##### ####."); o.thing("anchor", anchor_stone(), 1)
    cold = ("1c4c70", "3c94b4", "84d4e0", "e4fcfc"); o.thing("crystal", glowing(crystal(cold, [(5, 21, 6, 14, -2), (11, 22, 6, 11, 2), (8, 23, 6, 17, 0)]), 0.6)); o.thing("heart", glowing(crystal(cold, BIG_SPIKES, 32, 48), 0.6), 1); several(o, "shell", shifted(SHELL, [(1, 2), (3, 5)])); several(o, "star", shifted(STARFISH, [(2, 1), (3, 4)]))


@arena
def scrapyard(o):
    dirt = o.ground("dirt", plain(("5c5650", "625c54", "68625a"), PEBBLES("807a6c", "706a5e", "443e3a") + [art("aab", {"a": "8c6048", "b": "6c4838"})], 34, 4)); plates = recolour(slabs(("5c6470", "626a76", "586068"), "3c424c", "848c98", 32, 32, 5), tone(1, 1)); [paste(plates, art("ab.\nbba\n.b.", {"a": "7c5844", "b": "6c4c3c"}), x, y) for x, y in ((6, 9), (44, 20), (22, 50))]; o.ground("plates", plates); o.edge("plates", Rim([(1, "282c34"), (1, "8c94a0"), (1, 0.88)], wave=0, radius=3))
    base = blots(("30343e", "343843", "383c48"), 5, 3); wires = random.Random(5); d = ImageDraw.Draw(base)
    for i in range(11):
        x, y, c = wires.randrange(SPAN), wires.randrange(SPAN), ("8c4840", "4c6c94", "94803c")[i % 3]; w, h = wires.randint(14, 30), wires.randint(8, 20)
        for a in (0, -SPAN):
            for e in (0, -SPAN): d.arc((x + a, y + e, x + a + w, y + e + h), i * 40, i * 40 + 210, fill=rgb(c) + (255,))
    arcs = [(wires.randrange(SPAN), wires.randrange(SPAN), wires.randrange(PHASES), zigzag(22, 11, "c89828", "fff08c", i)) for i in range(5)]; live = []
    for p in range(PHASES): im = base.copy(); [paste(im, arc, x + a, y + e) for x, y, start, arc in arcs if (p + start) % PHASES < 2 for a in (0, -SPAN) for e in (0, -SPAN)]; live.append(glowing(im, 0.6))
    o.ground("wires", live); o.edge("wires", Rim([(1, None), (1, "1c1e26"), (1, "5c6070")], wave=2, seed=5, radius=12)); acid = bubbling(molten(("5c6c28", "647630", "708238", "7e9040", "90a24c"), 9, cells=3), "d0e070", "8c9c44", "f8ffd0"); o.ground("acid", glowing(acid)); o.edge("acid", Rim([(1, None), (1, "2c3018"), (1, "c4d868"), (1, 0.85)], wave=2, seed=8))
    o.wall("scrap", scrap(2, SPAN, SPAN), Rim(n=[(1, "181a20"), (1, 1.25)], w=[(1, "181a20"), (1, 1.2)], e=[(1, "181a20"), (1, 0.8)], wave=2, radius=4, seed=3), scrap(7))
    for n, c in (("red", ("5c2424", "8c3c34", "b4584c", "dc9484")), ("blue", ("24385c", "3c5c88", "5c84ac", "9cbcd4")), ("sand", ("5c5030", "8c7c48", "b4a468", "dcd09c"))): o.thing("car_" + n, old_car(c), 1)
    o.thing("tyres", tyre_stack()); lit(o, "battery", [big_battery(p) for p in range(PHASES)], ["f0d048", "fff8c0"], 1); o.thing("rod", [glowing(rod(p), 0.93) for p in range(PHASES)], 1, flags="##"); o.thing("crane", derrick(("7c5418", "b8842c", "e0b04c", "f8dc8c")), 1, flags="####.."); o.thing("bin", trash_can()); several(o, "barrel", [barrel(("6c2c2c", "a04438", "cc6c54", "eca488"), "301820"), barrel(("5c5410", "98881c", "ccb830", "f0e474"), "2c2814")], True); o.thing("crate", recolour(crate(), tone(0.7, 0.8)))
    o.thing("gear", stand(wheel(30, 8, ("4c4038", "745c4c", "9c8068", "c4ac90"), "20181a"), 2, 2, 60, 30, 1), 1); o.thing("neon", glowing(neon(3, "f8e060"), colours=["f8e060"]), 1); several(o, "bolt", shifted(art("ab\nbc", {"a": "b0b8c4", "b": "7c8694", "c": "3c434e"}), [(4, 9), (10, 5)])); several(o, "plate", [on_canvas(art(".aaaa.\nabbbba\nabcbba\n.aaaa.", {"a": "4c4a4c", "b": "7c7470", "c": "a8a098"}), 1, 1, x, y) for x, y in ((3, 6), (7, 3))])


@arena
def bamboo_grove(o):
    b = Blocks("General", "Mossgate"); floor = o.ground("floor", plain(("4c6a48", "52704c", "587652"), BLADES("6c8c5c", "42603e") + [art("aab", {"a": "8c8c54", "b": "707044"})], 40, 4)); leaves = o.ground("leaves", plain(("70703c", "767642", "7c7c48"), [art("aab.\n..ab", {"a": "9c9c5c", "b": "8c8c50"}), art("a.\nba\n.b", {"a": "a4a060", "b": "5c5c34"}), art("aaa", {"a": "60603a"})], 60, 6, gap=4)); o.edge("leaves", Rim([(2, None), (2, mix(mean(leaves), mean(floor), 0.5))], wave=2, seed=4))
    shoots = scatter(spread(floor), [art("..a..\na.b.a\nab.ba\n.bab.", {"a": "88b068", "b": "3c6440"}), art(".a.\nbab\n.b.", {"a": "a0c878", "b": "4c7c4c"})], 52, 9, 3); o.ground("shoots", shoots); o.edge("shoots", Rim([(1, None), (1, shade(mean(floor), 0.8))], wave=2, seed=5)); path = o.ground("path", plain(("8c8068", "92866e", "988c74"), PEBBLES("aca088", "9c9078", "6c6250"), 22, 5)); o.edge("path", path_rim(path, floor, 7, 0.78, 2))
    o.ground("brook", ripples(blots(("48807c", "4e8884", "54908a"), 5, 7), "98d0c0", 24, 3, "407470")); o.edge("brook", bank_rim(("6c7060", "545a4c", "3c4238"), "a0a888", seed=6, shadow=0.8)); stalks = ("24482c", "447c48", "5c9854", "98cc78"); leaf = ("3c7444", "74ac58"); top = scatter(empty(colour="3a6c3e"), [art("aab..\n.abbb", {"a": leaf[0], "b": leaf[1]}), art("...ba\nbbba.", {"a": leaf[0], "b": "8cc068"}), art("ab.\n.bb", {"a": "2c5834", "b": "508c4c"})], 150, 5, 3)
    o.wall("thicket", top, Rim([(1, "1c3c24"), (1, "74ac58")], e=[(1, "1c3c24"), (1, "2c5834")], wave=2, radius=6, seed=3), stick_front(stalks, leaf, "1c3824")); o.thing("bamboo", bamboo(), 1); o.thing("canes", bamboo(((4, 8), (12, 2), (20, 6), (27, 12))), 1); moss = ("44503c", "647450", "8c9c70", "b8c898"); stones(o, moss, "202820"); lit(o, "lantern", lantern(("4c5848", "6c7c60", "98a888", "c8d4b4"), "f8e090"), ["f8e090", "fffadc"]); o.thing("gate", torii(("2c5834", "4c8848", "80b468", "c0e09c"), "142818"), 1, flags="#..#."); o.thing("bell", temple_bell(), 1); o.thing("fern", curled_fern(), 1); o.thing("cairn", cairn(moss, "202820"))
    several(o, "sprout", [stand(form(mask(9, 13, ("p", (0, 13), (1, 7), (4.5, 0), (8, 7), (9, 13))), ("5c4430", "8c7048", "b8a068", "dcd08c"), "281e18", 3), 1, 1, 60, 11)], True); several(o, "leaf", shifted(art("aab\n.bb", {"a": "a8b468", "b": "7c8448"}), [(2, 3), (9, 6), (5, 10)])); several(o, "tuft", tufts("3c6440", "7cac60"))


@arena
def frozen_lake(o):
    b = Blocks("GeneralWinter", "Hollowbrook"); summer = Blocks("General", "Hollowbrook"); ice = o.ground("ice", streaks("7898b8", "90b0ca", "6484a4", 4, 8)); black = o.ground("black", scatter(streaks("40607e", "587c9a", "345270", 9, 7), [art(".a.\na.a\n.a.", {"a": "6c90ac"}), art("a", {"a": "88acc4"})], 14, 4, 10)); o.edge("black", Rim([(2, None), (3, mix(mean(black), mean(ice), 0.6)), (2, mix(mean(black), mean(ice), 0.3))], wave=2, seed=5, radius=14))
    snow = o.ground("snow", plain(("8c9cba", "90a0be", "94a4c2"), [art("a.a\n.a.", {"a": "8090b0"}), art("aa", {"a": "a4b4ce"})], 30, 5)); o.edge("snow", Rim(n=[(1, None), (2, "acbcd4")], s_=[(1, None), (1, "50708e"), (3, "7c8cac")], w=[(1, None), (1, "acbcd4"), (1, "9cacc8")], seed=4)); thin = o.ground("thin", cracked(("6c90ae", "7296b4", "789cb8"), "a8c8dc", "88acc8", 4, 6, 0.7)); o.edge("thin", Rim([(1, None), (1, "b0d0e0"), (1, 0.94)], wave=2, seed=7))
    track = o.ground("track", scatter(blots(("7c8cac", "8292b0"), 6, 5), [art("aaaaaaaa", {"a": "6c7c9e"}), art("aaaaa", {"a": "98a8c2"})], 26, 8, 6)); o.edge("track", Rim(n=[(1, None), (1, "64749a"), (1, 0.92)], s_=[(1, None), (1, "a8b8d0")], w=[(1, None), (1, "6c7c9e")], seed=6)); o.ground("water", recolour(b.moving(0x12B), tone(0.7, 0.66, tint="1c4c74", amount=0.3))); o.edge("water", bank_rim(("b0c8dc", "88a8c4", "5c80a4"), "dcecf4", seed=6, shadow=0.75))
    f = lambda i: recolour(i, tone(0.85, 0.9, tint="6c84b0", amount=0.08)); o.thing("fir", f(tree(b, meadow(b), summer)), 2); o.thing("bush", f(b.grid([[0x05]], "top"))); grey = ("54607c", "7484a0", "98a8bc", "bccad8"); o.thing("boulder", snowed(boulder(28, 24, grey, "2c3450", 9), 6), 1); several(o, "stone", [snowed(boulder(14, 12, grey, "2c3450", s), 3) for s in (4, 7)], True); o.thing("snowman", snowman(), 1); o.thing("sledge", sledge()); o.thing("igloo", igloo(), 2, flags="##### #####"); o.thing("hole", ice_hole(), 1); o.thing("boat", snowed(rowing_boat(summer), 3)); o.thing("tent", snowed(tent(("2c4c7c", "4c74a8", "7ca4cc", "bcd4e8"), "182440"), 5), 2); lit(o, "fire", campfire(), ["f08830", "ffd860", "fff8d0"], 1); o.thing("logs", f(snowed(b.grid([[0x37B, 0x382]], "top"), 3)))
    cold = ("34507c", "74a8d8", "b4dcf4", "f4fcff"); o.thing("crystal", glowing(crystal(cold, [(5, 21, 6, 14, -2), (11, 22, 6, 11, 2), (8, 23, 6, 17, 0)]), 0.6)); o.thing("spire", glowing(crystal(cold, BIG_SPIKES, 32, 48), 0.6), 1); several(o, "shards", glowing([crystal(cold, s, 16, 16) for s in SHARDS], 0.6)); several(o, "scratch", shifted(art("a.......\n.aa.....\n...aaa..\n......aa", {"a": "b0cce0"}), [(3, 4), (6, 9)]))


@arena
def stadium(o):
    sand = o.ground("sand", plain(("a08868", "a68e6e", "ac9474"), [art("aaa", {"a": "8c7658"}), art("aa..\n..aa", {"a": "b8a484"})], 30, 4)); lawn = empty(SPAN, SPAN, "5c8450"); d = ImageDraw.Draw(lawn); d.rectangle((0, 0, 31, 63), fill=rgb("648c56") + (255,)); lawn = o.ground("lawn", scatter(lawn, BLADES("78a066", "527a48"), 50, 5, 5)); o.edge("lawn", Rim([(1, "d8d8c8"), (1, 0.85)], wave=0, radius=6))
    lane = scatter(empty(colour="94503c"), [art("a", {"a": "a8604a"}), art("a", {"a": "804434"})], 90, 6, 3); d = ImageDraw.Draw(lane); o.ground("lane", lane); band = lane.crop((0, 0, 64, 16)); d = ImageDraw.Draw(band); d.line((0, 1, 63, 1), fill=rgb("dcd4c4") + (255,)); d.line((0, 9, 63, 9), fill=rgb("c0a090") + (255,)); o.edge("lane", Rim([(1, "5c3428"), (15, band)], wave=0, radius=12))
    mats = slabs(("4c6488", "506a8e", "486084"), "344868", "7c94b4", 32, 32, 4); o.ground("ring", mats); o.edge("ring", Rim([(1, "1c2030"), (3, "b83c3c"), (1, "f0e0d0"), (1, 0.85)], wave=0, radius=3)); o.ground("stone", slabs(("7c7c80", "828286", "88888a"), "5c5c64", "a8a8a4", 16, 16, 3)); o.edge("stone", Rim([(1, "3c3c44"), (1, "b8b8b0"), (1, 0.9)], wave=0, radius=2))
    seats = empty(SPAN, SPAN); d = ImageDraw.Draw(seats); r = random.Random(4); d.rectangle((0, 0, 63, 63), fill=rgb("5c6070") + (255,))
    for y in range(0, SPAN, 8):
        d.line((0, y + 7, 63, y + 7), fill=rgb("3c404c") + (255,))
        for x in range(0, SPAN, 8): c = ("a84840", "3c6ca0", "a88c3c")[(x // 32 + y // 16) % 3]; d.rectangle((x + 1, y + 1, x + 6, y + 5), fill=rgb(c) + (255,)); d.line((x + 1, y + 1, x + 6, y + 1), fill=mix(c, "ffffff", 0.35) + (255,))
    front = panel(32, "6c7080", "a0a4b0", "4c505c", "22242c"); d = ImageDraw.Draw(front)
    for x in range(0, SPAN, 32): d.polygon([(x + 6, 6), (x + 26, 6), (x + 26, 19), (x + 16, 25), (x + 6, 19)], fill=rgb("b84440" if x else "3c6ca0") + (255,), outline=rgb("22242c") + (255,)); d.ellipse((x + 12, 9, x + 20, 17), fill=rgb("f0e0b8") + (255,))
    o.wall("seats", seats, Rim([(1, "22242c"), (2, "a8acb8")], wave=0, radius=3), front, plain_ends(panel(32, "6c7080", "a0a4b0", "4c505c", "22242c"))); o.thing("flags", pennants(), 1, flags="#....#"); o.thing("bag", punch_bag(), 1); o.thing("weights", weights()); o.thing("trophy", trophy(), 1); o.thing("dummy", dummy()); o.thing("statue", winner_statue(), 1); lit(o, "board", [scoreboard(p) for p in range(PHASES)], ["e85c4c", "58a8e8"], 1, flags="#..#."); o.thing("gong", gong(), 1, flags="#.#")
    o.thing("bench", Blocks("General", "Hollowbrook").grid([[0x37A, 0x381]], "top")); o.thing("crate", crate()); lit(o, "torch", [brazier(p) for p in range(PHASES)], ["f08830", "ffd860", "fff8d0"], 1); several(o, "confetti", [sprinkled({"a": a, "b": c}, s, 6) for a, c, s in (("d05048", "e8b848", 1), ("5088c0", "e8e4d8", 2), ("58a068", "e8b848", 3))]); several(o, "foot", shifted(art("aa.\naa.\n...\n.aa\n.aa", {"a": "8c7658"}), [(4, 3), (8, 7)]))


@arena
def hideout(o):
    tiles_ = o.ground("tiles", slabs(("4c4858", "504c5c", "484454"), "343040", "706c80", 16, 16, 4)); lab = o.ground("lab", slabs(("74808c", "7a8692", "6e7a86"), "545e6a", "98a4ae", 32, 32, 6)); o.edge("lab", Rim([(1, "24222e"), (1, "a0acb8"), (1, 0.88)], wave=0, radius=3)); weave = empty(16, 16, "6c2430"); d = ImageDraw.Draw(weave); d.rectangle((2, 2, 13, 13), outline=rgb("803440") + (255,)); d.rectangle((6, 6, 9, 9), fill=rgb("8c4048") + (255,)); o.ground("carpet", weave); o.edge("carpet", Rim([(1, "1c1018"), (2, "b89048"), (1, "441820"), (1, 0.86)], wave=0, radius=3))
    goo = bubbling(molten(("5a3a68", "64447a", "70508a", "805e9c", "9874b4"), 9, cells=4), "c49cdc", "8464a0", "f0e0ff"); o.ground("goo", glowing(goo)); o.edge("goo", Rim([(1, None), (1, "2c1c38"), (1, "b088cc"), (1, 0.85)], wave=2, seed=8))
    o.ground("belt", empty(colour="34363f")); o.edge("belt", [Rim([(16, belt(p, mark="b85048"))], wave=0, radius=10) for p in range(PHASES)]); front = panel(32, "5c5468", "8c8498", "443c50", "1c1826"); plain_ = front.copy(); d = ImageDraw.Draw(front)
    for x in (4, 36): d.rectangle((x, 7, x + 23, 22), fill=rgb("1c1826") + (255,)); d.rectangle((x + 1, 8, x + 22, 21), fill=rgb("4c2834") + (255,)); d.rectangle((x + 4, 12, x + 19, 13), fill=rgb("e85448") + (255,)); d.rectangle((x + 4, 16, x + 13, 17), fill=rgb("e85448") + (255,))
    top, rim = cap("34303f", "14111c", "7c7488"); o.wall("wall", scatter(top, [art("aaa", {"a": "3e3a4a"})], 16, 5, 9), rim, glowing(front, colours=["e85448"]), plain_ends(plain_)); poison = ("4c2c64", "7c50a0", "b484d4", "ecd0ff"); o.thing("tank", [glowing(tank(p, poison, creature=form(mask(12, 14, ("o", 1, 1, 11, 12)), ("3c5c44", "64946c", "a0cc98"), "182c20", 4)), 0.55) for p in range(PHASES)], 1)
    plant = Blocks("Building", "PowerPlant"); dim = lambda i: recolour(i, tone(0.6, 0.72)); o.thing("console", dim(without(plant.grid([[0x2EE, 0x2EF], [0x2F6, 0x2F7]]), plant.one(0x29F)))); o.thing("engine", dim(plant.grid([[0x2F0, 0x2F1, 0x2F2], [0x2F8, 0x2F9, 0x2FA], [0x300, 0x301, 0x302]], "top")), 2); o.thing("crate", recolour(crate(), tone(0.6, 0.8))); o.thing("crates", stand(over(on_canvas(crate(), 2, 3, 0, 32), on_canvas(crate(), 2, 3, 16, 32), on_canvas(crate(), 2, 3, 8, 17)), 2, 3, 80, 31, 0), 1); several(o, "barrel", [barrel(("4c2c64", "7c50a0", "ac80cc", "e0c0f4"), "20142c"), barrel(("5c5410", "98881c", "ccb830", "f0e474"), "2c2814")], True); o.thing("valve", valve()); o.thing("neon", glowing(neon(6, "f05848"), colours=["f05848"]), 1); o.thing("bin", trash_can()); o.thing("machine", vending(0, ("4c1c28", "7c2c38", "ac4c50", "e09488")), 1)
    several(o, "drop", shifted(art(".aaa.\nabcba\n.aaa.", {"a": "4c2c5c", "b": "8c5cac", "c": "d0a8e8"}), [(3, 5), (8, 9)])); several(o, "note", [on_canvas(art("aaaaa\nabbba\naaaaa\nabbaa", {"a": "c8c4b8", "b": "7c7884"}), 1, 1, x, y) for x, y in ((3, 4), (8, 8))]); several(o, "crack", [shifted(art("a......\n.aa..a.\n...aa.a\n....a..", {"a": "343040"}), [(4, 5)])[0]])


@arena
def desert(o):
    b = Blocks("General", "MossgateInside"); wave_ = [art("aaaaaaa...\n......aaaa", {"a": "ac8c5c"}), art("aaaaaa", {"a": "ccb084"}), art("..aaaa..\naa....aa", {"a": "b09060"})]; sand = o.ground("sand", plain(("bc9c6c", "c0a070", "c4a474"), wave_, 34, 5)); ridge = o.ground("ridge", plain(("a88858", "ae8e5e", "b49464"), [art("aaaaaaaaa", {"a": "9c7c4c"}), art("aaaaaaa", {"a": "c4a878"})], 40, 7, gap=5)); o.edge("ridge", Rim(n=[(1, None), (3, "d4ba8c"), (1, "c4a878")], s_=[(1, None), (1, "8c6c40"), (3, "9c7c4c")], w=[(1, None), (2, "ccb080")], seed=4, wave=2))
    pan = o.ground("pan", cracked(("ac845c", "b28a62", "b69066"), "886442", "c49c74", 5, 7)); o.edge("pan", path_rim(pan, sand, 6, 0.82, 2)); o.ground("quick", molten(("a08050", "a68656", "ac8c5c", "b29262", "ba9a6a"), 6, cells=3)); o.edge("quick", Rim([(1, None), (2, "8c6c40"), (2, 0.9)], wave=2, seed=8, radius=14)); o.ground("plaza", slabs(("a88c68", "ae926e", "b49874"), "84694a", "ccb48c", 32, 16, 5)); o.edge("plaza", Rim([(1, None), (1, "7c6040"), (1, "ccb48c")], wave=1, radius=3, seed=5))
    grass = o.ground("oasis", recolour(meadow(b), tone(0.7, 0.84, tint="98a050", amount=0.3))); o.edge("oasis", path_rim(grass, sand, 8, 0.8, 2)); o.ground("pool", ripples(blots(("48889c", "4e90a4", "5698aa"), 5, 7), "90c8d0", 22, 3, "3c7488")); o.edge("pool", bank_rim(("8c6c44", "7c5c3c", "5c442c"), "bca070", seed=6, shadow=0.8))
    warm = ("7c5438", "a87c54", "cca478", "ecd0a4"); stones(o, warm, "3c281c"); o.thing("palm", recolour(palm_tree(b), tone(0.9, 0.92)), 1, flags=".##."); o.thing("cactus", cactus()); o.thing("cactus_small", cactus(small=True)); o.thing("skeleton", skeleton(), 1, solid=False); o.thing("pyramid", pyramid(), 3, flags="###### ###### ##..##"); o.thing("tent", tent(("7c5430", "b08450", "d8b07c", "f4dcb0"), "38220f"), 2); lit(o, "fire", campfire(), ["f08830", "ffd860", "fff8d0"], 1); stone = ("8c6c4c", "b4906c", "d4b48c", "f0d8b4"); o.thing("column", column(46, stone, "4c3828"), 1); o.thing("broken", column(28, stone, "4c3828", broken=True), 1); o.thing("urn", urn()); several(o, "bone", shifted(BONE, [(2, 5), (3, 8)])); several(o, "skull", shifted(SKULL, [(2, 4)])); several(o, "tuft", tufts("8c7440", "b89c58"))


@arena
def rooftops(o):
    gravel = o.ground("gravel", plain(("64687c", "6a6e82", "707488"), PEBBLES("8c90a4", "7c8094", "4c5064"), 60, 4, gap=4)); tar = scatter(empty(colour="484c5e"), [art("aaaa", {"a": "54586c"}), art("aa", {"a": "3e4254"})], 30, 6, 6); d = ImageDraw.Draw(tar); [d.line((0, y, 63, y), fill=rgb("383c4c") + (255,)) for y in (15, 47)]; o.ground("tar", tar); o.edge("tar", Rim([(1, "2c3040"), (1, "7c8094"), (1, 0.9)], wave=0, radius=3)); b = Blocks("General", "Hollowbrook"); green = o.ground("garden", recolour(meadow(b), tone(0.7, 0.8, tint="5c8c5c", amount=0.25))); o.edge("garden", Rim([(1, "2c3040"), (3, ["8c5c48", "9c6c54"]), (1, "4c3428"), (1, 0.85)], wave=0, radius=4))
    pad = slabs(("5c6c84", "60708a", "586880"), "485870", "8494ac", 64, 64, 3); d = ImageDraw.Draw(pad); [d.line(l, fill=rgb("c8b058") + (255,), width=2) for l in ((22, 31, 42, 31), (31, 22, 31, 42))]; o.ground("pad", pad); o.edge("pad", Rim([(1, "2c3040"), (2, "d8c060"), (1, "4c5870"), (1, 0.9)], wave=0, radius=8)); glass = empty(16, 16, "6c94ac"); d = ImageDraw.Draw(glass); d.rectangle((0, 0, 15, 15), outline=rgb("4c6078") + (255,)); d.line((3, 11, 10, 4), fill=rgb("94bccc") + (255,)); d.line((6, 12, 11, 7), fill=rgb("84acc0") + (255,)); o.ground("glass", glass); o.edge("glass", Rim([(1, "2c3040"), (2, "a4b0c0"), (1, "4c6078")], wave=0, radius=2))
    city = empty(colour="20243c"); d = ImageDraw.Draw(city); r = random.Random(4)
    for x, y, w, h in ((2, 4, 16, 22), (22, 0, 18, 26), (44, 6, 17, 18), (4, 32, 20, 26), (28, 32, 14, 28), (46, 30, 15, 28)):
        d.rectangle((x, y, x + w, y + h), fill=rgb(r.choice(("2a3050", "2c2c4c", "303858"))) + (255,))
        for i in range(x + 3, x + w - 2, 4):
            for j in range(y + 3, y + h - 2, 5):
                if r.random() < 0.45: d.rectangle((i, j, i + 1, j + 1), fill=rgb(r.choice(("d8b868", "a88c5c", "7c90b8"))) + (255,))
    o.ground("street", glowing(city, colours=["d8b868", "a88c5c", "7c90b8"])); brick = bricks(("4c4458", "544c60", "463e52"), "302a3c", "746c80", 5, 16, 8).crop((0, 0, 64, 12)); o.edge("street", Rim(n=[(1, "343848"), (3, "a0a8b8"), (12, brick)], w=[(1, "343848"), (3, "98a0b0"), (1, "181a2c")], s_=[(1, "343848"), (3, "b0b8c4"), (1, "181a2c")], wave=0, radius=3))
    o.thing("sock", [windsock(p) for p in range(PHASES)], 1, flags=".#."); lit(o, "mast", [antenna(p) for p in range(PHASES)], ["f0503c"], 1, flags="##"); o.thing("tank", water_tank(), 2, flags="### #.#"); o.thing("cooler", [air_unit(p) for p in range(PHASES)], 1); lit(o, "neon", neon(1, "58c8e8"), ["58c8e8"], 1); o.thing("nest", nest(), 1); o.thing("bench", b.grid([[0x37A, 0x381]], "top")); o.thing("bush", recolour(b.grid([[0x05]], "top"), tone(0.85, 0.85))); several(o, "pot", [over(on_canvas(form(mask(11, 10, ("p", (0, 0), (11, 0), (9, 10), (2, 10))), ("6c3c30", "985844", "c08060", "e4b08c"), "341c1c", 3), 1, 2, 3, 21), on_canvas(form(mask(13, 13, ("o", 0, 0, 13, 13)), c, "1c3424", 5), 1, 2, 2, 10)) for c in (("2c5c3c", "448450", "74b068"), ("7c3c5c", "b46480", "e8a0b0"))], True)
    o.thing("crate", crate()); several(o, "gull", [on_canvas(art(".aa.....\nbab.....\n..aaaaa.\n..aaccdd\n...aac..\n...e.e..", {"a": "e4e8f0", "b": "e0a040", "c": "98a0b4", "d": "3c434e", "e": "d08838"}), 1, 1, x, y) for x, y in ((4, 5), (6, 8))]); several(o, "feather", shifted(art("...a\n.aab\naab.\nb...", {"a": "dce0ec", "b": "98a0b8"}), [(4, 6), (9, 3)])); several(o, "puddle", [on_canvas(art("..aaaaa..\n.abbbbba.\nabbcbbbba\n.aaaaaaa.", {"a": "50586c", "b": "7088a4", "c": "b0c8d8"}), 1, 1, 3, 6)])


@arena
def mirror_hall(o):
    floor = empty(32, 32); d = ImageDraw.Draw(floor)
    for x in (0, 16):
        for y in (0, 16): c = "4c446c" if (x + y) % 32 else "585078"; d.rectangle((x, y, x + 15, y + 15), fill=rgb(c) + (255,)); d.line((x, y, x + 15, y), fill=mix(c, "ffffff", 0.16) + (255,)); d.line((x, y + 15, x + 15, y + 15), fill=shade(c, 0.86) + (255,))
    o.ground("floor", floor); mirror = [streaks("7478a8", "9ca0cc", "646898", 4, 9) for _ in range(PHASES)]; r = random.Random(7); spots = [(r.randrange(SPAN), r.randrange(SPAN), r.randrange(PHASES)) for _ in range(7)]
    for p, im in enumerate(mirror): [paste(im, art("..a..\n..a..\naabaa\n..a..\n..a.." if (p + s) % PHASES == 0 else ".a.\naba\n.a.", {"a": "c4c8ec", "b": "ffffff"}), x, y) for x, y, s in spots if (p + s) % PHASES < 3 and x < 58 and y < 58]
    o.ground("mirror", mirror); o.edge("mirror", Rim([(1, "241c3c"), (2, "c8a858"), (1, "4c4870"), (1, 1.12)], wave=0, radius=5)); weave = empty(16, 16, "542c68"); d = ImageDraw.Draw(weave); d.polygon([(8, 3), (13, 8), (8, 13), (3, 8)], outline=rgb("683c7c") + (255,)); d.point((8, 8), fill=rgb("b48cc8") + (255,)); o.ground("carpet", weave); o.edge("carpet", Rim([(1, "1c1030"), (2, "b89450"), (1, "381c48"), (1, 0.86)], wave=0, radius=3))
    stars = scatter(blots(("28284c", "2c2c52", "303058"), 5, 5), [art("a", {"a": "a8b0e0"}), art("a", {"a": "6c74ac"}), art(".a.\naba\n.a.", {"a": "7c84c0", "b": "f4f4ff"})], 34, 6, 6); o.ground("stars", glowing(stars, 0.55)); o.edge("stars", Rim([(1, "14142c"), (1, "8c94d0"), (1, "3c3c6c")], wave=0, radius=10)); rune = []
    for p in range(PHASES):
        im = empty(colour="544c80"); d = ImageDraw.Draw(im); c = mix("5c548c", "ecb8f4", 0.42 + 0.26 * math.sin(math.tau * p / PHASES)) + (254,)
        for x, y in ((31, 31), (-1, -1), (63, -1), (-1, 63), (63, 63)): d.ellipse((x - 13, y - 13, x + 13, y + 13), outline=c); d.polygon([(x + math.cos(a) * 10, y + math.sin(a) * 10) for a in (-1.57, 0.52, 2.62)], outline=c); d.ellipse((x - 3, y - 3, x + 3, y + 3), outline=c)
        rune.append(im)
    o.ground("circle", rune); o.edge("circle", Rim([(1, "241c40"), (1, "e0b0ec"), (1, "443c70")], wave=0, radius=8)); front = panel(32, "4c3c64", "8c74a8", "3a2c50", "18101f", "382848"); plain_ = front.copy(); d = ImageDraw.Draw(front)
    for x in (5, 37): d.rounded_rectangle((x - 1, 5, x + 22, 26), 8, fill=rgb("c8a050") + (255,)); d.rounded_rectangle((x + 1, 7, x + 20, 26), 7, fill=rgb("8c98d0") + (255,)); d.line((x + 5, 22, x + 15, 9), fill=rgb("e0e8ff") + (255,), width=2); d.line((x + 11, 23, x + 18, 14), fill=rgb("b4c0ec") + (255,))
    top, rim = cap("2c2440", "120c1e", "705c90"); o.wall("wall", scatter(top, [art("aaa", {"a": "362c4c"})], 18, 5, 8), rim, glowing(front, colours=["8c98d0", "e0e8ff", "b4c0ec"]), plain_ends(plain_)); o.thing("glass", [tall_mirror(p) for p in range(PHASES)], 1); lit(o, "ball", [crystal_ball(p) for p in range(PHASES)], ["c4a0f4", "f4e8ff"], 1); violet = ("4c4478", "7c74ac", "b4acd8", "ece8fc"); o.thing("column", column(46, violet, "241c40"), 1); o.thing("broken", column(28, violet, "241c40", broken=True), 1); lit(o, "candles", [candelabra(p, ("5c4020", "a07830", "d8b050", "fceca0"), ("b85cc0", "f0a8f0", "fff0ff"), "22161f") for p in range(PHASES)], ["b85cc0", "f0a8f0", "fff0ff"], 1, flags="##")
    [o.thing(f"floating_{i + 1}", [glowing(floating(p, c), 0.62) for p in range(PHASES)], 1, flags="##") for i, c in enumerate((("54307c", "8c58b4", "c494e0", "f4dcfc"), ("30507c", "5888b4", "94c4e0", "dcf4fc")))]; o.thing("clock", tall_clock(), 1); o.thing("urn", urn(violet, "241c40", "d8b050")); several(o, "shard", [glowing(crystal(("3c3c74", "8c94d0", "c4ccf4", "ffffff"), s, 16, 16), 0.7) for s in SHARDS]); several(o, "glint", shifted(art("..a..\n.aba.\n..a..", {"a": "a0a0d0", "b": "ffffff"}), [(3, 4), (8, 8)]))


@arena
def old_wood(o):
    b = Blocks("General", "Mossgate"); mulch = o.ground("mulch", plain(("5c4c3c", "625240", "685846"), [art("aab", {"a": "7c6c50", "b": "4c3e32"}), art("a.\n.a", {"a": "867454"}), art("ab\nb.", {"a": "8c6c44", "b": "4c3e32"})], 60, 4, gap=4)); moss = o.ground("moss", recolour(meadow(b), tone(0.65, 0.72, tint="4c6c34", amount=0.35))); o.edge("moss", Rim([(1, None), (2, mix(mean(moss), mean(mulch), 0.5)), (1, 0.86)], wave=2, seed=4)); net = cracks(SPAN, 3, 8); roots = blots(("54443a", "5a4a3e"), 5, 6); px = roots.load()
    for y in range(SPAN):
        for x in range(SPAN):
            if net[y][x] < 2.3: px[x, y] = rgb("80684e" if net[y][x] < 1.3 else "6c5642") + (255,)
            elif net[y][x] < 3.3: px[x, y] = rgb("3e322c") + (255,)
    o.ground("roots", roots); o.edge("roots", Rim([(1, None), (1, "3e322c"), (2, ["80684e", "6c5642"])], wave=2, seed=6, radius=13)); sap = molten(("9c6420", "a86e24", "b47a2c", "c08834", "d09c44"), 5, cells=3); o.ground("sap", glowing(sap, 0.7)); o.edge("sap", Rim([(1, None), (1, "4c2c14"), (1, "f0c868"), (1, 0.86)], wave=2, seed=8, radius=12)); fern = Image.blend(recolour(b.one(0x0D), tone(0.6, 0.62, tint="34542c", amount=0.35)), empty(16, 16, mean(moss)), 0.25); o.ground("fern", fern); o.edge("fern", Rim([(1, None), (1, shade(mean(moss), 0.7))], seed=5))
    o.thing("ancient", ancient_tree(), 1, flags="..##.."); bark = ("2c2420", "54443a", "7c6858", "a89480"); [o.thing(f"tree_{i + 1}", bare_tree(bark, "16140f", t), 1, flags="##") for i, t in enumerate((False, True))]; o.thing("stump", stand(STUMP)); o.thing("log", mushroom_log(("34281f", "54443a", "7c6858", "a89480"), "16140f", ("8c4c20", "c87c34", "f0b868")), 1); o.thing("cocoon", cocoon()); o.thing("hive", great_hive(), 2, flags=".###. .###."); o.thing("fern_big", curled_fern(), 1); amber = ("7c3c10", "c07820", "f0b444", "fff0b0"); o.thing("amber", glowing(crystal(amber, [(5, 21, 6, 12, -2), (11, 22, 6, 9, 2), (8, 23, 6, 15, 0)]), 0.6))
    brown = ("5c3018", "945028", "c88044", "ecbc80"); red = ("6c1c20", "a03430", "cc5848", "f09c80"); o.thing("toadstool_big", stand(mushroom(brown, "f4e0b8", w=30, h=36), 2, 3, 80, 26), 1); several(o, "toadstool", [stand(mushroom(c, "f8e8d0", w=14, h=14), 1, 1, 70, 13) for c in (brown, red)], True); stones(o, ("3c4438", "5c6850", "889470", "b4c098"), "1c221c"); web = Blocks("General", "MossgateInside"); o.thing("web", recolour(without(web.grid([[0x324, 0x325]]), meadow(web)), tone(0.3, 0.95)), solid=False)
    several(o, "leaf", shifted(art("aab\n.bb", {"a": "b08444", "b": "7c5830"}), [(2, 3), (9, 6), (5, 10)])); several(o, "tuft", tufts("3c5430", "7c9c54")); several(o, "mould", [on_canvas(art(".a..b\naab.a\n.a.aa", {"a": "8ca070", "b": "c8d4a0"}), 1, 1, x, y) for x, y in ((3, 4), (8, 8))])


@arena
def fossil_museum(o):
    marble = o.ground("marble", slabs(("88847c", "8e8a82", "827e76"), "6c6860", "a8a498", 32, 32, 4)); wood = o.ground("parquet", bricks(("7c5c40", "846446", "74543a"), "5c4230", "a07c58", 5, 16, 8)); o.edge("parquet", Rim([(1, "34281f"), (1, "ac8a60"), (1, 0.88)], wave=0, radius=2)); dig = o.ground("dig", plain(("94784e", "9a7e54", "a0845a"), PEBBLES("b89c70", "a88c60", "6c5638") + [art("aab\nb..", {"a": "e4dcc0", "b": "b8ac8c"})], 34, 5)); o.edge("dig", Rim([(1, "34281f"), (3, plank_picture(("8c6444", "986e4c", "80583c"), "5c3c28", "b48c64").crop((0, 0, 64, 4))), (1, "4c3824"), (1, 0.84)], wave=0, radius=2))
    rock = o.ground("rock", cracked(("6c665e", "726c64", "78726a"), "4c4640", "8c867a", 4, 6)); o.edge("rock", Rim([(1, "2c2824"), (1, "9c9688"), (1, 0.9)], wave=1, radius=5, seed=4)); weave = empty(16, 16, "34506c"); d = ImageDraw.Draw(weave); d.rectangle((3, 3, 12, 12), outline=rgb("446484") + (255,)); d.point((8, 8), fill=rgb("88a8c0") + (255,)); o.ground("carpet", weave); o.edge("carpet", Rim([(1, "14202c"), (2, "c0a058"), (1, "22384c"), (1, 0.88)], wave=0, radius=3))
    front = panel(32, "9c8c74", "c8b898", "7c6c58", "342c24", "5c4838"); plain_ = front.copy(); d = ImageDraw.Draw(front)
    for x, inside in ((6, SHELL), (38, BONE)): d.rectangle((x, 6, x + 20, 23), fill=rgb("5c4028") + (255,)); d.rectangle((x + 2, 8, x + 18, 21), fill=rgb("d8ccb0") + (255,)); paste(front, recolour(inside, tone(0.4, 0.75)), x + 10 - inside.width // 2, 15 - inside.height // 2)
    top, rim = cap("5c5044", "241c18", "a89878"); o.wall("wall", scatter(top, [art("aaa", {"a": "66594c"})], 18, 5, 8), rim, front, plain_ends(plain_)); cream = ("8c8474", "b4ac98", "d8d0bc", "f4f0e0"); o.thing("column", column(46, cream, "3c362c"), 1); o.thing("dino", dinosaur(), 2, flags=".#####. #######"); o.thing("skeleton", stand(skeleton()), 1); o.thing("ammonite", ammonite(), 2, flags=".##. ####")
    amber = form(mask(12, 10, ("o", 0, 0, 12, 10)), ("a85c18", "e09830", "fcd470", "fff8d0"), "5c3010", 5); egg = form(mask(10, 11, ("o", 0, 0, 10, 11)), ("7c8468", "a8b08c", "d4d8b8", "f4f4e0"), "343828", 5); [o.thing(f"case_{i + 1}", show_case(im), 1) for i, im in enumerate((SHELL.crop(SHELL.getbbox()), amber, egg, BONE.crop(BONE.getbbox())))]; stones(o, ("54504c", "7c766c", "a8a090", "d0c8b4"), "26221f"); o.thing("meteor", glowing(boulder(38, 32, ("2c2438", "4c4060", "786c90", "b0a4c4"), "14101c", 3), 0.99), 1)
    h = Blocks("General", "Hollowbrook"); o.thing("bench", h.grid([[0x37A, 0x381]], "top")); o.thing("crate", crate()); o.thing("plant", over(on_canvas(form(mask(12, 11, ("p", (0, 0), (12, 0), (10, 11), (2, 11))), ("4c5468", "78849c", "a8b4c4"), "20242f", 3), 1, 2, 2, 20), on_canvas(form(mask(15, 19, ("o", 0, 2, 8, 14), ("o", 7, 2, 15, 14), ("o", 3, 0, 12, 19)), ("245034", "3c7848", "68a860"), "14281c", 5), 1, 2, 0, 3))); o.thing("rope", stand(over(form(mask(30, 18, ("r", 1, 2, 4, 18), ("r", 26, 2, 29, 18), ("o", 0, 0, 5, 5), ("o", 25, 0, 30, 5)), ("7c5c20", "c09838", "f0d070"), "342810", 2), form(mask(30, 18, ("l", 2.4, (4, 5), (10, 10), (15, 11), (20, 10), (26, 5))), ("7c2430", "b43c44", "e07070"), "34101c", 2)), 2, 2, 60, 30, 0), 1)
    pick = art("..aaaa....\n.aabbaaa..\naa..cd.aaa\na...cd...a\n....cd....\n....cd....\n....cd....\n....cd....\n....cd....", {"a": "5c687c", "b": "a8b4c0", "c": "94684a", "d": "6c4830"}); several(o, "tool", [on_canvas(pick, 1, 1, 3, 4), on_canvas(pick.transpose(Image.ROTATE_90), 1, 1, 3, 4)]); several(o, "bone", shifted(BONE, [(2, 5), (3, 8)])); several(o, "fossil", [recolour(object_picture("graphics/object_events/pics/misc/fossil.png"), tone(0.8, 0.9))])


@arena
def foggy_moor(o):
    b = Blocks("General", "Mossgate"); moor = o.ground("moor", recolour(meadow(b), tone(0.4, 0.66, tint="4c5c58", amount=0.45))); bog = ripples(blots(("38484e", "3c4e54", "42545a"), 5, 7), "70888c", 18, 3, "303e44"); o.ground("bog", bog); o.edge("bog", bank_rim(("4c4a40", "3c3c36", "2a2c2a"), "74786a", seed=6, shadow=0.75)); peat = o.ground("peat", plain(("4a423e", "504844", "564e48"), PEBBLES("6c6258", "5c544c", "342e2c") + [art("aaaa", {"a": "3e3734"})], 34, 5)); o.edge("peat", path_rim(peat, moor, 5, 0.78, 2))
    heather = scatter(spread(o.pictures["moor"]), [art(".a.\naba\n.c.", {"a": "7c6890", "b": "a890b8", "c": "3c4c40"}), art("a.a\n.a.", {"a": "6c5c80"})], 60, 7, 4); o.ground("heather", heather); o.edge("heather", soft_rim(heather, moor, 6)); planks = o.ground("planks", plank_picture(("60585a", "6a6262", "565050"), "38323a", "847c7c")); o.edge("planks", raised_rim(["2c2830", "242028"], "8c8484", "1a1820", 4, 4, 0, 3)); base = blots(("2c4c5c", "305264", "36586c"), 4, 7); wisps = ripples(base, "a0f0f0", 16, 5, "264454"); o.ground("wisps", glowing(wisps, 0.5)); o.edge("wisps", Rim([(1, None), (1, "1c2c34"), (1, "7cc8d0"), (1, 0.86)], wave=2, seed=8, radius=13))
    [o.thing(f"tree_{i + 1}", bare_tree(("22242c", "3c404a", "5c626c", "808890"), "101218", t), 1, flags="##") for i, t in enumerate((False, True))]; grey = ("3c4450", "5c6874", "88949c", "b8c0bc"); [o.thing(f"menhir_{i + 1}", menhir(grey, seed=s, w=w, h=h), 1) for i, (s, w, h) in enumerate(((2, 18, 38), (5, 22, 32), (9, 16, 42)))]; stones(o, grey, "1c222c"); lit(o, "lantern", lantern(("343c44", "545e68", "7c8890", "a8b4b8"), "a0f0e8", "14181f"), ["a0f0e8", "fffadc"]); o.thing("crypt", crypt(), 2); o.thing("skeleton", recolour(stand(skeleton()), tone(0.5, 0.75)), 1); o.thing("boat", recolour(rowing_boat(Blocks("General", "Hollowbrook")), tone(0.4, 0.65))); lit(o, "candles", [candelabra(p, flame=("3c9ca8", "88ecec", "f0ffff")) for p in range(PHASES)], ["3c9ca8", "88ecec", "f0ffff"], 1, flags="##")
    several(o, "reed", [recolour(shifted(reed(s), [(x, y)])[0], tone(0.45, 0.75)) for s, x, y in ((1, 0, 0), (2, 3, -3), (3, -3, 2))]); several(o, "tuft", tufts("3c4c44", "748878")); several(o, "bone", shifted(recolour(BONE, tone(0.4, 0.8)), [(2, 5)])); lit(o, "flame", [over(on_canvas(art(("..a..\n.aba.\n.bcb.\nabcba\n.aba.", ".a...\n.aba.\nabcb.\n.bcba\n.aba.")[p // 2 % 2], {"a": "3c8ca0", "b": "88dce4", "c": "f0ffff"}), 1, 1, 5, 6)) for p in range(PHASES)], ["3c8ca0", "88dce4", "f0ffff"], solid=False)


@arena
def sky_pillar(o):
    sandy = ("8c8468", "928a6e", "867e62"); tiles_ = o.ground("tiles", slabs(sandy, "6c6450", "b0a88c", 32, 32, 4), [scatter(slabs(sandy, "6c6450", "b0a88c", 32, 32, 4), [art("a..a..\n.aa.a.\n...a.a", {"a": "6c6450"}), art("aa.\n.aa", {"a": "74845c"})], 10, 4, 12)]); mosaic = empty(colour="34685c"); d = ImageDraw.Draw(mosaic)
    for y in range(0, SPAN, 8):
        for x in range(0, SPAN, 8): a = x + (4 if y // 8 % 2 else 0); [d.pieslice((a + e, y - 5, a + e + 7, y + 6), 0, 180, fill=rgb("3c7868") + (255,), outline=rgb("28564c") + (255,)) for e in (0, -SPAN)]
    [paste(mosaic, art("..a..\n.aba.\nabcba\n.aba.\n..a..", {"a": "8c7c34", "b": "c8b048", "c": "f4e08c"}), x, y) for x, y in ((13, 13), (45, 45))]; o.ground("mosaic", mosaic); o.edge("mosaic", Rim([(1, "1c3830"), (2, "c8a848"), (1, "285448"), (1, 0.88)], wave=0, radius=3)); moss = o.ground("moss", plain(("647850", "6a7e56", "70845c"), BLADES("8ca070", "566a46"), 40, 6)); o.edge("moss", Rim([(1, None), (2, mix(mean(moss), mean(tiles_), 0.5))], wave=2, seed=5)); court = o.ground("court", slabs(("746c5c", "7a7262", "6e6656"), "565042", "989080", 16, 16, 7)); o.edge("court", raised_rim(["4c4638", "585244"], "a8a08c", "2e2a22", 3, 3, 0, 2, wet=False))
    sky = blots(("6c94bc", "789ec4", "88aacc", "98b8d2"), 4, 7, 2); o.ground("sky", sky); o.edge("sky", Rim(n=[(1, None), (2, "c0b898"), (5, bricks(sandy, "6c6450", "b0a88c", 4, 16, 8).crop((0, 0, 64, 5))), (2, ["5c5644", "6c6450"]), (2, 0.86)], w=[(1, None), (2, "b0a88c"), (2, "6c6450")], s_=[(1, None), (2, "c8c0a4"), (1, "6c6450")], wave=2, seed=7, radius=6)); front = bricks(("847c62", "8c846a", "7c745a"), "5c5644", "b0a88c", 7, 16, 8).crop((0, 0, 64, 32)); plain_ = front.copy(); [paste(front, art("....aaaa....\n..aabbbbaa..\n.abb.aa.bba.\nabb.a..a.bba\nabb..aa..bba\n.abb....bba.\n..ab.aa.ba..\n....a..a....", {"a": "2c5c50", "b": "4c9080"}), x, 9) for x in (10, 42)]
    ImageDraw.Draw(front).line((0, 31, 63, 31), fill=rgb("342e24") + (255,)); top, rim = cap("6c6650", "302c22", "b8b094"); o.wall("wall", scatter(top, [art("aaa", {"a": "78725a"}), art("aa\n.a", {"a": "66784c"})], 26, 5, 7), rim, front, plain_ends(plain_)); stone = ("6c6450", "948c74", "bcb498", "e8e0c4"); o.thing("column", column(46, stone, "3a3428"), 1); o.thing("broken", column(28, stone, "3a3428", broken=True), 1); lit(o, "brazier", [brazier(p) for p in range(PHASES)], ["f08830", "ffd860", "fff8d0"], 1); jade = ("14483c", "24806c", "4cbc94", "b0f4cc", "f0fff0"); lit(o, "serpent", golden_dragon(jade, ("5c5644", "847c64", "aca48a", "d4ccb0"), "0c241c", "f8e060"), ["f8e060"], 2, flags=".####. ######")
    o.thing("eggs", eggs(), 1); o.thing("urn", urn(("1c4c40", "347c68", "5cb090", "a8e4c0"), "102a22", "e4bc54")); [o.thing(f"obelisk_{i + 1}", glowing(obelisk(i * 3 + 1, stone, "3a3428", "70f0c0"), colours=["70f0c0"])) for i in range(2)]; stones(o, ("5c5644", "847c64", "b0a88c", "d8d0b4"), "2e2a20"); o.thing("block", stand(cube(28, 24, 9, ("5c5644", "847c64", "a89f84", "ccc4a8"), "2e2a20"), 2, 2, 80, 30, 0), 1); several(o, "crack", [shifted(art("a......\n.aa..a.\n...aa.a\n....a..", {"a": "5c5644"}), [p])[0] for p in ((4, 5), (6, 9))]); several(o, "tuft", tufts("5c7048", "98b074")); several(o, "crumb", [sprinkled({"a": "b0a88c", "b": "6c6450"}, s, 5) for s in (2, 5)])


@arena
def moonless_cave(o):
    b = Blocks("General", "MtEmber"); f = lambda i: recolour(i, ramp("1c182c", "383052", "564a76", "76689a", "9c8cc0", low=0.1, high=0.9)); stone = o.ground("stone", plain(("3a364c", "3e3a50", "423e56"), PEBBLES("5c5674", "4c4662", "282438"), 26, 4)); gravel = o.ground("gravel", plain(("343044", "383448", "3e3a50"), PEBBLES("5c5672", "4a4660", "221e30"), 90, 6, gap=3)); o.edge("gravel", Rim([(1, None), (1, "262236"), (1, 0.92)], wave=2, seed=4)); shade_ = molten(("241a38", "281e3e", "2e2246", "36284e", "42305c"), 6, cells=3); o.ground("gloom", shade_); o.edge("gloom", Rim([(1, None), (3, "2c204480"), (2, "2c2044c0")], wave=3, seed=5, radius=14))
    glowmoss = scatter(spread(o.pictures["stone"]), [art("a.a\n.a.", {"a": "3c8c84"}), art(".a.\naba\n.a.", {"a": "2c6c70", "b": "88f0d8"}), art("a", {"a": "5cc4b0"})], 46, 9, 5); o.ground("glow", glowing(glowmoss, colours=["3c8c84", "88f0d8", "5cc4b0"])); o.edge("glow", Rim([(2, None)], wave=2, seed=6)); o.ground("pool", ripples(blots(("1c2440", "202a48", "24304e"), 5, 7), "5c74a8", 14, 3, "181f38")); o.edge("pool", bank_rim(("3c3850", "2c283e", "1c1a2a"), "6c6688", seed=6, shadow=0.75)); o.ground("abyss", empty(colour="0c0a14")); o.edge("abyss", Rim(n=[(1, None), (1, "645c80"), (5, rock_front(("28243a", "342f48", "443e5a"), "18142a", 5, 12).crop((0, 0, 64, 5))), (2, "14111f")], w=[(1, None), (1, "5c5478"), (2, "241f34")], s_=[(1, None), (1, "645c80"), (1, "241f34")], wave=2, seed=7, radius=7))
    o.wall("cliff", *cave_wall(b, f)); dark = ("241f34", "3e3654", "645a80", "948ab0"); stones(o, dark, "0e0c18"); several(o, "spike", [stalagmite(dark, "0e0c18", s, w, h) for s, w, h in ((1, 13, 26), (4, 15, 21))], True); o.thing("spire", glowing(crystal(("1c1030", "4c2c78", "8c5cc4", "e8c8ff"), BIG_SPIKES, 32, 48), 0.62), 1); o.thing("crystal", glowing(crystal(("1c1030", "4c2c78", "8c5cc4", "e8c8ff"), [(5, 21, 6, 14, -2), (11, 22, 6, 11, 2), (8, 23, 6, 17, 0)]), 0.62)); teal = ("145060", "20889a", "4cc8c4", "c8fff0"); stem = ("4c5474", "7c88ac", "b4c4dc"); o.thing("lamp_big", glowing(stand(mushroom(teal, "e8fff8", stem, "0c1428", 30, 34), 2, 3, 60, 26), 0.42), 1); several(o, "lamp", [glowing(stand(mushroom(c, "f0ffff", stem, "0c1428", 13, 13), 1, 1, 50, 12), 0.42) for c in (teal, ("5c2c84", "9450c0", "d090ec", "ffe8ff"))]); lit(o, "torch", lantern(("2c2838", "4c4660", "746c8c", "a49cbc"), "f8a050", "0e0c18"), ["f8a050", "fffadc"]); o.thing("skeleton", recolour(stand(skeleton()), tone(0.4, 0.62, tint="4c4470", amount=0.2)), 1)
    several(o, "eyes", [glowing(on_canvas(art(e, {"a": "e84c4c", "b": "1c0c14"}), 1, 1, x, y)) for e, x, y in (("aa..aa\nab..ba", 5, 6), (".a..a.\naba.aba\n.a..a.", 4, 7), ("a...a\naa.aa", 6, 5))]); several(o, "bone", shifted(recolour(BONE, tone(0.4, 0.65)), [(2, 5)])); several(o, "chip", [sprinkled({"a": "5c5474", "b": "282438"}, s, 5) for s in (2, 6)])


@arena
def mine(o):
    crumb = PEBBLES("7c7c84", "6c6c76", "3c3a44"); stone = o.ground("stone", plain(("54525c", "5a5862", "605e68"), crumb, 30, 4)); steel = blots(("4c4c5a", "52525f", "585866"), 5, 6); px = steel.load(); net = cracks(SPAN, 4, 6); vein = noise(SPAN, 5, 3)
    for y in range(SPAN):
        for x in range(SPAN):
            if net[y][x] < 1.1: px[x, y] = rgb("9cb0c4" if vein[y][x] > 0.5 else "34323e") + (255,)
            elif net[y][x] < 1.9 and vein[y][x] > 0.58: px[x, y] = rgb("ccdce8") + (255,)
    o.ground("ore", steel); o.edge("ore", raised_rim(["34323e", "403e4a"], "8c94a4", "201e28", 5, 2, 1, 6, wet=False)); planks = o.ground("planks", plank_picture(("6c5440", "765c46", "624c3a"), "3c2c22", "947454")); o.edge("planks", Rim([(1, "241a14"), (1, "94785a"), (1, 0.85)], wave=0, radius=2)); bed = ("56525a", "5c5860", "625e66", "4e4a52"); o.ground("rails", empty(colour="5c5860")); o.edge("rails", Rim([(16, tracks(bed))], wave=0, radius=11)); plate = slabs(("5c6474", "626a7a", "566070"), "3a404c", "8c94a4", 32, 32, 5); [dots(plate, [(x + 3, y + 3), (x + 27, y + 3), (x + 3, y + 27), (x + 27, y + 27)], "a8b0bc") for x in (0, 32) for y in (0, 32)]; o.ground("plates", plate); o.edge("plates", Rim([(1, "22242e"), (1, "98a0b0"), (1, 0.88)], wave=0, radius=2)); water = ripples(blots(("3c5464", "425c6c", "486474"), 5, 7), "88a8b4", 16, 3, "344a58"); o.ground("water", water); o.edge("water", bank_rim(("64606a", "4c4852", "34323c"), "8c8894", seed=6, shadow=0.75))
    rock = ("3c3a44", "54525e", "706e7a", "94929c"); front = rock_front(rock, "24222c", 3, 32); d = ImageDraw.Draw(front)
    for x in (2, 34): d.rectangle((x, 0, x + 5, 31), fill=rgb("6c4c34") + (255,)); d.line((x + 1, 0, x + 1, 31), fill=rgb("a07c54") + (255,)); d.line((x + 6, 0, x + 6, 31), fill=rgb("24180f") + (255,))
    d.rectangle((0, 0, 63, 4), fill=rgb("7c583c") + (255,)); d.line((0, 0, 63, 0), fill=rgb("b48c60") + (255,)); d.line((0, 5, 63, 5), fill=rgb("24180f") + (255,)); o.wall("rockwall", scatter(blots(("403e48", "44424e"), 4, 5), crumb, 18, 5, 9), Rim([(1, "24222c"), (2, "7c7a88")], e=[(1, "24222c"), (2, "54525e")], wave=1, radius=5, seed=6), front); o.thing("cart", ore_cart(("4c5868", "7c8ca0", "b4c4d4", "f0f8ff")), 1); o.thing("cart_gold", ore_cart(), 1); o.thing("heap", heap(("3c4450", "647080", "98a8b8", "d0dce4"), "1e2028"), 1); o.thing("heap_stone", heap(("3c3a44", "5c5a66", "84828c", "aeacb4"), "201e28", 4), 1); lit(o, "gate", mine_gate(), ["f8d070"], 1, flags="#....#"); o.thing("anvil", anvil(), 1); o.thing("crate", crate()); lit(o, "lamp", lantern(("4c3828", "745640", "9c7c5c", "c4a47c"), "f8d070", "241812"), ["f8d070", "fffadc"]); stones(o, rock, "1e1c26")
    o.thing("gear", stand(wheel(30, 8, ("4c5264", "707a8e", "98a2b4", "ccd4e0"), "1e2230"), 2, 2, 60, 30, 1), 1); cold = ("2c3c54", "7494b4", "b4ccdc", "f8ffff"); o.thing("crystal", glowing(crystal(cold, [(5, 21, 6, 14, -2), (11, 22, 6, 11, 2), (8, 23, 6, 17, 0)]), 0.7)); o.thing("vein", glowing(crystal(cold, BIG_SPIKES, 32, 48), 0.72), 1); several(o, "barrel", [barrel(("5c2c20", "8c4c34", "b87050", "e0a888"), "28140f")], True); o.thing("hollow", hole(("6c6a78", "8c8a98"), ("100e16", "1e1c26"), "34323c"), solid=False); pick = art("..aaaa....\n.aabbaaa..\naa..cd.aaa\na...cd...a\n....cd....\n....cd....\n....cd....\n....cd....\n....cd....", {"a": "6c788c", "b": "b8c4d0", "c": "94684a", "d": "6c4830"}); several(o, "tool", [on_canvas(pick, 1, 1, 3, 4), on_canvas(pick.transpose(Image.ROTATE_90), 1, 1, 3, 4)]); several(o, "nugget", shifted(art(".ab\nabc\n.cc", {"a": "e8f4fc", "b": "a0b4c8", "c": "4c5868"}), [(4, 5), (9, 9)]))


@arena
def moonlit_lake(o):
    b = Blocks("General", "Hollowbrook"); base = ripples(blots(("385484", "3c5a8c", "426294"), 5, 7), "a0b8e8", 20, 3, "304a78"); lake = o.ground("lake", glowing(base, 0.68)); shine = ripples(blots(("5870a8", "6078b0", "6a82b8"), 4, 9), "e0e8ff", 30, 5, "4c649c"); shine = o.ground("shine", glowing(shine, 0.72)); o.edge("shine", Rim([(2, None), (3, mix(mean(shine), mean(lake), 0.6)), (2, mix(mean(shine), mean(lake), 0.3))], wave=2, seed=5, radius=14)); deep = o.ground("deep", recolour(b.moving(0x12B), tone(0.6, 0.5, tint="1c2c5c", amount=0.35))); o.edge("deep", Rim([(2, None), (3, mix(mean(lake), mean(deep), 0.4)), (2, mix(mean(lake), mean(deep), 0.75))], seed=5))
    pads = ripples(blots(("3a5888", "3e5e90"), 4, 9), "98b0e0", 10, 5); r = random.Random(12); f = lambda i: recolour(i, tone(0.8, 0.8, tint="4c5c9c", amount=0.22)); leaf = [f(LILY), f(LILY.transpose(Image.FLIP_LEFT_RIGHT)), LILY_FLOWER]; spots = [(leaf[r.choice((0, 0, 1, 1, 2))], x + r.randint(-2, 2), y + r.randint(-1, 2)) for x, y in ((2, 3), (24, 0), (44, 6), (12, 17), (33, 18), (52, 22), (0, 33), (20, 33), (42, 35), (8, 48), (29, 50), (50, 49))]
    for im in pads: [paste(im, l, x + i, y + j) for l, x, y in spots for i in (0, -SPAN, SPAN) for j in (0, -SPAN, SPAN)]
    o.ground("lilies", pads); o.edge("lilies", Rim([(3, None), (1, "304a78"), (1, None)], wave=2, seed=8)); glade = o.ground("glade", scatter(spread(recolour(meadow(b), tone(0.5, 0.7, tint="5c6ca8", amount=0.35))), [art("a", {"a": "c8d0f8"}), art(".a.\naba\n.a.", {"a": "a89cd8", "b": "f0f0ff"})], 14, 6, 9)); o.edge("glade", raised_rim(["34385c", "3e4268"], "a8b4dc", "1c2040", 4, 4)); path = o.ground("path", plain(("7880a8", "7e86ae", "848cb4"), PEBBLES("a4acd0", "949cc4", "5c648c"), 24, 5)); o.edge("path", raised_rim(["4c5480", "545c88"], "b8c0e0", "242a4c", 5, 3))
    silver = ("44547c", "6478a4", "8ca4cc", "c4d8f0"); o.thing("willow", willow(silver, ("34304c", "544e70", "7c749c"), "1c2040"), 1, flags=".##."); o.thing("lotus", glowing(lotus(("7c4c9c", "b080cc", "dcb4ec", "fcecff"), ("2c4c6c", "447494", "64a0b4", "9cd0d8"), "2c1c44"), 0.8), 1, flags=".##."); lit(o, "fountain", [star_fountain(p) for p in range(PHASES)], ["e8c050", "fff4b0"], 3, flags=".###. ##### .###."); lit(o, "bells", bell_flower(), ["e8f0ff", "fff8d0"]); lit(o, "lantern", lantern(("4c5480", "7480ac", "a4b0d4", "dce4f8"), "f0f4ff", "1c2040"), ["f0f4ff", "fffadc"]); o.thing("ring", fairy_ring(), 3, solid=False); lit(o, "moon", obelisk(2, ("3c447c", "5c68a4", "8c98cc", "ccd4f4"), "1c2040", "fff8d0"), ["fff8d0"]); stones(o, ("44507c", "6474a0", "90a0c8", "c8d4f0"), "1c2444", "9cb4e4"); o.thing("bush", f(b.grid([[0x05]], "top"))); o.thing("boat", f(rowing_boat(b))); o.thing("cherry", recolour(blossom(wide_tree(Blocks("General", "FuchsiaCity")), ("4c3c7c", "7c68b0", "a898d8", "d0c4f0", "f4f0ff")), tone(1, 0.92)), 2, flags="### .#.")
    several(o, "flower", [bloom(b, "4c4c9c", "8c90dc", "f0f4ff"), bloom(b, "7c4c9c", "c090dc", "fcf0ff")]); several(o, "tuft", tufts("3c4c7c", "8c9cd0")); several(o, "sparkle", [[glowing(on_canvas(art((".a.\naba\n.a." if (p + i * 3) % 8 < 4 else "...\n.a.\n..."), {"a": "b0c0f0", "b": "ffffff"}), 1, 1, x, y)) for p in range(PHASES)] for i, (x, y) in enumerate(((3, 4), (9, 9)))])
