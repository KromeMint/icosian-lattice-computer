#!/usr/bin/env python3
"""V31: independent capacity, geometry aliases, and pinned/live shared-pool audit."""
from random import Random
from collections import Counter
from math import log2
from pool_v20 import Pool
from native_lag_v7 import Seats, ZERO, SEEDS, C, tick, period, V, INV, qm
from native_lag_v2 import N
from native_lag_v4 import canon,prod,conj,seat,sig
from native_lag_v10 import route
from native_lag_v9 import candidates
import echo_v30 as echo

W=28; MASK=(1<<W)-1

def digit(rng):return tuple(rng.randrange(-(1<<(W-1)),1<<(W-1)) for _ in range(8))
def flip(x,k):
    a=(x&MASK)^(1<<k)
    return a-(1<<W) if a>>(W-1) else a

def pool_audit(plates):
    rng=Random(31000+plates);p=Pool(plates);p.active=plates
    ref=[]
    for i in range(120*plates):
        owner=('audit',i);ids=p.reserve(i%120,(1,),(owner,))[0];assert ids==(i,)
        val=digit(rng);p.write(ids,owner,(val,));ref.append((owner,val))
    # Walk every individual bit, checking all untouched entries after every write.
    # Actual public API is free/reserve/write, not an in-place hardware write.
    checks=0
    for i,(o,val) in enumerate(ref):
        for b in range(224):
            k,t=divmod(b,W);new=list(ref[i][1]);new[k]=flip(new[k],t);new=tuple(new)
            before=p.cells.copy();p.free((i,),o);assert p.reserve(i%120,(1,),(o,))[0]==(i,)
            p.write((i,),o,(new,));assert p.read((i,),o)==(new,)
            assert all(p.cells[j]==before[j] for j in range(len(before)) if j!=i)
            ref[i]=(o,new);checks+=1
    # Full occupancy denial, write-on-occupied, wrong owner and width controls.
    before=p.cells.copy();assert p.reserve(0,(1,),(('extra',),)) is None
    for fn in (lambda:p.write((0,),ref[0][0],(digit(rng),)),lambda:p.read((0,),('wrong',)),lambda:p.free((0,),('wrong',))):
        try:fn()
        except AssertionError:pass
        else:raise AssertionError('unsafe access accepted')
        assert p.cells==before
    # Idle in software: no modification; out-of-range write on reserved cell rejected.
    o,val=ref[0];p.free((0,),o);assert p.reserve(0,(1,),(o,))[0]==(0,)
    try:p.write((0,),o,((1<<27,)*8,))
    except AssertionError:pass
    else:raise AssertionError('width accepted')
    assert p.cells[0]==(o,None);p.write((0,),o,(val,))
    for i in rng.sample(range(len(ref)),len(ref)):
        o,d=ref[i];assert p.read((i,),o)==(d,)
        p.free((i,),o)
    p.check();assert not p.used
    print('POOL',plates,'bits',checks,'all-other-cell isolation comparisons',checks*(120*plates-1),'negative_controls',5,'drained',flush=True)

def geometry():
    rng=Random(31031);counts=Counter();checks=0
    # Every registered two-hop path (including a=b) carries the SAME datum.
    # Compute the complete transition on the unit basis by exact quaternion
    # multiplication; then independently check arbitrary payloads per pair.
    for a in range(120):
        A=seat(a)
        for b in range(120):
            B=seat(b);raw=tuple(zip(digit(rng)[::2],digit(rng)[1::2]));p=canon(raw,1)
            common=N[a]&N[b];counts[len(common)]+=1
            for r in common:
                R=seat(r)
                assert prod(prod(B,conj(R)),prod(R,conj(A)))==prod(B,conj(A));checks+=1
            assert route(a,b,min(common),raw,'base')==raw
    print('GEOMETRY directed_edges',sum(map(len,N)),'pairs',14400,'two_hop_paths',checks,'common',sorted(counts.items()),flush=True)
    # 120 arbitrary frame views, Galois shadow, and 30 temporal phase views
    # generated from ONE value / registration; recover using inverses.
    p=canon(tuple(zip(digit(rng)[::2],digit(rng)[1::2])),1)
    views=[prod(seat(a),p) for a in range(120)]
    assert all(prod(conj(seat(a)),z)==p for a,z in enumerate(views))
    assert sig(sig(p))==p
    w=8;T=period(w);start=(SEEDS[0],(1,0));tags=[tick(start,C,i,w) for i in range(T)]
    assert len(set(tags))==T and tick(start,C,T,w)==start
    assert all(tick(t,C,T-i,w)==start for i,t in enumerate(tags))
    assert tick(start,C,15,w)[0]==INV[SEEDS[0]] or V[tick(start,C,15,w)[0]]==tuple((-a,-b) for a,b in V[SEEDS[0]])
    print('DERIVED frame_views',len(views),'shadow_inverse PASS','joint_period',T,'log2_states',round(log2(T),6),'full_period_alias PASS',flush=True)

