#!/usr/bin/env python3
"""Exact service-family reconstruction and routing experiment; standard library only.

Copyright (c) 2026 KromeMint. All rights reserved. See repository LICENSE.
Run without -O: python3 silicon/coresident/analysis/verify_service_bridge_families.py
All internal addresses are zero-based; the JSON report uses one-based vertex labels.
No RTL, board timing, or physical packet bandwidth is claimed.
"""
from collections import Counter, deque
from itertools import combinations, permutations
from pathlib import Path
from hashlib import sha256
from math import gcd, isqrt
import argparse
import json

HERE = Path(__file__).resolve().parent
MACHINE = HERE / "machine_init.hex"
TICK = HERE.parent / "interferometer" / "rom_tick.hex"
NUM = 120
ID = tuple(range(NUM))


def signed(word):
    v = int(word, 16)
    return v - 65536 if v >= 32768 else v


def read_carrier():
    v = [tuple(map(signed, line.split()[:8])) for line in MACHINE.read_text().splitlines() if line.strip()]
    c = tuple(int(word, 16) for word in TICK.read_text().split())
    assert len(v) == len(set(v)) == NUM and all(len(x) == 8 for x in v)
    assert sorted(c) == list(ID)
    return v, c


def multiply(a, b):
    # Doubled quaternion coefficients, interleaved (a,b) for a+b*phi;
    # phi^2=phi+1; use Hamilton multiplication exactly.
    sign = ((1,1,1,1),(1,-1,1,-1),(1,-1,-1,1),(1,1,-1,-1))
    idx = ((0,1,2,3),(1,0,3,2),(2,3,0,1),(3,2,1,0))
    out = [0] * 8
    for i in range(4):
        for j in range(4):
            u,v = a[2*i:2*i+2]
            x,y = b[2*j:2*j+2]
            k, s = 2*idx[i][j], sign[i][j]
            out[k] += s*(u*x+v*y)
            out[k+1] += s*(u*y+v*x+v*y)
    assert all(x % 2 == 0 for x in out)
    return tuple(x//2 for x in out)


def compose(p, q):
    return tuple(p[x] for x in q)


def power(p, n):
    r = ID
    for _ in range(n):
        r = compose(p, r)
    return r


def inverse(p):
    return tuple(p.index(i) for i in ID)


def cycle_order(p):
    r = p
    for n in range(1, 121):
        if r == ID:
            return n
        r = compose(p, r)
    raise AssertionError("no return")


def reconstruct():
    v, c = read_carrier()
    addr = {x:i for i,x in enumerate(v)}
    m = tuple(tuple(addr[multiply(a,b)] for b in v) for a in v)
    e, minus = addr[(2,0,0,0,0,0,0,0)], addr[(-2,0,0,0,0,0,0,0)]
    inv = tuple(row.index(e) for row in m)
    right = tuple(tuple(row[h] for row in m) for h in ID)
    orders = tuple(cycle_order(p) for p in right)
    fold = right[minus]
    assert all(v[fold[i]] == tuple(-x for x in v[i]) for i in ID)
    assert cycle_order(c) == 30 and power(c,15) == fold
    cp = [power(c,t) for t in range(30)]
    ci = [inverse(p) for p in cp]

    # Recover the 5/6 decomposition of the ACTUAL committed tick ROM.
    decomps = []
    for b in ID:
        a = m[c[e]][inv[b]]
        if all(c[x] == m[m[a][x]][b] for x in ID):
            decomps.append((a,b))
    assert len(decomps) == 2
    a,b = next((a,b) for a,b in decomps if orders[a] == 5 and orders[b] == 6)
    assert (a+1,b+1) == (2,88)

    k = frozenset(i for i,x in enumerate(v) if not any(x[1::2]))
    assert len(k) == 24
    groups = [k]
    for g in ID:
        h = frozenset(m[m[g][x]][inv[g]] for x in k)
        if h not in groups:
            groups.append(h)
    assert len(groups) == 5
    parts = []
    for h in groups:
        p = []
        for g in ID:
            cell = frozenset(m[g][x] for x in h)
            if cell not in p:
                p.append(cell)
        assert len(p) == 5 and set.union(*(set(cell) for cell in p)) == set(ID)
        assert sum(map(len,p)) == NUM
        parts.append(p)
    working = parts[0]
    owner = tuple(next(j for j,w in enumerate(working) if i in w) for i in ID)
    bridges = [(i,cell,tuple(cell&w for w in working))
               for i,p in enumerate(parts[1:]) for cell in p]
    assert len(bridges) == 20
    assert all(sorted(map(len,ports)) == [0,6,6,6,6] for _,_,ports in bridges)
    assert Counter(len(x&y) for x,y in combinations(sum(parts,[]),2)) == {0:100,6:200}
    intersections = {}
    for i,j in combinations(range(5),2):
        h = groups[i]&groups[j]
        gen = [x for x in h if orders[x] == 6]
        assert len(h) == 6 and len(gen) == 2 and inv[gen[0]] == gen[1]
        assert {power(right[gen[0]],t)[e] for t in range(6)} == h
        intersections[(i,j)] = gen
    assert len({frozenset(g) for g in intersections.values()}) == 10

    # Derive service orbits of all ten distinct H6s; inverse generators are equivalent.
    def mode(h,t):
        return compose(ci[t],compose(right[h],cp[t]))
    orbits = {}
    for h in [min(g) for g in intersections.values()]:
        gs = []
        for t in range(30):
            p = mode(h,t)
            g = p[e]
            assert p == right[g] and orders[g] == 6
            gs.append(min(g,inv[g]))
        orbit = frozenset(gs)
        orbits[orbit] = sorted(x+1 for x in orbit)
    assert sorted(map(len,orbits)) == [1,3,3,3]

    h0 = addr[(1,0,1,0,1,0,1,0)]
    original = [mode(h0,t) for t in range(3)]
    active = {i for i,h in enumerate(groups)
              if sum(p[e] in h for p in original) >= 2}
    assert active == {0,2,4}
    dormant = sorted(set(range(5))-active)
    seeds = [h0]+[min(intersections[(0,i)]) for i in dormant]+[b]
    assert [h+1 for h in seeds] == [105,93,91,88]
    ops = [[(mode(h,t),inverse(mode(h,t))) for t in range(3)] for h in seeds]
    checks = 0
    for s,h in enumerate(seeds):
        for t in range(30):
            assert mode(h,t) == ops[s][t%3][0]
            for sign,p in zip((1,-1),ops[s][t%3]):
                hg = h if sign == 1 else inv[h]
                for x in ID:
                    assert c[m[cp[t][x]][hg]] == cp[(t+1)%30][p[x]]
                    checks += 1
    assert power(right[h0],3) == fold
    assert checks == 28800
    return locals()


def bridge_routes(g, selected):
    """Constrained time-expanded searches. Each tick: one chosen service action or wait, then C."""
    ops, bridges, owner = (g[k] for k in ("ops","bridges","owner"))
    route = {}
    hist, ports_hist = Counter(),Counter()
    families = [Counter() for _ in range(4)]
    routes_by_bridge = [Counter() for _ in bridges]
    for bid,(family,cell,ports) in enumerate(bridges):
        for v in sorted(cell):
            for phase in range(3):
                todo = deque([(v,phase,())])
                seen = {(v,phase)}
                reached = {v:()}
                while todo:
                    x,t,path = todo.popleft()
                    actions = [(x,None,0)]
                    for s in selected:
                        actions += [(ops[s][t][0][x],s,1),(ops[s][t][1][x],s,-1)]
                    for y,s,sign in actions:
                        nxt = (y,(t+1)%3)
                        if y in cell and nxt not in seen:
                            seen.add(nxt)
                            p = path+((y,s,sign),)
                            todo.append((y,nxt[1],p))
                            reached.setdefault(y,p)
                for y in cell-{v}:
                    d = len(reached[y]) if y in reached else "unreachable"
                    hist[d]+=1
                    routes_by_bridge[bid][d]+=1
                for dest,p in enumerate(ports):
                    if not p or dest == owner[v]:
                        continue
                    paths = [reached[y] for y in sorted(p) if y in reached]
                    path = min(paths,key=len) if paths else None
                    d = len(path) if path is not None else "unreachable"
                    ports_hist[d]+=1
                    families[family][d]+=1
                    if path is not None:
                        route.setdefault((v,phase,dest),[]).append((bid,path))
    best_hist,choices = Counter(),Counter()
    best = {}
    for v in ID:
        for phase in range(3):
            for dest in range(5):
                if dest == owner[v]:
                    continue
                k = (v,phase,dest)
                r = route.get(k,[])
                choices[len(r)]+=1
                best_hist[min((len(p) for _,p in r),default="unreachable")]+=1
                if r:
                    best[k] = min(r,key=lambda x:len(x[1]))
    full = sum("unreachable" not in c for c in routes_by_bridge)
    return dict(vertex=hist,port=ports_hist,family_ports=families,best=best_hist,
                bridge_choices=choices,fully_connected=full),best


def port_orbits(g, selected):
    """Whole six-vertex interface, one common action on all three antipodal pairs."""
    bridges, ops,fold = (g[k] for k in ("bridges","ops","fold"))
    census = Counter()
    for _,cell,ports in bridges:
        for i,src in enumerate(ports):
            if not src:
                continue
            orbit = {src}
            todo = deque([(src,0)])
            seen = {(src,0)}
            while todo:
                x,t = todo.popleft()
                actions = [None]+[p for s in selected for p in ops[s][t]]
                for p in actions:
                    y = frozenset(p[v] for v in x) if p is not None else x
                    nxt = (y,(t+1)%3)
                    if y <= cell and nxt not in seen:
                        seen.add(nxt); todo.append(nxt); orbit.add(y)
            census["interfaces"]+=1
            if len(orbit)==4:
                assert set.union(*(set(x) for x in orbit)) == cell
                assert all(len(x&y)==0 for x,y in combinations(orbit,2))
                census["four_disjoint_states"]+=1
                for y in orbit-{src}:
                    assert not y&src
                    assert all(len(y&p)==2 for j,p in enumerate(ports) if p and j!=i)
                    assert all(fold[v] in y for v in y)
                    census["displaced_ternary_states"]+=1
            census["whole_other_ports_reached"]+=sum(p in orbit for j,p in enumerate(ports) if p and j!=i)
    return census


N=11311427
PRIMES=(2,3,5,7,11,13,17,19,23,29,31,37,41,43,47)
REL_COUNT=2048

def relations():
    a0=isqrt(N)+1
    rows=[]
    for arm in "FIO":
        for t in range(REL_COUNT):
            a=a0-1-t if arm=="I" else a0+t
            if a<=0: break
            q=a*a+(N if arm=="O" else -N)
            n,u,mask=abs(q),1,(1<<15 if q<0 else 0)
            for i,p in enumerate(PRIMES):
                e=0
                while n%p==0:
                    n//=p; e+=1
                u*=p**(e//2)
                if e%2: mask|=1<<i
            if n==1:
                rows.append((mask,a,u,1<<len(rows),arm))
    assert len(rows)==21
    return rows


def recognition(g,best,order,phase=0):
    """Serialize the prior projective recognition trace on exact clock routes.

    One attached control token per query, one tick per directory visit.
    Projective arithmetic and payload storage are evaluated functionally, not timed.
    """
    cp,c,m,inv,seeds,owner,working,bridges = (g[k] for k in ("cp","c","m","inv","seeds","owner","working","bridges"))
    masks=[7,56,448,3584,61440]
    common_cache={}
    rows=relations()
    def common(k):
        if k not in common_cache:
            a=1
            for i,p in enumerate(PRIMES):
                if k&(1<<i): a=a*p%N
            common_cache[k]=a
        return common_cache[k]
    def combine(s,r):
        k,x,u,w=s; l,y,v,z,_=r
        return k^l,x*y%N,u*v*common(k&l)%N,w^z
    trie=[{} for _ in range(5)]
    next_id=0
    v=min(working[order[0]])
    t=phase
    route_ticks=local_ticks=0
    used=Counter()
    def transfer(dst):
        nonlocal v,t,route_ticks
        if owner[v]==dst: return
        bid,path=best[(v,t%3,dst)]
        cell=bridges[bid][1]
        assert v in cell
        for y,s,sign in path:
            x=cp[t%30][v]
            if s is not None:
                h=seeds[s]
                x=m[x][h if sign==1 else inv[h]]
            t+=1
            assert c[x]==cp[t%30][y] and y in cell
            v=y
        assert owner[v]==dst
        route_ticks+=len(path); used[bid+1]+=1
    def lookup(s):
        nonlocal next_id,t,local_ticks
        transfer(order[0])
        prefix=-1
        for depth,cid in enumerate(order):
            transfer(cid)
            t+=1; local_ticks+=1
            key=(prefix,s[0]&masks[cid])
            if key not in trie[cid]:
                trie[cid][key]=(next_id,s if depth==4 else None)
                next_id+=1
                if depth==4: return None
            prefix,old=trie[cid][key]
            if depth==4: return old
    ident=(0,1,1,0)
    lookup(ident)
    queue=[ident]
    translations=0
    for s in queue:
        for r in rows:
            translations+=1
            a=combine(s,r)
            b=lookup(a)
            if b is None:
                queue.append(a)
                continue
            x=a[1]*b[2]%N; y=b[1]*a[2]%N
            if x==y or (x+y)%N==0: continue
            factors=sorted((gcd(x-y,N),gcd(x+y,N)))
            assert factors==[1423,7949]
            assert translations==1717 and len(queue)==544
            assert t-phase==route_ticks+local_ticks
            return dict(order=[i+1 for i in order],factors=factors,
                        resident_states=len(queue),translations=translations,
                        directory_records=next_id,route_ticks=route_ticks,local_ticks=local_ticks,
                        total_ticks=t-phase,transfers=sum(used.values()),bridges_used=sorted(used),
                        witness=[[(r[4],r[1]) for r in rows if w&r[3]] for w in (a[3],b[3])])
    raise AssertionError("factor-producing collision absent")


def run():
    g=reconstruct()
    families="WABCD"
    table=[]
    for seed,phases in zip(g["seeds"],g["ops"]):
        table.append(dict(seed=seed+1,coordinates=list(g["v"][seed]),phases=[
            dict(vertex=p[g["e"]]+1,inverse=q[g["e"]]+1,
                 families=[families[i] for i,h in enumerate(g["groups"]) if p[g["e"]] in h])
            for p,q in phases]))
    bridge_table=[]
    for bid,(family,cell,ports) in enumerate(g["bridges"]):
        bridge_table.append(dict(bridge=bid+1,family="ABCD"[family],representative=min(cell)+1,
                         omitted_working_cell=next(i+1 for i,p in enumerate(ports) if not p),
                         vertices=sorted(x+1 for x in cell),
                         antipodal_port_representatives=[sorted(x+1 for x in p if x<g["fold"][x]) for p in ports]))
    configs={}
    for label,selected in (("original",(0,)),("rotating",(0,1,2)),("all",(0,1,2,3))):
        stats,best=bridge_routes(g,selected)
        stats["port_orbits"]=port_orbits(g,selected)
        configs[label]=stats
        expected={"original":(10,{1:240,2:360,3:480,4:240,5:120}),
                  "rotating":(20,{1:720,2:600,3:120}),
                  "all":(20,{1:1200,2:240})}[label]
        assert stats["fully_connected"]==expected[0] and stats["best"]==expected[1]
        if label!="original":
            assert stats["bridge_choices"]=={3:1440}
            assert sum(stats["vertex"].values())==33120 and "unreachable" not in stats["vertex"]
            assert sum(stats["port"].values())==4320 and "unreachable" not in stats["port"]
            assert stats["port_orbits"]["four_disjoint_states"]==80
        # Same 21-relation trace, same 120 permutations for comparable control-routing cost.
        runs=[recognition(g,best,p) for p in permutations(range(5))]
        stats["recognition"]=dict(best=min(runs,key=lambda r:r["total_ticks"]),
                                  worst=max(runs,key=lambda r:r["total_ticks"]),
                                  successful=len(runs),mean_ticks=sum(r["total_ticks"] for r in runs)/len(runs))
    assert configs["rotating"]["recognition"]["successful"]==120
    assert configs["all"]["recognition"]["successful"]==120
    # Negative controls: the fixed 88 seed alone cannot activate both dormant families;
    # a single additional rotating seed cannot make all twenty bridges internally reachable.
    controls={}
    for label,sel in (("original_plus_93",(0,1)),("original_plus_91",(0,2)),("original_plus_88",(0,3))):
        stats,_=bridge_routes(g,sel)
        controls[label]=stats["fully_connected"]
    assert controls=={"original_plus_93":15,"original_plus_91":15,"original_plus_88":10}
    # Fail a planted swap of the temporal ROM, without relying solely on bijectivity.
    bad=list(g["c"]); bad[0],bad[1]=bad[1],bad[0]
    assert power(tuple(bad),15)!=g["fold"]
    return dict(scope="Exact finite-group and abstract control-token simulation; not RTL or board timing.",
                inputs={str(p.relative_to(HERE.parent.parent.parent)):sha256(p.read_bytes()).hexdigest() for p in (MACHINE,TICK)},
                numbering="One-based ROM vertex labels; family W is the rational H24 partition.",
                clock=dict(left=g["a"]+1,right=g["b"]+1,order=30,fold=15),
                service_orbit_sizes=sorted(map(len,g["orbits"])),service_seed_table=table,
                permutation_checks=g["checks"],bridges=bridge_table,configurations=configs,negative_controls=controls)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write",action="store_true",help="Write deterministic JSON alongside the verifier")
    parser.add_argument("--check",action="store_true",help="Compare regenerated JSON to the committed result")
    args=parser.parse_args()
    if not __debug__: raise SystemExit("Run this verifier without -O.")
    report=run()
    def stringify(x):
        if isinstance(x,dict): return {str(k):stringify(v) for k,v in x.items()}
        if isinstance(x,(tuple,list)): return [stringify(v) for v in x]
        return x
    output=json.dumps(stringify(report),indent=2,sort_keys=True)+"\n"
    dest=HERE/"SERVICE_BRIDGE_FAMILIES.json"
    if args.write: dest.write_text(output)
    if args.check: assert dest.read_text()==output,"Committed report differs"
    for label,c in report["configurations"].items():
        print(label, "bridges", c["fully_connected"],"best intercell",dict(c["best"]),
              "recognition ticks",c["recognition"]["best"]["total_ticks"])
    print("PASS: exact geometry, route census, 28,800 permutation checks, recognition, negative controls")
