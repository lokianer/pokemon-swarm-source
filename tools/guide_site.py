#!/usr/bin/env python3
"""python tools/guide_site.py: makes the web pages of the guide, docs/*.html in English and docs/de/*.html in German.

The words come from tools/guide/start.<language>.md (controls, runs, menus) and from docs/evolutions*.md, which tools/evolution_guide.gd
writes out of the game. Items, attacks and places come from tools/guide/lists.<language>.json, see tools/item_guide.gd. Pictures are docs/guide/<language>/*.png, see tests/guide_pictures.gd. The letters are those of the menus, an own
typeface (tools/draw_menu_font.py). GitHub Pages of the public repository shows it all at https://lokianer.github.io/pokemon-swarm-source/
"""
import html, json, os, re, shutil

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))).replace("\\", "/")
DOCS = os.environ.get("GUIDE_DOCS", HERE + "/docs")
REPOSITORY = "https://github.com/lokianer/pokemon-swarm-source"
PAGES = [("start", "bug"), ("controls", "electric"), ("run", "fire"), ("items", "steel"), ("attacks", "fighting"), ("fusions", "fairy"), ("menus", "dragon"), ("evolving", "grass"), ("places", "ground"), ("generations", "psychic"), ("ranged", "poison"), ("forms", "water")]
SIZES = [12, 24, 48]                                                        # entries on one page of a list
SHORT = ("evolving", "fusions", "items")                                    # their entries are short, so a page holds more
WORDS = {
    "en": dict(other="de", other_name="Deutsch", guide="Guide", larger="Show larger", close="Close", back="Back", home="Home", download="Download", find=dict(evolving="Search for a Pokémon or item", fusions="Search for a type or name", items="Search for an item or effect", attacks="Search for an attack or Pokémon", places="Search for a Pokémon or arena", forms="Search for a Pokémon or form"),
        more="More about this", pager=dict(label="Pages of the list", back="Back", next="Next", page="Page", count="{some} of {all}", size="Per page"),
        intro=dict(items="You get items in a run, from cards, Poké Balls and special places, and can carry 5 different ones. Taking one again raises its level. When two items that fit are at their highest level, a card can fuse them, see <a href=\"#item-fusions\">Item fusions</a>. Cursed items also have a drawback and only come as cards and at the graveyard. Items for evolving are on the page <a href=\"evolving.html\">Evolving</a>.",
            attacks="Search for a Pokémon to see everything it can learn. The number is the level from which the attack can come as a card. Ditto and Smeargle can learn nearly all attacks. TM means that some Pokémon can also learn it from a TM found on the ground.",
            places="Search for a Pokémon to see its arenas, or for an arena to see who lives there. The arenas at the front have the most ground that suits it. Each run brings only some of those who live in an arena, and the ones you are missing come first. To be sure, open the Pokémon in the Pokédex and choose \"Set as goal\". Pokémon of later generations only appear once that generation is open. Evolved Pokémon come at higher enemy levels, but you get them by <a href=\"evolving.html\">evolving</a>. Legendary Pokémon are bosses in the mode \"Journey\", see <a href=\"generations.html\">how to get them</a>."),
        learners=lambda n: f"{n} Pokémon learn it" if n != 1 else "1 Pokémon learns it", only_machine="Only from a TM", none="Nothing found.", menu="Pages",
        lead="How to play, what the menus do, and how to get every Pokémon.",
        steps="<h2>First steps</h2><ol><li>Choose your <strong>starter</strong>.</li><li>Press the <strong>large entry</strong> at the top of the main menu to start a run.</li><li>Walk around, avoid enemies and pick up experience. Your Pokémon attacks by itself.</li><li>After the run, open the <strong>nest</strong> as soon as you have a mark, and choose a card.</li></ol><p><a class=\"go\" href=\"start.html\">First start, step by step</a></p>",
        note="Pokémon Swarm is a fan game. Pokémon and all names belong to Nintendo, Game Freak and The Pokémon Company.",
        pages=dict(start=("First start", "Step by step"), controls=("Controls", "Keyboard, controller, touch"), run=("A run", "Waves, cards, boss, rest"), items=("Items", "Effects and fusions"), attacks=("Attacks", "Patterns and who learns them"), fusions=("Fusions", "Two attacks become one"), menus=("Menus", "What every entry does"), evolving=("Evolving", "What each Pokémon needs"),
            places=("Where to find", "Arenas of every Pokémon"), generations=("Next generation", "How to unlock it"), ranged=("Ranged attacks", "Who hurts from afar"), forms=("Mega and forms", "Changing during a run")),
        next="Next", arenas="Arenas", heads=dict(start=["Installing", "Your first Pokémon", "Walking", "Choosing cards", "The first boss", "The first egg", "What comes next"], controls=["Controls"], run=["Stages", "Bosses", "After a run", "Cards", "Events", "Special places", "Seasons"], items=["Items: ", "Item fusions"], attacks=["Attacks: "], fusions=["Fusing", "All fusions"], menus=["Main menu", "Arenas", "Pokédex", "Nest", "Professor", "Daily lot", "Coins", "Trainer and titles", "Bag", "Year in review", "Settings", "Save data", "Pause"], evolving=["Evolving Pokémon", "Getting items", "Evolutions: "], places=["Places: "], generations=["Unlocking", "Getting legendary"], ranged=["Pokémon that shoot"], forms=["Mega", "Other forms"]),
        first="How it works", pictures=dict(evolving=[("evolution", "The question during a run: evolve or stay")], generations=[("legend", "Zapdos shows where it is going to strike"), ("dex", "The main menu shows how many you have")],
            ranged=[("shooter", "Shooters keep their distance"), ("thrower", "The circle shows where the throw lands"), ("cloud", "Clouds stay for a moment"), ("charger", "The lane shows where they run")], forms=[("mega", "Mega Charizard X")])),
    "de": dict(other="en", other_name="English", guide="Guide", larger="Größer anzeigen", close="Schließen", back="Zurück", home="Start", download="Herunterladen", find=dict(evolving="Pokémon oder Gegenstand suchen", fusions="Typ oder Namen suchen", items="Item oder Wirkung suchen", attacks="Attacke oder Pokémon suchen", places="Pokémon oder Arena suchen", forms="Pokémon oder Form suchen"),
        more="Mehr dazu", pager=dict(label="Seiten der Liste", back="Zurück", next="Weiter", page="Seite", count="{some} von {all}", size="Pro Seite"),
        intro=dict(items="Items bekommst du in der Runde, aus Karten, Pokébällen und besonderen Orten. Du kannst 5 verschiedene tragen. Nimmst du eins noch einmal, steigt seine Stufe. Haben zwei passende Items ihre höchste Stufe, können sie auf einer Karte verschmelzen, siehe <a href=\"#item-fusionen\">Item-Fusionen</a>. Verfluchte Items haben auch einen Nachteil und kommen nur als Karte und am Geisterfriedhof. Gegenstände zum Entwickeln stehen auf der Seite <a href=\"evolving.html\">Entwicklung</a>.",
            attacks="Such nach einem Pokémon, um alles zu sehen, was es lernen kann. Die Zahl ist das Level, ab dem die Attacke als Karte kommen kann. Ditto und Farbeagle können fast alle Attacken lernen. TM heißt: Manche Pokémon lernen sie auch durch eine TM, die am Boden liegt.",
            places="Such nach einem Pokémon, um seine Arenen zu sehen, oder nach einer Arena, um zu sehen, wer dort lebt. Die vorderen Arenen haben am meisten passenden Boden. In jeder Runde kommt nur ein Teil der Pokémon einer Arena, und die, die dir fehlen, kommen zuerst. Sicher ist es, wenn du das Pokémon im Pokédex öffnest und „Als Ziel“ wählst. Pokémon späterer Generationen erscheinen erst, wenn die Generation offen ist. Entwickelte Pokémon kommen bei höheren Gegnerleveln, du bekommst sie aber durch <a href=\"evolving.html\">Entwicklung</a>. Legendäre sind Bosse in der Spielart „Reise“, siehe <a href=\"generations.html\">so bekommst du sie</a>."),
        learners=lambda n: f"{n} Pokémon lernen sie" if n != 1 else "1 Pokémon lernt sie", only_machine="Nur durch eine TM", none="Nichts gefunden.", menu="Seiten",
        lead="Wie du spielst, was die Menüs machen und wie du jedes Pokémon bekommst.",
        steps="<h2>Erste Schritte</h2><ol><li>Wähle deinen <strong>Starter</strong>.</li><li>Drücke im Hauptmenü den <strong>großen Eintrag</strong> oben, um eine Runde zu starten.</li><li>Lauf herum, weiche Gegnern aus und sammle EP ein. Dein Pokémon greift von selbst an.</li><li>Öffne nach der Runde das <strong>Nest</strong>, sobald du eine Marke hast, und nimm eine Karte.</li></ol><p><a class=\"go\" href=\"start.html\">Erster Start, Schritt für Schritt</a></p>",
        note="Pokémon Swarm ist ein Fanspiel. Pokémon und alle Namen gehören Nintendo, Game Freak und The Pokémon Company.",
        pages=dict(start=("Erster Start", "Schritt für Schritt"), controls=("Steuerung", "Tastatur, Controller, Touch"), run=("Eine Runde", "Wellen, Karten, Boss, Rast"), items=("Items", "Wirkungen und Fusionen"), attacks=("Attacken", "Muster und wer sie lernt"), fusions=("Verschmelzen", "Aus zwei Attacken wird eine"), menus=("Menüs", "Was jeder Eintrag macht"), evolving=("Entwicklung", "Was jedes Pokémon braucht"),
            places=("Fundorte", "Arenen jedes Pokémon"), generations=("Nächste Generation", "So schaltest du sie frei"), ranged=("Fernkampf", "Wer aus der Ferne angreift"), forms=("Mega und Formen", "Verwandlung in der Runde")),
        next="Weiter", arenas="Arenen", heads=dict(start=["Installieren", "Dein erstes Pokémon", "Laufen", "Eine Karte wählen", "Der erste Boss", "Das erste Ei", "Wie es weitergeht"], controls=["Steuerung"], run=["Ablauf", "Bosse", "Nach der Runde", "Karten", "Ereignisse", "Besondere Orte", "Jahreszeiten"], items=["Items: ", "Item-Fusionen"], attacks=["Attacken: "], fusions=["Attacken verschmelzen", "Alle Verschmelzungen"], menus=["Hauptmenü", "Arenen", "Pokédex", "Nest", "Professor", "Glückslos", "Münzen", "Trainer und Titel", "Beutel", "Jahresrückblick", "Einstellungen", "Spielstand", "Pause"], evolving=["Pokémon entwickeln", "Gegenstände", "Entwicklungen: "], places=["Fundorte: "], generations=["Die nächste Generation", "Legendäre bekommen"], ranged=["Pokémon, die schießen"], forms=["Mega", "Andere Formen"]),
        first="So geht es", pictures=dict(evolving=[("evolution", "Die Frage in der Runde: entwickeln oder bleiben")], generations=[("legend", "Zapdos zeigt, wo es gleich zuschlägt"), ("dex", "Im Hauptmenü steht, wie viele du hast")],
            ranged=[("shooter", "Schützen bleiben auf Abstand"), ("thrower", "Der Kreis zeigt, wo der Wurf landet"), ("cloud", "Wolken bleiben kurz liegen"), ("charger", "Die Bahn zeigt, wo sie rennen")], forms=[("mega", "Mega-Glurak X")])),
}


