"""Builds the tileset "mossgate_inside": the glasshouses from the inside.

Blocks with the same drawing on different ground have the ground at the end of their name: "" stone floor, "g" grass.
Drawings: mossgate_inside_art.py and mossgate_art.py.
"""
import mapkit as k, mossgate_art as M, mossgate_inside_art as A
from tilesetkit import *

BASE = k.Pair("gTileset_GeneralSummer", "gTileset_ViridianCity")
TENDED, WILD, VINES, GROWN, PROPS, WATER = 7, 8, 9, 10, 11, 12
PALETTES = {n: dict(enumerate(c)) for n, c in ((TENDED, A.TENDED), (WILD, A.WILD), (VINES, A.VINES), (GROWN, A.GROWN), (PROPS, A.PROPS), (WATER, A.WATER))}
LIGHTS = {WATER: [0, 11, 12, 14]}                   # bulbs, and the pool of light: slot 14 has the colour of the floor, so it can not be seen by day
MAT = 0x65                                          # MB_SOUTH_ARROW_WARP
FLOWERS = ((11, 12), (12, 1), None)                 # vines of the three valves: red, yellow, without flowers
BLACK = [(10,) * 16] * 16; EMPTY = [(0,) * 16] * 16

def half(g, rows=None, cols=None):
    """Only these rows and columns of a 16 x 16 drawing."""
    return [tuple(v if (rows is None or y in rows) and (cols is None or x in cols) else 0 for x, v in enumerate(r)) for y, r in enumerate(g)]

