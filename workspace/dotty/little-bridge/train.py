"""Train and audit a tiny neural net on all 4×4 bridge boards."""
from argparse import ArgumentParser
from hashlib import blake2s
import json
from pathlib import Path
import numpy as np

ALL=(1<<16)-1
LEFT,RIGHT=0x1111,0x8888
WIDTH=12
SEED=4217
EPOCHS=42
ROWS=np.arange(ALL+1)
PRED_THRESHOLD=0.0


def exact(mask):
    flood=mask&LEFT
    while True:
        grown=flood | (((flood&~RIGHT)<<1 | (flood&~LEFT)>>1 | flood<<4 | flood>>4)&mask)
        if grown==flood:
            return bool(grown&RIGHT)
        flood=grown


def reference(mask):
    roots=list(range(18))
    def root(p):
        while p!=roots[p]:
            p=roots[p]
        return p
    def join(a,b):
        roots[root(a)]=root(b)
    for i in range(16):
        if not mask&(1<<i):
            continue
        if i%4==0:join(i,16)
        if i%4==3:join(i,17)
        if i%4 and mask&(1<<(i-1)):join(i,i-1)
        if i>=4 and mask&(1<<(i-4)):join(i,i-4)
    return root(16)==root(17)


def mirror(mask,horizontal=False,vertical=False):
    return sum(1<<((3-(i//4) if vertical else i//4)*4+(3-(i%4) if horizontal else i%4))
               for i in range(16) if mask&(1<<i))


def orbit(mask):
    return min(mask,mirror(mask,True),mirror(mask,False,True),mirror(mask,True,True))


def fold(mask):
    return int.from_bytes(blake2s(orbit(mask).to_bytes(2,"little"),digest_size=2).digest(),"little")%8


def scores(X,param):
    W,b,v,c=param
    return np.tanh(X@W+b)@v+c


def fit(X,y,rng):
    params=[rng.normal(0,.23,(16,WIDTH)),np.zeros(WIDTH),rng.normal(0,.24,WIDTH),np.zeros(1)]
    m=[np.zeros_like(p) for p in params]
    v=[np.zeros_like(p) for p in params]
    n=0
    for _ in range(EPOCHS):
        for j in np.array_split(rng.permutation(len(X)),len(X)//128):
            n+=1
            a,b,w,c=params
            mid=np.tanh(X[j]@a+b)
            out=mid@w+c
            err=(1/(1+np.exp(-np.clip(out,-60,60)))-y[j])/len(j)
            dh=err[:,None]*w*(1-mid**2)
            gradients=[X[j].T@dh,dh.sum(axis=0),mid.T@err,np.array([err.sum()])]
            for k,(p,g) in enumerate(zip(params,gradients)):
                m[k]=.9*m[k]+.1*g
                v[k]=.999*v[k]+.001*g*g
                p-=.006*(m[k]/(1-.9**n))/(np.sqrt(v[k]/(1-.999**n))+1e-8)
    return params


def metric(truth,pred):
    return {n:int(np.sum((truth==t)&(pred==p)))
            for n,t,p in [("tp",1,1),("tn",0,0),("fp",0,1),("fn",1,0)]}


def pair(a,b,y,z):
    return dict(a=int(a),b=int(b),truth=[bool(y[a]),bool(y[b])],
                logits=[float(z[a]),float(z[b])])


def run(out):
    X=((ROWS[:,None]>>np.arange(16))&1).astype(np.float64)
    y=np.array([exact(m) for m in range(ALL+1)])
    assert all(bool(y[m])==reference(m) for m in range(ALL+1))
    assert all(bool(y[m])==bool(y[mirror(m,True,True)]) for m in range(ALL+1))
    splits=np.array([fold(m) for m in range(ALL+1)])
    hold=splits==0
    pool=ROWS[~hold]
    rng=np.random.default_rng(SEED)
    sample=rng.choice(pool,8192,replace=False)
    assert not set(map(orbit,sample))&set(map(orbit,ROWS[hold]))
    param=fit(X[sample],y[sample],rng)
    z=scores(X,param)
    rounded=[np.round(p,12).tolist() for p in param]
    rz=scores(X,list(map(np.array,rounded)))
    assert np.array_equal(z>=PRED_THRESHOLD,rz>=PRED_THRESHOLD)
    z=rz
    counts=X.sum(axis=1).astype(int)
    majority=[bool((y[sample][counts[sample]==n]).sum()*2>=(counts[sample]==n).sum())
              if (counts[sample]==n).any() else bool(y[sample].mean()>=.5) for n in range(17)]
    baseline=np.array(majority)[counts]
    pred=z>=PRED_THRESHOLD
    additions=[]
    for a in ROWS[hold & pred]:
        for i in range(16):
            b=a|(1<<i)
            if b!=a and hold[b] and not pred[b]:
                assert not y[a] or y[b]
                additions.append((float(z[a]-z[b]),a,b))
    mirrors=[]
    for a in ROWS[hold]:
        b=mirror(int(a),True)
        if a<b and pred[a]!=pred[b]:
            assert hold[b] and y[a]==y[b]
            mirrors.append((abs(float(z[a]-z[b])),a,b))
    assert additions and mirrors
    _,a,b=max(additions)
    _,c,d=max(mirrors)
    true_additions=[row for row in additions if y[row[1]] and y[row[2]]]
    assert true_additions
    _,e,f=max(true_additions)
    result=dict(boards=len(X),positive=int(y.sum()),train=len(sample),holdout=int(hold.sum()),
                parameters=sum(p.size for p in param),epochs=EPOCHS,seed=SEED,
                net=metric(y[hold],pred[hold]),count_only=metric(y[hold],baseline[hold]),
                add_violations=len(additions),horizontal_mirror_disagreements=len(mirrors),
                examples={"add":pair(a,b,y,z),"add_to_true_bridge":pair(e,f,y,z),"mirror":pair(c,d,y,z)})
    out.mkdir(parents=True,exist_ok=True)
    (out/"model.json").write_text(json.dumps(dict(shape=[16,WIDTH,1],weights=rounded),separators=(",",":"))+"\n")
    (out/"report.json").write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps(result,indent=2))


if __name__=="__main__":
    parse=ArgumentParser(description=__doc__)
    parse.add_argument("out",type=Path)
    run(parse.parse_args().out)
