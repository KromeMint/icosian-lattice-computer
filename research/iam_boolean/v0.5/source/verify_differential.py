from itertools import product
from random import Random
from fractions import Fraction
from nonlinear import Stats,Limits,native_gate
from differential import SignedBDD,solve_differential,TRANSPORT
from verify_nonlinear import verify as verify_nonlinear

def verify():
    from nonlinear import value
    st=Stats();bdd=SignedBDD((1,2,3),st,Limits(),lambda:None)
    def from_table(bits,k=0):
        if all(v==bits[0] for v in bits):return bits[0]
        half=len(bits)//2
        return bdd.node(k,from_table(bits[:half],k+1),from_table(bits[half:],k+1))
    tables=[tuple((i>>j)&1 for j in range(8)) for i in range(256)]
    refs=[from_table(t) for t in tables]
    assert len(set(refs))==256
    assert len(set(r>>1 for r in refs))==128
    for i,t in enumerate(tables):
        assert refs[i^255]==refs[i]^1
        assert bdd.count_witness(refs[i])[0]==sum(t)
        for k,b in product(range(3),(0,1)):
            restricted=tuple(t[(j&~(1<<(2-k)))|(b<<(2-k))] for j in range(8))
            assert bdd.cofactor(refs[i],k,b)==from_table(restricted)
    r=Random(57)
    for m in range(16):
        native_gate(m)
        for sa,sb in product((0,1),repeat=2):
            native_gate(TRANSPORT[m][sa][sb])
        for _ in range(256):
            i,j=r.randrange(256),r.randrange(256)
            bits=tuple(value(m,x,y) for x,y in zip(tables[i],tables[j]))
            u=bdd.apply(m,refs[i],refs[j]);assert u==from_table(bits)
    for _ in range(1000):
        ids=[r.randrange(256) for _ in range(r.randrange(1,6))]
        count,ws=bdd.count_factors([refs[i] for i in ids])
        assert count==sum(all(tables[i][j] for i in ids) for j in range(8))
        if count:
            k=sum(ws[v]<<(3-v) for v in (1,2,3))
            assert all(tables[i][k] for i in ids)
        i,j=r.randrange(256),r.randrange(256)
        assert bdd.overlap(refs[i],refs[j])==Fraction(sum(1 if x==y else -1 for x,y in zip(tables[i],tables[j])),8)
    print("SIGNED QUOTIENT VERIFIED: 256 functions -> 128 classes; 1536 cofactors; 4096 apply cases; 1000 fused/overlap cases",flush=True)
    for f,g in ((False,False),(True,False),(True,True)):
        verify_nonlinear(lambda n,cs,**kw:solve_differential(n,cs,fused=f,goals=g,**kw))
        print('DIFFERENTIAL MODE VERIFIED:', 'goals' if g else 'fused' if f else 'signed',flush=True)

if __name__=='__main__':verify()
