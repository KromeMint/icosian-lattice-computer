"""Only public input JSON; independent process per engine, no witnesses."""
import json,sys,subprocess
from pathlib import Path
P=Path(__file__).resolve().parent
pub=json.loads((P/'sweep_inputs.json').read_text())

def run(kind):
    if kind!='geometry':
        old=P.parent/'v0.9.5'
        if not old.exists():old=P.parent/'iam-factorization-v0_9_5'
        sys.path.insert(0,str(old))
    from engine import solve
    B=pub['per_arm_cap'] if kind!='scalar_total' else pub['scalar_total_cap'];out=[]
    for row in pub['samples']:
        n=row['N']
        if kind=='geometry':
            r=solve(n,lift_width=pub['lift_width'],fold_width=pub['fold_width'],max_gaps=B,backend='gmp')
            fields={'plane':r.get('plane'),'arms':[{'D':a['D'],'status':a.get('status'),'seed_gcd':a.get('seed_gcd'),'prefix':a.get('fold',{}).get('prefix'),'gap':a.get('fold',{}).get('gap')} for a in r['arms']]}
        else:
            r=solve(n,max_width=pub['lift_width'],tile_rows=pub['fold_width'],max_gaps=B,backend='gmp')
            fields={'stage':r['stages'][-1],'method':r['method'],'witness_index_hex':r.get('witness_index_hex'),'common_rank':r.get('common_rank')}
        out.append(dict(id=row['id'],N=n,status=r['status'],factor=r.get('factor'),cofactor=r.get('cofactor'),gap=r.get('lifted_gap'),seconds=r['seconds'],**fields))
    (P/f'sweep_{kind}.json').write_text(json.dumps(out,separators=(',',':'))+'\n')
    print(kind,sum(x['status']=='FACTOR' for x in out),sum(x['seconds'] for x in out),flush=True)
if __name__=='__main__':
    if len(sys.argv)>1:run(sys.argv[1])
    else:
        for kind in ('geometry','scalar_single','scalar_total'):subprocess.run([sys.executable,__file__,kind],check=True)
