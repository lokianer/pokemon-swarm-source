#!/usr/bin/env python3
"""python tools/draw_banner.py: puts the picture at the top of the README together, docs/banner.png.

Only drawings of this game are in it: logo, camp and eggs from assets/menu. Nothing comes from the sources.
"""
import os, random, sys
sys.dont_write_bytecode = True
from PIL import Image

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))).replace("\\", "/")
CAMP = HERE + "/assets/menu/camp/"
WIDE, HIGH, SCALE = 480, 200, 2
GROUND = 172                                                            # row on which everything stands
SKY = ((14, 17, 44), (22, 27, 66), (34, 38, 92), (52, 50, 118), (80, 66, 140))
MEADOW = ((40, 72, 74), (32, 58, 64), (24, 44, 54))
LOGO = ((24, 14, 26), (110, 24, 30), (164, 40, 30), (226, 88, 32), (250, 156, 44), (255, 226, 140))     # ink to glow, as the light steps of the logo
BAYER = ((0, 8, 2, 10), (12, 4, 14, 6), (3, 11, 1, 9), (15, 7, 13, 5))


def dithered(colours, share, x, y):
    """The colour at a share of the way through all of them, with a dotted border between two."""
    at = max(0.0, min(0.999, share)) * (len(colours) - 1)
    return colours[int(at) + (at % 1 > (BAYER[y % 4][x % 4] + 0.5) / 16)]


def picture(name): return Image.open(CAMP + name + ".png").convert("RGBA")


def wide(image, shift=0):
    """A strip that repeats, over the whole width."""
    out = Image.new("RGBA", (WIDE, image.height))
    for x in range(-shift, WIDE, image.width): out.paste(image, (x, 0))
    return out


def logo():
    halves = Image.open(HERE + "/assets/menu/logo_wide.png").convert("RGBA"); w, h = halves.width, halves.height // 2; out = halves.crop((0, 0, w, h))
    out.alpha_composite(halves.crop((0, h, w, h * 2)))
    out.putdata([LOGO[min(5, round(r / 50))] + (a,) for r, _, _, a in out.get_flattened_data()]); return out


def flame():
    """The fire itself is a shader in the game, here it is a drawing."""
    rows = ("....a.....", "....aa....", "...aba....", "...abba.a.", ".a.abbaaa.", ".aabbcbba.", "aabbccbba.", "abbcddcbba", "abbcdddcba", ".abcdddcb.", "..abccba..")
    paint = {".": (0, 0, 0, 0), "a": (214, 74, 36, 255), "b": (246, 140, 44, 255), "c": (255, 208, 92, 255), "d": (255, 246, 206, 255)}
    out = Image.new("RGBA", (10, len(rows))); out.putdata([paint[c] for row in rows for c in row]); return out


def main():
    im = Image.new("RGBA", (WIDE, HIGH)); px = im.load(); r = random.Random(4)
    for y in range(HIGH):
        for x in range(WIDE): px[x, y] = (dithered(SKY, y / 140, x, y) if y < 148 else dithered(MEADOW, (y - 148) / 52, x, y)) + (255,)
    for _ in range(90): x, y = r.randrange(WIDE), r.randrange(100); px[x, y] = r.choice(((255, 255, 255, 255), (170, 180, 230, 255), (120, 130, 190, 255)))
    im.alpha_composite(picture("moon"), (398, 14)); im.alpha_composite(wide(picture("clouds")), (0, 34))
    for name, bottom, shift in (("hills", 140, 40), ("woods_far", 146, 0), ("woods_near", 154, 90)): strip = wide(picture(name), shift); im.alpha_composite(strip, (0, bottom - strip.height))
    glow = Image.new("RGBA", im.size); light = glow.load()                                              # around the fire, in dots
    for y in range(HIGH):
        for x in range(WIDE):
            near = 1 - (((x - 236) / 105) ** 2 + ((y - 176) / 30) ** 2) ** 0.5
            if y > 150 and near * 1.1 > (BAYER[y % 4][x % 4] + 0.5) / 16: light[x, y] = (255, 170, 70, 70)
    im.alpha_composite(glow)
    def stand(image, x, bottom=GROUND): im.alpha_composite(image, (x, bottom - image.height))
    stand(picture("tent"), 62, 176); stand(picture("tent_glow"), 62, 176); stand(picture("lantern"), 30, 180); stand(picture("lantern_light"), 30, 180)
    fire = picture("fire"); stand(fire, 208, 190); stand(flame(), 231, 178)
    stand(picture("nest_large_back"), 288, 178); eggs = picture("eggs"); side = eggs.width // 18
    for i, (kind, x, up) in enumerate(((2, 306, 0), (15, 402, 0), (3, 330, 5), (10, 378, 5), (1, 354, 8))): stand(eggs.crop((kind * side, 0, (kind + 1) * side, eggs.height)), x, 180 - up)
    stand(picture("nest_large_front"), 288, 192)
    for name, x, y in (("reeds_0", 6, 196), ("boulder_1", 160, 188), ("fern", 178, 194), ("flower_0", 268, 194), ("mushrooms", 140, 196), ("boulder_0", 468, 190), ("reeds_2", 452, 198), ("flower_1", 48, 194), ("flower_2", 200, 198)): stand(picture(name), x, y)
    top = logo(); im.alpha_composite(top, ((WIDE - top.width) // 2 - 8, 5))
    im.convert("RGB").resize((WIDE * SCALE, HIGH * SCALE), Image.NEAREST).save(HERE + "/docs/banner.png", optimize=True)
    strip = Image.open(CAMP + "eggs.png").convert("RGBA"); strip.save(HERE + "/docs/eggs.png", optimize=True)


if __name__ == "__main__":
    main()
