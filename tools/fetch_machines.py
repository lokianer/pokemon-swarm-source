#!/usr/bin/env python3
"""Fetches which attacks each kind of Pokémon can learn from a machine (TM, HM and TR of all games) from the tables of PokéAPI and
writes assets/pokemon/machines.json. It is needed once, before import_assets.py, which adds the values of these attacks.

    python tools/fetch_machines.py

{"moves": [keys of all attacks that do damage], "kinds": {"4" or "vulpix_alola": [places in moves]}}. A kind without any is not there.
"""
import json, os
from fetch_names import HERE, table

OUT = os.path.dirname(HERE) + "/assets/pokemon/machines.json"
MACHINE, STATUS = "4", "1"                                                # how it is learned, and attacks that do no damage
REGIONS = ("-alola", "-galar", "-hisui", "-paldea")
NOT_A_KIND = ("-totem", "-cap", "-zen")                                   # the same region, but no kind of its own here
# They need something that is not in this game: a berry, an item to throw, sleep.
USELESS = {"natural-gift", "fling", "snore", "dream-eater"}


def name_of(row):
    """National number of the usual form, "vulpix_alola" for a regional one, None for everything else."""
    name = row["identifier"]
    if row["is_default"] == "1": return row["species_id"]
    if not any(region in name for region in REGIONS) or any(part in name for part in NOT_A_KIND): return None
    return name.removesuffix("-standard").removesuffix("-breed").replace("-", "_")


def main():
    attacks = {row["id"]: row["identifier"].replace("-", "_") for row in table("moves") if row["damage_class_id"] != STATUS and row["identifier"] not in USELESS}
    names = {row["id"]: name_of(row) for row in table("pokemon")}; learned = {}
    for row in table("pokemon_moves"):
        if row["pokemon_move_method_id"] == MACHINE and row["move_id"] in attacks and names[row["pokemon_id"]]: learned.setdefault(names[row["pokemon_id"]], set()).add(attacks[row["move_id"]])
    moves = sorted(set().union(*learned.values())); at = {move: i for i, move in enumerate(moves)}
    lines = [f'"{name}":{json.dumps(sorted(at[move] for move in learned[name]), separators=(",", ":"))}' for name in sorted(learned, key=lambda n: (not n.isdigit(), int(n) if n.isdigit() else 0, n))]
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8", newline="\n") as out: out.write('{"moves":' + json.dumps(moves, separators=(",", ":")) + ',\n"kinds":{\n' + ",\n".join(lines) + "\n}}\n")
    print(f"machines.json: {len(moves)} attacks, {len(learned)} kinds")


if __name__ == "__main__":
    main()