def inline(text):
    text = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", html.escape(text, quote=False))
    text = re.sub(r"`([^`]+)`", r"<code>\1</code>", text)
    return re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r'<a href="\2">\1</a>', text)


def split(line): return [c.strip() for c in line.strip().strip("|").split("|")]


def slug(title): return re.sub(r"[^a-z0-9]+", "-", title.lower().translate(str.maketrans({"ä": "ae", "ö": "oe", "ü": "ue", "ß": "ss", "é": "e"}))).strip("-")


def figure(name, text, folder):
    from PIL import Image
    path = f"{DOCS}/guide/{folder}/{name}.png"
    if not os.path.exists(path): raise SystemExit(f"picture is missing: {path}")
    wide, high = Image.open(path).size
    return f'<figure><a class="zoom" href="{{root}}guide/{folder}/{name}.png" title="{WORDS[folder]["larger"]}"><img src="{{root}}guide/{folder}/{name}.png" alt="{html.escape(text)}" width="{wide}" height="{high}" loading="lazy"></a><figcaption>{html.escape(text)}</figcaption></figure>'


TYPES = {"Normal": "NORMAL", "Feuer": "FIRE", "Wasser": "WATER", "Elektro": "ELECTRIC", "Pflanze": "GRASS", "Eis": "ICE", "Kampf": "FIGHTING", "Gift": "POISON", "Boden": "GROUND", "Flug": "FLYING",
         "Psycho": "PSYCHIC", "Käfer": "BUG", "Gestein": "ROCK", "Geist": "GHOST", "Drache": "DRAGON", "Unlicht": "DARK", "Stahl": "STEEL", "Fee": "FAIRY"}


