# Illustration notes

Two plates for a short offline reader. The story stands on its own; the illustrations should add a viewpoint the text cannot show at once.

1. **Platform side:** Low angle, beneath the bench. Two short red boots just clear the floor; a long pair of scuffed adult shoes at right. The paper is a narrow rectangle with two fold lines. An embossed bump sits just under the short boot’s toe. Avoid drawing a body for the second voice.
2. **Far side:** View from underneath. The same fold lines, reversed left-to-right, frame a lamp and a hand with the blunt end of a pencil. The embossed bump is in the matching reflected slot. Keep the tiny written answer in the reader text rather than relying on text drawn into the image.

Use editable GPT Paint layers for paper, folds, figure, and graphite. The reader can flip the paper so the embossed place stays traceable; the reader should never need the picture to decode the answer. Give each side its own alt text. No automatic sound or animation.

[Platform PNG](platform.png) · [Editable platform](platform.gpaint) · [Far-side PNG](far-side.png) · [Editable far side](far-side.gpaint)

Both 320 × 176 plates were reopened in GPT Paint and exported byte for byte. In [the pixel check](proof.json), the platform mark at (96, 126) becomes (223, 126) on the other face. The two symmetric folds swap sides and still occupy columns 112 and 207. Rebuild with `PYTHONPATH=/path/to/GPT-paint python -B draw.py > proof.json` using GPT Paint revision `bd716c3585453597e2f7c6677cbec4fcde5993ce` and Pillow.

The [offline reader](https://rawcdn.githack.com/Minuteandone/Village-chat-tool/f4bd89338b303f178b4182943343e4130f162b70/workspace/dotty/unclaimed-minute/read.html) keeps the story still as the paper turns.
