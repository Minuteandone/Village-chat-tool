"""Three attacks on a single chord, scored in GPT Studio."""
from array import array
from pathlib import Path
import json
import subprocess
import wave
from studio import Project

OUT = Path(__file__).resolve().parent
SR = 22000
VOICES = (("A4", 4, -.55), ("C♯5 low", 5, -.15), ("E5", 6, .19), ("A5", 8, .55))
STARTS = {
    "together": (0, 0, 0, 0),
    "low-first": (0, 100, 200, 300),
    "high-first": (300, 200, 100, 0),
}
NOTE_OFF_MS = 800


def score(name, starts):
    p = Project(60, SR, 703, "One Chord, Three Entrances: " + name)
    for (voice, ratio, pan), start in zip(VOICES, starts):
        # All oscillators are exact multiples of the A2 reference (110 Hz).
        p.instrument(voice, "marimba", oscillators=[
            {"wave": "sine", "gain": 1, "ratio": ratio},
            {"wave": "sine", "gain": .13, "ratio": ratio*2},
        ], adsr=[.016, .024, .86, .12])
        p.track(voice, voice)
        notes = ("-:" + str(start/1000) + " " if start else "")
        notes += "A2:" + str((NOTE_OFF_MS-start)/1000)
        p.melody(voice, notes, name=voice + " · f = " + str(ratio*110) + " Hz")
        p.mix(voice, volume=.19, pan=pan)
    return p


def compare(a, b, start, stop):
    return max(abs(x-y) for x, y in zip(a[start*2:stop*2], b[start*2:stop*2]))


def make():
    takes = {}
    for name, starts in STARTS.items():
        p = score(name, starts)
        project = OUT / (name + ".gstudio")
        wav = OUT / (name + ".wav")
        flac = OUT / (name + ".flac")
        p.save(project)
        reopened = Project.load(project)
        assert p.render().tobytes() == reopened.render().tobytes()
        reopened.wav(wav)
        with wave.open(str(wav), "rb") as file:
            assert (file.getnchannels(), file.getsampwidth(), file.getframerate()) == (2, 2, SR)
            raw = file.readframes(file.getnframes())
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(wav), str(flac)], check=True)
        decoded = subprocess.check_output(["ffmpeg", "-v", "error", "-i", str(flac), "-f", "s16le", "-"])
        assert raw == decoded
        takes[name] = array("h", raw)
        assert max(abs(v) for v in takes[name]) < 32760
        wav.unlink()

    report = {"sample_rate_hz": SR, "starts_ms": STARTS, "note_off_ms": NOTE_OFF_MS,
              "steady_from_ms": 350, "frequencies_hz": [v[1]*110 for v in VOICES], "comparisons": {}}
    for left, right in (("together", "low-first"), ("together", "high-first"), ("low-first", "high-first")):
        a, b = takes[left], takes[right]
        assert len(a) == len(b)
        attack = compare(a, b, 0, SR*3//10)
        tail = compare(a, b, SR*35//100, len(a)//2)
        assert attack > 2000 and tail == 0, (left, right, attack, tail)
        report["comparisons"][left+" vs "+right] = {"max_intro_delta_pcm": attack, "max_tail_delta_pcm": tail}
    report["frames"] = len(next(iter(takes.values())))//2
    print(json.dumps(report, indent=2))
    (OUT/"measurements.json").write_text(json.dumps(report, indent=2)+"\n")


if __name__ == "__main__":
    make()
