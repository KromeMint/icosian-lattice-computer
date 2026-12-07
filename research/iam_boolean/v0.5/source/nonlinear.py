"""Exact nonlinear functional projection and bounded Boolean decision DAG.
Truth masks use H24 entry order 00,01,10,11. No expanded ANF is required.
"""
from dataclasses import dataclass, asdict
from collections import defaultdict
from functools import lru_cache
from itertools import product
from heapq import heappush, heappop
from time import perf_counter
from carrier import mask_bits, gate_word, ALPHA, power, truth_vertex, truth_bits
from solver import validate_formula, native_clause_factor, witness_ok, BudgetExceeded

@dataclass(frozen=True)
class Limits:
    max_work:int=3_000_000
    max_nodes:int=300_000
    max_cache:int=500_000
    max_bits:int=4096

@dataclass
class Gate:
    out:int
    args:tuple
    mask:int
    group:tuple
    premises:tuple=()

@dataclass
class Stats:
    groups:int=0
    native_patterns:int=0
    candidates:int=0
    selected:int=0
    nonlinear:int=0
    skipped_cycles:int=0
    free_seeds:int=0
    depth:int=0
    residual_clauses:int=0
    components:int=0
    max_component_width:int=0
    max_support:int=0
    bdd_created:int=0
    bdd_peak:int=0
    bdd_reachable:int=0
    cache_peak:int=0
    work:int=0
    seconds:float=0
    sign_transports:int=0
    sign_normalizations:int=0
    signed_apply_hits:int=0
    factor_states:int=0
    factor_hits:int=0
    complement_conflicts:int=0
    peak_factors:int=0
    unit_folds:int=0
    component_splits:int=0
    equal_branch_counts:int=0
    goal_rewrites:int=0
    goal_clauses:int=0
    single_factor_folds:int=0
    band_folds:int=0

@dataclass
class Result:
    status:str
    count:int|None
    witness:list|None
    n:int
    clauses:int
    stats:Stats
    reason:str|None=None
    def as_dict(self): return asdict(self)

@lru_cache(maxsize=15)
def native_pattern(k, bad):
    c=tuple(-i-1 if bad>>i&1 else i+1 for i in range(k))
    f=native_clause_factor(c)
    for w in range(1<<k):
        if f.evaluate_numerator(w)!=((1<<f.exp) if w!=bad else 0):
            raise ArithmeticError("native clause mismatch")
    return bad

@lru_cache(maxsize=16)
def native_gate(mask):
    bits=mask_bits(mask)
    for x,y in product((0,1),repeat=2):
        if gate_word(bits,x,y)!=power(ALPHA,bits[2*x+y]):
            raise ArithmeticError("native gate mismatch")
    return sum(b<<i for i,b in enumerate(truth_bits(truth_vertex(bits))))

def value(mask,x,y):return (mask>>(2*x+y))&1

def anf(mask):
    a,b,c,d=mask_bits(mask)
    return a,c^a,b^a,a^b^c^d

def compact(args, mask):
    """Use a first input and dummy second for unary gates, or no inputs."""
    a,b,c,d=mask_bits(mask)
    if len(args)==0:return (),15*a
    if a==b==c==d:return (),15*a
    if len(args)==1 or (a==b and c==d):
        return args[:1], (3*a+12*c)
    if a==c and b==d:return args[1:],(3*a+12*b)
    return args,mask

def decode(group, forbidden):
    k=len(group)
    if not 1<=k<=3 or len(forbidden)!=(1<<(k-1)):return []
    out=[]
    for j,y in enumerate(group):
        args=tuple(v for v in group if v!=y)
        table=[]
        for x,z in product((0,1),repeat=2):
            row=(x,z)[:len(args)]
            w=sum(b<<group.index(v) for v,b in zip(args,row))
            allowed=[b for b in (0,1) if (w|(b<<j)) not in forbidden]
            if len(allowed)!=1:break
            table.append(allowed[0])
        if len(table)==4:
            a,m=compact(args,sum(b<<i for i,b in enumerate(table)))
            out.append(Gate(y,a,native_gate(m),group,tuple((group,w) for w in sorted(forbidden))))
    return out

