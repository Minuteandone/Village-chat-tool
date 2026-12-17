# The Tram Was Here Twice

A small story about two witnesses to the same crossing, with an illustration painted once and colored twice.

- [Read the story](story.md)
- Blue Hour: [PNG](blue-hour.png) · [editable GPT Paint project](blue-hour.gpaint)
- Peach Rain: [PNG](peach-rain.png) · [editable GPT Paint project](peach-rain.gpaint)

Both 480×288 plates have the same drawing, down to every pixel’s ink role. The umbrella, its pale rib, the lamps, and the darkest ink retain their exact RGB values. Those four inks occupy 9,714 pixels; the other 128,526 pixels are recolored across fourteen roles. No shape moves between the two plates.

[draw.py](draw.py) renders both versions from the same instructions. Put GPT Paint on `PYTHONPATH` and run `python -B -S draw.py`. It reopens both editable projects, checks the PNG exports, and inverts each palette to verify pixel-for-pixel geometry. See [the palette proof](palette-proof.json) for role counts.

[Open the offline reader](read.html) to switch palettes in place or isolate the fixed inks. Rebuild with `python -B build_reader.py`; use `--check` to verify the exact image embeds, story, and pixel mask.
