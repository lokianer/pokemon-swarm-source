"""python tools/build_windows.py: builds the game for a PC, one file and one window, pokemon-swarm-VERSION.exe.
The version stands in export_presets.cfg.

Godot could put the data into the program itself, but it opens the new file a second time for that, just when the virus scanner
holds it. So it writes both apart and they are joined here, in the way Godot looks for them: program, data, size of the data, mark."""
import os
import re
import shutil
import struct
import subprocess
import sys
import tempfile

import pack_data
import places
import slim_engine

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = places.BUILDS
MARK = b"GDPC"


def join(program: str, data: str, target: str) -> None:
    size = os.path.getsize(data)
    with open(target, "wb") as whole:
        with open(program, "rb") as part:
            shutil.copyfileobj(part, whole)
        whole.write(bytes(-whole.tell() % 8))
        with open(data, "rb") as part:
            if part.read(4) != MARK:
                raise ValueError(f"{data} holds no data of Godot")
            part.seek(0)
            shutil.copyfileobj(part, whole)
        rest = -(size + 12) % 8 # the end lies on a multiple of 8 as well
        whole.write(bytes(rest) + struct.pack("<Q", size + rest) + MARK)


def main() -> int:
    version = re.search(r'version/name="(.+?)"', open(os.path.join(HERE, "export_presets.cfg"), encoding="utf-8").read()).group(1)
    target = f"{OUT}/{version}/pokemon-swarm-{version}.exe"
    os.makedirs(os.path.dirname(target), exist_ok=True)
    if os.path.exists(target):
        os.remove(target)
    # See build_android.py: what a changed script would convert differently must not come from there.
    shutil.rmtree(os.path.join(HERE, ".godot", "exported"), ignore_errors=True)
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
        program, data = os.path.join(folder, "game.exe"), os.path.join(folder, "game.pck")
        command = ["godot", "--headless", "--path", HERE, "--export-release", "Windows", program]
        with slim_engine.used_for("Windows", "windows.exe"):
            result = subprocess.run(command, capture_output=True, text=True, encoding="utf-8", errors="replace")
        if not os.path.exists(program) or not os.path.exists(data):
            print((result.stdout + result.stderr)[-3000:])
            return 1
        join(program, pack_data.packed(program, data), target)
    print(f"{target}: {os.path.getsize(target) / 1e6:.0f} MB")
    return 0


if __name__ == "__main__":
    sys.exit(main())
