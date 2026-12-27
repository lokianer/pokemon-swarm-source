#!/usr/bin/env python3
"""Fetches the German names of all Pokémon and attacks from the tables of PokéAPI and writes tools/german_names.txt and
tools/german_moves.txt. They are needed once, before import_assets.py. The English names stand in the sources themselves.

    python tools/fetch_names.py
"""
import csv, io, os, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
TABLES = "https://raw.githubusercontent.com/PokeAPI/pokeapi/master/data/v2/csv/"
GERMAN = "6"
# The names of the first games, where PokéAPI has the newer ones or none.
FIRST_GAMES = {"MOVE_PECK": "Schnabel", "MOVE_POUND": "Pfund", "MOVE_VISE_GRIP": "Klammer"}


def table(name):
    request = urllib.request.Request(TABLES + name + ".csv", headers={"User-Agent": "asset-setup"})
    with urllib.request.urlopen(request, timeout=60) as answer: return list(csv.DictReader(io.StringIO(answer.read().decode("utf-8"))))


def write(file, lines):
    with open(HERE + "/" + file, "w", encoding="utf-8", newline="\n") as out: out.write("\n".join(lines) + "\n")
    print(f"{file}: {len(lines)} names")


def main():
    names = {int(row["pokemon_species_id"]): row["name"] for row in table("pokemon_species_names") if row["local_language_id"] == GERMAN}
    write("german_names.txt", [f"{number} {names[number]}" for number in sorted(names)])
    keys = {row["id"]: "MOVE_" + row["identifier"].upper().replace("-", "_") for row in table("moves")}
    moves = {keys[row["move_id"]]: row["name"] for row in table("move_names") if row["local_language_id"] == GERMAN} | FIRST_GAMES
    write("german_moves.txt", [f"{key} {moves[key]}" for key in sorted(moves)])


if __name__ == "__main__":
    main()
