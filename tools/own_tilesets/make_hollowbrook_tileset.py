"""Builds the tileset "hollowbrook" out of the autumn colours of Fuchsia City and own drawings.

  * own house colours: brick with slate roof, plaster with moss green roof, a lab in red autumn ivy
  * windows, doors and lanterns that glow, with a pool of light on the grass
  * props from hollowbrook_art.py: well, bench, boat, pumpkins, wood pile, barrel, barrier, leaves
  * the wooden dock of Lavender Town and a headstone from the Pokémon Tower
New blocks start at 0x340.
"""
import hollowbrook_art as A
import mapkit as k
from tilesetkit import *

FUCHSIA = k.Pair("gTileset_GeneralAutumn", "gTileset_FuchsiaCityAutumn")
LAVENDER = k.Pair("gTileset_GeneralAutumn", "gTileset_LavenderTownAutumn")
TOWER = k.Pair("gTileset_Building", "gTileset_PokemonTower")
GRASS = (123, 178, 116)

# Slot 0 is never drawn. With the light bit set it is the colour that glowing slots are mixed with.
# At night the game shows the middle between a glowing colour and slot 0.
LAMPLIGHT = (255, 190, 41)
ON_GRASS = (139, 98, 24)                          # much darker, or the dots around a lantern look like snow
PALETTES = {
    # empty in the original set: greys, window glass, weathered wood
    7: dict(enumerate([LAMPLIGHT, (246, 246, 255), (205, 222, 238), (172, 189, 205), (148, 164, 180), (123, 123, 131), (90, 90, 115), (65, 74, 106),
                       (189, 222, 246), (139, 189, 230), (246, 234, 197), (226, 205, 156), (205, 172, 115), (164, 127, 78), (119, 85, 53), (78, 53, 41)])),
    # house door; the free slots become iron and lamp glass
    8: {0: LAMPLIGHT, 5: (172, 189, 205), 11: (139, 189, 230), 12: (189, 222, 246), 13: (255, 246, 205), 14: (255, 222, 139)},
    # safari gates in the original, not used here: plaster walls, moss green roof, light on grass, sand and cobbles
    9: {0: ON_GRASS, 1: (197, 213, 189), 2: (148, 172, 148), 3: (115, 143, 123), 4: (90, 115, 106), 5: (82, 90, 98), 7: (57, 65, 82),
        10: (255, 246, 213), 11: (238, 222, 180), 12: (205, 180, 139), 13: (148, 123, 90), 14: GRASS, 15: GRASS},
    # ivy building: slate violet roof, wall kept, ivy turned red, two free slots become window glass
    10: {0: LAMPLIGHT, 3: (106, 98, 131), 4: (189, 222, 246), 10: (139, 189, 230), 11: (82, 74, 106), 12: (131, 123, 156), 13: (156, 148, 180), 14: (180, 74, 57), 15: (222, 115, 65)},
    # brick house: slate roof instead of light steel
    12: {1: (189, 205, 222), 2: (139, 156, 189), 3: (106, 123, 164), 4: (82, 98, 139), 5: (82, 82, 106)},
}
LIGHTS = {7: [0, 8, 9], 8: [0, 10, 11, 12, 13, 14], 9: [0, 14], 10: [0, 4, 10]}
HOUSE = [0x2A4, 0x2A5, 0x2A6, 0x2A7, 0x2A8, 0x2A9, 0x2AA, 0x2AB, 0x2B0, 0x2B1, 0x2B2, 0x2B3, 0x2B8, 0x2B9, 0x2BA, 0x2BB]

BAYER = ((0, 8, 2, 10), (12, 4, 14, 6), (3, 11, 1, 9), (15, 7, 13, 5))
def pool(dx, dy, lit, plain=0, rx=25, ry=19, strength=1.15):
    """Dithered pool of light around a lantern base, cut into 16 px cells (dx, dy from the base cell)."""
    out = []
    for y in range(16):
        r = []
        for x in range(16):
            X, Y = dx * 16 + x + .5 - 8, dy * 16 + y + .5 - 12; d = ((X / rx) ** 2 + (Y / ry) ** 2) ** .5
            r.append(lit if (1 - d) * strength * 1.35 > (BAYER[y & 3][x & 3] + .5) / 16 else plain)
        out.append(tuple(r))
    return out

