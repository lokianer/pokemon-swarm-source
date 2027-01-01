"""More pictures of fused attacks for fusion_art.py: what replaced the large figures. Most are shapes of the other parts in other colours,
only the flask is new. All of them are drawn by these files, nothing comes from the games."""
import pathlib, sys
from PIL import Image, ImageOps

sys.dont_write_bytecode = True
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from fusion_art import Drawing, ramp
from fusion_art_embers import fire_star
from fusion_art_fists import flame_fist
from fusion_art_sparks import stardust_geyser
from fusion_art_thickets import shadow_thorn
from fusion_art_tides import toxic_wave
from fusion_art_tree import root_web, root_whip

# From the line around it to the light.
ICE = ramp("0c2a6c 1c5cc0 3c98e8 84d0f8 d0f4ff ffffff")
SOUL = ramp("0a2440 14586c 2c9c9c 70dcc8 c4fff0 ffffff")
SEA = ramp("081c5c 1450b4 2c90e0 6cc8f8 c8f0ff ffffff")
DRAGON = ramp("180a4c 3a1c9c 6a3ce8 a47cff dcc8ff ffffff")
BRIAR = ramp("0c2c10 1c5c20 3c9430 78c848 c4f080 f4ffd8")
GLASS = ramp("3c1450 a03cb4 e878d8 ffc8f4 ffffff")


def dyed(im, colours):
    """The same shape in other colours, dark ones stay dark and light ones light."""
    out = im.copy(); b = out.load(); seen = [sum(c[:3]) for c in set(im.getdata()) if c[3]]
    if not seen: return out
    low, high = min(seen), max(max(seen), min(seen) + 1)
    for y in range(im.height):
        for x in range(im.width):
            c = b[x, y]
            if c[3]: b[x, y] = (*colours[round((sum(c[:3]) - low) / (high - low) * (len(colours) - 1))][:3], c[3])
    return out


def flask(i):
    """A small bottle that turns over in the air, a quarter in each picture."""
    d = Drawing(18, 18)
    d.oval(9, 11, 5, 5, GLASS[1]).oval(9, 12, 4, 3.6, GLASS[2]).oval(7.5, 10, 1.3, 1.3, GLASS[4]).poly([(7, 2.5), (11, 2.5), (11, 7), (7, 7)], GLASS[3]).poly([(6.4, 1), (11.6, 1), (11.6, 3), (6.4, 3)], GLASS[1])
    return d.done(GLASS[0]).rotate(-90 * i)


def pictures():
    return {
        "ice_fist": ([dyed(flame_fist(d, i), ICE) for d in range(8) for i in range(5)], 8, 14, True),
        "ghost_tide": ([dyed(toxic_wave(i), SOUL) for i in range(6)], 1, 12, True),
        "sea_jet": ([dyed(stardust_geyser(i), SEA) for i in range(12)], 1, 13, False, False),
        "dragon_comet": ([dyed(fire_star(d, i), DRAGON) for d in range(8) for i in range(4)], 8, 12, True, False),
        "briar": ([dyed(shadow_thorn(i), BRIAR) for i in range(12)], 1, 13, False, False),
        "flask": ([flask(i) for i in range(4)], 1, 12, True),
    }


def icons():
    """For cards and lists, at most 50 pixels wide and high: a wave that looks at you, and roots out of the ground."""
    wave = dyed(toxic_wave(1), SOUL); wave = wave.crop((wave.width - 46, 0, wave.width, wave.height)); d = Drawing(46, wave.height)
    d.oval(31, 38.5, 9, 4.5, SOUL[2])
    for x in (27, 36): d.oval(x, 38.5, 3, 3.6, SOUL[0]).oval(x + .5, 39, 1.6, 2, SOUL[5])
    wave.alpha_composite(d.done(None)); whips = [root_whip(i) for i in range(5)]; whips = [im.crop(im.getbbox()) for im in whips]
    roots = Image.new("RGBA", (48, 48)); web = root_web(6, (48, 22), 23, 7, 26, 4); roots.alpha_composite(web, (0, 26))
    for im, x in ((whips[2], 24), (ImageOps.mirror(whips[3]), 1), (whips[4], 18)): roots.alpha_composite(im, (min(x, 48 - im.width), max(0, 42 - im.height)))
    return {"GHOST+WATER": wave.crop(wave.getbbox()), "GRASS+GROUND": roots.point([*range(256)] * 3 + [255 if a else 0 for a in range(256)])}
