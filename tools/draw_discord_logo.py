#!/usr/bin/env python3
"""python tools/draw_discord_logo.py FILE.png: the round picture for the app at Discord. The logo in the middle, the eggs of all types around
it, each in the light of its type. Out of the same drawings of this game as docs/banner.png."""
import math, sys
sys.dont_write_bytecode = True
from PIL import Image
from draw_banner import BAYER, HERE, ORDER, TYPES, logo, ramps

SIDE, SCALE, RING = 448, 3, 187                                         # pixels, pixels of the ring of eggs


def main():
    light = ramps(); im = Image.new("RGBA", (SIDE, SIDE)); px = im.load(); half = SIDE / 2; turn = math.tau / len(ORDER)
    for y in range(SIDE):
        for x in range(SIDE):
            far = math.hypot(x + .5 - half, y + .5 - half); angle = (math.atan2(y + .5 - half, x + .5 - half) + math.pi / 2 + turn / 2) % math.tau; ramp = light[ORDER[int(angle / turn) % len(ORDER)]]
            if far > half: continue
            share = max(0.0, min(0.999, (far - 70) / 160)) * 3; step = int(share) + (share % 1 > (BAYER[y % 4][x % 4] + 0.5) / 16)
            px[x, y] = (ramp[5] if far > half - 5 else ramp[0] if far > half - 8 else ramp[4] if far > 110 and angle % turn * far < 1.3 else ramp[min(3, step)]) + (255,)
    eggs = Image.open(HERE + "/assets/menu/camp/eggs.png").convert("RGBA"); side = eggs.width // len(TYPES)
    places = sorted((half + math.sin(i * turn) * RING, half - math.cos(i * turn) * RING, name) for i, name in enumerate(ORDER))
    for x, y, name in sorted(places, key=lambda p: p[1]):               # from back to front
        kind = TYPES.index(name); egg = eggs.crop((kind * side, 0, (kind + 1) * side, eggs.height)); egg = egg.crop(egg.getbbox()); im.alpha_composite(egg, (round(x - egg.width / 2), round(y - egg.height / 2)))
    top = logo(); top = top.crop(top.getbbox()); print("logo", top.size); im.alpha_composite(top, ((SIDE - top.width) // 2, (SIDE - top.height) // 2))
    im.resize((SIDE * SCALE, SIDE * SCALE), Image.NEAREST).save(sys.argv[1], optimize=True)


if __name__ == "__main__":
    main()
