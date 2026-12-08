import json,sys,time,subprocess
from pathlib import Path
from sewn_solver import solve
from cached_lift import solve as old_pair
from old_twin_reference import solve as old_single
P=Path(__file__).resolve().parent
inputs=json.loads((P/'inputs.json').read_text())
def summary(r):
    out={k:v for k,v in r.items() if k!='ledger'}
    a=[]
    for x in r['ledger']:
        if 'kind'in x:
            a.append([x['kind'],x.get('trace',x.get('pair')),x.get('status'),x.get('fold',{}).get('prefix',x.get('complete_width',0)),x.get('aliases',0),x.get('rows',0)])
    if a:out['arm_ledger']=a
    return out
def small():
    for tag,rows in [('replay',inputs['replay']),('replay2',inputs['replay2']),('fresh',inputs['samples'][:-1])]:
        results=[]
        for x in rows:
            N=x['N'];W=x['lift_width'];B=x['max_width']
            a=solve(N,lift_width=W,max_width=B,mode='single');b=solve(N,lift_width=W,max_width=B,mode='pair')
            c=old_single(N,lift_width=W,fold_width=B,max_gaps=B*B)
            d=old_pair(N,lift_width=W,max_width=B)
            result=dict(id=x['id'],single=summary(a),pair=summary(b),old_single=summary(c),old_pair=summary(d))
            if b['status']=='FACTOR' and b['pair']<21:result['prefix21']='FACTOR'
            else:result['prefix21']='UNKNOWN'
            results.append(result)
            if len(results)%16==0:print(tag,len(results),flush=True)
        (P/f'{tag}.json').write_text(json.dumps(results,separators=(',',':'))+'\n')
        print(tag,[(k,sum(r[k]['status']=='FACTOR' for r in results),round(sum(r[k]['seconds'] for r in results),3)) for k in ('single','pair','old_single','old_pair')],'prefix21',sum(r['prefix21']=='FACTOR' for r in results),'union',sum(r['single']['status']=='FACTOR' or r['pair']['status']=='FACTOR' for r in results),flush=True)
def wide(index):
    x=(inputs['wide_replays']+inputs['samples'][-1:])[index]
    tag=('replay143','replay191','fresh144')[index]
    # No wall-clock timeout. A completed search has an explicit coordinate cap.
    t=time.monotonic()
    with (P/f'{tag}.log').open('w') as f:
        cp=subprocess.run([sys.executable,'sewn_solver.py',str(x['N']),'--lift-width',str(x['lift_width']),'--max-width',str(x['max_width']),'--mode','combined','--progress'],stdout=subprocess.PIPE,stderr=f,text=True)
    raw=dict(id=x['id'],exit_code=cp.returncode,wall_s=time.monotonic()-t)
    if cp.returncode==0:raw['result']=json.loads(cp.stdout)
    else:raw['status']='PROCESS_FAILURE'
    (P/f'{tag}.json').write_text(json.dumps(raw,separators=(',',':'))+'\n')
    print(tag,{k:v for k,v in raw.get('result',raw).items() if k!='ledger'},flush=True)
if __name__=='__main__':
    if sys.argv[1]=='small':small()
    else:wide(int(sys.argv[2]))
