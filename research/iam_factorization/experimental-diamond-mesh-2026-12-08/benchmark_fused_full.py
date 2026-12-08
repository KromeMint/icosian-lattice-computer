import json,subprocess,time,math,sys
from sympy import isprime
case=json.load(open('bucket_closure_fresh_256.json' if sys.argv[2]=='fresh' else 'dual_wedge_bucket_closure_256_revisit.json'))
engine=sys.argv[1];N=int(case['N']);args=case['config'];st=time.monotonic()
with open(engine+'_'+sys.argv[2]+'_full.stderr.log','w') as log:
    p=subprocess.run(['./'+engine,case['N'],*args],stdout=subprocess.PIPE,stderr=log,text=True,check=True)
z=next(l.split() for l in p.stdout.splitlines() if l.startswith('RESULT '));d=int(z[2])
assert z[1]=='FACTOR' and N%d==0 and 1<d<N and isprime(d) and isprime(N//d)
w=next(l.split() for l in p.stdout.splitlines() if l.startswith('WITNESS '));x,y,g=map(int,w[1:4])
assert (x*x-y*y)%N==0 and d==g and d in (math.gcd(x-y,N),math.gcd(x+y,N))
print(json.dumps(dict(engine=engine,width=256,N=str(N),config=args,factor=str(d),cofactor=str(N//d),seconds=float(z[3]),wall=time.monotonic()-st,stats={z[i]:int(z[i+1]) for i in range(4,len(z),2)},output=p.stdout)),flush=True)
