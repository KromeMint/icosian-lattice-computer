"""Same-public-input golden baseline; no witness file read."""
import json,sys,os,time,tempfile,resource
from pathlib import Path
p=Path(__file__).resolve().parent
c=json.loads((p/'blind_inputs.json').read_text())['samples'][0]
args=[sys.executable,str(p.parent/'iam-factorization-v0_9_5'/'run.py'),str(c['N']),
      '--max-width',str(c['lift_width']),'--max-gaps',str(c['max_gaps']),
      '--tile-rows',str(c['fold_width']),'--backend','gmp']
t=time.monotonic()
with tempfile.TemporaryFile() as out,tempfile.TemporaryFile() as err:
    pid=os.fork()
    if pid==0:
        resource.setrlimit(resource.RLIMIT_AS,(7*1024**3,7*1024**3))
        os.dup2(out.fileno(),1);os.dup2(err.fileno(),2)
        os.execvp('timeout',['timeout','--kill-after=3','180',*args])
    _,status,usage=os.wait4(pid,0)
    code=os.waitstatus_to_exitcode(status);out.seek(0);err.seek(0)
    text=out.read().decode();stderr=err.read().decode()
r=dict(exit_code=code,stdout=text,stderr=stderr,wall_s=time.monotonic()-t,peak_kib=usage.ru_maxrss)
if code==0:r['result']=json.loads(text)
(p/'scalar_control.json').write_text(json.dumps(r,indent=2)+'\n')
print(json.dumps(r))
