#!/usr/bin/env python3
"""Fetches how the Pokémon looked in the older games from the sprites of PokéAPI and packs them into assets/menu/heroes/retro.pack,
see src/menu/collection/retro_book.gd. Pictures belong to the games, so the file is not part of the public edition.

    python tools/fetch_retro.py            needs git and Pillow
    python tools/fetch_retro.py FOLDER     takes a copy of github.com/PokeAPI/sprites that is there already

The pack: how many pictures there are, for each of them its number, its games as bits and where it ends, then the pictures as WebP
without loss. Two games with the same picture share it. Whoever has only one picture is left out.
"""
import io, os, struct, subprocess, sys, tempfile
from concurrent.futures import ProcessPoolExecutor

from PIL import Image

OUT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + "/assets/menu/heroes/retro.pack"
INSIDE = "sprites/pokemon/versions/"
# In the order of RetroBook.GAMES: the folder and the last number that was in the game.
GAMES = (("generation-i/red-blue/transparent", 151), ("generation-i/yellow/transparent", 151), ("generation-ii/gold/transparent", 251),
    ("generation-ii/silver/transparent", 251), ("generation-ii/crystal/transparent", 251), ("generation-iii/ruby-sapphire", 386),
    ("generation-iii/firered-leafgreen", 386), ("generation-iii/emerald", 386), ("generation-iv/diamond-pearl", 493),
    ("generation-iv/platinum", 493), ("generation-iv/heartgold-soulsilver", 493), ("generation-v/black-white", 493))


def fetch(folder):
    subprocess.run(["git", "clone", "-q", "--depth", "1", "--filter=blob:none", "--sparse", "https://github.com/PokeAPI/sprites.git", folder], check=True)
    subprocess.run(["git", "-C", folder, "sparse-checkout", "set", "--no-cone"] + [f"/{INSIDE}{game}/*.png" for game, _ in GAMES], check=True)


def pictures(job):
    """All different pictures of one number: [its games as bits, the file]."""
    folder, number = job
    found = {}
    for place, (game, last) in enumerate(GAMES):
        path = f"{folder}/{INSIDE}{game}/{number}.png"
        if number > last or not os.path.exists(path): continue
        whole = Image.open(path).convert("RGBA")
        solid = whole.getchannel("A").point(lambda a: 255 if a > 127 else 0)
        if solid.getbbox() is None: continue
        clean = Image.new("RGBA", whole.size)
        clean.paste(whole.convert("RGB"), (0, 0), solid)
        clean = clean.crop(solid.getbbox())
        key = (clean.size, clean.tobytes())
        found[key] = found.get(key, 0) | 1 << place
    if len(found) < 2: return []
    packed = []
    for (size, pixels), games in found.items():
        file = io.BytesIO()
        Image.frombytes("RGBA", size, pixels).save(file, "WEBP", lossless=True, quality=100, method=4)
        packed.append((number, games, file.getvalue(), size))
    return packed


def main():
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as own:
        folder = sys.argv[1] if len(sys.argv) > 1 else own + "/sprites"
        if len(sys.argv) < 2: fetch(folder)
        with ProcessPoolExecutor(6) as pool:
            all_of_them = [one for some in pool.map(pictures, [(folder, number) for number in range(1, GAMES[-1][1] + 1)], chunksize=16) for one in some]
    index, end = b"", 0
    for number, games, file, _ in all_of_them:
        end += len(file)
        index += struct.pack("<HHI", number, games, end)
    with open(OUT, "wb") as out: out.write(struct.pack("<I", len(all_of_them)) + index + b"".join(one[2] for one in all_of_them))
    print(f"retro.pack: {len(all_of_them)} pictures of {len({one[0] for one in all_of_them})} Pokémon, {os.path.getsize(OUT) / 1e6:.2f} MB, "
          f"at most {max(one[3][0] for one in all_of_them)} x {max(one[3][1] for one in all_of_them)}")


if __name__ == "__main__":
    main()
