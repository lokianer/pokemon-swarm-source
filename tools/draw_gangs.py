"""Walking pictures for the gangs of all generations. The games on the Game Boy Advance have some only for Team Rocket, so the
others are drawn here: a walking figure of FireRed in other colours, with a few pixels of its own on top. import_assets.py calls this.

A colour goes to an index of the palette. In front of the index can stand where it counts: h for the head, b for the body, l for
the legs. Pixels on top have a view (d down, u up, l left), a place and a row of letters from INKS, a dot leaves the pixel alone.
"""
from PIL import Image

BODY, LEGS = 24, 28          # first lines of the body and of the legs
VIEWS = "dduull"
INKS = dict(k="1c1c26", w="f4f4f8", r="e04040", g="f2c838", b="4878c8", n="24305c", p="f060a0", o="f08030", s="a8b0c4", m="2c2c34", h="6a4028", t="8a2030", e="98d8f8", c="d05818")

SHADES = dict(red="f07068 d84048 9c2438 541424", blue="80a8e8 4878c8 30549c 182c58", navy="50689c 34487c 24305c 141c38", white="ffffff e4e8f0 a8b0c4 545c74", dark="686874 484854 2e2e38 18181f",
              teal="a0ece0 60c8c8 38909c 1c4c5c", orange="ffb050 f07828 b84418 5c1c10", pink="ff9cc8 f060a0 b03874 501838", purple="b890e0 8c60c0 5c3c90 2c1c50", green="b0e4b8 70b888 408060 1c4030",
              brown="a87850 7c5034 543420 2c1810", grey="c4c8d0 90949c 5c606c 2c3038", skin="ffd5b4 f6bd94 de9473 7b4141", mane="ffc048 f88c20 c85010 601c08")
SHADES = {name: colours.split() for name, colours in SHADES.items()}


def dye(where, indices, shade, start=0):
    """Indices of a palette from light to dark become the shades of one colour."""
    return {(part, index): SHADES[shade][min(start + i, 3)] for part in where for i, index in enumerate(indices)}


def cap_m(cap, chest, sign, sleeves, legs, shoes):
    """The grunt of Team Rocket: a cap, a shirt with a sign, long sleeves."""
    return {**dye("h", "cd7", cap, 1), ("h", "6"): SHADES[cap][2], **dye("bl", "7", legs, 3), **dye("bl", "d", chest, 1), ("b", "8"): INKS[sign], ("b", "9"): INKS[sign], ("b", "a"): INKS[sign], **dye("b", "bc", sleeves), **dye("l", "cd", legs, 1), **dye("l", "eb", shoes)}


def cap_f(cap, chest, sign, sleeves, legs, shoes, hair):
    """The same with long hair, which has the colours of the sign in the source: the sign is drawn on top again."""
    return {**cap_m(cap, chest, sign, sleeves, legs, shoes), **dye("hb", "89a", hair, 1), ("h", "9"): SHADES[hair][2]}


HORNS = [("d", 3, 11, "kk......kk"), ("d", 4, 12, "kk....kk"), ("u", 3, 11, "kk......kk"), ("u", 4, 12, "kk....kk"), ("l", 6, 11, "kk"), ("l", 7, 12, "kk")]
KNOTS = [("d", 1, 14, "n"), ("d", 14, 14, "n"), ("d", 1, 15, "bn"), ("d", 13, 15, "nb"), ("d", 7, 16, "ww"), ("d", 7, 17, "ww"), ("u", 6, 19, "nbbn"), ("u", 5, 20, "nb..bn"), ("l", 12, 17, "nn"), ("l", 13, 18, "bn"), ("l", 5, 16, "ww")]
MASK = [("d", 6, 16, "w.ww.w"), ("d", 5, 22, "mmmmmm"), ("d", 5, 23, "mmmmmm"), ("l", 4, 22, "mmm"), ("l", 5, 23, "mmm")]
STAR = [("d", 7, 13, "gg"), ("d", 6, 14, "gggg"), ("d", 7, 15, "gg"), ("d", 4, 21, "gkg..gkg"), ("d", 5, 20, "g....g"), ("l", 4, 14, "gg"), ("l", 4, 21, "gkg"), ("u", 7, 14, "gg")]
SHADES_ON = [("d", 5, 21, "kk..kk"), ("d", 5, 20, "kkkkkk"), ("l", 4, 20, "kkkk"), ("l", 4, 21, "kk")]

