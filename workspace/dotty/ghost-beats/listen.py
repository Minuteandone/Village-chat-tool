#!/usr/bin/env python3
"""Build an editable GPT Studio comparison from one reused dry click."""
import argparse
from array import array
from math import exp, pi, sin
from pathlib import Path
import sys
import tempfile
import wave

from studio import Project
from verify import A, B

RATE = 16000
STEP = RATE // 5
CLICK = 1120
REPEATS = ((0, A, "A"), (12, A, "A"), (28, B, "B"), (40, B, "B"))
TOTAL = 52


def write_click(dest):
    pcm = array("h")
    for i in range(CLICK):
        t = i / RATE
        env = min(i / 22, (CLICK - 1 - i) / 90, 1) * exp(-63 * t)
        pcm.append(round(17000 * env * (0.78 * sin(2 * pi * 589 * t) +
                                        0.22 * sin(2 * pi * 1567 * t))))
    if sys.byteorder != "little":
        pcm.byteswap()
    with wave.open(str(dest), "wb") as w:
        w.setparams((1, 2, RATE, 0, "NONE", "not compressed"))
        w.writeframes(pcm.tobytes())


def score_from(asset):
    p = Project()
    with p.transaction():
        p.settings(title="Ghost Beats: same click, different footsteps", rate=RATE)
        p.tempo(0, 150)
        p.section("A, twice", 0, 12)
        p.section("B, twice", 14, 26)
        p.import_audio("Wood tick", asset)
        track = p.track("One identical click", kind="audio")
        for start, hits, side in REPEATS:
            p.marker(f"{side} at step {start}", start / 2)
            for hit in hits:
                p.audio_clip(track, "Wood tick", at=(start + hit) / 2)
    return p


def check(wav):
    with wave.open(str(wav), "rb") as w:
        assert (w.getnchannels(), w.getsampwidth(), w.getframerate(), w.getnframes()) == (
            2, 2, RATE, TOTAL * STEP)
        pcm = w.readframes(w.getnframes())
    occupied = {start + hit for start, hits, _side in REPEATS for hit in hits}
    size = STEP * 4
    grain = pcm[:size]
    assert any(grain) and not any(grain[4 * CLICK:])
    for i in range(TOTAL):
        expected = grain if i in occupied else bytes(size)
        assert pcm[i * size:(i + 1) * size] == expected, f"Unexpected audio in step {i}"
    print(f"{len(occupied)} bit-identical hits, {TOTAL-len(occupied)} silent steps.")
    return pcm


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("output", type=Path)
    out = p.parse_args().output
    out.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        click = Path(tmp) / "click.wav"
        write_click(click)
        score = score_from(click)
        project = out / "ghost-beats.gstudio"
        wav = out / "ghost-beats.wav"
        score.save(project)
        score.wav(wav, tail=0)
        check(wav)
        reopened = Path(tmp) / "reopened.wav"
        Project.load(project).wav(reopened, tail=0)
        assert reopened.read_bytes() == wav.read_bytes()


if __name__ == "__main__":
    main()
