"""Pictures for the trainer that the player puts together: figures of FireRed whose hair, skin and clothes can be dyed, and things to
wear that are drawn here.  python tools/draw_trainer.py <source>   (import_assets.py calls it as well)

Every sheet has cells of 32 x 32. A figure has nine: down, up and left standing, then two walking ones each. Beside it lies a sheet
that says which part a pixel belongs to: red is the part (1 hair, 2 clothes, 3 skin, 4 what covers the legs), green the shade from 0, the
lightest. Blue 1: the legs have the colours of the clothes, so they are dyed with them as long as nobody chooses others.
A thing has three: down, up, left. It is drawn for eyes in line 20. Full magenta erases the figure, half transparent pixels lie behind it.
"""
import pathlib, sys
from PIL import Image
from trainer_hair import DRAWN, HEADS, drawn, head, without_head
from trainer_things import MORE, swap

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "assets/people/trainer"
PEOPLE = "graphics/object_events/pics/people/"
HEAD_ENDS = 24
# hair: where and which colours of the palette from light to dark, the same for the clothes
FIGURES = {
    "boy": ("h", "567", "bl", "89a"), "man": ("h", "567", "bl", "89a"), "cooltrainer_m": ("h", "89a", "bl", "bcd"), "rocker": ("h", "567", "bl", "bcd"),
    "school_kid_m": ("h", "9a", "bl", "89a"), "psychic_m": ("h", "89a", "bl", "567"), "lass": ("hb", "67d", "bl", "89a"), "beauty": ("hb", "567", "bl", "8bca"),
    "cooltrainer_f": ("h", "89a", "bl", "bcd"), "crush_girl": ("h", "567", "bl", "89a"), "hex_maniac": ("hbl", "cd", "bl", "89a"), "woman_2": ("h", "567", "bl", "89a"),
}
NEW = ("youngster camper picnicker bug_catcher black_belt hiker sailor scientist chef gentleman rich_boy fisher maniac channeler girl_1 girl_3 captain policeman rs_brendan rs_may blue prof_oak giovanni lorelei steven rocket_m rocket_f "
       "misty brock lt_surge erika koga sabrina blaine bruno agatha lance bill daisy nurse old_woman old_man_2 pokefan_m pokefan_f reporter_m reporter_f expert_m worker_m clerk gym_guy cameraman unused_woman running_triathlete_f").split()
FIGURES.update({name: None for name in NEW})
TRIPLES = ("567", "89a", "bcd")
INKS = dict(k="101018", w="f8f8f8", s="b0b8c8", d="585868", m="303040", r="e04040", R="983038", g="f8d048", G="b88020", b="4878c8", B="284888", n="203058", y="f8e070", Y="d8a838",
            t="e8c078", T="a87840", p="f078a8", P="b03870", v="8860c0", V="503080", e="88d8f8", h="885838", H="583820", o="f09038", O="a85018", l="80c858", L="388038", c="70d8c8", C="308890")


def cap(light, mid, dark):
    """A cap with a white field and a brim."""
    INKS.update({"1": light, "2": mid, "3": dark})
    return {"d": (10, ["......kkkk......", "....kk2222kk....", "...k22222222k...", "..k222wwww222k..", "..k22wwwwww22k..", ".k222wwwwww222k.", ".k233333333332k.", ".kk3111111113kk.", "...kkkkkkkkkk..."]),
            "u": (10, ["......kkkk......", "....kk2222kk....", "...k22222222k...", "..k2222222222k..", "..k2222222222k..", ".k222222222222k.", ".k222222222222k.", ".k333333333333k.", "..kkkkkkkkkkkk.."]),
            "l": (10, ["......kkkkk.....", "....kk22222kk...", "...k222222222k..", "..k2ww2222222k..", "..k2ww22222222k.", "..k22222222222k.", ".k333332222222k.", "k1111113333333k.", "kkkkkkkk.kkkkk.."])}


CAPS = {"cap_red": ("f88080", "e04040", "983038"), "cap_blue": ("90b8f0", "4878c8", "284888"), "cap_green": ("a8e090", "58a848", "306030"), "cap_black": ("707080", "404050", "282834"),
    "cap_white": ("ffffff", "e0e4ec", "9098a8"), "cap_yellow": ("fff0a0", "f0c038", "a07018"), "cap_pink": ("ffc8e0", "f078a8", "b03870"), "cap_purple": ("b8a0e8", "8860c0", "503080")}
