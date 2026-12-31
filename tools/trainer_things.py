"""More things for the trainer, see draw_trainer.py: name: (hides the hair, views, views in which it lies behind the figure).
Rows have 16 or 32 letters. Those of 32 reach beside the figure, and HALF ones are its right half."""


def swap(views, old, new): return {v: (first, [r.translate(str.maketrans(old, new)) for r in rows]) for v, (first, rows) in views.items()}


def turned(rows): return [r[::-1] for r in rows]


def around(first, rows, back=None):
    """The same from everywhere, from behind mirrored or with other rows."""
    return {"d": (first, rows), "u": (first, back or turned(rows)), "l": (first, rows)}


def wings(first, left):
    """`left` is the left one of two. From the side only one is to be seen."""
    both = [r + r[::-1] for r in left]
    return {"d": (first, both), "u": (first, both), "l": (first, ["." * 12 + r[::-1] + "." * 4 for r in left])}


def tail(first, half): return {"d": (first, ["." * 16 + r for r in half]), "u": (first, ["." * 13 + r + "..." for r in half]), "l": (first, ["." * 13 + r + "..." for r in half])}


def held(first, half, front=16, side=7, ahead=None):
    """In the hand that is on the right from the front. `front` and `side` are how far it stands from the left. Tall things have a small `side`, so that the
    face stays free, and `ahead` are other rows for there."""
    def at(left, rows): return [("." * left + r)[:32].ljust(32, ".") for r in rows]
    return {"d": (first, at(front, half)), "u": (first, [r[::-1] for r in at(front, half)]), "l": (first, at(side, ahead or half))}


def slung(first, rows):
    """Over the shoulder, so that the upper end stands beside the head."""
    wide = ["." * 11 + r + "." * 5 for r in rows]
    return {"d": (first, wide), "u": (first, ["." * 9 + r + "." * 7 for r in rows]), "l": (first, wide)}


def ball(top): return held(23, [r.replace("r", top) for r in [".....kkkk.......", "....krwrrk......", "....krrrrk......", "....kkwwkk......", "....kwwwwk......", ".....kkkk......."]])


def balloon(top, low):
    return held(2, [r.replace("r", top).replace("R", low) for r in ["........kkkk....", ".......krrrrk...", "......krwrrrrk..", "......krwrrrrk..", "......krrrrrrk..", ".......krrrrk...", "........kRRk....", ".........kk.....",
        ".........w......", ".........w......", "..........w.....", "..........w.....", ".........w......", ".........w......", "........w.......", "........w.......", ".......w........", ".......w........", "......w.........", "......w.........", "......w.........", "......w........."]], side=3)


PIRATE = ["....kkkkkkkk....", "..kkmmmmmmmmkk..", ".kmmmmwwwwmmmmk.", "kmmmmwkwwkwmmmmk", "kmmmmmwwwwmmmmmk", "kmmmmmwkkwmmmmmk", "kggggggggggggggk", ".kkkkkkkkkkkkkk."]
BUNNY = ["...kkk....kkk...", "...kwk....kwk..."] + ["...kwpk..kpwk..."] * 5 + ["....kwk..kwk....", "....kkk..kkk...."]
ROD = ["...........hh...", "...........hkw..", "..........hh.w..", "..........hk..w.", ".........tk...w.", ".........tk...w.", "........tk....w.", "........tk....w.", ".......tk.....w.", ".......tk....krk", "......tk.....rwr", "......tk.....kwk", ".....hkk........", ".....hksk.......", "....hk.kk.......", "....kk.........."]

