#!/usr/bin/env python3
"""Render an original route-based miniature to stereo, 24 kHz PCM WAV."""
import argparse
import math
import struct
import wave

RATE = 24_000
BEAT = 0.49
TAU = 2 * math.pi

# Grid coordinates are zero-based (row, column); exterior endpoint cells removed.
VOICES = (
    ("glass", 0, 62, [(4,4),(4,3),(4,2),(3,2),(2,2),(1,2),(1,1),(1,0),(2,0),(2,1),(3,1),(3,0),(2,0)]),
    ("flute", 3, 50, [(0,1),(1,1),(2,1),(2,2),(2,3),(2,4),(3,4),(3,3),(3,2),(3,1),(4,1),(4,0)]),
    ("bell", 7, 62, [(0,0),(0,1),(0,2),(0,3),(0,4),(1,4),(1,3),(1,2),(0,2)]),
)
SCALE = (0, 2, 3, 7, 10)


def event_score():
    for voice, offset, base, path in VOICES:
        for i, (r, c) in enumerate(path):
            prior = path[i - 1] if i else None
            after = path[i + 1] if i + 1 < len(path) else None
            turn = bool(prior and after and all(a != b for a, b in zip(prior, after)))
            yield (voice, offset + i, base + SCALE[c] + (12 if r < 2 and voice != "bell" else 0),
                   (c - 2) * 0.18, turn)


def render(out):
    notes = list(event_score())
    nframes = round((max(note[1] for note in notes) * BEAT + 1.65) * RATE)
    left = [0.0] * nframes
    right = [0.0] * nframes
    for voice, beat, midi, pan, turn in notes:
        start = round((0.12 + beat * BEAT) * RATE)
        f = 440.0 * 2.0 ** ((midi - 69) / 12)
        duration = {"glass": .71, "flute": .50, "bell": 1.12}[voice]
        attack = {"glass": .014, "flute": .052, "bell": .008}[voice]
        gain = {"glass": .19, "flute": .22, "bell": .16}[voice]
        gain *= 1.17 if turn else .9
        l, r = math.sqrt((1 - pan)/2) * gain, math.sqrt((1 + pan)/2) * gain
        for j in range(round(duration * RATE)):
            t = j / RATE
            env = min(1, t / attack) * max(0, min(1, (duration - t)/.12))
            q = TAU * f * t
            if voice == "glass":
                tone = (math.sin(q) + .19 * math.sin(q*2) + .13 * math.sin(q*3.01))
                tone *= math.exp(-3.9 * t)
            elif voice == "flute":
                q += .13 * math.sin(TAU * 5.0 * t)
                tone = .89 * math.sin(q) + .12 * math.sin(q*2) - .04 * math.sin(q*3)
            else:
                tone = .74*math.sin(q)*math.exp(-3.1*t) + .23*math.sin(q*2.39)*math.exp(-10*t)
                tone += .14*math.sin(q*4.08)*math.exp(-20*t)
            value = tone * env
            left[start+j] += l*value
            right[start+j] += r*value
            echo = start+j+round(.137*RATE)
            if echo < nframes:
                left[echo] += .17*r*value
                right[echo] += .17*l*value
    peak = max(max(map(abs, left)), max(map(abs, right)))
    with wave.open(out, "wb") as wav:
        wav.setparams((2, 2, RATE, 0, "NONE", "not compressed"))
        wav.writeframes(b"".join(struct.pack("<hh", round(l * 25000/peak), round(r * 25000/peak))
                                 for l, r in zip(left, right)))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", help="output WAV path")
    render(parser.parse_args().output)