# name: (hides the hair above line 17, view: (first line, rows))
THINGS = {
    "straw_hat": (True, {"d": (9, ["......TTTT......", "....TTttttTT....", "...TttttttttT...", "...TyttttttyT...", "..TttttttttttT..", "..TrrrrrrrrrrT..", ".TRRRRRRRRRRRRT.", "TtttttttttttttyT", "TTtttttttttttyTT", "..TTTTTTTTTTTT.."]),
                         "u": (9, ["......TTTT......", "....TTttttTT....", "...TttttttttT...", "...TttttttttT...", "..TttttttttttT..", "..TrrrrrrrrrrT..", ".TRRRRRRRRRRRRT.", "TttttttttttttttT", "TTttttttttttttTT", "..TTTTTTTTTTTT.."]),
                         "l": (9, [".....TTTTTT.....", "....TttttttT....", "...TttttttttT...", "...TyttttttttT..", "..TtttttttttttT.", "..TrrrrrrrrrrrT.", ".TRRRRRRRRRRRRT.", "TtttttttttttttyT", "TTttttttttttttTT", "..TTTTTTTTTTTT.."])}),
    "beanie": (True, {"d": (7, ["......kkkk......", ".....kwwssk.....", ".....kwsssk.....", "....kkkssskk....", "...kbbbbbbbbk...", "..kbbbbbbbbbbk..", "..kbbbbbbbbbbk..", ".kbbbbbbbbbbBBk.", ".kwwwwwwwwwwwwk.", ".ksswsswsswsssk.", "..kkkkkkkkkkkk.."]),
                      "u": (7, ["......kkkk......", ".....kwwssk.....", ".....kwsssk.....", "....kkkssskk....", "...kbbbbbbbbk...", "..kbbbbbbbbbbk..", "..kbbbbbbbbbbk..", ".kbbbbbbbbbbBBk.", ".kwwwwwwwwwwwwk.", ".ksswsswsswsssk.", "..kkkkkkkkkkkk.."]),
                      "l": (7, [".......kkkk.....", "......kwwssk....", "......kwsssk....", "....kkkkssskk...", "...kbbbbbbbbbk..", "..kbbbbbbbbbbBk.", "..kbbbbbbbbbbBk.", "..kbbbbbbbbbBBk.", ".kwwwwwwwwwwwwk.", ".ksswsswsswsssk.", "..kkkkkkkkkkkk.."])}),
    "top_hat": (True, {v: (5, ["...kkkkkkkkkk...", "...kddmmmmmmk...", "...kddmmmmmmk...", "...kdmmmmmmmk...", "...kdmmmmmmmk...", "...kdmmmmmmmk...", "...kdmmmmmmmk...", "...kdmmmmmmmk...", "...krrrrrrrrk...", "...kRRRRRRRRk...", ".kkkkkkkkkkkkkk.", "kddddmmmmmmmmmmk", ".kkkkkkkkkkkkkk."]) for v in "dul"}),
    "party_hat": (False, {v: (3, [".......gg.......", "......gyyg......", "......kGGk......", "......kppk......", ".....kpppPk.....", ".....kwwwsk.....", "....kpppppPk....", "....keeeeebk....", "...kpppppppPk...", "...kyyyyyyyYk...", "...kkkkkkkkkk..."]) for v in "dul"}),
    "witch_hat": (True, {"d": (3, ["........kkk.....", ".......kvvVk....", "......kvvVkk....", "......kvvVk.....", ".....kvvvVk.....", ".....kvvvvVk....", "....kvvvvvVk....", "....kvvvvvvVk...", "...kvvvvvvvVk...", "...kvvvvvvvVk...", "..kggggggggggk..", "..kGGGyyGGGGGk..", ".kkvvvvvvvvvVkk.", "kvvvvvvvvvvvvVVk", ".kkkkkkkkkkkkkk."]),
                         "u": (3, [".....kkk........", "....kvvVk.......", "....kkvvVk......", ".....kvvVk......", ".....kvvvVk.....", "....kvvvvVk.....", "....kvvvvvVk....", "...kvvvvvvVk....", "...kvvvvvvvVk...", "...kvvvvvvvVk...", "..kggggggggggk..", "..kGGGGGGGGGGk..", ".kkvvvvvvvvvVkk.", "kvvvvvvvvvvvvVVk", ".kkkkkkkkkkkkkk."]),
                         "l": (3, ["..........kkk...", "........kkvvVk..", ".......kvvVkkk..", "......kvvvVk....", "......kvvvVk....", ".....kvvvvVk....", ".....kvvvvvVk...", "....kvvvvvvVk...", "...kvvvvvvvVk...", "...kvvvvvvvvVk..", "..kgggggggggggk.", "..kGyyGGGGGGGGk.", ".kkvvvvvvvvvVkk.", "kvvvvvvvvvvvvVVk", ".kkkkkkkkkkkkkk."])}),
    "crown": (False, {v: (7, ["..k....kk....k..", ".kgk..kyyk..kgk.", ".kgyk.kggk.kygk.", ".kggykggggkyggk.", ".kgggggrrgggggk.", ".kgbggrrrrggbgk.", ".kGGGGGGGGGGGGk.", "..kkkkkkkkkkkk.."]) for v in "dul"}),
    "pikachu_ears": (False, {"d": (4, [".kk..........kk.", ".kkk........kkk.", ".kyyk......kyyk.", ".kyyyk....kyyyk.", "..kyyyk..kyyyk..", "...kyyyk.kyyk...", "....kyyk.kyk....", "...kkkkkkkkkk...", "..kyyyyyyyyyyk..", "..kk........kk.."]),
                             "u": (4, [".kk..........kk.", ".kkk........kkk.", ".kYYk......kYYk.", ".kYYYk....kYYYk.", "..kYYYk..kYYYk..", "...kYYYk.kYYk...", "....kYYk.kYk....", "...kkkkkkkkkk...", "..kyyyyyyyyyyk..", "..kk........kk.."]),
                             "l": (4, ["..........kkk...", ".........kkkk...", "........kyyk....", ".......kyyyk....", "......kyyyk.....", "......kyyk......", "......kyk.......", ".....kkkkkk.....", "......kyyk......", "......kyyk......", "......kyyk......", "......kkkk......"])}),
    "headband": (False, {"d": (15, ["..RRRRRRRRRRRR..", ".RrrrrwwwwrrrrR.", "..RRRRRRRRRRRR.."]), "u": (15, ["..RRRRRRRRRRRR..", ".RrrrrrrrrrrrrR.", "..RRRRRRRRRRRR..", ".......RrrR.....", "......Rrr.Rr....", "......Rr...Rr..."]), "l": (15, ["..RRRRRRRRRRRR..", "..rwwrrrrrrrrrRR", "..RRRRRRRRRRRRrr", "..............Rr"])}),
    "headphones": (False, {"d": (10, ["....kkkkkkkk....", "..kkddddddddkk..", "..kdk......kdk..", ".kdk........kdk.", ".kdk........kdk.", ".kk..........kk.", "kkk..........kkk", "krrk........krrk", "krrk........krrk", "krRk........kRrk", "kkk..........kkk"]),
                           "u": (10, ["....kkkkkkkk....", "..kkddddddddkk..", "..kdk......kdk..", ".kdk........kdk.", ".kdk........kdk.", ".kk..........kk.", "kkk..........kkk", "krrk........krrk", "krrk........krrk", "krRk........kRrk", "kkk..........kkk"]),
                           "l": (10, [".......kkk......", ".......kdk......", ".......kdk......", ".......kdk......", ".......kdk......", ".......kdk......", "......kkkkk.....", ".....krrrrrk....", ".....krrRrrk....", ".....krrrrrk....", "......kkkkk....."])}),
    "sunglasses": (False, {"d": (19, ["..kkkkkkkkkkkk..", "...kmskkkkmsk...", "...kmmk..kmmk...", "....kk....kk...."]), "l": (19, ["..kkkkkkkk......", "..kmsk..........", "..kmmk..........", "...kk..........."])}),
    "glasses": (False, {"d": (19, ["...kkkk..kkkk...", "..kk.ekkkk.ekk..", "...ke.k..ke.k...", "...kkkk..kkkk..."]), "l": (19, ["...kkkk.........", "...k.ekkkk......", "...ke.k.........", "...kkkk........."])}),
    "heart_glasses": (False, {"d": (18, ["...p.p....p.p...", "..PpwpPPPPpwpP..", "...ppp....ppp...", "....p......p...."]), "l": (18, ["...p.p..........", "...pwpPPPP......", "...ppp..........", "....p..........."])}),
    "eyepatch": (False, {"d": (17, ["..........kkkk..", "........kk......", "....kkkkk.......", "....kmmk........", "....kmmk........", ".....kk........."]), "l": (17, ["......kkkkkkk...", "....kkk.........", "...kmmk.........", "...kmmk.........", "....kk.........."]), "u": (17, ["..kkkkkkkkkkkk.."])}),
    "mask": (False, {"d": (22, ["...wwwwwwwwww...", "....wwsssswww...", ".....wwwwww....."]), "l": (22, ["...wwwwwww......", "...wwssww.......", "....www........."])}),
    "scarf_red": (False, {"d": (23, ["...RRRRRRRRRR...", "..RrrrrrrrrrrR..", "...RRRRRRrrRR...", ".........RrrR...", ".........RrrR...", "..........RR...."]), "u": (23, ["...RRRRRRRRRR...", "..RrrrrrrrrrrR..", "...RRRRRRRRRR..."]), "l": (23, ["....RRRRRRR.....", "...RrrrrrrrR....", "....RRRRRrrR....", "........RrrR....", ".........RR....."])}),
    "cape": (False, {"d": (23, ["..RRRR....RRRR..", "..RrrrRggRrrrR..", "_RRR........RRR_", "_Rrr________rrR_", "_Rrr________rrR_", "_Rrrr______rrrR_", "RrrrrrrrrrrrrrrR", "RRRRRRRRRRRRRRRR"]), "u": (23, ["...RRRRRRRRRR...", "..RrrrrrrrrrrR..", "..RrrrrrrrrrrR..", ".RrrrrRrrRrrrrR.", ".RrrrrRrrRrrrrR.", ".RrrrRrrrrRrrrR.", "RrrrrRrrrrRrrrrR", "RRRRRRRRRRRRRRRR"]),
                     "l": (23, ["......RRRRRR....", ".....RrrrrrrR...", "........RrrrR...", "........RrrrrR..", "........RrrrrR..", "........RrrrrrR.", "........RrrrrrrR", "........RRRRRRRR"])}),
    "backpack": (False, {"d": (23, ["....Bb....bB....", "....Bb....bB....", "....Bb....bB....", "....Bb....bB...."]), "u": (23, ["....kkkkkkkk....", "...kbbbbbbbbk...", "...kbbbbbbbbk...", "...kBBBggBBBk...", "...kbbbkkbbbk...", "...kbbbbbbbbk...", "....kkkkkkkk...."]), "l": (23, ["......Bbkkkk....", ".......Bbbbbk...", ".......BbbbbBk..", ".......kbbbbBk..", ".......kbbbBBk..", "........kkkkk..."])}),
}
# The same in other colours: name, of what, and which inks for which
DYED = [("scarf_blue", "scarf_red", "rR", "bB"), ("scarf_green", "scarf_red", "rR", "lL"), ("scarf_yellow", "scarf_red", "rR", "gG"), ("scarf_black", "scarf_red", "rR", "dm"),
    ("beanie_red", "beanie", "bB", "rR"), ("beanie_green", "beanie", "bB", "lL"), ("wizard_hat", "witch_hat", "vV", "bB"), ("sunglasses_gold", "sunglasses", "km", "gn"),
    ("cape_blue", "cape", "rR", "bB"), ("cape_black", "cape", "rR", "mk"), ("cape_purple", "cape", "rR", "vV"), ("cape_gold", "cape", "rRg", "gGr"),
    ("backpack_red", "backpack", "bB", "rR"), ("backpack_green", "backpack", "bB", "lL")]
