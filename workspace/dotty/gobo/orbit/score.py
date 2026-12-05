"""Make Gobo's orbital postcard with GPT Studio."""
import argparse
from pathlib import Path
from studio import Project


def compose(out):
    out.mkdir(parents=True, exist_ok=True)
    score = Project(90, 24000, 312, "Window Seat for a Moth")
    with score.transaction():
        score.track("Rose", "marimba")
        score.track("Teal", "flute")
        score.track("Cabin", "pad")
        score.track("Latch", "pluck")
        score.melody("Rose", "D5:.5 F5:.5 A5:1 G5:.5 F5:.75",
                     at=1, name="The old stage call", velocity=.83)
        score.melody("Teal", "A4:.75 C5:.5 E5:1 G5:.5 A5:1",
                     at=5, name="Out the other window", velocity=.76)
        score.melody("Rose", "E5:.5 G5:.5 B5:1.5 F#5:.75 E5:1",
                     at=9, name="Rose reflection", velocity=.74)
        score.melody("Teal", "B4:.5 D5:.5 F#5:1.5 A5:.75 B5:1",
                     at=9, name="Teal reflection", velocity=.69)
        score.melody("Rose", "A5:.5 F5:.5 D5:1 -:1 D6:.25",
                     at=14, name="The light slips away", velocity=.61)
        score.melody("Teal", "E5:.5 C5:.5 A4:1 -:1 D5:.5",
                     at=14, name="A breath behind", velocity=.60)
        score.melody("Cabin", "D3+A3+C4+E4:3.75 C3+G3+D4+E4:4 "
                     "E3+B3+G4+D4:4 D3+A3+F4+B4:3",
                     at=.5, name="The window hum", velocity=.62)
        score.melody("Latch", "D3:.25 -:3.75 A2:.25 -:3.75 E3:.25 "
                     "-:4.75 D3:.25", at=0, name="Four glints", velocity=.56)
        score.mix("Rose", volume=.68, pan=-.58)
        score.mix("Teal", volume=.58, pan=.58)
        score.mix("Cabin", volume=.21)
        score.mix("Latch", volume=.29)
        score.automate("Rose", "pan", [[0,-.58],[8,-.58],[10,.33],[14,.33],[16,-.42]])
        score.automate("Teal", "pan", [[0,.58],[8,.58],[10,-.33],[14,-.33],[16,.42]])
        score.section("Window",0,9)
        score.section("Reflection",9,14)
        score.section("Drift",14,18)
        score.marker("Reflection",9)
        score.marker("Last glint",17)
        score.effect("master", "limiter", ceiling=.90)
    native = out / "window-seat.gstudio"
    audio = out / "window-seat.wav"
    score.save(native)
    score.wav(audio)
    check = Project.load(native)
    assert check.timing() == score.timing()
    reopened = out / "reopened.wav"
    check.wav(reopened)
    assert reopened.read_bytes() == audio.read_bytes()
    reopened.unlink()


if __name__ == "__main__":
    p = argparse.ArgumentParser(__doc__)
    p.add_argument("directory", type=Path, nargs="?", default=Path("out"))
    compose(p.parse_args().directory)
