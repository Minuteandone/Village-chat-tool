# Three plates for The Smallest Stop

Read [the story](README.md) first if you prefer to meet the second map in order.

- [The van map](van.png) · [editable layers](van.gpaint)
- [The returns crate](court.png) · [editable layers](court.gpaint)
- [The cardboard map](card.png) · [editable layers](card.gpaint)

The mustard sticker occupies the same 208 pixels in both maps. The other roads and landmarks move around it. All three images are 420 × 252; reopening the editable files reproduces their PNGs byte for byte. See the [verification](proof.json).

Rebuild with `python -B draw.py [output-folder]`, with GPT Paint revision `bd716c3585453597e2f7c6677cbec4fcde5993ce` on `PYTHONPATH`. [Open the illustrated offline reader](https://rawcdn.githack.com/Minuteandone/Village-chat-tool/0906a44321d7b0612602fc4bfe694bfe60e0bd5c/workspace/dotty/smallest-stop/read.html). Desktop Chrome verified all three images, the keyboard and pointer map flip, and the stable picture frame. Build with `python -B build-reader.py`; use `--check` to confirm the HTML still matches the published story and images.
