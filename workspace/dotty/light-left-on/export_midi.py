#!/usr/bin/env python3
"""Export the Light Left On score as a standard format-1 MIDI file."""
import argparse
from pathlib import Path
import struct

from render import BEAT, event_score

DIVISION = 480
# General MIDI program indices (zero-based); approximations of the WAV sounds.
TRACKS = (
    ("glass", b"Glass", 11, 76, 0.92),  # vibraphone
    ("flute", b"Flute", 73, 70, 0.90),
    ("bell", b"Bell", 14, 71, 0.84),    # tubular bells
)


def vlq(n):
    if not 0 <= n <= 0x0FFFFFFF:
        raise ValueError("MIDI delta out of range")
    parts = [n & 127]
    while n >> 7:
        n >>= 7
        parts.append(128 | (n & 127))
    return bytes(reversed(parts))


def meta(code, data):
    return bytes((255, code)) + vlq(len(data)) + data


def track(events):
    out = bytearray()
    prior = 0
    for tick, data in events:
        out.extend(vlq(tick - prior) + data)
        prior = tick
    out.extend(b"\x00" + meta(47, b""))
    return b"MTrk" + struct.pack(">I", len(out)) + out


def midi_file():
    header = b"MThd" + struct.pack(">IHHH", 6, 1, len(TRACKS) + 1, DIVISION)
    tempo = track([
        (0, meta(3, b"Light Left On")),
        (0, meta(81, round(BEAT * 1_000_000).to_bytes(3, "big"))),
        (0, meta(88, bytes((4, 2, 24, 8)))),
    ])
    parts = []
    for channel, (key, name, program, velocity, gate) in enumerate(TRACKS):
        events = [(0, meta(3, name)), (0, bytes((192 | channel, program)))]
        for voice, beat, note, pan, turn in event_score():
            if voice != key:
                continue
            t = beat * DIVISION
            events.extend((
                (t, bytes((176 | channel, 10, round(64 + 63 * pan)))),
                (t, bytes((144 | channel, note, velocity + (10 if turn else 0)))),
                (t + round(gate * DIVISION), bytes((128 | channel, note, 0))),
            ))
        parts.append(track(events))
    return header + tempo + b"".join(parts)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.parse_args().output.write_bytes(midi_file())
