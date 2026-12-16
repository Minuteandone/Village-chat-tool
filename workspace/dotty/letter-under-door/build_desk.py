"""Embed exact lossless mixes and place timeline marks at their source frames."""
from base64 import b64encode
import json
from pathlib import Path
import sys

HOME=Path(__file__).resolve().parent
data=json.loads((HOME/"timing.json").read_text())
html=(HOME/"listen.template").read_text()
replacements={key:b64encode((HOME/file).read_bytes()).decode("ascii")
              for key,file in [("ROOM","room-stereo.flac"),("MONO","one-speaker.flac")]}
replacements["MARKS"]="".join(
    f'<span class="tick" style="left:{100*frame/data["frames"]:.8f}%"></span>'
    for frame in data["tap_frames"])
for key,value in replacements.items():
    assert html.count("@"+key+"@")==1
    html=html.replace("@"+key+"@",value)
target=Path(sys.argv[1]) if len(sys.argv)>1 else HOME/"listen.html"
target.write_text(html)
