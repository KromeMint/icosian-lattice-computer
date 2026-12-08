"""N-only choice of coprime/non-coprime Fibonacci and trace/antitrace charts."""
from pathlib import Path
from random import Random
from math import isqrt,gcd,lcm,log2
from sympy import nextprime,totient
import subprocess,time,json,sys
P=Path(__file__).resolve().parent
def chartset(N):
    lo=isqrt(N//2)+(2*isqrt(N//2)**2<N);qhi=N//lo
    F=[0,1]
    while F[-1]<=32*isqrt(qhi):F.append(F[-1]+F[-2])
    L=[2,1]
    for k in range(2,len(F)):L.append(L[-1]+L[-2])
    base=next(i for i in range(3,len(F)-1) if F[i]*F[i+1]>qhi)
    def cost(s,t):
        g=gcd(s,t);a=int(totient(s));b=int(totient(t));ng=int(totient(g));group=b//ng
        R=qhi/lcm(s,t)
        return b*(1+log2(group+1))+a*(log2(group+1)+5*isqrt(group)*R)
    opts=[]
    for i in range(max(3,base-5),len(F)-1):
        for j in range(i+1,len(F)):
            s,t=F[i],F[j];g=gcd(s,t)
            if lcm(s,t)>qhi and s<lo and t<=32*isqrt(qhi):
                opts.append((cost(s,t),s,t,i,j,g))
    for mode,arr in [('adjacent',[x for x in opts if x[4]==x[3]+1]),('nonadjacent',[x for x in opts if x[4]>x[3]+1 and x[5]==1]),('shared',[x for x in opts if x[5]>1])]:
        if arr:
            _,s,t,i,j,g=min(arr);yield mode,s,t,i,j,g
    arr=[]
    for i in range(3,len(F)):
        s,t=F[i],L[i]
        if lcm(s,t)>qhi and s<lo and t<=32*isqrt(qhi):arr.append((cost(s,t),s,t,i,i,gcd(s,t)))
    if arr:
        _,s,t,i,j,g=min(arr);yield 'trace',s,t,i,j,g

def case(bits,k):
    rng=Random(942107+bits*113+k)
    while True:
        p,q=sorted(int(nextprime(rng.randrange(2**(bits//2-1),2**(bits//2)))) for _ in range(2))
        if (p*q).bit_length()==bits and p!=q and q<2*p:return p,q

def main():
    for bits in list(map(int,sys.argv[1:])) or [48,56,64,72,80]:
        for k in range(2 if bits<=72 else 1):
            p,q=case(bits,k);N=p*q
            for mode,s,t,i,j,g in chartset(N):
                start=time.perf_counter()
                r=subprocess.run([str(P/'fibonacci_overlap_join'),str(N),str(s),str(t)],text=True,capture_output=True)
                wall=time.perf_counter()-start
                assert r.returncode==0,r.stderr
                a=r.stdout.split();assert a[1]=='FACTOR' and int(a[2]) in (p,q),(r.stdout,r.stderr)
                row=dict(bits=bits,case=k,N=str(N),factor=a[2],cofactor=str(N//int(a[2])),mode=mode,indices=[i,j],wall=wall)
                for z in range(3,len(a),2):row[a[z]]=float(a[z+1]) if a[z]=='sec' else int(a[z+1])
                print(json.dumps(row),flush=True)
if __name__=='__main__':main()

# Reproduce the forced-high-overlap table with this function.
def high_shared():
    F=[0,1]
    for _ in range(1,45):F.append(F[-1]+F[-2])
    for bits,k,i,j in [(64,1,28,35),(72,1,27,36),(72,0,30,36)]:
        p,q=case(bits,k);N=p*q;s,t=F[i],F[j]
        lo=isqrt(N//2)+(2*isqrt(N//2)**2<N);assert lcm(s,t)>N//lo
        start=time.perf_counter()
        r=subprocess.run([str(P/'fibonacci_overlap_join'),str(N),str(s),str(t)],capture_output=True,text=True)
        a=r.stdout.split();assert r.returncode==0 and a[1]=='FACTOR' and int(a[2])==p,(r.stderr,r.stdout)
        row=dict(bits=bits,case=k,N=str(N),factor=a[2],cofactor=str(N//p),indices=[i,j],wall=time.perf_counter()-start)
        for z in range(3,len(a),2):row[a[z]]=float(a[z+1]) if a[z]=='sec' else int(a[z+1])
        print(json.dumps(row),flush=True)
