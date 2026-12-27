"""Builds the tileset "mossgate". It starts empty. The houses come from Viridian City, everything else is drawn in mossgate_art.py:

  * the one tended glasshouse, its panes and the grass in front of it glow
  * three glasshouses that have gone wild and the palm house, they stay dark
  * the old gate, a wall, beds, pots, roots
"""
import mapkit as k, mossgate_art as A
from make_hollowbrook_tileset import BAYER, GRASS, ON_GRASS
from hollowbrook_art import LEAVES as FALLEN
from tilesetkit import *

VIRIDIAN = k.Pair("gTileset_GeneralAutumn", "gTileset_ViridianCity")
DOOR = 0x69                                     # MB_ANIMATED_DOOR
TENDED, WILD, VINES, ROOF, PROPS, DOORS = 7, 8, 9, 10, 11, 12
PALETTES = {
    TENDED: dict(enumerate(A.TENDED)), WILD: dict(enumerate(A.WILD)), VINES: dict(enumerate(A.VINES)), PROPS: dict(enumerate(A.PROPS)),
    ROOF: {**dict(enumerate(VIRIDIAN.Q["pals"][11])), 10: (222, 189, 115), 11: (197, 156, 90), 12: (172, 131, 74), 13: (139, 98, 65), 14: (106, 74, 57)},       # thatch instead of green tin
    DOORS: {**dict(enumerate(VIRIDIAN.Q["pals"][8])), 0: ON_GRASS, 3: (123, 106, 189), 4: (205, 189, 238), 5: (238, 172, 65), 12: (57, 106, 65), 13: (106, 164, 82), 14: GRASS, 15: (148, 123, 65)},
}
DORMER = {5: 6, 6: 15, 7: 5, 8: 8, 9: 6, 10: 12, 11: 13}                                    # dormer and flower boxes had a palette of their own
LIGHTS = {TENDED: [0, 6, 7, 8, 9, 10, 12, 13], DOORS: [0, 14]}
HOUSE = ((0x2A8, 0x2A9, 0x2AA, 0x2AB, 0x2AC), (0x288, 0x289, 0x28A, 0x28B, 0x28C), (0x290, 0x291, 0x292, 0x293, 0x294), (0x298, 0x299, 0x29A, 0x29B, 0x29C), (0x2A0, None, 0x2A2, 0x2A3, 0x2A4))

def light(x, y):
    """Light falling out of a glass wall onto the grass: 5 blocks wide, 2 high, drawn in dots that thin out."""
    out = []
    for j in range(16):
        row = []
        for i in range(16):
            X, Y = x * 16 + i, y * 16 + j + .5
            if X > 39: X = 79 - X                                          # mirrored in the middle
            i = X & 3; X += .5; side = max(0, 10 - min(X, 80 - X)) / 14; s = 1 - Y / 26 - side
            row.append(14 if s * 1.25 > (BAYER[j & 3][i] + .5) / 16 else 0)
        out.append(tuple(row))
    return out

