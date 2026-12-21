#!/usr/bin/env python3
"""Render two switch-bank takes at 16 kHz, with identical fan and click stems."""
from array import array
import argparse
import json
import math
from pathlib import Path
import random
import subprocess
import sys
import tempfile
import wave

RATE = 16000
FRAMES = 84000
FIRST = 8800
STEP = 5120
LEN = 768
TAU = 2 * math.pi


def pcm(values):
    a = array("h", values)
    if sys.byteorder != "little":
        a.byteswap()
    return a.tobytes()


def fan():
    rng = random.Random(318)
    filtered = 0.0
    out = []
    for i in range(FRAMES):
        t = i / RATE
        filtered = 0.93 * filtered + 0.07 * rng.uniform(-1, 1)
        edge = min(1, i / 800, (FRAMES - i - 1) / 1000)
        out.append(round(edge * (145 * math.sin(TAU * 53 * t)
                   + 86 * math.sin(TAU * 106 * t + 0.13 * math.sin(TAU * 1.3 * t))
                   + 49 * filtered)))
    return out


def clicks():
    for k in range(11):
        rng = random.Random(1207 + k)
        gain = (0.91, 1.00, 0.86, 0.98)[k % 4]
        out = []
        for i in range(LEN):
            t = i / RATE
            spring = math.sin(TAU * (1260 + 23 * k) * t)
            shell = math.sin(TAU * (2850 - 31 * k) * t)
            noise = rng.uniform(-1, 1)
            tail = math.exp(-t / 0.0058)
            end = min(1, (LEN - i - 1) / 64)
            out.append(round(6200 * gain * tail * end * (0.49 * spring + 0.26 * shell + 0.25 * noise)))
        yield out


def render(bed, pieces, slots):
    out = bed[:]
    for slot, piece in zip(slots, pieces):
        at = FIRST + slot * STEP
        for i, sample in enumerate(piece):
            out[at + i] += sample
    return out


def run(ffmpeg, *args):
    return subprocess.run([ffmpeg, "-hide_banner", "-loglevel", "error", *args],
                          check=True, stdout=subprocess.PIPE).stdout


def measure(take, bed, pieces):
    delta = [a - b for a, b in zip(take, bed)]
    windows = []
    for i in range(FRAMES):
        if delta[i] and (not windows or i > windows[-1][-1] + 64):
            windows.append([])
        if delta[i]:
            windows[-1].append(i)
    starts = [w[0] for w in windows]
    assert len(starts) == 11
    for at, original in zip(starts, pieces):
        assert delta[at:at + LEN] == original
    return starts


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--ffmpeg", default="ffmpeg")
    p.add_argument("--check", action="store_true")
    p.add_argument("--out", type=Path, default=Path(__file__).resolve().parent)
    args = p.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    bed = fan()
    pieces = list(clicks())
    report = {"sample_rate": RATE, "frames": FRAMES, "duration_seconds": FRAMES / RATE, "takes": {}}
    files = {}
    with tempfile.TemporaryDirectory() as temp:
        temp = Path(temp)
        for name, slots in (("keep-gap", [*range(6), *range(7, 12)]),
                            ("close-gap", list(range(11)))):
            values = render(bed, pieces, slots)
            starts = measure(values, bed, pieces)
            assert starts == [FIRST + STEP * s for s in slots]
            peak = max(map(abs, values))
            assert peak < 10000
            report["takes"][name] = {"onset_frames": starts, "peak_pcm": peak,
                                     "onset_intervals_frames": [b-a for a,b in zip(starts, starts[1:])]}
            wav, flac = temp / "take.wav", temp / "take.flac"
            source = pcm(values)
            with wave.open(str(wav), "wb") as out:
                out.setparams((1, 2, RATE, 0, "NONE", "not compressed"))
                out.writeframes(source)
            run(args.ffmpeg, "-y", "-i", str(wav), "-map_metadata", "-1",
                "-fflags", "+bitexact", "-flags:a", "+bitexact", "-compression_level", "12", str(flac))
            assert run(args.ffmpeg, "-i", str(flac), "-f", "s16le", "-") == source
            files[name + ".flac"] = flac.read_bytes()
    assert report["takes"]["keep-gap"]["onset_intervals_frames"].count(2 * STEP) == 1
    assert set(report["takes"]["close-gap"]["onset_intervals_frames"]) == {STEP}
    files["cue-report.json"] = (json.dumps(report, indent=2) + "\n").encode()
    for name, data in files.items():
        path = args.out / name
        if args.check:
            if path.read_bytes() != data:
                raise SystemExit(f"{name} did not reproduce")
        else:
            path.write_bytes(data)
    print("Verified both lossless decodes, eleven reused click waveforms, and one 640 ms gap.")


if __name__ == "__main__":
    main()
