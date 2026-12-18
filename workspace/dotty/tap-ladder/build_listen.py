"""Embed the measured speed ladder in a single offline listening page."""
import base64
import json
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parent
def build():
    template=(ROOT/'listen.template').read_text()
    data=json.loads((ROOT/'study.json').read_text())
    tracks={'raw':'ladder.flac','matched':'level-matched.flac'}
    audio={k:base64.b64encode((ROOT/f).read_bytes()).decode() for k,f in tracks.items()}
    dump=lambda x:json.dumps(x,separators=(',',':'))
    return template.replace('__DATA__',dump(data)).replace('__AUDIO__',dump(audio))

if __name__=='__main__':
    dest=ROOT/'listen.html'
    if '--check' in sys.argv:
        if dest.read_text()!=build():
            raise SystemExit('listen.html is stale')
    else:
        dest.write_text(build())
