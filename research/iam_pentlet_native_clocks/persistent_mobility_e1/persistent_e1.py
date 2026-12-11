"""Persistent owner mobility investigation, isolated from V31 and service line."""
import inspect,sys
import audit_v31 as audit

def terminal(p,records,heads,counts,steps,inj,m,pinned,ns):
    DEP,OUT,read_seat,pack,qm,V,INV,relay,unpack,C,tick=[ns[k] for k in ('DEP','OUT','read_seat','pack','qm','V','INV','relay','unpack','C','tick')]
    for d,h in enumerate(heads):
        if counts[d]>=steps:continue
        retired=set();vals=[]
        for s in DEP[d]:
            x=read_seat(d,s,h[0]);r=records[x];k=OUT[s].index(d)
            if r is None or r[1]!=(x,h[1]) or r[4][k]!=1:break
            ids=r[2][k+1];retired.update(ids);frame=unpack(m,p.read(ids,r[3][k+1]));vals.append(qm(V[INV[h[0]]],relay(x,h[0],frame)))
        if len(vals)!=2:continue
        nxt=tick(h,C,1,8)[0];q=m.unpack(m.add(m.add(m.pack(vals[0]),m.pack(vals[1])),m.pack(inj[d])))
        need=len(pack(m,q))+2*len(pack(m,qm(V[nxt],q)))
        support={120*j+y for j in range(p.active) for y in p.order[nxt]}
        free={i for i,c in enumerate(p.cells) if c is None};avail=support&(free|retired)
        blockers=support-avail;kinds={k:0 for k in ('pin','reserved','written')};moves={k:0 for k in kinds}
        for i in blockers:
            o,v=p.cells[i];kind='pin' if i in pinned else 'reserved' if v is None else 'written';kinds[kind]+=1
            anchor=o[1] if kind=='pin' else o[1][0]
            if any(j%120 in p.order[anchor] for j in free-support):moves[kind]+=1
        print('TERMINAL',d,'counts',counts,'need',need,'available',len(avail),'free',len(free),'blockers',kinds,'direct_sources',moves,flush=True)

def modify(source,mode):
    def patch(a,b):
        nonlocal source
        assert source.count(a)==1,a;source=source.replace(a,b)
    patch('    result=dict(seed=', '    if any(records):terminal(p,records,heads,counts,steps,inj,m,pinned,globals())\n    result=dict(seed=')
    if mode=='mobile':
        patch('if cell is None or cell[1] is None or i in pinned:continue','if cell is None or cell[1] is None:continue')
        patch('owner,digits=cell;anchor=owner[1][0]\n                    r=records[anchor];assert r is not None and r[3][owner[2]]==owner\n                    block=owner[2];pos=r[2][block].index(i)', '''owner,digits=cell;anchor=owner[1] if i in pinned else owner[1][0]
                    if i in pinned:r=block=pos=None
                    else:
                        r=records[anchor];assert r is not None and r[3][owner[2]]==owner
                        block=owner[2];pos=r[2][block].index(i)''')
        patch('assert p.cells[i]==cell and p.cells[j] is None and r[2][block][pos]==i','assert p.cells[i]==cell and p.cells[j] is None and (i in pinned if r is None else r[2][block][pos]==i)')
        patch('owner,digits=cell;out,*_=execute([(i,j,owner[1][0],digits)],[(duration,[(0,path)])],8)','owner,digits=cell;anchor=owner[1] if r is None else owner[1][0];out,*_=execute([(i,j,anchor,digits)],[(duration,[(0,path)])],8)')
        patch('j%120 in SUP[owner[1][0]]','j%120 in SUP[anchor]')
        patch('ids=list(r[2][block]);ids[pos]=j;blocks=list(r[2]);blocks[block]=tuple(ids);r[2]=tuple(blocks)', '''if r is None:
                        assert pinned[i]==cell;pinned[j]=pinned.pop(i);st['pin_moves']+=1
                    else:
                        ids=list(r[2][block]);ids[pos]=j;blocks=list(r[2]);blocks[block]=tuple(ids);r[2]=tuple(blocks)''')
    return source

def run(seed,pins,mode='fixed',steps=20,width=128,loss=.2,plates=1,limit=80000):
    text=inspect.getsource(audit.live)
    text=text.replace('    ns=dict(echo.ns,flip=flip);exec(source,ns)', '    source=modify(source,mode)\n    ns=dict(echo.ns,flip=flip,terminal=terminal);exec(source,ns)')
    text=text.replace('False,80000,lease_ticks','False,limit,lease_ticks')
    ns=dict(audit.__dict__,terminal=terminal,modify=modify,mode=mode,limit=limit);exec(text,ns)
    return ns['live'](seed,steps,width,loss,plates,pins)

if __name__=='__main__':
    seed,pins=int(sys.argv[1]),int(sys.argv[2]);mode=sys.argv[3] if len(sys.argv)>3 else 'fixed';run(seed,pins,mode)
