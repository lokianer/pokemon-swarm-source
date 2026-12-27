"""A small drawing with colour numbers as pixels, for the *_art.py files."""


class Canvas:
    def __init__(s, w, h): s.w, s.h, s.g = w, h, [[0] * w for _ in range(h)]
    def rect(s, x0, y0, x1, y1, c):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if 0 <= x < s.w and 0 <= y < s.h: s.g[y][x] = c
        return s
    def box(s, x0, y0, x1, y1, fill, line, round=True):
        """Filled rectangle with outline, corners cut off like in the originals."""
        s.rect(x0, y0, x1, y1, line); s.rect(x0 + 1, y0 + 1, x1 - 1, y1 - 1, fill)
        if round:
            for x, y in ((x0, y0), (x1, y0)): s.g[y][x] = 0
        return s
    def dots(s, c, *cells):
        for x, y in cells: s.g[y][x] = c
        return s
    def text(s, x0, y0, rows):
        for j, r in enumerate(rows.split()):
            for i, c in enumerate(r):
                if c != ".": s.g[y0 + j][x0 + i] = int(c, 16)
        return s
    def rows(s): return [tuple(r) for r in s.g]
