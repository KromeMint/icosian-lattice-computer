"""Exact SAT/counting with support-labelled sum/difference folding.

A factor is a sparse Walsh polynomial over the commuting sign variables
s_i = (-1)^x_i, s_i^2 = 1. Terms are integer numerators / 2^exponent.
Multiplying two terms uses XOR of parity masks; elimination of one variable
uses S1*S2 + D1*D2 before dropping the differential channel.
No floating point, sign clamping, candidate enumeration or SAT oracle occurs
in the solver. Worst-case frontier and coefficient growth remain exponential.
"""
from dataclasses import dataclass, field, asdict
from itertools import product
from time import perf_counter
from typing import Optional
import carrier as C

class BudgetExceeded(Exception): pass

@dataclass(frozen=True)
class Limits:
    max_products: int = 5_000_000
    max_terms: int = 131_072
    max_frontier: int = 24
    max_coefficient_bits: int = 4096
    max_butterflies: int = 15_000_000
    def __post_init__(self):
        if min(self.max_products,self.max_terms,self.max_coefficient_bits,self.max_butterflies)<1 or self.max_frontier<0:
            raise ValueError("invalid budget")

@dataclass
class Stats:
    pair_products: int=0
    transform_products: int=0
    transform_butterflies: int=0
    transform_joins: int=0
    peak_transform_slots: int=0
    peak_local_terms: int=0
    peak_resident_factor_terms: int=0 # active factors + saved witness buckets only
    max_frontier: int=0 # variables remaining in a merged bucket, excluding eliminated variable
    peak_numerator_bits: int=0
    peak_denominator_exponent: int=0
    eliminated_variables: int=0
    differential_channels_used: int=0
    native_clauses: int=0
    generic_clauses: int=0
    witness_evaluated_terms: int=0
    elimination_order: list=field(default_factory=list)
    elapsed_ms: float=0.0

@dataclass(frozen=True)
class Factor:
    terms: dict
    exp: int=0
    support: int=field(init=False)
    def __post_init__(self):
        s=0
        for mask in self.terms: s|=mask
        object.__setattr__(self,"support",s)
    def evaluate_numerator(self, ones):
        return sum(-c if (mask&ones).bit_count()&1 else c for mask,c in self.terms.items())

def v2(x): return (abs(x)&-abs(x)).bit_length()-1

def normalize(terms,exp):
    terms={s:c for s,c in terms.items() if c}
    if not terms:return Factor({},0)
    shift=min(exp,min(v2(c) for c in terms.values()))
    if shift: terms={s:c>>shift for s,c in terms.items()}
    return Factor(terms,exp-shift)

def normalize_pair(s,d,exp):
    if not s and not d:return {},{},0
    shift=min(exp,min(v2(c) for term in (s,d) for c in term.values()))
    if shift:
        s={m:c>>shift for m,c in s.items()}
        d={m:c>>shift for m,c in d.items()}
    return s,d,exp-shift

def validate_formula(n,clauses):
    if type(n) is not int or n<0:raise ValueError("n must be a nonnegative integer")
    out=[]
    for clause in clauses:
        clause=tuple(clause)
        if any(type(v) is not int or v==0 or abs(v)>n for v in clause):
            raise ValueError("literal outside DIMACS variable range")
        out.append(clause)
    return tuple(out)

def direct_clause_factor(clause):
    lits=set(clause)
    if any(-v in lits for v in lits):return Factor({0:1})
    lits=sorted(lits,key=abs)
    # Unsatisfied indicator: product(1+sign(literal)*s_i)/2^k.
    unsat={0:1}
    for v in lits:
        bit=1<<(abs(v)-1); epsilon=1 if v>0 else -1
        unsat.update({m|bit:epsilon*c for m,c in list(unsat.items())})
    out={m:-c for m,c in unsat.items()}
    out[0]+=1<<len(lits)
    return normalize(out,len(lits))

