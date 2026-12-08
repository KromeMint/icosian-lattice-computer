"""Independent shared phase / non-identity checks and example exact lattice rank."""
import json,math
from sympy import factorint,sqrt_mod,legendre_symbol
from rectangle import *
from cross_phase import tpower
M=math.lcm(*range(1,257));out=[]
for tag in ('replay','fresh'):
    for row in json.load(open(tag+'.json')):
        r=row['rect']
        if r['status']!='FACTOR':continue
        p=r['factor'];i,j=r['i'],r['j'];d,S=get_states(p,pairs()[r['pair']]);assert d==1
        (Ra,a),(Rb,b)=S;a=Ra.power(a,M);b=Rb.power(b,M)
        x=Ra.power(a,i);y=Rb.power(b,j)
        ta=Ra.ka(x[:2],x[:2]);tb=Rb.ka(y[:2],y[:2])
        assert Ra.kgcd(Ra.ks(ta,tb))==p
        assert not (Ra.kgcd(Ra.ks(ta,(2,0)))==p and Rb.kgcd(Rb.ks(tb,(2,0)))==p)
        if r['N']==92860630669253:
            roots=sqrt_mod(5,p,all_roots=True)
            for phi in [((int(z)+1)*pow(2,-1,p))%p for z in roots] or [None]:
                def em(t):return ((t[0]+phi*t[1])%p,0) if phi is not None else t
                if em(ta)!=em(tb):continue
                orders=[]
                for RR,g in [(Ra,a),(Rb,b)]:
                    t=em(RR.ka(g[:2],g[:2]));D=em(RR.D)
                    chi=int(legendre_symbol((-D[0])%p,p)) if phi is not None else int(legendre_symbol(RR.knorm(D),p))
                    k=(p if phi is not None else p*p)-chi
                    for l in factorint(k):
                        while k%l==0 and tpower(RR,t,k//l)==(2,0):k//=l
                    assert tpower(RR,t,k)==(2,0)
                    assert all(tpower(RR,t,k//l)!=(2,0) for l in factorint(k))
                    orders.append(k)
                assert orders==[4177,4177]
                print('fresh example matched embedding',phi,'orders',orders,'lattice index',math.lcm(*orders))
        out.append(dict(batch=tag,id=row['id'],factor=p,i=i,j=j,trace_a=ta,trace_b=tb))
json.dump(out,open('nonreturn_audit.json','w'),indent=2)
print('PASS',len(out),'proper factors through shared nonidentity eigenphase')
