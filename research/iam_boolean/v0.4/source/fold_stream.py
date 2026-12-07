"""Scalar-only signed residual contraction on native clause DAGs.

This is cached recursive conditioning/model counting, not a polynomial
algorithm. It trades materialized product graphs for exact residual states.
Every clause is compiled through the same native H24 path for width <=3.
"""
from dataclasses import dataclass,asdict
from time import perf_counter
from fold_dag import FoldDAG,DAGLimits,ZERO,ONE
from solver import validate_formula,witness_ok,BudgetExceeded

@dataclass
class StreamStats:
    work:int=0
    state_calls:int=0
    states_expanded:int=0
    state_cache_hits:int=0
    restrict_calls:int=0
    restrict_cache_hits:int=0
    independent_splits:int=0
    component_count:int=0
    forced_choices:int=0
    zero_branches:int=0
    free_variable_folds:int=0
    peak_residual_factors:int=0
    peak_memo_entries:int=0
    peak_memo_key_slots:int=0
    peak_support:int=0
    peak_count_bits:int=0
    native_clauses:int=0
    generic_clauses:int=0
    arena_nodes:int=0
    elapsed_ms:float=0

@dataclass
class StreamResult:
    status:str
    count:int|None
    witness:list|None
    n:int
    clauses:int
    stats:StreamStats
    reason:str|None=None
    def as_dict(self):return asdict(self)

class Stream:
    def __init__(self,n,limits):
        self.n=n;self.limits=limits;self.d=FoldDAG(n,list(range(n)),limits)
        self.stats=StreamStats();self.memo={};self.rc={};self.key_slots=0
    def tick(self):
        self.stats.work+=1
        if self.stats.work>self.limits.max_work:raise BudgetExceeded("stream work budget exceeded")
    def cache(self,cache,key,val,slots):
        if len(self.memo)+len(self.rc)>=self.limits.max_cache:raise BudgetExceeded("stream memo capacity exceeded")
        cache[key]=val;self.key_slots+=slots
        self.stats.peak_memo_entries=max(self.stats.peak_memo_entries,len(self.memo)+len(self.rc))
        self.stats.peak_memo_key_slots=max(self.stats.peak_memo_key_slots,self.key_slots)
    def scope(self,state):
        mask=0
        for j in state:mask|=self.d.support[j]
        return mask
    def weight(self,w):
        bits=w.bit_length();self.stats.peak_count_bits=max(self.stats.peak_count_bits,bits)
        if bits>self.limits.max_bits:raise BudgetExceeded("stream count bit budget exceeded")
        return w
    def restrict(self,j,r,side):
        self.tick();self.stats.restrict_calls+=1
        if not j or not self.d.support[j]&(1<<r):return 1,j
        key=(j,r,side)
        if key in self.rc:self.stats.restrict_cache_hits+=1;return self.rc[key]
        top,lo,hi=self.d.nodes[j]
        if top==r:e=(lo,hi)[side]
        else:
            assert top<r
            a=self.restrict(lo[1],r,side) if lo[0] else ZERO
            b=self.restrict(hi[1],r,side) if hi[0] else ZERO
            assert lo[0] in (0,1) and hi[0] in (0,1)
            e=self.d.intern(top,a,b)
        assert e[0] in (0,1) # residual functions remain indicators
        self.cache(self.rc,key,e,3)
        return e
    def branch(self,state,r,side,mask):
        children=set()
        for j in state:
            w,k=self.restrict(j,r,side)
            if not w:
                self.stats.zero_branches+=1;return None,0
            if k:children.add(k) # f*f=f for indicator factors ONLY
        child=tuple(sorted(children))
        lost=(mask&~(1<<r)&~self.scope(child)).bit_count()
        self.stats.free_variable_folds+=lost
        return child,lost
    def components(self,state):
        # Factor supports in disconnected variable sets multiply independently.
        parents={}
        def root(i):
            while parents[i]!=i:
                parents[i]=parents[parents[i]];i=parents[i]
            return i
        heads={}
        for j in state:
            m=self.d.support[j];b=m&-m;i=b.bit_length()-1;m^=b
            parents.setdefault(i,i);heads[j]=i
            while m:
                b=m&-m;m^=b;k=b.bit_length()-1;parents.setdefault(k,k)
                a,c=root(i),root(k)
                if a!=c:parents[c]=a
        groups={}
        for j in state:groups.setdefault(root(heads[j]),[]).append(j)
        return tuple(tuple(g) for g in groups.values())
    def choose(self,state):
        # Dynamic pressure from exact residual supports: shorter constraints
        # have greater weight. Unary indicator determines a forced branch.
        scores={}
        for j in state:
            m=self.d.support[j];k=m.bit_count()
            if k==1:
                self.stats.forced_choices+=1;return m.bit_length()-1
            w=1<<max(0,5-k)
            while m:
                b=m&-m;m^=b;r=b.bit_length()-1
                scores[r]=scores.get(r,0)+w
        return max(scores,key=lambda r:(scores[r],-r))
    def count(self,state):
        self.tick();s=self.stats;s.state_calls+=1
        if not state:return 1
        if state in self.memo:s.state_cache_hits+=1;return self.memo[state]
        s.states_expanded+=1
        mask=self.scope(state)
        s.peak_support=max(s.peak_support,mask.bit_count())
        s.peak_residual_factors=max(s.peak_residual_factors,len(state))
        parts=self.components(state)
        if len(parts)>1:
            s.independent_splits+=1;s.component_count+=len(parts)
            count=1
            for p in parts:
                count=self.weight(count*self.count(p))
                if not count:break
        else:
            r=self.choose(state);count=0
            # Exact two-branch fold: no marginal is taken before all
            # incident correlations are restricted in the same branch.
            for side in (0,1):
                child,lost=self.branch(state,r,side,mask)
                if child is not None:count=self.weight(count+(self.count(child)<<lost))
        self.cache(self.memo,state,count,len(state));return count
    def reconstruct(self,state,bits):
        if not state:return
        parts=self.components(state)
        if len(parts)>1:
            for p in parts:self.reconstruct(p,bits)
            return
        r=self.choose(state);mask=self.scope(state)
        for side in (0,1):
            child,_=self.branch(state,r,side,mask)
            if child is not None and self.count(child)>0:
                bits[r]=side;self.reconstruct(child,bits);return
        raise ArithmeticError("positive residual lacks witness")

