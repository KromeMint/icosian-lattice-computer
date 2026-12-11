"""Offline vacancy-chain diagnostic only; no mutation of live cells/descriptors."""
from collections import deque,Counter
from copy import copy
import contention_match as experiment
from contention_probe import inspect_state
from contention_match import certificate
import audit_v31 as audit

def chain(p,S,retired,pinned):
    def movable(i):return i not in retired and i not in pinned and p.cells[i] is not None and p.cells[i][1] is not None
    roots=sorted(i for i in S if movable(i));parent={i:None for i in roots};queue=deque(roots)
    while queue:
        i=queue.popleft();anchor=p.cells[i][0][1][0]
        for k in range(p.active):
            for y in p.order[anchor]:
                j=120*k+y
                if j in S or j in parent:continue
                if p.cells[j] is None:
                    path=[j,i]
                    while parent[path[-1]] is not None:path.append(parent[path[-1]])
                    return list(reversed(path))
                if movable(j):parent[j]=i;queue.append(j)
    return None

def diagnose(p,records,counts,heads,steps,inj,m,repair,pinned,now):
    inspect_state(p,records,counts,heads,steps,inj,m,repair,pinned,now)
    v=audit.echo.v.v.v
    for d,h in enumerate(heads):
        if counts[d]>=steps:continue
        vals=[];retired=set()
        for s in v.DEP[d]:
            x=v.read_seat(d,s,h[0]);r=records[x];k=v.OUT[s].index(d)
            if r is None or r[1]!=(x,h[1]) or r[4][k]!=1:break
            ids=r[2][k+1];retired.update(ids);frame=v.unpack(m,p.read(ids,r[3][k+1]));vals.append(v.qm(v.V[v.INV[h[0]]],v.relay(x,h[0],frame)))
        if len(vals)!=2:continue
        nxt=v.tick(h,v.C,1,8)[0];q=m.unpack(m.add(m.add(m.pack(vals[0]),m.pack(vals[1])),m.pack(inj[d])))
        need=len(v.pack(m,q))+2*len(v.pack(m,v.qm(v.V[nxt],q)))
        S={120*j+y for j in range(p.active) for y in p.order[nxt]}
        avail=sum(p.cells[i] is None or i in retired for i in S);D=max(0,need-avail)
        max_direct=next(k for k in range(D,-1,-1) if certificate(p,S,retired,pinned,avail+k) is not None)
        b=copy(p);b.cells=p.cells.copy();paths=[]
        before=Counter(c for c in p.cells if c is not None)
        for _ in range(D):
            path=chain(b,S,retired,pinned)
            if path is None:break
            old=sum(b.cells[i] is None or i in retired for i in S)
            for i,j in reversed(list(zip(path,path[1:]))):
                assert b.cells[j] is None and j%120 in b.order[b.cells[i][0][1][0]]
                b.cells[j]=b.cells[i];b.cells[i]=None
            assert sum(b.cells[i] is None or i in retired for i in S)==old+1
            assert all(b.cells[i]==p.cells[i] for i in set(pinned)|retired)
            paths.append(path)
        assert Counter(c for c in b.cells if c is not None)==before
        print('ESCAPE',d,'deficit',D,'max_direct_capped',max_direct,'recovered',len(paths),'moves',sum(len(x)-1 for x in paths),'paths',paths,flush=True)

if __name__=='__main__':
    experiment.inspect_state=diagnose
    experiment.run(2704,8)
