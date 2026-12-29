#!/usr/bin/env python3
"""Lets the bots play many rounds and shows how hard the game is.

    python tools/measure_rounds.py                            both bots, up to three stages, about a minute
    python tools/measure_rounds.py --stages 1 --seconds 40    first stage only
    python tools/measure_rounds.py --bot clumsy --leader 25   one bot, one leader
    python tools/measure_rounds.py --details                  also every round for itself
    python tools/measure_rounds.py --try health_doubles=3.5 boss_health=1000/2000/3000    other values than in data/round.tres

Three Godots play at once until the time is up and finish the round they are in. The more seconds, the more rounds, the
smaller the error: with 20 rounds a share of 85 % means 85 ± 8.
Targets for stage 1/2/3: skilled 95/60/45 %, clumsy 90/55/30 % of all rounds that began.
"""
import argparse, json, os, subprocess, sys, threading, time

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TARGETS = {"skilled": (95, 60, 45), "clumsy": (90, 55, 30)}


def middle(values):
    values = sorted(values)
    return values[len(values) // 2] if values else 0


def show(bot, notes, o):
    rounds = len({n["seed"] for n in notes})
    print(f"\n{bot}, {rounds} rounds" + (f", leader {o.leader}" if o.leader else ""))
    if not rounds: return
    print("stage  arrived  done  target  level  lost per wave in % (last: boss)       crowd  K     boss  second wind used")
    for stage in range(1, o.stages + 1):
        some = [n for n in notes if n["stage"] == stage]
        done = [n for n in some if n["done"]]
        if not some: break
        lost = " ".join(f"{100 * sum(n['lost'][i] for n in some) / len(some):4.0f}" for i in range(7))
        print(f"{stage:5}  {len(some):7}  {100 * len(done) / rounds:3.0f}%  {TARGETS[bot][stage - 1] if stage < 4 else 0:5}%  {middle([n['level'] for n in done or some]):5}  {lost}  {middle([n['crowd'] for n in some]):10}  {middle([n['director'] for n in some]):.2f}"
              f"  {middle([n['boss_seconds'] for n in done]):3.0f} s  {sum(1 for n in some if n['wind'] == 0):3}")


def main():
    q = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    q.add_argument("--seconds", type=int, default=50, help="for all bots together"); q.add_argument("--stages", type=int, default=3); q.add_argument("--bot", choices=("skilled", "clumsy")); q.add_argument("--leader", type=int, default=0)
    q.add_argument("--generation", type=int, default=1); q.add_argument("--director", type=float, default=1.0, help="factor at the start of a round"); q.add_argument("--first", type=int, default=1, help="number of the first world")
    q.add_argument("--hz", type=int, default=30, help="steps a second, 60 is the real thing"); q.add_argument("--processes", type=int, default=3); q.add_argument("--details", action="store_true"); q.add_argument("--try", nargs="*", default=[], dest="values"); q.add_argument("--godot", default="godot"); o = q.parse_args()
    started = time.time(); bots = [o.bot] if o.bot else ["skilled", "clumsy"]; notes = {bot: [] for bot in bots}; strange = []; running = []

    def play(place):
        """One of the processes: it plays for one bot after the other, always other worlds."""
        for bot in bots:
            options = [f"stages={o.stages}", f"generation={o.generation}", f"director={round(o.director * 100)}", f"hz={o.hz}", f"first={o.first + place}", f"step={o.processes}", f"seconds={o.seconds // len(bots)}"] + ([f"leader={o.leader}"] if o.leader else []) + [f"data.{value}" for value in o.values]
            process = subprocess.Popen([o.godot, "--headless", "--path", HERE, "--script", "res://tests/measure.gd", "--", bot, *options], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace")
            running.append(process)
            for line in process.stdout:
                if line.startswith("{"): notes[bot].append(json.loads(line))
                elif "ERROR" in line or "WARNING" in line: strange.append(line.strip())
            process.wait()

    threads = [threading.Thread(target=play, args=(place,), daemon=True) for place in range(o.processes)]
    for thread in threads: thread.start()
    for thread in threads: thread.join(max(1, started + o.seconds + 45 - time.time()))
    for process in running:                                               # nothing of it may go on by itself
        if process.poll() is None: process.kill(); strange.append("a round did not end in time")
    for bot in bots:
        show(bot, notes[bot], o)
        if o.details:
            for n in sorted(notes[bot], key=lambda n: (n["seed"], n["stage"])):
                print(f"   {n['seed']:4} leader {n['leader']:4} stage {n['stage']} {n['arena']:14} {'done' if n['done'] else 'FELL'} at {n['seconds'] // 60}:{n['seconds'] % 60:02} Lv {n['level']:3} lost {' '.join(f'{100 * v:4.0f}' for v in n['lost'])} crowd {n['crowd']:3} K {n['director']:.2f} {n['boss']} {n['boss_seconds']:.0f} s")
    print(f"\n{time.time() - started:.0f} s, {middle([n['ms'] for bot in bots for n in notes[bot]]):.2f} ms per moment")
    for line in sorted(set(strange)): print("ENGINE:", line)
    sys.exit(1 if strange else 0)


if __name__ == "__main__":
    main()
