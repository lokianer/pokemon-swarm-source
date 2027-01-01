#!/usr/bin/env python3
"""Takes sprites, attack effects, items and the font out of the sources and writes ready PNG files into assets/.
The tiles of the arenas come from tools/arena_tiles.py.

    python tools/import_assets.py                      everything the game uses
    python tools/import_assets.py --only pokemon       one part only: pokemon, effects, items, people, ui, font, own
    python tools/import_assets.py --only moves         only the values of the moves, no pictures
    python tools/import_assets.py --source PATH        another copy of the sources

The sources are only read. Pictures there are stored as colour numbers with a separate palette, here they become plain RGBA.
All kinds of Pokémon come from species_sheets.py, the attack pictures for the types from type_effects.py.
Every run also refreshes the table in CREDITS.md.
"""
import argparse, json, os, re, sys
sys.dont_write_bytecode = True
from PIL import Image
import draw_gangs, draw_trainer, places, species_sheets, species_source, type_effects

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))).replace("\\", "/")
OUT = HERE + "/assets/"
SOURCE = places.SOURCE
# Pictures for one purpose each. name: (file in graphics/battle_anims/sprites, frame width, frame height, first frame, number of frames)
EFFECTS = {
    "ember": ("small_ember", 32, 32, 0, 5), "ember_hit": ("fire_plume", 32, 32, 0, 5), "scratch": ("swipe", 32, 32, 0, 4), "hit": ("hit", 32, 32, 0, 5),
    "water": ("water_droplet", 32, 32, 4, 4), "shockwave": ("explosion_2", 32, 32, 0, 6), "ring": ("thin_ring", 64, 64, 0, 1), "sparkle": ("sparkle_4", 32, 32, 0, 5), "sleep": ("snore_z", 32, 32, 0, 1),
}
# name: (icon, palette or None for the colours in the picture itself)
# What the bag can hold, by the keys of src/progress/evolution_thing.gd. Some look like another item.
EVOLUTION_ITEMS = ("auspicious_armor black_augurite cracked_pot dawn_stone deep_sea_scale deep_sea_tooth dragon_scale dubious_disc dusk_stone electirizer galarica_cuff galarica_wreath fire_stone "
    "ice_stone kings_rock leaf_stone magmarizer malicious_armor metal_alloy metal_coat moon_stone oval_stone peat_block protector razor_claw razor_fang reaper_cloth sachet shiny_stone strawberry_sweet "
    "sun_stone sweet_apple syrupy_apple tart_apple thunder_stone unremarkable_teacup upgrade water_stone whipped_dream "
    "rare_candy linking_cord soothe_bell wonder heart_scale compass muscle_band shoes rod poke_ball prism_scale coin_case meltan_candy leaders_crest").split()
