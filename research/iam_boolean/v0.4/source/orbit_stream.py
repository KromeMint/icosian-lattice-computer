"""Exact signed residual contraction, with native clause words and optional
signed orbit keys and affine relation reductions. No external oracle used.
"""
from dataclasses import dataclass,asdict
from time import perf_counter
from itertools import product
from solver import validate_formula,native_clause_factor,witness_ok,BudgetExceeded
from symmetry import bits,scope,transport,signed_orbit_key

@dataclass(frozen=True)
class OrbitLimits:
    max_work:int=30_000_000
    max_cache:int=500_000
    max_bits:int=4096
    orbit_width:int=24
    refine_rounds:int=2
    exact_small:int=0
    def __post_init__(self):
        if min(self.max_work,self.max_cache,self.max_bits)<1 or self.orbit_width<0 or self.refine_rounds<0 or not 0<=self.exact_small<=5:raise ValueError("invalid orbit limits")

@dataclass
class OrbitStats:
    work:int=0
    state_calls:int=0
    states_expanded:int=0
    cache_hits:int=0
    orbit_hits:int=0
    orbit_keys:int=0
    canon_work:int=0
    clause_work:int=0
    linear_work:int=0
    native_clauses:int=0
    generic_clauses:int=0
    unit_folds:int=0
    units_fixed:int=0
    zero_branches:int=0
    independent_splits:int=0
    component_count:int=0
    relation_folds:int=0
    variables_identified:int=0
    relation_conflicts:int=0
    affine_components:int=0
    affine_variables:int=0
    affine_rank:int=0
    affine_conflicts:int=0
    projection_attempts:int=0
    projection_used:int=0
    projection_rank:int=0
    projection_free:int=0
    projection_patterns:int=0
    projection_word_bits:int=0
    free_variable_folds:int=0
    peak_memo_entries:int=0
    peak_memo_key_slots:int=0
    peak_count_bits:int=0
    peak_support:int=0
    peak_residual_clauses:int=0
    elapsed_ms:float=0

@dataclass
class OrbitResult:
    status:str
    count:int|None
    witness:list|None
    n:int
    clauses:int
    stats:OrbitStats
    reason:str|None=None
    def as_dict(self):return asdict(self)

def encode(clauses,stats):
    """Recover native unique falsifying strings from the exact H24 factors."""
    out=set()
    for c in clauses:
        l=set(c)
        if any(-x in l for x in l):continue
        p=sum(1<<(v-1) for v in l if v>0)
        n=sum(1<<(-v-1) for v in l if v<0)
        m=p|n
        if m.bit_count()<=3:
            f=native_clause_factor(c);bad=[];u=m
            while True:
                v=f.evaluate_numerator(u)
                if v==0:bad.append(u)
                elif v!=1<<f.exp:raise ArithmeticError("non-Boolean native clause")
                if not u:break
                u=(u-1)&m
            if len(bad)!=1 or bad[0]!=n:raise ArithmeticError("native falsifier mismatch")
            n=bad[0];p=m^n;stats.native_clauses+=1
        else:stats.generic_clauses+=1
        if not m:return None
        out.add((p,n))
    return tuple(sorted(out))

def reduce_words(state,ones,zeros,charge=None):
    assigned=ones|zeros;out=set()
    if charge:charge('clause',len(state))
    if ones&zeros:return None
    for p,n in state:
        if p&ones or n&zeros:continue
        p&=~assigned;n&=~assigned
        if not p|n:return None
        out.add((p,n))
    return tuple(sorted(out))

def groups(state,charge=None):
    out={}
    if charge:charge('clause',len(state))
    for p,n in state:out.setdefault(p|n,set()).add(n)
    return out

def add_row(basis,m,rhs,charge=None):
    # Highest-bit pivots; both row and scalar transported over GF(2).
    while m:
        if charge:charge('linear',1)
        j=m.bit_length()-1
        if j not in basis:basis[j]=(m,rhs);return True
        z,b=basis[j];m^=z;rhs^=b
    return not rhs

