"""Post-run diagnostics only; no truth fed into discovery."""
import json,math
from pathlib import Path
from itertools import combinations
from phase_proof import residue_classes
prior=json.loads(Path('../v0.9.13-phase-proof/fresh_results.json').read_text())
rows=json.loads(Path('failed_replay.json').read_text())
def count(n,ms):
 M,rs=residue_classes(ms,2**20)
 root=math.isqrt(n);starts=[r+max(0,(2-r+M-1)//M)*M for r in rs]
 return len(rs),sum((root-v)//M+1 for v in starts if v<=root),M
out=[]
for x in rows:
 r=x['result'];n=x['N'];old=next(v['result'] for v in prior if v['N']==n)
 old_mods=[q**e for q,e in old['witnessed_powers']]
 gs=r['certificate']['groups'] if r['status']=='PRIME' else r['groups']
 c0,k0,M0=count(n,old_mods);c1,k1,M1=count(n,gs)
 rems=[d['remainder'] for d in r['dependencies'] if d['parent']==n]
 out.append(dict(N=n,bits=x['bits'],old_classes=c0,new_classes=c1,old_candidates=k0,new_candidates=k1,old_modulus_bits=M0.bit_length(),new_modulus_bits=M1.bit_length(),root_remainder_bits=[z.bit_length() for z in rems],status=r['status'],seconds=x['seconds']))
known=set(q for x in rows for d in x['result']['dependencies'] for q,e in d['known'] if q>10000)
rms=set(d['remainder'] for x in rows for d in x['result']['dependencies'] if d['remainder']>1)
shared=[dict(a=a,b=b,g=math.gcd(a,b)) for a,b in combinations(sorted(rms),2) if math.gcd(a,b)>1]
links=[dict(residual=r,known=q) for r in sorted(rms) for q in sorted(known) if r%q==0]
a=dict(roots=out,known_large_primes=len(known),unique_residuals=len(rms),common_residual_gcds=shared,known_prime_links=links)
Path('diagnostics.json').write_text(json.dumps(a,indent=2))
print(json.dumps(a,indent=2))
