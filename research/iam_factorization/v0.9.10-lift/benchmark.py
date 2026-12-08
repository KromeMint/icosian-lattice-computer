import json,subprocess,sys,time
from pathlib import Path
from rectangle import solve
from cross_phase import solve as diag
P=Path(__file__).resolve().parent
inputs=json.loads((P/'inputs.json').read_text())
def summary(r):
    return {k:v for k,v in r.items() if k!='ledger'}|dict(rows=sum(s['rows'] for s in r['ledger']),covered=sum(s['covered'] for s in r['ledger']),aliases=sum(s['aliases'] for s in r['ledger']),refinements=sum(s['refinements'] for s in r['ledger']))
def small():
    for tag,rows in [('replay',inputs['replay']),('fresh',inputs['samples'][:-2])]:
        results=[]
        for x in rows:
            a=solve(x['N'],lift_width=x['lift_width'],max_width=x['max_width'])
            b=diag(x['N'],lift_width=x['lift_width'],max_gaps=x['max_width']**2)
            c=diag(x['N'],lift_width=x['lift_width'],max_gaps=x['max_width'])
            results.append(dict(id=x['id'],rect=summary(a),diagonal_matched=b,diagonal_axis=c))
        (P/f'{tag}.json').write_text(json.dumps(results,separators=(',',':'))+'\n')
        print(tag,[(arm,sum(r[arm]['status']=='FACTOR' for r in results),round(sum(r[arm]['seconds'] for r in results),3)) for arm in ('rect','diagonal_matched','diagonal_axis')],flush=True)
def wide():
    for x in inputs['samples'][-2:]+inputs['known_controls']:
        t=time.monotonic()
        try:
            cp=subprocess.run([sys.executable,'rectangle.py',str(x['N']),'--lift-width',str(x['lift_width']),'--max-width',str(x['max_width'])],capture_output=True,text=True,timeout=120)
            r=dict(id=x['id'],wall_s=time.monotonic()-t,exit_code=cp.returncode,stderr=cp.stderr)
            if cp.returncode==0:r['result']=json.loads(cp.stdout)
            else:r['status']='PROCESS_FAILURE'
        except subprocess.TimeoutExpired:r=dict(id=x['id'],status='TIME_LIMIT',wall_s=time.monotonic()-t)
        (P/f'{x["id"]}.json').write_text(json.dumps(r,separators=(',',':'))+'\n')
        print(x['id'],summary(r['result']) if 'result'in r else r,flush=True)
if __name__=='__main__':{'small':small,'wide':wide}[sys.argv[1]]()