def moving(name, types, folder):
    """The fused attack in the game, see fusion_gifs.py."""
    file = "guide/fusions/" + "-".join(sorted(TYPES.get(one, one.upper()) for one in types.split(" + "))) + ".gif"
    if not os.path.exists(f"{DOCS}/{file}"): raise SystemExit(f"GIF is missing: {file}")
    return f'<a class="zoom" href="{{root}}{file}" title="{WORDS[folder]["larger"]}"><img src="{{root}}{file}" alt="{html.escape(name)}" width="230" height="170" loading="lazy"></a>'


def card(light, key, inside): return f'<li class="{f"evo {light}".strip()}" id="{slug(key)}">{inside}</li>'


def table(lines, as_cards, language):
    head, rows = split(lines[0]), [split(line) for line in lines[2:]]; is_long = len(rows) > 15
    if as_cards and len(head) == 2: return '<ul class="evos">' + "".join(card("moving", r[0], moving(r[0], r[1], language) + f'<b>{html.escape(r[0])}</b><span>{html.escape(r[1])}</span>') for r in rows) + "</ul>"
    if as_cards:                                                            # an evolution is one card instead of a row
        return '<ul class="evos">' + "".join(card("", f"{r[0]} {r[1]}", f'<b>{html.escape(r[0])} <i aria-hidden="true">→</i> {html.escape(r[1])}</b><span>{html.escape(r[2])}</span>') for r in rows) + "</ul>"
    body = "".join((f'<tr id="{slug(" ".join(row[:2] if len(head) > 2 else row[:1]))}">' if is_long else "<tr>") + "".join(f'<td data-label="{html.escape(head[i])}">{inline(c)}</td>' for i, c in enumerate(row)) + "</tr>" for row in rows)
    return f"<table{' class=long' if is_long else ''}><thead><tr>" + "".join(f"<th>{inline(c)}</th>" for c in head) + f"</tr></thead><tbody>{body}</tbody></table>"


