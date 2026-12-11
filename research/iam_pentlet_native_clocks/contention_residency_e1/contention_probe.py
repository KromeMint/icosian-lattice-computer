import inspect, audit_v31 as a
from collections import Counter

def inspect_state(p,records,counts,heads,steps,inj,m,repair,pinned,now):
    v=a.echo.v.v.v
    print('STATE',now,counts,'free',len(p.cells)-p.used,'repair',None if repair is None else repair[0],flush=True)
    for d,h in enumerate(heads):
        if counts[d]>=steps:continue
        vals=[];retired=set();states=[]
        for s in v.DEP[d]:
            x=v.read_seat(d,s,h[0]);r=records[x];k=v.OUT[s].index(d)
            if r is None or r[1]!=(x,h[1]) or r[4][k]!=1:states.append((s,None if r is None else r[4][k]));continue
            ids=r[2][k+1];retired.update(ids);frame=v.unpack(m,p.read(ids,r[3][k+1]));vals.append(v.qm(v.V[v.INV[h[0]]],v.relay(x,h[0],frame)))
        if len(vals)!=2:print('not ready',d,states,flush=True);continue
        nxt=v.tick(h,v.C,1,8)[0];q=m.unpack(m.add(m.add(m.pack(vals[0]),m.pack(vals[1])),m.pack(inj[d])))
        need=len(v.pack(m,q))+2*len(v.pack(m,v.qm(v.V[nxt],q)))
        S={120*j+y for j in range(p.active) for y in p.order[nxt]};F={i for i,c in enumerate(p.cells) if c is None}
        avail=len(S&(F|retired));others=S-F-retired
        by=Counter('pin' if i in pinned else 'reserved' if p.cells[i][1] is None else 'written' for i in others)
        edges=Counter()
        for i in others:
            if i in pinned:continue
            anchor=p.cells[i][0][1][0];options={120*j+y for j in range(p.active) for y in p.order[anchor]} & (F-S)
            edges['reserved' if p.cells[i][1] is None else 'written']+=len(options)
        print('ready',d,'next',nxt,'need',need,'avail',avail,'deficit',max(0,need-avail),'occupants',dict(by),'direct_edges',dict(edges),'next_occupied',records[nxt] is not None,flush=True)

src=inspect.getsource(a.live).replace('80000,lease_ticks=360','40000,lease_ticks=360')
src=src.replace("    ns=dict(echo.ns,flip=flip);exec(source,ns)", "    source=source.replace('    result=dict(seed=', '    if counts!=[steps]*4:inspect_state(p,records,counts,heads,steps,inj,m,repair,pinned,now)\\n    result=dict(seed=')\n    ns=dict(echo.ns,flip=flip,inspect_state=inspect_state);exec(source,ns)")
ns=dict(a.__dict__,inspect_state=inspect_state);exec(src,ns)
if __name__=='__main__':
    import sys
    ns['live'](2704,20,128,.2,1,int(sys.argv[1]))