OTHER_ICONS = {"wonder": "strange_souvenir", "compass": "town_map", "shoes": "mach_bike", "rod": "old_rod", "meltan_candy": "dynamax_candy"}
ITEMS = {
    "fossil_138": ("helix_fossil", "kanto_fossil"),
    "fossil_140": ("dome_fossil", "kanto_fossil"),
    "fossil_142": ("old_amber", "old_amber"),
    "fossil_345": ("root_fossil", "hoenn_fossil"),
    "fossil_347": ("claw_fossil", "hoenn_fossil"),
    "fossil_408": ("skull_fossil", "skull_fossil"),
    "fossil_410": ("armor_fossil", "armor_fossil"),
    "fossil_564": ("cover_fossil", "cover_fossil"),
    "fossil_566": ("plume_fossil", "plume_fossil"),
    "fossil_696": ("jaw_fossil", "jaw_fossil"),
    "fossil_698": ("sail_fossil", "sail_fossil"),
    "fossil_880": ("fossilized_bird", "fossilized_bird"),
    "fossil_881": ("fossilized_dino", "fossilized_dino"),
    "fossil_882": ("fossilized_drake", "fossilized_drake"),
    "fossil_883": ("fossilized_fish", "fossilized_fish"),
    "berry": ("oran_berry", "oran_berry"), "hp_up": ("hp_up", "hp_up"), "protein": ("hp_up", "protein"),
    "iron": ("hp_up", "iron"), "calcium": ("hp_up", "calcium"), "carbos": ("hp_up", "carbos"), "magnet": ("magnet", "magnet"), "poke_ball": ("poke_ball", "poke_ball"),
    "exp_charm": ("exp_charm", "exp_charm"), "metronome": ("metronome", "metronome"), "adrenaline_orb": ("adrenaline_orb", "adrenaline_orb"),
    "leftovers": ("leftovers", "leftovers"), "focus_sash": ("focus_sash", "focus_sash"), "scope_lens": ("scope_lens", "scope_lens"),
    "kings_rock": ("kings_rock", "kings_rock"), "muscle_band": ("muscle_band", "muscle_band"), "wise_glasses": ("wise_glasses", "wise_glasses"),
    "shell_bell": ("shell_bell", "shell"), "expert_belt": ("expert_belt", "expert_belt"), "rocky_helmet": ("rocky_helmet", "rocky_helmet"),
    "toxic_orb": ("toxic_orb", "toxic_orb"), "iron_ball": ("iron_ball", "iron_ball"), "choice_scarf": ("choice_scarf", "choice_scarf"),
    "life_orb": ("life_orb", "life_orb"), "eviolite": ("eviolite", "eviolite"), "quick_claw": ("quick_claw", "quick_claw"),
    "lucky_egg": ("lucky_egg", "lucky_egg"), "charcoal": ("charcoal", "charcoal"), "mystic_water": ("mystic_water", "mystic_water"),
    "light_ball": ("light_ball", "light_ball"), "miracle_seed": ("miracle_seed", "miracle_seed"),
    "never_melt_ice": ("never_melt_ice", "never_melt_ice"), "black_belt": ("black_belt", "black_type_enhancing_item"),
    "poison_barb": ("poison_barb", "poison_barb"), "soft_sand": ("sand", "soft_sand"), "sharp_beak": ("sharp_beak", "sharp_beak"),
    "twisted_spoon": ("twisted_spoon", "twisted_spoon"), "silver_powder": ("silver_powder", "silver_powder"),
    "hard_stone": ("hard_stone", "hard_stone"), "spell_tag": ("spell_tag", "spell_tag"), "dragon_fang": ("dragon_fang", "dragon_fang"),
    "black_glasses": ("black_glasses", "black_type_enhancing_item"), "metal_coat": ("metal_coat", "metal_coat"),
    "silk_scarf": ("silk_scarf", "silk_scarf"), "fairy_feather": ("fairy_feather", "fairy_feather"),
    "assault_vest": ("assault_vest", "assault_vest"),
    "heavy_duty_boots": ("heavy_duty_boots", "heavy_duty_boots"),
    "air_balloon": ("air_balloon", "air_balloon"),
    "loaded_dice": ("loaded_dice", "loaded_dice"),
    "wide_lens": ("wide_lens", "wide_lens"),
    "grip_claw": ("grip_claw", "grip_claw"),
    "razor_claw": ("razor_claw", "razor_claw"),
    "snowball": ("snowball", "snowball"),
    "lum_berry": ("lum_berry", "lum_berry"),
    "sitrus_berry": ("sitrus_berry", "sitrus_berry"),
    "liechi_berry": ("liechi_berry", "liechi_berry"),
    "salac_berry": ("salac_berry", "salac_berry"),
    "amulet_coin": ("amulet_coin", "amulet_coin"),
    "exp_share": ("exp_share", "exp_share"),
    "smoke_ball": ("smoke_ball", "smoke_ball"),
    "red_card": ("red_card", "red_card"),
    "black_sludge": ("black_sludge", "black_sludge"),
    "flame_orb": ("flame_orb", "flame_orb"),
    "choice_band": ("choice_band", "choice_band"),
    "choice_specs": ("choice_specs", "choice_specs"),
    "zoom_lens": ("zoom_lens", "zoom_lens"),
    "bright_powder": ("bright_powder", "bright_powder"),
    "soul_dew": ("soul_dew", "soul_dew"),
    "weakness_policy": ("weakness_policy", "weakness_policy"),
    "big_root": ("big_root", "big_root"),
    "quick_powder": ("ditto_powder", "quick_powder"),
    "master_ball": ("master_ball", "master_ball"),
    "gold_bottle_cap": ("bottle_cap", "gold_bottle_cap"),
    "max_revive": ("max_revive", "revive"),
    "pp_max": ("pp_max", "pp_max"),
    "shiny_charm": ("shiny_charm", "shiny_charm"),
    "rare_candy": ("rare_candy", "rare_candy"),
    **{fused: (fused, fused) for fused in ("soothe_bell", "razor_fang", "heat_rock", "sticky_barb", "icy_rock", "cell_battery", "lucky_punch", "safety_goggles", "float_stone", "macho_brace", "utility_umbrella",
        "focus_band", "oval_charm", "adamant_orb", "silph_scope", "clear_amulet", "eject_button", "reaper_cloth", "protective_pads", "smooth_rock", "revival_herb", "damp_rock")},
    **{f"tm_{kind}": ("tm", f"{kind}_tm_hm") for kind in ("normal", "fire", "water", "electric", "grass", "ice", "fighting", "poison", "ground", "flying", "psychic", "bug", "rock", "ghost", "dragon", "dark", "steel", "fairy")},
}
# The sources have no shiny egg: the usual one with golden spots on a bluish shell.
SHINY_EGG = {(246, 246, 213): (232, 244, 255), (238, 230, 164): (196, 220, 248), (205, 197, 131): (142, 172, 222), (123, 205, 74): (255, 208, 72), (106, 148, 82): (220, 148, 32)}
FONTS = {"normal": ("latin_normal", "gFontNormalLatinGlyphWidths", 14), "small": ("latin_small", "gFontSmallLatinGlyphWidths", 11)}
used = []                                                               # (what, file in the sources) for CREDITS.md


