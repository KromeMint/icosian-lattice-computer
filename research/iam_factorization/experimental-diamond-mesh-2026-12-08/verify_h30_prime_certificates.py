#!/usr/bin/env python3
"""Recursive exact prime proofs for every fixture prime up to 100 bits.
Larger unequal cofactors are checked for exact product and probable primality
in the independent closure replay, not claimed as proven prime here.
"""
from pathlib import Path
from math import gcd,isqrt,prod
from functools import lru_cache
import json,sys
from sympy import factorint,isprime
D=Path(__file__).resolve().parent
names=('h30_projective_compare.jsonl','h30_projective_hard.jsonl','h30_projective_uneven.jsonl','h30_projective_extreme.jsonl','h30_lift_matched.jsonl','h30_lift_large.jsonl','h30_dual_fib_results.jsonl')
need=set();larger=set()
for n in names:
 p=D/n
 if not p.exists():p=D/'prime_relation'/n
 if not p.exists():continue
 for line in p.read_text().splitlines():
  row=json.loads(line);ps=list(map(int,row['postcheck']));assert prod(ps)==int(row['N']) and len(set(ps))==2
  for q in ps:(need if q.bit_length()<=100 else larger).add(q)
for line in (D/'h30_recovered_field_counts.jsonl').read_text().splitlines() if (D/'h30_recovered_field_counts.jsonl').exists() else []:
 row=json.loads(line);need.add(row['p']);need.add(row['prime_residual'])
 for c in [row['seed_certificate'],*row['twist_certificates']]:need.update(map(int,c['factorization']))
path=D/'h30_prime_certificates.json'
if '--generate' in sys.argv:
 db={}
 def make(n):
  if n in db:return
  assert isprime(n)
  if n<1<<20:
   assert n>=2 and all(n%i for i in range(2,isqrt(n)+1));db[n]={'trial':True};return
  f=factorint(n-1);assert prod(q**e for q,e in f.items())==n-1
  w={}
  for q,e in f.items():
   make(q);a=next(a for a in range(2,10000) if pow(a,n-1,n)==1 and gcd(pow(a,(n-1)//q,n)-1,n)==1);w[q]=[e,a]
  db[n]={'factors':w}
 for n in sorted(need):make(n)
 path.write_text(json.dumps(db,sort_keys=True,indent=2)+'\n')
db={int(k):v for k,v in json.loads(path.read_text()).items()}
@lru_cache(None)
def verify(n):
 r=db[n]
 if r.get('trial'):return n>=2 and all(n%i for i in range(2,isqrt(n)+1))
 f={int(q):v for q,v in r['factors'].items()}
 return prod(q**e for q,(e,a) in f.items())==n-1 and all(1<q<n and e>0 and verify(q) and pow(a,n-1,n)==1 and gcd(pow(a,(n-1)//q,n)-1,n)==1 for q,(e,a) in f.items())
assert need<=db.keys() and all(verify(n) for n in db)
print('PASS exact recursive prime proofs',len(db),'distinct requested fixture/order primes',len(need),'larger unequal cofactors not covered',len(larger))
