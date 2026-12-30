"""Part of attack_art.py: ghosts. Violet lights that burn without heat, balls of darkness, souls with hollow eyes, things that move on their own."""
import math
from PIL import Image
from attack_art import TAU, Fire, ball, edged, over, ramp, soft
from attack_art_fire import blast, embers, fist, flame, hand, plume
from attack_art_forms import anchor, arrow, beads, bell, bone, claws, edged_out, eye, hole, moon, sack, tongue
from attack_art_shapes import whirlwind

VIOLET = "1c0848 4c1c98 8838e0 b870ff e0b4ff ffffff"
PALE = "38447c 7888c8 a8b8f0 d0dcff f0f4ff ffffff"
MAUVE = "3c0c38 782c70 b45ca8 dc94d0 fcd0f4 ffffff"
COLD = "0c2c6c 1c68c0 38a4f0 80d4ff c8f4ff ffffff"
BONE = "3c1c70 7c50b8 b494e4 dcc8fc f6ecff ffffff"
FIST = "28105c 542498 8848d0 b480f4 dcbcff ffffff"


def soul(colours, frames=6, w=34, h=42):
    """A lost soul: a round head with hollow eyes and a long mouth, below it a tail that waves and thins out."""
    c = ramp(colours); cells = []
    for i in range(frames):
        t = TAU * i / frames; im = Image.new("RGBA", (w, h)); p = im.load(); mid = w / 2
        for y in range(1, h - 1):
            for x in range(w):
                v = (y - 13) / 11.6; bend = 0 if y < 16 else 5.2 * math.sin((y - 16) / 6.4 - t) * min(1, (y - 16) / 13); u = (x + .5 - mid - bend * .8) / 11.6
                half = math.sqrt(max(0, 1 - v * v)) if v < .25 else .97 * max(0, 1 - (v - .25) / 2.2) ** 1.5
                if abs(u) > half: continue
                n = soft(x / 3.2 + 9, y / 4.2 - i * 4 / frames + 8, 4, 0); q = abs(u) / max(.01, half); light = .74 - .34 * u - .26 * v + .36 * (n - .5) - .2 * q; p[x, y] = c[2 if q > .82 and v > -.2 and u > 0 else max(2, min(5, int(light * 6)))]
        im = edged_out(im, c[1]); p = im.load()
        for s in (-1, 1):
            for y in range(h):
                for x in range(w):
                    a, b = (x + .5 - mid - s * 4.9), (y + .5 - 12.6); r = a * .94 + b * .34 * s; q = (r / 3.1) ** 2 + ((b * .94 - a * .34 * s) / 4.5) ** 2
                    if q < 1: p[x, y] = c[0] if q < .72 else c[1]
        for y in range(h):
            for x in range(w):
                q = ((x + .5 - mid) / 2.3) ** 2 + ((y + .5 - 20.4) / (2.7 + .7 * math.sin(t))) ** 2
                if q < 1: p[x, y] = c[0] if q < .7 else c[1]
        cells.append(im)
    return cells, 1, 9, True, False


def wisp(colours, seed=3, size=(24, 38), wide=6.8): return flame(colours, seed, size, wide)


def turning(frames=8): return [bone(BONE, TAU / 2 * i / frames - .45) for i in range(frames)], 1, 14, True, False


