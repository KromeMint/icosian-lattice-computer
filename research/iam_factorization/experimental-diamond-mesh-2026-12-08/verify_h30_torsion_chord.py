#!/usr/bin/env python3
"""Independent affine/extension verification of torsion-retaining chord sectors.
No factors or group orders go into the blind engine.
"""
import json,sys
from pathlib import Path
from random import Random
from time import perf_counter
from math import gcd,isqrt,prod
from collections import Counter
from sympy import primerange,isprime,nextprime,sqrt_mod
from verify_h30_projective_closure import Mont
from verify_h30_conjugate_sectors import curve,neg,count,order
from iam_prime_field_curve_probe_2026_12_08 import GF,chi

class Quad(GF):
 def __init__(self,p,delta):
  super().__init__(p);self.delta=delta%p
 def m(self,x,y):
  p=self.p;b,a=divmod(x,p);d,c=divmod(y,p)
  return (a*c+self.delta*b*d)%p+p*((a*d+b*c)%p)
 def conj(self,x):
  b,a=divmod(x,self.p);return a+self.p*(-b%self.p)
 def norm(self,x):
  b,a=divmod(x,self.p);return (a*a-self.delta*b*b)%self.p

def chord(p,E,m):
 x,y=E.P;A,B=E.A,E.B
 S=(B*m*m-A-x)%p;T=B*(y-m*x)**2*pow(x,-1,p)%p
 D=(S*S-4*T)%p
 if not D:return
 W=(2*y+m*(S-2*x))%p;xm=(B*W*W*pow(D,-1,p)-A-S)%p
 ym=(W*(S-2*xm)*pow(D,-1,p)-m)*pow(2,-1,p)%p
 if not ym:return
 return S,T,D,W,(xm,ym)
def torsion(p,E,sigma):
 t=(sigma*sigma-5)*pow(4*sigma,-1,p)%p;h=(sigma*sigma+5)*pow(2*sigma,-1,p)%p
 T=(t,pow(t*t*h,-1,p));assert E.on(T) and E.mul(3,T) is None
 return T
def reconstruct(p,E,m,s):
 S,T,D,W,Pm=s;f=Quad(p,D);Q=curve(f,E.A,E.B)
 half=pow(2,-1,p);a=f.k(f.a(S,p),half);b=f.a(1,f.k(f.s(a,E.P[0]),m))
 P=(a,b);R=tuple(map(f.conj,P));V=(Pm[0],f.k(p,Pm[1]))
 assert all(Q.on(X) for X in (P,R,V))
 assert Q.add(P,R)==neg(f,E.P)
 assert Q.add(P,neg(f,R))==V
 assert Q.add(neg(f,E.P),V)==Q.mul(2,P)
 assert Q.add(neg(f,E.P),neg(f,V))==Q.mul(2,R)
 assert tuple(map(f.conj,V))==neg(f,V)
 return Q,P,R,V

def small():
 rng=Random(981723);z=Counter()
 for p in list(primerange(31,1000))[::4]:
  for _ in range(16):
   sigma=rng.randrange(6,p);m=rng.randrange(1,p)
   try:E=Mont(GF(p,0),sigma,0)
   except (AssertionError,ValueError):continue
   T=torsion(p,E,sigma);s=chord(p,E,m)
   if s is None:continue
   S,Pr,D,W,V=s
   E2=curve(GF(p,0),E.A,E.B*D);assert E2.on(V)
   C1,C2=count(p,E.A,E.B),count(p,E.A,E.B*D);assert C1%12==0
   if chi(p,D)==1:
    assert C1==C2;z['split']+=1
   else:
    reconstruct(p,E,m,s);assert C1+C2==2*(p+1)
    r1,r2=order(E,E.P,C1),order(E2,V,C2)
    z['inert']+=1;z['different_orders']+=r1!=r2;z['different_odd_part']+=r1//(r1&-r1)!=r2//(r2&-r2)
    z['negative_order_has_new_odd_prime']+=any(r1%ell for ell in primerange(3,r2+1) if r2%ell==0)
    if p%3==1:assert C2%3!=0
 print('PASS exact small-field count, torsion and chord replay',dict(z),flush=True)