def native_clause_factor(clause):
    """Compile a <=3-literal clause through actual H24 truth faces and fold.
    The two input faces are native unit quaternions. Translate the second face
    by its relative carrier, then map both to Walsh coordinates. Their
    ternary-parity sum/difference yields the three-input phase polynomial.
    The final division by two converts phase (-1)^clause to a 0/1 indicator.
    """
    lits=set(clause)
    if any(-v in lits for v in lits):return Factor({0:1})
    lits=sorted(lits,key=abs)
    if len(lits)>3:raise ValueError("native gate is at most three inputs")
    def face(z):
        return C.truth_vertex(tuple(int(any((x,y,z)[i]==int(v>0) for i,v in enumerate(lits)))
                                    for x,y in product((0,1),repeat=2)))
    q0,q1=face(0),face(1)
    relative=C.qmul(C.conj(q0),q1)
    assert relative in C.h24()
    q1=C.qmul(q0,relative)
    # Doubled spectral coordinates represent phase coefficient a/2.
    p0=C.walsh_vertex(q0);p1=C.walsh_vertex(q1)
    terms={}
    vbits=[1<<(abs(v)-1) for v in lits]+[0]*(3-len(lits))
    x,y,z=vbits
    for idx,((a,b),(c,d)) in enumerate(zip(p0,p1)):
        assert b==d==0
        mask=(x if idx&2 else 0)|(y if idx&1 else 0)
        # Averages of face coefficients have denominator 4. Clause indicator
        # adds another 1/2, hence denominator 8. Absent-input coefficients zero.
        for flag,coeff in ((0,a+c),(1,a-c)):
            if not coeff:continue
            if (idx&2 and not x) or (idx&1 and not y) or (flag and not z):
                raise ArithmeticError("nonzero dummy-input coefficient")
            target=mask|(z if flag else 0)
            terms[target]=terms.get(target,0)-coeff
    terms[0]=terms.get(0,0)+4
    return normalize(terms,3)

def clause_factor(clause):
    if len({abs(v) for v in clause})<=3:return native_clause_factor(clause)
    return direct_clause_factor(clause)

def split(f,bit):
    s={m:c for m,c in f.terms.items() if not m&bit}
    d={m^bit:c for m,c in f.terms.items() if m&bit}
    return s,d,f.exp

@dataclass
class Result:
    status: str
    count: Optional[int]
    witness: Optional[list]
    n: int
    clauses: int
    stats: Stats
    reason: Optional[str]=None
    def as_dict(self):return asdict(self)

