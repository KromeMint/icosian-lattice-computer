from pathlib import Path
import json,subprocess,sys,time
from sympy import isprime
P=Path(__file__).resolve().parent
r=json.loads((P/'tangent_reflected_next_fresh.jsonl').read_text().splitlines()[1])
for e in sys.argv[1:]:
    st=time.monotonic()
    proc=subprocess.run([str(P/e),r['N'],str(r['s']),'8'],capture_output=True,text=True,check=True)
    z=proc.stdout.split();d=int(z[1]);N=int(r['N'])
    assert z[0]=='FACTOR' and 1<d<N and N%d==0 and isprime(d) and isprime(N//d)
    t=dict(engine=e,bits=r['bits'],N=r['N'],s=r['s'],factor=str(d),cofactor=str(N//d),threads=8,wall=time.monotonic()-st)
    for i in range(2,len(z),2):t[z[i]]=float(z[i+1]) if z[i]=='sec' else int(z[i+1])
    print(json.dumps(t),flush=True)
