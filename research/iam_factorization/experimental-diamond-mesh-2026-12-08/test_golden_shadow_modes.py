from sympy import primerange
from random import Random
import subprocess
ps=list(primerange(3,5000));rng=Random(9);count=0
for _ in range(120):
    p=rng.choice(ps);q=rng.choice([q for q in ps if p<=q<2*p]);N=p*q
    rows=[]
    for mode in ('shadow','blocked','tiles','tiles_plus'):
        r=subprocess.check_output(['./golden_shadow_inverse',str(N),mode],text=True).split()
        d,n,passes,squares=map(int,r[1:5])
        assert 1<d<N and N%d==0
        rows.append((d,n,passes,squares))
    assert rows[0]==rows[1]==rows[2] and rows[0][:2]==rows[3][:2] and rows[0][3]==rows[3][3]
    count+=1
print('small random balanced cases exact matched modes',count)
