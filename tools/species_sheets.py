"""Part of import_assets.py: the walking pictures of all kinds of Pokémon in one sheet per generation, and their data. The tenth sheet has the regional forms.

assets/pokemon/gen1.png to gen10.png, the same as gen1_shiny.png and so on, species.json with one line per kind.
A strip holds six pictures: down, up, left, two of each. Right is left mirrored, also for the few kinds that have an own
picture for it in the sources.
"""
import json, os
from PIL import Image
import species_source as source

WIDTH = 1920                                                             # ten strips of six pictures with 32 pixels
BABIES = {172, 173, 174, 175, 236, 238, 239, 240, 298, 360, 406, 433, 438, 439, 440, 446, 447, 458, 848}
CRABS = {98, 99}                                                          # Krabby and Kingler walk sideways: their sheet has the side for down, the back for left, the front for right
FLAGS = ("legendary", "mythical", "ultra_beast", "paradox")
POWER = {"MOVE_HIDDEN_POWER": 60}                                         # the sources work it out during the battle, since generation 6 it is always 60
USUAL = {"contact": False, "priority": 0, "strikes": 1, "vary": False, "effect": "hit", "extras": [], "recoil": 0, "drain": 0, "flags": []}  # not written down, MoveRecord knows them
DULL = {"snore", "hidden_power", "secret_power", "natural_gift", "fling", "frustration", "return", "round", "facade", "dream_eater", "echoed_voice", "struggle"}  # nearly everybody can be taught these, or they need something that is not there
EVERYTHING = {132, 235}                                                   # Ditto and Smeargle can copy whatever there is
USELESS = {"fling", "natural_gift", "spit_up"}                            # they need an item to throw, a berry or a swallowed breath
ONLY = {129: "WATER"}                                                     # Magikarp learns next to nothing, so it gets what fits a fish
EASY = {"water_gun", "aqua_jet", "bubble_beam", "whirlpool", "water_pulse", "waterfall", "surf", "aqua_tail", "hydro_pump"}
KEPT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data/attacks/kept.json")  # see keep()
LAST_RESORT = "struggle"                                             # what the games use when there is nothing else


# Attacks this game does without. Nobody learns them, and there is no TM for them.
REMOVED = {"bide", "fake_out", "multi_attack", "crush_grip", "raging_bull", "double_edge", "giga_impact", "hyper_drill", "hyper_fang", "rock_climb", "flail", "guillotine"}


def real_moves(damaging):
    """Moves in the form of the data file. Power 0: the damage follows a rule of its own, such as "half of what is left"."""
    german = source.names("german_moves.txt")
    _, english = source.english()
    return {m: {"title": german.get(m, m), "english": english.get(m, m[5:].replace("_", " ").title()), "type": v["type"], "power": POWER.get(m, 0 if v["power"] == 1 else v["power"]), "category": v["category"], "use": v["use"],
        "pp": v["pp"], "accuracy": v["accuracy"], "target": v["target"], **{k: v[k] for k, usual in USUAL.items() if v[k] != usual}} for m, v in damaging.items() if m[5:].lower() not in REMOVED}


def lessons(out):
    """What fetch_lessons.py has found."""
    if not os.path.exists(out + "pokemon/lessons.json"): raise SystemExit("assets/pokemon/lessons.json is missing: python tools/fetch_lessons.py")
    with open(out + "pokemon/lessons.json", encoding="utf-8") as f: return json.load(f)


def learn(found, moves, lines):
    """Puts the attacks that every kind learns by level into its line. Who learns none has those of the stage before, otherwise
    one that it can be taught (see names_and_lessons), otherwise the last resort."""
    def name(line): return line["key"] if "region" in line else str(line["number"])
    own = {line["number"]: [[l, m] for l, m in found[name(line)]["level"] if m in moves and m not in USELESS] for line in lines}
    for line in lines:
        n = line["number"]; line["borrowed"] = not own[n]; line["moves"] = own[n] or own.get(line["from"]) or [[1, LAST_RESORT]]


def step(power):
    """Level from which somebody who can learn a lot is offered an attack with this power."""
    return 1 if power <= 45 else 10 if power <= 60 else 20 if power <= 80 else 30 if power <= 100 else 40