def build(folder):
    s = Set(FUCHSIA, folder, PALETTES, LIGHTS); grass = entries(FUCHSIA, 0x001)[:4]; grass2 = entries(FUCHSIA, 0x008)[:4]; plain = on_ground(FUCHSIA.attr(0x001))       # light and leaves lie on the ground, the player walks over them
    # Lit windows of the brick house: same picture, drawn with palette 7.
    glass = {9: 12, 10: 8, 11: 9, 12: 9}
    for m in (0x2B2, 0x2B3, 0x2AB, 0x2B9, 0x2BA, 0x2BB):
        for j in range(4, 8):
            e = s.mt[m - 640][j]
            if e >> 12 == 3: s.mt[m - 640][j] = s.tile(tuple(remap(pixels(FUCHSIA, e), glass)), 7)
    # Lit windows of the ivy building, and its roof edge on plain grass.
    g = [list(r) for r in layer(FUCHSIA, 0x2C7, True)]
    for y in range(2, 8):
        for x in range(5, 11): g[y][x] = 4 if (x + y) % 7 in (0, 1) else 10
    s.mt[0x2C7 - 640][4:] = s.quad(g, 10)
    for n, m in (("lab_edge_l", 0x2B4), ("lab_edge_m", 0x2B5), ("lab_edge_r", 0x2B6)): s.add(n, grass2, entries(FUCHSIA, m)[4:], NORMAL)
    # Second house: plaster walls and a moss green roof (palette 9 instead of 12).
    for m in HOUSE: 
        e = [(t & 0xFFF | 9 << 12) if t >> 12 == 12 else t for t in s.mt[m - 640]]; s.add(f"plaster_{m:03X}", e[:4], e[4:], attr=s.at[m - 640])
    # Chimneys for both houses: over the roof edge (top layer) and the roof itself.
    for pal, tag in ((12, "brick"), (9, "plaster")):
        edge, roof = layer(FUCHSIA, 0x2A5, True), layer(FUCHSIA, 0x2A9, True)
        s.add(f"{tag}_chimney_t", s.mt[0x2A5 - 640][:4], s.quad(over(edge, cut(A.CHIMNEY, 0, 0)), pal), attr=s.at[0x2A5 - 640])
        s.add(f"{tag}_chimney_b", s.mt[0x2A9 - 640][:4], s.quad(over(roof, cut(A.CHIMNEY, 0, 1)), pal), attr=s.at[0x2A9 - 640])
    # Dock. Palette 8 of Lavender Town becomes the wood of palette 7; any ground can lie underneath.
    wood = {7: 10, 8: 11, 9: 12, 10: 13, 11: 14, 12: 15, 13: 5, 3: 5, 14: 7, 4: 7, 15: 2, 2: 4}
    planks = lambda m: s.quad(remap(layer(LAVENDER, m, True), wood), 7)
    water, bank_n, bank_e = (entries(FUCHSIA, m)[:4] for m in (0x12B, 0x123, 0x12C)); dock, sea = LAVENDER.attr(0x2F3), LAVENDER.attr(0x309); under = entries(LAVENDER, 0x309)[:4]
    for n, m in dict(v_l=0x2F3, v_m=0x2F4, v_r=0x2F5, h_t=0x2FC, h_b=0x304, p_tl=0x2F0, p_t=0x2F1, p_tr=0x2F2, p_l=0x2F8, p_m=0x2F9, p_r=0x2FA, p_bl=0x300, p_b=0x301, p_br=0x302).items():
        s.add("dock_" + n, water, planks(m), attr=dock)
    for n, m in dict(under_l=0x308, under_m=0x309, under_r=0x30A).items(): s.add("dock_" + n, under, planks(m), attr=sea)
    for n, m in dict(v_l=0x2F3, v_m=0x2F4, v_r=0x2F5).items(): s.add(f"dock_{n}_bank_n", bank_n, planks(m), attr=dock)
    for n, m in dict(h_t=0x2FC, h_b=0x304).items(): s.add(f"dock_{n}_bank_e", bank_e, planks(m), attr=dock)
    s.add("dock_under_bank_e", bank_e, planks(0x30A), attr=sea)
    # Headstone from the Pokemon Tower, in grey.
    s.add("headstone", grass, s.quad(remap(layer(TOWER, 0x291, True), {1: 7, 2: 5, 9: 3, 10: 6, 11: 4, 12: 2, 15: 1}), 7))
    # Lanterns on grass, with their pool of light. On the dock the post is drawn together with the planks.
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            if dx == 0 and dy < 1:
                ground = s.quad(pool(0, dy, 14, 15), 9)
                s.add("lamp_head" if dy else "lamp_post", ground, s.quad(A.LAMP_HEAD if dy else A.LAMP_POST, 8), NORMAL if dy else COVERED)
            else: s.add("glow_" + {-1: "n", 0: "", 1: "s"}[dy] + {-1: "w", 0: "", 1: "e"}[dx], grass, s.quad(pool(dx, dy, 14), 9), attr=plain)
    s.add("lamp_head_water", water, s.quad(A.LAMP_HEAD, 8), NORMAL, attr=FUCHSIA.attr(0x12B) & 0x1FFFFFFF)
    s.add("lamp_post_dock", water, s.quad(over(remap(layer(LAVENDER, 0x2F2, True), wood), remap(A.LAMP_POST, {1: 7, 2: 5, 5: 3})), 7), attr=dock)
    # Props.
    for i in (0, 1):
        for n, g in (("bench", A.BENCH), ("woodpile", A.WOODPILE)): s.add(f"{n}_{'lr'[i]}", grass, s.quad(cut(g, i, 0), 7))
        s.add(f"barrier_{'lr'[i]}", entries(FUCHSIA, (0x0DB, 0x0DD)[i])[:4], s.quad(cut(A.BARRIER, i, 0), 7))
        s.add(f"boat_{'lr'[i]}", under, s.quad(over(remap(layer(LAVENDER, 0x309, True), wood), cut(A.BOAT, i, 0)), 7))   # moored below the dock
        for j in range(3): s.add(f"well_{'tmb'[j]}{'lr'[i]}", grass2, s.quad(cut(A.WELL, i, j), 7), COVERED if j else NORMAL)
    s.add("barrel", grass, s.quad(A.BARREL, 7)); s.add("pumpkin", grass, s.quad(A.PUMPKIN, 11)); s.add("pumpkins_small", grass, s.quad(A.PUMPKINS_SMALL, 11))
    for i, l in enumerate(A.LEAVES): s.add(f"leaves_{'abc'[i]}", grass, s.quad(l, 11), attr=plain)
    # Watch post on ROUTE A1: a narrow brick house, door and window dark and nailed shut.
    dark = {8: 6, 9: 7}; door = remap(layer(FUCHSIA, 0x2BF, True), {10: 1, 11: 1, 12: 2}); boards = lambda dy: cut([(0,) * 16] * (dy % 16) + A.BOARDS + [(0,) * 16] * 16, 0, 0)
    s.add("shut_door", s.quad(door, 8), s.quad(A.BOARDS, 7))
    for name, m, x in (("shut_window_tl", 0x2B2, 8), ("shut_window_tr", 0x2AB, 0), ("shut_window_bl", 0x2B9, 8), ("shut_window_br", 0x2BB, 0)):
        e = s.mt[m - 640]; top = list(e[4:]); rows = (0, 2) if m in (0x2B9, 0x2BB) else (2,)
        for j in rows:
            i = j + (x > 0)                                  # the 8x8 part that holds the window
            if top[i] >> 12 != 7: continue
            g = remap(layer_of(s, top[i]), dark); plank = [r[x : x + 8] for r in SHUT[(m in (0x2B9, 0x2BB)) * 16 + (j // 2) * 8 :][:8]]
            top[i] = s.tile(tuple(over(g, plank)), 7)
        s.add(name, e[:4], top, attr=s.at[m - 640])
    for i in (0, 1):                                         # the same barrier after somebody was in a hurry; the planks on the road are walked over
        m = (0x0DB, 0x0DD)[i]; s.add(("barrier_broken", "planks_down")[i], entries(FUCHSIA, m)[:4], s.quad(cut(A.BARRIER_DOWN, i, 0), 7), attr=on_ground(FUCHSIA.attr(m)) if i else None)
    s.write(); return s
SHUT = [(0,) * 16] * 11 + [r for r in A.BOARDS[:13]] + [(0,) * 16] * 8     # one set of boards across the 16 px wide window
def layer_of(s, e):
    """8x8 pixels of an entry of the new set."""
    t, hf, vf = (e & 0x3FF) - 640, e >> 10 & 1, e >> 11 & 1; q = s.tiles[t]; q = q[::-1] if vf else q
    return [tuple(r[::-1]) if hf else tuple(r) for r in q]