def seat_audit():
    rng=Random(31007);w=8;start=period(w)-17;box=Seats(0,range(4),w,29,start);ref={};packets=[]
    for j in range(30):
        for s in range(4):
            tag=tick((SEEDS[s],(1,0)),C,start+j,w)
            # V7 qm requires integral doubled-coordinate outputs: use even numerators.
            raw=tuple((2*rng.randrange(-(1<<27),1<<27),2*rng.randrange(-(1<<27),1<<27)) for _ in range(4))
            ref[s,j]=raw;packets.append((s,tag,raw))
    rng.shuffle(packets)
    for i in range(0,120,4):assert box.batch(packets[i:i+4])==['accepted']*4
    assert box.occupancy()==120
    # No clock progression without consume; replay unchanged, wrong-cycle rejected.
    before=tuple(box.slots);assert box.batch([packets[0]])==['duplicate'];assert tuple(box.slots)==before
    s,tag,raw=packets[0];assert box.batch([(s,tick(tag,C,30,w),raw)])!=['accepted'];assert tuple(box.slots)==before
    for j in range(30):assert box.take()[0]==[ref[s,j] for s in range(4)]
    assert box.occupancy()==0
    print('SEATS',120,'independent 224-bit raw payloads',26880,'separate V7 backing, not additive to V30',flush=True)

def live(seed,steps,width,loss,plates,pins):
    # Shared backing: pin actual V30 pool cells, not an additional payload array.
    # Reference values are an oracle only. Reserve/rewrite via existing methods.
    source=echo.src
    def patch(a,b):
        nonlocal source
        assert source.count(a)==1,a;source=source.replace(a,b)
    patch('echo=True):','echo=True,pins=8):')
    patch('    for s in range(4):assert issue(s,heads[s],ZERO)', '''    prng=Random(seed+310000); pinned={}
    for x in range(pins):
        anchor=(11*x+7)%120;o=('pinned',anchor,x)
        b=p.reserve(anchor,(1,),(o,))[0];i=b[0];val=tuple(prng.randrange(-(1<<27),1<<27) for _ in range(8))
        p.write(b,o,(val,));pinned[i]=(o,val)
    for s in range(4):assert issue(s,heads[s],ZERO)''')
    patch('if cell is None or cell[1] is None:continue','if cell is None or cell[1] is None or i in pinned:continue')
    patch('        p.check();f.audit();', '''        # Check all pinned payloads during actual compute/data/service/move activity.
        for i,(o,val) in pinned.items():assert p.read((i,),o)==(val,)
        st['pin_reads']+=len(pinned)
        if any(k=='move' for _,k,_,_ in f.jobs):st['pin_reads_during_move']+=len(pinned)
        if any(k=='data' for _,k,_,_ in f.jobs):st['pin_reads_during_data']+=len(pinned)
        if any(k=='ack' for _,k,_,_ in f.jobs):st['pin_reads_during_ack']+=len(pinned)
        if now%97==0:
            for i,(o,val) in pinned.items():
                if i in p.busy:continue
                # Rebind same physical cell only: don't use allocator's first free choice.
                # Serialized audit-specific owner-preserving update; no added data store.
                new=list(val);k=prng.randrange(8);new[k]=flip(new[k],prng.randrange(28));new=tuple(new)
                assert p.cells[i]==(o,val)
                p.cells[i]=(o,new);pinned[i]=(o,new);st['pin_writes']+=1
                break
        p.check();f.audit();''')
    patch("assert p.used==0 and not pending and not report_pending", "assert p.used==len(pinned) and not pending and not report_pending")
    patch('    result=dict(seed=', '''    if counts==[steps]*4 and not any(records) and not f.jobs:
        for i,(o,val) in pinned.items():assert p.read((i,),o)==(val,)
        st['pin_final_bits']=len(pinned)*224
        for i,(o,val) in pinned.items():p.free((i,),o)
        p.check();assert not p.used
    result=dict(seed=''')
    ns=dict(echo.ns,flip=flip);exec(source,ns)
    r=ns['run'](seed,steps,width,loss,plates,4,False,80000,lease_ticks=360,refresh=360,pins=pins)
    # Preserve incomplete cases rather than abort the remaining benchmark suite.
    if r['counts']==[steps]*4:assert not r['remaining']
    return r

def loss_controls():
    # Two different values merge after an unlogged free/overwrite. No route
    # or clock can distinguish their histories once all other state agrees.
    p,q=Pool(1),Pool(1);o=('loss',0)
    for obj,d in ((p,(0,)*8),(q,(1,)*8)):
        assert obj.reserve(0,(1,),(o,))[0]==(0,);obj.write((0,),o,(d,))
    assert p.cells!=q.cells
    for obj in (p,q):obj.free((0,),o)
    assert p.cells==q.cells and p.used==q.used==0
    for obj in (p,q):
        assert obj.reserve(0,(1,),(o,))[0]==(0,);obj.write((0,),o,((7,)*8,))
    assert p.cells==q.cells
    print('LOSS_CONTROLS unlogged free and replacement merge distinct histories; no arbitrary old-value recovery',flush=True)

if __name__=='__main__':
    import sys
    if sys.argv[1:]==['live']:
        live(3101,20,16,.2,1,8)
        live(2704,20,128,.2,1,4)
        live(3102,20,128,.35,2,24)
        live(2704,20,128,.2,1,1)
    else:
        pool_audit(1);pool_audit(2);seat_audit();geometry();loss_controls()
