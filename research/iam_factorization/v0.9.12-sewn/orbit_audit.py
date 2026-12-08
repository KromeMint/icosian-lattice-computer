"""Post-initial geometry audit: S4 action and exact trace-orbit coverage."""
from sewn_geometry import *
from carrier import h24,co
import json
V=vertices();ix={v:i for i,v in enumerate(V)}
G=tuple(tuple(ix[tau(v,*s)] for v in V) for s in sewings())
I=tuple(range(120));seen={I};queue=[I]
def comp(a,b):return tuple(a[b[i]] for i in range(120))
while queue:
    a=queue.pop()
    for b in G:
        c=comp(a,b)
        if c not in seen:seen.add(c);queue.append(c)
assert len(seen)==24
H=h24();hs=tuple(sorted({tuple(sorted(ix[co(g,q)] for q in H)) for g in V}));hp={h:i for i,h in enumerate(hs)}
acts={tuple(hp[tuple(sorted(p[i] for i in h))] for h in hs) for p in seen};assert len(acts)==24
# Six generators form an exact conjugation-stable class.
for p in seen:
    inv=tuple(p.index(i) for i in range(120))
    assert {comp(comp(p,g),inv) for g in G}==set(G)
Cs=tuple(tuple(ix[v] for v in c) for c in clocks())
def cyc(c):return min(c[i:]+c[:i] for i in range(len(c)))
partitions={tuple(sorted(cyc(tuple(p[i] for i in c)) for c in Cs)) for p in seen}
assert len(partitions)==24
# Exhaustive trace preservation across all transported clock partitions.
base=catalogue();raw=set(base['raw']);keys={tuple(sorted(map(abs,p['t']))) for p in base['pairs']}
for ind,P in enumerate(sorted(partitions)):
    ts=set();ps=set();cl=tuple(tuple(V[i] for i in c) for c in P)
    def put(t):
        if t is not None:ts.add(t)
        return t
    def pair(t,u):
        if t is not None and u is not None and abs(t)!=abs(u):ps.add(tuple(sorted((abs(t),abs(u)))))
    for sew in sewings():
        f=lambda q:tau(q,*sew)
        for q in V:put(phase(qsub(q,f(q))))
        for c in cl:
            for n,q in enumerate(c):
                b=qsub(q,f(q));t0=phase(b)
                for h in range(1,6):
                    r=c[(n+h)%30];d=qsub(r,q);bn=qsub(r,f(r));A=local(c,n,h)
                    t1=put(phase(qmul(d,conj(f(d)))))
                    t2=put(phase(qmul(b,conj(bn))))
                    t3=put(phase(qmul(A,f(A))))
                    t4=put(phase(qmul(A,conj(f(A)))))
                    pair(t3,t4);pair(t1,t2);pair(t0,t2)
    assert ts==raw and ps==keys,(ind,len(ts),len(ps))
print('PASS 24-element faithful H24 action; six sewing conjugacy class; all 24 transported four-clock partitions have identical 32 trace / 35 pair classes')
json.dump(dict(group_size=len(seen),subgroup_action_size=len(acts),clock_partitions=len(partitions),trace_classes=len(raw),pair_classes=len(keys)),open('orbit_audit.json','w'),indent=2)
