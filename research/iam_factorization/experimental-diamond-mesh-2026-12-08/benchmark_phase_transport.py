"""Matched 1-worker direct/verified/release transport comparison."""
from pathlib import Path
import json,subprocess,time,math
P=Path(__file__).resolve().parent
for row in [json.loads(l) for l in (P/'block_bound_bench.jsonl').read_text().splitlines() if '"mode": "dual_wedge_block_bound"' in l]:
    bits=row['bits'];B,half={128:(10000,8192),160:(50000,16384),192:(150000,32768)}[bits]
    args=[row['N'],'1',str(B),str(half),'24','100000','1','4','1']
    for mode in ['dual_wedge_block_bound','dual_wedge_phase_verified','dual_wedge_phase_transport']:
        st=time.perf_counter();r=subprocess.run([str(P/mode),*args],capture_output=True,text=True);dur=time.perf_counter()-st
        assert r.returncode==0,(mode,r.stderr)
        z=next(l.split() for l in r.stdout.splitlines() if l.startswith('RESULT '));d=int(z[2]);N=int(row['N'])
        assert z[1]=='FACTOR' and 1<d<N and N%d==0
        w=next(l.split() for l in r.stdout.splitlines() if l.startswith('WITNESS '))
        x,y,g=map(int,w[1:4]);assert (x*x-y*y)%N==0 and d==g and d in (math.gcd(x-y,N),math.gcd(x+y,N))
        stats={z[i]:int(z[i+1]) for i in range(4,len(z),2)}
        profile=list(map(float,next(l.split()[1:] for l in r.stderr.splitlines() if l.startswith('PROFILE '))))
        print(json.dumps(dict(bits=bits,N=str(N),mode=mode,wall=dur,engine=float(z[3]),factor=str(d),cofactor=str(N//d),stats=stats,profile=profile,witness=w[1:])),flush=True)
