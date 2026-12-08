"""Matched sparse-filter tests on the previous periodic fixtures."""
from pathlib import Path
import json,math,subprocess,time,sys
P=Path(__file__).resolve().parent
engine=sys.argv[1] if len(sys.argv)>1 else 'dual_wedge_sparse'
for a in [json.loads(l) for l in (P/'periodic_bench.jsonl').read_text().splitlines() if '"mode": "dual_wedge_periodic"' in l]:
    bits=a['bits'];B,M={128:(10000,8192),160:(50000,16384),192:(150000,32768)}[bits];N=int(a['N'])
    st=time.perf_counter();r=subprocess.run([str(P/engine),str(N),'1',str(B),str(M),'24','100000','1','4','1'],text=True,capture_output=True)
    z=next(l.split() for l in r.stdout.splitlines() if l.startswith('RESULT '));d=int(z[2]);assert r.returncode==0 and z[1]=='FACTOR' and 1<d<N and N%d==0,(r.stdout,r.stderr)
    w=next(l.split() for l in r.stdout.splitlines() if l.startswith('WITNESS '));x,y,g=map(int,w[1:4]);assert (x*x-y*y)%N==0 and d==g and d in (math.gcd(x-y,N),math.gcd(x+y,N))
    print(json.dumps(dict(bits=bits,N=str(N),factor=str(d),cofactor=str(N//d),engine=float(z[3]),wall=time.perf_counter()-st,stats={z[i]:int(z[i+1]) for i in range(4,len(z),2)},witness=w[1:],filter=[l for l in r.stderr.splitlines() if l.startswith(('RANK_TRIGGER','SPARSE_CORE','BATCH_','PROFILE'))])),flush=True)
