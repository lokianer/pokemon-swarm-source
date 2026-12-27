"""python tools/form_sheets.py: other forms of a Pokémon that it can take in a round, out of the sources, which are only read.

assets/pokemon/forms.json    one line per form: whom it belongs to, names, types, stats, where its strip lies
assets/pokemon/forms.png     walking pictures like gen1.png, and forms_shiny.png
assets/menu/heroes/forms.tres  the big pictures

Mega and primal forms come and go during a round (lasting: false), the others stay until its end. Only forms with walking pictures are
taken. The names of regional forms are missing on purpose: those are Pokémon of their own, with their own evolutions.
"""
import json, os, sys
sys.dont_write_bytecode = True
from PIL import Image
import import_assets, import_menu, species_sheets, species_source as source

FIRST = 5001                                                             # number of the first form among the big pictures, see SpeciesForm
STONES = {  # species in the sources: (German name of the stone, its picture and English name)
    "VENUSAUR": ("Bisaflornit", "venusaurite"),
    "CHARIZARD_X": ("Gluraknit X", "charizardite_x"),
    "CHARIZARD_Y": ("Gluraknit Y", "charizardite_y"),
    "BLASTOISE": ("Turtoknit", "blastoisinite"),
    "BEEDRILL": ("Bibornit", "beedrillite"),
    "PIDGEOT": ("Taubossnit", "pidgeotite"),
    "ALAKAZAM": ("Simsalanit", "alakazite"),
    "SLOWBRO": ("Lahmusnit", "slowbronite"),
    "GENGAR": ("Gengarnit", "gengarite"),
    "KANGASKHAN": ("Kangamanit", "kangaskhanite"),
    "PINSIR": ("Pinsirnit", "pinsirite"),
    "GYARADOS": ("Garadosnit", "gyaradosite"),
    "AERODACTYL": ("Aerodactylonit", "aerodactylite"),
    "MEWTWO_X": ("Mewtunit X", "mewtwonite_x"),
    "MEWTWO_Y": ("Mewtunit Y", "mewtwonite_y"),
    "AMPHAROS": ("Ampharosnit", "ampharosite"),
    "STEELIX": ("Stahlosnit", "steelixite"),
    "SCIZOR": ("Scheroxnit", "scizorite"),
    "HERACROSS": ("Skarabornit", "heracronite"),
    "HOUNDOOM": ("Hundemonit", "houndoominite"),
    "TYRANITAR": ("Despotarnit", "tyranitarite"),
    "SCEPTILE": ("Gewaldronit", "sceptilite"),
    "BLAZIKEN": ("Lohgocknit", "blazikenite"),
    "SWAMPERT": ("Sumpexnit", "swampertite"),
    "GARDEVOIR": ("Guardevoirnit", "gardevoirite"),
    "SABLEYE": ("Zobirisnit", "sablenite"),
    "MAWILE": ("Flunkifernit", "mawilite"),
    "AGGRON": ("Stollossnit", "aggronite"),
    "MEDICHAM": ("Meditalisnit", "medichamite"),
    "MANECTRIC": ("Voltensonit", "manectite"),
    "SHARPEDO": ("Tohaidonit", "sharpedonite"),
    "CAMERUPT": ("Cameruptnit", "cameruptite"),
    "ALTARIA": ("Altarianit", "altarianite"),
    "BANETTE": ("Banetteonit", "banettite"),
    "ABSOL": ("Absolnit", "absolite"),
    "GLALIE": ("Firnontornit", "glalitite"),
    "SALAMENCE": ("Brutalandanit", "salamencite"),
    "METAGROSS": ("Metagrossnit", "metagrossite"),
    "LATIAS": ("Latiasnit", "latiasite"),
    "LATIOS": ("Latiosnit", "latiosite"),
    "RAYQUAZA": ("Meteorit", "meteorite"),
    "LOPUNNY": ("Schlapornit", "lopunnite"),
    "GARCHOMP": ("Knakracknit", "garchompite"),
    "LUCARIO": ("Lucarionit", "lucarionite"),
    "ABOMASNOW": ("Rexblisarnit", "abomasite"),
    "GALLADE": ("Galagladinit", "galladite"),
    "AUDINO": ("Ohrdochnit", "audinite"),
    "DIANCIE": ("Diancienit", "diancite"),
}
# species in the sources: (German, English, an attack that belongs to the form or None)
OTHERS = {
    "ROTOM_HEAT": ("Hitze-Rotom", "Heat Rotom", "overheat"), "ROTOM_WASH": ("Wasch-Rotom", "Wash Rotom", "hydro_pump"), "ROTOM_FROST": ("Frost-Rotom", "Frost Rotom", "blizzard"),
    "ROTOM_FAN": ("Wirbel-Rotom", "Fan Rotom", "air_slash"), "ROTOM_MOW": ("Schneid-Rotom", "Mow Rotom", "leaf_storm"),
    "DIALGA_ORIGIN": ("Urform", "Origin Forme", None), "PALKIA_ORIGIN": ("Urform", "Origin Forme", None), "GIRATINA_ORIGIN": ("Urform", "Origin Forme", "shadow_force"), "SHAYMIN_SKY": ("Zenitform", "Sky Forme", "air_slash"),
    "DEOXYS_ATTACK": ("Angriffsform", "Attack Forme", "psycho_boost"), "DEOXYS_DEFENSE": ("Verteidigungsform", "Defense Forme", None), "DEOXYS_SPEED": ("Initiativeform", "Speed Forme", "extreme_speed"),
    "TORNADUS_THERIAN": ("Tiergeistform", "Therian Forme", None), "THUNDURUS_THERIAN": ("Tiergeistform", "Therian Forme", None), "LANDORUS_THERIAN": ("Tiergeistform", "Therian Forme", None), "ENAMORUS_THERIAN": ("Tiergeistform", "Therian Forme", None),
    "KYUREM_BLACK": ("Schwarzes Kyurem", "Black Kyurem", "freeze_shock"), "KYUREM_WHITE": ("Weißes Kyurem", "White Kyurem", "ice_burn"), "MELOETTA_PIROUETTE": ("Tanzform", "Pirouette Forme", "close_combat"),
    "GRENINJA_ASH": ("Ash-Quajutsu", "Ash-Greninja", None), "ZYGARDE_COMPLETE": ("Optimum-Form", "Complete Forme", None), "HOOPA_UNBOUND": ("Entfesselt", "Hoopa Unbound", "hyperspace_fury"),
    "NECROZMA_DUSK_MANE": ("Abendmähne", "Dusk Mane", "sunsteel_strike"), "NECROZMA_DAWN_WINGS": ("Morgenschwingen", "Dawn Wings", "moongeist_beam"), "NECROZMA_ULTRA": ("Ultra-Necrozma", "Ultra Necrozma", "photon_geyser"),
    "ZACIAN_CROWNED": ("König des Schwertes", "Crowned Sword", "behemoth_blade"), "ZAMAZENTA_CROWNED": ("König des Schildes", "Crowned Shield", "behemoth_bash"), "CALYREX_ICE": ("Schimmelreiter", "Ice Rider", "glacial_lance"), "CALYREX_SHADOW": ("Rappenreiter", "Shadow Rider", "astral_barrage"),
    "OGERPON_WELLSPRING": ("Brunnenmaske", "Wellspring Mask", None), "OGERPON_HEARTHFLAME": ("Ofenmaske", "Hearthflame Mask", None), "OGERPON_CORNERSTONE": ("Fundamentmaske", "Cornerstone Mask", None),
    "CASTFORM_SUNNY": ("Sonnenform", "Sunny Form", "flamethrower"), "CASTFORM_RAINY": ("Regenform", "Rainy Form", "hydro_pump"), "CASTFORM_SNOWY": ("Schneeform", "Snowy Form", "blizzard"),
}


