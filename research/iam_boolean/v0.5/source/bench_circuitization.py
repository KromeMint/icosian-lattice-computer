"""Control: functional rank can be made large for ANY original 3-CNF."""
import json
from pathlib import Path
from itertools import product
from nonlinear import solve_nonlinear,Limits
from verify_nonlinear import gate_clauses

def circuitize(n,clauses):
    """Parsimonious 3-CNF -> native total gate graph + output unit."""
    out=[];outputs=[];num=n
    for a,b,c in clauses:
        assert len({abs(a),abs(b),abs(c)})==3
        num+=1
        m=sum(int((x if a>0 else 1-x) or (y if b>0 else 1-y))<<(2*x+y) for x,y in product((0,1),repeat=2))
        out+=gate_clauses(num,abs(a),abs(b),m)
        num+=1;m=14 if c>0 else 13 # x OR NOT y: bits (1,0,1,1)
        out+=gate_clauses(num,num-1,abs(c),m);outputs.append(num)
    root=outputs[0]
    for y in outputs[1:]:
        num+=1;out+=gate_clauses(num,root,y,8);root=num
    out.append((root,))
    return num,out

def run():
    base=Path(__file__).parent/'results'
    rows=[]
    data=json.loads((base/'nonlinear_benchmark.json').read_text())
    for target in (8,16,24,40,64,128):
        candidates=[r for r in data if r['n']==target and 'random' in r['case'] and r['reference'] is not None]
        if not candidates:continue
        r=candidates[0];N,cs=circuitize(target,r['clauses'])
        lim=Limits(max_work=500000,max_nodes=100000,max_cache=100000)
        o=solve_nonlinear(N,cs,limits=lim)
        if o.count is not None:assert o.count==r['reference']
        rows.append(dict(case=r['case'],original_n=target,original_clauses=r['clauses'],reference=r['reference'],clauses=cs,result=o.as_dict(),limits=lim.__dict__))
        print(target,'->',N,'selected',o.stats.selected,'seeds',o.stats.free_seeds,o.status,'verified',o.count==r['reference'],flush=True)
    (base/'circuitization_benchmark.json').write_text(json.dumps(rows,indent=2)+'\n')

if __name__=='__main__':run()
