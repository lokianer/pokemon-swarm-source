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


def held(first, half):
    """In the hand that is on the right from the front."""
    return {"d": (first, ["." * 16 + r for r in half]), "u": (first, [r[::-1] + "." * 16 for r in half]), "l": (first, ["." * 7 + r + "." * 9 for r in half])}


def slung(first, rows):
    """Over the shoulder, so that the upper end stands beside the head."""
    wide = ["." * 11 + r + "." * 5 for r in rows]
    return {"d": (first, wide), "u": (first, ["." * 9 + r + "." * 7 for r in rows]), "l": (first, wide)}


def ball(top): return held(23, [r.replace("r", top) for r in [".....kkkk.......", "....krwrrk......", "....krrrrk......", "....kkwwkk......", "....kwwwwk......", ".....kkkk......."]])


def balloon(top, low):
    return held(2, [r.replace("r", top).replace("R", low) for r in ["........kkkk....", ".......krrrrk...", "......krwrrrrk..", "......krwrrrrk..", "......krrrrrrk..", ".......krrrrk...", "........kRRk....", ".........kk.....",
        ".........w......", ".........w......", "..........w.....", "..........w.....", ".........w......", ".........w......", "........w.......", "........w.......", ".......w........", ".......w........", "......w.........", "......w.........", "......w.........", "......w........."]])


