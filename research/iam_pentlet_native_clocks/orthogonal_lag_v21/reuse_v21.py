#!/usr/bin/env python3
"""V21: transactional reuse of consumed geometric digit cells."""
from pool_v20 import *
import inspect
import pool_v20 as base

class TransformPool(Pool):
    def __init__(self,plates,w=28):
        super().__init__(plates,w);self.reused=0;self.transactions=0
    def transform(self,x,blocks,owners,consume,raw):
        retired={}
        for ids,owner in consume:
            for i in ids:
                assert i not in retired and self.cells[i][0]==owner and self.cells[i][1] is not None
                retired[i]=self.cells[i]
        eligible=[120*p+y for p in range(self.active) for y in self.order[x]]
        reuse=[i for i in eligible if i in retired]
        free=[i for i in eligible if self.cells[i] is None]
        n=sum(blocks)
        assert len(raw)==blocks[0] and all(len(d)==8 and all(-2**(self.w-1)<=a<2**(self.w-1) for a in d) for d in raw)
        if len(reuse)+len(free)<n:return None
        selected=(reuse+free)[:n];out=[];j=0
        for size in blocks:
            out.append(tuple(selected[j:j+size]));j+=size
        # Serial model: publish only after complete feasibility check.
        for i in retired:self.cells[i]=None
        for k,(ids,owner) in enumerate(zip(out,owners)):
            for j,i in enumerate(ids):self.cells[i]=(owner,raw[j] if k==0 else None)
        self.used+=n-len(retired);self.peak=max(self.peak,self.used)
        self.reused+=len(set(selected)&retired.keys());self.transactions+=1
        return out

src=inspect.getsource(base.run)
src=src.replace('zero=False):','zero=False,reuse=False,limit=3000):')
src=src.replace('p=Pool(plates)','p=TransformPool(plates) if reuse else Pool(plates)')
src=src.replace('def issue(s,tag,q):','def issue(s,tag,q,consume=()):')
src=src.replace('b=p.reserve(x,(len(raw),len(frame),len(frame)),owners)','b=p.transform(x,(len(raw),len(frame),len(frame)),owners,consume,raw) if reuse else p.reserve(x,(len(raw),len(frame),len(frame)),owners)')
src=src.replace('p.write(b[0],owners[0],raw);records[x]=','if not reuse:p.write(b[0],owners[0],raw)\n        records[x]=')
src=src.replace('range(1,100001)','range(1,limit+1)')
src=src.replace('if counts[d]+1<steps:\n','transformed=False\n            if counts[d]+1<steps:\n')
src=src.replace('if not issue(d,nxt,value):','consume=[(r[2][k+1],r[3][k+1]) for r,k in rs] if reuse else ()\n                before_cells=tuple(p.cells) if reuse else None\n                if not issue(d,nxt,value,consume):')
src=src.replace("st['pool_stall']+=1;blocked=True;continue","if reuse:assert tuple(p.cells)==before_cells\n                    st['pool_stall']+=1;blocked=True;continue\n                transformed=reuse")
src=src.replace('for r,k in rs:p.free(r[2][k+1],r[3][k+1]);r[4][k]=2','for r,k in rs:\n                if not transformed:p.free(r[2][k+1],r[3][k+1])\n                r[4][k]=2')
src=src.replace("else:raise AssertionError(('timeout',counts,p.active,p.used,st))","else:st['timeout']=1")
src=src[:src.index("    print('case'")]+'''    done=counts==[steps]*4 and not any(records)
    result=dict(done=done,commits=sum(counts),acks=st['ack'],plates=p.active,peak=p.peak,remaining=p.used,ticks=now,stalls=st['pool_stall'],reused=getattr(p,'reused',0),transactions=getattr(p,'transactions',0))
    print('RUN',width,loss,steps,seed,plates,blackout,zero,reuse,result,flush=True)
    return result
'''
exec(src,globals())

def controls():
    p=TransformPool(1,8);x=0;o=('old',);b=p.reserve(x,(31,),[o])[0];p.write(b,o,[(7,)*8]*31)
    snap=tuple(p.cells);assert p.transform(x,(32,),[('new',)],[(b,o)],[(1,)*8]*32) is None
    assert tuple(p.cells)==snap and p.used==31
    out=p.transform(x,(31,),[('new',)],[(b,o)],[(1,)*8]*31)[0]
    assert set(out)==set(b) and p.used==31 and p.read(out,('new',))==((1,)*8,)*31
    p.free(out,('new',));p.check();assert p.used==0
    y=next(y for y in range(120) if y not in p.order[x]);b=p.reserve(y,(1,),[o])[0];p.write(b,o,[(7,)*8]);assert b==(y,)
    snap=tuple(p.cells);assert p.transform(x,(32,),[('new',)],[(b,o)],[(1,)*8]*32) is None and tuple(p.cells)==snap
    print('CONTROLS full neighborhood replacement, failed transaction unchanged, off-neighborhood exclusion PASS',flush=True)
    hist=Counter()
    for d in range(4):
        h=tick((SEEDS[d],(1,0)),C,0,8)
        for _ in range(30):
            nx=tick(h,C,1,8)[0];a=set(p.order[nx])
            hist[tuple(len(a&set(p.order[read_seat(d,s,h[0])])) for s in DEP[d])]+=1
            h=tick(h,C,1,8)
    print('OVERLAP next output with self/predecessor supports',sorted(hist.items()),flush=True)

if __name__=='__main__':
    controls()
    cases=[(16,0,100,201,4,0,300),(128,.2,100,202,12,300,600),(521,.35,80,203,30,500,600),(2048,.5,40,204,50,300,600),(16,.35,100,205,2,0,300,False,True),(2048,.5,40,204,50,300,0),(128,.2,100,202,12,300,0)]
    for args in cases:
        for mode in (False,True):assert run(*args,reuse=mode)['done']
    for args in [(128,.2,100,202,3,0,0),(521,.35,80,203,7,0,600),(2048,.5,40,204,20,0,0)]:
        for mode in (False,True):run(*args,reuse=mode)
