#!/usr/bin/env python3
"""Render a Pocket Stage cue sheet as a mono WAV, no dependencies."""
import argparse
import math
import struct
import wave

RATE = 22050
FRAMES_PER_BEAT = RATE // 2  # 120 BPM
TAU = 2 * math.pi
MARKS = "TBP-"


def sound(mark, t):
    """Return a dry sample; every note ends before the next beat."""
    if mark == "-":
        return 0.0
    duration = {"T": 0.36, "B": 0.40, "P": 0.34}[mark]
    if t >= duration:
        return 0.0
    edge = min(1, t / 0.008, (duration - t) / 0.025)
    if mark == "T":
        # Inharmonic, quickly fading partials give Tick a struck-metal sound.
        return edge * math.exp(-11 * t) * (
            0.31 * math.sin(TAU * 1046.5 * t)
            + 0.13 * math.sin(TAU * 1543 * t)
            + 0.08 * math.sin(TAU * 2221 * t) * math.exp(-16 * t)
        )
    if mark == "B":
        # A low two-reed "braap" that swells, contrasting the bell.
        phase = TAU * 130.81 * t
        reeds = sum(math.sin(k * phase) / k for k in (1, 2, 3, 4, 5))
        return edge * min(1, t / 0.10) * (0.12 * reeds + 0.054 * math.sin(TAU * 196 * t))
    # A rising chirp; phase is the integral of the glide's frequency.
    phase = TAU * (580 * t + 0.5 * 1290 * t * t)
    return edge * (0.20 * math.sin(phase) + 0.035 * math.sin(2 * phase))


def render(score, path):
    if not 1 <= len(score) <= 32 or any(mark not in MARKS for mark in score):
        raise ValueError("Use 1 to 32 marks: T (bell), B (bellows), P (whistle), - (rest)")
    samples = {mark: b"".join(
        struct.pack("<h", round(32767 * sound(mark, i / RATE)))
        for i in range(FRAMES_PER_BEAT)
    ) for mark in set(score)}
    with wave.open(str(path), "wb") as output:
        output.setparams((1, 2, RATE, 0, "NONE", "not compressed"))
        output.writeframes(b"".join(samples[mark] for mark in score))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--score", default="TBP-", help="Cue letters; use --score=-TBP-BPT for a leading rest")
    parser.add_argument("output", help="Path to a WAV file")
    args = parser.parse_args()
    try:
        render(args.score.upper(), args.output)
    except ValueError as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
