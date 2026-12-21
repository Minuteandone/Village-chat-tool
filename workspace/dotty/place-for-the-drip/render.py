"""Render a wordless sound sketch for A Place for the Drip (standard library)."""
from array import array
import argparse
import json
import math
from pathlib import Path
import random
import sys
import wave

RATE = 12000
DURATION = 16
FRAMES = RATE * DURATION
SEED = 840
CUES = {"Opening": 0, "Umbrella opens": 4.6, "Cup on counter": 6.3,
        "Seven steps": 8.0, "Umbrella closes": 13.0}
CUP = (6.8, 7.35, 9.75, 11.75, 14.65)
STEPS = tuple(8 + .25 * i for i in range(7))
OPEN = (4.6, 4.71, 4.93)
CLOSE = (13.0, 13.22, 13.33)
TAU = math.tau


def render():
    rng = random.Random(SEED)
    # A continuous, softly high-passed bed. Rain and set-down never share a stem.
    slow = 0.
    rain = [0.] * FRAMES
    for i in range(FRAMES):
        noise = rng.random() - .5
        slow = .86 * slow + .14 * noise
        rain[i] = (noise - slow) * (215 + 42 * math.sin(i / RATE * 1.6))
    foley, cup = ([0.] * FRAMES for _ in range(2))

    def strike(track, at, level, length, decay, modes, noise=0):
        start = round(at * RATE)
        limit = min(FRAMES - start, round(length * RATE))
        for i in range(limit):
            t = i / RATE
            env = min(1, t / .0015) * math.exp(-decay * t)
            env *= min(1, (limit - i) / (.008 * RATE))
            body = sum(weight * math.sin(TAU * hz * t) for hz, weight in modes)
            grain = (rng.random() * 2 - 1) * noise * math.exp(-100 * t) if noise else 0
            track[start + i] += env * level * (body + grain)

    for _ in range(285):
        strike(rain, rng.uniform(.01, 15.87), rng.uniform(50, 310), .048, 85,
               ((rng.uniform(600, 2900), .65), (3290, .13)), .3)
    # Seven nearly buried taps per opening phrase. Beat eight is not a dropout.
    for period in (0, 2):
        for i in range(7):
            strike(rain, .11 + period + i*.25, 170, .061, 72, ((930, .6),), .12)

    for times in (OPEN, CLOSE):
        for time, kind in zip(times, (0, 1, 2) if times is OPEN else (2, 1, 0)):
            strike(foley, time, 1950, .08, 55,
                   ((880 + kind*290, .42), (2310 - kind*190, .18)), .72)

    strike(foley, 6.3, 2600, .14, 40, ((120,.65), (371,.29)), .26)
    for i, at in enumerate(STEPS):
        strike(foley, at, 2800 - (i % 3)*215, .136, 32,
               ((89 + i*3, .71), (241 - i*11, .16)), .21)

    for i, at in enumerate(CUP):
        strike(cup, at, 3520 if i > 1 else 2340 + i*310, .22, 22,
               ((1624 + (i%2)*29,.58), (2431,.25), (3917,.095)), .21)

    tracks = {name: array("h",(round(sample) for sample in values))
              for name, values in zip(("rain","foley","cup"),(rain,foley,cup))}
    tracks["mix"] = array("h", (sum(samples) for samples in zip(*tracks.values())))
    assert len(STEPS) == 7 and CUP[2] - STEPS[-1] == .25 and CUP[3] - CUP[2] == 2
    assert all(not any(tracks["cup"][int(t*RATE):int((t+.2)*RATE)]) for t in (1.86, 3.86))
    assert all(max(tracks["cup"][round(t*RATE):round((t+.02)*RATE)]) > 1000 for t in CUP)
    assert min(max(map(abs,tracks["rain"][i:i+RATE//8])) for i in range(0,FRAMES,RATE//8)) > 50
    assert 2500 < max(map(abs,tracks["mix"])) < 12000
    return tracks


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", nargs="?", type=Path, default=Path("rendered"))
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    tracks = render()
    for name, samples in tracks.items():
        with wave.open(str(args.out / (name+".wav")),"wb") as out:
            out.setparams((1,2,RATE,FRAMES,"NONE","not compressed"))
            if sys.byteorder != "little":
                samples.byteswap()
            out.writeframes(samples.tobytes())
            if sys.byteorder != "little":
                samples.byteswap()
    (args.out/"cues.json").write_text(json.dumps(
        {"duration":DURATION,"sample_rate":RATE,"sections":CUES,"cup_ticks":CUP,
         "footsteps":STEPS,"mix_peak":max(map(abs,tracks["mix"]))},indent=2)+"\n",encoding="utf-8")

if __name__ == "__main__":
    main()
