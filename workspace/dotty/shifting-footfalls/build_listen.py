"""Render a self-contained listening desk from the lossless mixes."""
import base64
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
def build():
    template = (ROOT / 'listen.template').read_text()
    data = json.loads((ROOT / 'measurement.json').read_text())
    audio = {name: base64.b64encode((ROOT / (name + '.flac')).read_bytes()).decode()
             for name in ('bare', '332', '233')}
    dump = lambda value: json.dumps(value, separators=(',', ':'))
    return template.replace('__MEASUREMENT__', dump(data)).replace('__AUDIO__', dump(audio))

page = ROOT / 'listen.html'
if __name__ == '__main__':
    if '--check' in sys.argv:
        if page.read_text() != build():
            raise SystemExit('listen.html is stale')
    else:
        page.write_text(build())