def build(folder):
    s = Set(BASE, folder, PALETTES, LIGHTS, empty=True)
    left, right, low = range(8), range(8, 16), range(8, 16); grass = entries(BASE, 0x001)[:4]; floor = s.quad(A.floor(0), PROPS); worn = s.quad(A.floor(1), PROPS); cracked = s.quad(A.floor(2), PROPS); grounds = (("", floor), ("g", grass))
    def piece(name, layers, w, h, ground=floor, above=(), only=None, attrs={}):
        for y in range(h):
            for x in range(w):
                part = [(cut(g, x, y), pal) for g, pal in layers]
                if (only is None or (x, y) in only) and any(any(map(any, g)) for g, _ in part): s.stack(f"{name}_{x}{y}", ground, part, y in above, attrs.get((x, y), 0))
    s.add("void", s.quad(BLACK, WATER), [0] * 4)
    # The glass wall. Column l and r are the ends, half of them lies outside the house and is black.
    wall, end, black = A.wall(), A.wall_end(), BLACK
    for name, pal, extra in (("glass", TENDED, []), ("dull", WILD, []), ("ivy", WILD, [(A.ivy(), VINES)])):
        piece(name, [(wall, pal)] + extra, 2, 3)
        for y in range(3):
            for side, turn, x, out, inn in (("l", lambda g: g, 0, left, right), ("r", M.flip, 1, right, left)):
                post = over(cut(wall, x, y), turn(cut(end, 0, y))); s.stack(f"{name}_{side}{y}", floor, [(half(black, cols=out), WATER), (half(post, cols=inn), pal)] + [(half(cut(g, x, y), cols=inn), p) for g, p in extra])
    piece("hole", [(over(wall, A.broken()), WILD)], 2, 3, only=[(0, 1), (1, 1)]); piece("ivyhole", [(over(wall, A.broken()), WILD), (A.ivy(), VINES)], 2, 3, only=[(0, 1), (1, 1)])
    for side, g in (("l", M.flip(A.web())[::-1]), ("r", A.web()[::-1])):                                    # webs in the upper corners of the wall
        two = [(0,) * 16] * 5 + list(g) + [(0,) * 16] * 11
        for y in range(2): s.stack(f"wallweb_{side}{y}", floor, [(cut(wall, 0 if side == "l" else 1, y), WILD), (cut(two, 0, y), GROWN)])
    # Side and front walls seen from above.
    for state, pal in (("", TENDED), ("w", WILD)):
        for g, ground in grounds:
            if state == "" and g == "g": continue
            for side, turn, out, inn in (("l", lambda g: g, left, right), ("r", M.flip, right, left)):
                low_, high_ = s.quad(half(black, cols=out), WATER), [0] * 4; base = [ground[i] if i % 2 == (side == "l") else low_[i] for i in range(4)]; s.once(f"side{state}{g}_{side}", base, s.quad(turn(A.side()), pal), COVERED << 29)
                corner = [WATER << 12 | s.tile(tuple(((10,) * 8,) * 8), WATER) & 0xFFF] * 4; b = list(corner); b[1 if side == "l" else 0] = ground[1 if side == "l" else 0]; s.once(f"front{state}{g}_{side}", b, s.quad(turn(A.front(0)), pal), COVERED << 29)
            b = [ground[0], ground[1]] + s.quad(half(black, rows=low), WATER)[2:]
            s.once(f"front{state}{g}_m", b, s.quad(A.front(1), pal), COVERED << 29); s.once(f"front{state}{g}_a", b, s.quad(A.front(2), pal), COVERED << 29); s.once(f"front{state}{g}_b", b, s.quad(M.flip(A.front(2)), pal), COVERED << 29)
    # Floor.
    for n, g in enumerate((floor, worn, cracked)): s.add(f"floor_{n}", g, [0] * 4)
    s.stack("floor_s", floor, [(A.shade(), PROPS)]); s.stack("grass_s", grass, [(A.shade(), PROPS)]); s.stack("exit", floor, [(A.mat(), WATER)], attr=MAT)
    for n, (g, base) in enumerate(((M.moss(), floor), (M.flip(M.moss()), worn), (M.moss()[::-1], cracked))): s.stack(f"moss_{n}", base, [(g, VINES)])
    for n in range(2): s.stack(f"rag_{n}", grass, [(A.ragged(n), PROPS)])
    for n in range(3): s.stack(f"steps_{n}", grass, [(A.steps(n), PROPS)])
    for y in range(3):
        for x in range(3):
            if (x, y) != (1, 1): s.stack(f"isle_{x}{y}", grass, [(A.kerb(x, y), PROPS)])
    for g, ground in grounds:
        for x in range(2): s.stack(f"roots{g}_{x}", ground, [(cut(M.roots(), x, 0), VINES)])
    # Beds, tables, shelves, pots.
    for n in range(4):
        for i in range(3): s.stack(f"bed{n}_{i}", floor, [(M.bed(n, i), PROPS)])
    for i in range(3): s.stack(f"bed3g_{i}", grass, [(M.bed(3, i), PROPS)])
    for i, plants in enumerate(((0, 2), (0, 1, 2, 3), (1, 3))):
        for n in plants:
            tall = [(0,) * 16] * 5 + list(M.pot(n)) + [(0,) * 16] * 11; both = over([(0,) * 16] * 16 + list(A.table(i, 1)), tall)      # pots stand on the table and reach into the row behind it
            s.stack(f"table{i}_{n}", floor, [(both[16:], PROPS)]); s.stack(f"tabletop_{n}", floor, [(both[:16], PROPS)], above=True)
    for i in range(3): s.stack(f"table{i}_x", floor, [(A.table(i, 1), PROPS)])
    piece("shelf", [(A.shelf(), PROPS)], 2, 2)
    shaded = s.quad(over(A.floor(0), A.shade()), PROPS)                                                      # right below the back wall: the shadow stays under the player
    for n in (1, 2): s.stack(f"tabletops_{n}", shaded, [(([(0,) * 16] * 5 + list(M.pot(n)))[:16], PROPS)], above=True)
    for i in range(3): s.stack(f"racktop_{i}", shaded, [(cut(A.rack(), i, 0), PROPS)], above=True); s.stack(f"table{i}_r", floor, [(cut(A.rack(), i, 1), PROPS)])
    for g, ground in grounds:
        for n in range(4): s.stack(f"pot{n}{g}", ground, [(M.pot(n), PROPS)])
        s.stack(f"can{g}", ground, [(M.can(), PROPS)]); s.stack(f"plate{g}", ground, [(M.plate(), PROPS)])
    # Water: basin and valves. The wheel fills the upper block, the pipe with its ring of paint the lower one.
    for y in range(3):
        for x in range(3): s.stack(f"basin_{x}{y}", floor, [(A.basin(x, y), WATER)])
    for n in range(2): s.stack(f"lily_{n}", floor, [(A.basin(1, 1), WATER), (A.lilies(n), PROPS)])
    for n in range(2): s.stack(f"wheel_{n}", floor, [(cut(A.valve(n), 0, 0), GROWN)], above=True)
    for n, ring in enumerate((3, 13, 7)): s.stack(f"valve_{n}", floor, [(cut(A.valve(0, ring), 0, 1), GROWN)])
    # Light.
    s.stack("lamp", floor, [(A.lamp(), WATER)], above=True)
    for y in range(2):
        for x in range(3): s.stack(f"glow_{x}{y}", floor, [(A.glow(x, y), WATER)])
    # Growth: webs between things, the curtains of vine in the gym, the palm, the roots in the back.
    for name, g in (("nw", A.web()), ("ne", M.flip(A.web())), ("sw", A.web()[::-1]), ("se", M.flip(A.web())[::-1])): s.stack(f"webg_{name}", grass, [(g, GROWN)])
    for n, f in enumerate(FLOWERS):
        g = A.curtain(0, f); s.stack(f"vines{n}_0", floor, [(cut(g, 0, 0), VINES)], above=True); s.stack(f"vines{n}_1", floor, [(cut(g, 0, 1), VINES)])
    s.stack("curled", floor, [(A.curled(), VINES)], above=True)
    piece("palm", [(A.palm(), GROWN)], 4, 5, ground=grass, above=(0, 1, 2))
    mass = [(A.rootmass(), VINES)]
    for x in range(3): s.stack(f"mass_{x}0", floor, [(cut(wall, x % 2, 2), WILD), (cut(mass[0][0], x, 0), VINES)])
    piece("mass", mass, 3, 3, ground=grass, only=[(x, y) for x in range(3) for y in (1, 2)])
    s.write(); return s