def taught(kind, moves, possible, count=6):
    """[level, move] of the attacks that a kind can only be taught in the games. AttackBook uses them for those who learn too little by
    themselves. Its own types come first and no type comes twice before each had its turn. The weaker ones are there from the start."""
    if kind["number"] in EVERYTHING: return sorted([step(moves[m]["power"]), m] for m in moves if moves[m]["power"] and m not in DULL)
    if kind["number"] in ONLY: return sorted([step(moves[m]["power"]), m] for m in moves if moves[m]["power"] and moves[m]["type"] == ONLY[kind["number"]] and m in EASY)
    own = {m for _, m in kind["moves"]}; free = [m for m in moves if m in possible and m not in own and moves[m]["power"] and m not in DULL]; found = []
    while free and len(found) < count:
        seen = [moves[m]["type"] for m in found]
        best = min(free, key=lambda m: (seen.count(moves[m]["type"]), moves[m]["type"] not in kind["types"], moves[m]["type"] != "NORMAL", abs(moves[m]["power"] - 60), m)); free.remove(best); found.append(best)
    return sorted([1 if moves[m]["power"] <= 60 else 14, m] for m in found)


def from_machines(out):
    """Keys of all attacks that fetch_machines.py has found. Most of them are learned by level as well."""
    if not os.path.exists(out + "pokemon/machines.json"): raise SystemExit("assets/pokemon/machines.json is missing: python tools/fetch_machines.py")
    with open(out + "pokemon/machines.json", encoding="utf-8") as f: return json.load(f)["moves"]


def names_and_lessons(moves, lines, found):
    """Puts the English names and what they can be taught into the lines of all kinds. Attacks that only come from machines are not taught."""
    levelled = {m for line in lines for _, m in line["moves"]}; moves = {m: v for m, v in moves.items() if m in levelled}
    english, _ = source.english(); kinds, _ = source.load()
    for line in lines:
        line["abilities"] = kinds[line["number"]]["abilities"]
        if "region" not in line: line["english"] = english[line["number"]]
        elif "%s" in line["english"]: line["english"] %= english[line["national"]]
        line["taught"] = taught(line, moves, found[line["key"] if "region" in line else str(line["number"])]["other"])
        if line["moves"] == [[1, LAST_RESORT]] and line["taught"] and line["number"] not in EVERYTHING:  # Abra only learns to flee by itself
            line["moves"] = [[1, min(line["taught"], key=lambda one: (moves[one[1]]["type"] not in line["types"], one[0], moves[one[1]]["power"]))[1]]]
    keep(lines)


def keep(lines):
    """Attacks that some kinds have in this game although they learn them in no other way, or at another level. Chosen by hand."""
    with open(KEPT, encoding="utf-8") as f: kept = json.load(f)
    for line in lines:
        own = kept.get(line["key"], {})
        if own:
            line["moves"] = sorted([one for one in line["moves"] if one[1] not in own] + [[level, m] for m, level in own.items()], key=lambda one: one[0])
            line["taught"] = [one for one in line["taught"] if one[1] not in own]


