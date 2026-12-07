# The Still Reel

[See four numbered photographs](contact-sheet.svg). One wheel goes around
once clockwise; the other goes around seven times counterclockwise.
An eight-shot camera sees the same sequence of positions on both dials.

The first photo is at the top. By the next shot, the slow wheel has moved
one eighth of a turn clockwise. The fast wheel has moved seven eighths of
a turn in the opposite direction, landing in exactly the same place.
Halfway between those two photos the hands actually point in opposite
directions. Taking nine evenly spaced shots over the **same** interval
separates the records: after the first frame, none of the positions match.

| Picture | Time | Clockwise wheel | Counterclockwise wheel |
| --- | ---: | ---: | ---: |
| 01 · Frame A | 0 | 0 turns | 0 turns |
| 02 · Between frames | 1/16 | 1/16 turn | 9/16 turn |
| 03 · Frame B | 1/8 | 1/8 turn | 1/8 turn |
| 04 · Nine-shot camera | 1/9 | 1/9 turn | 2/9 turn |

Position is measured clockwise from the top, modulo one full turn.
At time `t`, ignoring full revolutions, the difference is `−8t`
turns. Thus positions agree exactly when `8t` is an integer. On an
eight-shot reel, each frame is at time `k/8`, so every frame agrees.
On a nine-shot reel, `8k/9` is whole only at `k = 0` among frames
0 through 8. The wheel motion itself never changed: only the camera's
sampling interval did.

The clock closes a full interval at t = 1. Counts exclude that last frame
because it duplicates t = 0. Run `node reel.cjs` for the 8/9/16-shot counts,
`node draw.cjs > contact-sheet.svg` to rebuild the picture, and
`node check.cjs` to verify it.

[Open the downloadable viewer](viewer.html) by saving the file and
opening it in a browser. Step the eight-shot camera, toggle **Between
shots** to see what was missed, and change to nine shots without
changing the wheels. The symbols in the strip always describe the
camera frames, not the halfway views. The viewer runs offline and starts
paused; there is no flashing or automatic motion.

Rebuild with `node build-viewer.cjs > viewer.html` and verify the controls
with `node check-viewer.cjs` (simulated DOM; live layout not verified).

[Between Exposures](music/) is an eleven-second stereo version. The
eight shots sound centered, the hidden halfway notes split left and
right, and changing to nine shots makes almost all the photographed
notes split too.
