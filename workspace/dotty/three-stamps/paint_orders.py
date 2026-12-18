"""Paint the same three layers in all six orders and audit the overlaps."""
from collections import Counter
from itertools import combinations, permutations
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from studio import Canvas

W,H=180,162
INK={
    'sun': ('#ec9055', '#9e573c', 62, 55),
    'reed': ('#58b397', '#2d776c', 117, 55),
    'moon': ('#9b85df', '#5f4c9d', 89, 105),
}
R=42
OPACITY=.56
# Coordinates clear of decorative marks in the pair-only and triple regions.
WITNESSES={('sun','reed'):(89,43),('sun','moon'):(67,82),
           ('reed','moon'):(111,82),('sun','reed','moon'):(89,73)}

def paper(c):
    c.add_layer('Ledger rules')
    for y in range(11,H-4,9):
        c.rectangle((8,y,W-8,y+1),'#e6d8bd',samples=1)
    for x in (10,169):
        c.rectangle((x,7,x+1,H-7),'#dfbfaa',samples=1)
    for x,y in ((15,15),(164,15),(15,146),(164,146)):
        c.rectangle((x-2,y,x+3,y+1),'#b5977b',samples=1)
        c.rectangle((x,y-2,x+1,y+3),'#b5977b',samples=1)

def stamp(c,k,fade=True):
    body,detail,x,y=INK[k]
    c.add_layer(k.title()+' ink')
    c.ellipse((x-R,y-R,x+R,y+R),body,samples=1)
    # Perforations and an emblem stay visible outside the intersections.
    dirx={'sun':-1,'reed':1,'moon':0}[k]
    diry={'sun':-1,'reed':-1,'moon':1}[k]
    ax=x+dirx*19; ay=y+diry*(14 if dirx else 24)
    if k=='sun':
        c.ellipse((ax-5,ay-5,ax+5,ay+5),detail,samples=1)
        for dx,dy in [(-8,0),(8,0),(0,-8),(0,8)]:
            c.rectangle((ax+dx-1,ay+dy-1,ax+dx+2,ay+dy+2),detail,samples=1)
    elif k=='reed':
        for dx,h in [(-5,7),(0,12),(5,9)]:
            c.rectangle((ax+dx,ay-h//2,ax+dx+2,ay+h//2+1),detail,samples=1)
    else:
        c.polygon([(ax+0,ay-8),(ax-5,ay-2),(ax-4,ay+4),(ax+2,ay+7),
                   (ax+8,ay+2),(ax+2,ay+3),(ax-1,ay-1)],detail,samples=1)
    for dx,dy in [(-25,-24),(25,-24),(-30,19),(30,19),(0,-34),(0,34)]:
        c.ellipse((x+dx-1,y+dy-1,x+dx+2,y+dy+2),detail,samples=1)
    if fade:
        c.configure(k.title()+' ink',opacity=OPACITY)

def build(out):
    out.mkdir(parents=True,exist_ok=True)
    layers={}
    for k in INK:
        c=Canvas(W,H,'#0000')
        stamp(c,k,False)
        layers[k]=c.render()
    masks=[tuple(k for k in INK if layers[k][i*4+3]) for i in range(W*H)]
    assert len(set(masks))==8
    for keys,(x,y) in WITNESSES.items():
        i=(y*W+x)*4
        assert masks[y*W+x]==keys
        assert all(layers[k][i:i+4].hex()==INK[k][0][1:]+'ff' for k in keys)
    orders={}; rows={}
    with TemporaryDirectory() as tmp:
        reexport=Path(tmp)/'test.png'
        for order in permutations(INK):
            label='-'.join(order)
            c=Canvas(W,H,'#f5ead4')
            paper(c)
            for k in order:stamp(c,k)
            project, png=out/(label+'.gpaint'),out/(label+'.png')
            c.save(project);c.export(png)
            copy=Canvas.load(project)
            raw=copy.render();assert raw==c.render()
            copy.export(reexport);assert reexport.read_bytes()==png.read_bytes()
            orders[order]=raw
            rows[label]={'+'.join(ks):raw[(y*W+x)*4:(y*W+x)*4+3].hex()
                         for ks,(x,y) in WITNESSES.items()}
    changed={}
    for a,b in combinations(orders,2):
        # A spot changes iff at least one pair of its covering inks
        # switches which one is on top. Check the complete rendered raster.
        reversed_pairs={frozenset((k,l)) for k,l in combinations(INK,2)
                        if (a.index(k)<a.index(l))!=(b.index(k)<b.index(l))}
        expected=[any(frozenset(p) in reversed_pairs for p in combinations(ks,2))
                  for ks in masks]
        observed=[orders[a][i:i+4]!=orders[b][i:i+4] for i in range(0,W*H*4,4)]
        assert observed==expected, (a,b,sum(x!=y for x,y in zip(observed,expected)))
        changed['-'.join(a)+' vs '+'-'.join(b)]=sum(observed)
    witnesses=['+'.join(k) for k in WITNESSES]
    assert len({tuple(row[k] for k in witnesses[:3]) for row in rows.values()})==6
    assert len({row[witnesses[3]] for row in rows.values()})==6
    pair_census=Counter()
    for keys in combinations(witnesses[:3],2):
        for row in rows.values():
            n=sum(all(row[k]==other[k] for k in keys) for other in rows.values())
            pair_census[n]+=1
    assert pair_census=={1:6,2:12}
    data={'size':[W,H],'ink_names':list(INK),'layer_count_pixels':dict(Counter(map(len,masks))),
          'witness_pixels':{'+'.join(k):v for k,v in WITNESSES.items()},'proof_colors_rgb':rows,
          'pair_of_clues_census':dict(sorted(pair_census.items())),'changed_pixels':changed}
    (out/'ink-proof.json').write_text(json.dumps(data,indent=2)+'\n')
    print(W*H,'pixels per print;',sum(n>=2 for n in map(len,masks)),'overlap pixels;',
          W*H*len(changed),'pixel comparisons;',dict(pair_census),'two-clue cases.')

if __name__=='__main__':
    build(Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).parent)