def chapters(text, language):
    """Only what the guide uses: headings, tables, two sorts of lists, pictures and paragraphs. A list of (level, heading, content)."""
    found = []
    for block in re.split(r"\n\s*\n", text.strip()):
        lines = block.strip("\n").split("\n")
        if head := re.fullmatch(r"(##+) (.+)", block.strip()): found.append((len(head[1]), head[2], [])); continue
        if lines[0].startswith("# ") or re.fullmatch(r"\[[^\]]+\]\(evolutions[^)]*\)", block.strip()): continue
        if lines[0].startswith("#"): raise SystemExit(f"text right below a heading: {lines[0]}")
        out = found[-1][2]
        if lines[0].startswith("|"): out.append(table(lines, split(lines[0])[1:] in (["becomes", "needs"], ["wird zu", "braucht"], ["Types"], ["Typen"]), language))
        elif shot := re.fullmatch(r"!\[([^\]]+)\]\((?:[\w/]+/)?(\w+)\.png\)", block.strip()): out.append(figure(shot[2], shot[1], language))
        elif re.match(r"- |1\. ", lines[0]):
            kind = "ul" if lines[0].startswith("-") else "ol"
            out.append(f"<{kind}>" + "".join(f"<li>{inline(' '.join(i.split()))}</li>" for i in re.split(r"\n(?:- |\d+\. )", "\n" + block)[1:]) + f"</{kind}>")
        else: out.append(f"<p>{inline(' '.join(lines))}</p>")
    return found


