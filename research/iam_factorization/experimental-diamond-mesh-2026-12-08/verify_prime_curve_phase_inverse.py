"""Independent replay of recovered phases and point witnesses (no search)."""
from math import lcm,gcd,prod
from pathlib import Path
import json
from verify_large_prime_field_certificates import prime,counts,pfields
from iam_large_prime_field_stress_2026_12_08 import GF,GeneralCurve,jacobian_mul
D=Path(__file__).resolve().parent
def rows(f):
 p=D/f;return [json.loads(l) for l in p.read_text().splitlines()] if p.exists() else []
def mul(E,k,P):return None if P is None else jacobian_mul(E,k,P)
def branches(p):
 out={}
 for r in counts:
  if r['event']!='curve_order' or r['p']!=p or r['root'] is None:continue
  m=r['seed_order'];f={}
  for q in map(int,r['order_factors']):
   e=0;z=m
   while z%q==0:z//=q;e+=1
   if e:f[q]=e;assert prime(q)
  assert prod(q**e for q,e in f.items())==m
  E=GeneralCurve(GF(p,r['root']),r['root'])
  assert mul(E,m,(0,1)) is None and all(mul(E,m//q,(0,1)) is not None for q in f)
  out[r['root']]=(E,m,f)
 assert len(out)==2
 return out
def targets_for(r,B):
 # Branch ordering is the original curve-count record order.
 return {root:None if H is None else tuple(H) for root,H in zip(B,r['targets'])}
def verify_projection(a,M,components,h30,B,H):
 z=30;assert a%30==h30
 for c in components:
  E,m,f=B[c['root']];q,e,d=c['ell'],c['e'],c['digits']
  assert f[q]==e and 0<=d<=e
  u=q**d;z=lcm(z,u)
  if d:
   # Exact projection check on the actual target; no secret is needed.
   G=mul(E,m//u,(0,1))
   assert mul(E,a%u,G)==mul(E,m//u,H[c['root']])
 assert z==M
def verify_full(a,B,H,h30):
 assert a%30==h30
 assert all(mul(E,a,(0,1))==H[root] for root,(E,m,f) in B.items())
full=partial=bounded=0
for name in ('phase_inverse_72_table.jsonl','phase_inverse_72_walk.jsonl','phase_inverse_80_walk.jsonl','phase_inverse_80_compiled.jsonl',
             'bounded_phase_64.jsonl','bounded_phase_120.jsonl','bounded_phase_120_compiled.jsonl','bounded_phase_128_compiled.jsonl','bounded_phase_132_compiled.jsonl','bounded_phase_136_compiled.jsonl'):
 for r in rows(name):
  B=branches(r['p']);H=targets_for(r,B);T=lcm(30,*[m for E,m,f in B.values()]);assert T==r['period']
  if r['event']=='phase_inverse':
   a,M=r['recovered'],r['recovered_modulus'];assert 0<=a<M and T%M==0
   verify_projection(a,M,r['components'],r['h30'],B,H)
   assert T//M==r['ambiguity'] and r['full']==(M==T)
   if M==T:
    verify_full(a,B,H,r['h30']);assert a==r['hidden_tick'];full+=1
   else:
    assert a==r['hidden_tick']%M;partial+=1
  else:
   a=r['recovered_tick'];bound=r['bound'];M=r['phase_modulus']
   if a is None:continue # unresolved record preserved, no claim
   assert 0<=a<bound<=T and T%M==0
   verify_full(a,B,H,r['h30']);assert a==r['hidden_tick'];bounded+=1
   verify_projection(a%M,M,r['components'],r['h30'],B,H)
   assert r['residual_hi']==(bound-1-a%M)//M
   if r['guide'].get('prime_order'):
    q=r['guide']['prime_order'];assert gcd(q,M)==1 and q>r['residual_hi'] and prime(q)
print('PASS full unbounded phase witnesses',full,'partial unbounded phase witnesses',partial,'bounded unique phase witnesses',bounded)

n_fib=n_scales=0
for name in ('dual_fib_phase_inverse.jsonl','dual_fib_phase_inverse_all.jsonl'):
 for r in rows(name):
  T=M=30;a=r['recovered'];assert a%30==r['h30']
  assert len(r['rows'])==len(r['observations'])
  for f,(u,v,U,V) in zip(r['rows'],r['observations']):
   p=f['p'];assert pfields[p]==f['kind'];F=GF(p)
   A,B=f['coefficients'];w=A+B*p
   assert 0<=A<p and 0<=B<p and (u*u+u*v-v*v)%p!=0
   assert (A*u+B*v)%p==U and (B*u+(A+B)*v)%p==V
   norm=F.norm(w);assert norm==f['norm'] and norm in (1,p-1)
   parity=int(norm==p-1);assert a%2==parity
   base_order,period=f['base_order'],f['period']
   mf={int(k):v for k,v in f['base_order_factors'].items()}
   pf={int(k):v for k,v in f['period_factors'].items()}
   assert prod(q**e for q,e in mf.items())==base_order and prod(q**e for q,e in pf.items())==period
   assert all(prime(q) for q in set(mf)|set(pf))
   assert F.pow(p,period)==1 and all(F.pow(p,period//q)!=1 for q in pf)
   root=f['root']
   if root is None:
    assert pow(5,(p-1)//2,p)==p-1 and period==base_order
    G=F;g=p;h=w
   else:
    assert (root*root-root-1)%p==0 and period==lcm(base_order,2)
    G=GF(p,root);g=root;h=(A+B*root)%p
    assert F.norm(((-root)%p)+p)==0
   assert G.pow(g,base_order)==1 and all(G.pow(g,base_order//q)!=1 for q in mf)
   z,n=f['recovered'],f['recovered_modulus'];n_check=1
   for c in f['components']:
    q,e,d=c['prime'],c['e'],c['digits'];assert mf[q]==e and 0<=d<=e
    v=q**d;n_check*=v
    assert G.pow(g,(base_order//v)*(z%v))==G.pow(h,base_order//v)
   assert n==n_check and a%n==z
   T=lcm(T,period);M=lcm(M,n,2)
   if r['full']:assert F.pow(p,a)==w
   n_scales+=1
  assert T==r['period'] and M==r['recovered_modulus'] and T//M==r['ambiguity']
  assert 0<=a<M and a==r['hidden_tick']%M
  if r['full']:assert M==T;n_fib+=1
print('PASS full dual Fibonacci inverse witnesses',n_fib,'scale state witnesses',n_scales)
