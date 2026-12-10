#!/usr/bin/env python3
"""Owner-preserving digit relocation at quiescent allocation stalls."""
import scarcity_v23 as sc
import predict_v22 as v

def inventory(p,records):
    live={}
    for r in records:
        if r is None:continue
        for k,(ids,owner) in enumerate(zip(r[2],r[3])):
            if k and r[4][k-1]>=2:continue
            for j,i in enumerate(ids):
                assert i not in live and p.cells[i][0]==owner
                assert i%120 in v.SUP[owner[1][0]]
                live[i]=(r,k,j)
    assert set(live)=={i for i,c in enumerate(p.cells) if c is not None}
    return live

def plan(p,support,retired,need):
    free={i for i,c in enumerate(p.cells[:120*p.active]) if c is None}
    deficit=max(0,need-len(support&(free|retired)))
    available=free-support; moves=[]
    for i in sorted(support-free-retired):
        if len(moves)==deficit:break
        owner,_=p.cells[i]
        options=[j for j in available if j%120 in v.SUP[owner[1][0]]]
        if options:
            j=min(options,key=lambda j:(j//120!=i//120,j))
            moves.append((i,j));available.remove(j)
    return moves if len(moves)==deficit else None

def recover(p,records,counts,steps,heads,inj,m,now,st):
    if any(z in (0,2) for r in records if r is not None for z in r[4]):return
    choices=[]
    for d,h in enumerate(heads):
        if counts[d]>=steps:continue
        vals=[];retired=set()
        for s in v.DEP[d]:
            x=v.read_seat(d,s,h[0]);r=records[x];k=v.OUT[s].index(d)
            if r is None or r[1]!=(x,h[1]) or r[4][k]!=1:break
            ids=r[2][k+1];retired.update(ids)
            frame=v.unpack(m,p.read(ids,r[3][k+1]));vals.append(v.qm(v.V[v.INV[h[0]]],v.relay(x,h[0],frame)))
        nxt=v.tick(h,v.C,1,8)[0]
        if len(vals)!=2 or counts[d]+1==steps or records[nxt] is not None:continue
        q=m.unpack(m.add(m.add(m.pack(vals[0]),m.pack(vals[1])),m.pack(inj[d])))
        need=len(v.pack(m,q))+2*len(v.pack(m,v.qm(v.V[nxt],q)))
        support={120*j+y for j in range(p.active) for y in p.order[nxt]}
        moves=plan(p,support,retired,need)
        if moves:choices.append((len(moves),d,moves,support,retired,need))
    if not choices:
        st['unresolved']+=1;return
    n,d,moves,support,retired,need=min(choices)
    live=inventory(p,records)
    before={(r[3][k],j):p.cells[i] for i,(r,k,j) in live.items()}
    assert len({i for i,j in moves})==len({j for i,j in moves})==n
    for i,j in moves:
        assert i in support-retired and j not in support and p.cells[j] is None
        assert j%120 in v.SUP[p.cells[i][0][1][0]]
    for i,j in moves:
        r,k,pos=live[i];ids=list(r[2][k]);assert ids[pos]==i
        ids[pos]=j;blocks=list(r[2]);blocks[k]=tuple(ids);r[2]=tuple(blocks)
        p.cells[j]=p.cells[i];p.cells[i]=None
    after=inventory(p,records)
    assert before=={(r[3][k],j):p.cells[i] for i,(r,k,j) in after.items()}
    assert sum(p.cells[i] is None or i in retired for i in support)>=need
    p.check();st['recoveries']+=1;st['moves']+=n
    st['cross_plate']+=sum(i//120!=j//120 for i,j in moves)
    print('RECOVER',now,'counts',counts,'lane',d,'moves',n,'free',120*p.active-p.used,flush=True)

src=sc.src.replace('limit=3000):','limit=3000,recover_at=2500):')
src=src.replace('order=list(range(4));','prior_commits=sum(counts);order=list(range(4));')
src=src.replace('        p.check()\n        if counts','        p.check()\n        if blocked and p.active==plates and now>=recover_at and sum(counts)==prior_commits:recover(p,records,counts,steps,heads,inj,m,now,st)\n        if counts')
src=src.replace("transactions=getattr(p,'transactions',0)","transactions=getattr(p,'transactions',0),recoveries=st['recoveries'],moves=st['moves'],cross_plate=st['cross_plate'],unresolved=st['unresolved']")
ns=dict(sc.ns,recover=recover);exec(src,ns);run=ns['run']

if __name__=='__main__':
    import sys
    when=int(sys.argv[1]) if len(sys.argv)>1 else 2500
    for seed in range(301,307):
        for mode in (3,4):run(128,.35,150,seed,2,0,0,reuse=mode,limit=5000,recover_at=when)
