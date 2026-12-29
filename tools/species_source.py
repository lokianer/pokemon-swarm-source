#!/usr/bin/env python3
"""Reads all kinds of Pokémon out of the C sources of the sources: values, types, evolutions, attacks and where their walking pictures are.

    python tools/species_source.py              prints a summary and everything that does not add up
    python tools/species_source.py --check ROM  compares the German names with a German FireRed (Pokémon 1 to 386, moves 1 to 354)

Used by import_assets.py. The sources are only read. No C compiler is involved: directives and macros are worked out
here, as far as these files need it.
"""
import json, os, re, sys
import places

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))).replace("\\", "/")
GENERATIONS = (151, 251, 386, 493, 649, 721, 809, 905, 1025, 1082)      # last number of each. The tenth one is not in the games: the regional forms, which are kinds of their own here
# In the order of their numbers from 1026 on. New ones go to the end, because saved games know the numbers.
REGIONAL = [f"{n}_ALOLA" for n in "RATTATA RATICATE RAICHU SANDSHREW SANDSLASH VULPIX NINETALES DIGLETT DUGTRIO MEOWTH PERSIAN GEODUDE GRAVELER GOLEM GRIMER MUK EXEGGUTOR MAROWAK".split()] + \
    [f"{n}_GALAR" for n in "MEOWTH PONYTA RAPIDASH SLOWPOKE SLOWBRO SLOWKING FARFETCHD WEEZING MR_MIME ARTICUNO ZAPDOS MOLTRES CORSOLA ZIGZAGOON LINOONE DARUMAKA".split()] + ["DARMANITAN_GALAR_STANDARD", "YAMASK_GALAR", "STUNFISK_GALAR"] + \
    [f"{n}_HISUI" for n in "GROWLITHE ARCANINE VOLTORB ELECTRODE TYPHLOSION QWILFISH SNEASEL SAMUROTT LILLIGANT ZORUA ZOROARK BRAVIARY SLIGGOO GOODRA AVALUGG DECIDUEYE".split()] + ["WOOPER_PALDEA", "TAUROS_PALDEA_COMBAT", "TAUROS_PALDEA_BLAZE", "TAUROS_PALDEA_AQUA"]
REGIONS = {"alola": ("Alola-%s", "Alolan %s"), "galar": ("Galar-%s", "Galarian %s"), "hisui": ("Hisui-%s", "Hisuian %s"), "paldea": ("Paldea-%s", "Paldean %s")}
REGIONAL_NAMES = {"TAUROS_PALDEA_BLAZE": ("Flammen-%s", "Blaze %s"), "TAUROS_PALDEA_AQUA": ("Fluten-%s", "Aqua %s")}
TYPES = "NORMAL FIRE WATER ELECTRIC GRASS ICE FIGHTING POISON GROUND FLYING PSYCHIC BUG ROCK GHOST DRAGON DARK STEEL FAIRY".split()
KNOWN = {"TRUE": "1", "FALSE": "0", "P_GBA_STYLE_SPECIES_GFX": "0", "GEN_LATEST": "9", **{f"GEN_{i}": str(i) for i in range(1, 10)}}
NOT_IN_THE_SOURCES = ((808, 809, "candy", None), (156, 157, "level", 36))  # Meltan becomes Melmetal with candy from another game. Quilava has only its regional form there
# What a move does to its target besides the damage, in words a game can use. Everything else is left out.
EXTRAS = {"BURN": "burn", "POISON": "poison", "TOXIC": "poison", "DIRE_CLAW": "poison", "FREEZE_OR_FROSTBITE": "freeze", "PARALYSIS": "paralysis", "FLINCH": "flinch", "CONFUSION": "confusion", "SLEEP": "sleep", "WRAP": "hold",
    "SPD_MINUS_1": "slow", "SPD_MINUS_2": "slow", "SYRUP_BOMB": "slow", "DEF_MINUS_1": "soft", "DEF_MINUS_2": "soft", "SP_DEF_MINUS_1": "soft", "SP_DEF_MINUS_2": "soft", "TRI_ATTACK": "any"}
