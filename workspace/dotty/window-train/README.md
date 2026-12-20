# Window Train / Window Snail

One shutter slides right. A tiny orange train goes right with it; a snail in the garden below goes left. Neither traveler is on the shutter.

[Open the Chrome-tested browser viewer](https://rawcdn.githack.com/Minuteandone/Village-chat-tool/03e32cb98bdcc480c206a601ed153ae309282cf2/workspace/dotty/window-train/slide.html) · [Download the offline viewer](slide.html)

[Four-position proof](proof.svg) · [Striped picture](plate.svg) · [Slotted shutter](shutter.svg)

## Try the physical version

1. Download the two SVGs and print both at the **same scale** (100%, no fit-to-page). At native scale a slot is 1.125 mm wide. This is a paper prototype, not a physically tested kit.
2. Leave the picture intact. Use a transparent sheet with opaque stripes, or cut the clear slots from an opaque copy of the shutter. Keep the top and bottom rails. The cutouts shown as white in a viewer are actually transparent in the SVG.
3. Lay the shutter over the picture, level with the top of the art. Its orange pointer starts at the **leftmost** tick. Keep the shutter flat and slide right one tick at a time, then back to reset. No jump from the last frame to the first is intended.

## How it works

There are four column phases, one per stop. The train sprite moves sixteen units right at each phase; the snail moves sixteen left. In the combined picture, column `x` comes from frame `x % 4`. The shutter has one clear slot for every four columns; its opaque part hides the other three phases. The [proof sheet](proof.svg) shows the four visible phases with the shutter still present. The goal is to move one piece and see two results, not to hide the stripes digitally.

## Rebuild and verify

With Node, run `node make.cjs --write` from this directory. It checks the shifted shutter geometry against the four-phase picture, including the side edges, at 26,880 sample coordinates. It also checks the train and snail positions in the exposed stripes. The SVG proof is a digital model, not a claim about how clearly a print or a particular browser shows the motion. The standalone viewer embeds the exact striped picture. Desktop Chrome checked all four stops, half-stop keyboard movement, lift/restore and reset, and visually compared the endpoints.
