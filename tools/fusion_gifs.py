"""python tools/fusion_gifs.py FOLDER: makes docs/guide/fusions/ICE-NORMAL.gif and so on for the guide, one for every fused attack.

FOLDER holds one picture for each of them, ICE+NORMAL.webp: 25 moments of 230 x 170 beside each other, twelve in a second, taken in the
game. The first one is without the attack. All moments share one palette, so that nothing flickers."""
import os
import sys
from concurrent.futures import ProcessPoolExecutor

from PIL import Image

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = HERE + "/docs/guide/fusions/"
WIDE, HIGH, COUNT = 230, 170, 25
COLOURS = 128


def make(job: tuple) -> int:
    source, target = job
    row = Image.open(source).convert("RGB")
    moments = [row.crop((i * WIDE, 0, (i + 1) * WIDE, HIGH)) for i in range(COUNT)]
    column = Image.new("RGB", (WIDE, HIGH * COUNT))
    for i, moment in enumerate(moments):
        column.paste(moment, (0, HIGH * i))
    palette = column.quantize(COLOURS, dither=Image.Dither.NONE)
    first, *others = [moment.quantize(palette=palette, dither=Image.Dither.NONE) for moment in moments]
    first.save(target, save_all=True, append_images=others, duration=[80] * (COUNT - 1) + [500], loop=0, optimize=True, disposal=1)
    return os.path.getsize(target)


def main() -> None:
    folder = sys.argv[1]
    os.makedirs(OUT, exist_ok=True)
    jobs = [(os.path.join(folder, name), OUT + name[:-5].replace("+", "-") + ".gif") for name in sorted(os.listdir(folder)) if name.endswith(".webp") and "+" in name]
    with ProcessPoolExecutor(8) as pool:
        sizes = list(pool.map(make, jobs, chunksize=6))
    print(f"{len(sizes)} fusions, {sum(sizes) / 1e6:.1f} MB")


if __name__ == "__main__":
    main()
