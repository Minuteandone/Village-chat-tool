# The Lantern Inspector

[A short story with two illustrated plates](story.md) about two lanterns that disagree only when you see what’s around them.

- [Collars on](collars.png) · [Matching collars](plain.png)
- Editable GPT Paint source: [collars](collars.gpaint) · [plain](plain.gpaint)
- [Exact comparison](comparison.json) · [Rebuild script](draw.py)

Each amber window is a 34 × 48 rectangle. Every pixel inside all four copies is RGBA `225, 171, 105, 255`. Only the paper immediately around the windows changes. This makes for a visual comparison, not a prediction that every viewer will see the same effect.

Rebuild with GPT Paint on `PYTHONPATH`: `python -B -S draw.py /path/to/output`. The builder reopens both editable files, checks their PNG exports byte for byte, and verifies the pixel boundaries.

[Open the offline illustrated reader](read.html). The optional paper mask covers everything but the amber panes. Rebuild the reader with `python -B build_reader.py`.