def usual_moves(moves, lines, count=4):
    """For every type the moves that most kinds learn, with the level that is usual for them. Who knows too little gets these."""
    levels, table = {}, {}
    for line in lines:
        first = {}
        for level, key in [] if line["borrowed"] or "region" in line else line["moves"]: first.setdefault(key, max(1, level))
        for key, level in first.items(): levels.setdefault(key, []).append(level)
    for kind in sorted({m["type"] for m in moves.values()}):
        keys = sorted((k for k in levels if moves[k]["type"] == kind and moves[k]["power"]), key=lambda k: (-len(levels[k]), k))[:count]
        table[kind] = sorted([sorted(levels[k])[len(levels[k]) // 2], k] for k in keys)
    return table


def write(out, generations, moves, lines):
    def row(value): return json.dumps(value, ensure_ascii=False, separators=(",", ":"))
    with open(out + "pokemon/species.json", "w", encoding="utf-8", newline="\n") as f:
        f.write('{"generations":' + row(generations) + ',\n"moves":{\n' + ",\n".join(f"{row(m)}:{row(v)}" for m, v in moves.items()) + '\n},\n"usual_moves":' + row(usual_moves(moves, lines)) + ',\n"species":[\n' + ",\n".join(map(row, lines)) + "\n]}\n")


def needed(moves, lines, out):
    """Only the attacks that somebody can have."""
    used = {m for line in lines for _, m in line["moves"]} | set(from_machines(out)); return {m: moves[m] for m in sorted(used) if m in moves}


def refresh_moves(out):
    """Only the values of the moves, the English names and what can be taught anew. Pictures and everything else stay as they are."""
    with open(out + "pokemon/species.json", encoding="utf-8") as f: data = json.load(f)
    fresh = {m[5:].lower(): v for m, v in real_moves(source.moves()).items()}; found = lessons(out); learn(found, fresh, data["species"])
    data["moves"] = needed(fresh, data["species"], out); names_and_lessons(data["moves"], data["species"], found); write(out, data["generations"], data["moves"], data["species"]); print(len(data["moves"]), "moves")


def place(kinds, sides):
    """Where each strip lies: small ones in rows of ten, below them the large ones in rows of five."""
    at, height, columns = {}, 0, 0
    for side in (32, 64):
        x = 0
        for n in (n for n in kinds if sides[n] == side):
            if x == 0: height += side
            at[n] = (x, height - side); x = (x + side * 6) % WIDTH
    return at, height


def build(picture, save, out):
    """picture(file, palette, what) reads one picture of the sources, save(picture, name) writes one into assets."""
    kinds, damaging = source.load(); moves = {m[5:].lower(): v for m, v in real_moves(damaging).items()}; lines = []
    for generation, last in enumerate(source.GENERATIONS, 1):
        group = {n: k for n, k in sorted(kinds.items()) if k["generation"] == generation}; strips = {}
        for n, k in group.items():
            for shiny in (False, True):
                im = picture(k["sheet"], k["shiny" if shiny else "palette"], None); side = im.height
                if side not in (32, 64) or im.width < side * 6: raise ValueError(f"{k['sheet']} has an unknown size: {im.size}")
                strips[n, shiny] = strip = Image.new("RGBA", (side * 6, side))
                for i, j in enumerate((6, 7, 4, 5, 0, 1) if n in CRABS else range(6)): strip.paste(im.crop((j * side, 0, j * side + side, side)), (i * side, 0))
        at, height = place(group, {n: strips[n, False].height for n in group})
        for shiny in (False, True):
            sheet = Image.new("RGBA", (WIDTH, height))
            for n in group: sheet.paste(strips[n, shiny], at[n])
            save(sheet, f"pokemon/gen{generation}{'_shiny' if shiny else ''}.png")
        for n, k in group.items():
            side = strips[n, False].height; front = Image.new("RGBA", (side, side))
            for i in (0, 1): front.alpha_composite(strips[n, False].crop((i * side, 0, i * side + side, side)))
            box = front.getbbox()
            lines.append({"number": n, "key": k["key"], "title": k["title"], "generation": generation, "types": k["types"], "stats": k["stats"], "stage": k["stage"], "hatches": k["stage"] == 1, "flags": (["baby"] if n in BABIES else []) + [f for f in FLAGS if k[f]],
                "from": k["from"] or None, "evolutions": k["evolutions"], "catch_rate": k["catch_rate"], "experience": k["experience"], "moves": [], "borrowed": False, "at": at[n], "side": side, "body": [box[0], box[1], box[2] - box[0], box[3] - box[1]], **({f: k[f] for f in ("national", "region", "since", "english")} if "region" in k else {})})
        print(f"generation {generation}: {len(group)} kinds, sheet {WIDTH}x{height}")
    found = lessons(out); learn(found, moves, lines); used = needed(moves, lines, out); names_and_lessons(used, lines, found); write(out, source.GENERATIONS, used, lines)
    print(len(lines), "kinds,", len(used), "moves,", sum(l["borrowed"] for l in lines), "kinds with borrowed moves:", ", ".join(l["title"] for l in lines if l["borrowed"]))
    return kinds