def affine_system(state,charge=None):
    """Return (basis,consistent) if every same-support truth relation is affine.
    None means at least one nonaffine group; no relaxation is used.
    """
    gs=groups(state,charge);basis={}
    for m,forbid in gs.items():
        k=m.bit_count()
        if k>3:return None
        size=(1<<k)-len(forbid)
        if size==0:return {},False
        if size&(size-1):return None
        vs=list(bits(m));universe=[sum(((w>>i)&1)<<v for i,v in enumerate(vs)) for w in range(1<<k)]
        allow=[w for w in universe if w not in forbid];o=allow[0]
        span={}
        for w in allow:
            assert add_row(span,w^o,0,charge)
        if 1<<len(span)!=size:return None
        # All differences lie in their span; equal cardinality proves equality.
        for w in universe[1:]:
            if charge:charge('linear',len(span)+1)
            if all(not ((w&row).bit_count()&1) for row,_ in span.values()):
                if not add_row(basis,w,(w&o).bit_count()&1,charge):return basis,False
    return basis,True

def relation_quotient(state,charge=None):
    """Find exact x xor y=b from antipodal forbidden binary words.
    Return None if no relation, (None,0,{}) if inconsistent, else
    (new state, representative support, original -> (rep,flip)).
    """
    gs=groups(state,charge);pairs=[]
    for m,forbid in gs.items():
        if m.bit_count()!=2 or len(forbid)<2:continue
        a,b=bits(m)
        for w in forbid:
            if charge:charge('linear',1)
            if (m^w) in forbid and w<(m^w):
                pairs.append((a,b,1^(w.bit_count()&1)))
    if not pairs:return None
    vs=list(bits(scope(state)));parent={v:v for v in vs};potential={v:0 for v in vs}
    def find(v):
        if parent[v]==v:return v,0
        r,t=find(parent[v]);potential[v]^=t;parent[v]=r;return r,potential[v]
    for a,b,rhs in pairs:
        if charge:charge('linear',1)
        x,u=find(a);y,v=find(b);delta=rhs^u^v
        if x==y:
            if delta:return None,0,{}
        elif x<y:parent[y]=x;potential[y]=delta
        else:parent[x]=y;potential[x]=delta
    mapping={v:find(v) for v in vs};reps=sum(1<<r for r in {x for x,_ in mapping.values()})
    out=set()
    for p,n in state:
        a=b=0
        for sign,m in ((0,p),(1,n)):
            for v in bits(m):
                if charge:charge('linear',1)
                r,t=mapping[v]
                if sign^t:b|=1<<r
                else:a|=1<<r
        if not a&b:out.add((a,b))
    return tuple(sorted(out)),reps,mapping


def implied_affine_core(state,charge=None):
    """All local affine hull equations implied by same-support clause groups."""
    basis={}
    for m,forbid in groups(state,charge).items():
        k=m.bit_count()
        if k>3 or len(forbid)<(1<<(k-1)):continue
        vs=list(bits(m));universe=[sum(((w>>i)&1)<<v for i,v in enumerate(vs)) for w in range(1<<k)]
        allow=[w for w in universe if w not in forbid]
        if not allow:return basis,False
        origin=allow[0];span={}
        for w in allow:add_row(span,w^origin,0,charge)
        for normal in universe[1:]:
            if charge:charge('linear',len(span)+1)
            if all(not ((normal&row).bit_count()&1) for row,_ in span.values()):
                if not add_row(basis,normal,(normal&origin).bit_count()&1,charge):return basis,False
    return basis,True

def project_affine_core(e,state,max_free):
    """Exact count over a bounded free-coordinate domain, not a heuristic.

    Return None if the nullity is above the cap. Otherwise return count
    over the actual support and one assignment encoded as an integer.
    All original factors are evaluated, including nonaffine ones.
    """
    s=e.stats;s.projection_attempts+=1
    basis,ok=implied_affine_core(state,e.charge)
    if not ok:
        s.projection_used+=1;s.projection_rank=len(basis)
        return 0,None
    variables=list(bits(scope(state)))
    free=[v for v in variables if v not in basis]
    d=len(free);s.projection_rank=len(basis);s.projection_free=d
    if d>max_free or not basis:return None
    N=1<<d;limit=(1<<N)-1;limbs=(N+63)//64
    # Charge before each whole-word operation; bit-vector storage explicit.
    masks={}
    for j,v in enumerate(free):
        run=1<<j;pattern=((1<<run)-1)<<run;span=2*run
        while span<N:
            e.charge('linear',limbs);pattern|=pattern<<span;span*=2
        masks[v]=pattern
    for v,(row,rhs) in sorted(basis.items()):
        pattern=limit if rhs else 0
        for k in bits(row&~(1<<v)):
            e.charge('linear',limbs);pattern^=masks[k]
        masks[v]=pattern
    s.projection_used+=1;s.projection_patterns=N;s.projection_word_bits=N*len(variables)
    valid=limit
    for p,n in state:
        h=0
        for v in bits(p):
            e.charge('linear',limbs);h|=masks[v]
        for v in bits(n):
            e.charge('linear',2*limbs);h|=limit^masks[v]
        e.charge('linear',limbs);valid&=h
        if not valid:return 0,None
    count=e.weight(valid.bit_count());row=(valid&-valid).bit_length()-1
    assignment=sum(1<<v for v in variables if masks[v]>>row&1)
    return count,assignment