def lists(language):
    """Items and attacks as chapters like those of the texts, one card each."""
    words = WORDS[language]; found = []
    with open(f"{HERE}/tools/guide/lists.{language}.json", encoding="utf-8") as f: data = json.load(f)
    text = lambda t: html.escape(t, quote=False)
    for group, items in data["items"]:
        cards = "".join(card(light, name, f'<b>{text(name)}</b><span>{text(does)}</span><small>{often}</small>') for name, does, often, light in items)
        found.append((2, group if group in words["heads"]["items"] else f"{words['heads']['items'][0]}{group}", [f'<ul class="evos">{cards}</ul>']))
    for kind, light, moves in data["attacks"]:
        cards = ""
        for name, category, pattern, does, has_machine, who in moves:
            names = f"<details><summary>{words['learners'](len(who))}</summary>{text(', '.join(who))}</details>" if who else f"<small>{words['only_machine']}</small>"
            cards += card(light, name, f'<b>{text(name)}</b><small>{category} · {pattern}{" · TM" if has_machine else ""}</small><span>{text(does)}</span>{names}')
        found.append((2, f"{words['heads']['attacks'][0]}{kind}", [f'<ul class="evos">{cards}</ul>']))
    for group, homes in data["places"]:
        cards = "".join(card(light, names.split(",")[0], f'<b>{text(names)}</b><span>{text(", ".join(arenas))}</span>') for names, light, arenas in homes)
        found.append((2, f"{words['heads']['places'][0]}{group}", [f'<ul class="evos">{cards}</ul>']))
    cards = "".join(card(light, name, f'<b>{text(name)}</b><span>{text(types)}</span><small>{opens}</small>') for name, light, types, opens in data["arenas"])
    found.append((2, f"{words['heads']['places'][0]}{words['arenas']}", [f'<ul class="evos">{cards}</ul>']))
    return found


def joined(texts, made):
    """A list with a chapter of the same name in the texts: first its words, then the list, then its pictures."""
    for _, head, content in made:
        for twin in [t for t in texts if t[1] == head]:
            texts.remove(twin); is_picture = lambda block: block.startswith("<figure")
            content[:] = [b for b in twin[2] if not is_picture(b)] + content + [b for b in twin[2] if is_picture(b)]
    return texts + made


def pager(language, key):
    """What script.js puts above and below a list. Without the script the list is there as a whole."""
    words = WORDS[language]["pager"]; size = 24 if key in SHORT else 12
    choice = "".join(f"<option{' selected' if n == size else ''}>{n}</option>" for n in SIZES)
    return (f'<template id="pager" data-count="{words["count"]}" data-page="{words["page"]}"><div class="pager"><p></p><nav aria-label="{words["label"]}"><a class="turn" rel="prev"><i aria-hidden="true">←</i><span>{words["back"]}</span></a>'
        f'<ol></ol><a class="turn" rel="next"><span>{words["next"]}</span><i aria-hidden="true">→</i></a></nav><label>{words["size"]} <select autocomplete="off">{choice}</select></label></div></template>')


