"""Build two original endings from the same GPT Studio score."""
import argparse
import json
from pathlib import Path
from studio import Project

BPM = 100
RATE = 16000
TURN = 9
END = 12

def make(open_window):
    p = Project(BPM, RATE, 39, "The Unlatched Window / " + ("Open" if open_window else "Latched"))
    with p.transaction():
        p.meter(0, 6, 8)
        p.instrument("Pine box", "marimba",
                     oscillators=[{"wave":"sine","gain":.8},{"wave":"sine","gain":.13,"ratio":3.03}],
                     adsr=[.009,.18,.19,.24])
        p.instrument("Draft", "flute",
                     oscillators=[{"wave":"sine","gain":1},{"wave":"sine","gain":.16,"ratio":2.01},
                                  {"wave":"sine","gain":.037,"ratio":4.13}],
                     adsr=[.14,.18,.57,.5])
        p.instrument("Wood stop", "marimba",
                     oscillators=[{"wave":"sine","gain":.95},{"wave":"sine","gain":.31,"ratio":5.04}],
                     adsr=[.002,.079,.035,.08])
        p.track("Sill", "Pine box")
        p.track("Room", "pad")
        p.track("Draft", "Draft")
        p.track("Latch", "Wood stop")
        # The same six pulse positions continue through the final bar.
        for i, (figure, bed) in enumerate([
            ("D4 A4 E5 A4 C5 E5", "D3+A3+F4"),
            ("G3 D4 A4 B4 D5 A4", "G3+D4+B3"),
            ("E4 G4 D5 C5 G4 E4", "E3+G3+C4"),
            ("D4 A4 E5 A4 C5 E5", "D3+A3+F4"),
        ]):
            p.melody("Sill", figure, at=3*i, name=f"Frame {i+1}", velocity=.54)
            p.melody("Room", bed + ":2.7 -:.3", at=3*i, name=f"Room {i+1}", velocity=.51)
        if open_window:
            p.melody("Draft", "-:.5 B4:1 E5:1.75", at=TURN, name="Air continues", velocity=.65)
        else:
            p.melody("Latch", "-:2.5 F3:.25 D3:.25", at=TURN, name="Two wooden ticks", velocity=.63)
        p.mix("Sill", volume=.48, pan=-.25)
        p.mix("Room", volume=.24, pan=.12)
        p.mix("Draft", volume=.37, pan=.28)
        p.mix("Latch", volume=.38, pan=.14)
        p.effect("master", "gain", gain=2.8)
        p.section("Common room", 0, TURN)
        p.section("Decision", TURN, END)
        p.marker("Window choice", TURN)
    return p

def export(directory):
    directory.mkdir(parents=True, exist_ok=True)
    for opened, filename in [(False,"latched"),(True,"open")]:
        p = make(opened)
        p.save(directory / (filename + ".gstudio"))
        p.wav(directory / (filename + ".wav"), end=END+1.5)
        p.midi(directory / (filename + ".mid"))
        (directory / (filename + "-timing.json")).write_text(json.dumps(p.timing(),indent=2)+"\n")
    return directory

if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("output",type=Path)
    export(cli.parse_args().output)