def src(rel):
    return SOURCE + "/" + rel


def colours(path):
    """A palette file, or the colours of a picture if there is no such file: "sprites/fire"."""
    if not path.endswith(".pal"):
        if not os.path.exists(src(path + ".pal")): flat = Image.open(src(path + ".png")).getpalette(); return [tuple(flat[i:i + 3]) for i in range(0, min(len(flat), 48), 3)]
        path += ".pal"
    return [tuple(map(int, l.split()[:3])) for l in open(src(path)).read().replace("\r", "").split("\n")[3:19] if l.strip()]


def picture(rel, palette=None, what=""):
    """RGBA picture; colour 0 is transparent. With None for `what` it does not get its own entry in CREDITS.md."""
    im = Image.open(src(rel)); im.load(); flat = im.getpalette(); pal = colours(palette) if palette else [tuple(flat[i:i + 3]) for i in range(0, len(flat), 3)][:16]
    numbers = im.point([v & 15 for v in range(256)]); numbers.putpalette([c for rgb in pal + [(0, 0, 0)] * (16 - len(pal)) for c in rgb])
    solid = Image.frombytes("L", im.size, bytes(255 if 0 < v < len(pal) else 0 for v in numbers.tobytes())); out = Image.new("RGBA", im.size); out.paste(numbers.convert("RGB"), (0, 0), solid)
    if what is not None: used.append((what, rel))
    return out


def save(im, rel):
    os.makedirs(os.path.dirname(OUT + rel), exist_ok=True); im.save(OUT + rel)


def pokemon():
    """Data and walking pictures of all kinds, and the egg they hatch from."""
    species_sheets.build(picture, save, OUT)
    used.append(("Pokémon", "graphics/pokemon/*/overworld.png mit overworld_normal.pal und overworld_shiny.pal (1025 Arten und 57 Regionalformen)")); used.append(("Werte, Entwicklungen, Attacken", "src/data/pokemon/species_info/gen_1_families.h bis gen_9_families.h, src/data/moves_info.h, src/data/types_info.h"))
    egg, shards = (picture(f"graphics/pokemon/egg/{n}.png", "graphics/pokemon/egg/normal.pal", "Ei") for n in ("hatch", "shard")); strip = Image.new("RGBA", (egg.width * 4, 32))
    for i in range(4): strip.paste(egg.crop((0, i * 32, egg.width, i * 32 + 32)), (i * egg.width, 0))
    for name, change in (("", {}), ("_shiny", SHINY_EGG)): save(recoloured(strip, change), f"pokemon/egg{name}.png"); save(recoloured(shards, change), f"pokemon/egg_shards{name}.png")


def moves():
    """Part of pokemon(): only the values of the moves."""
    species_sheets.refresh_moves(OUT)


def recoloured(im, change):
    """Swaps single colours."""
    return Image.frombytes("RGBA", im.size, b"".join(bytes(change.get(c[:3], c[:3]) + (c[3],)) for c in zip(*[iter(im.tobytes())] * 4)))