MOVE_TARGETS = {"BOTH": "foes", "FOES_AND_ALLY": "all", "RANDOM": "random"}  # everything else: one
MOVE_FLAGS = ("sound", "pulse", "wind", "slicing", "biting", "punching", "ballistic")
source = places.SOURCE


def read(rel):
    text = open(source + "/" + rel, encoding="utf-8").read().replace("\r", "").replace("\\\n", " ")
    return re.sub(r"//[^\n]*", "", re.sub(r"/\*.*?\*/", " ", text, flags=re.S))


def choose(text):
    """The branch of "condition ? this : that" that counts, as text."""
    text = text.strip()
    while text.startswith("(") and closing(text, 0) == len(text) - 1: text = text[1:-1].strip()
    depth, q, nested = 0, None, 0
    for i, ch in enumerate(text):
        if ch in "([{": depth += 1
        elif ch in ")]}": depth -= 1
        elif depth == 0 and ch == "?":
            if q is None: q = i
            else: nested += 1
        elif depth == 0 and ch == ":" and q is not None:
            if nested == 0: return choose(text[q + 1:i]) if value(text[:q]) else choose(text[i + 1:])
            nested -= 1
    return text


def value(text):
    """Number of a C expression. Settings always count as the newest generation, switches as on."""
    text = re.sub(r"\b[A-Za-z_]\w*\b", lambda m: KNOWN.get(m.group(), "9" if "UPDATED" in m.group() or "CONFIG" in m.group() else "1"), choose(text))
    return eval(re.sub(r"!(?!=)", " not ", text.replace("||", " or ").replace("&&", " and ")).strip() or "0", {"__builtins__": {}})


def lines(text):
    """Leaves out what #if does not let through; collects the macros of the file."""
    out, open_ifs, macros = [], [], {}
    for line in text.split("\n"):
        m = re.match(r"\s*#\s*(\w+)\s*(.*)", line)
        if not m:
            if all(open_ifs): out.append(line)
            continue
        word, rest = m.groups()
        if word in ("if", "ifdef", "ifndef"): open_ifs.append(word != "if" or bool(value(rest)))
        elif word == "else": open_ifs[-1] = not open_ifs[-1]
        elif word == "elif": open_ifs[-1] = not open_ifs[-1] and bool(value(rest))
        elif word == "endif": open_ifs.pop()
        elif word == "define" and all(open_ifs):
            d = re.match(r"(\w+)(\(([^)]*)\))?\s*(.*)", rest); macros[d.group(1)] = ([p.strip() for p in d.group(3).split(",")] if d.group(2) else None, d.group(4))
    return "\n".join(out), macros


def closing(text, i):
    """Index of the bracket that belongs to the one at i."""
    depth, quoted = 0, False
    for j in range(i, len(text)):
        c = text[j]
        if c == '"' and text[j - 1] != "\\": quoted = not quoted
        if quoted: continue
        if c in "({[": depth += 1
        elif c in ")}]":
            depth -= 1
            if depth == 0: return j
    raise ValueError("bracket without an end: " + text[i:i + 60])


def split(text, most=0):
    """Parts between the commas that are not inside of brackets, or only the first `most` of them."""
    parts, depth, quoted, start = [], 0, False, 0
    for i, c in enumerate(text):
        if c == '"' and text[i - 1:i] != "\\": quoted = not quoted
        elif quoted: continue
        elif c in "({[": depth += 1
        elif c in ")}]":
            if depth == 0: text = text[:i]; break
            depth -= 1
        elif c == "," and depth == 0:
            parts.append(text[start:i].strip()); start = i + 1
            if len(parts) == most: return parts
    parts.append(text[start:].strip()); return parts


