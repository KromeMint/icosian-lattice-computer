"""Signed differential quotient with fused, exact residual factor counting.
Regular node references are even; the low bit is a Boolean phase flip.
"""
from nonlinear import value, Limits, solve_nonlinear
from solver import BudgetExceeded
from itertools import product
from fractions import Fraction

# Transport signs through each native truth mask. Index order 00,01,10,11.
TRANSPORT=tuple(tuple(tuple(sum(value(m,x^sa,y^sb)<<(2*x+y)
                    for x,y in product((0,1),repeat=2)) for sb in (0,1))
                    for sa in (0,1)) for m in range(16))

class SignedBDD:
    def __init__(self,seeds,stats,limits,charge):
        self.seeds=seeds;self.rank={v:i for i,v in enumerate(seeds)}
        self.nodes=[None];self.supports=[0];self.unique={}
        self.cache={};self.restrict_cache={};self.memo={}
        self.stats=stats;self.limits=limits;self.charge=charge
    def top(self,u):return len(self.seeds) if u<2 else self.nodes[u>>1][0]
    def scope(self,u):return self.supports[u>>1]
    def children(self,u):
        k,l,h=self.nodes[u>>1];s=u&1
        return l^s,h^s
    def cache_check(self):
        n=len(self.cache)+len(self.restrict_cache)+len(self.memo)
        if n>=self.limits.max_cache:raise BudgetExceeded("signed aggregate cache budget")
        self.stats.cache_peak=max(self.stats.cache_peak,n+1)
    def node(self,k,l,h):
        self.charge()
        if l==h:return l
        if min(self.top(l),self.top(h))<=k:raise ArithmeticError("unordered signed BDD")
        s=l&1
        if s:self.stats.sign_normalizations+=1
        key=(k,l^s,h^s)
        if key in self.unique:return self.unique[key]^s
        if self.stats.bdd_created>=self.limits.max_nodes:raise BudgetExceeded("signed BDD node budget")
        u=len(self.nodes)<<1;self.nodes.append(key)
        self.supports.append((1<<k)|self.scope(l)|self.scope(h));self.unique[key]=u
        self.stats.bdd_created+=1;self.stats.bdd_peak=max(self.stats.bdd_peak,len(self.unique))
        return u^s
    def var(self,v):return self.node(self.rank[v],0,1)
    def apply(self,m,a,b):
        self.charge()
        # Fold all input signs into the local mask, then remove its output anchor.
        if (a|b)&1:self.stats.sign_transports+=1
        m=TRANSPORT[m][a&1][b&1];a&=~1;b&=~1
        s=m&1;m^=15*s
        if m==0:return s
        if a==b:return (a if value(m,1,1) else 0)^s
        if a==0:return (b if value(m,0,1) else 0)^s
        if b==0:return (a if value(m,1,0) else 0)^s
        if m==12:return a^s
        if m==10:return b^s
        if value(m,0,1)==value(m,1,0) and a>b:a,b=b,a
        key=(m,a,b)
        if key in self.cache:
            self.stats.signed_apply_hits+=1;return self.cache[key]^s
        k=min(self.top(a),self.top(b))
        al,ah=self.children(a) if self.top(a)==k else (a,a)
        bl,bh=self.children(b) if self.top(b)==k else (b,b)
        u=self.node(k,self.apply(m,al,bl),self.apply(m,ah,bh))
        if u&1:raise ArithmeticError("zero anchor lost")
        self.cache_check();self.cache[key]=u
        return u^s
    def cofactor(self,u,k,b):
        if not (self.scope(u)>>k&1):return u
        self.charge()
        s=u&1;u^=s
        if self.top(u)==k:return self.children(u)[b]^s
        key=(u,k,b)
        if key in self.restrict_cache:return self.restrict_cache[key]^s
        l,h=self.children(u)
        v=self.node(self.top(u),self.cofactor(l,k,b),self.cofactor(h,k,b))
        self.cache_check();self.restrict_cache[key]=v
        return v^s
    def reachable(self,refs):
        seen=set();todo=list(refs)
        while todo:
            self.charge();u=todo.pop()>>1
            if not u or u in seen:continue
            seen.add(u);todo.extend(self.nodes[u][1:])
        return seen
    def count_witness(self,root,*,local=False,track=True):
        seen=self.reachable([root])
        if track:self.stats.bdd_reachable+=len(seen)
        if local:
            mask=self.scope(root);positions={}
            while mask:
                bit=mask&-mask;mask^=bit;positions[bit.bit_length()-1]=len(positions)
            w=len(positions)
            def top(ref):return w if ref<2 else positions[self.top(ref)]
        else:
            w=len(self.seeds);top=self.top
        counts={0:0}
        def cnt(ref):
            n=counts[ref>>1]
            return ((1<<(w-top(ref)))-n) if ref&1 else n
        for u in sorted(seen):
            self.charge();k,l,h=self.nodes[u]
            counts[u]=(cnt(l)<<(top(l)-top(u<<1)-1))+(cnt(h)<<(top(h)-top(u<<1)-1))
        count=cnt(root)<<top(root)
        if count.bit_length()>self.limits.max_bits:raise BudgetExceeded("integer bit budget")
        assignment={};u=root
        while u>=2:
            k=self.top(u);l,h=self.children(u)
            assignment[self.seeds[k]]=int(l==0);u=h if l==0 else l
        return count,assignment
    def normalize(self,refs):
        fs=set();support=0
        for r in refs:
            self.charge()
            if r==0:return None,0
            if r==1:continue
            if r^1 in fs:
                self.stats.complement_conflicts+=1;return None,0
            fs.add(r);support|=self.scope(r)
        return tuple(sorted(fs)),support
    def components(self,fs):
        # Merge intersecting supports; groups returned are truly independent.
        groups=[]
        for r in fs:
            self.charge();s=self.scope(r);rs=[r];rest=[]
            for t,ts in groups:
                if s&t:s|=t;rs.extend(ts)
                else:rest.append((t,ts))
            rest.append((s,rs));groups=rest
        return groups
    def solve_state(self,fs,support):
        self.charge()
        if fs is None:return 0,0
        if not fs:return 1,0
        if fs in self.memo:
            self.stats.factor_hits+=1;return self.memo[fs]
        self.stats.factor_states+=1
        self.stats.peak_factors=max(self.stats.peak_factors,len(fs))
        units={}
        for r in fs:
            self.charge()
            s=self.scope(r)
            if s&(s-1)==0:units[self.top(r)]=int(self.children(r)[0]==0)
        def branch(assign):
            refs=fs;assigned=0;ones=0
            for k,b in assign.items():
                assigned|=1<<k;ones|=b<<k
                refs=[self.cofactor(r,k,b) for r in refs]
            f,m=self.normalize(refs)
            if f is None:return 0,0
            c,w=self.solve_state(f,m)
            free=(support&~(m|assigned)).bit_count()
            return c<<free,w|ones
        if len(fs)==1:
            c,ws=self.count_witness(fs[0],local=True,track=False)
            ans=c,sum(b<<self.rank[v] for v,b in ws.items())
            self.stats.single_factor_folds+=1
        elif units:
            self.stats.unit_folds+=len(units)
            ans=branch(units)
        else:
            groups=self.components(fs)
            if len(groups)>1:
                self.stats.component_splits+=1;c=1;w=0
                for s,rs in groups:
                    x,y=self.solve_state(tuple(sorted(rs)),s)
                    c*=x;w|=y
                    if not c:break
                ans=c,w
            else:
                # Exact support is available from the quotient DAG. Prefer
                # small factors and high incidence; use a deterministic tie.
                degrees={}
                for r in fs:
                    self.charge();s=self.scope(r);weight=1<<max(0,3-s.bit_count())
                    while s:
                        bit=s&-s;k=bit.bit_length()-1;s^=bit
                        degrees[k]=degrees.get(k,0)+weight
                k=max(degrees,key=lambda k:(degrees[k],-k))
                a,wa=branch({k:0});b,wb=branch({k:1})
                if a==b:self.stats.equal_branch_counts+=1
                ans=a+b,wa if a else wb
        if ans[0].bit_length()>self.limits.max_bits:raise BudgetExceeded("integer bit budget")
        self.cache_check();self.memo[fs]=ans
        return ans
    def count_factors(self,refs):
        f,s=self.normalize(refs)
        if f is None:return 0,{}
        # Banded constraints can be folded in reverse frontier order with
        # compact shared suffixes instead of a deep factor-state call stack.
        if len(self.seeds)>64 and f and all(
            self.scope(r).bit_length()-self.top(r)<=4 for r in f
        ):
            root=1
            for r in sorted(f,key=lambda r:(-self.top(r),r)):
                root=self.apply(8,root,r)
                if root==0:return 0,{}
            self.stats.band_folds+=1
            return self.count_witness(root)
        self.stats.bdd_reachable+=len(self.reachable(refs))
        c,w=self.solve_state(f,s)
        c<<=len(self.seeds)-s.bit_count()
        if c.bit_length()>self.limits.max_bits:raise BudgetExceeded("integer bit budget")
        return c,{v:w>>k&1 for k,v in enumerate(self.seeds)}
    def overlap(self,a,b):
        """Exact signed phase overlap of two Boolean functions, over all seeds."""
        c,_=self.count_witness(self.apply(6,a,b));n=1<<len(self.seeds)
        return Fraction(n-2*c,n)

