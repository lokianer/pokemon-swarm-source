"""python tools/fusion_art.py: draws the pictures of the fused attacks, assets/effects/fusions/*.png and pictures.json.

Every fused attack with a show of its own (src/battlefield/fusions) has its pictures in one of the PARTS. All of them are drawn by these
files, nothing comes from the games. Here is what they share. Shapes are drawn eight times as large in flat colours, each pixel then gets the colour that covers most of it."""
import concurrent.futures, importlib, json, math, pathlib, sys
from PIL import Image, ImageDraw

sys.dont_write_bytecode = True
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import type_effects

# How large each picture is shown, as a share of how it is drawn, and how much of a ground can be seen. 0: nobody uses it, so it is left out.
SIZES = json.loads((pathlib.Path(__file__).resolve().parent / "fusion_sizes.json").read_text(encoding="utf-8"))

OUT = pathlib.Path(__file__).resolve().parent.parent / "assets" / "effects" / "fusions"
WIDTH = 1024
LARGEST = 4096       # what every graphics card can take
FINE = 8
PARTS = ("fusion_art_tree", "fusion_art_volcano", "fusion_art_sky", "fusion_art_wings", "fusion_art_spirits", "fusion_art_storm", "fusion_art_earth",
         "fusion_art_shade", "fusion_art_glow",
         "fusion_art_sea", "fusion_art_furnace", "fusion_art_blades", "fusion_art_night",
         "fusion_art_tempest", "fusion_art_garden", "fusion_art_depth", "fusion_art_forge",
         "fusion_art_dragons", "fusion_art_frost", "fusion_art_wonder", "fusion_art_wilds",
         "fusion_art_swarm", "fusion_art_fists", "fusion_art_gloom", "fusion_art_ruins",
         "fusion_art_drakes", "fusion_art_tides", "fusion_art_edges", "fusion_art_haunts",
         "fusion_art_currents", "fusion_art_flights", "fusion_art_embers", "fusion_art_visions",
         "fusion_art_insects", "fusion_art_punches", "fusion_art_lairs", "fusion_art_thickets",
         "fusion_art_broods", "fusion_art_knuckles", "fusion_art_plagues", "fusion_art_gazes",
         "fusion_art_stings", "fusion_art_brawls", "fusion_art_sparks", "fusion_art_spells", "fusion_art_calm")       # more of the same, each with its own pictures() and icons()
noise = type_effects.noise


# From dark to light, the first one is the line around it.
def ramp(text): return [tuple(int(c[i:i + 2], 16) for i in (0, 2, 4)) + (255,) for c in text.split()]


class Drawing:
    """Coordinates in pixels of the game from the upper left corner."""
    def __init__(self, w, h): self.size = (w, h); self.im = Image.new("RGBA", (w * FINE, h * FINE)); self.pen = ImageDraw.Draw(self.im)
    def poly(self, points, colour): self.pen.polygon([(x * FINE, y * FINE) for x, y in points], fill=colour); return self
    def oval(self, x, y, rx, ry, colour): self.pen.ellipse([(x - rx) * FINE, (y - ry) * FINE, (x + rx) * FINE - 1, (y + ry) * FINE - 1], fill=colour); return self
    def path(self, points, wide, colour):
        for (a, b), (c, d) in zip(points, points[1:]): self.pen.line([a * FINE, b * FINE, c * FINE, d * FINE], fill=colour, width=round(wide * FINE))
        for x, y in points: self.oval(x, y, wide / 2, wide / 2, colour)
        return self
    def ribbon(self, points, wide, colour):
        """Along a soft curve, `wide` are its widths from the beginning to the end."""
        line = smooth(points, 24); n = len(line) - 1
        for i, (x, y) in enumerate(line): t = i / n * (len(wide) - 1); k = min(int(t), len(wide) - 2); r = lerp(wide[k], wide[k + 1], t - k) / 2; self.oval(x, y, r, r, colour)
        return self
    def done(self, line=None):
        w, h = self.size; out = Image.new("RGBA", (w, h)); b = out.load()
        for y in range(h):
            for x in range(w): b[x, y] = max(self.im.crop((x * FINE, y * FINE, x * FINE + FINE, y * FINE + FINE)).getcolors(), key=lambda c: c[0])[1]
        return outlined(out, line) if line else out


def lerp(a, b, t): return a + (b - a) * t
def polar(x, y, angle, far): return (x + math.cos(angle) * far, y + math.sin(angle) * far)


