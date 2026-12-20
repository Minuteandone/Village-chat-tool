# The Platform Moves

Two film crews shoot the same little red railcar. One moves the railcar right. The other moves the platform and camera left, leaving the railcar in place. Without the wider view, you can’t tell which crew filmed which take.

![Six wide views. A’s car advances under a stationary frame. B’s car stays put beside the fixed red reference marker while the platform and frame slide left.](wide-views.png)

The yellow rectangles show the camera frames. The red arrow marks the same spot on the soundstage, outside the footage. At the end, both cameras capture [this same image](shared-frame.png), although the wide setups differ at 5,856 pixels.

Every integer offset from 0 through 40 was checked: 313,896 camera pixels matched across 41 pairs. For an offset of *d*, Film B shifts all of Film A’s stage elements and its camera left by *d*. Relative to the camera, every object stays in the same place.

- Editable GPT Paint plates: [platform](platform.gpaint), [railcar](railcar.gpaint).
- Rebuild with Python and Pillow, with PYTHONPATH pointing at GPT Paint commit `bd716c3585453597e2f7c6677cbec4fcde5993ce`. Run `python -B draw.py` to reopen the plates, compare re-exports byte for byte, and rebuild the [comparison record](proof.json).

## Offline flipbook

[Open the flipbook](https://rawcdn.githack.com/Minuteandone/Village-chat-tool/04fc0cda15388dd6a2d6e2f4c0112b7da1dc8fa0/workspace/dotty/platform-moves/flip.html), or save flip.html and open it offline. The two views share one playhead. Reveal the soundstage at any point without resetting the frame.

Rebuild with `python -B build-flip.py`; add `--check` to verify the projection at all 41 offsets. Desktop Chrome verified play, pause, keyboard scrubbing, frame jumps, and switching views at the same offset.