def expand(text, macros, depth=0):
    if depth > 8: return text
    out, i = [], 0
    for m in re.finditer(r"\b[A-Za-z_]\w*\b", text):
        if m.start() < i or m.group() not in macros: continue
        params, body = macros[m.group()]; end = m.end()
        if params is not None:
            rest = re.match(r"\s*\(", text[end:])
            if not rest: continue
            a = end + rest.end() - 1; z = closing(text, a); args = split(text[a + 1:z]); end = z + 1
            for name, arg in zip(params, args): body = re.sub(rf"\s*##\s*\b{name}\b|\b{name}\b\s*##\s*", lambda _: arg, body); body = re.sub(rf"\b{name}\b", lambda _: arg, body)
        out.append(text[i:m.start()]); out.append(expand(body, macros, depth + 1)); i = end
    out.append(text[i:]); return "".join(out)


def field(body, name, default=None):
    m = re.search(rf"\.{name}\s*=\s*", body)
    return split(body[m.end():], 1)[0] if m else default


def names(file):
    """Table of german_names.txt (number: name) or german_moves.txt (MOVE_X: name)."""
    table = {}
    for line in open(f"{HERE}/tools/{file}", encoding="utf-8"):
        if not line.strip() or line[0] == "#": continue
        first, rest = line.strip().split(None, 1)
        if first.isdigit(): table.update({int(first) + i: n for i, n in enumerate(rest.split())})
        else: table[first] = rest
    return table


def english():
    """(names of all kinds by national number, names of all moves by MOVE_X) as they stand in the sources."""
    order = re.findall(r"\bF\((\w+)\)", re.search(r"#define FOREACH_SPECIES_IN_NATIONAL_DEX\(F\)([^\n]*)", read("include/constants/pokedex.h")).group(1)); number = {n: i for i, n in enumerate(order)}; kinds = {}
    for g in range(1, 10):
        for name, dex in re.findall(r"\.speciesName\s*=\s*_\(\"([^\"]*)\"\).*?\.natDexNum\s*=\s*NATIONAL_DEX_(\w+)", read(f"src/data/pokemon/species_info/gen_{g}_families.h"), re.S): kinds.setdefault(number[dex], name)
    return kinds, dict(re.findall(r"\[(MOVE_\w+)\]\s*=\s*\{\s*\.name\s*=\s*COMPOUND_STRING\(\"([^\"]*)\"\)", read("src/data/moves_info.h")))


def learnables():
    """Everything that a kind can learn in any way, by its key: level, machine, tutor or egg. Kinds with several forms have one list for all."""
    table = {k.lower(): set(v) for k, v in json.loads(read("src/data/pokemon/all_learnables.json")).items()}
    return lambda key: table[key] if key in table else set().union(*(v for k, v in table.items() if k.startswith(key + "_")))


def extras(body):
    """[kind, chance in percent] of everything a move does to its target besides the damage. What it does to its user does not count."""
    found = []
    for block in re.findall(r"\{[^{}]*\.moveEffect[^{}]*\}", field(body, "additionalEffects", "")):
        kind = EXTRAS.get(choose(field(block, "moveEffect"))[len("MOVE_EFFECT_"):])
        if kind and not value(field(block, "self", "FALSE")): found.append([kind, int(value(field(block, "chance", "0"))) or 100])
    return found


def share(body, name):
    """A percentage out of the argument of a move, as a share: 0.5."""
    m = re.search(rf"\.{name}\s*=\s*([^,}}]+)", field(body, "argument", "")); return int(value(m.group(1))) / 100 if m else 0


