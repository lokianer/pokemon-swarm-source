#!/usr/bin/env python3
"""python tools/draw_menu_art.py: draws the logo and the eggs of the menus into assets/menu/. Everything here is own work.

logo_wide.png, logo_tall.png   two pictures below each other: the part above the cut and the part below it. The red value
                               is a step of the light (0 to 5 times 50), so the logo shines in the colour of the stage.
eggs/<type>.png                64 x 64, two frames like a battle sprite: whole, and cracked
    python tools/draw_menu_art.py --sheet FILE.png     also writes a sample sheet to look at
"""
import argparse, math, os, sys
sys.dont_write_bytecode = True

from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import draw_menu_font as font

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))).replace("\\", "/")
OUT = HERE + "/assets/menu/"
INK, SHADE, DEEP, MID, LIGHT, GLOW = range(6)
RISE = 12                                                               # pixels to the right per pixel upwards, as in the menus
# name: heights of the bars of S W A R M, how far the block reaches back, bar of the small line above
LOGOS = {"wide": ((11, 12, 13, 14, 15), 7, 4), "tall": ((8, 9, 10, 11, 12), 5, 3)}
# type: base colours of the spots, dark to bright
SPOTS = {"ice": ("2a7fa8", "5cc4dc", "b4f0f4"), "normal": ("8a6446", "b98e66", "e0c49a"), "electric": ("b87818", "ecc040", "fbeb98"),
         "dragon": ("4048a8", "6c84e8", "b8d0ff"), "bug": ("4c7c18", "88b434", "cce488"), "ghost": ("5c3a94", "9468cc", "d4b0f4")}
SHELL = ("1c1420", "8c7460", "c4ac88", "e8d8b4", "f8f0d8", "ffffff")    # line, shadow, half shadow, shell, light, shine


def word(text, bars, gap):
    """A word whose letters may grow: pixels of the face, with the last row of the first letter at y = 0."""
    face, x = set(), 0
    for sign, bar in zip(text, bars):
        font.SIZES["own"] = (bar, round(bar * 1.28), round(bar * 3.55), round(bar * 0.85), gap)
        on, step, height = font.drawing(sign, "own"); up = x // RISE
        face |= {(x + a, c - height + 1 - up) for a, c in on}; x += step
    return face


def grow(area, by):
    out = set(area)
    for _ in range(by): out |= {(x + a, y + c) for x, y in out for a, c in ((1, 0), (-1, 0), (0, 1), (0, -1))}
    return out


