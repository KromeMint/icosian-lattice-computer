#!/usr/bin/env python3
"""Predictive geometric placement: two future destination neighborhoods."""
from reuse_v21 import *
import reuse_v21 as prior
from itertools import product, combinations

SUP=[{x}|N[x] for x in range(120)]
FUT={}
for s in range(4):
    x=SEEDS[s]
    for _ in range(30):
        FUT[x]=tuple(SUP[C[read_seat(s,d,x)]] for d in OUT[s]);x=C[x]
assert len(FUT)==120

def select(eligible,retired,blocks,targets):
    """Maximize receiver cells eligible for their immediate next output."""
    rank=lambda i:(i not in retired,i)
    a,b=targets;groups=[[],[],[],[]]
    for i in sorted(eligible,key=rank):
        groups[(i%120 in a)+2*(i%120 in b)].append(i)
    r1=groups[1][:blocks[1]];r2=groups[2][:blocks[2]]
    shared=groups[3];k=min(blocks[1]-len(r1),len(shared));r1+=shared[:k]
    r2+=shared[k:k+blocks[2]-len(r2)]
    score=len(r1)+len(r2)
    left=sorted(set(eligible)-set(r1)-set(r2),key=rank)
    n1=blocks[1]-len(r1);n2=blocks[2]-len(r2)
    r1+=left[:n1];r2+=left[n1:n1+n2]
    raw=left[n1+n2:n1+n2+blocks[0]]
    return tuple(map(tuple,(raw,r1,r2))),score

class PredictPool(TransformPool):
    def __init__(self,plates,w=28):
        super().__init__(plates,w);self.forecast=self.frame_cells=0
    def transform(self,x,blocks,owners,consume,raw):
        retired={}
        for ids,owner in consume:
            for i in ids:
                assert i not in retired and self.cells[i][0]==owner and self.cells[i][1] is not None
                retired[i]=self.cells[i]
        eligible=[120*p+y for p in range(self.active) for y in self.order[x] if self.cells[120*p+y] is None or 120*p+y in retired]
        n=sum(blocks)
        assert len(raw)==blocks[0] and all(len(d)==8 and all(-2**(self.w-1)<=a<2**(self.w-1) for a in d) for d in raw)
        if len(eligible)<n:return None
        out,score=select(eligible,retired,blocks,FUT[x]);selected={i for b in out for i in b}
        assert tuple(map(len,out))==tuple(blocks) and len(selected)==n and selected<=set(eligible)
        assert score==sum(i%120 in FUT[x][k] for k,b in enumerate(out[1:]) for i in b)
        for i in retired:self.cells[i]=None
        for k,(ids,owner) in enumerate(zip(out,owners)):
            for j,i in enumerate(ids):self.cells[i]=(owner,raw[j] if k==0 else None)
        self.used+=n-len(retired);self.peak=max(self.peak,self.used)
        self.reused+=len(selected&retired.keys());self.transactions+=1
        self.forecast+=score;self.frame_cells+=sum(blocks[1:]);return out

class MeasuredBaseline(TransformPool):
    def __init__(self,plates,w=28):
        super().__init__(plates,w);self.forecast=self.frame_cells=0
    def transform(self,x,blocks,owners,consume,raw):
        out=super().transform(x,blocks,owners,consume,raw)
        if out is not None:
            self.forecast+=sum(i%120 in FUT[x][k] for k,b in enumerate(out[1:]) for i in b)
            self.frame_cells+=sum(blocks[1:])
        return out

src=prior.src.replace('p=TransformPool(plates) if reuse else Pool(plates)','p=PredictPool(plates) if reuse==2 else MeasuredBaseline(plates) if reuse else Pool(plates)')
src=src.replace("transactions=getattr(p,'transactions',0)","transactions=getattr(p,'transactions',0),forecast=getattr(p,'forecast',0),frame_cells=getattr(p,'frame_cells',0)")
exec(src,globals())

def controls():
    cases=0
    for n in range(1,6):
        ids=list(range(n))
        for masks in product(range(4),repeat=n):
            a={i for i,k in enumerate(masks) if k&1};b={i for i,k in enumerate(masks) if k&2}
            for u in range(n):
                for v in range(n-u):
                    out,score=select(ids,set(),(1,u,v),(a,b))
                    oracle=max(sum(i in a for i in x)+sum(i in b for i in y) for x in combinations(ids,u) for y in combinations(set(ids)-set(x),v))
                    assert score==oracle and len({i for block in out for i in block})==1+u+v;cases+=1
    print('EXACT_PLACEMENT',cases,flush=True)
    print('FUTURE_OVERLAP',sorted(Counter((len(SUP[x]&a),len(SUP[x]&b),len(SUP[x]&a&b)) for x,(a,b) in FUT.items()).items()),flush=True)

if __name__=='__main__':
    controls()
    for seed in range(202,212):
        for mode in (True,2):run(128,.2,100,seed,2,0,0,reuse=mode,limit=1500)
    for args in [(16,0,100,201,4,0,300),(128,.2,100,202,12,300,600),(521,.35,80,203,7,0,600),(2048,.5,40,204,20,0,0),(2048,.5,40,204,50,300,600),(16,.35,100,205,2,0,300,False,True)]:
        for mode in (True,2):run(*args,reuse=mode,limit=3000)
