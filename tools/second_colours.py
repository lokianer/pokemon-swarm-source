"""python tools/second_colours.py: the second colour of all attacks, for those that have reached silver.

Reads assets/effects/types.png and types.json and writes types_second.png: the same pictures in the same places, in other colours.
The turns are noted in types.json as well, because the game turns the colours of rings itself.
Each type turns its colours in its own way, so that fire becomes blue and grass like autumn. What is nearly white stays, and what
is grey gets some colour first. Runs by itself at the end of type_effects.py."""
import colorsys
import json
import os

from PIL import Image

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FOLDER = HERE + "/assets/effects/"
# Degrees around the circle of colours, and the colour that grey gets, None: it stays grey.
TURNS = {
    "normal": (165, 265), "fire": (185, None), "water": (75, None), "electric": (125, None), "grass": (-75, None), "ice": (125, 315),
    "fighting": (205, 215), "poison": (-170, None), "ground": (-38, 0), "flying": (190, 45), "psychic": (-155, None), "bug": (115, None),
    "rock": (235, 275), "ghost": (-115, 150), "dragon": (140, None), "dark": (85, 350), "steel": (185, 40), "fairy": (-135, None),
}
GREY = 0.16  # less colour than this is grey


def turned(pixel: tuple, turn: tuple) -> tuple:
    r, g, b, a = pixel
    if a == 0:
        return pixel
    h, s, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
    if s >= GREY:
        h = (h + turn[0] / 360) % 1.0
    elif turn[1] is not None and v < 0.97:
        h, s = turn[1] / 360, 0.42 * (1.0 - v * 0.55)
    return (*(round(c * 255) for c in colorsys.hsv_to_rgb(h, s, v)), a)


def types_of_moves() -> dict:
    moves = json.load(open(HERE + "/assets/pokemon/species.json", encoding="utf-8"))["moves"]
    return {key: move["type"].lower() for key, move in moves.items()}


def main() -> None:
    sheet = Image.open(FOLDER + "types.png").convert("RGBA")
    data = json.load(open(FOLDER + "types.json", encoding="utf-8"))
    second = sheet.copy()
    known = types_of_moves()
    done = set()
    jobs = [(kind, uses) for kind, uses in data.items() if kind in TURNS] + [(known[move], uses) for move, uses in data["moves"].items() if move in known]
    for kind, uses in jobs:
        seen = {}
        for use in uses.values():
            if not isinstance(use, dict):
                continue  # an icon is part of a picture
            box = (use["x"], use["y"], use["x"] + use["w"] * use["frames"] * use["directions"], use["y"] + use["h"])
            if box in done:
                continue
            done.add(box)
            part = sheet.crop(box)
            pixels = list(part.get_flattened_data())
            for pixel in set(pixels) - seen.keys():
                seen[pixel] = turned(pixel, TURNS[kind])
            part.putdata([seen[pixel] for pixel in pixels])
            second.paste(part, box)
    second.save(FOLDER + "types_second.png", optimize=True)
    path = FOLDER + "types.json"
    lines = [line for line in open(path, encoding="utf-8").read().split("\n") if not line.startswith('"second":')]
    note = {kind: turn[0] for kind, turn in TURNS.items()}
    lines.insert(1, f'"second":{json.dumps(note, separators=(",", ":"))},')
    open(path, "w", encoding="utf-8", newline="\n").write("\n".join(lines))
    print(f"{len(done)} pictures in their second colour")


if __name__ == "__main__":
    main()
