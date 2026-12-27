#!/usr/bin/env python3
"""Draws the camp at the lake and the eggs into assets/menu/camp/, pixel by pixel and always the same way.

    python tools/draw_camp.py                 everything
    python tools/draw_camp.py --only egg      one part: see PARTS at the end of this file

Drawn for this game. The ground and the conifers are put together from map tiles of the sources, everything else
(eggs, nest, fire, tent, plants, moon) is made of shapes in this file. Colours are those of the day, the night is done by
the light in the game. Files that end with _n hold the direction each pixel faces, so that a lamp lights up the side of
a tree that looks at it.
"""
import argparse, heapq, math, os, random, re, sys
sys.dont_write_bytecode = True
from PIL import Image

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))).replace("\\", "/")
OUT = HERE + "/assets/menu/camp/"
CLEAR = (0, 0, 0, 0)
FLAT = (128, 128, 255, 255)
PLACES = [260, 780]                             # along the shore: the rest, the nest
LAND = (1040, 176)
SHORE = 160                                     # row of the picture at which the water begins to mirror
BAYER = (0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5)
FAR = 512                                       # the strips in the distance repeat after so many pixels
MOON = (0.62, -0.68)                            # where the light of the drawings comes from


# --- small tools -----------------------------------------------------------------------------------------------------------

def rgb(text):
    return tuple(int(text[i:i + 2], 16) for i in (0, 2, 4)) + (255,)


def ramp(text):
    return [rgb(c) for c in text.split()]


def bayer(x, y):
    """Threshold between 0 and 1 for ordered dithering."""
    return (BAYER[(y & 3) * 4 + (x & 3)] + 0.5) / 16.0


def tone(colours, value, x, y, soft=0.7):
    """Colour for a value from 0 (first) to 1 (last), with a small dithered zone between two colours."""
    v = max(0.0, min(0.999, value)) * len(colours)
    i = int(v)
    if v - i > 1.0 - soft * 0.5 + soft * 0.5 * bayer(x, y) and i + 1 < len(colours):
        i += 1
    return colours[i]


def noise(seed, wrap=0):
    """Smooth noise between 0 and 1. With `wrap` it repeats after so many units in x."""
    r = random.Random(seed)
    table = [r.random() for _ in range(4096)]

    def value(x, y=0.0):
        ix, iy = math.floor(x), math.floor(y)
        fx, fy = x - ix, y - iy
        fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)

        def at(a, b):
            if wrap:
                a %= wrap
            return table[(a * 57 + b * 1193) & 4095]
        top = at(ix, iy) + (at(ix + 1, iy) - at(ix, iy)) * fx
        low = at(ix, iy + 1) + (at(ix + 1, iy + 1) - at(ix, iy + 1)) * fx
        return top + (low - top) * fy
    return value


def mixed(a, b, share):
    return tuple(round(a[i] + (b[i] - a[i]) * share) for i in range(3)) + (a[3],)


def new(w, h, fill=CLEAR):
    return Image.new("RGBA", (w, h), fill)


def dot(im, x, y, colour):
    if 0 <= x < im.width and 0 <= y < im.height:
        im.putpixel((x, y), colour)


def facing(nx, ny):
    """A direction as a colour, x to the right and y down as in the picture. Godot wants y up."""
    length = math.sqrt(nx * nx + ny * ny)
    if length > 0.98:
        nx, ny = nx / length * 0.98, ny / length * 0.98
    nz = math.sqrt(max(0.0, 1.0 - nx * nx - ny * ny))
    return (round(127.5 + 127.5 * nx), round(127.5 - 127.5 * ny), round(127.5 + 127.5 * nz), 255)


def outline(im, colour, corners=False):
    """A line of one pixel around everything that is drawn."""
    out, px = im.copy(), im.load()
    steps = [(1, 0), (-1, 0), (0, 1), (0, -1)] + ([(1, 1), (1, -1), (-1, 1), (-1, -1)] if corners else [])
    for y in range(im.height):
        for x in range(im.width):
            if px[x, y][3] == 0 and any(0 <= x + a < im.width and 0 <= y + b < im.height and px[x + a, y + b][3] for a, b in steps):
                out.putpixel((x, y), colour)
    return out


def save(im, name):
    os.makedirs(OUT, exist_ok=True)
    im.save(OUT + name + ".png")
    print(f"{name}.png {im.width} x {im.height}")


def paste(im, picture, at):
    """Like alpha_composite, but parts outside are cut off."""
    x, y = at
    left, top = max(0, -x), max(0, -y)
    right, low = min(picture.width, im.width - x), min(picture.height, im.height - y)
    if right > left and low > top:
        im.alpha_composite(picture, (x + left, y + top), (left, top, right, low))


STONE = ramp("3d3b52 5a5870 7b7990 9f9bab c3bdc2 e4dcd2 f8f2e2")
BARK = ramp("2e2436 473448 654a54 8a6a62 b08f76")
TWIG = ramp("3b2a30 5d4238 86644a b08d62 d6b985")
WOOD = ramp("3a2a33 5c4240 82604c ab8662 d4b488")


# --- land ------------------------------------------------------------------------------------------------------------------

