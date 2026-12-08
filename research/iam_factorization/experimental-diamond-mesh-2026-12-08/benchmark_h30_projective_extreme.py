"""Escalated balanced tests including exact previous geometry failures.
No selection for factor smoothness; old factors used only for post-run checking.
"""
from benchmark_h30_projective import fixture,P
from sympy import isprime
import subprocess,json,concurrent.futures,time,sys

def test(job):
 bits,i,p,q=job;N=p*q;B1=100000;B2=8000000;nc=48;key=703818+bits*1000+i;mode='rational' if i%2 else 'mixed';start=time.perf_counter()
 base=dict(bits=bits,small=min(p,q).bit_length(),index=i,N=str(N),B1=B1,B2=B2,curves=nc,mode=mode,seed=key,postcheck=[str(p),str(q)])
 try:
  r=subprocess.run([str(P/'h30_projective_closure'),str(N),str(B1),str(B2),str(nc),str(key),mode],capture_output=True,text=True,timeout=240,check=True)
  row=r.stdout.split();d=int(row[1]);assert row[0] in ('FACTOR','UNKNOWN');assert not d or (d in (p,q) and N%d==0 and isprime(p) and isprime(q))
  return dict(base,status=row[0],factor=str(d),wall=time.perf_counter()-start,data=dict(zip(row[2::2],row[3::2])),curve_log=r.stderr.splitlines())
 except subprocess.TimeoutExpired:return dict(base,status='TIMEOUT',wall=time.perf_counter()-start)

if __name__=='__main__':
 jobs=[(126,900,5344947690184065307,8539135277491184543),(128,901,10796664990398259971,16565078994964389481)]
 jobs += [(b,i,*fixture(b,b//2,i)) for b in (144,160) for i in (0,1,2)]
 with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex:
  for f in concurrent.futures.as_completed([ex.submit(test,j) for j in jobs]):print(json.dumps(f.result()),flush=True)
