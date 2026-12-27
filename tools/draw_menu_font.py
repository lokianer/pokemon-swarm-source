#!/usr/bin/env python3
"""python tools/draw_menu_font.py: draws the display font of the menus, assets/menu/font_<size>.png and .fnt.

An own typeface: heavy, square, with cut corners, leaning by one pixel in three rows like every surface of the menus.
Each letter is built from bars and stems, so every size gets whole pixels instead of a scaled picture.
Capitals, digits and a few signs only; everything else is written in the fonts of the game.
    python tools/draw_menu_font.py --sheet FILE.png     also writes a sample sheet to look at
"""
import argparse, os

from PIL import Image

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))).replace("\\", "/")
OUT = HERE + "/assets/menu/"
LEAN = 3                                                                # rows per pixel of slant
# name: height of a bar (a letter is five of them high), stem, width of a letter, cut corner, space between letters
SIZES = {"small": (2, 2, 7, 1, 1), "medium": (3, 3, 10, 2, 2), "large": (5, 6, 18, 4, 2), "huge": (8, 10, 29, 7, 3)}


class Pen:
    """Draws one letter as a set of leaning pixels. All measures are upright, (0, 0) is the top left corner of a capital."""

    def __init__(self, bar, stem, width, cut):
        self.b, self.s, self.w, self.c, self.h, self.on = bar, stem, width, cut, bar * 5, set()

    def lean(self, y):
        return (self.h - 1 - y) // LEAN

    def rect(self, x0, y0, x1, y1, on=True):
        area = {(x + self.lean(y), y) for x in range(round(x0), round(x1)) for y in range(round(y0), round(y1))}
        self.on = self.on | area if on else self.on - area
        return self

    def gap(self, x0, y0, x1, y1):
        return self.rect(x0, y0, x1, y1, False)

    def poly(self, points):
        """Leans before it is cut into pixels, so that slanted edges are rounded only once and stay smooth."""
        for y in range(int(min(p[1] for p in points)) - 1, int(max(p[1] for p in points)) + 2):
            slip = (self.h - 1 - y) / LEAN - 1 / LEAN
            for x in range(int(min(p[0] for p in points) + slip) - 2, int(max(p[0] for p in points) + slip) + 3):
                inside, px, py, j = False, x + 0.5 - slip, y + 0.5, len(points) - 1
                for i in range(len(points)):
                    (xi, yi), (xj, yj) = points[i], points[j]
                    if (yi > py) != (yj > py) and px < (xj - xi) * (py - yi) / (yj - yi) + xi: inside = not inside
                    j = i
                if inside: self.on.add((x, y))
        return self

    def cut(self, corners, size=None, x0=0, y0=0, x1=None, y1=None):
        """Takes corners away: a = top left, b = top right, d = bottom left, e = bottom right."""
        c = self.c if size is None else size; x1 = self.w if x1 is None else x1; y1 = self.h if y1 is None else y1
        away = set()
        for x, y in self.on:
            left, top, bottom = x - self.lean(y) - x0, y - y0, y1 - 1 - y; right = x1 - x0 - 1 - left
            if min(left, right, top, bottom) < 0: continue
            if "a" in corners and left + top < c or "b" in corners and right + top < c or "d" in corners and left + bottom < c or "e" in corners and right + bottom < c: away.add((x, y))
        self.on -= away
        return self