def logo(name):
    bars, depth, small = LOGOS[name]; face = word("SWARM", bars, 4); block = set()
    for k in range(1, depth + 1): block |= {(x - k, y + k) for x, y in face}
    top = word("POKÉMON", (small,) * 7, 2 if small > 3 else 2); left = min(x for x, _ in face); roof = min(y for x, y in face if x < bars[0] * 11)
    shift = (left + bars[0] * 4 // 3, roof - bars[0] // 2 - 3); top = {(x + shift[0], y + shift[1]) for x, y in top}
    plate = set()                                                       # a leaning strip of ink behind the small line
    x0, x1, y0, y1 = min(x for x, _ in top) - 7, max(x for x, _ in top) + 8, 0, 0
    for x in range(x0 - 12, x1 + 14):
        low = shift[1] + 5 - (x - shift[0]) // RISE
        for y in range(low - small * 5 - (9 if small > 3 else 8), low):
            if x0 + (low - y) // font.LEAN <= x < x1 - 4 + (low - y) // font.LEAN: plate.add((x, y))
    outline = grow(face | block, 2); everything = outline | plate; ox, oy = -min(x for x, _ in everything) + 6, -min(y for _, y in everything) + 6
    wide, high = max(x for x, _ in everything) + ox + 7, max(y for _, y in everything) + oy + 7
    px = {}
    for p in outline | plate: px[p] = INK
    for p in block: px[p] = DEEP if (p[0] + 1, p[1] - 1) in face or (p[0] + 2, p[1] - 2) in face else SHADE
    middle = lambda x: -round(bars[0] * 2.2) - x * 3 // 22                # the line on which the logo is cut
    for x, y in face:
        step = GLOW if y < middle(x) else LIGHT
        if y > middle(x) + bars[0] * 1.25 and (x + y) % 2 == 0: step = MID
        if y > middle(x) + bars[0] * 1.9: step = MID
        px[(x, y)] = step
    for x, y in face:                                                   # a bright edge where the light comes from
        if y >= middle(x) and ((x, y - 1) not in face or (x - 1, y) not in face): px[(x, y)] = GLOW if y < middle(x) + bars[0] * 1.6 else LIGHT
    for p in top: px[p] = GLOW
    sheet = Image.new("RGBA", (wide, high * 2)); out = sheet.load()
    for (x, y), step in px.items(): out[x + ox, y + oy + (0 if y < middle(x) else high)] = (step * 50, 0, 0, 255)
    os.makedirs(OUT, exist_ok=True); sheet.save(OUT + f"logo_{name}.png", optimize=True); print("logo", name, wide, "x", high)
    return sheet


def egg(kind):
    """A big egg with light from the upper left and spots that follow the curve."""
    line, shadow, half, shell, light, shine = SHELL; rgb = lambda c: tuple(bytes.fromhex(c)) + (255,)
    sheet = Image.new("RGBA", (128, 128)); cx, top, bottom, wide = 32, 6, 60, 21.5
    spots = ((0.26, -0.56, 0.24), (-0.46, -0.10, 0.24), (0.16, 0.10, 0.38), (0.76, 0.24, 0.30), (-0.72, 0.40, 0.32), (-0.16, 0.62, 0.30), (0.46, 0.68, 0.28), (-0.20, -0.86, 0.12))
    def radius(y):
        t = 1 - (y - top) / (bottom - top)
        return wide * math.sin(math.pi * t ** 0.80) ** 0.62 if 0 < t < 1 else 0
    for frame in range(2):
        px = {}
        for y in range(64):
            r = radius(y + 0.5)
            for x in range(64):
                dx = x + 0.5 - cx
                if abs(dx) >= r: continue
                u, v = dx / wide, ((y + 0.5) - 35) / 27; z = math.sqrt(max(0.0, 1 - u * u - v * v * 0.94)); lit = -0.52 * u - 0.60 * v + 0.62 * z
                tone = 4 if lit > 0.80 else 3 if lit > 0.46 else 2 if lit > 0.12 else 1
                colour = (line, shadow, half, shell, light)[tone]
                for su, sv, size in spots:
                    stretch = math.sqrt(max(0.12, 1 - su * su - sv * sv * 0.9))
                    if ((u - su) / stretch) ** 2 + (v - sv) ** 2 < size * size * 0.52: colour = SPOTS[kind][2 if tone == 4 else 1 if tone == 3 else 0]
                if (u + 0.30) ** 2 / 0.018 + (v + 0.44) ** 2 / 0.036 < 1: colour = shine
                px[(x, y)] = rgb(colour)
        for x, y in list(px):
            if any((x + a, y + c) not in px for a, c in ((1, 0), (-1, 0), (0, 1), (0, -1))): px[(x, y)] = rgb(line)
        if frame:
            crack = [(17, 30), (21, 33), (24, 28), (28, 34), (32, 29), (36, 35), (40, 30), (44, 34), (48, 29)]
            for (ax, ay), (bx, by) in zip(crack, crack[1:]):
                for i in range(9):
                    q = (round(ax + (bx - ax) * i / 8), round(ay + (by - ay) * i / 8))
                    if q in px: px[q] = rgb(line); below = (q[0], q[1] + 1); px[below] = rgb(light) if below in px and i not in (0, 8) else px.get(below, rgb(line))
        for (x, y), colour in px.items():
            for row in range(2): sheet.putpixel((x + frame * 64, y + row * 64), colour)
    os.makedirs(OUT + "eggs", exist_ok=True); sheet.save(OUT + f"eggs/{kind}.png", optimize=True); return sheet


RAMPS = {"fire": ("19050a", "330d14", "6f181b", "de4a0d", "fda857", "ffefca"), "ghost": ("0b0a1a", "1b1634", "402f71", "7547bb", "c18eec", "fee8ff"), "ice": ("090b18", "131b30", "153f67", "098db3", "61d8e6", "d5f8f9")}


def lit(im, kind):
    out = Image.new("RGBA", im.size); a, b = im.load(), out.load()
    for y in range(im.height):
        for x in range(im.width):
            if a[x, y][3]: b[x, y] = tuple(bytes.fromhex(RAMPS[kind][a[x, y][0] // 50])) + (255,)
    return out


def sample(path, logos, eggs):
    im = Image.new("RGBA", (660, 330), (0, 0, 0, 255))
    for x0, kind in ((0, "fire"), (330, "ghost")):
        im.paste(tuple(bytes.fromhex(RAMPS[kind][DEEP])) + (255,), (x0, 0, x0 + 330, 330)); im.paste(tuple(bytes.fromhex(RAMPS[kind][MID])) + (255,), (x0 + 150, 0, x0 + 330, 330)); y = 2
        for sheet in logos:
            half = sheet.height // 2; whole = sheet.crop((0, 0, sheet.width, half)); whole.alpha_composite(sheet.crop((0, half, sheet.width, half * 2))); whole = lit(whole, kind)
            im.alpha_composite(whole, (x0 + 2, y)); y += half
    for i, e in enumerate(eggs): im.alpha_composite(e.crop((0, 0, 128, 64)), (4 + i * 108, 262))
    im.resize((im.width * 2, im.height * 2), Image.NEAREST).save(path)


if __name__ == "__main__":
    q = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); q.add_argument("--sheet"); o = q.parse_args()
    logos = [logo(name) for name in LOGOS]; eggs = [egg(kind) for kind in SPOTS]
    if o.sheet: sample(o.sheet, logos, eggs)
