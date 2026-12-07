"""Measure whether exact joint residue/rectangle support rejects large cells.
All masks are computed from N,k; witness replay is a separate post-check."""
from signed_overlap import gaps,residual_support,native_pair,phase_cosets
from pathlib import Path
from fractions import Fraction
import json,time
def run():
    stats=[]
    for r in json.loads(Path('inputs.json').read_text()):
        N,k=r['N'],r['k'];G=gaps(N,k,63,halves=True)
        for M in (120,840,9240):
            start=time.perf_counter();raw=interval=kept=empty=0
            for g in G:
                S,R,I=residual_support(N,g,M,k)
                raw+=R;interval+=I;kept+=len(S);empty+=not S
            row=dict(**r,modulus=M,half_cells=len(G),empty=empty,raw=raw,interval=interval,kept=kept,elapsed_s=time.perf_counter()-start)
            stats.append(row);print(row,flush=True)
            Path('overlap_audit.json').write_text(json.dumps(stats,indent=2)+'\n')
    # Post-selection check, witness values not supplied to support.
    witnesses=[(3602489581242649,4104037324587437),(3041572966939937,4255788303512821),(3274879031078987,4213989454043723)]
    truth=[]
    for r,(p,q) in zip(json.loads(Path('inputs.json').read_text()),witnesses):
        N,k=r['N'],r['k'];assert p*q==N
        for g in gaps(N,k,63,halves=True):
            if not g.left<=Fraction(q,p)<=g.right:continue
            u,v=g.forward(p,q);assert g.inverse(u,v)==(p,q)
            for M in (120,840,9240):
                S,_,_=residual_support(N,g,M,k);assert (u%M,v%M) in S
            truth.append(dict(**r,gap=[g.a,g.b,g.c,g.d],U=u,V=v,**native_pair(u,v)))
    assert len(truth)==3
    Path('overlap_native_witnesses.json').write_text(json.dumps(truth,indent=2)+'\n')
    print('PASS 3 true signed residuals retained at all three moduli',flush=True)
if __name__=='__main__':run()