MORE = {
    "santa_hat": (True, around(10, ["......kkkk......", "....kkrrrrkk....", "...krrrrrrrrkkk.", "..krrrrrrrrrrwwk", "..kRrrrrrrrRkwwk", ".kwwwwwwwwwwwwk.", ".kswwwwwwwwwwsk.", "..kkkkkkkkkkkk.."]), ""),
    "chef_hat": (True, around(6, ["....kkkkkkkk....", "..kkwwwwwwwwkk..", ".kwwwwwwwwwwwwk.", ".kwwswwwwwwswwk.", ".kwwswwwwwwswwk.", "..kwwswwwwswwk..", "...kwswwwwswk...", "...kwswwwwswk...", "..kwwwwwwwwwwk..", "..kssssssssssk..", "..kkkkkkkkkkkk.."]), ""),
    "cowboy_hat": (True, around(8, ["....kkk..kkk....", "...khhhkkhhhk...", "...khhhhhhhhk...", "...khhhhhhhhk...", "..khhhhhhhhhhk..", "..kHHHHggHHHHk..", "kk.kkkkkkkkkk.kk", "khkhhhhhhhhhhkhk", ".khhhhhhhhhhhhk.", "..kkkkkkkkkkkk.."]), ""),
    "pirate_hat": (True, around(9, PIRATE, [r.replace("w", "m") if i in (2, 4) else "kmmmmmmmmmmmmmmk" if i in (3, 5) else r for i, r in enumerate(PIRATE)]), ""),
    "pokeball_hat": (True, around(10, ["......kkkk......", "....kkrrrrkk....", "...krwrrrrrrk...", "..krwrrrrrrrrk..", "..krrrrrrrrrrk..", ".krrrrrkkrrrrrk.", ".kkkkkkwwkkkkkk.", ".kwwwwwkkwwwwwk.", "..kkkkkkkkkkkk.."]), ""),
    "miner_helmet": (True, around(10, ["......kkkk......", "....kkyyyykk....", "...kyyyeeyyyk...", "..kyyyewweyyyk..", "..kyyyyeeyyyyk..", ".kYyyyyyyyyyyYk.", ".kYYYYYYYYYYYYk.", "kkkkkkkkkkkkkkkk"],
                                 ["......kkkk......", "....kkyyyykk....", "...kyyyyyyyyk...", "..kyyyyyyyyyyk..", "..kyyyyyyyyyyk..", ".kYyyyyyyyyyyYk.", ".kYYYYYYYYYYYYk.", "kkkkkkkkkkkkkkkk"]), ""),
    "knight_helmet": (True, around(9, ["......rRRR......", ".....rrrRR......", "....kkrrkkkk....", "...kssssssssk...", "..kswwssssssdk..", "..kswsssssssdk..", ".ksssssssssssdk.", ".kssssssssssssk.", ".kdkkkkkkkkkkdk.", ".ksk........ksk.", ".ksk........ksk.", ".ksk........ksk.", ".kssk......kssk.", "..kkk......kkk.."],
                                  ["......RRRr......", "......RRrrr.....", "....kkkkrrkk....", "...kssssssssk...", "..kdsssssswwsk..", "..kdssssssswsk..", ".kdssssssssssssk"[:15] + ".", ".kssssssssssssk.", ".kssssssssssssk.", ".kssssssssssssk.", ".kdssssssssssdk.", ".kddddddddddddk.", "..kkkkkkkkkkkk.."]), ""),
    "magikarp_hat": (True, around(8, ["......kggk......", "gg..kkrrrrkk....", "gGgkrrrrrrrrk...", ".gGrrRrrRrrwwk..", ".gGrRrrRrrrwkwk.", "gGgrrrrrrrrrwwk.", "gg.krrrrrrrrrppk", "...ygrrrrrrrrkk.", "..kkkkkkkkkkkk.."]), ""),
    "halo": (False, around(5, ["....gggggggg....", "..ggyyyyyyyygg..", "..gG........Gg..", "....GGGGGGGG...."]), ""),
    "devil_horns": (False, around(8, ["..k..........k..", ".kRk........kRk.", ".krRk......kRrk.", "..krrk....krrk..", "...kkk....kkk..."]), ""),
    "beret": (True, around(11, ["........kk......", "....kkkkkkkk....", "..kkrrrrrrrrkk..", ".krrwrrrrrrrrrk.", ".krwrrrrrrrrrRk.", ".krrrrrrrrrrRRk.", "..kRRRRRRRRRRk..", "...kkkkkkkkkk..."]), ""),
    "graduation_cap": (True, around(8, ["......kkkk......", "...kkkddddkkk...", "kkkddddddddddkkk", "kmmddddddddddmgk", ".kkkmmddddmmkkg.", "...kkkmmmmkkk.g.", "...kmmkkkkmmk.g.", "...kmmmmmmmmk.gg", "...kkkkkkkkkk.gg"]), ""),
    "viking_helmet": (True, around(7, ["kk............kk", "kwk..........kwk", "kwwk..kkkk..kwwk", "kswwkkssgskkwwsk", ".ksskwssgsskssk.", "..kkkwssgssdkk..", "...kssssgsssdk..", "..kGggggggggGGk.", "..kGkggkggkggGk.", "...kkkkkkkkkkk.."]), ""),
    "mushroom_hat": (True, around(7, ["......kkkk......", "....kkrwwrkk....", "...krrwwwwrrk...", "..krrrrwwrrrrk..", ".kwwrrrrrrrrwwk.", "kwwwwrrrrrrwwwwk", "kwwwwrrwwrrwwwwk", "krwwrrwwwwrrwwrk", "kRRRRRwwwwRRRRRk", ".kkkkkkkkkkkkkk."]), ""),
    "frog_hat": (True, around(7, ["..kkkk....kkkk..", ".kwwwwk..kwwwwk.", ".kwkkwk..kwkkwk.", ".kwkkwkkkkwkkwk.", ".kllllllllllllk.", ".kllllllllllllk.", "kllkllllllllkllk", "kpplkkkkkkkklppk", ".kLLLLLLLLLLLLk.", "..kkkkkkkkkkkk.."],
                             ["..kkkk....kkkk..", ".kllllk..kllllk.", ".kllllk..kllllk.", ".kllllkkkkllllk.", ".kllllllllllllk.", ".kllllllllllllk.", "kllllllllllllllk", "kllllllllllllllk", ".kLLLLLLLLLLLLk.", "..kkkkkkkkkkkk.."]), ""),
    "gengar_hat": (True, around(6, ["..kk........kk..", "..kvk......kvk..", "..kvvkkkkkkvvk..", "..kvvvvvvvvvvk..", ".kvvrkvvvvkrvvk.", ".kvvrrkvvkrrvvk.", ".kvvvvvvvvvvvvk.", ".kvkwwkwwkwwkvk.", ".kvvkwwkwwkkvvk.", ".kVVVVVVVVVVVVk.", "..kkkkkkkkkkkk.."],
                               ["..kk........kk..", "..kvk......kvk..", "..kvvkkkkkkvvk..", "..kvvvvvvvvvvk..", ".kvvvVvvvvVvvvk.", ".kvvvvvvvvvvvvk.", ".kvvvvVvvVvvvvk.", ".kvvvvvvvvvvvvk.", ".kvvvvvvvvvvvvk.", ".kVVVVVVVVVVVVk.", "..kkkkkkkkkkkk.."]), ""),
    "tiara": (False, around(10, [".......yy.......", "......yeey......", "..y..yyeeyy..y..", "..yy.ygyygy.yy..", "..ygpygGGgypgy..", "...GGG....GGG..."]), ""),
    "cat_ears": (False, around(8, ["..kk........kk..", "..kmk......kmk..", "..kmpk....kpmk..", "..kmppk..kppmk..", "...kkkk..kkkk..."]), ""),
    "bunny_ears": (False, around(2, BUNNY), ""),
    "eevee_ears": (False, around(4, [".kk..........kk.", ".khk........khk.", ".khHk......kHhk.", ".khHHk....kHHhk.", "..khHHk..kHHhk..", "...khHk..kHhk...", "....khk..khk....", "....kkk..kkk...."]), ""),
    "flower_crown": (False, around(12, ["...p..y..p..y...", "..pgpyoypgpyoy..", ".LlpLlyLlpLlyLl."]), ""),
    "bow": (False, around(8, ["...kkk....kkk...", "..kppPk..kPppk..", "..kpppPkkPpppk..", "..kppPkPPkPppk..", "...kkk.kk.kkk..."]), ""),
    "glasses_3d": (False, {"d": (19, ["..wwwwwwwwwwww..", "...wrrw..wbbw...", "...wwww..wwww..."]), "l": (19, ["..wwwwwwww......", "..wrrw..........", "..wwww.........."])}, ""),
    "monocle": (False, {"d": (19, [".........ggg....", "........g.e.g...", ".........ggg....", "............g...", "............g..."]), "l": (19, ["...ggg..........", "..g.e.g.........", "...ggg..........", "......g.........", "......g........."])}, ""),
    "moustache": (False, {"d": (22, ["....HkHHHHkH....", "...HH......HH..."]), "l": (22, ["..HkHH..........", ".....HH........."])}, ""),
    "beard": (False, {"d": (21, ["..ww........ww..", "...wwwwwwwwww...", "...wwwskkswww...", "....wwwwwwww....", ".....wwwwww....."]), "l": (21, [".......ww.......", "..wwwwwww.......", "..wwwwww........", "...wwww.........", "....ww.........."])}, ""),
    "plaster": (False, {"d": (20, ["...........tt...", "..........twTt..", "...........tt..."]), "l": (20, [".....tt.........", "....twTt........"])}, ""),
    "blush": (False, {"d": (21, ["...pp......pp...", "...P........P..."]), "l": (21, ["....pp..........", "....P..........."])}, ""),
    "full_beard": (False, {"d": (20, ["..H..........H..", "..HH........HH..", "...HHhHHHHhHH...", "....hhHkkHhh....", ".....HhhhhH....."]), "l": (20, ["........HH......", ".......HHH......", "..HhHHHHH.......", "..kHhhHH........", "...HHHH........."])}, ""),
    "pixel_glasses": (False, {"d": (19, ["..kkkkkkkkkkkk..", "...kwkk..kwkk...", "...kkwk..kkwk...", "....kk....kk...."]), "l": (19, ["..kkkkkkkkk.....", "..kwkk..........", "..kkwk..........", "...kk..........."])}, ""),
    "carnival_mask": (False, {"d": (18, [".vv..........vv.", ".vVvvvv..vvvvVv.", "..vvkkvggvkkvv..", "...vkkv..vkkv...", "....vv....vv...."]), "l": (18, ["........vv......", "..vvvvvvVv......", "..vkkvvv........", "..vkkv..........", "...vv..........."])}, ""),
    "clown_nose": (False, {"d": (21, [".......rr.......", ".......rr......."]), "l": (21, ["..rr............", "..rr............"])}, ""),
    "pikachu_cheeks": (False, {"d": (21, ["...rr......rr...", "...rr......rr..."]), "l": (21, ["....rr..........", "....rr.........."])}, ""),
    "ski_goggles": (False, {"d": (18, [".kwwwwwwwwwwwwk.", ".kooyyooooooook.", ".kooooooooooook.", "..kkkkkkkkkkkk.."]), "l": (18, ["..wwwwwwwwwwww..", "..oyyookkkkkkk..", "..ooooookkkkkk..", "..kkkkk........."]), "u": (19, ["..kkkkkkkkkkkk..", "..kkkkkkkkkkkk.."])}, ""),
    "ninja_mask": (False, {"d": (21, ["..mmmmmmmmmmmm..", "..mddddddddddm..", "...mmmmmmmmmm..."]), "l": (21, ["..mmmmmmmmmmm...", "..mdddmmmmmm....", "...mmmmmmm......"]), "u": (21, ["..mmmmmmmmmmmm..", "......mmmm......"])}, ""),
    "bow_tie": (False, {"d": (24, [".....rr..rr.....", "....rrrRRrrr....", ".....rr..rr....."]), "l": (24, ["....rr..........", "....rrR.........", "....rr.........."])}, ""),
    "bandana": (False, {"d": (23, ["...RRRRRRRRRR...", "...RrwrrrrwrR...", "....RrrwwrrR....", ".....RrrrrR.....", "......RrrR......", ".......RR......."]), "l": (23, ["....RRRRRRR.....", "...RrwrrwrR.....", "...RrrrrR.......", "....RrR.........", ".....R.........."]), "u": (23, ["...RRRRRRRRRR...", "...RrrrRRrrrR...", "......Rr.rR....."])}, ""),
    "pearls": (False, {"d": (23, ["....w......w....", "....sw....ws....", ".....swwwws.....", "......swws......"]), "l": (23, ["....ww..........", "....sww.........", "....ww.........."]), "u": (23, ["....wswswswsw..."])}, ""),
    "bell": (False, {"d": (23, ["...rrrrrrrrrr...", "......kggk......", "......gyyg......", "......gkkg......", ".......gg......."]), "l": (23, ["...rrrrrrr......", "...kgk..........", "...gyg..........", "...gkg.........."]), "u": (23, ["...rrrrrrrrrr..."])}, ""),
    "tie": (False, {"d": (24, ["......wrrw......", ".......RR.......", ".......rr.......", ".......rr......."]), "l": (24, ["....wr..........", ".....R..........", ".....r..........", ".....r.........."])}, ""),
    "gold_chain": (False, {"d": (23, ["....g......g....", ".....g....g.....", "......gyyg......", ".......gG......."]), "l": (23, ["....gg..........", "....yg..........", "....g..........."]), "u": (23, ["....gggggggg...."])}, ""),
    "medal": (False, {"d": (23, [".....r....b.....", "......r..b......", "......gyyg......", "......gyGg......", ".......GG......."]), "l": (23, ["....rb..........", "....rb..........", "...gyg..........", "...gGg.........."]), "u": (23, ["....rrrrbbbb...."])}, ""),
    "flower_chain": (False, {"d": (23, ["...p........y...", "...oy......po...", "....pyopyopy....", ".....opyopy....."]), "l": (23, ["....pyopy.......", "....oypo........"]), "u": (23, ["...pyopyopyop..."])}, ""),
    "angel_wings": (False, wings(17, ["..ww............", ".wwsw...........", "wwswww..........", "wswwsww.........", "wwswwsww........", ".wwswwswww......", "..wwswwwwww.....", "...wwwwww.......", "....www........."]), "d"),
    "dragon_wings": (False, wings(16, ["kk..............", "kCkk............", "kCCCkk..........", ".kcCCCkk........", ".kccCCCCk.......", ".kckccCCkkk.....", ".kk.kccCCCk.....", "....kckkkk......", ".....k.........."]), "d"),
    "butterfly_wings": (False, wings(16, [".kkkk...........", "kvvvvk..........", "kvppvvk.........", "kvppvvvkk.......", ".kvvvvvvvk......", "..kkvvvvvk......", ".kvppvvkk.......", ".kvpvvk.........", "..kkkk.........."]), "d"),
    "pikachu_tail": (False, tail(16, ["..........kkkk..", ".........kyyyyk.", "........kyyyyk..", ".......kyyyyk...", "........kyyk....", ".......kyyk.....", "......khhk......", ".....khhk.......", "....khk........."]), "d"),
    "eevee_tail": (False, tail(17, ["........kkkk....", ".......kttttk...", "......kthhhttk..", "......khhhhhhk..", ".....khhhhhhhk..", ".....khhhhhkk...", "....khhhkkk.....", "....kkkk........"]), "d"),
    "charmander_tail": (False, tail(14, ["..........r.....", ".........rrr....", ".........ryor...", "........royyr...", "........ryywr...", ".........ryrk...", "..........koTk..", ".........koook..", "........koook...", "......kkoook....", ".....kooook.....", ".....kookk......", "....kkkk........"]), "d"),
    "shell": (False, {"d": (23, ["..kwk......kwk..", "..kwk......kwk..", "...kwk....kwk...", "...kkk....kkk..."]), "u": (20, [".....kkkkkk.....", "...kkhhhhhhkk...", "..khhtttttthhk..", ".khHttttttttHhk.", ".kHhHttttttHhHk.", ".khhhHHHHHHhhhk.", ".khtthHhhHhtthk.", ".kwhhhHhhHhhhwk.", "..kwwhhhhhhwwk..", "...kkwwwwwwkk...", ".....kkkkkk....."]), "l": (21, [".........wwk....", "........wkhkk...", ".......wkhhhhk..", ".......wkhtthhk.", ".......wkhtthHk.", ".......wkhhhhHk.", ".......wkHhhHk..", "........wkHHk...", ".........wkk...."])}, ""),
    "bulb": (False, {"d": (16, ["..LLL......LLL..", ".LlllL....LlllL.", "LllL..L..L..LllL", ".LL..........LL."]), "u": (15, ["......kkkk......", ".....klllLk.....", "....klllllLk....", "...kllLlllLLk...", "..kllLlllLllLk..", ".kllLllllLlllLk.", ".kllLlllLllllLk.", ".kLlllLlllLllLk.", "LkkLLllLLlLLLkkL", "LllkkkkkkkkkkllL", ".LLllLLLLLLllLL.", "...LLL....LLL..."]), "l": (17, ["..........kkk...", ".........klLLk..", "........klllLLk.", ".......klllLllLk", ".......klLlllLLk", ".......kLllLllLk", "........kkLLLkk.", ".......LllkkkllL", "........LL...LL."])}, "d"),
    "jetpack": (False, {"d": (22, ["ksk.........." + "ksk", "krk.........." + "krk", "kskR........R" + "ksk"[:3], "ksk.........." + "ksk", "kdk.........." + "kdk", ".o............o.", "oyo..........oyo", ".o............o."]), "u": (19, ["..kkk......kkk..", ".kswsk....kswsk.", ".krrrk....krrrk.", ".kswskkkkkkswsk.", ".kswsksggskswsk.", ".kswskkkkkkswsk.", ".kddsk....kddsk.", "..kkk......kkk..", "..oyo......oyo..", "..oyo......oyo..", "...o........o..."]), "l": (19, ["..........kkk...", ".........kswsk..", ".........krrrk..", ".........kswsk..", ".........kswsk..", ".........kswsk..", ".........kddsk..", "..........kkk...", "..........oyo...", "..........oyo...", "...........o...."])}, "d"),
    "sword": (False, slung(15, [".............kk.", "...........gkhk.", "............ghk.", "...........wsgg.", "..........wsk...", ".........wsk....", "........wsk.....", ".......wsk......", "......wsk.......", ".....wsk........", "....wsk.........", "....kk.........."]), "dl"),
    "guitar": (False, slung(15, [".............kkk", "............khhk", "...........khk..", "..........khk...", ".....kkk.khk....", "....koookhk.....", "...koooowok.....", "..kooowkkwk.....", "..koookkoook....", "..kooooooook....", "...kkooookk.....", ".....kkkk......."]), "dl"),
    "poke_ball": (False, ball("r"), ""), "great_ball": (False, ball("b"), ""), "master_ball": (False, ball("v"), ""),
    "balloon_red": (False, balloon("r", "R"), ""), "balloon_yellow": (False, balloon("y", "Y"), ""),
    "flower": (False, held(20, [".....prp........", "....prgrp.......", ".....prp........", "......l.........", "....l.l.........", ".....ll.........", "......l........."]), ""),
    "ice_cream": (False, held(20, [".....kkk........", "....kpppk.......", "....kpwpk.......", "....kwwwk.......", "....ktTtk.......", ".....ktk........", "......k........."]), ""),
    "lantern": (False, held(22, ["....kkkkk.......", "...k.....k......", "...kkkkkkk......", "...kyywyyk......", "...kywwwyk......", "...kyywyyk......", "...kkkkkkk......"]), ""),
    "walking_stick": (False, held(14, ["....kkk.........", "...kthhk........", "...kk.khk.......", ".....kthk......."] + ["......tH........"] * 12 + ["......kk........"]), ""),
    "fishing_rod": (False, held(12, ROD, side=1, ahead=turned(ROD)), ""),
    "bug_net": (False, held(9, [".....kkkkk......", "....kw.w.wk.....", "....k.w.w.k.....", "....kw.w.wk.....", ".....kw.wk......", "......kkk......."] + [".......h........"] * 13), ""),
    "flag": (False, held(9, ["......kkkkkkkk..", "......hvvvyyyk..", "......hvvvyyyk..", "......hyyyvvvk..", "......hyyyvvvk..", "......hkkkkkkk.."] + ["......h........."] * 14), ""),
    "ultra_ball": (False, held(23, [".....kkkk.......", "....kggmmk......", "....kgmmgk......", "....kkwwkk......", "....kwwwwk......", ".....kkkk......."]), ""),
    "umbrella": (False, held(4, ["........k.......", ".....kkkrkkk....", "...kkrrkwkrrkk..", "..krrrkwwwkrrrk.", ".krrrrkwwwkrrrrk", ".krrrkwwwwwkrrrk", ".kkrkkkwkwkkkrkk", ".k.k...kkk...k.k"] + ["........s......."] * 13 + ["......k.h.......", "......khk......."], front=14, side=2), ""),
    "wand": (False, held(13, ["........g.......", ".......gyg......", ".....ggywygg....", "......gyyyg.....", "......gygyg.....", "......gk.g......", "......kv........", "......kv........", ".....kv.........", ".....kv.........", "....kv..........", "....kk.........."], side=2), ""),
    "microphone": (False, held(19, [".....kkkk.......", "....kswssk......", "....ksssdk......", "....kdsddk......", ".....kggk.......", ".....kmmk.......", ".....kmmk.......", ".....kmmk.......", "......kk........"], side=2), ""),
    "torch": (False, held(13, [".......r........", "......ro........", "......oor.......", ".....royor......", ".....oyyoo......", ".....oywyr......", "......oyo.......", ".....kkkkk......", "......hhk.......", "......hHk.......", "......hHk.......", "......hHk.......", ".......k........"], side=2), ""),
    "book": (False, held(21, ["....kkkkkkk.....", "....kbbbbbwk....", "....kbyybbwk....", "....kbyybbwk....", "....kbbbbbwk....", "....kbbbbbwk....", "....kBBBBBkk....", ".....kkkkkk....."]), ""),
    "lollipop": (False, held(17, ["....kkkkk.......", "...kpwwppk......", "...kwpppwk......", "...kwpwpwk......", "...kpwwppk......", "....kkkkk.......", "......w.........", "......w.........", "......w.........", "......s........."], side=2), ""),
    "trophy": (False, held(19, ["...kkkkkkkk.....", "..kgkyggGkgk....", "..kgkyggGkgk....", "...kkyggGkk.....", ".....kgGk.......", "......kk........", ".....kggk.......", "....kkkkkk......"]), ""),
}