class OrbitEngine:
    def __init__(self,limits,orbit,linear):
        self.limit=limits;self.orbit=orbit;self.linear=linear
        self.stats=OrbitStats();self.memo={};self.orig={};self.key_slots=0
    def charge(self,kind,n=1):
        s=self.stats;s.work+=n
        if kind=='canon':s.canon_work+=n
        elif kind=='clause':s.clause_work+=n
        elif kind=='linear':s.linear_work+=n
        if s.work>self.limit.max_work:raise BudgetExceeded("orbit work budget exceeded")
    def weight(self,w):
        k=w.bit_length();self.stats.peak_count_bits=max(self.stats.peak_count_bits,k)
        if k>self.limit.max_bits:raise BudgetExceeded("orbit count bit budget exceeded")
        return w
    def key(self,state,mask):
        if self.orbit and mask.bit_count()<=self.limit.orbit_width:
            self.stats.orbit_keys+=1
            # Tag orbit keys: raw state keys may coincidentally match but
            # their count semantics also agree. Tags simplify accounting.
            return (1,signed_orbit_key(state,self.charge,self.limit.refine_rounds,self.limit.exact_small))
        return (0,state)
    def cache(self,key,state,value):
        if len(self.memo)>=self.limit.max_cache:raise BudgetExceeded("orbit memo capacity exceeded")
        self.memo[key]=value;self.orig[key]=state
        # Both normalized and original residual keys retained for audit
        # of genuine cross-state orbit hits. Count their mask slots.
        self.key_slots+=2*len(key[1])+2*len(state)+1
        self.stats.peak_memo_entries=max(self.stats.peak_memo_entries,len(self.memo))
        self.stats.peak_memo_key_slots=max(self.stats.peak_memo_key_slots,self.key_slots)
    def units(self,state):
        ones=zeros=0
        self.charge('clause',len(state))
        for p,n in state:
            if (p|n).bit_count()==1:ones|=p;zeros|=n
        return ones,zeros
    def components(self,state):
        # Union-find over support incidence.
        parents={};head=[]
        def root(i):
            while parents[i]!=i:
                parents[i]=parents[parents[i]];i=parents[i]
            return i
        for p,n in state:
            vs=list(bits(p|n));self.charge('clause',len(vs))
            i=vs[0];parents.setdefault(i,i);head.append(i)
            for v in vs[1:]:
                parents.setdefault(v,v);a,b=root(i),root(v)
                if a!=b:parents[b]=a
        gs={}
        for row,i in zip(state,head):gs.setdefault(root(i),[]).append(row)
        return tuple(tuple(g) for g in gs.values())
    def choose(self,state):
        pressure={}
        for p,n in state:
            k=(p|n).bit_count();w=1<<max(0,5-k);self.charge('clause',k)
            for v in bits(p|n):pressure[v]=pressure.get(v,0)+w
        return max(pressure,key=lambda v:(pressure[v],-v))
    def count(self,state):
        self.charge('state');s=self.stats;s.state_calls+=1
        if state is None:return 0
        if not state:return 1
        mask=scope(state);self.charge('clause',len(state))
        key=self.key(state,mask)
        if key in self.memo:
            s.cache_hits+=1
            if key[0] and self.orig[key]!=state:s.orbit_hits+=1
            return self.memo[key]
        s.states_expanded+=1;s.peak_support=max(s.peak_support,mask.bit_count());s.peak_residual_clauses=max(s.peak_residual_clauses,len(state))
        # All unit implications are resolved in a single signed restriction.
        ones,zeros=self.units(state)
        if ones|zeros:
            s.unit_folds+=1;s.units_fixed+=(ones|zeros).bit_count()
            child=reduce_words(state,ones,zeros,self.charge)
            if child is None:count=0;s.zero_branches+=1
            else:
                free=(mask&~(ones|zeros)&~scope(child)).bit_count();s.free_variable_folds+=free
                count=self.weight(self.count(child)<<free)
        else:
            parts=self.components(state)
            if len(parts)>1:
                s.independent_splits+=1;s.component_count+=len(parts);count=1
                for p in parts:
                    count=self.weight(count*self.count(p))
                    if not count:break
            else:
                count=None
                if self.linear:
                    af=affine_system(state,self.charge)
                    if af is not None:
                        basis,ok=af;s.affine_components+=1;s.affine_variables+=mask.bit_count();s.affine_rank+=len(basis)
                        if not ok:s.affine_conflicts+=1
                        count=self.weight(1<<(mask.bit_count()-len(basis))) if ok else 0
                    else:
                        rel=relation_quotient(state,self.charge)
                        if rel is not None:
                            child,reps,mapping=rel;s.relation_folds+=1
                            if child is None:count=0;s.relation_conflicts+=1
                            else:
                                s.variables_identified+=mask.bit_count()-reps.bit_count()
                                free=(reps&~scope(child)).bit_count();s.free_variable_folds+=free
                                count=self.weight(self.count(child)<<free)
                if count is None:
                    v=self.choose(state);b=1<<v;count=0
                    for one,zero in ((0,b),(b,0)):
                        child=reduce_words(state,one,zero,self.charge)
                        if child is None:s.zero_branches+=1;continue
                        free=(mask&~b&~scope(child)).bit_count();s.free_variable_folds+=free
                        count=self.weight(count+(self.count(child)<<free))
        self.cache(key,state,count)
        return count
    def reconstruct(self,state,assignment):
        if not state:return assignment
        ones,zeros=self.units(state)
        if ones|zeros:
            child=reduce_words(state,ones,zeros,self.charge)
            assert child is not None
            return self.reconstruct(child,(assignment&~zeros)|ones)
        parts=self.components(state)
        if len(parts)>1:
            for p in parts:assignment=self.reconstruct(p,assignment)
            return assignment
        if self.linear:
            af=affine_system(state,self.charge)
            if af is not None:
                basis,ok=af;assert ok
                for pivot,(m,rhs) in sorted(basis.items()):
                    v=rhs^((m&assignment&~(1<<pivot)).bit_count()&1)
                    if v:assignment|=1<<pivot
                    else:assignment&=~(1<<pivot)
                return assignment
            rel=relation_quotient(state,self.charge)
            if rel is not None:
                child,reps,mapping=rel;assert child is not None
                assignment=self.reconstruct(child,assignment)
                for v,(r,flip) in mapping.items():
                    value=((assignment>>r)&1)^flip
                    if value:assignment|=1<<v
                    else:assignment&=~(1<<v)
                return assignment
        v=self.choose(state);b=1<<v
        for one,zero in ((0,b),(b,0)):
            child=reduce_words(state,one,zero,self.charge)
            if child is not None and self.count(child):
                return self.reconstruct(child,(assignment&~zero)|one)
        raise ArithmeticError("positive state has no witness")

