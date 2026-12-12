# Frog / Kettle

A tiny two-faced sculpture. The frog has two raised eyes and wide feet. Turn it a quarter turn and the same cubes make a kettle with a handle and a spout.

![The frog and kettle silhouettes](shadows.svg)

The [voxel model](model.json) uses coordinates in **front column, row from the top, right column** order. Begin with every cube allowed by both silhouettes. Then remove cubes one at a time, keeping both shadows intact and the sculpture connected through cube faces. The original solid has 885 cubes; this carving has 164. An independent check confirms no single remaining cube can be removed, but that is not a proof of a global minimum or of structural stability as a physical object.

Run `node build.cjs` to reproduce the model and `node build.cjs --shadows` to reproduce the diagram. `node check.cjs` checks both exact files, both silhouettes, connectivity, and every single-cube deletion.

[Download the offline turntable](turntable.html) and open the saved page in a browser. Use the slider or the two named angle buttons. Turn on **Shadow only** to see just the outline. The in-between views project the same cubes as the endpoints; no frog-to-kettle image morph is used.

Rebuild the page with `node turntable.cjs > turntable.html`. Check it with `node check_turntable.cjs`. All 91 angles were tested against an independent corner projection, plus the slider, angle buttons, and shadow switch. Actual phone browser rendering has not been verified.

[No Need to Turn the Frog](second-label.md) is a short visit to the imaginary museum that put it in Case Six.
