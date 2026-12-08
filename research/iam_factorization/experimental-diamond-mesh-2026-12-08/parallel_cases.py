"""Limited replay wrapper; solver receives N and public bounds only."""
from pathlib import Path
import subprocess,time,math,json,sys
P=Path(__file__).resolve().parent
rows=json.loads((P/'inputs.json').read_text())
def parse(row,version,config,elapsed,returncode,log):
    N=row['N'];lines=log.splitlines();r=dict(row,version=version,config=list(config),wall=elapsed,exit=returncode,
      log=[x for x in lines if x.startswith(('PROGRESS','PROFILE'))],stdout=[x for x in lines if x.startswith(('WITNESS','RESULT'))])
    a=next((x.split() for x in lines if x.startswith('RESULT ')),None)
    if a:
        d=int(a[2]);r.update(status=a[1],factor=d,engine=float(a[3]),stats={a[i]:int(a[i+1]) for i in range(4,len(a),2)})
        if d:
            assert 1<d<N and N%d==0
            X,Y,D,*_=map(int,next(x.split()[1:] for x in lines if x.startswith('WITNESS ')))
            assert (X*X-Y*Y)%N==0 and D==d and d in (math.gcd(X-Y,N),math.gcd(X+Y,N))
            r['cofactor']=N//d
    else:r['status']='TIMEOUT' if returncode==124 else 'ERROR'
    return r
def run(row,version,config,limit):
    path=P/f'{version}_{row["id"]}.log';t=time.monotonic()
    with path.open('w') as f:
        p=subprocess.run(['timeout',str(limit),str(P/f'diamond_mesh_{version}'),str(row['N']),*map(str,config)],stdout=f,stderr=subprocess.STDOUT)
    r=parse(row,version,config,time.monotonic()-t,p.returncode,path.read_text())
    print(row['id'],version,r['status'],r.get('engine',r['wall']),r.get('stats'),r['log'][-1:],flush=True)
    return r
if __name__=='__main__':
    version=sys.argv[1];target=sys.argv[2]
    r=next(x for x in rows if x['id']==target)
    if r['bits']==192:conf=(1,100000,32768,24,30000,1,1,6)
    elif r['bits']==224:conf=(5 if target.endswith('0') else 2,300000,32768,24,100000,1,1,8)
    elif r['bits']==256:conf=(2 if target.endswith('0') else 5,800000,65536,24,600000,1,1,8)
    else:raise ValueError(target)
    a=run(r,version,conf,180)
    with (P/f'{version}_parallel.jsonl').open('a') as f:f.write(json.dumps(a)+'\n')
