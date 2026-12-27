"""Plays the songs and sound effects of a pokefirered source tree the way the game does, at 32 kHz.

Knows the sound engine of the GBA games (m4a, "Sappy") and nothing of the game it renders for: render_sound.py decides
what is rendered and what becomes of it. Python standard library only.

    source = SoundSource("path/to/the/sources")
    take = perform(source, source.song("mus_route1"), loops=1)  # every note with its pitch and loudness per frame
    left, right = synthesize(take)                              # turns the notes into sound

Taken over exactly from mid2agb, src/m4a.c and src/m4a_1.s: which events the MIDI files become, ticks and tempo, voice
groups, key splits and drum sets, volume, pan, pitch bend, vibrato and tremolo, the envelopes in steps of one frame,
the choice of the channel for a new note, the coarse pitches of the square and wave channels, sweep, noise and reverb.

Better than on the device, on purpose: no mixing in 8 bits at 13 kHz, no steps in the volume, no clicks at cut-off notes
and square waves without the harmonics that a loudspeaker of today turns into a hiss.
"""
from __future__ import annotations

import functools
import math
import os
import re
import struct
import sys
from array import array

RATE = 32000
FRAME = 536  # samples per frame of the engine: 59.70 frames a second instead of 59.73, nobody hears that
FRAMES_PER_SECOND = RATE / FRAME
ENGINE_RATE = 13379  # Hz, at which the engine mixes; drums without resampling play at this rate
MASTER_VOLUME = 12
REVERB = 50 / 512  # share of the sound of six and of seven frames ago, both sides together
PCM_CHANNELS = 5  # as many sampled notes at once as the game allows

OFF_FADE = 128  # samples until a note that is cut off is silent
ON_FADE = 48  # samples until a square, wave or noise note has its loudness
TOP = 14000.0  # Hz, highest harmonic of the square and wave channels

ATTACK, DECAY, SUSTAIN, RELEASE = 3, 2, 1, 0


# --- the files -------------------------------------------------------------------------------------------------------


class Sample:
    """A recorded instrument, drum or cry: values from -128 to 127, its rate for key 60 and where it loops."""

    def __init__(self, path: str) -> None:
        with open(path, "rb") as file:
            raw = file.read()
        chunks: dict[bytes, bytes] = {}
        at = 12
        while at + 8 <= len(raw):
            size = struct.unpack_from("<I", raw, at + 4)[0]
            chunks.setdefault(raw[at : at + 4], raw[at + 8 : at + 8 + size])
            at += 8 + size + (size & 1)
        channels, rate, _, _, bits = struct.unpack_from("<HIIHH", chunks[b"fmt "], 2)
        if channels != 1 or bits != 8:
            raise ValueError(f"{path}: only 8 bit mono is known to the engine")
        self.name = os.path.splitext(os.path.basename(path))[0]
        self.values = [value - 128.0 for value in chunks[b"data"]]
        self.rate = float(rate)  # Hz at key 60
        if b"agbp" in chunks:
            self.rate = struct.unpack("<I", chunks[b"agbp"][:4])[0] / 1024
        self.size = len(self.values)
        if b"agbl" in chunks:
            self.size = min(self.size, struct.unpack("<I", chunks[b"agbl"][:4])[0])
        self.loop = -1  # first sample of the loop, which always ends with the sound
        if b"smpl" in chunks and len(chunks[b"smpl"]) >= 52 and struct.unpack_from("<I", chunks[b"smpl"], 28)[0]:
            self.loop = struct.unpack_from("<I", chunks[b"smpl"], 44)[0]


class Tone:
    """One entry of a voice group: an instrument."""

    __slots__ = ("type", "key", "length", "pan", "sound", "attack", "decay", "sustain", "release", "table")

    def __init__(self, kind: int, key: int, length: int, pan: int, sound: object, envelope: tuple[int, ...]) -> None:
        self.type, self.key, self.length, self.pan, self.sound = kind, key, length, pan, sound
        self.attack, self.decay, self.sustain, self.release = envelope
        self.table = ""

    @property
    def chip(self) -> int:
        """1 and 2 square, 3 wave, 4 noise, 0 a sample."""
        return self.type & 7


class Song:
    """The tracks of a MIDI file as the engine gets them: lists of (tick, command, value, value)."""

    def __init__(self, name: str) -> None:
        self.name = name
        self.tones: list[Tone] = []
        self.priority = 0
        self.reverb = False
        self.tracks: list[list[tuple[int, str, int, int]]] = []


