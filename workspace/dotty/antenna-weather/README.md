# Antenna Weather

A drop takes a little longer than expected to fall off a leaf. The snail notices, then goes back to what it was doing.

![Twelve cels: a falling drop, a ducking snail, and a spreading ripple.](poses.png)

- [Open the offline cel desk](desk.html). Download the raw HTML, then step through all twelve cels and compare each drawing with its neighbors.
- [Play or download the 1.9-second loop](antenna-weather.apng).
- [Open the editable GPT Paint project](antenna-weather.gpaint) or [read the build script](animate.py).

The leaf and shell hold still while the drop stretches, flattens, and disappears. By then the feelers are still ducking and the ripple is still getting wider. There are 12 cels, 11 distinct pictures, and one long rest split between the beginning and end of the loop.

To rebuild, put GPT Paint commit `bd716c3585453597e2f7c6677cbec4fcde5993ce` on `PYTHONPATH`, have Pillow available, and run `python animate.py out`. Each cel opens with its layers intact. The script checks every frame against the decoded animation, including the holds and the identical first and last images.