def moves():
    """Every move that does damage: type, power, category and how it gets to the enemy. Fixed damage and other special cases have power 1 in the sources."""
    text, macros = lines(read("src/data/moves_info.h")); found = {}
    for m in re.finditer(r"\[(MOVE_\w+)\]\s*=\s*\{", text):
        body = expand(text[m.end() - 1:closing(text, m.end() - 1) + 1], macros); power = int(value(field(body, "power", "0")))
        category = choose(field(body, "category", "DAMAGE_CATEGORY_PHYSICAL"))[len("DAMAGE_CATEGORY_"):]
        if power == 0 or category == "STATUS" or "Z_MOVE" in m.group(1): continue
        use = "area" if choose(field(body, "target", "")) in ("TARGET_BOTH", "TARGET_FOES_AND_ALLY") else "hit" if value(field(body, "makesContact", "FALSE")) else "fly"
        found[m.group(1)] = {"type": choose(field(body, "type", "TYPE_NORMAL"))[len("TYPE_"):], "power": power, "category": category, "use": use,
            "pp": int(value(field(body, "pp", "10"))), "accuracy": int(value(field(body, "accuracy", "0"))), "target": MOVE_TARGETS.get(choose(field(body, "target", ""))[len("TARGET_"):], "one"),
            "contact": bool(value(field(body, "makesContact", "FALSE"))), "priority": int(value(field(body, "priority", "0"))), "strikes": max(1, int(value(field(body, "strikeCount", "1")))), "vary": bool(value(field(body, "multiHit", "FALSE"))),
            "effect": choose(field(body, "effect", "EFFECT_HIT"))[len("EFFECT_"):].lower(), "extras": extras(body), "recoil": share(body, "recoilPercentage"), "drain": share(body, "absorbPercentage"),
            "flags": [f for f in MOVE_FLAGS if value(field(body, f + "Move", "FALSE"))] + (["explosion"] if value(field(body, "explosion", "FALSE")) else [])}
    return found


def learnsets():
    text, _ = lines(read("src/data/pokemon/level_up_learnsets/gen_9.h"))
    return {n: [(int(l), m) for l, m in re.findall(r"LEVEL_UP_MOVE\(\s*(\d+)\s*,\s*(MOVE_\w+)\s*\)", body)] for n, body in re.findall(r"LevelUpMove (s\w+)\[\]\s*=\s*\{(.*?)\};", text, re.S)}


def pictures():
    """Names of pictures and palettes: file without its ending."""
    return dict(re.findall(r"(g(?:ObjectEventPic|OverworldPalette|ShinyOverworldPalette)_\w+)\[\]\s*=\s*\w+\(\"([^\"]+?)\.\w+\"\)", read("src/data/graphics/pokemon.h")))


def battle_pictures():
    """The same for the big pictures from the front and their two palettes, in the style that the settings choose."""
    text, _ = lines(read("src/data/graphics/pokemon.h"))
    return dict(re.findall(r"(gMon(?:FrontPic|Palette|ShinyPalette)_\w+)\[\]\s*=\s*\w+\(\"([^\"]+?)\.(?:4bpp\.)?\w+\"\)", text))


def evolution_kind(how, param, conditions):
    """(kind, level or None, item or None) in a few words that a game can use."""
    item = re.sub(r"^ITEM_", "", param).lower() if param.startswith("ITEM_") else None; held = re.search(r"IF_HOLD_ITEM\s*,\s*ITEM_(\w+)", conditions); level = int(param) if param.isdigit() and int(param) > 1 else None
    if how == "EVO_TRADE": return "trade", None, held.group(1).lower() if held else None
    if how == "EVO_ITEM": return "stone" if item and item.endswith("_stone") else "item", None, item
    if how == "EVO_SPLIT_FROM_EVO": return "split", None, None
    if how.startswith("EVO_LEVEL") and level: return "level", level, None
    for sign, kind in (("FRIENDSHIP", "friendship"), ("IF_KNOWS_MOVE", "move"), ("BEAUTY", "beauty"), ("STEPS", "steps"), ("IF_IN_MAP", "place"), ("PARTY", "party"), ("BAG_ITEM", "collect")):
        if sign in conditions: return kind, None, None
    return ("item", None, held.group(1).lower()) if held else ("battle", None, None) if how in ("EVO_THRESHOLD", "EVO_BATTLE_END", "EVO_SCRIPT_TRIGGER") else ("other", None, None)


