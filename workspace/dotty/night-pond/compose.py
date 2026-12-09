"""Rebuild the original 24-second Night Pond cue in GPT Studio."""
import argparse
from pathlib import Path
from studio import Project

LOOP = 24
RATE = 16000
BLINKS = (3.08, 4.28, 11.08, 12.28, 19.08, 20.28)


def make():
    # At 60 BPM, score beats and animation seconds are interchangeable.
    p = Project(60, RATE, 42, "Night Pond")
    with p.transaction():
        p.instrument("Soft reeds", "flute",
                     oscillators=[{"wave": "sine", "gain": .84},
                                  {"wave": "sine", "gain": .16, "ratio": 2.01},
                                  {"wave": "sine", "gain": .045, "ratio": 3.008}],
                     adsr=[.27, .42, .54, .45])
        p.instrument("Seed pod", "marimba",
                     oscillators=[{"wave": "sine", "gain": .95},
                                  {"wave": "sine", "gain": .22, "ratio": 3.99},
                                  {"wave": "sine", "gain": .065, "ratio": 6.18}],
                     adsr=[.004, .126, .13, .17])
        p.instrument("Moon wash", "pad",
                     oscillators=[{"wave": "sine", "gain": .83},
                                  {"wave": "triangle", "gain": .17, "ratio": 2}],
                     adsr=[.55, .7, .57, .75])
        for track, instrument in [("Reflection", "Moon wash"),
                                  ("Reeds", "Soft reeds"),
                                  ("Blink left", "Seed pod"),
                                  ("Blink right", "Seed pod")]:
            p.track(track, instrument)
        for i, (chord, notes, pair) in enumerate([
            ("D3+A3+C4+E4", "A4:1.15 -:.2 E5:.9 -:2.4 D5:1.25", ("D5", "A4")),
            ("Bb2+F3+A3+D4", "F4:.8 -:.4 A4:1.25 -:2.1 C5:1.1", ("C5", "F4")),
            ("D3+A3+F4+B4", "E5:1 -:.35 C5:.7 -:2.35 A4:1.2", ("B4", "E4")),
        ]):
            t = i * 8
            p.section(f"Reflection {i + 1}", t, t + 8)
            p.melody("Reflection", chord + ":6.8", at=t + .08,
                     name=f"Moon reflection {i + 1}", velocity=.50)
            p.melody("Reeds", notes, at=t + .65, name=f"Reed phrase {i + 1}", velocity=.44)
            for j, (track, pitch) in enumerate(zip(("Blink left", "Blink right"), pair)):
                beat = BLINKS[i * 2 + j]
                p.melody(track, pitch + ":.09", at=beat, name=f"Blink {i * 2 + j + 1}", velocity=.57)
                p.marker(f"Eye closure {i * 2 + j + 1}", beat)
        p.mix("Reflection", volume=.43)
        p.mix("Reeds", volume=.45, pan=.17)
        p.mix("Blink left", volume=.72, pan=-.38)
        p.mix("Blink right", volume=.62, pan=.38)
        p.effect("master", "gain", gain=1.8)
    return p


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("output", type=Path)
    args = cli.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    project = make()
    project.save(args.output / "night-pond.gstudio")
    project.wav(args.output / "night-pond.wav", end=LOOP)
    project.midi(args.output / "night-pond.mid")
