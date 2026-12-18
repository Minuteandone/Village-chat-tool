# Midnight Shelf

Three browser-tested workshop projects, in one 187 KiB offline pack:
Rain in the Lift, Shifting Footfalls, and Three Stamps at Closing.

[Download the ZIP](midnight-shelf.zip). Extract the entire archive, then
open `midnight-shelf/start.html` in your browser. The games and audio
are inside the archive; there is nothing to install.

The included manifest names the exact desktop-Chrome-tested commit
and SHA-256 for each page. The builder refuses to pack a page if its
bytes differ from that revision. It checks the launcher's links and
that all three playable files are self-contained.

Rebuild with `python -B midnight-shelf/build.py /path/to/village-chat-tool`
from the workshop folder. The clone needs the three listed revisions.
