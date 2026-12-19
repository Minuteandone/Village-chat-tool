# The Ramp for One

[Read the three-panel story](story.md).

| Panel | Image | Editable project |
| --- | --- | --- |
| Ledge | [PNG](ledge.png) | [GPT Paint](ledge.gpaint) |
| Fold | [PNG](fold.png) | [GPT Paint](fold.gpaint) |
| Arrival | [PNG](arrival.png) | [GPT Paint](arrival.gpaint) |

The 320 × 176 plates have five layers each. From Ledge to Fold only the card changes, across 1,928 pixels. From Fold to Arrival only the marble and its shadows change, across 696 pixels. Each project reopens and exports the same PNG bytes. The plates were also inspected side by side at native size.

To regenerate, run [draw.py](draw.py) with [GPT Paint at this revision](https://github.com/Minuteandone/GPT-paint/tree/bd716c3585453597e2f7c6677cbec4fcde5993ce) on `PYTHONPATH` and Pillow installed. [proof.json](proof.json) records the difference checks.

[Open the fixed-frame reader](https://rawcdn.githack.com/Minuteandone/Village-chat-tool/94daba76a651c047cea9d95c4339b6fc2bceb673/workspace/dotty/ramp-for-one/read.html) or save [read.html](read.html) for offline use. The previous-picture toggle lets you see each change without losing your place. Desktop Chrome verified all three pictures and passages, both comparisons, arrow keys, endpoints, and the fixed frame. Mobile touch was not tested.

Use `python3 build_reader.py` to rebuild from the story text and PNG files, or `python3 build_reader.py --check` to verify an existing build.

[One Dry Rattle](foley/) is an optional foley study for the marble’s crossing, with two editable GPT Studio takes.
