"""The engine without what the game does not need, for the builds. tools/engine/build.py makes it, once for each platform.

Where there is none, the official one of Godot is used: the game is the same, only larger. The game must not use what is left out
(tools/engine/slim.py), the start of a finished build shows that."""
import contextlib
import os
import re
import shutil
import zipfile

import places

PRESETS = os.path.join(places.ROOT, "export_presets.cfg")
LIBRARIES = os.path.join(places.ROOT, "android", "build", "libs")


def find(name: str) -> str:
    """windows.exe, android-arm64.so, android-x86_64.so, macos.zip or ios.zip, "" if there is none."""
    path = f"{places.ENGINE}/slim/{name}"
    return path if places.ENGINE and os.path.exists(path) else ""


@contextlib.contextmanager
def used_for(preset: str, name: str):
    """As long as this lasts, the preset exports with the slim engine. Then export_presets.cfg is as before."""
    engine = find(name)
    if not engine:
        print(f"no slim engine ({name}), the official one is used")
        yield False
        return
    with open(PRESETS, "rb") as file:
        before = file.read()
    text = before.decode("utf-8")
    number = re.search(r"\[preset\.(\d+)\]\s+name=\"" + re.escape(preset) + '"', text).group(1)
    head = f"[preset.{number}.options]"
    place = text.index(head) + len(head)
    rest = re.sub(r'^custom_template/release=.*\r?\n', "", text[place:], count=1, flags=re.M) if "custom_template/release" in text[place:].split("\n[")[0] else text[place:]
    try:
        with open(PRESETS, "wb") as file:
            file.write((text[:place] + f'\ncustom_template/release="{engine}"' + rest).encode("utf-8"))
        yield True
    finally:
        with open(PRESETS, "wb") as file:
            file.write(before)


def put_into_android(emulator: bool) -> None:
    """Gradle takes the engine out of a library. Other machines in it stay as they are, the game is not built for them."""
    kind, name, folder = ("debug", "android-x86_64.so", "x86_64") if emulator else ("release", "android-arm64.so", "arm64-v8a")
    library, engine, inside = f"{LIBRARIES}/{kind}/godot-lib.template_{kind}.aar", find(name), f"jni/{folder}/libgodot_android.so"
    if not engine:
        print(f"no slim engine ({name}), the official one is used")
        return
    with zipfile.ZipFile(library) as old:
        if old.getinfo(inside).file_size == os.path.getsize(engine) and old.read(inside) == open(engine, "rb").read():
            return
        with zipfile.ZipFile(library + ".new", "w", zipfile.ZIP_DEFLATED) as new:
            for entry in old.infolist():
                if entry.filename == inside:
                    new.write(engine, inside)
                else:
                    new.writestr(entry, old.read(entry))
    shutil.move(library + ".new", library)
