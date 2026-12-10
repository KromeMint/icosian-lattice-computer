#!/usr/bin/env python3
"""Bounded output preflight before a causal seat commit; software qualification."""
from coalesce_v17 import v,s
from precision_v18 import Limbs
from random import Random


def bounded_sum(m, cap, *args):
    """Scan balanced digits; never retain more than cap output digits."""
    out=[];carry=0;n=max(map(len,args),default=0)
    for i in range(max(n,cap)):
        carry,d=divmod(sum(a[i] for a in args if i<len(a))+carry+m.H,m.B)
        d-=m.H
        if i<cap:out.append(d)
        elif d:raise OverflowError('output capacity')
    if carry:raise OverflowError('output capacity')
    while out and not out[-1]:out.pop()
    return tuple(out)


def preview(box):
    assert box.ready()
    # Same frame read as V7.take(), but no occupancy, poison or head mutation.
    from native_lag_v7 import qm,V,INV,relay
    dst=box.expected[0]
    return [qm(V[INV[dst]],relay(box.head(src)[0],dst,box.slots[box.head(src)[0]])) for src in box.sources]


def evaluate(m,cap,values,inj):
    packed=[m.pack(q) for q in (*values,inj)] # host adapters, not finite input memory
    return m.unpack(tuple(tuple(bounded_sum(m,cap,*(q[j][k] for q in packed)) for k in range(2)) for j in range(4)))


def instrument():
    src=s.replace('seed=0):','seed=0,limb=28,initial=1,ceiling=24,grant_after=0,deny=False):')
    src=src.replace('sent_at={k:', '''m=Limbs(limb);caps=[initial]*4;waiting=[False]*4;peak_caps=initial*4
    scratch=Limbs(limb,ceiling+2)
    assert 1<=initial<=ceiling and limb>=8
    sent_at={k:''')
    src=src.replace('assert route(a,b,r,v,\'bank\')==v',"assert scratch.transport(a,b,r,v,'bank')==v")
    src=src.replace('if kind==\'arrival\':', '''if deny and now>=600:
            assert counts==[0]*4 and stats['released']==0 and all(b.box.ready() for b in rx)
            assert sum(sum(x is not None for x in z.pending) for z in tx.values())==8
            return now,peak,dict(stats),caps,peak_caps,scratch.peak
        if kind=='lift':
            assert waiting[d] and caps[d]<ceiling
            caps[d]+=1;waiting[d]=False;stats['grants']+=1
            peak_caps=max(peak_caps,sum(caps));assert peak_caps<=4*ceiling
        elif kind=='arrival':''')
    src=src.replace("if kind=='flush':", "if kind=='flush':")
    src=src.replace("if kind=='portal':\n            report", "if kind=='lift':\n            pass\n        elif kind=='portal':\n            report")
    old="tags,vals,new=b.consume();assert new==out\n                value=QA(QA(vals[0],vals[1]),inj[d]);counts[d]+=1"
    new="""box=b.box
                if waiting[d]:break
                before=(box.expected,tuple(box.slots),tuple(box.poison),tuple(b.last),tuple((tuple(tx[d,e].ent),tuple(tx[d,e].pending)) for e in OUT[d]))
                vals=preview(box)
                try:value=evaluate(m,caps[d],vals,inj[d])
                except OverflowError:
                    after=(box.expected,tuple(box.slots),tuple(box.poison),tuple(b.last),tuple((tuple(tx[d,e].ent),tuple(tx[d,e].pending)) for e in OUT[d]))
                    assert before==after and box.ready();stats['preserved_stalls']+=1
                    if not deny and caps[d]<ceiling:
                        waiting[d]=True;ev(max(now+17,grant_after),'lift',d,d)
                    else:stats['denied']+=1
                    break
                tags,actual,new=b.consume();assert new==out and vals==actual
                counts[d]+=1"""
    assert old in src
    src=src.replace(old,new)
    src=src.replace("return now,peak,dict(stats),max(abs(x).bit_length() for q in ref[-1] for pair in q for x in pair)","return now,peak,dict(stats),caps,peak_caps,scratch.peak")
    v.__dict__.update(Limbs=Limbs,preview=preview,evaluate=evaluate)
    exec(src,v.__dict__)


def controls():
    rng=Random(19019);n=0;reject=0
    for w in (2,3,8,28):
        m=Limbs(w)
        for cap in (1,2,3):
            lo=-m.H*sum(m.B**i for i in range(cap));hi=(m.H-1)*sum(m.B**i for i in range(cap))
            for vals in [(hi,hi,-hi),(lo,lo,-lo),(hi,1,0),(lo,-1,0)]+[tuple(rng.randint(lo*2,hi*2) for _ in range(3)) for _ in range(1000)]:
                expected=sum(vals);args=tuple(m.enc(x) for x in vals)
                try:got=bounded_sum(m,cap,*args)
                except OverflowError:assert not lo<=expected<=hi;reject+=1
                else:assert lo<=expected<=hi and m.dec(got)==expected and len(got)<=cap
                n+=1
    print('bounded fused sums',n,'correct overflow rejections',reject,flush=True)


if __name__=='__main__':
    controls();instrument()
    v.OFFSETS,ports=v.optimize(8,True);v.PORT.clear();v.PORT.update(ports)
    cases=[(16,0,40,8,1,12,1200,False,False),(128,.2,80,28,4,10,0,False,False),(521,.35,80,28,18,24,0,False,False),(2048,.5,40,28,73,80,0,False,False),(16,.35,40,8,1,1,0,True,False),(16,0,10,8,1,1,0,False,True)]
    for i,(width,loss,steps,limb,initial,ceiling,delay,zero,deny) in enumerate(cases):
        ticks,peak,stats,caps,used,scratch=v.run(width,loss,'periodic',zero,steps,300,8,1900+i,limb,initial,ceiling,delay,deny)
        print('case',i,'width',width,'loss',loss,'deny',deny,'zero',zero,'commits',0 if deny else steps*4,'released',stats.get('released',0),'routes',stats['data'],'stalls',stats.get('preserved_stalls',0),'grants',stats.get('grants',0),'denied',stats.get('denied',0),'caps',caps,'peak_tiers',used,'scratch_peak',scratch,'ticks',ticks,flush=True)