def decode_covered(group, grouped, charge):
    """Recover a graph from a subset of local clauses, including short premises.
    A premise can be consumed only if its forbidden cylinder is contained in
    the graph complement; their union must equal that complement exactly.
    """
    k=len(group)
    if not 1<=k<=3:return []
    premises=[]
    for subset in range(1,1<<k):
        scope=tuple(v for i,v in enumerate(group) if subset>>i&1)
        for bad in grouped.get(scope,()):
            charge()
            cylinder=sum(1<<w for w in range(1<<k)
                         if sum(((w>>group.index(v))&1)<<i for i,v in enumerate(scope))==bad)
            premises.append(((scope,bad),cylinder))
    union=0
    for _,r in premises:union|=r
    if union.bit_count()<(1<<(k-1)):return []
    result=[]
    for j,y in enumerate(group):
        args=tuple(v for v in group if v!=y)
        masks=(0,15) if k==1 else (0,3,12,15) if k==2 else range(16)
        for m in masks:
            charge()
            target=0
            for w in range(1<<k):
                a,b=([w>>group.index(v)&1 for v in args]+[0,0])[:2]
                if w>>j&1!=value(m,a,b):target|=1<<w
            if target&~union:continue
            used=[];cover=0
            for premise,cylinder in premises:
                charge()
                if not cylinder&~target:
                    cover|=cylinder;used.append(premise)
            if cover==target and any(scope==group for scope,_ in used):
                a,m=compact(args,m)
                result.append(Gate(y,a,native_gate(m),group,tuple(sorted(used))))
    return result

def project(n,clauses,stats,charge):
    grouped=defaultdict(set); patterns=set()
    for c in clauses:
        charge()
        s=set(c)
        if any(-v in s for v in s):continue
        vs=tuple(sorted(map(abs,s)))
        bad=sum(1<<i for i,v in enumerate(vs) if -v in s)
        if len(vs)<=3:
            bad=native_pattern(len(vs),bad);patterns.add((len(vs),bad))
        grouped[vs].add(bad)
    stats.groups=len(grouped);stats.native_patterns=len(patterns)
    if () in grouped:return None
    candidates=[]
    for vs,bad in grouped.items():
        charge()
        direct=decode(vs,bad)
        candidates.extend(direct if direct else decode_covered(vs,grouped,charge))
    stats.candidates=len(candidates)
    # Prefer natural forward orientations and then maximize locally, not globally.
    candidates.sort(key=lambda g:(any(v>g.out for v in g.args),-g.out,g.group))
    selected={}; consumed=set()
    def reaches(start,target):
        todo=[start];seen=set()
        while todo:
            charge();v=todo.pop()
            if v==target:return True
            if v in seen:continue
            seen.add(v)
            if v in selected:todo.extend(selected[v].args)
        return False
    for g in candidates:
        charge()
        if g.out in selected or all(p in consumed for p in g.premises):continue
        if any(reaches(v,g.out) for v in g.args):
            stats.skipped_cycles+=1;continue
        selected[g.out]=g;consumed.update(g.premises)
    # Topological order of definitions (dependencies precede outputs).
    children=defaultdict(list);degree={};heap=[]
    for y,g in selected.items():
        degree[y]=sum(v in selected for v in g.args)
        if degree[y]==0:heappush(heap,y)
        for v in g.args:
            if v in selected:children[v].append(y)
    topo=[];depth={}
    while heap:
        y=heappop(heap);topo.append(y)
        depth[y]=1+max((depth.get(v,0) for v in selected[y].args),default=0)
        for z in children[y]:
            degree[z]-=1
            if degree[z]==0:heappush(heap,z)
    if len(topo)!=len(selected):raise ArithmeticError("cyclic projection")
    seeds=tuple(v for v in range(1,n+1) if v not in selected)
    remaining=[tuple(-v if bad>>i&1 else v for i,v in enumerate(vs))
               for vs,rows in sorted(grouped.items())
               for bad in sorted(rows) if (vs,bad) not in consumed]
    stats.selected=len(selected);stats.free_seeds=len(seeds)
    stats.nonlinear=sum(anf(g.mask)[3] for g in selected.values())
    stats.depth=max(depth.values(),default=0);stats.residual_clauses=len(remaining)
    return selected,topo,seeds,remaining

