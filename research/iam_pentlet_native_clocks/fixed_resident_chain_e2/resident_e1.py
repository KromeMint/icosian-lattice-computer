"""Independent pinned-memory investigation, no modification of archived code."""
import inspect
import audit_v31 as a
from collections import Counter

def diagnosis(p,records,heads,counts,steps,inj,m,pinned,now,ns):
    C,DEP,OUT,read_seat,pack,unpack,qm,V,INV,relay,tick=(ns[k] for k in ('C','DEP','OUT','read_seat','pack','unpack','qm','V','INV','relay','tick'))
    for d,h in enumerate(heads):
        if counts[d]>=steps:continue
        vals=[];retired=set();status=[]
        for s in DEP[d]:
            x=read_seat(d,s,h[0]);r=records[x];k=OUT[s].index(d)
            status.append(None if r is None else (r[1]==(x,h[1]),r[4][k]))
            if r is None or r[1]!=(x,h[1]) or r[4][k]!=1:continue
            ids=r[2][k+1];retired.update(ids);frame=unpack(m,p.read(ids,r[3][k+1]));vals.append(qm(V[INV[h[0]]],relay(x,h[0],frame)))
        if len(vals)!=2:print('WAIT',d,status,flush=True);continue
        nxt=tick(h,C,1,8)[0];value=m.unpack(m.add(m.add(m.pack(vals[0]),m.pack(vals[1])),m.pack(inj[d])))
        need=0 if counts[d]+1==steps else len(pack(m,value))+2*len(pack(m,qm(V[nxt],value)))
        support={120*j+z for j in range(p.active) for z in p.order[nxt]}
        avail={i for i in support if p.cells[i] is None or i in retired}
        direct=Counter();examples=[]
        for i in support-avail:
            if i in pinned:direct['pin']+=1;continue
            o,v=p.cells[i];anchor=o[1][0]
            opts=[120*j+y for j in range(p.active) for y in p.order[anchor] if 120*j+y not in support and p.cells[120*j+y] is None]
            direct[('written' if v is not None else 'reserved',bool(opts))]+=1
            if opts:examples.append((i,opts[0]))
        print('READY',d,'next',nxt,'need',need,'eligible',len(avail),'global_free',len(p.cells)-p.used,'direct',dict(direct),'examples',examples,'record_occupied',records[nxt] is not None,flush=True)

def viable(p,support,retired,need,pinned):
    if sum(p.cells[i] is None or i in retired for i in support)>=need:return True
    # Ignore transient locks: only an actual free destination can establish viability.
    for i in support-retired-set(pinned):
        cell=p.cells[i]
        if cell is None or cell[1] is None:continue
        anchor=cell[0][1][0]
        if any(j not in support and p.cells[j] is None for j in (120*k+y for k in range(p.active) for y in p.order[anchor])):return True
    return False

src=inspect.getsource(a.live).replace('def live(seed,steps,width,loss,plates,pins):','def live(seed,steps,width,loss,plates,pins,limit=30000,escape=False):')
extra = r"""    patch('    result=dict(seed=', '    if counts!=[steps]*4:diagnosis(p,records,heads,counts,steps,inj,m,pinned,now,globals())\n    result=dict(seed=')
    if escape:
        patch('        if protect and repair is None and blocked and (not lease or not moving_lanes):', "        if protect and repair is not None and not moving_lanes:\n            d,support,retired,need=repair\n            if not viable(p,support,retired,need,pinned):\n                st['lease_max_age']=max(st['lease_max_age'],lease.release(now))\n                st['escape_release']+=1;repair=None;p.protected=set();p.repair_owner=None\n        if protect and repair is None and blocked:\n            good=[b for b in blocked if viable(p,b[1],b[2],b[3],pinned)]\n            st['infeasible_skips']+=len(blocked)-len(good);blocked=good\n        if protect and repair is None and blocked and (not lease or not moving_lanes):")
    ns=dict(echo.ns,flip=flip,diagnosis=diagnosis,viable=viable);exec(source,ns)"""
src=src.replace("    ns=dict(echo.ns,flip=flip);exec(source,ns)",extra)
src=src.replace('False,80000,lease_ticks','False,limit,lease_ticks')
ns=dict(a.__dict__,diagnosis=diagnosis,viable=viable);exec(src,ns);live=ns['live']
if __name__=='__main__':
    import sys
    live(2704,20,128,.2,1,int(sys.argv[1]),int(sys.argv[2]),'escape' in sys.argv[3:])
