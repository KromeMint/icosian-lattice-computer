"""Recursive partial-factor Pocklington proofs; leaves <=1000 by trial division.
Every accepted certificate is verified using only integer arithmetic."""
import json,math
from pathlib import Path
from sympy import factorint,isprime
P=Path(__file__).resolve().parent
audit=[json.loads((P/('diagnostic'+s+'.json')).read_text()) for s in ('143','191')]
roots={x[k] for x in audit for k in ('p','q')}
for x in audit:
    for pair in x['rows']:
        for rank in pair['ranks']:
            roots.update(a for a,e,prime in rank['certificate_primes'] if prime)
certs={};unproved=set()
def trial(n):return n>=2 and all(n%p for p in range(2,math.isqrt(n)+1))
def certify(n):
    if n in certs:return True
    if n in unproved:return False
    if n<=1000:
        if trial(n):certs[n]={'kind':'trial'};return True
        unproved.add(n);return False
    f=factorint(n-1,limit=2**17)
    F=1;terms=[]
    for q,e in sorted(f.items(),reverse=True):
        q,e=int(q),int(e)
        if not isprime(q) or not certify(q):continue
        a=next((a for a in range(2,1000) if pow(a,n-1,n)==1 and math.gcd(pow(a,(n-1)//q,n)-1,n)==1),None)
        if a is None:continue
        F*=q**e;terms.append([q,e,a])
        if F*F>n:break
    if F*F<=n:unproved.add(n);return False
    certs[n]=dict(kind='pocklington',terms=terms);return True
for n in sorted(roots):certify(n)
# Verify entirely without isprime() or factorint().
def verify(n,seen):
    if n in seen:return
    c=certs[n]
    if c['kind']=='trial':assert n<=1000 and trial(n)
    else:
        F=1;qs=set()
        for q,e,a in c['terms']:
            assert q<n and e>=1 and q not in qs;qs.add(q);verify(q,seen);F*=q**e
            assert pow(a,n-1,n)==1 and math.gcd(pow(a,(n-1)//q,n)-1,n)==1
        assert (n-1)%F==0 and F*F>n
    seen.add(n)
seen=set()
for n in sorted(certs):verify(n,seen)
unproven_roots=sorted(roots-set(certs))
out=dict(roots=sorted(roots),certificates={str(n):c for n,c in sorted(certs.items())},unproved_roots=unproven_roots)
(P/'prime_certificates.json').write_text(json.dumps(out,separators=(',',':'))+'\n')
print('verified prime roots',len(roots)-len(unproven_roots),'/',len(roots),'recursive certificates',len(certs),'unproved',unproven_roots)
for x in audit:print(x['N'],'p/q certified',x['p'] in certs,x['q'] in certs)
