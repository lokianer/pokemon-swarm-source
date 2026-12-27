"""Building a secondary tileset out of an original one plus own pixel art. Used by the make_*_tileset.py scripts."""
import json, os, struct, sys
import mapkit as k
from PIL import Image

COVERED, NORMAL = 1, 0          # layer types: both layers under the player / top layer above the player
MAX_TILES = 376                 # the last 8 of 384 tiles are where the game puts the frames of an opening door

def entries(pair, m):
    T, i = (pair.P, m) if m < 640 else (pair.Q, m - 640); return list(T["mt"][i * 8 : i * 8 + 8])
def pixels(pair, e):
    t, hf, vf = e & 0x3FF, e >> 10 & 1, e >> 11 & 1
    img, t = (pair.P["img"], t) if t < 640 else (pair.Q["img"], t - 640); a = img.load(); c = img.width // 8; x0, y0 = t % c * 8, t // c * 8
    return tuple(tuple(a[x0 + (7 - x if hf else x), y0 + (7 - y if vf else y)] & 15 for x in range(8)) for y in range(8))
def layer(pair, m, top):
    q = [pixels(pair, e) for e in entries(pair, m)[4 if top else 0 :][:4]]
    return [q[0][y] + q[1][y] for y in range(8)] + [q[2][y] + q[3][y] for y in range(8)]
def remap(g, m): return [tuple(m.get(v, v) if v else 0 for v in r) for r in g]
def over(base, top): return [tuple(t or b for b, t in zip(rb, rt)) for rb, rt in zip(base, top)]
def on_ground(attr): return attr & ~(3 << 29) | COVERED << 29      # same behaviour as the original block, but nothing of it hides the player
def cut(g, x, y): return [r[x * 16 : x * 16 + 16] for r in g[y * 16 : y * 16 + 16]]