def load():
    """All kinds by national number. The first form in the sources is the usual one, evolutions of all forms count."""
    order = re.findall(r"\bF\((\w+)\)", re.search(r"#define FOREACH_SPECIES_IN_NATIONAL_DEX\(F\)([^\n]*)", read("include/constants/pokedex.h")).group(1)); number = {n: i for i, n in enumerate(order)}
    files = pictures(); big = battle_pictures(); tables = dict(re.findall(r"SpriteFrameImage (sPicTable_\w+)\[\]\s*=\s*\{\s*\w+\(\s*(gObjectEventPic_\w+)", read("src/data/object_events/object_event_pic_tables_followers.h")))
    german, damaging, learned = names("german_names.txt"), moves(), learnsets(); kinds, forms, links = {}, {}, []
    for g in range(1, 10):
        text, macros = lines(read(f"src/data/pokemon/species_info/gen_{g}_families.h"))
        starts = [(m.group(1), m.end()) for m in re.finditer(r"\[SPECIES_(\w+)\]\s*=\s*", text)]
        for i, (name, at) in enumerate(starts):
            body = expand(text[at:starts[i + 1][1] if i + 1 < len(starts) else len(text)], macros); body = body[:closing(body, body.index("{")) + 1]
            dex = re.findall(r"\.natDexNum\s*=\s*NATIONAL_DEX_(\w+)", body)
            if not dex: continue
            national = number[dex[0]]; region = next((r for r in REGIONS if "_" + r.upper() in name), None) if name in REGIONAL else None
            n = GENERATIONS[-2] + 1 + REGIONAL.index(name) if region else national; usual = n not in kinds; forms[name] = n
            for entry in split(re.sub(r"^EVOLUTION\((.*)\)$", r"\1", field(body, "evolutions", ""), flags=re.S)):
                e = re.match(r"\{\s*(EVO_\w+)\s*,\s*(\w+)\s*,\s*SPECIES_(\w+)(.*)", entry, re.S)
                if e and e.group(1) != "EVO_NONE": links.append((n, usual, e.group(3), evolution_kind(e.group(1), e.group(2), e.group(4))))
            if not usual: continue
            def num(key, default): return int(value(expand(field(body, key, default), macros)))
            types = [choose(t)[len("TYPE_"):] for t in split(re.sub(r"^(MON_TYPES\s*\(|\{)|[)}]$", "", choose(field(body, "types", ""))).strip())]
            if not set(types) <= set(TYPES): raise ValueError(f"{name}: unknown types {types}")
            own = learned.get(field(body, "levelUpLearnset", ""), []); a = body.index("OVERWORLD(") + 9; world = split(body[a + 1:closing(body, a)])
            kinds[n] = {"number": n, "key": dex[0].lower(), "title": german.get(n, "?"), "generation": next(i + 1 for i, last in enumerate(GENERATIONS) if n <= last), "types": list(dict.fromkeys(types)),
                "abilities": [a for a in (choose(x)[len("ABILITY_"):].lower() for x in split(expand(field(body, "abilities", "{}"), macros)[1:-1]) if x.strip()) if a != "none"],
                "stats": [num("base" + s, "50") for s in ("HP", "Attack", "Defense", "SpAttack", "SpDefense", "Speed")], "catch_rate": num("catchRate", "45"), "experience": num("expYield", "60"),
                "legendary": bool(re.search(r"\.is(SubLegendary|RestrictedLegendary)\s*=\s*TRUE", body)), "mythical": bool(re.search(r"\.isMythical\s*=\s*TRUE", body)), "ultra_beast": bool(re.search(r"\.isUltraBeast\s*=\s*TRUE", body)), "paradox": bool(re.search(r"\.isParadox\s*=\s*TRUE", body)),
                "moves": [(l, m) for l, m in sorted(dict((m, l) for l, m in reversed(own)).items(), key=lambda x: x[1]) for l, m in [(m, l)] if m in damaging], "from": 0, "evolutions": [],
                "sheet": files.get(tables.get(world[0], ""), "") + ".png", "palette": files.get(world[5], "") + ".pal", "shiny": files.get(world[6], "") + ".pal",
                "front": big.get(field(body, "frontPic"), "") + ".png", "front_palette": big.get(field(body, "palette"), "") + ".pal", "front_shiny": big.get(field(body, "shinyPalette"), "") + ".pal"}
            if region:
                german_form, english_form = REGIONAL_NAMES.get(name, REGIONS[region])
                kinds[n].update(key=name.lower().replace("_standard", ""), title=german_form % german[national], english=english_form, national=national, region=region, since=next(i + 1 for i, last in enumerate(GENERATIONS) if national <= last))
    for n, usual, name, (kind, level, item) in links + [(a, True, into, (kind, level, None)) for a, into, kind, level in NOT_IN_THE_SOURCES]:
        into = forms.get(name, name)
        if into not in kinds or into == n: continue
        old = next((e for e in kinds[n]["evolutions"] if e["into"] == into), None); new = {"into": into, "kind": kind, "level": level, "item": item, "regional": "region" in kinds[into] and "region" not in kinds[n]}
        if old is None: kinds[n]["evolutions"].append(new)
        elif usual and level and not old["level"]: old.update(new)
        kinds[into]["from"] = kinds[into]["from"] or n
    for k in kinds.values():
        k["stage"] = 1; n = k["from"]
        while n: k["stage"] += 1; n = kinds[n]["from"]
    return kinds, damaging


