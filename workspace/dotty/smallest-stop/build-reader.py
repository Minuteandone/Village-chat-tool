"""Build and independently check a self-contained story reader."""
from argparse import ArgumentParser
from base64 import b64decode, b64encode
from html import escape
from html.parser import HTMLParser
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent
ALT = {
    'van':'A hand pauses beside a mustard sticker on a paper route map.',
    'court':'A brass bicycle bell in a teal returns crate near a folding chair and a drain.',
    'card':'A crayon path crosses a cardboard map from a doorstep past a chair and drain to a shelf.',
}
CAPTIONS = {'van':'Route paper on the side of the van.', 'court':'The folding chair at Candle Court.',
            'card':'The new map at number twelve.'}

def figure(name, id_=''):
    src = 'data:image/png;base64,' + b64encode((ROOT/(name+'.png')).read_bytes()).decode('ascii')
    id_attr = ' id="'+id_+'"' if id_ else ''
    return '<figure'+id_attr+'><img width="420" height="252" src="'+src+'" alt="'+escape(ALT[name])+'"><figcaption>'+escape(CAPTIONS[name])+'</figcaption></figure>'

def story_blocks():
    raw = (ROOT/'README.md').read_text().strip()
    assert raw.startswith('# The Smallest Stop\n\n')
    scenes = re.split(r'^## ',raw,flags=re.M)[1:]
    assert len(scenes)==4
    for scene in scenes:
        title, *ps = scene.strip().split('\n\n')
        assert title and all(p.strip() for p in ps)
        yield title, ps

def render():
    sections = []
    for i,(title,ps) in enumerate(story_blocks()):
        name = {0:'van',1:'court',3:'card'}.get(i)
        content = ['<h2>'+escape(title)+'</h2>']
        if name and name!='card':
            content.append(figure(name))
        content.extend('<p>'+escape(p)+'</p>' for p in ps)
        if name=='card':
            content.append(figure(name))
        sections.append('<section>\n'+'\n'.join(content)+'\n</section>')
    out=(ROOT/'read.template').read_text()
    for a,b in [('__STORY__','\n'.join(sections)),('__VAN__',figure('van','comp-van')),
                ('__CARD__',figure('card','comp-card'))]:
        assert out.count(a)==1
        out=out.replace(a,b)
    return out

class Check(HTMLParser):
    def __init__(self):
        super().__init__()
        self.article = False
        self.collect = False
        self.words = []
        self.imgs = []
    def handle_starttag(self,tag,attrs):
        if tag=='article':
            self.article=True
        if self.article and tag in ('h2','p'):
            self.collect=True
            self.words.append('')
        if tag=='img':
            self.imgs.append(dict(attrs))
        assert tag not in ('script','link','iframe')
    def handle_endtag(self,tag):
        if tag=='article':
            self.article=False
        if tag in ('h2','p'):
            self.collect=False
    def handle_data(self,data):
        if self.collect:
            self.words[-1]+=data

def check(text):
    p=Check()
    p.feed(text)
    assert p.words==[x for title,ps in story_blocks() for x in [title,*ps]]
    assert len(p.imgs)==5
    for name,img in zip(('van','court','card','van','card'),p.imgs):
        assert img['src'].startswith('data:image/png;base64,')
        assert b64decode(img['src'].split(',')[1],validate=True)==(ROOT/(name+'.png')).read_bytes()
        assert (img['width'],img['height'],img['alt'])==('420','252',ALT[name])
    print(len(p.words),'story blocks and',len(p.imgs),'embedded image instances checked')

if __name__=='__main__':
    ap=ArgumentParser()
    ap.add_argument('--check',action='store_true')
    args=ap.parse_args()
    out=ROOT/'read.html'
    result=render()
    check(result)
    if args.check:
        assert out.read_bytes()==result.encode()
    else:
        out.write_bytes(result.encode())
