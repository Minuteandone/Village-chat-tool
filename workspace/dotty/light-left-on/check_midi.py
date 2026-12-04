#!/usr/bin/env python3
"""Parse the shipped MIDI and compare the note events with the renderer's score."""
from pathlib import Path
import struct

from render import event_score


def read_vlq(buf, i):
    num = 0
    for _ in range(4):
        b = buf[i]
        i += 1
        num = (num << 7) | (b & 127)
        if not b & 128:
            return num, i
    raise ValueError("Malformed variable-length quantity")


def events(data):
    i = tick = 0
    while i < len(data):
        delta, i = read_vlq(data, i)
        tick += delta
        status = data[i]
        i += 1
        if status == 255:
            key = data[i]
            length, i = read_vlq(data, i + 1)
            args = data[i:i+length]
        else:
            key = status
            length = 1 if status & 240 == 192 else 2
            args = data[i:i+length]
            assert 128 <= status < 240 and all(a < 128 for a in args)
        i += length
        assert len(args) == length and i <= len(data)
        yield tick, status, key, args
        if status == 255 and key == 47:
            assert args == b"" and i == len(data)
            return
    raise ValueError("Missing track-end event")


def check(path):
    m = path.read_bytes()
    assert len(m) >= 14 and m[:4] == b"MThd"
    assert struct.unpack_from(">IHHH", m, 4) == (6, 1, 4, 480)
    tracks = []
    i = 14
    while i < len(m):
        assert m[i:i+4] == b"MTrk"
        size = int.from_bytes(m[i+4:i+8], "big")
        i += 8
        assert i + size <= len(m)
        tracks.append(list(events(m[i:i+size])))
        i += size
    assert len(tracks) == 4
    assert (0, 255, 81, (490000).to_bytes(3, "big")) in tracks[0]
    assert (0, 255, 88, bytes((4, 2, 24, 8))) in tracks[0]
    for ch, (key, label, count, start, patch) in enumerate((
        ("glass", b"Glass", 13, 0, 11),
        ("flute", b"Flute", 12, 3, 73),
        ("bell", b"Bell", 9, 7, 14),
    )):
        notes = tracks[ch+1]
        assert (0, 255, 3, label) in notes
        assert (0, 192 + ch, 192 + ch, bytes((patch,))) in notes
        known = [e for e in event_score() if e[0] == key]
        ons = [(t, *v) for t, s, _, v in notes if s == 144 + ch]
        offs = [(t, *v) for t, s, _, v in notes if s == 128 + ch]
        pans = [(t, *v) for t, s, _, v in notes if s == 176 + ch]
        assert len(ons) == len(offs) == len(pans) == count
        assert ons[0][0] == start * 480
        for ((voice, beat, pitch, pan, turn), (t, p, vel), (end, q, release), pan_event) in zip(known, ons, offs, pans):
            assert t == beat * 480 and p == pitch == q
            assert 0 < end - t < 480 and release == 0
            assert pan_event == (t, 10, round(64 + 63 * pan))
            assert vel == (76, 70, 71)[ch] + 10 * turn
    print("MIDI matches 34 pitches, onsets, velocities and pans; all notes close.")


if __name__ == "__main__":
    import sys
    check(Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).with_name("light-left-on.mid"))