class Tiles:
    """The few map tiles of the ground, 16 x 16 pixels each, straight from the sources, see places.py."""

    BLOCKS = {"grass": [0x4, 0x9, 0xE, 0xF], "conifer": [0x1C, 0x1D, 0x1E, 0x1F, 0x14, 0x15, 0x16, 0x17, 0x24, 0x25, 0x26, 0x27], "conifer_tips": [0xB, 0xC]}
    ONE_LAYER = {0x4: "low", 0xE: "low", 0xF: "low", 0x14: "low", 0x15: "low", 0xB: "top", 0xC: "top"}

    def __init__(self):
        import places, tile_forge
        tile_forge.open_source(places.SOURCE)
        self.blocks = tile_forge.Blocks("General", "ViridianCity")

    def one(self, title, i):
        block = self.BLOCKS[title][i]
        return self.blocks.one(block, self.ONE_LAYER.get(block, "all"))

    def conifer(self):
        tree = new(32, 48)
        for i in range(2):
            tree.alpha_composite(self.one("conifer", 2 + i), (i * 16, 16))
            tree.alpha_composite(self.one("conifer", 10 + i), (i * 16, 32))
            tree.alpha_composite(self.one("conifer_tips", i), (i * 16, 0))
        lawn = {c for i in range(4) for c in self.one("grass", i).get_flattened_data()}
        tree.putdata([CLEAR if c in lawn else c for c in tree.get_flattened_data()])
        return tree


def shore_at(x, wave):
    """Row at which the meadow ends."""
    return SHORE - 3 + round(4 * (wave(x / 46.0) - 0.5) + 1.6 * (wave(x / 11.0 + 90) - 0.5))


def path_at(x):
    """Row of the middle of the path that joins all places."""
    return 118 + round(6 * math.sin(x / 87.0) + 3 * math.sin(x / 31.0 + 1.0))


