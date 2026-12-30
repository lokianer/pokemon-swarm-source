#!/usr/bin/env python3
"""Renders music, sound effects and cries out of the sound data of the sources into assets/sound/.

    python tools/render_sound.py                        everything that data/sounds.json lists, and all cries
    python tools/render_sound.py home boss hit          these titles only
    python tools/render_sound.py --only cries           one part only: music, fanfares, effects, cries
    python tools/render_sound.py --cries 1 25 150       the cries of these numbers only
    python tools/render_sound.py --add beach=mus_surf --to music --for "a second one for the coast"
                                                        writes a new title into data/sounds.json and renders it
    python tools/render_sound.py --songs mus_route      what the sources have under this name: length, loop, tone
    python tools/render_sound.py --check                measures the finished files, changes nothing
    python tools/render_sound.py --source PATH          another copy of the sources

The sources are only read. gba_sound.py plays its songs like the game does, this file cuts, levels and packs them. Every
piece of music becomes one file of intro and one round; where the round begins is written into its .import file. The same
input always gives the same file. After new files: godot --headless --path . --import

Music, fanfares and cries become Ogg Vorbis. Effects stay WAV, because Godot needs 0.5 ms to start an Ogg and 0.04 ms to
start a WAV, and in a swarm several start at once.

What an entry of data/sounds.json can say:
    song        the MIDI file in the sources
    for         what the title is meant for
    louder      in dB against the other titles of its part, -6 is half as loud
    length      cut after so many seconds, with a short fade
    gap, voices, spread, important      only for effects and only for the game: how often it may be heard, see
                src/sound/jukebox.gd
"""
from __future__ import annotations

import argparse
import functools
import glob
import json
import math
import os
import re
import struct
import subprocess
import sys
import wave
from array import array
from concurrent.futures import ProcessPoolExecutor

sys.dont_write_bytecode = True
import gba_sound
import places
from gba_sound import FRAME, FRAMES_PER_SECOND, RATE, SoundSource

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))).replace("\\", "/")
TITLES = HERE + "/data/sounds.json"
OUT = HERE + "/assets/sound"
PACK = OUT + "/cries.pack"
CRIES = HERE + "/.godot/cries"  # single files, only while they are worked on
SOURCE = places.SOURCE
FFMPEG = "ffmpeg"                                                        # has to be in the PATH
PROCESSES = 6
PARTS = ("music", "fanfares", "effects", "cries")

# Loudness in LUFS: of the whole piece for music, of the loudest 0.2 seconds for everything short.
LOUDNESS = {"music": -20.0, "fanfares": -17.0, "effects": -20.0, "cries": -20.0}
PEAK = 0.84  # highest value in a file, leaves room for what Vorbis adds
QUALITY = {"music": 2.0, "fanfares": 3.0, "cries": 1.0}  # of Ogg Vorbis
CRY_RATE = 22050
CRY_SECONDS = 140 / 59.7275  # the game cuts every cry after 140 frames
LONGEST_SETTLING = 10.0  # seconds after the start of the round in which its two rounds have to become the same


# --- measuring -------------------------------------------------------------------------------------------------------


def weighted_squares(values: array | list[float], rate: int) -> list[float]:
    """The power of a sound as the ear weighs it (ITU-R BS.1770): highs a little more, lows less."""
    k = math.tan(math.pi * 1681.974450955533 / rate)
    q, high, band = 0.7071752369554196, 10 ** (3.999843853973347 / 20), 10 ** (3.999843853973347 / 20 * 0.4996667741545416)
    a0 = 1 + k / q + k * k
    b0, b1, b2 = (high + band * k / q + k * k) / a0, 2 * (k * k - high) / a0, (high - band * k / q + k * k) / a0
    a1, a2 = 2 * (k * k - 1) / a0, (1 - k / q + k * k) / a0
    k = math.tan(math.pi * 38.13547087602444 / rate)
    q = 0.5003270373238773
    a0 = 1 + k / q + k * k
    c1, c2 = 2 * (k * k - 1) / a0, (1 - k / q + k * k) / a0
    out: list[float] = []
    x1 = x2 = y1 = y2 = z1 = z2 = 0.0
    for x in values:
        y = b0 * x + b1 * x1 + b2 * x2 - a1 * y1 - a2 * y2
        z = y - 2 * y1 + y2 - c1 * z1 - c2 * z2
        x2, x1, y2, y1, z2, z1 = x1, x, y1, y, z1, z
        out.append(z * z)
    return out


