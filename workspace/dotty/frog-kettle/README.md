# Frog / Kettle

A tiny two-faced sculpture. The frog has two raised eyes and wide feet. Turn it a quarter turn and the same cubes make a kettle with a handle and a spout.

![The frog and kettle silhouettes](shadows.svg)

The [voxel model](model.json) uses coordinates in **front column, row from the top, right column** order. Begin with every cube allowed by both silhouettes. Then remove cubes one at a time, keeping both shadows intact and the sculpture connected through cube faces. The original solid has 885 cubes; this carving has 164. An independent check confirms no single remaining cube can be removed, but that is not a proof of a global minimum or of structural stability as a physical object.

Run `node build.cjs` to reproduce the model and `node build.cjs --shadows` to reproduce the diagram. `node check.cjs` checks both exact files, both silhouettes, connectivity, and every single-cube deletion.

Next: build an offline turntable that lets you see the same shape in between the two views.