class SoundSource:
    """Finds everything in the folder "sound" of the source tree. Reads files when they are needed."""

    def __init__(self, root: str) -> None:
        self.root = root.replace("\\", "/")
        self.sound = f"{self.root}/sound"

    def _text(self, path: str) -> str:
        with open(f"{self.sound}/{path}", encoding="utf-8") as file:
            return file.read()

    @functools.cached_property
    def settings(self) -> dict[str, dict[str, str]]:
        """Name of the song to its options in midi.cfg."""
        found: dict[str, dict[str, str]] = {}
        for line in self._text("songs/midi/midi.cfg").splitlines():
            if match := re.match(r"(\w+)(?:\.mid)?:\s*(.*)", line):
                options = re.findall(r"-(\w)(\S*)", match[2])
                found[match[1]] = {letter.upper(): value for letter, value in options}
        return found

    @functools.cached_property
    def song_names(self) -> list[str]:
        files = os.listdir(f"{self.sound}/songs/midi")
        return sorted(name[:-4] for name in files if name.endswith(".mid"))

    @functools.cached_property
    def track_limits(self) -> dict[str, int]:
        """Name of the song to the number of tracks its player has: the game leaves out all others."""
        sizes = dict(re.findall(r"\.equiv NUM_TRACKS_(\w+), (\d+)", self._text("music_player_table.inc")))
        players = re.findall(r"song (\w+), MUSIC_PLAYER_(\w+),", self._text("song_table.inc"))
        return {name: int(sizes[player]) for name, player in players}

    @functools.cached_property
    def _sample_paths(self) -> dict[str, str]:
        found = re.findall(r'(\w+)::.*\s*\.incbin "sound/([\w/]+)\.bin"', self._text("direct_sound_data.inc"))
        return {label: f"{self.sound}/{path}.wav" for label, path in found}

    @functools.cached_property
    def _wave_paths(self) -> dict[str, str]:
        found = re.findall(r'(\w+)::\s*\.incbin "sound/([\w/.]+)"', self._text("programmable_wave_data.inc"))
        return {label: f"{self.sound}/{path}" for label, path in found}

    @functools.lru_cache(maxsize=None)
    def sample(self, label: str) -> Sample:
        return Sample(self._sample_paths[label])

    @functools.lru_cache(maxsize=None)
    def wave(self, label: str) -> tuple[int, ...]:
        with open(self._wave_paths[label], "rb") as file:
            return tuple(nibble for byte in file.read(16) for nibble in (byte >> 4, byte & 15))

    @functools.cached_property
    def _splits(self) -> tuple[dict[str, int], list[int]]:
        """Label of a key split table to its place, and all tables in one row as in the ROM."""
        labels: dict[str, int] = {}
        row: list[int] = []
        last = 0
        for line in self._text("keysplit_tables.inc").splitlines():
            words = line.split("@")[0].replace(",", " ").split()
            if words[:1] == ["keysplit"]:
                last = int(words[2]) if len(words) > 2 else 0
                labels[f"keysplit_{words[1]}"] = len(row) - last
            elif words[:1] == ["split"]:
                row += [int(words[1])] * (int(words[2]) - last)
                last = int(words[2])
        return labels, row

    @functools.cached_property
    def _groups(self) -> tuple[dict[str, int], list[Tone]]:
        """Label of a voice group to its place, and all groups in one row: some songs reach into the next group."""
        labels: dict[str, int] = {}
        row: list[Tone] = []
        for path in re.findall(r'^\.include "sound/(voicegroups/[\w/]+\.inc)"', self._text("voice_groups.inc"), re.M):
            for line in self._text(path).splitlines():
                words = line.split("@")[0].replace(",", " ").split()
                if words[:1] == ["voice_group"]:
                    labels[f"voicegroup_{words[1]}"] = len(row) - (int(words[2]) if len(words) > 2 else 0)
                elif words and words[0].startswith("voice_"):
                    row.append(self._tone(words[0], words[1:]))
        return labels, row

    @staticmethod
    def _tone(macro: str, words: list[str]) -> Tone:
        kind = 8 if macro.endswith(("_alt", "_no_resample")) else 0
        if macro == "voice_keysplit_all":
            return Tone(0x80, 0, 0, 0, words[0], (0, 0, 0, 0))
        if macro == "voice_keysplit":
            tone = Tone(0x40, 0, 0, 0, words[0], (0, 0, 0, 0))
            tone.table = words[1]
            return tone
        key, pan = int(words[0]), int(words[1])
        side = 0x80 | pan if pan else 0
        envelope = tuple(int(word, 0) for word in words[-4:])
        if macro.startswith("voice_directsound"):
            return Tone(16 if macro.endswith("_alt") else kind, key, 0, side, words[2], envelope)
        envelope = (envelope[0] & 7, envelope[1] & 7, envelope[2] & 15, envelope[3] & 7)
        if macro.startswith("voice_square_1"):
            return Tone(kind | 1, key, side, int(words[2]), int(words[3]) & 3, envelope)
        if macro.startswith("voice_square_2"):
            return Tone(kind | 2, key, side, 0, int(words[2]) & 3, envelope)
        if macro.startswith("voice_programmable_wave"):
            return Tone(kind | 3, key, side, 0, words[2], envelope)
        if macro.startswith("voice_noise"):
            return Tone(kind | 4, key, side, 0, int(words[2]) & 1, envelope)
        raise ValueError(f"unknown voice {macro}")

    def tone(self, tones: list[Tone], program: int, key: int) -> tuple[Tone, int, int] | None:
        """The instrument that really sounds, its key and its own pan. Follows key splits and drum sets."""
        tone = tones[program]
        if not tone.type & 0xC0:
            return tone, key, 0
        groups, row = self._groups
        index = key
        if tone.type & 0x40:
            splits, table = self._splits
            index = table[splits[tone.table] + key]
        below = row[groups[str(tone.sound)] + index]
        if below.type & 0xC0:
            return None
        if tone.type & 0x40:
            return below, key, 0
        return below, below.key, (below.pan - 0xC0) * 2 if below.pan & 0x80 else 0

    def song(self, name: str) -> Song:
        settings = self.settings.get(name, {})
        song = Song(name)
        groups, row = self._groups
        first = groups["voicegroup" + settings.get("G", "_dummy")]
        song.tones = row[first : first + 128]
        song.priority = int(settings.get("P") or 0)
        song.reverb = int(settings.get("R") or 0) > 0
        volume = int(settings.get("V") or 127)
        song.tracks = _read_midi(f"{self.sound}/songs/midi/{name}.mid", volume)
        del song.tracks[self.track_limits.get(name, 16) :]
        return song