def _lufs(power: float) -> float:
    return -0.691 + 10 * math.log10(power) if power > 1e-12 else -120.0


def loudness(channels: list[array], rate: int, whole: bool) -> float:
    """In LUFS. whole: of the piece without its quiet parts, otherwise of its loudest 0.2 seconds."""
    window, hop = (4, rate // 10) if whole else (4, rate // 20)
    blocks: list[float] = []
    squares = [weighted_squares(values, rate) for values in channels]
    for at in range(0, max(1, len(squares[0]) - hop + 1), hop):
        blocks.append(sum(sum(one[at : at + hop]) for one in squares) / hop)
    if len(channels) == 1:
        blocks = [2 * block for block in blocks]  # one channel sounds from both sides
    blocks += [0.0] * (window - len(blocks))
    means = [sum(blocks[i : i + window]) / window for i in range(len(blocks) - window + 1)]
    if not whole:
        return _lufs(max(means))
    loud = [mean for mean in means if _lufs(mean) > -70]
    if not loud:
        return -120.0
    gate = sum(loud) / len(loud) / 10
    return _lufs(sum(mean for mean in loud if mean > gate) / max(1, sum(mean > gate for mean in loud)))


def _fourier(values: list[complex]) -> list[complex]:
    size = len(values)
    if size == 1:
        return values
    even, odd = _fourier(values[::2]), _fourier(values[1::2])
    turned = [a * b for a, b in zip(_turns(size), odd)]
    return [a + b for a, b in zip(even, turned)] + [a - b for a, b in zip(even, turned)]


@functools.lru_cache(maxsize=None)
def _turns(size: int) -> list[complex]:
    return [complex(math.cos(2 * math.pi * i / size), -math.sin(2 * math.pi * i / size)) for i in range(size // 2)]


def tone(values: array | list[float], rate: int, looks: int = 40) -> tuple[float, float, float]:
    """Where a sound lies: its centre in Hz, and the shares of its power below 250 Hz and above 4000 Hz."""
    size = 1024
    values = values if len(values) >= size else list(values) + [0.0] * (size - len(values))
    window = [0.5 - 0.5 * math.cos(2 * math.pi * i / size) for i in range(size)]
    power = [0.0] * (size // 2)
    last = len(values) - size
    for look in range(looks if last > size else 1):
        at = last * look // max(1, looks - 1)
        bins = _fourier([complex(a * b) for a, b in zip(values[at : at + size], window)])
        power = [a + abs(b) ** 2 for a, b in zip(power, bins)]
    total = sum(power[1:]) or 1.0
    hertz = [i * rate / size for i in range(size // 2)]
    centre = sum(a * b for a, b in zip(hertz[1:], power[1:])) / total
    low = sum(p for f, p in zip(hertz, power) if 0 < f < 250) / total
    return centre, low, sum(p for f, p in zip(hertz, power) if f > 4000) / total


def frequency(values: array | list[float], rate: int, about: float) -> float:
    """The exact frequency of the tone near the given one: how far its phase turns between two looks."""
    size = min(len(values) // 2, max(2048, int(rate / about * 24)))
    window = [0.5 - 0.5 * math.cos(2 * math.pi * i / size) for i in range(size)]
    step = min(size // 4, int(rate / about * 6))
    phases = []
    for at in (len(values) // 4, len(values) // 4 + step):
        turn = [2 * math.pi * about * (at + i) / rate for i in range(size)]
        part = values[at : at + size]
        real = sum(v * w * math.cos(t) for v, w, t in zip(part, window, turn))
        imag = -sum(v * w * math.sin(t) for v, w, t in zip(part, window, turn))
        phases.append(math.atan2(imag, real))
    change = (phases[1] - phases[0] + math.pi) % (2 * math.pi) - math.pi
    return about + change * rate / (2 * math.pi * step)


# --- cutting and packing ---------------------------------------------------------------------------------------------


def write(channels: list[array], path: str, quality: float = 0.0, rate: int = RATE) -> int:
    """Writes the sound as WAV or Ogg Vorbis, as the name of the file says, and returns the size of the file."""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    raw = channels[0]
    if len(channels) == 2:
        raw = array("f", bytes(8 * len(channels[0])))
        raw[0::2], raw[1::2] = channels
    if path.endswith(".wav"):
        with wave.open(path, "wb") as file:
            file.setparams((len(channels), 2, RATE, 0, "NONE", ""))
            file.writeframes(array("h", [round(max(-1.0, min(1.0, value)) * 32767) for value in raw]).tobytes())
        return os.path.getsize(path)
    command = [FFMPEG, "-v", "error", "-y", "-f", "f32le", "-ar", str(RATE), "-ac", str(len(channels)), "-i", "-"]
    command += ["-ar", str(rate), "-map_metadata", "-1", "-fflags", "+bitexact", "-flags:a", "+bitexact"]
    command += ["-c:a", "libvorbis", "-q:a", str(quality), path]
    subprocess.run(command, input=raw.tobytes(), check=True)
    return os.path.getsize(path)


def read(path: str) -> tuple[list[array], int]:
    """The channels of a finished file and its rate."""
    if path.endswith(".wav"):
        with wave.open(path, "rb") as file:
            values = array("f", [value / 32767 for value in array("h", file.readframes(file.getnframes()))])
            return [values[side :: file.getnchannels()] for side in range(file.getnchannels())], file.getframerate()
    about = subprocess.run([FFMPEG, "-hide_banner", "-i", path], capture_output=True, text=True).stderr
    match = re.search(r"Audio: vorbis, (\d+) Hz, (mono|stereo)", about)
    if not match:
        raise ValueError(f"{path} is no Ogg Vorbis file")
    count = 1 if match[2] == "mono" else 2
    raw = subprocess.run([FFMPEG, "-v", "error", "-i", path, "-f", "f32le", "-"], capture_output=True, check=True).stdout
    values = array("f", raw)
    return [values[side::count] for side in range(count)], int(match[1])


def leveled(channels: list[array], target: float, whole: bool, rate: int = RATE) -> tuple[list[array], float]:
    """The sound with the wanted loudness, or as near to it as its peaks allow. Also returns what is missing in dB."""
    gain = 10 ** ((target - loudness(channels, rate, whole)) / 20)
    peak = max(max(max(values), -min(values)) for values in channels)
    room = min(1.0, PEAK / (peak * gain))
    gain *= room
    return [array("f", [value * gain for value in values]) for values in channels], -20 * math.log10(room)


def trimmed(channels: list[array], floor: float = 0.004) -> list[array]:
    """Without the silence at both ends: what is quieter than this part of the highest peak."""
    over = floor * max(max(max(values), -min(values)) for values in channels)
    start = max(0, silence(channels, over) - RATE // 500)
    end = len(channels[0]) - silence([values[::-1] for values in channels], over)
    return [values[start:end] for values in channels]


def silence(channels: list[array], over: float = 0.0) -> int:
    """How many values at the front are not louder than that, on all channels."""
    return min(next((i for i, value in enumerate(values) if value > over or value < -over), len(values)) for values in channels)


def faded(channels: list[array], start: int, end: int) -> list[array]:
    out = []
    for values in channels:
        values = array("f", values)
        for i in range(min(start, len(values))):
            values[i] *= (i + 1) / start
        for i in range(min(end, len(values))):
            values[-1 - i] *= i / end
        out.append(values)
    return out


def looped(take: gba_sound.Take, channels: list[array]) -> tuple[list[array], int, float]:
    """Cuts intro and one round out of two. Returns also where the round begins, and how loud the difference between the
    two rounds is at that place, in dB against the piece.

    At its very beginning the first round still sounds different from the second one, because notes of the intro or of
    the end of the round die away in it. So the file ends, and its loop begins, a little later: where both are the same."""
    first, again = (frame * FRAME for frame in take.loop)
    power = math.sqrt(sum(value * value for values in channels for value in values[first:again]) / (again - first)) or 1.0
    block = RATE // 20
    best, quietest = block, 1e9
    for at in range(block, len(channels[0]) - again - block, block):
        error = 0.0
        for values in channels:
            pairs = zip(values[first + at - block // 2 : first + at + block], values[again + at - block // 2 : again + at + block])
            error += sum((a - b) ** 2 for a, b in pairs)
        error = math.sqrt(error / (1.5 * block)) / power
        if error < quietest * 0.7:
            best, quietest = at, error
        if quietest < 0.0003:
            break
    start, end = first + best, again + best
    blend = RATE // 50
    out = []
    for values in channels:
        values = array("f", values[:end])
        for i in range(blend):
            share = (i + 1) / blend
            values[end - blend + i] += share * (values[start - blend + i] - values[end - blend + i])
        out.append(values)
    return out, start, 20 * math.log10(max(quietest, 1e-6))


def write_loop(path: str, seconds: float) -> None:
    """Tells Godot in the .import file where the round begins. Half a value more, because Godot rounds down."""
    wanted = {"loop": "true", "loop_offset": repr(round(seconds + 0.5 / RATE, 7))}
    target = path + ".import"
    text = f'[remap]\n\nimporter="oggvorbisstr"\ntype="AudioStreamOggVorbis"\n\n[deps]\n\nsource_file="res://{path[len(HERE) + 1:]}"\n\n[params]\n\nloop=false\nloop_offset=0\nbpm=0\nbeat_count=0\nbar_beats=4\n'
    if os.path.exists(target):
        with open(target, encoding="utf-8") as file:
            text = file.read()
    for key, value in wanted.items():
        text = re.sub(rf"^{key}=.*$", f"{key}={value}", text, flags=re.M)
    with open(target, "w", encoding="utf-8", newline="\n") as file:
        file.write(text)


# --- rendering -------------------------------------------------------------------------------------------------------


def path_of(part: str, title: str) -> str:
    return f"{CRIES if part == 'cries' else OUT + '/' + part}/{title}.{'wav' if part == 'effects' else 'ogg'}"


def _beginning(sound: bytes) -> int:
    """Bytes of an Ogg Vorbis file before its sound: the pages with the first three packets."""
    at = packets = 0
    while packets < 3:
        sizes = sound[at + 27 : at + 27 + sound[at + 26]]
        packets += sum(size < 255 for size in sizes)
        at += 27 + len(sizes) + sum(sizes)
    return at


def pack_cries() -> int:
    """All cries in one file, see Jukebox.cry_of(). Their beginnings are the same and are kept only once."""
    beginning, ends, sounds = b"", [], b""
    for number in range(1, 1026):
        with open(path_of("cries", f"{number:04d}"), "rb") as file:
            sound = file.read()
        beginning = beginning or sound[: _beginning(sound)]
        if not sound.startswith(beginning) or _beginning(sound) != len(beginning):
            raise ValueError(f"cry {number} begins in another way than the first one")
        sounds += sound[len(beginning) :]
        ends.append(len(sounds))
    with open(PACK, "wb") as file:
        file.write(struct.pack("<1026I", len(beginning), *ends) + beginning + sounds)
    return os.path.getsize(PACK)


def unpack_cries() -> None:
    """The cries as single files, to look at them or to replace a few."""
    os.makedirs(CRIES, exist_ok=True)
    with open(PACK, "rb") as file:
        length, *ends = struct.unpack("<1026I", file.read(4104))
        beginning, sounds = file.read(length), file.read()
    for number, (start, end) in enumerate(zip([0] + ends, ends), 1):
        with open(path_of("cries", f"{number:04d}"), "wb") as file:
            file.write(beginning + sounds[start:end])


@functools.lru_cache(maxsize=1)
def _source(root: str) -> SoundSource:
    return SoundSource(root)


def render_title(job: tuple[str, str, str, dict]) -> str:
    """Renders one title of data/sounds.json. Returns a line that tells what became of it."""
    root, part, title, entry = job
    source = _source(root)
    song = source.song(entry["song"])
    target = LOUDNESS[part] + entry.get("louder", 0)
    loops = any(command == "loop end" for track in song.tracks for _, command, _, _ in track)
    notes = ""
    if part == "music" and loops:
        take = gba_sound.perform(source, song, seconds=LONGEST_SETTLING, loops=1)
        channels = list(gba_sound.synthesize(take))
        channels, start, seam = looped(take, channels)
        nothing = silence(channels)
        channels, start = [values[nothing:] for values in channels], start - nothing
        channels, missing = leveled(channels, target, True)
        size = write(channels, path_of(part, title), QUALITY[part])
        write_loop(path_of(part, title), start / RATE)
        notes = f"round from {start / RATE:.2f} s, its two rounds differ by {seam:.0f} dB there"
    else:
        take = gba_sound.perform(source, song, seconds=entry.get("length", 20.0) + 0.1)
        left, right = gba_sound.synthesize(take)
        channels = [left, right] if part != "effects" else [array("f", [(a + b) / 2 for a, b in zip(left, right)])]
        channels = trimmed(channels)
        if "length" in entry:
            channels = [values[: int(entry["length"] * RATE)] for values in channels]
        channels = faded(channels, RATE // 1000, min(len(channels[0]) // 4, RATE // 12) if "length" in entry else RATE // 200)
        channels, missing = leveled(channels, target, False)
        size = write(channels, path_of(part, title), QUALITY.get(part, 0.0))
    seconds = len(channels[0]) / RATE
    if missing > 0.5:
        notes += f" {missing:.1f} dB quieter than wanted, because of its peaks"
    return f"{part:8s} {title:20s} {entry['song']:26s} {seconds:7.2f} s {size / 1024:6.0f} KB {size * 8 / seconds / 1000:4.0f} kbit/s  {notes}"


def cries(root: str) -> list[tuple[int, str]]:
    """Number in the National Dex and file name of every cry. Pokémon with several forms get their first one."""
    with open(f"{root}/include/constants/pokedex.h", encoding="utf-8") as file:
        text = file.read()
    text = text[text.index("#define FOREACH_SPECIES_IN_NATIONAL_DEX(F)") :]
    names = re.findall(r"F\((\w+)\)", text[: text.index("\n\n")])
    files = {os.path.basename(path)[:-4] for path in glob.glob(f"{glob.escape(root)}/sound/direct_sound_samples/cries/*.wav")}
    forms: dict[str, str] = {}
    for path in sorted(glob.glob(f"{glob.escape(root)}/src/data/pokemon/species_info/gen_*_families.h")):
        with open(path, encoding="utf-8") as file:
            for block in re.split(r"\n    \[SPECIES_", file.read())[1:]:
                cry = re.search(r"\.cryId = CRY_(\w+)", block)
                number = re.search(r"\.natDexNum = NATIONAL_DEX_(\w+)", block)
                if cry and number:
                    forms.setdefault(number[1], cry[1])
    out: list[tuple[int, str]] = []
    for number, name in enumerate(names):
        if number:
            own = name.lower() if name.lower() in files else forms.get(name, name).lower()
            out.append((number, own if own in files else ""))
    return out


def render_cry(job: tuple[str, int, str]) -> tuple[int, str, int, float]:
    root, number, name = job
    sample = gba_sound.Sample(f"{root}/sound/direct_sound_samples/cries/{name}.wav")
    channels = trimmed([gba_sound.resampled(sample)], 0.01)
    limit = int(CRY_SECONDS * RATE)
    cut = len(channels[0]) > limit
    channels = faded([values[:limit] for values in channels], RATE // 1000, RATE // 10 if cut else RATE // 100)
    channels, _ = leveled(channels, LOUDNESS["cries"], False)
    size = write(channels, path_of("cries", f"{number:04d}"), QUALITY["cries"], CRY_RATE)
    return number, name, size, len(channels[0]) / RATE


# --- looking at the results ------------------------------------------------------------------------------------------


def loop_of(path: str) -> float | None:
    """Where the round of a piece begins, in seconds, as its .import file says."""
    if not os.path.exists(path + ".import"):
        return None
    with open(path + ".import", encoding="utf-8") as file:
        text = file.read()
    match = re.search(r"^loop_offset=([\d.]+)$", text, re.M)
    return float(match[1]) if match and re.search(r"^loop=true$", text, re.M) else None


def roughness(values: array | list[float]) -> list[float]:
    """How sharply the curve bends at each place. A click is one place that bends much more than all others."""
    return [abs(a - 2 * b + c) for a, b, c in zip(values, values[1:], values[2:])]


def check_file(job: tuple[str, str, dict]) -> tuple[str, list[str]]:
    """Measures one finished file: a line of numbers and everything that is wrong with it."""
    part, title, entry = job
    path = path_of(part, title)
    if not os.path.exists(path):
        return f"{part:8s} {title}", ["the file is missing"]
    channels, rate = read(path)
    both = channels[0] if len(channels) == 1 else [(a + b) / 2 for a, b in zip(*channels)]
    seconds = len(both) / rate
    peak = max(max(max(values), -min(values)) for values in channels)
    loud = loudness(channels, rate, part == "music")
    centre, low, high = tone(both, rate)
    wrong: list[str] = []
    if peak >= 0.999:
        wrong.append("it clips")
    wanted = LOUDNESS[part] + entry.get("louder", 0)
    if loud > wanted + 1.5 or loud < wanted - 1.5 and peak < PEAK * 0.8:
        wrong.append(f"it should have {wanted:.0f} LUFS")
    tenth = rate // 10
    quiet = [max(map(abs, both[at : at + tenth]), default=0.0) < 0.002 for at in range(0, len(both) - tenth, tenth)]
    if part == "music" and any(all(quiet[i : i + 15]) for i in range(len(quiet) - 14)):
        wrong.append("it is silent for more than 1.5 seconds")
    if quiet and quiet[0] and part != "music":
        wrong.append("it begins with silence")
    line = f"{part:8s} {title:20s} {seconds:7.2f} s  {loud:6.1f} LUFS  peak {20 * math.log10(peak + 1e-9):5.1f} dB  centre {centre:5.0f} Hz  below 250: {100 * low:3.0f} %  above 4000: {100 * high:4.1f} %"
    start = loop_of(path)
    if part == "music":
        if start is None:
            wrong.append("it does not loop")
        else:
            seam = 0.0
            for values in channels:
                at = int(start * rate)
                around = list(values[-rate // 4 :]) + list(values[at : at + rate // 4])
                bends = roughness(around)
                middle = len(bends) // 2
                usual = sorted(bends)[int(len(bends) * 0.998)] + 1e-5
                seam = max(seam, max(bends[middle - 32 : middle + 32]) / usual)
            line += f"  loop from {start:6.2f} s, bend at the seam {seam:4.2f}"
            if seam > 1.6:
                wrong.append("it clicks at the seam")
    return line, wrong


def list_songs(root: str, pattern: str) -> None:
    source = _source(root)
    for name in source.song_names:
        if pattern not in name:
            continue
        song = source.song(name)
        loops = any(command == "loop end" for track in song.tracks for _, command, _, _ in track)
        take = gba_sound.perform(source, song, seconds=0.0 if loops else 30.0, loops=1 if loops else 0)
        if not take.notes:
            continue
        length = min(take.frames, int(12 * FRAMES_PER_SECOND))
        seconds = take.frames / FRAMES_PER_SECOND
        start = take.loop[0] / FRAMES_PER_SECOND if take.loop else 0.0
        take.frames = length
        left, right = gba_sound.synthesize(take)
        both = array("f", [(a + b) / 2 for a, b in zip(left, right)])
        centre, low, high = tone(both, RATE)
        loop = f"round from {start:5.1f} s" if take.loop else "no loop"
        kinds = {kind: sum(note.kind == kind for note in take.notes) for kind in ("sample", "square", "wave", "noise")}
        print(f"{name:30s} {seconds:6.2f} s  {loop:18s} centre {centre:5.0f} Hz  below 250: {100 * low:3.0f} %  above 4000: {100 * high:4.1f} %  {kinds}", flush=True)


# --- the command -----------------------------------------------------------------------------------------------------


def read_titles() -> dict[str, dict[str, dict]]:
    with open(TITLES, encoding="utf-8") as file:
        return json.load(file)


def add_title(titles: dict[str, dict[str, dict]], part: str, title: str, song: str, use: str) -> None:
    titles[part][title] = {"song": song, "for": use}
    write_titles(titles)


def write_titles(titles: dict[str, dict[str, dict]]) -> None:
    lines = []
    for part, entries in titles.items():
        rows = [f"\t\t{json.dumps(title)}: {json.dumps(entry, ensure_ascii=False)}" for title, entry in entries.items()]
        lines.append(f"\t{json.dumps(part)}: {{\n" + ",\n".join(rows) + "\n\t}")
    with open(TITLES, "w", encoding="utf-8", newline="\n") as file:
        file.write("{\n" + ",\n".join(lines) + "\n}\n")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("titles", nargs="*", metavar="title")
    parser.add_argument("--only", choices=PARTS)
    parser.add_argument("--cries", nargs="+", type=int, default=[], metavar="number")
    parser.add_argument("--add", metavar="title=song")
    parser.add_argument("--to", choices=PARTS[:3], default="music")
    parser.add_argument("--for", dest="use", default="")
    parser.add_argument("--songs", metavar="part of the name")
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--source", default=SOURCE)
    options = parser.parse_args()
    root = options.source.replace("\\", "/").rstrip("/")
    if options.check:
        sys.exit(check(options.titles, options.only))
    if not os.path.isdir(root + "/sound/songs/midi"):
        sys.exit(f"No sources found in {root}")
    if options.songs is not None:
        list_songs(root, options.songs)
        return
    titles = read_titles()
    if options.add:
        title, _, song = options.add.partition("=")
        if song not in _source(root).song_names:
            sys.exit(f"The sources have no song {song!r}, see --songs")
        add_title(titles, options.to, title, song, options.use)
        options.titles = [title]
        options.only = options.to
    unknown = [title for title in options.titles if not any(title in titles[part] for part in PARTS[:3])]
    if unknown:
        sys.exit(f"Not in {TITLES}: {', '.join(unknown)}")
    jobs = []
    for part in PARTS[:3]:
        if options.only in (None, part) and not options.cries:
            jobs += [(root, part, title, entry) for title, entry in titles[part].items() if title in (options.titles or [title])]
    jobs.sort(key=lambda job: job[1] != "music")
    calls = []
    if options.cries or options.only == "cries" or not options.titles and not options.only:
        calls = [(root, number, name) for number, name in cries(root) if number in (options.cries or [number])]
    for _, number, name in calls:
        if not name:
            print(f"There is no cry for number {number}")
    calls = [call for call in calls if call[2]]
    if calls and os.path.exists(PACK):
        unpack_cries()
    with ProcessPoolExecutor(PROCESSES) as pool:
        for line in pool.map(render_title, jobs):
            print(line, flush=True)
        results = list(pool.map(render_cry, calls, chunksize=8))
    if results:
        total = pack_cries()
        print(f"{len(results)} cries, {total / 1e6:.2f} MB, {sum(seconds for *_, seconds in results):.0f} s")


def check(wanted: list[str], only: str | None) -> int:
    titles = read_titles()
    titles["cries"] = {f"{number:04d}": {} for number in range(1, 1026)}
    jobs = [(part, title, entry) for part in PARTS if only in (None, part) for title, entry in titles[part].items() if title in (wanted or [title])]
    bad = 0
    unpack_cries()
    with ProcessPoolExecutor(PROCESSES) as pool:
        for job, (line, wrong) in zip(jobs, pool.map(check_file, jobs, chunksize=4)):
            if job[0] != "cries" or wrong or wanted:
                print(line, *(f"  !! {what}" for what in wrong), sep="", flush=True)
            bad += bool(wrong)
    print(f"{len(jobs)} files measured, {bad} with something wrong")
    return 1 if bad else 0


if __name__ == "__main__":
    main()