def forms(wanted):
    """{name after SPECIES_: number of its kind, types, stats and pictures} for single forms, for form_sheets.py."""
    order = re.findall(r"\bF\((\w+)\)", re.search(r"#define FOREACH_SPECIES_IN_NATIONAL_DEX\(F\)([^\n]*)", read("include/constants/pokedex.h")).group(1)); number = {n: i for i, n in enumerate(order)}
    files = pictures(); big = battle_pictures(); tables = dict(re.findall(r"SpriteFrameImage (sPicTable_\w+)\[\]\s*=\s*\{\s*\w+\(\s*(gObjectEventPic_\w+)", read("src/data/object_events/object_event_pic_tables_followers.h"))); found = {}
    for g in range(1, 10):
        text, macros = lines(read(f"src/data/pokemon/species_info/gen_{g}_families.h"))
        for m in re.finditer(r"\[SPECIES_(\w+)\]\s*=\s*", text):
            if m.group(1) not in wanted: continue
            follower = re.search(r"\n\s*\[SPECIES_", text[m.end():]); body = expand(text[m.end():m.end() + follower.start() if follower else len(text)], macros); body = body[:closing(body, body.index("{")) + 1]
            if "OVERWORLD(" not in body: continue
            a = body.index("OVERWORLD(") + 9; world = split(body[a + 1:closing(body, a)]); types = [choose(t)[len("TYPE_"):] for t in split(re.sub(r"^(MON_TYPES\s*\(|\{)|[)}]$", "", choose(field(body, "types", ""))).strip())]
            if not set(types) <= set(TYPES): raise ValueError(f"{m.group(1)}: unknown types {types}")
            found[m.group(1)] = {"number": number[re.search(r"\.natDexNum\s*=\s*NATIONAL_DEX_(\w+)", body).group(1)], "types": list(dict.fromkeys(types)), "stats": [int(value(expand(field(body, "base" + s, "50"), macros))) for s in ("HP", "Attack", "Defense", "SpAttack", "SpDefense", "Speed")],
                "sheet": files.get(tables.get(world[0], ""), "") + ".png", "palette": files.get(world[5], "") + ".pal", "shiny": files.get(world[6], "") + ".pal",
                "front": big.get(field(body, "frontPic"), "") + ".png", "front_palette": big.get(field(body, "palette"), "") + ".pal", "front_shiny": big.get(field(body, "shinyPalette"), "") + ".pal"}
    return found


