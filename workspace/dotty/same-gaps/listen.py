"""Render the four patterns with one identical dry tick in GPT Studio."""
import argparse
from array import array
from math import exp, pi, sin
from pathlib import Path
import subprocess
import sys
import tempfile
import wave

from grooves import collisions, double_matches, ring
from studio import Project

RATE, TEMPO, TICK, DECAY = 24000, 150, 4800, 1440
SEAM = 4


def patterns():
    short = collisions(6)[(1, 1, 2, 2)]
    long = double_matches(12)[((1, 1, 1, 1, 1, 2, 2, 3),
                               (8, 5, 5, 5, 5, 5, 6, 5, 5, 5, 5, 5))]
    return list(zip(("Clump", "Pairs", "Five in a row", "Four in a row"),
                    map(ring, short + long)))


def create_click(path):
    pcm = array("h")
    for i in range(DECAY):
        t = i / RATE
        env = min(i / 32, (DECAY - 1 - i) / 85, 1) * exp(-64 * t)
        pcm.append(round(16500 * env * (.83 * sin(2 * pi * 635 * t)
                                      + .17 * sin(2 * pi * 1711 * t))))
    if sys.byteorder != "little":
        pcm.byteswap()
    with wave.open(str(path), "wb") as w:
        w.setparams((1, 2, RATE, 0, "NONE", "not compressed"))
        w.writeframes(pcm.tobytes())


def read_verified(wav, hits, end):
    with wave.open(str(wav), "rb") as w:
        assert (w.getnchannels(), w.getsampwidth(), w.getframerate(), w.getnframes()) == (
            2, 2, RATE, TICK * end)
        pcm = w.readframes(w.getnframes())
    size = 4 * TICK
    grain = pcm[:size]
    assert any(grain[:4 * DECAY]) and not any(grain[4 * DECAY:])
    silence = bytes(size)
    for tick in range(end):
        assert pcm[size * tick:size * (tick + 1)] == (grain if tick in hits else silence)
    return pcm


def render(out):
    out.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        asset, wav, reopened = (Path(tmp) / name for name in ("click.wav", "raw.wav", "reopened.wav"))
        create_click(asset)
        p = Project(TEMPO, RATE, 62, "Same Gaps, Different Groove")
        tick, hits = 0, set()
        with p.transaction():
            p.import_audio("Wood tap", asset)
            track = p.track("One dry tap", kind="audio")
            for name, cells in patterns():
                p.section(name, tick / 2, (tick + 2 * len(cells)) / 2)
                p.marker(name, tick / 2)
                print(f"{tick * TICK / RATE:4.1f}s  {name:14} {cells} twice")
                for i, cell in enumerate(cells * 2):
                    if cell == "X":
                        p.audio_clip(track, "Wood tap", at=(tick + i) / 2)
                        hits.add(tick + i)
                tick += 2 * len(cells) + SEAM
        end = tick - SEAM
        project, flac = (out / name for name in ("same-grooves.gstudio", "same-grooves.flac"))
        p.save(project)
        p.wav(wav, tail=0)
        Project.load(project).wav(reopened, tail=0)
        assert reopened.read_bytes() == wav.read_bytes()
        pcm = read_verified(wav, hits, end)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(wav),
                        "-map_metadata", "-1", str(flac)], check=True)
        assert subprocess.check_output(["ffmpeg", "-v", "error", "-i", str(flac),
                                        "-f", "s16le", "-"]) == pcm
        assert len(hits) == 48 and end == 84
        print(f"{len(hits)} identical taps, {end - len(hits)} silent ticks, exact project and FLAC round-trips.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    render(parser.parse_args().output)