# Recursive exact prime certificates. Candidate sampling intentionally makes
# n-1 contain a known prime > sqrt(n); it does not plant smooth group orders.
def certified_prime(bits,rng,db,residue=None):
 if bits<=20:
  p=int(nextprime(rng.randrange(1<<(bits-1), (1<<bits)-200)))
  assert p.bit_length()==bits;db[str(p)]={'trial':True};return p
 q=certified_prime(bits//2+3,rng,db)
 lo=((1<<(bits-1))-1+2*q-1)//(2*q);hi=((1<<bits)-2)//(2*q)
 while True:
  k=rng.randrange(lo,hi+1)
  if residue is not None and k%2!=(residue-1)//2:continue
  p=2*k*q+1
  if not isprime(p):continue
  a=next(a for a in range(2,1000) if pow(a,p-1,p)==1 and gcd(pow(a,(p-1)//q,p)-1,p)==1)
  db[str(p)]={'q':str(q),'a':a};return p
def check_prime(n,db):
 w=db[str(n)]
 if w.get('trial'):return n>=2 and all(n%i for i in range(2,isqrt(n)+1))
 q=int(w['q']);a=w['a']
 return q<n and q*q>n and (n-1)%q==0 and check_prime(q,db) and pow(a,n-1,n)==1 and gcd(pow(a,(n-1)//q,n)-1,n)==1

def scalar_replay(p,E,P,k):
 E.A24=(E.A+2)*pow(4,-1,p)%p;E.C24=1
 Q=E.mul(k,P);R=E.ladder(k,E.xz(P));assert E.on(Q)
 assert R!=(0,0) and E.match(R,Q)
 return Q

def large(directory):
 rng=Random(7413261);db={};rows=[]
 for bits in (128,256,512,1024,2048):
  start=perf_counter();p=certified_prime(bits,rng,db,3);assert p.bit_length()==bits and p%4==3 and check_prime(p,db)
  z=Counter()
  for i in range(4):
   sigma=rng.randrange(6,p);E=Mont(GF(p,0),sigma,0);torsion(p,E,sigma)
   while True:
    m=rng.randrange(1,p);s=chord(p,E,m)
    if s and chi(p,s[2])==-1:break
   Q,P,R,V=reconstruct(p,E,m,s);S,T,D,W,Pm=s
   f=Q.f;assert f.pow(p,p)==f.n(p) and f.pow(P[0],p)==R[0] and f.pow(P[1],p)==R[1]
   E2=curve(GF(p,0),E.A,E.B*D);assert E2.on(Pm)
   for j in range(3):
    k=rng.randrange(1,p);U=scalar_replay(p,E,E.P,k);Z=scalar_replay(p,E2,Pm,k)
    assert Q.mul(k,neg(f,E.P))==neg(f,U)
    assert Q.mul(k,V)==(None if Z is None else (Z[0],f.k(p,Z[1])))
    # Check actual scaled conjugate chord, not only the rational x coordinates.
    K=Q.mul(k,P);L=Q.mul(k,R)
    assert Q.add(K,L)==neg(f,U) and Q.add(K,neg(f,L))==Q.mul(k,V)
    z['scalar_pairs']+=1
   z['generic_curves']+=1
  # Exact cardinality on a declared symmetric special family:
  # chi(-1)=-1; f(-x)=-f(x), so the character sum is zero for every unit B.
  # Independent actual affine checks of [p+1]P on base and twist.
  for coefficient in (1, rng.randrange(1,p)):
   E=curve(GF(p,0),0,coefficient)
   for j in range(4):
    while True:
     x=rng.randrange(1,p);v=x*(x*x+1)*pow(coefficient,-1,p)%p
     if chi(p,v)==1:break
    y=pow(v,(p+1)//4,p);P=(x,y);assert E.on(P) and E.mul(p+1,P) is None
    z['proved_count_point_checks']+=1
   z['proved_count_curves']+=1
  row=dict(bits=bits,p=str(p),prime_certificate=True,structured_count=str(p+1),stats=dict(z),wall=perf_counter()-start)
  rows.append(row);print('PASS large field',json.dumps(row),flush=True)
  (directory/'h30_torsion_chord_field_primes.json').write_text(json.dumps(db,indent=2)+'\n')
  (directory/'h30_torsion_chord_fields.jsonl').write_text(''.join(json.dumps(r)+'\n' for r in rows))
 assert all(check_prime(int(n),db) for n in db)

def replay(row):
 N=int(row['N']);pp=list(map(int,row['postcheck']));assert N==prod(pp) and all(isprime(p) for p in pp)
 if row['status']!='FACTOR':return row['status']
 d=int(row['factor']);w=row['data'];assert d in pp and gcd(int(w['witness']),N)==d
 stage=w['stage'];sector=w['sector']
 if stage in ('setup','seed_x','chord_discriminant','chord_seed_y'):return 'factor_only_'+stage
 E=Mont(GF(d,0),int(w['sigma']),0);assert E.A==int(w['A'])%d and E.B==int(w['B'])%d
 if sector=='suyama':P=E.P
 elif sector=='chord_minus':
  s=chord(d,E,int(w['slope']));assert s is not None
  S,T,D,W,P=s
  assert (S,T,D,W)==tuple(int(w[k])%d for k in ('S','T','delta','W'))
  assert P==tuple(int(w[k])%d for k in ('xm','ym'))
  E=curve(GF(d,0),E.A,E.B*D);assert E.on(P)
 else:raise ValueError(sector)
 for ell in primerange(2,row['B1']+1):
  if stage=='stage1' and ell>int(w['pl']):break
  k=int(ell)
  while k<=row['B1']//ell:k*=int(ell)
  P=E.mul(k,P)
 if stage=='stage1':hit=P is None
 elif stage=='step':hit=E.mul(int(w['D']),P) is None
 elif stage=='stage2':
  m,j,pl,pr,D=map(lambda k:int(w[k]),('m','j','pl','pr','D'))
  assert 0<j<D//2 and gcd(j,D)==1 and (pl or pr)
  for ell,k in ((pl,D*m-j),(pr,D*m+j)):
   if ell:assert ell==k and row['B1']<ell<=row['B2'] and isprime(ell)
  hit=P is not None and any(E.mul(k,P) is None for k in (D*m-j,D*m+j))
 else:raise ValueError(stage)
 return stage if hit else 'factor_only_undefined'

if __name__=='__main__':
 if '--fields' in sys.argv:
  small();large(Path(__file__).resolve().parent)
 else:
  for fname in sys.argv[1:]:
   stats=Counter()
   for line in Path(fname).read_text().splitlines():
    row=json.loads(line);kind=replay(row);stats[(row['mode'],kind)]+=1
    if row['status']=='FACTOR':print('replay',row['bits'],row['index'],row['mode'],row['data']['sector'],kind,row['factor'],flush=True)
   print('PASS',fname,dict(stats),flush=True)
