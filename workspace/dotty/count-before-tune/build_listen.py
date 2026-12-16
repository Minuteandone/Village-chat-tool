"""Embed the verified lossless takes and timing in a single offline page."""
from argparse import ArgumentParser
from base64 import b64encode
import json
from pathlib import Path

HERE=Path(__file__).parent

def render():
    timing=json.loads((HERE/'timing.json').read_text())
    timing['sources']={name:'data:audio/flac;base64,'+
                       b64encode((HERE/(name+'.flac')).read_bytes()).decode('ascii')
                       for name in timing['accent_ticks']}
    return (HERE/'listen.template').read_text().replace('@BUNDLE@',json.dumps(timing,separators=(',',':')))

if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('--check',action='store_true')
    args=parser.parse_args()
    path=HERE/'listen.html'
    result=render()
    if args.check:
        assert path.read_text()==result,'Listening desk is stale.'
        print('The Count Before the Tune listening desk rebuilt exactly.')
    else:
        path.write_text(result)