def smooth(points, steps=14):
    """A soft line through all points (Catmull-Rom)."""
    p = [points[0], *points, points[-1]]; out = []
    for i in range(1, len(p) - 2):
        for s in range(steps):
            t = s / steps; out.append(tuple(.5 * (2 * p[i][k] + (p[i + 1][k] - p[i - 1][k]) * t + (2 * p[i - 1][k] - 5 * p[i][k] + 4 * p[i + 1][k] - p[i + 2][k]) * t * t + (3 * p[i][k] - p[i - 1][k] - 3 * p[i + 1][k] + p[i + 2][k]) * t ** 3) for k in (0, 1)))
    return out + [points[-1]]


def outlined(im, colour, wrap=False):
    """A line around it. `wrap`: the left edge goes on at the right one, for pieces that stand side by side."""
    w, h = im.size; a = im.load(); out = im.copy(); b = out.load()
    for y in range(h):
        for x in range(w):
            if not a[x, y][3] and any((wrap or 0 <= x + i < w) and 0 <= y + j < h and a[(x + i) % w, y + j][3] for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1))): b[x, y] = colour
    return out


def resized(im, share, seen=1.0):
    """Smaller without new colours: each pixel gets the colour that covers most of it, the dark line around a shape counts a little more."""
    w, h = im.size; wide, high = max(1, round(w * share)), max(1, round(h * share)); a = im.load(); out = Image.new("RGBA", (wide, high)); b = out.load()
    parts = lambda i, n, whole: [(k, min(k + 1, (i + 1) * whole / n) - max(k, i * whole / n)) for k in range(int(i * whole / n), min(whole, math.ceil((i + 1) * whole / n)))]
    columns = [parts(x, wide, w) for x in range(wide)]
    for y in range(high):
        rows = parts(y, high, h)
        for x in range(wide):
            found = {}
            for j, tall in rows:
                for i, broad in columns[x]:
                    c = a[i, j]; c = c if c[3] else (0, 0, 0, 0)
                    found[c] = found.get(c, 0) + tall * broad * (1.25 if c[3] and sum(c[:3]) < 200 else 1)
            empty = found.pop((0, 0, 0, 0), 0)
            if found and sum(found.values()) >= empty: c = max(found, key=found.get); b[x, y] = (*c[:3], round(c[3] * seen))
    return out


def sized(name, row):
    share, seen = SIZES.get(name, (1, 1))
    return row if share == seen == 1 else ([resized(im, share, seen) for im in row[0]], *row[1:])


def made_by(name):
    """The pictures of a part in a sheet of their own, and its icons, which all share one."""
    part = importlib.import_module(name)
    return packed(name.removeprefix("fusion_art_"), {n: type_effects.entry(*sized(n, row)) for n, row in part.pictures().items() if SIZES.get(n, (1, 1))[0]}), {pair: type_effects.entry([im], 1, 1) for pair, im in part.icons().items()}


def packed(title, made):
    places, x, y, high = {}, 0, 0, 0
    wide = max(WIDTH, max(strip.width for strip, _ in made.values()))
    for name, (strip, _) in sorted(made.items(), key=lambda m: -m[1][0].height):
        if x + strip.width > wide: x, y, high = 0, y + high, 0
        places[name] = (x, y); x += strip.width; high = max(high, strip.height)
    sheet = Image.new("RGBA", (wide, y + high))
    for name, (strip, _) in made.items(): sheet.paste(strip, places[name])
    assert max(sheet.size) <= LARGEST, f"{title}: {sheet.size}"
    sheet.save(OUT / f"{title}.png")
    return {n: {"x": places[n][0], "y": places[n][1], **v} for n, (_, v) in made.items()}


def main():
    OUT.mkdir(exist_ok=True); sheets, icons = {}, {}
    with concurrent.futures.ProcessPoolExecutor() as pool:
        for name, (places, some) in zip(PARTS, pool.map(made_by, PARTS)):
            title = name.removeprefix("fusion_art_")
            twice = [n for other in sheets.values() for n in other if n in places]
            assert not twice, f"{title}: {twice} are already in another part, the game finds pictures by name alone"
            sheets[title] = places
            for pair, (strip, values) in some.items(): icons["icon " + pair] = (strip, {**values, "with": title})
    sheets["icons"] = packed("icons", icons)
    line = lambda n, v: f'"{n}":{json.dumps(v, separators=(",", ":"))}'
    (OUT / "pictures.json").write_text("{\n" + ",\n".join(f'"{t}":{{\n' + ",\n".join(line(n, v) for n, v in s.items()) + "\n}" for t, s in sheets.items()) + "\n}\n", encoding="utf-8", newline="\n")
    print(f"{sum(map(len, sheets.values()))} pictures in {len(sheets)} sheets")


if __name__ == "__main__":
    main()