def palette_of(icon):
    """Palette of an item, as the sources pair them."""
    folder = "graphics/items/icon_palettes/"; own = folder + icon + ".pal"
    if os.path.exists(import_assets.src(own)): return own
    raise ValueError(f"no palette for {icon}")


def main():
    source.source = import_assets.SOURCE; german = source.names("german_names.txt"); english, _ = source.english()
    data = json.load(open(import_assets.OUT + "pokemon/species.json", encoding="utf-8")); known = data["moves"]
    wanted = {}
    for name in STONES: first, _, letter = name.partition("_"); wanted[f"{first}_MEGA" + (f"_{letter}" if letter else "")] = ("Mega-%s" + (f" {letter}" if letter else ""), "Mega %s" + (f" {letter}" if letter else ""), None, False)
    for name in ("KYOGRE", "GROUDON"): wanted[name + "_PRIMAL"] = ("Proto-%s", "Primal %s", None, False)
    for name, words in OTHERS.items(): wanted[name] = (*words, True)
    found = source.forms(wanted); missing = sorted(set(wanted) - set(found))
    order = sorted(found, key=lambda n: (found[n]["number"], list(wanted).index(n))); strips = {}
    for name in list(order):
        f = found[name]
        if not all(os.path.exists(import_assets.src(f[part])) for part in ("sheet", "palette", "shiny", "front", "front_palette", "front_shiny")): missing.append(name); order.remove(name); continue
        for shiny in (False, True):
            im = import_assets.picture(f["sheet"], f["shiny" if shiny else "palette"], None); side = im.height
            if side not in (32, 64) or im.width < side * 6: raise ValueError(f"{f['sheet']} has an unknown size: {im.size}")
            strips[name, shiny] = im.crop((0, 0, side * 6, side))
    held = {}
    for name in order:                                                   # one row of stones, 24 x 24 each
        if wanted[name][3]: continue
        short = name.replace("_MEGA", "").replace("_PRIMAL", ""); held[name] = STONES.get(short) or {"KYOGRE": ("Blauer Edelstein", "blue_orb"), "GROUDON": ("Roter Edelstein", "red_orb")}[short]
    stones = Image.new("RGBA", (24 * len(held), 24))
    for i, (_, file) in enumerate(held.values()): stones.paste(import_assets.picture(f"graphics/items/icons/{file}.png", palette_of(file), None).resize((24, 24), Image.NEAREST), (i * 24, 0))
    import_assets.save(stones, "items/mega_stones.png")
    at, height = species_sheets.place(order, {n: strips[n, False].height for n in order})
    for shiny in (False, True):
        sheet = Image.new("RGBA", (species_sheets.WIDTH, height))
        for n in order: sheet.paste(strips[n, shiny], at[n])
        import_assets.save(sheet, f"pokemon/forms{'_shiny' if shiny else ''}.png")
    rows, unknown = [], []
    for name in order:
        f = found[name]; de, en, move, lasting = wanted[name]; side = strips[name, False].height; front = Image.new("RGBA", (side, side))
        for i in (0, 1): front.alpha_composite(strips[name, False].crop((i * side, 0, i * side + side, side)))
        box = front.getbbox()
        if move and move not in known: unknown.append(move); move = None
        n = f["number"]
        rows.append({"key": name.lower(), "number": n, "title": de.replace("%s", german[n]), "english": en.replace("%s", english[n]), "lasting": lasting, "types": f["types"], "stats": f["stats"], "move": move or "", "stone": held[name][0] if name in held else "", "stone_english": held[name][1].replace("_", " ").title() if name in held else "", "at": at[name], "side": side, "body": [box[0], box[1], box[2] - box[0], box[3] - box[1]]})
    with open(import_assets.OUT + "pokemon/forms.json", "w", encoding="utf-8", newline="\n") as out: out.write("[\n" + ",\n".join(json.dumps(r, ensure_ascii=False, separators=(",", ":")) for r in rows) + "\n]\n")
    import_menu.resource("heroes/forms.tres", FIRST, [import_menu.hero(found[n]["front"], found[n]["front_palette"], found[n]["front_shiny"]) for n in order])
    import_assets.used.clear(); import_assets.used.append(("Andere Formen", "graphics/pokemon/*/*/overworld.png, anim_front.png oder front.png mit ihren Paletten (85 Formen: Mega, Proto und andere, die im Kampf wechseln)")); import_assets.used.append(("Mega-Steine", "graphics/items/icons/*.png mit graphics/items/icon_palettes/*.pal (50 Steine)")); import_assets.credits()
    print(len(rows), "forms, missing:", missing, "moves that are not there:", unknown)


if __name__ == "__main__":
    main()
