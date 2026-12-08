"""Blind exact phase joins on adjacent and asymmetric Fibonacci scales."""
from pathlib import Path
from random import Random
from math import isqrt,gcd
import subprocess,time,json,sys
from sympy import nextprime,integer_nthroot
P=Path(__file__).resolve().parent
def chart(N,mode):
    lo=isqrt(N//2)+(2*isqrt(N//2)**2<N);qhi=N//lo
    F=[0,1]
    while F[-1]<=qhi:F.append(F[-1]+F[-2])
    if mode.startswith('adj'):
        i=next(i for i in range(3,len(F)-1) if F[i]*F[i+1]>qhi)
        i+=int(mode[3:])
        return F[i],F[i+1],i,i+1
    # Asymmetric split: t about cube root, s about sqrt(N)/t.
    target=int(integer_nthroot(N,3)[0])
    if mode=='asymhalf':target//=2
    j=next(j for j in range(3,len(F)) if F[j]>=target)
    i=next(i for i in range(3,j) if F[i]*F[j]>qhi and gcd(F[i],F[j])==1)
    return F[i],F[j],i,j

def case(bits,k):
    rng=Random(548239+bits*113+k)
    while True:
        p,q=sorted(int(nextprime(rng.randrange(2**(bits//2-1),2**(bits//2)))) for _ in range(2))
        if (p*q).bit_length()==bits and p!=q and q<2*p:return p,q
def main():
    widths=list(map(int,sys.argv[1:])) or [40,48,56,60,64]
    for bits in widths:
        for k in range(2):
            p,q=case(bits,k);N=p*q
            for mode in ('adj0','adj2','asymhalf','asym'):
                s,t,i,j=chart(N,mode)
                start=time.perf_counter()
                r=subprocess.run([str(P/'fibonacci_phase_join'),str(N),str(s),str(t)],text=True,capture_output=True)
                wall=time.perf_counter()-start
                assert r.returncode==0,r.stderr
                a=r.stdout.split();assert a[1]=='FACTOR' and int(a[2]) in (p,q),(r.stdout,r.stderr)
                row=dict(bits=bits,case=k,N=str(N),factor=a[2],cofactor=str(N//int(a[2])),mode=mode,indices=[i,j],wall=wall)
                for z in range(3,len(a),2):row[a[z]]=float(a[z+1]) if a[z]=='sec' else int(a[z+1])
                print(json.dumps(row),flush=True)
if __name__=='__main__':main()

# Reproduce the additional experiment tables:
# python -c 'import benchmark_fibonacci_phase_join as b; b.additional("wide")'
def additional(family):
    cases = [(b,0) for b in (68,72,76,80)] if family=="wide" else [(b,1) for b in ((56,64,72,80) if family=="diamond" else (48,56,60,64))]
    for bits,k in cases:
        p,q=case(bits,k);N=p*q
        options = [(m,"fibonacci_phase_join",[]) for m in ("adj1","adj3")] if family=="wide" else ([("adj1","fibonacci_phase_diamond",[str(z)]) for z in range(3)] if family=="diamond" else [("adj0",m,[]) for m in ("fibonacci_phase_single_control","fibonacci_phase_join")])
        for m,engine,extra in options:
            s,t,i,j=chart(N,m)
            st=time.perf_counter()
            r=subprocess.run([str(P/engine),str(N),str(s),str(t),*extra],capture_output=True,text=True)
            a=r.stdout.split();assert r.returncode==0 and a[1]=="FACTOR" and int(a[2])==p,(r.stdout,r.stderr)
            row=dict(bits=bits,N=str(N),factor=a[2],cofactor=str(N//p),mode=int(extra[0]) if extra else m if family=="wide" else engine,indices=[i,j],wall=time.perf_counter()-st)
            for z in range(3,len(a),2):row[a[z]]=float(a[z+1]) if a[z]=="sec" else int(a[z+1])
            print(json.dumps(row),flush=True)
