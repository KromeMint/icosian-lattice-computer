"""Independent complete direct-deficit certificate experiment, host-side matching."""
import inspect
import audit_v31 as audit
from contention_probe import inspect_state

def certificate(p,support,retired,pinned,need):
    deficit=max(0,need-sum(p.cells[i] is None or i in retired for i in support))
    if not deficit:return []
    edges={}
    for i in sorted(support-retired):
        c=p.cells[i]
        if i in pinned or c is None or c[1] is None:continue
        anchor=c[0][1][0]
        edges[i]=[120*k+y for k in range(p.active) for y in p.order[anchor] if 120*k+y not in support and p.cells[120*k+y] is None]
    matched={}
    def augment(i,seen):
        for j in edges[i]:
            if j in seen:continue
            seen.add(j)
            if j not in matched or augment(matched[j],seen):matched[j]=i;return True
        return False
    for i in sorted(edges,key=lambda i:(len(edges[i]),i)):
        augment(i,set())
        if len(matched)==deficit:return sorted((i,j) for j,i in matched.items())
    return None

def run(seed,pins,steps=20,width=128,loss=.2,plates=1,limit=40000):
    source=inspect.getsource(audit.live).replace('80000,lease_ticks=360','limit,lease_ticks=360')
    source=source.replace('    ns=dict(echo.ns,flip=flip);exec(source,ns)', '''    patch('        if protect and repair is None and blocked and (not lease or not moving_lanes):', """        if protect and repair is None and not moving_lanes:
            n=len(blocked);blocked=[b for b in blocked if certificate(p,b[1],b[2],pinned,b[3]) is not None]
            st['certificate_skips']+=n-len(blocked)
        if protect and repair is None and blocked and (not lease or not moving_lanes):""")
    patch('            blocked=[(d,support,retired,need)]', """            blocked=[(d,support,retired,need)]
            if not moving_lanes and certificate(p,support,retired,pinned,need) is None:
                st['lease_max_age']=max(st['lease_max_age'],lease.release(now))
                st['certificate_yields']+=1;repair=None;p.protected=set();p.repair_owner=None;blocked=[]""")
    patch('                options=[]', """                plan=certificate(p,support,retired,pinned,need)
                if not plan:continue
                edges=set(plan);options=[]""")
    patch('                            if j in support or j in p.busy or p.cells[j] is not None:continue', '                            if (i,j) not in edges or j in support or j in p.busy or p.cells[j] is not None:continue')
    source=source.replace('    result=dict(seed=', '    if counts!=[steps]*4:inspect_state(p,records,counts,heads,steps,inj,m,repair,pinned,now)\\n    result=dict(seed=')
    ns=dict(echo.ns,flip=flip,certificate=certificate,inspect_state=inspect_state);exec(source,ns)''')
    ns=dict(audit.__dict__,limit=limit,certificate=certificate,inspect_state=inspect_state);exec(source,ns)
    return ns['live'](seed,steps,width,loss,plates,pins)

if __name__=='__main__':
    import sys
    run(*map(int,sys.argv[1:3]))
