"""Public-input-only replay. Bounded fresh-process trials and compact logs."""
import json,sys,time,subprocess,resource
from pathlib import Path
P=Path(__file__).resolve().parent
PUB=json.loads((P/'inputs.json').read_text())
POLICIES=[('cycle','all',1),('terminal','all',1),('terminal','original',1),('terminal','scalar',8)]
def test(c,mode,policy,mult):
    from scheduler import solve
    return solve(c['N'],lift_width=c['lift_width'],fold_width=c['fold_width'],
                 max_gaps=c['max_gaps']*mult,mode=mode,policy=policy)
def summary(r):
    return {k:v for k,v in r.items() if k!='ledger'}|{'actions':len(r['ledger']),
        'folds':sum(x['action']=='fold' for x in r['ledger']),
        'retirements':sum(x['action']=='strip' and 'common_rank_hex' in x for x in r['ledger'])}
def cap():resource.setrlimit(resource.RLIMIT_AS,(7*1024**3,7*1024**3))
if __name__=='__main__':
    if sys.argv[1]=='one':
        c=next(c for c in PUB['samples']+PUB['known_controls'] if c['id']==sys.argv[2])
        r=test(c,sys.argv[3],sys.argv[4],int(sys.argv[5]))
        print(json.dumps(r,separators=(',',':')),flush=True)
    elif sys.argv[1]=='small':
        for mode,policy,mult in POLICIES:
            rows=[]
            for c in PUB['samples'][:100]:rows.append(dict(id=c['id'],**summary(test(c,mode,policy,mult))))
            dest=P/f'small_{mode}_{policy}.json'
            if dest.exists():raise SystemExit('refusing overwrite')
            dest.write_text(json.dumps(rows,separators=(',',':'))+'\n')
            print(mode,policy,sum(r['status']=='FACTOR' for r in rows),sum(r['seconds'] for r in rows),sum(r['fold_work'] for r in rows),flush=True)
    elif sys.argv[1]=='wide':
        # matched gap caps, not equal work or CPU; terminal all and original
        # comparisons on small batch; wide tests cycle and scalar total cap.
        for c in PUB['samples'][100:]+PUB['known_controls']:
            for mode,policy,mult in (POLICIES[0],POLICIES[-1]):
                dest=P/f"{c['id']}_{mode}_{policy}.json"
                if dest.exists():raise SystemExit('refusing overwrite')
                print('START',c['id'],mode,policy,flush=True);t=time.monotonic()
                try:
                    cp=subprocess.run([sys.executable,__file__,'one',c['id'],mode,policy,str(mult)],capture_output=True,text=True,timeout=180,preexec_fn=cap)
                    raw=dict(exit_code=cp.returncode,stderr=cp.stderr,wall_s=time.monotonic()-t)
                    if cp.returncode==0:raw['result']=json.loads(cp.stdout)
                    else:raw.update(status='PROCESS_FAILURE',stdout=cp.stdout)
                except subprocess.TimeoutExpired:raw=dict(status='TIME_LIMIT',wall_s=time.monotonic()-t)
                dest.write_text(json.dumps(raw,separators=(',',':'))+'\n')
                print(c['id'],mode,policy,summary(raw['result']) if 'result' in raw else raw,flush=True)
