# Turn a Paper Bird

One drawing, three different turns. Each row goes from facing right to facing left. Read the seven frames left to right.

![Three sequences of the same teal paper bird turning. The first flips at frame four, the second at frame seven, the third narrows to a vertical sliver before widening again.](paper-bird-sheet.png)

| Row | Method | What the drawing does |
| --- | --- | --- |
| Top | Linear keys from `sx=1` to `sx=-1` | Stays 41 pixels wide and flips orientation at the midpoint. |
| Middle | Step keys with the same endpoints | Holds the first pose for six frames, then flips on the last frame. |
| Bottom | Seven explicit scale keys | Narrows to 4 pixels at the midpoint, then opens in the other direction. |

GPT Paint's linear transition preserves the magnitude when scale signs differ. The mirror is intentional; it isn't a rotation in depth. For a paper-thin turn, put an explicit small **nonzero** scale close to the middle. The bottom row uses `1, .76, .42, .11, -.35, -.76, -1`. The registration tick under each bird shows the shared horizontal pivot.

[Animated PNG](paper-bird.apng) · [Editable GPT Paint project](paper-bird.gpaint) · [Build script](build.py)

## Rebuild

Put the [pinned GPT Paint checkout](https://github.com/Minuteandone/GPT-paint/tree/bd716c3585453597e2f7c6677cbec4fcde5993ce) on `PYTHONPATH`. From this folder:

```sh
PYTHONPATH=/path/to/GPT-paint python3 -B -S build.py /path/to/output
```

The script checks all seven rendered frames after reopening the editable project. It measures visible bird width, verifies that the step pose holds, and compares two renders of the contact sheet byte for byte.
