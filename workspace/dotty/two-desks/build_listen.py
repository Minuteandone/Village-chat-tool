"""Build or check the single-file offline listening desk."""
import argparse
import base64
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def render():
    score = json.loads((HERE / "measurement.json").read_text())
    assert score["cue_seconds"] == [0, 2, 4, 6]
    assert sum(len(voice) for phrase in score["score"] for voice in phrase) == 33
    cards = []
    for i, (cue, phrase) in enumerate(zip(score["cue_seconds"], score["score"])):
        marks = "".join(
            f'<rect class="{label}" x="{24*beat:.2f}" y="{y}" '
            f'width="{24*length:.2f}" height="5" rx="2"/>'
            for notes, label, y in zip(phrase, ("porcelain", "wood"), (5, 17))
            for beat, pitch, length, velocity in notes
        )
        cards.append(f'<button data-cue="{cue}">Phrase {i+1}<span>{cue}.0 s</span>'
                     '<svg class="notes" viewBox="0 0 98 27" aria-hidden="true">'
                     f'{marks}</svg></button>')
    page = (HERE / "listen.template.html").read_text().replace("@STRIP@", "".join(cards))
    for key, filename in [("STAY", "stay"), ("TRADE", "trade"), ("MONO", "sum")]:
        data = (HERE / f"{filename}.flac").read_bytes()
        assert data.startswith(b"fLaC")
        page = page.replace(f"@{key}@", base64.b64encode(data).decode("ascii"))
    return page


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    dest = HERE / "listen.html"
    page = render()
    if args.check:
        if dest.read_text() != page:
            parser.exit(1, "The listening desk is stale.\n")
        print("Verified exact embeds, four cue starts, and 33 score marks.")
    else:
        dest.write_text(page)
