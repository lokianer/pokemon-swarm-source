"""python tools/build_android.py [emulator]: builds the game for Android, needs about two minutes.

Without an argument: a fast build for a real device, pokemon-swarm-VERSION.apk.
With "emulator": a build with error messages for the virtual device, emulator.apk. Where they go: places.py.
The version stands in export_presets.cfg. Always the same key signs, so a new version installs over the old one: the own key if there is one, see sign_android.py."""
import os
import re
import shutil
import subprocess
import sys
import tempfile

import places
import sign_android
import slim_engine

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = places.BUILDS
KEY = os.path.join(os.environ["APPDATA"], "Godot", "keystores", "debug.keystore")


def main() -> int:
    emulator = "emulator" in sys.argv[1:]
    version = re.search(r'version/name="(.+?)"', open(os.path.join(HERE, "export_presets.cfg"), encoding="utf-8").read()).group(1)
    target = f"{OUT}/Sonstiges/emulator.apk" if emulator else f"{OUT}/{version}/pokemon-swarm-{version}.apk"
    env = dict(os.environ, GODOT_ANDROID_KEYSTORE_RELEASE_PATH=KEY, GODOT_ANDROID_KEYSTORE_RELEASE_USER="androiddebugkey",
               GODOT_ANDROID_KEYSTORE_RELEASE_PASSWORD="android")
    if places.ANDROID:
        env |= {"JAVA_HOME": places.ANDROID + "/jdk-17", "GRADLE_USER_HOME": places.ANDROID + "/gradle"}
    os.makedirs(os.path.dirname(target), exist_ok=True)
    if os.path.exists(target):
        os.remove(target)
    # Godot keeps converted resources here and does not notice when only the script behind them has changed.
    shutil.rmtree(os.path.join(HERE, ".godot", "exported"), ignore_errors=True)
    command = ["godot", "--headless", "--path", HERE]
    if not os.path.exists(os.path.join(HERE, "android", "build")):
        # It only comes along with an export. That one is thrown away, it has the large engine.
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
            subprocess.run(command + ["--install-android-build-template", "--export-release", "Android", folder + "/first.apk"], env=env, capture_output=True)
    slim_engine.put_into_android(emulator)
    command += ["--export-debug", "Android Emulator"] if emulator else ["--export-release", "Android"]
    result = subprocess.run(command + [target], env=env, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if not os.path.exists(target):
        print((result.stdout + result.stderr)[-3000:])
        return 1
    if not emulator and sign_android.is_ready():
        sign_android.sign(target)
        print("signed with the own key")
    print(f"{target}: {os.path.getsize(target) / 1e6:.0f} MB")
    return 0


if __name__ == "__main__":
    sys.exit(main())
