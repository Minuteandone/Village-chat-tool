"""Compose Gobo's entrance cue with GPT Studio."""
import argparse
from pathlib import Path

from studio import Project


def compose(directory):
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True)
    p = Project(112, 24000, 47, "Gobo: Two gels and a jump")
    with p.transaction():
        p.instrument("Rose mallet", "marimba", oscillators=[
            {"wave": "sine", "gain": 1}, {"wave": "sine", "gain": .24, "ratio": 3.01}
        ], adsr=[.004, .21, .08, .14])
        p.track("Rose wing", "Rose mallet")
        p.track("Teal wing", "flute")
        p.track("Purple flash", "pad")
        p.track("Boots", "pluck")
        p.melody("Rose wing", "D5:.5 F5:.5 A5:1 G5:.5 F5:.75", name="Left wing calls")
        p.melody("Teal wing", "A4:.5 C5:.5 E5:1 G5:.5 A5:.75", at=4, name="Right wing answers")
        p.melody("Rose wing", "F5:.5 -:.5 A5:.5 -:.5 Bb5:.5 A5:.5", at=8, name="Rose flicks")
        p.melody("Teal wing", "-:.5 D5:.5 -:.5 E5:.5 G5:.5 F5:.5", at=8, name="Teal flicks")
        p.melody("Purple flash", "D4+F4+A4+C5:.5", at=11, name="Mixed light")
        p.melody("Boots", "D3:.5 -:1.5 A2:.5 -:1.5 Bb2:.5 -:1.5 C3:.5 -:1.5 D3:.5 -:1.5 G3:.5",
                 name="A tiny soft-shoe", velocity=.57)
        p.melody("Rose wing", "D5:.5 A5:.5 D6:1.25", at=13, name="Back in the light")
        p.melody("Teal wing", "A4:.5 E5:.5 F5:1.25", at=13, name="A last harmony")
        p.melody("Boots", "D3:2.25", at=13, name="Landing", velocity=.65)
        p.mix("Rose wing", volume=.70, pan=-.60)
        p.mix("Teal wing", volume=.65, pan=.60)
        p.mix("Purple flash", volume=.41)
        p.mix("Boots", volume=.35)
        p.automate("Teal wing", "pan", [[0,.60], [9,.60], [11,.08], [13,.60]])
        p.automate("Rose wing", "pan", [[0,-.60], [9,-.60], [11,-.08], [13,-.60]])
        p.section("Rose",0,4)
        p.section("Teal",4,8)
        p.section("Together",8,16)
        p.marker("Purple flash",11)
        p.marker("Wings reopen",13)
        p.effect("master","limiter",ceiling=.90)

    path = directory / "gobo-entrance.gstudio"
    p.save(path)
    p.wav(directory / "gobo-entrance.wav")
    restored = Project.load(path)
    assert p.timing() == restored.timing()
    restored.wav(directory / "reopened.wav")
    assert (directory / "reopened.wav").read_bytes() == (directory / "gobo-entrance.wav").read_bytes()
    (directory / "reopened.wav").unlink()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(__doc__)
    parser.add_argument("directory", nargs="?", default="out")
    compose(parser.parse_args().directory)
