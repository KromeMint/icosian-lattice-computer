"""Standalone verifier: companion-matrix powering and direct CRT reconstruction.
Does not import the search or v0.9.12 trace implementation.
"""
from fractions import Fraction
from itertools import product
from math import gcd,isqrt,prod

def trace_power(t,k,n):
    def times(a,b):
        return ((a[0]*b[0]+a[1]*b[2])%n,(a[0]*b[1]+a[1]*b[3])%n,
                (a[2]*b[0]+a[3]*b[2])%n,(a[2]*b[1]+a[3]*b[3])%n)
    a=(t,-1,1,0);r=(1,0,0,1)
    while k:
        if k&1:r=times(r,a)
        a=times(a,a);k>>=1
    return (r[0]+r[3])%n

def verify(c,*,cap=4096,base_limit=100020001):
    try:
        n=c['N']
        if type(n)!=int or n<2:return False
        if c['kind']=='trial':
            return n<=base_limit and all(n%d for d in range(2,isqrt(n)+1))
        if c['kind']!='phase_crt' or n%2==0:return False
        qs=set();mods=[]
        for w in c['witnesses']:
            q,e,E=w['q'],w['e'],w['E']
            if any(type(x)!=int for x in (q,e,E)) or q in qs or not 2<=q<n or not 1<=e<=n.bit_length() or E not in (n-1,n+1):return False
            child=w['prime_certificate']
            if child['N']!=q or not verify(child,cap=cap,base_limit=base_limit):return False
            m=q**e
            if E%m or E%(m*q)==0:return False
            t=Fraction(w['trace']);a,b=t.numerator,t.denominator
            if gcd(b*(a*a-4*b*b),n)!=1:return False
            t=a*pow(b,-1,n)%n
            if trace_power(t,E,n)!=2%n or gcd(trace_power(t,E//q,n)-2,n)!=1:return False
            qs.add(q);mods.append(m)
        if not mods:return False
        choices=[tuple({1%m,-1%m}) for m in mods]
        if prod(map(len,choices))>cap:return False
        M=prod(mods);C=[(M//m)*pow(M//m,-1,m) for m in mods]
        rs={sum(s*a for s,a in zip(sign,C))%M for sign in product(*choices)}
        root=isqrt(n);count=0
        for r in rs:
            a=r
            while a<2:a+=M
            for x in range(a,root+1,M):
                count+=1
                if count>cap or gcd(x,n)!=1:return False
        return c['exclusion']==dict(modulus=M,classes=len(rs),tested=count)
    except (KeyError,ValueError,TypeError,ZeroDivisionError,OverflowError):return False
