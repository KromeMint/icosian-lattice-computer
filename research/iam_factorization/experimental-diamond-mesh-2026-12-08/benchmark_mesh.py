import json,subprocess,sys,time,math,os
from pathlib import Path
P=Path(__file__).resolve().parent
rows=json.loads((P/'inputs.json').read_text())
def config(n):
    if n<=100:return 3000,8192,32,400
    if n<=128:return 10000,16384,48,600
    if n<=160:return 22000,32768,48,1200
    if n<=192:return 80000,65536,48,1800
    if n<=224:return 200000,131072,48,3000
    return 500000,262144,48,5000
def run(row,k=1,limit=90,config_override=None,double=1,method=0):
    N=row['N'];B,M,LP,polys=config_override or config(row['bits'])
    cmd=[str(P/('diamond_mesh_v2' if method else 'diamond_mesh')),str(N),*map(str,(k,B,M,LP,polys,double,*([method] if method else [])))]
    t=time.monotonic()
    try:
        r=subprocess.run(cmd,text=True,capture_output=True,timeout=limit)
        elapsed=time.monotonic()-t
        s=r.stdout.strip().splitlines();line=next((x for x in s if x.startswith('RESULT ')),'')
        info=dict(row,multiplier=k,method=method,config=[B,M,LP,polys,double],wall=elapsed,exit=r.returncode,log=r.stderr.strip().splitlines(),stdout=s)
        if line:
            z=line.split(); d=int(z[2]);info.update(status=z[1],factor=d,engine=float(z[3]),stats={z[i]:int(z[i+1]) for i in range(4,len(z),2)})
            if d:
                assert 1<d<N and N%d==0
                w=next((l.split() for l in s if l.startswith('WITNESS ')),None)
                if w:
                    X,Y,D=map(int,w[1:4]);assert (X*X-Y*Y)%N==0 and D==d and d in [math.gcd(X-Y,N),math.gcd(X+Y,N)]
                info['cofactor']=N//d
        else:info['status']='ERROR'
    except subprocess.TimeoutExpired as e:
        info=dict(row,multiplier=k,method=method,config=[B,M,LP,polys,double],wall=time.monotonic()-t,status='TIMEOUT',log=(e.stderr or b'').decode().strip().splitlines(),stdout=(e.stdout or b'').decode().strip().splitlines())
    print(row['bits'],row['id'],k,info['status'],round(info['wall'],3),info.get('stats',info.get('log',[])[-1:]),flush=True)
    return info
if __name__=='__main__':
    mode=sys.argv[1]
    if mode=='ladder':selection=[r for r in rows if r['bits']<=192];k=1;limit=60
    elif mode=='wide':selection=[r for r in rows if r['bits']>=224];k=1;limit=100
    elif mode=='golden':selection=[r for r in rows if r['bits']<=192];k=5;limit=60
    else:raise ValueError(mode)
    with (P/(mode+'.jsonl')).open('w') as f:
        for row in selection:f.write(json.dumps(run(row,k,limit))+'\n');f.flush()
