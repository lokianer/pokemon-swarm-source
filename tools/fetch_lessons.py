#!/usr/bin/env python3
"""Fetches which attacks each kind of Pokémon learns, by level and in any other way, from the tables of PokéAPI and writes
assets/pokemon/lessons.json. It is needed once, before import_assets.py, which leaves out what does no damage.

    python tools/fetch_lessons.py

{"4" or "vulpix_alola": {"level": [[1, "scratch"], ...], "other": ["dig", ...]}}. All main games count. The level is that of the newest one
where the kind learns the attack by level, and what the newest game has comes first among those with the same level.
"""
import json, os
from fetch_machines import name_of
from fetch_names import HERE, table

OUT = os.path.dirname(HERE) + "/assets/pokemon/lessons.json"
LEVEL = "1"                                                               # how it is learned
# Games with rules of their own, and the first ones in Japan. They only count for a kind that is in no other.
ASIDE = {"colosseum", "xd", "lets-go-pikachu-lets-go-eevee", "legends-arceus", "legends-za", "mega-dimension", "champions", "red-green-japan", "blue-japan"}
SPELLED = {"vice_grip": "vise_grip"}


def by_level(games, order, aside):
    """[level, move] of one kind out of {game: [(level, move)]}, the newest game first."""
    used = [g for g in games if g not in aside] or list(games); found = {}
    for game in sorted(used, key=order.get, reverse=True):
        lowest = {}
        for level, move in games[game]: lowest[move] = min(level, lowest.get(move, 100))
        for move, level in lowest.items(): found.setdefault(move, max(1, level))
    return sorted(([level, move] for move, level in found.items()), key=lambda one: one[0])


def main():
    moves = {row["id"]: row["identifier"].replace("-", "_") for row in table("moves")}; moves = {i: SPELLED.get(m, m) for i, m in moves.items()}
    games = table("version_groups"); order = {row["id"]: int(row["order"]) for row in games}; aside = {row["id"] for row in games if row["identifier"] in ASIDE}
    names = {row["id"]: name_of(row) for row in table("pokemon")}; levels, others = {}, {}
    for row in table("pokemon_moves"):
        name, move = names[row["pokemon_id"]], moves[row["move_id"]]
        if not name: continue
        if row["pokemon_move_method_id"] == LEVEL: levels.setdefault(name, {}).setdefault(row["version_group_id"], []).append((int(row["level"]), move))
        else: others.setdefault(name, set()).add(move)
    lines = []
    for name in sorted({*levels, *others}, key=lambda n: (not n.isdigit(), int(n) if n.isdigit() else 0, n)):
        own = by_level(levels.get(name, {}), order, aside); known = {move for _, move in own}
        lines.append(f'"{name}":' + json.dumps({"level": own, "other": sorted(others.get(name, set()) - known)}, separators=(",", ":")))
    with open(OUT, "w", encoding="utf-8", newline="\n") as out: out.write("{\n" + ",\n".join(lines) + "\n}\n")
    print(f"lessons.json: {len(lines)} kinds")


if __name__ == "__main__":
    main()
