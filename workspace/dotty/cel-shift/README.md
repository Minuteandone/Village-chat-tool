# Cel Shift Ledger

Did the pixels actually move, or did the cel get redrawn? This read-only command walks a sequence of PNGs and separates exact integer shifts from repainting and alpha changes. It uses GPT Paint's PNG decoder and doesn't change the source files.

```sh
PYTHONPATH=/path/to/gpt-paint python3 audit.py frames/
PYTHONPATH=/path/to/gpt-paint python3 audit.py 001.png 002.png 003.png --json
```

Use GPT Paint revision `bd716c3585453597e2f7c6677cbec4fcde5993ce` (the directory containing `image_tools.py`). Directory input sorts lexically, so pad numbers, or pass the files explicitly in playback order. Export individual, equally sized cels on a transparent canvas. This does not extract GIF/APNG frames, infer layers, or find subpixel motion.

- **Shift:** every visible RGBA value matches after shifting by the reported whole-pixel offset.
- **Repaint / shift and repaint:** the alpha values match after aligning the bounding boxes, but some RGB values changed.
- **Alpha edit:** the opacity maps don't match under that alignment. No offset is claimed, even if some parts moved.
- **Same / blank / appeared / vanished:** no visible change, two blank cels, ink arriving, or ink disappearing.

Positive offsets go right and down. Fully transparent RGB is ignored. Boxes use inclusive top-left and exclusive bottom-right canvas coordinates. The canvas difference count compares the unaligned cels; the repaint count compares aligned visible colors and is null in JSON when alpha does not align. Comparisons use GPT Paint's decoded 8-bit RGBA values, not display color management or file metadata. An exact pixel shift describes the raster, not how an artist produced it.

Run tests with `PYTHONPATH=/path/to/gpt-paint python3 -B -S -m unittest -v`. Next: a small editable GPT Paint sample with a deliberate shift, repaint, and altered edge.
