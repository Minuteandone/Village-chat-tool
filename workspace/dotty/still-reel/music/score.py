"""Sonify the measured wheel positions using a GPT Studio project."""
import argparse
import json
from pathlib import Path
import struct
import subprocess
import wave
from studio import Project

HERE = Path(__file__).resolve().parent
PITCHES = ("D4", "E4", "F4", "G4", "A4", "B4", "C5", "D5",
           "E5", "F5", "G5", "A5", "B5", "C6", "D6", "E6")
MIDI = (62, 64, 65, 67, 69, 71, 72, 74, 76, 77, 79, 81, 83, 84, 86, 88)
TRACKS = ("Clockwise wheel", "Counterclockwise wheel")
RATE, TEMPO = 24000, 150
SECTIONS = (("Eight exposures", 8, 0, 0.0),
            ("Eight halfway views", 8, 9, 0.5),
            ("Nine exposures", 9, 18, 0.0))


def render(out):
    rows = []
    for name, count, offset, half in SECTIONS:
        times = [int((i + half) * 144 / count) for i in range(count)]
        reference = json.loads(subprocess.check_output(
            ["node", "-e", "const r=require(process.argv[1]);console.log(JSON.stringify("
             "JSON.parse(process.argv[2]).map(t=>r.frame(t))));",
             str(HERE.parent / "reel.cjs"), json.dumps(times)], text=True))
        slots = [((t+4)//9 % 16, (((-7*t) % 144)+4)//9 % 16) for t in times]
        assert slots == [((frame["slow"]+4)//9 % 16, (frame["fast"]+4)//9 % 16) for frame in reference]
        assert [l == r for l, r in slots] == [f["equal"] for f in reference]
        rows.append((name, count, offset, slots))

    out.mkdir(parents=True, exist_ok=True)
    p = Project(TEMPO, RATE, 62, "Between Exposures")
    events = []
    with p.transaction():
        p.instrument("Glass marker", "bell", oscillators=[
            {"wave": "sine", "gain": .85},
            {"wave": "sine", "ratio": 2.001, "gain": .18},
            {"wave": "sine", "ratio": 3.985, "gain": .07},
        ], adsr=[.004, .12, .02, .14])
        for track, pan in zip(TRACKS, (-.90, .90)):
            p.track(track, "Glass marker")
            p.mix(track, volume=.88, pan=pan)
        for name, count, offset, slots in rows:
            p.section(name, offset, offset+count)
            p.marker(name, offset)
            for i, pair in enumerate(slots):
                for track, j in zip(TRACKS, pair):
                    p.melody(track, f"{PITCHES[j]}:0.55", at=offset+i,
                             velocity=.79 if i == 0 else .68, name=f"{name} {i+1:02d} · {track}")
                    events.append((offset+i, track, MIDI[j]))
    audio, project, check = (out / s for s in ("between-exposures.wav", "between-exposures.gstudio", "check.wav"))
    p.save(project)
    p.wav(audio)
    reopened = Project.load(project)
    assert sorted(events) == sorted((row["at"], row["track"], row["pitch"]) for row in reopened.timing()["notes"])
    reopened.wav(check)
    assert audio.read_bytes() == check.read_bytes()
    check.unlink()
    with wave.open(str(audio), "rb") as reader:
        assert (reader.getnchannels(), reader.getsampwidth(), reader.getframerate()) == (2, 2, RATE)
        frames = list(struct.iter_unpack("<hh", reader.readframes(reader.getnframes())))
    beat = RATE * 60 // TEMPO
    for _, _, offset, slots in rows:
        for index, (left, right) in enumerate(slots):
            start = (offset + index) * beat
            excerpt = frames[start:start + beat // 2]
            assert max(abs(v) for lr in excerpt for v in lr) > 100
            assert all(a == b for a, b in excerpt) == (left == right)
    peak = max(abs(v) for lr in frames for v in lr)
    assert 0 < peak < 29000
    print(f"{len(events)} project notes; {len(frames)/RATE:.2f}s; stereo difference matches all 25 positions; peak {peak/32768:.3f}.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    render(parser.parse_args().out)
