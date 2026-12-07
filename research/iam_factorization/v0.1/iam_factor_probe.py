import sys,json,random,time,os
from itertools import product
from math import isqrt
from pathlib import Path
sys.path.insert(0,os.environ.get('IAM_ROOT',str(Path.cwd())))
from nonlinear import solve_nonlinear,Limits
from differential import solve_differential
from verify_nonlinear import gate_clauses
class Circuit:
    def __init__(self,k):
        self.k=k; self.n=2*(k-2);self.cs=[]
        self.p=[True]+list(range(1,k-1))+[True]
        self.q=[True]+list(range(k-1,self.n+1))+[True]
        self.cache={}
    def gate(self,m,a,b):
        # Exact two-input constant and repeated-input simplification.
        if type(a)==bool and type(b)==bool:return bool(m>>(2*a+b)&1)
        if type(a)==bool:
            l,h=m>>(2*a)&1,m>>(2*a+1)&1
            return bool(l) if l==h else b if (l,h)==(0,1) else self.inv(b)
        if type(b)==bool:
            l,h=m>>b&1,m>>(2+b)&1
            return bool(l) if l==h else a if (l,h)==(0,1) else self.inv(a)
        if abs(a)==abs(b):
            l,h=[m>>(2*(x if a>0 else 1-x)+(x if b>0 else 1-x))&1 for x in (0,1)]
            return bool(l) if l==h else abs(a) if (l,h)==(0,1) else -abs(a)
        m=sum(((m>>(2*(x if a>0 else 1-x)+(y if b>0 else 1-y)))&1)<<(2*x+y) for x,y in product((0,1),repeat=2))
        a,b=abs(a),abs(b)
        if a>b:a,b=b,a;m=(m&9)|((m&2)<<1)|((m&4)>>1)
        key=(m,a,b)
        if key in self.cache:return self.cache[key]
        self.n+=1;self.cs.extend(gate_clauses(self.n,a,b,m));self.cache[key]=self.n
        return self.n
    def inv(self,a):return not a if type(a)==bool else -a
    def full(self,a,b,c):
        t=self.gate(6,a,b)
        return self.gate(6,t,c),self.gate(14,self.gate(8,a,b),self.gate(8,t,c))
    def multiplier(self,N):
        cols=[[] for _ in range(2*self.k+1)]
        for i,a in enumerate(self.p):
            for j,b in enumerate(self.q):cols[i+j].append(self.gate(8,a,b))
        for i in range(2*self.k):
            while len(cols[i])>=3:
                a,b,c=cols[i][:3];del cols[i][:3]
                s,c=self.full(a,b,c);cols[i].append(s);cols[i+1].append(c)
            if len(cols[i])==2:
                a,b=cols[i];cols[i]=[self.gate(6,a,b)];cols[i+1].append(self.gate(8,a,b))
            bit=cols[i][0] if cols[i] else False
            demand=bool(N>>i&1)
            if type(bit)==bool:
                if bit!=demand:self.cs.append([])
            else:self.cs.append([bit if demand else -bit])
        for c in cols[-1]:
            if type(c)==bool:
                if c:self.cs.append([])
            else:self.cs.append([-c])
        return self.n,self.cs
    def decode(self,w):
        def v(bits):return sum((int(b) if type(b)==bool else w[abs(b)-1]^(b<0))<<i for i,b in enumerate(bits))
        return v(self.p),v(self.q)
def prime(n):return n>1 and all(n%d for d in range(2,isqrt(n)+1))
def cases():
    rng=random.Random(20261207)
    for k in (4,5,6,7,8,9,10,11,12):
        ps=[n for n in range(1<<(k-1),1<<k) if prime(n)]
        a,b=rng.sample(ps,2);yield k,a,b
def run():
    rows=[]
    lim=Limits(max_work=500000,max_nodes=100000,max_cache=100000)
    for k,a,b in cases():
        N=a*b; circ=Circuit(k);n,cs=circ.multiplier(N)
        ref=sum(1 for p in range(1<<(k-1),1<<k) if N%p==0 and 1<<(k-1)<=N//p<1<<k)
        assert ref==2
        for label,fn in [('v0.4',lambda:solve_nonlinear(n,cs,limits=lim)),('v0.5-fused',lambda:solve_differential(n,cs,limits=lim)),('v0.5-goal',lambda:solve_differential(n,cs,limits=lim,goals=True))]:
            o=fn();dec=circ.decode(o.witness) if o.witness else None
            assert o.count is None or (o.count==ref and dec[0]*dec[1]==N),(k,label,o.as_dict(),dec)
            s=o.stats
            print(f'{k:2}x{k:<2} N={N:<9} gatevars={n:4} {label:11} {o.status:14} count={str(o.count):4} work={s.work:7} nodes={s.bdd_created:6} seeds={s.free_seeds:3} goal={getattr(s,"goal_rewrites",0):4} time={s.seconds:.3f} factors={dec}',flush=True)
            rows.append(dict(k=k,N=N,p=a,q=b,n=n,clauses=len(cs),mode=label,decoded=dec,reference=ref,result=o.as_dict()))
    Path(__file__).with_name('iam_factor_probe.json').write_text(json.dumps(rows,indent=2))
if __name__=='__main__':run()
