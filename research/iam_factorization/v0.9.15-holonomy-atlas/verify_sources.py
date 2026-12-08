"""Audit stored source words, pair provenance and introduced exact rank factors."""
from carrier import vertices,clocks,qmul,qsub,conj,G5,H,power,ONE
from sewn_geometry import tau,phase,sewings
from twin_geometry import data,trace,cg
from fractions import Fraction
from math import gcd,lcm,isqrt
from pathlib import Path
import json
from sewn_solver import stages
V=vertices()
def words(s):
    if 'diamond' in s:
        q=clocks()[s['clock']][s['tick']];a=qmul(power(G5,s['left_step']),q);b=qmul(q,power(H,s['right_step']));d=qmul(a,power(H,s['right_step']))
        assert d==qmul(power(G5,s['left_step']),b)
        assert s['diamond']==[V.index(v) for v in (q,a,b,d)]
        A=qmul(qsub(a,q),conj(qsub(b,q)));B=qmul(qsub(d,b),conj(qsub(d,a)));C=qmul(qsub(d,q),conj(qsub(a,b)))
        return {'incoming':A,'outgoing':B,'diagonal':C,'rail_transport':qmul(A,conj(B)),'rail_compose':qmul(A,B),'diagonal_in':qmul(C,conj(A)),'diagonal_out':qmul(C,conj(B))}
    g,h=V[s['g']],V[s['h']];gh,hg=qmul(g,h),qmul(h,g)
    A=qmul(qsub(g,ONE),conj(qsub(h,ONE)));B=qmul(qsub(gh,g),conj(qsub(hg,h)));C=qsub(gh,hg)
    return {'origin':A,'terminal':B,'diamond_gap':C,'gap':C,'transport':qmul(A,conj(B)),'compose':qmul(A,B),'diagonal_comparison':qmul(C,conj(A))}
def phases(s):
    out={}
    for w,Q in words(s).items():
        t=tau(Q,*s.get('sewing',s.get('sew')))
        out[w+'+']=phase(qmul(Q,t));out[w+'-']=phase(qmul(Q,conj(t)))
    return out
for f in ['new_catalogue.json','diamond_catalogue.json']:
    c=json.load(open(f))
    for w in c['words']:
        assert phases(w['source'])[w['word']]==Fraction(w['t'])
    for p in c['pairs']:
        t=phases(p['source']);kind=p['kind']
        if kind.endswith('-twins'):
            w=kind[:-6];ts=(t[w+'+'],t[w+'-'])
        else:
            a,b,s=kind.split('-');sgn='+' if s=='0' else '-';ts=(t[a+sgn],t[b+sgn])
        assert ts==tuple(map(Fraction,p['t']))
    print(f,'verified',len(c['words']),'sources and',len(c['pairs']),'source-paired phases',flush=True)
G=json.load(open('golden_catalogue.json'))['words']
for w in G:
    Q=words(w['source'])[w['word']];t=trace(*data(Q)[:2])
    assert t==tuple(map(Fraction,w['t']))
    for s in sewings():assert trace(*data(tau(Q,*s))[:2])==cg(t)
print('golden source phases and all six conjugate sewings verified',len(G),flush=True)

# Independent companion-matrix computation over F_p[phi].
def trace_power(t,k,p):
    def add(x,y):return ((x[0]+y[0])%p,(x[1]+y[1])%p)
    def mul(x,y):
        a,b=x;c,d=y
        return ((a*c+b*d)%p,(a*d+b*c+b*d)%p)
    def mat(A,B):
        return tuple(add(mul(A[i*2],B[j]),mul(A[i*2+1],B[2+j])) for i in range(2) for j in range(2))
    z=(0,0);o=(1,0);A=(t,(-1%p,0),o,z);R=(o,z,z,o)
    while k:
        if k&1:R=mat(R,A)
        A=mat(A,A);k>>=1
    return add(R[0],R[3])
def prime(n):return n>1 and all(n%d for d in range(2,isqrt(n)+1))
def primes_of(n):
    d=2
    while d*d<=n:
        if n%d==0:
            yield d
            while n%d==0:n//=d
        d+=1 if d==2 else 2
    if n>1:yield n
M=stages(4096)[1][-1][2]
for f in ['rank_atlas.json','wide_rank_atlas.json']:
    A=json.load(open(f));verified=0
    for w in A['rows']:
        t=tuple(map(Fraction,w['trace']));assert t==tuple(map(Fraction,G[w['id']]['t']))
        F=1
        for r in w['records']:
            p,k=r['p'],r['rank'];assert prime(p) and p%5 in (2,3)
            x=tuple(v.numerator*pow(v.denominator,-1,p)%p for v in t)
            assert (p*p-r['chi'])%k==0
            assert trace_power(x,k,p)==(2%p,0)
            for q in primes_of(k):assert trace_power(x,k//q,p)!=(2%p,0)
            u=k//gcd(k,M);nxt=lcm(F,u)
            assert u==r['extra'] and nxt//F==r['multiplier']>1
            F=nxt;verified+=1
        assert F==w['extra']
    print(f,'independent exact introduced rank records',verified,flush=True)