def letter(sign, size):
    b, s, w, c, _ = SIZES[size]; narrow = w - max(1, s // 3); p = Pen(b, s, w, c); h = p.h; m, n = 2 * b, 3 * b; t = max(1, b // 2 + (b > 2))
    base = {"Ä": "A", "Ö": "O", "Ü": "U", "É": "E"}.get(sign)
    if base:
        p, w = letter(base, size); dot = max(2, b); top = -dot - max(1, b // 2)
        if sign == "É": p.poly([(w * 0.42, top + dot), (w * 0.62, top), (w * 0.62 + s, top), (w * 0.42 + s, top + dot)])
        else: gap = max(1, w // 2 - s); x = (w - 2 * s - (w - 2 * s) // 2) // 2; p.rect(x, top, x + s, top + dot); p.rect(w - x - s, top, w - x, top + dot)
        return p, w
    full = lambda x=None: p.rect(0, 0, x or w, h)
    if sign == "A": full().cut("ab", c + s // 2).gap(s, b, w - s, m).gap(s, n, w - s, h)
    elif sign == "B": full().gap(s, b, w - s, m).gap(s, n, w - s, h - b).cut("be").cut("e", max(1, c // 2), y1=m + b // 2 + 1).cut("b", max(1, c // 2), y0=m + b // 2)
    elif sign == "C": full().cut("abde").gap(s, b, w - s, h - b).gap(w - s, b + t, w, h - b - t)
    elif sign == "D": full().cut("be", c + s // 3).gap(s, b, w - s, h - b)
    elif sign == "E": w = narrow; full(w).gap(s, b, w, m).gap(s, n, w, h - b).gap(w - max(1, s // 3), m, w, n)
    elif sign == "F": w = narrow; full(w).gap(s, b, w, m).gap(s, n, w, h).gap(w - max(1, s // 3), m, w, n)
    elif sign == "G": full().cut("abde").gap(s, b, w - s, h - b).gap(w - s, b + t, w, m).rect(w // 2 + (b > 2), m, w, n)
    elif sign == "H": p.rect(0, 0, s, h).rect(w - s, 0, w, h).rect(0, m, w, n)
    elif sign == "I": w = s; p.rect(0, 0, s, h)
    elif sign == "J": w = narrow; p.rect(w - s, 0, w, h).rect(0, h - b, w, h).rect(0, n, s, h).cut("de", x1=w)
    elif sign == "K": p.rect(0, 0, s, h).poly([(w - s - s * 0.3, 0), (w, 0), (s + s, h / 2 + 0.01), (w + 0.2, h), (w - s - s * 0.4, h), (s, h * 0.62), (s, h * 0.38)])
    elif sign == "L": w = narrow; p.rect(0, 0, s, h).rect(0, h - b, w, h)
    elif sign == "M": w = w + s + (b > 2); p.w = w; p.rect(0, 0, s, h).rect(w - s, 0, w, h).poly([(0, 0), (s, 0), (w / 2, h * 0.42), (w - s, 0), (w, 0), (w, b), (w / 2 + s * 0.45, h * 0.76), (w / 2 - s * 0.45, h * 0.76), (0, b)])
    elif sign == "N": w += b > 2; p.w = w; p.rect(0, 0, s, h).rect(w - s, 0, w, h).poly([(s - 0.01, 0), (w - s + 0.01, h - b * 1.7), (w - s + 0.01, h), (s - 0.01, b * 1.7)])
    elif sign in "O0": w = w if sign == "O" else narrow; p.w = w; full(w).cut("abde", x1=w).gap(s, b, w - s, h - b)
    elif sign == "P": full().gap(s, b, w - s, m).gap(s, n, w, h).cut("b").cut("e", y1=n)
    elif sign == "Q": full().cut("abde").gap(s, b, w - s, h - b).poly([(w * 0.45, n), (w * 0.45 + s, n), (w + s * 0.3, h + b * 0.5), (w - s * 0.8, h + b * 0.5)])
    elif sign == "R": full().gap(s, b, w - s, m).gap(s, n, w, h).cut("b").cut("e", max(1, c - 1), y1=n).poly([(s + s * 0.1, n - 0.6), (w - s * 0.9, n - 0.6), (w + 0.2, h), (w - s * 1.15, h)])
    elif sign == "S": full().gap(s, b, w - s, m).gap(w - s, b + (0 if b < 3 else t - 1), w, m).gap(0, n, s, h - b - (0 if b < 3 else t - 1)).gap(s, n, w - s, h - b).cut("abde").cut("d", max(1, c // 2), y1=n).cut("b", max(1, c // 2), y0=m)
    elif sign == "T": x = (w - s) // 2; p.rect(0, 0, w, b).rect(x, 0, x + s, h)
    elif sign == "U": full().gap(s, 0, w - s, h - b).cut("de")
    elif sign == "V": p.poly([(0, 0), (s * 1.1, 0), (w / 2, h - b * 1.3), (w - s * 1.1, 0), (w, 0), (w / 2 + s * 0.62, h), (w / 2 - s * 0.62, h)])
    elif sign == "W": w = w + s + (b > 2); p.w = w; x = (w - s) // 2; full(w).gap(s, 0, x, h - b).gap(x + s, 0, w - s, h - b).gap(x, 0, x + s, b + t).cut("de", x1=w)
    elif sign == "X": p.poly([(0, 0), (s * 1.15, 0), (w, h), (w - s * 1.15, h)]).poly([(w - s * 1.15, 0), (w, 0), (s * 1.15, h), (0, h)])
    elif sign == "Y": x = (w - s) / 2; p.poly([(0, 0), (s * 1.1, 0), (w / 2, m - b * 0.1), (w - s * 1.1, 0), (w, 0), (x + s, n), (x, n)]).rect(int(x), n - 1, int(x) + s, h)
    elif sign == "Z": w = narrow; p.rect(0, 0, w, b).rect(0, h - b, w, h).poly([(w - s * 1.25, b - 0.01), (w, b - 0.01), (s * 1.25, h - b + 0.01), (0, h - b + 0.01)])
    elif sign == "1": w = s + max(2, s * 2 // 3); x = w - s; p.rect(x, 0, w, h).poly([(x + 0.6, 0), (x + 0.6, b * 1.4), (0, b * 1.9), (0, b * 0.7)])
    elif sign == "2": w = narrow; p.w = w; full(w).gap(0, b, w - s, m).gap(s, n, w, h - b).cut("ab", x1=w).cut("a", max(1, c // 2), y0=m, x1=w).cut("e", max(1, c // 2), y1=n, x1=w)
    elif sign == "3": w = narrow; p.w = w; full(w).gap(0, b, w - s, m).gap(0, n, w - s, h - b).cut("be", x1=w).gap(0, m, max(1, s // 2), n)
    elif sign == "4": w = narrow; p.w = w; p.rect(0, 0, s, n).rect(0, m, w, n).rect(w - s, 0, w, h)
    elif sign == "5": w = narrow; p.w = w; full(w).gap(s, b, w, m).gap(0, n, w - s, h - b).cut("e", x1=w).cut("b", max(1, c // 2), y0=m, x1=w)
    elif sign == "6": w = narrow; p.w = w; full(w).gap(s, b, w, m).gap(s, n, w - s, h - b).cut("ade", x1=w).cut("b", max(1, c // 2), y0=m, x1=w)
    elif sign == "7": w = narrow; p.w = w; p.rect(0, 0, w, b).poly([(w - s * 1.1, b - 0.01), (w, b - 0.01), (w * 0.42 + s * 0.5, h), (w * 0.42 - s * 0.6, h)])
    elif sign == "8": k = max(1, c // 2); y = m + b // 2; w = narrow + (b > 2); p.w = w; full(w).gap(s, b, w - s, m).gap(s, n, w - s, h - b).cut("abde", x1=w).cut("de", k, x1=w, y1=y).cut("ab", k, x1=w, y0=y + b % 2)
    elif sign == "9": w = narrow; p.w = w; full(w).gap(s, b, w - s, m).gap(0, n, w - s, h - b).cut("abe", x1=w).cut("d", max(1, c // 2), y1=n, x1=w)
    elif sign == ".": w = s; p.rect(0, h - max(2, b), s, h)
    elif sign == ",": w = s; p.rect(0, h - max(2, b), s, h).poly([(s * 0.3, h - 0.01), (s, h - 0.01), (s * 0.5, h + b * 0.8), (0, h + b * 0.8)])
    elif sign == ":": w = s; p.rect(0, b, s, m).rect(0, n, s, n + b)
    elif sign == "!": w = s; p.rect(0, 0, s, n).rect(0, h - b, s, h)
    elif sign == "?": w = narrow; p.w = w; x = (w - s) // 2; p.rect(0, 0, w, n).gap(0, b, w - s, m).cut("ab", x1=w).cut("e", max(1, c // 2), y1=n, x1=w).gap(0, m, x, n).rect(x, m, x + s, n + (b > 2)).rect(x, h - b, x + s, h)
    elif sign == "-": w = max(4, w * 2 // 3); p.rect(0, m, w, n)
    elif sign == "+": w = s * 3 if b > 2 else 6; x = (w - s) // 2; y = (h - b) // 2; p.rect(0, y, w, y + b).rect(x, y - x, x + s, y + b + x)
    elif sign == "/": w = max(4, w // 2 + 1); p.poly([(w - s, 0), (w, 0), (s, h), (0, h)])
    elif sign == "%": k = max(1, s // 2 + (b > 2)); r = 2 * b; w = w + s; p.rect(0, 0, r, r).rect(w - r, h - r, w, h).gap(k, k, r - k, r - k).gap(w - r + k, h - r + k, w - k, h - k).poly([(w - s * 1.1, 0), (w, 0), (s * 1.1, h), (0, h)])
    elif sign == " ": w = max(3, w // 2)
    else: raise SystemExit(f"No drawing for {sign!r}")
    return p, w


SIGNS = "ABCDEFGHIJKLMNOPQRSTUVWXYZÄÖÜÉ0123456789.,:!?-+/% "


def drawing(sign, size):
    """The leaning letter: pixels relative to the top left corner of a capital, and how far the pen moves on."""
    p, w = letter(sign, size)
    return p.on, w + SIZES[size][4], p.h


def make(size):
    glyphs = {sign: drawing(sign, size) for sign in SIGNS}; h = next(iter(glyphs.values()))[2]
    rise = -min((y for on, _, _ in glyphs.values() for _, y in on)); drop = max(y for on, _, _ in glyphs.values() for _, y in on) + 1 - h
    line = rise + h + drop; across = 512; x = y = 1; places = {}
    for sign, (on, step, _) in glyphs.items():
        left = min((q[0] for q in on), default=0); wide = max((q[0] for q in on), default=0) + 1 - left
        if x + wide + 1 > across: x = 1; y += line + 1
        places[sign] = (x, y, wide, left, step); x += wide + 1
    im = Image.new("RGBA", (across, y + line + 1)); px = im.load()
    for sign, (gx, gy, wide, left, step) in places.items():
        for a, c in glyphs[sign][0]: px[gx + a - left, gy + rise + c] = (255, 255, 255, 255)
    os.makedirs(OUT, exist_ok=True); im.save(OUT + f"font_{size}.png")
    lines = [f'info face="Schwarm {size}" size={line} bold=0 italic=0 charset="" unicode=1 stretchH=100 smooth=0 aa=1 padding=0,0,0,0 spacing=0,0', f"common lineHeight={line} base={rise + h} scaleW={im.width} scaleH={im.height} pages=1 packed=0", f'page id=0 file="font_{size}.png"', f"chars count={len(places)}"]
    lines += [f"char id={ord(sign)} x={gx} y={gy} width={wide} height={line} xoffset={left} yoffset=0 xadvance={step} page=0 chnl=15" for sign, (gx, gy, wide, left, step) in sorted(places.items())]
    open(OUT + f"font_{size}.fnt", "w", encoding="utf-8", newline="\n").write("\n".join(lines) + "\n")
    print(size, "capitals", h, "line", line, "base", rise + h)


def write(im, at, text, size, colour):
    """For samples and pictures made by a tool: puts a text into a picture, at = top left corner of the first capital."""
    px = im.load(); x = at[0]
    for sign in text:
        on, step, _ = drawing(sign, size)
        for a, c in on:
            if 0 <= x + a < im.width and 0 <= at[1] + c < im.height: px[x + a, at[1] + c] = colour
        x += step
    return x


def sheet(path):
    im = Image.new("RGBA", (480, 330), (24, 14, 18, 255)); y = 8
    for size in ("small", "medium"):
        for text in ("ABCDEFGHIJKLMNOPQRSTUVWXYZ ÄÖÜÉ", "0123456789 48.217 63/151 12:47 +7% !?", "SPIELEN POKÉDEX EIER STATISTIK", "EINSTELLUNGEN BEENDEN AUFGEBEN"): write(im, (8, y), text, size, (255, 240, 224, 255)); y += SIZES[size][0] * 7 + 3
    for text in ("SPIELEN POKÉDEX", "STATISTIK MWÄQ", "0123456789 %?!"): write(im, (8, y + 4), text, "large", (255, 240, 224, 255)); y += 36
    write(im, (8, y + 6), "48.217 SÖ", "huge", (255, 240, 224, 255))
    im.resize((im.width * 3, im.height * 3), Image.NEAREST).save(path)


if __name__ == "__main__":
    q = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); q.add_argument("--sheet"); o = q.parse_args()
    for name in SIZES: make(name)
    if o.sheet: sheet(o.sheet)
