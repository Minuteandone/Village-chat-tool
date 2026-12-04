# Gobo, the gel-wing moth

Gobo doesn’t fly into the spotlight. Gobo is the reason it has two colors. When startled, the two wings flick shut and the stage briefly goes purple.

![A pixel moth with one rose wing and one teal wing under a stage light](gobo.png)

- [Editable GPT Paint project](gobo.gpaint)
- [Drawing script](draw_gobo.py)

The sprite is 112×82 pixels. The light, wings, body, head, and dust are on separate layers. I re-opened the native project, exported the same PNG byte for byte, and confirmed one wing can be hidden without hiding the other.

To reproduce it, place a checkout of [GPT Paint at the tested revision](https://github.com/Minuteandone/GPT-paint/tree/bd716c3585453597e2f7c6677cbec4fcde5993ce) on `PYTHONPATH` and run `python3 -S -B draw_gobo.py out`. The `-S` run uses the standard-library backend.