def land():
    """Meadow, path, forest edge and shore in one picture, and the direction of every pixel in a second one."""
    r, wave, patch, crumb = random.Random(7), noise(1), noise(2), noise(3)
    tiles = Tiles()
    w, h = LAND
    im, faces = new(w, h), new(w, h, FLAT)
    grass = [tiles.one("grass", i).load() for i in range(4)]
    meadow = {c for g in range(4) for c in tiles.one("grass", g).get_flattened_data()}
    deep = {c: mixed(c, rgb("2f9a86"), 0.28) for c in meadow}
    bright = {c: mixed(c, rgb("c8f4d0"), 0.3) for c in meadow}
    sand, sand_dark, sand_edge = rgb("dccb96"), rgb("c9b27c"), rgb("a08a62")
    earth = ramp("d0aa84 b08870 906c68 745c6c")
    px = im.load()
    for x in range(w):
        end, middle = shore_at(x, wave), path_at(x)
        half = 9 + round(3 * wave(x / 23.0 + 300))
        first = 58 + round(5 * wave(x / 19.0 + 50) + 3 * wave(x / 5.0 + 70))
        for y in range(first, h):
            if y > SHORE + 1:
                continue
            if y >= end:                                                  # the bank: a small step down to the water
                step = y - end
                px[x, y] = earth[min(3, step // 2 + (1 if bayer(x, y) > 0.7 else 0))]
                faces.putpixel((x, y), facing(0.0, 0.35))
                continue
            c = grass[(y // 16 & 1) * 2 + (x // 16 & 1)][x & 15, y & 15]
            shade = patch(x / 38.0, y / 13.0)
            if shade < 0.36 - 0.1 * bayer(x, y):
                c = deep[c]
            elif shade > 0.66 + 0.1 * bayer(x, y):
                c = bright[c]
            if y >= end - 2:
                c = bright[rgb("73cda4")] if y == end - 1 else rgb("41b48b") if (x * 7 + y) % 5 < 2 else c
            away = abs(y - middle)
            if away <= half:
                if away == half or away == half - 1 and crumb(x / 3.0, y / 3.0) > 0.6:
                    c = sand_edge if (x * 3 + y) % 7 else c
                else:
                    c = sand_dark if crumb(x / 5.0, y / 3.0) > 0.72 or away > half - 3 and bayer(x, y) > 0.5 else sand
            px[x, y] = c
            if y <= first + 1 and (y == first or bayer(x, y) > 0.5):
                px[x, y] = bright[rgb("73cda4")]
    # conifers in groups left and right of every place, none in front of the view
    tree = tiles.conifer()
    slopes = new(32, 48, CLEAR)
    for y in range(48):
        for x in range(32):
            if tree.getpixel((x, y))[3]:
                slopes.putpixel((x, y), facing((x - 15.5) / 17.0, (y - 22) / 34.0))
    for base, gap in ((66, 21), (74, 27), (84, 33)):
        x = -20
        while x < w:
            away = min(abs(x + 16 - place) for place in PLACES)
            if r.random() < (away - {66: 128, 74: 158, 84: 186}[base]) / 50.0:
                at = (x, base - 47 + r.randrange(-3, 4))
                paste(im, tree, at)
                paste(faces, slopes, at)
            x += gap + r.randrange(0, 9)
    save(im, "land")
    save(faces, "land_n")


# --- far away --------------------------------------------------------------------------------------------------------------
# These strips are already painted for the night: no lamp reaches them.

def silhouette(im, x0, top, height, half, body, edge):
    """A conifer as a flat shape with a lighter right side, where the moon is. Wraps around."""
    tier = max(4, height // 6)
    for i in range(height):
        reach = half * (i / height) ** 0.8 * (0.62 + 0.38 * (i % tier) / tier)
        n = max(0, round(reach))
        for d in range(-n, n + 1):
            y = top + i
            if y < im.height:
                im.putpixel(((x0 + d) % im.width, y), edge if d >= n - 1 and n > 1 and i % tier > tier // 3 else body)
    for y in range(top + height, im.height):
        im.putpixel((x0 % im.width, y), body)


def far():
    r = random.Random(21)
    ridge, detail = noise(31, 8), noise(32, 32)
    hills = new(FAR, 72)
    for x in range(FAR):
        back = 14 + round(26 * ridge(x / 64.0) + 7 * detail(x / 16.0))
        front = 34 + round(20 * ridge(x / 64.0 + 3.5, 5) + 5 * detail(x / 16.0, 9))
        for y in range(back, 72):
            hills.putpixel((x, y), rgb("5a5596") if y == back else rgb("474a89") if y - back < 5 + 5 * bayer(x, y) else rgb("3b3f7b"))
        for y in range(front, 72):
            hills.putpixel((x, y), rgb("454987") if y == front else rgb("333973") if y - front < 4 + 6 * bayer(x, y) else rgb("2b3167"))
    save(hills, "hills")
    for name, count, tall, body, edge, rows in (("woods_far", 96, (17, 30), "212a5c", "2f3b74", 54), ("woods_near", 58, (30, 48), "151d44", "20294f", 62)):
        im = new(FAR, rows)
        for i in range(count):
            height = r.randrange(*tall)
            silhouette(im, i * FAR // count + r.randrange(-3, 4), rows - 8 - height, height, height * 0.34, rgb(body), rgb(edge))
        for y in range(rows - 12, rows):
            for x in range(FAR):
                im.putpixel((x, y), rgb(body))
        save(im, name)
    cloud, wisp = noise(41, 16), noise(42, 64)
    mist = new(FAR, 40)
    for y in range(40):
        belly = math.sin(math.pi * (y + 0.5) / 40.0)
        for x in range(FAR):
            v = belly * (0.62 * cloud(x / 32.0, y / 14.0) + 0.38 * wisp(x / 8.0, y / 4.0)) * 1.5 - 0.42
            level = int(max(0.0, min(3.99, v * 5.0 + bayer(x, y) - 0.5)))
            if level:
                mist.putpixel((x, y), (255, 255, 255, (0, 34, 68, 102)[level]))
    save(mist, "mist")


# --- the camp --------------------------------------------------------------------------------------------------------------

def lit(nx, ny):
    """How much a surface with this direction gets of the moon, 0 to 1."""
    nz = math.sqrt(max(0.0, 1.0 - min(1.0, nx * nx + ny * ny)))
    return max(0.0, min(1.0, 0.36 + 0.5 * (nx * MOON[0] + ny * MOON[1]) + 0.22 * nz))


def stone(im, faces, x, y, u, v, luck, grain):
    """One pixel of a rounded stone; u and v run from -1 to 1 across it."""
    nx, ny = u * abs(u) * 0.9, v * abs(v) * 0.9
    value = lit(nx, ny) + 0.16 * (luck - 0.5) + 0.14 * (grain - 0.5)
    im.putpixel((x, y), tone(STONE, value, x, y))
    faces.putpixel((x, y), facing(nx, ny))


def beam(im, faces, x0, y0, x1, y1, half, colours, bright=0.0):
    """A round pole between two points."""
    length = math.hypot(x1 - x0, y1 - y0)
    ax, ay = (x1 - x0) / length, (y1 - y0) / length
    for y in range(int(min(y0, y1) - half - 1), int(max(y0, y1) + half + 2)):
        for x in range(int(min(x0, x1) - half - 1), int(max(x0, x1) + half + 2)):
            px, py = x + 0.5 - x0, y + 0.5 - y0
            along, side = px * ax + py * ay, -px * ay + py * ax
            if -0.5 <= along <= length + 0.5 and abs(side) <= half and 0 <= x < im.width and 0 <= y < im.height:
                nx, ny = -ay * side / half * 0.9, ax * side / half * 0.9
                im.putpixel((x, y), tone(colours, lit(nx, ny) + bright, x, y))
                faces.putpixel((x, y), facing(nx, ny))


def nest():
    """Twigs in two layers, the egg stands between them. nest_large_* is the one that the camera stands close to."""
    for title, k, fat in (("nest", 1.0, 1), ("nest_large", 1.7, 2)):
        r = random.Random(8)
        w, h = round(104 * k), round(40 * k)
        for layer, count in (("back", round(90 * k)), ("front", round(330 * k * 0.9))):
            im, faces = new(w, h), new(w, h, CLEAR)
            for i in range(count):
                t = i / count
                turn = r.uniform(math.pi, math.tau) if layer == "back" else r.uniform(0.0, math.pi)
                deep = r.uniform(0.72, 1.0)
                x = w / 2 + math.cos(turn) * 44 * k * deep
                y = 16 * k + math.sin(turn) * 11 * k * deep + (r.uniform(-3, 11) * k if layer == "front" else 0)
                slant = r.uniform(-0.6, 0.6) * (3.0 if i % 9 == 0 else 1.0)  # some stick out
                length = round(r.randrange(9, 19) * k)
                way = (-math.sin(turn), math.cos(turn) * 0.24 + slant * 0.3)
                shade = 0.42 + 0.35 * t + 0.16 * math.cos(turn) * -1 + r.uniform(-0.22, 0.2)
                for step in range(length):
                    a, b = round(x + way[0] * (step - length / 2)), round(y + way[1] * (step - length / 2))
                    for d in range(fat + 1):                              # the last row is its shadow
                        if 0 <= a < w and 0 <= b + d < h - 1 and (d < fat or im.getpixel((a, b + d))[3] == 0 or fat > 1 and step % 2):
                            im.putpixel((a, b + d), TWIG[0 if d == fat else max(0, min(4, int(shade * 5) - d))])
                            faces.putpixel((a, b + d), facing(math.cos(turn) * 0.6, 0.6 if d == fat else 0.35 if layer == "front" else -0.3))
            save(outline(im, rgb("241a26")), f"{title}_{layer}")
            save(faces, f"{title}_{layer}_n")


def fire():
    """Stones in a ring and crossed logs. The flames are a shader."""
    r, grain = random.Random(3), noise(81)
    w, h = 56, 30
    im, faces = new(w, h), new(w, h, CLEAR)
    def boulder(cx, cy, rx, ry, n):
        for y in range(int(cy - ry), int(cy + ry) + 1):
            for x in range(int(cx - rx), int(cx + rx) + 1):
                u, v = (x + 0.5 - cx) / rx, (y + 0.5 - cy) / ry
                if u * u + v * v < 1 and 0 <= x < w and 0 <= y < h:
                    stone(im, faces, x, y, u, v, n, grain(x / 2.0, y / 2.0))
    ring = [(28 + 23 * math.cos(math.tau * i / 11), 17 + 8.5 * math.sin(math.tau * i / 11)) for i in range(11)]
    for cx, cy in sorted((q for q in ring if q[1] < 17), key=lambda q: q[1]):
        boulder(cx, cy, 4.6, 3.6, r.random())
    for x0, y0, x1, y1 in ((13, 21, 40, 11), (43, 21, 16, 11), (18, 23, 39, 19)):
        for step in range(60):
            t = step / 59
            for d in range(-2, 3):
                x, y = round(x0 + (x1 - x0) * t), round(y0 + (y1 - y0) * t) + d
                im.putpixel((x, y), rgb("e8c088") if step < 3 else BARK[max(0, min(4, 2 - d + (1 if grain(x / 3.0, y) > 0.6 else 0)))])
                faces.putpixel((x, y), facing(0.0, d / 3.0))
    for cx, cy in sorted((q for q in ring if q[1] >= 17), key=lambda q: q[1]):
        boulder(cx, cy, 5.0, 4.0, r.random())
    save(outline(im, rgb("241c2c")), "fire")
    save(faces, "fire_n")


def tent():
    """A tent with a lantern in it: tent_glow.png is what shines through the cloth."""
    w, h = 96, 66
    im, faces, glow = new(w, h), new(w, h, CLEAR), new(w, h)
    grain = noise(95)
    cloth, stripe = ramp("54486c 7a6c92 a89cb4 d8ccd2 f6ece2"), ramp("3c4a7c 5468a0 7a92c0 a8bcd8 d6e2ec")
    for y in range(4, 62):
        t = (y - 4) / 57
        half = 40 * t ** 0.92 + 2
        sag = 1.5 * math.sin(t * math.pi)
        for x in range(round(48 - half + sag), round(48 + half - sag) + 1):
            u = (x + 0.5 - 48) / half
            fold = math.sin(u * 9.0 + 0.6) * 0.12
            colours = stripe if int((u + 1.0) * 4.5) % 2 else cloth
            opening = abs(x - 48) < 11 * ((y - 22) / 40) ** 1.1 if y > 22 else False
            if opening:
                im.putpixel((x, y), rgb("382c48"))
                faces.putpixel((x, y), FLAT)
                near = 1.0 - math.hypot(x - 48, (y - 50) * 0.7) / 26.0
                glow.putpixel((x, y), tone(ramp("b45a34 f0984a ffcf78 fff4c4"), near, x, y))
                continue
            im.putpixel((x, y), tone(colours, 0.62 + 0.3 * u + fold + 0.1 * (grain(x / 3.0, y / 3.0) - 0.5), x, y))
            faces.putpixel((x, y), facing(u * 0.7, -0.35))
            shine = 1.0 - math.hypot(x - 48, (y - 46)) / 34.0
            if shine > 0:
                level = int(min(3.0, shine * 4.0 + bayer(x, y) - 0.3))
                if level > 0:
                    glow.putpixel((x, y), rgb("ffb45e")[:3] + ((0, 70, 115, 160)[level],))
    beam(im, faces, 48, 0, 48, 8, 1.4, WOOD, 0.1)
    for side in (-1, 1):                                                  # ropes and pegs
        for i in range(12):
            dot(im, round(48 + side * (36 + i * 0.9)), 46 + i + i // 3, rgb("c8b898"))
        beam(im, faces, 48 + side * 46, 58, 48 + side * 45, 64, 1.3, WOOD)
    save(outline(im, rgb("241c2c")), "tent")
    save(faces, "tent_n")
    save(glow, "tent_glow")


def lantern():
    """A lantern on a bent pole, and the same one alone to hang somewhere. The light is painted in, it is always lit."""
    w, h = 26, 58
    im, faces, light = new(w, h), new(w, h, CLEAR), new(w, h)
    beam(im, faces, 7, 57, 7, 9, 1.5, WOOD, 0.05)
    beam(im, faces, 7, 9, 11, 4, 1.4, WOOD, 0.1)
    beam(im, faces, 11, 4, 19, 5, 1.3, WOOD, 0.1)
    iron = ramp("2a2438 453c58 6c6484 9c96b0")
    for y in range(8, 24):
        half = {8: 1, 9: 3, 10: 5, 22: 5, 23: 4}.get(y, 5)
        for x in range(19 - half, 19 + half + 1):
            glass = 11 <= y <= 21 and abs(x - 19) <= 4 and x != 19 - 4 and x != 19 + 4
            if glass:
                im.putpixel((x, y), rgb("ffd27a"))
                light.putpixel((x, y), tone(ramp("ff9c48 ffc65e ffe898 fffbe0"), 1.05 - math.hypot(x - 19, (y - 17) * 0.8) / 6.0, x, y))
            else:
                im.putpixel((x, y), iron[2 if x > 19 or y < 11 else 1])
            faces.putpixel((x, y), FLAT)
    for y in (5, 6, 7):
        im.putpixel((19, y), iron[1])
    im = outline(im, rgb("241c2c"))
    save(im, "lantern")
    save(faces, "lantern_n")
    save(light, "lantern_light")


def plants():
    r = random.Random(33)
    dark = rgb("1a2036")
    green = ramp("245048 34785c 58a070 90cc88 cceea8")
    for k in range(3):                                                    # reeds at the shore
        im = new(28, 40)
        for i in range(9 + k * 2):
            x0, tall, lean = r.uniform(5, 23), r.uniform(16, 36), r.uniform(-4, 4)
            shade = r.randrange(0, 4)
            for step in range(int(tall)):
                t = step / tall
                x, y = round(x0 + lean * t * t), 39 - step
                dot(im, x, y, green[shade])
                if t < 0.55:
                    dot(im, x + 1, y, green[max(0, shade - 1)])
            if i % 3 == 0:
                for step in range(7):
                    y = 39 - int(tall) - step + 3
                    for d in (0, 1):
                        dot(im, round(x0 + lean) + d, y, rgb("a87850" if d else "6e4a3c"))
        save(outline(im, dark), f"reeds_{k}")
    for k, (petal, core) in enumerate((("78b4ff", "e8f8ff"), ("c890ff", "ffeaff"), ("70e8d0", "f0fffa"))):   # flowers that glow
        im, light = new(13, 18), new(13, 18)
        for step in range(11):
            dot(im, 6 + round(math.sin(step * 0.4)), 17 - step, green[1])
        for x, y in ((3, 15), (4, 14), (9, 13), (8, 14), (2, 14), (10, 12)):
            dot(im, x, y, green[2])
        for y in range(1, 9):
            half = (1, 2, 3, 3, 4, 4, 3, 2)[y - 1]
            for x in range(6 - half, 6 + half + 1):
                if y < 7 or (x + y) % 2 == 0:
                    im.putpixel((x, y), rgb(petal))
                    light.putpixel((x, y), rgb(core) if abs(x - 6) <= half - 2 and y > 2 else rgb(petal))
        save(outline(im, dark), f"flower_{k}")
        save(light, f"flower_{k}_light")
    im, light = new(20, 14), new(20, 14)                                  # mushrooms that glow
    for cx, cy, half, stem in ((6, 7, 4, 6), (14, 9, 3, 4), (10, 11, 2, 2)):
        for y in range(cy, min(14, cy + stem)):
            dot(im, cx, y, rgb("d8d4e8"))
            dot(im, cx - 1, y, rgb("a8a4c8"))
        for y in range(cy - half, cy):
            reach = round(half * math.sqrt(1 - ((cy - 0.5 - y) / (half + 0.5)) ** 2))
            for x in range(cx - reach, cx + reach + 1):
                c = "9cf4e4" if (x * 3 + y * 5) % 7 else "f4fffc"
                dot(im, x, y, rgb(c))
                dot(light, x, y, rgb(c))
    save(outline(im, dark), "mushrooms")
    save(light, "mushrooms_light")
    im = new(26, 18)                                                      # a fern
    for k in range(7):
        a = math.pi * (0.12 + 0.76 * k / 6)
        for step in range(13):
            t = step / 12
            x, y = 13 + math.cos(a) * 12 * t, 17 - math.sin(a) * 13 * t + 5 * t * t
            dot(im, round(x), round(y), green[2 if k % 2 else 3])
            if step % 2 and 1 < step:
                dot(im, round(x), round(y) + 1, green[1])
                dot(im, round(x + (1 if a < math.pi / 2 else -1)), round(y) - 1, green[3])
    save(outline(im, dark), "fern")
    grain = noise(111)
    for k, (rx, ry) in enumerate(((7, 5), (11, 8), (16, 11))):            # boulders
        im, none = new(rx * 2 + 4, ry * 2 + 4), new(rx * 2 + 4, ry * 2 + 4)
        for y in range(im.height):
            for x in range(im.width):
                u, v = (x + 0.5 - rx - 2) / rx, (y + 0.5 - ry - 2) / ry
                if u * u + v * v + 0.18 * math.sin(u * 5 + k) < 1:
                    stone(im, none, x, y, max(-1, min(1, u)), max(-1, min(1, v)), 0.4, grain(x / 2.5 + k * 20, y / 2.5))
        save(outline(im, rgb("241c2c")), f"boulder_{k}")
    im = new(30, 9)                                                       # leaves on the water
    for cx, cy, rx in ((9, 4, 8), (23, 6, 5)):
        for y in range(9):
            for x in range(30):
                u, v = (x - cx) / rx, (y - cy) / (rx * 0.42)
                if u * u + v * v < 1 and not (abs(v) < 0.3 and u > 0.1):
                    dot(im, x, y, green[2 if u * u + v * v < 0.6 else 1])
    for x, y, c in ((7, 3, "ffd8f0"), (8, 2, "fff4fc"), (9, 3, "ffd8f0"), (8, 3, "ffe890"), (8, 4, "f0a8d0")):
        dot(im, x, y, rgb(c))
    save(outline(im, rgb("101a34")), "lily")
    # close to the camera: halves of dark islands that are shown twice as large, highest at their left end
    body, edge, vein = rgb("0b1230"), rgb("24366a"), rgb("141d44")
    for k in range(3):
        im = new(66, 60)
        for i in range(46):                                               # broad blades, the ones at the back first
            t = i / 46
            x0 = r.uniform(-6, 46) * (0.55 + 0.45 * t)
            tall = (54 - 0.8 * x0) * r.uniform(0.62, 1.0) * (1.0 - 0.32 * t)
            lean = r.uniform(3, 16) * (1 if r.random() < 0.72 else -0.6)
            wide = r.uniform(1.3, 2.5)
            for step in range(int(tall)):
                q = step / tall
                half = wide * math.sin(math.pi * (0.24 + 0.76 * q)) + 0.2
                x, y = x0 + lean * q ** 1.9, 59 - step + 5 * q ** 3
                for d in range(-3, 4):
                    if abs(d) <= half:
                        dot(im, round(x + d), round(y), edge if d > half - 1.0 and q > 0.25 else vein if d == 0 and t > 0.5 else body)
        for x in range(66):
            for y in range(53 + round(x * x * 0.0018 + 1.5 * math.sin(x * 0.33 + k)), 60):
                im.putpixel((x, y), body)
        save(im, f"near_{k}")


# --- the eggs --------------------------------------------------------------------------------------------------------

EGG, SMALL_EGG = (112, 138), (46, 56)
SKY = (-0.6, -0.66)                             # the light on everything large comes from the upper left, as in the menus
TYPES = ("normal", "fire", "water", "electric", "grass", "ice", "fighting", "poison", "ground", "flying", "psychic", "bug", "rock", "ghost", "dragon", "dark", "steel", "fairy")  # in the order of PokeType.Kind
LINES = {"normal": "level", "fire": "peaks", "water": "wave", "grass": "wave", "electric": "peaks", "ice": "level", "fighting": "peaks", "poison": "wave", "ground": "level",
         "flying": "bows", "psychic": "bows", "bug": "level", "rock": "peaks", "ghost": "wave", "dragon": "bows", "dark": "wave", "steel": "level", "fairy": "bows"}


def lights():
    """The six steps of every type, from the look of the menus."""
    text = open(HERE + "/src/menu/look/ramp.gd", encoding="utf-8").read()
    return {title.lower(): [rgb(c) for c in re.findall(r'Color\("(\w{6})"\)', row)] for title, row in re.findall(r'Kind\.(\w+): \[(.*)\]', text)}


def shell_at(x, y, w, h):
    """Place on the shell from -1 to 1, or None beside it."""
    middle = h * 0.566
    v = (y + 0.5 - middle) / (middle - 1.2 if y + 0.5 < middle else h - 1.2 - middle)
    if abs(v) >= 1:
        return None
    half = (w / 2 - 1.2) * math.sqrt(1 - v * v) * (1 - 0.13 * v * v if v < 0 else 1.0)
    u = (x + 0.5 - w / 2) / half
    return (u, v) if abs(u) < 1 else None


def sign(kind, x, y):
    """Whether a point from -1 to 1 lies in the sign of a type. Signs of this game, not of another one."""
    away, turn = math.hypot(x, y), math.atan2(y, x)
    if kind == "normal":
        return 0.52 < away < 0.86 or away < 0.24
    if kind == "fire":
        bend = x - 0.22 * math.sin(2.6 * (y + 1.0))
        flame = abs(bend) < 0.66 * math.sqrt(max(0.0, 1 - ((y - 0.28) / 0.66) ** 2)) if y > 0.1 else abs(bend) < 0.64 * max(0.0, (y + 0.95) / 1.05) ** 1.25
        return flame and not (y > 0.2 and math.hypot(x * 1.5, y - 0.56) < 0.27)
    if kind == "water":
        return math.hypot(x, y - 0.3) < 0.62 if y > 0.1 else abs(x) < 0.6 * max(0.0, (y + 0.95) / 1.05) ** 1.1
    if kind == "grass":
        a, b = x * 0.77 - y * 0.64, x * 0.64 + y * 0.77
        return abs(b) < 0.56 * max(0.0, 1 - a * a) ** 0.8 and abs(b) > 0.09
    if kind == "electric":
        return any(min(p, q) <= y <= max(p, q) and abs(x - m - (y - p) * s) < 0.27 * f for p, q, m, s, f in ((-1.0, 0.12, 0.38, -0.5, 1.0), (-0.12, 1.0, 0.24, -0.55, 0.9))) or abs(y) < 0.13 and abs(x) < 0.52
    if kind == "ice":
        return away < 0.95 and any(abs(x * math.sin(k * math.pi / 3 + math.pi / 6) - y * math.cos(k * math.pi / 3 + math.pi / 6)) < 0.13 for k in range(3)) or 0.36 < away < 0.54
    if kind == "fighting":
        return abs(x) < 0.85 and any(abs(y + 0.75 * (0.85 - abs(x)) - c) < 0.17 for c in (-0.12, 0.42, 0.96)) and y < 0.95
    if kind == "poison":
        return 0.3 < math.hypot(x + 0.28, y - 0.3) < 0.6 or 0.12 < math.hypot(x - 0.5, y + 0.3) < 0.38 or math.hypot(x + 0.25, y + 0.68) < 0.2
    if kind == "ground":
        level = math.floor((y + 0.9) / 0.36)
        return 0 <= level < 5 and abs(x) < 0.2 + 0.19 * level and (y + 0.9) % 0.36 < 0.25
    if kind == "flying":
        return any(abs(y - c - 0.55 * abs(abs(x) - 0.45) ** 1.3 * 2.2 + 0.2) < 0.13 and abs(x) < 0.98 for c in (-0.25, 0.35))
    if kind == "psychic":
        return 0.2 < math.hypot(x * 0.62, y) / max(0.05, 1 - 0.35 * x * x) < 0.62 and abs(abs(y) - 0.62 * (1 - x * x)) < 0.2 or away < 0.27
    if kind == "bug":
        hexagon = max(abs(x), abs(x) * 0.5 + abs(y) * 0.866)
        return 0.56 < hexagon < 0.84 or hexagon < 0.28
    if kind == "rock":
        return abs(x) / 0.72 + abs(y) / 0.95 < 1 and abs(x + 0.25 * y) > 0.08 and abs(y - 0.2 * x + 0.12) > 0.08
    if kind == "ghost":
        swirl = (turn + math.pi) / math.tau
        return abs(away - 0.2 - 0.62 * swirl) < 0.13 or away < 0.16
    if kind == "dragon":
        return any(abs(x - c - 0.22 * y) < 0.17 * (1 - y * y) ** 0.7 for c in (-0.58, 0.0, 0.58)) and abs(y) < 1
    if kind == "dark":
        return away < 0.88 and math.hypot(x - 0.36, y + 0.2) > 0.68
    if kind == "steel":
        return 0.3 < away < 0.66 or 0.6 < away < 0.94 and abs((turn / math.tau * 6) % 1 - 0.5) < 0.24
    return abs(x) ** 0.62 + abs(y) ** 0.62 < 0.98                                              # fairy: a star


def is_marked(kind, u, v, w, h):
    """Signs on a band around the egg, a line above and below it, and dots towards both ends."""
    a = math.asin(max(-1.0, min(1.0, u)))
    row = v - 0.09 * math.cos(a)                                          # seen a little from above: level lines sink in the middle
    size = 0.128 * w
    wave = {"level": 0.0, "wave": 0.035 * math.sin(a * 9), "peaks": 0.07 * abs((a * 9 / math.tau) % 1 * 2 - 1) - 0.035, "bows": 0.06 * abs(math.sin(a * 4.5)) - 0.03}[LINES[kind]]
    tall = h * 0.5
    thin = max(0.5, w / 112)
    for edge in (-0.36, 0.33):
        off = (row - edge - wave) * tall
        if abs(off) < 1.25 * thin or abs(off - (-4.6 if edge < 0 else 4.6) * w / 112) < 0.55 * thin and w > 60:
            return True
    for k in (-2, -1, 0, 1, 2):
        x, y = (a - k * 0.92) * w * 0.47 / size, (row + 0.015) * tall / size
        if abs(x) < 1 and abs(y) < 1 and sign(kind, x, y):
            return True
    for level, dots, reach in ((-0.72, 3, 2.7), (0.62, 5, 2.5)):
        for k in range(dots):
            at = (k - (dots - 1) / 2) * (0.95 if level < 0 else 0.62)
            if math.hypot((a - at) * w * 0.47 * math.sqrt(1 - level * level), (row - level) * tall) < reach * w / 112 + 0.25:
                return True
    return False


def cracks(w, h):
    """The order in which the shell breaks, 0 to 1 for every pixel on a crack, and the line at which it falls open."""
    r = random.Random(41)
    lines, start = [], (w * 0.47, h * 0.435)
    rim = {}
    for way in (-1, 1):                                                   # round the egg, from the blow to both sides
        points, up = [start], 1
        while 0 < points[-1][0] < w:
            up = -up
            points.append((points[-1][0] + way * w * r.uniform(0.05, 0.1), h * (0.43 + up * r.uniform(0.012, 0.045))))
        for i, (one, other) in enumerate(zip(points, points[1:])):
            lines.append((one, other, i / (len(points) - 1) * 0.42, (i + 1) / (len(points) - 1) * 0.42))
            for step in range(41):
                rim[round(one[0] + (other[0] - one[0]) * step / 40)] = one[1] + (other[1] - one[1]) * step / 40
        for i, one in enumerate(points[:-1]):                             # branches up and down
            for turn in (-1, 1):
                if r.random() < 0.72 or i == 0:
                    at, order, bend = one, 0.16 + 0.3 * i / len(points), r.uniform(-0.5, 0.5)
                    for _ in range(r.randrange(3, 6)):
                        bend += r.choice((-1, 1)) * r.uniform(0.35, 0.8)
                        bend = max(-1.0, min(1.0, bend))
                        other = (at[0] + math.sin(bend) * h * 0.07, at[1] + turn * math.cos(bend) * h * r.uniform(0.045, 0.085))
                        lines.append((at, other, order, min(1.0, order + 0.12)))
                        at, order = other, min(1.0, order + 0.12)
    found = {}
    for one, other, first, last in lines:
        for step in range(61):
            t = step / 60
            x, y, order = round(one[0] + (other[0] - one[0]) * t), round(one[1] + (other[1] - one[1]) * t), first + (last - first) * t
            for d in ((0, 0), (0, 1)) if order < 0.2 else ((0, 0),):
                at = (x + d[0], y + d[1])
                found[at] = min(found.get(at, 9.0), order)
    return found, rim


def egg():
    """egg.png, two pictures side by side, whole and open: red is the light on the shell, green when it cracks here or
    close by, blue how close. Its alpha tells the parts apart: shell 1, wall inside 0.8, outline 0.5.
    marks.png: the signs of the 18 types below each other. eggs.png: small ones in their colours."""
    w, h = EGG
    shine, grain = noise(71), noise(72)
    broken, rim = cracks(w, h)
    reach = 15.0
    near = {at: (0.0, order) for at, order in broken.items()}             # the nearest crack of every pixel
    heap = [(0.0, order, at) for at, order in broken.items()]
    heapq.heapify(heap)
    while heap:
        away, order, (x, y) = heapq.heappop(heap)
        if near[(x, y)] != (away, order):
            continue
        for dx, dy, far in ((1, 0, 1), (-1, 0, 1), (0, 1, 1), (0, -1, 1), (1, 1, 1.4), (-1, 1, 1.4), (1, -1, 1.4), (-1, -1, 1.4)):
            at, new_away = (x + dx, y + dy), away + far
            if new_away < reach and new_away < near.get(at, (99.0, 0))[0]:
                near[at] = (new_away, order)
                heapq.heappush(heap, (new_away, order, at))
    def light(u, v, x, y):
        across = u * math.sqrt(1 - v * v)
        nz = math.sqrt(max(0.0, 1 - across * across - v * v))
        value = 0.33 + 0.5 * (across * SKY[0] + v * SKY[1]) + 0.3 * nz + 0.05 * (shine(x / 3.0, y / 3.0) - 0.5)
        gleam = math.hypot((across + 0.36) / 0.14, (v + 0.5) / 0.19)      # a window of light at the upper left
        return max(0.0, min(1.0, max(value, 1.0 - 0.12 * gleam if gleam < 1 else 0.0)))
    im = new(w * 2, h)
    for y in range(h):
        for x in range(w):
            at = shell_at(x, y, w, h)
            if at is None:
                continue
            u, v = at
            away, order = near.get((x, y), (reach, 0.0))
            code = (round(light(u, v, x, y) * 255), max(1, round(order * 255)), round((1 - away / reach) * 255))
            im.putpixel((x, y), code + (255,))
            bow = 0.07 * h * math.sqrt(max(0.0, 1 - ((x + 0.5 - w / 2) / (w / 2 - 1)) ** 2))
            if y > rim.get(x, h) + bow:
                im.putpixel((x + w, y), code + (255,))
            elif y > rim.get(w - x, h) - bow * 1.2:                       # the wall behind, seen from inside
                im.putpixel((x + w, y), (round(120 + 100 * grain(x / 4.0, y / 4.0)), 255, 0, 204))
    im = outline(im, (0, 255, 0, 128))
    save(im, "egg")
    marks = Image.new("L", (w, h * len(TYPES)))
    small = new(SMALL_EGG[0] * len(TYPES), SMALL_EGG[1])
    steps = lights()
    for i, kind in enumerate(TYPES):
        for y in range(h):
            for x in range(w):
                at = shell_at(x, y, w, h)
                if at and is_marked(kind, *at, w, h):
                    marks.putpixel((x, y + i * h), 255)
        one = new(*SMALL_EGG)
        for y in range(SMALL_EGG[1]):
            for x in range(SMALL_EGG[0]):
                at = shell_at(x, y, *SMALL_EGG)
                if at:
                    value = light(*at, x * 2.4, y * 2.4)
                    colour = tone(steps[kind][1:5], value * 0.98, x, y, 0.4)
                    one.putpixel((x, y), steps[kind][5 if value > 0.42 else 4] if is_marked(kind, *at, *SMALL_EGG) else colour)
        small.alpha_composite(outline(one, steps[kind][0]), (i * SMALL_EGG[0], 0))
    marks.save(OUT + "marks.png", optimize=True)
    print("marks.png", *marks.size)
    save(small, "eggs")


# --- sky -------------------------------------------------------------------------------------------------------------------

def disc(name, size):
    im, seas, half = new(size, size), noise(121), size / 2
    zoom = size / 60
    for y in range(size):
        for x in range(size):
            dx, dy = (x + 0.5 - half) / (half - 0.5), (y + 0.5 - half) / (half - 0.5)
            if dx * dx + dy * dy < 1:
                value = 0.86 - 0.32 * (seas(x / 13.0 / zoom, y / 11.0 / zoom) > 0.56) - 0.12 * (seas(x / 6.0 / zoom + 30, y / 6.0 / zoom) > 0.62) - 0.16 * (dx * dx + dy * dy) ** 2
                for cx, cy, reach in ((-0.35, 0.42, 0.15), (0.32, 0.5, 0.1), (0.1, -0.5, 0.12), (-0.55, -0.2, 0.09), (0.55, -0.05, 0.13), (-0.05, 0.1, 0.07)):
                    away = math.hypot(dx - cx, dy - cy) / reach
                    if away < 1:
                        value += -0.14 if away < 0.7 else 0.12
                im.putpixel((x, y), tone(ramp("8f8fbe b3b0d2 d6d0e0 f1e9e4 fffaf0"), value, x, y, 0.5))
    save(im, name)


def moon():
    """The full moon. How much of it is lit is decided by the game: as much as one has of the generation."""
    disc("moon", 60)
    cloud, wisp = noise(131, 8), noise(132, 32)
    strip = new(FAR, 40)
    for y in range(40):
        for x in range(FAR):
            def thick(row):
                belly = 1 - abs(row - 22) / 18.0
                return cloud(x / 64.0, row / 9.0) * 0.72 + wisp(x / 16.0, row / 3.0) * 0.28 - 0.74 + 0.3 * belly
            v = thick(y)
            level = int(max(0.0, min(3.99, v * 17.0 + bayer(x, y))))
            if level:
                top = thick(y - 2) < 0.01 and level > 1
                strip.putpixel((x, y), rgb("a59ad6" if top else "6d69ae")[:3] + ((0, 60, 105, 150)[level],))
    save(strip, "clouds")


PARTS = {"land": land, "far": far, "egg": egg, "nest": nest, "fire": fire, "tent": tent, "lantern": lantern, "plants": plants, "moon": moon}

if __name__ == "__main__":
    options = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    options.add_argument("--only", nargs="+", choices=PARTS, default=list(PARTS))
    for part in options.parse_args().only:
        PARTS[part]()
