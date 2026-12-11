"""Delayed bounded vacancy-chain repair on the fixed-resident audit.
Direct certificate follows contention_residency_e1/contention_match.py.
"""
import inspect
from copy import copy
from collections import Counter,deque
import audit_v31 as audit
from resident_e1 import diagnosis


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


def bounded_chain(p,S,retired,pinned):
    # BFS restricted to one outside intermediate occupied cell; all roots in S.
    def movable(i):return i not in retired and i not in pinned and p.cells[i] is not None and p.cells[i][1] is not None
    roots=sorted(i for i in S if movable(i));parent={i:None for i in roots};queue=deque(roots)
    while queue:
        i=queue.popleft();anchor=p.cells[i][0][1][0]
        for k in range(p.active):
            for y in p.order[anchor]:
                j=120*k+y
                if j in S or j in parent:continue
                if p.cells[j] is None:
                    return [i,j] if parent[i] is None else [parent[i],i,j]
                if parent[i] is None and movable(j):parent[j]=i;queue.append(j)
    return None


def plan(p,S,retired,pinned,need,now,enable_at):
    direct=certificate(p,S,retired,pinned,need)
    if direct is not None:return [list(pair) for pair in direct]
    if now<enable_at:return None
    D=need-sum(p.cells[i] is None or i in retired for i in S)
    b=copy(p);b.cells=p.cells.copy();paths=[]
    for _ in range(D):
        path=bounded_chain(b,S,retired,pinned)
        if path is None:return None
        for i,j in reversed(list(zip(path,path[1:]))):
            assert b.cells[j] is None and j%120 in b.order[b.cells[i][0][1][0]]
            b.cells[j]=b.cells[i];b.cells[i]=None
        paths.append(path)
    assert sum(b.cells[i] is None or i in retired for i in S)>=need
    assert all(b.cells[i]==p.cells[i] for i in set(pinned)|retired)
    assert Counter(c for c in b.cells if c is not None)==Counter(c for c in p.cells if c is not None)
    return paths


def launch(p,f,records,path,S,retired,pinned,d,now,lease,moving_lanes,st,routes,execute,SUP):
    assert len(path) in (2,3) and path[0] in S and not set(path[1:])&S
    assert not set(path)&(set(pinned)|retired) and p.cells[path[-1]] is None
    if set(path)&p.busy:return False
    jobs=[];vertices=set();duration=0
    for i,j in reversed(list(zip(path,path[1:]))):
        cell=p.cells[i];assert cell is not None and cell[1] is not None
        owner,digits=cell;anchor=owner[1][0];assert j%120 in SUP[anchor]
        r=records[anchor];block=owner[2];assert r is not None and r[3][block]==owner
        pos=r[2][block].index(i)
        route=next((q for q in routes(i,j,anchor,True) if not set(q)&p.busy),None)
        if route is None:return False
        cost=(len(route)-1)*33+1;duration+=cost;vertices.update(route)
        jobs.append((i,j,owner,digits,r,block,pos,route,cost))
    if not lease.permits(now,duration):return False
    def finish():
        # No visibility of intermediate vacancy until all reserved transfers finish.
        # Before mutation, check all sources/descriptors and reconstruct all values.
        assert p.cells[path[-1]] is None
        decoded=[]
        for i,j,owner,digits,r,block,pos,route,cost in jobs:
            assert p.cells[i]==(owner,digits) and r[2][block][pos]==i
            out,*_=execute([(i,j,owner[1][0],digits)],[(cost,[(0,route)])],8)
            assert out[0]==digits;decoded.append(out[0])
        before=sum(p.cells[i] is None or i in retired for i in S)
        for (i,j,owner,digits,r,block,pos,route,cost),raw in zip(jobs,decoded):
            assert p.cells[j] is None and r[2][block][pos]==i
            ids=list(r[2][block]);ids[pos]=j;blocks=list(r[2]);blocks[block]=tuple(ids);r[2]=tuple(blocks)
            p.cells[j]=(owner,raw);p.cells[i]=None;st['move']+=1
        assert sum(p.cells[i] is None or i in retired for i in S)==before+1
        p.check();moving_lanes.remove(d)
        st['chain_jobs']+=1;st['chain_cells']+=len(jobs);st['chain_ticks']+=duration
        if len(jobs)==2:
            st['two_move_chains']+=1;print('LIVE_CHAIN',now+duration,path,'cost',duration,flush=True)
    if not f.launch('move',vertices,now,duration,finish):return False
    moving_lanes.add(d);return True


def run(seed=2704,pins=8,limit=80000,enable_at=40000):
    source=inspect.getsource(audit.live).replace('80000,lease_ticks=360','limit,lease_ticks=360')
    source=source.replace('    ns=dict(echo.ns,flip=flip);exec(source,ns)', '''    patch('        if protect and repair is None and blocked and (not lease or not moving_lanes):', """        if protect and repair is None and not moving_lanes:
            n=len(blocked);blocked=[b for b in blocked if plan(p,b[1],b[2],pinned,b[3],now,enable_at) is not None]
            st['certificate_skips']+=n-len(blocked)
        if protect and repair is None and blocked and (not lease or not moving_lanes):""")
    patch('            blocked=[(d,support,retired,need)]', """            blocked=[(d,support,retired,need)]
            if not moving_lanes and plan(p,support,retired,pinned,need,now,enable_at) is None:
                st['lease_max_age']=max(st['lease_max_age'],lease.release(now))
                st['certificate_yields']+=1;repair=None;p.protected=set();p.repair_owner=None;blocked=[]""")
    patch('                options=[]', """                direct=certificate(p,support,retired,pinned,need)
                if direct is None:
                    paths=plan(p,support,retired,pinned,need,now,enable_at)
                    if paths and launch(p,f,records,paths[0],support,retired,pinned,d,now,lease,moving_lanes,st,routes,execute,SUP):
                        last_move=now;break
                    continue
                if not direct:continue
                edges=set(direct);options=[]""")
    patch('                            if j in support or j in p.busy or p.cells[j] is not None:continue', '                            if (i,j) not in edges or j in support or j in p.busy or p.cells[j] is not None:continue')
    patch('        f.advance(now)', """        f.advance(now)
        if now==enable_at:print('INTERVENTION',now,counts,p.used,flush=True)""")
    patch('    result=dict(seed=', '    if counts!=[steps]*4:diagnosis(p,records,heads,counts,steps,inj,m,pinned,now,globals())\\n    result=dict(seed=')
    ns=dict(echo.ns,flip=flip,certificate=certificate,plan=plan,launch=launch,enable_at=enable_at,diagnosis=diagnosis);exec(source,ns)''')
    ns=dict(audit.__dict__,limit=limit,enable_at=enable_at,certificate=certificate,plan=plan,launch=launch,diagnosis=diagnosis);exec(source,ns)
    return ns['live'](seed,20,128,.2,1,pins)

if __name__=='__main__':
    import sys
    run(*map(int,sys.argv[1:]))
