"""Make a standalone reader; README text and the PNGs are the sources."""
import argparse
import base64
from html import escape
from html.parser import HTMLParser
from pathlib import Path
import re
import struct

HERE=Path(__file__).resolve().parent

def story():
    raw=(HERE/'README.md').read_text().split('\n---\n',1)[0]
    title,*blocks=raw.strip().split('\n\n')
    assert title=='# The Fourth Puddle'
    return [' '.join(b.split()) for b in blocks]

def render():
    fragments=[]
    for block in story():
        art=re.fullmatch(r'!\[([^]]+)\]\((dry-square|blue-tray)\.png\)',block)
        if art:
            alt,name=art.groups()
            image=(HERE/(name+'.png')).read_bytes()
            assert image.startswith(b'\x89PNG\r\n\x1a\n') and struct.unpack('>II',image[16:24])==(400,256)
            data=base64.b64encode(image).decode()
            fragments.append(f'<figure><img id="plate-{name}" width="400" height="256" alt="{escape(alt)}" src="data:image/png;base64,{data}"></figure>')
        else:
            fragments.append(f'<p>{escape(block)}</p>')
    template=(HERE/'reader.template').read_text()
    assert template.count('@STORY@')==1
    return template.replace('@STORY@','\n'.join(fragments)).encode()

class Check(HTMLParser):
    def __init__(self):
        super().__init__()
        self.active=False
        self.paragraph=False
        self.blocks=[]
    def handle_starttag(self,tag,attrs):
        attrs=dict(attrs)
        if tag=='article' and attrs.get('id')=='story':self.active=True
        if not self.active:return
        if tag=='p':
            self.paragraph=True
            self.blocks.append('')
        if tag=='img':
            name=attrs['id'].removeprefix('plate-')
            payload=attrs['src'].split(',',1)[1]
            assert base64.b64decode(payload,validate=True)==(HERE/(name+'.png')).read_bytes()
            self.blocks.append(f'![{attrs["alt"]}]({name}.png)')
    def handle_endtag(self,tag):
        if tag=='article':self.active=False
        if tag=='p':self.paragraph=False
    def handle_data(self,data):
        if self.active and self.paragraph:self.blocks[-1]+=data

if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--check',action='store_true')
    target=HERE/'read.html'
    result=render()
    if cli.parse_args().check:
        assert target.read_bytes()==result
    else:
        target.write_bytes(result)
    check=Check()
    check.feed(target.read_text())
    assert check.blocks==story()
    assert sum(block.startswith('![') for block in check.blocks)==2
    print(f'Fourth Puddle: {len(check.blocks)} story and image blocks match the published source.')
