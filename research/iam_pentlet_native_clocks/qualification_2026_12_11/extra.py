#!/usr/bin/env python3
"""Matched workloads and negative controls; separate processes for module registration."""
import subprocess,sys,concurrent.futures
from pathlib import Path
JOBS={
 'pool_wide':('predict_v22',"r=run(2048,.5,40,204,20,0,0,reuse=2,limit=3000);assert r['done']"),
 'predict_compare':('predict_v22',"[run(128,.2,100,202,2,0,0,reuse=mode,limit=1500) for mode in (True,2)]"),
 'fragmentation_control':('equilibrium_v23',"r=run(128,.35,150,301,2,0,0,reuse=3,limit=2500);assert not r['done'] and r['commits']==516"),
 'live_failure_control':('mixed_v27',"r=run(2704,20,128,.2,1,4,False,50000,protect=False);assert r['commit']==60 and r['move']==2076 and r['remaining']==84"),
 'live_protected':('mixed_v27',"r=run(2704,20,128,.2,1,4,False,50000);assert r['counts']==[20]*4 and not r['remaining']"),
 'live_serial':('mixed_v27',"r=run(2704,20,128,.2,1,1,True,60000);assert r['counts']==[20]*4 and not r['remaining']"),
 'service_blackout':('cumulative_v29',"r=run(2701,40,16,.2,2,4,False,120000,lease_ticks=360,report_bits=23,blackout=3000);assert r['counts']==[40]*4 and not r['remaining']"),
}
def job(item):
    name,(mod,expr)=item
    with (Path(sys.argv[1])/(name+'.log')).open('w') as f:
        try:r=subprocess.run([sys.executable,'-u','-c',f'from {mod} import *; {expr}'],stdout=f,stderr=subprocess.STDOUT,timeout=45);status='PASS' if r.returncode==0 else 'FAIL'
        except subprocess.TimeoutExpired:status='TIMEOUT'
    print(name,status,flush=True)
if __name__=='__main__':
    with concurrent.futures.ThreadPoolExecutor(max_workers=5) as ex:list(ex.map(job,JOBS.items()))
