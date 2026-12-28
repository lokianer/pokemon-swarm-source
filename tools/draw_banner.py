#!/usr/bin/env python3
"""python tools/draw_banner.py: puts the picture at the top of the README and of the guide together, docs/banner.png.

One leaning lane for each type in the light of the menus, its egg in it, and the logo over all of them. Only drawings of this game are in it:
logo and eggs from assets/menu, the colours from src/menu/look/ramp.gd. Nothing comes from the sources.
"""
import os, re, sys
sys.dont_write_bytecode = True
from PIL import Image

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))).replace("\\", "/")
WIDE, HIGH, SCALE = 480, 200, 2
LEAN, RISE = 3, 12                                                      # rows per pixel, columns per pixel, as in slant.gd
TYPES = [t.upper() for t in ("normal", "fire", "water", "electric", "grass", "ice", "fighting", "poison", "ground", "flying", "psychic", "bug", "rock", "ghost", "dragon", "dark", "steel", "fairy")]   # order of the eggs, as in poke_type.gd
ORDER = ("ICE", "WATER", "FLYING", "DRAGON", "GHOST", "POISON", "FAIRY", "PSYCHIC", "FIGHTING", "FIRE", "GROUND", "ELECTRIC", "BUG", "GRASS", "STEEL", "ROCK", "NORMAL", "DARK")   # side by side, once around the colours
LOGO = ((24, 14, 26), (110, 24, 30), (164, 40, 30), (226, 88, 32), (250, 156, 44), (255, 226, 140))     # ink to glow, as the light steps of the logo
BAYER = ((0, 8, 2, 10), (12, 4, 14, 6), (3, 11, 1, 9), (15, 7, 13, 5))


def ramps():
    text = open(HERE + "/src/menu/look/ramp.gd", encoding="utf-8").read()
    return {name: [tuple(bytes.fromhex(c)) for c in re.findall(r'Color\("(\w{6})"\)', row)] for name, row in re.findall(r"Kind\.(\w+): \[(.+)\]", text)}


def logo():
    halves = Image.open(HERE + "/assets/menu/logo_wide.png").convert("RGBA"); w, h = halves.width, halves.height // 2; out = halves.crop((0, 0, w, h))
    out.alpha_composite(halves.crop((0, h, w, h * 2)))
    out.putdata([LOGO[min(5, round(r / 50))] + (a,) for r, _, _, a in out.get_flattened_data()]); return out


def main():
    light = ramps(); im = Image.new("RGBA", (WIDE, HIGH)); px = im.load(); lane = WIDE / len(ORDER)
    for y in range(HIGH):
        for x in range(WIDE):
            along = x + (y - 170) / LEAN; at = max(0, min(len(ORDER) - 1, int(along // lane))); ramp = light[ORDER[at]]; row = y + x / RISE       # on the plane of the menus
            share = max(0.0, min(0.999, (row - 40) / 170)) * 3                                                                   # ink, shade, deep, mid downwards
            step = int(share) + (share % 1 > (BAYER[y % 4][x % 4] + 0.5) / 16)
            px[x, y] = (ramp[4] if along % lane < 1 and row > 90 and 0 < along < WIDE else ramp[min(3, step)]) + (255,)
    eggs = Image.open(HERE + "/assets/menu/camp/eggs.png").convert("RGBA"); side = eggs.width // len(TYPES)
    for i, name in enumerate(ORDER):
        kind = TYPES.index(name); egg = eggs.crop((kind * side, 0, (kind + 1) * side, eggs.height)); egg = egg.crop(egg.getbbox())
        middle = 197 - round(egg.height / 2) - (22 if i % 2 else 0); x = round(i * (WIDE - egg.width - 4) / (len(ORDER) - 1)) + 2
        im.alpha_composite(egg, (x, middle - egg.height // 2))
    top = logo(); im.alpha_composite(top, ((WIDE - top.width) // 2, 8))
    im.convert("RGB").resize((WIDE * SCALE, HIGH * SCALE), Image.NEAREST).save(HERE + "/docs/banner.png", optimize=True)


if __name__ == "__main__":
    main()
