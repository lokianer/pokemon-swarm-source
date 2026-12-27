"""Reads tilesets straight from the sources of a decompiled FireRed."""
import os, re, struct
from functools import lru_cache
from PIL import Image
ROOT = os.environ.get("TILESET_SOURCE", "")             # set by tile_forge.py
OWN = {}                        # name of a tileset that is not in the sources: its folder
PRIMARY = 640; TILES_PRIMARY = 640; PALS_PRIMARY = 7
def p(*a): return os.path.join(ROOT, *a)
def text(rel): return open(p(rel), encoding="utf-8", errors="replace").read()
@lru_cache(None)
def _tileset_src():
    d = "src/data/tilesets"; return "\n".join(text(f"{d}/{f}") for f in sorted(os.listdir(p(d))) if f.endswith(".h"))
def _block(sym):
    m = re.search(r"\b" + sym + r"\b(?:\s*\[[^\]]*\])*\s*=\s*(.*?);", _tileset_src(), re.S); return m.group(1) if m else ""
@lru_cache(None)
def tileset(name):
    if name in OWN: return _read(name, OWN[name], OWN[name] + "/tiles.png", [f"{OWN[name]}/palettes/{i:02d}.pal" for i in range(16)])
    b = _block(name); get = lambda f: re.search(r"\." + f + r"\s*=\s*\(?[^,\n]*?\b(g\w+)", b).group(1)
    paths = lambda s: re.findall(r'"([^"]+)"', _block(s))
    d = os.path.dirname(paths(get("metatiles"))[0])
    tiles = re.sub(r"\.4bpp.*$", ".png", (paths(get("tiles")) or [d + "/tiles.png"])[0])
    return _read(name, d, tiles, paths(get("palettes")) or [f"{d}/palettes/{i:02d}.pal" for i in range(16)])
def _read(name, d, tiles, palettes):
    pals = []
    for q in palettes:
        L = open(p(re.sub(r"\.gbapal.*$", ".pal", q))).read().split("\n")[3:19]
        pals.append([tuple(map(int, l.split()[:3])) for l in L if l.strip()])
    mt = open(p(d, "metatiles.bin"), "rb").read(); at = open(p(d, "metatile_attributes.bin"), "rb").read()
    im = Image.open(p(tiles)); im.load()
    return dict(name=name, dir=d, img=im, pals=pals, mt=struct.unpack(f"<{len(mt)//2}H", mt), at=struct.unpack(f"<{len(at)//4}I", at), n=len(mt) // 16)
@lru_cache(None)
def behaviors():
    out, v = {}, 0
    body = re.search(r"enum[^{]*\{(.*?)\}", text("include/constants/metatile_behaviors.h"), re.S).group(1)
    for line in re.sub(r"/\*.*?\*/|//[^\n]*", "", body, flags=re.S).split(","):
        m = re.match(r"\s*(MB_\w+)\s*(?:=\s*(\w+))?\s*$", line)
        if m: v = int(m.group(2), 0) if m.group(2) else v; out[v] = m.group(1); v += 1
    return out
class Pair:
    """A primary and a secondary tileset, as one map uses them."""
    def __init__(s, prim, sec):
        s.P, s.Q = tileset(prim), tileset(sec); s.pals = s.P["pals"][:PALS_PRIMARY] + s.Q["pals"][PALS_PRIMARY:13]; s._m = {}
    def exists(s, m): return m < s.P["n"] if m < PRIMARY else m - PRIMARY < s.Q["n"]
    def attr(s, m): T, i = (s.P, m) if m < PRIMARY else (s.Q, m - PRIMARY); return T["at"][i] if i < len(T["at"]) else 0
    def behavior(s, m): return behaviors().get(s.attr(m) & 0x1FF, hex(s.attr(m) & 0x1FF))
    def block(s, m):
        if m in s._m: return s._m[m]
        im = Image.new("RGB", (16, 16), s.pals[0][0]); px = im.load(); T, i = (s.P, m) if m < PRIMARY else (s.Q, m - PRIMARY)
        for j, e in enumerate(T["mt"][i * 8 : i * 8 + 8]):
            t, hf, vf, pal = e & 0x3FF, e >> 10 & 1, e >> 11 & 1, e >> 12; src, t = (s.P["img"], t) if t < TILES_PRIMARY else (s.Q["img"], t - TILES_PRIMARY)
            c = src.width // 8; x0, y0 = t % c * 8, t // c * 8
            if y0 + 8 > src.height or pal >= len(s.pals): continue
            a = src.load(); ox, oy = (j & 1) * 8, (j >> 1 & 1) * 8
            for y in range(8):
                for x in range(8):
                    v = a[x0 + (7 - x if hf else x), y0 + (7 - y if vf else y)] & 15
                    if v and v < len(s.pals[pal]): px[ox + x, oy + y] = s.pals[pal][v]
        s._m[m] = im; return im
