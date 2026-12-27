#!/usr/bin/env python3
"""Tests of the sound engine in gba_sound.py and of the measuring in render_sound.py. Nobody has to listen to them.

    python tools/test_gba_sound.py          needs the sources, see places.py, and only reads them
"""
from __future__ import annotations

import math
import sys
import unittest
from array import array

sys.dont_write_bytecode = True
import render_sound
from gba_sound import RATE, Song, SoundSource, Take, Tone, perform, synthesize

SOURCE = SoundSource(render_sound.SOURCE)
SAMPLED_OPEN = (255, 0, 255, 0)  # envelopes of a note that stands as long as its key is held
CHIP_OPEN = (0, 0, 15, 0)
SECOND = 60  # ticks at the tempo without any tempo command, which are frames


def play(tone: Tone, key: int, *commands: tuple[str, int], ticks: int = 96) -> Take:
    """One note with these commands before it."""
    song = Song("test")
    song.tones = [tone] * 128
    before = [(0, command, value, 0) for command, value in (("voice", 0), ("volume", 100), *commands)]
    song.tracks = [before + [(0, "note", key, 127 | ticks << 8), (ticks, "end", 0, 0)]]
    return perform(SOURCE, song, seconds=10.0)


def sampled(label: str, envelope: tuple[int, ...] = SAMPLED_OPEN) -> Tone:
    return Tone(0, 60, 0, 0, SOURCE.sample(f"DirectSoundWaveData_sc88pro_{label}"), envelope)


def hertz(key: float) -> float:
    return 440 * 2 ** ((key - 69) / 12)


def cents(a: float, b: float) -> float:
    return 1200 * math.log2(a / b)


