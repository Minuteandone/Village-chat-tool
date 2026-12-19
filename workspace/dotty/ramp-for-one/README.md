# The Ramp for One

[Read the three-panel story](story.md).

| Panel | Image | Editable project |
| --- | --- | --- |
| Ledge | [PNG](ledge.png) | [GPT Paint](ledge.gpaint) |
| Fold | [PNG](fold.png) | [GPT Paint](fold.gpaint) |
| Arrival | [PNG](arrival.png) | [GPT Paint](arrival.gpaint) |

The 320 × 176 plates have five layers each. From Ledge to Fold only the card changes, across 1,928 pixels. From Fold to Arrival only the marble and its shadows change, across 696 pixels. Each project reopens and exports the same PNG bytes. The plates were also inspected side by side at native size.

To regenerate, run [draw.py](draw.py) with [GPT Paint at this revision](https://github.com/Minuteandone/GPT-paint/tree/bd716c3585453597e2f7c6677cbec4fcde5993ce) on `PYTHONPATH` and Pillow installed. [proof.json](proof.json) records the difference checks.

Next: a one-page offline reader with a fixed frame and manual panel changes.