def check(rom):
    data = open(rom, "rb").read(); code, back = {}, {}
    for l in open(source + "/charmap.txt", encoding="utf-8"):
        m = re.match(r"'(\\?.)'\s*=\s*([0-9A-Fa-f]{2})\s*(?:@.*)?$", l)
        if m: code.setdefault(int(m.group(2), 16), m.group(1)[-1])
    for k, v in code.items(): back.setdefault(v, k)
    def table(first, width, count): at = data.find(bytes(back[c] for c in first) + b"\xff"); return ["".join(code.get(b, "?") for b in data[at + i * width:at + (i + 1) * width].split(b"\xff")[0]) for i in range(count)]
    def loud(name): return name.replace("ß", "ss").upper()
    # Pokémon lie there in the game's own order: 1 to 251, a gap of 25, then the third generation mixed up
    found, mine = table("BISASAM", 11, 411), names("german_names.txt"); third = set(found[276:])
    wrong = [(i, mine[i], found[i - 1]) for i in range(1, 252) if loud(mine[i]) != found[i - 1]] + [(i, mine[i], "not there") for i in range(252, 387) if loud(mine[i]) not in third]
    print(f"{386 - len(wrong)} of 386 Pokémon agree with the ROM", wrong)
    found = dict(enumerate(table("PFUND", 13, 354), 1)); pairs = sorted((int(n), k) for k, n in re.findall(r"\b(MOVE_\w+)\s*=\s*(\d+)\b", read("include/constants/moves.h")) if 1 <= int(n) <= 354); mine = names("german_moves.txt") if os.path.exists(HERE + "/tools/german_moves.txt") else {}
    print(f"{sum(k in mine for _, k in pairs)} of the first 354 moves have a German name here,", "different:", [(k, mine[k], found[n]) for n, k in pairs if k in mine and re.sub(r"[ -]", "", loud(mine[k])) != re.sub(r"[ -]", "", found[n])])
    return [(k, found[n]) for n, k in pairs]


def main():
    if "--check" in sys.argv: check(sys.argv[sys.argv.index("--check") + 1]); return
    kinds, damaging = load(); print(len(kinds), "kinds,", len(damaging), "moves that do damage")
    print("missing numbers:", [i for i in range(1, GENERATIONS[-1] + 1) if i not in kinds][:20]); print("without a picture:", [k["key"] for k in kinds.values() if not all(os.path.exists(source + "/" + k[p]) for p in ("sheet", "palette", "shiny"))])
    print("without a name:", [n for n, k in kinds.items() if k["title"] == "?"]); print("odd values:", [k["key"] for k in kinds.values() if not (1 <= min(k["stats"]) and max(k["stats"]) <= 255 and 1 <= len(k["types"]) <= 2 and 3 <= k["catch_rate"] <= 255)])
    print("without a move that does damage:", [k["key"] for k in kinds.values() if not k["moves"]]); low = 1
    for g, last in enumerate(GENERATIONS): part = [kinds[i] for i in range(low, last + 1)]; print(f"generation {g + 1}: {len(part)} kinds, stage 1 to 3: {[sum(k['stage'] == s for k in part) for s in (1, 2, 3)]}, {sum(k['stage'] > 1 and k['from'] > last for k in part)} with an earlier stage from a later generation, {sum(k['legendary'] for k in part)} legendary, {sum(k['mythical'] for k in part)} mythical"); low = last + 1
    tally = {}
    for k in kinds.values():
        for e in k["evolutions"]: tally[e["kind"]] = tally.get(e["kind"], 0) + 1
    print("evolutions:", tally, sum(e["regional"] for k in kinds.values() for e in k["evolutions"]), "only of a regional form")
    if "--moves" in sys.argv: print(" ".join(sorted({m[5:] for k in kinds.values() for _, m in k["moves"]})))
    for n in (4, 5, 10, 11, 25, 52, 54, 63, 79, 81, 132, 133, 143, 150, 201, 236, 265, 290, 412, 489, 493, 772, 789, 808, 869, 891, 924, 999, 1011): k = kinds[n]; print(n, k["title"], k["types"], k["stats"], k["catch_rate"], k["experience"], "stage", k["stage"], "from", k["from"], [(e["into"], e["kind"], e["level"], e["item"]) for e in k["evolutions"]], [(l, m[5:]) for l, m in k["moves"]][:6], k["sheet"][17:])


if __name__ == "__main__":
    main()
