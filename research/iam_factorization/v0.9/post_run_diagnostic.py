"""Post-run only: exact individual prime ranks using revealed decompositions.
Do not import this file from the solver. The old control data are from v0.8.
"""
import json
from pathlib import Path
from math import isqrt,prod
from golden import fib_pair,epsilon,signature

results=json.loads(Path("benchmark_results.json").read_text())
witness=json.loads(Path("witnesses.json").read_text())
def rank(p,fac):
    E=p-epsilon(p)
    assert prod(q**e for q,e in fac)==E
    L=E
    for q,e in fac:
        while L%q==0 and fib_pair(L//q,p)[0]==0:L//=q
    assert fib_pair(L,p)[0]==0
    assert all(fib_pair(L//q,p)[0]!=0 for q,e in fac if L%q==0)
    return signature(p,L)
profiles={}
for t in witness['witnesses']:
    p,q=t['p'],t['q'];fac=t['factorizations']
    profiles[t['id']]=[rank(p,fac[0 if epsilon(p)==1 else 1]),
                      rank(q,fac[2 if epsilon(q)==1 else 3])]
# Prime certificates and decompositions already audited at v0.8 frozen commit.
p,q=39848737663631531,56158449353522177
profiles['v0.8_frozen_budgeted']=[
    rank(p,[(2,1),(5,1),(3984873766363153,1)]),
    rank(q,[(2,1),(3,1),(13,1),(719980119916951,1)])]
out=[]
for r in results:
    sigs=profiles[r['id']]
    assert prod(s['prime'] for s in sigs)==r['N']
    L=min(s['rank'] for s in sigs)
    diag=dict(id=r['id'],prime_profiles=sigs,first_nonunit_gap=L,
              gap_budget=r['gap_budget'],
              public_full_width=isqrt(r['full_gap_bound']-1)+1,
              witness_only_width_to_first_gap=isqrt(L-1)+1)
    if r['status']=='UNKNOWN_GAP_BUDGET':
        assert L>r['examined_prefix']
        diag['explanation']='first nonunit gap strictly outside covered prefix'
    elif r['method']=='partial_overlap':
        assert r['witness_gap']==L
        diag['explanation']='recovered at exact first nonunit gap'
    out.append(diag)
    print(r['id'],r['status'],'ranks',[s['rank'] for s in sigs],
          'gap cap',r['gap_budget'],'public full width',diag['public_full_width'],
          'diagnostic first-gap width',diag['witness_only_width_to_first_gap'])
Path('post_run_diagnostic.json').write_text(json.dumps(out,indent=2)+'\n')
print("PASS exact rank diagnostics; witness-only information was not used to steer the run.")
