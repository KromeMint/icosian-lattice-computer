from pathlib import Path
from signed_square import search
import json
def run():
    root=Path(__file__).parent;rows=[]
    for r in json.loads((root/'square_benchmark.json').read_text()):
        if r['modulus']!=1920 or r['status']!='UNKNOWN_BUDGET':continue
        o=search(r['N'],r['k'],1920,10_000_000)
        assert all(a*b==r['N'] for a,b in o['factors'])
        if o['status']=='EXACT':assert o['factors']==[(r['p'],r['q'])]
        row=dict(k=r['k'],N=r['N'],p=r['p'],q=r['q'],**{a:b for a,b in o.items() if a!='trace'})
        rows.append(row);print(row,flush=True)
    (root/'square_recovery.json').write_text(json.dumps(rows,indent=2)+'\n')
if __name__=='__main__':run()
