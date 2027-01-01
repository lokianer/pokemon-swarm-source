"""python tools/engine/build.py windows|android|emulator|mac|ios [folder] [--tests]: builds Godot without what the game does not need, see slim.py.

The programs become about 70 MB smaller on a PC. It takes some minutes once for each platform, then the game is built with it, see
tools/slim_engine.py. Without a folder: "engine" of tools/places.json. classes.json names the classes that are left out as well: what
the game begins to use has to go from that list. With --tests it becomes windows-tests.exe, which can run the tests:
    python tools/test.py --engine=FOLDER/slim/windows-tests.exe
A folder from before 1.3 has to lose its "godot", the patches are only applied to a new one. Needs git, Python and for
    windows   Visual Studio with C++
    android   the Android command line tools and JDK 17, takes 1 GB for the NDK. Vulkan, and with it Swappy, is not in it
    emulator  the same, the engine for the virtual device
    mac, ios  Xcode, only on a Mac
"""
import os
import pathlib
import shutil
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import places

VERSION = "4.8-stable"
NDK = "29.0.14206865"
MACHINES = {"windows": ["x86_64"], "android": ["arm64"], "emulator": ["x86_64"], "mac": ["arm64", "x86_64"], "ios": ["arm64"]}
PLATFORMS = {"mac": "macos", "emulator": "android"}


def run(*command, **more):
    print(">", *command, flush=True)
    subprocess.run([str(part) for part in command], check=True, **more)


def source(folder):
    """The source of exactly that version, with what has to be changed in it."""
    if not (folder / "godot").exists():
        run("git", "clone", "--depth", "1", "--branch", VERSION, "https://github.com/godotengine/godot.git", folder / "godot")
        for patch in ("no_vulkan.patch", "fast_parts.patch", "packed_files.patch"):
            run("git", "apply", "--ignore-whitespace", HERE / patch, cwd=folder / "godot")
    return folder / "godot"


def scons(folder):
    binaries = folder / "venv" / ("Scripts" if os.name == "nt" else "bin")
    if not binaries.exists():
        run(sys.executable, "-m", "venv", folder / "venv")
        run(binaries / "python", "-m", "pip", "install", "-q", "scons==4.11.1", "zstandard")
    return binaries / "scons"


def main():
    if len(sys.argv) < 2 or sys.argv[1] not in MACHINES:
        sys.exit(__doc__)
    what, tests = sys.argv[1], "--tests" in sys.argv
    folders = [one for one in sys.argv[2:] if not one.startswith("--")]
    folder = pathlib.Path(folders[0] if folders else places.ENGINE).resolve()
    folder.mkdir(parents=True, exist_ok=True)
    godot, program, env = source(folder), scons(folder), dict(os.environ)
    more = []
    if what == "windows":
        for name in ("MSYSTEM", "MINGW_PREFIX"): # else it takes the compiler of Git Bash for the one that is meant
            env.pop(name, None)
        # Small instead of fast, but for the scripts, the core and the drawing, see fast_parts.patch. Phones are slower, they stay fast.
        more = ["optimize=size", "ccflags=/Gw"] + (["disable_path_overrides=no"] if tests else []) # unused data goes as well
    if what in ("android", "emulator"):
        env["ANDROID_HOME"] = str(folder / "android-sdk")
        if places.ANDROID:
            env["JAVA_HOME"] = places.ANDROID + "/jdk-17"
        if not (folder / "android-sdk" / "ndk" / NDK).exists():
            sys.exit(f"first: sdkmanager --sdk_root={folder / 'android-sdk'} \"ndk;{NDK}\"")
        more = ["swappy=no", "generate_android_binaries=no"]
    if what == "mac": # draws by way of Metal, where the OpenGL of the system does not work. In virtual Macs Godot takes nothing else
        if not (godot / "bin/build_deps/angle-arm64-macos").exists():
            run(sys.executable, "misc/scripts/install_angle.py", cwd=godot)
        more = ["angle=yes", "module_astcenc_enabled=yes"] # ANGLE takes the decoder of that module
    for place, machine in enumerate(MACHINES[what]):
        last = place == len(MACHINES[what]) - 1
        bundle = ["generate_bundle=yes"] if last and what in ("mac", "ios") else []
        run(program, f"platform={PLATFORMS.get(what, what)}", f"arch={machine}", "target=template_debug" if what == "emulator" else "target=template_release", f"profile={HERE / 'slim.py'}", f"build_profile={HERE / 'classes.json'}",
                "progress=no", f"-j{max(1, (os.cpu_count() or 4) - 2)}", *more, *bundle, cwd=godot, env=env)
    made = {"windows": "bin/godot.windows.template_release.x86_64.exe", "mac": "bin/godot_macos.zip", "ios": "bin/godot_ios.zip",
            "android": "platform/android/java/lib/libs/release/arm64-v8a/libgodot_android.so",
            "emulator": "platform/android/java/lib/libs/debug/x86_64/libgodot_android.so"}[what]
    target = folder / "slim" / {"windows": "windows-tests.exe" if tests else "windows.exe", "mac": "macos.zip", "ios": "ios.zip", "android": "android-arm64.so", "emulator": "android-x86_64.so"}[what]
    target.parent.mkdir(exist_ok=True)
    shutil.copy(godot / made, target)
    print(f"{target}: {target.stat().st_size / 1e6:.1f} MB")


main()
