#!/usr/bin/env python3
"""Draw two verified score events using the same policy engine as the cue sheet."""
import argparse
from fractions import Fraction
from pathlib import Path

from cue_window import frame_at

FPS = 12
# The second Rose attack (pitch 77) and first Teal attack (pitch 69)
# from GPT Studio's Project.timing() on the linked Gobo score.
EXAMPLES = (
    ("01 / Rose wing", Fraction("0.26785714285714285"), "rose", "Nearest goes early."),
    ("02 / Teal wing", Fraction("2.142857142857143"), "teal", "Nearest goes late."),
)
POLICIES = ("cover", "nearest", "after")
LEFT, RIGHT = 154, 407


def text(x, y, words, cls="", anchor="start"):
    return f'<text x="{x}" y="{y}" class="{cls}" text-anchor="{anchor}">{words}</text>'


def panel(top, example):
    title, cue, color, explanation = example
    before = frame_at(cue, FPS, "cover")
    position = float(cue * FPS - before) * (RIGHT - LEFT) + LEFT
    s = [f'<g transform="translate(0 {top})">',
         '<rect x="18" y="0" width="546" height="207" rx="14" fill="#19283b"/>',
         text(34, 32, title, f"heading {color}"),
         text(548, 31, explanation, "small", "end"),
         '<rect x="30" y="105" width="522" height="32" rx="7" fill="#23364e"/>',
         text(LEFT, 61, f"F{before} start", "small", "middle"),
         text(RIGHT, 61, f"F{before + 1} start", "small", "middle"),
         f'<path d="M{LEFT} 68v106 M{RIGHT} 68v106" stroke="#7c91ab" opacity="0.62"/>',
         f'<path d="M{position:.3f} 68v106" class="cue {color}"/>',
         text(position, 190, f"Note at {float(cue):.3f} s", f"small {color}", "middle")]
    for i, policy in enumerate(POLICIES):
        y = 85 + i * 36
        frame = frame_at(cue, FPS, policy)
        selected = LEFT if frame == before else RIGHT
        delta = float((Fraction(frame, FPS) - cue) * 1000)
        s += [text(43, y + 5, policy, "label"),
              f'<path d="M{min(selected, position):.3f} {y}H{max(selected, position):.3f}" class="line {color}"/>',
              f'<circle cx="{selected}" cy="{y}" r="6" stroke-width="2" class="pick {color}"/>',
              text(548, y + 5, f"F{frame}  /  {delta:+.1f} ms", "small mono", "end")]
    return "\n".join(s + ["</g>"])


def build():
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="582" height="583" viewBox="0 0 582 583" role="img" aria-labelledby="title desc">
<title id="title">A note between two frames</title>
<desc id="desc">At 12 frames per second, the second Rose note starts nearer frame 3, so cover and nearest choose frame 3 while after chooses frame 4. The first Teal note starts nearer frame 26, so nearest and after choose frame 26 while cover chooses frame 25.</desc>
<style>
  text{{font-family:system-ui,sans-serif;fill:#eff6ff;font-size:15px}}
  .title{{font-weight:750;font-size:28px}} .heading{{font-weight:720;font-size:19px}}
  .small{{font-size:14px}} .mono{{font-family:monospace}}
  .muted{{fill:#bdcede}} .rose{{color:#ffa5b9;fill:#ffa5b9}} .teal{{color:#8ae3d5;fill:#8ae3d5}}
  .cue{{fill:none;stroke:currentColor;stroke-width:2;stroke-dasharray:4 4}}
  .line{{fill:none;stroke:currentColor;stroke-width:2;opacity:.6}}
  .pick{{stroke:#19283b}}
</style>
<rect width="582" height="583" rx="17" fill="#111c2a"/>
{text(26,44,"A note between two frames","title")}
{text(26,72,"Cue Window / Gobo at 12 frames per second","muted")}
{panel(91, EXAMPLES[0])}
{panel(312, EXAMPLES[1])}
{text(26,546,"Circle = chosen frame start. Dashed line = note.","small muted")}
{text(26,566,"Negative is early; positive is late. Each frame lasts 83.3 ms.","small muted")}
</svg>
"""


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("output", type=Path)
    p.parse_args().output.write_text(build(), encoding="utf-8")


if __name__ == "__main__":
    main()