def effects():
    for name, (file, w, h, first, n) in EFFECTS.items():
        im = picture(f"graphics/battle_anims/sprites/{file}.png", what="Attacken-Effekte"); across = im.width // w; strip = Image.new("RGBA", (w * n, h))
        for i in range(n):
            j = first + i; strip.paste(im.crop((j % across * w, j // across * h, j % across * w + w, j // across * h + h)), (i * w, 0))
        save(strip, f"effects/{name}.png")
    type_effects.build(picture, save, OUT)


def outlined(im, colour=(16, 24, 48, 255)):
    """With a dark line around it, so that it stands out from grass and snow."""
    out = Image.new("RGBA", im.size); shape = Image.new("RGBA", im.size); shape.paste(colour, (0, 0), im.getchannel("A"))
    for d in ((1, 0), (-1, 0), (0, 1), (0, -1)): out.alpha_composite(shape, (max(d[0], 0), max(d[1], 0)), (max(-d[0], 0), max(-d[1], 0)))
    out.alpha_composite(im); return out


def items():
    for name, (icon, pal) in ITEMS.items():
        im = picture(f"graphics/items/icons/{icon}.png", f"graphics/items/icon_palettes/{pal}.pal" if pal else None, "Items"); save(outlined(im) if name.startswith("exp") or name == "berry" else im, f"items/{name}.png")

    save(picture("graphics/object_events/pics/misc/item_ball.png", what="Items"), "items/ground_ball.png")
    for name in EVOLUTION_ITEMS:
        icon = OTHER_ICONS.get(name, name); pal = "pot" if icon == "cracked_pot" else "galarica_item" if icon.startswith("galarica") else icon
        save(picture(f"graphics/items/icons/{icon}.png", f"graphics/items/icon_palettes/{pal}.pal", "Entwicklungsitems"), f"items/evolution/{name}.png")
    souvenir = picture("graphics/items/icons/strange_souvenir.png", "graphics/items/icon_palettes/strange_souvenir.pal", "Entwicklungsitems")
    for name, turn in (("alola", 0), ("galar", 90), ("hisui", 170)):      # the same souvenir in three colours
        h, s, v = souvenir.convert("RGB").convert("HSV").split(); im = Image.merge("HSV", (h.point(lambda x: (x + turn) % 256), s, v)).convert("RGBA")
        im.putalpha(souvenir.getchannel("A")); save(im, f"items/evolution/{name}.png")


def people():
    """Walking pictures of people, brought into the order of the Pokémon: down, up, left, two of each, 32 x 32."""
    for name, own, what in (("rocket_m", "rocket_m", "Team Rocket"), ("rocket_f", "rocket_f", "Team Rocket"), ("giovanni", "giovanni", "Giovanni"), ("blue", "rival", "Rivale")):
        im = picture(f"graphics/object_events/pics/people/{name}.png", what=what); strip = Image.new("RGBA", (192, 32))
        for i in range(6): strip.paste(im.crop(((i + 3) * 16, 0, (i + 3) * 16 + 16, 32)), (i * 32 + 8, 0))
        save(strip, f"people/{own}.png")
    for name, (base, dyes, on_top) in draw_gangs.FIGURES.items():
        rel = f"graphics/object_events/pics/people/{base}.png"; used.append(("Vorlagen für die Figuren der anderen Teams, umgefärbt und ergänzt von `tools/draw_gangs.py`", rel))
        save(draw_gangs.draw(Image.open(src(rel)), dyes, on_top), f"people/{name}.png")
    def base(rel): used.append(("Vorlagen für die Figur des Spielers, Kleidung gezeichnet von `tools/draw_trainer.py`", rel)); return src(rel)
    for name, im in draw_trainer.draw(base): save(im, f"people/trainer/{name}.png")


def ui():
    save(picture("graphics/text_window/std.png", "graphics/text_window/stdpal_0.pal", "Fensterrahmen"), "ui/frame.png")


def font():
    code = open(src("src/fonts.c"), encoding="utf-8").read(); table = {}
    for l in open(src("charmap.txt"), encoding="utf-8"):
        m = re.match(r"'(\\?.)'\s*=\s*([0-9A-Fa-f]{2})\s*(?:@.*)?$", l)
        if m: table.setdefault(ord(m.group(1)[-1]), int(m.group(2), 16))
    for name, (file, array, base) in FONTS.items():
        body = code[code.index(array + "["):]; body = body[body.index("{") + 1:body.index("};")]; widths = [int(v) for v in re.findall(r"\b\d+\b", re.sub(r"//.*|/\*.*?\*/", "", body))]
        im = Image.open(src(f"graphics/fonts/{file}.png")); im.load(); out = Image.new("RGBA", im.size); a, b = im.load(), out.load()
        for y in range(im.height):
            for x in range(im.width):
                if a[x, y] == 1: b[x, y] = (255, 255, 255, 255)          # 1 is the letter; its shadow is drawn by the game
        save(out, f"fonts/{name}.png"); used.append(("Schrift", f"graphics/fonts/{file}.png")); chars = []
        table[0xA0] = table[0x20]                                         # the space that does not break a line
        for u, g in sorted(table.items()): chars.append(f"char id={u} x={g % 16 * 16} y={g // 16 * 16} width={widths[g]} height=16 xoffset=0 yoffset=0 xadvance={widths[g]} page=0 chnl=15")
        open(OUT + f"fonts/{name}.fnt", "w", encoding="utf-8", newline="\n").write(f'info face="{name}" size=16 bold=0 italic=0 charset="" unicode=1 stretchH=100 smooth=0 aa=1 padding=0,0,0,0 spacing=0,0\n'
            f'common lineHeight=16 base={base} scaleW={im.width} scaleH={im.height} pages=1 packed=0\npage id=0 file="{name}.png"\nchars count={len(chars)}\n' + "\n".join(chars) + "\n")
        open(OUT + f"fonts/{name}.png.import", "w", encoding="utf-8", newline="\n").write('[remap]\n\nimporter="skip"\n')      # only the .fnt file reads it


def own():
    """Small things the sources have no picture for."""
    from PIL import ImageDraw
    for name, w, h, a in (("shadow", 18, 7, 80), ("shadow_big", 44, 15, 80)): im = Image.new("RGBA", (w, h)); ImageDraw.Draw(im).ellipse((0, 0, w - 1, h - 1), fill=(16, 20, 32, a)); save(im, f"ui/{name}.png")
    w, h = 176, 132; im = Image.new("RGBA", (w, h)); d = ImageDraw.Draw(im); d.ellipse((0, 0, w - 1, h - 1), fill=(216, 56, 40, 60))
    for i in range(0, 360, 12): d.arc((0, 0, w - 1, h - 1), i, i + 7, fill=(255, 232, 160, 255), width=2)
    save(im, "effects/warning.png")
    im = Image.new("RGBA", (128, 128)); d = ImageDraw.Draw(im); d.rounded_rectangle((0, 0, 127, 127), 24, fill=(34, 44, 68, 255), outline=(255, 212, 90, 255), width=4)
    face = picture("graphics/pokemon/charmander/overworld.png", "graphics/pokemon/charmander/overworld_normal.pal", None).crop((0, 0, 32, 32)).resize((128, 128), Image.NEAREST); im.alpha_composite(face, (0, -12)); save(im, "ui/icon.png")


def credits():
    """Table of everything that has been taken over, between two marks in CREDITS.md."""
    p = HERE + "/CREDITS.md"; t = open(p, encoding="utf-8").read(); a, z = "<!-- import: start -->", "<!-- import: end -->"; f = HERE + "/tools/imported.json"
    known = json.load(open(f, encoding="utf-8")) if os.path.exists(f) else {}
    known.update({what: [] for what, _ in used})
    for what, rel in used: rel in known[what] or known[what].append(rel)
    known = {w: sorted(v) for w, v in sorted(known.items())}; json.dump(known, open(f, "w", encoding="utf-8", newline="\n"), indent=1, ensure_ascii=False)
    body = a + "\n\n| Was | Dateien in der Vorlage |\n|---|---|\n" + "".join(f"| {w} | {', '.join('`' + x + '`' for x in v)} |\n" for w, v in known.items()) + "\n" + z
    if a not in t: return
    t = t[:t.index(a)] + body + t[t.index(z) + len(z):]
    open(p, "w", encoding="utf-8", newline="\n").write(t)


def main():
    global SOURCE
    q = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); q.add_argument("--source", default=SOURCE); q.add_argument("--only", choices=("pokemon", "moves", "effects", "items", "people", "ui", "font", "own")); o = q.parse_args()
    SOURCE = species_source.source = o.source.replace("\\", "/").rstrip("/")
    if not os.path.isdir(src("graphics/pokemon")): sys.exit(f"No sources found in {SOURCE}")
    for part, make in (("pokemon", pokemon), ("moves", moves), ("effects", effects), ("items", items), ("people", people), ("ui", ui), ("font", font), ("own", own)):
        if o.only == part or o.only is None and part != "moves": make(); print("done:", part)
    credits()


if __name__ == "__main__":
    main()
