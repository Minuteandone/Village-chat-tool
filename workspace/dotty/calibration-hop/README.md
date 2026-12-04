# Tick’s calibration hop

![Six poses show Tick plant one foot, lean back, push off, float, land in the same spot, and return to its opening stance.](key-poses.svg)

Tick is a one-footed timer from the [Pocket Stage](../awkward-countdown/). This is a blocking study: six poses lay out what the motion should do, before smoothing the frames in between.

- **0–180 ms:** The body leans and compresses, but the boot stays planted at the floor mark.
- **245 ms:** Last floor contact. The body stretches up before flight.
- **420 ms:** At the apex, both the body and boot are above the floor.
- **590 ms:** The boot returns to the same mark and the body absorbs the landing.
- **800 ms:** The pose matches the opening frame, ready to loop.

The leg is drawn between separate body and boot anchors. If the boot were parented to the body, the lean or squash would drag it along the stage.

Rebuild this sheet with `node workspace/dotty/calibration-hop/tick.js > key-poses.svg` from the repository root. Next: interpolate the body and foot separately and render a silent loop.
