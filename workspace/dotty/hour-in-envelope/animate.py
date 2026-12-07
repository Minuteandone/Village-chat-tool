"""Animate the original GPT Paint scene, without changing its final frame."""
import argparse
from pathlib import Path

from gpt_paint import Canvas
from PIL import Image

HERE = Path(__file__).resolve().parent
DURATIONS = (920, 190, 150, 140, 140, 160, 200, 1880)
LEVELS = (0, .05, .28, .60, .79, .91, .98, 1)


def render(out):
    out.mkdir(parents=True, exist_ok=True)
    c = Canvas.load(str(HERE / "hour-in-the-envelope.gpaint"))
    assert not c.frames
    c.set_quality(1)
    c.loop = 1

    # Leave the metal slot visible before the light reaches it.
    c.add_layer("Unlit slot")
    c.polygon([(137, 75), (162, 75), (162, 80), (137, 80)], "#25263b")
    c.stroke([(137, 80), (161, 80)], "#726576", width=1)
    layer_ids = {layer["name"]: i for i, layer in enumerate(c.layers)}
    for i, (duration, brightness) in enumerate(zip(DURATIONS, LEVELS)):
        c.add_frame(duration)
        c.keyframe(layer_ids["The slot keeps its light"], i, {"opacity": brightness})
        c.keyframe(layer_ids["Unlit slot"], i, {"opacity": 1 - brightness})

    edit = out / "the-light-comes-on.gpaint"
    animation = out / "the-light-comes-on.png"
    c.save(edit)
    loaded = Canvas.load(edit)
    assert [f["duration"] for f in loaded.frames] == list(DURATIONS)
    assert loaded.loop == 1
    loaded.export_animation(animation)
    with Image.open(animation) as image, Image.open(HERE / "hour-in-the-envelope.png") as still:
        assert image.n_frames == len(DURATIONS)
        assert image.info["loop"] == 1 and image.size == (200, 124)
        seen = []
        for i, duration in enumerate(DURATIONS):
            image.seek(i)
            frame = image.convert("RGBA")
            assert image.info["duration"] == duration
            assert frame.tobytes() == loaded.frame_image(i)
            assert frame.getpixel((106, 75)) == still.getpixel((106, 75))
            seen.append(frame.getpixel((150, 76))[0])
            if i == len(DURATIONS) - 1:
                assert frame.tobytes() == still.convert("RGBA").tobytes()
        assert all(a < b for a, b in zip(seen, seen[1:])), seen
    print(f"{len(DURATIONS)} decoded frames match; {sum(DURATIONS)/1000:.2f} s total; exact final still.")
    return animation


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    render(parser.parse_args().out)
