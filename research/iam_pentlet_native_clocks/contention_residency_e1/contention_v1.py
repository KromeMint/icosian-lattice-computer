"""V31 contention experiment: distinguish geometric impossibility from transient locks."""
import inspect
import audit_v31 as audit
from contention_probe import inspect_state

def possible(p,support,retired,pinned,need):
    """True if a direct owner-preserving evacuation is geometrically available.
    Ignore temporary vertex locks; immovable pins and unwritten reservations stay put.
    """
    if sum(p.cells[i] is None or i in retired for i in support)>=need:return True
    for i in support-retired:
        c=p.cells[i]
        if i in pinned or c is None or c[1] is None:continue
        anchor=c[0][1][0]
        for k in range(p.active):
            for y in p.order[anchor]:
                j=120*k+y
                if j not in support and p.cells[j] is None:return True
    return False

def run(seed,pins,mode,steps=20,width=128,loss=.2,plates=1,limit=40000):
    source=inspect.getsource(audit.live)
    source=source.replace('80000,lease_ticks=360','limit,lease_ticks=360')
    source=source.replace('    ns=dict(echo.ns,flip=flip);exec(source,ns)', '''    if mode:
        patch('        if protect and repair is None and blocked and (not lease or not moving_lanes):', """        if protect and repair is None and not moving_lanes:
            n=len(blocked);blocked=[b for b in blocked if possible(p,b[1],b[2],pinned,b[3])]
            st['infeasible_skips']+=n-len(blocked)
        if protect and repair is None and blocked and (not lease or not moving_lanes):""")
        if mode==2:
            patch('            blocked=[(d,support,retired,need)]', """            blocked=[(d,support,retired,need)]
            if not moving_lanes and not possible(p,support,retired,pinned,need):
                st['lease_max_age']=max(st['lease_max_age'],lease.release(now))
                st['infeasible_yields']+=1;repair=None;p.protected=set();p.repair_owner=None;blocked=[]""")
    source=source.replace('    result=dict(seed=', '    if counts!=[steps]*4:inspect_state(p,records,counts,heads,steps,inj,m,repair,pinned,now)\\n    result=dict(seed=')
    ns=dict(echo.ns,flip=flip,possible=possible,inspect_state=inspect_state);exec(source,ns)''')
    ns=dict(audit.__dict__,mode=mode,limit=limit,possible=possible,inspect_state=inspect_state);exec(source,ns)
    return ns['live'](seed,steps,width,loss,plates,pins)

if __name__=='__main__':
    import sys
    seed,pins,mode=map(int,sys.argv[1:4]);run(seed,pins,mode)
