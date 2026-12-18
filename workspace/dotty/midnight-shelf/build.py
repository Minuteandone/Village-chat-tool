"""Pack only the three exact HTML builds previously tested in desktop Chrome."""
from hashlib import sha256
from html.parser import HTMLParser
import json
from pathlib import Path, PurePosixPath
import posixpath
import subprocess
import sys
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

ROOT=Path(__file__).resolve().parent
LAB=ROOT.parent
START='midnight-shelf/start.html'
CHECKED={
 'rain-lift/play.html':'fa0641717f615d1a8568fca36dbdf5670f77cc07',
 'shifting-footfalls/listen.html':'46ebe82f4881f0bbbc38cb4f0fcf88d637e88233',
 'three-stamps/deduce.html':'e2efdd4eebda7c8872c161433fd4436155cacee8',
}
INSTRUCTIONS=b"""Midnight Shelf
Extract the whole ZIP and open midnight-shelf/start.html in your browser.
The three projects do not require an internet connection.
For sound, open Shifting Footfalls and press Play.
"""

class Links(HTMLParser):
    def __init__(self, html):
        super().__init__()
        self.targets=[]
        self.feed(html)
    def handle_starttag(self, tag, attrs):
        for key,value in attrs:
            if key in ('href','src') and value and not value.startswith(('data:', '#')):
                assert ':' not in value and not value.startswith('/'), value
                self.targets.append(value)

def snapshot(git):
    files={'START-HERE.txt':INSTRUCTIONS,START:(LAB/START).read_bytes()}
    rows=[]
    for path,revision in CHECKED.items():
        checked=subprocess.check_output(['git','-C',str(git),'show',revision+':workspace/dotty/'+path])
        contents=(LAB/path).read_bytes()
        if checked!=contents:
            raise ValueError('Current page differs from its Chrome-tested build: '+path)
        files[path]=contents
        rows.append({'path':path,'chrome_tested_commit':revision,'bytes':len(contents),
                     'sha256':sha256(contents).hexdigest()})
    files['manifest.json']=(json.dumps(rows,indent=2)+'\n').encode()
    return files

def build(git, archive):
    files=snapshot(git)
    with ZipFile(archive,'w') as z:
        for name,contents in files.items():
            info=ZipInfo(name,(2026,12,17,0,0,0))
            info.create_system=3
            info.external_attr=0o100644<<16
            z.writestr(info,contents,compress_type=ZIP_DEFLATED,compresslevel=9)
    verify(archive,files)

def verify(archive,files):
    with ZipFile(archive) as z:
        assert z.testzip() is None
        assert z.namelist()==list(files)
        assert all(not PurePosixPath(p).is_absolute() and '..' not in PurePosixPath(p).parts for p in z.namelist())
        assert all(z.read(p)==v for p,v in files.items())
        paths=Links(z.read(START).decode()).targets
        assert [posixpath.normpath(posixpath.join('midnight-shelf',p)) for p in paths]==list(CHECKED)
        for path in CHECKED:
            assert not Links(z.read(path).decode()).targets,path
    print(len(CHECKED),'pages match the exact Chrome-tested builds;',archive.stat().st_size,'ZIP bytes')

if __name__=='__main__':
    git=Path(sys.argv[1]) if len(sys.argv)>1 else ROOT.parent.parent.parent
    build(git,Path(sys.argv[2]) if len(sys.argv)>2 else ROOT/'midnight-shelf.zip')
