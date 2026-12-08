"""Ordered three-arm projective lift and explicit cyclic cubic branch tags."""
from pathlib import Path
from math import gcd
from fractions import Fraction as F
from time import perf_counter
from collections import Counter
from twin_fold import Ring,ONE
from cross_phase import tpower
from cubic_audit import cubic_states,TR,mod
from oriented_fold import rectangle,scan_axis,gcds,diff
import multiprocessing as mp,json
E=int(json.loads(Path('../v0.9.15-holonomy-atlas/shared_lift_exponent.json').read_text())['E_hex'],16)
V2,V3=12,7
assert E%(2**V2*3**V3)==0 and (E//2**V2)%2 and (E//3**V3)%3
K=E//(2**V2*3**V3)
C=json.loads(Path('triangle_closure.json').read_text())['rows']
INPUT=json.loads(Path('../v0.9.16-orthogonal-atlas/orthogonal_results.json').read_text())
def raw_states(n,w):
    R=Ring(n,tuple(w['D']));a,c,b=[tuple(x) for x in w['s']]
    raw=[R.kred(a)+(-1%n,0),R.kred(c)+(1,0),R.kred(b)+(1,0)]
    ds=[R.gcd(x) for x in raw]
    if any(d!=1 for d in ds):return R,raw,ds,None
    g=[R.mul(x,R.inverse(R.conj(x))) for x in raw]
    assert R.mul(g[0],g[1])==g[2]
    ts=[tuple(F(z) for z in t) for t in w['t']]
    assert [R.ka(x[:2],x[:2]) for x in g]==[mod(t,n) for t in ts]
    return R,raw,ds,g
def stage_grid(R,g):
    # all 104 (2^i,3^j) branches, preserve full phase vectors
    b=[R.power(x,K) for x in g]
    for i in range(V2+1):
        a=b[:]
        for j in range(V3+1):
            yield i,j,a
            a=[R.power(x,3) for x in a]
        b=[R.power(x,2) for x in b]
def test(n,L=1024):
    start=perf_counter();stages=[];folds=[];cubic=[];ret=[]
    def done(status,**kw):return dict(N=n,status=status,seconds=perf_counter()-start,L=L,stages=stages,folds=folds,cubic=cubic,**kw)
    def factor(d,**kw):assert 1<d<n and n%d==0;return done('FACTOR',factor=d,**kw)
    def check_vec(R,x):
        neg=R.scaled(ONE,(n-1,0))
        vals={}
        for h,g in enumerate(x):
            vals[f'arm{h}_minus1']=diff(R,g,ONE);vals[f'arm{h}_plus1']=diff(R,g,neg)
        for i,j in ((0,1),(1,2),(2,0)):
            vals[f'{i}_minus_{j}']=diff(R,x[i],x[j]);vals[f'{i}_minus_inverse_{j}']=diff(R,x[i],R.conj(x[j]))
        return {a:gcds(R,d) for a,d in vals.items()}
    def inspect(ck):
        for name,ds in ck.items():
            for mode,d in zip(('norm','content'),ds):
                if 1<d<n:return dict(factor=d,expression=name,gcd_kind=mode)
        return None
    for idx,w in enumerate(C):
        R,raw,ds,g=raw_states(n,w)
        if any(1<d<n for d in ds):return factor(next(d for d in ds if 1<d<n),method='singular_triangle',triple=idx)
        assert g is not None
        lifted={}
        for i,j,x in stage_grid(R,g):
            assert R.mul(x[0],x[1])==x[2]
            ck=check_vec(R,x);stages.append(dict(triple=idx,i=i,j=j,checks=ck))
            hit=inspect(ck)
            if hit:return factor(hit.pop('factor'),method='triangle_stage',triple=idx,i=i,j=j,**hit)
            if (i,j) in ((0,0),(V2,0),(V2,V3)):
                k=K*2**i*3**j
                assert [R.ka(z[:2],z[:2]) for z in x]==[tpower(R,mod(tuple(map(F,t)),n),k) for t in w['t']]
                lifted[i,j]=x
        ret.append((idx,R,lifted))
    R,z,w,X=cubic_states(n)
    for i,j,x in stage_grid(R,[z]):
        k=K*2**i*3**j;g=x[0]
        pows=[R.mul(g,R.power(w,(h*k)%3)) for h in range(3)]
        tags=[R.mul(g,R.power(w,h)) for h in range(3)]
        assert len(set(tags))==3 and len(set(R.power(a,3) for a in tags))==1
        assert pows==[tags[(h*k)%3] for h in range(3)]
        cp=check_vec(R,pows);ct=check_vec(R,tags)
        cubic.append(dict(i=i,j=j,k_mod3=k%3,power_distinct=len(set(pows)),tag_distinct=len(set(tags)),power_checks=cp,tag_checks=ct))
        for name,cks in [('power',cp),('tag',ct)]:
            hit=inspect(cks)
            if hit:return factor(hit.pop('factor'),method='cubic_stage',i=i,j=j,mode=name,**hit)
    # Full E is the control in the stage grid. For rectangles choose the two
    # branch-preserving boundary lifts, determined before input evaluation.
    for idx,R,lifted in ret:
        for i,j in ((0,0),(V2,0)):
            x=lifted[i,j]
            # Closed triangle has two independent axes; all three actual arm
            # vectors are retained, with B checked rather than discarded.
            for a,g in enumerate(x):
                f=scan_axis(R,g,L)
                if f:
                    k,d,mode=f;return factor(d,method='triangle_axis',triple=idx,i=i,j=j,arm=a,gap=k,gcd_kind=mode)
            f=rectangle(R,x[0],x[1],L);folds.append(dict(kind='triangle_closure',triple=idx,stage=[i,j],**f))
            if f['status']=='FACTOR':
                return factor(f['factor'],method='triangle_rectangle',triple=idx,stage=[i,j],coordinate=[f['i'],f['j'],f['sign']],gcd_kind=f['gcd_kind'])
    # Retain tag lanes at full and branch-preserving lifts; powers may
    # collapse but the transported tag is a different, explicitly labeled lift.
    R,z,w,X=cubic_states(n)
    for label,k in [('joint_free',K),('three_free',E//3**V3),('full_tagged',E)]:
        g=R.power(z,k);tags=[R.mul(g,R.power(w,h)) for h in range(3)]
        for a,b in ((0,1),(1,2),(2,0)):
            f=rectangle(R,tags[a],tags[b],L);folds.append(dict(kind='cubic_tagged',variant=label,arms=[a,b],**f))
            if f['status']=='FACTOR':
                return factor(f['factor'],method='cubic_rectangle',variant=label,arms=[a,b],coordinate=[f['i'],f['j'],f['sign']],gcd_kind=f['gcd_kind'])
    return done('UNKNOWN')
def worker(x):
    r=test(x['residual']);return {k:v for k,v in x.items() if k!='result'}|dict(result=r)
if __name__=='__main__':
    start=perf_counter();out=[]
    print('ordered triangles',len(C),'joint lift stages',104,'L',1024,'E bits',E.bit_length(),flush=True)
    with mp.get_context('fork').Pool(6) as p:
        for x in p.imap_unordered(worker,INPUT):
            r=x['result'];out.append(x)
            print(str(x['parent'])[:10],x['residual'].bit_length(),r['status'],r.get('factor'),r.get('method'),len(r['stages']),len(r['folds']),round(r['seconds'],3),flush=True)
            Path('three_arm_results.json').write_text(json.dumps(out,separators=(',',':')))
    print('parallel wall',perf_counter()-start,flush=True)
