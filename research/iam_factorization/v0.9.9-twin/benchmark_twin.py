"""Public input only benchmark. Fresh process for previous solver imports."""
import json,time,sys,subprocess,resource,os,concurrent.futures
from pathlib import Path
P=Path(__file__).resolve().parent
pub=json.loads((P/'inputs.json').read_text())
OLD=P.parent/'v0.9.7'
if not OLD.exists():OLD=P.parent/'iam-factorization-v0_9_7'
def params(c,m=1):return dict(lift_width=c['lift_width'],fold_width=c['fold_width'],max_gaps=c['max_gaps']*m)
def summary(r):
    return {k:v for k,v in r.items() if k!='ledger'}|{'folds':sum(len([v for v in x.get('channels',[]) if 'fold'in v]) for x in r['ledger']) if r['version']=='0.9.9-twin' else sum(x['action']=='fold' for x in r['ledger'])}
def small(kind):
    if kind=='twin':
        from twin_engine import solve
        f=lambda c:solve(c['N'],**params(c))
    elif kind=='original':
        sys.path.insert(0,str(OLD))
        from terminal_lazy import solve
        f=lambda c:solve(c['N'],**params(c))
    else:
        sys.path.insert(0,str(OLD))
        import scheduler
        from terminal_lazy import StreamQuery
        scheduler.Query=StreamQuery
        f=lambda c:scheduler.solve(c['N'],**params(c,34),mode='terminal',policy='scalar')
    rows=[]
    for c in pub['samples'][:-1]:rows.append(dict(id=c['id'],**summary(f(c))))
    path=P/f'small_{kind}.json';assert not path.exists();path.write_text(json.dumps(rows,separators=(',',':'))+'\n')
    print(kind,sum(r['status']=='FACTOR' for r in rows),sum(r['seconds'] for r in rows),flush=True)
def wide(c):
    args=[sys.executable,__file__,'guard',sys.executable,str(P/'run.py'),str(c['N']),
          '--lift-width',str(c['lift_width']),'--fold-width',str(c['fold_width']),'--max-gaps',str(c['max_gaps'])]
    t=time.monotonic()
    try:
        cp=subprocess.run(args,capture_output=True,text=True,timeout=180)
        raw=dict(id=c['id'],exit_code=cp.returncode,wall_s=time.monotonic()-t,stderr=cp.stderr)
        if cp.returncode==0:raw['result']=json.loads(cp.stdout)
        else:raw.update(status='PROCESS_FAILURE',stdout=cp.stdout)
    except subprocess.TimeoutExpired:raw=dict(id=c['id'],status='TIME_LIMIT',wall_s=time.monotonic()-t)
    z=P/(c['id']+'.json');assert not z.exists();z.write_text(json.dumps(raw,separators=(',',':'))+'\n')
    print(c['id'],summary(raw['result']) if 'result'in raw else raw,flush=True)
if __name__=='__main__':
    if sys.argv[1]=='guard':
        resource.setrlimit(resource.RLIMIT_AS,(3*1024**3,)*2);os.execv(sys.argv[2],sys.argv[2:])
    elif sys.argv[1]=='small':small(sys.argv[2])
    elif sys.argv[1]=='all':
        for k in ('twin','original','scalar'):subprocess.run([sys.executable,__file__,'small',k],check=True)
        with concurrent.futures.ThreadPoolExecutor(max_workers=3) as ex:list(ex.map(wide,pub['samples'][-1:]+pub['known_controls']))
