#!/usr/bin/env python3
"""Joint payload/placement control on the archived December 8 LiveMemory API.
Run with its unchanged extracted archive on PYTHONPATH. Oracle only stores fixtures.
"""
from live_memory import LiveMemory, powers, best_states, contact, advance, combinations
from itertools import product
from random import Random
import numpy as np


def paths():
    states=best_states();schedule=[]
    for _ in range(5):
        pairs=[(i,j) for i,j in combinations(range(6),2) if contact(states[i],states[j])]
        assert len({i for p in pairs for i in p})==2*len(pairs)
        schedule.append(pairs);states=[advance(s) for s in states]
    assert states==best_states()
    reached={tuple(range(1,7)):()}
    for t in range(8):
        nxt={};pairs=schedule[t%5]
        for p,h in reached.items():
            for bits in product((0,1),repeat=len(pairs)):
                gates=tuple(x for x,b in zip(pairs,bits) if b);q=list(p)
                for i,j in gates:q[i],q[j]=q[j],q[i]
                nxt.setdefault(tuple(q),h+(gates,))
        reached=nxt
    assert len(reached)==720
    return reached


def audit(w):
    rng=Random(31000+w);m=1<<w;mem=LiveMemory(m);addresses=[a for a in range(40) if a!=20];ref={}
    P=powers(0,m)
    for key in range(1,7):
        _,port=mem.locate(key,P);ref[key]={a:rng.randrange(m) for a in addresses}
        for a,val in ref[key].items():port.replace(a,val)
    # A long unobserved live interval; then replace every coordinate, with
    # selective reads of all 39 words of that resident and raw isolation checks
    # for all five other residents. No prior carrier history is used by readout.
    for _ in range(1080):mem.step([p for p in mem.contacts() if rng.randrange(2)])
    P=powers(mem.elapsed,m);write_checks=0;read_checks=0
    for key in range(1,7):
        i,port=mem.locate(key,P)
        for a in addresses:
            other=[r.y.copy() for j,r in enumerate(mem.residents) if j!=i]
            new=(ref[key][a]+1+rng.randrange(m-1))%m
            assert port.replace(a,new)==ref[key][a];ref[key][a]=new
            assert all(port.read(b)==ref[key][b] for b in addresses)
            assert all(np.array_equal(x,r.y) for x,r in zip(other,[r for j,r in enumerate(mem.residents) if j!=i]))
            assert port.key==key;write_checks+=1;read_checks+=len(addresses)
    for _ in range(30):mem.step(mem.contacts())
    P=powers(mem.elapsed,m)
    for key in range(1,7):
        _,port=mem.locate(key,P);assert all(port.read(a)==ref[key][a] for a in addresses)
    print('PENTLET_SELECTIVE',w,'independent_words',234,'payload_bits',234*w,'writes',write_checks,'same_resident_reads',read_checks,'final_reads',234,'blocks',mem.elapsed,flush=True)
    # Start all 720 codewords at the same phase, with all 234 words nontrivial.
    # Each run has one current live state. The fixed initial fixture is external
    # stimulus; readout uses actual native identity coefficient and live state.
    initial=LiveMemory(m);P0=powers(0,m)
    for key in range(1,7):
        _,port=initial.locate(key,P0)
        for a,val in ref[key].items():port.replace(a,val)
    P8=powers(8,m);checks=0;full=0
    for n,(permutation,history) in enumerate(sorted(paths().items())):
        net=LiveMemory(m)
        for a,b in zip(net.residents,initial.residents):a.y=b.y.copy()
        for gates in history:net.step(gates)
        assert net.elapsed==8
        ports=[net.port(i,P8) for i in range(6)]
        assert tuple(p.key for p in ports)==permutation
        for p in ports:
            # All words on 24 evenly spaced codewords, sampled words otherwise.
            reads=addresses if n%30==0 else [addresses[n%39],addresses[(n+17)%39]]
            for a in reads:assert p.read(a)==ref[p.key][a];checks+=1
            if n%30==0:full+=len(reads)
    print('PENTLET_JOINT',w,'arrangements',720,'selective_reads',checks,'full_word_reads',full,'common_tick',8,flush=True)

if __name__=='__main__':audit(28)
