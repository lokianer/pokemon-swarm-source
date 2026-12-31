"""Hairstyles for the trainer, see draw_trainer.py: heads of other figures, and some drawn on a bald one. They go on bodies without a head."""
from PIL import Image

# Lines of the eyes that are not 20
EYES = {name: 21 for name in "boy lass youngster girl_1 school_kid_m psychic_m camper picnicker bug_catcher".split()} | {"rocker": 19, "rs_brendan": 19, "steven": 19}
SHORT = "boy cooltrainer_m rocker black_belt psychic_m blue prof_oak steven giovanni brock koga lance bruno lt_surge blaine bill".split()    # nothing hangs below the chin
RIBBONS = ("girl_3",)     # something in the hair below the ears belongs to the head
CHIN = 2    # lines from the eyes to the chin
HAIR, CLOTHES, SKIN = 1, 2, 3
SIDES = 32

# Hairstyle: the figure whose head it is
HEADS = {f"style_{name}": name for name in "boy lass girl_1 girl_3 cooltrainer_m cooltrainer_f rocker beauty black_belt crush_girl psychic_m hex_maniac woman_2 blue prof_oak steven giovanni misty brock erika koga sabrina lance agatha bruno lt_surge blaine daisy bill".split()}


def eyes(name): return EYES.get(name, 20)


def without_head(name, picture, parts):
    """The figure from the chin down. Where long hair lay on the back, there are clothes."""
    body, which = picture.copy(), parts.copy()
    to, part = body.load(), which.load()
    for frame in range(9):
        left, first = frame * SIDES, eyes(name) + CHIN + 1 + (frame > 2)
        shoulders = beside_the_chin(to, part, left, first)
        for y in range(SIDES):
            line = range(left, left + SIDES)
            gone = [x for x in line if (x, y) not in shoulders] if y < first else []
            if y >= first and any(part[x, y][0] == HAIR for x in line):
                shown = [x for x in line if to[x, y][3]]
                for row in (shown, shown[::-1]):     # from both sides: an edge, and hair behind it
                    run = 1 if part[row[0], y][0] != HAIR else 0
                    count = run
                    while count < len(row) and part[row[count], y][0] == HAIR: count += 1
                    if run < count < len(row) - 4: gone += row[:count]
            for x in gone: to[x, y] = (0, 0, 0, 0); part[x, y] = (0, 0, 0)
            for x in line:
                if part[x, y][0] == HAIR:
                    if not left + 10 <= x < left + 22: to[x, y] = (0, 0, 0, 0); part[x, y] = (0, 0, 0)
                    else: part[x, y] = (CLOTHES, 1, 0); to[x, y] = cloth(picture, parts)
        close_the_neck(to, part, left, first)
    return body, which


def close_the_neck(to, part, left, first):
    """A dark line where the shoulders begin, as other figures have it. The head covers its middle."""
    for y in (first, first - 1):
        row = [x for x in range(left + 9, left + 23) if to[x, y + 1][3]]
        for x in row[1:-1]:
            if not to[x, y][3]: to[x, y] = (16, 16, 24, 255); part[x, y] = (0, 0, 0)


def beside_the_chin(to, part, left, first):
    """Shoulders that begin higher than the chin ends. Without them there would be a gap below the ears."""
    found, y = set(), first - 1
    line = range(left, left + SIDES)
    face = [x for x in line if part[x, y][0] == SKIN]
    if not face: return found
    for x in line:
        if to[x, y][3] and part[x, y][0] != HAIR and to[x, y + 1][3] and part[x, y + 1][0] != HAIR and not (face[0] - 1 < x < face[-1] + 1) \
                and not any(part[x + i, y][0] == HAIR for i in (1, -1) if x + i in line): found.add((x, y))
    return found


def cloth(picture, parts):
    """Its clothes in the middle shade, or in another if it has none."""
    a, b = picture.load(), parts.load()
    for shade in (1, 0, 2):
        for y in range(SIDES):
            for x in range(SIDES * 9):
                if b[x, y][:2] == (CLOTHES, shade): return a[x, y]
    return a[16, 26]


