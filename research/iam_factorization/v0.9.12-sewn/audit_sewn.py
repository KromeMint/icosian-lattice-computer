"""Post-run exact witness audit; solver never accesses truth."""
import json,math,hashlib
from pathlib import Path
from fractions import Fraction
from functools import lru_cache
from sympy import isprime
from sewn_geometry import catalogue,tau
from carrier import clocks,qsub,qmul,conj,mul,add,sub
from twin_geometry import local,data,trace
from envelope import events_through,product
from rational_rect import tp
from generate_sewn import generate,canonical
P=Path(__file__).resolve().parent
C=catalogue()
def load(f):return json.loads(Path(f).read_text())
def sibling(tag):
    a=P.parent/f'iam-factorization-v0_9_{tag.replace("-","-")}'
    if not a.exists():a=P.parent/f'v0.9.{tag}'
    return a
old9=sibling('9-twin');old10=sibling('10-lift')
@lru_cache(None)
def M(W):return product(p for _,p in events_through(W))

def pairwords(spec):
    s=spec['source'];c=clocks()[s['clock']];n,h=s['tick'],s['step'];f=lambda q:tau(q,*s['sew'])
    q,r=c[n],c[(n+h)%30];d=qsub(r,q);b,bn=qsub(q,f(q)),qsub(r,f(r));A=local(c,n,h)
    if spec['kind']=='orientation_twins':w=(qmul(A,f(A)),qmul(A,conj(f(A))))
    elif spec['kind']=='edge_bridge':w=qmul(d,conj(f(d))),qmul(b,conj(bn))
    else:w=b,qmul(b,conj(bn))
    assert tuple(trace(*data(x)[:2])[0] for x in w)==spec['t']
    return w
def powered_trace(N,q,e):
    # Independent full Hamilton multiplication; ordinary, undoubled raw
    # coordinates are valid since projective ratio cancels the scale.
    q=data(q)[2]
    def m(a,b):return tuple(x%N for x in mul(a,b))
    def A(a,b):return tuple(x%N for x in add(a,b))
    def S(a,b):return tuple(x%N for x in sub(a,b))
    def qm(x,y):
        s,b,c,d=x;t,i,j,k=y
        return (S(S(S(m(s,t),m(b,i)),m(c,j)),m(d,k)),
            A(A(S(m(s,i),m(d,j)),m(b,t)),m(c,k)),
            A(S(A(m(s,j),m(c,t)),m(b,k)),m(d,i)),
            A(A(S(m(s,k),m(c,i)),m(b,j)),m(d,t)))
    def norm(x):a,b=x;return (a*a+a*b-b*b)%N
    def inv(x):a,b=x;u=pow(norm(x),-1,N);return (a+b)*u%N,-b*u%N
    z=(0,0)
    for a in q:z=A(z,m(a,a))
    eta=tuple(m(x,inv(z)) for x in qm(q,q));r=((1,0),(0,0),(0,0),(0,0))
    for bit in bin(e)[2:]:
        r=qm(r,r)
        if bit=='1':r=qm(r,eta)
    out=A(r[0],r[0]);t=trace(*data(q)[:2])[0]
    assert out==(tp(t.numerator*pow(t.denominator,-1,N)%N,e,N),0)
    return out[0]
results=[]
def audit(r,p,q,batch,id):
    N=r['N'];assert p*q==N and isprime(p) and isprime(q)
    if r['status']!='FACTOR':return
    d=r['factor'];assert sorted((d,r['cofactor']))==sorted((p,q))
    m=r['method'];out=dict(batch=batch,id=id,N=N,factor=d,cofactor=N//d,method=m)
    if m=='singular':
        assert N%d==0
    elif m in ('single','strip'):
        t=Fraction(r['trace']);e=M(r['W'])*r['gap'] if m=='single' else int(r['witness_hex'],16)
        u=powered_trace(N,C['raw'][t]['q'],e)
        assert math.gcd(u-2,N)==d
        out.update(trace=str(t),exponent_bits=e.bit_length())
    elif m in ('pair_seed','rectangle'):
        spec=C['pairs'][r['pair']];a,b=pairwords(spec)
        if m=='rectangle':e,f=M(r['lift_width'])*r['i'],M(r['lift_width'])*r['j'];channel=2
        else:e=f=M(r['W']);channel=r['channel']
        u,v=powered_trace(N,a,e),powered_trace(N,b,f)
        z=[u-2,v-2,u-v][channel]
        assert math.gcd(z,N)==d
        out.update(pair=r['pair'],channel=channel)
        if m=='rectangle':out.update(i=r['i'],j=r['j'],trace_values=[u,v],shared_nonidentity=(u% d!=2%d and v%d!=2%d))
    else:raise AssertionError(m)
    results.append(out)
if __name__=='__main__':
    import sys
    for spec in C['pairs']:pairwords(spec)
    if '--geometry-only' in sys.argv:
        for batch in ('replay','replay2','fresh'):
            for x in load(P/f'{batch}.json'):
                for arm in ('single','pair'):
                    r=x[arm]
                    if r['status']=='FACTOR':audit(r,r['factor'],r['cofactor'],batch,x['id'])
        (P/'geometry_witness_audit.json').write_text(json.dumps(results,indent=2)+'\n')
        print('verified proper factors with independent full quaternion computations',len(results),flush=True)
        print('shared nonidentity rectangles',sum(r.get('shared_nonidentity',False) for r in results),'/',sum(r['method']=='rectangle' for r in results),flush=True)
        sys.exit(0)
    pub,wit=load(P/'inputs.json'),load(P/'witnesses.json')
    assert canonical(generate(wit['seed']))==canonical((pub,wit))
    assert hashlib.sha256(canonical(wit)).hexdigest()==pub['commitment']
    print('PASS fresh seed regeneration and truth commitment',flush=True)
    truth9={x['id']:x for x in load(old9/'witnesses.json')['witnesses']}
    truth10={x['id']:x for x in load(old10/'witnesses.json')['witnesses']}
    truth={x['id']:x for x in wit['witnesses']}
    for batch,wt in [('replay',truth9),('replay2',truth10),('fresh',truth)]:
        for x in load(P/f'{batch}.json'):
            w=wt[x['id']]
            for arm in ('single','pair'):audit(x[arm],w['p'],w['q'],batch,x['id'])
            for arm in ('old_single','old_pair'):
                r=x[arm]
                if r['status']=='FACTOR':assert sorted((r['factor'],r['cofactor']))==sorted((w['p'],w['q']))
        print('PASS',batch,'independent witnesses and factor products',flush=True)
    for batch,wt in [('replay143',truth10),('replay191',truth10),('fresh144',truth)]:
        raw=load(P/f'{batch}.json')
        assert raw['exit_code']==0
        w=wt[raw['id']]
        audit(raw['result'],w['p'],w['q'],batch,raw['id'])
        print('PASS',batch,'result',raw['result']['status'],flush=True)
    r=load(P/'extension144.json');w=truth['rough144_0']
    audit(r,w['p'],w['q'],'extension144','rough144_0')
    print('PASS extension144 result',r['status'],flush=True)
    (P/'witness_audit.json').write_text(json.dumps(results,indent=2)+'\n')
    print('verified native proper-factor witnesses',len(results),flush=True)
