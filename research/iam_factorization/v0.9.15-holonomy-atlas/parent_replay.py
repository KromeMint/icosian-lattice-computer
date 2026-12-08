"""Independent factor check and replay of the root proof using its verified split."""
import json
from pathlib import Path
from fractions import Fraction
from math import gcd,prod
from time import perf_counter
from independent_verify import trace_power
from independent_coupled import verify
from coupled import Discovery,run
from prime_kernel import factor

x=next(x for x in json.loads(Path('shared_lift_results.json').read_text()) if x['result']['status']=='FACTOR')
r=x['result'];n=x['residual'];q=r['factor'];parent=x['parent']
E=int(json.loads(Path('shared_lift_exponent.json').read_text())['E_hex'],16)
w=next(w for w in r['ledger'] if w['kind']=='rational_pair' and w['id']==r['id'])
t,u=map(Fraction,w['traces'])
a,b=(v.numerator*pow(v.denominator,-1,n)%n for v in (t,u))
g=gcd(trace_power(a,E*r['i'],n)-trace_power(b,E*r['j'],n),n)
assert g==q and 1<q<n and n%q==0
start=perf_counter()
c=run(q,fold_budget=(1024,256))
assert c['status']=='PRIME' and verify(c['certificate'])
proof=dict(parent=parent,neighbor=x['neighbor'],residual=n,factor=q,cofactor=n//q,
           E_hex=hex(E),phase_pair=w['traces'],pair_id=r['id'],i=r['i'],j=r['j'],
           independent_gcd=g,prime_certificate=c['certificate'],certificate_seconds=perf_counter()-start)
Path('recovered_factor_proof.json').write_text(json.dumps(proof,indent=2))
print('independent factor and child prime verified',q,'cofactor bits',(n//q).bit_length(),'child certificate seconds',proof['certificate_seconds'],flush=True)

class Recovered(Discovery):
    def prove(self,N,*,top=False):
        if N==n:
            self.memo[N]=factor(N,q,'verified_shared_lift_rectangle')
            return self.memo[N]
        if N==q and not top:
            return dict(N=q,status='PRIME',certificate=c['certificate'])
        return super().prove(N,top=top)

old=next(x['result'] for x in json.loads(Path('../v0.9.14-coupled-proof/wide_sweep.json').read_text()) if x['N']==parent)
start=perf_counter()
d=Recovered(fold_budget=(4096,1024))
new=d.prove(parent,top=True)
if new['status']=='PRIME':
    assert verify(new['certificate'])
oldM=prod(old.get('groups',[]))
newM=prod(new.get('groups',new.get('certificate',{}).get('groups',[])))
out=dict(parent=parent,previous_status=old['status'],previous_modulus=oldM,new_modulus=newM,result=new,
         folds=d.folds,dependencies=d.graph,nodes=d.nodes,seconds=perf_counter()-start)
Path('parent_replay_results.json').write_text(json.dumps(out,indent=2))
print('root replay',new['status'],'closure modulus bits',oldM.bit_length(),'->',newM.bit_length(),'seconds',out['seconds'],flush=True)
