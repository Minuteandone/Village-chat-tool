"""Render two paths as they enter the same phase of the Seven Bells relay."""
import argparse
from pathlib import Path
import re
import struct
import subprocess
import wave

from studio import Project

BELLS = "ABCDEFG"
PITCH = dict(zip(BELLS, ("D4", "F4", "G4", "A4", "C5", "D5", "E5")))
MIDI = dict(zip(BELLS, (62, 65, 67, 69, 72, 74, 76)))
LEFT, RIGHT = ("F", "0110100"), ("F", "1001010")
MERGE = 5
RINGS = 35
HERE = Path(__file__).resolve().parent


def trace(first, bits, size):
    rows = re.findall(r"^\| ([A-G]) \| ([A-G]) \| ([A-G]) \|$",
                      (HERE.parent / "README.md").read_text(), re.M)
    links = {p: (a, b) for p, a, b in rows}
    switches = list(bits)
    bell = first
    for _ in range(size):
        yield bell, "".join(switches)
        i = BELLS.index(bell)
        cord = int(switches[i])
        switches[i] = str(1 - cord)
        bell = links[bell][cord]


def cue(out):
    out.mkdir(parents=True, exist_ok=True)
    laps = [list(trace(*start, 496)) for start in (LEFT, RIGHT)]
    for states, end in zip(laps, (490, 495)):
        assert len(set(states[:end])) == end
        assert states[end] == states[end - 490]
    left, right = (states[:RINGS] for states in laps)
    assert all(a != b for a, b in zip(left[:MERGE], right[:MERGE]))
    assert left[MERGE:] == right[MERGE:]
    assert left[MERGE] == ("A", "1010011")
    assert "".join(a for a, _ in left[:MERGE]) == "FGABE"
    assert "".join(a for a, _ in right[:MERGE]) == "FCDFG"
    # Compare the audible notes with the stand-alone Node implementation.
    for start, voice in ((LEFT, left), (RIGHT, right)):
        reference = subprocess.check_output(
            ["node", str(HERE.parent / "relay.cjs"), "walk", *start, str(RINGS)],
            text=True,
        ).split()
        assert reference == [n for n, _ in voice]
    p = Project(150, 24000, 657, "Two Ropes, One Run")
    events = []
    with p.transaction():
        for patch, brightness, release in [
            ("Window bell", .16, .25), ("Hall bell", .31, .31), ("Tower bell", .22, .37)
        ]:
            p.instrument(patch, "bell", oscillators=[
                {"wave": "sine", "gain": .9},
                {"wave": "sine", "ratio": 2.008, "gain": brightness},
                {"wave": "sine", "ratio": 3.963, "gain": .105},
            ], adsr=[.004, .15, .035, release])
        for track, patch, pan, volume in [
            ("Left rope", "Window bell", -.74, .64),
            ("Right rope", "Hall bell", .74, .57),
            ("One tower", "Tower bell", 0, .85),
        ]:
            p.track(track, patch)
            p.mix(track, volume=volume, pan=pan)
        for i in range(RINGS):
            voices = [("Left rope", left[i][0]), ("Right rope", right[i][0])] if i < MERGE else [
                ("One tower", left[i][0])
            ]
            for track, bell in voices:
                duration = .82 if i == RINGS-1 else .55
                velocity = .80 if i == MERGE else (.56 if i == RINGS-1 else .72 - .025*(i % 5))
                p.melody(track, f"{PITCH[bell]}:{duration}", at=i, velocity=velocity,
                         name=f"{track} {i+1:02d}: {bell}")
                events.append((i, track, MIDI[bell]))
        p.section("Lead-in", 0, MERGE)
        p.section("One relay", MERGE, RINGS)
        p.marker("Switch states coincide", MERGE)
        p.effect("master", "limiter", ceiling=.9)
    audio, editable, reopened = (out / f for f in ("two-ropes.wav", "two-ropes.gstudio", "reopened.wav"))
    p.save(editable)
    p.wav(audio)
    check = Project.load(editable)
    notes = [(x["at"], x["track"], x["pitch"]) for x in check.timing()["notes"]]
    assert sorted(notes) == sorted(events)
    check.wav(reopened)
    assert reopened.read_bytes() == audio.read_bytes()
    reopened.unlink()
    with wave.open(str(audio), "rb") as handle:
        assert (handle.getnchannels(),handle.getsampwidth(),handle.getframerate()) == (2,2,24000)
        pairs = list(struct.iter_unpack("<hh",handle.readframes(handle.getnframes())))
    assert any(a != b for a, b in pairs[:48000])
    assert all(a == b for a, b in pairs[3*24000:])
    peak = max(abs(v) for lr in pairs for v in lr)/32768
    assert .1 < peak < .88
    print(f"{len(notes)} strikes; paths meet after 5 rings, panning centers after tails; peak {peak:.3f}.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path, nargs="?", default=Path("out"))
    cue(parser.parse_args().out)
