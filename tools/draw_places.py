"""python tools/draw_places.py: the pictures of the special places, assets/world/places/*.png.

The buildings are cut out of maps of the source (see places.py), the crypt, the shrine and the mast come from arena_art.py. Each
picture stands with its lower edge on the ground. How many cells of it are in the way says src/data/place_data.gd."""
import json, os, re, struct, sys
from PIL import Image, ImageDraw
sys.dont_write_bytecode = True
import places
import arena_art as art

SOURCE = places.SOURCE.rstrip("/") + "/"
OUT = places.ROOT + "/assets/world/places/"
TILES, METATILES, PALETTES = 640, 640, 7  # of the primary tileset


def _folder(name, kind):
    wanted = name.replace("gTileset_", "").replace("_", "").lower()
    base = f"{SOURCE}data/tilesets/{kind}/"
    return base + next(d for d in os.listdir(base) if d.replace("_", "") == wanted) + "/"


def _palette(path):
    return [tuple(map(int, line.split())) for line in open(path).read().split("\n")[3:19]]


def _tileset(name, kind):
    path = _folder(name, kind)
    return Image.open(path + "tiles.png"), open(path + "metatiles.bin", "rb").read(), [_palette(f"{path}palettes/{i:02d}.pal") for i in range(13)]


def cut(town, box):
    """A part of a map as it looks in the game."""
    layout = next(l for l in json.load(open(SOURCE + "data/layouts/layouts.json"))["layouts"] if l.get("name") == town + "_Layout")
    first, second = _tileset(layout["primary_tileset"], "primary"), _tileset(layout["secondary_tileset"], "secondary")
    colours = first[2][:PALETTES] + second[2][PALETTES:]
    blocks = open(SOURCE + layout["blockdata_filepath"], "rb").read()
    x0, y0, x1, y1 = box
    out = Image.new("RGBA", (x1 - x0, y1 - y0))
    for y in range(y0 // 16, (y1 + 15) // 16):
        for x in range(x0 // 16, (x1 + 15) // 16):
            number = struct.unpack_from("<H", blocks, (y * layout["width"] + x) * 2)[0] & 1023
            _, metas, _ = first if number < METATILES else second
            for i, entry in enumerate(struct.unpack_from("<8H", metas, (number % METATILES if number >= METATILES else number) * 16)):
                sheet, tile = (first[0], entry & 1023) if entry & 1023 < TILES else (second[0], (entry & 1023) - TILES)
                wide = sheet.width // 8
                part = sheet.crop((tile % wide * 8, tile // wide * 8, tile % wide * 8 + 8, tile // wide * 8 + 8))
                part = part.transpose(Image.FLIP_LEFT_RIGHT) if entry & 1024 else part
                part = part.transpose(Image.FLIP_TOP_BOTTOM) if entry & 2048 else part
                for k, value in enumerate(part.get_flattened_data()):
                    at = x * 16 - x0 + i % 2 * 8 + k % 8, y * 16 - y0 + i % 4 // 2 * 8 + k // 8
                    if value & 15 and 0 <= at[0] < out.width and 0 <= at[1] < out.height:
                        out.putpixel(at, colours[entry >> 12][value & 15] + (255,))
    return out


def freed(im, ground):
    """Without the ground around it: everything that looks like it and is connected with the edge."""
    pixels, line, seen = im.load(), [], set()
    line += [(x, y) for x in range(im.width) for y in (0, im.height - 1)] + [(x, y) for y in range(im.height) for x in (0, im.width - 1)]
    while line:
        at = line.pop()
        if at in seen or not (0 <= at[0] < im.width and 0 <= at[1] < im.height) or pixels[at][3] and pixels[at][:3] not in ground:
            continue
        seen.add(at)
        line += [(at[0] + 1, at[1]), (at[0] - 1, at[1]), (at[0], at[1] + 1), (at[0], at[1] - 1)]
    for at in seen:
        pixels[at] = (0, 0, 0, 0)
    return im.crop(im.getbbox())


def building(town, box, ground):
    """`ground` is a part of the map that shows nothing but the ground around the building."""
    colours = {c[:3] for part in ground for c in cut(town, part).get_flattened_data()}
    return freed(cut(town, box), colours)


def beside(*parts, gap=2):
    """All of them on one line."""
    out = Image.new("RGBA", (sum(p.width for p in parts) + gap * (len(parts) - 1), max(p.height for p in parts)))
    x = 0
    for part in parts:
        out.alpha_composite(part, (x, out.height - part.height))
        x += part.width + gap
    return out


def radio():
    """A mast with two dishes, a red lamp and a hut at its foot."""
    im = Image.new("RGBA", (56, 98))
    im.alpha_composite(art.lattice(34, 96, 13, 3), (11, 0))
    draw = ImageDraw.Draw(im)
    dark, mid, light, white = "#2c3240", "#7c8698", "#c4ccd4", "#f0f4f0"
    for x, y, side in ((16, 34, -1), (39, 48, 1)):
        draw.line((28, y, x, y), fill=dark)
        draw.ellipse((x - 5, y - 8, x + 5, y + 8), fill=light, outline=dark)
        draw.ellipse((x - 3 + side, y - 5, x + 3 + side, y + 5), fill=white, outline=mid)
        draw.point((x + side, y), fill=dark)
    draw.rectangle((26, 3, 29, 6), fill="#f0483c", outline="#6c1c20")
    draw.rectangle((10, 78, 45, 96), fill="#98a2b4", outline=dark)
    draw.rectangle((8, 74, 47, 79), fill="#b84c3c", outline="#4c1c20")
    draw.line((10, 75, 45, 75), fill="#e07c5c")
    draw.rectangle((23, 84, 32, 96), fill="#3c4254", outline=dark)
    draw.rectangle((13, 84, 19, 89), fill="#f8e090", outline=dark)
    draw.rectangle((36, 84, 42, 89), fill="#f8e090", outline=dark)
    return im


def main():
    os.makedirs(OUT, exist_ok=True)
    lawn, stones = [(496, 320, 512, 336), (368, 208, 384, 224), (480, 176, 512, 192)], [(256, 240, 320, 256), (560, 160, 592, 224)]
    island, garden = [(208, 48, 256, 80), (82, 72, 104, 90)], [(192, 240, 240, 256), (64, 48 + 192, 80, 256), (240, 176, 256, 192)]
    fruits = [("8c2820", "d04c38", "f4a088"), ("2c4c8c", "4c80d0", "a8ccf4"), ("8c6c18", "e0b830", "fcec98")]
    pictures = {
        "center": building("ViridianCity", (384, 352, 464, 432), lawn),
        "mart": building("ViridianCity", (544, 256, 608, 320), lawn),
        "lab": building("CinnabarIsland", (80, 92, 192, 169), island),
        "dojo": building("SaffronCity", (592, 137, 688, 208), stones),
        "nursery": building("FourIsland", (176, 164, 240, 224), garden),
        "graves": art.crypt(),
        "berries": beside(*[art.fruit_tree(fruit=f, seed=i + 1) for i, f in enumerate(fruits)], gap=-6),
        "shrine": art.torii(),
        "radio": radio(),
    }
    for name, picture in pictures.items():
        picture = picture.crop(picture.getbbox())
        picture.save(OUT + name + ".png")
        print(name, picture.size)


if __name__ == "__main__":
    main()
