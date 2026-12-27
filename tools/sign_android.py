"""python tools/sign_android.py FILE.apk: signs a finished APK again with the own key. build_android.py does it by itself.

The folder places.SIGNING holds what it takes. It is not part of the project and must never get into a repository:
    release.keystore     the own key
    signing.json         its alias and password
    old-debug.keystore   the debug key that signed everything up to 1.0.7
    lineage              the proof, signed by the old key, that the new one follows it
With the proof Android 9 and later install the new version over an old one, and the save stays. Android 7 and 8 do not know
such a proof, they go on with the old key."""
import glob
import json
import os
import subprocess
import sys

import places

_FILES = ("release.keystore", "signing.json", "old-debug.keystore", "lineage")
_FIRST_WITH_PROOF = "28" # Android 9


def is_ready() -> bool:
    found = [name for name in _FILES if os.path.exists(f"{places.SIGNING}/{name}")]
    if found and len(found) < len(_FILES): # rather stop than sign with the wrong key
        sys.exit(f"{places.SIGNING} is not complete, only {', '.join(found)}")
    return bool(found)


def sign(apk: str) -> None:
    own = json.load(open(places.SIGNING + "/signing.json", encoding="utf-8"))
    env = dict(os.environ, SWARM_OLD="android", SWARM_NEW=own["password"]) # not in the command, others could read it there
    subprocess.run(_tool() + ["sign", "--ks", places.SIGNING + "/old-debug.keystore", "--ks-key-alias", "androiddebugkey", "--ks-pass", "env:SWARM_OLD",
                              "--next-signer", "--ks", places.SIGNING + "/release.keystore", "--ks-key-alias", own["alias"], "--ks-pass", "env:SWARM_NEW",
                              "--lineage", places.SIGNING + "/lineage", "--rotation-min-sdk-version", _FIRST_WITH_PROOF, "--v4-signing-enabled", "false", apk], env=env, check=True)
    subprocess.run(_tool() + ["verify", apk], check=True, stdout=subprocess.DEVNULL)


def _tool() -> list[str]:
    java = places.ANDROID + "/jdk-17/bin/java" if places.ANDROID else "java"
    sdk = places.ANDROID + "/android-sdk" if places.ANDROID else os.environ.get("ANDROID_HOME", os.path.expanduser("~/AppData/Local/Android/Sdk"))
    found = glob.glob(sdk + "/build-tools/*/lib/apksigner.jar")
    if not found:
        sys.exit(f"apksigner is not in {sdk}")
    return [java, "-jar", max(found, key=lambda path: [int(part) if part.isdigit() else 0 for part in path.replace("\\", "/").split("/")[-3].split(".")])]


if __name__ == "__main__":
    if len(sys.argv) != 2 or not is_ready():
        sys.exit(__doc__)
    sign(sys.argv[1])
