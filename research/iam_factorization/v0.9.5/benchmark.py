"""Execute preregistered manifest, in fresh subprocesses, without witness file."""
import json,subprocess,sys,time,os
from pathlib import Path
p=Path(__file__).resolve().parent
def run_case(c):
    args=[sys.executable,str(p/'run.py'),str(c['N']), '--cycles-cap',str(c['cycles_cap']),'--base-atlas',str(c['base_atlas']), '--max-width',str(c['max_width']), '--max-gaps',str(c['max_gaps']), '--tile-rows',str(c['tile_rows']),'--backend',c['backend'],'--max-family-checks',str(c['max_family_checks'])]
    # RLIMIT_AS is a hard address-space guard (not a promised RSS).
    import resource
    def cap():resource.setrlimit(resource.RLIMIT_AS,(7*1024**3,7*1024**3))
    t=time.monotonic()
    import tempfile
    with tempfile.TemporaryFile() as stdout, tempfile.TemporaryFile() as stderr:
        pid=os.fork()
        if pid==0:
            try:
                cap();os.dup2(stdout.fileno(),1);os.dup2(stderr.fileno(),2)
                os.execvp('timeout',['timeout','--kill-after=3',str(c['timeout_s']),*args])
            except BaseException:
                os._exit(127)
        _,status,usage=os.wait4(pid,0)
        code=os.waitstatus_to_exitcode(status)
        stdout.seek(0);stderr.seek(0)
        out=stdout.read().decode();err=stderr.read().decode()
    ans=dict(id=c['id'],exit_code=code,wall_s=time.monotonic()-t,stderr=err,stdout=out,peak_kib=usage.ru_maxrss)
    if code==0:
        ans['result']=json.loads(out)
        r=ans['result']
        if r['status']=='FACTOR':assert 1<r['factor']<c['N'] and r['factor']*r['cofactor']==c['N']
    else:ans['status']='TIME_LIMIT' if code==124 else 'PROCESS_FAILURE'
    return ans
if __name__=='__main__':
    manifest=json.loads((p/'blind_inputs.json').read_text());cases=manifest['known_controls']+manifest['samples']
    for c in cases:
        dest=p/(c['id']+'.json')
        if dest.exists():raise SystemExit('refusing to overwrite '+str(dest))
        print('START',c['id'],c['N'],flush=True)
        r=run_case(c)
        dest.write_text(json.dumps(r,indent=2)+'\n')
        print(json.dumps(r),flush=True)
