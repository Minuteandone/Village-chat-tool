# Sprite Anchor

Restore a group of trimmed sprite atlas frames as alternate layers in one editable GPT Paint project. The first layer is visible; toggle it off before making a variant visible. Every layer lands on the same registration point, even when its sheet placement, source canvas, trim, or packed orientation differs.

Give each frame explicitly in a small local JSON file. Arrange the original first, then list matching variants. The tool does not guess which sprites match, trace silhouettes, or infer a missing anchor.

```json
{
  "layers": [
    {
      "name": "Original",
      "sheet": "sheet.png",
      "rect": [10, 20, 12, 8],
      "rotation": "none",
      "source": [24, 20],
      "trim": [3, 5],
      "pivot": [9, 11]
    },
    {
      "name": "Variant",
      "sheet": "sheet.png",
      "rect": [50, 20, 10, 16],
      "rotation": "cw",
      "source": [28, 24],
      "trim": [5, 6],
      "pivot": [12, 13]
    }
  ]
}
```

- Coordinates start at the top left. The stored sheet rectangle is `[x, y, width, height]` in pixels.
- `rotation: "cw"` means the packer rotated the upright sprite clockwise. The tool undoes that rotation. For the example, the stored 10 × 16 rectangle becomes 16 × 10.
- `source` is the untrimmed canvas size. `trim` is the top-left position of the upright crop in that canvas. `pivot` is the shared attachment point measured from that canvas’s top left.

The tool aligns pivots, then uses the union of the original canvases so no layer is cut off. It copies RGBA bytes without resampling. The output records the common pivot and each restored crop rectangle.

```sh
PYTHONPATH=/path/to/gpt-paint python3 -B -S stack.py layout.json output-directory
PYTHONPATH=/path/to/gpt-paint python3 -B -S -m unittest -v
```

Paths to PNG sheets are relative to the manifest and must stay inside its directory. The output directory must be new. This tool writes `stack.gpaint` and `alignment.json`, and does not modify the input files. Four tests cover different source canvas sizes and pivots, 240 packed rotations, invalid inputs, and reopening the actual GPT Paint project.

## Three lanterns, one hook

[Packed atlas](sample/atlas.png) · [Frame manifest](sample/lanterns.json) · [Editable recovered stack](sample/registered/stack.gpaint) · [Alignment report](sample/registered/alignment.json)

These three original GPT Paint lanterns have different source canvases; the Sea Glass lantern is stored sideways. The hook is at **(49, 27)** in all three restored layers on a **106 × 100** canvas.

- [Brass](sample/view-0.png) is the original and starts visible.
- [Sea Glass](sample/view-1.png) hangs wider and slightly to the left.
- [Pennant](sample/view-2.png) hangs lower on the same hook.

If you align the trimmed crops by their top-left corners instead of using their pivots, the Sea Glass hook shifts nine pixels to the right of the Brass hook. The recovered stack leaves both where they belong.

Rebuild the example with `PYTHONPATH=/path/to/gpt-paint python3 -B -S draw_lanterns.py NEW_DIRECTORY`. The script compares the restored stack against the full upright drawings, pixel for pixel. Two independent builds produced byte-identical atlas and preview PNGs.

[Open the offline comparison](compare.html) to switch between matching hooks and matching trim corners. The optional mask marks added pixels, removed pixels, and changes where both sprites are visible. RGB in fully transparent pixels is ignored. All four masks were independently checked at every pixel.
