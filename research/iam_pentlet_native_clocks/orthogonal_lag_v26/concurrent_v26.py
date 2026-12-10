#!/usr/bin/env python3
"""Quiescent, vertex-exclusive parallel digit relocation; V25 trace replay."""
import mobility_v25 as m
from collections import Counter
from math import ceil
import inspect
import sys


def routes(i,j,anchor,flex):
    a,b=i%120,j%120;p,q=i//120,j//120
    if flex and a!=b and b not in m.v.N[a]:
        paths=[(a,x,b) for x in sorted(m.v.N[a]&m.v.N[b],key=lambda x:(x!=anchor,x))]
    else:paths=[m.path(a,b,anchor)]
    for path in paths:
        nodes=tuple(120*p+x for x in path)
        if p!=q:nodes+=(j,)
        yield nodes


def schedule(jobs,bus=8,lanes=4,flex=True):
    # jobs: (source, destination, owner anchor, digits). Whole-path reservation.
    assert lanes>=1 and bus>=1
    ends=[x for i,j,_,_ in jobs for x in (i,j)]
    assert len(set(ends))==len(ends)
    remaining=list(range(len(jobs)));waves=[];word_ticks=ceil(m.FRAME/bus)
    while remaining:
        busy=set();wave=[]
        for k in remaining:
            if len(wave)==lanes:break
            i,j,a,_=jobs[k]
            for nodes in routes(i,j,a,flex):
                if busy.isdisjoint(nodes):
                    wave.append((k,nodes));busy.update(nodes);break
        assert wave
        done={k for k,_ in wave};remaining=[k for k in remaining if k not in done]
        waves.append((max((len(nodes)-1)*(word_ticks+1)+1 for _,nodes in wave),wave))
    return waves


def execute(jobs,waves,bus):
    out={};ticks=0;peak=0;relay_peak=0
    for duration,wave in waves:
        busy=set();staged={};relays=0
        for k,nodes in wave:
            i,j,anchor,digits=jobs[k]
            assert nodes[0]==i and nodes[-1]==j and busy.isdisjoint(nodes)
            busy.update(nodes);relays+=max(0,len(nodes)-2)
            raw=m.canon(tuple(zip(digits[::2],digits[1::2])),1)
            frame=m.prod(m.seat(i%120),raw);words=0
            for x,y in zip(nodes,nodes[1:]):
                frame,n=m.encode(frame,bus);words+=n
                if x//120==y//120:
                    assert y%120 in m.v.N[x%120]
                    frame=m.prod(m.transition(x%120,y%120),frame)
                else:assert x%120==y%120
                assert frame==m.prod(m.seat(y%120),raw)
            result=m.prod(m.conj(m.seat(j%120)),frame)
            assert result==raw and result[1]<=1
            recovered=tuple(x<<(1-result[1]) for pair in result[0] for x in pair)
            assert recovered==digits and k not in out
            assert words+len(nodes)<=duration
            staged[k]=recovered
        # Model a barrier: all paths have finished before wave results become visible.
        out.update(staged);ticks+=duration;peak=max(peak,len(wave));relay_peak=max(relay_peak,relays)
    assert len(out)==len(jobs)
    return out,ticks,peak,relay_peak


def qualify(p,moves,st):
    jobs=[(i,j,p.cells[i][0][1][0],p.cells[i][1]) for i,j in moves]
    for lanes,flex in ((1,False),(2,False),(4,False),(4,True),(8,True)):
        waves=schedule(jobs,8,lanes,flex)
        result,ticks,peak,relay=execute(jobs,waves,8)
        assert all(result[k]==job[3] for k,job in enumerate(jobs))
        key=f'p{lanes}_{int(flex)}';st[key]+=ticks;st[key+'_waves']+=len(waves)
        st[key+'_peak']=max(st[key+'_peak'],peak);st[key+'_relays']=max(st[key+'_relays'],relay)
    st['max_batch']=max(st['max_batch'],len(jobs))

# Instrument V25's exact recovery loop before publishing any descriptor changes.
code=m.code.replace('    for i,j in moves:\n        owner,digits=', '    qualify(p,moves,st)\n    for i,j in moves:\n        owner,digits=')
assert 'qualify(p,moves,st)' in code
ns=dict(m.ns,qualify=qualify);exec(code,ns)
source=m.source.replace("physical_ticks=now+st['movement_ticks']", "physical_ticks=now+st['movement_ticks'],parallel={k:v for k,v in st.items() if k.startswith('p') and k[1:2].isdigit() or k=='max_batch'}")
exec(source,ns);run=ns['run']

if __name__=='__main__':
    m.COST_AWARE=True
    suite=sys.argv[1] if len(sys.argv)>1 else 'early'
    if suite=='early':
        for seed in range(301,307):
            for mode in (3,4):assert run(128,.35,150,seed,2,0,0,reuse=mode,limit=5000,recover_at=0)['done']
    else:
        for seed in map(int,sys.argv[2:] or ['401']):
            for mode in (2,3,4):assert run(128,.5,200,seed,2,0,0,reuse=mode,limit=5000,recover_at=0)['done']
