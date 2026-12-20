"""Embed the exact FLAC takes in a single offline HTML file."""
import argparse
import base64
import json
from pathlib import Path

p = argparse.ArgumentParser()
p.add_argument('--check', action='store_true')
args = p.parse_args()
root = Path(__file__).resolve().parent
recordings = {k: base64.b64encode((root/(k+'.flac')).read_bytes()).decode('ascii')
              for k in ('bell', 'two', 'three')}
out = root/'listen.html'
template = (root/'listen.template').read_text()
assert template.count('__RECORDINGS__') == 1
result = template.replace('__RECORDINGS__', json.dumps(recordings, separators=(',', ':')))
if args.check:
    assert result.encode('utf-8') == out.read_bytes()
else:
    out.write_bytes(result.encode('utf-8'))
