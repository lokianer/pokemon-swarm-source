#!/usr/bin/env python3
"""Fetches a short text about every Pokémon from the tables of PokéAPI, German and English of the same edition, what kind it is
("Schatten-Pokémon"), its height and its weight, and writes assets/text/entries.json. After import_assets.py, because of the
regional forms. The texts belong to the games, so the file is not part of the public edition.

    python tools/fetch_entries.py
"""
import json, os, re, sys

import fetch_names

OUT = os.path.dirname(fetch_names.HERE) + "/assets/text/entries.json"
LANGUAGES = {"6": "de", "9": "en"}
MODERN = 23          # from X and Y on names are no longer written in capitals
COUNT = 1025
SPECIES = os.path.dirname(fetch_names.HERE) + "/assets/pokemon/species.json"


def clean(text, language):
    text = text.replace("\u00ad\n", "").replace("\u00ad", "").replace("\f", " ").replace("POKéMON", "Pokémon")
    for odd, usual in (("’", "'"), ("“", '"'), ("”", '"'), ("„", '"'), ("℃", "°"), ("º", "°"), ("°C", "°"), ("−", "-"), ("—", "-")): text = text.replace(odd, usual)
    text = re.sub(r" ?°", " Grad" if language == "de" else " degrees", text)       # the typeface of the game has no such sign
    text = re.sub(r'"([^"]*)"', "“\\1”", " ".join(text.split()))
    return re.sub(r"(?<=[a-zäöüß])- (?!und |oder |sowie |bis )(?=[a-zäöü])", "", text)      # a word that was broken at the end of a line


def kinds():
    """"Schatten-Pokémon" and "Shadow Pokémon", by national number."""
    found = {"de": [""] * COUNT, "en": [""] * COUNT}
    for row in fetch_names.table("pokemon_species_names"):
        if row["local_language_id"] in LANGUAGES and int(row["pokemon_species_id"]) <= COUNT:
            kind = " ".join(row["genus"].replace("’", "'").split())
            if not kind.endswith("Pokémon"): kind += "-Pokémon"      # many German ones stand there without it
            found[LANGUAGES[row["local_language_id"]]][int(row["pokemon_species_id"]) - 1] = kind
    return found


def sizes():
    """Height in tenths of a metre and weight in tenths of a kilogram, for the regional forms as well, in the order of species.json."""
    rows = fetch_names.table("pokemon")
    usual = {int(row["species_id"]): row for row in rows if row["is_default"] == "1"}
    forms = {row["identifier"]: row for row in rows}
    found = []
    for one in json.load(open(SPECIES, encoding="utf-8"))["species"]:
        row = usual[one["number"]] if one["number"] <= COUNT else None
        if row is None:
            name = one["key"].replace("_", "-")
            row = forms.get(name) or forms.get(name + "-standard") or forms.get(name + "-breed") or sys.exit(f"PokéAPI does not know {name}")
        found.append([int(row["height"]), int(row["weight"])])
    return found


def main():
    found = {}
    for row in fetch_names.table("pokemon_species_flavor_text"):
        if row["language_id"] in LANGUAGES:
            found.setdefault(int(row["species_id"]), {}).setdefault(int(row["version_id"]), {})[LANGUAGES[row["language_id"]]] = clean(row["flavor_text"], LANGUAGES[row["language_id"]])
    texts = {"de": [], "en": []}
    for number in range(1, COUNT + 1):
        both = [pair for version, pair in sorted(found[number].items()) if len(pair) == 2 and version >= MODERN] or [pair for pair in found[number].values() if len(pair) == 2]
        best = min(both, key=lambda pair: max(len(pair["de"]), len(pair["en"])))     # the upper screen has little room
        for language in texts: texts[language].append(best[language])
    with open(OUT, "w", encoding="utf-8", newline="\n") as out: json.dump(texts | {"kinds": kinds(), "sizes": [number for pair in sizes() for number in pair]}, out, ensure_ascii=False, indent=0)
    print(f"entries.json: {COUNT} Pokémon, at most {max(len(t) for l in texts.values() for t in l)} letters")


if __name__ == "__main__":
    main()