def lift_signed_pair(n,gates,topo,seeds,left,right):
    """Lift a pair of seed assignments via lossless signed ternary gates.
    The resulting pair covers every original coordinate, not just free seeds.
    """
    from ternary import fold,gate,unfold
    from fractions import Fraction
    if len(left)!=len(seeds) or len(right)!=len(seeds) or any(v not in (0,1) for v in tuple(left)+tuple(right)):
        raise ValueError("two Boolean seed assignments required")
    pairs={v:fold(1-2*a,1-2*b) for v,a,b in zip(seeds,left,right)}
    for y in topo:
        g=gates[y];p,q=([pairs[v] for v in g.args]+[(1,0),(1,0)])[:2]
        pairs[y]=gate(mask_bits(g.mask),p,q)
    phase_pairs=[unfold(pairs[v]) for v in range(1,n+1)]
    a,b=([int(p[j]==-1) for p in phase_pairs] for j in (0,1))
    same=sum(s*s for s,d in pairs.values());different=sum(d*d for s,d in pairs.values())
    overlap=Fraction(same-different,n) if n else None
    return a,b,overlap

class BDD:
    def __init__(self, seeds, stats, limits, charge):
        self.seeds=seeds;self.rank={v:i for i,v in enumerate(seeds)}
        self.nodes=[None,None];self.unique={};self.cache={}
        self.stats=stats;self.limits=limits;self.charge=charge
    def top(self,u):return len(self.seeds) if u<2 else self.nodes[u][0]
    def node(self,k,l,h):
        self.charge()
        if l==h:return l
        if min(self.top(l),self.top(h))<=k:raise ArithmeticError("unordered BDD")
        key=(k,l,h)
        if key in self.unique:return self.unique[key]
        if self.stats.bdd_created>=self.limits.max_nodes:raise BudgetExceeded("BDD node budget")
        u=len(self.nodes);self.nodes.append(key);self.unique[key]=u
        self.stats.bdd_created+=1
        self.stats.bdd_peak=max(self.stats.bdd_peak,len(self.unique))
        return u
    def var(self,v):return self.node(self.rank[v],0,1)
    def apply(self,m,a,b):
        self.charge()
        if m in (0,15):return m//15
        if m==12:return a
        if m==10:return b
        if a==b:
            l,h=value(m,0,0),value(m,1,1)
            if l==h:return l
            if (l,h)==(0,1):return a
            m=3;b=0
        if a<2 and b<2:return value(m,a,b)
        if a<2:
            l,h=value(m,a,0),value(m,a,1)
            if l==h:return l
            if (l,h)==(0,1):return b
            m,a,b=3,b,0
        elif b<2:
            l,h=value(m,0,b),value(m,1,b)
            if l==h:return l
            if (l,h)==(0,1):return a
            m,b=3,0
        if value(m,0,1)==value(m,1,0) and a>b:a,b=b,a
        key=(m,a,b)
        if key in self.cache:return self.cache[key]
        k=min(self.top(a),self.top(b))
        al,ah=self.nodes[a][1:] if self.top(a)==k else (a,a)
        bl,bh=self.nodes[b][1:] if self.top(b)==k else (b,b)
        u=self.node(k,self.apply(m,al,bl),self.apply(m,ah,bh))
        if len(self.cache)>=self.limits.max_cache:raise BudgetExceeded("BDD cache budget")
        self.cache[key]=u;self.stats.cache_peak=max(self.stats.cache_peak,len(self.cache))
        return u
    def count_witness(self,root):
        seen=set();todo=[root]
        while todo:
            self.charge();u=todo.pop()
            if u<2 or u in seen:continue
            seen.add(u);todo.extend(self.nodes[u][1:])
        self.stats.bdd_reachable+=len(seen)
        c={0:0,1:1}
        for u in sorted(seen):
            self.charge();k,l,h=self.nodes[u]
            c[u]=(c[l]<<(self.top(l)-k-1))+(c[h]<<(self.top(h)-k-1))
            if c[u].bit_length()>self.limits.max_bits:raise BudgetExceeded("integer bit budget")
        count=c[root]<<self.top(root)
        if count.bit_length()>self.limits.max_bits:raise BudgetExceeded("integer bit budget")
        assignment={};u=root
        while u>=2:
            k,l,h=self.nodes[u]
            assignment[self.seeds[k]]=int(l==0);u=h if l==0 else l
        return count,assignment

