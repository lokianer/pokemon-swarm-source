"""python tools/check_export.py [preset]: compares every .tres file of the project with what an export makes of it.

The export turns them into binary files, and an exported Packed...Array with the default [] loses its content there, without a
word. The tests cannot see that, they run in the project. Needs about a minute and no device. Ends with 1 if something differs."""
import pathlib
import shutil
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
SCRIPT = str(ROOT / "tests" / "print_resources.gd")


def told(where, folder):
    command = ["godot", "--headless", *where, "--script", SCRIPT]
    result = subprocess.run(command, cwd=folder, capture_output=True, text=True, encoding="utf-8", errors="replace")
    return {tuple(line.split(" ")[1:3]): line for line in result.stdout.splitlines() if line.startswith("RESOURCE ")}


def main():
    preset = sys.argv[1] if len(sys.argv) > 1 else "Android"
    shutil.rmtree(ROOT / ".godot" / "exported", ignore_errors=True) # it does not notice when only a script has changed
    with tempfile.TemporaryDirectory() as folder:
        pack = str(pathlib.Path(folder) / "game.pck")
        subprocess.run(["godot", "--headless", "--path", str(ROOT), "--export-pack", preset, pack], capture_output=True)
        if not pathlib.Path(pack).exists():
            sys.exit("the export failed")
        project, exported = told(["--path", str(ROOT)], folder), told(["--main-pack", pack], folder)
    lost = [" ".join(key) for key in project if project[key] != exported.get(key)]
    print(*lost[:40], sep="\n", end="\n" if lost else "")
    print(f"{len(project)} properties compared, {len(lost)} differ")
    sys.exit(1 if lost or not project else 0)


main()
