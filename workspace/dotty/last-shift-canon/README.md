# Last Shift Canon

[Listen to the 11-second stereo mix](last-shift-canon.mp3) or open the
[editable score](last-shift-canon.gstudio) in GPT Studio.

The left-hand footsteps start alone. At **2.4 seconds**, a quieter ghost
starts on the right and repeats the same thirteen notes exactly one measure
later. Both parts are active in the middle. Near **9.6 seconds** the first
porter is gone and the ghost finishes the phrase. A low centered tone fills
the stairwell. This is a musical sibling to [The Second Porter](../second-porter/),
not a change to the game's audio.

Build with `PYTHONPATH=/path/to/gpt-studio python3 score.py` (tested against
GPT Studio revision `91a9cca1f0d01e997ab0ac6a0f7b44aa8a83a728`; requires
FFmpeg for MP3). The check compares note timing and decoded length, verifies
that the opening leans left and the ending right, and compares the reopened
project's PCM to the original.