def menu(language, here):
    words = WORDS[language]
    cells = "".join(f'<a class="cell {light}" href="{key}.html"{" aria-current=page" if key == here else ""}><b>{words["pages"][key][0]}</b><span>{words["pages"][key][1]}</span></a>' for key, light in PAGES)
    other = ("de/" if words["other"] == "de" else "../") + ("" if here == "index" else here + ".html")
    first = "" if here == "index" else f'<a class="cell small normal" href="./"><b>{words["home"]}</b></a>'
    return (f'<div class="menu"><nav aria-label="{words["menu"]}">{first}{cells}<div class="pair normal"><a class="cell small" lang="{words["other"]}" href="{other}"><b>{words["other_name"]}</b></a>'
        f'<a class="cell small" href="{REPOSITORY}/releases/latest"><b>{words["download"]}</b></a></div></nav></div>')


def page(language, key, light, title, content, is_home=False):
    root = "" if language == "en" else "../"; words = WORDS[language]
    name = "" if key == "index" else key + ".html"
    return f"""<!DOCTYPE html>
<html lang="{language}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)} · Pokémon Swarm</title>
<meta name="description" content="{html.escape(words['lead'])}">
<link rel="alternate" hreflang="{words['other']}" href="{('de/' if language == 'en' else '../') + name}">
<link rel="preload" href="{root}guide/menu.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="{root}guide/script.js" as="script">
<link rel="stylesheet" href="{root}guide/style.css">
</head>
<body class="{light}{' home' if is_home else ''}">
<div class="frame">
{content.replace('{root}', root)}
{menu(language, key)}
</div>
<dialog class="large" aria-label="{words['larger']}"><button type="button">{words['close']}</button><div><img alt=""></div><p></p></dialog>
<script src="{root}guide/script.js"></script>
</body>
</html>
"""


def build(language):
    words, folder = WORDS[language], DOCS + ("" if language == "en" else "/de")
    os.makedirs(folder, exist_ok=True)
    source = "evolutions.md" if language == "en" else "evolutions.de.md"
    all_of_it = joined(chapters(open(f"{HERE}/tools/guide/start.{language}.md", encoding="utf-8").read() + "\n\n" + open(f"{DOCS}/{source}", encoding="utf-8").read(), language), lists(language))
    used = 0

    def write(name, text):
        with open(f"{folder}/{name}.html", "w", encoding="utf-8", newline="\n") as out: out.write(text)

    for key, light in PAGES:
        parts, taking = [], False
        for level, head, content in all_of_it:
            if level == 2: taking = any(head.startswith(h) for h in words["heads"][key])
            if taking: parts.append((head, content)); used += 1
        title, text = words["pages"][key]; sections, tabs = [], []; ids = {slug(head): 1 for head, _ in parts}

        def single(found):                                                  # two entries of the same name get different anchors
            ids[found[1]] = ids.get(found[1], 0) + 1
            return f' id="{found[1]}{"" if ids[found[1]] == 1 else f"-{ids[found[1]]}"}"'

        shots = "".join(figure(name, caption, language) for name, caption in words["pictures"].get(key, []))
        for i, (head, content) in enumerate(parts):
            short = words["first"] if key == "evolving" and i == 0 else re.sub(r"^Generation (\d)$", r"Gen \1", re.sub(r"^\w+: (g)?", lambda m: "G" if m[1] else "", head)) if key in ("evolving", "items", "attacks", "places") else head
            short = short[0].upper() + short[1:]
            short = re.sub(r"^Generation (\d)$", r"Gen \1", short)
            tabs.append(f'<li><a href="#{slug(head)}"><span>{html.escape(short)}</span></a></li>')
            sections.append(f'<section id="{slug(head)}">' + (f"<h2>{inline(head)}</h2>" if len(parts) > 1 else "") + re.sub(r' id="([^"]*)"', single, "\n".join(content)) + (f'<p><a class="go" href="#{slug(parts[i + 1][0])}">{words["next"]}: {html.escape(parts[i + 1][0])}</a></p>' if key == "start" and i + 1 < len(parts) else "") + (f'<div class="shots">{shots}</div>' if i == 0 and shots else "") + "</section>")
        find = f'<div class="find"><input type="search" autocomplete="off" aria-label="{words["find"][key]}" placeholder="{words["find"][key]}"></div><p id="none" role="status" hidden>{words["none"]}</p>' if key in words["find"] else ""
        if key in words["intro"]:
            first, rest = words["intro"][key].split(". ", 1)
            find = f'<div class="intro"><p>{first}.</p><details><summary>{words["more"]}</summary><p>{rest}</p></details></div>' + find
        if any('class="evos"' in c or "class=long" in c for _, content in parts for c in content): find += pager(language, key)
        write(key, page(language, key, light, title, f'<main><header class="poster"><a class="back" href="./">{words["back"]}</a><p class="kicker">{words["guide"]}</p><h1>{title}</h1></header><div class="text">{find}'
            + (f'<ul class="tabs">{"".join(tabs)}</ul>' if len(parts) > 1 else "") + "\n".join(sections) + "</div></main>"))
    if used != len(all_of_it): raise SystemExit(f"{len(all_of_it) - used} chapters are on no page: {[h for _, h, _ in all_of_it]}")
    write("index", page(language, "index", "fire", words["guide"], f'<main><div class="poster"><img src="{{root}}banner.png" alt="Pokémon Swarm" width="960" height="400"><h1>{words["guide"]}</h1><p class="lead">{words["lead"]}</p>{words["steps"]}<p class="note">{words["note"]} <a href="{REPOSITORY}">GitHub</a></p></div></main>', True))


