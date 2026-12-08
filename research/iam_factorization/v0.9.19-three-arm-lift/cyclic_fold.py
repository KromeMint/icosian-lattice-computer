"""Exact cyclic three-arm closure, compressed by signed differences and C3 labels."""
from math import gcd
from pathlib import Path
from time import perf_counter
from cubic_audit import cubic_states
from oriented_fold import gcds,diff
from twin_fold import ONE
import json
E=int(json.loads(Path('../v0.9.15-holonomy-atlas/shared_lift_exponent.json').read_text())['E_hex'],16)
K=E//(2**12*3**7)
def state_map(L):
    out={};count=0
    for a,b in ((0,1),(1,2),(2,0)):
        for s in (1,-1):
            for d in (range(1-L,L) if s==1 else range(2,2*L+1)):
                lo,hi=(max(1,1-d),min(L,L-d)) if s==1 else (max(1,d-L),min(L,d-1))
                assert lo<=hi
                count+=hi-lo+1
                # h is linear in j mod 3, so three consecutive j cover all
                # residues that occur in this entire interval.
                for j in range(lo,min(hi+1,lo+3)):
                    i=d+s*j;h=(s*b*j-a*i)%3
                    assert 1<=i<=L and 1<=j<=L
                    out.setdefault((d,h),(a,b,i,j,s))
    assert count==6*L*L
    return out,count
def scan(n,L=1024):
    R,z,w,_=cubic_states(n);states,count=state_map(L);rows=[];start=perf_counter()
    T=[ONE,w,R.power(w,2)]
    for label,k in [('joint_free',K),('three_free',E//3**7),('full_tagged',E)]:
        g=R.power(z,k);p=[ONE]
        for i in range(1,2*L+1):p.append(R.mul(p[-1],g))
        aliases=norm_alias=0
        for (d,h),(a,b,i,j,s) in states.items():
            x=p[d] if d>=0 else R.conj(p[-d]);D=diff(R,x,T[h])
            if D==(0,0,0,0):aliases+=1;continue
            dn,dc=gcds(R,D)
            if dn==n:norm_alias+=1
            for mode,f in [('norm',dn),('content',dc)]:
                if 1<f<n:
                    # Verify the actual ordered-arm coordinate, not only the
                    # compressed state. Scalar norm is unchanged by unit shift.
                    A=R.mul(g,T[a]);B=R.mul(g,T[b]);U=R.power(A,i);V=R.power(B,j)
                    if s<0:V=R.conj(V)
                    assert gcds(R,diff(R,U,V))[0 if mode=='norm' else 1]==f
                    return dict(N=n,status='FACTOR',factor=f,variant=label,arms=[a,b],coordinates=[i,j,s],gcd_kind=mode,state=[d,h],seconds=perf_counter()-start,rows=rows)
        rows.append(dict(variant=label,states=len(states),logical_coordinates=count,exact_alias_states=aliases,full_norm_alias_states=norm_alias))
    return dict(N=n,status='UNKNOWN',seconds=perf_counter()-start,rows=rows)
if __name__=='__main__':
    from collections import Counter
    # Independent literal-map check on small rectangles before the wide pass.
    for L in (1,2,3,4,8,12,23):
        M,_=state_map(L);B={(i-s*j,(s*b*j-a*i)%3) for a,b in ((0,1),(1,2),(2,0)) for s in (1,-1) for i in range(1,L+1) for j in range(1,L+1)}
        assert set(M)==B
    M,count=state_map(1024);print('verified exact C3 state map; logical',count,'distinct signed states',len(M),flush=True)
    A=json.loads(Path('../v0.9.16-orthogonal-atlas/orthogonal_results.json').read_text());out=[]
    for x in A:
        r=scan(x['residual']);out.append(x|dict(result=r));print(x['residual'].bit_length(),r['status'],r.get('factor'),round(r['seconds'],3),flush=True)
    Path('cyclic_fold_results.json').write_text(json.dumps(out,separators=(',',':')))
