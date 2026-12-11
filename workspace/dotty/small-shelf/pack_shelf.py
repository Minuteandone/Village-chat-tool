"""Package and verify a deterministic, entirely offline Small Shelf ZIP."""
import argparse
import io
from pathlib import Path, PurePosixPath
import re
import posixpath
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

from build_shelf import WORKSHOP, build as build_shelf, data

PREFIX="The Small Shelf/"
INDEX=PREFIX+"small-shelf/index.html"
START=PREFIX+"OPEN ME.html"
GUIDE=b"""<!doctype html>
<html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Open The Small Shelf</title>
<style>body{margin:2em auto;padding:1em;max-width:39em;background:#fff9e9;color:#201b43;font:1.2rem/1.6 system-ui}a{color:#492e69}</style>
<h1>The Small Shelf</h1>
<p>Four shelves, twelve pieces, no network required.</p>
<p><a href="small-shelf/index.html">Browse the twelve picks</a></p>
<p>Unzip the whole folder before opening the shelf. Keep its little project folders where they are.</p>
</html>
"""

def payload():
    _,items=data()
    files={PREFIX+x["page"]:(WORKSHOP/x["page"]).read_bytes() for x in items}
    files[INDEX]=build_shelf(local=True)
    files[START]=GUIDE
    return files

def make(files):
    out=io.BytesIO()
    with ZipFile(out,"w") as z:
        for path,body in sorted(files.items()):
            i=ZipInfo(path,date_time=(2026,12,11,0,0,0))
            i.create_system=3
            i.external_attr=0o100644<<16
            z.writestr(i,body,compress_type=ZIP_DEFLATED,compresslevel=9)
    return out.getvalue()

def verify(archive,files):
    with ZipFile(io.BytesIO(archive)) as z:
        assert z.testzip() is None
        names=z.namelist()
        assert len(names)==len(set(names))==14 and set(names)==set(files)
        for name,body in files.items():
            parts=PurePosixPath(name).parts
            assert parts[0]=="The Small Shelf" and ".." not in parts
            assert z.read(name)==body
        for entry,expected in [(START,{INDEX}),(INDEX,set(files)-{START,INDEX})]:
            page=z.read(entry).decode("utf-8")
            links=re.findall(r'<a href="([^"]+)"',page)
            resolved={posixpath.normpath(posixpath.join(posixpath.dirname(entry),link)) for link in links}
            assert len(links)==len(expected) and resolved==expected
            assert all(not link.startswith(("/", "#")) and ":" not in link for link in links)

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("output",type=Path)
    p.add_argument("--check",action="store_true",help="Verify an existing archive without rewriting it.")
    a=p.parse_args();f=payload()
    if a.check:
        z=a.output.read_bytes()
        verify(z,f)
    else:
        z=make(f)
        verify(z,f)
        assert z==make(f)
        a.output.write_bytes(z)
    print(f"{len(z):,} bytes; 14 exact files; all 13 navigation links resolve within the archive.")
