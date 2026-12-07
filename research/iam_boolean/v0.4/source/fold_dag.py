"""Exact weighted branch-DAG representation of signed folds.

A node stores (v, low, high), i.e. S+D and S-D rather than expanded S,D.
An edge (w,id) carries a common nonnegative integer scale. This is an
invertible change of basis, not a truncation of differential information.
All factors are nonnegative integer partial counts; elimination sums the
two branches instead of averaging them. Common gcds factor edge scales.
"""
from dataclasses import dataclass,field,asdict
from math import gcd
from time import perf_counter
from solver import validate_formula,clause_factor,witness_ok,BudgetExceeded
from itertools import product

ZERO=(0,0)
ONE=(1,0)

@dataclass(frozen=True)
class DAGLimits:
    max_nodes:int=300_000
    max_work:int=3_000_000
    max_bits:int=4096
    max_cache:int=500_000
    gc_threshold:int=75_000
    def __post_init__(self):
        if min(self.max_nodes,self.max_work,self.max_bits,self.max_cache)<1 or self.gc_threshold<0:
            raise ValueError("DAG budgets must be positive")

@dataclass
class DAGStats:
    native_clauses:int=0
    generic_clauses:int=0
    apply_calls:int=0
    mul_calls:int=0
    fused_calls:int=0
    fused_cache_hits:int=0
    fused_zero_terms:int=0
    peak_fused_arity:int=0
    peak_cache_key_slots:int=0
    cache_flushes:int=0
    cache_entries_evicted:int=0
    add_calls:int=0
    mul_cache_hits:int=0
    add_cache_hits:int=0
    unique_hits:int=0
    equal_branches:int=0
    gcd_folds:int=0
    nodes_created:int=0
    peak_arena_nodes:int=0
    collections:int=0
    reclaimed_nodes:int=0
    gc_node_visits:int=0
    peak_saved_roots:int=0
    peak_cache_entries:int=0
    peak_weight_bits:int=0
    peak_frontier:int=0
    peak_reachable_nodes:int=0
    peak_reachable_bucket_nodes:int=0
    peak_active_factors:int=0
    differential_buckets:int=0
    eliminated_variables:int=0
    witness_node_visits:int=0
    elimination_order:list=field(default_factory=list)
    elapsed_ms:float=0

@dataclass
class DAGResult:
    status:str
    count:int|None
    witness:list|None
    n:int
    clauses:int
    stats:DAGStats
    reason:str|None=None
    def as_dict(self):return asdict(self)

def make_order(n,clauses,order):
    if order=="natural":return list(range(n))
    if order!="min-frontier":raise ValueError("unknown order")
    # Static graph reduction: elimination order also fixes DAG variable order.
    # The predicted scope may overestimate true support after cancellations.
    adj=[0]*n
    for row in clauses:
        lits=set(row)
        if any(-v in lits for v in lits):continue
        mask=0
        for v in lits:mask|=1<<(abs(v)-1)
        for v in lits:
            i=abs(v)-1;adj[i]|=mask&~(1<<i)
    rem=(1<<n)-1;out=[]
    while rem:
        r=rem;best=None
        while r:
            bit=r&-r;r^=bit;i=bit.bit_length()-1
            neighbors=adj[i]&rem
            # Tie-break by number of new fill edges.
            fill=0;a=neighbors
            while a:
                b=a&-a;a^=b
                fill+=(a&~adj[b.bit_length()-1]).bit_count()
            q=(neighbors.bit_count(),fill,i)
            if best is None or q<best:best=q
        i=best[-1];rem^=1<<i;nn=adj[i]&rem;r=nn
        while r:
            b=r&-r;r^=b;j=b.bit_length()-1;adj[j]|=nn&~b
        out.append(i)
    return out