def solve_stream(n,clauses,*,limits=DAGLimits(),witness=True):
    clauses=validate_formula(n,clauses);start=perf_counter();eng=Stream(n,limits);s=eng.stats
    def finish(status,count=None,bits=None,reason=None):
        s.elapsed_ms=round((perf_counter()-start)*1000,3)
        s.native_clauses=eng.d.stats.native_clauses;s.generic_clauses=eng.d.stats.generic_clauses
        s.arena_nodes=len(eng.d.nodes)-1
        return StreamResult(status,count,bits,n,len(clauses),s,reason)
    try:
        state=set()
        for clause in clauses:
            w,j=eng.d.compile(clause)
            if w==0:return finish("UNSAT",0)
            assert w==1
            if j:state.add(j)
        state=tuple(sorted(state));free=n-eng.scope(state).bit_count()
        s.free_variable_folds+=free
        count=eng.weight(eng.count(state)<<free)
        if not count:return finish("UNSAT",0)
        bits=None
        if witness:
            bits=[0]*n;eng.reconstruct(state,bits)
            if not witness_ok(clauses,bits):raise ArithmeticError("stream witness failed")
        return finish("SAT",count,bits)
    except BudgetExceeded as err:return finish("UNKNOWN_BUDGET",reason=str(err))
    except RecursionError:return finish("UNKNOWN_BUDGET",reason="Python recursive residual depth exceeded")
