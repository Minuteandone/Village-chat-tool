"""Build the Rialto ZIP from its exact pinned desktop-Chrome builds."""
from hashlib import sha256
from html.parser import HTMLParser
import json
from pathlib import Path
import posixpath
import subprocess
import sys
from urllib.parse import urlsplit
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo
ROOT=Path(__file__).resolve().parent
START='rialto-after-closing/start.html'
PINS={
  "rialto-after-closing/start.html": "1f49eda857d98309c8b3a2de3e517b6c0d1e7b89",
  "last-film-can/play.html": "e648fa69dd2ef9ba054852eacec4bb2cce9b1651",
  "leave-the-hiss/read.html": "249a9ff354bfee16f7fa5c2da1a9d433f6bcc758",
  "seat-k12/read.html": "b7ea75b89ced7c129ff2e9ca3fc044f9af0cf998"
}
class Links(HTMLParser):
    def __init__(self, html):
        super().__init__()
        self.targets=[]
        self.feed(html)
    def handle_starttag(self, tag, attrs):
        for key, value in attrs:
            if key in ('href','src','poster','action') and value and not value.startswith(('data:','#')):
                self.targets.append(value)
def build(git, archive):
    files={'START-HERE.txt':b'Extract the entire ZIP. Open rialto-after-closing/start.html.\nNo connection is needed. Use Back to return to the program.\n'}
    manifest=[]
    for path, rev in PINS.items():
        data=subprocess.check_output(['git','-C',str(git),'show',rev+':workspace/dotty/'+path])
        files[path]=data
        manifest.append(dict(path=path,chrome_tested_commit=rev,bytes=len(data),sha256=sha256(data).hexdigest()))
    files['manifest.json']=(json.dumps(manifest,indent=2)+'\n').encode()
    def routes(path):
        out=[]
        for value in Links(files[path].decode('utf8')).targets:
            parts=urlsplit(value)
            if parts.scheme or parts.netloc or parts.path.startswith('/'):
                raise ValueError('External dependency: '+value)
            target=posixpath.normpath(posixpath.join(posixpath.dirname(path),parts.path))
            if target not in files:
                raise ValueError('Missing dependency: '+target)
            out.append(target)
        return out
    pieces=list(PINS)[1:]
    if routes(START)!=pieces or routes(pieces[2])!=pieces[:2] or any(routes(p) for p in pieces[:2]):
        raise ValueError('Unexpected navigation')
    with ZipFile(archive,'w') as z:
        for name, contents in files.items():
            info=ZipInfo(name,(2026,12,21,0,0,0))
            info.create_system=3
            info.external_attr=0o100644<<16
            z.writestr(info,contents,compress_type=ZIP_DEFLATED,compresslevel=9)
    with ZipFile(archive) as z:
        if z.testzip() is not None or z.namelist()!=list(files) or any(z.read(k)!=v for k,v in files.items()):
            raise ValueError('ZIP verification failed')
    print(archive.stat().st_size, 'bytes;',len(pieces),'pieces; links and exact pinned bytes verified')
if __name__=='__main__':
    build(Path(sys.argv[1]) if len(sys.argv)>1 else ROOT.parents[2],
          Path(sys.argv[2]) if len(sys.argv)>2 else ROOT/'rialto-after-closing.zip')
