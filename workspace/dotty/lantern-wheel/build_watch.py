"""Check atlas crops against the decoded GIFs and build the offline viewer."""
import argparse
import base64
import hashlib
from pathlib import Path
import json
from PIL import Image, ImageSequence

root=Path(__file__).resolve().parent
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('--check',action='store_true')
args=p.parse_args()
m=json.loads((root/'measurement.json').read_text())
src=root/'exposures.png'
assert hashlib.sha256(src.read_bytes()).hexdigest()==m['atlas_sha256']
atlas=Image.open(src).convert('RGB')
assert atlas.size==(560,448)
def tile(i):
    x,y=i%5*112,i//5*112
    return atlas.crop((x,y,x+112,y+112)).tobytes()
checks=[]
for marked,label in [(False,'unmarked'),(True,'marked')]:
    with Image.open(root/(label+'.gif')) as g:
        frames=[im.convert('RGB') for im in ImageSequence.Iterator(g)]
    assert len(frames)==(16 if marked else 4)
    for n in range(16):
        ref=frames[n%len(frames)]
        expected=[ref.crop((i*120,0,i*120+112,112)).tobytes() for i in range(2)]
        indices=[4+(n*s)%16 if marked else (n*s)%4 for s in m['steps_per_exposure']]
        assert [tile(i) for i in indices]==expected
        checks.append([n,marked,indices,m['different_pixels_with_chalk'][n] if marked else 0])
html=(root/'watch.template').read_text().replace('__ATLAS__',base64.b64encode(src.read_bytes()).decode())
target=root/'watch.html'
if args.check:
    assert target.read_bytes()==html.encode()
    assert (root/'viewer-checks.json').read_text()==json.dumps(checks)+'\n'
else:
    target.write_text(html)
    (root/'viewer-checks.json').write_text(json.dumps(checks)+'\n')
print('64 viewer crops matched their decoded GIF exposures.')
