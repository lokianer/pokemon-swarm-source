#!/usr/bin/env python3
"""Fills assets/ with everything that is not part of this repository: pictures, music, cries and values of the games.

    python tools/setup_assets.py PATH        PATH: a copy of pokefirered-expansion, see README.md. It is only read
    python tools/setup_assets.py             the same again, the path is kept in tools/places.json

Every step can be run alone, too. If one of them breaks off, the rest is not started.
"""
import json, os, shutil, subprocess, sys, time

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))).replace("\\", "/")
PLACES = HERE + "/tools/places.json"
STEPS = (
    ("German names", ["fetch_names.py"]),
    ("attacks from machines", ["fetch_machines.py"]),
    ("Pokédex texts", ["fetch_entries.py"]),
    ("Pokémon, attacks, items, letters", ["import_assets.py"]),
    ("pictures of the menus", ["import_menu.py"]),
    ("pictures of the older games", ["fetch_retro.py"]),
    ("other forms", ["form_sheets.py"]),
    ("arenas", ["arena_tiles.py"]),
    ("special places", ["draw_places.py"]),
    ("ground of the camp", ["draw_camp.py", "--only", "land"]),
    ("music, sounds, cries", ["render_sound.py"]),
)


def keep(source):
    if not os.path.isdir(source + "/graphics/pokemon"): sys.exit(f"There is no graphics/pokemon in {source}")
    known = json.load(open(PLACES, encoding="utf-8")) if os.path.exists(PLACES) else {}
    with open(PLACES, "w", encoding="utf-8", newline="\n") as out: json.dump(known | {"source": source}, out, indent=1, ensure_ascii=False); out.write("\n")


def main():
    try: import PIL                                                      # noqa: F401
    except ImportError: sys.exit("Pillow is missing: python -m pip install Pillow")
    missing = [program for program in ("ffmpeg", "git", "godot") if not shutil.which(program)]
    if missing: sys.exit(f"Not in the PATH: {', '.join(missing)}")
    if len(sys.argv) > 1: keep(os.path.abspath(sys.argv[1]).replace("\\", "/"))
    for title, (script, *options) in STEPS:
        print(f"--- {title}", flush=True); started = time.time()
        if subprocess.run([sys.executable, f"{HERE}/tools/{script}", *options], cwd=HERE).returncode: sys.exit(f"{script} broke off")
        print(f"    {time.time() - started:.0f} s", flush=True)
    print("--- Godot reads the new files", flush=True)
    for _ in range(2): subprocess.run(["godot", "--headless", "--path", HERE, "--import"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)      # the first one does not know the letters yet
    print("Done. Start the game with: godot --path .")


if __name__ == "__main__":
    main()