def _read_midi(path: str, master: int) -> list[list[tuple[int, str, int, int]]]:
    """What mid2agb makes of a MIDI file: one track per MIDI track and channel, sorted as the engine will play it."""
    with open(path, "rb") as file:
        raw = file.read()
    count, division = struct.unpack_from(">HH", raw, 10)
    marks: list[tuple[int, int, str, int, int]] = []  # loop marks for all tracks
    tempos: list[tuple[int, int, str, int, int]] = []  # for the first one only
    tracks: list[list[tuple[int, str, int, int]]] = []
    at = 14
    end_of_first = 0
    for index in range(count):
        size = struct.unpack_from(">I", raw, at + 4)[0]
        events, metas, end = _read_track(raw[at + 8 : at + 8 + size])
        at += 8 + size
        if index == 0:
            end_of_first = end
            for tick, kind, data in metas:
                tick = 24 * tick // division
                if kind == 0x51:
                    beats = round(60_000_000 / int.from_bytes(data, "big"))
                    tempos.append((tick, 0x19, "tempo", beats // 2, 0))
                elif 1 <= kind <= 7 and data == b"[":
                    marks.append((tick, 0x14, "loop start", 0, 0))
                elif 1 <= kind <= 7 and data == b"]":
                    marks.append((tick, 0x12, "loop end", 0, 0))
        for channel in range(16):
            own = _track_of(events[channel], division, master)
            if not own:
                continue
            own += marks if tracks else marks + tempos
            own.sort(key=lambda event: event[:2])
            last = max(24 * max(end, end_of_first) // division, own[-1][0])
            tracks.append([(tick, kind, a, b) for tick, _, kind, a, b in own] + [(last, "end", 0, 0)])
    return tracks


def _read_track(raw: bytes) -> tuple[list[list[tuple[int, int, int, int]]], list[tuple[int, int, bytes]], int]:
    """Per channel (tick, status, value, value), the meta events and the last tick of one track."""
    channels: list[list[tuple[int, int, int, int]]] = [[] for _ in range(16)]
    metas: list[tuple[int, int, bytes]] = []
    at = tick = status = 0

    def number() -> int:
        nonlocal at
        value = 0
        while True:
            byte = raw[at]
            at += 1
            value = value << 7 | byte & 127
            if byte < 128:
                return value

    while at < len(raw):
        tick += number()
        if raw[at] >= 128:
            status = raw[at]
            at += 1
        if status >= 0xF0:
            kind = -1
            if status == 0xFF:
                kind = raw[at]
                at += 1
            size = number()
            metas.append((tick, kind, raw[at : at + size]))
            at += size
            if kind == 0x2F:
                break
            continue
        size = 1 if status >> 4 in (0xC, 0xD) else 2
        channels[status & 15].append((tick, status >> 4, raw[at], raw[at + 1] if size == 2 else 0))
        at += size
    return channels, metas, tick


def _track_of(events: list[tuple[int, int, int, int]], division: int, master: int) -> list[tuple[int, int, str, int, int]]:
    """The commands of one channel as (tick, order, command, value, value). Empty when it has no notes."""
    out: list[tuple[int, int, str, int, int]] = []
    extended = 0
    notes = False
    for index, (time, kind, a, b) in enumerate(events):
        tick = 24 * time // division
        if kind == 9 and b:
            stop = -1
            for later, other, note, velocity in events[index + 1 :]:
                if note == a and (other == 8 or (other == 9 and velocity == 0)):
                    stop = later
                    break
            if stop <= time:
                continue
            notes = True
            ticks = max(1, 24 * (stop - time) // division)
            velocity = min(127, (b + 3) // 4 * 4)
            out.append((tick, 0x40 + a, "note" if ticks <= 96 else "tie", a, velocity | ticks << 8))
            if ticks > 96:
                out.append((tick + ticks, 1, "end tie", a, 0))
        elif kind == 12:
            out.append((tick, 0x21, "voice", a, 0))
        elif kind == 14:
            out.append((tick, 0x23, "bend", b - 64, 0))
        elif kind == 11:
            if a == 30:
                extended = b
            elif a in (29, 31) and extended in (8, 9):
                out.append((tick, 0x22, "echo volume" if extended == 8 else "echo length", b, 0))
            elif a == 7:
                out.append((tick, 0x22, "volume", b * master // 127, 0))
            elif a in _CONTROLLERS:
                name, center = _CONTROLLERS[a]
                out.append((tick, 0x22, name, b - center, 0))
    if not notes:
        return []
    out.sort(key=lambda event: event[:2])
    first_note = next(index for index, event in enumerate(out) if event[1] >= 0x40)
    if not any(event[2] == "volume" for event in out[:first_note]):
        out.insert(0, (0, 0, "volume", master, 0))
    return out


_CONTROLLERS = {
    1: ("mod", 0),
    10: ("pan", 64),
    20: ("bend range", 0),
    21: ("lfo speed", 0),
    22: ("mod type", 0),
    24: ("tune", 64),
    26: ("lfo delay", 0),
    33: ("priority", 0),
    39: ("priority", 0),
}


# --- the engine ------------------------------------------------------------------------------------------------------


class Note:
    """One sounding note: what sounds, from which frame on, and its pitch in Hz and loudness on both sides per frame.

    The loudness belongs to one step of the sample or, for the chip's own channels, to half of the wave's height, both
    in the steps of the engine's 8 bit output."""

    __slots__ = ("kind", "sound", "first", "pitch", "left", "right", "track", "key", "cut", "reverse", "sweep")

    def __init__(self, kind: str, sound: object, first: int, track: int, key: int) -> None:
        self.kind, self.sound, self.first, self.track, self.key = kind, sound, first, track, key
        self.pitch: list[float] = []
        self.left: list[float] = []
        self.right: list[float] = []
        self.cut = False  # by another note, while it still sounded
        self.reverse = False
        self.sweep: dict[int, list[tuple[float, float]]] = {}  # frame: [(part of the frame, Hz)]


class Take:
    """All notes of one performance."""

    def __init__(self) -> None:
        self.notes: list[Note] = []
        self.frames = 0
        self.reverb = False
        self.loop: tuple[int, int] | None = None  # frames at which the loop starts and starts again


_KNOBS = (
    "voice volume pan bend bend_range tune mod mod_type lfo_speed lfo_delay priority echo_volume echo_length".split()
)


class _Track:
    def __init__(self, index: int, events: list[tuple[int, str, int, int]]) -> None:
        self.index = index
        self.events = events
        self.next = 0
        self.tick = 0
        self.playing = True
        self.loop_at = next((i for i, event in enumerate(events) if event[1] == "loop start"), -1)
        self.voice = 0
        self.volume = self.pan = self.bend = self.tune = self.priority = 0
        self.bend_range = 2
        self.lfo_speed = 22
        self.lfo_delay = self.lfo_wait = self.lfo_at = 0
        self.mod = self.mod_type = self.mod_now = 0
        self.echo_volume = self.echo_length = 0
        self.volume_changed = self.pitch_changed = False
        self.right = self.left = 0  # volume of the two sides, 0 to 255
        self.key_shift = self.fine = 0
        self.channels: list[_Channel] = []  # latest first
        self.round: dict[str, int] = {}

    def update(self) -> None:
        """TrkVolPitSet: from volume, pan, bend and vibrato to what the channels need."""
        if self.volume_changed:
            x = self.volume * 64 >> 5
            if self.mod_type == 1:
                x = x * (self.mod_now + 128) >> 7
            y = 2 * self.pan + (self.mod_now if self.mod_type == 2 else 0)
            y = max(-128, min(127, y))
            self.right = (y + 128) * x >> 8
            self.left = (127 - y) * x >> 8
        if self.pitch_changed:
            x = (self.tune + self.bend * self.bend_range) * 4
            if self.mod_type == 0:
                x += 16 * self.mod_now
            self.key_shift, self.fine = x >> 8, x & 255

    def set(self, command: str, value: int) -> None:
        """All commands that only turn a knob."""
        if command == "voice":
            self.voice = value
        elif command == "volume":
            self.volume, self.volume_changed = value, True
        elif command == "pan":
            self.pan, self.volume_changed = value, True
        elif command == "bend":
            self.bend, self.pitch_changed = value, True
        elif command == "bend range":
            self.bend_range, self.pitch_changed = value, True
        elif command == "tune":
            self.tune, self.pitch_changed = value, True
        elif command == "mod":
            self.mod = value
            if not value:
                self.reset_vibrato()
        elif command == "lfo speed":
            self.lfo_speed = value
            if not value:
                self.reset_vibrato()
        elif command == "lfo delay":
            self.lfo_delay = value
        elif command == "mod type":
            if self.mod_type != value:
                self.mod_type = value
                self.volume_changed = self.pitch_changed = True
        elif command == "priority":
            self.priority = value
        elif command == "echo volume":
            self.echo_volume = value
        elif command == "echo length":
            self.echo_length = value

    def settled(self) -> dict[str, int]:
        """The knobs as they are at the end of a round. The next round starts with them, whatever the intro had set."""
        other = _Track(self.index, self.events)
        for _, command, value, _ in self.events:
            if command == "loop end":
                break
            other.set(command, value)
        return {name: getattr(other, name) for name in _KNOBS}

    def start_round(self) -> None:
        """Every round has to be the same, or the piece could not be looped as a file. So the first one starts like all
        others, and the vibrato starts anew."""
        self.__dict__.update(self.round)
        self.lfo_wait = 0
        self.reset_vibrato()
        self.volume_changed = self.pitch_changed = True

    def reset_vibrato(self) -> None:
        self.mod_now = self.lfo_at = 0
        if self.mod_type == 0:
            self.pitch_changed = True
        else:
            self.volume_changed = True


class _Channel:
    """What the engine's sampled channels and the four channels of the chip have in common."""

    def __init__(self) -> None:
        self.on = self.starting = self.stopping = self.echoing = False
        self.phase = RELEASE
        self.level = 0  # of the envelope
        self.track: _Track | None = None
        self.tone: Tone | None = None
        self.note: Note | None = None
        self.key = self.midi_key = self.velocity = self.own_pan = self.priority = self.gate = 0
        self.right = self.left = 0
        self.echo_volume = self.echo_length = 0
        self.frequency = 0.0

    def set_volume(self) -> None:
        self.right = min(255, (128 + self.own_pan) * self.velocity * self.track.right >> 14)
        self.left = min(255, (127 - self.own_pan) * self.velocity * self.track.left >> 14)

    def off(self) -> None:
        self.on = self.starting = self.stopping = self.echoing = False
        self.note = None


class _Sampled(_Channel):
    def __init__(self) -> None:
        super().__init__()
        self.left_over = 0.0  # samples until the sound is over, if it has no loop

    def set_pitch(self) -> None:
        key = max(0, self.key + self.track.key_shift)
        fine = self.track.fine / 256
        if key > 178:
            key, fine = 178, 255 / 256
        # The engine goes in a straight line from one semitone to the next.
        self.frequency = 2 ** ((key - 60) / 12) * (1 + fine * (2 ** (1 / 12) - 1))

    def frame(self, take: Take, now: int) -> None:
        """One frame of the envelope, then the note is written down."""
        if self.starting:
            if self.stopping:
                self.off()
                return
            self.starting = False
            self.phase = ATTACK
            self.level = 0
            sample = self.tone.sound
            self.note = Note("sample", sample, now, self.track.index, self.midi_key)
            self.note.reverse = bool(self.tone.type & 16)
            take.notes.append(self.note)
            self.left_over = float(sample.size)
            self._attack()
        elif self.echoing:
            self.echo_length -= 1
            if self.echo_length <= 0:
                self.off()
                return
        elif self.stopping:
            self.level = self.level * self.tone.release >> 8
            if self.level <= self.echo_volume and not self._echo():
                return
        elif self.phase == DECAY:
            self.level = self.level * self.tone.decay >> 8
            if self.level <= self.tone.sustain:
                self.level = self.tone.sustain
                self.phase = SUSTAIN
                if self.level == 0 and not self._echo():
                    return
        elif self.phase == ATTACK:
            self._attack()
        level = self.level * (MASTER_VOLUME + 1) >> 4
        sample = self.tone.sound
        rate = ENGINE_RATE if self.tone.type & 8 else sample.rate * self.frequency
        self.note.pitch.append(rate)
        self.note.right.append((self.right * level >> 8) / 256)
        self.note.left.append((self.left * level >> 8) / 256)
        if sample.loop < 0 or self.note.reverse:
            self.left_over -= rate / FRAMES_PER_SECOND
            if self.left_over <= 0:
                self.off()

    def _attack(self) -> None:
        self.level += self.tone.attack
        if self.level >= 255:
            self.level = 255
            self.phase = DECAY

    def _echo(self) -> bool:
        self.level = self.echo_volume
        self.echoing = self.level > 0
        if not self.echoing:
            self.off()
        return self.echoing


class _Chip(_Channel):
    """One of the four channels that the GBA makes itself: two squares, a wave of 32 steps and noise."""

    def __init__(self, number: int) -> None:
        super().__init__()
        self.number = number
        self.counter = 0  # frames until the next step of the envelope
        self.goal = self.sustain_goal = 0  # volume from 0 to 15
        self.volume_flag = self.pitch_flag = False
        self.heard = 0  # volume the chip was told last
        self.sides = (1.0, 1.0)
        self.register = 0
        self.sweep_wait = 0.0
        self.sweep_register = 0  # over 2047 the chip switches the channel off

    def set_pitch(self) -> None:
        key = max(0, self.key + self.track.key_shift)
        fine = self.track.fine
        if self.number == 4:
            index = max(0, min(59, key - 21))
            self.register = _NOISE_PITCHES[index]
        else:
            key -= 36
            if key < 0:
                key = fine = 0
            elif key > 130:
                key, fine = 130, 255
            low = _CHIP_PITCHES[key % 12] >> key // 12
            high = _CHIP_PITCHES[(key + 1) % 12] >> (key + 1) // 12
            self.register = low + (fine * (high - low) >> 8) + 2048
        self.pitch_flag = True

    def _set_goal(self) -> None:
        """CgbModVol: the chip knows only 16 steps, and left, right or both."""
        self.goal = (self.left + self.right) // 16
        self.sides = (1.0, 1.0)
        if self.right >= self.left and self.right // 2 >= self.left:
            self.sides = (0.0, 1.0)
            self.goal = min(15, self.goal)
        elif self.left > self.right and self.left // 2 >= self.right:
            self.sides = (1.0, 0.0)
            self.goal = min(15, self.goal)
        self.sustain_goal = self.goal * self.tone.sustain + 15 >> 4

    def frame(self, take: Take, now: int, extra_step: bool) -> None:
        """CgbSound: every 15th frame the envelope goes two steps, because the chip counts in 1/64 seconds."""
        tone = self.tone
        if self.starting:
            if self.stopping:
                self.off()
                return
            self.starting = False
            self.phase = ATTACK
            self.volume_flag = self.pitch_flag = True
            self._set_goal()
            self.note = Note(("", "square", "square", "wave", "noise")[self.number], tone.sound, now, self.track.index, self.midi_key)
            take.notes.append(self.note)
            self.sweep_wait = 0.0
            self.counter = tone.attack
            if tone.attack:
                self.level = 0
                go = "count"
            else:
                go = "decay"
        elif self.echoing:
            self.echo_length -= 1
            if self.echo_length <= 0:
                self.off()
                return
            go = "done"
        elif self.stopping and self.phase != RELEASE:
            self.phase = RELEASE
            self.counter = tone.release
            if tone.release:
                self.volume_flag = True
                go = "count"
            else:
                go = "echo"
        else:
            go = "step"
        while go != "done":
            if go == "step":
                go = "count"
                if self.counter == 0:
                    if self.number == 3:
                        self.volume_flag = True
                    self._set_goal()
                    if self.phase == RELEASE:
                        self.level -= 1
                        self.counter = tone.release
                        if self.level <= 0:
                            go = "echo"
                    elif self.phase == SUSTAIN:
                        self.level = self.sustain_goal
                        self.counter = 7
                    elif self.phase == DECAY:
                        self.level -= 1
                        self.counter = tone.decay
                        if self.level <= self.sustain_goal:
                            go = "sustain"
                    else:
                        self.level += 1
                        self.counter = tone.attack
                        if self.level >= self.goal:
                            go = "decay"
            elif go == "count":
                self.counter = self.counter - 1 & 255
                go = "step" if extra_step else "done"
                extra_step = False
            elif go == "decay":
                self.phase = DECAY
                self.counter = tone.decay
                if tone.decay:
                    self.volume_flag = True
                    self.level = self.goal
                    go = "count"
                else:
                    go = "sustain"
            elif go == "sustain":
                if tone.sustain == 0:
                    self.phase = RELEASE
                    go = "echo"
                else:
                    self.phase = SUSTAIN
                    self.volume_flag = True
                    self.level = self.sustain_goal
                    self.counter = 7
                    go = "count"
            elif go == "echo":
                self.level = self.goal * self.echo_volume + 255 >> 8
                if self.level <= 0:
                    self.off()
                    return
                self.echoing = True
                self.volume_flag = True
                go = "done"
        self._write_down(now)

    def _write_down(self, now: int) -> None:
        if self.pitch_flag and self.tone.type & 8 and self.number < 4:
            self.register = self.register + 1 & 0x7FE
        if self.pitch_flag:
            self.sweep_register = self.register
        # In sustain the chip keeps the last volume it was told, otherwise its own envelope goes along with the engine's.
        if self.volume_flag or self.phase != SUSTAIN and not self.echoing:
            self.heard = self.level
        self.volume_flag = self.pitch_flag = False
        volume = float(self.heard)
        if self.number == 3:
            volume = 15.0 * _WAVE_VOLUMES[self.heard & 15]
        if self.number == 1 and not self.tone.pan & 0x80 and self.tone.pan & 0x70:
            self._sweep(now)
        else:
            self.note.pitch.append(self._hertz(self.register))
        self.note.left.append(2 * volume * self.sides[0])
        self.note.right.append(2 * volume * self.sides[1])

    def _hertz(self, register: int) -> float:
        if self.number == 4:
            divisor = register & 7
            return 524288 / (divisor or 0.5) / 2 ** ((register >> 4) + 1)
        if register > 2047:
            return 0.0
        return (65536 if self.number == 3 else 131072) / (2048 - register)

    def _sweep(self, now: int) -> None:
        """The first square can glide by itself, in steps of 1/128 seconds."""
        sweep = self.tone.pan
        every = (sweep >> 4 & 7) * FRAMES_PER_SECOND / 128  # frames
        steps: list[tuple[float, float]] = []
        if now == self.note.first:
            self._check_sweep(sweep)
        start = self._hertz(self.sweep_register)
        self.sweep_wait += 1.0
        while self.sweep_wait >= every:
            self.sweep_wait -= every
            if self.sweep_register < 2048 and sweep & 7:
                self.sweep_register = self._swept(sweep)
                self._check_sweep(sweep)
            steps.append((1.0 - self.sweep_wait, self._hertz(self.sweep_register)))
        self.note.sweep[now - self.note.first] = steps
        self.note.pitch.append(start)

    def _swept(self, sweep: int) -> int:
        change = self.sweep_register >> (sweep & 7)
        return self.sweep_register + (-change if sweep & 8 else change)

    def _check_sweep(self, sweep: int) -> None:
        if sweep & 7 and self._swept(sweep) > 2047:
            self.sweep_register = 2048


_CHIP_PITCHES = (-2004, -1891, -1785, -1685, -1591, -1501, -1417, -1337, -1262, -1192, -1125, -1062)
_NOISE_PITCHES = tuple(high << 4 | low for high in range(13, -1, -1) for low in (7, 6, 5, 4)) + (3, 2, 1, 0)
_WAVE_VOLUMES = (0, 0, 0.25, 0.25, 0.25, 0.25, 0.5, 0.5, 0.5, 0.5, 0.75, 0.75, 0.75, 0.75, 1, 1)


class _Player:
    """Runs one song: MPlayMain and what belongs to it."""

    def __init__(self, source: SoundSource, song: Song, channels: int) -> None:
        self.source = source
        self.song = song
        self.tracks = [_Track(index, events) for index, events in enumerate(song.tracks)]
        for track in self.tracks:
            track.round = track.settled()
        self.sampled = [_Sampled() for _ in range(channels)]
        self.chips = [_Chip(number) for number in (1, 2, 3, 4)]
        self.take = Take()
        self.take.reverb = song.reverb
        self.now = 0
        self.tempo = 150
        self.tempo_count = 0
        self.round_tempo = 150  # at the end of a round and so at the start of the next one
        for _, command, value, _ in song.tracks[0] if song.tracks else []:
            if command == "tempo":
                self.round_tempo = value * 2
            elif command == "loop end":
                break
        self.fifteen = 0
        self.loop_state: tuple[int, int] | None = None
        self.loop_frame = -1

    def run(self, seconds: float, loops: int) -> Take:
        """Plays until the song is over, or until it has gone round so many times and then for so many seconds."""
        last = int(seconds * FRAMES_PER_SECOND)
        passes = 0
        while True:
            went_round = self._frame()
            if went_round:
                passes += 1
                if passes == 1:
                    self.take.loop = (self.loop_frame, self.now)
                if passes == loops:
                    last = self.now + int(seconds * FRAMES_PER_SECOND)
            self.now += 1
            silent = not any(channel.on for channel in self.sampled + self.chips)
            if not any(track.playing for track in self.tracks) and silent:
                break
            if (passes >= loops or self.take.loop is None and not loops) and self.now >= last:
                break
        self.take.frames = self.now
        return self.take

    def _frame(self) -> bool:
        went_round = False
        self.tempo_count += self.tempo
        while self.tempo_count >= 150:
            if any([track.playing and self._tick(track) for track in self.tracks]):
                went_round = True
                # The game goes on with whatever is left of the tick, here every round starts at the same point of it.
                self.tempo_count, self.fifteen = self.loop_state
            self.tempo_count -= 150
        for track in self.tracks:
            if not track.volume_changed and not track.pitch_changed:
                continue
            track.update()
            for channel in track.channels:
                if not channel.on:
                    continue
                if track.volume_changed:
                    channel.set_volume()
                    if isinstance(channel, _Chip):
                        channel.volume_flag = True
                if track.pitch_changed:
                    channel.set_pitch()
            track.volume_changed = track.pitch_changed = False
        extra = self.fifteen == 0
        for chip in self.chips:
            if chip.on:
                chip.frame(self.take, self.now, extra)
        self.fifteen = self.fifteen - 1 if self.fifteen else 14
        for channel in self.sampled:
            if channel.on:
                channel.frame(self.take, self.now)
        return went_round

    def _tick(self, track: _Track) -> bool:
        track.channels = [channel for channel in track.channels if channel.on and channel.track is track]
        for channel in track.channels:
            if channel.gate:
                channel.gate -= 1
                if channel.gate == 0:
                    channel.stopping = True
        went_round = False
        while track.playing and track.events[track.next][0] <= track.tick:
            _, command, a, b = track.events[track.next]
            track.next += 1
            if command == "loop end":
                if track.loop_at < 0:
                    continue
                track.next = track.loop_at + 1
                track.tick = track.events[track.loop_at][0]
                track.start_round()
                went_round = True
            else:
                self._command(track, command, a, b)
        track.tick += 1
        if track.playing and track.lfo_speed and track.mod:
            if track.lfo_wait:
                track.lfo_wait -= 1
            else:
                track.lfo_at = track.lfo_at + track.lfo_speed & 255
                at = track.lfo_at
                swing = 128 - at if 0x40 <= at < 0xC0 else at - 256 if at >= 0xC0 else at
                now = track.mod * swing >> 6
                if now != track.mod_now:
                    track.mod_now = now
                    if track.mod_type == 0:
                        track.pitch_changed = True
                    else:
                        track.volume_changed = True
        return went_round

    def _command(self, track: _Track, command: str, a: int, b: int) -> None:
        if command in ("note", "tie"):
            self._start(track, a, b & 255, 0 if command == "tie" else b >> 8)
        elif command == "end tie":
            for channel in track.channels:
                if channel.on and channel.midi_key == a and not channel.stopping and (channel.starting or channel.phase != RELEASE):
                    channel.stopping = True
                    break
        elif command == "tempo":
            self.tempo = a * 2
        elif command == "loop start":
            track.start_round()
            if track.index == 0:
                self.tempo = self.round_tempo
                self.loop_frame = self.now
                self.loop_state = (self.tempo_count, self.fifteen)
        elif command == "end":
            for channel in track.channels:
                if channel.on:
                    channel.stopping = True
            track.playing = False
        else:
            track.set(command, a)

    def _start(self, track: _Track, key: int, velocity: int, gate: int) -> None:
        """ply_note: finds the instrument and a channel for it."""
        found = self.source.tone(self.song.tones, track.voice, key)
        if found is None:
            return
        tone, sounding_key, own_pan = found
        priority = min(255, self.song.priority + track.priority)
        channel = self._chip_for(track, tone, priority) if tone.chip else self._sampled_for(track, priority)
        if channel is None:
            return
        if channel.on and channel.note:
            channel.note.cut = not channel.stopping
        if channel.track:
            channel.track.channels = [other for other in channel.track.channels if other is not channel]
        channel.off()
        track.lfo_wait = track.lfo_delay
        if track.lfo_delay:
            track.reset_vibrato()
        track.update()
        channel.track = track
        track.channels.insert(0, channel)
        channel.gate, channel.midi_key, channel.key = gate, key, sounding_key
        channel.velocity, channel.priority, channel.own_pan = velocity, priority, own_pan
        channel.echo_volume, channel.echo_length = track.echo_volume, track.echo_length
        channel.tone = self._loaded(tone)
        channel.set_volume()
        channel.set_pitch()
        channel.on = channel.starting = True
        # As in the game: a change of volume in the same tick does not reach the notes that already sound.
        track.volume_changed = track.pitch_changed = False

    def _loaded(self, tone: Tone) -> Tone:
        if isinstance(tone.sound, str):
            tone.sound = self.source.wave(tone.sound) if tone.chip else self.source.sample(tone.sound)
        return tone

    def _chip_for(self, track: _Track, tone: Tone, priority: int) -> _Chip | None:
        chip = self.chips[tone.chip - 1]
        if not chip.on or chip.stopping or chip.priority < priority:
            return chip
        if chip.priority == priority and chip.track.index >= track.index:
            return chip
        return None

    def _sampled_for(self, track: _Track, priority: int) -> _Sampled | None:
        best: _Sampled | None = None
        low, latest, releasing = priority, track.index, False
        for channel in self.sampled:
            if not channel.on:
                return channel
            if channel.stopping and not releasing:
                releasing = True
            elif releasing and not channel.stopping:
                continue
            elif channel.priority > low or channel.priority == low and channel.track.index < latest:
                continue
            best, low, latest = channel, channel.priority, channel.track.index
        return best


def perform(source: SoundSource, song: Song, seconds: float = 0.0, loops: int = 0, channels: int = PCM_CHANNELS) -> Take:
    """Plays a song. With loops: goes round so often and then for so many seconds more. Otherwise to its end."""
    if not loops and not seconds:
        seconds = 20.0
    return _Player(source, song, channels).run(seconds, loops)


# --- the sound -------------------------------------------------------------------------------------------------------

UPSAMPLING = 8  # entries of a sample's table per sample
_HALF_WIDTH = 12  # samples that the filter looks to each side


@functools.lru_cache(maxsize=None)
def _filter(cutoff: float) -> list[list[float]]:
    """For each place between two samples the weights of the samples around it: a sinc under a Kaiser window."""
    beta = 7.0
    rows = []
    for phase in range(UPSAMPLING):
        row = []
        for index in range(-_HALF_WIDTH + 1, _HALF_WIDTH + 1):
            x = index - phase / UPSAMPLING
            window = _bessel(beta * math.sqrt(max(0.0, 1 - (x / _HALF_WIDTH) ** 2))) / _bessel(beta)
            sinc = 1.0 if x == 0 else math.sin(math.pi * cutoff * x) / (math.pi * cutoff * x)
            row.append(cutoff * sinc * window)
        total = sum(row)
        rows.append([value / total for value in row])
    return rows


def _bessel(x: float) -> float:
    total = term = 1.0
    for k in range(1, 30):
        term *= (x / 2 / k) ** 2
        total += term
    return total


class _Table:
    """A sample with more values in between, ready for playing at any pitch. The loop is played from its second round on
    so that the filter sees at both of its ends what really sounds there."""

    def __init__(self, sample: Sample, reverse: bool, cutoff: float) -> None:
        values = sample.values[: sample.size]
        if reverse:
            values = values[::-1]
        self.loop = 0  # entries of the table
        looped = sample.loop >= 0 and not reverse
        if looped:
            around = values[sample.loop :]
            rounds = 1 + max(1, -(-1024 // len(around)))
            values = values[: sample.loop] + around * rounds
            tail = (around * (1 + _HALF_WIDTH // len(around)))[: _HALF_WIDTH + 1]
            self.loop = len(around) * (rounds - 1) * UPSAMPLING
        else:
            tail = [0.0] * (_HALF_WIDTH + 1)
        self.end = len(values) * UPSAMPLING
        padded = [values[0]] * (_HALF_WIDTH - 1) + values + tail
        rows = _filter(cutoff)
        width = 2 * _HALF_WIDTH
        out: list[float] = []
        for at in range(len(values) + 1):
            around_it = padded[at : at + width]
            out += [sum([a * b for a, b in zip(row, around_it)]) for row in rows]
        self.values = out
        self.steps = [b - a for a, b in zip(out, out[1:] + out[-1:])]
        self.steps = [step / 65536 for step in self.steps]


@functools.lru_cache(maxsize=256)
def _table(sample: Sample, reverse: bool, octave: int) -> _Table:
    return _Table(sample, reverse, 0.92 * 2 ** (-octave / 2))


@functools.lru_cache(maxsize=512)
def _cycle(kind: str, sound: int | tuple[int, ...], harmonics: int) -> list[float]:
    """One period of a square or wave channel out of its harmonics, 2048 values between about -1 and 1."""
    size = 2048
    if kind == "square":
        duty = (0.125, 0.25, 0.5, 0.75)[sound]
        parts = [(2 / (math.pi * k) * math.sin(math.pi * k * duty), k, 0.0) for k in range(1, harmonics + 1)]
        parts = [(2 * a, k, shift) for a, k, shift in parts]
    else:
        steps = [value / 7.5 - 1 for value in sound]
        parts = []
        for k in range(1, harmonics + 1):
            real = sum(value * math.cos(2 * math.pi * k * i / 32) for i, value in enumerate(steps)) / 32
            imag = -sum(value * math.sin(2 * math.pi * k * i / 32) for i, value in enumerate(steps)) / 32
            hold = math.sin(math.pi * k / 32) / (math.pi * k / 32)
            parts.append((2 * hold * math.hypot(real, imag), k, math.atan2(imag, real) - math.pi * k / 32))
    cosine = [math.cos(2 * math.pi * i / size) for i in range(size)]
    out = [0.0] * size
    for amplitude, k, shift in parts:
        if abs(amplitude) < 1e-6:
            continue
        amplitude *= 1 / math.sqrt(1 + (k / harmonics) ** 8)
        c, s = amplitude * math.cos(shift), amplitude * math.sin(shift)
        out = [
            value + c * cosine[i * k % size] - s * cosine[(i * k - size // 4) % size] for i, value in enumerate(out)
        ]
    return out


@functools.lru_cache(maxsize=2)
def _noise(short: bool) -> list[float]:
    """The chip's noise as values of 1 and -1."""
    register = 0x40 if short else 0x4000
    bits = []
    for _ in range(127 if short else 32767):
        carry = register & 1
        register >>= 1
        if carry:
            register ^= 0x60 if short else 0x6000
        bits.append(1.0 if carry else -1.0)
    return bits


class _Sounding:
    """A note while it is turned into sound: gives the values of one frame after the other."""

    def __init__(self, note: Note) -> None:
        self.note = note
        self.at = 0  # place in the table, in 1/65536
        self.table: _Table | None = None
        self.gone = False
        if note.kind == "sample":
            top = max(note.pitch)
            octave = max(0, math.ceil(2 * math.log2(top / (RATE * 0.98)))) if top > RATE * 0.98 else 0
            self.table = _table(note.sound, note.reverse, octave)

    def frame(self, index: int) -> list[float]:
        note = self.note
        hertz = note.pitch[index]
        if note.kind == "sample":
            return self._sampled(hertz)
        pieces = [(0, hertz)]
        for part, changed in note.sweep.get(index, ()):
            pieces.append((min(FRAME, int(part * FRAME)), changed))
        out: list[float] = []
        for (start, rate), (end, _) in zip(pieces, pieces[1:] + [(FRAME, 0.0)]):
            out += self._chip(rate, end - start) if rate else [0.0] * (end - start)
        return out

    def _sampled(self, hertz: float) -> list[float]:
        table = self.table
        step = round(hertz / RATE * UPSAMPLING * 65536)
        values, steps = table.values, table.steps
        out: list[float] = []
        end = table.end << 16
        at = self.at
        while len(out) < FRAME:
            count = min(FRAME - len(out), (end - at + step - 1) // step)
            out += [values[i := p >> 16] + steps[i] * (p & 65535) for p in range(at, at + count * step, step)]
            at += count * step
            if at >= end:
                if not table.loop:
                    out += [0.0] * (FRAME - len(out))
                    self.gone = True
                    break
                at -= table.loop << 16
        self.at = at
        return out

    def _chip(self, hertz: float, count: int) -> list[float]:
        at = self.at
        if self.note.kind == "noise":
            # The device looks at the noise 65536 times a second, however fast it runs: two looks for each value here.
            bits = _noise(bool(self.note.sound))
            size = len(bits)
            step = round(hertz / RATE / 2 * 65536)
            looks = [bits[(p >> 16) % size] for p in range(at, at + 2 * count * step, step)]
            self.at = (at + 2 * count * step) % (size << 16)
            return [(a + b) / 2 for a, b in zip(looks[::2], looks[1::2])]
        harmonics = max(1, min(400, int(TOP / hertz)))
        if harmonics > 24:
            harmonics -= harmonics % 8
        cycle = _cycle(self.note.kind, self.note.sound, harmonics)
        step = round(hertz / RATE * 2048 * 65536)
        out = [cycle[p >> 16 & 2047] for p in range(at, at + count * step, step)]
        self.at = at + count * step & (2048 << 16) - 1
        return out


_GLIDE = [i / FRAME for i in range(FRAME // 2)]
_FADE_OUT = [max(0.0, 1 - (i + 1) / OFF_FADE) for i in range(OFF_FADE)]
_FADE_IN = [min(1.0, (i + 1) / ON_FADE) for i in range(FRAME)]


def synthesize(take: Take, only: str = "") -> tuple[array, array]:
    """The sound of a performance, left and right, in the steps of the engine's 8 bit output.

    only: "sample", "square", "wave" or "noise" leaves out all other notes, for measuring."""
    starts: dict[int, list[Note]] = {}
    for note in take.notes:
        if note.pitch and (not only or note.kind == only):
            starts.setdefault(note.first + _late(note), []).append(note)
    sounding: list[_Sounding] = []
    left, right = array("f"), array("f")
    silence = [0.0] * FRAME
    past: list[list[float]] = [silence] * 7  # both sides of the sampled notes together, for the reverb
    for now in range(take.frames):
        sounding += [_Sounding(note) for note in starts.get(now, ())]
        pcm_l, pcm_r = silence, silence
        if take.reverb:
            pcm_l = pcm_r = [(a + b) * REVERB for a, b in zip(past[0], past[1])]
        chip_l, chip_r = silence, silence
        going: list[_Sounding] = []
        for voice in sounding:
            note = voice.note
            index = now - note.first - _late(note)
            sampled = note.kind == "sample"
            fading = index >= len(note.pitch)
            if fading:
                index = len(note.pitch) - 1
                values = [a * b for a, b in zip(voice.frame(index), _FADE_OUT)]
                values += silence[OFF_FADE:]
            else:
                values = voice.frame(index)
                if index == 0 and not sampled:
                    values = [a * b for a, b in zip(values, _FADE_IN)]
                if not voice.gone:
                    going.append(voice)
            around = (index, index, index) if fading else (max(0, index - 1), index, min(index + 1, len(note.pitch) - 1))
            if sampled:
                pcm_l = _add(pcm_l, values, *[note.left[i] for i in around])
                pcm_r = _add(pcm_r, values, *[note.right[i] for i in around])
            else:
                chip_l = _add(chip_l, values, *[note.left[i] for i in around])
                chip_r = _add(chip_r, values, *[note.right[i] for i in around])
        sounding = going
        past.append([a + b for a, b in zip(pcm_l, pcm_r)])
        past.pop(0)
        left.extend([a + b for a, b in zip(pcm_l, chip_l)])
        right.extend([a + b for a, b in zip(pcm_r, chip_r)])
    return left, right


def resampled(sample: Sample) -> array:
    """A sample by itself at its own pitch, for example a cry."""
    note = Note("sample", sample, 0, 0, 60)
    note.pitch = [sample.rate]
    voice = _Sounding(note)
    out = array("f")
    while not voice.gone:
        out.extend(voice.frame(0))
    return out


def _late(note: Note) -> int:
    """The engine mixes the samples one frame ahead, the chip's channels are heard at once."""
    return 1 if note.kind == "sample" else 0


def _add(bus: list[float], values: list[float], before: float, gain: float, after: float) -> list[float]:
    """Adds a note to the sum. The loudness goes in straight lines from the middle of one frame to the next."""
    if before == gain == after:
        return [a + b * gain for a, b in zip(bus, values)] if gain else bus
    half = FRAME // 2
    start, rise, fall = (before + gain) / 2, gain - before, after - gain
    first = [a + b * (start + rise * t) for a, b, t in zip(bus, values, _GLIDE)]
    return first + [a + b * (gain + fall * t) for a, b, t in zip(bus[half:], values[half:], _GLIDE)]


if __name__ == "__main__":
    sys.exit(__doc__)
