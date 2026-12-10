#!/usr/bin/env python3
"""Inspect timed-out states; test collective retirement feasibility by Hall's condition."""
import scarcity_v23 as sc
import predict_v22 as v
from collections import Counter
from itertools import combinations

def diagnose(p,records,counts,steps,heads,inj,m,now):
    ready=[];retired=set();status=Counter(z for r in records if r is not None for z in r[4])
    for d,h in enumerate(heads):
        if counts[d]>=steps:continue
        vals=[];old=set()
        for s in v.DEP[d]:
            x=v.read_seat(d,s,h[0]);r=records[x];k=v.OUT[s].index(d)
            if r is None or r[1]!=(x,h[1]) or r[4][k]!=1:break
            ids=r[2][k+1];old.update(ids)
            frame=v.unpack(m,p.read(ids,r[3][k+1]));vals.append(v.qm(v.V[v.INV[h[0]]],v.relay(x,h[0],frame)))
        nxt=v.tick(h,v.C,1,8)[0]
        if len(vals)!=2 or (counts[d]+1<steps and records[nxt] is not None):continue
        q=m.unpack(m.add(m.add(m.pack(vals[0]),m.pack(vals[1])),m.pack(inj[d])))
        need=0 if counts[d]+1==steps else len(v.pack(m,q))+2*len(v.pack(m,v.qm(v.V[nxt],q)))
        support={120*j+y for j in range(p.active) for y in p.order[nxt]}
        solo=sum(p.cells[i] is None or i in old for i in support)
        ready.append((d,need,support,solo));retired.update(old)
    free={i for i,c in enumerate(p.cells[:120*p.active]) if c is None}
    eligible=free|retired;worst=0;witness=()
    for n in range(1,len(ready)+1):
        for subset in combinations(ready,n):
            deficit=sum(r[1] for r in subset)-len(eligible&set.union(*(r[2] for r in subset)))
            if deficit>worst:worst=deficit;witness=tuple(r[0] for r in subset)
    # Offline diagnostic: direct relocation of non-retiring cells in the
    # target support to currently free cells outside it, preserving owner support.
    if len(ready)==1 and worst:
        _,need,support,solo=ready[0]
        candidates={i:[j for j in sorted(free-support) if j%120 in v.SUP[p.cells[i][0][1][0]]]
                    for i in sorted(support-eligible)}
        matched={}
        def augment(i,seen):
            for j in candidates[i]:
                if j in seen:continue
                seen.add(j)
                if j not in matched or augment(matched[j],seen):matched[j]=i;return True
            return False
        for i in candidates:augment(i,set())
        assert len(set(matched.values()))==len(matched)
        print('RELOCATION', 'deficit',worst,'direct_moves_possible',len(matched),'feasible',len(matched)>=worst,flush=True)
    print('DIAG',now,'counts',counts,'link_states',dict(sorted(status.items())),'global_free',len(free),'ready_need_solo',[(d,n,s) for d,n,_,s in ready],'collective_deficit',worst,'witness',witness,flush=True)

src=sc.src.replace('    done=counts==[steps]*4 and not any(records)','    if counts!=[steps]*4:diagnose(p,records,counts,steps,heads,inj,m,now)\n    done=counts==[steps]*4 and not any(records)')
ns=dict(sc.ns,diagnose=diagnose)
exec(src,ns)
run=ns['run']
if __name__=='__main__':
    for seed in range(301,307):
        for mode in (3,4):run(128,.35,150,seed,2,0,0,reuse=mode,limit=2500)