def solve_differential(n,clauses,*,limits=Limits(),witness=True,order="reverse",fused=True,goals=False):
    return solve_nonlinear(n,clauses,limits=limits,witness=witness,order=order,
                           backend="fused" if fused else "signed",goals=goals)

def backproject(gates,clauses,stats,charge):
    """Push demanded phase through native masks only when the rewrite is exact
    without general distributive expansion. Selected gates remain for lifting.
    """
    todo=[tuple(c) for c in clauses];out=set();seen=set()
    while todo:
        charge();c=tuple(sorted(set(todo.pop()),key=lambda v:(abs(v),v)))
        if c in seen:continue
        seen.add(c)
        if any(-v in c for v in c):continue
        if not c:return [()]
        expanded=False
        for lit in c:
            charge();g=gates.get(abs(lit))
            if g is None:continue
            want=int(lit>0);k=len(g.args)
            allowed=[w for w in product((0,1),repeat=k)
                     if value(g.mask,*((list(w)+[0,0])[:2]))==want]
            if len(allowed)==1<<k:
                stats.goal_rewrites+=1;expanded=True;break
            rest=tuple(v for v in c if v!=lit)
            if not allowed:
                todo.append(rest);stats.goal_rewrites+=1;expanded=True;break
            if len(allowed)==(1<<k)-1:
                bad=next(w for w in product((0,1),repeat=k) if w not in allowed)
                todo.append(rest+tuple(-v if b else v for v,b in zip(g.args,bad)))
                stats.goal_rewrites+=1;expanded=True;break
            if len(allowed)==1 and len(c)==1:
                todo.extend((v if b else -v,) for v,b in zip(g.args,allowed[0]))
                stats.goal_rewrites+=1;expanded=True;break
        if not expanded:out.add(c)
    stats.goal_clauses=len(out)
    return sorted(out)
