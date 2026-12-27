#!/usr/bin/env python3
"""Takes the pictures of the menus out of the sources, which are only read, and writes them to assets/menu/.

    python tools/import_menu.py                    everything the menus use
    python tools/import_menu.py --source PATH      another copy of the sources

heroes/gen1.tres    to gen9.tres: the battle pictures of all kinds, read by src/menu/collection/hero_book.gd. A picture is a PNG
                    file with two frames of 64 x 64 side by side, taken apart: its colours are there twice, normal and shiny.
heroes/unknown.tres the picture with the question mark, for a number that has none

Every run also refreshes the table in CREDITS.md.
"""
import argparse, base64, os, struct, sys, zlib
sys.dont_write_bytecode = True

from PIL import Image
import import_assets, species_source

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))).replace("\\", "/")
OUT = HERE + "/assets/menu/"
FRAME = 64
UNKNOWN = "graphics/pokemon/question_mark/circled/"
used = import_assets.used


def chunk(kind, data):
    return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))


HEAD = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", FRAME * 2, FRAME, 8, 3, 0, 0, 0))
MIDDLE = chunk(b"tRNS", b"\0")                                           # colour 0 is transparent
TAIL = chunk(b"IEND", b"")


def smallest(data):
    """Packed in the way that turns out best."""
    packed = []
    for strategy in range(5):
        for memory in (8, 9): c = zlib.compressobj(9, zlib.DEFLATED, 15, memory, strategy); packed.append(c.compress(data) + c.flush())
    return min(packed, key=len)


def palette(rel):
    """Always 16 colours, so that every palette has the same length."""
    found = import_assets.colours(rel); return bytes(c for rgb in (found + [(0, 0, 0)] * 16)[:16] for c in rgb)


def hero(front, normal, shiny):
    """(colours, shiny colours, picture, body). Who has only one frame stands still in the second one."""
    im = Image.open(import_assets.src(front)); im.load(); im = im.point([v & 15 for v in range(256)])
    if im.size not in ((FRAME, FRAME), (FRAME, FRAME * 2)): raise ValueError(f"{front} has an unknown size: {im.size}")
    both = Image.new("P", (FRAME * 2, FRAME)); both.paste(im.crop((0, 0, FRAME, FRAME)), (0, 0)); both.paste(im.crop((0, im.height - FRAME, FRAME, im.height)), (FRAME, 0))
    numbers = both.tobytes(); rows = b"".join(b"\0" + numbers[y * FRAME * 2:(y + 1) * FRAME * 2] for y in range(FRAME))
    box = Image.frombytes("L", (FRAME, FRAME), b"".join(numbers[y * FRAME * 2:y * FRAME * 2 + FRAME] for y in range(FRAME))).getbbox()
    return chunk(b"PLTE", palette(normal)), chunk(b"PLTE", palette(shiny)), chunk(b"IDAT", smallest(rows)), [box[0], box[1], box[2] - box[0], box[3] - box[1]]


def resource(rel, first, heroes):
    """One file for the engine. In the finished app it is stored in its short binary form."""
    pieces, starts, bodies = b"", [0], []
    for normal, shiny, image, body in heroes: pieces += normal + shiny + image; starts.append(len(pieces)); bodies += body
    def raw(data): return f'PackedByteArray("{base64.b64encode(data).decode()}")'
    os.makedirs(os.path.dirname(OUT + rel), exist_ok=True)
    with open(OUT + rel, "w", encoding="utf-8", newline="\n") as f:
        f.write('[gd_resource type="Resource" script_class="HeroSheet" load_steps=2 format=4]\n\n[ext_resource type="Script" path="res://src/menu/collection/hero_sheet.gd" id="1"]\n\n[resource]\nscript = ExtResource("1")\n'
            f"first = {first}\nhead = {raw(HEAD)}\nmiddle = {raw(MIDDLE)}\ntail = {raw(TAIL)}\npieces = {raw(pieces)}\nstarts = PackedInt32Array({', '.join(map(str, starts))})\nbodies = {raw(bytes(bodies))}\n")
    print(f"{rel}: {len(heroes)} pictures, {len(pieces) / 1024:.0f} kB")


def heroes():
    kinds, _ = species_source.load(); missing = []; first = 1; none = (UNKNOWN + "anim_front.png", UNKNOWN + "normal.pal", UNKNOWN + "shiny.pal")
    for generation, last in enumerate(species_source.GENERATIONS, 1):
        sheet = []
        for n in range(first, last + 1):
            files = [kinds[n][part] for part in ("front", "front_palette", "front_shiny")]
            if not all(os.path.exists(import_assets.src(f)) for f in files): missing.append(kinds[n]["key"]); files = none
            sheet.append(hero(*files))
        resource(f"heroes/gen{generation}.tres", first, sheet); first = last + 1
    resource("heroes/unknown.tres", 0, [hero(*none)])
    print("without a picture of their own:", ", ".join(missing) or "nobody")
    used.append(("Große Bilder der Pokémon", "graphics/pokemon/*/anim_front.png oder front.png mit normal.pal und shiny.pal (1025 Arten und 57 Regionalformen)")); used.append(("Große Bilder der Pokémon", none[0]))


def main():
    q = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); q.add_argument("--source", default=import_assets.SOURCE); o = q.parse_args()
    import_assets.SOURCE = species_source.source = o.source.replace("\\", "/").rstrip("/")
    if not os.path.isdir(import_assets.src("graphics/pokemon")): sys.exit(f"No sources found in {import_assets.SOURCE}")
    heroes()
    import_assets.credits()


if __name__ == "__main__":
    main()
