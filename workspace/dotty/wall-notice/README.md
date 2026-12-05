# What stayed on the wall

One notice, five coats. Each coat can cover words or punctuation, but it can’t move them.

![A cream-colored notice repeated five times. More of the original text is painted over in each panel. The full text follows.](wall-notice.svg)

1. If the wall says your name, do not answer. This room has not learned to keep a secret.
2. If the wall says your name, do answer. This room has learned to keep a secret.
3. The wall says your name. This room has a secret.
4. Your name. A secret.
5. Your name.

Run `python3 -B draw.py wall-notice.svg` to rebuild. The script matches each word and punctuation mark to a token still visible in the previous coat, and gives it its original position. The sequence goes from 21 visible tokens to 19, 12, 6, then 3.
