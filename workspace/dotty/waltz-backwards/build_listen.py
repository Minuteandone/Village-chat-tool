"""Build the self-contained listening desk from the three lossless masters."""
import argparse
import base64
import hashlib
import json
import math
from pathlib import Path
import struct
import subprocess

root=Path(__file__).resolve().parent
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--check',action='store_true')
args=parser.parse_args()
html=(root/'listen.template').read_text()
meta=json.loads((root/'measurement.json').read_text())
plots={}
for key, name in [('FORWARD','forward'),('NOTES','notes-backwards'),('AUDIO','audio-backwards')]:
    flac=root/(name+'.flac')
    pcm=subprocess.check_output(['ffmpeg','-v','error','-i',str(flac),'-f','s16le','-'])
    assert len(pcm)==480000 and hashlib.sha256(pcm).hexdigest()==meta['sha256_pcm16'][name]
    html=html.replace('__'+key+'__',base64.b64encode(flac.read_bytes()).decode('ascii'))
    if key!='FORWARD':
        assert hashlib.sha256(pcm).hexdigest()==meta['sha256_pcm16'][name]
        frames=list(struct.iter_unpack('<hh',pcm[:32000]))
        assert len(frames)==8000
        plots[key]=[math.sqrt(sum(l*l+r*r for l,r in frames[i:i+80])/160)
                    for i in range(0,8000,80)]
peak=max(max(values) for values in plots.values())
for key,values in plots.items():
    coordinates=' '.join(f'{32+(i+.5)*4.72:.2f},{148-134*v/peak:.2f}' for i,v in enumerate(values))
    html=html.replace('__'+key+'_PLOT__',coordinates)
target=root/'listen.html'
if args.check:
    assert target.read_bytes()==html.encode()
else:
    target.write_text(html)
print('Verified 3 PCM sources and 200 measured envelope points.')
