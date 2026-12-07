"""Fixed progressive schedule across the entire matched corpus."""
from benchmark_weighted import jobs,dump,PRIMES,P20
from progressive import search
def run():
    rows=[]
    for r in jobs():
        N,k,p,q=[r[z] for z in ('N','k','p','q')]
        ps=P20 if k>=48 else PRIMES;fold=3 if k>=48 else 2;cap=1<<(35 if k<=40 else 38 if k<=44 else 43)
        a=search(N,k,Q=7,primes=ps,fold=fold,max_total_span=cap)
        if a['status']=='FOUND':assert [tuple(z) for z in a['factors']]==[(p,q)]
        rows.append(dict(k=k,N=N,p=p,q=q,mode='progressive7',span_cap=cap,**{z:v for z,v in a.items() if z!='trace'}))
        print(k,N,a['status'],a['waves'],a['windows'],a['checks'],a['indexed_span'],a['elapsed_s'],flush=True)
        dump(rows,'progressive_benchmark')
if __name__=='__main__':run()
