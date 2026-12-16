# Lantern Phase

Move this lantern one pixel. Does its gold pattern travel with it, or does it have to line up with the screen again?

[Editable GPT Paint original](lantern.gpaint) · [Grayscale light map](lantern-gray.png) · [All sixteen phase counts](phases.json)

| Image | What it shows |
| --- | --- |
| [At the origin](at-origin.png) | The source light sampled against a repeating 4×4 threshold grid. |
| [One pixel right](one-pixel-right.png) | The same light measured one pixel over on that fixed grid. The image is cropped back to the same local bounds, so you can compare the texture without the shift. |
| [Difference](difference.png) | Pink marks the 632 pixels that changed their on/off state. |

The grid turns each gray value into either gold or dark. If you dither first and move the result, the gold pixels move with the lantern. If you move the grayscale lantern first and dither against the fixed grid, its brightness values stay the same but the local on/off pattern can change. A shift by a multiple of four on both axes returns this lantern to its starting pattern.

Run `python study.py OUT_DIRECTORY` with GPT Paint on `PYTHONPATH`. The builder reopens the layered source, checks every exported PNG, and compares all pixels at 225 positions against an independently assembled threshold grid. The current plates show the two placements at the same local coordinates; [open the interactive motion viewer](motion.html) to compare both placements yourself. In the viewer, use the pixel loupe to compare the exact brightness with the two thresholds.