# The same for what lies in trainer_things.py
DYED_MORE = [("beret_blue", "beret", "rR", "bB"), ("beret_black", "beret", "rR", "dm"), ("umbrella_blue", "umbrella", "r", "b"), ("tie_blue", "tie", "rR", "bB"), ("bandana_blue", "bandana", "rR", "bB"),
    ("balloon_blue", "balloon_red", "rR", "bB"), ("bow_blue", "bow", "pP", "bB"), ("bow_red", "bow", "pP", "rR"), ("mushroom_hat_green", "mushroom_hat", "rR", "lL"), ("torch_blue", "torch", "royR", "beeB")]
BEHIND = {name: "d" for name in ("cape", "cape_blue", "cape_black", "cape_purple", "cape_gold")}  # in this view lines from 25 on lie behind the figure


def rgba(colour, alpha=255): return tuple(int(colour[i:i + 2], 16) for i in (0, 2, 4)) + (alpha,)


def guess(pixels):
    """The palettes of the game hold their colours in threes: the one that covers most of the head and the one that covers most of the body."""
    def most(rows, but=""):
        count = {three: sum("%x" % pixels[x, y] in three for y in rows for x in range(48)) for three in TRIPLES if three != but}
        return max(count, key=count.get)
    hair = most(range(8, 20))
    return "h", hair, "bl", most(range(24, 32), hair)