def draw_font():
    """The largest letters of the menus as a web font: every row of pixels becomes flat boxes."""
    from fontTools.fontBuilder import FontBuilder
    from fontTools.pens.ttGlyphPen import TTGlyphPen
    from PIL import Image
    source = HERE + "/assets/menu/font_huge"; unit = 20
    lines = open(source + ".fnt", encoding="utf-8").read().split("\n"); sheet = Image.open(source + ".png").getchannel("A")
    base = int(re.search(r"base=(\d+)", "\n".join(lines))[1]); glyphs, widths, names = {}, {}, {}
    empty = TTGlyphPen(None).glyph(); order = [".notdef"]; glyphs[".notdef"] = empty; widths[".notdef"] = (20 * unit, 0)
    for line in lines:
        if not line.startswith("char id"): continue
        v = {k: int(n) for k, n in re.findall(r"(\w+)=(-?\d+)", line)}; name = f"uni{v['id']:04X}"; pen = TTGlyphPen(None); left = []
        for y in range(v["height"]):
            x = 0
            while x < v["width"]:
                start = x
                while x < v["width"] and sheet.getpixel((v["x"] + x, v["y"] + y)): x += 1
                if x > start:
                    a, b, top = (start + v["xoffset"]) * unit, (x + v["xoffset"]) * unit, (base - y - v["yoffset"]) * unit
                    pen.moveTo((a, top)); pen.lineTo((b, top)); pen.lineTo((b, top - unit)); pen.lineTo((a, top - unit)); pen.closePath(); left.append(a)
                else: x += 1
        order.append(name); names[v["id"]] = name; glyphs[name] = pen.glyph(); widths[name] = (v["xadvance"] * unit, min(left, default=0))
    font = FontBuilder(56 * unit, isTTF=True); font.setupGlyphOrder(order); font.setupCharacterMap(names); font.setupGlyf(glyphs); font.setupHorizontalMetrics(widths)
    font.setupHorizontalHeader(ascent=48 * unit, descent=-8 * unit); font.setupNameTable(dict(familyName="Schwarm", styleName="Regular")); font.setupOS2(sTypoAscender=48 * unit, sTypoDescender=-8 * unit, usWinAscent=56 * unit, usWinDescent=10 * unit); font.setupPost()
    font.font.flavor = "woff2"; font.save(DOCS + "/guide/menu.woff2")


def main():
    os.makedirs(DOCS + "/guide", exist_ok=True)
    for name in ("style.css", "script.js"): shutil.copyfile(f"{HERE}/tools/guide/{name}", f"{DOCS}/guide/{name}")
    if not os.path.exists(DOCS + "/guide/menu.woff2"): draw_font()
    for language in WORDS: build(language)
    open(DOCS + "/.nojekyll", "w").close()                                 # the pages are ready, nothing has to be built


if __name__ == "__main__":
    main()
