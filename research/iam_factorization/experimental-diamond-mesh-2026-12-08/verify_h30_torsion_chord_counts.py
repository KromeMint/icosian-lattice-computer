#!/usr/bin/env python3
"""After blind gcd only: use exact residual order to count both curve sectors.
Hasse interval proof by distinct order factors; independent affine replay.
"""
from verify_h30_torsion_chord import *
from sympy import factorint
from math import lcm

def exact_order(E,P,C):
 assert E.on(P) and E.mul(C,P) is None
 fs=factorint(C);n=C
 for ell in fs:
  while n%ell==0 and E.mul(n//ell,P) is None:n//=ell
 assert E.mul(n,P) is None and all(E.mul(n//ell,P) is not None for ell in fs if n%ell==0)
 return dict(point=P,order=int(n),factors={str(k):int(v) for k,v in factorint(n).items()})
def count_residual(p,E,P,ell):
 h=isqrt(4*p);L=p+1-h;U=p+1+h
 lo=(L+ell-1)//ell;hi=U//ell;w=hi-lo+1;m=isqrt(w-1)+1
 R=E.mul(ell,P);assert R is not None
 tab={};Q=None
 for j in range(m):tab.setdefault(Q,j);Q=E.add(Q,R)
 G=neg(E.f,Q);T=neg(E.f,E.mul(lo,R))
 for i in range((w+m-1)//m):
  j=tab.get(T)
  if j is not None and lo+i*m+j<=hi:
   C=(lo+i*m+j)*ell;assert E.mul(C,P) is None
   return C,len(tab),i+1,w
  T=E.add(T,G)
 raise AssertionError('unresolved count')
def exact_counts(row):
 w=row['data'];p=int(row['factor']);assert chi(p,int(w['delta']))==-1
 E=Mont(GF(p,0),int(w['sigma']),0);s=chord(p,E,int(w['slope']));assert s
 S,T,D,W,Pm=s;Em=curve(GF(p,0),E.A,E.B*D);P=Pm
 for ell in primerange(2,row['B1']+1):
  k=int(ell)
  while k<=row['B1']//ell:k*=int(ell)
  P=Em.mul(k,P)
 assert P is not None
 m,j,period=map(lambda k:int(w[k]),('m','j','D'))
 ann=next(k for k in (m*period-j,m*period+j) if Em.mul(k,P) is None)
 r=exact_order(Em,P,ann)['order'];assert r>1
 start=perf_counter();Cm,babies,giants,width=count_residual(p,Em,Pm,r);Cp=2*(p+1)-Cm
 assert Cp%12==0 and Cm%4==0
 L=p+1-isqrt(4*p);U=p+1+isqrt(4*p)
 rng=Random(p);cc={}
 for name,C,F,Q in [('plus',Cp,E,E.P),('minus',Cm,Em,Pm)]:
  certs=[];M=1
  for i in range(8):
   if i:
    while True:
     x=rng.randrange(p);v=x*(x*x+F.A*x+1)*pow(F.B,-1,p)%p
     y=sqrt_mod(v,p)
     if y is not None:Q=(x,int(y));break
   cert=exact_order(F,Q,C);certs.append(cert);M=lcm(M,cert['order'])
   if (L+M-1)//M==U//M==C//M:break
  else:raise RuntimeError('cardinality ambiguous')
  cc[name]=dict(count=C,certificates=certs,order_lcm=M)
 assert cc['plus']['count']+cc['minus']['count']==2*(p+1)
 return dict(bits=row['bits'],index=row['index'],p=p,N=row['N'],A=E.A,B=E.B,delta=D,slope=int(w['slope']),residual=r,annihilator=ann,counts=cc,babies=babies,giants=giants,width=width,wall=perf_counter()-start)
def prime_proof(n,db):
 if str(n) in db:return
 assert isprime(n)
 if n<1<<20:
  assert all(n%i for i in range(2,isqrt(n)+1));db[str(n)]={'trial':True};return
 ff=factorint(n-1);assert prod(k**e for k,e in ff.items())==n-1
 f={}
 for q,e in ff.items():
  q=int(q);prime_proof(q,db)
  a=next(a for a in range(2,10000) if pow(a,n-1,n)==1 and gcd(pow(a,(n-1)//q,n)-1,n)==1)
  f[str(q)]=[int(e),a]
 db[str(n)]={'factors':f}
def verify_prime(n,db):
 w=db[str(n)]
 if w.get('trial'):return n>=2 and all(n%i for i in range(2,isqrt(n)+1))
 f={int(k):v for k,v in w['factors'].items()};F=prod(q**e for q,(e,a) in f.items())
 return F*F>n and (n-1)%F==0 and all(q<n and e>0 and verify_prime(q,db) and pow(a,n-1,n)==1 and gcd(pow(a,(n-1)//q,n)-1,n)==1 for q,(e,a) in f.items())
if __name__=='__main__':
 db={};rows=[]
 for name in sys.argv[1:]:
  for line in Path(name).read_text().splitlines():
   r=json.loads(line)
   if r['status']!='FACTOR' or r['data']['sector']!='chord_minus':continue
   p=int(r['factor'])
   if chi(p,int(r['data']['delta']))!=-1:continue
   rr=exact_counts(r);rows.append(rr);prime_proof(p,db)
   for a in rr['counts'].values():
    for c in a['certificates']:
     for q in c['factors']:prime_proof(int(q),db)
   print(json.dumps(rr),flush=True)
 assert all(verify_prime(int(q),db) for q in db)
 print('PASS exact recursive prime proof nodes',len(db),'recovered fields',len(rows),flush=True)
 Path('h30_torsion_chord_count_certificates.json').write_text(json.dumps(dict(primes=db,counts=rows),indent=2)+'\n')
