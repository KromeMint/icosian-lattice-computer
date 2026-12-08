"""N-only fixed-family multicore sample; no known factors used by collector."""
import json,subprocess,time
cases=[json.load(open('dual_wedge_bucket_closure_256_revisit.json')),json.load(open('bucket_closure_fresh_256.json'))]
for c in cases:
    args=c['config'][:];args[4]='8000'
    for e in ('dual_wedge_bucket_closure','fused_16384','fused_32768','fused_65536'):
        st=time.monotonic();p=subprocess.run(['./'+e,c['N'],*args],text=True,capture_output=True,check=True)
        z=next(l.split() for l in p.stdout.splitlines() if l.startswith('RESULT '));assert z[1]=='UNKNOWN'
        stats={z[i]:int(z[i+1]) for i in range(4,len(z),2)}
        out=dict(engine=e,N=c['N'],config=args,seconds=float(z[3]),wall=time.monotonic()-st,stats=stats,profile=p.stderr.splitlines()[-1])
        print(json.dumps(out),flush=True)