FIGURES = {
    "magma_m": ("rocket_m", cap_m("red", "red", "k", "red", "grey", "red"), HORNS),
    "magma_f": ("rocket_f", cap_f("red", "red", "k", "red", "grey", "red", "purple"), HORNS + [("d", 6, 25, "k.k"), ("d", 6, 26, "k.k")]),
    "maxie": ("prof_oak", {**dye("h", "567", "red", 0), **dye("bl", "ebc", "red", 0), **dye("bl", "567", "dark", 0), **dye("bl", "8d9", "dark", 1)}, [("d", 5, 20, "kk.kkk"), ("l", 4, 20, "kkk")]),
    "aqua_m": ("rocket_m", {**cap_m("blue", "dark", "m", "skin", "blue", "navy"), ("b", "c"): SHADES["skin"][1]}, KNOTS + [("d", 5, 25, "wwwww"), ("d", 5, 27, "wwwww"), ("u", 5, 25, "wwwwww"), ("u", 6, 26, "mmmmmm"), ("u", 6, 27, "wwww"), ("l", 5, 26, "ww")]),
    "aqua_f": ("rocket_f", cap_f("blue", "dark", "w", "skin", "blue", "navy", "orange"), KNOTS + [("d", 5, 25, "wwww"), ("d", 5, 27, "wwww")]),
    "archie": ("rocket_m", cap_m("blue", "navy", "w", "navy", "navy", "dark"), KNOTS + [("d", 4, 21, "h......h"), ("d", 4, 22, "hh....hh"), ("d", 5, 23, "hhhhhh"), ("d", 7, 24, "gg"), ("l", 7, 21, "h"), ("l", 6, 22, "hh"), ("l", 5, 23, "hhh")]),
    "galactic_m": ("boy", {**dye("h", "567", "teal"), **dye("b", "89a", "white", 1), **dye("bl", "567", "grey", 1), **dye("l", "89a", "white", 1)}, [("d", 6, 26, "gg"), ("d", 6, 27, "gk")]),
    "galactic_f": ("lass", {**dye("hb", "67d", "teal"), **dye("h", "bce", "teal", 1), **dye("bl", "89a", "white", 1), **dye("bl", "bc", "grey", 1)}, [("d", 6, 26, "gg")]),
    "cyrus": ("steven", {**dye("h", "bcd", "blue", 0), **dye("bl", "ebc", "white", 0), **dye("bl", "9ad", "grey", 0)}, [("d", 7, 26, "g")]),
    "plasma_m": ("rocket_m", cap_m("white", "white", "b", "dark", "dark", "dark"), [("d", 7, 12, "bb"), ("d", 7, 13, "bb"), ("l", 5, 13, "bb"), ("d", 6, 28, "kkkk")]),
    "plasma_f": ("rocket_f", cap_f("white", "white", "b", "dark", "dark", "dark", "white"), [("d", 7, 12, "bb"), ("d", 7, 13, "bb"), ("l", 5, 13, "bb"), ("d", 6, 25, "b.b"), ("d", 6, 26, "bbb")]),
    "ghetsis": ("hex_maniac", {**dye("hbl", "cd", "green", 0), **dye("bl", "896a7", "purple", 0)}, [("d", 9, 20, "r"), ("d", 9, 19, "r"), ("d", 6, 25, "gggg"), ("l", 7, 25, "gg"), ("u", 5, 27, "ggggg")]),
    "flare_m": ("scott", {**dye("h", "bcd", "red", 0), **dye("bl", "89a", "orange", 0), **dye("bl", "7", "dark", 2)}, [("d", 7, 25, "kk")]),
    "flare_f": ("beauty", {**dye("hb", "567d", "red", 0), **dye("bl", "8bca", "orange", 0)}, SHADES_ON),
    "lysandre": ("blue", {**dye("h", "567d", "mane", 0), **dye("bl", "ca", "orange", 1), **dye("bl", "57d", "dark", 1)}, [("d", 4, 22, "c......c"), ("d", 5, 23, "co..oc"), ("l", 6, 22, "oc"), ("l", 5, 23, "ooc")]),
    "skull_m": ("rocket_m", {**cap_m("dark", "dark", "w", "skin", "dark", "white"), ("b", "c"): SHADES["skin"][1]}, MASK + [("u", 5, 25, "mmmmmm"), ("u", 6, 26, "mwwmmm"), ("u", 6, 27, "mmmm")]),
    "skull_f": ("rocket_f", cap_f("dark", "dark", "w", "skin", "dark", "white", "pink"), MASK + [("d", 6, 25, "w.w")]),
    "guzma": ("rs_brendan", {**dye("h", "8", "dark", 1), **dye("bl", "d", "dark", 2), **dye("bl", "89a", "white", 1), **dye("bl", "516", "white", 0), **dye("bl", "4", "dark", 0)}, [("d", 5, 17, "ggkkgg"), ("l", 4, 17, "ggk"), ("d", 7, 25, "g"), ("d", 6, 24, "g.g")]),
    "yell_m": ("psychic_m", {**dye("h", "89a", "dark", 0), **dye("bl", "5679", "dark", 0), **dye("b", "8", "pink", 1)}, [("d", 6, 14, "ppp"), ("d", 7, 15, "ppp"), ("d", 7, 16, "ppw"), ("d", 7, 17, "pw"), ("d", 4, 21, "p"), ("d", 10, 21, "p"), ("u", 7, 14, "ppp"), ("u", 7, 15, "ppp"), ("u", 7, 16, "pp"), ("u", 7, 17, "pp"), ("l", 6, 14, "ppppp"), ("l", 7, 15, "wpppp"), ("l", 9, 16, "ppp"), ("l", 5, 22, "p")]),
    "yell_f": ("crush_girl", {**dye("h", "567", "dark", 0), **dye("h", "8a", "pink", 1), **dye("bl", "89a", "pink", 1), **dye("bl", "bce", "dark", 0), **dye("bl", "67", "dark", 1)}, [("d", 4, 21, "p"), ("d", 10, 22, "p"), ("l", 5, 22, "p")]),
    "piers": ("hex_maniac", {**dye("hbl", "cd", "white", 1), **dye("bl", "9a8", "pink", 1), **dye("bl", "67", "dark", 1)}, [("d", 6, 13, "kkkk"), ("d", 5, 14, "kkkkk"), ("d", 4, 15, "kkk"), ("d", 9, 16, "kkk"), ("u", 6, 13, "kkkk"), ("u", 3, 16, "kkk"), ("u", 9, 17, "kkkk"), ("u", 4, 20, "kkkk"), ("l", 8, 13, "kkkk"), ("l", 9, 16, "kkkk"), ("l", 11, 20, "kkk")]),
    "star_m": ("worker_m", {**dye("h", "567", "purple", 1), **dye("bl", "567", "purple", 1), **dye("b", "ec", "orange", 0)}, STAR),
    "star_f": ("rocket_f", {**cap_f("purple", "purple", "g", "purple", "dark", "white", "pink"), ("b", "8"): SHADES["pink"][1]}, STAR),
    "penny": ("girl_1", {**dye("h", "bcd", "blue", 1), **dye("bl", "567", "purple", 0), **dye("bl", "89a", "white", 1)}, [("d", 6, 14, "rrrr"), ("d", 5, 15, "r...rr"), ("d", 1, 19, "r"), ("d", 1, 20, "r"), ("d", 14, 19, "r"), ("d", 14, 20, "r"), ("d", 5, 20, "ke..ek"), ("d", 5, 21, "kk..kk"), ("u", 5, 15, "rrrrrr"), ("u", 4, 19, "rr....rr"), ("l", 8, 14, "rrr"), ("l", 12, 18, "rr"), ("l", 4, 21, "kk")]),
    "archer": ("giovanni", {**dye("h", "cd7", "teal", 0), **dye("bl", "bcd", "white", 0), ("b", "8"): INKS["r"], ("b", "e"): SHADES["dark"][1]}, [("d", 7, 25, "r")]),
}


def rgba(colour): return tuple(int(colour[i:i + 2], 16) for i in (0, 2, 4)) + (255,)


def draw(base, colours, on_top):
    """Six pictures of 32 x 32 out of the last six of nine with 16 x 32: down, up, left, two of each."""
    palette, pixels, strip = base.getpalette(), base.load(), Image.new("RGBA", (192, 32))
    for frame, view in enumerate(VIEWS):
        own = Image.new("RGBA", (16, 32)); to = own.load()
        for y in range(32):
            part = "h" if y < BODY else "b" if y < LEGS else "l"
            for x in range(16):
                index = pixels[(frame + 3) * 16 + x, y]
                if index != pixels[0, 0]:
                    dyed = colours.get((part, "%x" % index))
                    to[x, y] = rgba(dyed) if dyed else tuple(palette[index * 3:index * 3 + 3]) + (255,)
        for wanted, x, y, row in on_top:
            for i, ink in enumerate(row):
                if wanted == view and ink != "." : to[x + i, y] = rgba(INKS[ink])
        strip.paste(own, (frame * 32 + 8, 0))
    return strip
