"""Independent proof checker: companion matrices and connected-component graph."""
from fractions import Fraction
from itertools import product
from math import gcd,isqrt,prod
from independent_verify import trace_power

def verify(c,*,cap=4096,base_limit=100020001):
    try:
        n=c['N']
        if type(n)!=int or n<2:return False
        if c['kind']=='trial':
            return n<=base_limit and all(n%d for d in range(2,isqrt(n)+1))
        if c['kind']!='coupled_crt' or n%2==0:return False
        edges={};powers={};seen=set();class_q={}
        for w in c['witnesses']:
            q,e,E=w['q'],w['e'],w['E']
            if any(type(v)!=int for v in (q,e,E)) or not 2<=q<n or not 1<=e<=n.bit_length() or E not in (n-1,n+1):return False
            if q not in seen:
                child=c['primes'][str(q)]
                if child['N']!=q or not verify(child,cap=cap,base_limit=base_limit):return False
                seen.add(q)
            m=q**e
            if E%m or E%(m*q)==0:return False
            f=Fraction(w['trace']);a,b=f.numerator,f.denominator;D=a*a-4*b*b
            if gcd(b*D,n)!=1:return False
            t=a*pow(b,-1,n)%n
            if trace_power(t,E,n)!=2%n or gcd(trace_power(t,E//q,n)-2,n)!=1:return False
            powers[q]=max(powers.get(q,1),m);edges.setdefault(q,set())
            if m>2:class_q.setdefault(D,set()).add(q)
        if not powers or set(c['primes'])!={str(q) for q in powers}:return False
        for d,S in class_q.items():
            for d2,T in class_q.items():
                z=d*d2
                if z>0 and isqrt(z)**2==z:
                    for q in S:edges[q].update(T)
        remain=set(powers);gs=[]
        while remain:
            q=remain.pop();component={q};todo=[q]
            while todo:
                nxt=edges[todo.pop()]&remain;remain-=nxt;component|=nxt;todo.extend(nxt)
            gs.append(prod(powers[q] for q in component))
        if sorted(gs)!=c['groups']:return False
        choices=[tuple({1%m,-1%m}) for m in gs]
        if prod(map(len,choices))>cap:return False
        M=prod(gs);C=[(M//m)*pow(M//m,-1,m) for m in gs]
        residues={sum(s*a for s,a in zip(sign,C))%M for sign in product(*choices)}
        root=isqrt(n);count=0
        for r in residues:
            a=r
            while a<2:a+=M
            for x in range(a,root+1,M):
                count+=1
                if count>cap or gcd(x,n)!=1:return False
        return c['exclusion']==dict(modulus=M,classes=len(residues),tested=count)
    except (KeyError,TypeError,ValueError,ZeroDivisionError,OverflowError):return False
