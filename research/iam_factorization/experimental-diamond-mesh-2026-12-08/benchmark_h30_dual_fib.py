"""Matched N-only dual Fibonacci conic phase pretest, full pair retained."""
from pathlib import Path
import json,subprocess,sys,concurrent.futures,time
P=Path(__file__).resolve().parent
cases={}
for name in sys.argv[1:]:
 for l in Path(name).read_text().splitlines():
  r=json.loads(l);cases[r['N']]=r

def run(r):
 N=int(r['N']);p,q=map(int,r['postcheck']);assert p*q==N
 B1=100000;B2=8000000;start=time.perf_counter()
 out=subprocess.check_output([str(P/'h30_dual_fib_closure'),str(N),str(B1),str(B2)],text=True).split();d=int(out[1]);assert not d or d in (p,q)
 return dict(N=str(N),bits=r['bits'],small=r['small'],index=r['index'],B1=B1,B2=B2,status=out[0],factor=str(d),wall=time.perf_counter()-start,data=dict(zip(out[2::2],out[3::2])),postcheck=[str(p),str(q)])
with concurrent.futures.ThreadPoolExecutor(max_workers=2) as ex:
 for f in concurrent.futures.as_completed([ex.submit(run,r) for r in cases.values()]):print(json.dumps(f.result()),flush=True)
