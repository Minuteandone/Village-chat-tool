"""Embed the exact three FLAC decodes in a standalone listening page."""
import base64
import gzip
import json
from pathlib import Path
import subprocess
import sys

MARK = "/*__PCM__*/[]"

def build(root):
    tones = []
    for name in ("reference", "missing", "higher"):
        pcm = subprocess.check_output(["ffmpeg", "-v", "error", "-i",
                                       str(root/(name+".flac")), "-f", "s16le", "-"])
        assert len(pcm) == 176000
        packed = gzip.compress(pcm, compresslevel=9, mtime=0)
        assert gzip.decompress(packed) == pcm
        tones.append(base64.b64encode(packed).decode("ascii"))
    template = (root/"listen.template").read_text()
    assert template.count(MARK) == 1
    return template.replace(MARK, json.dumps(tones,separators=(",",":")))

if __name__ == "__main__":
    root = Path(__file__).resolve().parent
    page = root/"listen.html"
    html = build(root)
    if "--check" in sys.argv[1:]:
        assert page.read_text() == html
        print("Embedded desk matches all three original FLAC decodes.")
    else:
        page.write_text(html)
