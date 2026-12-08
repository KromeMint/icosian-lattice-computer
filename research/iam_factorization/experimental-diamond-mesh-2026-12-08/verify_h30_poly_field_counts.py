"""Independent count, twist and fixed-route outcome proof; no search."""
from pathlib import Path
from math import isqrt,prod,lcm
import json
from verify_h30_euclidean_primes import prime
from iam_large_prime_field_stress_2026_12_08 import GeneralCurve,GF,jacobian_mul
D=Path(__file__).resolve().parent
for l in (D/'h30_poly_recovered_field_counts.jsonl').read_text().splitlines():
 row=json.loads(l);r=row['table'];v=row['fixed'];p=r['p'];ell=r['prime_residual'];assert prime(p) and prime(ell) and int(r['N'])%p==0
 f=GF(p,0);E=GeneralCurve(f,*r['coefficients']);L=p+1-isqrt(4*p);U=p+1+isqrt(4*p)
 assert E.disc()!=0 and r['original_interval_width']==U-L+1 and r['narrowed_interval_width']==U//ell-(L+ell-1)//ell+1
 def cert(C,c):
  Q=tuple(c['point']);m=c['order'];fs={int(q):k for q,k in c['factorization'].items()};assert prod(q**k for q,k in fs.items())==m and all(prime(q) for q in fs)
  assert C.on(Q) and jacobian_mul(C,m,Q) is None and C.mul(m,Q) is None and all(jacobian_mul(C,m//q,Q) is not None for q in fs)
  return m
 n=r['count'];m=cert(E,r['seed_certificate']);assert m%ell==0 and n%m==0 and L<=n<=U and (L+m-1)//m==U//m==n//m
 z=r['twist_non_square'];assert f.pow(z,(p-1)//2)==p-1
 T=GeneralCurve(f,f.m(E.A,f.pow(z,2)),f.m(E.B,f.pow(z,3)));M=lcm(*(cert(T,c) for c in r['twist_certificates']));n2=r['twist_count'];assert n2%M==0 and (L+M-1)//M==U//M==n2//M and n+n2==2*(p+1)
 assert v['status']=='EXACT' and v['p']==p and v['count']==n and v['seed_order']==m and v['ell']==ell and v['retained']==30
 print('PASS exact count',p,n,'twist',n2,'seed order',m,'fixed route',v['steps'],'steps',v['wall'],'seconds')