def likeness(values: array, lag: int) -> float:
    """1.0 if the sound repeats itself after so many values."""
    one, two = values[: 4 * RATE // 100], values[lag : lag + 4 * RATE // 100]
    return sum(a * b for a, b in zip(one, two)) / math.sqrt(sum(a * a for a in one) * sum(b * b for b in two))


class Pitch(unittest.TestCase):
    def check(self, take: Take, expected: float, tolerance: float) -> None:
        """In cents. The second half makes sure that it is not an octave too high or too low."""
        values = synthesize(take)[0][RATE // 3 : RATE * 4 // 3]
        self.assertLess(abs(cents(render_sound.frequency(values, RATE, expected), expected)), tolerance)
        period = RATE / expected
        self.assertGreater(likeness(values, round(period)), 0.85, "one period repeats itself")
        self.assertLess(likeness(values, round(period / 2)), 0.8, "half a period does not")

    def test_samples(self) -> None:
        for label in ("flute", "trumpet_60", "piano1_60"):
            for key in (57, 60, 69):
                with self.subTest(label=label, key=key):
                    self.check(play(sampled(label), key), hertz(key), 8)

    def test_squares(self) -> None:
        for duty in (0, 1, 2, 3):
            for key in (45, 57, 69, 81):
                with self.subTest(duty=duty, key=key):
                    take = play(Tone(2, 60, 0, 0, duty, CHIP_OPEN), key)
                    self.check(take, take.notes[0].pitch[5], 0.2)
                    self.assertLess(abs(cents(take.notes[0].pitch[5], hertz(key))), 15, "as near as the chip can get")

    def test_waves(self) -> None:
        """The chip plays 32 steps where a square has 8 at the same setting, which would be an octave lower. Most waves make
        up for it with two periods in their 32 steps, but not all of them."""
        for number, periods in ((1, 2), (6, 2), (8, 1), (15, 1)):
            wave = SOURCE.wave(f"ProgrammableWaveData_{number}")
            for key in (57, 69, 81):
                with self.subTest(wave=number, key=key):
                    take = play(Tone(3, 60, 0, 0, wave, CHIP_OPEN), key)
                    expected = take.notes[0].pitch[5] * periods
                    self.check(take, expected, 0.2)
                    self.assertLess(abs(cents(expected, hertz(key) * periods / 2)), 15, "as near as the chip can get")

    def test_bend_goes_as_far_as_its_range(self) -> None:
        for bend, reach, semitones in ((32, 2, 1), (63, 2, 63 / 32), (-64, 12, -12)):
            with self.subTest(bend=bend, range=reach):
                take = play(sampled("flute"), 69, ("bend range", reach), ("bend", bend))
                self.check(take, hertz(69 + semitones), 8)

    def test_vibrato(self) -> None:
        take = play(sampled("flute"), 69, ("mod", 16), ("lfo speed", 32), ticks=2 * SECOND - 24)
        pitches = take.notes[0].pitch
        self.assertAlmostEqual(cents(max(pitches), min(pitches)), 200, delta=2)  # one semitone to each side
        waves = sum(a < pitches[0] <= b for a, b in zip(pitches, pitches[1:]))
        self.assertAlmostEqual(waves, len(pitches) * 32 / 256, delta=1)


class Time(unittest.TestCase):
    def test_tempo(self) -> None:
        for tempo, frames in ((75, 96), (150, 48), (60, 120)):  # half of the beats per minute, as in the songs
            with self.subTest(tempo=tempo):
                pitches = play(sampled("flute"), 69, ("tempo", tempo)).notes[0].pitch
                self.assertAlmostEqual(len(pitches), frames, delta=1)

    def test_envelope_of_a_sample(self) -> None:
        note = play(sampled("flute", (64, 0, 255, 128)), 69, ticks=48).notes[0]
        top = max(note.left)
        for frame, share in ((0, 0.25), (1, 0.5), (2, 0.75), (3, 1.0), (47, 1.0), (48, 0.5), (49, 0.25), (50, 0.125)):
            with self.subTest(frame=frame):
                self.assertAlmostEqual(note.left[frame] / top, share, delta=0.015)  # the engine rounds down to 1/256

    def test_all_rounds_are_the_same(self) -> None:
        """Otherwise a piece could not be one file that goes round."""
        for title, entry in render_sound.read_titles()["music"].items():
            with self.subTest(title=title):
                take = perform(SOURCE, SOURCE.song(entry["song"]), loops=2)
                first, again = take.loop
                rounds = [[], []]
                for note in take.notes:
                    if first <= note.first < 2 * again - first:
                        second = note.first >= again
                        rounds[second].append((note.first - (again if second else first), note.track, note.key, note.kind))
                self.assertGreater(len(rounds[0]), 50)
                self.assertEqual(sorted(rounds[0]), sorted(rounds[1]))


class Loudness(unittest.TestCase):
    def test_sides(self) -> None:
        for pan, louder, silent in ((-64, 0, 1), (63, 1, 0)):
            with self.subTest(pan=pan):
                sides = synthesize(play(sampled("flute"), 69, ("pan", pan)))
                levels = [max(map(abs, side)) for side in sides]
                self.assertGreater(levels[louder], 5)
                self.assertLess(levels[silent], levels[louder] / 50)

    def test_measure(self) -> None:
        """A sine at 997 Hz as loud as possible on both sides has 0.0 LUFS, that is how the unit is made."""
        sine = array("f", [math.sin(2 * math.pi * 997 * i / RATE) for i in range(RATE)])
        self.assertAlmostEqual(render_sound.loudness([sine, sine], RATE, True), 0.0, delta=0.05)
        self.assertAlmostEqual(render_sound.loudness([sine], RATE, False), 0.0, delta=0.05)
        self.assertAlmostEqual(render_sound.frequency(sine, RATE, 1000.0), 997.0, delta=0.01)


class Cries(unittest.TestCase):
    def test_everybody_has_one(self) -> None:
        found = dict(render_sound.cries(render_sound.SOURCE))
        self.assertEqual(list(found), list(range(1, 1026)))
        self.assertEqual([number for number, name in found.items() if not name], [])
        self.assertEqual((found[25], found[492], found[1025]), ("pikachu", "shaymin_land", "pecharunt"))


if __name__ == "__main__":
    unittest.main()