def solve_nonlinear(n,clauses,*,limits=Limits(),witness=True,order="reverse",backend="ordinary",goals=False):
    cs=validate_formula(n,clauses);st=Stats();start=perf_counter()
    if backend not in ("ordinary","signed","fused"):raise ValueError("unknown backend")
    if backend!="ordinary":
        from differential import SignedBDD
    if order not in ("reverse","natural"):raise ValueError("unknown order")
    if min(limits.max_nodes,limits.max_work,limits.max_cache,limits.max_bits)<1:raise ValueError("positive limits required")
    def charge():
        st.work+=1
        if st.work>limits.max_work:raise BudgetExceeded("nonlinear work budget")
    def result(status,count,ws=None,reason=None):
        st.seconds=perf_counter()-start
        return Result(status,count,ws,n,len(cs),st,reason)
    try:
        p=project(n,cs,st,charge)
        if p is None:return result("UNSAT",0)
        gates,topo,seeds,residual=p
        if goals:
            from differential import backproject
            residual=backproject(gates,residual,st,charge)
            if residual==[()]:return result("UNSAT",0)
        # Support over-approximation: retained circuits share exact seed values.
        pos={v:i for i,v in enumerate(seeds)}
        supports={v:1<<i for v,i in pos.items()}
        for y in topo:
            charge();s=0
            for v in gates[y].args:s|=supports[v]
            supports[y]=s;st.max_support=max(st.max_support,s.bit_count())
        parent=list(range(len(seeds)))
        def find(i):
            while parent[i]!=i:
                parent[i]=parent[parent[i]];i=parent[i]
            return i
        def indices(m):
            while m:
                b=m&-m;yield b.bit_length()-1;m^=b
        # Unite intersecting supports, including constraints with zero support.
        scoped=[]
        for c in residual:
            charge();s=0
            for v in c:s|=supports[abs(v)]
            scoped.append((c,s))
            if s:
                first=(s&-s).bit_length()-1
                for i in indices(s):
                    charge();parent[find(i)]=find(first)
        components=defaultdict(list);used=0
        for c,s in scoped:
            used|=s
            key=find((s&-s).bit_length()-1) if s else -1
            components[key].append((c,s))
        st.components=len(components)
        unbound=len(seeds)-used.bit_count()
        # Delay free-seed factor until UNSAT has been ruled out.
        count=1;assignment={};toporank={v:i for i,v in enumerate(topo)}
        for rows in components.values():
            mask=0;needed=set();todo=[]
            for c,s in rows:
                mask|=s;todo.extend(map(abs,c))
            while todo:
                charge();v=todo.pop()
                if v in needed:continue
                needed.add(v)
                if v in gates:todo.extend(gates[v].args)
            comp=tuple(seeds[i] for i in indices(mask))
            if order=="reverse":comp=comp[::-1]
            st.max_component_width=max(st.max_component_width,len(comp))
            bdd=(BDD if backend=="ordinary" else SignedBDD)(comp,st,limits,charge)
            nodes={v:bdd.var(v) for v in comp}
            for y in sorted((v for v in needed if v in gates),key=toporank.__getitem__):
                charge()
                g=gates[y];a,b=([nodes[v] for v in g.args]+[0,0])[:2]
                nodes[y]=bdd.apply(g.mask,a,b)
            root=1;factors=[]
            for c,_ in rows:
                clause=0
                for v in c:
                    u=nodes[abs(v)]
                    if v<0:u=bdd.apply(3,u,0)
                    clause=bdd.apply(14,clause,u)
                if backend=="fused":factors.append(clause)
                else:
                    root=bdd.apply(8,root,clause)
                    if root==0:return result("UNSAT",0)
            sub,ws=bdd.count_factors(factors) if backend=="fused" else bdd.count_witness(root)
            if not sub:return result("UNSAT",0)
            count*=sub;assignment.update(ws)
            if count.bit_length()>limits.max_bits:raise BudgetExceeded("integer bit budget")
        if count.bit_length()+unbound>limits.max_bits:raise BudgetExceeded("integer bit budget")
        count<<=unbound
        ws=None
        if witness:
            for v in seeds:assignment.setdefault(v,0)
            for y in topo:
                charge();g=gates[y];a,b=([assignment[v] for v in g.args]+[0,0])[:2]
                assignment[y]=value(g.mask,a,b)
            ws=[assignment[v] for v in range(1,n+1)]
            if not witness_ok(cs,ws):raise ArithmeticError("lifted witness failed")
        return result("SAT",count,ws)
    except (BudgetExceeded,RecursionError) as e:return result("UNKNOWN_BUDGET",None,reason=str(e))
