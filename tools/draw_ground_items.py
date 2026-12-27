"""python tools/draw_ground_items.py: draws what lies on the ground, assets/items/gem_1.png to gem_4.png and ground_berry.png.

Drawn by hand for this game, because the items of the sources are bag icons of 24 x 24 pixels and hide the Pokémon.
Rule for everything on the ground: at most 11 pixels wide and high."""
import os
from PIL import Image

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SMALL = """
..oo..
.owlo.
owllmo
olllmo
olmmdo
.omdo.
..oo..
"""
MEDIUM = """
...oo...
..owlo..
.owwllo.
owwlllmo
ollllmmo
ollllmdo
.olmmdo.
..omdo..
...oo...
"""
LARGE = """
....ooo....
...owwlo...
..owwllmo..
.owwlllmmo.
owwlllllmmo
olllllllmmo
olllllmmmdo
.olllmmmdo.
..olmmmdo..
...ommdo...
....ooo....
"""
BERRY = """
....gg...
..oggoo..
.owwlllo.
owwlllllo
owllllllo
olllllmmo
ollllmmdo
.olmmmdo.
..ooooo..
"""
# outline, white, light, middle, dark, and the leaf of the berry
ITEMS = {
    "gem_1": (SMALL, ("143c52", "f0ffff", "90eef0", "3cb4cc", "2388a4")),
    "gem_2": (MEDIUM, ("16442c", "f4ffe4", "a8f070", "50bc54", "2f8c48")),
    "gem_3": (LARGE, ("4a1c60", "fff0ff", "f0a8f4", "c066d8", "8840ac")),
    "gem_4": (LARGE, ("66340c", "fffce4", "ffe070", "f0a830", "c07020")),
    "ground_berry": (BERRY, ("5c1018", "ffe8e0", "ff7868", "e04048", "b02838", "48b048")),
}

if __name__ == "__main__":
    for name, (drawing, colours) in ITEMS.items():
        rows = drawing.split()
        paint = {".": (0, 0, 0, 0)} | {k: tuple(bytes.fromhex(c)) + (255,) for k, c in zip("owlmdg", colours)}
        assert len(rows) <= 11 and len(rows[0]) <= 11, name
        picture = Image.new("RGBA", (len(rows[0]), len(rows)))
        picture.putdata([paint[c] for row in rows for c in row])
        picture.save(os.path.join(HERE, "assets", "items", name + ".png"))
        print(name, picture.size)