def legs(pixels):
    """The three colours below the belt."""
    return max(TRIPLES, key=lambda three: sum("%x" % pixels[x, y] in three for y in (28, 29, 30) for x in range(48)))


def walking(pixels):
    """Those who only stand: they go down by one pixel and lift one foot, then the other."""
    for view in range(3):
        for turn in range(2):
            to = (3 + view * 2 + turn) * 16
            for y in range(31, 0, -1):
                for x in range(16): pixels[to + x, y] = pixels[view * 16 + x, y - 1]
            for x in range(16):
                pixels[to + x, 0] = pixels[0, 0]
                if view == 2 and (x < 8) == bool(turn) or view < 2 and (x < 8) == bool(turn): pixels[to + x, 31] = pixels[0, 0]


def figure(source, name):
    """Its picture, the parts and the line of its eyes."""
    base = Image.open(source); palette = base.getpalette()
    is_still = base.width < 144
    if is_still:
        whole = Image.new("P", (144, 32), base.getpixel((0, 0))); whole.paste(base.crop((0, 0, 48, 32)), (0, 0)); base = whole
    pixels = base.load()
    if is_still: walking(pixels)
    where_hair, hair, where_clothes, clothes = FIGURES.get(name) or guess(pixels)
    trousers = legs(pixels)
    picture, parts = Image.new("RGBA", (288, 32)), Image.new("RGB", (288, 32))
    to, part = picture.load(), parts.load()
    for frame in range(9):
        for y in range(32):
            here = "h" if y < HEAD_ENDS + (frame > 2) else "b" if y < 28 + (frame > 2) else "l"
            for x in range(16):
                index = pixels[frame * 16 + x, y]
                if index == pixels[0, 0]: continue
                at, key = (frame * 32 + 8 + x, y), "%x" % index
                to[at] = tuple(palette[index * 3:index * 3 + 3]) + (255,)
                if index in (1, 2, 3): part[at] = (3, index - 1, 0)
                elif here in where_hair and key in hair: part[at] = (1, hair.index(key) + (len(hair) == 2), 0)
                elif here == "l" and key in trousers: part[at] = (4, trousers.index(key), int(set(trousers) & set(clothes) != set()))
                elif here in where_clothes and key in clothes: part[at] = (2, min(clothes.index(key), 2), 0)
    return picture, parts


