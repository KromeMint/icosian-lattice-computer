from iam_factor_probe import *
class TriangularCircuit(Circuit):
    def __init__(self,k):
        super().__init__(k)
        self.n=k-2
        self.q=[True]
    def constrain(self,bit,demand):
        if type(bit)==bool:
            if bit!=demand:self.cs.append([])
        else:self.cs.append([bit if demand else -bit])
    def compressor(self,i,cols):
        while len(cols[i])>=3:
            a,b,c=cols[i][:3];del cols[i][:3]
            s,c=self.full(a,b,c);cols[i].append(s);cols[i+1].append(c)
        if len(cols[i])==2:
            a,b=cols[i];cols[i]=[self.gate(6,a,b)];cols[i+1].append(self.gate(8,a,b))
        return cols[i][0] if cols[i] else False
    def multiplier(self,N):
        cols=[[] for _ in range(2*self.k+1)]
        self.constrain(True,bool(N&1))
        for i in range(1,2*self.k):
            # For i<k, the yet-undefined q_i enters linearly since p_0=1.
            for j in range(self.k):
                t=i-j
                if 0<=t<len(self.q):cols[i].append(self.gate(8,self.p[j],self.q[t]))
            r=self.compressor(i,cols)
            demand=bool(N>>i&1)
            if i<self.k:
                qi=self.inv(r) if demand else r
                self.q.append(qi)
                cols[i+1].append(self.gate(8,r,qi))
                if i==self.k-1:self.constrain(qi,True)
            else:self.constrain(r,demand)
        for c in cols[-1]:self.constrain(c,False)
        return self.n,self.cs

def run():
    rows=[];lim=Limits(max_work=500000,max_nodes=100000,max_cache=100000)
    rng=random.Random(20261207)
    pairs=list(cases())
    for k in (13,14,15,16):
        # deterministic random prime selection without scanning every integer
        ps=[]
        while len(ps)<2:
            v=rng.randrange(1<<(k-1),1<<k)|1
            if v not in ps and prime(v):ps.append(v)
        pairs.append((k,*ps))
    for k,a,b in pairs:
        N=a*b;circ=TriangularCircuit(k);n,cs=circ.multiplier(N)
        ref=sum(1 for p in range(1<<(k-1),1<<k) if N%p==0 and 1<<(k-1)<=N//p<1<<k)
        assert ref==2
        for label,fn in [('v0.4-tri',lambda:solve_nonlinear(n,cs,limits=lim)),('v0.5-tri',lambda:solve_differential(n,cs,limits=lim,goals=True))]:
            o=fn();dec=circ.decode(o.witness) if o.witness else None
            assert o.count is None or (o.count==ref and dec[0]*dec[1]==N),(k,label,o.as_dict(),dec)
            s=o.stats
            print(f'{k:2}x{k:<2} N={N:<11} gatevars={n:4} {label:11} {o.status:14} count={str(o.count):4} work={s.work:7} nodes={s.bdd_created:6} seeds={s.free_seeds:3} goal={getattr(s,"goal_rewrites",0):4} time={s.seconds:.3f} factors={dec}',flush=True)
            rows.append(dict(k=k,N=N,p=a,q=b,n=n,clauses=len(cs),mode=label,decoded=dec,reference=ref,result=o.as_dict()))
    Path(__file__).with_name('iam_factor_triangular.json').write_text(json.dumps(rows,indent=2))
if __name__=='__main__':run()
