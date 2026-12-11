#!/usr/bin/env python3
"""Independent regression sweep. Run from extracted Compact E2 archive with PYTHONPATH=."""
import subprocess,sys,time,json,concurrent.futures,os
from pathlib import Path
JOBS=[('geometry','native_lag_v2','historical();census()'),('radial','native_lag_v5','verify()'),('routing','native_lag_v8','routing();credits()'),('signed_limb','precision_v18','tests()'),('bounded_precision','causal_v19','controls()'),('finite_pool','pool_v20','controls()'),('ownership','reuse_v21','controls()'),('prediction','predict_v22','controls()'),('framed_mobility','mobility_v25','controls()'),('parallel_mobility','controls_v26',''),('fairness','lease_v28','controls()'),('shared_frontier','cumulative_v29','controls()'),('compact8','compact_service','controls()'),('compact5','packet_echo','controls()'),('endpoint_wrap','packet_echo',"[run(2900+i,i,.35,4000) for i in range(4)];run(2904,0,.5,10000)"),('predict_live','predict_v22',"r=run(128,.2,100,202,2,0,0,reuse=2,limit=1500);assert r['done']"),('redistribute_live','redistribute_v24',"r=run(128,.35,150,301,2,0,0,reuse=3,limit=5000,recover_at=2500);assert r['done']"),('concurrent_live','concurrent_v26',"m.COST_AWARE=True;r=run(128,.35,150,301,2,0,0,reuse=3,limit=5000,recover_at=0);assert r['done']"),('mixed_live','mixed_v27',"r=run(2701,40,16,.2,2,4,False,60000);assert r['counts']==[40]*4 and not r['remaining']"),('lease_live','lease_v28',"r=run(2704,20,128,.2,1,4,False,60000,lease_ticks=360);assert r['counts']==[20]*4 and not r['remaining']"),('cumulative_live','cumulative_v29',"r=run(2704,20,128,.2,1,4,False,120000,lease_ticks=360,report_bits=23);assert r['counts']==[20]*4 and not r['remaining']")]
def main():
    out=Path(sys.argv[1] if len(sys.argv)>1 else 'bench_results');out.mkdir(parents=True,exist_ok=True)
    selected=set(sys.argv[2:]);jobs=[j for j in JOBS if not selected or j[0] in selected]
    def job(j):
        name,mod,expr=j;start=time.monotonic();status='PASS';rc=None
        with (out/(name+'.log')).open('w') as f:
            try:
                p=subprocess.run([sys.executable,'-u','-c',f'from {mod} import *; {expr or "pass"}'],stdout=f,stderr=subprocess.STDOUT,timeout=40,env=dict(os.environ,PYTHONUNBUFFERED='1'));rc=p.returncode;status='PASS' if rc==0 else 'FAIL'
            except subprocess.TimeoutExpired:status='TIMEOUT'
        r=dict(test=name,module=mod,status=status,returncode=rc,wall_seconds=round(time.monotonic()-start,3));(out/(name+'.json')).write_text(json.dumps(r)+'\n');print(json.dumps(r),flush=True);return r
    with concurrent.futures.ThreadPoolExecutor(max_workers=5) as ex:list(ex.map(job,jobs))
if __name__=='__main__':main()
