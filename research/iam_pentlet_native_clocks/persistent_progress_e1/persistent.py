"""Separate V31 persistent-residency progress experiment."""
import inspect,sys
import audit_v31 as base

def adapt(source,mode):
    if mode=='reserved':
        source=source.replace('if cell is None or cell[1] is None or i in pinned:continue','if cell is None or i in pinned:continue')
        source=source.replace("owner,digits=cell;out,*_=execute([(i,j,owner[1][0],digits)],[(duration,[(0,path)])],8)\n                    assert out[0]==digits and j%120 in SUP[owner[1][0]]", """owner,digits=cell
                    if digits is None:
                        assert block in (1,2) and r[4][block-1]==0
                        out={0:None};st['reserved_moves']+=1
                    else:
                        out,*_=execute([(i,j,owner[1][0],digits)],[(duration,[(0,path)])],8)
                    assert out[0]==digits and j%120 in SUP[owner[1][0]]""")
        assert "st['reserved_moves']" in source
    source=source.replace('    result=dict(seed=', '''    if counts!=[steps]*4:
        for d,h in enumerate(heads):
            if counts[d]>=steps:continue
            vals=[];retired=set();states=[]
            for s in DEP[d]:
                x=read_seat(d,s,h[0]);r=records[x];k=OUT[s].index(d)
                states.append(None if r is None else r[4][k])
                if r is None or r[1]!=(x,h[1]) or r[4][k]!=1:continue
                ids=r[2][k+1];retired.update(ids);frame=unpack(m,p.read(ids,r[3][k+1]));vals.append(qm(V[INV[h[0]]],relay(x,h[0],frame)))
            if len(vals)!=2 or counts[d]+1==steps:print('DIAG lane',d,'states',states,'final',counts[d]+1==steps);continue
            nxt=C[h[0]];value=m.unpack(m.add(m.add(m.pack(vals[0]),m.pack(vals[1])),m.pack(inj[d])))
            support={120*j+z for j in range(plates) for z in p.order[nxt]};need=len(pack(m,value))+2*len(pack(m,qm(V[nxt],value)))
            eligible={i for i in support if p.cells[i] is None or i in retired};obs=support-eligible
            counts_kind=Counter('pin' if i in pinned else 'reserved' if p.cells[i][1] is None else 'written' for i in obs)
            free={i for i,c in enumerate(p.cells) if c is None}
            direct=Counter()
            for i in obs:
                if i in pinned:continue
                if any(j not in support and j%120 in SUP[p.cells[i][0][1][0]] for j in free):direct['reserved' if p.cells[i][1] is None else 'written']+=1
            print('DIAG lane',d,'need',need,'eligible',len(eligible),'global_free',len(free),'obstructions',dict(counts_kind),'direct',dict(direct),'seat_busy',records[nxt] is not None,flush=True)
    result=dict(seed=''')
    return source

def run(seed,pins,mode,steps=20,width=128,loss=.2,plates=1):
    code=inspect.getsource(base.live).replace('def live(','def run_live(').replace('    ns=dict(echo.ns,flip=flip);exec(source,ns)','    source=adapt(source,mode)\n    ns=dict(echo.ns,flip=flip);exec(source,ns)')
    ns=dict(base.__dict__,adapt=adapt,mode=mode);exec(code,ns)
    return ns['run_live'](seed,steps,width,loss,plates,pins)
if __name__=='__main__':
    seed,pins=int(sys.argv[1]),int(sys.argv[2]);run(seed,pins,sys.argv[3])
