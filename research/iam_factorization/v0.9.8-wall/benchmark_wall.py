"""Benchmark frozen v0.9.7 on-demand engine in isolated capped subprocesses.
Never reads factors or witness file. Concurrent A; serial B; logs CPU + max RSS."""
import json,subprocess,sys,time,os,resource,tempfile,concurrent.futures
from pathlib import Path
P=Path(__file__).resolve().parent
pub=json.loads((P/'inputs.json').read_text())
ROOT=P.parent/'v0.9.7'
if not ROOT.exists():ROOT=P.parent/'iam-factorization-v0_9_7'
ENGINE=ROOT/'terminal_lazy.py'
def test(c,tier):
    b=pub['tier_'+tier];args=[sys.executable,str(ENGINE),str(c['N']),'--lift-width',str(b['lift_width']),'--fold-width',str(b['fold_width']),'--max-gaps',str(b['max_gaps'])]
    # Separate subprocess with timeout; wait4 provides resource use, output
    # in temp files avoids pipe deadlock. Child launch is through Popen in
    # thread workers (no unsafe preexec_fn).
    runner=[sys.executable,__file__,'child',str(b['as_gib']),*args]
    t=time.monotonic()
    with tempfile.TemporaryFile() as out,tempfile.TemporaryFile() as err:
        proc=subprocess.Popen(['timeout','--kill-after=3',str(b['timeout_s']),*runner],stdout=out,stderr=err)
        _,status,u=os.wait4(proc.pid,0);proc.returncode=os.waitstatus_to_exitcode(status)
        out.seek(0);err.seek(0);s=out.read().decode();e=err.read().decode()
    raw=dict(id=c['id'],tier=tier,N=c['N'],bits=c['bits'],exit_code=proc.returncode,
             wall_s=time.monotonic()-t,cpu_s=u.ru_utime+u.ru_stime,peak_kib=u.ru_maxrss,stderr=e)
    if proc.returncode==0:
        r=json.loads(s);raw['result']=r
        if r['status']=='FACTOR':assert 1<r['factor']<c['N'] and r['factor']*r['cofactor']==c['N']
        raw['status']=r['status']
    else:raw.update(status='TIME_LIMIT' if proc.returncode==124 else 'PROCESS_FAILURE',stdout=s)
    path=P/f"{c['id']}_{tier}.json"
    assert not path.exists();path.write_text(json.dumps(raw,separators=(',',':'))+'\n')
    print(json.dumps({k:v for k,v in raw.items() if k not in ('result','stdout','stderr')}|{'factor':raw.get('result',{}).get('factor'),'arm':raw.get('result',{}).get('arm'),'gap':raw.get('result',{}).get('gap')}),flush=True)
    return raw
if __name__=='__main__':
    if sys.argv[1:2]==['child']:
        resource.setrlimit(resource.RLIMIT_AS,(int(sys.argv[2])*1024**3,)*2)
        os.execv(sys.argv[3],sys.argv[3:])
    else:
        print('START A',len(pub['samples']),flush=True)
        with concurrent.futures.ThreadPoolExecutor(max_workers=pub['parallel_A']) as ex:
            results=list(ex.map(lambda c:test(c,'A'),pub['samples']))
        first=next((c for c,r in zip(pub['samples'],results) if r['status']=='UNKNOWN'),None)
        if first:
            print('START B',first['id'],flush=True);test(first,'B')
        else:print('NO COMPLETED UNKNOWN; B skipped by rule',flush=True)
