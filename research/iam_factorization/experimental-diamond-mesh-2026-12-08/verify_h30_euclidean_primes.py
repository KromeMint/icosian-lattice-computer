"""Recursive primality proof for all new successful factor pairs and the four
post-run residual probe fields. Partial n-1 factors are allowed only if their
certified product exceeds sqrt(n), with explicit witnesses for each prime.
"""
from pathlib import Path
from math import gcd,isqrt,prod
from functools import lru_cache
import sys,json
from sympy import factorint,isprime
D=Path(__file__).resolve().parent
files=('h30_euclidean_family.jsonl','h30_power_lift_matched.jsonl','h30_poly_lift_matched.jsonl','h30_euclidean_matched.jsonl','h30_euclidean_hard.jsonl','h30_quadratic_hard.jsonl')
need=set()
for n in files:
 p=D/n
 if not p.exists():p=D/'prime_relation'/n
 if not p.exists():continue
 for l in p.read_text().splitlines():
  r=json.loads(l);ps=list(map(int,r['postcheck']));assert prod(ps)==int(r['N']) and ps[0]!=ps[1]
  if r['status']=='FACTOR' or n=='h30_euclidean_hard.jsonl' and (r['bits'],r['index']) in ((208,0),(256,0)):need.update(ps)
for l in (D/'h30_poly_recovered_field_counts.jsonl').read_text().splitlines() if (D/'h30_poly_recovered_field_counts.jsonl').exists() else []:
 r=json.loads(l)['table'];need.add(r['p']);need.add(r['prime_residual'])
 for c in [r['seed_certificate'],*r['twist_certificates']]:need.update(map(int,c['factorization']))
path=D/'h30_euclidean_prime_certificates.json'
if '--generate' in sys.argv:
 db={}
 def make(n):
  if n in db:return
  assert isprime(n)
  if n<1<<20:
   assert n>=2 and all(n%i for i in range(2,isqrt(n)+1));db[n]={'trial':True};return
  fac=factorint(n-1,limit=1000000);f={int(q):int(e) for q,e in fac.items() if isprime(q)}
  if prod(q**e for q,e in f.items())<=isqrt(n):f={int(q):int(e) for q,e in factorint(n-1).items()}
  F=prod(q**e for q,e in f.items());assert (n-1)%F==0 and F*F>n
  w={}
  for q,e in f.items():
   make(q);a=next(a for a in range(2,10000) if pow(a,n-1,n)==1 and gcd(pow(a,(n-1)//q,n)-1,n)==1);w[q]=[e,a]
  db[n]={'factors':w}
 for n in sorted(need):make(n)
 path.write_text(json.dumps(db,sort_keys=True,indent=2)+'\n')
db={int(k):v for k,v in json.loads(path.read_text()).items()}
@lru_cache(None)
def prime(n):
 r=db[n]
 if r.get('trial'):return n>=2 and all(n%i for i in range(2,isqrt(n)+1))
 f={int(q):v for q,v in r['factors'].items()};F=prod(q**e for q,(e,a) in f.items())
 return (n-1)%F==0 and F*F>n and all(1<q<n and e>0 and prime(q) and pow(a,n-1,n)==1 and gcd(pow(a,(n-1)//q,n)-1,n)==1 for q,(e,a) in f.items())
assert need<=db.keys() and all(prime(n) for n in db)
print('PASS recursive prime proof nodes',len(db),'requested factor and diagnostic primes',len(need),'largest width',max(n.bit_length() for n in need))
