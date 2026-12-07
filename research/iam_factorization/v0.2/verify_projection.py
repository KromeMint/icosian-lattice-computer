from math import gcd
from random import Random
from signed_square import paired_phase_projection
from paired_wheel import lift
def run():
    tests=0
    for N in (x for x in range(1,240,2) if gcd(x,30)==1):
        # All roots on the eight H30 unit lanes. Lift three times to 240.
        states={(r,N*pow(r,-1,30)%30) for r in range(30) if gcd(r,30)==1}
        m=30
        for _ in range(3):
            children=set()
            for r,s in states:
                d=(N-r*s)//m
                for t in (0,1):
                    a,b,e,u=lift(r,s,m,d,t)
                    assert a*b+2*m*e==N
                    children.add((a,b))
            states=children;m*=2
        assert m==240
        U={(r+s)//2%120 for r,s in states}
        assert U==set(paired_phase_projection(N,120))
        tests+=1
    r=Random(61)
    for i in range(100):
        N=r.randrange(1,10**9)|1
        if gcd(N,30)!=1:continue
        for m in (120,240,480,960,1920):
            roots={((a+N*pow(a,-1,2*m)%(2*m))//2)%m for a in range(1,2*m,2) if gcd(a,2*m)==1}
            assert roots==set(paired_phase_projection(N,m))
            tests+=1
    print('PASS',tests,'exact mean-phase projections from paired unit residues')
if __name__=='__main__':run()
