"""Runs the tests in several Godots at once and sums up:  python tools/test.py [part ...] [--at-once=4] [--engine=windows-tests.exe]

A part is the name of a file in tests/ without test_ and .gd. Without parts all of them run. How long each one took is kept in
.godot/test_times.json, so that the next run spreads them evenly. Ends with 1 if a test failed or a Godot broke off.
"""
import json
import pathlib
import re
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor

ROOT = pathlib.Path(__file__).resolve().parent.parent
TIMES = ROOT / ".godot" / "test_times.json"
COMMAND = ["godot", "--headless", "--path", str(ROOT), "--fixed-fps", "60", "--script", "res://tests/run_tests.gd", "--", "--times"]
LONGEST = 480          # seconds for one Godot, about twice as long as all tests take while somebody plays beside them
SUM = re.compile(r"(\d+) tests passed, (\d+) failed, (\d+) checks")


def run(tests):
    """All pipes have to be read at the same time: a Godot whose pipe is full waits, and then they run one after the other."""
    process = subprocess.Popen(COMMAND + tests, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace")
    try:
        text = process.communicate(timeout=LONGEST)[0]
    except subprocess.TimeoutExpired:     # a script that does not compile can leave a test waiting forever
        process.kill()
        text = process.communicate()[0]
    return process.returncode, text


def main():
    sys.stdout.reconfigure(errors="replace")
    parts = [a for a in sys.argv[1:] if not a.startswith("--")]
    COMMAND[0] = next((a.split("=")[1] for a in sys.argv[1:] if a.startswith("--engine=")), COMMAND[0]) # the slim one, see tools/engine/build.py
    at_once = int(next((a.split("=")[1] for a in sys.argv[1:] if a.startswith("--at-once=")), 4))
    every = {p.stem.removeprefix("test_"): re.findall(r"^func (test_\w+)", p.read_text(encoding="utf-8"), re.M)
             for p in sorted((ROOT / "tests").glob("test_*.gd")) if p.stem != "test_case"}
    unknown = [p for p in parts if p not in every]
    if unknown:
        sys.exit(f"no such part: {', '.join(unknown)}. There are: {', '.join(every)}")
    tests = [f"{part}.{test}" for part in parts or every for test in every[part]]
    times = json.loads(TIMES.read_text()) if TIMES.exists() else {}
    groups = [[0, []] for _ in range(min(at_once, len(tests)))]
    for test in sorted(tests, key=lambda one: -times.get(one, 300)):
        smallest = min(groups, key=lambda g: g[0])
        smallest[0] += times.get(test, 300)
        smallest[1].append(test)
    started = time.time()
    with ThreadPoolExecutor(len(groups)) as pool:
        ended = list(pool.map(run, [group for _, group in groups]))
    total, broken = [0, 0, 0], False
    for (_, group), (code, text) in zip(groups, ended):
        found = SUM.search(text)
        for name, took in re.findall(r"^time (\S+) (\d+)", text, re.M):
            times[name] = int(took)
        if found:
            total = [a + int(b) for a, b in zip(total, found.groups())]
        if not found or code:
            broken = True
            lines = [line for line in text.splitlines() if not line.startswith(("time ", "Godot Engine")) and line.strip()]
            print(*(lines[:40] or [f"nothing from, ended with {code & 0xffffffff:#x}: {' '.join(group)}"]), sep="\n")
    TIMES.parent.mkdir(exist_ok=True)
    TIMES.write_text(json.dumps(times))
    missing = len(tests) - total[0] - total[1]
    print("%d tests passed, %d failed, %d checks, %.1f s" % (*total, time.time() - started) + (f", {missing} DID NOT RUN" if missing else ""))
    sys.exit(1 if broken or missing else 0)


main()