def solve_orbit(n,clauses,*,limits=OrbitLimits(),orbit=True,linear=True,witness=True,core_width=None):
    if core_width is not None and not 0<=core_width<=16:raise ValueError("affine core width must be 0..16")
    clauses=validate_formula(n,clauses);start=perf_counter();e=OrbitEngine(limits,orbit,linear);s=e.stats
    def finish(status,count=None,bits=None,reason=None):
        s.elapsed_ms=round((perf_counter()-start)*1000,3)
        return OrbitResult(status,count,bits,n,len(clauses),s,reason)
    try:
        state=encode(clauses,s)
        if state is None:return finish("UNSAT",0)
        free=n-scope(state).bit_count();s.free_variable_folds+=free
        projected=project_affine_core(e,state,core_width) if core_width is not None and state else None
        count=e.weight((projected[0] if projected is not None else e.count(state))<<free)
        if not count:return finish("UNSAT",0)
        out=None
        if witness:
            a=projected[1] if projected is not None else e.reconstruct(state,0);out=[(a>>i)&1 for i in range(n)]
            if not witness_ok(clauses,out):raise ArithmeticError("orbit witness failed")
        return finish("SAT",count,out)
    except BudgetExceeded as err:return finish("UNKNOWN_BUDGET",reason=str(err))
    except RecursionError:return finish("UNKNOWN_BUDGET",reason="recursive residual depth exceeded")