def build(folder):
    s = Set(VIRIDIAN, folder, PALETTES, LIGHTS, empty=True)
    grass, grass2, sand, cobble = (entries(VIRIDIAN, m)[:4] for m in (0x001, 0x008, 0x0DC, 0x1C1)); flat = on_ground(VIRIDIAN.attr(0x001)); here = {8: (DOORS, {}), 10: (DOORS, DORMER), 11: (ROOF, {})}; paved = ((2, 3, 19, 48, 49, 323, 339), grass)
    def house(x, y): s.take(f"house_{x}{y}", VIRIDIAN, HOUSE[y][x], here, paved)
    def piece(name, layers, w, h, above=(), ground=grass, only=None, attrs={}):
        """Cuts drawings that lie on top of each other into blocks "name_xy". Rows in `above` hide the player."""
        for y in range(h):
            for x in range(w):
                part = [(cut(g, x, y), pal) for g, pal in layers]
                if (only is None or (x, y) in only) and (f"{name}_{x}{y}" not in s.names) and any(any(map(any, g)) for g, _ in part): s.stack(f"{name}_{x}{y}", ground, part, y in above, attrs.get((x, y), 0))
    # Doors first: house, tended glasshouse, wild glasshouse.
    house(1, 3)
    tended = [(A.glasshouse(5, 2), TENDED)]; wild = [[(g, p) for g, p in zip(A.wild(n), (WILD, VINES))] for n in range(3)]; palm = [(A.palmhouse(), WILD), (A.palm_growth(), VINES)]
    piece("tended", tended, 5, 5, only=[(2, 4)], attrs={(2, 4): DOOR}); piece("wild0", wild[0], 6, 7, only=[(3, 6)], attrs={(3, 6): DOOR})
    assert [s.names[n] for n in ("house_13", "tended_24", "wild0_36")] == [640, 641, 642]
    for y in range(5):
        for x in range(5):
            if HOUSE[y][x] is not None: house(x, y)
    for x in range(5): s.take(f"center_edge_{x}", VIRIDIAN, 0x2B0 + x, ground=paved)
    for x, m in enumerate((0x29D, None, 0x2A5, 0x2A6, 0x2A7)):
        if m: s.take(f"plain_{x}3", VIRIDIAN, m, here, paved)                                          # the same house without flower boxes
    piece("tended", tended, 5, 5, above=(0,))
    piece("palm", palm, 9, 8, attrs={(4, 7): DOOR}); [piece(f"wild{n}", wild[n], 6, 7, above=(0, 1, 2), attrs={(3, 6): DOOR} if n < 2 else {}) for n in range(3)]
    for x in range(1, 6): m = s.mt[s.names[f"wild1_{x}6"] - 640]; s.once(f"grown_{x}", m[:4], entries(VIRIDIAN, 0x00F if x % 2 else 0x00E)[4:], COVERED << 29)      # the wood has reached the wall
    for y in range(2):
        for x in range(5):
            if any(map(any, light(x, y))): s.stack(f"light_{x}{y}", grass, [(light(x, y), DOORS)], attr=flat & 0x1FF)
    # Gate. The two middle columns are the road: whatever is up there passes over the player.
    gate = [(A.gate(), PROPS), (A.gate_moss(), VINES)]
    piece("gate", gate, 6, 5, only=[(x, y) for x in (0, 1, 4, 5) for y in range(5)]); piece("gate", gate, 6, 5, above=(0, 1, 2), ground=sand, only=[(x, y) for x in (2, 3) for y in range(3)])
    piece("wall", [(A.wall(), PROPS)], 1, 1); piece("wallmoss", [(tuple(r * 2 for r in A.wall()), PROPS), (A.pad(1), VINES)], 2, 1)
    # Things.
    for n in range(4): piece(f"pot{n}", [(A.pot(n), PROPS)], 1, 1)
    piece("can", [(A.can(), PROPS)], 1, 1); piece("plate", [(A.plate(), PROPS)], 1, 1); piece("fountain", [(A.fountain(), PROPS)], 2, 2, above=(0,))
    for n in range(4):
        for i in range(3): s.stack(f"bed{n}_{i}", grass, [(A.bed(n, i), PROPS)])
    # On the ground, to be walked over: leaves in the colours of the vines, moss between the cobbles.
    fall = {1: 13, 2: 12, 3: 14, 10: 13, 12: 15, 5: 2, 6: 3, 8: 4, 9: 3}
    for i, l in enumerate((FALLEN[0], FALLEN[1], A.flip(FALLEN[0]))): s.stack(f"leaves_{'abc'[i]}", grass, [(remap(l, fall), VINES)], attr=flat & 0x1FF)
    for n, g in enumerate((A.moss(), A.flip(A.moss()), A.moss()[::-1])): s.stack(f"moss_{'abc'[n]}", cobble, [(g, VINES)], attr=on_ground(VIRIDIAN.attr(0x1C1)) & 0x1FF)
    for x in range(2): s.stack(f"roots_{x}", grass, [(cut(A.roots(), x, 0), VINES)], attr=flat & 0x1FF)
    s.write(); return s
