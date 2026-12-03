#!/usr/bin/env python3
"""Render The Awkward Countdown as a WAV and an editable four-track MIDI."""
import argparse
from array import array
import math
from pathlib import Path
import random
import struct
import sys
import wave

RATE = 24000
TEMPO = 120
PPQ = 480
BAR = 3
BEATS = 8 * BAR
TAIL = 0.65
# Beat within bar, MIDI note, duration (beats), velocity.
KAZOO = [
    [(1.5, 67, .34, 93), (2, 70, .28, 97), (2.5, 72, .36, 101)],
    [(0, 75, .74, 104), (1, 72, .32, 92), (1.5, 70, .32, 87), (2, 67, .65, 95)],
    [(0, 65, .33, 89), (.5, 67, .37, 97), (1.5, 70, .30, 100), (2, 68, .66, 92)],
    [(0, 67, .69, 94), (1, 63, .38, 86), (2.5, 67, .32, 87)],
    [(0, 72, .61, 100), (1, 75, .28, 104), (1.5, 74, .28, 96), (2, 72, .63, 91)],
    [(0, 70, .37, 97), (.5, 72, .35, 95), (1, 75, .79, 101), (2, 79, .47, 106)],
    [(0, 77, .36, 98), (.5, 75, .35, 93), (1, 74, .42, 87), (1.5, 73, .28, 82)],
    [(1, 75, .80, 103), (2, 67, .38, 81), (2.5, 63, .40, 86)],
]
# A little waltz bass. The next-to-last bar breaks the pattern.
ROOTS = [51, 51, 56, 51, 48, 56, 46, 51]


def score():
    parts = {voice: [] for voice in ("kazoo", "bellows", "tick", "bell")}
    for bar, melody in enumerate(KAZOO):
        base = bar * BAR
        for t, p, d, v in melody:
            parts["kazoo"].append((base + t, p, d, v))
        for t, p, d, v in (
            ([(0, ROOTS[bar], .62, 83), (1.06, ROOTS[bar] + 7, .3, 58),
              (2.06, ROOTS[bar] + 7, .3, 54)] if bar not in (0, 6, 7) else
             [(0, ROOTS[bar], .54, 77)] if bar == 6 else
             [(1, 51, 1.65, 89)] if bar == 7 else [])
        ):
            parts["bellows"].append((base + t, p, d, v))
        for t, v in (
            [(0, 93), (1, 64), (2, 74)] if bar not in (5, 6, 7) else
            [(0, 85), (1, 58), (2, 70), (2.5, 45)] if bar == 5 else
            [(0, 81), (.5, 70), (1, 63), (1.5, 55)] if bar == 6 else
            [(0, 50)]
        ):
            parts["tick"].append((base + t, 76 if t == 0 else 77, .09, v))
    parts["bell"] = [(22, 87, 1.7, 95)]
    return parts


def synthesize(parts):
    beat_s = 60 / TEMPO
    mix = [0.0] * round(RATE * (BEATS * beat_s + TAIL))
    rng = random.Random(552)
    for voice, notes in parts.items():
        for start, note, length, vel in notes:
            offset = round(start * beat_s * RATE)
            gate = length * beat_s
            release = .045 if voice == "kazoo" else .12
            n = min(len(mix) - offset, round((gate + release) * RATE))
            freq = 440 * 2 ** ((note - 69) / 12)
            phase = 0.0
            for i in range(n):
                t = i / RATE
                env = min(1.0, t / .016, max(0, (gate + release - t) / release))
                if voice == "kazoo":
                    phase += math.tau * freq / RATE * (1 + .009 * math.sin(math.tau * 5.3 * t))
                    buzz = math.sin(phase) + .41 * math.sin(2 * phase) + .36 * math.sin(3 * phase)
                    buzz += .24 * math.sin(5 * phase) + .12 * math.sin(7 * phase)
                    y = .21 * env * (math.tanh(1.4 * buzz) + .07 * rng.uniform(-1, 1))
                elif voice == "bellows":
                    phase = math.tau * freq * t
                    y = .17 * env * (math.sin(phase) + .3 * math.sin(2 * phase))
                    y += .08 * env * math.exp(-10 * t) * rng.uniform(-1, 1)
                elif voice == "tick":
                    f = 1610 if note == 76 else 1980
                    y = .20 * min(1, t / .0015) * math.exp(-88 * t)
                    y *= .62 * math.sin(math.tau * f * t) + .38 * rng.uniform(-1, 1)
                else:
                    y = .21 * min(1, t / .003) * env * math.exp(-4.4 * t)
                    y *= math.sin(math.tau * freq * t) + .5 * math.sin(math.tau * 2.37 * freq * t)
                mix[offset + i] += y * vel / 127
    peak = max(map(abs, mix))
    pcm = array("h", (round(24500 * s / peak) for s in mix))
    if sys.byteorder != "little":
        pcm.byteswap()
    return pcm.tobytes()


def vlq(n):
    digits = [n & 127]
    while n > 127:
        n >>= 7
        digits.append((n & 127) | 128)
    return bytes(reversed(digits))


def midi_track(events):
    data = bytearray()
    previous = 0
    # Note-offs sort before a repeated note's next note-on.
    for tick, priority, message in sorted(events):
        data.extend(vlq(tick - previous))
        data.extend(message)
        previous = tick
    data.extend(vlq(max(0, BEATS * PPQ - previous)) + b"\xff\x2f\x00")
    return b"MTrk" + struct.pack(">I", len(data)) + data


def midi(parts):
    tracks = [midi_track([
        (0, 0, b"\xff\x51\x03" + (60_000_000 // TEMPO).to_bytes(3, "big")),
        (0, 1, b"\xff\x58\x04\x03\x02\x18\x08"),
    ])]
    for (voice, channel, patch) in (
        ("kazoo", 0, 84), ("bellows", 1, 21), ("tick", 9, None), ("bell", 2, 14)
    ):
        name = voice.encode("ascii")
        events = [(0, -2, b"\xff\x03" + vlq(len(name)) + name)]
        if patch is not None:
            events.append((0, -1, bytes((0xC0 | channel, patch))))
        for t, p, d, v in parts[voice]:
            events.append((round(t * PPQ), 1, bytes((0x90 | channel, p, v))))
            events.append((round((t + d) * PPQ), 0, bytes((0x80 | channel, p, 0))))
        tracks.append(midi_track(events))
    return b"MThd" + struct.pack(">IHHH", 6, 1, len(tracks), PPQ) + b"".join(tracks)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", nargs="?", type=Path, default=Path("."))
    out = parser.parse_args().output
    out.mkdir(parents=True, exist_ok=True)
    parts = score()
    (out / "awkward-countdown.mid").write_bytes(midi(parts))
    with wave.open(str(out / "awkward-countdown.wav"), "wb") as wav:
        wav.setparams((1, 2, RATE, 0, "NONE", "not compressed"))
        wav.writeframes(synthesize(parts))


if __name__ == "__main__":
    main()