PIRATE = ["....kkkkkkkk....", "..kkmmmmmmmmkk..", ".kmmmmwwwwmmmmk.", "kmmmmwkwwkwmmmmk", "kmmmmmwwwwmmmmmk", "kmmmmmwkkwmmmmmk", "kggggggggggggggk", ".kkkkkkkkkkkkkk."]
BUNNY = ["...kkk....kkk...", "...kwk....kwk..."] + ["...kwpk..kpwk..."] * 5 + ["....kwk..kwk....", "....kkk..kkk...."]
ROD = ["." * (15 - i // 2) + "s" + "." * (i // 2) if i < 2 else "." * (14 - i * 9 // 16) + ("h" if i > 11 else "t") + "." * (i * 9 // 16) + ("s" if i < 14 else ".") for i in range(16)]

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
    "cat_ears": (False, around(8, ["..kk........kk..", "..kmk......kmk..", "..kmpk....kpmk..", "..kmppk..kppmk..", "...kkkk..kkkk..."]), ""),
    "bunny_ears": (False, around(2, BUNNY), ""),
    "eevee_ears": (False, around(4, [".kk..........kk.", ".khk........khk.", ".khHk......kHhk.", ".khHHk....kHHhk.", "..khHHk..kHHhk..", "...khHk..kHhk...", "....khk..khk....", "....kkk..kkk...."]), ""),
    "flower_crown": (False, around(12, ["...p..y..p..y...", "..pgpyoypgpyoy..", ".LlpLlyLlpLlyLl."]), ""),
    "bow": (False, around(8, ["...kkk....kkk...", "..kppPk..kPppk..", "..kpppPkkPpppk..", "..kppPkPPkPppk..", "...kkk.kk.kkk..."]), ""),
    "glasses_3d": (False, {"d": (19, ["..wwwwwwwwwwww..", "...wrrw..wbbw...", "...wwww..wwww..."]), "l": (19, ["..wwwwwwww......", "..wrrw..........", "..wwww.........."])}, ""),
    "monocle": (False, {"d": (19, [".........ggg....", "........g.e.g...", ".........ggg....", "............g...", "............g..."]), "l": (19, ["...ggg..........", "..g.e.g.........", "...ggg..........", "......g.........", "......g........."])}, ""),
    "moustache": (False, {"d": (22, ["....HkHHHHkH....", "...HH......HH..."]), "l": (22, ["..HkHH..........", ".....HH........."])}, ""),
    "beard": (False, {"d": (21, ["..ww........ww..", "...wwwwwwwwww...", "...wwwskkswww...", "....wwwwwwww....", ".....wwwwww....."]), "l": (21, [".......ww.......", "..wwwwwww.......", "..wwwwww........", "...wwww.........", "....ww.........."])}, ""),
    "clown_nose": (False, {"d": (21, [".......rr.......", ".......rr......."]), "l": (21, ["..rr............", "..rr............"])}, ""),
    "pikachu_cheeks": (False, {"d": (21, ["...rr......rr...", "...rr......rr..."]), "l": (21, ["....rr..........", "....rr.........."])}, ""),
    "ski_goggles": (False, {"d": (18, [".kwwwwwwwwwwwwk.", ".kooyyooooooook.", ".kooooooooooook.", "..kkkkkkkkkkkk.."]), "l": (18, ["..wwwwwwwwwwww..", "..oyyookkkkkkk..", "..ooooookkkkkk..", "..kkkkk........."]), "u": (19, ["..kkkkkkkkkkkk..", "..kkkkkkkkkkkk.."])}, ""),
    "ninja_mask": (False, {"d": (21, ["..mmmmmmmmmmmm..", "..mddddddddddm..", "...mmmmmmmmmm..."]), "l": (21, ["..mmmmmmmmmmm...", "..mdddmmmmmm....", "...mmmmmmm......"]), "u": (21, ["..mmmmmmmmmmmm..", "......mmmm......"])}, ""),
    "bow_tie": (False, {"d": (24, [".....rr..rr.....", "....rrrRRrrr....", ".....rr..rr....."]), "l": (24, ["....rr..........", "....rrR.........", "....rr.........."])}, ""),
    "tie": (False, {"d": (24, ["......wrrw......", ".......RR.......", ".......rr.......", ".......rr......."]), "l": (24, ["....wr..........", ".....R..........", ".....r..........", ".....r.........."])}, ""),
    "gold_chain": (False, {"d": (23, ["....g......g....", ".....g....g.....", "......gyyg......", ".......gG......."]), "l": (23, ["....gg..........", "....yg..........", "....g..........."]), "u": (23, ["....gggggggg...."])}, ""),
    "medal": (False, {"d": (23, [".....r....b.....", "......r..b......", "......gyyg......", "......gyGg......", ".......GG......."]), "l": (23, ["....rb..........", "....rb..........", "...gyg..........", "...gGg.........."]), "u": (23, ["....rrrrbbbb...."])}, ""),
    "flower_chain": (False, {"d": (23, ["...p........y...", "...oy......po...", "....pyopyopy....", ".....opyopy....."]), "l": (23, ["....pyopy.......", "....oypo........"]), "u": (23, ["...pyopyopyop..."])}, ""),
    "angel_wings": (False, wings(17, ["..ww............", ".wwsw...........", "wwswww..........", "wswwsww.........", "wwswwsww........", ".wwswwswww......", "..wwswwwwww.....", "...wwwwww.......", "....www........."]), "d"),
    "dragon_wings": (False, wings(16, ["kk..............", "kCkk............", "kCCCkk..........", ".kcCCCkk........", ".kccCCCCk.......", ".kckccCCkkk.....", ".kk.kccCCCk.....", "....kckkkk......", ".....k.........."]), "d"),
    "butterfly_wings": (False, wings(16, [".kkkk...........", "kvvvvk..........", "kvppvvk.........", "kvppvvvkk.......", ".kvvvvvvvk......", "..kkvvvvvk......", ".kvppvvkk.......", ".kvpvvk.........", "..kkkk.........."]), "d"),
    "pikachu_tail": (False, tail(16, ["..........kkkk..", ".........kyyyyk.", "........kyyyyk..", ".......kyyyyk...", "........kyyk....", ".......kyyk.....", "......khhk......", ".....khhk.......", "....khk........."]), "d"),
    "eevee_tail": (False, tail(17, ["........kkkk....", ".......kttttk...", "......kthhhttk..", "......khhhhhhk..", ".....khhhhhhhk..", ".....khhhhhkk...", "....khhhkkk.....", "....kkkk........"]), "d"),
    "sword": (False, slung(15, [".............kk.", "...........gkhk.", "............ghk.", "...........wsgg.", "..........wsk...", ".........wsk....", "........wsk.....", ".......wsk......", "......wsk.......", ".....wsk........", "....wsk.........", "....kk.........."]), "dl"),
    "guitar": (False, slung(15, [".............kkk", "............khhk", "...........khk..", "..........khk...", ".....kkk.khk....", "....koookhk.....", "...koooowok.....", "..kooowkkwk.....", "..koookkoook....", "..kooooooook....", "...kkooookk.....", ".....kkkk......."]), "dl"),
    "poke_ball": (False, ball("r"), ""), "great_ball": (False, ball("b"), ""), "master_ball": (False, ball("v"), ""),
    "balloon_red": (False, balloon("r", "R"), ""), "balloon_yellow": (False, balloon("y", "Y"), ""),
    "flower": (False, held(20, [".....prp........", "....prgrp.......", ".....prp........", "......l.........", "....l.l.........", ".....ll.........", "......l........."]), ""),
    "ice_cream": (False, held(20, [".....kkk........", "....kpppk.......", "....kpwpk.......", "....kwwwk.......", "....ktTtk.......", ".....ktk........", "......k........."]), ""),
    "lantern": (False, held(22, ["....kkkkk.......", "...k.....k......", "...kkkkkkk......", "...kyywyyk......", "...kywwwyk......", "...kyywyyk......", "...kkkkkkk......"]), ""),
    "walking_stick": (False, held(15, ["....hh..........", "...h..h.........", "......h........."] + ["......h........."] * 12), ""),
    "fishing_rod": (False, held(12, ROD), ""),
    "bug_net": (False, held(9, [".....kkkkk......", "....kw.w.wk.....", "....k.w.w.k.....", "....kw.w.wk.....", ".....kw.wk......", "......kkk......."] + [".......h........"] * 13), ""),
    "flag": (False, held(9, ["......kkkkkkkk..", "......hvvvyyyk..", "......hvvvyyyk..", "......hyyyvvvk..", "......hyyyvvvk..", "......hkkkkkkk.."] + ["......h........."] * 14), ""),
    "trophy": (False, held(19, ["...kkkkkkkk.....", "..kgkyggGkgk....", "..kgkyggGkgk....", "...kkyggGkk.....", ".....kgGk.......", "......kk........", ".....kggk.......", "....kkkkkk......"]), ""),
}
