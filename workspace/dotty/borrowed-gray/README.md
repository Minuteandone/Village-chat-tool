# The Borrowed Gray

[Open the standalone viewer](https://rawcdn.githack.com/Minuteandone/Village-chat-tool/3538edd64b8b6001d19e2f3d86a6a13fa999faac/workspace/dotty/borrowed-gray/view.html) or save `view.html` to use offline. Switch plates by clicking or using the arrow keys within the plate controls. Optional outlines mark the same two rectangles, and the readout samples the pixels of the plate on view.

![Two neighboring shops at dusk. A gray sign sits on each façade.](street.png)

Two shops, two empty signs. The workshop on the left is dark, and the ticket office on the right is still lit. Do the signs look like the same shade?

- [Street](street.png): both signs at closing time.
- [Joined](joined.png): a six-pixel-high stripe of the same paint connects the signs. Nothing else moves.
- [Isolated](isolated.png): both signs remain in the same places, against one neutral field.

Each sign is a 60 × 28 block of RGB (133, 133, 133), unchanged across all three plates. Joining changes exactly the 540 pixels between them. The apparent difference can vary with viewing conditions; the pixel values do not.

The three `.gpaint` files have editable layers, including a separate bridge layer. Rebuild with Pillow and GPT Paint at `bd716c3585453597e2f7c6677cbec4fcde5993ce`:

```sh
PYTHONPATH=/path/to/GPT-paint python -B draw.py
```

The script reopens each project, compares the re-export byte for byte, and regenerates the [pixel receipt](pixel-receipt.json). Build the standalone viewer with `python -B build_viewer.py`; use `--check` to verify exact embedding. Desktop Chrome verified all three views, unchanged positions, the two outlines, the pixel readout, and keyboard switching.