def haunted():
    """What a poltergeist throws, each thing in its violet light."""
    cells = []
    for im in (sack(), bone("4c4458 8c8498 c8c0cc ece8f0 ffffff ffffff"), small_anchor(), bell()):
        im = im.crop(im.getbbox()); cell = Image.new("RGBA", (44, 44)); cell.alpha_composite(im, ((44 - im.width) // 2, (44 - im.height) // 2)); cells.append(edged_out(edged_out(cell, ramp(VIOLET)[3]), ramp(VIOLET)[1]))
    return cells, 1, 12, False, True


def small_anchor(): return anchor("201c2c 4c4860 787490 a8a4bc d8d4e8 ffffff")


def fading(): return [ball((13, 13), r, VIOLET, k, 4) for k, r in enumerate((5.3, 4.3, 3.3, 2.3))], 1, 11, False, False


def pictures():
    light, dark, lost = wisp(VIOLET), hole("0c0418 28104c 502088 8040c8 b47cf0 e8ccff"), soul(VIOLET.replace("4c1c98", "5c2ca8")); burning = fist(FIST, fire=VIOLET)
    return {
        ("ghost", "fly"): light, ("ghost", "area"): light, ("ghost", "lie"): light, ("ghost", "wave"): light, ("ghost", "jump"): light, ("infernal_parade", "fan"): light, ("ghost", "hit"): blast(VIOLET, 5, 18, 32, "100820 241040 402068"), ("ghost", "trail"): fading(),
        ("ghost", "fan"): ([ball((19, 19), 7.7, VIOLET, i, 6, 1.4) for i in range(6)], 1, 12, True, False), ("ghost", "orbit"): lost, ("last_respects", "jump"): lost, ("spectral_thief", "fan"): lost, ("ghost", "fall"): dark, ("ghost", "stream"): dark, ("ghost", "burst"): plume(VIOLET, 7, 13, .86),
        ("ghost", "mark"): claws(VIOLET), ("shadow_claw", "mark"): claws(VIOLET), ("astonish", "mark"): soul(PALE), ("bitter_malice", "fly"): wisp(COLD), ("lick", "mark"): tongue(), ("moongeist_beam", "stream"): beads("3c1c80 7c4ccc b08cf4 d8c0ff f4e8ff ffffff"), ("night_shade", "stream"): hole("040208 140c20 2c1c40 4c3468 8060a4 b898dc"),
        ("ominous_wind", "fan"): whirlwind(VIOLET, 28, 34), ("poltergeist", "orbit"): haunted(), ("rage_fist", "mark"): burning, ("shadow_punch", "fly"): burning, ("shadow_ball", "fly"): hole("080824 141c60 2438b0 4470f0 84b0ff d4e8ff"), ("shadow_bone", "fly"): turning(), ("spirit_shackle", "fly"): ([arrow(TAU * k / 16) for k in range(16)], 16, 12, False, False),
    }


def icons():
    big = lambda colours: wisp(colours, 3, (32, 50), 9.5)[0][2]; burning = fist(FIST, fire=VIOLET)[0][1]; violet_moon = moon(20, "3c1c80 6c44b8 9c74e0 c8a8fc ecdcff ffffff"); beam = Image.new("RGBA", (46, 46)); beam.alpha_composite(violet_moon, (1, 1))
    return {
        "astonish": soul(PALE)[0][0], "bitter_malice": big(COLD), "infernal_parade": big(VIOLET), "last_respects": soul(VIOLET)[0][1], "spectral_thief": soul(COLD)[0][1], "lick": tongue()[0][2], "moongeist_beam": beam, "night_shade": eye("1c1004 805808 e8b010 ffe040 fff8a8 ffffff", "0c0814 2c2038 6c5c80 b0a4c0 ffffff ffffff"), "ominous_wind": whirlwind(VIOLET, 36, 44)[0][0],
        "phantom_force": soul(MAUVE)[0][2], "poltergeist": over(edged_out(edged_out(framed_sack(), ramp(VIOLET)[3]), ramp(VIOLET)[1])), "rage_fist": over(fist("5c0c30 a01c48 dc3c60 ff7888 ffb8b8 ffffff", fire=VIOLET)[0][1]), "shadow_punch": burning, "shadow_ball": hole("080824 141c60 2438b0 4470f0 84b0ff d4e8ff", s=44)[0][0], "shadow_bone": bone(BONE, s=42, long=14), "shadow_claw": claws(VIOLET, s=44)[0][1],
        "shadow_force": hole("0c0418 28104c 502088 8040c8 b47cf0 e8ccff", s=44)[0][0], "spirit_shackle": arrow(-.8, s=46),
    }


def framed_sack(): im = sack(); out = Image.new("RGBA", (im.width + 6, im.height + 6)); out.alpha_composite(im, (3, 3)); return out