def head(name, picture, parts):
    """Down, up and left, with the eyes in line 20, and with the hair that hangs over the shoulders."""
    sheet, which = Image.new("RGBA", (96, 32)), Image.new("RGB", (96, 32))
    a, b, to, part = picture.load(), parts.load(), sheet.load(), which.load()
    down = 20 - eyes(name)
    for x in range(96):
        for y in range(SIDES):
            if not a[x, y][3] or not 0 <= y + down < SIDES: continue
            near = [(x + i, y + j) for i, j in ((1, 0), (-1, 0), (0, -1)) if x // 32 == (x + i) // 32]
            hangs = b[x, y][0] == HAIR or not b[x, y][0] and any(0 <= n[0] < 96 and b[n][0] == HAIR for n in near)
            if y <= eyes(name) + CHIN or hangs and y < 27 and name not in SHORT: to[x, y + down] = a[x, y]; part[x, y + down] = b[x, y]
    if name not in RIBBONS: tidy(sheet, which)
    return sheet, which


def tidy(sheet, which):
    """Beside and below the chin nothing of the collar stays: neither its colours nor its outline."""
    to, part = sheet.load(), which.load()
    skin = {part[x, y][1]: to[x, y] for x in range(96) for y in range(32) if part[x, y][0] == SKIN}
    for place in range(3):
        for y in range(21, 27):
            line = range(place * 32, place * 32 + 32)
            face = [x for x in line if part[x, y][0] == SKIN] if y <= 20 + CHIN else []
            for x in line:
                if not to[x, y][3] or part[x, y][0] in (HAIR, SKIN): continue
                beside_hair = any(x + i in line and part[x + i, y][0] == HAIR for i in (1, -1)) or part[x, y - 1][0] == HAIR
                is_dark = max(to[x, y][:3]) < 90
                if is_dark and (beside_hair or face and face[0] - 1 <= x <= face[-1] + 1): continue
                if face and face[0] < x < face[-1] and max(to[x, y][:3]) - min(to[x, y][:3]) > 60:
                    to[x, y] = skin.get(2, skin[1]); part[x, y] = (SKIN, 2 if 2 in skin else 1, 0)
                elif not (face and face[0] < x < face[-1]): to[x, y] = (0, 0, 0, 0); part[x, y] = (0, 0, 0)


def bald(sheet, which):
    """The same head with skin for hair."""
    sheet, which = sheet.copy(), which.copy()
    to, part = sheet.load(), which.load()
    skin = {part[x, y][1]: to[x, y] for x in range(96) for y in range(32) if part[x, y][0] == SKIN}
    for x in range(96):
        rows = [y for y in range(32) if to[x, y][3]]
        for y in rows:
            if part[x, y][0] != HAIR: continue
            edge = y == rows[0] or not to[x - 1, y][3] or not to[x + 1, y][3]
            shade = 2 if edge or y > 20 and x // 32 == 1 else 0 if y < 16 and x % 32 in (13, 14, 15) and x // 32 != 1 else 1
            to[x, y] = skin.get(shade, skin[1]); part[x, y] = (SKIN, shade, 0)
    return sheet, which


# Drawn on a head, in the three shades of the hair: l light, m middle, d dark. (bald, first line, front, back, side), 16 letters wide, or 24
DRAWN = {
    "style_bald": (True, 0, [], [], []),
    "style_mohawk": (True, 5, [".......d........", "......dld.d.....", "....d.dlddld....", "....dddllmmd....", "....dlllmlmd....", ".....dllmmmd....", ".....dlmlmd.....", ".....dllmmd.....", "......dlmd......", "......dlmd......", "......dmmd......", ".......dd......."],
                     [".......d........", ".....d.dld......", "....dlddld.d....", "....dmmlldd.....", "....dmlmmmd.....", ".....dmmlmd.....", ".....dlmmmd.....", ".....dmmlmd.....", ".....dlmmd......", "......dmld......", "......dlmd......", "......dmld......", "......dlmd......", "......dmmd......", "......dmmd......", ".......dd......."],
                     ["......d...d.....", "...d.dld.dld.d..", "..dlddlldllddld.", "..dllllllllmlmd.", "..ddlllllmmmmmdd", "....ddlmmmmlmmmd", "......ddmmmmmmd.", "........ddmmlmd.", "..........dmmmdd", "...........dmmmd", "...........dmmd.", "...........dmd..", "............d..."]),
    "style_afro": (False, 5, ["........dddddddd........", "......ddmllllmmmdd......", ".....dmllllllmmmmmd.....", "....dmlllmllmmmmmmmd....", "...dmlllllmmmmmmlmmmd...", "...dmllmlmmmlmmmmmmmd...", "..dmllllmmmmmmmmmlmmmd..", "..dmlmmmmmlmmmmmmmmmmd..", "..dmmmmmmmmmmmmmlmmmmd..", "..dmmmlmmmmmmmmmmmmmmd..", "..dmmmmm........mmmmmd..", "..dmmmm..........mmmmd..", "..dmmmm..........mmmmd..", "...dmmm..........mmmd...", "...dmmm..........mmmd...", "....ddd..........ddd...."],
                   ["........dddddddd........", "......ddmllllmmmdd......", ".....dmllllllmmmmmd.....", "....dmlllmllmmmmmmmd....", "...dmlllllmmmmmmlmmmd...", "...dmllmlmmmlmmmmmmmd...", "..dmllllmmmmmmmmmlmmmd..", "..dmlmmmmmlmmmmmmmmmmd..", "..dmmmmmmmmmmmmmlmmmmd..", "..dmmmlmmmmmmmmmmmmmmd..", "..dmmmmmmmlmmmmlmmmmmd..", "..dmmmmmmmmmmmmmmmmmmd..", "..dmmlmmmmmmlmmmmmmmmd..", "...dmmmmmmmmmmmmmlmmd...", "...dmmmmlmmmmmmmmmmmd...", "....dmmmmmmmlmmmmmmd....", ".....ddmmmmmmmmmmdd.....", ".......dddddddddd......."],
                   ["........dddddddd........", "......ddmllllmmmdd......", ".....dmllllllmmmmmd.....", "....dmlllmllmmmmmmmd....", "...dmlllllmmmmmmlmmmd...", "...dmllmlmmmlmmmmmmmd...", "...dmlllmmmmmmmmmlmmmd..", "...dmmmmmmlmmmmmmmmmmd..", "...dmmmmmmmmmmmmlmmmmd..", "...dmmlmmmmmmmmmmmmmmd..", "....dmm....mmlmmmmmmmd..", "...........mmmmmmlmmmd..", "...........mmmmmmmmmmd..", "............mmlmmmmmd...", "............mmmmmmmmd...", ".............dmmmmdd....", "..............dddd......"]),
    "style_bun": (False, 8, ["......dddd......", ".....dllmmd.....", ".....dlmmmd.....", ".....dmmmmd.....", "......dddd......"], None, [".........dddd...", "........dllmmd..", "........dlmmmd..", "........dmmmmd..", ".........dddd..."]),
    "style_buns": (False, 9, ["..ddd......ddd..", ".dllmd....dllmd.", ".dlmmd....dlmmd.", ".dmmmd....dmmmd.", "..ddd......ddd.."], None, [".......ddd......", "......dllmd.....", "......dlmmd.....", "......dmmmd.....", ".......ddd......"]),
    "style_pigtails": (False, 16, ["...dd..............dd...", "..dlld............dlld..", ".dllmd............dmmmd.", ".dlmmd............dmmmd.", ".dlmd..............dmmd.", ".dlmd..............dmmd.", ".dmmd..............dmmd.", "..dmd..............dmd..", "..dmd..............dmd..", "...d................d..."], None,
                       ["..............dd........", ".............dlld.......", ".............dllmd......", ".............dlmmd......", ".............dlmmd......", "..............dmmd......", "..............dmmd......", "..............dmmd......", "...............dd......."]),
    "style_spikes": (False, 8, ["......d..d......", "...d.dld.dld.d..", "..dlddld.dlddld.", "..dlldlldlldlmd.", ".ddllllllllmmmd.", ".dllllllllmmmmdd", "..dllllllmmmmmd."], None, ["......d...d.....", "...d.dld.dld.d..", "..dlddld.dlddld.", "..dlldlldlldlmdd", "..dllllllllmmmmd", ".dllllllllmmmmd.", "..dllllllmmmmmd."]),
    "style_curls": (False, 8, ["....ddd.ddd.....", "...dlmmdllmddd..", ".ddlmmmmmmdlmmd.", ".dlmmdlmmdlmmmd.", ".dmmdlmmmmmmdmmd", "dlmdmmmmdlmmmlmd", "dmmmmdlmmmmdmmmd", ".dmdlmmdmmmmlmd.", "dlmmmd....dmmmmd", "dmmmd......dmmmd", ".dmd........dmd.", "dlmd........dlmd", "dmmd........dmmd", ".dd..........dd."],
                    ["....ddd.ddd.....", "...dlmmdllmddd..", ".ddlmmmmmmdlmmd.", ".dlmmdlmmdlmmmd.", ".dmmdlmmmmmmdmmd", "dlmdmmmmdlmmmlmd", "dmmmmdlmmmmdmmmd", ".dmdlmmdmmmmlmd.", "dlmmmmmdlmmmmmmd", "dmmdlmmmmmdlmmmd", ".dmmmmdlmmmmmmd.", "dlmmdmmmmdlmdlmd", "dmmdlmmdmmmmmmmd", ".dd.dmmddmmddd..", ".....dd..dd....."],
                    ["....ddd.ddd.....", "...dlmmdllmddd..", "..dlmmmmmmdlmmd.", "..dmmdlmmdlmmmd.", ".dlmdlmmmmmmdmmd", ".dmmmmmmdlmmmlmd", "..dmmdlmmmmdmmmd", "...ddmmdmmmmlmd.", "......dmmdlmmmmd", ".......dmmmmmmmd", "........dmdlmmd.", "........dlmmdlmd", "........dmmdmmmd", ".........dd.ddd."]),
    "style_side_tail": (False, 12, ["..................ddd...", ".................dlllmd.", ".................dllmmmd", ".................dlmmmmd", "..................dlmmmd", "..................dlmmmd", "...................dlmmd", "...................dlmmd", "...................dmmmd", "...................dmmd.", "....................dmd.", "....................dd.."], None,
                        [".............dd.........", "............dlld........", "...........dllmmd.......", "...........dlmmmd.......", "...........dlmmmd.......", "............dlmmd.......", "............dlmmd.......", "............dmmmd.......", "............dmmd........", ".............dd........."]),
    "style_braid": (False, 20, ["...........dd...", "..........dlmd..", "..........dmmd..", "...........dd...", "..........dlmd..", "..........dmmd..", "...........dd...", "...........dm..."], ["......dllmd.....", "......dmmmd.....", ".......ddd......", "......dllmd.....", "......dmmmd.....", ".......ddd......", "......dllmd.....", ".......dmd......", ".......dm......."],
                    ["...........dlmd.", "...........dmmd.", "............dd..", "...........dlmd.", "...........dmmd.", "............dd..", "...........dlmd.", "............dm.."]),
    "style_quiff": (False, 8, ["......ddddd.....", "....ddlllllmd...", "...dlllllllmmd..", "..dllldlllmmmd..", "..dlldllldmmmd..", "...ddllldmmmdd.."], ["......ddddd.....", "....ddllllmdd...", "...dmlllllmmmd..", "..dmmmllmmmmmd..", "..dmmmmlmmmmmd..", "..dmmmmmmmmmmd.."], [".....ddd........", "..dddllldd......", ".dlllllllmdd....", ".dllllllmmmmdd..", "..ddlllmmmmmmmd.", "....ddlmmmmmmmd."]),
    "style_long": (False, 18, [".dm..........md."] + [".dlm........mmd."] * 8 + ["..dd........dd.."], ["..dmmmmmmmmmmd.."] + [".dlmmlmmmmlmmmd."] * 8 + ["..dmmdmmmmdmmd..", "...dd.dddd.dd..."], ["........mmmmmd.."] + ["........mmlmmmd."] * 8 + [".........dddd..."]),
}


def drawn(name, plain):
    """On the head `plain`, which is a pair of picture and parts."""
    is_bald, first, front, back, side = DRAWN[name]
    sheet, which = bald(*plain) if is_bald else (plain[0].copy(), plain[1].copy())
    to, part = sheet.load(), which.load()
    shades = {plain[1].load()[x, y][1]: plain[0].load()[x, y] for x in range(96) for y in range(32) if plain[1].load()[x, y][0] == HAIR}
    for place, rows in enumerate((front, [r[::-1] for r in front] if back is None else back, side)):
        for i, row in enumerate(rows):
            assert len(row) in (16, 24), (name, len(row), row)
            for x, ink in enumerate(row):
                if ink == ".": continue
                at, shade = (place * 32 + (32 - len(row)) // 2 + x, first + i), "lmd".index(ink)
                to[at] = shades[shade]; part[at] = (HAIR, shade, 0)
    return sheet, which