def thing(hides, views, behind="", behind_from=25):
    sheet = Image.new("RGBA", (96, 32)); to = sheet.load()
    for place, view in enumerate("dul"):
        if view not in views: continue
        first, rows = views[view]
        if hides:
            for y in range(17):
                for x in range(32): to[place * 32 + x, y] = (255, 0, 255, 255)
        for i, row in enumerate(rows):
            assert len(row) in (16, 32), (len(row), row)
            for x, ink in enumerate(row):
                if ink in "._": continue
                to[place * 32 + (32 - len(row)) // 2 + x, first + i] = rgba(INKS[ink], 128 if view in behind and first + i >= behind_from else 255)
    return sheet


def draw(open_source):
    """Gives (name, picture) for every sheet. `open_source` finds a file of the game."""
    for name, old, ink, other in DYED: THINGS[name] = (THINGS[old][0], swap(THINGS[old][1], ink, other))
    for name, old, ink, other in DYED_MORE: MORE[name] = (MORE[old][0], swap(MORE[old][1], ink, other), MORE[old][2])
    for name in FIGURES:
        picture, parts = figure(open_source(f"{PEOPLE}{name}.png"), name)
        for end, above, below in zip(("", "_parts"), (picture, parts), without_head(name, picture, parts)):
            both = Image.new(above.mode, (288, 64)); both.paste(above, (0, 0)); both.paste(below, (0, 32))
            yield name + end, both
    heads = {style: head(name, *figure(open_source(f"{PEOPLE}{name}.png"), name)) for style, name in HEADS.items()}
    heads |= {style: drawn(style, heads["style_boy"]) for style in DRAWN}
    for style, (picture, parts) in heads.items():
        yield style, picture
        yield style + "_parts", parts
    for name, colours in CAPS.items():
        yield name, thing(True, cap(*colours))
    for name, (hides, views) in THINGS.items():
        yield name, thing(hides, views, BEHIND.get(name, ""))
    for name, (hides, views, behind) in MORE.items():
        yield name, thing(hides, views, behind, 0)


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for name, picture in draw(lambda rel: pathlib.Path(sys.argv[1]) / rel):
        picture.save(OUT / f"{name}.png")
