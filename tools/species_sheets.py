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
EVERYTHING = 132                                                          # Ditto can copy whatever there is
ONLY = {129: "WATER"}                                                     # Magikarp learns next to nothing, so it gets what fits a fish
EASY = {"water_gun", "aqua_jet", "bubble_beam", "whirlpool", "water_pulse", "waterfall", "surf", "aqua_tail", "hydro_pump"}
LAST_RESORT = "MOVE_STRUGGLE"                                             # what the games use when there is nothing else


# Attacks this game does without. Nobody learns them, and there is no TM for them.
REMOVED = {"bide", "fake_out", "multi_attack", "crush_grip", "raging_bull", "double_edge", "giga_impact", "hyper_drill", "hyper_fang", "rock_climb", "flail", "guillotine"}


def real_moves(damaging):
    """Moves in the form of the data file. Power 0: the damage follows a rule of its own, such as "half of what is left"."""
    german = source.names("german_moves.txt")
    _, english = source.english()
    return {m: {"title": german.get(m, m), "english": english.get(m, m), "type": v["type"], "power": POWER.get(m, 0 if v["power"] == 1 else v["power"]), "category": v["category"], "use": v["use"],
        "pp": v["pp"], "accuracy": v["accuracy"], "target": v["target"], **{k: v[k] for k, usual in USUAL.items() if v[k] != usual}} for m, v in damaging.items() if m[5:].lower() not in REMOVED}


def attacks(kinds, moves, n):
    """(level-up moves, whether they are borrowed). Who has no attack with a real power gets the ones of the stage before,
    otherwise the first one of the stage after, otherwise the last resort."""
    def usable(k): return [(l, m) for l, m in kinds[k]["moves"] if moves[m]["power"]]
    own = kinds[n]["moves"]
    if usable(n): return own, False
    before, after = kinds[n]["from"], [e["into"] for e in kinds[n]["evolutions"]]
    found = usable(before) if before else []
    if not found and after: found = [(1, m) for _, m in usable(after[0])[:1]]
    return sorted(own + (found or [(1, LAST_RESORT)]), key=lambda x: x[0]), True


def step(power):
    """Level from which somebody who can learn a lot is offered an attack with this power."""
    return 1 if power <= 45 else 10 if power <= 60 else 20 if power <= 80 else 30 if power <= 100 else 40


def taught(kind, moves, possible, count=6):
    """[level, move] of the attacks that a kind can only be taught in the games. AttackBook uses them for those who learn too little by
    themselves. Its own types come first and no type comes twice before each had its turn. The weaker ones are there from the start."""
    if kind["number"] == EVERYTHING: return sorted([step(moves[m]["power"]), m] for m in moves if moves[m]["power"] and m not in DULL)
    if kind["number"] in ONLY: return sorted([step(moves[m]["power"]), m] for m in moves if moves[m]["power"] and moves[m]["type"] == ONLY[kind["number"]] and m in EASY)
    own = {m for _, m in kind["moves"]}; free = [m for m in moves if "MOVE_" + m.upper() in possible and m not in own and moves[m]["power"] and m not in DULL]; found = []
    while free and len(found) < count:
        seen = [moves[m]["type"] for m in found]
        best = min(free, key=lambda m: (seen.count(moves[m]["type"]), moves[m]["type"] not in kind["types"], moves[m]["type"] != "NORMAL", abs(moves[m]["power"] - 60), m)); free.remove(best); found.append(best)
    return sorted([1 if moves[m]["power"] <= 60 else 14, m] for m in found)


def from_machines(out):
    """Keys of all attacks that fetch_machines.py has found. Most of them are learned by level as well."""
    if not os.path.exists(out + "pokemon/machines.json"): raise SystemExit("assets/pokemon/machines.json is missing: python tools/fetch_machines.py")
    with open(out + "pokemon/machines.json", encoding="utf-8") as f: return json.load(f)["moves"]


def names_and_lessons(moves, lines):
    """Puts the English names and what they can be taught into the lines of all kinds. Attacks that only come from machines are not taught."""
    levelled = {m for line in lines for _, m in line["moves"]}; moves = {m: v for m, v in moves.items() if m in levelled}
    english, _ = source.english(); learnable = source.learnables(); kinds, _ = source.load()
    for line in lines:
        line["abilities"] = kinds[line["number"]]["abilities"]
        if "region" not in line: line["english"] = english[line["number"]]
        elif "%s" in line["english"]: line["english"] %= english[line["national"]]
        line["taught"] = taught(line, moves, learnable(line["key"]))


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


def refresh_moves(out):
    """Only the values of the moves, the English names and what can be taught anew. Pictures and everything else stay as they are."""
    with open(out + "pokemon/species.json", encoding="utf-8") as f: data = json.load(f)
    fresh = {m[5:].lower(): v for m, v in real_moves(source.moves()).items()}; data["moves"] = {m: fresh[m] for m in sorted({*data["moves"], *from_machines(out)}) if m in fresh}
    for line in data["species"]:
        line["moves"] = [m for m in line["moves"] if m[1] not in REMOVED]
        if not line["moves"]: raise SystemExit(f"{line['title']} has no attack left")
    names_and_lessons(data["moves"], data["species"]); write(out, data["generations"], data["moves"], data["species"]); print(len(data["moves"]), "moves")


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
    kinds, damaging = source.load(); moves = real_moves(damaging); lines, needed = [], set()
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
            side = strips[n, False].height; front = Image.new("RGBA", (side, side)); own, borrowed = attacks(kinds, moves, n); needed |= {m for _, m in own}
            for i in (0, 1): front.alpha_composite(strips[n, False].crop((i * side, 0, i * side + side, side)))
            box = front.getbbox()
            lines.append({"number": n, "key": k["key"], "title": k["title"], "generation": generation, "types": k["types"], "stats": k["stats"], "stage": k["stage"], "hatches": k["stage"] == 1, "flags": (["baby"] if n in BABIES else []) + [f for f in FLAGS if k[f]],
                "from": k["from"] or None, "evolutions": k["evolutions"], "catch_rate": k["catch_rate"], "experience": k["experience"], "moves": [[l, m[5:].lower()] for l, m in own], "borrowed": borrowed, "at": at[n], "side": side, "body": [box[0], box[1], box[2] - box[0], box[3] - box[1]], **({f: k[f] for f in ("national", "region", "since", "english")} if "region" in k else {})})
        print(f"generation {generation}: {len(group)} kinds, sheet {WIDTH}x{height}")
    needed |= {"MOVE_" + m.upper() for m in from_machines(out)} & set(moves); used = {m[5:].lower(): moves[m] for m in sorted(needed)}; names_and_lessons(used, lines); write(out, source.GENERATIONS, used, lines)
    print(len(lines), "kinds,", len(needed), "moves,", sum(l["borrowed"] for l in lines), "kinds with borrowed moves:", ", ".join(l["title"] for l in lines if l["borrowed"]))
    return kinds