class Set:
    """Copy of the secondary tileset of `source`, to be extended and written to `folder`.
    empty: take only the palettes of `source` and start without any block; single blocks come over with take()."""
    def __init__(s, source, folder, palettes={}, lights={}, names_file=None, empty=False):
        s.source, s.folder, s.palettes, s.lights, s.names_file, s.worst = source, folder, palettes, lights, names_file, {}
        if empty: s.tiles, s.known, s.mt, s.at, s.names = [], {}, [], [], {}; return
        img = source.Q["img"]; a = img.load(); assert img.width == 128
        s.tiles = [tuple(tuple(a[t % 16 * 8 + x, t // 16 * 8 + y] & 15 for x in range(8)) for y in range(8)) for t in range(16 * (img.height // 8))]
        s.known = {}
        for i, t in enumerate(s.tiles): s.known.setdefault(t, i)
        s.mt = [entries(source, 640 + i) for i in range(source.Q["n"])]; s.at = list(source.Q["at"][: source.Q["n"]]); s.names = {}
    def tile(s, px, pal):
        """Entry for an 8x8 tile, reusing existing ones (also mirrored)."""
        h = lambda t: tuple(r[::-1] for r in t); v = lambda t: t[::-1]
        for hf, vf, t in ((0, 0, px), (1, 0, h(px)), (0, 1, v(px)), (1, 1, h(v(px)))):
            if t in s.known: return 640 + s.known[t] | hf << 10 | vf << 11 | pal << 12
        s.known[px] = len(s.tiles); s.tiles.append(px); assert len(s.tiles) <= MAX_TILES, "tile space is full"; return 640 + s.known[px] | pal << 12
    def fixed(s, tiles):
        """Puts tiles next to each other, for animations: the game overwrites them as one piece. Returns the first number."""
        first = len(s.tiles)
        for t in tiles: assert t not in s.known, "this tile already exists elsewhere"; s.known[t] = len(s.tiles); s.tiles.append(t)
        return 640 + first
    def quad(s, g, pal):
        if not any(map(any, g)): return [0, 0, 0, 0]
        return [s.tile(tuple(tuple(g[dy + y][dx : dx + 8]) for y in range(8)), pal) for dy, dx in ((0, 0), (0, 8), (8, 0), (8, 8))]
    def add(s, name, bottom, top, layer_type=COVERED, attr=None):
        m = 640 + len(s.mt); assert m < 0x400; s.mt.append(list(bottom) + list(top)); s.at.append(attr if attr is not None else layer_type << 29); s.names[name] = m; return m
    def once(s, name, bottom, top, attr):
        """Like add, but an identical block is shared; only its name is new."""
        for i, m in enumerate(s.mt):
            if m == list(bottom) + list(top) and s.at[i] == attr: s.names[name] = 640 + i; return 640 + i
        return s.add(name, bottom, top, attr=attr)
    def colours(s, pal): p = s.palettes.get(pal, {}); return [p.get(i) if p.get(i) is not None else s.source.pals[pal][i] for i in range(16)]
    def take(s, name, pair, m, pals={}, ground=None):
        """Brings one block over from another pair with the same primary set. pals: palette there -> (palette here, {slot there: slot here}).
        ground: (numbers of the ground tiles there, entries of the ground here), for things that stood on something else."""
        out = []
        for i, e in enumerate(entries(pair, m)):
            t, pal = e & 0x3FF, e >> 12
            if ground and i < 4 and t in ground[0] and pal < 7: out.append(ground[1][i]); continue
            new, slots = pals.get(pal, (pal, {})); px = pixels(pair, e)
            if t < 640 and not slots: out.append(e & 0xFFF | new << 12); continue
            if not any(map(any, px)): out.append(0); continue
            out.append(s.tile(tuple(tuple(slots.get(v, v) if v else 0 for v in r) for r in px), new))
        return s.once(name, out[:4], out[4:], pair.attr(m))
    def merge(s, parts):
        """Several drawings with different palettes become one: everything takes the palette of the drawing that needs the smallest change."""
        def cost(target):
            cols, worst, out = s.colours(target), 0, [[0] * 8 for _ in range(8)]
            for px, pal in parts:
                here = s.colours(pal)
                for y in range(8):
                    for x in range(8):
                        v = px[y][x]
                        if v and pal != target: d, v = min((sum((a - b) ** 2 for a, b in zip(here[px[y][x]], cols[i])), i) for i in range(1, 16)); worst = max(worst, d)
                        if v: out[y][x] = v
            return worst, target, tuple(map(tuple, out))
        worst, pal, px = min(cost(pal) for _, pal in parts); return px, pal, worst ** .5
    def stack(s, name, ground, layers, above=False, attr=0):
        """One block out of a ground (4 entries) and drawings [(16 x 16 rows, palette), ...], back to front.
        above: the drawings hide the player. Two palettes fit on top of each other where the lower drawing has no gaps, elsewhere they are merged."""
        low, high = [], []
        for q, (dy, dx) in enumerate(((0, 0), (0, 8), (8, 0), (8, 8))):
            parts = [(tuple(tuple(g[dy + y][dx : dx + 8]) for y in range(8)), pal) for g, pal in layers]; parts = [p for p in parts if any(map(any, p[0]))]
            solid = max((i for i, (px, _) in enumerate(parts) if all(map(all, px))), default=None)
            if solid is not None: parts = parts[solid:]
            room = 1 if above or solid is None else 2                                   # layers left for the drawings
            if len(parts) > room:
                keep = parts[:1] if room == 2 else []; px, pal, d = s.merge(parts[len(keep) :]); s.worst[name] = max(s.worst.get(name, 0), d); parts = keep + [(px, pal)]
            e = [s.tile(px, pal) for px, pal in parts]
            if solid is not None and not above: low.append(e[0]); high.append(e[1] if len(e) > 1 else 0)
            else: low.append(ground[q]); high.append(e[0] if e else 0)
        return s.once(name, low, high, (NORMAL if above else COVERED) << 29 | attr)
    def write(s):
        src = s.source.Q["dir"]; dst = s.folder; os.makedirs(k.p(dst, "palettes"), exist_ok=True); rows = (len(s.tiles) + 15) // 16
        im = Image.new("P", (128, rows * 8)); im.putpalette([c for i in range(16) for c in (i * 17,) * 3]); a = im.load()
        for i, t in enumerate(s.tiles):
            for y in range(8):
                for x in range(8): a[i % 16 * 8 + x, i // 16 * 8 + y] = t[y][x]
        im.save(k.p(dst, "tiles.png"), bits=4)
        open(k.p(dst, "metatiles.bin"), "wb").write(b"".join(struct.pack("<8H", *m) for m in s.mt))
        open(k.p(dst, "metatile_attributes.bin"), "wb").write(struct.pack(f"<{len(s.at)}I", *s.at))
        for i in range(16):
            raw = open(k.p(src, "palettes", f"{i:02d}.pal")).read().split("\n"); cols = [tuple(map(int, l.split()[:3])) for l in raw[3:19]]
            for n, c in s.palettes.get(i, {}).items(): cols[n] = c
            open(k.p(dst, "palettes", f"{i:02d}.pal"), "w", newline="").write("JASC-PAL\r\n0100\r\n16\r\n" + "".join(f"{r} {g} {b}\r\n" for r, g, b in cols))
        for i, light in s.lights.items():
            open(k.p(dst, "palettes", f"{i:02d}.pla"), "w", newline="\n").write("# slots that glow at night (0 = colour of the light)\n" + "".join(f"{n}\n" for n in light))
        if s.names_file: json.dump(s.names, open(k.p(s.names_file), "w", newline="\n"), indent=1)
        print(f"{dst}: {len(s.tiles)} of {MAX_TILES} tiles, {len(s.mt)} of 384 metatiles")
        if s.worst: print("  largest colour change where two palettes were merged:", sorted(((round(d), n) for n, d in s.worst.items() if d > 40), reverse=True)[:12])