class Engine:
    def __init__(self,limits,kernel="hybrid"):
        self.limit=limits; self.stats=Stats(); self.kernel=kernel

    def inspect(self,dicts,exp=0):
        terms=sum(len(d) for d in dicts)
        self.stats.peak_local_terms=max(self.stats.peak_local_terms,terms)
        self.stats.peak_denominator_exponent=max(self.stats.peak_denominator_exponent,exp)
        if terms>self.limit.max_terms:raise BudgetExceeded(f"local coefficient budget {self.limit.max_terms} exceeded")
        for d in dicts:
            for v in d.values(): self.inspect_value(v)

    def inspect_value(self,v):
        bits=abs(v).bit_length()
        self.stats.peak_numerator_bits=max(self.stats.peak_numerator_bits,bits)
        if bits>self.limit.max_coefficient_bits:raise BudgetExceeded(f"coefficient bit budget {self.limit.max_coefficient_bits} exceeded")

    def convolve_add(self,out,a,b):
        # Choose native sparse parity join or recursively folded sum/difference
        # transform on the *local frontier*, not on the full input space.
        if not a or not b:return
        ops=len(a)*len(b)
        if self.kernel=="hybrid":
            union=0
            for mask in a:union|=mask
            for mask in b:union|=mask
            width=union.bit_count()
            length=1<<width
            if width and length<=self.limit.max_terms and ops>3*width*length:
                self.transform_convolve_add(out,a,b,union,width,length)
                return
        self.sparse_convolve_add(out,a,b)

    def sparse_convolve_add(self,out,a,b):
        ops=len(a)*len(b)
        if self.stats.pair_products+self.stats.transform_products+ops>self.limit.max_products:
            raise BudgetExceeded(f"pair-product budget {self.limit.max_products} exceeded")
        for mask,x in a.items():
            for tag,y in b.items():
                k=mask^tag
                z=out.get(k,0)+x*y
                self.stats.pair_products+=1
                self.inspect_value(z)
                if z:out[k]=z
                elif k in out:del out[k]
                if len(out)>self.limit.max_terms:
                    self.stats.peak_local_terms=max(self.stats.peak_local_terms,len(out))
                    raise BudgetExceeded(f"local coefficient budget {self.limit.max_terms} exceeded")
        self.stats.peak_local_terms=max(self.stats.peak_local_terms,len(out))

    def transform_convolve_add(self,out,a,b,union,width,length):
        # H_N^2=N I, H_N(a *_xor b)=(H_N a)*(H_N b).
        # All three transforms are the same signed sum/difference butterfly.
        st=self.stats
        ops=3*width*(length//2)
        if st.transform_butterflies+ops>self.limit.max_butterflies:
            raise BudgetExceeded(f"transform butterfly budget {self.limit.max_butterflies} exceeded")
        if st.pair_products+st.transform_products+length>self.limit.max_products:
            raise BudgetExceeded(f"scalar-product budget {self.limit.max_products} exceeded")
        local_bits=[]
        while union:
            bit=union&-union;union^=bit;local_bits.append(bit)
        masks=[0]
        for bit in local_bits:masks.extend([m|bit for m in masks])
        av=[a.get(m,0) for m in masks];bv=[b.get(m,0) for m in masks]
        st.peak_transform_slots=max(st.peak_transform_slots,3*length)
        def fwht(vec):
            h=1
            while h<length:
                for i in range(0,length,2*h):
                    for j in range(i,i+h):
                        x,y=vec[j],vec[j+h]
                        z,w=x+y,x-y
                        vec[j],vec[j+h]=z,w
                        st.transform_butterflies+=1
                        self.inspect_value(z);self.inspect_value(w)
                h*=2
        fwht(av);fwht(bv)
        for j in range(length):
            av[j]*=bv[j];st.transform_products+=1;self.inspect_value(av[j])
        fwht(av)
        for mask,val in zip(masks,av):
            val,rem=divmod(val,length)
            if rem:raise ArithmeticError("nonintegral inverse transform")
            z=out.get(mask,0)+val
            self.inspect_value(z)
            if z:out[mask]=z
            elif mask in out:del out[mask]
        st.transform_joins+=1
        st.peak_local_terms=max(st.peak_local_terms,len(out))
        if len(out)>self.limit.max_terms:raise BudgetExceeded(f"local coefficient budget {self.limit.max_terms} exceeded")

    def fold_bucket(self,bucket,bit):
        # Each source factor is split exactly once for this variable.
        parts=sorted((split(f,bit) for f in bucket),key=lambda p:len(p[0])+len(p[1]))
        if not parts:return Factor({0:1})
        s,d,e=parts[0]; self.inspect((s,d),e)
        for i,(t,u,k) in enumerate(parts[1:],1):
            last=(i==len(parts)-1)
            ss={}; dd={}
            self.convolve_add(ss,s,t)
            if d and u:self.stats.differential_channels_used+=1
            self.convolve_add(ss,d,u) # correct joint mean, not merely S1*S2
            if not last:
                self.convolve_add(dd,s,u)
                self.convolve_add(dd,d,t)
            self.inspect((ss,dd),e+k)
            s,d,e=normalize_pair(ss,dd,e+k)
        return normalize(s,e) # average, marginal only after complete bucket composition

    def choose(self,remaining,factors,order):
        if order=="natural":return remaining&-remaining
        # Exact support-based min-frontier heuristic, not a worst-case bound.
        best=None; r=remaining
        while r:
            bit=r&-r;r^=bit
            uni=0; cost=0; count=0
            for f in factors:
                if f.support&bit:uni|=f.support;cost+=len(f.terms);count+=1
            score=((uni&~bit).bit_count(),cost,count,bit)
            if best is None or score<best:best=score
        return best[-1]

def witness_ok(clauses,bits):
    return all(any(bits[abs(l)-1]==int(l>0) for l in c) for c in clauses)

def solve(n,clauses,*,order="min-frontier",kernel="hybrid",limits=Limits(),witness=True):
    clauses=validate_formula(n,clauses)
    if order not in ("min-frontier","natural"):raise ValueError("unknown order")
    if kernel not in ("hybrid","sparse"):raise ValueError("unknown kernel")
    engine=Engine(limits,kernel); st=engine.stats; start=perf_counter()
    factors=[]; history=[]; history_terms=0; cn=1; ce=0
    def result(status,count=None,bits=None,reason=None):
        st.elapsed_ms=round((perf_counter()-start)*1000,3)
        return Result(status,count,bits,n,len(clauses),st,reason)
    def retain(f):
        nonlocal cn,ce
        engine.inspect((f.terms,),f.exp)
        if not f.terms:return False
        if not f.support:
            cn*=f.terms[0];ce+=f.exp
            if cn<0:raise ArithmeticError("negative constant probability")
            shift=min(ce,v2(cn));cn>>=shift;ce-=shift
            engine.inspect_value(cn)
            st.peak_denominator_exponent=max(st.peak_denominator_exponent,ce)
        else:factors.append(f)
        return True
    def observe_resident():
        st.peak_resident_factor_terms=max(st.peak_resident_factor_terms,history_terms+sum(len(f.terms) for f in factors))
    try:
        for clause in clauses:
            # Guard before any potentially wide clause expansion.
            lits=set(clause)
            if not any(-l in lits for l in lits) and len(lits)>=limits.max_terms.bit_length():
                raise BudgetExceeded("clause factor exceeds local coefficient budget")
            if len({abs(v) for v in clause})<=3:st.native_clauses+=1
            else:st.generic_clauses+=1
            if not retain(clause_factor(clause)):return result("UNSAT",0)
            observe_resident()
        remaining=(1<<n)-1
        while remaining:
            bit=engine.choose(remaining,factors,order)
            remaining^=bit; v=bit.bit_length()
            st.elimination_order.append(v)
            bucket=[f for f in factors if f.support&bit]
            if not bucket:
                if witness:history.append((bit,()))
                st.eliminated_variables+=1
                continue
            union=0
            for f in bucket:union|=f.support
            frontier=(union&~bit).bit_count()
            st.max_frontier=max(st.max_frontier,frontier)
            if frontier>limits.max_frontier:raise BudgetExceeded(f"frontier budget {limits.max_frontier} exceeded")
            factors=[f for f in factors if not f.support&bit]
            if witness:
                history.append((bit,tuple(bucket)))
                history_terms+=sum(len(f.terms) for f in bucket)
            out=engine.fold_bucket(bucket,bit)
            st.eliminated_variables+=1
            if not retain(out):
                observe_resident()
                return result("UNSAT",0)
            observe_resident()
        assert not factors
        # cn / 2^ce = exact uniform satisfying proportion. Scale to integer.
        if n>=ce: count=cn<<(n-ce)
        else:
            q,r=divmod(cn,1<<(ce-n))
            if r:raise ArithmeticError("nonintegral satisfying count")
            count=q
        if not 0<=count<=1<<n:raise ArithmeticError("count outside Boolean domain")
        if count==0:return result("UNSAT",0)
        bits=None
        if witness:
            ones=0; bits=[0]*n
            for bit,bucket in reversed(history):
                def positive(mask):
                    for f in bucket:
                        st.witness_evaluated_terms+=len(f.terms)
                        x=f.evaluate_numerator(mask)
                        if x<0:raise ArithmeticError("negative witness factor")
                        if x==0:return False
                    return True
                if not positive(ones):
                    if not positive(ones|bit):raise ArithmeticError("witness reconstruction failed")
                    ones|=bit;bits[bit.bit_length()-1]=1
            if not witness_ok(clauses,bits):raise ArithmeticError("reconstructed witness fails original clauses")
        return result("SAT",count,bits)
    except BudgetExceeded as err:
        return result("UNKNOWN_BUDGET",reason=str(err))

def brute_count(n,clauses):
    """Independent reference, restricted to small tests. Never used by solve."""
    clauses=validate_formula(n,clauses)
    return sum(witness_ok(clauses,bits) for bits in product((0,1),repeat=n))

def parse_dimacs(text):
    header=None; clauses=[]; current=[]
    for ln in text.splitlines():
        s=ln.strip()
        if not s or s.startswith("c"):continue
        if s.startswith("p"):
            if header is not None or clauses or current:raise ValueError("duplicate/late DIMACS header")
            words=s.split()
            if len(words)!=4 or words[:2]!=["p","cnf"]:raise ValueError("expected p cnf n m")
            header=tuple(map(int,words[2:]))
            if min(header)<0:raise ValueError("negative DIMACS size")
            continue
        if header is None:raise ValueError("missing DIMACS header")
        for t in map(int,s.split()):
            if t==0:clauses.append(tuple(current));current=[]
            else:current.append(t)
    if header is None or current or len(clauses)!=header[1]:raise ValueError("incomplete DIMACS formula or clause count mismatch")
    return header[0],validate_formula(header[0],clauses)
