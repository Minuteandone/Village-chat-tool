"""Enumerate cycles using only forward edges; validate the inverse separately."""
from collections import Counter
import json
from pathlib import Path
from pond import Pond

SIZE=1<<16

def unpack(n):
    return Pond(2,2,bytes((n>>(i*4))&15 for i in range(4)))

def pack(p):
    return sum(t<<(i*4) for i,t in enumerate(p.tiles))

def census():
    forward=[pack(unpack(n).step()) for n in range(SIZE)]
    assert len(set(forward))==SIZE
    seen=bytearray(SIZE)
    periods=Counter()
    for n in range(SIZE):
        if seen[n]:
            continue
        size, pos=0,n
        while not seen[pos]:
            seen[pos]=1
            size+=1
            pos=forward[pos]
        assert pos==n
        periods[size]+=1
    assert sum(k*v for k,v in periods.items())==SIZE
    for n,m in enumerate(forward):
        assert pack(unpack(m).step(-1))==n
        assert forward[pack(unpack(n).step(-1))]==n
        assert unpack(n).tally()==unpack(m).tally()
    return {'size':[2,2],'states':SIZE,
            'periods':[{'ticks':k,'cycles':v,'states':k*v} for k,v in sorted(periods.items())]}

if __name__=='__main__':
    out=json.dumps(census(),indent=2)+'\n'
    Path(__file__).with_name('cycles.json').write_text(out)
    print(out,end='')
