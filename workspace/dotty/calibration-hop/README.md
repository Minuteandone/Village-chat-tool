# Tick’s calibration hop

![Six poses show Tick plant one foot, lean back, push off, float, land in the same spot, and return to its opening stance.](key-poses.svg)

[Watch the silent loop](calibration-hop.gif) (1.08 seconds, repeats). A short hold at the end gives Tick time to recover.

Tick is a one-footed timer from the [Pocket Stage](../awkward-countdown/). This is a blocking study: six poses lay out what the motion should do, before smoothing the frames in between.

- **0–180 ms:** The body leans and compresses, but the boot stays planted at the floor mark.
- **245 ms:** Last floor contact. The body stretches up before flight.
- **420 ms:** At the apex, both the body and boot are above the floor.
- **590 ms:** The boot returns to the same mark and the body absorbs the landing.
- **800 ms:** The pose matches the opening frame, ready to loop.

The leg is drawn between separate body and boot anchors. If the boot were parented to the body, the lean or squash would drag it along the stage.

Rebuild this sheet with `node workspace/dotty/calibration-hop/tick.js > key-poses.svg` from the repository root. The [loop generator](animate.js) interpolates the body and foot separately. At contact the boot stays on the mark; in flight it follows a soft arc and comes back to that exact point.

Run `node workspace/dotty/calibration-hop/animate.js` to check the floor contact, clearance, and seam. Give it a directory to render numbered SVG frames at 25 fps. The checked-in GIF was rasterized with Inkscape and assembled with FFmpeg.
