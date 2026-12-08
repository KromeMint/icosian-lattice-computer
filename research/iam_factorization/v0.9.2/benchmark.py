"""Execute preregistered manifest, in fresh subprocesses, without witness file."""
import json,subprocess,sys,time,os
from pathlib import Path
p=Path(__file__).resolve().parent
def run_case(c):
    args=[sys.executable,str(p/'run.py'),str(c['N']), '--max-width',str(c['max_width']), '--max-gaps',str(c['max_gaps']), '--tile-rows',str(c['tile_rows']),'--backend',c['backend'],'--max-family-checks',str(c['max_family_checks'])]
    # RLIMIT_AS is a hard address-space guard (not a promised RSS).
    import resource
    def cap():resource.setrlimit(resource.RLIMIT_AS,(7*1024**3,7*1024**3))
    t=time.monotonic()
    proc=subprocess.run(['/usr/bin/time','-f','PEAK_KIB=%M','timeout','--kill-after=3',str(c['timeout_s']),*args],capture_output=True,text=True,preexec_fn=cap)
    ans=dict(id=c['id'],exit_code=proc.returncode,wall_s=time.monotonic()-t,stderr=proc.stderr,stdout=proc.stdout)
    if proc.returncode==0:
        ans['result']=json.loads(proc.stdout)
        r=ans['result']
        if r['status']=='FACTOR':assert 1<r['factor']<c['N'] and r['factor']*r['cofactor']==c['N']
    else:ans['status']='TIME_LIMIT' if proc.returncode==124 else 'PROCESS_FAILURE'
    for line in proc.stderr.splitlines():
        if line.startswith('PEAK_KIB='):ans['peak_kib']=int(line.split('=')[1])
    return ans
if __name__=='__main__':
    cases=json.loads((p/'blind_inputs.json').read_text())['samples']
    for c in cases:
        dest=p/(c['id']+'.json')
        if dest.exists():raise SystemExit('refusing to overwrite '+str(dest))
        print('START',c['id'],c['N'],flush=True)
        r=run_case(c)
        dest.write_text(json.dumps(r,indent=2)+'\n')
        print(json.dumps(r),flush=True)
