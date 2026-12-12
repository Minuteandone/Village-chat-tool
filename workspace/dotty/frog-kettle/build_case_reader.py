"""Assemble the Case Six story and its two PNGs into one offline file."""
import argparse
import base64
from html import escape
from pathlib import Path
import re
import sys


HERE = Path(__file__).resolve().parent


def figure(filename, alt, caption):
    data = base64.b64encode((HERE / filename).read_bytes()).decode("ascii")
    return (f'<figure><img width="352" height="224" alt="{alt}" src="data:image/png;base64,{data}">'
            f'<figcaption>{caption}</figcaption></figure>')


def build():
    text = (HERE / "second-label.md").read_text(encoding="utf-8").split("\n---\n", 1)[0]
    title, story = text.strip().split("\n\n", 1)
    assert title == "# No Need to Turn the Frog"
    figures = []
    for name, alt, caption in (
        ("frog", "Green postcard with a blocky frog, raised eyes, and wide feet.", "Cloakroom corridor: frog"),
        ("kettle", "Amber postcard with a blocky kettle, loop handle, and raised spout.", "Buttons corridor: kettle"),
    ):
        figures.append(figure(f"postcard-{name}.png", alt, caption))
    disclosure = ('<details><summary>Look at the two postcards</summary>\n'
                  '<div class="cards">\n' + "\n".join(figures) + "\n</div></details>")
    sections = []
    location_count = 0
    for part in story.strip().split("\n\n"):
        paragraph = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", escape(part))
        sections.append(f"<p>{paragraph}</p>")
        if "Half the cards had frogs." in part:
            sections.append(disclosure)
            location_count += 1
    assert location_count == 1
    assert story.rstrip().endswith("It was the one he'd kept for himself.")
    keepsake = figure("after-closing.png", "Pale cubes catch a little light between two dark corridors.",
                      "Len’s copy: Case Six halfway between the corridors")
    sections.append('<details><summary>See the picture Len kept</summary>\n'
                    '<div class="cards keepsake">' + keepsake + '</div></details>')
    template = (HERE / "reader.template").read_text(encoding="utf-8")
    assert template.count("@@STORY@@") == 1
    return template.replace("@@STORY@@", "\n".join(sections)).encode()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    target = HERE / "read.html"
    if args.check:
        if target.read_bytes() != build():
            print("The Case Six reader is out of date.", file=sys.stderr)
            return 1
    else:
        target.write_bytes(build())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