class FoldDAG:
    def __init__(self,n,order,limits=DAGLimits(),join="fused",cache_policy="stop"):
        self.n=n;self.order=order;self.rank={v:i for i,v in enumerate(order)}
        self.limit=limits;self.stats=DAGStats();self.join=join;self.cache_policy=cache_policy
        # Terminal represents 1. Edge weight zero represents zero.
        self.nodes=[None];self.support=[0]
        self.unique={};self.mc={};self.ac={};self.fc={};self.cache_key_slots=0
    def check_weight(self,w):
        if w<0:raise ArithmeticError("negative count edge")
        b=w.bit_length();self.stats.peak_weight_bits=max(self.stats.peak_weight_bits,b)
        if b>self.limit.max_bits:raise BudgetExceeded("DAG weight bit budget exceeded")
    def tick(self,op):
        s=self.stats
        if s.apply_calls>=self.limit.max_work:raise BudgetExceeded("DAG apply work budget exceeded")
        s.apply_calls+=1
        if op=="mul":s.mul_calls+=1
        elif op=="add":s.add_calls+=1
        elif op=="fused":s.fused_calls+=1
        else:raise ArithmeticError("invalid apply operation")
    def scale(self,w,edge):
        if not w or not edge[0]:return ZERO
        v=w*edge[0];self.check_weight(v)
        return (v,edge[1])
    def top(self,e):return self.nodes[e[1]][0] if e[1] else self.n
    def scope(self,e):return self.support[e[1]]
    def intern(self,r,lo,hi):
        if lo==hi:self.stats.equal_branches+=1;return lo
        # Reduction by common integer content preserves every branch value.
        g=gcd(lo[0],hi[0])
        if not g:raise ArithmeticError("unreduced zero node")
        if g>1:self.stats.gcd_folds+=1
        l=(lo[0]//g,lo[1]);h=(hi[0]//g,hi[1])
        if self.top(l)<=r or self.top(h)<=r:raise ArithmeticError("ordered node invariant")
        key=(r,l,h)
        j=self.unique.get(key)
        if j is None:
            if len(self.nodes)-1>=self.limit.max_nodes:raise BudgetExceeded("DAG unique node budget exceeded")
            j=len(self.nodes);self.nodes.append(key);self.unique[key]=j
            self.support.append((1<<r)|self.scope(l)|self.scope(h))
            self.stats.nodes_created+=1
            self.stats.peak_arena_nodes=max(self.stats.peak_arena_nodes,len(self.nodes)-1)
        else:self.stats.unique_hits+=1
        self.check_weight(g);return g,j
    def branch(self,e,r):
        t=self.top(e)
        if t>r:return e,e
        if t<r:raise ArithmeticError("cofactor requested below root")
        _,a,b=self.nodes[e[1]]
        return self.scale(e[0],a),self.scale(e[0],b)
    def cache(self,cache,key,result):
        entries=len(self.mc)+len(self.ac)+len(self.fc)
        if entries>=self.limit.max_cache:
            if self.cache_policy=="stop":raise BudgetExceeded("DAG apply cache budget exceeded")
            # These memo entries are performance hints, never retained
            # factor roots. Eviction does not change any mathematical state.
            self.stats.cache_flushes+=1;self.stats.cache_entries_evicted+=entries
            self.mc.clear();self.ac.clear();self.fc.clear();self.cache_key_slots=0
            entries=0
        cache[key]=result
        self.stats.peak_cache_entries=max(self.stats.peak_cache_entries,entries+1)
        # Count stored scalar key components (not Python bytes) including
        # variable-length fused operand lists.
        slots=sum(1+len(ids) for w,ids in key) if cache is self.fc else (2 if cache is self.mc else 4)
        self.cache_key_slots+=slots
        self.stats.peak_cache_key_slots=max(self.stats.peak_cache_key_slots,self.cache_key_slots)
    def mul(self,a,b):
        self.tick("mul")
        if not a[0] or not b[0]:return ZERO
        if not a[1]:return self.scale(a[0],b)
        if not b[1]:return self.scale(b[0],a)
        w=a[0]*b[0];self.check_weight(w)
        u,v=sorted((a[1],b[1]));key=(u,v)
        if key in self.mc:self.stats.mul_cache_hits+=1;return self.scale(w,self.mc[key])
        a=(1,u);b=(1,v);r=min(self.top(a),self.top(b))
        a0,a1=self.branch(a,r);b0,b1=self.branch(b,r)
        c=self.intern(r,self.mul(a0,b0),self.mul(a1,b1))
        self.cache(self.mc,key,c)
        return self.scale(w,c)
    def add(self,a,b):
        self.tick("add")
        if not a[0]:return b
        if not b[0]:return a
        if a[1]==b[1]:
            w=a[0]+b[0];self.check_weight(w);return w,a[1]
        g=gcd(a[0],b[0]);a=(a[0]//g,a[1]);b=(b[0]//g,b[1])
        key=tuple(sorted((a,b)))
        if key in self.ac:self.stats.add_cache_hits+=1;return self.scale(g,self.ac[key])
        r=min(self.top(a),self.top(b))
        a0,a1=self.branch(a,r);b0,b1=self.branch(b,r)
        c=self.intern(r,self.add(a0,b0),self.add(a1,b1))
        self.cache(self.ac,key,c)
        return self.scale(g,c)
    def pack_product(self,edges):
        """Canonical scalar and multiset of normalized subfunctions."""
        w=1;ids=[]
        for v,j in edges:
            if not v:
                self.stats.fused_zero_terms+=1
                return 0,()
            w*=v;self.check_weight(w)
            if j:ids.append(j)
        return w,tuple(sorted(ids))
    def cofactor_product(self,term,r,side):
        w,ids=term;out=[]
        for j in ids:
            e=(1,j)
            if self.top(e)==r:e=self.nodes[j][1+side]
            if not e[0]:
                self.stats.fused_zero_terms+=1
                return 0,()
            w*=e[0];self.check_weight(w)
            if e[1]:out.append(e[1])
        return w,tuple(sorted(out))
    def sum_products(self,terms):
        """Fused exact contraction of one or two products.

        Reachable continuations are evaluated together, not by first
        materializing each pairwise intermediate product. A zero edge
        cancels its whole product immediately. Equivalent residual
        multisets combine weights. Recursion retains both branches.
        """
        self.tick("fused")
        merged={}
        for w,ids in terms:
            if w:
                merged[ids]=merged.get(ids,0)+w;self.check_weight(merged[ids])
        if not merged:return ZERO
        if len(merged)==1:
            ids,w=next(iter(merged.items()))
            if not ids:return w,0
            if len(ids)==1:return self.scale(w,(1,ids[0]))
            if len(ids)==2:return self.scale(w,self.mul((1,ids[0]),(1,ids[1])))
        g=0
        for w in merged.values():g=gcd(g,w)
        key=tuple(sorted((w//g,ids) for ids,w in merged.items()))
        self.stats.peak_fused_arity=max(self.stats.peak_fused_arity,sum(len(ids) for w,ids in key))
        if key in self.fc:
            self.stats.fused_cache_hits+=1
            return self.scale(g,self.fc[key])
        r=min(self.top((1,j)) for w,ids in key for j in ids)
        low=self.sum_products(tuple(self.cofactor_product(term,r,0) for term in key))
        high=self.sum_products(tuple(self.cofactor_product(term,r,1) for term in key))
        e=self.intern(r,low,high)
        self.cache(self.fc,key,e)
        return self.scale(g,e)
    def evaluate(self,e,bits,record=False):
        w,j=e
        while j:
            if record:self.stats.witness_node_visits+=1
            r,l,h=self.nodes[j]
            v=h if bits>>r&1 else l
            w*=v[0];j=v[1]
        return w
    def reachable(self,edges):
        seen=set();stack=[j for w,j in edges if j and w]
        while stack:
            j=stack.pop()
            if j in seen:continue
            seen.add(j);_,a,b=self.nodes[j]
            if a[1]:stack.append(a[1])
            if b[1]:stack.append(b[1])
        return len(seen)
    def collect(self,active,history):
        # Mark the complete set of retained roots (including witness history).
        # IDs are topologically ordered by child creation. Rebuild all live
        # nodes plus canonical-key table; invalidate caches with old IDs.
        threshold=self.limit.gc_threshold
        if not threshold or len(self.nodes)-1<threshold:return active,history
        roots=active+[e for bucket in history for e in bucket]
        seen=set();stack=[j for w,j in roots if w and j]
        while stack:
            j=stack.pop()
            if j in seen:continue
            seen.add(j);_,lo,hi=self.nodes[j]
            for e in (lo,hi):
                if e[1]:stack.append(e[1])
        self.stats.gc_node_visits+=len(seen)
        dead=len(self.nodes)-1-len(seen)
        # Avoid rebuilding almost entirely reachable arenas.
        if dead<max(1,(len(self.nodes)-1)//5):return active,history
        move={0:0};nodes=[None];support=[0];unique={}
        def remap(e):return (e[0],move[e[1]])
        for j in sorted(seen):
            r,lo,hi=self.nodes[j]
            node=(r,remap(lo),remap(hi));idx=len(nodes)
            move[j]=idx;nodes.append(node);support.append(self.support[j]);unique[node]=idx
        active=[remap(e) for e in active]
        history=[tuple(remap(e) for e in bucket) for bucket in history]
        self.nodes=nodes;self.support=support;self.unique=unique
        self.mc.clear();self.ac.clear();self.fc.clear();self.cache_key_slots=0
        self.stats.collections+=1;self.stats.reclaimed_nodes+=dead
        return active,history
    def compile(self,clause):
        lits=set(clause)
        if any(-v in lits for v in lits):return ONE
        ranks=sorted(self.rank[abs(v)-1] for v in lits)
        if len(ranks)<=3:
            self.stats.native_clauses+=1
            f=clause_factor(clause)
            def build(i,ones):
                if i==len(ranks):
                    num=f.evaluate_numerator(ones);v,rem=divmod(num,1<<f.exp)
                    if rem or v not in (0,1):raise ArithmeticError("clause phase compilation mismatch")
                    return v,0
                r=ranks[i];b=1<<self.order[r]
                return self.intern(r,build(i+1,ones),build(i+1,ones|b))
            return build(0,0)
        # Wider disjunction directly represented by a linear chain.
        self.stats.generic_clauses+=1
        value=ZERO
        for r in reversed(ranks):
            positive=(self.order[r]+1) in lits
            value=self.intern(r,value,ONE) if positive else self.intern(r,ONE,value)
        return value
    def contract(self,bucket,r):
        # Ordered branch representation: (S+D,S-D). At every stage no D
        # is discarded. Sum complete products = 2(S*T+D*E) for two inputs.
        halves=[]
        for e in bucket:
            a,b=self.branch(e,r);halves.append((a,b))
        if any(a!=b for a,b in halves):self.stats.differential_buckets+=1
        if self.join=="fused":
            return self.sum_products(tuple(self.pack_product(tuple(p[side] for p in halves)) for side in (0,1)))
        a=b=ONE
        # Balanced-ish join order via reachable support sizes and deterministic IDs.
        halves.sort(key=lambda p:( (self.scope(p[0])|self.scope(p[1])).bit_count(),p))
        for lo,hi in halves:
            a=self.mul(a,lo);b=self.mul(b,hi)
            if not a[0] and not b[0]:return ZERO
        return self.add(a,b)

def solve_dag(n,clauses,*,order="min-frontier",limits=DAGLimits(),witness=True,join="fused",cache_policy="stop"):
    clauses=validate_formula(n,clauses)
    start=perf_counter()
    if join not in ("fused","pairwise"):raise ValueError("unknown DAG join")
    if cache_policy not in ("stop","evict"):raise ValueError("unknown cache policy")
    d=FoldDAG(n,make_order(n,clauses,order),limits,join,cache_policy);s=d.stats;s.elimination_order=[i+1 for i in d.order]
    factors=[];history=[];constant=ONE
    def finish(status,count=None,bits=None,reason=None):
        s.elapsed_ms=round((perf_counter()-start)*1000,3)
        return DAGResult(status,count,bits,n,len(clauses),s,reason)
    def observe(bucket=()):
        s.peak_active_factors=max(s.peak_active_factors,len(factors))
        # Follow active roots, no hidden per-assignment table. Arena metric
        # counts all nodes, including unreachable cached intermediates.
        s.peak_reachable_nodes=max(s.peak_reachable_nodes,d.reachable(factors))
        s.peak_saved_roots=max(s.peak_saved_roots,sum(map(len,history)))
        if bucket:s.peak_reachable_bucket_nodes=max(s.peak_reachable_bucket_nodes,d.reachable(bucket))
    try:
        for c in clauses:
            e=d.compile(c)
            if not e[0]:return finish("UNSAT",0)
            if e[1]:factors.append(e)
            else:constant=d.mul(constant,e)
        observe()
        for r in range(n):
            bit=1<<r
            bucket=[e for e in factors if d.scope(e)&bit]
            factors=[e for e in factors if not d.scope(e)&bit]
            scope=0
            for e in bucket:scope|=d.scope(e)
            s.peak_frontier=max(s.peak_frontier,(scope&~bit).bit_count())
            observe(bucket)
            if witness:history.append(tuple(bucket))
            out=d.contract(bucket,r) if bucket else (2,0)
            s.eliminated_variables+=1
            if not out[0]:return finish("UNSAT",0)
            if out[1]:factors.append(out)
            else:constant=d.mul(constant,out)
            observe()
            factors,history=d.collect(factors,history)
        if factors:raise ArithmeticError("residual factors")
        count=constant[0]
        if not 0<count<=1<<n:raise ArithmeticError("invalid count")
        bits=None
        if witness:
            assignment=0;bits=[0]*n
            for r in range(n-1,-1,-1):
                bucket=history[r]
                if not all(d.evaluate(e,assignment,True)>0 for e in bucket):
                    assignment|=1<<r;bits[d.order[r]]=1
                    if not all(d.evaluate(e,assignment,True)>0 for e in bucket):
                        raise ArithmeticError("witness recovery failed")
            if not witness_ok(clauses,bits):raise ArithmeticError("invalid witness")
        return finish("SAT",count,bits)
    except BudgetExceeded as err:return finish("UNKNOWN_BUDGET",reason=str(err))
    except RecursionError:return finish("UNKNOWN_BUDGET",reason="Python recursive fold depth exceeded")
